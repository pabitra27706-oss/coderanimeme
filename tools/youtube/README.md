# CoderAnimeMe YouTube upload tools

> **Status: auth helper, zero-call validator, offline-tested single- and
> multi-config private resumable insert executors, offline-tested
> processing/thumbnail finisher, Drive download validator, and the strict
> end-to-end `pipeline.py` orchestrator (all offline-tested).** The
> disposable `api-test` private upload completed successfully. Live
> finishing/publishing were **not** run for the test video and remain
> separately authorized stages; they are not claimed as completed here.

This directory follows `docs/youtube-upload-automation/`. Keep the ordering:
auth → dry-run → private test → real draft. Do not skip the safety gates.

## Safety rules

- Uploads must start **private**. An omitted `privacyStatus` defaults to
  `private`; an omitted or null disclosure/audience boolean is refused.
- `gate3Approved` must be exactly `true`, set by the creator only after watching
  the final MP4.
- Dry-run never imports Google auth/client libraries and never makes an API
  call. Live execution requires both `--execute` and `--allow-live-upload`;
  either flag alone refuses before authentication or an API request.
  Combining `--dry-run` with live flags is refused outright in every CLI.
- Finishing is a separate stage: live processing/thumbnail calls require both
  `--execute` and `--allow-live-finish`, and never imply another upload.
- Execution uses a saved token covering the required scopes and never
  starts a new consent flow. A missing, unreadable, expired-unrefreshable, or
  under-scoped token requires deliberate re-consent first. A broader
  deliberately-consented Stage-2 token also satisfies upload-only runs, so
  one token serves every stage; the pipeline verifies coverage before any
  upload quota is spent.
- Duplicate uploads are guarded three ways: a pending attempt marker is saved
  *before* the first upload byte, a per-package run lock refuses concurrent
  runs, and a completed `publish-result.json` (hash-checked) refuses re-runs.
  A leftover marker/lock means "check Studio", never "retry blindly".
- Keep `client_secrets.json` and `token.json` outside this repository, normally
  in `~/.coderanimeme-youtube/`. Never paste either file into chat or Drive.
- The initial scopes are `youtube.upload` + `youtube.readonly`. The read scope
  is required for `channels.list` and `videos.list`; `youtube.upload` alone is
  not enough for those calls. `youtube.force-ssl` is a separate, broader Stage
  2 decision for captions, playlists, and `videos.update`.

## Setup

From the repository root, using Python 3.10+:

```bash
python3 -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r tools/youtube/requirements.txt
```

## Fastest safe preparation for a new long + Short

For a new pair, use one manifest instead of hand-writing two configs and separate
description exports. The [example manifest](../../docs/youtube-upload-automation/examples/batch-manifest.example.json)
shows the required shape. Replace its placeholder paths and metadata with your
actual approved package values.

The preparation helper does **not** render MP4s, authenticate, or upload. After
you have watched both final MP4s end-to-end and explicitly approved them, the
creator-only command is:

```bash
python3 -m tools.youtube.prepare_batch \
  --manifest /path/to/batch-manifest.json \
  --output /path/to/package/publish-config.json \
  --gate3-approved
```

`--gate3-approved` is your attestation, not an approval that Arena can infer.
Do not pass it until you have watched and approved both files. The helper writes
one combined private config and its description files, then validates that exact
config with zero API calls. It refuses to overwrite an existing config, result
file, or description file. Any later live upload remains a separate decision;
in the current manual-upload workflow, you upload the files yourself.

## Lesson 1 — auth hello-world (explicit API call)

Save a Desktop OAuth client as `client_secrets.json` in the secrets directory,
then run:

```bash
python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube
```

The helper loads or refreshes `token.json`, or starts the installed-app consent
flow. It prints only the channel title and ID, never token contents.

For **Termux with Android Browser**, use the manual phone flow and consent-only
mode first:

```bash
python3 -m tools.youtube.auth \
  --secrets-dir ~/.coderanimeme-youtube \
  --phone \
  --consent-only
```

This prints a Google consent URL. Open it in the phone browser and approve only
the two requested scopes. After approval, copy the **full address-bar URL**, even
if the browser shows a loopback connection error, and paste it into the hidden
Termux prompt. Do not paste that URL into chat. The command exchanges the code,
saves `token.json` with owner-only permissions, and **does not call
`channels.list`**.

After that setup succeeds, the separate identity check is:

```bash
python3 -m tools.youtube.auth --secrets-dir ~/.coderanimeme-youtube
```

That second command makes the explicit read-only `channels.list` request. The
older `--no-browser` option remains available for desktop/loopback setups; it
still requires the browser to reach the local redirect server.

