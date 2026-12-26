# 🗂️ Drive & Git — where everything lives

## Google Drive — one folder per video (exchange hub)

Folder name: `CoderAnimeMe - Video-XXX - ShortName`

```
CoderAnimeMe - Video-004 - <slug>/
├── 01_code/                 Arena: source + runnable demo (.html/.py) + CodeType settings/share-link
├── 02_recordings-from-you/  You:   01-output.mp4 · 02-typing.mp4 · (03-my-voice.mp3 optional)
├── 03_exports/              Arena: candidate masters, frames, voiceover.mp3
└── 04_upload-package/       Arena: upload-package.md (see templates §E)
```

**Existing folders (checked 26 Dec 2026):**

| Folder | State |
|---|---|
| `CoderAnimeMe - Video-003` | ✅ Published (Shorts `XqP2HrRU2WQ`); contains recordings, typing MP4, voiceover MP4, thumbnail, upload-package |
| `CoderAnimeMe - Video-004 - Lotus Flower with Python Turtle` | ✅ Published 26 Dec 2026 (long `vBZ3SB-QHrM` + Short `raetueC1Tgc`); code, recordings, exports and upload package inside |
| `CoderAnimeMe - Video-004S - Lotus Short` | ✅ Published Short's own folder: clean comment-free code + Shorts-only guide in `01_code/`, creator's typing clip in `02_recordings-from-you/`, finished Short in `03_exports/` |
| `CoderAnimeMe - Video-005 - Recursive Geometry` | Pre-created, **empty** — confirm the topic really is recursive geometry at Gate 1, otherwise rename before recording |

Rules: large recordings live **only** in Drive. Share code files with direct
raw-file download links when linking publicly. Rename the folder once the
Gate-1 title/topic is final — before any recording.

## GitHub (this repo, `coderanimeme`) — the public website catalogue

Per published video, Arena commits (current branch only):

```
assets/code/video/video-XXX/<source files + upload-package.md (+ voiceover.mp3 if small)>
assets/images/videos/video-XXX/thumbnail-final.jpg  (+ thumbnail-clean.jpg)
assets/data/videos/video-XXX.json        ← full metadata (see video-003.json as the model)
assets/data/index.json                   ← register the video id/file (+featured flag)
```

`video-XXX.json` fields: `id, title, description, longDescription, category,
tags[], thumbnail, youtubeUrl, youtubeId, datePublished, duration,
relatedProject, sourceRepo, hasLiveLink, liveLink, folderLink, files[{name,path,language}]`
— validate JSON (`python3 -m json.tool`) before committing, and prefer a
**`main`-branch raw link** in `files[].directLink` (branch-pinned raw links go stale).

## Never in Git (`.gitignore` in repo root)

Raw phone/PC recordings, near-lossless masters, temp frames — keep Git light
and the site fast. Thumbnails (jpg), code, JSON and the small voiceover mp3
(like Video-003's 219 KB) are fine.
