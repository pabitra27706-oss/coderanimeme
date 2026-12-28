#!/usr/bin/env python3
"""Strict full-automation pipeline: prepare -> validate -> private upload ->
processing/thumbnail finish -> optional captions -> optional publish/schedule
-> optional playlist -> website handoff files.

One authorized command runs the whole chain for one exact package. The
creator's remaining work per video is deliberately minimal:

1. record the demo + CodeType typing clips (physical recording), and
2. watch the final MP4s (Gate 3 — never skipped or inferred), then
3. run this one command (the agent supplies the exact command).

Safety model (strict by design):

* Gate 3: ``--gate3-approved`` is required for every run, and every config
  must additionally carry ``gate3Approved: true``. A manifest cannot approve
  itself (see prepare_batch.py).
* Private first: configs must be private. Upload uses the existing
  resumable-insert executor (pending attempt marker + run lock included);
  processing/thumbnail use the existing finisher. Publishing, captions and
  playlist steps happen only after those succeed, only with their own
  explicit flags, and only when the saved token carries the exact Stage-2
  scope set — verified *before* any upload quota is spent.
* Resume-safe: re-running the same command never re-uploads a recorded
  video, never re-applies a verified thumbnail, and refuses pending-attempt
  or hash-mismatched records until YouTube Studio has been checked.
* No blind retries on non-idempotent writes (thumbnail set, captions
  insert, videos.update, playlist insert each fire exactly once per run
  after a read-check; failures stop the pipeline with state saved).
* Dry-run is the default: without ``--execute`` the pipeline only prepares
  (local files), validates and prints the plan/ quota estimate with
  ``apiCallsMade: 0`` and never loads credentials.

Stage-2 one-time setup (deliberate broader_scope consent) is documented in
tools/youtube/README.md: ``python3 -m tools.youtube.auth --stage2 ...``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

try:
    from .auth import (
        DEFAULT_SCOPES,
        STAGE2_SCOPES,
        AuthError,
        load_or_consent,
    )
    from .config import (
        ConfigValidationError,
        VideoConfig,
        load_publish_config,
    )
    from .drive_validate import ValidationError as DriveValidationError
    from .drive_validate import download_package, fetch_manifest
    from .finish import FinishError, execute_finish, prepare_finish
    from .prepare_batch import PrepareError, prepare_batch
    from .progress import ProgressUI
    from .upload import UploadError, execute_publish, publish_result_path
except ImportError:  # pragma: no cover - direct script execution
    from auth import DEFAULT_SCOPES, STAGE2_SCOPES, AuthError, load_or_consent  # type: ignore
    from config import ConfigValidationError, VideoConfig, load_publish_config  # type: ignore
    from drive_validate import ValidationError as DriveValidationError  # type: ignore
    from drive_validate import download_package, fetch_manifest  # type: ignore
    from finish import FinishError, execute_finish, prepare_finish  # type: ignore
    from prepare_batch import PrepareError, prepare_batch  # type: ignore
    from progress import ProgressUI  # type: ignore
    from upload import UploadError, execute_publish, publish_result_path  # type: ignore


CAPTION_LANGUAGE = "en"
CAPTION_NAME = "CoderAnimeMe English"


class PipelineError(RuntimeError):
    """A safe-to-display pipeline refusal/failure (no credential material)."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass
class PipelineOptions:
    config_paths: Tuple[Path, ...] = ()
    manifest_path: Optional[Path] = None
    output_config: Optional[Path] = None
    package_dir: Optional[Path] = None
    drive_manifest: Optional[Path] = None
    drive_manifest_id: Optional[str] = None
    progress: bool = True
    base_dir: Path = Path(".")
    gate3_approved: bool = False
    execute: bool = False
    allow_live_pipeline: bool = False
    allow_live_publish: bool = False
    secrets_dir: Optional[Path] = None
    apply_thumbnail: bool = True
    upload_captions: bool = False
    add_to_playlist: bool = False
    publish_now: bool = False
    publish_at: Optional[str] = None
    result_path: Optional[Path] = None
    max_polls: int = 60
    poll_interval: float = 45.0
    max_attempts: int = 2
    now: Optional[datetime] = None


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------


def _now_utc(options: PipelineOptions) -> datetime:
    current = options.now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise PipelineError("now must be timezone-aware", exit_code=2)
    return current.astimezone(timezone.utc)


def _parse_future_rfc3339(value: str, now: datetime) -> datetime:
    text = value.strip()
    if " " in text:
        raise PipelineError(
            "publishAt must use the RFC-3339 'T' separator", exit_code=2
        )
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise PipelineError(f"publishAt is not valid RFC-3339: {exc}", exit_code=2) from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PipelineError(
            "publishAt must include Z or an explicit UTC offset", exit_code=2
        )
    parsed = parsed.astimezone(timezone.utc)
    if parsed <= now:
        raise PipelineError("publishAt must be strictly in the future", exit_code=2)
    return parsed


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _timestamp(now: datetime) -> str:
    return now.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _safe_error(exc: BaseException) -> str:
    """Credential-free error text: our sanitized errors verbatim, else type."""
    if isinstance(exc, PipelineError):
        return str(exc)
    if isinstance(exc, ConfigValidationError):
        return "\n".join(exc.errors)
    if isinstance(
        exc,
        (UploadError, FinishError, AuthError, PrepareError, DriveValidationError),
    ):
        return str(exc)
    status = getattr(getattr(exc, "resp", None), "status", None)
    detail = f" HTTP {status}" if isinstance(status, int) else ""
    return f"{type(exc).__name__}{detail}"


