#!/usr/bin/env python3
"""CoderAnimeMe YouTube publish CLI — private-first staged execution.

Examples (from the repository root):

    python3 -m tools.youtube.publish_video \
        --config /path/to/publish-config.json --dry-run

    python3 -m tools.youtube.publish_video \
        --config /path/to/long.json /path/to/short.json --dry-run

A config may contain one video object or a ``{"videos": [...]}`` array. Multiple
config files can also be supplied in one invocation. Dry-run validates and
prints requests without importing Google auth/client libraries or making API
calls. Live execution is fail-closed: it requires both ``--execute`` and
``--allow-live-upload``, saved credentials, Gate-3 approval for every video,
and private privacy for every video. All configs are validated and preflighted
before the first upload. Processing, thumbnails, captions, publishing, and
website updates remain separate stages.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence, Tuple

# Allow both ``python -m tools.youtube.publish_video`` and direct execution of
# this file from the repository root.
try:
    from .auth import AuthError
    from .config import (
        ConfigValidationError,
        VideoConfig,
        dry_run_payload,
        load_publish_config,
    )
    from .upload import (
        BatchUploadError,
        UploadError,
        execute_publish,
        execute_publish_batch,
        publish_result_path,
    )
except ImportError:  # pragma: no cover - used only for direct script execution
    from auth import AuthError
    from config import (
        ConfigValidationError,
        VideoConfig,
        dry_run_payload,
        load_publish_config,
    )
    from upload import (
        BatchUploadError,
        UploadError,
        execute_publish,
        execute_publish_batch,
        publish_result_path,
    )


PublishPackage = Tuple[Path, Sequence[VideoConfig]]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate one or more YouTube publish configs and upload privately."
    )
    parser.add_argument(
        "--config",
        required=True,
        nargs="+",
        action="extend",
        help="One or more publish config JSON paths; repeat the flag or pass multiple paths",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print request bodies; make zero API calls (required for now)",
    )
    parser.add_argument(
        "--publish-now",
        action="store_true",
        help="Allow an explicitly public config during validation (never implies upload)",
    )
    parser.add_argument(
        "--force-new",
        action="store_true",
        help="Allow validation despite an existing publish-result.json",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute validated private uploads; requires --allow-live-upload",
    )
    parser.add_argument(
        "--allow-live-upload",
        action="store_true",
        help="Explicit creator authorization for live YouTube uploads",
    )
    parser.add_argument(
        "--secrets-dir",
        default="~/.coderanimeme-youtube",
        help="Directory containing the saved client_secrets.json and token.json",
    )
    parser.add_argument(
        "--base-dir",
        default=".",
        help="Base directory for config and relative asset paths (default: current directory)",
    )
    return parser


def _resolve_config_path(config_path: Path, base_dir: Path) -> Path:
    path = Path(config_path).expanduser()
    if not path.is_absolute():
        path = Path(base_dir).expanduser().resolve() / path
    return path.resolve()


def _load_packages(args: argparse.Namespace) -> Sequence[PublishPackage]:
    """Load every config and collect local/cross-config validation errors.

    No executor is called until this function returns successfully. Continuing
    after an invalid config gives the creator one complete, zero-call refusal
    report instead of hiding errors in later configs.
    """
    base_dir = Path(args.base_dir)
    packages = []
    errors = []
    seen_ids = {}
    result_paths = {}
    multiple_configs = len(args.config) > 1
    for value in args.config:
        config_path = _resolve_config_path(Path(value), base_dir)
        result_path = publish_result_path(config_path)
        previous_config = result_paths.get(result_path)
        if previous_config is not None:
            errors.append(
                f"{config_path}: result file {result_path} is also used by "
                f"{previous_config}; use separate package folders or one combined config"
            )
        else:
            result_paths[result_path] = config_path

        try:
            videos = load_publish_config(
                config_path,
                base_dir=base_dir,
                publish_now=args.publish_now,
                force_new=args.force_new,
            )
        except ConfigValidationError as exc:
            if multiple_configs:
                errors.extend(f"{config_path}: {error}" for error in exc.errors)
            else:
                errors.extend(exc.errors)
            continue

        packages.append((config_path, videos))
        for video in videos:
            previous_config = seen_ids.get(video.id)
            if previous_config is not None:
                errors.append(
                    f"{video.id}: duplicate video id across configs "
                    f"{previous_config} and {config_path}"
                )
            else:
                seen_ids[video.id] = config_path

    if errors:
        raise ConfigValidationError(errors)
    return packages


def _batch_dry_run_payload(packages: Sequence[PublishPackage]) -> dict:
    videos = []
    known_shared_units = 0
    for config_path, package_videos in packages:
        payload = dry_run_payload(package_videos)
        known_shared_units += payload["summary"]["knownSharedUnitsExcludingPolls"]
        for item in payload["videos"]:
            item = dict(item)
            item["config"] = str(config_path)
            item["resultFile"] = str(publish_result_path(config_path))
            videos.append(item)
    return {
        "dryRun": True,
        "apiCallsMade": 0,
        "videos": videos,
        "summary": {
            "configCount": len(packages),
            "videoCount": len(videos),
            "videosInsertCalls": len(videos),
            "knownSharedUnitsExcludingPolls": known_shared_units,
        },
    }


def _video_summary(video: VideoConfig, result: dict) -> dict:
    record = result["videos"][video.id]
    return {
        "id": video.id,
        "videoId": record["videoId"],
        "url": record["url"],
        "privacyAtUpload": record["privacyAtUpload"],
        "processingStatus": record["processingStatus"],
        "thumbnailApplied": record["thumbnailApplied"],
    }


def _upload_summary(
    packages: Sequence[PublishPackage], results: dict
) -> dict:
    if len(packages) == 1:
        config_path, videos = packages[0]
        result = results[config_path]
        return {
            "executed": True,
            "resultFile": str(publish_result_path(config_path)),
            "videos": [_video_summary(video, result) for video in videos],
        }

    summary_videos = []
    for config_path, videos in packages:
        result = results[config_path]
        for video in videos:
            item = _video_summary(video, result)
            item["config"] = str(config_path)
            summary_videos.append(item)
    return {
        "executed": True,
        "resultFiles": [
            str(publish_result_path(config_path)) for config_path, _ in packages
        ],
        "videos": summary_videos,
    }


def _partial_batch_summary(
    packages: Sequence[PublishPackage],
    results: dict,
    failed_config: Path,
) -> dict:
    """Build a credential-free status report for an interrupted batch."""
    configs = []
    for config_path, videos in packages:
        result = results.get(config_path, {})
        records = result.get("videos", {}) if isinstance(result, dict) else {}
        if not isinstance(records, dict):
            records = {}
        entries = []
        for video in videos:
            record = records.get(video.id)
            entries.append(
                {
                    "id": video.id,
                    "recorded": isinstance(record, dict),
                    "videoId": record.get("videoId") if isinstance(record, dict) else None,
                }
            )
        configs.append(
            {
                "config": str(config_path),
                "resultFile": str(publish_result_path(config_path)),
                "videos": entries,
            }
        )
    return {
        "executed": False,
        "batchComplete": False,
        "partial": True,
        "failedConfig": str(failed_config),
        "configs": configs,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.dry_run and (args.execute or args.allow_live_upload):
        print(
            "REFUSED: --dry-run cannot be combined with --execute / "
            "--allow-live-upload. Choose exactly one mode; no API calls were made.",
            file=sys.stderr,
        )
        return 2
    if not args.dry_run and not (args.execute and args.allow_live_upload):
        print(
            "REFUSED: live upload requires both --execute and --allow-live-upload. "
            "Re-run with --dry-run; no API calls were made.",
            file=sys.stderr,
        )
        return 2

    try:
        packages = _load_packages(args)
    except ConfigValidationError as exc:
        print("REFUSED — no API calls were made:", file=sys.stderr)
        for error in exc.errors:
            print(f"  - {error}", file=sys.stderr)
        return 2

    if args.dry_run:
        if len(packages) == 1:
            payload = dry_run_payload(packages[0][1])
        else:
            payload = _batch_dry_run_payload(packages)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    try:
        if len(packages) == 1:
            config_path, videos = packages[0]
            result = execute_publish(
                config_path,
                videos,
                allow_live_upload=True,
                secrets_dir=Path(args.secrets_dir),
                force_new=args.force_new,
            )
            results = {config_path: result}
        else:
            results = execute_publish_batch(
                packages,
                allow_live_upload=True,
                secrets_dir=Path(args.secrets_dir),
                force_new=args.force_new,
            )
    except BatchUploadError as exc:
        print(f"Batch upload incomplete: {exc}", file=sys.stderr)
        print(
            json.dumps(
                _partial_batch_summary(packages, exc.results, exc.config_path),
                ensure_ascii=False,
                indent=2,
            ),
            file=sys.stderr,
        )
        print(
            "Inspect the listed result files and YouTube Studio before any retry; "
            "do not repeat successful uploads automatically. No token contents were printed.",
            file=sys.stderr,
        )
        return 1
    except (UploadError, AuthError, FileNotFoundError) as exc:
        print(f"Upload stopped: {exc}", file=sys.stderr)
        print(
            "Inspect YouTube Studio and publish-result.json before retrying; "
            "no token contents were printed.",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:
        # Google exceptions can contain response details. Do not stringify them
        # into logs or chat; the exception type is sufficient for safe debugging.
        print(
            f"Upload stopped ({type(exc).__name__}); inspect YouTube Studio and "
            "publish-result.json before retrying. No token contents were printed.",
            file=sys.stderr,
        )
        return 1

    print(json.dumps(_upload_summary(packages, results), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
