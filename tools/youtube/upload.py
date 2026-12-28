"""Resumable private YouTube upload support.

Importing this module does not import Google libraries or perform network I/O.
Callers must validate the publish config and explicitly authorize execution.
Processing, thumbnails, captions, publishing, and website updates are separate
stages and are deliberately not performed here.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import mimetypes
import os
import re
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Sequence, Tuple

try:
    from .config import VideoConfig, build_insert_request
except ImportError:  # pragma: no cover - direct script execution
    from config import VideoConfig, build_insert_request


DEFAULT_CHUNK_SIZE = 2 * 1024 * 1024  # multiple of the required 256 KiB; finer chunks keep progress lively
TRANSIENT_HTTP_STATUSES = frozenset({500, 502, 503, 504})
SAFE_VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]+$")


class UploadError(RuntimeError):
    """An upload failure with a message safe to show without credentials."""


class BatchUploadError(UploadError):
    """A batch failure that retains safe, per-config result state.

    ``results`` contains the in-memory result for every preflighted config. The
    caller can inspect the corresponding files without retrying successful
    uploads. Arbitrary Google exception text is deliberately not copied into
    this error message because it may contain response or credential data.
    """

    def __init__(
        self,
        config_path: Path,
        results: Dict[Path, Dict[str, Any]],
        cause: BaseException,
    ) -> None:
        self.config_path = Path(config_path)
        self.results = results
        detail = str(cause) if isinstance(cause, UploadError) else type(cause).__name__
        super().__init__(
            f"batch stopped at {self.config_path} ({detail}); "
            "inspect each publish-result.json and Studio before any retry; "
            "do not repeat successful uploads automatically"
        )


def _default_media_factory(path: str, **kwargs: Any) -> Any:
    from googleapiclient.http import MediaFileUpload

    return MediaFileUpload(path, **kwargs)


def _http_status(exc: BaseException) -> Optional[int]:
    response = getattr(exc, "resp", None)
    status = getattr(response, "status", None)
    return status if isinstance(status, int) else None


def _is_transient(exc: BaseException) -> bool:
    """Return true only for errors eligible for a bounded retry."""
    status = _http_status(exc)
    if status is not None:
        return status in TRANSIENT_HTTP_STATUSES
    if isinstance(exc, (OSError, http.client.HTTPException)):
        return True
    # Avoid requiring httplib2 just to classify its transport exceptions.
    return type(exc).__name__ in {"HttpLib2Error", "ServerNotFoundError"}


def _failure(exc: BaseException) -> UploadError:
    status = _http_status(exc)
    detail = f" HTTP {status}" if status is not None else ""
    return UploadError(
        f"upload failed ({type(exc).__name__}{detail}); "
        "inspect YouTube Studio and publish-result.json before retrying"
    )


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _chunk_bytes_sent(progress_obj: Any, file_size: int, chunks_done: int) -> int:
    """Best-effort uploaded-byte count from a ``next_chunk()`` status value.

    Current googleapiclient returns an int byte count; older versions
    returned an object with ``.progress()`` (a 0..1 fraction). Anything else
    falls back to a chunk-count estimate. Never raises.
    """
    try:
        progress_method = getattr(progress_obj, "progress", None)
        if callable(progress_method):
            fraction = float(progress_method())
            if 0.0 <= fraction <= 1.0:
                return int(fraction * file_size)
        if isinstance(progress_obj, bool):
            pass
        elif isinstance(progress_obj, float) and 0.0 <= progress_obj <= 1.0:
            return int(progress_obj * file_size)
        elif isinstance(progress_obj, int) and progress_obj > 0:
            return min(progress_obj, file_size)
    except Exception:
        pass
    return min(file_size, chunks_done * DEFAULT_CHUNK_SIZE)


def upload_private_video(
    service: Any,
    video: VideoConfig,
    *,
    allow_live_upload: bool = False,
    media_factory: Optional[Callable[..., Any]] = None,
    sleep: Callable[[float], None] = time.sleep,
    max_attempts: int = 3,
    on_progress: Optional[Callable[[int, int], None]] = None,
) -> Dict[str, Any]:
    """Insert one validated private video using a resumable media upload.

    ``service`` is injected so tests can use a fake without network access.
    Only transient HTTP 5xx and transport errors are retried, with a bounded
    number of attempts. The returned dictionary contains the actual video ID,
    URL, and sanitized insert response; it never contains OAuth credentials.
    """
    if not allow_live_upload:
        raise UploadError("live upload requires explicit authorization")
    if video.gate3_approved is not True:
        raise UploadError("Gate 3 approval is required before upload")
    if video.privacy_status != "private":
        raise UploadError("this stage permits private uploads only")
    if type(video.self_declared_made_for_kids) is not bool or type(
        video.contains_synthetic_media
    ) is not bool:
        raise UploadError(
            "explicit audience and synthetic-media disclosures are required"
        )
    if type(max_attempts) is not int or max_attempts < 0:
        raise ValueError("max_attempts must be a non-negative integer")

    try:
        file_size = video.file.stat().st_size
    except OSError as exc:
        raise UploadError("could not inspect the video before upload") from exc
    if file_size <= 0:
        raise UploadError("cannot upload an empty video")

    if media_factory is None:
        media_factory = _default_media_factory
    mimetype = mimetypes.guess_type(str(video.file))[0] or "application/octet-stream"
    media = media_factory(
        str(video.file),
        mimetype=mimetype,
        chunksize=DEFAULT_CHUNK_SIZE,
        resumable=True,
    )
    insert = build_insert_request(video)
    request = service.videos().insert(
        part=insert["part"],
        body=insert["body"],
        media_body=media,
        notifySubscribers=video.notify_subscribers,
    )

    # next_chunk() retains the resumable session and byte offset. After a
    # transport failure, the Google client queries the session before sending
    # more bytes; non-transient 4xx responses are never retried here.
    expected_chunks = max(1, (file_size + DEFAULT_CHUNK_SIZE - 1) // DEFAULT_CHUNK_SIZE)
    # A retry can require both a status query and another chunk request.
    max_iterations = expected_chunks + (2 * max_attempts) + 10
    retries = 0
    response = None
    iterations = 0
    while response is None:
        iterations += 1
        if iterations > max_iterations:
            raise UploadError("upload did not complete; inspect Studio before retrying")
        try:
            chunk_status, response = request.next_chunk()
        except Exception as exc:
            # If no resumable session URI exists, the insert may not have been
            # accepted. Do not repeat it automatically: that could create a
            # duplicate video. Once a session exists, next_chunk() can query
            # its committed byte range before continuing.
            session_uri = getattr(request, "resumable_uri", None)
            if (
                not isinstance(session_uri, str)
                or not session_uri
                or not _is_transient(exc)
                or retries >= max_attempts
            ):
                raise _failure(exc) from exc
            retries += 1
            sleep(min(2 ** (retries - 1), 8))
            continue
        if on_progress is not None:
            sent = (
                file_size
                if response is not None
                else _chunk_bytes_sent(chunk_status, file_size, iterations)
            )
            try:
                on_progress(sent, file_size)
            except Exception:
                pass  # progress display must never break a live upload

    if not isinstance(response, dict):
        raise UploadError("YouTube returned an invalid insert response")
    video_id = response.get("id")
    if not isinstance(video_id, str) or not SAFE_VIDEO_ID.fullmatch(video_id):
        raise UploadError(
            "YouTube response did not contain a valid video ID; "
            "inspect Studio before retrying"
        )
    status = response.get("status", {})
    if not isinstance(status, dict):
        status = {}
    return {
        "videoId": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        # Keep only fields needed for the handoff/audit record. In particular,
        # do not persist or print any authorization material.
        "response": {"id": video_id, "status": status},
    }


def make_result_record(
    video: VideoConfig,
    upload: Dict[str, Any],
    *,
    file_sha256: str,
    file_size: int,
    uploaded_at: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a non-secret publish-result entry without claiming later stages."""
    status = upload["response"].get("status", {})
    if not isinstance(status, dict):
        status = {}
    timestamp = uploaded_at or datetime.now(timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )
    return {
        "id": video.id,
        "videoId": upload["videoId"],
        "url": upload["url"],
        "privacyAtUpload": video.privacy_status,
        "publishedAt": None,
        "publishAt": status.get("publishAt"),
        "containsSyntheticMediaSent": video.contains_synthetic_media,
        "fileSha256": file_sha256,
        "fileSize": file_size,
        "uploadedAt": timestamp,
        "attemptState": "completed",
        "processingStatus": "pending",
        "thumbnailApplied": False,
        "captionsUploaded": False,
        "insertResponse": upload["response"],
    }


