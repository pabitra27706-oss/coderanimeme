#!/usr/bin/env python3
"""CoderAnimeMe YouTube publish CLI — safe dry-run stage.

Example (from the repository root):

    python3 -m tools.youtube.publish_video \
        --config /path/to/publish-config.json --dry-run

The current implementation deliberately supports validation/dry-run only.  It
never imports Google auth or client libraries on this path and makes zero API
calls.  Upload execution will be added only after the dry-run acceptance tests.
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
    from .config import (
        ConfigValidationError,
        dry_run_payload,
        load_publish_config,
    )
except ImportError:  # pragma: no cover - used only for direct script execution
    from config import ConfigValidationError, dry_run_payload, load_publish_config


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
        "--base-dir",
        default=".",
        help="Base directory for relative asset paths (default: current directory)",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.dry_run:
        print(
            "REFUSED: upload execution is not implemented yet. "
            "Re-run with --dry-run; no API calls were made.",
            file=sys.stderr,
        )
        return 2

    try:
        videos = load_publish_config(
            Path(args.config),
            base_dir=Path(args.base_dir),
            publish_now=args.publish_now,
            force_new=args.force_new,
        )
    except ConfigValidationError as exc:
        print("REFUSED — no API calls were made:", file=sys.stderr)
        for error in exc.errors:
            print(f"  - {error}", file=sys.stderr)
        return 2

    print(json.dumps(dry_run_payload(videos), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
