# ✅ Per-video checklist — copy into the Drive folder as `CHECKLIST.md`

## Preflight — set everything before anything (before Phase 0)
- [ ] Drive pack `CoderAnimeMe - Video-XXX - <slug>/{01_code,02_recordings-from-you,03_exports,04_upload-package}` exists
- [ ] Current branch confirmed · `tools/youtube/pipeline.py` present if automation route planned
- [ ] `python3 tools/check_boundary.py` passes (Git = website-only; all audio/notes/video/captions → Drive)
- [ ] Handoff values recorded (08-agent-handoff): exact paths, expected IDs/count, finals approval = not yet given, secrets-dir name only
- [ ] Drive retention checked: video-pack count ≤ 20 (15 GB plan, exchange only — no backups); if a new pack exceeds 20, oldest-10 deletion list confirmed by creator before creating it
- [ ] Deletion (when due): `docs/project-log/<slug>.md` written + committed/pushed **before** any Drive pack is permanently deleted

Video-XXX: ______________________ · Format: Short 9:16 / Long 16:9 · Target length: ______

## Phase 0–1 — Brief & script (Arena decides — no stop)
- [ ] One-line promise + working title (≤60 chars) written
- [ ] Frame-1 result decided (proof-first hook)
- [ ] Script written & timed (≈130–150 wpm) · Arena picks hook/title itself (one-line mention, no stop)
- [ ] Code written (one idea) + runnable demo (`.html`/`.py`) tested by Arena
- [ ] CodeType speed calculated for the creator's 2 Job-#1 takes (landscape LONG + portrait SHORT) and written into `recording-instructions.md`; edit absorbs any speed miss
- [ ] No approval stop here — Arena proceeds (only stop = finals in Drive)

## Phase 2–3 — Drive pack & recordings if any exist (Arena)
- [ ] Drive folder `CoderAnimeMe - Video-XXX - <slug>` created/renamed
- [ ] `01_code/` uploaded (source + demo)
- [ ] You downloaded code & ran the demo once successfully
- [ ] ⭐ Creator Job #1 done: BOTH takes in `02_recordings-from-you/` (landscape complete LONG code + portrait complete SHORT code), Arena downloaded/probed them itself; takes used as-is, speed fixed in edit, whole file on screen (never window-cut)

## Phase 4 — Edit (Arena — no stop)
- [ ] Recordings inspected (duration/resolution/audio — ffprobe report in Drive)
- [ ] Voice: locked channel voice `voice-06` (male — same every video, no audition) · script generated per-scene
- [ ] Assembly per newest approved pack (`steps.md` FINAL EDIT PATTERN): flash → complete typing (Job-#1 takes) → chapter cards → payoff, pink banner, external SRT captions (never burned), −14 LUFS
- [ ] Key frames extracted · 2 thumbnail candidates made from the REAL result frame
- [ ] Thumbnail winner picked by Arena (no A/B stop) · voice always `voice-06`

## Phase 5–7 — Publish & archive
- [ ] Final files played end-to-end by you · ⭐ **ONLY STOP: finals approved**
- [ ] Upload package final: title / description (+code link) / tags / pinned comment / chapters (long-form)
- [ ] **You uploaded to YouTube** · YouTube URL sent to Arena
- [ ] `assets/data/index.json` registration: BOTH ids prepended newest-first (Long featured=true, Short=false) — per-video JSON alone renders "Video not found" (Video-009 bug) · lookup simulated locally (id → data file → files[].path exists)
- [ ] Git updated with ONLY site-needed files: `video-XXX.json` + `index.json` + JSON-listed code + referenced thumbnail · JSON validated · `tools/check_boundary.py` passes · committed & pushed (current branch only)
- [ ] After merge + Pages rebuild: LIVE `video.html?id=video-XXX` (+Short) verified rendering (not "not found") · Long YouTube description code link pasted under FULL CODE heading + saved (uploaded description is blank there by design)
- [ ] ALL audio, video, notes (.md), captions (.srt), previews/candidates stay in Drive only (not in Git) · folder tidied
- [ ] After 7 days: check viewed-vs-swiped / % viewed (Shorts) or CTR+retention (long) — note the lesson in the brief

**Loop ending check:** last frame ≈ first frame? · **Truth check:** output shown is the real program output?