def _write_json_atomic(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=path.name + ".", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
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


def _read_json_object(path: Path) -> Dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PipelineError(f"cannot read JSON safely: {path}") from exc
    if not isinstance(data, dict):
        raise PipelineError(f"JSON top level must be an object: {path}")
    return data


def _required_scopes(options: PipelineOptions) -> Tuple[str, ...]:
    if options.upload_captions or options.add_to_playlist or options.publish_now or options.publish_at:
        return STAGE2_SCOPES
    return DEFAULT_SCOPES


def _scope_label(scopes: Sequence[str]) -> str:
    names = []
    for scope in scopes:
        names.append(scope.rsplit("/", 1)[-1])
    return " + ".join(names)


# --------------------------------------------------------------------------
# Option validation (strict, fail-closed)
# --------------------------------------------------------------------------


def validate_options(options: PipelineOptions) -> List[str]:
    errors: List[str] = []
    now = options.now or datetime.now(timezone.utc)

    if options.gate3_approved is not True:
        errors.append(
            "--gate3-approved is required: watch every final MP4 end-to-end "
            "first (Gate 3 is never inferred)"
        )
    has_manifest_source = options.manifest_path is not None or options.output_config is not None
    if has_manifest_source and options.config_paths:
        errors.append("choose either --manifest/--output or --config, not both")
    if options.manifest_path is not None and options.output_config is None:
        errors.append("--output is required with --manifest")
    if options.manifest_path is None and options.output_config is not None:
        errors.append("--manifest is required with --output")
    if not has_manifest_source and not options.config_paths:
        errors.append("provide --manifest/--output or at least one --config")

    if options.publish_now and options.publish_at:
        errors.append("--publish-now and --publish-at are mutually exclusive")
    if options.publish_at is not None:
        try:
            _parse_future_rfc3339(options.publish_at, now.astimezone(timezone.utc))
        except PipelineError as exc:
            errors.append(str(exc))
        except Exception as exc:  # naive injected now etc.
            errors.append(f"publishAt check failed: {type(exc).__name__}")

    if not options.execute and (options.allow_live_pipeline or options.allow_live_publish):
        errors.append(
            "live-authorization flags require --execute; a plan run takes no "
            "live flags (choose exactly one mode)"
        )
    if options.execute and not options.allow_live_pipeline:
        errors.append(
            "live execution requires both --execute and --allow-live-pipeline"
        )
    if (
        options.execute
        and (options.publish_now or options.publish_at)
        and not options.allow_live_publish
    ):
        errors.append(
            "publishing/scheduling in the pipeline also requires "
            "--allow-live-publish"
        )
    if options.execute and options.secrets_dir is None:
        errors.append("--secrets-dir is required for live execution")
    if options.add_to_playlist and not (options.publish_now or options.publish_at):
        errors.append(
            "--add-to-playlist requires --publish-now or --publish-at "
            "(strict order: publish/schedule first, playlist second)"
        )
    if options.drive_manifest is not None and options.package_dir is None:
        errors.append("--package-dir is required with --drive-manifest")
    if options.drive_manifest_id is not None:
        if not isinstance(options.drive_manifest_id, str) or not options.drive_manifest_id.strip():
            errors.append("--drive-manifest-id must be a non-empty Drive file ID")
        if options.package_dir is None:
            errors.append("--package-dir is required with --drive-manifest-id")
        if options.drive_manifest is not None:
            errors.append(
                "choose either --drive-manifest-id (fetch the manifest from "
                "Drive) or --drive-manifest (local copy), not both"
            )
    if type(options.progress) is not bool:
        errors.append("progress must be boolean")
    if type(options.max_polls) is not int or options.max_polls <= 0:
        errors.append("max_polls must be a positive integer")
    if (
        isinstance(options.poll_interval, bool)
        or not isinstance(options.poll_interval, (int, float))
        or options.poll_interval < 0
    ):
        errors.append("poll_interval must be a non-negative number")
    if type(options.max_attempts) is not int or options.max_attempts < 0:
        errors.append("max_attempts must be a non-negative integer")
    return errors


# --------------------------------------------------------------------------
# Package loading + existing-record state (resume logic)
# --------------------------------------------------------------------------

Package = Tuple[Path, List[VideoConfig]]


def _resolve(path: Path, base_dir: Path) -> Path:
    candidate = Path(path).expanduser()
    if not candidate.is_absolute():
        candidate = Path(base_dir).expanduser().resolve() / candidate
    return candidate.resolve()


def _load_packages(
    config_paths: Sequence[Path], options: PipelineOptions, now: datetime
) -> Tuple[List[Package], Dict[Path, Path]]:
    """Load configs; return (packages, effective base_dir per config).

    Relative asset paths in a prepared config are relative to the config's
    own directory, while hand-written configs may be relative to
    --base-dir. Try --base-dir first, then the config directory; whichever
    validates is remembered per package (finish.py needs the same base).
    """
    packages: List[Package] = []
    bases: Dict[Path, Path] = {}
    errors: List[str] = []
    seen_ids: Dict[str, Path] = {}
    seen_results: Dict[Path, Path] = {}
    for raw_path in config_paths:
        config_path = _resolve(Path(raw_path), options.base_dir)
        result_path = publish_result_path(config_path)
        previous = seen_results.get(result_path)
        if previous is not None:
            errors.append(
                f"{config_path}: result file {result_path} is also used by "
                f"{previous}; use separate package folders or one combined config"
            )
        else:
            seen_results[result_path] = config_path
        # force_new bypasses the loader's existing-result refusal only so
        # the pipeline can inspect/resume records itself (below). Strict
        # state checks then decide new vs resume vs refuse.
        videos = None
        effective_base = Path(options.base_dir)
        try:
            videos = load_publish_config(
                config_path, base_dir=options.base_dir, now=now, force_new=True
            )
        except ConfigValidationError as first_exc:
            if config_path.parent != Path(options.base_dir).resolve():
                try:
                    videos = load_publish_config(
                        config_path,
                        base_dir=config_path.parent,
                        now=now,
                        force_new=True,
                    )
                    effective_base = config_path.parent
                except ConfigValidationError:
                    errors.extend(
                        f"{config_path}: {e}" for e in first_exc.errors
                    )
                    continue
            else:
                errors.extend(f"{config_path}: {e}" for e in first_exc.errors)
                continue
        if videos is None:
            continue
        bases[config_path] = effective_base
        for video in videos:
            if video.privacy_status != "private":
                errors.append(
                    f"{video.id}: pipeline requires private configs "
                    "(publishing happens only as the final explicit stage)"
                )
            if video.publish_at is not None:
                errors.append(
                    f"{video.id}: config publishAt is not allowed in the "
                    "pipeline; scheduling is owned by --publish-at so it can "
                    "only be applied after processing/thumbnail succeed"
                )
            if video.id in seen_ids:
                errors.append(
                    f"{video.id}: duplicate video id across configs "
                    f"{seen_ids[video.id]} and {config_path}"
                )
            else:
                seen_ids[video.id] = config_path
        if options.add_to_playlist:
            for video in videos:
                if not video.playlist_id:
                    errors.append(
                        f"{video.id}: --add-to-playlist requires playlistId "
                        "in the config"
                    )
        packages.append((config_path, list(videos)))
    if errors:
        raise PipelineError("\n".join(errors), exit_code=2)
    return packages, bases


def _record_for(result: Dict[str, Any], video_id: str) -> Optional[Dict[str, Any]]:
    videos = result.get("videos")
    if isinstance(videos, dict):
        entry = videos.get(video_id)
        if isinstance(entry, dict):
            return entry
    return None


def _existing_state(
    packages: Sequence[Package],
) -> Dict[str, Dict[str, Any]]:
    """Map config video id -> {state: new|uploaded, record, resultPath}."""
    states: Dict[str, Dict[str, Any]] = {}
    for config_path, videos in packages:
        result_path = publish_result_path(config_path)
        result: Optional[Dict[str, Any]] = None
        if result_path.exists():
            result = _read_json_object(result_path)
            if not isinstance(result.get("videos"), dict):
                raise PipelineError(
                    f"publish-result.json has an unsupported shape: {result_path}"
                )
        for video in videos:
            if result is None:
                states[video.id] = {
                    "state": "new",
                    "record": None,
                    "resultPath": result_path,
                    "configPath": config_path,
                }
                continue
            entry = _record_for(result, video.id)
            if entry is None:
                raise PipelineError(
                    f"{video.id}: publish-result.json exists but has no entry "
                    "for this video; refusing (inspect the package/Studio)"
                )
            if entry.get("attemptState") == "pending":
                raise PipelineError(
                    f"{video.id}: a previous upload attempt is pending with no "
                    "recorded video; inspect YouTube Studio before any retry — "
                    "the pipeline will not guess"
                )
            youtube_id = entry.get("videoId")
            if not isinstance(youtube_id, str) or not youtube_id:
                raise PipelineError(
                    f"{video.id}: publish-result.json entry has no videoId; refusing"
                )
            expected_url = f"https://www.youtube.com/watch?v={youtube_id}"
            if entry.get("url") != expected_url:
                raise PipelineError(
                    f"{video.id}: publish-result.json URL does not match its videoId"
                )
            if entry.get("fileSha256") != _sha256(video.file):
                raise PipelineError(
                    f"{video.id}: video file changed since its recorded upload; "
                    "refusing to resume or re-upload a different file under "
                    "the same package"
                )
            states[video.id] = {
                "state": "uploaded",
                "record": entry,
                "resultPath": result_path,
                "configPath": config_path,
            }
    return states


def _read_publish_record(config_path: Path, video_id: str) -> Dict[str, Any]:
    result_path = publish_result_path(config_path)
    result = _read_json_object(result_path)
    entry = _record_for(result, video_id)
    if entry is None:
        raise PipelineError(f"{video_id}: no publish-result entry for {video_id}")
    return entry


def _update_publish_record(
    config_path: Path, video_id: str, **fields: Any
) -> Dict[str, Any]:
    """Persist selected publish-result fields (e.g. captionsUploaded).

    Deliberately never used for publishedAt: finish.py refuses already-
    published records, and the pipeline tracks publish state in its own
    pipeline-result.json so a published video can still resume safely.
    """
    result_path = publish_result_path(config_path)
    result = _read_json_object(result_path)
    entry = _record_for(result, video_id)
    if entry is None:
        raise PipelineError(f"{video_id}: no publish-result entry for {video_id}")
    entry.update(fields)
    _write_json_atomic(result_path, result)
    return entry


# --------------------------------------------------------------------------
# Prepare step (manifest -> combined config), resume-aware
# --------------------------------------------------------------------------


def _prepare_step(options: PipelineOptions, now: datetime) -> List[Path]:
    if options.manifest_path is None:
        return [_resolve(p, options.base_dir) for p in options.config_paths]
    manifest_path = _resolve(options.manifest_path, options.base_dir)
    output_path = _resolve(options.output_config, options.base_dir)  # type: ignore[arg-type]
    if output_path.exists():
        # Resume: a previous run already prepared this package. Reuse it only
        # when it still describes exactly the manifest's videos.
        manifest = _read_json_object(manifest_path)
        manifest_ids = [
            entry.get("id")
            for entry in manifest.get("videos", [])
            if isinstance(entry, dict)
        ]
        try:
            # Prepared configs are output-directory-relative by construction.
            videos = load_publish_config(
                output_path, base_dir=output_path.parent, now=now, force_new=True
            )
        except ConfigValidationError as exc:
            raise PipelineError(_safe_error(exc), exit_code=2) from exc
        if [v.id for v in videos] != manifest_ids:
            raise PipelineError(
                "prepared config already exists but its video ids do not match "
                "the manifest; refusing to reuse or overwrite it"
            )
        return [output_path]
    try:
        prepare_batch(
            manifest_path, output_path, gate3_approved=True, now=now
        )
    except (PrepareError, ConfigValidationError, OSError, ValueError) as exc:
        raise PipelineError(_safe_error(exc), exit_code=2) from exc
    return [output_path]


# --------------------------------------------------------------------------
# Stage helpers (captions / publish / playlist) — injectable service only
# --------------------------------------------------------------------------


def _make_media(media_factory: Optional[Callable[..., Any]], path: Path) -> Any:
    mimetype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    if media_factory is not None:
        return media_factory(str(path), mimetype=mimetype, resumable=False)
    from googleapiclient.http import MediaFileUpload

    return MediaFileUpload(str(path), mimetype=mimetype, resumable=False)


def _read_video_item(service: Any, youtube_id: str) -> Dict[str, Any]:
    request = service.videos().list(
        part="snippet,status,contentDetails", id=youtube_id
    )
    response = request.execute()
    if not isinstance(response, dict) or not isinstance(response.get("items"), list):
        raise PipelineError("YouTube returned an invalid video-read response")
    items = response["items"]
    if len(items) != 1 or not isinstance(items[0], dict) or items[0].get("id") != youtube_id:
        raise PipelineError("YouTube did not return exactly the requested video")
    return items[0]


def _ensure_captions(
    service: Any,
    video: VideoConfig,
    youtube_id: str,
    media_factory: Optional[Callable[..., Any]],
) -> Dict[str, Any]:
    if video.captions_file is None:
        return {"state": "skipped", "reason": "no captionsFile in config"}
    try:
        listing = service.captions().list(
            part="snippet", videoId=youtube_id
        ).execute()
    except Exception as exc:
        raise PipelineError(
            f"captions list failed for {video.id} ({_safe_error(exc)})"
        ) from exc
    items = listing.get("items", []) if isinstance(listing, dict) else []
    if isinstance(items, list):
        for item in items:
            if not isinstance(item, dict):
                continue
            snippet = item.get("snippet", {}) if isinstance(item.get("snippet"), dict) else {}
            if snippet.get("language") == CAPTION_LANGUAGE:
                return {"state": "present", "captionId": item.get("id")}
    try:
        media = _make_media(media_factory, video.captions_file)
        response = service.captions().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": youtube_id,
                    "language": CAPTION_LANGUAGE,
                    "name": CAPTION_NAME,
                    "isDraft": False,
                }
            },
            media_body=media,
        ).execute()
    except Exception as exc:
        # Never blind-retry a captions insert: the track may exist.
        raise PipelineError(
            f"captions insert failed for {video.id} (attempted once; check "
            f"Studio captions/tracks before any retry) ({_safe_error(exc)})"
        ) from exc
    caption_id = response.get("id") if isinstance(response, dict) else None
    if not isinstance(caption_id, str) or not caption_id:
        raise PipelineError(f"captions insert for {video.id} returned no caption id")
    return {"state": "uploaded", "captionId": caption_id}


