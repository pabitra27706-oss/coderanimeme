import hashlib
import io
import json
import struct
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock

from tools.youtube.auth import DEFAULT_SCOPES, STAGE2_SCOPES
from tools.youtube.finish import FinishError, _validate_thumbnail
from tools.youtube.pipeline import PipelineError, PipelineOptions, run_pipeline
from tools.youtube.publish_video import main as publish_main


def make_png(width, height):
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    row = b"\x00" + (b"\x00\x00\x00" * width)
    pixels = zlib.compress(row * height)
    def chunk(kind, data):
        value = kind + data
        return struct.pack(">I", len(data)) + value + struct.pack(">I", zlib.crc32(value))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", pixels)
        + chunk(b"IEND", b"")
    )


NOW = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)


class FakeRequest:
    def __init__(self, *, response=None, execute_result=None):
        self._response = response
        self._execute_result = execute_result
        self.resumable_uri = "https://upload.example/session"

    def next_chunk(self):
        return None, self._response

    def execute(self):
        return self._execute_result


class FakeVideos:
    def __init__(self, service):
        self.service = service

    def insert(self, *, part, body, media_body, notifySubscribers):
        self.service.insert_calls.append(
            {"part": part, "body": body, "notifySubscribers": notifySubscribers}
        )
        title = body["snippet"]["title"]
        video_id = self.service.titles.get(title)
        if video_id is None:
            self.service.counter += 1
            video_id = f"yt-{self.service.counter}"
            self.service.titles[title] = video_id
        status = dict(body.get("status", {}))
        self.service.videos_state[video_id] = {
            "privacyStatus": status.get("privacyStatus", "private"),
            "publishAt": status.get("publishAt"),
            "hasCustomThumbnail": False,
        }
        return FakeRequest(
            response={"id": video_id, "status": status}
        )

    def list(self, *, part, id):
        self.service.list_calls.append({"part": part, "id": id})
        state = self.service.videos_state[id]
        status = {
            "uploadStatus": "processed",
            "privacyStatus": state["privacyStatus"],
            "selfDeclaredMadeForKids": False,
        }
        if state.get("publishAt"):
            status["publishAt"] = state["publishAt"]
        return FakeRequest(
            execute_result={
                "items": [
                    {
                        "id": id,
                        "snippet": {
                            "title": self.service.title_for(id),
                            "description": "desc",
                            "tags": ["t"],
                            "categoryId": "27",
                        },
                        "status": status,
                        "processingDetails": {
                            "processingStatus": "succeeded",
                            "processingFailureReason": None,
                            "processingProgress": {},
                        },
                        "contentDetails": {
                            "hasCustomThumbnail": state["hasCustomThumbnail"]
                        },
                    }
                ]
            }
        )

    def update(self, *, part, body):
        self.service.update_calls.append({"part": part, "body": body})
        state = self.service.videos_state[body["id"]]
        state["privacyStatus"] = body["status"].get(
            "privacyStatus", state["privacyStatus"]
        )
        state["publishAt"] = body["status"].get("publishAt")
        return FakeRequest(execute_result={"id": body["id"], "status": body["status"]})


class FakeThumbnails:
    def __init__(self, service):
        self.service = service

    def set(self, *, videoId, media_body):
        self.service.thumbnail_calls.append(videoId)
        self.service.videos_state[videoId]["hasCustomThumbnail"] = True
        return FakeRequest(execute_result={})


class FakeCaptions:
    def __init__(self, service):
        self.service = service

    def list(self, *, part, videoId):
        self.service.caption_list_calls.append(videoId)
        items = [
            {"id": cid, "snippet": {"language": "en", "name": "x"}}
            for cid in self.service.captions_state.get(videoId, [])
        ]
        return FakeRequest(execute_result={"items": items})

    def insert(self, *, part, body, media_body):
        self.service.caption_insert_calls.append(body)
        video_id = body["snippet"]["videoId"]
        caption_id = f"cap-{video_id}"
        self.service.captions_state.setdefault(video_id, []).append(caption_id)
        return FakeRequest(execute_result={"id": caption_id})


