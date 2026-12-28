# CoderAnimeMe Video Production Skill (agent entry point)

> **You + Arena build beautiful YouTube videos together.** Full human guide:
> [`docs/youtube-workflow/README.md`](docs/youtube-workflow/README.md) — agent, start there, then follow this file.
> Written/verified **26 Dec 2026**. Keep per-video artefacts in Drive + the site JSON, never as new workflow docs.
>
> **⚠️ RULES UPDATE (28 Dec 2026 — supersedes conflicting wording below): follow `steps.md`. Creator does ONLY 2 things per video: (1) type/record the 2 complete-code takes Arena prepares (landscape LONG + portrait SHORT), (2) validate finals in Drive after the edit (ONE stop). Arena decides/picks concept/script/title/voice/thumbnail itself and asks for nothing else; narration = locked channel voice `voice-06` in every video; every final contains the complete code-writing segment from the creator's takes (speed fixed in edit; Arena-rendered typing only as fallback if the creator opts out).**

## Roles

- **Arena (assistant):** research, brief, script (voice-clock timed), code + runnable demo,
  CodeType settings, Drive folder/files, voiceover (locked channel voice `voice-06`, reused every video),
  editing/assembly, frames + thumbnail candidates, title/description/tags/upload-package,
  Git/site metadata. Commits **only to the current branch**.
- **User (creator) — only 2 jobs:** (1) types/records the 2 takes Arena prepares
  (landscape complete LONG code + portrait complete SHORT code) and replies
  "uploaded"; (2) watches & validates the final files in Drive after the edit
  (the only approval stop). Then runs Arena's ready-made Termux commands and
  sends the URL. Arena asks for nothing else.

## Non-negotiables

1. **Proof-first hook:** frame 1 = the finished result. Shorts hook ≤2 s; long-form payoff ≤15–35 s.
2. **Script before recording**, sized to voice (≈130–150 wpm; 30 s ≈ 65–75 words).
   Typing comes from the creator's 2 Job-#1 takes (complete code, speed fixed in the edit); the CodeType speed formula (`code_chars ÷ typing_seconds`) sizes Arena's recording-instructions, and the edit absorbs any speed miss — never demand a re-record.
3. **Real output only:** AI may style a thumbnail *background*; it must never fake the program's result.
4. **One approval stop:** creator watches the final files in Drive and approves them (never skip). Script/voice/thumbnail: Arena decides, no stops (see `steps.md`).
5. **Honest rendering:** say when ffmpeg/tooling is missing (it was absent in the Arena
   sandbox on 26 Dec 2026) — use `tools/video/inspect-and-build.sh` where ffmpeg exists;
   never claim a render that didn't happen. Tick AI-voice disclosure on upload.
6. **GitHub = website only; Drive = everything else.** Only files referenced
   by `assets/data/videos/video-XXX.json` (listed code files + referenced
   thumbnail) plus website code/data and governance docs may enter Git.
   ALL audio, ALL video, ALL working notes (briefs/scripts/edit notes/upload
   packages), captions, previews and candidates live **only in the Drive
   pack** — no "small mp3" exception. `.gitignore` blocks these patterns;
   run `python3 tools/check_boundary.py` before every commit (CI enforces
   it too). Full rules: `docs/youtube-workflow/06-drive-and-git.md` +
   `AGENTS.md` boundary/preflight sections.
7. **Preflight before any video:** Drive pack folders exist, branch/pipeline
   confirmed, boundary checker passes, handoff values + finals-approval status
   recorded (see `AGENTS.md` §Preflight) — set everything before anything.
8. **Drive is exchange-only, 15 GB, no backups:** keep the newest **20**
   video packs; when a new pack would exceed 20, delete the **oldest 10**
   published+archived packs (creator confirms the list in chat first;
   permanent delete). Agent Handoff folder exempt; in-flight packs never
   deleted. **Log before you delete:** write one `docs/project-log/<slug>.md`
   per pack (IDs, URLs, contents, lesson) and commit+push it *before*
   deleting — history carries on in Git after the pack is gone. See
   `AGENTS.md` §Drive retention.

