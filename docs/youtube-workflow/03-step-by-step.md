# 🎬 The Workflow — step by step (you + Arena, together)

> Read top-to-bottom once. After that, just say *"new video"* and Arena walks
> the phases with you. **Stop at every 🚦 gate until you approve.**

```
IDEA ──▶ 0 Brief ──▶ 1 Script+Code ──▶ 🚦 GATE 1 ──▶ 2 Drive pack ──▶
3 You record ──▶ 4 Arena edits ──▶ 🚦 GATE 2 (thumb+voice) ──▶
5 Final render ──▶ 🚦 GATE 3 ──▶ 6 You upload ──▶ 7 Site+archive ──▶ DONE
```

---

## Phase 0 — Idea & brief · *You + Arena*

- **You:** give a one-line idea, or say *"surprise me"* (Arena then proposes
  3 topics ranked by visual payoff + beginner search demand).
- **Arena:** picks format (**Short 9:16 default**), title options (≤60 chars,
  outcome-first), the *one* visual promise, and fills `04-templates.md` Brief.
- Output: title (working), format, target length, the result the viewer sees in frame 1.

## Phase 1 — Script, code & CodeType plan · *Arena → 🚦 Gate 1*

- **Arena writes the script FIRST, timed to the voice clock**
  (~800–900 spoken chars/min ≈ 130–150 wpm). Example: a 30 s Short ≈ 65–75 words.
  Structure: **Hook (result on screen) → Rewind ("watch this code…") → Typing
  beats synced to lines → Payoff return → Loop CTA** ("code with me").
- **Arena writes/optimises the source code** — short, readable when typed,
  one idea only. For web demos also a **self-contained `.html`** (inline CSS)
  so it runs by double-click; for Python a single runnable `.py`.
- **Arena calculates CodeType settings** (speed = chars ÷ typing-seconds —
  formula + table in `05-presets-and-specs.md`) and writes the shot list:
  which seconds are *output*, which are *typing*, where captions appear.
- 🚦 **GATE 1 — you approve:** hook + script + code + title. Arena changes
  anything you mark. *No recording, no voiceover before this.*

## Phase 2 — Drive pack · *Arena*

- Arena creates/reuses the folder `CoderAnimeMe - Video-XXX - ShortName`
  (existing: Video-003 ✅ published, Video-004 Lotus ✅ published 26 Dec 2026 — long-form + Short, Video-005 pre-created) with:
  `01_code/` (source + runnable demo + CodeType share-link/settings),
  `02_recordings-from-you/` (empty — your drop zone), `03_exports/`,
  `04_upload-package/` (title, description, tags, script, pinned comment).
- Arena uploads the code copy and sends you the folder link + a
  *what-to-record* note (exact settings below). Templates: `04-templates.md`.
- **You:** download `01_code/`, open the demo once to confirm it runs.

## Phase 3 — You record · *You (phone or PC, ~5 minutes)*

1. **Output clip (hero):** run the demo full-screen, record ~10–20 s of the
   finished animation/result. *This is frame 1 of the final video.*
2. **Typing clip:** open [CodeType Studio](https://pabitra27706-oss.github.io/Code-writer/),
   paste/import the code, apply Arena's settings (or the share-link),
   press `R` (record) → `Space` play → download the MP4.
3. Upload both clips into `02_recordings-from-you/` with the given names
   (`01-output.mp4`, `02-typing.mp4`). Tell Arena *"uploaded"*.
   *(Alt path: if you prefer, record your own voice instead of Arena's —
   drop `03-my-voice.mp3` in the same folder and skip Phase 4a.)*

## Phase 4 — Arena edits · *Arena*

- **4a Voiceover:** Arena auditions a voice once for the channel
  (`add_voice`, ~15 s sample from the real script — you pick A/B), then
  generates the approved script scene-by-scene, timed to the clips.
- **4b Assembly (ffmpeg):** output-clip hook → typing clip → output payoff,
  tight cuts every few seconds (pattern interrupts), voice muxed on top,
  typing sound ducked 15–20 dB under voice (or removed), loudness ≈ **−14 LUFS**,
  captions burned in (word-by-word highlight optional), channel end-card with
  ≈2 s hold so nothing is cut off. Exact commands: `05-presets-and-specs.md`.
  *(Honest limit: in the Arena sandbox ffmpeg must be installed before
  Arena-side rendering — `which ffmpeg` was empty on 26 Dec 2026; the scripts
  in `tools/video/` run on your PC or wherever ffmpeg exists. Arena never
  claims a render it did not perform.)*
- **4c Frames + thumbnail:** Arena extracts key frames (result frame first),
  shows you **2 thumbnail candidates** (real frame composited with channel
  pink `#ff4d6d` → cyan `#00c2ff` styling, ≤5 words, phone-readable).
- 🚦 **GATE 2 — you pick:** thumbnail A/B + voice sample. Arena regenerates
  the rejected parts only.

## Phase 5 — Final render & upload package · *Arena → 🚦 Gate 3*

- Arena exports `final-1080p-9x16.mp4` (+ long-form master if applicable),
  writes the full upload package (title, description w/ code link +
  CodeType link, tags, chapters for long-form, pinned-comment text,
  Shorts caption + hashtags) — template in `04-templates.md`.
- 🚦 **GATE 3 — you approve the actual file** (play it end-to-end).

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
