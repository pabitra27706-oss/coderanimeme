# CoderAnimeMe — Strict 4-Phase Agent To-Do List

> **MANDATORY FIRST ACTION:** Before doing any video work, **copy this file into the root of the new Drive video pack** (`CoderAnimeMe - Video-XXX - <slug>/AGENT-TODO.md`).
>
> **HOW TO FOLLOW THIS FILE (STRICT RULES):**
> 1. Work strictly in order from **Step 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4**.
> 2. **After completing every single step**, immediately mark it `[x]` done in the Drive copy of `AGENT-TODO.md` (add a short note or timestamp if helpful).
> 3. **Before ending any step or replying to the user**, ALWAYS run the **STOP/ASK CHECK**:
>    - *Am I allowed to stop or ask the user here?*
>    - Only stop/ask for: (a) choosing 1 idea when NO reference video was provided (Phase 1), (b) reviewing the demo output when NO reference was provided (Phase 1), (c) requesting the 2 code recordings (Job #1), (d) watching/approving the final MP4s (Phase 3 / Job #2), or (e) a real blocker.
>    - If NONE of those apply, **do NOT stop and do NOT ask — keep executing the next step immediately.**
> 4. **Git↔Drive boundary:** Keep GitHub for website-needed files only. All audio, video, `.srt` captions, working notes, and this per-video Drive copy stay in Drive. Run `python3 tools/check_boundary.py` before every commit.

---

## Step 0 — Preflight & Setup (NO stop)
- [ ] Run `python3 tools/check_boundary.py` — must pass.
- [ ] Confirm current branch is active and `tools/youtube/pipeline.py` exists.
- [ ] Check Drive pack count ≤ 20 (15 GB retention rule).
- [ ] Inspect the 3 newest Drive packs and follow the newest pack's structure.
- [ ] Create Drive pack `CoderAnimeMe - Video-XXX - <slug>` with `01_code/`, `02_recordings-from-you/`, `03_exports/`, `04_upload-package/`.
- [ ] **Copy this exact `AGENT-TODO.md` into the Drive pack root** and mark Step 0 items `[x]`.
- [ ] **Stop/Ask check:** Do NOT stop here. Proceed straight to Phase 1.

---

## Phase 1 — Plan, Code & Demo
- [ ] **Branch A — Reference video WAS provided:**
  - [ ] Start writing Long (commented) + Short (clean) code directly from the reference (own code only).
  - [ ] Mock-verify the code draws the expected output.
  - [ ] Upload both code files + `recording-instructions.md` to Drive `01_code/`.
  - [ ] **Skip demo-output review** and directly send ONE short request for the 2 code recordings (landscape 16:9 complete Long + portrait 9:16 complete Short).
- [ ] **Branch B — NO reference video was provided:**
  - [ ] Suggest curated ideas from `docs/content-ideas-reference.md` (with 1 clear recommendation).
  - [ ] **Allowed stop:** wait for creator to select 1 idea.
  - [ ] Write Long (commented) + Short (clean) code and mock-verify the output.
  - [ ] Render and upload a **demo output** to Drive for review.
  - [ ] **Allowed stop:** wait for creator to approve the demo output.
  - [ ] Upload both code files + `recording-instructions.md` to Drive `01_code/` and send ONE short request for the 2 code recordings.
- [ ] **Creator Job #1:** Creator uploads both takes to `02_recordings-from-you/` and replies `"uploaded"`.
- [ ] Mark all completed Phase 1 items `[x]` in the Drive `AGENT-TODO.md`.
- [ ] **Stop/Ask check:** Once both takes are uploaded, do NOT ask any more questions (no title/script/voice/thumbnail approvals). Proceed straight to Phase 2.

---

## Phase 2 — Build & Edit (Complete Everything in This Phase Together)
- [ ] Download and probe both creator takes (verify right file + orientation + complete code; never demand a re-record for speed/duration/filename).
- [ ] Build a **sentence → exact code line-range → recording timestamp** sync map before rendering.
- [ ] Auto-select the locked male channel voice (NO audition, NO asking).
- [ ] Render the output payoff frames (and synthesized SFX if applicable).
- [ ] Assemble **Long** final:
  - [ ] Natural pacing: **1.0×–1.3×** typing speed, target **2:00–3:30** (do NOT rush under 2 min).
  - [ ] **Sentence-by-sentence** voice-to-code sync (never talk about numbers/formulas over header/import typing).
  - [ ] Black chapter cards during 1.42 s silence breaths (no card before final payoff).
  - [ ] Persistent pink top-center banner on everything; no burned subtitles, floating panels, or end-card pills.
  - [ ] Clean micro-effects where helpful (subtle SFX, gentle formula zoom, slow payoff zoom).
- [ ] Assemble **Short** final:
  - [ ] Frame 1 finished poster/hook (1–2 s) → complete portrait typing → seamless payoff loop.
  - [ ] Portrait pink banner on everything; natural sentence pauses kept.
- [ ] Audio mastering: mono 48 kHz AAC, two-pass linear loudnorm **−14 LUFS**, TP ≤ −1 dB. Long silences ≥ 0.35 s ONLY at chapter cards.
- [ ] Build external `.srt` captions (never burned in) and **verify strictly increasing chronological timestamps** and correct text assignment.
- [ ] Sample start/end frames of every narration sentence to verify voice follows code line-for-line.
- [ ] Generate 2 thumbnail candidates from real output frames (keep both for Studio Test & Compare).
- [ ] Upload both final MP4s, `.srt` files, and thumbnails to Drive `03_exports/`.
- [ ] Mark all Phase 2 items `[x]` in the Drive `AGENT-TODO.md`.
- [ ] **Stop/Ask check:** NOW stop for **Phase 3 (Creator Review)** — the only final approval stop.

---

## Phase 3 — Creator Review & Changes (Job #2 — Only Final Stop)
- [ ] Creator watches **both** final MP4s in Drive **with sound on their phone**.
- [ ] If changes are requested: apply fixes, re-upload finals to Drive `03_exports/`, re-run QC, and wait again.
- [ ] Record explicit creator approval (`"passed"`) for both exact files.
- [ ] Mark all Phase 3 items `[x]` in the Drive `AGENT-TODO.md`.
- [ ] **Stop/Ask check:** After `"passed"`, do NOT ask unnecessary questions. Proceed straight to Phase 4.

---

## Phase 4 — Package, Upload Together & Update GitHub
- [ ] **Drive package:**
  - [ ] Write `long-description.txt` and `short-description.txt` with **predictable website code links pre-filled before upload**:
    - Long: `https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00X`
    - Short: keep verbatim attached-Long pointer **AND** add separately `https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00Xs`
  - [ ] Set `gate3Approved: true` in separate `03_exports/long/publish-config-long.json` and `03_exports/short/publish-config-short.json`.
  - [ ] Generate `drive-manifest.json` (SHA-256 + sizes + Drive IDs, separate `long/` and `short/` paths) and upload to `03_exports/`.
  - [ ] Create `04_upload-package/scheduled-upload-pack.md` (titles, descriptions, tags, pinned comments, settings).
  - [ ] Verify Drive sharing permissions on `03_exports` + `drive-manifest.json` (Anyone with link → Reader) before sending Termux commands.
- [ ] **Termux download & upload together:**
  - [ ] Give **one Termux command** to download everything from Drive together (Long + Short MP4s + `.srt` + thumbnails + configs) and run the zero-call **PLAN** (`apiCallsMade: 0`).
  - [ ] **Allowed stop:** wait for creator to paste plan output → verify IDs/counts/scopes/schedule.
  - [ ] Give the single **EXECUTE** command to upload **both** Long and Short together (private → processing → thumbnail → captions → schedule).
  - [ ] Remind creator to set `03_exports` back to Restricted and run `bash tools/youtube/cleanup_termux.sh`.
- [ ] **GitHub update (before merge):**
  - [ ] Copy only JSON-referenced code files + final thumbnails into the repo.
  - [ ] Update `youtubeUrl` and `youtubeId` from the Termux output in `assets/data/videos/video-00X.json` and `video-00Xs.json`.
  - [ ] Prepend **both** entries to `assets/data/index.json` (newest first).
  - [ ] Run `python3 tools/check_boundary.py` and offline tests; commit + push to the current branch.
- [ ] Mark all Phase 4 items `[x]` in the Drive `AGENT-TODO.md`.
- [ ] **Stop/Ask check:** Report completion + PR ready to merge + quick publish-day Studio checklist (Related Video on Short, pin comments, spot-check CC + AI disclosure).