## Standard workflow (9 phases — detail: `docs/youtube-workflow/03-step-by-step.md`)

0. **Brief** — one-line promise, title options, format (Short 9:16 default). → templates §A
1. **Script + code** (Arena decides — no stop)
2. **Drive pack** — `CoderAnimeMe - Video-XXX - Slug/{01_code,02_recordings-from-you,03_exports,04_upload-package}`;
   upload code + recording-instructions; send ONE short recording request (the creator's Job #1)
3. **Recordings** — creator types 2 complete-code takes (landscape LONG + portrait SHORT) per the instructions; Arena downloads/probes them itself and uses them as-is, speed fixed in edit (Arena-rendered typing only if the creator explicitly opts out)
4. **Arena edits** — inspect (ffprobe) → locked-voice (`voice-06`) narration → flash/typing/cards/payoff assembly per `steps.md` FINAL EDIT PATTERN, SRT captions,
   −14 LUFS → frames → 2 thumbnail candidates from the *real* result frame (Arena picks winner)
5. **Final render + upload package** → ⭐ **ONLY STOP** (user plays the files in Drive + approves)
6. **User publishes** on YouTube, sends URL — **or** runs the one strict pipeline
   command (`tools/youtube/pipeline.py`: private upload → processing/thumbnail →
   optional captions/publish/playlist → site handoff files) after Gate 3, with
   each live stage explicitly authorized in that command; creator jobs are only:
   type the 2 takes → watch/validate finals in Drive → run the
   single command Arena gives → spot-check Studio. Never both routes for one video.
7. **Arena archives** — copy ONLY site-needed files into Git (JSON-listed code
   + referenced thumbnail + `video-XXX.json` + `index.json` registration);
   all notes/audio/video/captions stay in Drive. Validate JSON, run
   `tools/check_boundary.py`, then commit+push (current branch)
8. **Review at 7 days** — Shorts: viewed-vs-swiped + %viewed/loop; Long: CTR + retention. Log the lesson.

Presets/specs/ffmpeg: [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md) ·
Drive+Git rules: [`06-drive-and-git.md`](docs/youtube-workflow/06-drive-and-git.md) ·
Checklist: [`checklist.md`](docs/youtube-workflow/checklist.md) ·
Scaffold: `python3 tools/video/new-video.py <n> "<Title>"`

## Lessons from Video-004 (first full long + Short run, 26 Dec 2026)

- **Creator cannot preview MP4s in the Arena viewer** — always send the Google Drive file-preview link for the finals approval decision.
- **Shorts get their own clean folder** (`short/` locally, separate Drive folder): comment-free code file + a Shorts-only `GUIDE.md`, nothing unnecessary.
- **Narration sentence order follows the code/output order** (file order), not topic order. (Every final includes the complete code-writing segment from the creator's Job-#1 takes, then the payoff.)
- **Looping Shorts:** last frame = first frame (same still) for a seamless loop; publish the long video first, then set it as the Short's related video + link it in the description.
- Record the finals approval and both published URLs in `edit-notes.md` the same day; Phase 7 (site JSON) closes the loop.

## Tools & links

- CodeType Studio (verified fixed & live, 26 Dec 2026 — evidence in `02-code-writer-verified.md`):
  https://pabitra27706-oss.github.io/Code-writer/ · repo https://github.com/pabitra27706-oss/Code-writer
- Channel palette: pink `#ff4d6d` → cyan `#00c2ff` · tagline: *Code. Create. Grow.*
- Reference videos (done correctly): Video-003, YouTube Shorts `XqP2HrRU2WQ` · Video-004 Lotus — first full long-form + Short run, published 26 Dec 2026 (long `vBZ3SB-QHrM`, Short `raetueC1Tgc`)
- Next folder already in Drive: Video-005 "Recursive Geometry" (title finalised by Arena — no approval stop)