def publish_result_path(config_path: Path) -> Path:
    return Path(config_path).expanduser().resolve().parent / "publish-result.json"


def _load_result_for_write(path: Path, force_new: bool) -> Dict[str, Any]:
    if not path.exists():
        return {"videos": {}}
    if not force_new:
        raise UploadError(
            "publish-result.json already exists; refusing a duplicate upload. "
            "Use --force-new only after reviewing the previous upload"
        )
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise UploadError("existing publish-result.json cannot be read safely") from exc
    if not isinstance(result, dict) or not isinstance(result.get("videos"), dict):
        raise UploadError("existing publish-result.json has an unsupported shape")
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


def _default_credentials_loader(secrets_dir: Path) -> Any:
    try:
        from .auth import load_or_consent
    except ImportError:  # pragma: no cover - direct script execution
        from auth import load_or_consent
    # Execution must never silently start a new browser consent flow.
    return load_or_consent(Path(secrets_dir), allow_consent=False)


def _default_service_factory(credentials: Any) -> Any:
    from googleapiclient.discovery import build

    return build("youtube", "v3", credentials=credentials, cache_discovery=False)


@dataclass
class _PreparedPublish:
    config_path: Path
    videos: Sequence[VideoConfig]
    result_path: Path
    result: Dict[str, Any]
    file_metadata: Dict[str, Dict[str, Any]]
    lock_path: Path


