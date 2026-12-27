#!/usr/bin/env python3
"""Lesson 1: load-or-consent OAuth helper and channel identity check.

Run this module explicitly only when you want to authenticate:

    python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube

The default scopes are youtube.upload + youtube.readonly.  The read scope is
needed for channels.list and videos.list; upload alone cannot perform those
calls.  Token contents are never printed.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence, Tuple


DEFAULT_SCOPES: Tuple[str, ...] = (
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
)
DEFAULT_SECRETS_DIR = Path("~/.coderanimeme-youtube")


class AuthError(RuntimeError):
    """An authentication error safe to show without credentials."""


class ReloginRequired(AuthError):
    """The saved grant is invalid or needs deliberate re-consent."""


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
    token_scopes = getattr(credentials, "scopes", None)
    if isinstance(token_scopes, str):
        token_scopes = [token_scopes]
    if token_scopes is None:
        return False
    return set(token_scopes) == set(scopes)


def load_or_consent(
    secrets_dir: Path = DEFAULT_SECRETS_DIR,
    *,
    scopes: Sequence[str] = DEFAULT_SCOPES,
    open_browser: bool = True,
) -> Any:
    """Return valid credentials, refreshing or consenting only when needed.

    Google imports are lazy so importing this module (or running a config dry
    run) does not require the Google packages to be installed.
    """

    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    secrets_dir = Path(secrets_dir).expanduser()
    client_path = secrets_dir / "client_secrets.json"
    token_path = secrets_dir / "token.json"
    credentials = None

    if token_path.exists():
        try:
            credentials = Credentials.from_authorized_user_file(
                str(token_path), scopes=list(scopes)
            )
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

    if not client_path.is_file():
        raise FileNotFoundError(
            f"client_secrets.json not found in {secrets_dir}; "
            "save the Desktop OAuth client outside the repository"
        )

    flow = InstalledAppFlow.from_client_secrets_file(
        str(client_path), list(scopes)
    )
    # With open_browser=False, google-auth-oauthlib prints the consent URL for
    # manual opening, which is useful on Termux.  No token is printed either way.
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
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        credentials = load_or_consent(
            Path(args.secrets_dir), open_browser=not args.no_browser
        )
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
