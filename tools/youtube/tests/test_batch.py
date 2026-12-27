import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock, patch

from tools.youtube.config import load_publish_config
from tools.youtube.publish_video import main as publish_main
from tools.youtube.upload import (
    BatchUploadError,
    UploadError,
    execute_publish_batch,
    publish_result_path,
)


class FakeHttpError(Exception):
    def __init__(self, status):
        super().__init__(f"fake HTTP {status}")
        self.resp = type("Response", (), {"status": status})()


class FakeRequest:
    def __init__(self, outcome):
        self.outcome = outcome
        self.resumable_uri = "https://upload.invalid/session"
        self.calls = 0

    def next_chunk(self):
        self.calls += 1
        if isinstance(self.outcome, BaseException):
            raise self.outcome
        return None, self.outcome


class FakeVideos:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.insert_calls = []

    def insert(self, **kwargs):
        self.insert_calls.append(kwargs)
        if not self.outcomes:
            raise AssertionError("fake service received an unexpected insert")
        return FakeRequest(self.outcomes.pop(0))


class FakeService:
    def __init__(self, outcomes):
        self.fake_videos = FakeVideos(outcomes)

    def videos(self):
        return self.fake_videos


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.now = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
        self.long_package = self.write_package("long", "long-001")
        self.short_package = self.write_package("short", "short-001")

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_package(self, folder, video_id, **overrides):
        package = self.root / folder
        package.mkdir()
        (package / "video.mp4").write_bytes((video_id + " video").encode())
        (package / "description.txt").write_text("Offline description", encoding="utf-8")
        (package / "thumbnail.jpg").write_bytes(b"offline thumbnail")
        raw = {
            "id": video_id,
            "kind": "short" if folder == "short" else "long",
            "file": str(package / "video.mp4"),
            "title": video_id + " private test",
            "descriptionFile": str(package / "description.txt"),
            "tags": ["offline-test"],
            "categoryId": "27",
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
            "thumbnailFile": str(package / "thumbnail.jpg"),
            "notifySubscribers": False,
            "gate3Approved": True,
        }
        raw.update(overrides)
        config = package / "publish-config.json"
        config.write_text(json.dumps(raw), encoding="utf-8")
        return config

    def packages(self):
        return [
            (
                path.resolve(),
                load_publish_config(path, base_dir=self.root, now=self.now),
            )
            for path in (self.long_package, self.short_package)
        ]

    def execute(self, packages=None, outcomes=None):
        packages = packages or self.packages()
        outcomes = outcomes or [
            {"id": "long_YouTube-1", "status": {}},
            {"id": "short_YouTube-1", "status": {}},
        ]
        service = FakeService(outcomes)
        credentials = Mock(return_value=object())
        service_factory = Mock(return_value=service)
        result = execute_publish_batch(
            packages,
            allow_live_upload=True,
            secrets_dir=self.root / "secrets",
            credentials_loader=credentials,
            service_factory=service_factory,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=lambda _seconds: None,
        )
        return result, service, credentials, service_factory

    def test_multiple_configs_upload_sequentially_with_one_service_and_isolated_results(self):
        packages = self.packages()
        result, service, credentials, service_factory = self.execute(packages)

        credentials.assert_called_once()
        service_factory.assert_called_once()
        self.assertEqual(len(service.fake_videos.insert_calls), 2)
        self.assertEqual(
            [call["body"]["snippet"]["title"] for call in service.fake_videos.insert_calls],
            ["long-001 private test", "short-001 private test"],
        )
        self.assertEqual(
            [call["body"]["status"]["privacyStatus"] for call in service.fake_videos.insert_calls],
            ["private", "private"],
        )
        long_result_path = publish_result_path(self.long_package)
        short_result_path = publish_result_path(self.short_package)
        self.assertNotEqual(long_result_path, short_result_path)
        self.assertEqual(
            json.loads(long_result_path.read_text(encoding="utf-8")),
            result[self.long_package.resolve()],
        )
        self.assertEqual(
            json.loads(short_result_path.read_text(encoding="utf-8")),
            result[self.short_package.resolve()],
        )
        self.assertEqual(
            result[self.long_package.resolve()]["videos"]["long-001"]["videoId"],
            "long_YouTube-1",
        )
        self.assertEqual(
            result[self.short_package.resolve()]["videos"]["short-001"]["videoId"],
            "short_YouTube-1",
        )

    def test_bad_later_package_preflights_before_credentials_or_upload(self):
        packages = self.packages()
        second_config, second_videos = packages[1]
        bad_video = type(second_videos[0])(
            **{**second_videos[0].__dict__, "gate3_approved": False}
        )
        packages[1] = (second_config, [bad_video])
        credentials = Mock(return_value=object())
        service_factory = Mock()

        with self.assertRaises(UploadError):
            execute_publish_batch(
                packages,
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
                service_factory=service_factory,
                media_factory=lambda *_args, **_kwargs: object(),
            )
        credentials.assert_not_called()
        service_factory.assert_not_called()
        self.assertFalse(publish_result_path(self.long_package).exists())
        self.assertFalse(publish_result_path(self.short_package).exists())

    def test_duplicate_ids_across_configs_are_refused_before_factories(self):
        packages = self.packages()
        second_config, second_videos = packages[1]
        duplicate = type(second_videos[0])(
            **{**second_videos[0].__dict__, "id": "long-001"}
        )
        packages[1] = (second_config, [duplicate])
        credentials = Mock()
        service_factory = Mock()
        with self.assertRaises(UploadError) as caught:
            execute_publish_batch(
                packages,
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
                service_factory=service_factory,
            )
        self.assertIn("duplicate", str(caught.exception).lower())
        credentials.assert_not_called()
        service_factory.assert_not_called()

    def test_existing_result_in_later_config_prevents_any_upload(self):
        packages = self.packages()
        publish_result_path(self.short_package).write_text(
            json.dumps({"videos": {"short-001": {"videoId": "old-id"}}}),
            encoding="utf-8",
        )
        credentials = Mock()
        service_factory = Mock()
        with self.assertRaises(UploadError):
            execute_publish_batch(
                packages,
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                credentials_loader=credentials,
                service_factory=service_factory,
            )
        credentials.assert_not_called()
        service_factory.assert_not_called()
        self.assertFalse(publish_result_path(self.long_package).exists())

    def test_partial_failure_keeps_earlier_result_and_identifies_failed_config(self):
        packages = self.packages()
        service = FakeService(
            [
                {"id": "long_YouTube-1", "status": {}},
                FakeHttpError(400),
            ]
        )
        with self.assertRaises(BatchUploadError) as caught:
            execute_publish_batch(
                packages,
                allow_live_upload=True,
                secrets_dir=self.root / "secrets",
                credentials_loader=lambda _path: object(),
                service_factory=lambda _credentials: service,
                media_factory=lambda *_args, **_kwargs: object(),
                sleep=lambda _seconds: None,
            )
        error = caught.exception
        self.assertEqual(error.config_path, self.short_package.resolve())
        self.assertTrue(publish_result_path(self.long_package).exists())
        # The failed package keeps only its pre-upload pending attempt marker
        # (no videoId): a blind retry is refused until Studio is checked, so
        # a crash after YouTube accepts an insert cannot cause a duplicate.
        short_result = json.loads(
            publish_result_path(self.short_package).read_text(encoding="utf-8")
        )
        pending = short_result["videos"]["short-001"]
        self.assertEqual(pending["attemptState"], "pending")
        self.assertIsNone(pending["videoId"])
        self.assertIn(
            "long-001", error.results[self.long_package.resolve()]["videos"]
        )
        self.assertEqual(
            error.results[self.short_package.resolve()]["videos"]["short-001"][
                "attemptState"
            ],
            "pending",
        )

    def test_cli_accepts_multiple_config_paths_and_zero_call_dry_run(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch("tools.youtube.publish_video.execute_publish") as single, patch(
            "tools.youtube.publish_video.execute_publish_batch"
        ) as batch, redirect_stdout(stdout), redirect_stderr(stderr):
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    str(self.short_package),
                    "--dry-run",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 0, stderr.getvalue())
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["apiCallsMade"], 0)
        self.assertEqual(payload["summary"]["configCount"], 2)
        self.assertEqual(payload["summary"]["videoCount"], 2)
        self.assertEqual(payload["summary"]["videosInsertCalls"], 2)
        single.assert_not_called()
        batch.assert_not_called()

    def test_cli_accepts_repeated_config_flags(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    "--config",
                    str(self.short_package),
                    "--dry-run",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue())["summary"]["configCount"], 2)

    def test_cli_refuses_invalid_later_config_before_any_executor(self):
        bad_config = self.write_package(
            "bad", "bad-001", gate3Approved=False
        )
        with patch("tools.youtube.publish_video.execute_publish") as single, patch(
            "tools.youtube.publish_video.execute_publish_batch"
        ) as batch, redirect_stderr(io.StringIO()) as stderr:
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    str(bad_config),
                    "--dry-run",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 2)
        self.assertIn("gate3Approved", stderr.getvalue())
        single.assert_not_called()
        batch.assert_not_called()

    def test_cli_refuses_cross_config_duplicate_ids_before_dry_run_output(self):
        duplicate_config = self.write_package("duplicate", "long-001")
        stdout = io.StringIO()
        with patch("tools.youtube.publish_video.execute_publish_batch") as batch, redirect_stdout(stdout), redirect_stderr(io.StringIO()) as stderr:
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    str(duplicate_config),
                    "--dry-run",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 2)
        self.assertIn("duplicate video id", stderr.getvalue())
        self.assertEqual(stdout.getvalue(), "")
        batch.assert_not_called()

    def test_cli_refuses_same_folder_result_collision(self):
        first = self.root / "same" / "first.json"
        second = self.root / "same" / "second.json"
        first.parent.mkdir()
        for path, video_id in ((first, "same-1"), (second, "same-2")):
            path.write_text(
                json.dumps(
                    {
                        "id": video_id,
                        "file": str(self.long_package / "video.mp4"),
                        "title": video_id,
                        "descriptionFile": str(self.long_package / "description.txt"),
                        "tags": [],
                        "categoryId": "27",
                        "privacyStatus": "private",
                        "selfDeclaredMadeForKids": False,
                        "containsSyntheticMedia": False,
                        "thumbnailFile": str(self.long_package / "thumbnail.jpg"),
                        "gate3Approved": True,
                    }
                ),
                encoding="utf-8",
            )
        with redirect_stderr(io.StringIO()) as stderr:
            code = publish_main(
                [
                    "--config",
                    str(first),
                    str(second),
                    "--dry-run",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 2)
        self.assertIn("result file", stderr.getvalue())

    def test_cli_live_batch_prints_per_config_result_summary(self):
        packages = self.packages()
        results = {}
        for (config_path, videos), youtube_id in zip(
            packages, ("long_YouTube-1", "short_YouTube-1")
        ):
            results[config_path] = {
                "videos": {
                    videos[0].id: {
                        "videoId": youtube_id,
                        "url": "https://www.youtube.com/watch?v=" + youtube_id,
                        "privacyAtUpload": "private",
                        "processingStatus": "pending",
                        "thumbnailApplied": False,
                    }
                }
            }
        stdout = io.StringIO()
        with patch(
            "tools.youtube.publish_video.execute_publish_batch", return_value=results
        ) as batch, patch("tools.youtube.publish_video.execute_publish") as single, redirect_stdout(stdout):
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    str(self.short_package),
                    "--execute",
                    "--allow-live-upload",
                    "--secrets-dir",
                    str(self.root / "secrets"),
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 0)
        batch.assert_called_once()
        single.assert_not_called()
        self.assertTrue(batch.call_args.kwargs["allow_live_upload"])
        payload = json.loads(stdout.getvalue())
        self.assertTrue(payload["executed"])
        self.assertEqual(len(payload["resultFiles"]), 2)
        self.assertEqual(len(payload["videos"]), 2)

    def test_cli_batch_failure_reports_partial_per_config_state(self):
        packages = self.packages()
        long_path, long_videos = packages[0]
        short_path, _short_videos = packages[1]
        results = {
            long_path: {
                "videos": {
                    long_videos[0].id: {"videoId": "long_YouTube-1"}
                }
            },
            short_path: {"videos": {}},
        }
        error = BatchUploadError(
            short_path, results, UploadError("offline test failure")
        )
        stderr = io.StringIO()
        with patch(
            "tools.youtube.publish_video.execute_publish_batch", side_effect=error
        ), redirect_stderr(stderr):
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    str(self.short_package),
                    "--execute",
                    "--allow-live-upload",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 1)
        self.assertIn('"batchComplete": false', stderr.getvalue())
        self.assertIn('"failedConfig"', stderr.getvalue())
        self.assertIn('"recorded": true', stderr.getvalue())
        self.assertIn('"recorded": false', stderr.getvalue())
        self.assertIn("do not repeat successful uploads", stderr.getvalue())

    def test_cli_existing_result_hash_conflict_stops_before_batch_execution(self):
        publish_result_path(self.short_package).write_text(
            json.dumps(
                {"videos": {"short-001": {"fileSha256": "0" * 64}}}
            ),
            encoding="utf-8",
        )
        with patch(
            "tools.youtube.publish_video.execute_publish_batch"
        ) as batch, redirect_stderr(io.StringIO()) as stderr:
            code = publish_main(
                [
                    "--config",
                    str(self.long_package),
                    str(self.short_package),
                    "--dry-run",
                    "--base-dir",
                    str(self.root),
                ]
            )
        self.assertEqual(code, 2)
        self.assertIn("different file hash", stderr.getvalue())
        batch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
