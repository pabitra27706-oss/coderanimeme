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
| `CoderAnimeMe - Video-004S - Lotus Short` | ✅ Published Short's own folder: clean comment-free code + Shorts-only guide in `01_code/`, creator's existing recording in `02_recordings-from-you/`, finished Short in `03_exports/` |
| `CoderAnimeMe - Video-005 - Recursive Geometry` | Pre-created, **empty** — Arena finalises/renames the topic itself (no approval stop; see steps.md) |

Rules: large recordings live **only** in Drive. Share code files with direct
raw-file download links when linking publicly. Rename the folder once Arena finalises the title/topic — there is no
approval stop and no recording is requested from the creator (typing
recordings are never requested; see `steps.md`).

**Drive audit 27 Dec 2026 (via connected Drive):** 8 video packs at root
(Real Test 001 ×2, Video-003, Video-004, Video-004S, Video-005, Video-006,
Video-007) + `CoderAnimeMe - Agent Handoff` (holds a README copy) +
`CoderAnimeMe - API TEST`. Videos 005/006/007 packs have the standard
subfolders; their `03_exports/` hold the draft/final MP4s, and after the
Git boundary cleanup their voice lines, `captions.srt` and final thumbnails
were placed in `04_upload-package/` (Drive is now their only home outside
Git history).

## Drive retention — 15 GB, newest 20 packs (creator rule, 27 Dec 2026)

- Drive is an **exchange tool, not a backup**. No duplicate pack copies, no
  "just in case" archives — the published video lives on YouTube, and the
  website keeps only its JSON-referenced files in Git.
- **Keep the newest 20 video packs.** When a new pack would make 21, delete
  the **oldest 10 packs** (lowest video numbers) so the count returns to 11.
- Only **published + Phase-7-archived** packs are eligible (site JSON
  `youtubeUrl` present). Never delete in-flight/Gate-pending/scheduled packs.
- `CoderAnimeMe - Agent Handoff` is exempt forever; `CoderAnimeMe - API TEST`
  is not counted and may be deleted anytime.
- Deletion process: list candidates in chat → creator confirms → **log
  first** (below) → trash + **permanent delete** (trash still uses quota)
  → verify count. Each pack is currently ≈50–150 MB, so 20 packs ≈ 1–3 GB —
  the 15 GB ceiling is not near, but the count rule keeps it that way
  permanently.

### Log before you delete (history carries on)

Before any pack is deleted, write its history into the dedicated log folder
**`docs/project-log/`** (one `<pack-slug>.md` per deleted pack: video IDs,
published titles/URLs, site files kept in Git, pack contents and size,
deletion date/reason, lesson carried forward — format in that folder's
README), then **commit + push the log before deleting anything in Drive**.
The log lives in Git, so it survives the deletion and every future agent
reads it. No log file = no deletion, ever.

## GitHub (this repo, `coderanimeme`) — ONLY what the website needs

GitHub is the public website catalogue, nothing else. Per published video,
Arena commits (current branch only) **exactly**:

```
assets/code/video/video-XXX/<only the code files listed in files[] of the JSON>
assets/images/videos/video-XXX/<only the thumbnail file(s) referenced by the JSON>
assets/data/videos/video-XXX.json        ← full metadata (see video-003.json as the model)
assets/data/index.json                   ← register the video id/file (+featured flag)
```

Hard rule: **if a per-video file is not referenced by
`assets/data/videos/video-XXX.json`, it does not go in Git.** No exceptions
for "small" or "just in case" files.

`video-XXX.json` fields: `id, title, description, longDescription, category,
tags[], thumbnail, youtubeUrl, youtubeId, datePublished, duration,
relatedProject, sourceRepo, hasLiveLink, liveLink, folderLink, files[{name,path,language}]`
— validate JSON (`python3 -m json.tool`) before committing, and prefer a
**`main`-branch raw link** in `files[].directLink` (branch-pinned raw links go stale).

## Drive only — never in Git

Everything else about a video lives in the Drive pack (`01_code/`,
`02_recordings-from-you/`, `03_exports/`, `04_upload-package/`):

- **All audio** — voiceover, per-line voice files, music, stems
  (`.mp3/.wav/.m4a/.aac/.ogg/.flac/.opus`). No "small mp3" exception.
- **All video** — recordings, typing exports, masters, renders, previews.
- **All working notes** — briefs, scripts, edit notes, recording instructions,
  shot lists, voice scripts, upload packages, descriptions/captions drafts
  (`.md/.txt` inside a video pack). The only Markdown in Git is governance:
  `AGENTS.md`, `skill.md`, `README.md`, `docs/`, `tools/`.
- **Captions & archives** (`.srt`, `.zip`), frames, contact sheets, posters,
  preview GIFs/PNGs, thumbnail candidates/clean variants.
- Duplicate/alternate code versions not listed in the JSON `files[]`.

`.gitignore` blocks these patterns, and `tools/check_boundary.py` (also run
in CI) refuses any tracked violation. **Before every commit** run:

```bash
python3 tools/check_boundary.py
```

If it refuses, move the files to Drive — never commit around it with
`git add -f`. (Files removed from Git under this rule remain recoverable
from prior commit history until/unless the creator orders a history purge.)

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
- The pipeline downloads the same pinned files on Termux — and can fetch the
  manifest itself by Drive file ID (`--drive-manifest-id`), with identical
  pinning/validation before install and no manual curl/copy step. Progress
  prints to stderr only (stdout stays JSON). Termux copies are disposable
  working storage (`~/coderanimeme-<pack>/…`, ~65 MB per pair); after a
  completed upload, `tools/youtube/cleanup_termux.sh` deletes completed
  packs only. Drive remains exchange-only — no backups.
- If the video is already in YouTube Studio, this is validation only. Do not
  upload it again or provide a live-upload command for that package.
- Keep long and Short configs in separate directories so their result files are
  separate. Preserve earlier results and never automatically repeat a successful
  upload after a partial failure.
