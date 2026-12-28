# CoderAnimeMe — persistent agent handoff

## Purpose

This file lets a new agent session continue the workflow by reading a persistent
record instead of relying on earlier chat messages. It is a handoff, **not upload
authorization**.

A next agent must have access to this repository or the private Drive copy. An
app being connected does not automatically give another chat access to this
conversation or workspace.

## Locations

- GitHub repository: https://github.com/pabitra27706-oss/coderanimeme
- Repository file (source of truth): `docs/youtube-workflow/08-agent-handoff.md`
- Private Drive copy: folder `CoderAnimeMe - Agent Handoff`, file `README.md`
  (refresh it whenever this file changes; if the two disagree, this
  repository file wins)
- **Branch check before drafting any pipeline command:** use the session's
  current branch and verify `tools/youtube/pipeline.py` exists in that
  checkout. Older branches (e.g. `arena/6f6a58aa-coderanimeme`, where this
  handoff originated) predate the pipeline — on such a checkout use the
  staged `publish_video`/`finish` commands from `tools/youtube/README.md`
  instead, and tell the creator which route you used and why.

## Completed packages — do not repeat

- `real-test-001`: both Long and Short are already in YouTube Studio. Its public
  Drive pack is for download and zero-call validation only. Do not upload or
  finish these videos again.
- Historical `d6IF_1HrPJc` is complete. Do not upload or finish it again.
- `watched-both` approval applies only to `real-test-001`; it does not transfer
  to another package or to source JSON automatically.