def _lock_path_for(result_path: Path) -> Path:
    return Path(result_path).parent / "publish-result.lock"


def _acquire_lock(lock_path: Path) -> None:
    """Take the exclusive per-package run lock; refuse concurrent runs.

    The lock file is created with O_EXCL and released by the executor. A
    leftover lock after a crash is deliberate: it forces a human/Studio review
    before anyone deletes it and retries, instead of risking a duplicate upload.
    """
    try:
        fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise UploadError(
            f"run lock already exists: {lock_path}; another upload run may be "
            "in progress or a previous run crashed — inspect YouTube Studio "
            "and publish-result.json, then remove the lock only after review"
        ) from exc
    except OSError as exc:
        raise UploadError(f"could not create run lock {lock_path}: {exc}") from exc
    try:
        stamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        os.write(fd, f"pid={os.getpid()} acquiredAt={stamp}\n".encode("utf-8"))
    except OSError:
        pass
    finally:
        os.close(fd)


def _release_lock(lock_path: Path) -> None:
    try:
        Path(lock_path).unlink(missing_ok=True)
    except OSError:
        pass


def _pending_record(
    video: VideoConfig, metadata: Dict[str, Any]
) -> Dict[str, Any]:
    """Attempt marker written *before* the first upload byte is sent.

    If the process dies after YouTube accepts the insert but before the
    success record is saved, this marker remains on disk with no videoId, so
    config validation and the pipeline refuse a blind retry (duplicate risk)
    until Studio has been checked. Mirrors finish.py's thumbnail attempt
    marker. It deliberately has no URL/videoId: none is known yet.
    """
    timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return {
        "id": video.id,
        "videoId": None,
        "url": None,
        "privacyAtUpload": video.privacy_status,
        "publishedAt": None,
        "attemptState": "pending",
        "attemptedAt": timestamp,
        "fileSha256": metadata["sha256"],
        "fileSize": metadata["size"],
        "processingStatus": "pending",
        "thumbnailApplied": False,
        "captionsUploaded": False,
    }


