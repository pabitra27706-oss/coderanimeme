"""Offline tests for the progress UI and the Drive-manifest bootstrap fetch.

No network, no Google client: urlopen and the YouTube service are fakes.
"""
import hashlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from tools.youtube import drive_validate
from tools.youtube.config import validate_video
from tools.youtube.drive_validate import ValidationError, fetch_manifest
from tools.youtube.pipeline import PipelineOptions, validate_options
from tools.youtube.progress import ProgressUI, format_bytes
from tools.youtube.upload import _chunk_bytes_sent, upload_private_video


class FakeRequest:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.resumable_uri = "https://upload.invalid/session"
        self.calls = 0

    def next_chunk(self):
        self.calls += 1
        return self.outcomes.pop(0)


class FakeVideos:
    def __init__(self, request):
        self.request = request

    def insert(self, **kwargs):
        return self.request


class FakeService:
    def __init__(self, request):
        self.fake_videos = FakeVideos(request)

    def videos(self):
        return self.fake_videos


def make_video(root: Path) -> "object":
    (root / "video.mp4").write_bytes(b"x" * 16)
    (root / "description.txt").write_text("Offline description", encoding="utf-8")
    (root / "thumbnail.jpg").write_bytes(b"offline thumbnail")
    return validate_video(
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
        base_dir=root,
        now=datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc),
    )


class FormatBytesTests(unittest.TestCase):
    def test_units(self):
        self.assertEqual(format_bytes(0), "0 B")
        self.assertEqual(format_bytes(512), "512 B")
        self.assertEqual(format_bytes(1024), "1.0 KB")
        self.assertEqual(format_bytes(1536), "1.5 KB")
        self.assertEqual(format_bytes(1024 * 1024), "1.0 MB")
        self.assertEqual(format_bytes(42_860_144), "40.9 MB")


class ProgressUITests(unittest.TestCase):
    def test_disabled_on_non_tty_stream(self):
        stream = io.StringIO()
        ui = ProgressUI(stream=stream)
        self.assertFalse(ui.enabled)
        ui.stage("Downloading")
        ui.bytes_bar("Downloading file.mp4", 5, 10)
        ui.done("Done")
        self.assertEqual(stream.getvalue(), "")

    def test_explicitly_disabled_never_writes(self):
        stream = io.StringIO()
        ui = ProgressUI(enabled=False, stream=stream, force=True)
        self.assertFalse(ui.enabled)
        ui.stage("Downloading")
        self.assertEqual(stream.getvalue(), "")

    def test_forced_ui_writes_stage_lines_and_completed_bar(self):
        stream = io.StringIO()
        ui = ProgressUI(stream=stream, force=True)
        ui.stage("Downloading package")
        ui.bytes_bar("Downloading video.mp4", 5, 10)
        ui.bytes_bar("Downloading video.mp4", 10, 10)
        ui.done("Drive package ready")
        out = stream.getvalue()
        self.assertIn("▶ Downloading package", out)
        self.assertIn("[", out)
        self.assertIn("50.0%", out)
        self.assertIn("100.0%", out)
        self.assertIn("✓ Drive package ready", out)

    def test_bar_throttles_repeat_renders_within_interval(self):
        stream = io.StringIO()
        now = [100.0]
        ui = ProgressUI(stream=stream, force=True, clock=lambda: now[0])
        ui.bar("Uploading video-001", 1, 100)
        first_len = len(stream.getvalue())
        ui.bar("Uploading video-001", 2, 100)  # same instant -> throttled
        self.assertEqual(len(stream.getvalue()), first_len)
        now[0] += 1.0
        ui.bar("Uploading video-001", 3, 100)
        self.assertGreater(len(stream.getvalue()), first_len)

    def test_fail_line(self):
        stream = io.StringIO()
        ui = ProgressUI(stream=stream, force=True)
        ui.fail("video-001 · uploaded", "boom")
        self.assertIn("✗ video-001 · uploaded: boom", stream.getvalue())

    def test_wait_disabled_delegates_to_sleeper(self):
        stream = io.StringIO()
        ui = ProgressUI(stream=stream)  # non-TTY string stream -> disabled
        slept = []
        ui.wait(2.5, "Processing video-001", sleeper=slept.append)
        self.assertEqual(slept, [2.5])
        self.assertEqual(stream.getvalue(), "")

    def test_wait_enabled_shows_spinner_countdown_and_clears(self):
        stream = io.StringIO()
        ui = ProgressUI(stream=stream, force=True)
        slept = []
        ui.wait(1.0, "Processing video-001", sleeper=slept.append)
        self.assertAlmostEqual(sum(slept), 1.0)
        self.assertTrue(all(s <= 0.2 for s in slept))
        out = stream.getvalue()
        self.assertIn("Processing video-001", out)
        self.assertIn("⠋", out)  # first spinner frame
        self.assertTrue(out.endswith("\r"))  # spinner line cleared at the end
        self.assertEqual(ui._last_key, "")

    def test_bytes_bar_shows_live_speed_and_eta(self):
        stream = io.StringIO()
        now = [0.0]
        ui = ProgressUI(stream=stream, force=True, clock=lambda: now[0])
        ui.bytes_bar("Downloading video.mp4", 0, 100_000_000)
        now[0] = 10.0
        ui.bytes_bar("Downloading video.mp4", 10_000_000, 100_000_000)
        out = stream.getvalue()
        # 10,000,000 bytes in 10 s -> 976.6 KB/s, ~90 s remaining
        self.assertIn("976.6 KB/s", out)
        self.assertIn("1m 30s left", out)


