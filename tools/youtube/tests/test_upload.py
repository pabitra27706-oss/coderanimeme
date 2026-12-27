import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from tools.youtube.auth import AuthError, load_or_consent
from tools.youtube.config import VideoConfig, validate_video
from tools.youtube.publish_video import main as publish_main
from tools.youtube.upload import (
    UploadError,
    execute_publish,
    publish_result_path,
    upload_private_video,
)


class FakeHttpError(Exception):
    def __init__(self, status):
        super().__init__(f"fake HTTP {status}")
        self.resp = type("Response", (), {"status": status})()


class FakeRequest:
    def __init__(self, outcomes, resumable_uri="https://upload.invalid/session"):
        self.outcomes = list(outcomes)
        self.resumable_uri = resumable_uri
        self.calls = 0

    def next_chunk(self):
        self.calls += 1
        if not self.outcomes:
            raise AssertionError("fake request received an unexpected extra call")
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome


class FakeVideos:
    def __init__(self, request):
        self.request = request
        self.insert_calls = []

    def insert(self, **kwargs):
        self.insert_calls.append(kwargs)
        return self.request


class FakeService:
    def __init__(self, request):
        self.fake_videos = FakeVideos(request)

    def videos(self):
        return self.fake_videos


class UploadTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "video.mp4").write_bytes(b"offline test video")
        (self.root / "description.txt").write_text("Offline description", encoding="utf-8")
        (self.root / "thumbnail.jpg").write_bytes(b"offline thumbnail")
        self.config_path = self.root / "publish-config.json"
        self.video = validate_video(
            {
                "id": "video-001",
                "file": "video.mp4",
                "title": "Offline private test",
                "descriptionFile": "description.txt",
                "tags": ["test"],
                "categoryId": "27",
                "privacyStatus": "private",
                "selfDeclaredMadeForKids": False,
                "containsSyntheticMedia": True,
                "thumbnailFile": "thumbnail.jpg",
                "notifySubscribers": False,
                "gate3Approved": True,
            },
            base_dir=self.root,
            now=datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc),
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def execute(self, video=None, request=None, **kwargs):
        video = video or self.video
        request = request or FakeRequest([(None, {"id": "abc_DEF-123", "status": {}})])
        service = FakeService(request)
        calls = {"credentials": 0, "service": 0}

        def credentials_loader(_path):
            calls["credentials"] += 1
            return object()

        def service_factory(_credentials):
            calls["service"] += 1
            return service

        result = execute_publish(
            self.config_path,
            [video],
            allow_live_upload=True,
            secrets_dir=self.root / "secrets",
            credentials_loader=credentials_loader,
            service_factory=service_factory,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=lambda _seconds: None,
            **kwargs,
        )
        return result, service, request, calls

    def test_failed_upload_leaves_pending_attempt_marker(self):
        # The marker is persisted BEFORE the first byte is sent, so a crash
        # after YouTube accepts an insert still leaves a refuse-retry record.
        request = FakeRequest([FakeHttpError(400)])
        with self.assertRaises(UploadError):
            self.execute(request=request)
        saved = json.loads(
            publish_result_path(self.config_path).read_text(encoding="utf-8")
        )
        pending = saved["videos"]["video-001"]
        self.assertEqual(pending["attemptState"], "pending")
        self.assertIsNone(pending["videoId"])
        self.assertIsNone(pending["url"])
        self.assertEqual(len(pending["fileSha256"]), 64)
        # Handled failure releases the run lock; the marker stays on disk.
        self.assertFalse((self.root / "publish-result.lock").exists())

    def test_existing_run_lock_refuses_before_credentials(self):
        lock = self.root / "publish-result.lock"
        lock.write_text("pid=999999 acquiredAt=stale\n", encoding="utf-8")
        with self.assertRaises(UploadError) as caught:
            self.execute()
        self.assertIn("run lock already exists", str(caught.exception))
        self.assertTrue(lock.exists())
        self.assertFalse(publish_result_path(self.config_path).exists())

    def test_execute_uploads_private_and_writes_actual_url_without_claiming_later_stages(self):
        request = FakeRequest(
            [(None, {"id": "abc_DEF-123", "status": {"uploadStatus": "uploaded"}})]
        )
        result, service, _request, calls = self.execute(request=request)

        self.assertEqual(calls, {"credentials": 1, "service": 1})
        self.assertEqual(result["videos"]["video-001"]["videoId"], "abc_DEF-123")
        self.assertEqual(
            result["videos"]["video-001"]["url"],
            "https://www.youtube.com/watch?v=abc_DEF-123",
        )
        record = result["videos"]["video-001"]
        self.assertEqual(record["privacyAtUpload"], "private")
        self.assertIsNone(record["publishedAt"])
        self.assertEqual(record["processingStatus"], "pending")
        self.assertFalse(record["thumbnailApplied"])
        self.assertFalse(record["captionsUploaded"])
        self.assertEqual(record["fileSize"], len(b"offline test video"))
        self.assertEqual(len(record["fileSha256"]), 64)
        self.assertEqual(
            service.fake_videos.insert_calls[0]["body"]["status"]["privacyStatus"],
            "private",
        )
        saved = json.loads(publish_result_path(self.config_path).read_text(encoding="utf-8"))
        self.assertEqual(saved, result)
        self.assertNotIn("token", json.dumps(saved).lower())

    def test_execution_refuses_without_explicit_authorization_before_factories(self):
        credentials = unittest.mock.Mock()
        service = unittest.mock.Mock()
        with self.assertRaises(UploadError):
            execute_publish(
                self.config_path,
                [self.video],
                allow_live_upload=False,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
                service_factory=service,
            )
        credentials.assert_not_called()
        service.assert_not_called()
        self.assertFalse(publish_result_path(self.config_path).exists())

    def test_gate3_and_private_only_are_enforced_before_api_factories(self):
        for changed in (
            VideoConfig(**{**self.video.__dict__, "gate3_approved": False}),
            VideoConfig(**{**self.video.__dict__, "privacy_status": "public"}),
        ):
            with self.subTest(changed=changed):
                credentials = unittest.mock.Mock()
                with self.assertRaises(UploadError):
                    execute_publish(
                        self.config_path,
                        [changed],
                        allow_live_upload=True,
                        secrets_dir=self.root / "secrets",
                        credentials_loader=credentials,
                    )
                credentials.assert_not_called()

    def test_duplicate_ids_are_refused_before_credentials_or_upload(self):
        credentials = unittest.mock.Mock()
        with self.assertRaises(UploadError):
            execute_publish(
                self.config_path,
                [self.video, self.video],
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
            )
        credentials.assert_not_called()

    def test_default_execution_refuses_missing_token_before_service_creation(self):
        service_factory = unittest.mock.Mock()
        with self.assertRaises(AuthError):
            execute_publish(
                self.config_path,
                [self.video],
                allow_live_upload=True,
                secrets_dir=self.root / "missing-secrets",
                service_factory=service_factory,
            )
        service_factory.assert_not_called()

    def test_existing_result_file_refuses_before_credentials_or_upload(self):
        publish_result_path(self.config_path).write_text(
            json.dumps({"videos": {"video-001": {"videoId": "old-id"}}}),
            encoding="utf-8",
        )
        credentials = unittest.mock.Mock()
        service = unittest.mock.Mock()
        with self.assertRaises(UploadError) as caught:
            execute_publish(
                self.config_path,
                [self.video],
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
                service_factory=service,
            )
        self.assertIn("already exists", str(caught.exception))
        credentials.assert_not_called()
        service.assert_not_called()

    def test_unreadable_result_file_is_refused_even_with_force_new(self):
        publish_result_path(self.config_path).write_text("not json", encoding="utf-8")
        with self.assertRaises(UploadError):
            execute_publish(
                self.config_path,
                [self.video],
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                force_new=True,
                credentials_loader=unittest.mock.Mock(),
            )

    def test_failed_insert_without_session_uri_is_not_retried(self):
        request = FakeRequest([FakeHttpError(503)], resumable_uri=None)
        sleeps = []
        with self.assertRaises(UploadError):
            upload_private_video(
                FakeService(request),
                self.video,
                allow_live_upload=True,
                media_factory=lambda *_args, **_kwargs: object(),
                sleep=sleeps.append,
                max_attempts=3,
            )
        self.assertEqual(request.calls, 1)
        self.assertEqual(sleeps, [])

    def test_transient_error_with_session_retries_with_backoff_then_returns_id(self):
        request = FakeRequest(
            [FakeHttpError(503), (None, {"id": "retry_ID-1", "status": {}})]
        )
        sleeps = []
        upload = upload_private_video(
            FakeService(request),
            self.video,
            allow_live_upload=True,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=sleeps.append,
            max_attempts=1,
        )
        self.assertEqual(upload["videoId"], "retry_ID-1")
        self.assertEqual(request.calls, 2)
        self.assertEqual(sleeps, [1.0])

    def test_retries_are_bounded_and_nontransient_errors_are_not_retried(self):
        request = FakeRequest([FakeHttpError(500)] * 5)
        with self.assertRaises(UploadError):
            upload_private_video(
                FakeService(request),
                self.video,
                allow_live_upload=True,
                media_factory=lambda *_args, **_kwargs: object(),
                sleep=lambda _seconds: None,
                max_attempts=1,
            )
        self.assertEqual(request.calls, 2)

        request = FakeRequest([FakeHttpError(400), (None, {"id": "should-not-use"})])
        with self.assertRaises(UploadError):
            upload_private_video(
                FakeService(request),
                self.video,
                allow_live_upload=True,
                media_factory=lambda *_args, **_kwargs: object(),
                sleep=lambda _seconds: None,
            )
        self.assertEqual(request.calls, 1)

    def test_invalid_video_id_is_not_recorded_as_a_success(self):
        request = FakeRequest([(None, {"id": "bad id/with/slashes"})])
        with self.assertRaises(UploadError):
            upload_private_video(
                FakeService(request),
                self.video,
                allow_live_upload=True,
                media_factory=lambda *_args, **_kwargs: object(),
            )
        self.assertFalse(publish_result_path(self.config_path).exists())

    def test_missing_saved_token_refuses_before_google_import_or_consent(self):
        with self.assertRaises(AuthError) as caught:
            load_or_consent(self.root / "missing-secrets", allow_consent=False)
        self.assertIn("saved token not found", str(caught.exception))

    def test_cli_requires_both_flags_and_never_calls_executor_without_them(self):
        config = self.root / "publish-config.json"
        raw = {
            "id": self.video.id,
            "file": "video.mp4",
            "title": self.video.title,
            "descriptionFile": "description.txt",
            "tags": ["test"],
            "categoryId": "27",
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
            "thumbnailFile": "thumbnail.jpg",
            "gate3Approved": True,
        }
        config.write_text(json.dumps(raw), encoding="utf-8")
        for flags in (["--execute"], ["--allow-live-upload"], []):
            with self.subTest(flags=flags), patch(
                "tools.youtube.publish_video.execute_publish"
            ) as executor:
                stderr = io.StringIO()
                with redirect_stderr(stderr):
                    code = publish_main(["--config", str(config), *flags])
                self.assertEqual(code, 2)
                executor.assert_not_called()
                self.assertIn("both --execute and --allow-live-upload", stderr.getvalue())

    def test_cli_passes_both_flags_to_executor_and_prints_actual_url(self):
        config = self.root / "publish-config.json"
        raw = {
            "id": self.video.id,
            "file": "video.mp4",
            "title": self.video.title,
            "descriptionFile": "description.txt",
            "tags": ["test"],
            "categoryId": "27",
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
            "thumbnailFile": "thumbnail.jpg",
            "gate3Approved": True,
        }
        config.write_text(json.dumps(raw), encoding="utf-8")
        result = {
            "videos": {
                self.video.id: {
                    "videoId": "cli_ID-1",
                    "url": "https://www.youtube.com/watch?v=cli_ID-1",
                    "privacyAtUpload": "private",
                    "processingStatus": "pending",
                    "thumbnailApplied": False,
                }
            }
        }
        stdout = io.StringIO()
        with patch("tools.youtube.publish_video.execute_publish", return_value=result) as executor:
            with redirect_stdout(stdout):
                code = publish_main(
                    [
                        "--config",
                        str(config),
                        "--execute",
                        "--allow-live-upload",
                        "--secrets-dir",
                        str(self.root / "secrets"),
                        "--base-dir",
                        str(self.root),
                    ]
                )
        self.assertEqual(code, 0)
        self.assertTrue(executor.call_args.kwargs["allow_live_upload"])
        self.assertEqual(executor.call_args.args[0], config.resolve())
        self.assertIn("https://www.youtube.com/watch?v=cli_ID-1", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
