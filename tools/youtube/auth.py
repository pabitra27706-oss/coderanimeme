#!/usr/bin/env python3
"""Lesson 1: load-or-consent OAuth helper and channel identity check.

Run this module explicitly only when you want to authenticate:

    python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube

For Termux, use ``--phone --consent-only`` to create the token without a
`channels.list` request. The default scopes are youtube.upload +
youtube.readonly. The read scope is needed for channels.list and videos.list;
upload alone cannot perform those calls. Token contents are never printed.
"""

from __future__ import annotations

import argparse
import getpass
import hmac
import os
import socket
import sys
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Sequence, Tuple
from urllib.parse import parse_qs, urlparse


DEFAULT_SCOPES: Tuple[str, ...] = (
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
)
# Stage 2 is a deliberate, separate re-consent: youtube.force-ssl additionally
# unlocks videos.update (publish/schedule), captions.insert, and
# playlistItems.insert. It is broader (edit/delete level), so it must never be
# requested silently online by the Stage-1 upload/finish executors — only via
# an explicit `--stage2` consent run, and the pipeline verifies the saved
# token covers the required scope set before it spends any upload quota (a
# Stage-2 token also satisfies upload-only runs, so one token serves all).
STAGE2_SCOPES: Tuple[str, ...] = DEFAULT_SCOPES + (
    "https://www.googleapis.com/auth/youtube.force-ssl",
)
DEFAULT_SECRETS_DIR = Path("~/.coderanimeme-youtube")


class AuthError(RuntimeError):
    """An authentication error safe to show without credentials."""


class ReloginRequired(AuthError):
    """The saved grant is invalid or needs deliberate re-consent."""


def _manual_authorization_code(
    response: str, *, expected_state: str, redirect_uri: str
) -> str:
    """Validate a copied loopback redirect and return its authorization code.

    The callback URL contains a single-use authorization code. It is never
    included in an error message or printed by this module.
    """

    if not isinstance(expected_state, str) or not expected_state:
        raise AuthError("authorization state is missing")
    try:
        parsed = urlparse(response.strip())
        expected = urlparse(redirect_uri)
        if (
            parsed.scheme != expected.scheme
            or parsed.netloc != expected.netloc
            or parsed.path != expected.path
            or parsed.fragment
        ):
            raise AuthError(
                "redirect URL does not match the loopback URL shown by the script"
            )
        params = parse_qs(parsed.query, keep_blank_values=True)
    except AuthError:
        raise
    except (AttributeError, TypeError, ValueError):
        raise AuthError("could not parse the copied redirect URL") from None

    if "error" in params:
        raise AuthError("Google returned an authorization error; restart consent")
    states = params.get("state", [])
    if len(states) != 1 or not hmac.compare_digest(
        states[0].encode("utf-8"), expected_state.encode("utf-8")
    ):
        raise AuthError("authorization state did not match; restart consent")
    codes = params.get("code", [])
    if len(codes) != 1 or not codes[0]:
        raise AuthError("redirect URL must contain exactly one authorization code")
    return codes[0]


def _run_manual_flow(
    flow: Any, *, input_func: Optional[Callable[[str], str]] = None
) -> Any:
    """Run installed-app consent without requiring a reachable local server.

    Android Browser may not be able to connect to Termux's loopback port. In
    that case the full callback URL remains in the browser address bar; the
    creator pastes it into the hidden Termux prompt. The token endpoint is the
    only network operation in this function.
    """

    if input_func is None:
        input_func = getpass.getpass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    redirect_uri = f"http://127.0.0.1:{port}/"
    flow.redirect_uri = redirect_uri
    auth_url, state = flow.authorization_url()
    if not isinstance(state, str) or not state:
        raise AuthError("could not create a safe authorization state")

    print("Open this URL in your phone browser:", flush=True)
    print(auth_url, flush=True)
    print(
        "After approving, copy the FULL address-bar URL. If the browser shows "
        "a connection error, copy it anyway. Paste it at the hidden prompt; "
        "do not paste it into chat.",
        flush=True,
    )
    try:
        response = input_func("Redirect URL: ")
    except (EOFError, KeyboardInterrupt):
        raise AuthError("consent cancelled; no token was saved") from None
    if not isinstance(response, str):
        raise AuthError("no redirect URL was provided")
    code = _manual_authorization_code(
        response.strip(), expected_state=state, redirect_uri=redirect_uri
    )

    # Passing the validated code avoids rewriting the HTTP callback URL. The
    # flow retains the matching loopback redirect URI and PKCE verifier.
    flow.fetch_token(code=code)
    credentials = flow.credentials
    if credentials is None:
        raise AuthError("Google did not return credentials")
    return credentials


def _save_credentials(token_path: Path, credentials: Any) -> None:
    """Persist a token without ever logging its contents."""

    token_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    token_path.write_text(credentials.to_json(), encoding="utf-8")
    try:
        os.chmod(token_path, 0o600)
    except OSError:
        # Windows filesystems do not expose POSIX permissions in the same way.
        pass


def _scopes_match(credentials: Any, scopes: Sequence[str]) -> bool:
    """True when the saved token covers at least the required scopes.

    A broader, deliberately-consented token (e.g. Stage-2, which adds
    youtube.force-ssl) also satisfies narrower runs such as upload-only
    execution, so one saved token can serve every stage. A token missing
    any required scope never matches.
    """
    token_scopes = getattr(credentials, "scopes", None)
    if isinstance(token_scopes, str):
        token_scopes = [token_scopes]
    if token_scopes is None:
        return False
    return set(scopes).issubset(set(token_scopes))


