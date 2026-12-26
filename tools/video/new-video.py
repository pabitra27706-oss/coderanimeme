#!/usr/bin/env python3
"""Scaffold a new CoderAnimeMe video (Video-XXX) working folder + site JSON skeleton.

Usage:
  python3 tools/video/new-video.py 4 "Rainbow Button" --format short
  python3 tools/video/new-video.py 5 "Recursive Geometry" --format long

Creates (in videos-work/, git-ignored):
  video-00X/brief.md  script.md  shot-list.md  CHECKLIST.md
and prints the matching assets/data/videos/video-00X.json skeleton +
the Drive subfolder layout to create. It never touches existing files:
if the target exists it stops.
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("number", type=int, help="video number, e.g. 4")
    p.add_argument("slug", help='short title, e.g. "Recursive Geometry"')
    p.add_argument("--format", choices=["short", "long"], default="short")
    a = p.parse_args()

    vid = f"video-{a.number:03d}"
    slug_file = a.slug.lower().replace(" ", "-")
    work = ROOT / "videos-work" / vid
    if work.exists():
        sys.exit(f"STOP: {work} already exists — refusing to overwrite.")
    (work / "01_code").mkdir(parents=True)
    (work / "02_recordings-from-you").mkdir()
    (work / "03_exports").mkdir()
    (work / "04_upload-package").mkdir()

    (work / "brief.md").write_text(
        f"# {vid} Brief\n- Working title (<=60 chars): {a.slug}\n"
        f"- Format: {'Short 9:16 (25-45s)' if a.format=='short' else 'Long-form 16:9 -> atomise Shorts from it'}\n"
        "- One-line promise: Watch <result> happen from <just a few lines of code>.\n"
        "- Frame-1 result (second 1): \n- Loop ending: \n- Hooks: 1)  2)  3) \n", encoding="utf-8")
    (work / "script.md").write_text(
        "# Script (about 130-150 words/min)\n[HOOK - result on screen] \"\"\n"
        "[REWIND - typing begins] \"\"\n[BEATS - one per code idea] \"\"\n"
        "[PAYOFF RETURN] \"\"\n[LOOP CTA] \"\"\n", encoding="utf-8")
    (work / "shot-list.md").write_text(
        "# Record this\nSettings: ratio 9:16/16:9 - 1080p - MP4 - speed ___ cps - Humanize ON\n"
        "Clip1 `01-output.mp4`: run demo fullscreen, record finished result 10-20s.\n"
        "Clip2 `02-typing.mp4`: CodeType Studio https://pabitra27706-oss.github.io/Code-writer/ - R to record, Space to play.\n"
        "Upload both to 02_recordings-from-you/ then tell Arena: uploaded.\n", encoding="utf-8")
    (work / "CHECKLIST.md").write_text(
        (ROOT / "docs/youtube-workflow/checklist.md").read_text(encoding="utf-8")
        .replace("Video-XXX", f"{vid}: {a.slug}"), encoding="utf-8")

    skeleton = {
        "id": vid, "title": a.slug,
        "description": "TODO short description",
        "longDescription": "TODO long description with CodeType Studio link",
        "category": "tutorial",
        "tags": ["coderanimeme"],
        "thumbnail": f"assets/images/videos/{vid}/thumbnail-final.jpg",
        "youtubeUrl": None, "youtubeId": None,
        "datePublished": "2026-01-01", "duration": "00:00",
        "relatedProject": None,
        "sourceRepo": "https://github.com/pabitra27706-oss/Code-writer",
        "hasLiveLink": False, "liveLink": None, "folderLink": None,
        "files": [{"name": "TODO.py", "path": f"assets/code/video/{vid}/TODO.py", "language": "python"}],
    }
    print(f"Created {work.relative_to(ROOT)}/ with brief/script/shot-list/CHECKLIST")
    print(f"Drive folder to create: CoderAnimeMe - {vid.title()} - {a.slug}")
    print("  subfolders: 01_code/  02_recordings-from-you/  03_exports/  04_upload-package/")
    print("Site JSON skeleton (save later as assets/data/videos/%s.json, fill after publish):" % vid)
    print(json.dumps(skeleton, indent=2))

if __name__ == "__main__":
    main()
