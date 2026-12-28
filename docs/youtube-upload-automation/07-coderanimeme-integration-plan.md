# 07 — CoderAnimeMe integration plan (Gate 3 → Phase 6 → Phase 7)

> Goal: when the uploader is eventually built (doc 09), it plugs into the
> existing workflow with **no change to who approves what**. This doc is the
> contract between Arena's upload package, the future script, YouTube, and
> the website JSON.

## 1. Where automation replaces/removes manual work

| Phase (existing workflow) | Today (manual) | With automation |
|---|---|---|
| Phase 5 — upload package | Arena writes title/description/tags MD | Same MD **plus** a machine-readable publish config (below) + plain-text description exports |
| 🚦 Gate 3 | Creator approves the actual MP4 file | Unchanged — creator sets `"gate3Approved": true` in config only after watching the file |
| Phase 6 — publish | Creator types everything into Studio, ticks audience + AI disclosure, uploads thumbnail | Script uploads **private** with all metadata + thumbnail + disclosure; creator previews in Studio, publishes (or it's scheduled), sets Short Related video + pinned comment by hand (doc 05) |
| Phase 7 — website | Creator pastes back URLs; Arena writes `video-XXX.json` + index | Script's `publish-result` JSON supplies `youtubeId`/URL/duration/etc.; Arena creates the site JSON exactly as today |

## 2. Inputs the script consumes (per video pair)

```
assets/code/video/video-007/
├─ Video-007_Long_LoveHearts_1080p.mp4      ← final master (local/Drive path in config)
├─ Video-007S_LoveHearts_1080p.mp4          ← Short master
├─ captions.srt                              ← long-form captions (Stage 2 upload)
├─ upload-package-descriptions-captions.md   ← human source of truth
└─ publish/                                  ← NEW at Phase 5 (future)
   ├─ long-description.txt                   ← exact description text (no Markdown fences)
   ├─ short-description.txt
   ├─ publish-config.json                    ← creator-approved values (schema §3)
   └─ thumbnail-final.jpg                    ← Arena-picked winner, copied to this fixed name
assets/images/videos/video-007/
└─ thumbnail-final.jpg                       ← same file, Phase-7 website location
```

Why plain-text description exports: parsing the upload-package MD's fenced
blocks is brittle. Exporting the exact paste-ready text at Phase 5 keeps one
human-readable source (the MD) and one machine-exact source (the `.txt`),
both produced by Arena and approved together at the finals stop.

Thumbnails: today candidates live at
`assets/images/videos/video-00X/thumbnail-candidate-a/b.jpg`. Arena's
pick gets copied to the fixed name **`thumbnail-final.jpg`** (the name the
published Video-004 site JSON already uses) — the script only ever reads
that one path. For a Short, the portrait cover/poster is exported beside it
(e.g. `short-thumbnail-final.jpg`) at Phase 5.

## 3. Publish config schema (creator-approved values only)

See the worked example:
[examples/video-007-publish-config.example.json](examples/video-007-publish-config.example.json).
Required per video: `id` (e.g. `video-007`), `file`, `title`,
`descriptionFile`, `tags`, `categoryId`, `privacyStatus` (wrapper default
`private`), `publishAt` (`null` or future RFC-3339), `selfDeclaredMadeForKids`,
**`containsSyntheticMedia` (explicit true/false — the creator's Gate-3
answer, never defaulted)**, `thumbnailFile`, `gate3Approved`.
Optional: `captionsFile` (long only, Stage 2), `playlistId` (Stage 2),
`relatedLongVideoId` (Shorts: informational — used for the manual-step
reminder printout, since the API can't set it), `notifySubscribers`.

## 4. Safety refusals the future wrapper must implement

The script refuses (exit non-zero, clear message, **zero API calls** made
for validation failures) when:

1. `gate3Approved` is not `true`.
2. Title empty, >100 chars, or contains `<`/`>`; `categoryId` missing.
3. `containsSyntheticMedia` or `selfDeclaredMadeForKids` is absent/null
   (no silent defaults for honesty/audience choices).
4. `publishAt` present but not strictly in the future, or paired with
   non-`private` privacy.
5. `privacyStatus == "public"` without an explicit `--publish-now` flag.
6. Video/thumbnail/description files missing or empty; thumbnail not
   JPEG/PNG.
7. A `publish-result.json` already exists for this config with a different
   file hash (prevents double-upload of the same pair on accidental re-run;
   re-runs require `--force-new` and still default to private).
8. In a multi-config invocation, a video ID is duplicated across configs or
   two configs resolve to the same `publish-result.json`. Every config is
   preflighted before OAuth or the first API request; use separate package
   folders for separate result files or one combined `videos` config.

`--dry-run` prints the validated request bodies + estimated quota cost and
makes no calls. These refusals are the learning project's core safety
feature — build them in Lesson 2 (doc 09), before any upload code.

## 5. Outputs — publish-result handoff to Phase 7

Script writes `publish/publish-result.json` (no secrets, safe to commit
with the pack if desired):

```json
{
  "video007Long": {
    "videoId": "<id>", "url": "https://www.youtube.com/watch?v=<id>",
    "privacyAtUpload": "private", "publishedAt": "<RFC3339 or null>",
    "containsSyntheticMediaSent": true,
    "processingStatus": "succeeded", "thumbnailApplied": true,
    "captionsUploaded": false
  },
  "video007Short": { "...": "... see example file ..." }
}
```

Arena then creates `assets/data/videos/video-007.json` +
`video-007s.json` using the established schema (see Video-004's JSON:
`id`, `title`, `description`, `longDescription`, `category`, `tags`,
`thumbnail`, `youtubeUrl`, `youtubeId`, `datePublished`, `duration`,
`relatedProject`, `sourceRepo`, `hasLiveLink`, `liveLink`, `folderLink`,
`files[…]`) and registers them in `assets/data/index.json` — Phase 7
unchanged. `duration` comes from the local masters (already in
`edit-notes.md`), `datePublished` from the actual publish moment.

## 6. Run order for a pair (matches current manual order)

1. Upload **long** (private or scheduled) → thumbnail → verify → publish.
2. Upload **Short** (private or scheduled) → thumbnail **after processing**
   → verify → publish.
3. Creator, in Studio (2 minutes): set Short's **Related video** = long;
   post + **pin** comments; confirm Altered-content flag; eyeball phone
   preview.
4. Script prints both Studio edit URLs for step 3.
5. Creator sends confirmation → Arena does Phase 7 from publish-result.

Multiple config files can be uploaded sequentially in one explicitly authorized
command. That batch interface covers only the private insert stage: processing,
thumbnails, captions, publishing/scheduling, Shorts manual steps, and website
updates remain separate stages with their own approvals.

## 7. What does NOT change

- Drive remains the exchange/backup layer; final MP4s may be downloaded
  locally for upload (they're gitignored in this repo by design).
- Voiceover/captions/thumbnail approvals (Gates 1–3) are untouched.
- If the script ever errors: fall back to today's manual Studio upload —
  the upload package already contains everything needed. Automation is a
  convenience layer, never a single point of failure for publishing.

---

**Next:** [08-testing-checklist-and-safety.md](08-testing-checklist-and-safety.md).