def _ensure_published(
    service: Any,
    video: VideoConfig,
    youtube_id: str,
    options: PipelineOptions,
    now: datetime,
) -> Dict[str, Any]:
    scheduled_dt: Optional[datetime] = None
    schedule_in_past = False
    if options.publish_at is not None:
        try:
            scheduled_dt = _parse_future_rfc3339(options.publish_at, now)
        except PipelineError:
            # Resume after the scheduled moment: YouTube may already have
            # published it. Read first (below) and recognise that instead of
            # refusing outright; a still-private video re-raises the error.
            schedule_in_past = True
        target_privacy = "private"
        target_state = "scheduled"
    else:
        target_privacy = "public"
        target_state = "published"

    try:
        current = _read_video_item(service, youtube_id)
    except PipelineError:
        raise
    except Exception as exc:
        raise PipelineError(
            f"publish pre-read failed for {video.id} ({_safe_error(exc)})"
        ) from exc
    if schedule_in_past:
        past_status = current.get("status") if isinstance(current.get("status"), dict) else {}
        if past_status.get("privacyStatus") == "public":
            return {
                "state": "published",
                "privacyStatus": "public",
                "alreadyDone": True,
                "note": "scheduled time passed and YouTube already published it",
            }
        raise PipelineError(
            f"publishAt for {video.id} is no longer in the future and the "
            "video is not published; choose a new future time"
        )
    snippet_cur = current.get("snippet") if isinstance(current.get("snippet"), dict) else {}
    status_cur = current.get("status") if isinstance(current.get("status"), dict) else {}

    # Already done (resume)? Verify instead of sending a second update.
    if target_state == "published" and status_cur.get("privacyStatus") == "public":
        return {"state": "published", "privacyStatus": "public", "alreadyDone": True}
    if target_state == "scheduled" and status_cur.get("privacyStatus") == "private":
        existing_at = status_cur.get("publishAt")
        if isinstance(existing_at, str) and existing_at.strip():
            try:
                existing_dt = _parse_future_rfc3339(existing_at, now)
            except PipelineError:
                existing_dt = None
            if existing_dt == scheduled_dt:
                return {
                    "state": "scheduled",
                    "privacyStatus": "private",
                    "publishAt": options.publish_at,
                    "alreadyDone": True,
                }

    # videos.update replaces whole parts: resend the complete snippet/status
    # we intend. containsSyntheticMedia is NOT returned by videos.list, so it
    # must be resent from the Gate-3-approved config (never dropped).
    snippet: Dict[str, Any] = {
        "title": snippet_cur.get("title", video.title),
        "description": snippet_cur.get("description", video.description),
        "tags": snippet_cur.get("tags", list(video.tags)),
        "categoryId": snippet_cur.get("categoryId", video.category_id),
    }
    for optional in ("defaultLanguage", "defaultAudioLanguage"):
        if snippet_cur.get(optional):
            snippet[optional] = snippet_cur[optional]
    status: Dict[str, Any] = {
        "privacyStatus": target_privacy,
        "selfDeclaredMadeForKids": video.self_declared_made_for_kids,
        "containsSyntheticMedia": video.contains_synthetic_media,
    }
    if scheduled_dt is not None:
        status["publishAt"] = options.publish_at
    if status_cur.get("license"):
        status["license"] = status_cur["license"]

    try:
        service.videos().update(
            part="snippet,status",
            body={"id": youtube_id, "snippet": snippet, "status": status},
        ).execute()
    except Exception as exc:
        raise PipelineError(
            f"publish update for {video.id} failed (attempted once; verify "
            f"privacy in Studio before any retry) ({_safe_error(exc)})"
        ) from exc

    verified = _read_video_item(service, youtube_id)
    verified_status = (
        verified.get("status") if isinstance(verified.get("status"), dict) else {}
    )
    observed = verified_status.get("privacyStatus")
    if observed != target_privacy:
        raise PipelineError(
            f"publish for {video.id} could not be verified "
            f"(privacyStatus={observed!r}); inspect Studio before retrying"
        )
    result: Dict[str, Any] = {
        "state": target_state,
        "privacyStatus": target_privacy,
        "alreadyDone": False,
    }
    if scheduled_dt is not None:
        observed_at = verified_status.get("publishAt")
        observed_dt = None
        if isinstance(observed_at, str) and observed_at.strip():
            try:
                observed_dt = _parse_future_rfc3339(observed_at, now)
            except PipelineError:
                observed_dt = None
        if observed_dt != scheduled_dt:
            raise PipelineError(
                f"schedule for {video.id} could not be verified "
                f"(publishAt={observed_at!r}); inspect Studio before retrying"
            )
        result["publishAt"] = options.publish_at
    return result