def load_or_consent(
    secrets_dir: Path = DEFAULT_SECRETS_DIR,
    *,
    scopes: Sequence[str] = DEFAULT_SCOPES,
    open_browser: bool = True,
    manual_flow: bool = False,
    allow_consent: bool = True,
) -> Any:
    """Return valid credentials, refreshing or consenting only when needed.

    Google imports are lazy so importing this module (or running a config dry
    run) does not require the Google packages to be installed. ``manual_flow``
    uses the phone-friendly copied-redirect flow instead of a local listener.
    ``allow_consent=False`` is for upload execution: a missing, invalid, or
    under-scoped saved token is refused instead of starting a new flow (a
    broader deliberately-consented token, e.g. Stage-2, satisfies narrower
    requests such as upload-only runs).
    """

    secrets_dir = Path(secrets_dir).expanduser()
    client_path = secrets_dir / "client_secrets.json"
    token_path = secrets_dir / "token.json"
    if not allow_consent and not token_path.is_file():
        raise AuthError("saved token not found; deliberate re-consent required")

    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    credentials = None

    if token_path.exists():
        try:
            # Load the scopes actually stored in the token. Passing the
            # requested scopes here would overwrite them and could make a
            # differently-scoped saved grant appear valid.
            credentials = Credentials.from_authorized_user_file(str(token_path))
        except Exception:
            # Do not include the exception text: it can contain credential data.
            raise ReloginRequired(
                "saved token could not be loaded; please re-run login"
            ) from None

    if credentials is not None and not _scopes_match(credentials, scopes):
        # Scope changes require deliberate re-consent, not a silent scope change.
        credentials = None

    if credentials is not None and credentials.valid:
        return credentials

    if credentials is not None and credentials.refresh_token and not credentials.valid:
        try:
            credentials.refresh(Request())
        except RefreshError as exc:
            if "invalid_grant" in str(exc).lower():
                raise ReloginRequired("please re-run login") from None
            raise AuthError(
                "token refresh failed; check the connection or re-run login"
            ) from None
        except Exception:
            raise AuthError(
                "token refresh failed; check the connection or re-run login"
            ) from None
        _save_credentials(token_path, credentials)
        return credentials

    if not allow_consent:
        raise AuthError(
            "saved token is missing, invalid, or has different scopes; "
            "deliberate re-consent required"
        )

    if not client_path.is_file():
        raise FileNotFoundError(
            f"client_secrets.json not found in {secrets_dir}; "
            "save the Desktop OAuth client outside the repository"
        )

    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_path), list(scopes)
    )
    if manual_flow:
        credentials = _run_manual_flow(flow)
    else:
        # With open_browser=False, google-auth-oauthlib prints the consent URL
        # for manual opening. No token is printed in either mode.
        credentials = flow.run_local_server(port=0, open_browser=open_browser)
    _save_credentials(token_path, credentials)
    return credentials


def channel_identity(credentials: Any) -> Dict[str, Optional[str]]:
    """Return the authorized channel's title and ID (explicit API call only)."""

    from googleapiclient.discovery import build

    service = build(
        "youtube", "v3", credentials=credentials, cache_discovery=False
    )
    response = service.channels().list(part="snippet", mine=True).execute()
    items = response.get("items", [])
    if not items:
        raise AuthError("No YouTube channel was returned for this account")
    channel = items[0]
    return {
        "id": channel.get("id"),
        "title": channel.get("snippet", {}).get("title"),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--secrets-dir",
        default=str(DEFAULT_SECRETS_DIR),
        help="Directory containing client_secrets.json and token.json",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Print the consent URL instead of asking the OS to open a browser",
    )
    parser.add_argument(
        "--phone",
        action="store_true",
        help="Use manual redirect-URL paste flow suitable for Termux/Android Browser",
    )
    parser.add_argument(
        "--consent-only",
        action="store_true",
        help="Load or create OAuth credentials without calling channels.list",
    )
    parser.add_argument(
        "--stage2",
        action="store_true",
        help="Request the broader Stage-2 scope set (adds youtube.force-ssl) "
        "for publish/captions/playlist automation. Deliberate re-consent.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        credentials = load_or_consent(
            Path(args.secrets_dir),
            scopes=STAGE2_SCOPES if args.stage2 else DEFAULT_SCOPES,
            open_browser=not args.no_browser,
            manual_flow=args.phone,
        )
        if args.consent_only:
            print("OAuth credentials are ready; no YouTube API call was made.")
            return 0
        identity = channel_identity(credentials)
    except (AuthError, FileNotFoundError) as exc:
        print(f"Authentication stopped: {exc}", file=sys.stderr)
        print("No token contents were printed.", file=sys.stderr)
        return 1
    except Exception as exc:
        # Do not stringify arbitrary Google exceptions: credential material must
        # never be copied into logs or chat.
        print(
            f"Authentication stopped ({type(exc).__name__}); no token was printed.",
            file=sys.stderr,
        )
        return 1

    print(f"Channel: {identity.get('title') or 'unknown'}")
    print(f"Channel ID: {identity.get('id') or 'unknown'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
