# 09 — Easy Future Video Workflow (type → Arena builds → 1 Termux command)

> Full first-to-last master file (all steps + every reference): [`steps.md`](../../steps.md) (repo root). Its one-stop rule (only stop = finals in Drive) overrides the early approval stops below.

> **The simple path for every future video (Video-008 onwards).**
> **Your job is only 2 things:** ① **type/record the 2 takes Arena prepares**
> (landscape complete LONG code + portrait complete SHORT code; upload both,
> reply "uploaded") · ② **after the edit, watch the finals and validate**
> (Gate 3, the only approval stop).
> **Arena does everything else — and asks for nothing else:** picks the concept itself
> if you gave no reference/topic (optional one-liner at the start), writes code,
> prepares exact recording instructions, renders the output, records the locked
> voice, captions, edit, thumbnails, upload pack, site entry — and finishes by
> handing you ready-made copy-paste **Termux commands** (plan → execute) that
> upload, thumbnail, caption and schedule the video. No concept/script/title/
> voice/thumbnail approvals, no Drive-ID hunting, no re-record demands.
>
> Detail lives in: [03-step-by-step.md](03-step-by-step.md) (9 phases) ·
> [05-presets-and-specs.md](05-presets-and-specs.md) (specs) ·
> [06-drive-and-git.md](06-drive-and-git.md) (Git↔Drive boundary) ·
> [07-future-video-pack-playbook.md](07-future-video-pack-playbook.md) (pack templates) ·
> [08-agent-handoff.md](08-agent-handoff.md) (pipeline handoff values) ·
> [`tools/youtube/README.md`](../../tools/youtube/README.md) §Strict full pipeline.
> Hard rules: [`AGENTS.md`](../../AGENTS.md) preflight. This doc never overrides them.

---

## 🚀 Start messages (copy-paste into Arena chat)

**A — No reference (blank is fine — Arena picks):**
```text
New video. No reference/topic — you pick the strongest concept yourself.
I will only type the 2 takes you prepare and validate the finals after
the edit. Ask me for nothing else.
```

**B — With reference, copy it frame by frame:**
```text
New video. Reference clip is in Drive pack <PASTE DRIVE LINK/NAME>.
Copy it frame by frame with your own code. I will type the 2 takes
(landscape LONG code + portrait SHORT code) once you send the recording
request, and validate the finals after the edit. Ask me for nothing else.
```

**After typing (your whole reply):**
```text
Uploaded — both takes are in 02_recordings-from-you/.
```

**At the end (Arena gives you the command; you run it in Termux):**
```text
<your run output pasted here — Arena verifies before you execute>
```

---

## The 10 steps (who does what)

