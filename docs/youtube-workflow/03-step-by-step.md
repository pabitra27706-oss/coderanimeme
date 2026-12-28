# 🎬 The Workflow — step by step (you + Arena, together)

> Read top-to-bottom once. After that, just say *"new video"* and Arena walks
> the phases with you. **ONE STOP only (28 Dec 2026 update): Arena decides script/voice/thumbnail and never waits — the only approval stop is you watching the finals in Drive (see `steps.md` Part 2, which supersedes the gate wording below). Narration always uses the locked channel voice `voice-06`; typing recordings are never requested (finals are output-only).**

```
IDEA ──▶ 0 Brief ──▶ 1 Script+Code ──▶ 2 Drive pack ──▶
3 Recordings if any exist ──▶ 4 Arena edits ──▶
5 Final render ──▶ 🚦 ONLY STOP: you watch finals in Drive ──▶ 6 You upload ──▶ 7 Site+archive ──▶ DONE
```

---

## Phase 0 — Idea & brief · *You + Arena*

- **You:** give a one-line idea, or say *"surprise me"* (Arena then proposes
  3 topics ranked by visual payoff + beginner search demand).
- **Arena:** picks format (**Short 9:16 default**), title options (≤60 chars,
  outcome-first), the *one* visual promise, and fills `04-templates.md` Brief.
- Output: title (working), format, target length, the result the viewer sees in frame 1.

## Phase 1 — Script & code · *Arena (decides, no stop)*

- **Arena writes the script FIRST, timed to the voice clock**
  (~800–900 spoken chars/min ≈ 130–150 wpm). Example: a 30 s Short ≈ 65–75 words.
  Structure: **Hook (result on screen) → Output beats synced to narration → Payoff return → Loop CTA** ("code with me"). (Finals are output-only — zero code on screen.)
- **Arena writes/optimises the source code** — short, readable when typed,
  one idea only. For web demos also a **self-contained `.html`** (inline CSS)
  so it runs by double-click; for Python a single runnable `.py`.
- **Arena writes the shot list** (output beats + where captions appear).
  CodeType settings are relevant only if the creator explicitly requests
  a typing version (formula + table in `05-presets-and-specs.md`).
- **No stop here:** Arena picks hook + script + code + title itself and
  proceeds. Corrections welcome anytime; never waited for.

## Phase 2 — Drive pack · *Arena*

- Arena creates/reuses the folder `CoderAnimeMe - Video-XXX - ShortName`
  (existing: Video-003 ✅ published, Video-004 Lotus ✅ published 26 Dec 2026 — long-form + Short, Video-005 pre-created) with:
  `01_code/` (source + runnable demo + settings, only if a typing version is ever requested),
  `02_recordings-from-you/` (empty — your drop zone), `03_exports/`,
  `04_upload-package/` (title, description, tags, script, pinned comment).
- Arena uploads the code copy and sends the folder link. *No
  what-to-record note* — typing recordings are never requested (Phase 3).
  Templates: `04-templates.md`.
- **You:** download `01_code/`, open the demo once to confirm it runs.

## Phase 3 — Recordings (only if they already exist) · *Arena handles*

- **Never ask the creator for typing/code recordings.**
- If `02_recordings-from-you/` already contains recordings (any names/
  speeds), Arena uses/adapts them. Otherwise Arena renders the output
  from the code itself — the creator records nothing.
- *(Only if the creator offers their own voice recording does Phase 4a
  get skipped — otherwise narration is always locked voice `voice-06`.)*

## Phase 4 — Arena edits · *Arena*

- **4a Voiceover:** Arena generates the script scene-by-scene with the
  **locked channel voice `voice-06`** (male, picked once 28 Dec 2026 —
  same voice every video, no auditions), timed to the output.
- **4b Assembly (ffmpeg):** output-only throughout (zero code on screen):
  hook → output beats → payoff, tight cuts every few seconds (pattern
  interrupts), locked-voice narration on top, loudness ≈ **−14 LUFS**,
  captions burned in (word-by-word highlight optional), channel end-card with
  ≈2 s hold so nothing is cut off. Exact commands: `05-presets-and-specs.md`.
  *(Honest limit: in the Arena sandbox ffmpeg must be installed before
  Arena-side rendering — `which ffmpeg` was empty on 26 Dec 2026; the scripts
  in `tools/video/` run on your PC or wherever ffmpeg exists. Arena never
  claims a render it did not perform.)*
- **4c Frames + thumbnail:** Arena extracts key frames (result frame first),
  prepares **2 thumbnail candidates** (real frame composited with channel
  pink `#ff4d6d` → cyan `#00c2ff` styling, ≤5 words, phone-readable).
- **Thumbnail: Arena picks the winner itself** (no A/B stop). Voice is
  always locked `voice-06`.

## Phase 5 — Final render & upload package · *Arena → ⭐ THE ONLY STOP*

- Arena exports `final-1080p-9x16.mp4` (+ long-form master if applicable),
  writes the full upload package (title, description w/ code link +
  CodeType link, tags, chapters for long-form, pinned-comment text,
  Shorts caption + hashtags) — template in `04-templates.md`.
- ⭐ **THE ONLY STOP — you approve the actual files in Drive** (play them end-to-end with sound). Nothing before this point waits for approval.

## Phase 6 — Publish · *You*

- **You upload** to YouTube (Studio → Short/long-form), paste title/description/tags,
  upload the chosen thumbnail, set audience/captions, tick the
  *altered/AI-voice disclosure* honestly if asked, publish.
- **You send Arena the YouTube URL.**

## Phase 7 — Website & archive · *Arena*

- Arena adds `assets/code/video/video-XXX/…`, `assets/data/videos/video-XXX.json`,
  thumbnail under `assets/images/videos/video-XXX/`, registers it in
  `assets/data/index.json`, validates JSON, commits **only to the current
  branch** and pushes. Raw recordings stay in Drive — never in Git
  (`06-drive-and-git.md`). Video-003 (below) is the reference example.

---

## Worked reference — Video-003 (published 25 Dec 2026, what "done" looks like)

`Welcome to CoderAnimeMe 🚀 | CSS Animated Page in Seconds` · Shorts `XqP2HrRU2WQ` · 28 s

| Artefact | Where |
|---|---|
| Code | `assets/code/video/video-003/welcome.css` + `welcome.html` (self-contained demo) |
| Voiceover | `assets/code/video/video-003/voiceover.mp3` |
| Thumbnail | `assets/images/videos/video-003/thumbnail-final.jpg` (+ `-clean` backup) |
| Upload package | `assets/code/video/video-003/upload-package.md` |
| Metadata | `assets/data/videos/video-003.json` → registered in `assets/data/index.json` |
| Drive mirror | Folder `CoderAnimeMe - Video-003`: 2 recordings, typing MP4, voiceover MP4, thumbnail, upload-package |

Copy this shape for every new video — `tools/video/new-video.py` scaffolds it.