def _playlist_contains(service: Any, playlist_id: str, youtube_id: str) -> bool:
    token: Optional[str] = None
    for _page in range(20):
        kwargs: Dict[str, Any] = {
            "part": "snippet,contentDetails",
            "playlistId": playlist_id,
            "maxResults": 50,
        }
        if token:
            kwargs["pageToken"] = token
        response = service.playlistItems().list(**kwargs).execute()
        if not isinstance(response, dict):
            raise PipelineError("playlistItems.list returned an invalid response")
        for item in response.get("items", []) or []:
            if not isinstance(item, dict):
                continue
            snippet = item.get("snippet") if isinstance(item.get("snippet"), dict) else {}
            resource = snippet.get("resourceId") if isinstance(snippet.get("resourceId"), dict) else {}
            details = item.get("contentDetails") if isinstance(item.get("contentDetails"), dict) else {}
            if resource.get("videoId") == youtube_id or details.get("videoId") == youtube_id:
                return True
        token = response.get("nextPageToken")
        if not token:
            return False
    raise PipelineError("playlist scan exceeded 20 pages; refusing to guess")


def _ensure_playlist_item(
    service: Any, video: VideoConfig, youtube_id: str
) -> Dict[str, Any]:
    playlist_id = video.playlist_id
    if not playlist_id:
        raise PipelineError(f"{video.id}: no playlistId in config")
    try:
        if _playlist_contains(service, playlist_id, youtube_id):
            return {"state": "present", "playlistId": playlist_id}
        response = service.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": youtube_id},
                }
            },
        ).execute()
    except PipelineError:
        raise
    except Exception as exc:
        raise PipelineError(
            f"playlist insert failed for {video.id} (attempted once; check "
            f"the playlist in Studio before any retry) ({_safe_error(exc)})"
        ) from exc
    if not isinstance(response, dict) or not response.get("id"):
        raise PipelineError(f"playlist insert for {video.id} returned no item id")
    if not _playlist_contains(service, playlist_id, youtube_id):
        raise PipelineError(
            f"playlist insert for {video.id} could not be verified; inspect Studio"
        )
    return {"state": "added", "playlistId": playlist_id, "playlistItemId": response.get("id")}


