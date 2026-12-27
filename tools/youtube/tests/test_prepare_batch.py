import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

from tools.youtube.prepare_batch import PrepareError, main, prepare_batch


class PrepareBatchTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.assets = self.root / "assets"
        self.assets.mkdir()
        (self.assets / "long.mp4").write_bytes(b"offline long video")
        (self.assets / "short.mp4").write_bytes(b"offline short video")
        (self.assets / "long.jpg").write_bytes(b"offline long thumbnail")
        (self.assets / "short.jpg").write_bytes(b"offline short thumbnail")
        (self.assets / "short-description.txt").write_text(
            "Short description from an existing file", encoding="utf-8"
        )
        self.manifest = self.root / "batch-manifest.json"
        self.output = self.root / "package" / "publish-config.json"
        self.now = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
        self.write_manifest()

    def tearDown(self):
        self.temp_dir.cleanup()

    def manifest_data(self):
        return {
            "videos": [
                {
                    "id": "long-001",
                    "kind": "long",
                    "file": "assets/long.mp4",
                    "title": "Offline long test",
                    "description": "Long description written by the helper",
                    "tags": ["offline", "long"],
                    "categoryId": "27",
                    "selfDeclaredMadeForKids": False,
                    "containsSyntheticMedia": True,
                    "thumbnailFile": "assets/long.jpg",
                    "notifySubscribers": False,
                },
                {
                    "id": "short-001",
                    "kind": "short",
                    "file": "assets/short.mp4",
                    "title": "Offline short test",
                    "descriptionFile": "assets/short-description.txt",
                    "tags": ["offline", "short"],
                    "categoryId": "27",
                    "selfDeclaredMadeForKids": False,
                    "containsSyntheticMedia": True,
                    "thumbnailFile": "assets/short.jpg",
                },
            ]
        }

    def write_manifest(self, data=None):
        self.manifest.write_text(
            json.dumps(data or self.manifest_data()), encoding="utf-8"
        )

    def test_creates_one_combined_config_and_zero_call_validated_payload(self):
        payload = prepare_batch(
            self.manifest, self.output, gate3_approved=True, now=self.now
        )

        self.assertTrue(payload["prepared"])
        self.assertEqual(payload["apiCallsMade"], 0)
        self.assertEqual(payload["summary"]["videoCount"], 2)
        self.assertEqual(payload["configPath"], str(self.output.resolve()))
        config = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(len(config["videos"]), 2)
        self.assertEqual(
            [video["id"] for video in config["videos"]], ["long-001", "short-001"]
        )
        for video in config["videos"]:
            self.assertEqual(video["privacyStatus"], "private")
            self.assertIsNone(video["publishAt"])
            self.assertIs(video["gate3Approved"], True)
            # Portable relative path inside the output package directory.
            self.assertEqual(
                video["descriptionFile"], f"{video['id']}-description.txt"
            )
        self.assertEqual(
            (self.output.parent / "long-001-description.txt").read_text(
                encoding="utf-8"
            ),
            "Long description written by the helper",
        )
        self.assertEqual(
            (self.output.parent / "short-001-description.txt").read_text(
                encoding="utf-8"
            ),
            "Short description from an existing file",
        )
        self.assertFalse((self.output.parent / "publish-result.json").exists())

    def test_assets_under_output_dir_use_relative_config_paths(self):
        # Assets inside the output package directory are stored relative to
        # it, so the prepared config stays valid after moving the package
        # (PC -> Drive -> Termux) and can be pinned by drive_validate.
        package_assets = self.output.parent / "assets"
        package_assets.mkdir(parents=True)
        (package_assets / "clip.mp4").write_bytes(b"offline clip")
        (package_assets / "clip.jpg").write_bytes(b"offline thumb")
        data = {
            "videos": [
                {
                    "id": "long-001",
                    "kind": "long",
                    "file": "package/assets/clip.mp4",
                    "title": "Offline long test",
                    "description": "Portable description",
                    "tags": ["offline"],
                    "categoryId": "27",
                    "selfDeclaredMadeForKids": False,
                    "containsSyntheticMedia": True,
                    "thumbnailFile": "package/assets/clip.jpg",
                    "notifySubscribers": False,
                }
            ]
        }
        self.write_manifest(data)
        prepare_batch(self.manifest, self.output, gate3_approved=True, now=self.now)
        config = json.loads(self.output.read_text(encoding="utf-8"))
        video = config["videos"][0]
        self.assertEqual(video["file"], "assets/clip.mp4")
        self.assertEqual(video["thumbnailFile"], "assets/clip.jpg")
        self.assertEqual(video["descriptionFile"], "long-001-description.txt")
        for field in ("file", "thumbnailFile", "descriptionFile"):
            self.assertFalse(Path(video[field]).is_absolute(), field)

    def test_gate3_attestation_is_required_before_any_output(self):
        with self.assertRaises(PrepareError):
            prepare_batch(self.manifest, self.output, gate3_approved=False)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.output.parent.exists())

    def test_manifest_cannot_approve_itself_or_change_private_stage(self):
        for field, value in (
            ("gate3Approved", True),
            ("privacyStatus", "public"),
            ("publishAt", "2026-12-28T12:00:00Z"),
        ):
            with self.subTest(field=field):
                data = self.manifest_data()
                data["videos"][0][field] = value
                self.write_manifest(data)
                with self.assertRaises(PrepareError):
                    prepare_batch(
                        self.manifest, self.output, gate3_approved=True, now=self.now
                    )
                self.assertFalse(self.output.exists())

    def test_invalid_later_entry_leaves_no_partial_package(self):
        data = self.manifest_data()
        data["videos"][1]["selfDeclaredMadeForKids"] = None
        self.write_manifest(data)
        with self.assertRaises(PrepareError):
            prepare_batch(self.manifest, self.output, gate3_approved=True, now=self.now)
        self.assertFalse(self.output.exists())
        self.assertFalse((self.output.parent / "long-001-description.txt").exists())
        self.assertFalse((self.output.parent / "short-001-description.txt").exists())

    def test_duplicate_ids_are_refused_before_output(self):
        data = self.manifest_data()
        data["videos"][1]["id"] = "long-001"
        self.write_manifest(data)
        with self.assertRaises(PrepareError) as caught:
            prepare_batch(self.manifest, self.output, gate3_approved=True, now=self.now)
        self.assertIn("duplicate", str(caught.exception).lower())
        self.assertFalse(self.output.exists())

    def test_existing_config_or_result_is_never_overwritten(self):
        self.output.parent.mkdir(parents=True)
        self.output.write_text("keep this config", encoding="utf-8")
        with self.assertRaises(PrepareError):
            prepare_batch(self.manifest, self.output, gate3_approved=True, now=self.now)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "keep this config")

        self.output.unlink()
        (self.output.parent / "publish-result.json").write_text(
            json.dumps({"videos": {}}), encoding="utf-8"
        )
        with self.assertRaises(PrepareError):
            prepare_batch(self.manifest, self.output, gate3_approved=True, now=self.now)
        self.assertFalse(self.output.exists())

    def test_cli_prints_zero_call_payload_and_refuses_without_attestation(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(
                [
                    "--manifest",
                    str(self.manifest),
                    "--output",
                    str(self.output),
                    "--gate3-approved",
                ]
            )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue())["apiCallsMade"], 0)

        other_output = self.root / "other" / "publish-config.json"
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(
                ["--manifest", str(self.manifest), "--output", str(other_output)]
            )
        self.assertEqual(code, 2)
        self.assertIn("Gate 3", stderr.getvalue())
        self.assertFalse(other_output.exists())


if __name__ == "__main__":
    unittest.main()
