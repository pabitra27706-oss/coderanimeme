import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.client import RemoteDisconnected
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

from tools.youtube import drive_validate


class DriveValidateTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.package = self.root / "package"
        self.repo = self.root / "repo"
        (self.repo / "tools/youtube").mkdir(parents=True)
        (self.repo / "tools/youtube/publish_video.py").write_text("", encoding="utf-8")
        self.manifest = self.package / "drive-manifest.json"
        self.video = b"offline video bytes"
        self.description = b"offline description\n"
        self.thumbnail = b"offline thumbnail bytes"
        self.config = json.dumps(
            {
                "id": "long-001",
                "kind": "long",
                "file": "03_exports/long.mp4",
                "title": "Offline long test",
                "descriptionFile": "04_upload-package/description.txt",
                "tags": ["offline"],
                "categoryId": "27",
                "privacyStatus": "private",
                "publishAt": None,
                "selfDeclaredMadeForKids": False,
                "containsSyntheticMedia": True,
                "thumbnailFile": "04_upload-package/thumb.jpg",
                "notifySubscribers": False,
                "gate3Approved": True,
            }
        ).encode("utf-8")
        self.payloads = {
            "video-id": self.video,
            "description-id": self.description,
            "thumbnail-id": self.thumbnail,
            "config-id": self.config,
        }
        self.entries = [
            self.entry("video-id", "03_exports/long.mp4", self.video),
            self.entry("description-id", "04_upload-package/description.txt", self.description),
            self.entry("thumbnail-id", "04_upload-package/thumb.jpg", self.thumbnail),
            self.entry("config-id", "04_upload-package/publish-config.json", self.config),
        ]
        self.write_manifest()

    def tearDown(self):
        self.temp_dir.cleanup()

    @staticmethod
    def entry(drive_id, path, content):
        import hashlib

        return {
            "driveId": drive_id,
            "path": path,
            "size": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }

    def write_manifest(self, entries=None, configs=None):
        self.manifest.parent.mkdir(parents=True, exist_ok=True)
        self.manifest.write_text(
            json.dumps(
                {
                    "files": self.entries if entries is None else entries,
                    "configs": [
                        "04_upload-package/publish-config.json"
                    ]
                    if configs is None
                    else configs,
                }
            ),
            encoding="utf-8",
        )

    def fake_urlopen(self, request, timeout):
        drive_id = parse_qs(urlsplit(request.full_url).query)["id"][0]
        return io.BytesIO(self.payloads[drive_id])

    def fake_publish_run(self, command, **kwargs):
        config_path = Path(command[command.index("--config") + 1])
        raw = json.loads(config_path.read_text(encoding="utf-8"))
        videos = raw.get("videos") if "videos" in raw else [raw]
        items = [{"id": video["id"]} for video in videos]
        payload = {
            "dryRun": True,
            "apiCallsMade": 0,
            "videos": items,
            "summary": {
                "videoCount": len(items),
                "videosInsertCalls": len(items),
                "knownSharedUnitsExcludingPolls": 50 * len(items),
            },
        }
        return subprocess.CompletedProcess(
            command, 0, stdout=json.dumps(payload), stderr=""
        )

    def run_main(self, extra=None, urlopen_side_effect=None):
        argv = [
            "--package-dir",
            str(self.package),
            "--manifest",
            str(self.manifest),
            "--repo",
            str(self.repo),
        ]
        if extra:
            argv.extend(extra)
        stdout = io.StringIO()
        stderr = io.StringIO()
        with mock.patch.object(
            drive_validate,
            "urlopen",
            side_effect=urlopen_side_effect or self.fake_urlopen,
        ) as opener:
            with mock.patch.object(
                drive_validate.subprocess,
                "run",
                side_effect=self.fake_publish_run,
            ) as runner:
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    code = drive_validate.main(argv)
        return code, stdout.getvalue(), stderr.getvalue(), opener, runner

    def test_downloads_pinned_files_and_only_runs_dry_run(self):
        code, stdout, stderr, opener, runner = self.run_main()

        self.assertEqual(code, 0, stderr)
        self.assertEqual((self.package / "03_exports/long.mp4").read_bytes(), self.video)
        self.assertEqual(opener.call_count, 4)
        command = runner.call_args.args[0]
        self.assertIn("--dry-run", command)
        self.assertNotIn("--execute", command)
        self.assertNotIn("--allow-live-upload", command)
        self.assertEqual(command.count("--config"), 1)
        # stdout stays pure JSON; the human summary goes to stderr.
        self.assertIn("No YouTube upload was attempted", stderr)
        json.loads(stdout)

    def test_transient_disconnect_is_retried_with_fresh_download(self):
        class DisconnectingResponse(io.BytesIO):
            def __init__(self, content):
                super().__init__(content)
                self.read_count = 0

            def read(self, size=-1):
                self.read_count += 1
                if self.read_count == 1:
                    return super().read(5)
                raise RemoteDisconnected("simulated interrupted response")

        calls = []

        def flaky_urlopen(request, timeout):
            calls.append(request.full_url)
            if len(calls) == 1:
                return DisconnectingResponse(self.video)
            return self.fake_urlopen(request, timeout)

        with mock.patch.object(drive_validate.time, "sleep"):
            code, _, stderr, opener, runner = self.run_main(
                urlopen_side_effect=flaky_urlopen
            )

        self.assertEqual(code, 0, stderr)
        self.assertEqual(opener.call_count, 5)
        self.assertEqual(len(calls), 5)
        self.assertEqual((self.package / "03_exports/long.mp4").read_bytes(), self.video)
        runner.assert_called_once()

    def test_each_config_is_validated_and_combined_result_is_complete(self):
        short_config = json.loads(self.config)
        short_config.update(
            {"id": "short-001", "kind": "short", "title": "Offline short test"}
        )
        short_path = self.package / "03_exports/short/publish-config.json"
        short_path.parent.mkdir(parents=True, exist_ok=True)
        short_bytes = json.dumps(short_config).encode("utf-8")
        short_path.write_bytes(short_bytes)
        self.payloads["short-config-id"] = short_bytes
        self.entries.append(
            self.entry(
                "short-config-id", "03_exports/short/publish-config.json", short_bytes
            )
        )
        self.write_manifest(
            configs=[
                "04_upload-package/publish-config.json",
                "03_exports/short/publish-config.json",
            ]
        )

        code, stdout, stderr, _, runner = self.run_main()

        self.assertEqual(code, 0, stderr)
        self.assertEqual(runner.call_count, 2)
        payload = json.loads(stdout.split("\nDrive download", 1)[0])
        self.assertEqual(payload["apiCallsMade"], 0)
        self.assertEqual(payload["summary"]["configCount"], 2)
        self.assertEqual(payload["summary"]["videoCount"], 2)
        self.assertEqual(
            {item["id"] for item in payload["videos"]}, {"long-001", "short-001"}
        )
        for call in runner.call_args_list:
            command = call.args[0]
            self.assertEqual(command.count("--config"), 1)
            self.assertIn("--dry-run", command)
            self.assertNotIn("--execute", command)
            self.assertNotIn("--allow-live-upload", command)

    def test_absolute_asset_paths_inside_package_are_pinned(self):
        # Configs prepared on another machine may carry absolute asset paths.
        # They are accepted only when they resolve inside the package and are
        # then matched against the manifest by package-relative path.
        raw = json.loads(self.config)
        raw["file"] = str(self.package / "03_exports/long.mp4")
        raw["descriptionFile"] = str(
            self.package / "04_upload-package/description.txt"
        )
        raw["thumbnailFile"] = str(
            self.package / "04_upload-package/thumb.jpg"
        )
        absolute_config = json.dumps(raw).encode("utf-8")
        self.payloads["config-id"] = absolute_config
        entries = [
            self.entry("config-id", "04_upload-package/publish-config.json", absolute_config)
            if e["driveId"] == "config-id"
            else e
            for e in self.entries
        ]
        self.write_manifest(entries=entries)
        code, stdout, stderr, _opener, _runner = self.run_main()
        self.assertEqual(code, 0, stderr)
        self.assertEqual(json.loads(stdout)["summary"]["videoCount"], 1)

    def test_existing_mismatch_is_not_overwritten_and_download_is_not_attempted(self):
        destination = self.package / "03_exports/long.mp4"
        destination.parent.mkdir(parents=True)
        destination.write_bytes(b"do not replace")

        code, _, stderr, opener, runner = self.run_main()

        self.assertEqual(code, 2)
        self.assertIn("refusing to overwrite", stderr)
        self.assertEqual(destination.read_bytes(), b"do not replace")
        opener.assert_not_called()
        runner.assert_not_called()

    def test_bad_drive_hash_is_not_installed(self):
        self.payloads["video-id"] = b"wrong content"

        code, _, stderr, _, runner = self.run_main()

        self.assertEqual(code, 2)
        self.assertIn("does not match the manifest", stderr)
        self.assertFalse((self.package / "03_exports/long.mp4").exists())
        runner.assert_not_called()

    def test_parent_paths_are_refused_before_download(self):
        entries = [dict(self.entries[0], path="../outside.mp4")] + self.entries[1:]
        self.write_manifest(entries=entries)

        code, _, stderr, opener, runner = self.run_main()

        self.assertEqual(code, 2)
        self.assertIn("parent paths are forbidden", stderr)
        opener.assert_not_called()
        runner.assert_not_called()

    def test_live_flags_are_not_accepted(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                drive_validate.main(
                    [
                        "--package-dir",
                        str(self.package),
                        "--manifest",
                        str(self.manifest),
                        "--repo",
                        str(self.repo),
                        "--execute",
                    ]
                )


if __name__ == "__main__":
    unittest.main()