## Lesson 2 — zero-call dry run

Create a single-video config or the pair shape `{"videos": [...]}`. Relative
asset paths are resolved from `--base-dir` (the current directory by default);
absolute paths are also supported.

```bash
python3 -m tools.youtube.publish_video \
  --config /path/to/publish-config.json \
  --dry-run \
  --base-dir /path/to/repo
```

The JSON output includes, for every video:

- the exact future `videos.insert` `part`, query option, and request `body`;
- the validated local video, description, and thumbnail paths;
- the known quota estimate (`videos.insert` = 1 upload call,
  `thumbnails.set` = 50 shared units, processing polls variable at 1 unit each);
- `apiCallsMade: 0`.

Required per-video fields are `id`, `file`, `title`, `descriptionFile`, `tags`,
`categoryId`, `selfDeclaredMadeForKids`, `containsSyntheticMedia`,
`thumbnailFile`, and `gate3Approved`. `privacyStatus` may be omitted to default
to `private`; `publishAt` may be `null` or a future RFC-3339 timestamp with `Z`
or an explicit offset. Optional Stage-2 fields are not uploaded by this stage.

Validation refuses, with a non-zero exit and no API calls:

- Gate 3 not explicitly approved;
- empty/over-100-character titles or titles containing `<`/`>`;
- descriptions over 5,000 characters, empty/oversized (>500 combined) tags,
  non-video files, and non-`.srt` caption files;
- missing category or non-boolean/missing disclosure and audience values;
- past/naive/malformed `publishAt`, or scheduling with non-private privacy;
- `public` without explicit `--publish-now`;
- missing/empty video, description, thumbnail, or referenced caption files;
- thumbnails without a `.jpg`, `.jpeg`, or `.png` suffix;
- duplicate video IDs;
- an unreadable/ambiguous `publish-result.json`, or one with a different video
  file hash. Use `--force-new` only for an intentional new upload.

`--publish-now` only relaxes validation of an explicitly public config; it does
not perform an upload or override the private default.

### Multiple configs in one Termux invocation

`--config` accepts several paths after one flag, or the flag can be repeated.
The following is a **syntax example**, not a ready-to-run package command.
Replace every `/path/to/...` value with your actual prepared config/asset
locations before running it, and review each Gate-3 package first:

```bash
cd "$HOME/coderanimeme" && python -m tools.youtube.publish_video \
  --config /path/to/long/publish-config.json \
  --config /path/to/short/publish-config.json \
  --base-dir /path/to/common/assets \
  --dry-run
```

Do not run the example unchanged; its placeholder paths intentionally do not
exist. You can instead write `--config long.json short.json` with both paths after one
flag. When package folders differ, use absolute asset paths in each config, or
choose one common `--base-dir` from which every relative path resolves.

Each config must resolve to a **different** `publish-result.json`. Put separate
packages in separate folders, or use one config with a top-level `videos` array.
The command validates every config and video before loading OAuth or making an
API request: local files, Gate 3, audience/disclosure fields, duplicate IDs
within and across configs, and existing-result/hash conflicts are all checked.
A validation failure anywhere refuses the whole batch before the first upload.
The batch dry-run JSON includes each config/result path and reports
`apiCallsMade: 0`.

Live batch execution is a separate, explicitly authorized operation for the
exact videos. After that approval, the same multi-config command uses
`--execute --allow-live-upload` and the approved `--secrets-dir`. It reuses the
saved OAuth grant and one YouTube service, uploads sequentially, and atomically
writes each config's own result file. It does **not** automatically poll
processing, apply thumbnails, upload captions, set Shorts Related video, pin
comments, publish/schedule, or update the website. If a later upload fails,
earlier result files remain available; inspect the printed per-config state and
Studio before any retry, and never automatically repeat successful uploads.

## Lesson 3 — private resumable insert (offline-tested; api-test completed)

After the separate creator authorization, Gate-3 review, and saved-token check,
the execution syntax is:

```bash
python3 -m tools.youtube.publish_video \
  --config /path/to/publish-config.json \
  --base-dir /path/to/assets \
  --execute \
  --allow-live-upload \
  --secrets-dir ~/.coderanimeme-youtube-channel
```

The command above is a syntax reference, **not a request to run another insert**.
The disposable `api-test` upload was run once with explicit authorization and
returned video ID `d6IF_1HrPJc` and URL
https://www.youtube.com/watch?v=d6IF_1HrPJc. Do not rerun the insert command;
the existing result file is the duplicate-upload guard. Use the secrets
directory containing the approved saved token, and never paste its contents
into chat or this repository.

