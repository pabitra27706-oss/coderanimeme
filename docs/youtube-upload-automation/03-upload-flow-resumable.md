# 03 — The upload: `videos.insert` + resumable media upload

> Goal: turn one exported MP4 + approved metadata into a video on the
> channel — reliably, even if your internet hiccups halfway.

## 1. The request body (metadata you set at upload time)

`videos.insert` is a media upload: JSON metadata **plus** the file bytes.
Everything in Google's official Python sample builds this body:

```json
{
  "snippet": {
    "title": "Draw Love Hearts in Python ❤️ | Falling Mini Hearts & a Starry Sky",
    "description": "<full description text incl. chapters + code link>",
    "tags": ["python turtle", "love heart python", "draw heart with code"],
    "categoryId": "27"
  },
  "status": {
    "privacyStatus": "private",
    "selfDeclaredMadeForKids": false,
    "containsSyntheticMedia": true
  }
}
```

Field rules that matter (from the Video resource reference):

- **`snippet.title`** — max **100 characters**, valid UTF-8, no `<` or `>`.
  (CoderAnimeMe titles already fit; the future wrapper must *refuse*
  longer/invalid titles instead of letting YouTube reject — rejected calls
  still cost quota.)
- **`snippet.description`** — plain text; chapters/timestamps, code link and
  code block all live here exactly as pasted in Studio today. Future config
  should source this from a Gate-3-approved plain-text export (doc 07).
- **`snippet.tags`** — array of strings (the sample CLI takes a
  comma-separated `--keywords` and splits it).
- **`snippet.categoryId`** — numeric ID from `videoCategories.list`.
  For CoderAnimeMe tutorials **27 = Education** is the natural fit
  (verify it shows *assignable* for your region with a list call;
  26 = Howto & Style is the alternative). Set it explicitly per video in
  the publish config — don't hard-code a guess.
- **`status.privacyStatus`** — `public` | `private` | `unlisted`.
  ⚠️ **If omitted it defaults to `public`.** Always send it explicitly;
  CoderAnimeMe wrapper default = `private`.
- **`status.publishAt`** — schedule instead of instant publish. Rules:
  only with `privacyStatus: "private"`, only if the video has *never* been
  published, ISO-8601/RFC-3339 with explicit offset or `Z`
  (e.g. `2027-01-15T12:00:00Z` — convert from IST carefully).
  ⚠️ A **past** `publishAt` publishes *immediately* with no error.
  Validate `> now` in code before sending.
- **`status.selfDeclaredMadeForKids`** — send explicitly (`false` for
  CoderAnimeMe tutorials). Leaving audience undecided blocks features in
  Studio; decide at Gate 3 like the AI-disclosure choice.
- **`status.containsSyntheticMedia`** — the AI-disclosure boolean
  (added to the API 30 Oct 2024). Set it from the **creator's recorded
  Gate-3 decision**, never a silent default. It is echoed in insert/update
  responses but **`videos.list` does not return it** — save the insert
  response as your record and verify in Studio (details in doc 04 §5).
  Google's own examples of disclosable content: making a real person appear
  to say/do something they didn't, altering footage of a real event/place,
  generating a realistic scene that never happened. CoderAnimeMe's manual
  workflow already ticks AI disclosure for the AI voiceover — the config
  simply records that same honest choice.
- **`part`** parameter must list every part you send (`snippet,status`).
  Writable parts only; output-only fields can't be set.

File constraints: max size **256 GiB**, accepted MIME `video/*` /
`application/octet-stream` (our finals are H.264 MP4 — perfect). A
metadata-only call fails with `400 badRequest`; the file must be sent.

## 2. Resumable upload — how large files survive bad networks

Never send a 1080p MP4 in one naive request. The resumable protocol:

1. **Initiate:** `POST /upload/youtube/v3/videos?uploadType=resumable&part=snippet,status`
   with the JSON body above and headers
   `X-Upload-Content-Length: <bytes>`, `X-Upload-Content-Type: video/mp4`.
   YouTube replies `200` with a **`Location` header = session URI**.
2. **Transfer:** `PUT` the file bytes to that session URI, in chunks.
   Chunk size must be a multiple of 256 KB (256 KB itself, or e.g. 8 MB).
   Intermediate replies are `308 Resume Incomplete` with a
   `Range: bytes=0-<n>` header telling you how much arrived.
3. **Resume after a drop:** re-`PUT` (or first send a zero-length status
   query) from the last confirmed byte — you never restart from 0.
4. **Done:** final reply `200/201` with the created Video resource,
   including its **`id`** — save it immediately (this is your handoff to
   every later step and to Phase 7).

With Google's client library this collapses to:

```python
media = MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True)
request = youtube.videos().insert(
    part="snippet,status", body=body, media_body=media
)
response = None
while response is None:
    status, response = request.next_chunk()   # prints progress per chunk
video_id = response["id"]
```

Google's official sample uses `chunksize=-1` (whole file in one HTTP
request, still resumable at the library level). For a home connection,
prefer a positive multiple of 256 KB (e.g. 1 MB–8 MB) so a drop loses less
work and you can see progress.

## 3. Retries — what to retry, what to never retry

The official sample's policy is a good learning baseline:

- **Retry with exponential backoff + jitter** (cap attempts, e.g. 10):
  HTTP `500, 502, 503, 504` and network exceptions
  (`HttpLib2Error`, `OSError`, `IncompleteRead`, connection resets…).
  Disable the transport's own retries so there's one retry owner.
- **Never blind-retry:** `400` validation errors (`invalidTitle`,
  `invalidPublishAt`, `invalidVideoMetadata`, `invalidTags`…), `401`
  (bad/expired credentials → re-auth), `403 quotaExceeded` /
  `uploadLimitExceeded` (stop until reset — see doc 06), scope errors
  (fix consent). A retry loop on these just burns quota (invalid requests
  cost ≥1 unit too).
- Wrap uploads so a hard failure mid-way prints the session state and the
  exact next action, and leaves **no half-published video**: since we
  upload `private` first, worst case is a private draft you can delete.

## 4. Hardening for CoderAnimeMe (wrapper rules, doc 07 expands)

- `--dry-run` mode: validate config (title length/characters, future
  `publishAt`, file exists & non-empty, category present, disclosure
  boolean present) and print the exact request + quota-bucket cost —
  **zero API calls**.
- Refuse to run unless the config's Gate-3 approval flag is `true` and
  `privacyStatus` is in the allowed set; refuse `public` unless an explicit
  `--publish-now` flag is passed.
- Log (to console + a `publish-result` JSON, doc 07): video ID, URL,
  privacy used, `containsSyntheticMedia` value sent, file size, timestamps.
  Never log tokens.

## 5. Study the official sample — critically

Google's guide *Upload a Video* (Python 3, `google-api-python-client` +
`google-auth-oauthlib` + `google-auth-httplib2`) is the baseline to learn
from: `pip install --upgrade google-api-python-client google-auth-oauthlib google-auth-httplib2`,
Desktop-app `client_secrets.json`, `InstalledAppFlow`, `MediaFileUpload`,
backoff loop. Two things to change for real CoderAnimeMe use: its CLI
**defaults `--privacyStatus` to `public`** (override to `private`), and it
has no thumbnail/captions/processing steps (doc 04) and no safety gates.

---

**Next:** [04-processing-thumbnail-captions-playlist-publish.md](04-processing-thumbnail-captions-playlist-publish.md) —
finishing the job after the bytes arrive.
