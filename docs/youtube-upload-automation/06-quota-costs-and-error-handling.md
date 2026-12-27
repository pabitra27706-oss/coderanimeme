# 06 — Quota, costs & error handling (2026 rules)

> Goal: never be surprised by a limit again. These are the *current* rules —
> ignore old blog posts saying "an upload costs 1,600 units / 6 per day"
> (true before Dec 2025, not anymore).

## 1. The buckets (per Google Cloud project, per day)

Every project that enables the YouTube Data API v3 gets, by default:

| Bucket | Default/day | Cost per call | Charged on |
|---|---|---|---|
| **Video Uploads** (`videos.insert`) | **100 calls** | 1 call | uploads only |
| **Search** (`search.list`) | 100 calls | 1 per page | search only (unused here) |
| **Everything else** (shared pool) | **10,000 units** | per table below | thumbnails, updates, captions, polls… |

- Resets at **midnight Pacific Time** (07:00 UTC in US daylight time →
  ~12:30 IST; 08:00 UTC in standard time → ~13:30 IST). Not rolling 24 h.
- Quota is per **project**, not per channel/account/user. Your one
  dedicated project (doc 01) owns this bucket.
- **Every request costs ≥1 unit, including invalid ones.** A retry loop
  firing malformed requests burns the day.
- More quota = YouTube API compliance audit + Audit/Quota Extension Form
  (no published turnaround; apply early if ever needed). **One API project
  per client** — splitting projects to multiply quota violates the Terms.
  At CoderAnimeMe pace this is academic: you're using ~2% of the buckets.

## 2. Cost table (methods this project will use)

| Method | Cost | Bucket | Notes |
|---|---|---|---|
| `videos.insert` | 1 call | Uploads (100/day) | per video file |
| `videos.list` (processing poll, verify) | 1 | shared | poll every 30–60 s, not per-second |
| `channels.list?mine=true` | 1 | shared | one-time identity check |
| `playlists.list?mine=true` | 1 | shared | discover playlist IDs once |
| `thumbnails.set` | 50 | shared | per video |
| `videos.update` | 50 | shared | publish/fix/schedule — only with broad scope |
| `playlistItems.insert` | 50 | shared | Stage 2 only |
| `captions.insert` | **400** | shared | Stage 2 only; the pricey one |
| `captions.update` / `captions.delete` | 450 / 50 | shared | repairs only |

## 3. Budget maths — one CoderAnimeMe pair (long + Short)

Shared-pool units (uploads themselves sit in their own bucket: 2 of 100):

| Step | Units |
|---|---|
| Processing polls (≈6 polls/video short, ≈10 long) | ~16 |
| `thumbnails.set` × 2 | 100 |
| Publish via `videos.update` × 2 *(or 0 if scheduled at insert)* | 0–100 |
| `captions.insert` (long only, Stage 2) | 400 |
| `playlistItems.insert` × 2 (Stage 2) | 100 |
| **Total** | **~220–720 of 10,000** |

Even the maximal Stage-2 pair is <8% of a day's pool, and you publish
~2 videos/day. Conclusion: **default quota is plenty; spend no time on
quota extensions.** The binding constraint you'll actually hit first is
YouTube's separate per-channel daily upload limit (`uploadLimitExceeded`)
if you ever tried bulk-uploading many files in one day — don't.

## 4. Error table — read `error.errors[0].reason`, not just the HTTP code

| Reason / signal | HTTP | Meaning | Action |
|---|---|---|---|
| `quotaExceeded` | 403 | A project bucket is empty for today | **Stop** calling that bucket until midnight PT. Log which bucket; do not hot-retry |
| `uploadLimitExceeded` | 400 | Channel hit YouTube's own daily upload cap (separate from project quota) | Stop uploads for this channel today; publish the rest tomorrow. Retrying wastes upload-bucket calls |
| `rateLimitExceeded` / `uploadRateLimitExceeded` | 400/403 | Too-fast (incl. too many thumbnails in 24 h) | Slow down, exponential backoff, resume later |
| `invalidTitle`, `invalidTags`, `invalidVideoMetadata`, `invalidPublishAt` | 400 | Bad input (title >100 chars or `< >`, past/malformed schedule, bad category…) | Fix the config; never retry unchanged. Dry-run validation (doc 03 §4) prevents these |
| `invalid_grant` (OAuth) | 400 | Refresh token expired/revoked (Testing 7-day, mass revocation, >100 tokens minted…) | Re-run consent (doc 02 §4); Personal mode removes the weekly case |
| `insufficientPermissions` / scope errors | 403 | Token scope doesn't cover the method (e.g. `videos.update` with upload-only token) | Re-consent with the right scope set (doc 02) — deliberate, not automatic |
| `forbiddenPrivacySetting` | 403 | Updating status of forced-private/members video without resending current `privacyStatus` | Read current resource, resend its privacy value (doc 04 pattern) |
| `captionExists` | 409 | Same language+name caption track already on video | Delete old track or rename; don't re-insert blindly |
| `409 ABORTED` / 5xx right after upload | 409/5xx | Transient while YouTube settles a fresh video (seen on immediate follow-up updates) | Backoff-retry the *update*, a few times |
| `413 uploadTooLarge`, `400 invalidImage` | 413/400 | Thumbnail >50 MiB / wrong format | Re-export the thumbnail (JPEG/PNG, sane size) |
| processing `failed` | — | `transcodeFailed` etc. (doc 04 §1) | Check the export file; re-export & re-upload as a *new* private draft |

General retry philosophy (from Google's official sample): backoff-retry
only transient 5xx/network errors with a cap; treat all 4xx as "fix input
or fix consent, then come back". Every retry is a quota-spending call.

## 5. Where to watch usage

Cloud Console → **APIs & Services → YouTube Data API v3 → Quotas** (or
IAM & Admin → Quotas filtered to the API): today's usage per bucket/method.
Glance monthly; if the shared pool ever trends up (it won't at current
pace), the table above tells you the culprit is captions or updates.

---

**Next:** [07-coderanimeme-integration-plan.md](07-coderanimeme-integration-plan.md) —
wiring this into Gate 3 / Phase 6 / Phase 7.