| # | Step | Who | Gate |
|---|---|---|---|
| 0 | Preflight: boundary check, Drive pack, pack count ≤ 20 | Arena | — |
| 1 | Concept: **suggest** (no reference) **or frame-by-frame copy** (reference) → poster proof | Arena (decides, proceeds) | — |
| 2 | Code: long teaching file + clean Short file, mock-verified | Arena | |
| 3 | Typing recordings: Arena sends ONE short request + instructions in `01_code/` → you type 2 complete-code takes (landscape LONG + portrait SHORT), upload, reply "uploaded" — **Job #1, the only mid-production ask** | **You type** | Collecting takes |
| 4 | Render output + voice + captions + edit finals (AAC ✓, loudnorm −14) | Arena | |
| 5 | Thumbnails from a real frame | Arena (picks winner itself) | — |
| 6 | Upload pack: titles/descriptions/tags/pinned/SRT/schedule (one file) | Arena | |
| 7 | Watch finals in Drive (sound on) → validate exact files (**Job #2**) | **You** | 🚦 **Gate 3 — the only stop** |
| 8 | **One Termux command**: plan (zero-call) → verify → execute (private → thumbnail → captions → schedule) | **You run**, Arena prepares + verifies | |
| 9 | Site entry from pipeline handoff, boundary + tests, commit → you merge | Arena → **You merge** | |
| 10 | Audit at 48 h + 14 days (views/impressions/CTR/swipe/retention) → lessons into next concept | Both | |

### Step 0 — Preflight (Arena, ~2 min)
`python3 tools/check_boundary.py` passes · current branch confirmed ·
Drive pack `CoderAnimeMe - Video-XXX - <slug>` created with
`01_code/ 02_recordings-from-you/ 03_exports/ 04_upload-package/`
(long/short configs in separate subfolders) · pack count ≤ 20 ·
scaffold: `python3 tools/video/new-video.py <number> "<slug>" --format long`
(working folder only, never overwrites).

### Step 1 — Concept (Arena decides, no stop)
- **Path A (no reference):** Arena works out concepts internally (frame‑1
  finished result, the one coding trick, working title ≤100 chars, thumbnail
  text ≤5 words), picks the strongest itself — **no pick needed from you** — and proceeds (one-line mention only).
- **Path B (reference):** you drop the reference clip into the Drive pack.
  Arena extracts frames + timings, notes shapes/colours/text/camera moves,
  then **writes its own code that reproduces the same result** (the reference
  media itself is never published). Arena renders a **poster proof** — the
  finished frame — shown in passing (one line); Arena proceeds without waiting.
- No stop here: Arena locks concept + poster proof + title itself and proceeds straight to code. The only approval stop in the whole workflow is watching the finals in Drive (Step 7).

### Step 2 — Code (Arena)
Long file = commented teaching code in narration/typing order.
Short file = same drawing/numbers, comments stripped.
Arena mock-verifies bounds/closure first — shipped code must provably draw
the shipped output. Numbers (speeds, radii, counts) listed in the brief.

### Step 3 — Typing recordings (⭐ your Job #1 — the only mid-production ask)
Arena puts both code files + `recording-instructions.md` in `01_code/` and
sends ONE short message with the exact filenames please use (copy the newest
pack's instruction wording): landscape 16:9 typing the complete LONG code,
portrait 9:16 typing the complete SHORT code — whole files top→bottom, one
take each, sound off, readable editor (doc 05 presets). Type both takes,
upload them to `02_recordings-from-you/`, reply "uploaded". Arena then
downloads/probes the takes itself — no IDs or file-hunting asked of you.
Speed/duration/filenames don't matter: Arena accepts the takes exactly
as-is and fixes speed in the edit (never window-cuts; the whole file passes
on screen), and never asks for a re-record. The only exception is a take
with the wrong code file or wrong orientation/incomplete code (one short
line saying exactly what is missing). Arena-rendered typing is only a
fallback if you explicitly say you can't record.

### Step 4 — Arena edits & builds finals
Arena uses any existing Drive recordings if present, otherwise renders
the output animation + posters from the code, writes the voice script,
records the locked channel voice (`voice-06`, male — same voice every
video), makes
`captions.srt`, and assembles:
- **Long structure (newest approved pack pattern — `steps.md` Step 5):** output flash → complete typing by semantic chapters with black chapter cards in 1.42 s breaths → output payoff; pink banner on everything; no burned subtitles, pills, panels or end cards
- **Short structure (anti‑swipe):** finished poster **frame 1 for 1–2 s** →
  typing → payoff, seamless loop (last frame = first frame)
- Specs: Long 1920×1080 / Short 1080×1920 · 30 fps · H.264 ·
  **AAC audio 48 kHz** (stream-probed — PCM-in-MP4 is silent on phones) ·
  loudnorm **−14 LUFS**, true-peak ≤ −1 dB · external SRT captions only (never burned in) · chapter cards per newest pack

### Step 5 — Thumbnails (Arena picks, no stop)
Two candidates from a **real output frame**, big ≤5-word text, phone-readable,
shown as a contact sheet. Arena picks the winner itself (no A/B stop for the creator). Winner becomes
`thumbnail-final.jpg`; the loser stays in the repo/Drive only.

### Step 6 — Upload pack (Arena, one file in Drive `03_exports/`)
`scheduled-upload-pack.md` = everything, copy-paste ready:
- Titles (≤100 chars, no `< >`) · descriptions (~1,500 chars, **no code dump**) ·
  tags · pinned comment · SRT appendix · settings checklist
  (Education · Not made for kids · English · Standard licence · **AI disclosure Yes**)
- **Schedule — pair-day, India time (IST):** Long **5:30 PM** → Short **6:30 PM**
  (second Short 7:30 PM), same day; prefer Friday when free
- Short descriptions keep verbatim: *“Full tutorial + code: see the relevant
  video attached to this Short 👆”* (never a paste-link placeholder) **and**
  also include the Short's own predictable website code link separately
  (`https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00Xs`)
  since it is present on the website.
- Code-link line in the Long description is **pre-filled before upload**
  with the predictable URL `https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00X`
  (the `video-00X` ID is already known; no manual Studio paste needed on
  publish day). Never use a GitHub `blob` link.

### Step 7 — Gate 3 / ⭐ Job #2 (you watch + validate, never skippable) 🚦
Watch each final MP4 in Drive **with sound on your phone**. Reply approving
the exact files (or what to fix). Arena sets `gate3Approved` only after this.
No command in Step 8 exists before Gate 3.

### Step 8 — LAST STEP: one Termux command (per video)
Arena prepares everything first: separate publish configs (`long/` + `short/`
in `03_exports/`), pinned Drive manifest (IDs/sizes/SHA‑256), exact values
recorded in the handoff checklist ([08](08-agent-handoff.md)). **Every
`<...>` below is filled from your inspected pack — never reuse an old
package’s paths/IDs.** You run the same single command **twice**: first as a
zero-call plan, then (after Arena verifies the plan output) with `--execute`.
Upload route is chosen once per video: pipeline **or** manual Studio — never both.

`--drive-manifest-id` fetches `drive-manifest.json` itself from Drive, then
downloads the whole pinned package (SHA‑256 verified) — **no manual curl/copy
step**. The `03_exports` folder must be *anyone-with-link (reader)* during
the run; make it private again afterwards. Progress shows on stderr as
stage lines (`▶`/`✓`/`✗`) plus live bars for download, upload, and
processing (bytes bars show live speed + ETA; long waits show a spinner
countdown) (`--no-progress` silences it; stdout stays pure JSON).

**a) PLAN — zero API calls, no credentials loaded (always first):**
```bash
python3 -m tools.youtube.pipeline \
  --config <CONFIG_JSON> \
  --package-dir <DRIVE_PACKAGE_DIR> --drive-manifest-id <MANIFEST_FILE_ID> \
  --base-dir <BASE_DIR> --gate3-approved \
  --upload-captions --publish-at <RFC3339_IST_TIME>
```
Paste the plan output back to Arena. Arena verifies: expected video ID(s)/count,
`apiCallsMade: 0`, required scope set, quota estimate. *(Drop
`--package-dir/--drive-manifest-id` if files are already local; add
`--add-to-playlist` only if the config has a `playlistId`.)*

**b) EXECUTE — private upload → processing → thumbnail → captions → schedule:**
```bash
python3 -m tools.youtube.pipeline \
  --config <CONFIG_JSON> \
  --package-dir <DRIVE_PACKAGE_DIR> --drive-manifest-id <MANIFEST_FILE_ID> \
  --base-dir <BASE_DIR> --gate3-approved \
  --execute --allow-live-pipeline \
  --upload-captions --publish-at <RFC3339_IST_TIME> --allow-live-publish \
  --secrets-dir ~/.coderanimeme-youtube-channel-stage2
```
One-time Stage‑2 consent (do this once — this single token then covers
every run, upload-only included; no separate Stage‑1 login needed):
```bash
python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube-channel-stage2 --stage2 --phone --consent-only
```
Private-only variant (check in Studio first): same execute **without**
`--upload-captions/--publish-at/--allow-live-publish`, any consented secrets dir works — a Stage‑2 token covers upload-only
runs too, so the Stage‑2 dir `~/.coderanimeme-youtube-channel-stage2` is
the one to keep (Stage‑1 dir `~/.coderanimeme-youtube-channel` also works);
no re-login needed between modes. Use `--publish-now` instead of
`--publish-at <…>` only when you want immediate publish at that slot
(the two are mutually exclusive). `publishAt` is RFC‑3339 — Arena converts
your IST slot (e.g. `17:30 IST = 12:00Z`).