class ChunkBytesTests(unittest.TestCase):
    def test_int_byte_count(self):
        self.assertEqual(_chunk_bytes_sent(8, 16, 1), 8)

    def test_float_fraction(self):
        self.assertEqual(_chunk_bytes_sent(0.5, 16, 1), 8)

    def test_progress_object(self):
        class Status:
            def progress(self):
                return 0.25

        self.assertEqual(_chunk_bytes_sent(Status(), 16, 1), 4)

    def test_none_falls_back_to_chunk_estimate(self):
        from tools.youtube.upload import DEFAULT_CHUNK_SIZE

        self.assertEqual(_chunk_bytes_sent(None, 10**9, 2), 2 * DEFAULT_CHUNK_SIZE)

    def test_never_exceeds_file_size(self):
        self.assertEqual(_chunk_bytes_sent(999, 16, 1), 16)

    def test_chunk_size_is_256kib_multiple_and_fine_grained(self):
        from tools.youtube.upload import DEFAULT_CHUNK_SIZE

        self.assertEqual(DEFAULT_CHUNK_SIZE % (256 * 1024), 0)
        self.assertLessEqual(DEFAULT_CHUNK_SIZE, 2 * 1024 * 1024)


class UploadProgressTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.video = make_video(self.root)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_on_progress_reports_bytes_and_finishes_at_file_size(self):
        request = FakeRequest([(8, None), (16, {"id": "abcDEF12345", "status": {}})])
        seen = []
        upload = upload_private_video(
            FakeService(request),
            self.video,
            allow_live_upload=True,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=lambda _s: None,
            on_progress=lambda done, total: seen.append((done, total)),
        )
        self.assertEqual(upload["videoId"], "abcDEF12345")
        self.assertEqual(seen, [(8, 16), (16, 16)])

    def test_broken_progress_callback_never_breaks_upload(self):
        request = FakeRequest([(16, {"id": "abcDEF12345", "status": {}})])

        def boom(done, total):
            raise RuntimeError("display exploded")

        upload = upload_private_video(
            FakeService(request),
            self.video,
            allow_live_upload=True,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=lambda _s: None,
            on_progress=boom,
        )
        self.assertEqual(upload["videoId"], "abcDEF12345")


def manifest_bytes() -> bytes:
    def entry(drive_id: str, path: str, content: bytes) -> dict:
        return {
            "driveId": drive_id,
            "path": path,
            "size": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }

    return json.dumps(
        {
            "files": [
                entry("fileID123", "video.mp4", b"pinned file"),
                entry("configID123", "publish-config.json", b"{}"),
            ],
            "configs": ["publish-config.json"],
        }
    ).encode("utf-8")


class FetchManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_valid_manifest_installs_as_drive_manifest_json(self):
        payload = manifest_bytes()
        with mock.patch.object(
            drive_validate, "urlopen", return_value=io.BytesIO(payload)
        ):
            installed = fetch_manifest("manifestID123", self.root)
        self.assertEqual(installed, self.root / "drive-manifest.json")
        self.assertEqual(installed.read_bytes(), payload)

    def test_invalid_manifest_is_refused_and_nothing_installed(self):
        with mock.patch.object(
            drive_validate, "urlopen", return_value=io.BytesIO(b"{\"nope\": 1}")
        ):
            with self.assertRaises(ValidationError):
                fetch_manifest("manifestID123", self.root)
        self.assertFalse((self.root / "drive-manifest.json").exists())

    def test_bad_drive_id_refused_before_any_network(self):
        with mock.patch.object(drive_validate, "urlopen") as opener:
            with self.assertRaises(ValidationError):
                fetch_manifest("../etc/passwd", self.root)
        opener.assert_not_called()


class PipelineOptionsProgressTests(unittest.TestCase):
    def base_options(self, **overrides):
        values = {
            "config_paths": (Path("publish-config.json"),),
            "gate3_approved": True,
        }
        values.update(overrides)
        return PipelineOptions(**values)

    def test_drive_manifest_id_requires_package_dir(self):
        errors = validate_options(
            self.base_options(drive_manifest_id="manifestID123")
        )
        self.assertTrue(
            any("--package-dir is required with --drive-manifest-id" in e for e in errors),
            errors,
        )

    def test_drive_manifest_id_and_local_manifest_are_mutually_exclusive(self):
        errors = validate_options(
            self.base_options(
                drive_manifest_id="manifestID123",
                drive_manifest=Path("drive-manifest.json"),
                package_dir=Path("pkg"),
            )
        )
        self.assertTrue(any("not both" in e for e in errors), errors)

    def test_valid_manifest_id_options_pass(self):
        errors = validate_options(
            self.base_options(
                drive_manifest_id="manifestID123",
                package_dir=Path("pkg"),
            )
        )
        self.assertEqual(errors, [])

    def test_progress_must_be_bool(self):
        errors = validate_options(self.base_options(progress="yes"))  # type: ignore[arg-type]
        self.assertTrue(any("progress must be boolean" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
