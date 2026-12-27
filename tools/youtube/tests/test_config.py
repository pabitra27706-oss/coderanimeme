import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

from tools.youtube.config import (
    ConfigValidationError,
    build_insert_request,
    dry_run_payload,
    load_publish_config,
)
from tools.youtube.publish_video import main as publish_main


class PublishConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "video.mp4").write_bytes(b"test video bytes")
        (self.root / "description.txt").write_text(
            "Approved description\nwith chapters", encoding="utf-8"
        )
        (self.root / "thumbnail.jpg").write_bytes(b"jpeg test bytes")
        self.now = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self.temp_dir.cleanup()

    def valid_video(self, **overrides):
        value = {
            "id": "video-001",
            "kind": "long",
            "file": "video.mp4",
            "title": "A valid tutorial",
            "descriptionFile": "description.txt",
            "tags": ["python", "turtle"],
            "categoryId": "27",
            "privacyStatus": "private",
            "publishAt": None,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
            "thumbnailFile": "thumbnail.jpg",
            "captionsFile": None,
            "playlistId": None,
            "notifySubscribers": False,
            "gate3Approved": True,
        }
        value.update(overrides)
        return value

    def write_config(self, value, name="publish-config.json"):
        path = self.root / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def load(self, value, **kwargs):
        path = self.write_config(value)
        return load_publish_config(
            path, base_dir=self.root, now=self.now, **kwargs
        )

    def assert_refused(self, value, text, **kwargs):
        with self.assertRaises(ConfigValidationError) as caught:
            self.load(value, **kwargs)
        self.assertTrue(
            any(text in error for error in caught.exception.errors),
            caught.exception.errors,
        )

    def test_valid_config_builds_private_insert_body_and_zero_call_payload(self):
        videos = self.load(self.valid_video())
        self.assertEqual(len(videos), 1)
        request = build_insert_request(videos[0])
        self.assertEqual(request["part"], "snippet,status")
        self.assertEqual(request["body"]["snippet"]["title"], "A valid tutorial")
        self.assertEqual(
            request["body"]["snippet"]["description"],
            "Approved description\nwith chapters",
        )
        self.assertEqual(request["body"]["snippet"]["tags"], ["python", "turtle"])
        self.assertEqual(request["body"]["status"]["privacyStatus"], "private")
        self.assertIs(request["body"]["status"]["containsSyntheticMedia"], True)
        payload = dry_run_payload(videos)
        self.assertEqual(payload["apiCallsMade"], 0)
        self.assertEqual(payload["summary"]["videosInsertCalls"], 1)

    def test_overlong_description_and_tags_are_refused(self):
        long_desc = self.root / "long-description.txt"
        long_desc.write_text("y" * 5001, encoding="utf-8")
        self.assert_refused(
            self.valid_video(descriptionFile="long-description.txt"), "5000"
        )
        self.assert_refused(self.valid_video(tags=["t" * 501]), "combined tags")

    def test_empty_tags_non_srt_captions_and_wrong_video_type_are_refused(self):
        self.assert_refused(self.valid_video(tags=[]), "non-empty array")
        self.assert_refused(
            self.valid_video(captionsFile="thumbnail.jpg"), ".srt file"
        )
        self.assert_refused(self.valid_video(file="description.txt"), ".mp4")

    def test_publish_at_space_separator_is_refused(self):
        self.assert_refused(
            self.valid_video(publishAt="2026-12-28 12:00:00Z"), "T"
        )

    def test_notify_subscribers_defaults_to_false_when_omitted(self):
        value = self.valid_video()
        del value["notifySubscribers"]
        videos = self.load(value)
        self.assertFalse(videos[0].notify_subscribers)

    def test_missing_privacy_defaults_to_private(self):
        value = self.valid_video()
        del value["privacyStatus"]
        videos = self.load(value)
        self.assertEqual(videos[0].privacy_status, "private")
        self.assertEqual(
            build_insert_request(videos[0])["body"]["status"]["privacyStatus"],
            "private",
        )

    def test_pair_config_is_supported(self):
        second = self.valid_video(id="video-002", title="Second video")
        videos = self.load({"videos": [self.valid_video(), second]})
        self.assertEqual([video.id for video in videos], ["video-001", "video-002"])

    def test_duplicate_ids_are_refused(self):
        self.assert_refused(
            {"videos": [self.valid_video(), self.valid_video()]}, "duplicate"
        )

    def test_gate3_must_be_explicitly_true(self):
        self.assert_refused(self.valid_video(gate3Approved=False), "gate3Approved")
        self.assert_refused(self.valid_video(gate3Approved=1), "gate3Approved")

    def test_invalid_titles_are_refused(self):
        for title in ("", "x" * 101, "bad <title>", "bad >title"):
            with self.subTest(title=title[:20]):
                self.assert_refused(self.valid_video(title=title), "title")

    def test_disclosure_and_audience_booleans_are_required(self):
        for field in ("containsSyntheticMedia", "selfDeclaredMadeForKids"):
            for bad_value in (None, "false", 0):
                with self.subTest(field=field, value=bad_value):
                    value = self.valid_video()
                    value[field] = bad_value
                    self.assert_refused(value, field)

    def test_publish_at_must_be_future_rfc3339_and_private(self):
        self.assert_refused(
            self.valid_video(publishAt="2026-12-27T11:00:00Z"), "future"
        )
        self.assert_refused(
            self.valid_video(publishAt="2026-12-27T13:00:00"), "offset"
        )
        self.assert_refused(
            self.valid_video(privacyStatus="unlisted", publishAt="2026-12-27T13:00:00Z"),
            "private",
        )
        videos = self.load(
            self.valid_video(publishAt="2026-12-27T14:00:00+01:00")
        )
        self.assertEqual(
            build_insert_request(videos[0])["body"]["status"]["publishAt"],
            "2026-12-27T14:00:00+01:00",
        )

    def test_public_requires_explicit_publish_now_flag(self):
        self.assert_refused(
            self.valid_video(privacyStatus="public"), "--publish-now"
        )
        videos = self.load(
            self.valid_video(privacyStatus="public"), publish_now=True
        )
        self.assertEqual(videos[0].privacy_status, "public")

    def test_malformed_privacy_value_is_a_validation_error_not_a_crash(self):
        self.assert_refused(self.valid_video(privacyStatus=[]), "privacyStatus")
        self.assert_refused(self.valid_video(categoryId=[]), "categoryId")
        self.assert_refused(self.valid_video(categoryId="not-a-number"), "categoryId")

    def test_missing_empty_and_wrong_type_files_are_refused(self):
        (self.root / "empty.txt").write_text("", encoding="utf-8")
        (self.root / "thumbnail.txt").write_text("not an image", encoding="utf-8")
        self.assert_refused(self.valid_video(file="missing.mp4"), "file")
        self.assert_refused(
            self.valid_video(descriptionFile="empty.txt"), "descriptionFile"
        )
        self.assert_refused(
            self.valid_video(thumbnailFile="thumbnail.txt"), "thumbnailFile"
        )

    def test_existing_result_with_different_hash_requires_force_new(self):
        value = self.valid_video()
        path = self.write_config(value)
        digest = hashlib.sha256(b"test video bytes").hexdigest()
        result_path = self.root / "publish-result.json"
        result_path.write_text(
            json.dumps(
                {"videos": {"video-001": {"fileSha256": digest}}}
            ),
            encoding="utf-8",
        )
        # Same hash is safe to inspect in a dry run.
        self.assertEqual(
            len(
                load_publish_config(
                    path, base_dir=self.root, now=self.now
                )
            ),
            1,
        )
        result_path.write_text(
            json.dumps(
                {"videos": {"video-001": {"fileSha256": "0" * 64}}}
            ),
            encoding="utf-8",
        )
        with self.assertRaises(ConfigValidationError) as caught:
            load_publish_config(path, base_dir=self.root, now=self.now)
        self.assertTrue(
            any("different file hash" in error for error in caught.exception.errors)
        )
        self.assertEqual(
            len(
                load_publish_config(
                    path,
                    base_dir=self.root,
                    now=self.now,
                    force_new=True,
                )
            ),
            1,
        )

    def test_cli_dry_run_outputs_json_and_refusals_are_nonzero(self):
        path = self.write_config(self.valid_video())
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = publish_main(
                ["--config", str(path), "--dry-run", "--base-dir", str(self.root)]
            )
        self.assertEqual(code, 0, stderr.getvalue())
        self.assertEqual(json.loads(stdout.getvalue())["apiCallsMade"], 0)

        bad_path = self.write_config(self.valid_video(gate3Approved=False), "bad.json")
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = publish_main(
                ["--config", str(bad_path), "--dry-run", "--base-dir", str(self.root)]
            )
        self.assertEqual(code, 2)
        self.assertIn("no API calls", stderr.getvalue())

    def test_cli_without_dry_run_refuses_before_upload(self):
        path = self.write_config(self.valid_video())
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = publish_main(["--config", str(path), "--base-dir", str(self.root)])
        self.assertEqual(code, 2)
        self.assertIn("both --execute and --allow-live-upload", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
