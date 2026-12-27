#!/usr/bin/env python3
"""CoderAnimeMe YouTube publish CLI — private-first staged execution.

Example (from the repository root):

    python3 -m tools.youtube.publish_video \
        --config /path/to/publish-config.json --dry-run

Dry-run validates and prints requests without importing Google auth/client
libraries or making API calls. Live execution is fail-closed: it requires both
``--execute`` and ``--allow-live-upload``, a saved token, Gate-3 approval, and
private privacy. Processing, thumbnails, captions, publishing, and website
updates remain separate stages.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence

# Allow both ``python -m tools.youtube.publish_video`` and direct execution of
# this file from the repository root.
try:
    from .auth import AuthError
    from .config import (
        ConfigValidationError,
        dry_run_payload,
        load_publish_config,
    )
    from .upload import UploadError, execute_publish, publish_result_path
except ImportError:  # pragma: no cover - used only for direct script execution
    from auth import AuthError
    from config import ConfigValidationError, dry_run_payload, load_publish_config
    from upload import UploadError, execute_publish, publish_result_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a YouTube publish config and print a zero-call dry run."
    )
    parser.add_argument("--config", required=True, help="Path to publish config JSON")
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
        help="Explicit creator authorization for a live YouTube upload",
    )
    parser.add_argument(
        "--secrets-dir",
        default="~/.coderanimeme-youtube",
        help="Directory containing the saved client_secrets.json and token.json",
    )
    parser.add_argument(
        "--base-dir",
        default=".",
        help="Base directory for relative asset paths (default: current directory)",
    )
    return parser


def _resolve_config_path(config_path: Path, base_dir: Path) -> Path:
    path = Path(config_path).expanduser()
    if not path.is_absolute():
        path = Path(base_dir).expanduser().resolve() / path
    return path.resolve()


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.dry_run and not (args.execute and args.allow_live_upload):
        print(
            "REFUSED: live upload requires both --execute and --allow-live-upload. "
            "Re-run with --dry-run; no API calls were made.",
            file=sys.stderr,
        )
        return 2

    config_path = _resolve_config_path(Path(args.config), Path(args.base_dir))
    try:
        videos = load_publish_config(
            config_path,
            base_dir=Path(args.base_dir),
            publish_now=args.publish_now,
            force_new=args.force_new,
        )
    except ConfigValidationError as exc:
        print("REFUSED — no API calls were made:", file=sys.stderr)
        for error in exc.errors:
            print(f"  - {error}", file=sys.stderr)
        return 2

    if args.dry_run:
        print(json.dumps(dry_run_payload(videos), ensure_ascii=False, indent=2))
        return 0

    try:
        result = execute_publish(
            config_path,
            videos,
            allow_live_upload=True,
            secrets_dir=Path(args.secrets_dir),
            force_new=args.force_new,
        )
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

    summary = {
        "executed": True,
        "resultFile": str(publish_result_path(config_path)),
        "videos": [
            {
                "id": video.id,
                "videoId": result["videos"][video.id]["videoId"],
                "url": result["videos"][video.id]["url"],
                "privacyAtUpload": result["videos"][video.id]["privacyAtUpload"],
                "processingStatus": result["videos"][video.id]["processingStatus"],
                "thumbnailApplied": result["videos"][video.id]["thumbnailApplied"],
            }
            for video in videos
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