# --------------------------------------------------------------------------
# Website handoff files (generated in the package; Phase 7 commits them)
# --------------------------------------------------------------------------


def build_site_record(
    video: VideoConfig,
    youtube_id: str,
    url: str,
    *,
    publish_state: str,
    publish_at: Optional[str],
    now: datetime,
) -> Dict[str, Any]:
    if publish_at:
        try:
            date_published = _parse_future_rfc3339(publish_at, now - _one_day()).date().isoformat()
        except PipelineError:
            date_published = now.date().isoformat()
    else:
        date_published = now.date().isoformat()
    thumbnail_destination = (
        f"assets/images/videos/{video.id}/thumbnail-short.jpg"
        if video.kind == "short"
        else f"assets/images/videos/{video.id}/thumbnail-final.jpg"
    )
    language = "python" if video.file.suffix.lower() == ".py" else "text"
    return {
        "id": video.id,
        "title": video.title,
        "description": video.description.strip(),
        "longDescription": video.description.strip(),
        "category": "short" if video.kind == "short" else "tutorial",
        "tags": list(video.tags),
        "thumbnail": thumbnail_destination,
        "youtubeUrl": url,
        "youtubeId": youtube_id,
        "datePublished": date_published,
        "duration": None,
        "relatedProject": None,
        "sourceRepo": "https://github.com/pabitra27706-oss",
        "hasLiveLink": False,
        "liveLink": None,
        "folderLink": None,
        "files": [
            {
                "name": video.file.name,
                "path": f"assets/code/video/{video.id}/{video.file.name}",
                "language": language,
            }
        ],
        "_handoff": {
            "publishState": publish_state,
            "publishAt": publish_at,
            "thumbnailSource": str(video.thumbnail_file),
            "thumbnailDestination": thumbnail_destination,
            "codeSource": str(video.file),
            "codeDestination": f"assets/code/video/{video.id}/{video.file.name}",
            "note": (
                "Phase 7 (agent/creator): copy code + thumbnail to the "
                "destinations, register this id in assets/data/index.json, "
                "validate JSON, commit on the current branch. Do not commit "
                "while publishState is private."
            ),
        },
    }


def _one_day():
    from datetime import timedelta

    return timedelta(days=1)


# --------------------------------------------------------------------------
# Plan payload (dry-run)
# --------------------------------------------------------------------------


def _plan_payload(
    options: PipelineOptions,
    packages: Sequence[Package],
    states: Dict[str, Dict[str, Any]],
    now: datetime,
) -> Dict[str, Any]:
    scopes = _required_scopes(options)
    known_shared = 0
    items = []
    for config_path, videos in packages:
        for video in videos:
            shared = 0
            if options.apply_thumbnail:
                shared += 50 + 1  # thumbnails.set + one verification read
            if options.upload_captions:
                shared += 1 + 400  # captions list + insert
            if options.publish_now or options.publish_at:
                shared += 2 + 50  # pre/post reads + videos.update
            if options.add_to_playlist:
                shared += 1 + 50  # playlistItems list + insert (+verify list)
            known_shared += shared
            state = states.get(video.id, {})
            record = state.get("record") if isinstance(state.get("record"), dict) else None
            items.append(
                {
                    "id": video.id,
                    "kind": video.kind,
                    "config": str(config_path),
                    "resultFile": str(publish_result_path(config_path)),
                    "existingState": state.get("state", "new"),
                    "youtubeVideoId": (record or {}).get("videoId"),
                    "url": (record or {}).get("url"),
                    "thumbnailApplied": bool((record or {}).get("thumbnailApplied")),
                    "knownSharedUnitsExcludingPolls": shared,
                }
            )
    return {
        "dryRun": True,
        "apiCallsMade": 0,
        "pipeline": {
            "execute": bool(options.execute),
            "requiredScopes": _scope_label(scopes),
            "stage2Required": scopes == STAGE2_SCOPES,
            "applyThumbnail": bool(options.apply_thumbnail),
            "uploadCaptions": bool(options.upload_captions),
            "addToPlaylist": bool(options.add_to_playlist),
            "publish": (
                "scheduled"
                if options.publish_at
                else ("public" if options.publish_now else "keep-private")
            ),
            "publishAt": options.publish_at,
            "stages": [
                "prepare",
                "validate(zero-call)",
                "private-upload(resumable)",
                "processing-poll",
                "thumbnail-set+verify",
                "captions(optional)",
                "publish/schedule(optional)",
                "playlist(optional)",
                "site-handoff-files",
            ],
        },
        "videos": items,
        "summary": {
            "configCount": len(packages),
            "videoCount": len(items),
            "videosInsertCalls": sum(
                1 for i in items if i["existingState"] == "new"
            ),
            "knownSharedUnitsExcludingPolls": known_shared,
            "note": (
                "Processing polls cost 1 shared unit per videos.list read "
                "(variable; at least one confirmation read per video when "
                "resuming a finished thumbnail). Uploads use the separate "
                "Video Uploads bucket (1 call each)."
            ),
        },
        "plannedAt": _timestamp(now),
    }


# --------------------------------------------------------------------------
# Main orchestration
# --------------------------------------------------------------------------


def _default_downloader(
    package_dir: Path, manifest_path: Path, progress: Any = None
) -> None:
    download_package(package_dir, manifest_path, progress)


def _default_credentials_loader(secrets_dir: Path, scopes: Sequence[str]) -> Any:
    return load_or_consent(
        Path(secrets_dir), scopes=tuple(scopes), allow_consent=False
    )


def _default_service_factory(credentials: Any) -> Any:
    from googleapiclient.discovery import build

    return build("youtube", "v3", credentials=credentials, cache_discovery=False)


