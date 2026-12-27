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

## Public Drive download + zero-call validation

- Public sharing is limited to a creator-approved folder or file set. Use
  read-only, link-only access; never make the whole Drive public by implication.
  Never place OAuth tokens, client secrets, `.env`, or credentials in Drive.
- The downloader manifest pins every file by Drive ID, relative path, size, and
  SHA-256. It refuses absolute/parent paths, hash mismatches, and overwriting a
  different existing file.
- For `.py` and `.sh` helper files, use a `.txt` Drive filename when needed to
  avoid Drive's executable-file warning page. Keep the file ID and content hash
  pinned, and save the downloaded bytes locally under the intended safe name.
- Transient Drive disconnects and selected HTTP failures may be retried up to
  three total attempts with fresh temporary files. Hash mismatches are refused
  without retrying or installing partial content.
- `tools/youtube/drive_validate.py` downloads those pinned files and invokes only
  `publish_video --dry-run`, separately for each config when needed for older
  repository checkouts. It has no live-upload flags and never reads OAuth
  credentials. A successful run must show `apiCallsMade: 0` and the expected
  config/video counts; an incomplete result is refused rather than trusted.
- If the video is already in YouTube Studio, this is validation only. Do not
  upload it again or provide a live-upload command for that package.
- Keep long and Short configs in separate directories so their result files are
  separate. Preserve earlier results and never automatically repeat a successful
  upload after a partial failure.
