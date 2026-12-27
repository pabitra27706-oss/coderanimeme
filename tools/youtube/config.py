"""Publish-config validation and zero-API-call dry-run request construction.

This module intentionally uses only the Python standard library.  In particular,
it must not import Google auth or client libraries: a dry run is allowed to read
local files, but it must never authenticate or make a YouTube API request.

Supported config shapes:

* one video object, or
* the CoderAnimeMe pair shape ``{"videos": [video, ...]}``.

Relative asset paths are resolved against ``base_dir`` (the current directory by
default), matching the repo-relative paths in the research example.  Absolute
paths are supported for files downloaded on the creator's computer.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, cast


ALLOWED_PRIVACY_STATUSES = {"private", "unlisted", "public"}
ALLOWED_KINDS = {"long", "short"}
THUMBNAIL_SUFFIXES = {".jpg", ".jpeg", ".png"}
VIDEO_SUFFIXES = {".mp4", ".mov", ".webm", ".mkv"}
CAPTION_SUFFIXES = {".srt"}
MAX_DESCRIPTION_CHARS = 5000
MAX_TAGS_CHARS = 500
SAFE_VIDEO_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


class ConfigValidationError(ValueError):
    """All validation/refusal messages for one config load."""

    def __init__(self, errors: Sequence[str]):
        self.errors = list(errors)
        super().__init__("\n".join(self.errors))


@dataclass(frozen=True)
class VideoConfig:
    """Validated, local-only representation of one video upload request."""

    id: str
    kind: str
    file: Path
    description_file: Path
    description: str
    title: str
    tags: Tuple[str, ...]
    category_id: str
    privacy_status: str
    publish_at: Optional[str]
    self_declared_made_for_kids: bool
    contains_synthetic_media: bool
    thumbnail_file: Path
    captions_file: Optional[Path]
    playlist_id: Optional[str]
    related_long_video_id: Optional[str]
    notify_subscribers: bool
    gate3_approved: bool


def _add_error(errors: List[str], label: str, field: str, message: str) -> None:
    errors.append(f"{label}: {field}: {message}")


def _path_value(
    value: Any,
    *,
    label: str,
    field: str,
    base_dir: Path,
    errors: List[str],
    required: bool = True,
) -> Optional[Path]:
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            _add_error(errors, label, field, "is required")
        return None
    if not isinstance(value, (str, Path)):
        _add_error(errors, label, field, "must be a file path string")
        return None

    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base_dir / path
    return path


def _check_nonempty_file(
    path: Optional[Path], *, label: str, field: str, errors: List[str]
) -> bool:
    if path is None:
        return False
    try:
        if not path.is_file():
            _add_error(errors, label, field, f"file does not exist: {path}")
            return False
        if path.stat().st_size <= 0:
            _add_error(errors, label, field, f"file is empty: {path}")
            return False
    except OSError as exc:
        _add_error(errors, label, field, f"cannot inspect file: {exc}")
        return False
    return True


def _parse_rfc3339(value: str) -> datetime:
    """Parse RFC-3339 and require an explicit offset or Z."""

    text = value.strip()
    if " " in text:
        # datetime.fromisoformat accepts a space separator; RFC 3339 requires T.
        raise ValueError("timestamp must use the RFC-3339 'T' separator")
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include Z or an explicit UTC offset")
    return parsed


def _boolean_field(
    raw: Dict[str, Any], field: str, label: str, errors: List[str]
) -> bool:
    value = raw.get(field)
    # bool is intentionally checked with type(), so 0/1 and "true" are refused.
    if type(value) is not bool:
        _add_error(errors, label, field, "is required and must be true or false")
        return False
    return value


def _optional_string(
    raw: Dict[str, Any], field: str, label: str, errors: List[str]
) -> Optional[str]:
    value = raw.get(field)
    if value is not None and not isinstance(value, str):
        _add_error(errors, label, field, "must be a string or null")
        return None
    return value


def validate_video(
    raw: Dict[str, Any],
    *,
    base_dir: Path,
    now: datetime,
    publish_now: bool = False,
    label: Optional[str] = None,
) -> VideoConfig:
    """Validate one raw video object or raise ConfigValidationError.

    No network operation is performed.  The returned object contains only local
    paths and metadata needed to construct the future videos.insert request.
    """

    if not isinstance(raw, dict):
        raise ConfigValidationError(["video: config entry must be a JSON object"])

    errors: List[str] = []
    raw_id = raw.get("id")
    label = label or (raw_id if isinstance(raw_id, str) and raw_id else "video")

    video_id = raw_id if isinstance(raw_id, str) else ""
    if not video_id.strip():
        _add_error(errors, label, "id", "is required")
    elif not SAFE_VIDEO_ID.fullmatch(video_id):
        _add_error(
            errors,
            label,
            "id",
            "may contain only letters, numbers, underscore, and hyphen",
        )

    kind = raw.get("kind", "long")
    if not isinstance(kind, str) or kind not in ALLOWED_KINDS:
        _add_error(errors, label, "kind", "must be 'long' or 'short'")
        kind = "long"

    title = raw.get("title")
    if not isinstance(title, str) or not title.strip():
        _add_error(errors, label, "title", "must be a non-empty string")
        title = ""
    else:
        if len(title) > 100:
            _add_error(errors, label, "title", "must be at most 100 characters")
        if "<" in title or ">" in title:
            _add_error(errors, label, "title", "must not contain '<' or '>'")

    video_path = _path_value(
        raw.get("file"),
        label=label,
        field="file",
        base_dir=base_dir,
        errors=errors,
    )
    if video_path is not None:
        if video_path.suffix.lower() not in VIDEO_SUFFIXES:
            _add_error(
                errors, label, "file", "must be an .mp4, .mov, .webm, or .mkv file"
            )
        _check_nonempty_file(video_path, label=label, field="file", errors=errors)

    description_path = _path_value(
        raw.get("descriptionFile"),
        label=label,
        field="descriptionFile",
        base_dir=base_dir,
        errors=errors,
    )
    description = ""
    if description_path is not None and _check_nonempty_file(
        description_path, label=label, field="descriptionFile", errors=errors
    ):
        try:
            description = description_path.read_text(encoding="utf-8")
            if not description.strip():
                _add_error(
                    errors, label, "descriptionFile", "file contains no text"
                )
            elif len(description) > MAX_DESCRIPTION_CHARS:
                _add_error(
                    errors,
                    label,
                    "descriptionFile",
                    f"must be at most {MAX_DESCRIPTION_CHARS} characters "
                    f"(got {len(description)})",
                )
        except (OSError, UnicodeError) as exc:
            _add_error(
                errors, label, "descriptionFile", f"cannot read UTF-8 text: {exc}"
            )

    tags_raw = raw.get("tags")
    tags: List[str] = []
    if not isinstance(tags_raw, list) or not tags_raw:
        _add_error(errors, label, "tags", "must be a non-empty array of strings")
    else:
        for index, tag in enumerate(tags_raw):
            if not isinstance(tag, str) or not tag.strip():
                _add_error(
                    errors, label, f"tags[{index}]", "must be a non-empty string"
                )
            else:
                tags.append(tag)
        if tags and len(",".join(tags)) > MAX_TAGS_CHARS:
            _add_error(
                errors,
                label,
                "tags",
                f"combined tags must be at most {MAX_TAGS_CHARS} characters",
            )

    category_id = raw.get("categoryId")
    if category_id is None or (isinstance(category_id, str) and not category_id.strip()):
        _add_error(errors, label, "categoryId", "is required")
        category_id = ""
    elif isinstance(category_id, bool) or not isinstance(category_id, (str, int)):
        _add_error(errors, label, "categoryId", "must be a numeric ID string")
        category_id = ""
    else:
        category_id = str(category_id).strip()
        if not category_id.isdigit():
            _add_error(errors, label, "categoryId", "must be a numeric ID")

    privacy_status = raw.get("privacyStatus", "private")
    if not isinstance(privacy_status, str) or privacy_status not in ALLOWED_PRIVACY_STATUSES:
        _add_error(
            errors,
            label,
            "privacyStatus",
            "must be one of private, unlisted, or public",
        )
        privacy_status = "private"

    publish_at = raw.get("publishAt")
    if publish_at is not None:
        if not isinstance(publish_at, str) or not publish_at.strip():
            _add_error(errors, label, "publishAt", "must be an RFC-3339 string or null")
        else:
            try:
                parsed_publish_at = _parse_rfc3339(publish_at)
                if parsed_publish_at <= now:
                    _add_error(
                        errors, label, "publishAt", "must be strictly in the future"
                    )
                if privacy_status != "private":
                    _add_error(
                        errors,
                        label,
                        "publishAt",
                        "can only be used with privacyStatus 'private'",
                    )
            except (ValueError, TypeError) as exc:
                _add_error(
                    errors,
                    label,
                    "publishAt",
                    f"must be RFC-3339 with Z or an explicit offset: {exc}",
                )

    if privacy_status == "public" and not publish_now:
        _add_error(
            errors,
            label,
            "privacyStatus",
            "public requires the explicit --publish-now flag",
        )

    self_declared_made_for_kids = _boolean_field(
        raw, "selfDeclaredMadeForKids", label, errors
    )
    contains_synthetic_media = _boolean_field(
        raw, "containsSyntheticMedia", label, errors
    )

    if raw.get("gate3Approved") is not True:
        _add_error(
            errors,
            label,
            "gate3Approved",
            "must be true only after the creator watches and approves the final MP4",
        )

    thumbnail_path = _path_value(
        raw.get("thumbnailFile"),
        label=label,
        field="thumbnailFile",
        base_dir=base_dir,
        errors=errors,
    )
    if thumbnail_path is not None:
        if thumbnail_path.suffix.lower() not in THUMBNAIL_SUFFIXES:
            _add_error(
                errors, label, "thumbnailFile", "must be a JPEG or PNG file"
            )
        _check_nonempty_file(
            thumbnail_path, label=label, field="thumbnailFile", errors=errors
        )

    captions_path = None
    captions_raw = raw.get("captionsFile")
    if captions_raw is not None:
        captions_path = _path_value(
            captions_raw,
            label=label,
            field="captionsFile",
            base_dir=base_dir,
            errors=errors,
            required=False,
        )
        if captions_path is not None:
            if captions_path.suffix.lower() not in CAPTION_SUFFIXES:
                _add_error(
                    errors, label, "captionsFile", "must be an .srt file"
                )
            _check_nonempty_file(
                captions_path, label=label, field="captionsFile", errors=errors
            )

    playlist_id = _optional_string(raw, "playlistId", label, errors)
    if isinstance(playlist_id, str):
        if not playlist_id.strip():
            _add_error(errors, label, "playlistId", "must not be empty")
            playlist_id = None
        else:
            playlist_id = playlist_id.strip()
    related_long_video_id = _optional_string(
        raw, "relatedLongVideoId", label, errors
    )
    if isinstance(related_long_video_id, str):
        if not related_long_video_id.strip():
            _add_error(errors, label, "relatedLongVideoId", "must not be empty")
            related_long_video_id = None
        else:
            related_long_video_id = related_long_video_id.strip()

    # Private-first default: an omitted flag must never notify subscribers.
    # This matches prepare_batch's default so the same manifest/config behaves
    # identically through every entry point.
    notify_subscribers = raw.get("notifySubscribers", False)
    if type(notify_subscribers) is not bool:
        _add_error(
            errors, label, "notifySubscribers", "must be true or false"
        )
        notify_subscribers = False

    if errors:
        raise ConfigValidationError(errors)

    # All paths and values are present when there are no errors.
    return VideoConfig(
        id=video_id,
        kind=kind,
        file=cast(Path, video_path),
        description_file=cast(Path, description_path),
        description=description,
        title=cast(str, title),
        tags=tuple(tags),
        category_id=cast(str, category_id),
        privacy_status=cast(str, privacy_status),
        publish_at=publish_at if isinstance(publish_at, str) else None,
        self_declared_made_for_kids=self_declared_made_for_kids,
        contains_synthetic_media=contains_synthetic_media,
        thumbnail_file=cast(Path, thumbnail_path),
        captions_file=captions_path,
        playlist_id=playlist_id,
        related_long_video_id=related_long_video_id,
        notify_subscribers=notify_subscribers,
        gate3_approved=True,
    )


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _normalise_id(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _find_result_entry(result: Any, video_id: str) -> Optional[Dict[str, Any]]:
    """Find an entry in current or early publish-result shapes.

    New result files should use ``videos`` as an object keyed by video id.  The
    fallback also understands the early example's video007Long/video007Short
    keys so an old result cannot be silently ignored.
    """

    if not isinstance(result, dict):
        return None

    videos = result.get("videos")
    if isinstance(videos, dict) and isinstance(videos.get(video_id), dict):
        return cast(Dict[str, Any], videos[video_id])
    if isinstance(videos, list):
        for entry in videos:
            if not isinstance(entry, dict):
                continue
            entry_id = entry.get("id") or entry.get("videoId")
            if entry_id == video_id:
                return cast(Dict[str, Any], entry)

    if isinstance(result.get(video_id), dict):
        return cast(Dict[str, Any], result[video_id])

    wanted = _normalise_id(video_id)
    for key, entry in result.items():
        if not isinstance(entry, dict):
            continue
        entry_id = entry.get("id") or entry.get("videoId")
        if entry_id == video_id:
            return cast(Dict[str, Any], entry)
        normalised_key = _normalise_id(str(key))
        if normalised_key == wanted:
            return cast(Dict[str, Any], entry)
        suffix = normalised_key[len(wanted) :] if normalised_key.startswith(wanted) else ""
        if suffix in {"long", "short", "s"}:
            return cast(Dict[str, Any], entry)
    return None


def _existing_result_errors(videos: Sequence[VideoConfig], result_path: Path) -> List[str]:
    """Refuse an unknown or different existing upload result unless forced."""

    try:
        result = json.loads(result_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [
            f"publish-result: existing result cannot be read safely: {exc}; "
            "use --force-new only if you intentionally want a new upload"
        ]

    errors: List[str] = []
    for video in videos:
        entry = _find_result_entry(result, video.id)
        if entry is None:
            errors.append(
                f"{video.id}: publish-result.json already exists but has no entry "
                "for this video; use --force-new only for an intentional new upload"
            )
            continue
        if entry.get("attemptState") == "pending":
            # A previous run wrote its attempt marker but never recorded a
            # completed upload. YouTube may already hold this video: refuse
            # until the creator checks Studio, even if the hash matches.
            errors.append(
                f"{video.id}: publish-result.json shows a pending upload attempt "
                "with no recorded video; inspect YouTube Studio before any retry; "
                "use --force-new only after that review"
            )
            continue
        recorded_hash = entry.get("fileSha256") or entry.get("fileHash")
        if not recorded_hash:
            errors.append(
                f"{video.id}: existing result has no file hash; use --force-new "
                "only after reviewing the previous upload"
            )
            continue
        try:
            actual_hash = _file_sha256(video.file)
        except OSError as exc:
            errors.append(f"{video.id}: cannot hash video file: {exc}")
            continue
        if recorded_hash != actual_hash:
            errors.append(
                f"{video.id}: publish-result.json has a different file hash; "
                "use --force-new only for an intentional new upload"
            )
    return errors


def load_publish_config(
    config_path: Path,
    *,
    base_dir: Optional[Path] = None,
    now: Optional[datetime] = None,
    publish_now: bool = False,
    force_new: bool = False,
) -> List[VideoConfig]:
    """Load and validate a single-video or pair config without API calls."""

    base = (base_dir or Path.cwd()).expanduser().resolve()
    path = Path(config_path).expanduser()
    if not path.is_absolute():
        path = base / path
    path = path.resolve()
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None or current_time.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    current_time = current_time.astimezone(timezone.utc)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ConfigValidationError([f"config: cannot read JSON: {exc}"]) from exc

    if not isinstance(data, dict):
        raise ConfigValidationError(["config: top level must be a JSON object"])

    if "videos" in data:
        raw_videos = data["videos"]
        if not isinstance(raw_videos, list) or not raw_videos:
            raise ConfigValidationError(["config: videos must be a non-empty array"])
    else:
        raw_videos = [data]

    videos: List[VideoConfig] = []
    errors: List[str] = []
    seen_ids = set()
    for index, raw_video in enumerate(raw_videos):
        if not isinstance(raw_video, dict):
            errors.append(f"videos[{index}]: entry must be a JSON object")
            continue
        label = (
            raw_video.get("id")
            if isinstance(raw_video.get("id"), str) and raw_video.get("id")
            else f"videos[{index}]"
        )
        try:
            video = validate_video(
                raw_video,
                base_dir=base,
                now=current_time,
                publish_now=publish_now,
                label=label,
            )
        except ConfigValidationError as exc:
            errors.extend(exc.errors)
            continue
        if video.id in seen_ids:
            errors.append(f"{video.id}: id: duplicate video id in config")
            continue
        seen_ids.add(video.id)
        videos.append(video)

    if errors:
        raise ConfigValidationError(errors)

    result_path = path.parent / "publish-result.json"
    if result_path.exists() and not force_new:
        errors.extend(_existing_result_errors(videos, result_path))
    if errors:
        raise ConfigValidationError(errors)
    return videos


def build_insert_request(video: VideoConfig) -> Dict[str, Any]:
    """Build the future videos.insert arguments without making a request."""

    status: Dict[str, Any] = {
        "privacyStatus": video.privacy_status,
        "selfDeclaredMadeForKids": video.self_declared_made_for_kids,
        "containsSyntheticMedia": video.contains_synthetic_media,
    }
    if video.publish_at is not None:
        status["publishAt"] = video.publish_at

    return {
        "part": "snippet,status",
        "notifySubscribers": video.notify_subscribers,
        "body": {
            "snippet": {
                "title": video.title,
                "description": video.description,
                "tags": list(video.tags),
                "categoryId": video.category_id,
            },
            "status": status,
        },
    }


def quota_estimate() -> Dict[str, Any]:
    """Return known quota costs; processing polls are intentionally variable."""

    return {
        "videosInsert": {"bucket": "videoUploads", "calls": 1},
        "thumbnailsSet": {"bucket": "sharedPool", "units": 50},
        "processingPolls": {
            "bucket": "sharedPool",
            "units": "variable; 1 unit per videos.list poll",
        },
        "note": "Known shared units exclude processing polls and any Stage-2 calls.",
    }


def dry_run_payload(videos: Sequence[VideoConfig]) -> Dict[str, Any]:
    """Create the JSON-safe output printed by --dry-run."""

    items = []
    for video in videos:
        items.append(
            {
                "id": video.id,
                "kind": video.kind,
                "files": {
                    "video": str(video.file),
                    "description": str(video.description_file),
                    "thumbnail": str(video.thumbnail_file),
                },
                "request": build_insert_request(video),
                "quotaEstimate": quota_estimate(),
            }
        )
    return {
        "dryRun": True,
        "apiCallsMade": 0,
        "videos": items,
        "summary": {
            "videoCount": len(videos),
            "videosInsertCalls": len(videos),
            "knownSharedUnitsExcludingPolls": 50 * len(videos),
        },
    }
