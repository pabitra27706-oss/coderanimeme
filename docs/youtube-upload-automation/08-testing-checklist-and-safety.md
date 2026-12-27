# 08 — Testing checklist & safety (private-first, always)

> Goal: prove every automation feature on throwaway **private** test
> uploads before the first real Gate-3 video touches the API — and keep
> channel credentials leak-proof at every commit.

## 1. Secret safety — before EVERY commit that touches uploader code

Run from the repo root; every check must pass:

```bash
git status --porcelain                       # no client_secrets.json / token.json / .env staged or untracked-listed as files to add
git diff --cached | grep -iE 'client_secret|refresh_token|refreshToken|Bearer '   # expect: no output
git check-ignore -v client_secrets.json token.json .env tools/youtube/.secrets/anything.json
# expect: .gitignore lines matching each path
grep -RIn "refresh_token" assets docs tools --include='*.md' --include='*.json' --include='*.py' | grep -v "docs/youtube-upload-automation"
# expect: no real token values anywhere (docs may show the word, never a value)
```

Rules:

- Secrets live **outside** the repo (`~/.coderanimeme-youtube/`, doc 01 §3).
  The `.gitignore` guards (`client_secrets.json`, `client_secret*.json`,
  `token.json`, `.env`, `tools/youtube/.secrets/`) are a seatbelt, not the
  plan — if a secret ever reaches a commit, treat it as burned: revoke +
  re-consent + rotate the client secret (below), because deleting the line
  later does not remove it from history.
- Never paste `token.json` contents into chat, issues, screenshots, or
  Drive folders. If Arena ever needs to help debug auth, describe the
  *error message*, never the token.
- The script must never print tokens (access or refresh) — log only
  "token loaded / refreshed / expired-relogin-needed".

### If a secret leaks (revoke & rotate drill)

1. <https://myaccount.google.com/permissions> → revoke the app.
2. Delete local `token.json`.
3. Cloud Console → APIs & Services → Credentials → your Desktop client →
   **Add secret** → update local `client_secrets.json` → delete old secret
   once the new login works.
4. Re-run the one-time consent (doc 02 §3), confirm a fresh `token.json`,
   run the §1 checks, then resume. In Personal mode no verification queue
   blocks you.

## 2. Private-test ladder (do in order; stop at any failure)

Use a 5–10 s throwaway test clip (e.g. a colour-bars MP4 with a tone) —
never a real draft — until Lesson 6 of doc 09.

- [ ] **T0 — Identity:** script calls `channels.list?mine=true` and prints
      the expected channel title/ID. Wrong channel ⇒ stop, fix consent
      account/Brand Account choice.
- [ ] **T1 — Dry-run:** `--dry-run` on the test config prints the request
      body + quota estimate and makes **zero** API calls (confirm in Cloud
      Console quota page unchanged).
- [ ] **T2 — Private upload:** `privacyStatus:"private"`, test title
      prefixed `API TEST — DELETE`. Upload completes, video ID logged.
      In Studio: video is Private, plays, correct duration/resolution.
- [ ] **T3 — Processing + thumbnail (long):** poll to `succeeded`, then
      `thumbnails.set` a 1280×720 test image; `hasCustomThumbnail` true;
      Studio shows it. (Also deliberately try once *before* processing on a
      second test to see why doc 04 orders matters — optional.)
- [ ] **T4 — Disclosure:** upload with `containsSyntheticMedia:true`;
      Studio → Details shows Altered content = Yes. Repeat `false` on
      another test → shows No. Save both insert responses; confirm
      `videos.list` omits the field (expected).
- [ ] **T5 — Schedule:** private + `publishAt` = now+10 min. Confirm it
      stays private, then (broad scope only) `videos.update` it to public
      early using the read-modify-send-whole-part pattern; confirm title/
      description/tags survived intact. Also confirm a past `publishAt`
      config is **refused by dry-run** (never actually send one).
- [ ] **T6 — Short:** portrait test clip with `#shorts`; poll to
      `succeeded` *then* set portrait thumbnail; phone-preview in Studio;
      confirm Shorts classification (Shorts shelf/URL `/shorts/<id>`).
- [ ] **T7 — Stage 2 only (broad scope):** post + pin-comment reality check
      (pin stays manual), `captions.insert` with `isDraft:true` on the
      *private long test*, verify track in Studio, then delete track;
      `playlistItems.insert` into a test playlist, verify, remove item.
- [ ] **T8 — Failure drills:** kill network mid-upload (resume works);
      corrupt title >100 chars (refused in dry-run, zero quota spent);
      delete `token.json` (script prompts re-login once, cleanly);
      revoke app at Google (script maps `invalid_grant` → "re-login"
      message, no crash loop).
- [ ] **Cleanup:** delete all `API TEST` videos (Studio trash, or
      `videos.delete` with broad scope) so the channel's private list and
      quota history stay tidy. Note test quota spent in the worklog.

Acceptance to proceed to a real video: T0–T6 (and T7 if Stage 2 scope is
installed) all pass, §1 checks clean, and the creator has eyeballed one
private test in Studio on phone + desktop.

## 3. First-real-video gate (in addition to normal Gate 3)

- [ ] Config `gate3Approved:true` set by creator after watching the final
      MP4 end-to-end; disclosure + `madeForKids` values recorded explicitly.
- [ ] `--dry-run` output reviewed in the terminal (title, description file,
      tags, category `27`, thumbnail path, privacy, schedule).
- [ ] Upload runs **private** (or scheduled) even for the real video the
      first time; creator verifies in Studio: playback, chapters from
      description, thumbnail, captions (burned or uploaded), disclosure
      flag, audience = not made-for-kids as intended.
- [ ] Only then publish (scheduled time arrives, or update/manual publish).
- [ ] Short Related-video + pinned comments done manually same session.
- [ ] `publish-result.json` saved; Arena Phase 7 uses it; URLs double-checked
      in a browser before registering in `assets/data/index.json`.

## 4. Ongoing hygiene (monthly, 2 minutes)

- Cloud Console quota page: usage sane, no mystery methods.
- `~/.coderanimeme-youtube/` exists only on the creator's PC; `token.json`
  not synced into any shared folder.
- Re-run §1 git checks on any commit touching `tools/youtube/`.
- Docs re-verification date in SOURCES.md: if quota costs or scope lists
  change, update docs 02/06 before building on them.

---

**Next:** [09-build-plan-and-learning-roadmap.md](09-build-plan-and-learning-roadmap.md).
