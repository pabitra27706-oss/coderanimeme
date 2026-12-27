# Sources — YouTube upload automation research

> Researched **27 Dec 2026**. Official Google sources are authoritative;
> community/blog sources are flagged and used only for field behaviour
> reports. Re-verify quota costs + scope lists before building (doc 09).

## Official Google sources (primary)

| Source | What it proved | URL |
|---|---|---|
| Upload a Video guide (YouTube Data API) | Python sample: pip packages, Desktop `client_secrets.json`, `InstalledAppFlow` + `youtube.upload` scope, `token.json` caching, sample CLI defaults privacy to `public`, `MediaFileUpload` chunks, backoff on 5xx/network (500/502/503/504) | https://developers.google.com/youtube/data/guides/uploading_a_video |
| Method: `videos.insert` | Media required; max 256 GiB; `video/*` MIME; omitted `privacyStatus` defaults public; scopes incl. `youtube.upload`; quota = dedicated Video Uploads bucket, 1/call, default 100/day | https://developers.google.com/youtube/v3/docs/videos/insert |
| REST Resource: videos | `containsSyntheticMedia` semantics (echoed in write responses, not returned by `videos.list`); title ≤100 chars, no `<>`; processing-status enum values & failure reasons; `hasCustomThumbnail` owner-only | https://developers.google.com/youtube/data/reference/rest/v3/videos |
| Implementation: Videos guide | Poll `videos.list?part=processingDetails` after insert; not watchable until processed | https://developers.google.com/youtube/data/guides/implementation/videos |
| Method: `videos.update` | 50 units; replaces whole parts (omitted mutable fields cleared/reset; preserved-field exceptions); `publishAt` requires `privacyStatus=private`, never-published only; scopes exclude `youtube.upload` | https://developers.google.com/youtube/data/reference/rest/v3/videos/update |
| Method: `thumbnails.set` | Binary upload, JPEG/PNG, 50 MiB max (2 MiB Movies); Shorts: call only after processing succeeded; scopes incl. `youtube.upload` | https://developers.google.com/youtube/v3/docs/thumbnails/set |
| Method: `captions.insert` | 400 units; scopes `youtube.force-ssl`/`youtubepartner` only; required snippet fields; 100 MB max; `409 captionExists` handling | https://developers.google.com/youtube/v3/docs/captions/insert |
| Method: `playlistItems.insert` | 50 units; scopes `youtube`/`youtubepartner`/`youtube.force-ssl`; required `playlistId` + `resourceId` | https://developers.google.com/youtube/v3/docs/playlistItems/insert |
| Method: `videoCategories.list` | Category IDs (incl. Education = 27) via API by region; API-key sufficient | https://developers.google.com/youtube/v3/docs/videoCategories/list |
| Quota Calculator | Default buckets: 100 `videos.insert`, 100 `search.list`, 10,000 shared units/day; reset midnight Pacific; invalid requests still cost ≥1; per-method costs (thumbnails.set 50, captions.insert 400, reads 1…) | https://developers.google.com/youtube/data/determine_quota_cost |
| Quota and Compliance Audits | Audit required only beyond default quota; unverified projects **no longer restricted to private** (default-quota public/unlisted OK) | https://developers.google.com/youtube/data/guides/quota_and_compliance_audits |
| API Revision History | Granular quota buckets (from 1 Jun 2026); upload file max 256 GB; Shorts thumbnails.set support + `shortsAspectRatio` (2026); thumbnail max 2 MB → 50 MB; private-lock reversal (2 Nov 2026); `containsSyntheticMedia` added 30 Oct 2024 | https://developers.google.com/youtube/data/revision_history |
| Manage App Audience (Google Cloud Help) | Personal vs External vs Internal; Testing = ≤100 test users + 7-day token expiry (non-basic scopes); user cap 100 for unverified sensitive scopes | https://support.google.com/cloud/answer/15549945 |
| Get started with Google Auth Platform (Google Cloud Help) | Personal mode: creator-account-only, no verification/screen/user-cap/7-day expiry, one-way selection; onboarding steps; client-secret visibility (once) | https://support.google.com/cloud/answer/15544987 |

## Community / field reports (secondary — behaviour, not policy)

| Source | What it suggested | URL |
|---|---|---|
| Ravy TIL (Nov 2026) | `containsSyntheticMedia:true` at insert sometimes didn't stick for Shorts; follow-up `videos.update` (resend all status fields) fixed it; transient 409 right after upload | https://ravy.pro/til/youtube-api-contains-synthetic-media |
| Postiz issue #2370 (Nov 2026) | Private-upload tests: insert value reflected correctly in Studio both ways; `videos.list` omits the field | https://github.com/gitroomhq/postiz-app/issues/2370 |
| korvath-comic issue #9 (Dec 2026) | Data API cannot set a Short's Related video (no field at insert/update); manual Studio steps; no pin method in comments API | https://github.com/rifletcher/korvath-comic/issues/9 |
| Google OAuth 7-day token write-ups (2026) | Testing-mode `invalid_grant` weekly cycle; publish-app fixes; branding fields needed to publish External apps | https://nitratex.com/articles/oauth-testing-7-day-tokens/ |
| Quota-cost analyses (Dec 2026, cross-checked vs calculator) | Budget examples (captions dominate), error-reason handling, one-project-per-client policy reference | https://developers.google.com/youtube/data/determine_quota_cost (primary figures) |

## Repo-internal sources

| Source | Used for |
|---|---|
| `docs/youtube-workflow/03-step-by-step.md` (Phases 5–7, Gates) | Integration mapping in doc 07 |
| `assets/code/video/video-007/upload-package-descriptions-captions.md`, `edit-notes.md`, `captions.srt` | Example config values (title, tags, chapters, AI-disclosure tick instruction, publish order) |
| `assets/data/videos/video-004.json` | Published-site JSON schema reference for Phase-7 handoff |
| `.gitignore` (updated with this docs set) | Secret-file guards |

## Verification discipline

- Costs/scopes were taken from Google's calculator/reference pages above,
  not from tutorials (several 2026 tutorials still quote the pre-Dec-2025
  "1,600 units per upload" rule).
- Anything labelled "community report" should be re-proven by the private
  tests in doc 08 §2 (esp. the `containsSyntheticMedia` stickiness) before
  relying on it for a real publish.
