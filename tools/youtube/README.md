# CoderAnimeMe YouTube upload tools

> **Status: auth helper, zero-call validator, and offline-tested private resumable
> insert executor.** No live upload has been performed or authorized. Processing
> checks, thumbnails, captions, publishing, and website updates remain separate
> manual/staged work; they are not claimed as automated here.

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
- Execution uses a saved token with exactly the two initial scopes and never
  starts a new consent flow. A missing, unreadable, expired-unrefreshable, or
  differently-scoped token requires deliberate re-consent first.
- Keep `client_secrets.json` and `token.json` outside this repository, normally
  in `~/.coderanimeme-youtube/`. Never paste either file into chat or Drive.
- The initial scopes are `youtube.upload` + `youtube.readonly`. The read scope
  is required for `channels.list` and `videos.list`; `youtube.upload` alone is
  not enough for those calls. `youtube.force-ssl` is a separate, broader Stage
  2 decision for captions, playlists, and `videos.update`.

## Setup

From the repository root, using Python 3.9+:

```bash
python3 -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r tools/youtube/requirements.txt
```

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

## Lesson 3 — private resumable insert (offline-tested; not run)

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

**This command has not been run for the `api-test` package.** The flags are an
intentional live-upload authorization mechanism, not a request to run it now.
Use the secrets directory containing the approved saved token; do not paste its
contents into chat or this repository.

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

## Tests

The tests use only Python's standard library and fake services; they make no
network requests:

```bash
python3 -m unittest discover -s tools/youtube/tests -v
```

They cover valid request construction, pair configs, refusal rules, schedule
parsing, file checks, duplicate IDs, existing-result hashes, CLI exit behavior,
private insert execution, scope checks, consent refusal, result-file refusal,
and bounded resumable retries using fake services.

## Next staged work

1. T0 identity and T1 zero-call dry run are complete for the disposable test
   package; the current saved-token directory is
   `~/.coderanimeme-youtube-channel`.
2. T2 live private upload remains pending separate authorization. Run the
   offline suite first, review the dry run, and only then authorize the test
   upload explicitly.
3. After an authorized upload, perform processing/thumbnail checks and Studio
   visual review before any later publishing or website update.