class FakePlaylistItems:
    def __init__(self, service):
        self.service = service

    def list(self, *, part, playlistId, maxResults=50, pageToken=None):
        self.service.playlist_list_calls.append(playlistId)
        items = [
            {
                "snippet": {"resourceId": {"videoId": vid}},
                "contentDetails": {"videoId": vid},
            }
            for (pl, vid) in sorted(self.service.playlist_items)
            if pl == playlistId
        ]
        return FakeRequest(execute_result={"items": items})

    def insert(self, *, part, body):
        self.service.playlist_insert_calls.append(body)
        snippet = body["snippet"]
        self.service.playlist_items.add(
            (snippet["playlistId"], snippet["resourceId"]["videoId"])
        )
        return FakeRequest(execute_result={"id": "item-1"})


class FakeService:
    def __init__(self):
        self.titles = {"Long Title": "ytLong001", "Short Title": "ytShort001"}
        self.counter = 0
        self.videos_state = {}
        self.captions_state = {}
        self.playlist_items = set()
        self.insert_calls = []
        self.list_calls = []
        self.update_calls = []
        self.thumbnail_calls = []
        self.caption_list_calls = []
        self.caption_insert_calls = []
        self.playlist_list_calls = []
        self.playlist_insert_calls = []
        self._videos = FakeVideos(self)
        self._thumbnails = FakeThumbnails(self)
        self._captions = FakeCaptions(self)
        self._playlist_items = FakePlaylistItems(self)

    def title_for(self, video_id):
        for title, vid in self.titles.items():
            if vid == video_id:
                return title
        return "title"

    def videos(self):
        return self._videos

    def thumbnails(self):
        return self._thumbnails

    def captions(self):
        return self._captions

    def playlistItems(self):
        return self._playlist_items


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "long.mp4").write_bytes(b"offline long video")
        (self.root / "short.mp4").write_bytes(b"offline short video")
        (self.root / "long-description.txt").write_text(
            "Long description\n", encoding="utf-8"
        )
        (self.root / "short-description.txt").write_text(
            "Short description\n", encoding="utf-8"
        )
        (self.root / "long-thumb.png").write_bytes(make_png(1280, 720))
        (self.root / "short-thumb.png").write_bytes(make_png(720, 1280))
        (self.root / "captions.srt").write_text(
            "1\n00:00:00,000 --> 00:00:01,000\nHello\n", encoding="utf-8"
        )
        self.config_path = self.root / "publish-config.json"
        self.config_path.write_text(
            json.dumps(
                {
                    "videos": [
                        {
                            "id": "video-900",
                            "kind": "long",
                            "file": "long.mp4",
                            "title": "Long Title",
                            "descriptionFile": "long-description.txt",
                            "tags": ["python", "long"],
                            "categoryId": "27",
                            "privacyStatus": "private",
                            "publishAt": None,
                            "selfDeclaredMadeForKids": False,
                            "containsSyntheticMedia": True,
                            "thumbnailFile": "long-thumb.png",
                            "captionsFile": "captions.srt",
                            "playlistId": "PLoffline123",
                            "notifySubscribers": False,
                            "gate3Approved": True,
                        },
                        {
                            "id": "video-900s",
                            "kind": "short",
                            "file": "short.mp4",
                            "title": "Short Title",
                            "descriptionFile": "short-description.txt",
                            "tags": ["python", "short"],
                            "categoryId": "27",
                            "privacyStatus": "private",
                            "publishAt": None,
                            "selfDeclaredMadeForKids": False,
                            "containsSyntheticMedia": False,
                            "thumbnailFile": "short-thumb.png",
                            "captionsFile": None,
                            "playlistId": "PLoffline123",
                            "notifySubscribers": False,
                            "gate3Approved": True,
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )
        self.service = FakeService()
        self.loaded_scopes = []

    def tearDown(self):
        self.temp_dir.cleanup()

    def options(self, **overrides):
        values = dict(
            config_paths=(self.config_path,),
            base_dir=self.root,
            gate3_approved=True,
            secrets_dir=self.root / "secrets",
            poll_interval=0,
            max_polls=3,
            max_attempts=1,
            now=NOW,
        )
        values.update(overrides)
        return PipelineOptions(**values)

    def run_opts(self, options):
        return run_pipeline(
            options,
            credentials_loader=lambda _dir, scopes: (
                self.loaded_scopes.append(tuple(scopes)) or object()
            ),
            service_factory=lambda _creds: self.service,
            media_factory=lambda *_args, **_kwargs: object(),
            sleep=lambda _seconds: None,
        )

    def test_private_pipeline_uploads_finishes_and_writes_site_files(self):
        summary = self.run_opts(
            self.options(
                execute=True, allow_live_pipeline=True
            )
        )
        self.assertTrue(summary["completed"])
        self.assertEqual(self.loaded_scopes, [DEFAULT_SCOPES])
        self.assertEqual(len(self.service.insert_calls), 2)
        self.assertEqual(len(self.service.thumbnail_calls), 2)
        self.assertEqual(self.service.update_calls, [])
        self.assertEqual(self.service.caption_insert_calls, [])
        self.assertEqual(self.service.playlist_insert_calls, [])

        record = json.loads(
            (self.root / "publish-result.json").read_text(encoding="utf-8")
        )
        self.assertEqual(record["videos"]["video-900"]["videoId"], "ytLong001")
        self.assertEqual(record["videos"]["video-900"]["attemptState"], "completed")
        self.assertTrue(record["videos"]["video-900"]["thumbnailApplied"])

        site = json.loads(
            (self.root / "site" / "video-900.json").read_text(encoding="utf-8")
        )
        self.assertEqual(site["youtubeUrl"], "https://www.youtube.com/watch?v=ytLong001")
        self.assertEqual(site["_handoff"]["publishState"], "private")
        pipeline_state = json.loads(
            (self.root / "pipeline-result.json").read_text(encoding="utf-8")
        )
        self.assertTrue(pipeline_state["completed"])
        self.assertEqual(
            pipeline_state["videos"]["video-900"]["stages"]["publish"]["state"],
            "private",
        )

    def test_full_pipeline_with_publish_captions_and_playlist(self):
        summary = self.run_opts(
            self.options(
                execute=True,
                allow_live_pipeline=True,
                allow_live_publish=True,
                upload_captions=True,
                add_to_playlist=True,
                publish_now=True,
            )
        )
        self.assertTrue(summary["completed"])
        self.assertEqual(self.loaded_scopes, [STAGE2_SCOPES])
        self.assertEqual(len(self.service.insert_calls), 2)
        self.assertEqual(len(self.service.thumbnail_calls), 2)
        self.assertEqual(len(self.service.caption_insert_calls), 1)  # long only
        self.assertEqual(len(self.service.update_calls), 2)
        self.assertEqual(len(self.service.playlist_insert_calls), 2)
        for call in self.service.update_calls:
            status = call["body"]["status"]
            self.assertEqual(status["privacyStatus"], "public")
            self.assertIn("containsSyntheticMedia", status)
            self.assertEqual(status["selfDeclaredMadeForKids"], False)
        self.assertEqual(
            self.service.videos_state["ytLong001"]["privacyStatus"], "public"
        )
        record = json.loads(
            (self.root / "publish-result.json").read_text(encoding="utf-8")
        )
        self.assertTrue(record["videos"]["video-900"]["captionsUploaded"])

    def test_schedule_pipeline_keeps_video_private_with_publish_at(self):
        publish_at = (NOW + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.run_opts(
            self.options(
                execute=True,
                allow_live_pipeline=True,
                allow_live_publish=True,
                publish_at=publish_at,
            )
        )
        for video_id in ("ytLong001", "ytShort001"):
            state = self.service.videos_state[video_id]
            self.assertEqual(state["privacyStatus"], "private")
            self.assertEqual(state["publishAt"], publish_at)
        site = json.loads(
            (self.root / "site" / "video-900.json").read_text(encoding="utf-8")
        )
        self.assertEqual(site["_handoff"]["publishState"], "scheduled")

    def test_rerun_resumes_without_reupload_or_republish(self):
        opts = self.options(
            execute=True,
            allow_live_pipeline=True,
            allow_live_publish=True,
            upload_captions=True,
            add_to_playlist=True,
            publish_now=True,
        )
        self.run_opts(opts)
        counts = (
            len(self.service.insert_calls),
            len(self.service.thumbnail_calls),
            len(self.service.caption_insert_calls),
            len(self.service.update_calls),
            len(self.service.playlist_insert_calls),
        )
        summary = self.run_opts(opts)
        self.assertTrue(summary["completed"])
        self.assertEqual(
            counts,
            (
                len(self.service.insert_calls),
                len(self.service.thumbnail_calls),
                len(self.service.caption_insert_calls),
                len(self.service.update_calls),
                len(self.service.playlist_insert_calls),
            ),
        )

    def test_pending_attempt_refuses_before_credentials(self):
        record = {
            "videos": {
                "video-900": {
                    "id": "video-900",
                    "videoId": None,
                    "url": None,
                    "attemptState": "pending",
                    "fileSha256": hashlib.sha256(b"offline long video").hexdigest(),
                    "fileSize": len(b"offline long video"),
                }
            }
        }
        (self.root / "publish-result.json").write_text(
            json.dumps(record), encoding="utf-8"
        )
        loader = Mock(return_value=object())
        with self.assertRaises(PipelineError) as caught:
            run_pipeline(
                self.options(execute=True, allow_live_pipeline=True),
                credentials_loader=loader,
                service_factory=lambda _c: self.service,
                sleep=lambda _s: None,
            )
        self.assertIn("pending", str(caught.exception))
        loader.assert_not_called()
        self.assertEqual(self.service.insert_calls, [])

    def test_dry_plan_makes_no_credentials_or_api_calls(self):
        loader = Mock(return_value=object())
        plan = run_pipeline(
            self.options(publish_now=True),
            credentials_loader=loader,
            service_factory=lambda _c: self.service,
            sleep=lambda _s: None,
        )
        loader.assert_not_called()
        self.assertTrue(plan["dryRun"])
        self.assertEqual(plan["apiCallsMade"], 0)
        self.assertTrue(plan["pipeline"]["stage2Required"])
        self.assertEqual(plan["summary"]["videosInsertCalls"], 2)
        self.assertEqual(self.service.insert_calls, [])
        self.assertFalse((self.root / "publish-result.json").exists())

    def test_gate_and_flag_conflicts_are_refused(self):
        cases = [
            self.options(execute=True, allow_live_pipeline=True, gate3_approved=False),
            self.options(allow_live_pipeline=True),  # live flags without execute
            self.options(
                execute=True,
                allow_live_pipeline=True,
                publish_now=True,
                allow_live_publish=False,
            ),
            self.options(
                execute=True,
                allow_live_pipeline=True,
                add_to_playlist=True,
            ),
        ]
        for opts in cases:
            with self.subTest(opts=opts):
                with self.assertRaises(PipelineError) as caught:
                    self.run_opts(opts)
                self.assertEqual(caught.exception.exit_code, 2)
        self.assertEqual(self.service.insert_calls, [])

    def test_cli_dry_run_plus_execute_is_refused(self):
        # publish_video refuses --dry-run combined with live flags outright.
        stderr2 = io.StringIO()
        with redirect_stderr(stderr2):
            code2 = publish_main(
                [
                    "--config",
                    str(self.config_path),
                    "--dry-run",
                    "--execute",
                    "--allow-live-upload",
                ]
            )
        self.assertEqual(code2, 2)
        self.assertIn("cannot be combined", stderr2.getvalue())

    def test_short_thumbnail_must_be_exactly_9_to_16(self):
        from dataclasses import replace

        from tools.youtube.config import load_publish_config

        videos = load_publish_config(
            self.config_path, base_dir=self.root, now=NOW, force_new=True
        )
        bad = self.root / "bad-short.png"
        bad.write_bytes(make_png(100, 1000))
        short = replace(videos[1], thumbnail_file=bad)
        with self.assertRaises(FinishError) as caught:
            _validate_thumbnail(short)
        self.assertIn("9:16", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
