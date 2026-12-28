# 🎬 CoderAnimeMe — THE FULL WORKFLOW (first to last, one file)

> **One file for the whole journey**: idea → script → code → recordings →
> edit → Gate 3 → Drive pack → one Termux command → publish day → website →
> 48-hour audit. Every supporting document is referenced at the exact step
> where it is needed — you never have to hunt for which file to open.
>
> **Creator minimum job** (everything else is Arena's): ⭐ pick/drop a
> reference → ⭐ record demo + typing on your phone → ⭐ watch finals
> (Gate 3) → ⭐ run 2 Termux commands → ⭐ publish-day taps (Related Video,
> pin comments) → ⭐ merge the branch when ready.
>
> Status snapshot: **28 Dec 2026** · branch `arena/9f8b52c0-coderanimeme`
> (creator merges later; YouTube scheduling works regardless).

---

## ▶️ HOW TO START A NEW VIDEO — paste this prompt in a new chat

Copy the block below, fill the two blanks, and send it. The agent then reads
this file itself and starts at Step 0 — your job after that is only the
⭐ items in Part 1.

```text
Read steps.md (repo root) fully first, then AGENTS.md and
docs/youtube-workflow/08-agent-handoff.md. Before any video work, run
python3 tools/check_boundary.py and do the AGENTS preflight (incl. Drive
pack count <= 20). GitHub holds website files only — audio, notes, video
and captions stay in Drive.
My referring video is: <abc.mp4 — already uploaded in the new pack's Drive
01_code folder>   (or write: "no reference file, topic is ___")
Start a new video by following steps.md. Do Step 0-1 now (topic fit, hook
options, script) and STOP at Gate 1 for my approval. Never assume Drive
IDs, approvals or upload authorization — ask me. Give me every Termux
command exactly; never an execute command until I confirm the plan output.
```

Short version (if you prefer one line):
`Read steps.md and start a new video. Referring video: abc.mp4 (in Drive 01_code). Follow steps.md exactly, stop at Gate 1.`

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
| 3 | **This file** | Step order + gates |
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
| [`../project-log/README.md`](docs/project-log/README.md) | **Deleted Drive packs only** — history that must survive retention deletions |
| [`../../skill.md`](skill.md) | The original 9-phase workflow + 3 gates (background) |
| [`WORKLOG-2026-12-26.md`](docs/youtube-workflow/WORKLOG-2026-12-26.md) · [`WORKLOG-2026-12-28.md`](docs/youtube-workflow/WORKLOG-2026-12-28.md) | Dated records of what Arena did, in order |

---

## PART 1 — WHO DOES WHAT (your minimum job is marked ⭐)

| Stage | ⭐ Creator (you) | Arena |
|---|---|---|
| Idea | ⭐ Drop a reference video in Drive `01_code/` **or** just name a topic | Research, hook options, script |
| Script | ⭐ Approve/change the script (Gate 1) | Writes script + shot list |
| Code | — (read only if curious) | Writes long + Short code files |
| Voice/thumbnail direction | ⭐ Pick a voice sample + thumbnail direction (Gate 2) — or say "your choice" | Generates voice, thumbnail candidates |
| Recordings | ⭐ Record the running demo on your phone | Gives exact recording settings |
| Typing clips | ⭐ Record CodeType typing (long + clean Short code) | Gives preset + clean Short code |
| Edit | — | Merges, chapters, zoom punches, loudnorm, SRT captions, finals |
| Finals check | ⭐ Watch both finals with sound, approve exact files (Gate 3) | Sets `gate3Approved` only after your approval |
| Upload pack | — | Builds Drive pack: configs, pinned manifest, share link |
| Upload | ⭐ Run plan command, paste output · ⭐ run execute command | Verifies plan, stays on standby |
| Publish day | ⭐ Related Video attach + pin comments + phone check | Provides comment texts in the pack |
| Website | ⭐ Merge the branch when ready | Commits site files, fills URLs after you send them |
| Audit | ⭐ Send live URLs / screenshots at 48 h | Analyses vs baseline, proposes fixes |

---

## PART 2 — THE 3 GATES (never skipped, never inferred)

1. **Gate 1 — Script approval.** No voiceover/render before you approve the script.
2. **Gate 2 — Visual approval.** You pick the voice + thumbnail direction (or delegate: *"your choice"*).
3. **Gate 3 — Final approval.** You watch every final MP4 **with sound** and approve the exact files. Only then does any upload command exist. The pipeline double-locks this: `--gate3-approved` flag **and** `gate3Approved: true` in each config.

---

## PART 3 — THE WORKFLOW, STEP BY STEP

### Step 0 — Idea (⭐ you: drop a reference or name a topic)

- Drop the reference MP4 into the new Drive pack `01_code/`, **or** just tell
  Arena the topic ("make a video about X").
- Arena checks channel fit + hook potential. Basis: [`01-research-2026.md`](docs/youtube-workflow/01-research-2026.md),
  [`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md).
- Output: agreed topic + format (**long tutorial + clean Short(s)**, pair-day).

### Step 1 — Brief, hooks, script (Arena → ⭐ Gate 1 approval)

- Arena writes brief + 3–5 hook variants + full script + shot list using
  [`04-templates.md`](docs/youtube-workflow/04-templates.md); specs basis: [`03-step-by-step.md`](docs/youtube-workflow/03-step-by-step.md), [`skill.md`](skill.md).
- ⭐ You approve or correct the script. **Nothing is voiced or rendered before this.**

### Step 2 — Code (Arena)

- Arena writes the long code and a **clean Short version** (own code only,
  standard maths; no copied watermarks/branding).
- Files land in Drive `01_code/` and (at Phase 7) in repo
  `assets/code/video/video-00X/`. Code links are always website pages
  (`video.html?id=video-00X`), never GitHub blob links.
- Typing tool: CodeType Studio — verified features + channel preset in
  [`02-code-writer-verified.md`](docs/youtube-workflow/02-code-writer-verified.md).

### Step 3 — Voice + thumbnail direction (Arena → ⭐ Gate 2 pick)

- Arena generates short voice samples; ⭐ you pick one (reply with the number).
- Arena prepares thumbnail candidates; ⭐ you pick one — or write
  *"thumbnail your choice"* and Arena selects.

### Step 4 — Your recordings (⭐ you, on your phone — the only "filming" you do)

Upload both into Drive `02_recordings-from-you/`:

1. **Demo recording:** run the code and screen-record the output moving
   (the hook must already move/sway — no still-poster holds).
2. **Typing recordings:** record yourself typing in CodeType Studio —
   the long code, and separately the clean Short code.
- Exact settings (sizes, fps, fonts, speed): [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md).
- Tell Arena *"recordings done"* — Arena verifies duration/completeness in Drive.

### Step 5 — Edit + finals (Arena)

- Arena merges recordings + voice, adds chapter cards + zoom punches
  (visible edit effort), loudnorms audio, and exports specs:
  Long **1920×1080**, Short **1080×1920**, 30 fps, H.264 + **AAC 48 kHz**,
  faststart. (Detail: [`05-presets-and-specs.md`](docs/youtube-workflow/05-presets-and-specs.md), [`07-future-video-pack-playbook.md`](docs/youtube-workflow/07-future-video-pack-playbook.md).)
- **Captions:** SRT files are built and uploaded via the pipeline
  (`--upload-captions`) so YouTube CC provides them — **not** burned into
  the picture (burned captions must never cover code).
- Uploads finals to Drive `03_exports/`; Arena QA-checks frames/posters.

### Step 6 — ⭐ Gate 3: you watch + approve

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

1. ⭐ Set each Short's **Related video** = its Long (descriptions already say
   *"see the relevant video attached to this Short 👆"* — never paste links).
2. ⭐ Post + **pin** both comments (texts in the pack doc).
3. ⭐ Phone-check: CC playback (captions on) + AI-disclosure tick in Studio.

Basis: [`../youtube-upload-automation/05-shorts-specifics-and-manual-steps.md`](docs/youtube-upload-automation/05-shorts-specifics-and-manual-steps.md),
[`SCHEDULED-UPLOADS-005-007.md`](docs/youtube-workflow/SCHEDULED-UPLOADS-005-007.md).

### Step 10 — Website Phase 7 (Arena → ⭐ you merge)

- Pipeline writes `site/<video-id>.json` handoffs in Termux; Arena copies only
  JSON-referenced code + final thumbnail into the repo, fills
  `youtubeUrl`/`youtubeId`, runs boundary check + offline tests, commits/pushes
  the current branch. ⭐ You **merge** when ready → website rebuilds → the
  `video.html?id=video-00X` code links in descriptions go live.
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

*Creator minimum per video: ⭐ drop reference → ⭐ record demo+typing →
⭐ Gate 1/2 picks → ⭐ watch finals (Gate 3) → ⭐ 2 Termux commands →
⭐ publish-day taps → ⭐ merge. Everything else is Arena's job.*
*CoderAnimeMe — Code. Create. Grow. 🚀*
