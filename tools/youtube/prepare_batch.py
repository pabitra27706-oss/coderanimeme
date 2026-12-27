#!/usr/bin/env python3
"""Prepare one combined, private YouTube upload package without API calls.

The input is a small JSON manifest with a top-level ``videos`` array. Each entry
contains the normal publish metadata plus either inline ``description`` text or
a ``descriptionFile`` path. Asset paths are resolved relative to the manifest.

The helper writes description files and one combined ``publish-config.json``,
then validates that exact config with the existing zero-call validator. It never
authenticates, uploads, renders video, or overwrites an existing package.

Gate 3 is deliberately not inferred. The creator must watch every final MP4 and
explicitly pass ``--gate3-approved``; the manifest cannot approve itself.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

try:
    from .config import (
        ConfigValidationError,
        dry_run_payload,
        load_publish_config,
        validate_video,
    )
except ImportError:  # pragma: no cover - direct script execution
    from config import (
        ConfigValidationError,
        dry_run_payload,
        load_publish_config,
        validate_video,
    )


class PrepareError(ValueError):
    """A safe preparation/refusal message without credentials or API details."""


def _resolve_path(value: Any, base_dir: Path, *, field: str) -> Path:
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise PrepareError(f"{field}: a file path is required")
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base_dir / path
    return path.resolve()


def _read_description(entry: Dict[str, Any], base_dir: Path, index: int) -> str:
    has_inline = "description" in entry
    has_file = entry.get("descriptionFile") is not None
    if has_inline == has_file:
        raise PrepareError(
            f"videos[{index}]: provide exactly one of 'description' or "
            "'descriptionFile'"
        )
    if has_inline:
        text = entry["description"]
        if not isinstance(text, str) or not text.strip():
            raise PrepareError(f"videos[{index}]: description must contain text")
        return text

    source = _resolve_path(
        entry.get("descriptionFile"), base_dir, field=f"videos[{index}].descriptionFile"
    )
    try:
        text = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise PrepareError(
            f"videos[{index}]: descriptionFile cannot be read as UTF-8: {source}"
        ) from exc
    if not text.strip():
        raise PrepareError(f"videos[{index}]: descriptionFile contains no text")
    return text


def _read_manifest(manifest_path: Path) -> Dict[str, Any]:
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PrepareError(f"manifest cannot be read as JSON: {manifest_path}") from exc
    if not isinstance(data, dict):
        raise PrepareError("manifest top level must be a JSON object")
    videos = data.get("videos")
    if not isinstance(videos, list) or not videos:
        raise PrepareError("manifest must contain a non-empty 'videos' array")
    return data


def _write_new_text(
    path: Path, text: str, created: Optional[List[Path]] = None
) -> None:
    """Write a new file without ever replacing an existing user file.

    The path is registered in ``created`` immediately after the exclusive
    open succeeds — before any bytes are written — so a mid-write failure
    (e.g. disk full) still cleans up the partial file we created, while a
    pre-existing file (open "x" refuses) is never registered or deleted.
    """
    with path.open("x", encoding="utf-8") as handle:
        if created is not None:
            created.append(path)
        handle.write(text)
        handle.flush()


def _config_path_value(source: Path, output_dir: Path) -> str:
    """Store a portable relative path when the asset lives under the output
    directory; fall back to the absolute path otherwise.

    Relative paths keep the prepared config usable after the package is moved
    (PC → Drive → Termux) and let drive_validate pin it by package-relative
    path. Absolute fallbacks remain supported by the validator's --base-dir
    resolution and by drive_validate for assets inside the package.
    """
    try:
        return source.resolve().relative_to(output_dir.resolve()).as_posix()
    except ValueError:
        return str(source)


def _remove_created(paths: Sequence[Path]) -> None:
    for path in reversed(paths):
        try:
            path.unlink()
        except OSError:
            # Cleanup is best-effort; never remove a pre-existing user file.
            pass


def prepare_batch(
    manifest_path: Path,
    output_path: Path,
    *,
    gate3_approved: bool = False,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Create and validate one combined private config, with zero API calls.

    ``gate3_approved`` is a creator attestation, not a manifest setting. It must
    be exactly true and is only meaningful after the creator has watched every
    final MP4 end-to-end. The function never performs authentication or upload.
    """
    if gate3_approved is not True:
        raise PrepareError(
            "Gate 3 approval must be explicitly confirmed with --gate3-approved "
            "after watching every final MP4; no files were written"
        )

    manifest_path = Path(manifest_path).expanduser().resolve()
    output_path = Path(output_path).expanduser().resolve()
    result_path = output_path.parent / "publish-result.json"
    if output_path.exists():
        raise PrepareError(f"output config already exists; refusing to overwrite: {output_path}")
    if result_path.exists():
        raise PrepareError(
            f"publish-result.json already exists beside the output; refusing a new package: "
            f"{result_path}"
        )

    data = _read_manifest(manifest_path)
    base_dir = manifest_path.parent
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None or current_time.utcoffset() is None:
        raise PrepareError("now must be timezone-aware")
    current_time = current_time.astimezone(timezone.utc)

    # Validate every entry in a temporary directory first. This catches metadata
    # and asset errors before creating any files in the destination package.
    prepared: List[Dict[str, Any]] = []
    seen_ids = set()
    with tempfile.TemporaryDirectory(prefix="coderanimeme-prepare-") as temporary:
        temporary_dir = Path(temporary)
        for index, entry in enumerate(data["videos"]):
            if not isinstance(entry, dict):
                raise PrepareError(f"videos[{index}]: entry must be a JSON object")
            if "gate3Approved" in entry:
                raise PrepareError(
                    f"videos[{index}]: gate3Approved cannot be set in the manifest; "
                    "use --gate3-approved only after watching the final MP4"
                )
            if entry.get("privacyStatus", "private") != "private":
                raise PrepareError(
                    f"videos[{index}]: this preparation stage permits private uploads only"
                )
            if entry.get("publishAt") is not None:
                raise PrepareError(
                    f"videos[{index}]: scheduling is not part of package preparation"
                )
            if "kind" not in entry:
                raise PrepareError(f"videos[{index}]: kind is required ('long' or 'short')")

            video_path = _resolve_path(entry.get("file"), base_dir, field=f"videos[{index}].file")
            thumbnail_path = _resolve_path(
                entry.get("thumbnailFile"),
                base_dir,
                field=f"videos[{index}].thumbnailFile",
            )
            description = _read_description(entry, base_dir, index)
            temporary_description = temporary_dir / f"{index}-description.txt"
            temporary_description.write_text(description, encoding="utf-8")

            raw = {
                "id": entry.get("id"),
                "kind": entry.get("kind"),
                "file": str(video_path),
                "title": entry.get("title"),
                "descriptionFile": str(temporary_description),
                "tags": entry.get("tags"),
                "categoryId": entry.get("categoryId"),
                "privacyStatus": "private",
                "publishAt": None,
                "selfDeclaredMadeForKids": entry.get("selfDeclaredMadeForKids"),
                "containsSyntheticMedia": entry.get("containsSyntheticMedia"),
                "thumbnailFile": str(thumbnail_path),
                "notifySubscribers": entry.get("notifySubscribers", False),
                "gate3Approved": True,
            }
            for optional in ("playlistId", "relatedLongVideoId"):
                if optional in entry:
                    raw[optional] = entry[optional]
            if entry.get("captionsFile") is not None:
                raw["captionsFile"] = str(
                    _resolve_path(
                        entry.get("captionsFile"),
                        base_dir,
                        field=f"videos[{index}].captionsFile",
                    )
                )

            try:
                video = validate_video(
                    raw,
                    base_dir=output_path.parent,
                    now=current_time,
                    label=entry.get("id") if isinstance(entry.get("id"), str) else f"videos[{index}]",
                )
            except ConfigValidationError as exc:
                raise PrepareError("\n".join(exc.errors)) from exc
            if video.id in seen_ids:
                raise PrepareError(f"duplicate video id in manifest: {video.id}")
            seen_ids.add(video.id)

            output_description = output_path.parent / f"{video.id}-description.txt"
            final_raw = dict(raw)
            final_raw["descriptionFile"] = output_description.name
            final_raw["file"] = _config_path_value(
                video_path, output_path.parent
            )
            final_raw["thumbnailFile"] = _config_path_value(
                thumbnail_path, output_path.parent
            )
            if final_raw.get("captionsFile") is not None:
                final_raw["captionsFile"] = _config_path_value(
                    Path(final_raw["captionsFile"]), output_path.parent
                )
            prepared.append(
                {
                    "video": video,
                    "description": description,
                    "description_path": output_description,
                    "raw": final_raw,
                }
            )

    # Re-check destinations immediately before writing; all writes use 'x' so an
    # existing file can never be replaced, even if another process races us.
    for item in prepared:
        if item["description_path"].exists():
            raise PrepareError(
                f"description file already exists; refusing to overwrite: "
                f"{item['description_path']}"
            )
    if output_path.exists() or result_path.exists():
        raise PrepareError("output package already exists; refusing to overwrite it")

    created: List[Path] = []
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        for item in prepared:
            _write_new_text(
                item["description_path"], item["description"], created
            )
        config_data = {"videos": [item["raw"] for item in prepared]}
        _write_new_text(
            output_path,
            json.dumps(config_data, ensure_ascii=False, indent=2) + "\n",
            created,
        )

        # Validate the exact files that will be used later, not just the temp
        # representations. This also checks the destination result-file guard.
        videos = load_publish_config(
            output_path,
            base_dir=output_path.parent,
            now=current_time,
            force_new=False,
        )
    except Exception:
        _remove_created(created)
        raise

    payload = dry_run_payload(videos)
    payload["prepared"] = True
    payload["configPath"] = str(output_path)
    payload["gate3Approved"] = True
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare and zero-call validate one combined private upload package."
    )
    parser.add_argument("--manifest", required=True, help="JSON batch manifest path")
    parser.add_argument("--output", required=True, help="Destination publish-config.json path")
    parser.add_argument(
        "--gate3-approved",
        action="store_true",
        help="Creator attestation that every final MP4 was watched and approved end-to-end",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.gate3_approved:
        print(
            "REFUSED — no files written and no API calls made. Watch every final MP4 "
            "and explicitly confirm Gate 3 with --gate3-approved.",
            file=sys.stderr,
        )
        return 2
    try:
        payload = prepare_batch(
            Path(args.manifest),
            Path(args.output),
            gate3_approved=True,
        )
    except (PrepareError, ConfigValidationError, OSError, ValueError) as exc:
        print(f"REFUSED — no API calls were made: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