def run_pipeline(
    options: PipelineOptions,
    *,
    credentials_loader: Optional[Callable[..., Any]] = None,
    service_factory: Optional[Callable[[Any], Any]] = None,
    media_factory: Optional[Callable[..., Any]] = None,
    sleep: Callable[[float], None] = time.sleep,
    downloader: Optional[Callable[[Path, Path], None]] = None,
    progress_ui: Optional[ProgressUI] = None,
) -> Dict[str, Any]:
    """Run (or plan) the strict pipeline. Returns JSON-safe summary dict."""
    errors = validate_options(options)
    if errors:
        raise PipelineError("\n".join(errors), exit_code=2)
    now = _now_utc(options)
    base_dir = Path(options.base_dir).expanduser().resolve()
    ui = progress_ui if progress_ui is not None else ProgressUI(
        enabled=options.progress
    )

    # 1. Optional Drive download (pinned, hashed) — same rules as drive_validate.
    #    --drive-manifest-id first fetches the manifest itself from Drive, so
    #    the creator needs no manual curl/copy step before running.
    fetch_via_drive_id = options.drive_manifest_id is not None
    if fetch_via_drive_id or options.drive_manifest is not None:
        package_dir = Path(options.package_dir).expanduser().resolve()  # type: ignore[arg-type]
        try:
            if fetch_via_drive_id:
                ui.stage("Fetching manifest from Drive")
                manifest_path = fetch_manifest(
                    options.drive_manifest_id, package_dir, ui  # type: ignore[arg-type]
                )
            else:
                manifest_path = Path(options.drive_manifest).expanduser()  # type: ignore[arg-type]
            ui.stage("Downloading package from Drive (pinned + SHA-256 verified)")
            if downloader is not None:
                downloader(package_dir, manifest_path)
            else:
                _default_downloader(package_dir, manifest_path, ui)
            ui.done("Drive package ready")
        except (DriveValidationError, OSError, ValueError) as exc:
            raise PipelineError(_safe_error(exc), exit_code=2) from exc

    # 2. Prepare (manifest) or take configs; 3. validate + resume-state checks.
    config_paths = _prepare_step(options, now)
    packages, package_bases = _load_packages(config_paths, options, now)
    states = _existing_state(packages)

    result_path = (
        Path(options.result_path).expanduser().resolve()
        if options.result_path is not None
        else publish_result_path(packages[0][0]).parent / "pipeline-result.json"
        if packages
        else base_dir / "pipeline-result.json"
    )

    if not options.execute:
        payload = _plan_payload(options, packages, states, now)
        ui.done("Dry-run plan complete — zero API calls made")
        return payload

    # 4. Credential preflight: token must cover required scopes BEFORE quota.
    ui.stage("Checking saved login")
    secrets_dir = Path(options.secrets_dir).expanduser()  # type: ignore[arg-type]
    required_scopes = _required_scopes(options)
    try:
        loader = credentials_loader or _default_credentials_loader
        credentials = loader(secrets_dir, required_scopes)
    except (AuthError, OSError) as exc:
        raise PipelineError(_safe_error(exc)) from exc
    if credentials is None:
        raise PipelineError("no saved OAuth credentials were loaded")
    try:
        factory = service_factory or _default_service_factory
        service = factory(credentials)
    except Exception as exc:
        raise PipelineError(_safe_error(exc)) from exc
    if service is None:
        raise PipelineError("no YouTube service was created")
    ui.done("Login ready — scopes verified")

    def injected_credentials(_path: Path) -> Any:
        return credentials

    def injected_service(_creds: Any) -> Any:
        return service

    # 5. Pipeline state (resume-aware), saved before the first live stage.
    state_data: Dict[str, Any] = {"pipelineVersion": 1, "videos": {}}
    if result_path.exists():
        existing = _read_json_object(result_path)
        if isinstance(existing.get("videos"), dict):
            state_data = existing
    state_data["updatedAt"] = _timestamp(now)
    state_data["requiredScopes"] = _scope_label(required_scopes)

    def video_state(video_id: str) -> Dict[str, Any]:
        videos_map = state_data.setdefault("videos", {})
        entry = videos_map.get(video_id)
        if not isinstance(entry, dict):
            entry = {"id": video_id, "stages": {}}
            videos_map[video_id] = entry
        entry.setdefault("stages", {})
        return entry

    def save_state() -> None:
        state_data["updatedAt"] = _timestamp(_now_utc(options))
        _write_json_atomic(result_path, state_data)

    for config_path, videos in packages:
        for video in videos:
            entry = video_state(video.id)
            entry["configPath"] = str(config_path)
            entry["resultFile"] = str(publish_result_path(config_path))
            entry["fileSha256"] = _sha256(video.file)
            entry["fileSize"] = video.file.stat().st_size
            entry["stages"].update(
                {"prepared": True, "validated": True}
            )
            record = states[video.id].get("record")
            if states[video.id]["state"] == "uploaded" and isinstance(record, dict):
                entry["stages"]["uploaded"] = True
                entry["youtubeVideoId"] = record.get("videoId")
                entry["url"] = record.get("url")
    save_state()

    def fail(video_id: str, stage: str, exc: BaseException) -> PipelineError:
        entry = video_state(video_id)
        entry["stages"][stage] = "failed"
        entry["failedStage"] = stage
        entry["error"] = _safe_error(exc)
        save_state()
        ui.fail(f"{video_id} · {stage}", _safe_error(exc))
        return PipelineError(
            f"pipeline stopped at stage '{stage}' for {video_id}: "
            f"{_safe_error(exc)}; state saved in {result_path} — fix the cause "
            "and re-run the same command to resume (completed stages are skipped)"
        )

    # 6. Upload only videos with no recorded upload (resume-safe).
    for config_path, videos in packages:
        new_videos = [v for v in videos if states[v.id]["state"] == "new"]
        if not new_videos:
            continue
        try:
            for video in new_videos:
                ui.stage(f"Uploading {video.id} (private, resumable)")
            execute_publish(
                config_path,
                new_videos,
                allow_live_upload=True,
                secrets_dir=secrets_dir,
                force_new=True,
                credentials_loader=injected_credentials,
                service_factory=injected_service,
                media_factory=media_factory,
                sleep=lambda s: ui.wait(
                    s, "Uploading — retrying after a network hiccup", sleeper=sleep
                ),
                on_progress=lambda _video, done, total: ui.bytes_bar(
                    f"Uploading {_video.id}", done, total
                ),
            )
            for video in new_videos:
                ui.done(f"Uploaded {video.id}")
        except (UploadError, AuthError, OSError) as exc:
            raise fail(new_videos[0].id, "uploaded", exc) from exc
        except Exception as exc:
            raise fail(new_videos[0].id, "uploaded", exc) from exc
        for video in new_videos:
            record = _read_publish_record(config_path, video.id)
            entry = video_state(video.id)
            entry["stages"]["uploaded"] = True
            entry["youtubeVideoId"] = record.get("videoId")
            entry["url"] = record.get("url")
            states[video.id] = {
                "state": "uploaded",
                "record": record,
                "resultPath": publish_result_path(config_path),
                "configPath": config_path,
            }
        save_state()

    # 7. Per-video: finish -> captions -> publish -> playlist -> site files.
    site_records: List[Dict[str, Any]] = []
    for config_path, videos in packages:
        for video in videos:
            entry = video_state(video.id)
            record = _read_publish_record(config_path, video.id)
            youtube_id = record.get("videoId")
            url = record.get("url")
            if not isinstance(youtube_id, str) or not youtube_id or not isinstance(url, str):
                raise fail(video.id, "uploaded", PipelineError("record has no videoId/url"))
            entry["youtubeVideoId"] = youtube_id
            entry["url"] = url

            # --- finish: processing poll (+ thumbnail unless already verified)
            prior_publish = entry["stages"].get("publish")
            prior_publish_state = (
                prior_publish.get("state") if isinstance(prior_publish, dict) else None
            )
            finish_already_verified = (
                record.get("processingStatus") == "succeeded"
                and (
                    not options.apply_thumbnail
                    or record.get("thumbnailApplied") is True
                )
            )
            if prior_publish_state in ("published", "scheduled") and finish_already_verified:
                # Resume after the publish stage: the finisher rightly refuses
                # non-private videos, and this run already verified processing
                # + thumbnail before publishing. The publish step below
                # re-reads and verifies current privacy/schedule state.
                pass
            else:
                try:
                    context = prepare_finish(
                        config_path,
                        youtube_id,
                        base_dir=package_bases.get(config_path, base_dir),
                    )
                    apply_thumb = bool(
                        options.apply_thumbnail
                        and record.get("thumbnailApplied") is not True
                    )
                    ui.stage(f"Processing {video.id} on YouTube")

                    def _on_poll(state: Dict[str, Any]) -> None:
                        prog = state.get("processingProgress") or {}
                        parts_done = prog.get("partsProcessed")
                        parts_total = prog.get("partsTotal")
                        if type(parts_total) is int and parts_total > 0:
                            ui.bar(
                                f"Processing {video.id}",
                                parts_done if type(parts_done) is int else 0,
                                parts_total,
                                suffix=(
                                    f"parts {parts_done}/{parts_total}"
                                    if type(parts_done) is int
                                    else ""
                                ),
                            )
                        else:
                            ui.info(
                                f"Processing {video.id}: "
                                f"{state.get('processingStatus') or 'waiting'}…"
                            )

                    execute_finish(
                        context,
                        allow_live_finish=True,
                        apply_thumbnail=apply_thumb,
                        secrets_dir=secrets_dir,
                        credentials_loader=injected_credentials,
                        service_factory=injected_service,
                        media_factory=media_factory,
                        sleep=lambda secs, _id=video.id: ui.wait(
                            secs, f"Processing {_id} on YouTube", sleeper=sleep
                        ),
                        max_polls=options.max_polls,
                        poll_interval=options.poll_interval,
                        max_attempts=options.max_attempts,
                        on_poll=_on_poll,
                    )
                    ui.finish_bar(f"Processing {video.id}")
                    if apply_thumb:
                        ui.done(f"Thumbnail set + verified for {video.id}")
                    record = _read_publish_record(config_path, video.id)
                    if record.get("processingStatus") != "succeeded":
                        raise PipelineError(
                            f"processing for {video.id} did not succeed "
                            f"(status={record.get('processingStatus')!r})"
                        )
                    if options.apply_thumbnail and record.get("thumbnailApplied") is not True:
                        raise PipelineError(
                            f"thumbnail for {video.id} was not verified as applied"
                        )
                except (FinishError, UploadError, AuthError, PipelineError, ConfigValidationError, OSError) as exc:
                    raise fail(video.id, "finished", exc) from exc
            entry["stages"]["finished"] = True
            entry["processingStatus"] = record.get("processingStatus")
            entry["thumbnailApplied"] = bool(record.get("thumbnailApplied"))
            save_state()

            # --- captions (optional, Stage-2)
            if options.upload_captions:
                prior_captions = entry["stages"].get("captions")
                if (
                    isinstance(prior_captions, dict)
                    and prior_captions.get("state") in ("uploaded", "present")
                ):
                    pass  # resume: already done in a previous run
                else:
                    try:
                        ui.stage(f"Uploading captions for {video.id}")
                        caption_info = _ensure_captions(
                            service, video, youtube_id, media_factory
                        )
                        ui.done(f"Captions done for {video.id}")
                    except PipelineError as exc:
                        raise fail(video.id, "captions", exc) from exc
                    entry["stages"]["captions"] = caption_info
                    if caption_info.get("state") in ("uploaded", "present"):
                        record = _update_publish_record(
                            config_path, video.id, captionsUploaded=True
                        )
                    save_state()
            else:
                entry["stages"].setdefault("captions", "not-requested")

            publish_state = "private"
            publish_at_value: Optional[str] = None
            # --- publish / schedule (optional, Stage-2, explicit flag)
            if options.publish_now or options.publish_at:
                prior = entry["stages"].get("publish")
                if isinstance(prior, dict) and prior.get("state") in ("published", "scheduled"):
                    publish_state = prior["state"]
                    publish_at_value = prior.get("publishAt")
                else:
                    try:
                        ui.stage(f"Publishing/scheduling {video.id}")
                        publish_info = _ensure_published(
                            service, video, youtube_id, options, now
                        )
                        ui.done(f"Publish state set for {video.id}")
                    except PipelineError as exc:
                        raise fail(video.id, "publish", exc) from exc
                    entry["stages"]["publish"] = publish_info
                    publish_state = publish_info["state"]
                    publish_at_value = publish_info.get("publishAt")
                    save_state()
            else:
                entry["stages"].setdefault(
                    "publish", {"state": "private", "privacyStatus": "private"}
                )

            # --- playlist (optional, Stage-2, strictly after publish)
            if options.add_to_playlist:
                prior_pl = entry["stages"].get("playlist")
                if isinstance(prior_pl, dict) and prior_pl.get("state") in ("present", "added"):
                    pass
                else:
                    try:
                        ui.stage(f"Adding {video.id} to playlist")
                        playlist_info = _ensure_playlist_item(
                            service, video, youtube_id
                        )
                        ui.done(f"Playlist done for {video.id}")
                    except PipelineError as exc:
                        raise fail(video.id, "playlist", exc) from exc
                    entry["stages"]["playlist"] = playlist_info
                    save_state()
            else:
                entry["stages"].setdefault("playlist", "not-requested")

            # --- website handoff files
            try:
                site_record = build_site_record(
                    video,
                    youtube_id,
                    url,
                    publish_state=publish_state,
                    publish_at=publish_at_value,
                    now=now,
                )
                site_dir = result_path.parent / "site"
                _write_json_atomic(site_dir / f"{video.id}.json", site_record)
                site_records.append(site_record)
                entry["stages"]["site"] = {
                    "state": "written",
                    "directory": str(site_dir),
                    "file": f"{video.id}.json",
                }
                save_state()
            except (PipelineError, OSError) as exc:
                raise fail(video.id, "site", exc) from exc

    # Index entry file covering every video in this package.
    if site_records:
        _write_json_atomic(
            result_path.parent / "site" / "index-entry.json",
            {
                "note": (
                    "Register each id/file in assets/data/index.json during "
                    "Phase 7 (see each video file's _handoff note)."
                ),
                "videos": [
                    {
                        "id": record["id"],
                        "file": f"assets/data/videos/{record['id']}.json",
                        "featured": False,
                    }
                    for record in site_records
                ],
            },
        )

    # 8. Final consistency assertion before declaring completion.
    for config_path, videos in packages:
        for video in videos:
            record = _read_publish_record(config_path, video.id)
            if record.get("fileSha256") != _sha256(video.file):
                raise PipelineError(
                    f"{video.id}: final record hash mismatch; refusing completion"
                )
            entry = video_state(video.id)
            if entry.get("youtubeVideoId") != record.get("videoId"):
                raise PipelineError(f"{video.id}: final videoId mismatch")

    state_data["completed"] = True
    state_data["completedAt"] = _timestamp(now)
    save_state()
    return {
        "executed": True,
        "completed": True,
        "dryRun": False,
        "resultFile": str(result_path),
        "siteDirectory": str(result_path.parent / "site"),
        "videos": [
            {
                "id": video.id,
                "youtubeVideoId": video_state(video.id).get("youtubeVideoId"),
                "url": video_state(video.id).get("url"),
                "stages": video_state(video.id).get("stages", {}),
            }
            for _cp, videos in packages
            for video in videos
        ],
    }


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Strict full-automation YouTube pipeline: prepare -> validate -> "
            "private upload -> processing/thumbnail -> optional captions / "
            "publish / playlist -> website handoff files. Dry-run plan unless "
            "--execute --allow-live-pipeline is given."
        )
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--config",
        nargs="+",
        action="extend",
        dest="config",
        help="Prepared publish config JSON path(s) (repeat or space-separate)",
    )
    source.add_argument("--manifest", help="Batch manifest JSON (prepare step)")
    parser.add_argument(
        "--output", help="Destination publish-config.json for --manifest"
    )
    parser.add_argument("--package-dir", help="Drive package directory")
    parser.add_argument(
        "--drive-manifest",
        help="Pinned Drive manifest inside --package-dir (download step)",
    )
    parser.add_argument(
        "--drive-manifest-id",
        default=None,
        help=(
            "Drive file ID of drive-manifest.json: fetch the manifest itself "
            "from Drive, then download the pinned package (no manual curl). "
            "Mutually exclusive with --drive-manifest."
        ),
    )
    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable the stderr progress UI (stage lines + bars)",
    )
    parser.add_argument(
        "--base-dir", default=".", help="Base directory for relative paths"
    )
    parser.add_argument(
        "--gate3-approved",
        action="store_true",
        help="Creator attestation: every final MP4 was watched end-to-end",
    )
    parser.add_argument(
        "--execute", action="store_true", help="Run live stages (needs --allow-live-pipeline)"
    )
    parser.add_argument(
        "--allow-live-pipeline",
        action="store_true",
        help="Explicit creator authorization for the live pipeline stages",
    )
    parser.add_argument(
        "--allow-live-publish",
        action="store_true",
        help="Explicit creator authorization for the publish/schedule stage",
    )
    parser.add_argument(
        "--secrets-dir",
        default=None,
        help="Saved OAuth directory (required live; Stage-2 token for publish/captions/playlist)",
    )
    parser.add_argument(
        "--no-thumbnail",
        action="store_true",
        help="Skip thumbnail application (processing poll still runs)",
    )
    parser.add_argument(
        "--upload-captions",
        action="store_true",
        help="Upload config captionsFile tracks (Stage-2 token required)",
    )
    parser.add_argument(
        "--add-to-playlist",
        action="store_true",
        help="Add each video to its config playlistId after publishing (Stage-2)",
    )
    parser.add_argument(
        "--publish-now",
        action="store_true",
        help="Publish publicly after upload+finish (needs --allow-live-publish + Stage-2)",
    )
    parser.add_argument(
        "--publish-at",
        default=None,
        help="Schedule at this future RFC-3339 time instead (needs --allow-live-publish + Stage-2)",
    )
    parser.add_argument("--result", default=None, help="pipeline-result.json path")
    parser.add_argument("--max-polls", type=int, default=60)
    parser.add_argument("--poll-interval", type=float, default=45.0)
    parser.add_argument("--max-attempts", type=int, default=2)
    return parser


