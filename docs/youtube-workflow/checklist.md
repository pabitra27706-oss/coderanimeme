# ✅ Per-video checklist — copy into the Drive folder as `CHECKLIST.md`

## Preflight — set everything before anything (before Phase 0)
- [ ] Drive pack `CoderAnimeMe - Video-XXX - <slug>/{01_code,02_recordings-from-you,03_exports,04_upload-package}` exists
- [ ] Current branch confirmed · `tools/youtube/pipeline.py` present if automation route planned
- [ ] `python3 tools/check_boundary.py` passes (Git = website-only; all audio/notes/video/captions → Drive)
- [ ] Handoff values recorded (08-agent-handoff): exact paths, expected IDs/count, gates = not approved, secrets-dir name only
- [ ] Drive retention checked: video-pack count ≤ 20 (15 GB plan, exchange only — no backups); if a new pack exceeds 20, oldest-10 deletion list confirmed by creator before creating it
- [ ] Deletion (when due): `docs/project-log/<slug>.md` written + committed/pushed **before** any Drive pack is permanently deleted

Video-XXX: ______________________ · Format: Short 9:16 / Long 16:9 · Target length: ______

## Phase 0–1 — Brief & script (Arena → Gate 1)
- [ ] One-line promise + working title (≤60 chars) written
- [ ] Frame-1 result decided (proof-first hook)
- [ ] Script written & timed (≈130–150 wpm) · 3 hook variants offered
- [ ] Code written (one idea) + runnable demo (`.html`/`.py`) tested by Arena
- [ ] CodeType speed calculated (chars ÷ typing-seconds) + settings table written
- [ ] 🚦 **GATE 1 approved by you** (script + code + title)

## Phase 2–3 — Drive pack & your recording (You)
- [ ] Drive folder `CoderAnimeMe - Video-XXX - <slug>` created/renamed
- [ ] `01_code/` uploaded (source + demo + CodeType settings/share-link)
- [ ] You downloaded code & ran the demo once successfully
- [ ] `01-output.mp4` recorded (finished result, fullscreen, 10–20 s)
- [ ] `02-typing.mp4` recorded in CodeType Studio (MP4 download, no screen-recorder)
- [ ] Both uploaded to `02_recordings-from-you/` · you said "uploaded"

## Phase 4 — Edit (Arena → Gate 2)
- [ ] Recordings inspected (duration/resolution/audio — ffprobe report in Drive)
- [ ] Voice: channel voice reused / new audition picked · script generated per-scene
- [ ] Assembly: hook → typing → payoff, cuts/pattern-interrupts, captions, −14 LUFS, 2 s end hold
- [ ] Key frames extracted · 2 thumbnail candidates made from the REAL result frame
- [ ] 🚦 **GATE 2 approved by you** (thumbnail A/B + voice sample)

## Phase 5–7 — Publish & archive
- [ ] Final file played end-to-end by you · 🚦 **GATE 3 approved**
- [ ] Upload package final: title / description (+code & CodeType links) / tags / pinned comment / chapters (long-form)
- [ ] **You uploaded to YouTube** · YouTube URL sent to Arena
- [ ] Git updated with ONLY site-needed files: `video-XXX.json` + `index.json` + JSON-listed code + referenced thumbnail · JSON validated · `tools/check_boundary.py` passes · committed & pushed (current branch only)
- [ ] ALL audio, video, notes (.md), captions (.srt), previews/candidates stay in Drive only (not in Git) · folder tidied
- [ ] After 7 days: check viewed-vs-swiped / % viewed (Shorts) or CTR+retention (long) — note the lesson in the brief

**Loop ending check:** last frame ≈ first frame? · **Truth check:** output shown is the real program output?
