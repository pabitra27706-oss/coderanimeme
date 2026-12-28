# 🤖 YouTube Upload Automation — Research & Build Docs

> **What this folder is:** a complete learning/research pack for automating
> CoderAnimeMe uploads with the **official YouTube Data API v3** — how it works,
> how to set it up safely, and how it would slot into the existing
> [../youtube-workflow/](../youtube-workflow/README.md) Gates/Phases.
>
> **Status (27 Dec 2026): OFFLINE UPLOAD + FINISH IMPLEMENTATION.** `tools/youtube/`
> contains the OAuth helper, zero-call validator, private resumable insert, and
> offline-tested processing/thumbnail finisher. The disposable `api-test` private
> upload completed; live finishing, publishing, and website updates remain
> separately gated.
>
> Created: **27 December 2026** · Branch: `arena/6f6a58aa-coderanimeme`

## The one-sentence answer

Yes — upload directly through Google's official **YouTube Data API v3**
(`videos.insert` resumable upload + OAuth 2.0). Never use browser-clicking
bots (Selenium etc. pretending to be you in YouTube Studio): they break
constantly and put the channel at risk.

## Where this fits in the CoderAnimeMe workflow

Today's manual flow is: finals approval (the one stop) → **you upload in Studio by hand**
(Phase 6) → you paste back the URL → Arena updates the website (Phase 7).

The eventual automated flow keeps exactly the same human gates:

```
Finals approval — the one stop (unchanged)
  → publish config JSON (per video, creator-approved values)
  → script uploads PRIVATE with thumbnail + AI disclosure
  → you preview the private video in Studio
  → publish now (API update) OR scheduled at upload (publishAt)
  → script saves video IDs/URLs → Phase 7 website update (unchanged)
```

Automation replaces the *typing into Studio* work. It never replaces your
approval. See [07-coderanimeme-integration-plan.md](07-coderanimeme-integration-plan.md).

## Key decisions found during research (read these first)

| # | Decision | Recommendation for CoderAnimeMe | Why |
|---|---|---|---|
| 1 | Google Cloud project | **New dedicated project**, e.g. `coderanimeme-uploader` | Own quota bucket (100 uploads/day), own credentials, easy to revoke/reset |
| 2 | OAuth audience type | **Personal mode** (new Google option) | Only the creator account that created the app can authorize; no app verification, no unverified-app screen, and **no 7-day refresh-token expiry** that plagues "Testing" mode. One-way choice — see [01](01-google-cloud-project-setup.md) |
| 3 | OAuth scope | **Start with `youtube.upload` + `youtube.readonly`** | Upload/thumbnail plus channel and processing reads. Broader `youtube.force-ssl` is needed later for captions/playlists/`videos.update` publish — decide *before* first consent, because changing scopes means re-consenting. See scope table in [02](02-oauth-scopes-and-tokens.md) |
| 4 | Privacy default | **Always upload `private` first** | If `privacyStatus` is omitted the video defaults to **public** — dangerous. Every wrapper must default to private |
| 5 | AI disclosure | Set `status.containsSyntheticMedia` **at insert**, creator-decided (yes/no), then **verify in Studio** | The field is echoed in write responses but `videos.list` never returns it; community reports say it sometimes doesn't stick on Shorts — Studio check is the truth. See [04](04-processing-thumbnail-captions-playlist-publish.md) |
| 6 | Code location | Future code in this repo under `tools/youtube/`; **secrets outside the repo** | Code can be shared; `client_secrets.json`/`token.json` are passwords. This repo's `.gitignore` now guards them |
| 7 | Shorts "Related video" | **Cannot be automated** — manual in Studio | The API has no field for it. One manual tap per Short remains (exact clicks in [05](05-shorts-specifics-and-manual-steps.md)) |

## Reading order