def options_from_args(args: argparse.Namespace) -> PipelineOptions:
    return PipelineOptions(
        config_paths=tuple(args.config or ()),
        manifest_path=Path(args.manifest) if args.manifest else None,
        output_config=Path(args.output) if args.output else None,
        package_dir=Path(args.package_dir) if args.package_dir else None,
        drive_manifest=Path(args.drive_manifest) if args.drive_manifest else None,
        drive_manifest_id=args.drive_manifest_id,
        progress=not bool(args.no_progress),
        base_dir=Path(args.base_dir),
        gate3_approved=bool(args.gate3_approved),
        execute=bool(args.execute),
        allow_live_pipeline=bool(args.allow_live_pipeline),
        allow_live_publish=bool(args.allow_live_publish),
        secrets_dir=Path(args.secrets_dir) if args.secrets_dir else None,
        apply_thumbnail=not bool(args.no_thumbnail),
        upload_captions=bool(args.upload_captions),
        add_to_playlist=bool(args.add_to_playlist),
        publish_now=bool(args.publish_now),
        publish_at=args.publish_at,
        result_path=Path(args.result) if args.result else None,
        max_polls=args.max_polls,
        poll_interval=args.poll_interval,
        max_attempts=args.max_attempts,
    )


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    options = options_from_args(args)
    options.base_dir = Path(args.base_dir).expanduser().resolve()
    try:
        summary = run_pipeline(options)
    except PipelineError as exc:
        label = "REFUSED" if exc.exit_code == 2 else "Pipeline stopped"
        print(f"{label}: {exc}", file=sys.stderr)
        print("No token contents were printed.", file=sys.stderr)
        return exc.exit_code
    except Exception as exc:  # never leak Google exception text/tracebacks
        print(
            f"Pipeline stopped ({type(exc).__name__}); inspect Studio and "
            "pipeline-result.json before retrying. No token contents were printed.",
            file=sys.stderr,
        )
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
