# 🎬 CoderAnimeMe — THE FULL WORKFLOW (first to last, one file)

> **One file for the whole journey**: idea → script → code → recordings →
> edit → finals in Drive → ⭐ you watch + approve (the ONLY stop) →
> Drive pack → one Termux command → publish day → website →
> 48-hour audit. Every supporting document is referenced at the exact step
> where it is needed — you never have to hunt for which file to open.
>
> **Creator minimum job — ONLY 2 things per video:** ⭐ **(1) type/record
> the 2 takes Arena prepares** (landscape = complete LONG code, portrait =
> complete SHORT code; upload both to `02_recordings-from-you/`, reply
> "uploaded") → ⭐ **(2) after the edit, watch the finals in Drive with
> sound and validate/approve** (the only approval stop). Everything else
> is Arena's — Arena picks topic/script/title/voice/thumbnail itself (a
> reference/topic one-liner at the start is optional; blank = Arena
> picks), never asks for other approvals, IDs, or re-records. After
> validation Arena hands over ready-made copy-paste Termux commands;
> running them + publish-day taps are mechanical phone steps with no
> decisions left (Arena cannot run commands on your phone).
>
> Status snapshot: **28 Dec 2026** · merged to `main` (PR #5); new videos
> start from the latest `main` on a fresh branch.

---

## ✅ AGENT TO-DO LIST (4 Phases — Mandatory File)

**First action on every new video:** copy [`docs/youtube-workflow/AGENT-TODO.md`](docs/youtube-workflow/AGENT-TODO.md) into the root of the new Drive video pack (`CoderAnimeMe - Video-XXX - <slug>/AGENT-TODO.md`). Tick every step `[x]` right after completing it, and run the **Stop/Ask Check** before ending each step.

---

## ▶️ HOW TO START A NEW VIDEO — paste this prompt in a new chat

Copy the block below, fill the two blanks, and send it. The agent then reads
this file itself and starts at Step 0 — your job after that is only the
⭐ items in Part 1.

```text
Read steps.md (repo root) fully first, then AGENTS.md,
docs/youtube-workflow/08-agent-handoff.md, and the agent-note.txt at the
root of the newest approved Drive pack (Video-009). Before any video
work, run python3 tools/check_boundary.py and do the AGENTS preflight
(incl. Drive pack count <= 20) and the mandatory previous-pack check
(list newest packs root + subfolders; copy the newest pack and its
finals' edit pattern exactly). GitHub holds website files only — audio,
notes, video and captions stay in Drive.
Next video: reference/topic (optional, one line): ___  — blank is fine,
you pick the strongest concept yourself.
MINIMUM-CREATOR RULE: I will do only 2 things — (1) type/record the
takes you prepare, (2) validate the finals after the edit. Ask me for
nothing else: no concept/script/title/voice/thumbnail approvals, no
auditions, no A/B picks, no Drive-ID/file hunting (find packs yourself),
no re-record demands. Decide everything else yourself and keep going.
Voiceover AUTO-SELECTS the locked channel voice (no audition).
When the code is ready, give me ONE short recording request: exact
filenames, landscape 16:9 LONG code + portrait 9:16 SHORT code, complete
files top-to-bottom in one take each (instructions file goes in
01_code). I upload both to 02_recordings-from-you/ and reply
"uploaded" — then you download/probe them yourself and finish the edit.
Every final must contain the complete code-writing segment (my takes,
speed fixed in edit — whole file on screen, never window-cut) before
the output payoff. The ONLY approval stop is after finals are in Drive:
wait for me to watch + approve the exact files, then set
gate3Approved and hand me the exact Termux plan/execute commands.
Keep chat updates short: only the recording request, a milestone done,
or a real blocker.
```

Short version (if you prefer one line):
`Read steps.md + AGENTS.md + newest pack's agent-note.txt and start the next video. Reference/topic: abc.mp4 (optional, blank = you pick). Minimum-creator rule: ask me only for (1) the 2 typing takes once code is ready, (2) final validation after the edit — decide everything else yourself.`

---

## PART 0 — READ BEFORE STARTING ANY VIDEO

### Creator (you) — read these, in this order, once:

| # | File | Why |
|---|---|---|
| 1 | **This file** (`steps.md` — this file, at repo root) | The whole journey + your minimum jobs |
| 2 | [`09-easy-future-video-workflow.md`](docs/youtube-workflow/09-easy-future-video-workflow.md) | The short creator-led version of the same steps |
| 3 | [`START-HERE.md`](START-HERE.md) | Repo entry point + doc pointers |
| 4 | [`AGENTS.md`](AGENTS.md) | Hard rules (secrets, Drive↔Git boundary, upload safety) |
| 5 | [`SCHEDULED-UPLOADS-005-007.md`](docs/youtube-workflow/SCHEDULED-UPLOADS-005-007.md) | Posting slots (IST pair-days) + current schedule |
| 6 | The per-video pack doc for the current video (in `assets/code/video/video-00X/scheduled-upload-pack.md` and Drive `04_upload-package/`) | Exact titles, descriptions, tags, pinned comments, settings for *this* video |

### Arena (assistant) — must read before acting, every new chat:

| # | File | Why |
|---|---|---|
| 1 | [`08-agent-handoff.md`](docs/youtube-workflow/08-agent-handoff.md) | Persistent values, completed-package exclusions, command rules — **read first, always** |
| 2 | [`AGENTS.md`](AGENTS.md) | Hard rules; safety sections override chat memory |
| 3 | **This file** | Step order + the one-stop rule |
| 4 | [`tools/youtube/README.md`](tools/youtube/README.md) §Strict full pipeline | Exact CLI flags, stages, quota behaviour |
| 5 | [`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md) | Exact files/templates to create per video |
| 6 | Latest [`WORKLOG-2026-12-28.md`](docs/youtube-workflow/WORKLOG-2026-12-28.md) (and newer) | What already happened; never repeat finished uploads |

### Reference library (open at the step that cites it)

| File | Use it for |
|---|---|
| [`01-research-2026.md`](docs/youtube-workflow/01-research-2026.md) | Hooks, retention/CTR metrics, posting-time research, channel decisions |
| [`02-code-writer-verified.md`](docs/youtube-workflow/02-code-writer-verified.md) | CodeType Studio verified features + channel presets |
| [`03-step-by-step.md`](docs/youtube-workflow/03-step-by-step.md) | The classic 9-phase workflow (who does each phase) |
| [`04-templates.md`](docs/youtube-workflow/04-templates.md) | Brief, script, shot-list, thumbnail, upload-package templates |
| [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md) | Recording/editing specs: sizes, fps, audio, CodeType settings, ffmpeg |
| [`06-drive-and-git.md`](docs/youtube-workflow/06-drive-and-git.md) | Drive layout, Git boundary, naming, retention |
| [`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md) | Per-video file checklist (pack contents) |
| [`checklist.md`](docs/youtube-workflow/checklist.md) | Per-video tick-list (copy into the Drive pack) |
| [`../youtube-upload-automation/README.md`](docs/youtube-upload-automation/README.md) | Automation library index (docs 01–09 below) |
| [`../youtube-upload-automation/01-google-cloud-project-setup.md`](docs/youtube-upload-automation/01-google-cloud-project-setup.md) | Google Cloud project + Desktop OAuth client setup |
| [`../youtube-upload-automation/02-oauth-scopes-and-tokens.md`](docs/youtube-upload-automation/02-oauth-scopes-and-tokens.md) | Scope choices, personal-mode token lifetime, when re-login happens |
| [`../youtube-upload-automation/03-upload-flow-resumable.md`](docs/youtube-upload-automation/03-upload-flow-resumable.md) | How resumable upload + pending marker + lock work |
| [`../youtube-upload-automation/04-processing-thumbnail-captions-playlist-publish.md`](docs/youtube-upload-automation/04-processing-thumbnail-captions-playlist-publish.md) | Processing/thumbnail/captions/playlist/publish stage details |
| [`../youtube-upload-automation/05-shorts-specifics-and-manual-steps.md`](docs/youtube-upload-automation/05-shorts-specifics-and-manual-steps.md) | Shorts specifics + steps that stay manual forever |
| [`../youtube-upload-automation/06-quota-costs-and-error-handling.md`](docs/youtube-upload-automation/06-quota-costs-and-error-handling.md) | Quota buckets/costs, error meanings |
| [`../youtube-upload-automation/07-coderanimeme-integration-plan.md`](docs/youtube-upload-automation/07-coderanimeme-integration-plan.md) | How automation fits this channel's workflow |
| [`../youtube-upload-automation/08-testing-checklist-and-safety.md`](docs/youtube-upload-automation/08-testing-checklist-and-safety.md) | Pre-live test/safety checklist |
| [`../youtube-upload-automation/09-build-plan-and-learning-roadmap.md`](docs/youtube-upload-automation/09-build-plan-and-learning-roadmap.md) | Build history + learning roadmap |
| [`../youtube-upload-automation/SOURCES.md`](docs/youtube-upload-automation/SOURCES.md) | Cited sources for the automation docs |
| [`../../tools/youtube/README.md`](tools/youtube/README.md) | Tool-by-tool manual: pipeline, upload, finish, auth, drive_validate, cleanup |
| [`docs/content-ideas-reference.md`](docs/content-ideas-reference.md) | Future-proof library of 9 coding video pillars + 27 YouTube reference links beyond Turtle |
| [`../project-log/README.md`](docs/project-log/README.md) | **Deleted Drive packs only** — history that must survive retention deletions |
| [`../../skill.md`](skill.md) | The original 9-phase workflow (background — old approval stops superseded by Part 2) |
| [`WORKLOG-2026-12-26.md`](docs/youtube-workflow/WORKLOG-2026-12-26.md) · [`WORKLOG-2026-12-28.md`](docs/youtube-workflow/WORKLOG-2026-12-28.md) | Dated records of what Arena did, in order |

---

## PART 1 — WHO DOES WHAT (your minimum job is marked ⭐)

| Stage | ⭐ Creator (you) | Arena |
|---|---|---|
| Idea | ⭐ *Optional one-liner only:* drop a reference in Drive `01_code/` or name a topic — blank is fine | Picks the strongest concept itself if none given; research, hook, script |
| Script | — (Arena decides; correct anytime, never required) | Writes script + shot list, picks title/hook itself |
| Code | — (read only if curious) | Writes long + Short code files |
| Voice/thumbnail | — (Arena picks: male voice default, best thumbnail) | Generates narration + thumbnail candidates, picks winner |
| Typing recordings ⭐ JOB #1 | ⭐ Type/record the **2 takes Arena prepares in `01_code/`**: landscape 16:9 complete LONG code + portrait 9:16 complete SHORT code, one take each; upload to `02_recordings-from-you/`, reply "uploaded" | Sends ONE short recording request (instructions file + exact filenames/settings in `01_code/`); downloads/probes the takes itself; accepts them as-is (speed fixed in edit; never demands a re-record for speed/duration/name) |
| Typing/code footage | — (Arena builds the segment from Job #1 takes; complete code on screen, then payoff) | Edits the 2 creator takes per the newest approved pack pattern; Arena-rendered typing is ONLY a fallback if the creator explicitly opts out or a take is truly unusable |
| Edit | — | Merges, chapters, zoom punches, loudnorm, SRT captions, finals |
| Finals check ⭐ JOB #2 + THE ONLY STOP | ⭐ Watch both finals with sound; validate — reply "passed" or list fixes | Sets `gate3Approved` only after validation |
| Upload pack | — | Builds Drive pack: configs, pinned manifest, share link |
| Upload (after validation) | Run Arena's ready-made plan command, paste output · run execute command (mechanical; no decisions left) | Prepares every exact command/value itself, verifies the plan, stays on standby |
| Publish day | ⭐ Related Video attach + pin comments + phone check | Provides comment texts in the pack |
| Website | ⭐ Merge the branch when ready | Commits site files, fills URLs after you send them |
| Audit | ⭐ Send live URLs / screenshots at 48 h | Analyses vs baseline, proposes fixes |

---

## PART 2 — THE ONE STOP (the only time Arena waits for you)

Creator's rule (28 Dec 2026, replaces the old three-approval stops —
this file overrides Gate 1/Gate 2 wording in older docs):

- **CREATOR DOES ONLY 2 THINGS (minimum-work rule, 28 Dec 2026): (1)
  type/record the 2 takes Arena prepares (landscape LONG + portrait SHORT,
  complete code each) and upload them; (2) after the edit, watch the
  finals in Drive and validate/approve.** Arena must not ask the creator
  for anything else during production — no concept/script/title/voice/
  thumbnail approval, no auditions/A-B picks, no Drive IDs or file
  hunting (locate packs/files in Drive yourself), no metadata/format
  questions, no re-record demands. The recording request is the ONE
  mid-production ask: send it once, short, with an instructions file in
  `01_code/` (exact filenames + settings), then keep working on
  everything that doesn't need the takes. If no reference/topic was
  given, Arena picks the next concept itself. (Post-validation
  Termux/publish-day taps are mechanical phone actions Arena prepares
  word-for-word; they involve no decisions or approvals.)
- **Script, title, hook, voice, thumbnail: Arena decides and keeps going.**
  Defaults: **locked channel voice `voice-06`** (male narration,
  creator-picked 28 Dec 2026 — same voice in every video, no per-video
  auditions; if a new session's TTS rejects the old ID, re-audition one
  masculine narration voice once and update this line) · Arena picks the strongest thumbnail
  itself · best title/hook chosen by Arena. Mention each in one line as
  you go; the creator may correct anytime, but **never wait** for a reply.
  No voice auditions, no A/B pick requests, no alternatives lists.
- **Voiceover AUTO-SELECTS.** The locked channel voice (`voice-06`) is applied
  automatically to every video — no audition, no approval, no asking. (If a
  session's TTS rejects the old ID, re-audition one masculine voice once.)
- **Code-writing segment is COMPULSORY in every final (Long + Short).** Each
  final must show the code being written/typed, then the output payoff.
  Source: **the creator's 2 takes (Job #1)** — landscape LONG + portrait
  SHORT, each the complete code — used exactly as-is, speed fixed in the
  edit; never ask for a re-record for speed/duration/name, and never
  window-cut (the whole file passes on screen; never stretch/crop one
  orientation into the other). Arena-rendered typing is only a fallback
  if the creator explicitly opts out or a take is truly unusable
  (wrong/incomplete code or orientation) — then one short line, no
  lecture.
- **The creator's LAST step is the finals review** (the only stop below):
  watch the exact finals in Drive with sound + approve, or describe fixes.
- **Chat style: short.** Report only (a) what you need from the creator,
  (b) a milestone done (finals in Drive, with links), (c) a real blocker.
  No preflight reports, QA lectures, or narrated internal file edits.
- **THE ONLY STOP — finals approval.** After the edit, finals are uploaded
  to Drive `03_exports/` and Arena stops: creator watches every final MP4
  **with sound** and approves the exact files (or describes fixes). Only
  then does any upload command exist. The pipeline double-locks this:
  `--gate3-approved` flag **and** `gate3Approved: true` in each config.
  (Step 8's plan→paste→execute is the creator running commands, not an
  approval stop — keep it exactly as documented.)

---

## PART 3 — THE WORKFLOW, STEP BY STEP

### Step 0 — Idea (⭐ you: drop a reference or name a topic)

- Drop the reference MP4 into the new Drive pack `01_code/`, **or** just tell
  Arena the topic ("make a video about X").
- Arena checks channel fit + hook potential. Basis: [`01-research-2026.md`](docs/youtube-workflow/01-research-2026.md),
  [`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md).
- **MANDATORY previous-pack check (before brief/instructions/edit):** list the
  **3 newest completed Drive packs** (root + every subfolder) and copy the
  **newest pack's structure exactly** — folder layout, file names, where each
  file type lives. The newest pack is the template; docs never override it.
  If a doc paragraph conflicts with pack reality, follow the pack and fix
  the doc in the same session. (Added 28 Dec 2026 after Video-009 missed
  pack patterns by following stale text.)
- **Recordings gate — creator JOB #1 (the ONE mid-production ask):** once
  the code is ready, Arena sends **one short message + a
  `recording-instructions.md` in `01_code/`** requesting **2 separate
  takes** — landscape 16:9 complete LONG code, portrait 9:16 complete
  SHORT code, top→bottom in one take each, with exact upload filenames
  for `02_recordings-from-you/`. Creator uploads both and replies
  "uploaded"; Arena then downloads/probes them itself (never ask the
  creator to hunt for IDs or filenames). Creator speeds are welcome;
  Arena fixes speed in the edit, never cuts windows that hide part of
  the code, and never demands a re-record for speed/duration/name.
  While waiting for the takes, Arena keeps going on script/voice/
  thumbnail/pack prep — the takes are the only input it must wait for.
- Output: agreed topic + format (**long tutorial + clean Short(s)**, pair-day).

### Step 1 — Brief, hooks, script (Arena decides — no stop)

- Arena writes brief + hook options + full script + shot list using
  [`04-templates.md`](docs/youtube-workflow/04-templates.md); specs basis: [`03-step-by-step.md`](docs/youtube-workflow/03-step-by-step.md), [`skill.md`](skill.md).
- Arena picks the title + hook itself and **keeps going** — mention the
  chosen title in one line. The creator may correct anytime; never wait
  for approval (the only stop is Step 6).

### Step 2 — Code (Arena)

- Arena writes the long code and a **clean Short version** (own code only,
  standard maths; no copied watermarks/branding).
- Files land in Drive `01_code/` and (at Phase 7) in repo
  `assets/code/video/video-00X/`. Code links are always website pages
  (`video.html?id=video-00X`), never GitHub blob links.
- Typing tool: CodeType Studio — verified features + channel preset in
  [`02-code-writer-verified.md`](docs/youtube-workflow/02-code-writer-verified.md).

### Step 3 — Voice + thumbnail (Arena picks — no stop)

- Narration: **auto-select the locked channel voice `voice-06`** (male,
  creator-picked 28 Dec 2026) — reuse it in every video, no auditions, no
  approval ask. A second locked alternate voice only if the creator picks one.
- Thumbnails: Arena prepares candidates and **picks the winner itself**.
  No A/B request to the creator.

### Step 4 — Code-writing segment (COMPULSORY — every final)

- **Every final (Long + Short) MUST contain a code-writing/typing segment**
  showing the shipped code being written, followed by the output payoff.
  No output-only finals anymore (creator rule, 28 Dec 2026).
- Source: **creator Job #1 takes** (landscape LONG + portrait SHORT,
  complete code each) — use exactly as-is (any filename/speed/duration),
  fix speed in the edit; Arena-rendered typing frames only as fallback
  if the creator explicitly opts out or a take is truly unusable. Plan
  segments against the narration (typing seconds ≈ spoken seconds per
  section, doc 05 speed formula; speed up/slow down in the edit). Never
  window-cut the take — the whole file passes on screen.
- Exception asks (rare, one short line each): a take is missing/corrupt,
  types the wrong code file, or has the wrong orientation/is incomplete
  — say exactly what is missing. No re-record demands for
  speed/duration/naming, and no other production questions.
- If the creator *offers* a demo clip, suggested settings (sizes, fps):
  [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md) — guidance only.

### Step 5 — Edit + finals (Arena)

- Arena builds the compulsory code-writing segment from the creator's
  2 Job #1 takes (speed fixed in edit; Arena-rendered typing only as
  fallback), then the output/payoff segment (Arena-rendered output
  frames), merges both with the auto-selected
  locked-channel-voice narration,
  adds chapter cards exactly like the newest approved final (see FINAL EDIT PATTERN under Step 6), loudnorms audio,
  and exports specs:
  Long **1920×1080**, Short **1080×1920**, 30 fps, H.264 + **AAC 48 kHz**,
  faststart. (Detail: [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md), [`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md).)
- **Captions:** SRT files are built and uploaded via the pipeline
  (`--upload-captions`) so YouTube CC provides them — **not** burned into
  the picture (burned captions must never cover code).
- Uploads finals to Drive `03_exports/`; Arena QA-checks frames/posters.

#### FINAL EDIT PATTERN — copy the newest approved final exactly (Video-008, codified 28 Dec 2026)

Video-009 v1–v3 failed by inventing overlays and squeezing typing at 2.5×. The approved
pattern (measured from Video-008's final file) is mandatory for every Long:
- **Structure:** ~2.7 s output flash → CUT to typing (the COMPLETE file, semantic
  sections per chapter) → CUT to output payoff during the final chapter's narration.
- **Chapter cards:** hard CUT to a black card during a **1.42 s narration breath**
  (silence) before chapters 2…N−1: pink pill `CHAPTER N`, big white bold title,
  small output-still icon. NO card before the payoff chapter.
- **Persistent pink banner** top-center (`<TITLE> IN PYTHON`) on EVERYTHING —
  typing, cards, flash, payoff. Nothing else is burned in: **no burned subtitles,
  no chapter pills, no info panels, no end cards.** Captions ride in the SRT only.
- **Narration & pacing (do NOT rush Long under 2 min):** keep typing at a
  comfortable, readable speed (**≈1.0×–1.3×** of the creator's take; avoid
  rushing at 1.6×–2.5×). Let the Long video breathe naturally (typically
  **2:00–3:30** depending on code length — do not compress it under 2 minutes).
  Clean the audio like 008: sentence
  joins tightened to 0.12 s, internal pauses >0.28 s cut down, chapters separated
  by exactly the 1.42 s card breath. QC: silence ≥0.35 s may occur ONLY at cards.
- **Audio spec:** mono 48 kHz, loudnorm −14 LUFS (TP −1, two-pass linear), AAC 192k.
  Verify the FINAL file measures ≈−14.5±0.5 LUFS with TP ≈−1.
- **Build:** per-segment renders (typing via `trim` filter — never output-seek,
  never demuxer-copy concat) + filter-concat + looped banner overlay. Verify every
  segment's duration before concat; a 261-byte segment once silently broke v4's build.
- **SHORT pattern (from Video-008S):** ~2 s output flash → COMPLETE portrait typing
  at montage speed (≈4–6×, whole short-code file passes on screen) → output payoff
  ending on the complete flower. Portrait pink banner on everything; narration
  keeps natural sentence pauses (0.4–0.7 s, NOT tightened); same mono −14 LUFS spec.
- **QC before upload:** contact sheet + card/boundary frames viewed, chapter
  timestamps in description = card/speech starts, SRT cues = final audio timings.
- **Sentence-level code sync (HARD RULE — fixes Video-009 drift):** chapter-level
  matching is NOT enough. Before rendering:
  1. Build an explicit **sentence → exact code line-range → recording timestamp** map.
  2. Generate/trim narration **per beat/sentence** (not just one blob per chapter)
     so each sentence's audio duration locks to the exact lines being typed on screen.
  3. Never play intro narration about numbers/formulas over header/import typing —
     always describe what is actually visible on screen at that moment.
  4. Sample the frame at every sentence's start and end to prove the voice follows
     the typed code line-for-line.
  5. Verify **SRT cue chronology** (strictly increasing timestamps, right text on
     each cue — no out-of-order cues like Video-009's cues 42/43).
- **Recommended upgrades (add when building each video):**
  - **Sentence-sync proof strip:** auto-generate one contact sheet PNG showing
    a frame at the start and end of every narration sentence with the sentence
    printed underneath for fast visual QC.
  - **Gentle zoom on the key formula line:** subtle `1.0× → 1.08×` zoom when
    explaining the core math/logic line so mobile viewers can read it cleanly
    (no extra overlays or panels).
  - **Subtle audio bed (optional):** very quiet lo-fi/ambient bed (`−26` to
    `−30 LUFS` under narration) so a 2:00–3:30 Long feels polished without
    competing with the voiceover.
  - **End-screen safe payoff loop:** let the final completed animation loop
    smoothly for the last 3–5 s so YouTube's End Screen sits cleanly over it.
  - **YouTube Test & Compare thumbnails:** keep both thumbnail candidates so
    they can be tested in Studio's built-in A/B thumbnail test.
  - **Pre-upload description & manifest validator:** verify predictable
    `video.html?id=...` URLs in both Long & Short descriptions, chapter
    timestamps match card starts, no `< >` characters, verbatim Short pointer
    present, and `drive-manifest.json` uses separate `long/` + `short/` paths.
  - **Analytics log:** record 48 h and 14-day metrics in
    [`docs/analytics-log.md`](docs/analytics-log.md).
  - **Clean micro-effects (no clutter):**
    - Subtle SFX: soft tick/whoosh on each chapter card cut, light chime/riser
      entering the final payoff.
    - Brief spotlight/dim highlight on a key formula line (2–3 s) instead of
      floating info panels.
    - Slow Ken Burns / micro-zoom (`1.0× → 1.05×`) on the final output payoff.
    - Optional 0.15 s fade-to-black / fade-in on chapter cards (still within
      the exact 1.42 s breath).
    - Optional 2–3 px thin progress bar along the very bottom edge (never
      covers code).

### Step 6 — ⭐ JOB #2 + THE ONLY STOP: you watch finals in Drive + validate/approve

- Finals are in Drive `03_exports/`. Arena stops here (nowhere earlier).
- Watch each final **with sound on your phone** (Drive app). Reply approving
  the exact files, or describe fixes. Arena sets `gate3Approved` **only after this**.

### Step 7 — Arena builds the upload pack (Drive)

Structure (separate `long/` + `short/` folders = per-video result files):

```
CoderAnimeMe - Video-00X - <Topic>/
├── 01_code/                      ← code files
├── 02_recordings-from-you/       ← your phone recordings
├── 03_exports/
│   ├── long/   final-long.mp4 · long-description.txt · thumbnail-long.jpg · publish-config-long.json
│   └── short/  final-short.mp4 · short-description.txt · thumbnail-short.jpg · publish-config-short.json
└── 04_upload-package/            ← manifest + pack doc (titles/tags/pinned comments/settings)
```

- Arena writes both configs (private, `notifySubscribers` per plan,
  `containsSyntheticMedia`, kids=false, category Education, SRT pinned when used),
  builds the **pinned manifest** (Drive IDs + sizes + SHA-256), zero-call
  validates locally, uploads everything, and records every exact value in
  [`08-agent-handoff.md`](docs/youtube-workflow/08-agent-handoff.md) rules.
- The pack folder is made *anyone-with-link (reader, not discoverable)* only
  for Termux fetching, and made private again after your run.
  Rules: [`06-drive-and-git.md`](docs/youtube-workflow/06-drive-and-git.md), [`AGENTS.md`](AGENTS.md).
- Scheduling rule (**pair-day, IST**): Long **5:30 PM** → Short **6:30 PM** same
  day (second Short 7:30 PM). Slots: [`SCHEDULED-UPLOADS-005-007.md`](docs/youtube-workflow/SCHEDULED-UPLOADS-005-007.md).

### Step 8 — ⭐ One Termux command ×2 (plan, then execute)

**Prevention checklist (from the Video-009 upload errors, 28 Dec 2026 — full
playbook in the newest pack's Drive `agent-note.txt`, "TERMUX UPLOAD
PLAYBOOK"; copy it into the next pack's root note):**
1. **Sharing first:** before sending any command, Arena verifies Drive
   permissions on the manifest + `03_exports` include anyone/Reader —
   otherwise the manifest fetch returns a sign-in HTML page
   ("manifest cannot be read as JSON"). Only creator ask: the one Drive
   tap (Anyone with the link → Reader), then Restricted again after.
2. **Config layout:** configs must sit in separate `long/` / `short/`
   folders or their `publish-result.json` files collide. Future packs:
   manifest paths already separate. Flat packs: Arena includes the
   `mkdir` + `cp` preamble in the creator's copy-paste block and points
   `--config` at the subfolder copies (`--base-dir` stays package root).
3. **`publishAt=None` after successful upload/thumb/captions** = read-back
   lag (schedule usually already set). Creator checks Studio once, then
   re-runs the *same* execute command **once** (resume-safe, completed
   stages skipped). Identical error again → stop, screenshot Studio;
   never loop retries or delete result files/locks.
4. One combined execute = both videos share the same `--publish-at`
   slot; differing Long/Short slots need per-config executes.

On your phone in Termux (repo pulled to the current branch):

**a) PLAN — zero API calls, downloads + validates everything:**
```bash
python3 -m tools.youtube.pipeline \
  --config ~/coderanimeme-<pack>/long/publish-config-long.json \
           ~/coderanimeme-<pack>/short/publish-config-short.json \
  --package-dir ~/coderanimeme-<pack> \
  --drive-manifest-id <MANIFEST_FILE_ID> \
  --base-dir ~/coderanimeme-<pack> --gate3-approved \
  --upload-captions --publish-at <RFC3339_IST_TIME>
```
You'll see the manifest fetch itself, download bars (verified), then JSON with
`apiCallsMade: 0`. ⭐ **Paste the plan output to Arena** — Arena verifies video
IDs/count, scope set, publish mode, quota estimate. *(Drop
`--package-dir/--drive-manifest-id` if files are already local.)*

**b) EXECUTE — only after Arena verifies the plan:**
```bash
python3 -m tools.youtube.pipeline \
  --config ~/coderanimeme-<pack>/long/publish-config-long.json \
           ~/coderanimeme-<pack>/short/publish-config-short.json \
  --package-dir ~/coderanimeme-<pack> \
  --drive-manifest-id <MANIFEST_FILE_ID> \
  --base-dir ~/coderanimeme-<pack> --gate3-approved \
  --execute --allow-live-pipeline \
  --upload-captions --publish-at <RFC3339_IST_TIME> --allow-live-publish \
  --secrets-dir ~/.coderanimeme-youtube-channel-stage2
```
One command runs the pair: private upload → processing → thumbnail →
captions → schedule/publish → playlist (if configured) → website handoff
files. Live bars show speed/ETA; processing waits show a spinner countdown.
**One-time login only:** the Stage-2 consent below covers every run
(upload-only too) — re-login only if Google expires the token:
```bash
python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube-channel-stage2 --stage2 --phone --consent-only
```
Private-only variant: same execute **without** captions/publish flags
(stays private forever until you act in Studio). Safety: token must cover
required scopes (checked before quota) · uploads start private · thumbnail
only after processing succeeds · resume-safe (re-run skips finished stages) ·
pending marker/lock = **check Studio first**, never blind-retry.
How it works inside: [`../../tools/youtube/README.md`](tools/youtube/README.md),
[`../youtube-upload-automation/03-upload-flow-resumable.md`](docs/youtube-upload-automation/03-upload-flow-resumable.md),
[`../youtube-upload-automation/04-processing-thumbnail-captions-playlist-publish.md`](docs/youtube-upload-automation/04-processing-thumbnail-captions-playlist-publish.md),
[`../youtube-upload-automation/06-quota-costs-and-error-handling.md`](docs/youtube-upload-automation/06-quota-costs-and-error-handling.md).

**c) CLEANUP — frees phone storage (~65 MB/pair):**
```bash
bash tools/youtube/cleanup_termux.sh
```
Deletes only packs whose result says completed (asks first; Drive originals stay).

### Step 9 — ⭐ Publish day (2 minutes, after the slots publish)

No API exists for these — pack doc `04_upload-package/` has exact texts:

0. **Long description code link (pre-filled before upload):** the website
   URL (`https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00X`)
   is predictable because the `video-00X` ID is already known before upload.
   Arena includes it directly under the `FULL CODE` heading in the Long
   description **before** uploading — no manual Studio description edit needed
   on publish day. When Termux finishes uploading, it outputs the YouTube
   link directly, which updates the site JSON (`youtubeUrl`/`youtubeId`) and
   `assets/data/index.json` before the merge. (Only verify that the live
   `video.html?id=video-00X` page renders after merge. The Short description
   keeps its verbatim pointer to the attached Long **and** also includes its
   own predictable code link separately
   (`https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00Xs`)
   since the Short's code is on the website too.)
1. ⭐ Set each Short's **Related video** = its Long (descriptions already say
   *"see the relevant video attached to this Short 👆"* — never paste links).
2. ⭐ Post + **pin** both comments (texts in the pack doc).
3. ⭐ Phone-check: CC playback (captions on) + AI-disclosure tick in Studio.

Basis: [`../youtube-upload-automation/05-shorts-specifics-and-manual-steps.md`](docs/youtube-upload-automation/05-shorts-specifics-and-manual-steps.md),
[`SCHEDULED-UPLOADS-005-007.md`](docs/youtube-workflow/SCHEDULED-UPLOADS-005-007.md).

### Step 10 — Website Phase 7 (Arena → ⭐ you merge)

- Pipeline writes `site/<video-id>.json` handoffs in Termux; Arena copies only
  JSON-referenced code + final thumbnail into the repo, fills
  `youtubeUrl`/`youtubeId`, **and registers both ids in
  `assets/data/index.json` (newest first: Long featured)** — the per-video
  JSON alone is NOT enough: `video.html?id=…` looks the id up in
  `index.json`, so a missing entry renders "Video not found" (the
  Video-009 bug, 28 Dec 2026 — registration + live verify are now
  checklist items). Runs boundary check + offline tests (incl. a local
  lookup simulation: id in index → data file loads → `files[].path`
  exists), commits/pushes the current branch. ⭐ You **merge** when
  ready → website rebuilds → **Arena verifies the live
  `video.html?id=video-00X` pages render** (not "not found") → then the
  Step 9 code-link paste into the Long description is safe.
- Boundary rules: [`06-drive-and-git.md`](docs/youtube-workflow/06-drive-and-git.md), [`AGENTS.md`](AGENTS.md).

### Step 11 — 48-hour audit (both)

- ⭐ Send Arena the live URLs (and screenshots if handy). Arena compares
  views/impressions/CTR/swipe-away/retention vs the 003–004 baseline and
  proposes hook/thumbnail/slot fixes for the next video.
  Metrics basis: [`01-research-2026.md`](docs/youtube-workflow/01-research-2026.md).

### Step 12 — Retention (only when Drive fills)

- Drive is exchange-only (15 GB, newest 20 packs). Before any deletion:
  creator confirms the list → Arena writes `docs/project-log/<slug>.md`,
  commits+pushes → **only then** delete. Never delete an unlogged pack.
  Rules: [`../project-log/README.md`](docs/project-log/README.md), [`06-drive-and-git.md`](docs/youtube-workflow/06-drive-and-git.md).

---

## APPENDIX A — Command card (copy, replace `<…>` with Arena's exact values)

```bash
# 0. Update repo (once per session, on the current branch)
cd ~/coderanimeme && git pull

# 1. PLAN (zero API calls)
python3 -m tools.youtube.pipeline \
  --config ~/coderanimeme-<pack>/long/publish-config-long.json \
           ~/coderanimeme-<pack>/short/publish-config-short.json \
  --package-dir ~/coderanimeme-<pack> --drive-manifest-id <MANIFEST_FILE_ID> \
  --base-dir ~/coderanimeme-<pack> --gate3-approved \
  --upload-captions --publish-at <RFC3339_IST_TIME>

# 2. EXECUTE (after Arena verifies the plan)
python3 -m tools.youtube.pipeline \
  --config ~/coderanimeme-<pack>/long/publish-config-long.json \
           ~/coderanimeme-<pack>/short/publish-config-short.json \
  --package-dir ~/coderanimeme-<pack> --drive-manifest-id <MANIFEST_FILE_ID> \
  --base-dir ~/coderanimeme-<pack> --gate3-approved \
  --execute --allow-live-pipeline \
  --upload-captions --publish-at <RFC3339_IST_TIME> --allow-live-publish \
  --secrets-dir ~/.coderanimeme-youtube-channel-stage2

# 3. CLEANUP phone storage
bash tools/youtube/cleanup_termux.sh

# One-time login (only if the pipeline says re-login is required)
python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube-channel-stage2 --stage2 --phone --consent-only
```

Private-only variant: execute **without** `--upload-captions`/`--publish-at`/
`--allow-live-publish`. Manual-Studio route also exists per video — choose
pipeline **or** Studio, never both for the same videos.

## APPENDIX B — Safety rules in one screen

- Secrets (`token.json`, `client_secrets.json`) never enter Git, Drive, chat, or docs. Consent redirect URLs are pasted **only into Termux**.
- Uploads always start **private**; publish/schedule/captions/playlist each need their own explicit flag + approval.
- Duplicate guards: pending marker + run lock + result hashes. A leftover marker/lock = check Studio first. Never delete them blindly.
- Deleted a video in Studio? Its local Termux records point to a dead ID — retry in a **fresh** package folder.
- Drive sharing: minimum scope, reader + link-only, exact folder named by creator approval; back to private after Termux fetching.
- Git boundary: website files only (JSON-referenced code/thumbnails/data). Media, audio, SRTs, working notes stay in Drive. Never `git add -f` around `.gitignore`; verify with `python3 tools/check_boundary.py`.

## APPENDIX C — Specs quick card

| Item | Value |
|---|---|
| Long | 1920×1080, 30 fps, H.264, AAC 48 kHz, loudnorm −14 LUFS (TP ≤ −1), faststart |
| Short | 1080×1920, 30 fps, same audio spec |
| Captions | `.srt` uploaded via pipeline → YouTube CC (not burned in) |
| Category / audience | Education · Not made for kids · English · Standard licence |
| AI disclosure | Yes — `containsSyntheticMedia: true` in config (spot-check in Studio on publish day) |
| Slots (IST) | Pair-day: Long 5:30 PM → Short 6:30 PM (2nd Short 7:30 PM) |
| Code links | `https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00X` (after Phase 7 + merge) |
| Short description pointer | *"Full tutorial + code: see the relevant video attached to this Short 👆"* (verbatim) |

Full detail: [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md) ·
[`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md)

---

*Creator minimum per video: ⭐ JOB #1 type/record the 2 takes Arena prepares →
⭐ JOB #2 watch finals in Drive + validate/approve (the only stop) → then
Arena's ready-made Termux commands + publish-day taps (mechanical, no
decisions). Everything else is Arena's job — never ask the creator for
anything else.*
*CoderAnimeMe — Code. Create. Grow. 🚀*
