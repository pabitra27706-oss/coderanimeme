import hashlib
import io
import json
import struct
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from tools.youtube.auth import AuthError
from tools.youtube.config import load_publish_config
from tools.youtube.finish import (
    FinishError,
    dry_run_finish,
    execute_finish,
    main as finish_main,
    prepare_finish,
)


VIDEO_ID = "d6IF_1HrPJc"
URL = f"https://www.youtube.com/watch?v={VIDEO_ID}"


def png_chunk(kind, data):
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def make_png(width, height):
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    row = b"\x00" + (b"\x00\x00\x00" * width)
    pixels = zlib.compress(row * height)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", pixels)
        + png_chunk(b"IEND", b"")
    )


VALID_THUMBNAIL = make_png(1280, 720)


class FakeHttpError(Exception):
    def __init__(self, status):
        super().__init__(f"fake HTTP {status}")
        self.resp = type("Response", (), {"status": status})()


class FakeRequest:
    def __init__(self, outcomes):
        self.outcomes = outcomes

    def execute(self):
        if not self.outcomes:
            raise AssertionError("fake request received an unexpected extra call")
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome


class FakeVideos:
    def __init__(self, outcomes):
        self.outcomes = outcomes
        self.list_calls = []

    def list(self, **kwargs):
        self.list_calls.append(kwargs)
        return FakeRequest(self.outcomes)


class FakeThumbnails:
    def __init__(self, outcomes):
        self.outcomes = outcomes
        self.set_calls = []

    def set(self, **kwargs):
        self.set_calls.append(kwargs)
        return FakeRequest(self.outcomes)


class FakeService:
    def __init__(self, video_outcomes, thumbnail_outcomes=None):
        self.video_resource = FakeVideos(video_outcomes)
        self.thumbnail_resource = FakeThumbnails(thumbnail_outcomes or [])

    def videos(self):
        return self.video_resource

    def thumbnails(self):
        return self.thumbnail_resource


def video_response(
    status="succeeded",
    *,
    privacy="private",
    custom=False,
    upload="processed",
    reason=None,
):
    processing = {"processingStatus": status}
    if status == "processing":
        processing["processingProgress"] = {"partsProcessed": 1, "partsTotal": 2}
    if reason is not None:
        processing["processingFailureReason"] = reason
    return {
        "items": [
            {
                "id": VIDEO_ID,
                "processingDetails": processing,
                "status": {"uploadStatus": upload, "privacyStatus": privacy},
                "contentDetails": {"hasCustomThumbnail": custom},
            }
        ]
    }


class FinishTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.video_bytes = b"offline video for finishing"
        (self.root / "video.mp4").write_bytes(self.video_bytes)
        (self.root / "description.txt").write_text("Offline description", encoding="utf-8")
        (self.root / "thumbnail.png").write_bytes(VALID_THUMBNAIL)
        self.config_path = self.root / "publish-config.json"
        self.config_path.write_text(
            json.dumps(
                {
                    "id": "api-test",
                    "kind": "long",
                    "file": "video.mp4",
                    "title": "Offline private finish test",
                    "descriptionFile": "description.txt",
                    "tags": ["test"],
                    "categoryId": "27",
                    "privacyStatus": "private",
                    "selfDeclaredMadeForKids": False,
                    "containsSyntheticMedia": False,
                    "thumbnailFile": "thumbnail.png",
                    "gate3Approved": True,
                }
            ),
            encoding="utf-8",
        )
        self.video = load_publish_config(
            self.config_path, base_dir=self.root, force_new=True
        )[0]
        self.result_path = self.root / "publish-result.json"
        self.write_result()

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_result(self, **overrides):
        record = {
            "id": "api-test",
            "videoId": VIDEO_ID,
            "url": URL,
            "privacyAtUpload": "private",
            "publishedAt": None,
            "fileSha256": hashlib.sha256(self.video_bytes).hexdigest(),
            "fileSize": len(self.video_bytes),
            "processingStatus": "pending",
            "thumbnailApplied": False,
            "captionsUploaded": False,
        }
        record.update(overrides)
        self.result_path.write_text(
            json.dumps({"videos": {"api-test": record}}), encoding="utf-8"
        )

    def prepare(self):
        return prepare_finish(self.config_path, VIDEO_ID, base_dir=self.root)

    def execute(self, context, service, *, apply_thumbnail=False, **kwargs):
        sleep = kwargs.pop("sleep", lambda _seconds: None)
        return execute_finish(
            context,
            allow_live_finish=True,
            apply_thumbnail=apply_thumbnail,
            secrets_dir=self.root / "secrets",
            credentials_loader=lambda _path: object(),
            service_factory=lambda _credentials: service,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=sleep,
            max_polls=kwargs.pop("max_polls", 3),
            poll_interval=kwargs.pop("poll_interval", 0),
            max_attempts=kwargs.pop("max_attempts", 1),
            **kwargs,
        )

    def test_dry_run_is_zero_call_and_preserves_result(self):
        context = self.prepare()
        before = self.result_path.read_bytes()
        with patch("tools.youtube.finish._default_credentials_loader") as credentials, patch(
            "tools.youtube.finish._default_service_factory"
        ) as service:
            payload = dry_run_finish(
                context, apply_thumbnail=True, max_polls=3, poll_interval=0
            )
        self.assertEqual(payload["dryRun"], True)
        self.assertEqual(payload["apiCallsMade"], 0)
        self.assertEqual(payload["videoId"], VIDEO_ID)
        self.assertEqual(payload["thumbnail"]["units"], 50)
        self.assertEqual(payload["thumbnail"]["width"], 1280)
        self.assertEqual(payload["thumbnail"]["height"], 720)
        credentials.assert_not_called()
        service.assert_not_called()
        self.assertEqual(self.result_path.read_bytes(), before)

    def test_cli_dry_run_and_live_flag_refusal(self):
        stdout = io.StringIO()
        with patch("tools.youtube.finish._default_credentials_loader") as credentials:
            with redirect_stdout(stdout):
                code = finish_main(
                    [
                        "--config",
                        str(self.config_path),
                        "--video-id",
                        VIDEO_ID,
                        "--base-dir",
                        str(self.root),
                        "--dry-run",
                        "--apply-thumbnail",
                    ]
                )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue())["apiCallsMade"], 0)
        credentials.assert_not_called()

        for flags in ([], ["--execute"], ["--allow-live-finish"]):
            with self.subTest(flags=flags), patch("tools.youtube.finish.prepare_finish") as prepare:
                stderr = io.StringIO()
                with redirect_stderr(stderr):
                    code = finish_main(
                        [
                            "--config",
                            str(self.config_path),
                            "--video-id",
                            VIDEO_ID,
                            *flags,
                        ]
                    )
                self.assertEqual(code, 2)
                prepare.assert_not_called()
                self.assertIn("both --execute and --allow-live-finish", stderr.getvalue())

        # --dry-run combined with live flags is refused outright (no prepare).
        with patch("tools.youtube.finish.prepare_finish") as prepare:
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = finish_main(
                    [
                        "--config",
                        str(self.config_path),
                        "--video-id",
                        VIDEO_ID,
                        "--dry-run",
                        "--execute",
                        "--allow-live-finish",
                    ]
                )
            self.assertEqual(code, 2)
            prepare.assert_not_called()
            self.assertIn("cannot be combined", stderr.getvalue())

    def test_processing_success_without_thumbnail_does_not_call_thumbnails(self):
        service = FakeService([video_response("processing"), video_response("succeeded")])
        context = self.prepare()
        summary = self.execute(context, service)
        self.assertEqual(summary["processingStatus"], "succeeded")
        self.assertFalse(summary["thumbnailApplied"])
        self.assertEqual(summary["videosListCalls"], 2)
        self.assertEqual(summary["thumbnailsSetCalls"], 0)
        self.assertEqual(service.thumbnail_resource.set_calls, [])
        record = json.loads(self.result_path.read_text(encoding="utf-8"))["videos"]["api-test"]
        self.assertEqual(record["processingStatus"], "succeeded")
        self.assertFalse(record["thumbnailApplied"])
        self.assertIsNone(record["publishedAt"])
        self.assertEqual(record["url"], URL)

    def test_processing_timeout_saves_last_state(self):
        service = FakeService([video_response("processing")])
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, max_polls=1)
        self.assertEqual(len(service.video_resource.list_calls), 1)
        record = json.loads(self.result_path.read_text(encoding="utf-8"))["videos"]["api-test"]
        self.assertEqual(record["processingStatus"], "processing")

    def test_failed_processing_is_saved_and_thumbnail_is_not_called(self):
        service = FakeService(
            [video_response("failed", upload="processed", reason="transcodeFailed")]
        )
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True)
        self.assertEqual(service.thumbnail_resource.set_calls, [])
        record = json.loads(self.result_path.read_text(encoding="utf-8"))["videos"]["api-test"]
        self.assertEqual(record["processingStatus"], "failed")
        self.assertEqual(record["processingFailureReason"], "transcodeFailed")

    def test_thumbnail_waits_for_success_sets_once_and_verifies(self):
        service = FakeService(
            [
                video_response("processing"),
                video_response("succeeded", custom=False),
                video_response("succeeded", custom=True),
            ],
            thumbnail_outcomes=[{}],
        )
        context = self.prepare()
        summary = self.execute(context, service, apply_thumbnail=True)
        self.assertTrue(summary["thumbnailApplied"])
        self.assertEqual(summary["videosListCalls"], 3)
        self.assertEqual(summary["thumbnailsSetCalls"], 1)
        self.assertEqual(
            service.thumbnail_resource.set_calls[0]["videoId"], VIDEO_ID
        )
        record = json.loads(self.result_path.read_text(encoding="utf-8"))["videos"]["api-test"]
        self.assertTrue(record["thumbnailApplied"])
        self.assertTrue(record["hasCustomThumbnail"])
        self.assertIsNone(record["publishedAt"])

    def test_thumbnail_is_refused_while_processing(self):
        service = FakeService([video_response("processing")])
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True, max_polls=1)
        self.assertEqual(service.thumbnail_resource.set_calls, [])

    def test_existing_thumbnail_is_not_replaced_without_review(self):
        service = FakeService([video_response("succeeded", custom=True)])
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True)
        self.assertEqual(service.thumbnail_resource.set_calls, [])

    def test_unverified_thumbnail_is_not_claimed_as_applied(self):
        service = FakeService(
            [
                video_response("succeeded", custom=False),
                video_response("succeeded", custom=False),
            ],
            thumbnail_outcomes=[{}],
        )
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True)
        self.assertEqual(len(service.thumbnail_resource.set_calls), 1)
        record = json.loads(self.result_path.read_text(encoding="utf-8"))["videos"]["api-test"]
        self.assertFalse(record["thumbnailApplied"])
        self.assertFalse(record["hasCustomThumbnail"])

    def test_transient_read_retry_and_nontransient_refusal(self):
        sleeps = []
        service = FakeService([FakeHttpError(503), video_response("succeeded")])
        context = self.prepare()
        summary = self.execute(context, service, sleep=sleeps.append, max_polls=1)
        self.assertEqual(summary["processingStatus"], "succeeded")
        self.assertEqual(len(service.video_resource.list_calls), 2)
        self.assertEqual(sleeps, [1])

        service = FakeService([FakeHttpError(400), video_response("succeeded")])
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, max_polls=1)
        self.assertEqual(len(service.video_resource.list_calls), 1)

    def test_result_hash_mismatch_and_missing_result_are_refused(self):
        self.write_result(fileSha256="0" * 64)
        with self.assertRaises(FinishError):
            self.prepare()
        self.result_path.unlink()
        with self.assertRaises(FinishError):
            self.prepare()

    def test_wrong_thumbnail_dimensions_are_refused_before_api(self):
        (self.root / "thumbnail.png").write_bytes(make_png(640, 360))
        context = self.prepare()
        service = FakeService([video_response("succeeded")])
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True)
        self.assertEqual(service.video_resource.list_calls, [])
        self.assertEqual(service.thumbnail_resource.set_calls, [])

    def test_public_current_privacy_is_refused_before_thumbnail(self):
        service = FakeService([video_response("succeeded", privacy="public")])
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True)
        self.assertEqual(service.thumbnail_resource.set_calls, [])

    def test_missing_saved_token_refuses_before_service_creation(self):
        context = self.prepare()
        service_factory = Mock()
        with self.assertRaises(AuthError):
            execute_finish(
                context,
                allow_live_finish=True,
                secrets_dir=self.root / "missing-secrets",
                service_factory=service_factory,
            )
        service_factory.assert_not_called()

    def test_malformed_processing_enum_is_a_safe_finish_error(self):
        response = video_response("succeeded")
        response["items"][0]["processingDetails"]["processingStatus"] = []
        service = FakeService([response])
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service)
        self.assertEqual(service.thumbnail_resource.set_calls, [])

    def test_direct_execution_requires_explicit_finish_authorization(self):
        context = self.prepare()
        credentials = Mock()
        service = Mock()
        with self.assertRaises(FinishError):
            execute_finish(
                context,
                allow_live_finish=False,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
                service_factory=service,
            )
        credentials.assert_not_called()
        service.assert_not_called()

    def test_thumbnail_request_failure_is_not_blind_retried(self):
        service = FakeService(
            [video_response("succeeded", custom=False)],
            thumbnail_outcomes=[FakeHttpError(503)],
        )
        context = self.prepare()
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True, max_attempts=3)
        self.assertEqual(len(service.thumbnail_resource.set_calls), 1)
        self.assertEqual(len(service.video_resource.list_calls), 1)
        record = json.loads(self.result_path.read_text(encoding="utf-8"))["videos"]["api-test"]
        self.assertFalse(record["thumbnailApplied"])
        self.assertIn("thumbnailSetAttemptedAt", record)

    def test_saved_thumbnail_claim_cannot_be_reapplied(self):
        self.write_result(thumbnailApplied=True)
        context = self.prepare()
        service = FakeService([video_response("succeeded", custom=False)])
        with self.assertRaises(FinishError):
            self.execute(context, service, apply_thumbnail=True)
        self.assertEqual(service.thumbnail_resource.set_calls, [])

    def test_dry_run_validates_retry_options(self):
        with self.assertRaises(ValueError):
            dry_run_finish(self.prepare(), max_attempts=-1)

    def test_cli_passes_live_flags_to_finish_executor(self):
        summary = {
            "executed": True,
            "videoId": VIDEO_ID,
            "url": URL,
            "processingStatus": "succeeded",
            "thumbnailApplied": True,
            "resultFile": str(self.result_path),
        }
        stdout = io.StringIO()
        with patch("tools.youtube.finish.execute_finish", return_value=summary) as execute:
            with redirect_stdout(stdout):
                code = finish_main(
                    [
                        "--config",
                        str(self.config_path),
                        "--video-id",
                        VIDEO_ID,
                        "--base-dir",
                        str(self.root),
                        "--secrets-dir",
                        str(self.root / "secrets"),
                        "--execute",
                        "--allow-live-finish",
                        "--apply-thumbnail",
                    ]
                )
        self.assertEqual(code, 0)
        self.assertTrue(execute.call_args.kwargs["allow_live_finish"])
        self.assertTrue(execute.call_args.kwargs["apply_thumbnail"])
        self.assertIn(URL, stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
