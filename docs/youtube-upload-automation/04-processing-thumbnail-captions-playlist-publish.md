# 04 — After upload: processing, thumbnail, captions, playlist, publish

> Goal: the bytes arriving is only halfway. This doc covers everything
> between `videos.insert` returning an ID and a correct, watchable,
> correctly-labelled video — including the `videos.update` trap that bites
> most first-time integrators.

## 1. Processing poll (`videos.list`, part=`processingDetails`)

An uploaded video appears in your channel feed immediately but is **not
watchable until processed**. Poll, don't guess:

```
GET /youtube/v3/videos?part=processingDetails,status&id=<VIDEO_ID>
```

- `processingDetails.processingStatus`: `processing` → `succeeded` |
  `failed` | `terminated`. While processing,
  `processingProgress.partsProcessed/partsTotal` estimates progress (it can
  dip as estimates refine — that's normal).
- `processingFailureReason` on failure: `transcodeFailed`, `streamingFailed`,
  `uploadFailed`, `other` — log it verbatim; our MP4s are standard H.264 so
  failures here usually mean a corrupt export, not an API problem.
- `status.uploadStatus`: `uploaded` → `processed` | `failed` | `rejected`.
- **Cost discipline:** each poll = 1 quota unit. Poll every **30–60 s**
  with a generous cap (e.g. 30–60 min for a long-form 1080p master; Shorts
  are usually minutes). Don't poll every second.
- Owner-only parts (`processingDetails`, `fileDetails`, `suggestions`) are
  visible only to an authorized request from the video owner. These
  `videos.list` calls require `youtube.readonly` or a broader scope;
  `youtube.upload` alone cannot perform the processing/verification poll.

## 2. Custom thumbnail (`thumbnails.set`, 50 units)

```python
youtube.thumbnails().set(
    videoId=video_id,
    media_body=MediaFileUpload(thumbnail_path, mimetype="image/jpeg"),
).execute()
```

- Binary media upload to `/upload/youtube/v3/thumbnails/set` — **no JSON
  body**. Accepted: `image/jpeg`, `image/png`; max **50 MiB** (2 MiB for
  Movies-category videos), min 4 bytes. Errors include `413 uploadTooLarge`,
  `400 invalidImage`, and a `uploadRateLimitExceeded` throttle.
- Long-form: use the Arena-picked (final) thumbnail exported at 1280×720 (16:9).
  If dimensions mismatch, YouTube resizes without cropping (possible black
  bars) — so export the right size, exactly as the manual workflow does.
- **Shorts:** custom thumbnails via this method are supported **only after
  processing completes** (`processingStatus == succeeded`); setting one
  during processing may be silently dropped. This is why §1 polling comes
  first. Use the portrait poster/cover frame and verify on a phone preview
  in Studio (see doc 05).
- Scope: `youtube.upload` token is sufficient here. ✔
- Eligibility note: if `thumbnails.set` returns 403, check the channel's
  custom-thumbnail eligibility in Studio (verification/advanced features,
  strikes) before debugging code.
- After setting, verify `contentDetails.hasCustomThumbnail == true`
  (owner-visible) via `videos.list`, and eyeball it in Studio.

## 3. Captions (`captions.insert`, 400 units — the expensive one)

Only if you choose the broad scope (Stage 2, doc 02). For the long-form
video, uploading the existing `captions.srt`:

```python
youtube.captions().insert(
    part="snippet",
    body={"snippet": {
        "videoId": video_id,
        "language": "en",
        "name": "English",
        "isDraft": False,
    }},
    media_body=MediaFileUpload("captions.srt", resumable=True),
).execute()
```

- Required snippet fields: `videoId`, `language`, `name`. Max file 100 MB.
- `409 captionExists`: a track with same language+name already exists —
  delete the old track (`captions.delete`, 50 units) or rename; don't
  blind-retry.
- Learning tip: test `isDraft: true` on a private test video first.
- Budget reality: one caption upload costs as much as **8 thumbnail sets**
  (400 vs 50 units). At CoderAnimeMe pace (≤ a few videos/day) it's still
  trivial against the 10,000-unit pool — but it's the first line item to
  notice in doc 06's budget.
- Scope: requires `youtube.force-ssl` (or partner). `youtube.upload`
  token cannot do this. (Shorts carry burned-in captions in our workflow,
  so captions upload is long-form only, if at all.)

## 4. Playlist add (`playlistItems.insert`, 50 units)

Optional Stage-2 step (needs `youtube.force-ssl`):

```json
{
  "snippet": {
    "playlistId": "<PLAYLIST_ID>",
    "resourceId": { "kind": "youtube#video", "videoId": "<VIDEO_ID>" }
  }
}
```

Discover your playlist IDs once with `playlists.list?mine=true&part=snippet`
(1 unit) and store the chosen ID in the publish config — don't re-list on
every run. Duplicates in a playlist are allowed by the API.

## 5. Publish / schedule / fix metadata (`videos.update`, 50 units)

⚠️ **The trap:** `videos.update` **replaces every mutable field in the
parts you send**. Omit `snippet.description` while sending `part=snippet`
and the description is *cleared*. Omitted status fields reset too
(e.g. `embeddable`/`publicStatsViewable` → false, `license` → youtube),
*except* a preserved set which survives omission: `privacyStatus`,
`selfDeclaredMadeForKids`, `containsSyntheticMedia`, `snippet.defaultLanguage`,
`recordingDetails.recordingDate`. (`publishAt` is **not** preserved.)

Safe pattern, always:

1. `videos.list?part=snippet,status&id=...` — read the current resource.
2. Mutate only the fields you mean to change.
3. Send the complete parts back.

Uses:

- **Publish now:** set `status.privacyStatus="public"` on the whole status
  object (and drop any `publishAt`). Never-published private drafts only.
- **Schedule:** `privacyStatus="private"` **must** be resent together with
  the future `publishAt` — even if already private. Never-published only;
  a once-public video can never be re-scheduled.
- **Fix the AI-disclosure flag:** see box below.
- Requires `youtube.force-ssl` scope (not `youtube.upload`).

### ⚠️ `containsSyntheticMedia` — set at insert, verify in Studio

- Set it in the `videos.insert` body from the creator's recorded decision.
- The write response echoes it; `videos.list` **never returns it**. Save
  the insert/update response in your publish-result record as proof of
  what you sent.
- Community reports (Nov 2026) conflict: one creator found the Studio
  "Altered content" flag stayed off for Shorts despite `true` at insert,
  and fixed it with a follow-up `videos.update` (`part=status`, resending
  *all* status fields — `privacyStatus`, `selfDeclaredMadeForKids`,
  `embeddable`, `license`, `containsSyntheticMedia` — ideally waiting/
  retrying through transient `409 ABORTED`/5xx right after upload);
  another tool's private-upload tests saw Studio correctly show Yes/No
  from the insert value. **Conclusion for CoderAnimeMe: send at insert,
  then check Studio → Details → Altered content every time.** If wrong,
  either toggle it in Studio (zero extra scope/quota — simplest) or fix via
  `videos.update` if you hold the broad scope.

## 6. End-to-end sequence (long-form example)

```
1. videos.insert (private, publishAt only if scheduled, disclosure set)
2. poll processingDetails until succeeded        (~1 unit × N polls)
3. thumbnails.set (final thumbnail, 1280×720)        (50)
4. captions.insert captions.srt  [Stage 2 only]  (400)
5. playlistItems.insert          [Stage 2 only]  (50)
6. verify in Studio: playback, thumbnail, disclosure, captions, audience
7. publish: scheduled (automatic) OR videos.update private→public (50)
8. record videoId/URL → Phase 7 website JSON handoff (doc 07)
```

Shorts follow the same spine with portrait specifics — doc 05.

---

**Next:** [05-shorts-specifics-and-manual-steps.md](05-shorts-specifics-and-manual-steps.md).
