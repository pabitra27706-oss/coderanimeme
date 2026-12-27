# 05 — Shorts specifics & the steps that stay manual

> Goal: know exactly what changes (and what doesn't) when the same
> automation uploads a Short instead of a long-form video — and which
> 2 taps per Short will always remain yours in YouTube Studio.

## 1. There is no Shorts API

A Short uploads with the **same `videos.insert` call** as any other video.
YouTube's servers classify it as a Short from the file/metadata (vertical
9:16, within Shorts duration limits — CoderAnimeMe Shorts are ~28–42 s,
well inside) and the `#shorts` marker in the title/description. Keep the
existing channel specs: 1080×1920, loop ending = first frame, burned
captions, voiceover (docs/youtube-workflow/05-presets-and-specs.md).

Metadata deltas vs long-form:

| Field | Long-form | Short |
|---|---|---|
| Title | full tutorial title | short hook title + `#shorts` (existing template) |
| Description | chapters + full code + links | 2–3 lines, hashtags, pointer to long video — note: URLs in Shorts descriptions are **not clickable** |
| `categoryId` | `"27"` Education | `"27"` (same explicit config choice) |
| `privacyStatus` / `publishAt` / `containsSyntheticMedia` | same rules (doc 03) | same rules |
| Custom thumbnail | 1280×720 landscape candidate | portrait cover — **only after processing `succeeded`** (below) |
| Captions file | optional SRT upload (Stage 2) | none — captions are burned in by the edit |

## 2. Short custom thumbnails — timing is everything

- `thumbnails.set` supports Shorts (added Nov 2026; thumbnails resource
  gained a `shortsAspectRatio` property), **but only once processing has
  finished** (`processingStatus == "succeeded"`). Calling it while still
  processing can return success yet silently not apply.
- Workflow rule: poll processing (doc 04 §1) → *then* `thumbnails.set`
  with the portrait poster (e.g. Video-007's `love-poster-portrait.png` /
  future chosen cover), → verify in Studio on desktop **and** phone preview.
- If the portrait crop looks wrong in the Shorts feed, fix the export
  (the API resizes to fit without cropping; bars may appear) — re-export,
  don't fight the API.
- A thumbnail failure must never fail the upload: log a warning, keep the
  auto-generated frame, and let the creator fix it in Studio if wanted.

## 3. MANUAL STEP (per Short, ~30 seconds): set the Related video

The YouTube Data API has **no field** for a Short's "Related video" — not
at insert, not at update. Verified against the current `videos` resource
and changelog (Dec 2026). It is also the *only clickable route* from a
Short back to the long video (description/comment URLs aren't clickable).

Exact manual clicks (after the long video is public or unlisted):

1. YouTube Studio → **Content** → open the Short's edit page
   (direct pattern: `https://studio.youtube.com/video/<SHORT_ID>/edit`)
2. Find **Related video** → choose the matching long-form video
3. **Save**

Implications for automation design:

- Publish order stays: **long first** (public/unlisted), then the Short.
- The script's job is to *remind with the link*: after uploading the Short
  it should print `Set related video: https://studio.youtube.com/video/<SHORT_ID>/edit`
  and save the long video's ID in the publish-result for reference.
- Requires the channel to have the advanced features YouTube asks for to
  use this Studio option; do it while the Short edit page is open anyway
  for the disclosure/thumbnail check.

## 4. MANUAL STEP: pinned comment

The comments API has no "pin" method — pinning stays manual (Studio/apps:
comment → ⋮ → Pin). The script can *post* the pinned-comment text via
`comments.insert` if you hold the broad scope (50 units), but you'd still
pin it by hand; simpler to keep both manual, as today. The comment texts
already live in each upload package.

## 5. Everything else is identical

Quota buckets/costs, error reasons, privacy/scheduling/`publishAt` rules,
and the `containsSyntheticMedia` send-at-insert + verify-in-Studio rule all
apply to Shorts exactly as in docs 03/04/06. The one Short-flavoured
caution from the field reports: re-verify the Altered-content flag in
Studio especially for Shorts (see doc 04 §5).

---

**Next:** [06-quota-costs-and-error-handling.md](06-quota-costs-and-error-handling.md).
