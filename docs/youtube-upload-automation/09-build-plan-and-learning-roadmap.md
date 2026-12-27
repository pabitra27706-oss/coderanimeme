# 09 — Build plan & learning roadmap (staged; auth + dry-run foundation built)

> Goal: turn the research into skill, one safe lesson at a time. Each
> lesson ends with an acceptance check. **Do not skip ahead** — the ordering
> is the safety system (auth → dry-run → private test → real draft).

**Status: Lessons 1–4 are implemented and offline-tested** (auth helper,
zero-call dry-run validator, private resumable insert executor, and the
processing/thumbnail finisher), plus the batch preparation, Drive download +
zero-call validation, and the strict end-to-end `pipeline.py` orchestrator.
The one disposable `api-test` private upload completed live (`d6IF_1HrPJc`,
do not repeat); live finishing/publishing remain separately authorized
stages. Code runs on the creator's computer (see doc 01 for where secrets
live); this repo receives code + docs, never secrets.

## Prerequisites

- Python 3.10+ and `pip` on the creator's computer or in Termux (Google's guide
  requires 3.7+; use a current 3.x). Phone-only can work for recording, Drive
  download, OAuth, and foreground uploads; browser consent and Android process
  suspension may require manual steps, so test on the creator's device.
- A virtual environment per project habit:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   | macOS/Linux: source .venv/bin/activate
pip install --upgrade google-api-python-client google-auth-oauthlib google-auth-httplib2
```

- `client_secrets.json` ready per doc 01 (Personal mode recommended).

## The lessons

### Lesson 0 — Cloud setup *(docs 01–02, browser only)*
Create the dedicated project, enable YouTube Data API v3, Desktop OAuth
client, save `client_secrets.json` outside the repo.
**Accept:** quota page shows defaults (100 uploads / 100 search / 10,000);
`git check-ignore` passes for secret filenames.

### Lesson 1 — Auth hello-world *(scope: `youtube.upload` + `youtube.readonly`)*
Script: load-or-consent (`InstalledAppFlow.run_local_server(port=0)`, or the
`--phone` manual redirect flow on Termux), cache `token.json`, call
`channels.list(part="snippet", mine=True)` only when that read is authorized,
and print channel title + ID. Study Google's official *Upload a Video* sample's
auth half; write your own minimal version.
**Accept:** second run needs no browser (silent refresh); wrong-account
sign-in fails as expected under Personal mode; token file never printed.

### Lesson 2 — Dry-run validator *(zero API calls)*
Script: load a publish-config JSON (doc 07 schema), run every refusal rule
(doc 07 §4), print the exact `videos.insert` body + quota estimate.
**Accept:** crafted bad configs (long title, past `publishAt`, missing
disclosure flag, `public` without `--publish-now`) are all refused with
quota page unchanged.

### Lesson 3 — Private test upload *(the official sample, adapted)*
`upload.py` implements the chunked `MediaFileUpload` loop with bounded
5xx/network retries and no automatic retry before a resumable session URI
exists. Offline fake-service tests cover the refusal and retry paths. The
disposable `api-test` private upload completed as `d6IF_1HrPJc`; do not insert
it again. Checklist T2 (doc 08) still requires Studio visual verification.

### Lesson 4 — Processing + thumbnail
`finish.py` now provides an offline-tested 30–60 s poll loop (1 unit each),
thumbnail validation, `thumbnails.set` only after `succeeded`, and
`hasCustomThumbnail` verification. It has a separate zero-call dry run and
two-flag live guard. **Accept:** offline fake-service tests pass; live T3 still
requires separate authorization and Studio verification for a landscape test
image.

### Lesson 5 — Full metadata, long-form test config
Drive title/description-file/tags/category/disclosure from config (mirror
the Video-007 example shape, test values). Save the insert response.
**Accept:** T4 disclosure Yes/No both verified in Studio; response JSON
hand-inspected (field present in write response, absent in `videos.list`).

### Lesson 6 — Short test
Portrait clip + `#shorts`; thumbnail strictly after `succeeded`.
**Accept:** T6 passes incl. phone preview and `/shorts/` classification.

### Lesson 7 — Stage 2 scopes *(deliberate re-consent)*
Only if wanted: re-consent adding `youtube.force-ssl`, then add
`captions.insert` (draft-first), `playlistItems.insert`, and
`videos.update` publish/fix using read-modify-send-whole-part.
**Accept:** T5 + T7 pass; title/description survive a publish update
byte-for-byte; the broader-token leak drill (doc 08 §1) reviewed.

### Lesson 8 — CoderAnimeMe wrapper + Phase-7 handoff
Single entry point (e.g. `tools/youtube/publish_video.py --config <path>`)
implementing doc 07 §4 refusals, §6 run order, manual-step reminder
printouts (Related video edit URL), and `publish-result.json` output.
Refactor lessons 1–7 into small modules; keep the official-sample-derived
retry loop clearly attributed (Google samples are Apache-2.0 licensed).
**Accept:** doc 08 §3 first-real-video gate executed on a Gate-3-approved
pair; Arena completes Phase 7 from `publish-result.json` alone.

## File tree (current foundation + future stages)

```
tools/youtube/
├─ publish_video.py        # implemented: zero-call dry run + two-flag private execution
├─ auth.py                 # implemented Lesson 1 load-or-consent + identity helper
├─ upload.py               # implemented Lesson 3: resumable private insert + offline tests
├─ finish.py               # implemented Lesson 4 offline processing/thumbnail finisher
├─ config.py               # implemented Lesson 2 validation + refusal rules
├─ prepare_batch.py        # implemented: manifest -> one combined private config (zero-call)
├─ drive_validate.py       # implemented: pinned Drive download + zero-call validation only
├─ pipeline.py             # implemented: strict orchestrator prepare->upload->finish->captions?->publish?->playlist?->site handoff
├─ requirements.txt        # google-api-python-client, google-auth-oauthlib, google-auth-httplib2
└─ README.md               # usage + pointer back to docs/youtube-upload-automation/

~/.coderanimeme-youtube/   # OUTSIDE repo — secrets only
├─ client_secrets.json
└─ token.json
```

Design notes for whoever builds it:

- One retry owner: leave `next_chunk()` transport retries at zero and let
  `upload.py` own the bounded backoff policy.
- All secret paths come from `--secrets-dir` (default
  `~/.coderanimeme-youtube`), never from the config JSON.
- Modules stay small and independently runnable (each lesson's script
  remains usable as a diagnostic).
- No web framework, no database, no scheduler daemon — a CLI the creator
  runs at Gate 3. Scheduling is YouTube's `publishAt`, not cron.

## Explicitly out of scope (for now)

- Uploading without Gate-3 approval, auto-publishing public, or any
  scheduled daemon/cron publishing.
- Related-video setting and comment pinning (impossible via API — doc 05).
- Multiple channels/projects, quota-extension audit paperwork, monetization
  features. Revisit only if the channel's scale changes materially.
- Browser automation of any kind.

## Maintenance

- Re-check SOURCES.md links + quota calculator at each build session;
  update docs 02/06 if Google changes costs/scopes (they changed in
  Dec 2025/Jun 2026 — they will change again).
- Versioned record: note each lesson's completion + test-video cleanup in
  `docs/youtube-workflow/WORKLOG-*.md` per existing habit.

---

**Sources:** [SOURCES.md](SOURCES.md) · **Index:** [README.md](README.md)