def _prepare_publish(
    config_path: Path,
    videos: Sequence[VideoConfig],
    *,
    force_new: bool,
) -> _PreparedPublish:
    """Validate and hash a package without authenticating or making requests."""
    videos = list(videos)
    if not videos:
        raise UploadError("no validated videos to upload")
    if len({video.id for video in videos}) != len(videos):
        raise UploadError("duplicate video IDs are not allowed")
    for video in videos:
        if video.gate3_approved is not True or video.privacy_status != "private":
            raise UploadError("execution requires Gate 3 approval and private privacy")
        if type(video.self_declared_made_for_kids) is not bool or type(
            video.contains_synthetic_media
        ) is not bool:
            raise UploadError(
                "execution requires explicit audience and synthetic-media disclosures"
            )

    result_path = publish_result_path(config_path)
    if not result_path.parent.is_dir():
        raise UploadError("the publish config directory does not exist")
    # Refuse an existing result before authentication or any API request.
    try:
        result = _load_result_for_write(result_path, force_new)
    except UploadError as exc:
        raise UploadError(f"{config_path}: {exc}") from exc

    # Hash every input before the first request so a later local file error
    # cannot leave a batch half-processed without a useful audit record.
    file_metadata: Dict[str, Dict[str, Any]] = {}
    for video in videos:
        try:
            file_metadata[video.id] = {
                "sha256": _file_sha256(video.file),
                "size": video.file.stat().st_size,
            }
        except OSError as exc:
            raise UploadError(
                f"{config_path}: could not hash input for {video.id}"
            ) from exc

    lock_path = _lock_path_for(result_path)
    _acquire_lock(lock_path)

    return _PreparedPublish(
        config_path=config_path,
        videos=videos,
        result_path=result_path,
        result=result,
        file_metadata=file_metadata,
        lock_path=lock_path,
    )


def _load_service(
    secrets_dir: Path,
    credentials_loader: Optional[Callable[[Path], Any]],
    service_factory: Optional[Callable[[Any], Any]],
) -> Any:
    if credentials_loader is None:
        credentials = _default_credentials_loader(Path(secrets_dir))
    else:
        credentials = credentials_loader(Path(secrets_dir))
    if credentials is None:
        raise UploadError("no saved OAuth credentials were loaded")
    if service_factory is None:
        service = _default_service_factory(credentials)
    else:
        service = service_factory(credentials)
    if service is None:
        raise UploadError("no YouTube service was created")
    return service


def _execute_prepared(
    prepared: _PreparedPublish,
    service: Any,
    *,
    allow_live_upload: bool,
    media_factory: Optional[Callable[..., Any]],
    sleep: Callable[[float], None],
    on_progress: Optional[Callable[[Any, int, int], None]] = None,
) -> None:
    for video in prepared.videos:
        metadata = prepared.file_metadata[video.id]
        # Persist the attempt marker BEFORE any byte is sent. If saving it
        # fails, refuse to upload at all (no unrecorded live insert).
        prepared.result["videos"][video.id] = _pending_record(video, metadata)
        try:
            _write_result_atomic(prepared.result_path, prepared.result)
        except Exception as exc:
            raise UploadError(
                f"upload attempt for {video.id} could not be recorded before "
                "upload; refusing to upload"
            ) from exc
        upload = upload_private_video(
            service,
            video,
            allow_live_upload=allow_live_upload,
            media_factory=media_factory,
            sleep=sleep,
            on_progress=(
                (lambda done, total, _v=video: on_progress(_v, done, total))
                if on_progress is not None
                else None
            ),
        )
        record = make_result_record(
            video,
            upload,
            file_sha256=metadata["sha256"],
            file_size=metadata["size"],
        )
        prepared.result["videos"][video.id] = record
        try:
            _write_result_atomic(prepared.result_path, prepared.result)
        except Exception as exc:
            raise UploadError(
                f"upload {video.id} succeeded (videoId={record['videoId']}, "
                f"url={record['url']}) but its result could not be saved; "
                "inspect Studio before retrying — do not upload again blindly"
            ) from exc