| File | Covers |
|---|---|
| [01-google-cloud-project-setup.md](01-google-cloud-project-setup.md) | Click-by-click: new Cloud project → Personal mode onboarding → enable YouTube Data API v3 → Desktop OAuth client → download `client_secrets.json` → where secrets live |
| [02-oauth-scopes-and-tokens.md](02-oauth-scopes-and-tokens.md) | Scopes-per-method table, installed-app consent flow, refresh-token lifecycle, `invalid_grant`, Testing (7-day) vs Personal vs Production |
| [03-upload-flow-resumable.md](03-upload-flow-resumable.md) | `videos.insert` metadata mapping (title/description/tags/category/privacy/`publishAt`/`containsSyntheticMedia`), resumable-upload protocol, chunking, retries, official Python sample walkthrough |
| [04-processing-thumbnail-captions-playlist-publish.md](04-processing-thumbnail-captions-playlist-publish.md) | After upload: poll processing → `thumbnails.set` → `captions.insert` (SRT) → `playlistItems.insert` → publish/schedule via `videos.update` (incl. its "omitted fields get cleared" trap) |
| [05-shorts-specifics-and-manual-steps.md](05-shorts-specifics-and-manual-steps.md) | Shorts are just `videos.insert`; Short custom thumbnails only after processing succeeds; the manual Related-video & pinned-comment steps |
| [06-quota-costs-and-error-handling.md](06-quota-costs-and-error-handling.md) | 2026 quota buckets & per-method costs, budget maths for one CoderAnimeMe video pair, error table (`quotaExceeded`, `uploadLimitExceeded`, …) and what to do for each |
| [07-coderanimeme-integration-plan.md](07-coderanimeme-integration-plan.md) | How it plugs into Gate 3/Phase 6/Phase 7: publish-config JSON schema, safety refusals in the future wrapper, publish-result handoff to the website JSON |
| [08-testing-checklist-and-safety.md](08-testing-checklist-and-safety.md) | Private-test-first checklist, secret-safety checks before every commit, verify-in-Studio list, revoke/rotate procedure |
| [09-build-plan-and-learning-roadmap.md](09-build-plan-and-learning-roadmap.md) | Staged lessons 0–8 with acceptance criteria, dependencies, and current/future `tools/youtube/` file tree |
| [examples/video-007-publish-config.example.json](examples/video-007-publish-config.example.json) | Worked example config from the real Video-007 (Love Hearts) pack |
| [SOURCES.md](SOURCES.md) | Every source used, what it proved, and its date — re-check before building |

## Hard rules (from the research, non-negotiable)

1. **One Google Cloud project per API client.** Splitting one app across
   projects to multiply free quota breaks the YouTube API Terms — and is
   unnecessary: the default 100 uploads/day is ~50× your current pace.
2. **Invalid requests still cost quota.** Never retry-loop a malformed
   request; fix the input first.
3. **`videos.update` replaces whole parts.** Omitting a field inside a part
   you send clears/resets it. Always read the current video, edit, send back
   the complete part.
4. **A past `publishAt` publishes immediately.** No error, no warning.
   Validate future timestamps in code.
5. **Deleted-from-Git ≠ gone.** A committed secret lives in history forever.
   Keep secrets out of Git from day one (`.gitignore` guards are already in).
6. **No audit needed at your scale.** Exceeding default quota requires the
   YouTube API compliance audit + quota extension form; unverified projects
   are currently *not* forced to private, so public/unlisted uploads within
   default quota work without one. The audit is a "someday if huge" topic.

## What "done" would look like (future, not built yet)

- Lesson path in [09](09-build-plan-and-learning-roadmap.md) completed stage by stage
- A private test upload verified end-to-end in Studio (processing, thumbnail,
  disclosure, captions, publish toggle)
- Only then: first real Gate-3-approved video uploaded private via the script,
  reviewed by the creator, published, URLs handed to Phase 7

**Built since this doc set was written:** the staged tools in `tools/youtube/`
now include the batch preparer, the Drive download + zero-call validator, and
`pipeline.py` — one strict, resume-safe orchestrator (prepare → validate →
private upload → processing/thumbnail → optional Stage-2 captions →
optional publish/schedule → optional playlist → website handoff files).
Terms are in `tools/youtube/README.md` §"Strict full pipeline". Live
finishing/publishing still require their own explicit authorization flags
and, for publish/captions/playlist, a deliberate Stage-2 re-consent.