- Video-008 (3D Sunflower pair): uploaded privately via the pipeline on
  28 Dec 2026 and **scheduled** — Long `iHImGe8U9nM`
  (https://www.youtube.com/watch?v=iHImGe8U9nM) Wed 30 Dec 2026 5:30 PM IST,
  Short `wwz9rIh1xGc` (https://www.youtube.com/shorts/wwz9rIh1xGc) 6:30 PM IST.
  Captions uploaded, thumbnails verified, Phase-7 site URLs filled on the
  branch. Do not upload again. Remaining creator steps are publish-day only:
  Short Related Video = Long, pin comments, phone CC/AI-disclosure check.
- Video-009 (Neon Petal pair): uploaded via the pipeline on 28 Dec 2026 and
  **scheduled** — Long `7f_VezS82gY`
  (https://www.youtube.com/watch?v=7f_VezS82gY) Fri 1 Jan 2027 5:30 PM IST,
  Short `KeIEWdD33gs` (https://www.youtube.com/shorts/KeIEWdD33gs) same slot.
  Captions uploaded, thumbnails verified, Phase-7 site URLs filled on the
  branch. Do not upload again. Remaining creator steps are publish-day only:
  Short Related Video = Long, pin comments, phone CC/AI-disclosure check.

## Standard workflow for a genuinely new video or pair

1. **Creator does only 2 things: (1) type/record, (2) validate finals.**
   Arena creates the new private Drive pack using the established structure:
   `01_code/`, `02_recordings-from-you/`, `03_exports/`, and
   `04_upload-package/` (separate Long and Short config directories), and puts
   the code files + `recording-instructions.md` in `01_code/`. The creator
   types the 2 complete-code takes (landscape LONG + portrait SHORT), uploads
   them to `02_recordings-from-you/`, and replies "uploaded" — that is the
   only mid-production input Arena may request. Arena downloads/probes the
   takes itself and creates/reviews all other media (script, voice, edit,
   thumbnails, titles/metadata — all decided by Arena, no approval asks).
2. **Arena locates/creates the package itself.** Find the pack in Drive
   (previous-pack check) or create it; never ask the creator to hunt for
   folder links/IDs. Do not reuse an old package's
   command: Drive IDs, paths, sizes, and hashes are package-specific.
3. **Agent inspects before sharing.** Check the contents and permissions. Never
   expose tokens, client secrets, `.env`, credentials, or other secrets. Public
   sharing requires explicit approval naming the exact folder/files and must be
   read-only and link-only.
4. **Agent prepares validation.** Prepare private configs and a manifest with
   explicit Drive IDs, safe relative paths, sizes, and SHA-256 hashes. Give the
   creator every required command in chat; the creator runs commands on their
   device. A validation-only tool must not accept live-upload flags or read OAuth
   credentials.
5. **Validation must be complete and zero-call.** Preferred on current
   checkouts: the pipeline plan command (no `--execute`; see the cross-chat
   section below). Equivalent fallback: invoke
   `tools.youtube.publish_video --dry-run` (separately for each config when needed
   for older repository checkouts). Either way verify the expected
   config/video counts, every expected video ID, and `apiCallsMade: 0`.
   Refuse incomplete output, hash mismatches, unsafe paths, overwrites, or
   unexpected result files. Do not trust exit status alone.
6. **Gate 3 is creator-only.** The creator must watch the final MP4(s) and
   explicitly approve the exact videos. A preparation CLI flag is only an
   attestation, not evidence that the creator watched them.
7. **Upload is a separate decision.** Only after separate explicit authorization
   naming the exact new videos may the agent provide an upload command. Choose
   either manual Studio upload or the automated route, never both for the same
   videos. Uploads start private. Public visibility, scheduling, publishing,
   thumbnails, captions, Related video, and website updates require their own
   separate approvals.
8. **Protect credentials and earlier results.** Never request, read, or paste
   token contents. Use only an approved saved-token directory if separately
   authorized. Preserve earlier result files, refuse duplicate/collision cases,
   and inspect YouTube Studio before any retry.

## One-command pipeline handoff (cross-chat correctness)

A video may be created in a different chat from the one that runs the upload.
That is supported **only** under these rules — otherwise the agent in the new
chat cannot know the correct command (paths, IDs and hashes are
package-specific and are never in this document):

1. The new-chat agent must first read this file, `AGENTS.md`, and
   `tools/youtube/README.md` §"Strict full pipeline", inspect the exact Drive
   pack, and record every value in the checklist below. If any value is
   missing (pack not accessible, Gate 3 not explicitly approved for these
   exact files, stage authorization unclear), it must stop and ask ONLY
   where the minimum-creator rule allows (missing/unusable typing takes,
   or finals validation) — never ask for approvals/IDs it can find in
   Drive itself, and never
   reuse a previous chat's command, example paths (`/path/to/...`), titles,
   or IDs from memory.
2. It gives the creator **two** commands, never one: first the zero-call plan,
   then (only after the creator confirms the plan output) the execute version
   of the *same* command plus the live-authorization flags for exactly the
   stages the creator approved.
3. Command template — every `<...>` must be substituted from the recorded
   pack values, and every flag must match an explicit approval:

   ```bash
   # PLAN (zero API calls — run this first, check the checklist below)
   python -m tools.youtube.pipeline \
     --config <EXACT_CONFIG_PATH> \
     --base-dir <EXACT_PACKAGE_DIR> \
     --gate3-approved \
     [--upload-captions] [--add-to-playlist] [--publish-now | --publish-at <RFC3339>]

   # EXECUTE (same command + these flags; add --allow-live-publish only when
   # publishing/scheduling was approved, and use the Stage-2 secrets dir then)
   python -m tools.youtube.pipeline \
     --config <EXACT_CONFIG_PATH> \
     --base-dir <EXACT_PACKAGE_DIR> \
     --gate3-approved \
     --execute --allow-live-pipeline \
     [--upload-captions] [--add-to-playlist], [--publish-now | --publish-at <RFC3339>] [--allow-live-publish] \
     --secrets-dir <EXACT_SECRETS_DIR>
   ```

   With a Drive pack, add `--package-dir <EXACT_PACKAGE_DIR>` and
   `--drive-manifest-id <EXACT_MANIFEST_DRIVE_ID>` so the pipeline fetches
   the manifest itself and downloads the pinned files first (use
   `--drive-manifest <EXACT_MANIFEST_PATH>` only for an already-local
   manifest copy); with a manifest instead of a config, use
   `--manifest <EXACT_MANIFEST_PATH> --output <EXACT_OUTPUT_CONFIG>`.
   Record the manifest Drive ID in the checklist below. Use separate
   `long/` / `short/` config directories (per-video result files); both
   configs may travel in one command. Secrets dir: the Stage-2 folder
   (`~/.coderanimeme-youtube-channel-stage2`) serves every stage — its token
   covers upload-only runs too, so no second login is needed between modes.
   The pipeline prints live progress (stage lines, speed/ETA bars, spinner
   waits) on stderr; stdout stays JSON. After a successful execute, the
   creator may run `bash tools/youtube/cleanup_termux.sh` to free phone
   storage (completed packs only). If earlier uploads were deleted in
   Studio, start any retry in a fresh Termux package folder — old local
   records point to dead video IDs.
4. **Creator verification before running EXECUTE:** plan output shows
   `apiCallsMade: 0`, the expected video count and every expected video ID,
   `stage2Required` matches the approved stages, and the publish mode
   (`keep-private` / `public` / `scheduled`) matches what was approved. If
   anything differs, do not run the execute command — ask the agent to fix it.
   Live progress on stderr during the run is normal; stdout JSON is the
   record to paste back.
5. Even if a wrong command is pasted, the pipeline refuses wrong paths,
   missing/hash-changed files, pending attempts and scope mismatches rather
   than uploading the wrong video. Re-running the *same* execute command
   after a failure resumes (completed stages are skipped); a pending marker
   or leftover lock still means "check Studio first".

## Handoff record for the next agent

For each new package, record these values before acting:

- Package/folder name and Drive root ID/link.
- Exact config paths and expected video IDs/count.
- Manifest path and validation command location.
- Local Termux paths: `--package-dir` / `--base-dir`, config/manifest/output
  paths exactly as they will appear in the command (never examples).
- Secrets directory **name** for the approved route (Stage-2 dir
  `~/.coderanimeme-youtube-channel-stage2` serves all stages — its token
  covers upload-only runs too; Stage-1 dir works for upload-only) — never
  its contents. One-time Stage-2 consent (phone flow) is the only login;
  re-login only if Google expires/revokes the saved token.
- Approved pipeline stages: thumbnail on/off, captions yes/no, playlist
  yes/no, publish mode (`keep-private` / `publish-now` / `publish-at`
  `<exact RFC-3339>`), each tied to the creator's explicit approval.
- Boundary preflight: `python3 tools/check_boundary.py` passes; Git will
  receive ONLY JSON-referenced site files at Phase 7 — all audio, video,
  working `.md` notes, `.srt` captions, previews/candidates stay in Drive
  (see AGENTS.md boundary + doc 06). Never `git add -f` around `.gitignore`.
- Drive retention state: total video-pack count (limit 20, 15 GB plan),
  oldest pack, and whether an oldest-10 deletion is due on this new pack.
  Drive is exchange-only — no backups; only published+archived packs are
  deletion-eligible, and only after the creator confirms the list in chat.
  Before deleting, each pack's history goes to `docs/project-log/<slug>.md`
  (committed + pushed) so the project record carries on after deletion.
- Voiceover: **auto-select** the locked channel voice (`voice-06`) — no audition/approval (creator rule, 28 Dec 2026).
- **Creator minimum (only 2 jobs):** (1) type/record the 2 takes Arena prepares — landscape complete LONG code + portrait complete SHORT code, uploaded to `02_recordings-from-you/` with a one-word "uploaded" reply; (2) validate the finals in Drive after the edit (Gate 3, the only stop). Arena asks for nothing else (no approvals/IDs/re-records); Arena-rendered typing is only a fallback if the creator opts out or a take is truly unusable.
- Code-writing segment: **compulsory** in every final (Long + Short) before the output payoff — built from the creator's 2 Job-#1 takes as-is (speed fixed in edit, never a re-record demand, never window-cut).
- Gate 3 status: **not approved** until the creator explicitly approves the exact
  final media.
- Upload authorization: **not granted** by this handoff.
- Upload route: **undecided** until the creator chooses Studio or automation.
- Credentials: never copy their contents into chat, Git, Drive, or this file.

If the exact package, approval, or authorization is missing, stop and ask the
creator. Do not infer it from an earlier conversation.