The executor sends only `videos.insert` with `snippet,status`, a resumable MP4
media body, and `privacyStatus: "private"`. It retries only bounded transient
5xx/transport failures after a resumable session exists. If insert initiation
fails before a session URI exists, it refuses to repeat the request automatically
because the server may already have accepted it. Existing `publish-result.json`
files refuse an accidental re-run unless `--force-new` is deliberately supplied
after review.

On success it prints the actual YouTube watch URL and writes a non-secret
`publish-result.json` beside the resolved config. That record contains the video
ID, URL, private privacy at upload, file hash/size, timestamps, and pending
processing/thumbnail/caption state. It does **not** claim that processing,
thumbnail application, SRT captions, Shorts Related video, pinned comments,
publishing, or website registration happened. Complete and visually review those
steps in YouTube Studio, then use the recorded URL for the separate website
update.

## Lesson 4 — processing + thumbnail finisher (offline-tested; not run)

`finish.py` is separate from the insert command. It requires an existing
`publish-result.json`, matches the YouTube video ID and local file hash, polls
`videos.list`, and only then optionally calls `thumbnails.set` and verifies
`contentDetails.hasCustomThumbnail`. It never inserts, publishes, or updates the
website. Live finishing requires both `--execute` and `--allow-live-finish`;
those flags have **not** been authorized for the test video.

The zero-call plan for the completed test upload is:

```bash
python3 -m tools.youtube.finish \
  --config "$HOME/youtube-test/publish-config.json" \
  --video-id d6IF_1HrPJc \
  --base-dir "$HOME/youtube-test" \
  --secrets-dir "$HOME/.coderanimeme-youtube-channel" \
  --dry-run \
  --apply-thumbnail
```

The plan reports processing polls at 1 unit each, thumbnail application at 50
units, and one verification read. Processing must reach `succeeded` before a
thumbnail request. An existing or unknown thumbnail state is refused rather
than overwritten. A thumbnail request is never blind-retried after a transport
error; inspect Studio and the result record first. Processing/thumbnail state
is saved atomically, while Studio visual review remains manual.

## Drive download + zero-call validation (no upload)

`drive_validate.py` is a validation-only companion for a creator-approved public
Drive package. It downloads files pinned by Drive ID, relative path, size, and
SHA-256, then invokes the existing validator with `--dry-run` separately for
each config when needed for older repository checkouts. It has no live upload
flags and never reads OAuth credentials. It verifies the expected config and
video counts; an incomplete result is refused rather than accepted on exit 0.

```bash
python3 -m tools.youtube.drive_validate \
  --package-dir /path/to/package \
  --manifest /path/to/package/04_upload-package/drive-manifest.json \
  --repo "$HOME/coderanimeme"
```

The manifest's `files` list must include every config and every asset referenced
by those configs. Its `configs` list must name separate config files; separate
config directories keep separate `publish-result.json` files. Existing files
must match the manifest exactly, and different existing files are never
overwritten. Transient Drive disconnects and selected HTTP failures are retried
up to three total attempts with fresh temporary files; hash mismatches are
refused without retrying or installing partial content. A successful validation
reports `apiCallsMade: 0` and makes no YouTube request. If the video already
exists in Studio, do not use this package for another upload.

## Strict full pipeline — minimum creator work (`pipeline.py`)

One authorized command runs the whole chain for one exact package:

```
[Drive download] -> prepare -> zero-call validate -> private upload ->
processing poll -> thumbnail set+verify -> captions (optional) ->
publish/schedule (optional) -> playlist (optional) -> website handoff files
```

Creator work per video is only: record the clips → put the final MP4s and
package files in the Drive pack → **watch the finals (Gate 3)** → run the one
command (printed/copy-pasted by the agent) → spot-check Studio. Everything
else below is automated and resume-safe: re-running the same command skips
recorded uploads, verified thumbnails, existing captions, completed
publishes and playlist adds instead of repeating them.

**Cross-chat correctness:** the video may be created in a different chat from
the upload. Every `<...>` path below is package-specific — an agent in any
chat must fill them from the inspected Drive pack + manifest (see
`docs/youtube-workflow/08-agent-handoff.md` §"One-command pipeline handoff"),
never from these examples or a previous chat, and must give the zero-call
plan command first for the creator to verify (video IDs/count,
`apiCallsMade: 0`, stage/scope mode) before the execute version.

### One-time Stage-2 setup (recommended for everything; required for captions/publish/playlist)

Private upload + processing + thumbnail need only upload+readonly scopes —
but a Stage-2 token's scopes include those, and the pipeline accepts any
saved token covering the required set, so this one consent covers every
run (upload-only included). For captions, publishing/scheduling and
playlist adds the Stage-2 scopes are required; do this deliberate
broader-scope consent once (it replaces any token in that directory) and
re-login is only needed if Google expires/revokes the token:

