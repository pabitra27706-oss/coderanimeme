#!/usr/bin/env python3
"""Download a Drive package and run only zero-call YouTube validation.

The manifest contains explicit Drive file IDs, safe relative paths, sizes and
SHA-256 hashes. This module deliberately has no live-upload options and never
reads OAuth credentials. It is for validating an already-approved package,
not for uploading a video that already exists in YouTube Studio.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from http.client import HTTPException
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

DRIVE_ID = re.compile(r"^[A-Za-z0-9_-]+$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
ASSET_FIELDS = ("file", "descriptionFile", "thumbnailFile", "captionsFile")


class ValidationError(RuntimeError):
    """A safe, credential-free validation or download error."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _relative_path(value: Any, label: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label}: a relative path is required")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValidationError(f"{label}: absolute and parent paths are forbidden")
    return path


def _load_manifest(path: Path) -> Dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValidationError("manifest cannot be read as JSON") from exc
    if not isinstance(data, dict):
        raise ValidationError("manifest top level must be an object")
    files = data.get("files")
    configs = data.get("configs")
    if not isinstance(files, list) or not files:
        raise ValidationError("manifest must contain a non-empty files list")
    if not isinstance(configs, list) or not configs:
        raise ValidationError("manifest must contain a non-empty configs list")

    seen_paths = set()
    normalized_files: List[Dict[str, Any]] = []
    for index, item in enumerate(files):
        if not isinstance(item, dict):
            raise ValidationError(f"files[{index}] must be an object")
        drive_id = item.get("driveId")
        if not isinstance(drive_id, str) or not DRIVE_ID.fullmatch(drive_id):
            raise ValidationError(f"files[{index}].driveId is invalid")
        relative = _relative_path(item.get("path"), f"files[{index}].path")
        key = relative.as_posix()
        if key in seen_paths:
            raise ValidationError(f"duplicate manifest path: {key}")
        seen_paths.add(key)
        size = item.get("size")
        if type(size) is not int or size <= 0:
            raise ValidationError(f"files[{index}].size must be a positive integer")
        expected_hash = item.get("sha256")
        if not isinstance(expected_hash, str) or not SHA256.fullmatch(expected_hash):
            raise ValidationError(f"files[{index}].sha256 must be lowercase SHA-256")
        normalized_files.append(
            {
                "driveId": drive_id,
                "path": relative,
                "size": size,
                "sha256": expected_hash,
            }
        )

    file_paths = {item["path"].as_posix() for item in normalized_files}
    normalized_configs = []
    seen_configs = set()
    for index, value in enumerate(configs):
        relative = _relative_path(value, f"configs[{index}]")
        key = relative.as_posix()
        if key in seen_configs:
            raise ValidationError(f"duplicate config path: {key}")
        if key not in file_paths:
            raise ValidationError(f"config must also be listed in files: {key}")
        seen_configs.add(key)
        normalized_configs.append(relative)
    data["files"] = normalized_files
    data["configs"] = normalized_configs
    return data


def _destination(package_dir: Path, relative: Path) -> Path:
    root = package_dir.resolve()
    destination = (root / relative).resolve()
    try:
        destination.relative_to(root)
    except ValueError as exc:
        raise ValidationError("destination escapes the package directory") from exc
    return destination


def _verify(path: Path, size: int, expected_hash: str) -> None:
    if not path.is_file():
        raise ValidationError(f"expected file is not a regular file: {path.name}")
    if path.stat().st_size != size or _sha256(path) != expected_hash:
        raise ValidationError(
            f"existing file does not match the manifest; refusing to overwrite: {path.name}"
        )


def _is_transient_download_error(exc: Exception) -> bool:
    """Return whether repeating a safe Drive download is reasonable."""
    if isinstance(exc, HTTPError):
        return exc.code in {429, 500, 502, 503, 504}
    return isinstance(exc, (URLError, HTTPException, ConnectionError, TimeoutError))