Safety behaviour: saved token must cover the required scopes, verified *before* quota is spent · uploads start
private · thumbnail set only after processing succeeds · resume-safe —
re-running the **same** command skips finished stages; a failure records the
stage in `pipeline-result.json` (fix cause → re-run same command) · a leftover
lock/pending marker means **check Studio first**, never blind-retry ·
duplicate/collision = refuse.

**c) CLEANUP after a successful execute (frees phone storage):**
```bash
bash tools/youtube/cleanup_termux.sh
```
Packs download into Termux phone storage (`~/coderanimeme-<pack>/…`, ~65 MB
per long+Short pair) and stay there for resume safety. This script deletes
only packs whose pipeline result says completed (it lists sizes and asks
first); originals stay in Drive. Run it after every finished upload.

**Still manual on release day** (no API for these): set each Short’s
**Related video** = its long (descriptions already point to the attached
video), post + **pin** comments, spot-check the AI-disclosure tick in Studio
(config sets `containsSyntheticMedia`; `videos.list` can’t read it back).

### Step 9 — Website (Arena → you merge)
Pipeline writes `site/<video-id>.json` + `site/index-entry.json` (with the
YouTube link produced directly by Termux) into the package (handoff, not
auto-commit). Arena copies only the JSON-referenced code file + final
thumbnail into the repo, registers **both** entries in
`assets/data/index.json` (newest first — without this the page renders
"Video not found": the Video-009 bug), runs boundary check + offline tests,
commits/pushes the current branch. You merge → Pages rebuilds → Arena
verifies the live `video.html?id=video-00X` pages render (the Long
description already contains this predictable URL from Step 6, so no manual
Studio paste is needed).