```bash
python3 -m tools.youtube.auth \
  --secrets-dir ~/.coderanimeme-youtube-channel-stage2 \
  --stage2 --phone --consent-only
```

### Plan first (zero API calls, no credentials loaded)

```bash
python3 -m tools.youtube.pipeline \
  --config /path/to/publish-config.json \
  --base-dir /path/to/package \
  --gate3-approved \
  --upload-captions --publish-now
```

(or `--manifest … --output …` instead of `--config` to prepare in the same
run; add `--package-dir … --drive-manifest-id <ID>` to fetch the manifest
itself from Drive and download the pinned Drive package (or
`--drive-manifest …` for an already-local manifest copy). A stderr
progress UI (stage lines + download/upload/processing bars, live speed
and ETA, spinner waits) runs by default; `--no-progress` disables it.
After uploads finish, `bash tools/youtube/cleanup_termux.sh` frees phone
storage by deleting only completed pack folders (confirm-first;
originals stay in Drive). The plan prints every stage, the required
scope set, whether
Stage-2 is needed, and the known quota estimate with `apiCallsMade: 0`.

### Execute the private pipeline (upload-only; any consented token)

```bash
python3 -m tools.youtube.pipeline \
  --config /path/to/publish-config.json \
  --base-dir /path/to/package \
  --gate3-approved \
  --execute --allow-live-pipeline \
  --secrets-dir ~/.coderanimeme-youtube-channel-stage2
```

### Execute with captions + publish (Stage-2 token, every flag explicit)

```bash
python3 -m tools.youtube.pipeline \
  --config /path/to/publish-config.json \
  --base-dir /path/to/package \
  --gate3-approved \
  --execute --allow-live-pipeline \
  --upload-captions --add-to-playlist \
  --publish-now --allow-live-publish \
  --secrets-dir ~/.coderanimeme-youtube-channel-stage2
```

Use `--publish-at 2026-12-28T17:30:00Z` instead of `--publish-now` to
schedule (the two are mutually exclusive; scheduling is applied only after
processing + thumbnail succeed, so the video sits private with a future
`publishAt`). `--add-to-playlist` requires a publish mode and a `playlistId`
in the config. `--no-thumbnail` skips only the thumbnail step.

Strictness notes:

- Gate 3 is required on every run (`--gate3-approved` **and** each config's
  `gate3Approved: true`); configs must be private with no `publishAt` — the
  pipeline owns scheduling at its own stage.
- The saved token must **cover** the required scope set for the requested
  stages, verified **before** any upload quota is spent; a broader Stage-2
  token also satisfies upload-only runs (one token serves all stages),
  while an under-scoped token (e.g. a Stage-1 token with publish flags)
  refuses at preflight, and no new consent is started.
- Publish uses one `videos.update` of the complete snippet/status parts
  (resending `containsSyntheticMedia` from the approved config, since
  `videos.list` does not return it) and verifies privacy/`publishAt` with a
  follow-up read. Captions/playlist/thumbnail writes are each attempted once
  after a read-check and are never blind-retried.
- State lives in `pipeline-result.json` beside the config (git-ignored). On
  any failure the stage + safe error are recorded there; fix the cause and
  re-run the *same* command to resume. A pending upload marker or stale lock
  always means "check Studio first".
- Website output is a handoff, not an auto-commit: `site/<video-id>.json`
  plus `site/index-entry.json` are written into the package for Phase 7
  (copy code/thumbnail to the noted destinations, register in
  `assets/data/index.json`, validate, commit on the current branch).

## Tests

The tests use only Python's standard library and fake services; they make no
network requests:

```bash
python3 -m unittest discover -s tools/youtube/tests -v
```

They cover valid request construction, pair configs, refusal rules, schedule
parsing, file checks, duplicate IDs, existing-result hashes, CLI exit behavior,
private insert execution, multi-config preflight and sequential batch execution,
per-config result isolation, partial-failure reporting, scope checks, consent
refusal, result-file refusal, bounded resumable retries, processing polls,
thumbnail ordering/verification, and finish-stage authorization using fake
services.

## Next staged work

1. T0 identity and T1 zero-call dry run are complete for the disposable test
   package; the current saved-token directory is
   `~/.coderanimeme-youtube-channel`.
2. T2's private `api-test` upload completed as `d6IF_1HrPJc`; Studio visual
   review is still required. Do not upload it again.
3. The T3 processing/thumbnail implementation is offline-tested only. Live
   finishing requires separate authorization and Studio verification before
   any later publishing or website update.