def _download_file(package_dir: Path, item: Dict[str, Any], progress: Any = None) -> Path:
    destination = _destination(package_dir, item["path"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    url = "https://drive.google.com/uc?" + urlencode(
        {"export": "download", "id": item["driveId"]}
    )
    # A disconnected response can leave a partial temporary file. Always use a
    # fresh temporary file and verify the complete bytes before installation.
    for attempt in range(3):
        fd, temporary_name = tempfile.mkstemp(
            prefix=".drive-download-", dir=str(destination.parent)
        )
        temporary = Path(temporary_name)
        try:
            digest = hashlib.sha256()
            size = 0
            request = Request(url, headers={"User-Agent": "CoderAnimeMe-Drive-Validator/1.0"})
            try:
                with os.fdopen(fd, "wb") as output:
                    with urlopen(request, timeout=60) as response:
                        while True:
                            chunk = response.read(1024 * 1024)
                            if not chunk:
                                break
                            output.write(chunk)
                            digest.update(chunk)
                            size += len(chunk)
                            if progress is not None:
                                progress.bytes_bar(
                                    f"Downloading {destination.name}",
                                    size,
                                    item["size"],
                                )
                    output.flush()
                    os.fsync(output.fileno())
            except (HTTPError, URLError, HTTPException, OSError) as exc:
                if attempt < 2 and _is_transient_download_error(exc):
                    time.sleep(2**attempt)
                    continue
                raise ValidationError(
                    f"could not download {destination.name} after {attempt + 1} attempt(s) "
                    f"({type(exc).__name__})"
                ) from exc
            if size != item["size"] or digest.hexdigest() != item["sha256"]:
                raise ValidationError(
                    f"Drive content does not match the manifest for {destination.name}; not installed"
                )
            # Install with exclusive creation. A concurrent or pre-existing file
            # is never overwritten; an identical file is safe to keep.
            created_destination = False
            try:
                with temporary.open("rb") as source, destination.open("xb") as output:
                    created_destination = True
                    shutil.copyfileobj(source, output)
                    output.flush()
                    os.fsync(output.fileno())
            except FileExistsError:
                _verify(destination, item["size"], item["sha256"])
            except Exception:
                if created_destination:
                    try:
                        destination.unlink()
                    except OSError:
                        pass
                raise
            _verify(destination, item["size"], item["sha256"])
            return destination
        finally:
            try:
                temporary.unlink()
            except OSError:
                pass
    raise ValidationError(f"could not download {destination.name}")


def _check_config_assets(package_dir: Path, data: Dict[str, Any]) -> List[Dict[str, Any]]:
    manifested = {item["path"].as_posix() for item in data["files"]}
    expected_configs: List[Dict[str, Any]] = []
    seen_ids = {}
    seen_result_paths = {}
    for config_relative in data["configs"]:
        config_path = _destination(package_dir, config_relative)
        try:
            raw = json.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ValidationError(f"cannot read config: {config_relative.as_posix()}") from exc
        if not isinstance(raw, dict):
            raise ValidationError(f"config must be an object: {config_relative.as_posix()}")
        videos = raw.get("videos") if "videos" in raw else [raw]
        if not isinstance(videos, list) or not videos:
            raise ValidationError(f"config has no videos: {config_relative.as_posix()}")
        result_path = config_path.parent / "publish-result.json"
        if result_path in seen_result_paths:
            raise ValidationError(
                f"configs share a result file: {result_path}; use separate directories"
            )
        seen_result_paths[result_path] = config_relative
        video_ids = []
        for index, video in enumerate(videos):
            if not isinstance(video, dict):
                raise ValidationError(f"config video must be an object: {config_relative.as_posix()}")
            video_id = video.get("id")
            if not isinstance(video_id, str) or not video_id:
                raise ValidationError(
                    f"config video has no id: {config_relative.as_posix()} videos[{index}]"
                )
            if video_id in seen_ids:
                raise ValidationError(f"duplicate video id across configs: {video_id}")
            seen_ids[video_id] = config_relative
            video_ids.append(video_id)
            for field in ASSET_FIELDS:
                if field not in video or video[field] is None:
                    continue
                raw_value = video[field]
                if isinstance(raw_value, str) and Path(raw_value).is_absolute():
                    # Configs prepared on another machine may carry absolute
                    # paths. Accept them only when they resolve inside this
                    # package, then pin by the package-relative path.
                    resolved = Path(raw_value).expanduser().resolve()
                    try:
                        relative = resolved.relative_to(package_dir.resolve())
                    except ValueError as exc:
                        raise ValidationError(
                            f"asset outside the package directory: {raw_value}"
                        ) from exc
                else:
                    relative = _relative_path(
                        raw_value,
                        f"{config_relative.as_posix()} videos[{index}].{field}",
                    )
                if relative.as_posix() not in manifested:
                    raise ValidationError(
                        f"asset is not pinned by the manifest: {relative.as_posix()}"
                    )
        expected_configs.append(
            {"config": config_path, "resultFile": result_path, "videoIds": video_ids}
        )
    return expected_configs


def _check_repo(repo: Path) -> None:
    if not (repo / "tools/youtube/publish_video.py").is_file():
        raise ValidationError(f"CoderAnimeMe repository not found at {repo}")


def _run_zero_call_validation(package_dir: Path, data: Dict[str, Any], repo: Path) -> None:
    expected_configs = _check_config_assets(package_dir, data)
    combined_videos = []
    known_shared_units = 0
    # Run one config at a time. Older repository checkouts accept repeated
    # --config flags but silently keep only the last one; separate invocations
    # work with both old and new validators and make omissions visible.
    for expected in expected_configs:
        config_path = expected["config"]
        command: List[str] = [
            sys.executable,
            "-m",
            "tools.youtube.publish_video",
            "--config",
            str(config_path),
            "--base-dir",
            str(package_dir.resolve()),
            "--dry-run",
        ]
        try:
            result = subprocess.run(
                command, cwd=str(repo), check=False, capture_output=True, text=True
            )
        except OSError as exc:
            raise ValidationError(
                f"could not start the zero-call validator: {type(exc).__name__}"
            ) from exc
        if result.returncode != 0:
            if result.stdout:
                sys.stdout.write(result.stdout)
            if result.stderr:
                sys.stderr.write(result.stderr)
            raise ValidationError(
                f"local validation failed for {config_path.name}; no YouTube upload was attempted"
            )
        try:
            payload = json.loads(result.stdout)
        except (TypeError, ValueError) as exc:
            raise ValidationError(
                f"validator did not return JSON for {config_path.name}"
            ) from exc
        if not isinstance(payload, dict):
            raise ValidationError(f"validator returned an invalid result for {config_path.name}")
        if (
            payload.get("dryRun") is not True
            or type(payload.get("apiCallsMade")) is not int
            or payload["apiCallsMade"] != 0
        ):
            raise ValidationError(f"validator did not confirm a zero-call dry run for {config_path.name}")
        videos = payload.get("videos")
        summary = payload.get("summary")
        if not isinstance(videos, list) or not isinstance(summary, dict):
            raise ValidationError(f"validator result is incomplete for {config_path.name}")
        actual_ids = []
        for item in videos:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                raise ValidationError(f"validator returned an invalid video for {config_path.name}")
            actual_ids.append(item["id"])
        expected_ids = expected["videoIds"]
        if len(actual_ids) != len(expected_ids) or set(actual_ids) != set(expected_ids):
            raise ValidationError(
                f"validator did not validate every video in {config_path.name}; refusing success"
            )
        if type(summary.get("videoCount")) is not int or summary["videoCount"] != len(expected_ids):
            raise ValidationError(f"validator count mismatch for {config_path.name}")
        known = summary.get("knownSharedUnitsExcludingPolls", 0)
        if type(known) is not int or known < 0:
            raise ValidationError(f"validator returned an invalid quota estimate for {config_path.name}")
        known_shared_units += known
        for item in videos:
            item = dict(item)
            item["config"] = str(config_path)
            item["resultFile"] = str(expected["resultFile"])
            combined_videos.append(item)
    combined = {
        "dryRun": True,
        "apiCallsMade": 0,
        "videos": combined_videos,
        "summary": {
            "configCount": len(expected_configs),
            "videoCount": len(combined_videos),
            "videosInsertCalls": len(combined_videos),
            "knownSharedUnitsExcludingPolls": known_shared_units,
        },
    }
    print(json.dumps(combined, ensure_ascii=False, indent=2))


def download_package(
    package_dir: Path, manifest_path: Path, progress: Any = None
) -> Dict[str, Any]:
    """Verify/download every manifest-pinned file; return the manifest.

    Shared with pipeline.py so the strict full-automation command can fetch a
    Drive package as its first step with exactly the same pinning rules:
    existing files are verified before anything downloads, hash/size
    mismatches refuse without installing partial content.
    """
    package_dir = Path(package_dir).expanduser().resolve()
    data = _load_manifest(Path(manifest_path).expanduser().resolve())
    # Check every existing destination before downloading anything new.
    for item in data["files"]:
        destination = _destination(package_dir, item["path"])
        if destination.exists():
            _verify(destination, item["size"], item["sha256"])
    for item in data["files"]:
        destination = _destination(package_dir, item["path"])
        if destination.exists():
            if progress is not None:
                progress.info(f"{item['path'].as_posix()} already present (verified)")
        else:
            _download_file(package_dir, item, progress)
    return data


def fetch_manifest(
    drive_id: str,
    package_dir: Path,
    progress: Any = None,
    *,
    timeout: int = 60,
) -> Path:
    """Download the pinned manifest itself from Drive into ``package_dir``.

    This is the one bootstrap fetch: the manifest is small, public-readable
    (``uc?export=download``), and validated with the exact same rules as a
    local manifest before it is installed as ``drive-manifest.json``. Every
    file the manifest pins is then downloaded and SHA-256-verified by
    :func:`download_package`, so a wrong/stale manifest cannot smuggle
    unverified content in. Refuses (without installing anything) on any
    network, size, or manifest-shape failure.
    """
    if not isinstance(drive_id, str) or not DRIVE_ID.fullmatch(drive_id):
        raise ValidationError("manifest Drive ID is invalid")
    package_dir = Path(package_dir).expanduser().resolve()
    package_dir.mkdir(parents=True, exist_ok=True)
    url = "https://drive.google.com/uc?" + urlencode(
        {"export": "download", "id": drive_id}
    )
    request = Request(url, headers={"User-Agent": "CoderAnimeMe-Drive-Validator/1.0"})
    fd, temporary_name = tempfile.mkstemp(prefix=".drive-manifest-", dir=str(package_dir))
    temporary = Path(temporary_name)
    try:
        size = 0
        try:
            with os.fdopen(fd, "wb") as output:
                with urlopen(request, timeout=timeout) as response:
                    total = 0
                    try:
                        headers = getattr(response, "headers", None)
                        total = int(headers.get("Content-Length") or 0) if headers else 0
                    except (TypeError, ValueError, AttributeError):
                        total = 0
                    while True:
                        chunk = response.read(64 * 1024)
                        if not chunk:
                            break
                        output.write(chunk)
                        size += len(chunk)
                        if size > 5 * 1024 * 1024:
                            raise ValidationError(
                                "downloaded manifest exceeds 5 MB; refusing"
                            )
                        if progress is not None and total > 0:
                            progress.bytes_bar("Fetching manifest", size, total)
                output.flush()
                os.fsync(output.fileno())
        except ValidationError:
            raise
        except (HTTPError, URLError, HTTPException, OSError) as exc:
            raise ValidationError(
                f"could not download the Drive manifest ({type(exc).__name__})"
            ) from exc
        # Same manifest rules as a local file before installing anything.
        _load_manifest(temporary)
        destination = package_dir / "drive-manifest.json"
        os.replace(temporary, destination)
        if progress is not None:
            progress.done("Fetched drive-manifest.json from Drive")
        return destination
    finally:
        try:
            temporary.unlink()
        except OSError:
            pass


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Download pinned Drive files and run only zero-call validation."
    )
    parser.add_argument("--package-dir", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--repo", type=Path, default=Path.home() / "coderanimeme")
    args = parser.parse_args(argv)
    try:
        package_dir = args.package_dir.expanduser().resolve()
        repo = args.repo.expanduser().resolve()
        _check_repo(repo)
        data = download_package(package_dir, args.manifest)
        _run_zero_call_validation(package_dir, data, repo)
    except (ValidationError, OSError, ValueError) as exc:
        print(f"REFUSED — no YouTube upload was attempted: {exc}", file=sys.stderr)
        return 2
    # Keep stdout pure JSON for parsers; the human summary goes to stderr.
    print(
        "Drive download and zero-call validation complete. "
        "No YouTube upload was attempted.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