### Step 10 — Audit loop (both)
At **48 h**: views, impressions, CTR, Shorts swipe-away %, average view % —
compare with the channel baseline (003/004: swipe 79–82% before poster-first
hooks). At **14 days**: median views vs. the under‑1k “normal” band.
Lessons (hook frame, title searchable?, retention dips) become the first
line of the next video’s brief in Step 1.

---

## File map (boundary in one glance — detail: [06](06-drive-and-git.md))

| Lives in **Drive pack** (exchange, never backup) | Lives in **Git** (website only) |
|---|---|
| `01_code/` code drafts · brief/script/edit notes | Code files **listed** in `assets/data/videos/*.json` `files[]` |
| `02_recordings-from-you/` any existing recordings (+ reference clip) | Thumbnails **referenced** by those JSONs |
| `03_exports/` finals MP4, scheduled pack, configs, pipeline results | `assets/data/**`, site HTML/CSS/JS |
| `04_upload-package/` thumbnail candidates, `captions.srt`, packages | `docs/`, `tools/`, `AGENTS.md`, `skill.md` |

Drive retention: 15 GB, newest **20 packs**; a published + Phase‑7‑archived
pack may be deleted only after its `docs/project-log/` log is committed.
Secrets (`client_secrets.json`, `token.json`, `.env`) never in Git, Drive
public folders, or chat. Run `python3 tools/check_boundary.py` before every commit.

## Quick specs (detail: [05](05-presets-and-specs.md))

| | Long | Short |
|---|---|---|
| Canvas / fps | 1920×1080 · 30 | 1080×1920 · 30 |
| ✅ Required takes (Job #1): one complete-code take each | 16:9 1080p MP4 · 40–60 cps | 9:16 1080p MP4 · 45–80 cps (calc) |
| Audio | AAC 48 kHz · −14 LUFS · TP ≤ −1 dB | same |
| Hook | finished poster first | finished poster frame 1, 1–2 s, seamless loop |

*Worked example to copy: Videos 005–007 — Drive packs + `SCHEDULED-UPLOADS-005-007.md`.*
