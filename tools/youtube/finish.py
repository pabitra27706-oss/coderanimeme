#!/usr/bin/env python3
"""Offline-first processing and thumbnail finishing for an uploaded video.

This module never inserts a video. It reads an existing publish-result record,
polls processing, and optionally applies and verifies the configured thumbnail.
Live finishing requires both ``--execute`` and ``--allow-live-finish``. Captions,
playlists, publishing, and website updates are deliberately out of scope.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import mimetypes
import os
import re
import struct
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Sequence

try:
    from .auth import AuthError
    from .config import ConfigValidationError, VideoConfig, load_publish_config
    from .upload import publish_result_path
except ImportError:  # pragma: no cover - direct script execution
    from auth import AuthError
    from config import ConfigValidationError, VideoConfig, load_publish_config
    from upload import publish_result_path


SAFE_VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]+$")
PROCESSING_STATUSES = frozenset({"processing", "succeeded", "failed", "terminated"})
FAILURE_REASONS = frozenset({"transcodeFailed", "streamingFailed", "uploadFailed", "other"})
TRANSIENT_HTTP_STATUSES = frozenset({500, 502, 503, 504})
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MOVIES_CATEGORY_ID = "30"
DEFAULT_MAX_POLLS = 60
DEFAULT_POLL_INTERVAL = 45.0
DEFAULT_MAX_ATTEMPTS = 2


class FinishError(RuntimeError):
    """A safe-to-display finishing error without credential material."""


@dataclass
class FinishContext:
    """Validated local state needed to finish one existing upload."""

    config_path: Path
    video: VideoConfig
    video_id: str
    result: Dict[str, Any]
    result_path: Path
    record: Dict[str, Any]


def _resolve_config_path(config_path: Path, base_dir: Path) -> Path:
    path = Path(config_path).expanduser()
    if not path.is_absolute():
        path = Path(base_dir).expanduser().resolve() / path
    return path.resolve()


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_result(path: Path) -> Dict[str, Any]:
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise FinishError("publish-result.json cannot be read safely") from exc
    if not isinstance(result, dict) or not isinstance(result.get("videos"), dict):
        raise FinishError("publish-result.json has an unsupported shape")
    return result


def _write_result_atomic(path: Path, result: Dict[str, Any]) -> None:
    fd, temporary_name = tempfile.mkstemp(
        prefix=path.name + ".", dir=str(path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
    finally:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)


def _save_context(context: FinishContext) -> None:
    try:
        _write_result_atomic(context.result_path, context.result)
    except Exception as exc:
        raise FinishError(
            "could not save publish-result.json; inspect Studio before retrying"
        ) from exc


def prepare_finish(
    config_path: Path,
    video_id: str,
    *,
    base_dir: Path = Path("."),
) -> FinishContext:
    """Validate local config/result state without importing Google libraries."""
    if not isinstance(video_id, str) or not SAFE_VIDEO_ID.fullmatch(video_id):
        raise FinishError("video ID is invalid")
    path = _resolve_config_path(Path(config_path), Path(base_dir))
    # The finish stage needs the existing result, so bypass only the upload
    # command's duplicate-result refusal here. The record is checked explicitly
    # below, including its hash and video ID.
    videos = load_publish_config(path, base_dir=Path(base_dir), force_new=True)
    result_path = publish_result_path(path)
    result = _read_result(result_path)

    matches = [
        (key, entry)
        for key, entry in result["videos"].items()
        if isinstance(entry, dict) and entry.get("videoId") == video_id
    ]
    if len(matches) != 1:
        raise FinishError(
            "publish-result.json must contain exactly one matching YouTube video ID"
        )
    config_id, record = matches[0]
    matching_videos = [video for video in videos if video.id == config_id]
    if len(matching_videos) != 1:
        raise FinishError("the result record does not match a config video")
    video = matching_videos[0]

    if not video.gate3_approved or video.privacy_status != "private":
        raise FinishError("finishing requires Gate 3 approval and private privacy")
    if record.get("privacyAtUpload") != "private":
        raise FinishError("the saved upload was not private")
    if record.get("publishedAt") is not None:
        raise FinishError("an already-published video is not eligible for finishing")
    if record.get("id", config_id) != config_id:
        raise FinishError("the result record ID does not match the config")
    expected_url = f"https://www.youtube.com/watch?v={video_id}"
    if record.get("url") != expected_url:
        raise FinishError("the saved YouTube URL does not match the video ID")

    try:
        actual_hash = _file_sha256(video.file)
        actual_size = video.file.stat().st_size
    except OSError as exc:
        raise FinishError("could not inspect the local video for finishing") from exc
    if record.get("fileSha256") != actual_hash:
        raise FinishError("the local video hash does not match publish-result.json")
    if type(record.get("fileSize")) is not int or record["fileSize"] != actual_size:
        raise FinishError("the local video size does not match publish-result.json")
    if type(record.get("thumbnailApplied", False)) is not bool:
        raise FinishError("publish-result.json has an invalid thumbnail state")
    saved_processing_status = record.get("processingStatus", "pending")
    if not isinstance(saved_processing_status, str) or saved_processing_status not in {
        "pending", "processing", "succeeded", "failed", "terminated"
    }:
        raise FinishError("publish-result.json has an invalid processing state")

    return FinishContext(
        config_path=path,
        video=video,
        video_id=video_id,
        result=result,
        result_path=result_path,
        record=record,
    )


def _validate_poll_options(
    max_polls: int, poll_interval: float, max_attempts: int
) -> None:
    if type(max_polls) is not int or max_polls <= 0:
        raise ValueError("max_polls must be a positive integer")
    if isinstance(poll_interval, bool) or not isinstance(poll_interval, (int, float)):
        raise ValueError("poll_interval must be a non-negative number")
    if poll_interval < 0:
        raise ValueError("poll_interval must be a non-negative number")
    if type(max_attempts) is not int or max_attempts < 0:
        raise ValueError("max_attempts must be a non-negative integer")


def _jpeg_dimensions(data: bytes) -> tuple[int, int]:
    # SOF markers that carry dimensions; exclude DHT/DAC and other non-SOF markers.
    sof_markers = {
        0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
        0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
    }
    index = 2
    while index < len(data):
        if data[index] != 0xFF:
            index += 1
            continue
        while index < len(data) and data[index] == 0xFF:
            index += 1
        if index >= len(data):
            break
        marker = data[index]
        index += 1
        if marker == 0x01 or marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
            continue
        if index + 2 > len(data):
            break
        length = int.from_bytes(data[index : index + 2], "big")
        if length < 2 or index + length > len(data):
            break
        if marker in sof_markers:
            if length < 7:
                break
            height = int.from_bytes(data[index + 3 : index + 5], "big")
            width = int.from_bytes(data[index + 5 : index + 7], "big")
            if width > 0 and height > 0:
                return width, height
            break
        index += length
    raise FinishError("could not determine JPEG thumbnail dimensions")


def _image_dimensions(path: Path) -> tuple[int, int]:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise FinishError("could not read the thumbnail") from exc
    if data.startswith(PNG_SIGNATURE):
        if len(data) < 24 or data[12:16] != b"IHDR":
            raise FinishError("could not determine PNG thumbnail dimensions")
        width, height = struct.unpack(">II", data[16:24])
        if width <= 0 or height <= 0:
            raise FinishError("thumbnail dimensions must be positive")
        return width, height
    if data.startswith(b"\xff\xd8"):
        return _jpeg_dimensions(data)
    raise FinishError("thumbnail must be a valid JPEG or PNG")


def _validate_thumbnail(video: VideoConfig) -> Dict[str, Any]:
    path = video.thumbnail_file
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        raise FinishError("thumbnail must be a JPEG or PNG")
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise FinishError("could not inspect the thumbnail") from exc
    # YouTube's Movies category has a lower thumbnail limit; category 30 is Movies.
    maximum = (2 if video.category_id == MOVIES_CATEGORY_ID else 50) * 1024 * 1024
    if size < 4 or size > maximum:
        raise FinishError("thumbnail size is outside YouTube's allowed range")
    width, height = _image_dimensions(path)
    if video.kind == "long" and (width, height) != (1280, 720):
        raise FinishError("long-form thumbnail must be exactly 1280x720")
    if video.kind == "short":
        if height <= width:
            raise FinishError("Short thumbnail must be portrait")
        # Strict workflow: Short covers are 9:16 (e.g. 1080x1920, 720x1280).
        # Any other portrait ratio would be cropped unpredictably by YouTube
        # and the (never blind-retried) thumbnails.set call would be wasted.
        if width * 16 != height * 9:
            raise FinishError(
                "Short thumbnail must be 9:16 portrait (e.g. 1080x1920)"
            )
    return {"width": width, "height": height, "size": size}


def dry_run_finish(
    context: FinishContext,
    *,
    apply_thumbnail: bool = False,
    max_polls: int = DEFAULT_MAX_POLLS,
    poll_interval: float = DEFAULT_POLL_INTERVAL,
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
) -> Dict[str, Any]:
    """Build a zero-call plan for an already validated finish context."""
    _validate_poll_options(max_polls, poll_interval, max_attempts)
    if type(apply_thumbnail) is not bool:
        raise ValueError("apply_thumbnail must be boolean")
    thumbnail = _validate_thumbnail(context.video) if apply_thumbnail else None
    estimated_units = max_polls + (51 if apply_thumbnail else 0)
    return {
        "dryRun": True,
        "apiCallsMade": 0,
        "configId": context.video.id,
        "videoId": context.video_id,
        "url": context.record["url"],
        "privacyStatus": "private",
        "resultFile": str(context.result_path),
        "applyThumbnail": apply_thumbnail,
        "processing": {
            "method": "videos.list",
            "part": "processingDetails,status,contentDetails",
            "maxPolls": max_polls,
            "intervalSeconds": poll_interval,
            "maxAttemptsPerPoll": max_attempts,
        },
        "thumbnail": (
            {
                "method": "thumbnails.set",
                "file": str(context.video.thumbnail_file),
                "units": 50,
                "verificationReads": 1,
                **thumbnail,
            }
            if apply_thumbnail
            else None
        ),
        "estimatedSharedUnits": estimated_units,
        "estimateNote": "Estimate excludes transient read retries; polling duration varies.",
    }


def _http_status(exc: BaseException) -> Optional[int]:
    response = getattr(exc, "resp", None)
    status = getattr(response, "status", None)
    return status if isinstance(status, int) else None


def _is_transient(exc: BaseException) -> bool:
    status = _http_status(exc)
    if status is not None:
        return status in TRANSIENT_HTTP_STATUSES
    if isinstance(exc, (OSError, http.client.HTTPException)):
        return True
    return type(exc).__name__ in {"HttpLib2Error", "ServerNotFoundError"}


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _parse_video_response(response: Any, video_id: str) -> Dict[str, Any]:
    if not isinstance(response, dict) or not isinstance(response.get("items"), list):
        raise FinishError("YouTube returned an invalid processing response")
    items = response["items"]
    if len(items) != 1 or not isinstance(items[0], dict):
        raise FinishError("YouTube did not return exactly one matching video")
    item = items[0]
    if item.get("id") != video_id:
        raise FinishError("YouTube returned a different video ID")
    processing = item.get("processingDetails", {})
    status = item.get("status", {})
    content = item.get("contentDetails", {})
    if not all(isinstance(value, dict) for value in (processing, status, content)):
        raise FinishError("YouTube returned malformed processing details")

    processing_status = processing.get("processingStatus")
    if not isinstance(processing_status, str) or processing_status not in PROCESSING_STATUSES:
        raise FinishError("YouTube returned an unsupported processing status")
    failure_reason = processing.get("processingFailureReason")
    if failure_reason is not None and (
        not isinstance(failure_reason, str) or failure_reason not in FAILURE_REASONS
    ):
        raise FinishError("YouTube returned an unsupported processing failure reason")
    upload_status = status.get("uploadStatus")
    privacy_status = status.get("privacyStatus")
    if upload_status is not None and not isinstance(upload_status, str):
        raise FinishError("YouTube returned an invalid upload status")
    if privacy_status is not None and (
        not isinstance(privacy_status, str)
        or privacy_status not in {"private", "unlisted", "public"}
    ):
        raise FinishError("YouTube returned an invalid privacy status")
    has_custom_thumbnail = content.get("hasCustomThumbnail")
    if has_custom_thumbnail is not None and type(has_custom_thumbnail) is not bool:
        raise FinishError("YouTube returned an invalid thumbnail status")

    raw_progress = processing.get("processingProgress")
    progress: Dict[str, int] = {}
    if isinstance(raw_progress, dict):
        for key in ("partsProcessed", "partsTotal"):
            value = raw_progress.get(key)
            if type(value) is int and value >= 0:
                progress[key] = value

    return {
        "processingStatus": processing_status,
        "processingFailureReason": failure_reason,
        "processingProgress": progress,
        "uploadStatus": upload_status,
        "privacyStatus": privacy_status,
        "hasCustomThumbnail": has_custom_thumbnail,
    }


def _update_record(context: FinishContext, state: Dict[str, Any]) -> None:
    record = context.record
    record["processingStatus"] = state["processingStatus"]
    record["processingCheckedAt"] = _timestamp()
    record["processingProgress"] = state["processingProgress"]
    record["processingFailureReason"] = state["processingFailureReason"]
    record["uploadStatus"] = state["uploadStatus"]
    record["observedPrivacyStatus"] = state["privacyStatus"]
    record["hasCustomThumbnail"] = state["hasCustomThumbnail"]


class _FinishClient:
    """Small injectable API adapter; read retries never insert or update video."""

    def __init__(
        self,
        service: Any,
        *,
        sleep: Callable[[float], None],
        max_attempts: int,
        media_factory: Optional[Callable[..., Any]],
    ):
        self.service = service
        self.sleep = sleep
        self.max_attempts = max_attempts
        self.media_factory = media_factory
        self.videos_list_calls = 0
        self.thumbnail_set_calls = 0

    def read_video(self, video_id: str) -> Any:
        last_error: Optional[BaseException] = None
        for attempt in range(self.max_attempts + 1):
            self.videos_list_calls += 1
            try:
                request = self.service.videos().list(
                    part="processingDetails,status,contentDetails", id=video_id
                )
                return request.execute()
            except Exception as exc:
                last_error = exc
                if attempt >= self.max_attempts or not _is_transient(exc):
                    break
                self.sleep(min(2**attempt, 8))
        status = _http_status(last_error) if last_error is not None else None
        detail = f" HTTP {status}" if status is not None else ""
        raise FinishError(
            f"could not read processing status{detail}; inspect Studio and token scopes"
        ) from None

    def set_thumbnail(self, video_id: str, path: Path) -> None:
        self.thumbnail_set_calls += 1
        try:
            if self.media_factory is None:
                from googleapiclient.http import MediaFileUpload

                media_factory = MediaFileUpload
            else:
                media_factory = self.media_factory
            mimetype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
            media = media_factory(str(path), mimetype=mimetype, resumable=False)
            request = self.service.thumbnails().set(
                videoId=video_id, media_body=media
            )
            request.execute()
        except Exception:
            # A transport error does not prove whether the thumbnail was applied.
            # Never blind-retry it; require Studio/result verification first.
            raise FinishError(
                "thumbnail request failed; inspect Studio and publish-result.json "
                "before retrying"
            ) from None


def _default_credentials_loader(secrets_dir: Path) -> Any:
    try:
        from .auth import load_or_consent
    except ImportError:  # pragma: no cover - direct script execution
        from auth import load_or_consent
    return load_or_consent(Path(secrets_dir), allow_consent=False)


def _default_service_factory(credentials: Any) -> Any:
    from googleapiclient.discovery import build

    return build("youtube", "v3", credentials=credentials, cache_discovery=False)


def execute_finish(
    context: FinishContext,
    *,
    allow_live_finish: bool = False,
    apply_thumbnail: bool = False,
    secrets_dir: Path,
    credentials_loader: Optional[Callable[[Path], Any]] = None,
    service_factory: Optional[Callable[[Any], Any]] = None,
    media_factory: Optional[Callable[..., Any]] = None,
    sleep: Callable[[float], None] = time.sleep,
    max_polls: int = DEFAULT_MAX_POLLS,
    poll_interval: float = DEFAULT_POLL_INTERVAL,
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    on_poll: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> Dict[str, Any]:
    """Finish one existing upload using injected or lazy Google services."""
    if allow_live_finish is not True:
        raise FinishError("live finishing requires explicit authorization")
    if type(apply_thumbnail) is not bool:
        raise ValueError("apply_thumbnail must be boolean")
    if (
        context.video.gate3_approved is not True
        or context.video.privacy_status != "private"
        or context.record.get("privacyAtUpload") != "private"
        or context.record.get("videoId") != context.video_id
        or context.record.get("publishedAt") is not None
    ):
        raise FinishError("the finish context is not a private, unpublished upload")
    _validate_poll_options(max_polls, poll_interval, max_attempts)
    if apply_thumbnail:
        _validate_thumbnail(context.video)

    if credentials_loader is None:
        credentials = _default_credentials_loader(Path(secrets_dir))
    else:
        credentials = credentials_loader(Path(secrets_dir))
    if credentials is None:
        raise FinishError("no saved OAuth credentials were loaded")
    if service_factory is None:
        service = _default_service_factory(credentials)
    else:
        service = service_factory(credentials)
    if service is None:
        raise FinishError("no YouTube service was created")
    client = _FinishClient(
        service,
        sleep=sleep,
        max_attempts=max_attempts,
        media_factory=media_factory,
    )

    state: Optional[Dict[str, Any]] = None
    for poll_index in range(max_polls):
        state = _parse_video_response(client.read_video(context.video_id), context.video_id)
        if state["uploadStatus"] in {"failed", "rejected", "deleted"}:
            _update_record(context, state)
            _save_context(context)
            raise FinishError("YouTube reports an unsuccessful upload")
        if state["processingStatus"] in {"failed", "terminated"}:
            _update_record(context, state)
            _save_context(context)
            reason = state["processingFailureReason"] or "unknown"
            raise FinishError(f"processing ended with {reason}")
        _update_record(context, state)
        _save_context(context)
        if on_poll is not None:
            try:
                on_poll(state)
            except Exception:
                pass  # progress display must never break finishing
        if state["processingStatus"] == "succeeded":
            break
        if state["privacyStatus"] not in {None, "private"}:
            raise FinishError("the current video is not private; finishing refused")
        if poll_index + 1 < max_polls:
            sleep(poll_interval)
    else:
        raise FinishError(
            "processing did not complete within the poll limit; last state was saved"
        )

    if state is None or state["processingStatus"] != "succeeded":
        raise FinishError("processing did not succeed")
    if state["privacyStatus"] not in {None, "private"}:
        raise FinishError("the current video is not private; finishing refused")

    if apply_thumbnail:
        if state["privacyStatus"] != "private":
            raise FinishError("current privacy could not be verified as private")
        if context.record.get("thumbnailApplied") is True:
            raise FinishError(
                "the saved result already claims a thumbnail; refusing to reapply it"
            )
        if state["hasCustomThumbnail"] is True:
            raise FinishError(
                "a custom thumbnail already exists; refusing to replace it without review"
            )
        if state["hasCustomThumbnail"] is not False:
            raise FinishError("current thumbnail state could not be verified")

        # Save the attempt before the request. If the process or network fails,
        # the record distinguishes an attempted set from a verified thumbnail.
        context.record["thumbnailSetAttemptedAt"] = _timestamp()
        context.record["thumbnailApplied"] = False
        _save_context(context)
        client.set_thumbnail(context.video_id, context.video.thumbnail_file)
        context.record["thumbnailSetCompletedAt"] = _timestamp()
        _save_context(context)

        verified = _parse_video_response(
            client.read_video(context.video_id), context.video_id
        )
        _update_record(context, verified)
        if (
            verified["processingStatus"] != "succeeded"
            or verified["privacyStatus"] != "private"
            or verified["hasCustomThumbnail"] is not True
        ):
            _save_context(context)
            raise FinishError(
                "thumbnail was not verified; inspect Studio before retrying"
            )
        context.record["thumbnailApplied"] = True
        context.record["thumbnailVerifiedAt"] = _timestamp()
        _save_context(context)

    return {
        "executed": True,
        "videoId": context.video_id,
        "url": context.record["url"],
        "processingStatus": context.record["processingStatus"],
        "thumbnailApplied": context.record.get("thumbnailApplied", False),
        "resultFile": str(context.result_path),
        "apiCallsMade": client.videos_list_calls + client.thumbnail_set_calls,
        "videosListCalls": client.videos_list_calls,
        "thumbnailsSetCalls": client.thumbnail_set_calls,
    }


def finish_video(
    config_path: Path,
    video_id: str,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Convenience wrapper for callers that do not need a prepared context."""
    base_dir = kwargs.pop("base_dir", Path("."))
    context = prepare_finish(config_path, video_id, base_dir=Path(base_dir))
    return execute_finish(context, **kwargs)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="Path to publish config JSON")
    parser.add_argument("--video-id", required=True, help="YouTube video ID to finish")
    parser.add_argument("--dry-run", action="store_true", help="Print a zero-call plan")
    parser.add_argument(
        "--execute", action="store_true", help="Execute finishing; requires --allow-live-finish"
    )
    parser.add_argument(
        "--allow-live-finish",
        action="store_true",
        help="Explicit creator authorization for processing/thumbnail API calls",
    )
    parser.add_argument(
        "--apply-thumbnail",
        action="store_true",
        help="Apply and verify the configured thumbnail after processing succeeds",
    )
    parser.add_argument(
        "--secrets-dir", default="~/.coderanimeme-youtube", help="Saved OAuth directory"
    )
    parser.add_argument("--base-dir", default=".", help="Base directory for asset paths")
    parser.add_argument("--max-polls", type=int, default=DEFAULT_MAX_POLLS)
    parser.add_argument("--poll-interval", type=float, default=DEFAULT_POLL_INTERVAL)
    parser.add_argument("--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    import sys

    args = build_parser().parse_args(argv)
    if args.dry_run and (args.execute or args.allow_live_finish):
        print(
            "REFUSED: --dry-run cannot be combined with --execute / "
            "--allow-live-finish. Choose exactly one mode; no API calls were made.",
            file=sys.stderr,
        )
        return 2
    if not args.dry_run and not (args.execute and args.allow_live_finish):
        print(
            "REFUSED: live finishing requires both --execute and --allow-live-finish. "
            "Re-run with --dry-run; no API calls were made.",
            file=sys.stderr,
        )
        return 2

    try:
        context = prepare_finish(
            Path(args.config), args.video_id, base_dir=Path(args.base_dir)
        )
        if args.dry_run:
            payload = dry_run_finish(
                context,
                apply_thumbnail=args.apply_thumbnail,
                max_polls=args.max_polls,
                poll_interval=args.poll_interval,
                max_attempts=args.max_attempts,
            )
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
    except ConfigValidationError as exc:
        print("REFUSED — no API calls were made:", file=sys.stderr)
        for error in exc.errors:
            print(f"  - {error}", file=sys.stderr)
        return 2
    except (FinishError, ValueError) as exc:
        print(f"REFUSED — no API calls were made: {exc}", file=sys.stderr)
        return 2

    try:
        summary = execute_finish(
            context,
            allow_live_finish=True,
            apply_thumbnail=args.apply_thumbnail,
            secrets_dir=Path(args.secrets_dir),
            max_polls=args.max_polls,
            poll_interval=args.poll_interval,
            max_attempts=args.max_attempts,
        )
    except (FinishError, AuthError, FileNotFoundError) as exc:
        print(f"Finish stopped: {exc}", file=sys.stderr)
        print(
            "Inspect YouTube Studio and publish-result.json before retrying; "
            "no token contents were printed.",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:
        print(
            f"Finish stopped ({type(exc).__name__}); inspect YouTube Studio and "
            "publish-result.json before retrying. No token contents were printed.",
            file=sys.stderr,
        )
        return 1

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
