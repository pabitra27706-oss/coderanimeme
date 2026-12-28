import io
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.youtube.auth import (
    DEFAULT_SCOPES,
    STAGE2_SCOPES,
    AuthError,
    _manual_authorization_code,
    _run_manual_flow,
    load_or_consent,
    main,
)


REDIRECT_URI = "http://127.0.0.1:8765/"


class ManualOAuthTests(unittest.TestCase):
    def test_valid_loopback_callback_returns_code(self):
        response = REDIRECT_URI + "?code=single-use-code&state=expected-state"
        self.assertEqual(
            _manual_authorization_code(
                response,
                expected_state="expected-state",
                redirect_uri=REDIRECT_URI,
            ),
            "single-use-code",
        )

    def test_wrong_state_is_refused_without_echoing_callback(self):
        response = REDIRECT_URI + "?code=single-use-code&state=wrong-state"
        with self.assertRaises(AuthError) as caught:
            _manual_authorization_code(
                response,
                expected_state="expected-state",
                redirect_uri=REDIRECT_URI,
            )
        self.assertIn("state did not match", str(caught.exception))
        self.assertNotIn("single-use-code", str(caught.exception))

    def test_wrong_redirect_host_is_refused(self):
        response = (
            "http://127.0.0.1.evil.test:8765/"
            "?code=single-use-code&state=expected-state"
        )
        with self.assertRaises(AuthError):
            _manual_authorization_code(
                response,
                expected_state="expected-state",
                redirect_uri=REDIRECT_URI,
            )

    def test_missing_code_and_google_error_are_refused(self):
        for response in (
            REDIRECT_URI + "?state=expected-state",
            REDIRECT_URI + "?error=access_denied&state=expected-state",
            "not a URL",
        ):
            with self.subTest(response=response):
                with self.assertRaises(AuthError):
                    _manual_authorization_code(
                        response,
                        expected_state="expected-state",
                        redirect_uri=REDIRECT_URI,
                    )

    def test_manual_flow_validates_and_exchanges_code_with_fake_flow(self):
        class FakeFlow:
            def __init__(self):
                self.redirect_uri = None
                self.fetch_calls = []
                self.credentials = object()

            def authorization_url(self):
                return "https://accounts.google.com/o/oauth2/v2/auth?fake=1", "expected-state"

            def fetch_token(self, **kwargs):
                self.fetch_calls.append(kwargs)

        flow = FakeFlow()

        def input_func(_prompt):
            return flow.redirect_uri + "?code=single-use-code&state=expected-state"

        with redirect_stdout(io.StringIO()) as output:
            credentials = _run_manual_flow(flow, input_func=input_func)

        self.assertIs(credentials, flow.credentials)
        self.assertEqual(flow.fetch_calls, [{"code": "single-use-code"}])
        self.assertTrue(flow.redirect_uri.startswith("http://127.0.0.1:"))
        self.assertTrue(flow.redirect_uri.endswith("/"))
        self.assertIn("FULL address-bar URL", output.getvalue())

    def test_consent_only_skips_channel_identity_and_enables_phone_flow(self):
        with patch("tools.youtube.auth.load_or_consent") as load, patch(
            "tools.youtube.auth.channel_identity"
        ) as identity:
            load.return_value = object()
            with redirect_stdout(io.StringIO()) as output:
                result = main(
                    [
                        "--secrets-dir",
                        "/tmp/unused-oauth-dir",
                        "--phone",
                        "--consent-only",
                    ]
                )

        self.assertEqual(result, 0)
        self.assertTrue(load.call_args.kwargs["manual_flow"])
        identity.assert_not_called()
        self.assertIn("no YouTube API call was made", output.getvalue())

    def test_default_still_requests_channel_identity(self):
        with patch("tools.youtube.auth.load_or_consent") as load, patch(
            "tools.youtube.auth.channel_identity"
        ) as identity:
            load.return_value = object()
            identity.return_value = {"title": "Test channel", "id": "channel-id"}
            with redirect_stdout(io.StringIO()):
                result = main(["--secrets-dir", "/tmp/unused-oauth-dir"])

        self.assertEqual(result, 0)
        identity.assert_called_once_with(load.return_value)

    def test_stage2_flag_requests_exact_stage2_scopes(self):
        with patch("tools.youtube.auth.load_or_consent") as load:
            load.return_value = object()
            with redirect_stdout(io.StringIO()):
                result = main(
                    [
                        "--secrets-dir",
                        "/tmp/unused-oauth-dir",
                        "--stage2",
                        "--consent-only",
                    ]
                )
        self.assertEqual(result, 0)
        self.assertEqual(load.call_args.kwargs["scopes"], STAGE2_SCOPES)
        self.assertTrue(
            STAGE2_SCOPES[-1].endswith("youtube.force-ssl")
        )

    def test_saved_token_scopes_are_checked_without_replacing_them(self):
        class FakeFlow:
            @classmethod
            def from_client_secrets_file(cls, *_args):
                raise AssertionError("consent must not start for saved-token checks")

        def modules_for(saved_credentials):
            names = (
                "google",
                "google.auth",
                "google.auth.exceptions",
                "google.auth.transport",
                "google.auth.transport.requests",
                "google.oauth2",
                "google.oauth2.credentials",
                "google_auth_oauthlib",
                "google_auth_oauthlib.flow",
            )
            modules = {name: types.ModuleType(name) for name in names}
            for name in names:
                module = modules[name]
                if "." not in name:
                    module.__path__ = []
                else:
                    parent, child = name.rsplit(".", 1)
                    setattr(modules[parent], child, module)

            class RefreshError(Exception):
                pass

            class Credentials:
                @classmethod
                def from_authorized_user_file(cls, filename):
                    # Deliberately accept no scopes argument: the production
                    # loader must not overwrite the token's saved scopes.
                    return saved_credentials

            modules["google.auth.exceptions"].RefreshError = RefreshError
            modules["google.auth.transport.requests"].Request = object
            modules["google.oauth2.credentials"].Credentials = Credentials
            modules["google_auth_oauthlib.flow"].InstalledAppFlow = FakeFlow
            return modules

        with tempfile.TemporaryDirectory() as temporary:
            secrets_dir = Path(temporary)
            (secrets_dir / "token.json").write_text("{}", encoding="utf-8")
            exact = types.SimpleNamespace(
                valid=True, refresh_token=None, scopes=list(DEFAULT_SCOPES)
            )
            with patch.dict(sys.modules, modules_for(exact)):
                self.assertIs(
                    load_or_consent(secrets_dir, allow_consent=False), exact
                )

            wrong_scope = types.SimpleNamespace(
                valid=True,
                refresh_token=None,
                scopes=[DEFAULT_SCOPES[0]],
            )
            with patch.dict(sys.modules, modules_for(wrong_scope)):
                with self.assertRaises(AuthError):
                    load_or_consent(secrets_dir, allow_consent=False)

            # A broader deliberately-consented Stage-2 token also satisfies
            # a narrower Stage-1 (upload-only) request: one token, all runs.
            stage2_token = types.SimpleNamespace(
                valid=True,
                refresh_token=None,
                scopes=list(STAGE2_SCOPES),
            )
            with patch.dict(sys.modules, modules_for(stage2_token)):
                self.assertIs(
                    load_or_consent(secrets_dir, allow_consent=False),
                    stage2_token,
                )
                self.assertIs(
                    load_or_consent(
                        secrets_dir,
                        scopes=STAGE2_SCOPES,
                        allow_consent=False,
                    ),
                    stage2_token,
                )

            # The reverse stays refused: a Stage-1 token never covers a
            # Stage-2 (publish/captions/playlist) request.
            with patch.dict(sys.modules, modules_for(exact)):
                with self.assertRaises(AuthError):
                    load_or_consent(
                        secrets_dir,
                        scopes=STAGE2_SCOPES,
                        allow_consent=False,
                    )


if __name__ == "__main__":
    unittest.main()
