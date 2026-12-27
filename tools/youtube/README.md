# CoderAnimeMe YouTube upload tools

> **Status: Lesson 1 auth helper + Lesson 2 dry-run validator.**
> The code validates local configuration and can print a request body with
> **zero API calls**. Upload execution, processing, thumbnails, captions, and
> publishing are not implemented yet. No live API test has been performed.

This directory follows `docs/youtube-upload-automation/`. Keep the ordering:
auth → dry-run → private test → real draft. Do not skip the safety gates.

## Safety rules

- Uploads must start **private**. An omitted `privacyStatus` defaults to
  `private`; an omitted or null disclosure/audience boolean is refused.
- `gate3Approved` must be exactly `true`, set by the creator only after watching
  the final MP4.
- Dry-run never imports Google auth/client libraries and never makes an API
  call. Running the CLI without `--dry-run` currently refuses to upload.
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

## Tests

The tests use only Python's standard library:

```bash
python3 -m unittest discover -s tools/youtube/tests -v
```

They cover valid request construction, pair configs, all major refusal rules,
schedule parsing, file checks, duplicate IDs, existing-result hashes, and CLI
exit behavior.

## Next staged work

1. Run the auth hello-world on the creator's computer and verify the expected
   channel identity (T0).
2. Run dry-runs on crafted good/bad configs and confirm quota is unchanged (T1).
3. Only then implement and test the private resumable upload (T2), followed by
   processing/thumbnail and the remaining checklist items.
