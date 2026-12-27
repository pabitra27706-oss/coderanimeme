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
- Branch used for this handoff: `arena/6f6a58aa-coderanimeme`
- Repository file: `docs/youtube-workflow/08-agent-handoff.md`
- Private Drive copy: folder `CoderAnimeMe - Agent Handoff`, file `README.md`

## Completed packages — do not repeat

- `real-test-001`: both Long and Short are already in YouTube Studio. Its public
  Drive pack is for download and zero-call validation only. Do not upload or
  finish these videos again.
- Historical `d6IF_1HrPJc` is complete. Do not upload or finish it again.
- `watched-both` approval applies only to `real-test-001`; it does not transfer
  to another package or to source JSON automatically.

## Standard workflow for a genuinely new video or pair

1. **Creator creates and reviews the media.** The creator uploads only final,
   non-secret files to a new private Drive folder using the established structure:
   `01_code/`, `02_recordings-from-you/`, `03_exports/`, and
   `04_upload-package/`. Use separate Long and Short config directories.
2. **Creator provides the package identity.** Provide the new Drive folder link
   or ID and the exact video title(s)/metadata. Do not reuse an old package's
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
5. **Validation must be complete and zero-call.** Invoke
   `tools.youtube.publish_video --dry-run` (separately for each config when needed
   for older repository checkouts). Verify the expected config/video counts,
   every expected video ID, and `apiCallsMade: 0`. Refuse incomplete output, hash
   mismatches, unsafe paths, overwrites, or unexpected result files. Do not trust
   exit status alone.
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

## Handoff record for the next agent

For each new package, record these values before acting:

- Package/folder name and Drive root ID/link.
- Exact config paths and expected video IDs/count.
- Manifest path and validation command location.
- Gate 3 status: **not approved** until the creator explicitly approves the exact
  final media.
- Upload authorization: **not granted** by this handoff.
- Upload route: **undecided** until the creator chooses Studio or automation.
- Credentials: never copy their contents into chat, Git, Drive, or this file.

If the exact package, approval, or authorization is missing, stop and ask the
creator. Do not infer it from an earlier conversation.
