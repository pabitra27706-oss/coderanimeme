# CoderAnimeMe agent rules

## Persistent agent handoff

- **New chat? Start at `START-HERE.md`** (repo root) — it holds the creator's
  copy-paste starter prompt and the full reading order for the agent.
- Read `docs/youtube-workflow/08-agent-handoff.md` before starting a new agent
  session. It contains the reusable workflow, completed-package exclusions, and
  approval/safety gates. A private Drive copy is maintained in the folder
  `CoderAnimeMe - Agent Handoff` as `README.md` (the repository file wins if
  they disagree). Before drafting any pipeline command in a new chat, also read
  `tools/youtube/README.md` §"Strict full pipeline" and verify
  `tools/youtube/pipeline.py` exists in the current checkout/branch; build the
  command only from the recorded exact package values (handoff template), give
  the zero-call plan command first, and never reuse example paths or a previous
  package's command.
- A handoff document is not upload authorization. Always verify the exact new
  package and obtain the creator's separate approval before any upload.

## Repository <-> Drive boundary (hard rule, set before any video work)

- **GitHub holds ONLY what the published website needs**: website code/data,
  per-video code files listed in `assets/data/videos/*.json` `files[]`,
  thumbnails referenced by that JSON, and governance/tooling docs
  (`AGENTS.md`, `skill.md`, `README.md`, `docs/`, `tools/`). If a per-video
  file is not referenced by the video JSON, it never enters Git.
- **Everything else about a video lives in Google Drive** (pack subfolders
  `01_code/`, `02_recordings-from-you/`, `03_exports/`,
  `04_upload-package/`): ALL audio (voiceover/voice lines/music/stems), ALL
  video (recordings/renders/previews), ALL working notes (briefs, scripts,
  edit notes, recording instructions, upload packages, description/caption
  drafts), captions `.srt`, contact sheets/posters/previews, thumbnail
  candidates, and duplicate code versions. There is no "small file"
  exception — a 200 KB mp3 is still Drive-only.
- `.gitignore` hard-blocks these patterns. Never use `git add -f` to bypass
  it. Before **every** commit run `python3 tools/check_boundary.py`; if it
  refuses, move the files to Drive. CI runs the same check.
- Detail: `docs/youtube-workflow/06-drive-and-git.md`.

## Preflight — before creating/working on any new video

Set everything before anything; do not start Phase 0 until all are true:

1. Drive pack folder `CoderAnimeMe - Video-XXX - <slug>` exists (or is being
   created this session) with `01_code/`, `02_recordings-from-you/`,
   `03_exports/`, `04_upload-package/`; folder renamed once Arena finalizes the title (no approval stop — steps.md).
2. Current branch confirmed; if the automation route may be used,
   `tools/youtube/pipeline.py` exists in this checkout (else staged commands).
3. `python3 tools/check_boundary.py` passes on the current tree.
4. Handoff values recorded (doc 08 checklist): exact config paths, expected
   video IDs/count, Gate-3 status = not approved, upload authorization = none,
   secrets-dir **name** only — never contents.
5. **Minimum-creator rule (28 Dec 2026): the creator does ONLY 2 things
   per video — (1) type/record the 2 takes Arena prepares (landscape
   complete LONG code + portrait complete SHORT code; upload to
   `02_recordings-from-you/`, reply "uploaded"), (2) after the edit,
   watch the finals in Drive and validate/approve.** Ask for nothing
   else during production: no concept/script/title/voice/thumbnail
   approvals, no auditions or A/B picks, no Drive-ID/file hunting
   (locate packs and files in Drive yourself), no metadata questions.
   The recording request is the ONE mid-production ask — send it once,
   short, with a `recording-instructions.md` in `01_code/` (exact
   filenames + settings). If no reference/topic was given, Arena picks
   the concept itself. Voiceover AUTO-SELECTS the locked channel voice
   (`voice-06`, steps.md — no audition/approval). A code-writing/typing
   segment is COMPULSORY in every final (Long + Short), then the output
   payoff; finals land in Drive (never committable media/notes). Source:
   the creator's 2 takes, used as-is with speed fixed in the edit (never
   demand a re-record; never window-cut); Arena-rendered typing only as
   a fallback if the creator explicitly opts out or a take is truly
   unusable. The creator's only approval stop (Job #2) is watching +
   validating the exact finals.
6. Previous-pack check done (steps.md Step 0): the 3 newest completed Drive
   packs inspected; newest pack copied as template (structure + filenames).
   Code-writing recordings: separate landscape (Long) + portrait (Short)
   takes, **complete code** each — never one clip stretched/cropped to fake
   both, never window-cut typing that hides part of the file.

## Drive and folder layout

- Keep one Drive pack root per video using the existing structure:
  `01_code/`, `02_recordings-from-you/`, `03_exports/`, and
  `04_upload-package/`.
- For a long + Short pair, use separate config directories (for example
  `03_exports/long/` and `03_exports/short/`) so each video has its own
  `publish-result.json` and earlier results cannot be overwritten.
- Raw MP4s and other large recordings stay in Drive, never in Git.

## Drive retention (creator rule — 15 GB plan, exchange only, no backups)

