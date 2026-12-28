#!/usr/bin/env python3
"""Enforce the repository <-> Drive boundary (see AGENTS.md).

GitHub holds ONLY what the published website needs. Everything else about a
video (audio, recordings, renders, scripts, notes, captions, upload
packages) lives in the Google Drive pack. This checker fails (exit 1) if any
tracked file violates the boundary:

- audio/video/caption/archive extensions anywhere in the repo;
- any file under ``assets/code/`` not listed in a video JSON ``files[]``;
- any image under ``assets/images/videos/`` not referenced as a thumbnail;
- Markdown outside the governance allowlist (root rule files, ``docs/``,
  ``tools/``) — i.e. no per-video working notes in Git;
- credential filenames anywhere;
- tracked files larger than 5 MB.

Run before every commit (CI runs it too):

    python3 tools/check_boundary.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

FORBIDDEN_SUFFIXES = {
    ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus",
    ".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v",
    ".srt", ".zip",
}
SECRET_NAMES = {"client_secrets.json", "token.json", ".env"}
MD_ALLOWED_PREFIXES = ("docs/", "tools/")
MD_ALLOWED_ROOT = {"AGENTS.md", "README.md", "skill.md", "START-HERE.md", "steps.md"}
MAX_BYTES = 5 * 1024 * 1024


def load_referenced(root: Path) -> tuple[set[str], set[str]]:
    """Return (code paths, thumbnail paths) referenced by video data JSON."""
    code: set[str] = set()
    images: set[str] = set()
    data_dir = root / "assets" / "data" / "videos"
    if data_dir.is_dir():
        for path in sorted(data_dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for entry in data.get("files") or []:
                if isinstance(entry, dict):
                    ref = entry.get("path")
                    if isinstance(ref, str) and ref:
                        code.add(ref.lstrip("/"))
            thumb = data.get("thumbnail")
            if isinstance(thumb, str) and thumb:
                images.add(thumb.lstrip("/"))
    return code, images


def find_violations(
    tracked: list[str],
    referenced_code: set[str],
    referenced_images: set[str],
    sizes: dict[str, int] | None = None,
) -> list[str]:
    """Pure rule check over a tracked-file list (unit-testable)."""
    violations: list[str] = []
    for rel in tracked:
        path = Path(rel)
        suffix = path.suffix.lower()
        if suffix in FORBIDDEN_SUFFIXES:
            violations.append(
                f"{rel}: media/caption/archive files belong in Drive, never Git"
            )
        if path.name in SECRET_NAMES or path.name.startswith("client_secret"):
            violations.append(f"{rel}: credential file must never be tracked")
        if rel.startswith("assets/code/") and rel not in referenced_code:
            violations.append(
                f"{rel}: not listed in any assets/data/videos/*.json files[]; "
                "only site-needed code files belong in Git"
            )
        if rel.startswith("assets/images/videos/") and rel not in referenced_images:
            violations.append(
                f"{rel}: not referenced as a thumbnail by video JSON; "
                "candidates/variants stay in Drive"
            )
        if suffix == ".md" and rel not in MD_ALLOWED_ROOT \
                and not rel.startswith(MD_ALLOWED_PREFIXES):
            violations.append(
                f"{rel}: Markdown outside governance docs (AGENTS.md, skill.md, "
                "steps.md, docs/, tools/) belongs in the Drive pack, never Git"
            )
        if sizes and sizes.get(rel, 0) > MAX_BYTES:
            violations.append(
                f"{rel}: {sizes[rel]} bytes exceeds the 5 MB tracked-file limit"
            )
    return violations


def tracked_files(root: Path) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True
    )
    return [line for line in out.stdout.splitlines() if line]


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parent.parent
    tracked = tracked_files(root)
    referenced_code, referenced_images = load_referenced(root)
    sizes = {
        rel: (root / rel).stat().st_size
        for rel in tracked
        if (root / rel).is_file()
    }
    violations = find_violations(tracked, referenced_code, referenced_images, sizes)
    if violations:
        print("REFUSED: repository/Drive boundary violations:", file=sys.stderr)
        for violation in violations:
            print(f"  - {violation}", file=sys.stderr)
        print(
            "Move production files to the Drive pack; commit only site-needed "
            "files (see docs/youtube-workflow/06-drive-and-git.md).",
            file=sys.stderr,
        )
        return 1
    print(
        f"Boundary OK: {len(tracked)} tracked files, "
        f"{len(referenced_code)} referenced code files, "
        f"{len(referenced_images)} referenced thumbnails. "
        "No audio/video/notes/secrets tracked."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