def execute_publish(
    config_path: Path,
    videos: Sequence[VideoConfig],
    *,
    allow_live_upload: bool = False,
    secrets_dir: Path,
    force_new: bool = False,
    credentials_loader: Optional[Callable[[Path], Any]] = None,
    service_factory: Optional[Callable[[Any], Any]] = None,
    media_factory: Optional[Callable[..., Any]] = None,
    sleep: Callable[[float], None] = time.sleep,
    on_progress: Optional[Callable[[Any, int, int], None]] = None,
) -> Dict[str, Any]:
    """Execute validated private inserts and save non-secret result records.

    This function is the only single-package live-upload entry point. CLI
    callers must pass both explicit execution flags before reaching it. Tests
    inject fake service and credential factories and make no network requests.
    """
    if not allow_live_upload:
        raise UploadError("live upload requires explicit authorization")
    prepared = _prepare_publish(config_path, videos, force_new=force_new)
    try:
        service = _load_service(secrets_dir, credentials_loader, service_factory)
        _execute_prepared(
            prepared,
            service,
            allow_live_upload=allow_live_upload,
            media_factory=media_factory,
            sleep=sleep,
            on_progress=on_progress,
        )
        return prepared.result
    finally:
        _release_lock(prepared.lock_path)


def execute_publish_batch(
    packages: Sequence[Tuple[Path, Sequence[VideoConfig]]],
    *,
    allow_live_upload: bool = False,
    secrets_dir: Path,
    force_new: bool = False,
    credentials_loader: Optional[Callable[[Path], Any]] = None,
    service_factory: Optional[Callable[[Any], Any]] = None,
    media_factory: Optional[Callable[..., Any]] = None,
    sleep: Callable[[float], None] = time.sleep,
    on_progress: Optional[Callable[[Any, int, int], None]] = None,
) -> Dict[Path, Dict[str, Any]]:
    """Preflight and upload multiple config packages in one authorized call.

    Every package is validated, result-checked, and hashed before credentials
    or a YouTube service are created. Uploads then run sequentially using one
    service. Each package keeps its own result file; a later runtime failure
    never triggers an automatic retry of earlier successful uploads.
    """
    if not allow_live_upload:
        raise UploadError("live upload requires explicit authorization")
    packages = [
        (Path(config_path).expanduser().resolve(), videos)
        for config_path, videos in packages
    ]
    if not packages:
        raise UploadError("no publish configs to upload")

    # Do all local preflight work before loading OAuth. In particular, a bad
    # second config must not allow the first config to be uploaded first.
    prepared_packages = []
    result_paths = set()
    video_ids = set()
    try:
        for config_path, videos in packages:
            result_path = publish_result_path(config_path)
            if result_path in result_paths:
                raise UploadError(
                    f"batch configs {config_path} and an earlier config resolve to "
                    f"the same result file: {result_path}; use separate package "
                    "folders or one combined config"
                )
            prepared = _prepare_publish(config_path, videos, force_new=force_new)
            prepared_packages.append(prepared)
            duplicate_ids = video_ids.intersection(
                video.id for video in prepared.videos
            )
            if duplicate_ids:
                raise UploadError(
                    "duplicate video IDs across batch: "
                    + ", ".join(sorted(duplicate_ids))
                )
            result_paths.add(prepared.result_path)
            video_ids.update(video.id for video in prepared.videos)

        service = _load_service(secrets_dir, credentials_loader, service_factory)
        results = {
            prepared.config_path: prepared.result for prepared in prepared_packages
        }
        for prepared in prepared_packages:
            try:
                _execute_prepared(
                    prepared,
                    service,
                    allow_live_upload=allow_live_upload,
                    media_factory=media_factory,
                    sleep=sleep,
                    on_progress=on_progress,
                )
            except Exception as exc:
                # Earlier configs have already written their own atomic results.
                # Keep those results attached so the CLI can report a partial
                # batch without printing Google response/credential details.
                raise BatchUploadError(
                    prepared.config_path, results, exc
                ) from exc
        return results
    finally:
        for prepared in prepared_packages:
            _release_lock(prepared.lock_path)