- Drive is an **exchange tool** between creator and agent, **not a backup**.
  The creator keeps no backup copies of video packs; when a pack is deleted
  under this rule it is gone (the published video lives on YouTube + the
  website files in Git). Never create duplicate/"backup" pack copies.
- Account limit is **15 GB**. Keep at most the **newest 20 video packs**
  (`CoderAnimeMe - Video-*`, incl. Short/test pack folders). When creating
  a new pack would exceed 20, **delete the oldest 10 packs** (lowest video
  numbers first), bringing the count back to 11.
- Eligibility: only packs whose videos are **published and Phase-7 archived**
  (site JSON has `youtubeUrl`) may be deleted. Never delete in-flight,
  Gate-pending, recorded-but-unpublished, or scheduled packs.
- Exempt forever: `CoderAnimeMe - Agent Handoff`. `CoderAnimeMe - API TEST`
  doesn't count toward the 20 and may be deleted at any time.
- Process (no silent deletions): agent lists the exact oldest-10 candidate
  packs in chat → creator confirms → **log first**: create one
  `docs/project-log/<pack-slug>.md` per pack (published IDs/URLs, site files
  kept in Git, pack contents/size, deletion reason/date — format in that
  folder's README) and **commit + push it** → only then trash **and
  permanently delete** (trashed files still consume quota) → verify the pack
  count. Record the count + oldest pack in the doc-08 handoff values at each
  preflight. The log folder is history that carries on after the pack is
  gone; a pack without a log file must never be deleted.

## Public Drive sharing

- Public sharing requires explicit creator approval naming the exact folder or
  files. Never make the whole Drive public by implication.
- Use read-only, link-only access by default; do not grant public writer access.
- Before sharing, inspect the contents. Never put `client_secrets.json`,
  `token.json`, `.env`, credentials, or other secrets in a public folder.
- Share only the whitelisted non-secret files needed by the workflow. Keep the
  existing private test folder and unrelated Drive files unchanged.

## Drive-to-Termux validation

- The AI chat must provide every command the creator runs in Termux. Do not
  claim to execute commands on the creator's phone.
- A Drive downloader must use explicit file IDs, safe relative paths, expected
  sizes, and SHA-256 hashes. It must refuse mismatches and must not overwrite an
  existing different file.
- Google Drive can return an HTML virus-scan warning instead of `.py` or `.sh`
  bytes. Store helper copies with a `.txt` suffix and save them locally under
  safe names; verify the public URL returns the pinned content, not a warning page.
- Retry only transient Drive connection/selected HTTP failures, with at most
  three total attempts and a fresh temporary file each time. Refuse hash
  mismatches without retrying or installing partial content.
- Validation must be zero-call and complete: either
  `tools.youtube.pipeline` without `--execute` (the plan validates and reports
  `apiCallsMade: 0` with counts/IDs) or `tools.youtube.publish_video` with
  `--dry-run`. Verify the expected config and video counts and every expected
  video ID. Never trust exit status alone: an incomplete one-video result is a
  refusal. Run configs separately when needed for older repository checkouts.
  A validation-only tool must not accept live-upload flags or read OAuth
  credentials.
- If the video already exists in YouTube Studio, use download + validation only.
  Do not upload it again or provide a live-upload command for that package.
- The manifest itself may be fetched by Drive file ID (`--drive-manifest-id`):
  the same pinning/validation rules apply before anything is installed, and
  no manual curl/copy step is needed. Progress bars/stage lines print to
  stderr only (stdout stays JSON).
- After a run completes successfully, `tools/youtube/cleanup_termux.sh` may
  delete the Termux pack folders (completed packs only; Drive originals
  remain). If previously uploaded videos were deleted in YouTube Studio, the
  local result records point to dead video IDs — use a fresh Termux package
  folder for any retry; never resurrect old records.

## YouTube safety

- The only approval stop: the creator watches the final MP4s in Drive and explicitly approves them ("Gate 3") before any upload authorization.
- Uploads start private. Public visibility, scheduling, publishing, captions,
  thumbnails, Related video, and website updates are separate stages requiring
  their own explicit authorization.
- Preserve earlier results, refuse duplicate/collision cases, and never
  automatically repeat a successful upload after a partial failure.
- Use separate per-video result files where a pair is uploaded.
- The strict pipeline (`tools/youtube/pipeline.py`) is resume-safe by design:
  a pre-upload pending marker + per-package run lock guard duplicates, and
  re-running the exact same authorized command skips recorded uploads,
  verified thumbnails, captions, publishes and playlist adds. Never delete a
  leftover lock or pending marker without checking Studio first.
- Pipeline captions/publish/playlist stages require a deliberate Stage-2
  (`youtube.force-ssl`) re-consent token and their own explicit flags
  (`--upload-captions`, `--publish-now`/`--publish-at` +
  `--allow-live-publish`); the pipeline verifies the saved token covers the
  required scope set before spending upload quota — a deliberately consented
  Stage-2 token also satisfies upload-only runs, so one saved token serves
  all stages (an under-scoped token still refuses). Website files it
  generates under `site/` are a
  Phase-7 handoff only — an agent/creator still commits them deliberately.

## Repository work

- Work only on the current branch. Keep generated media and credentials out of
  Git. Update the relevant rules and documentation when the workflow changes.
- Run offline tests with standard-library `unittest`; do not use live API calls
  for tests.
