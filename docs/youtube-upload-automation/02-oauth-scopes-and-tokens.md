# 02 — OAuth scopes & tokens (decide scopes BEFORE first login)

> Goal: understand (a) which permission scopes exist and which API methods
> each unlocks, (b) the one-time browser consent flow on your PC, and
> (c) how the resulting `token.json` refresh token behaves over time.

## 1. The scope table — the most important decision in this project

A **scope** is a permission bundle you grant when you sign in. The script
then holds a token carrying exactly those scopes. **You cannot quietly add
a scope later**: a new scope set means a new consent round (full sign-in
again) and a new saved token. So pick the starting set wisely.

| Scope | Plain meaning | Unlocks (for us) |
|---|---|---|
| `https://www.googleapis.com/auth/youtube.upload` | Manage your YouTube videos (upload-focused) | `videos.insert` ✅ · `thumbnails.set` ✅ · `videos.update` ❌ · `captions.insert` ❌ · `playlistItems.insert` ❌ |
| `https://www.googleapis.com/auth/youtube.force-ssl` | See, edit and permanently delete videos, comments, captions (broad!) | Everything above **plus** `videos.update` ✅ · `captions.insert` ✅ · `playlistItems.insert` ✅ |
| `https://www.googleapis.com/auth/youtube` | Manage your YouTube account (broad) | All of the above, plus channel/account management |
| `https://www.googleapis.com/auth/youtube.readonly` | View your YouTube account | Read-only `*.list` calls (channel info, checking videos) |

Method facts verified against Google's reference pages (Dec 2026):

- **`videos.insert`** accepts `youtube`, `youtubepartner`,
  `youtube.force-ssl`, **or** `youtube.upload`.
- **`thumbnails.set`** accepts the same four, including `youtube.upload`.
- **`channels.list?mine=true`** and **`videos.list`** require `youtube.readonly`
  or a broader scope; **`youtube.upload` alone is not sufficient** for channel
  identity checks or processing-status/thumbnail verification polls.
- **`videos.update`** accepts only `youtube`, `youtubepartner`,
  `youtube.force-ssl` — **not** `youtube.upload`.
- **`captions.insert`** accepts only `youtube.force-ssl` / `youtubepartner`.
- **`playlistItems.insert`** accepts `youtube` / `youtubepartner` /
  `youtube.force-ssl` — **not** `youtube.upload`.

### Recommended staging for CoderAnimeMe

- **Stage 1 (learning): `youtube.upload` + `youtube.readonly`.** Everything is
  decided at insert time: title/description/tags/category, `privacyStatus` (use
  `private` + optional `publishAt` scheduling), `containsSyntheticMedia`, then
  the thumbnail after processing. The read scope permits the channel identity
  check and processing/thumbnail verification polls. No `videos.update` is
  needed. This avoids the broader edit/delete token while keeping the planned
  checks possible.
- **Stage 2 (optional, deliberate): add `youtube.force-ssl`** — only when
  you actually want API captions upload, playlist adds, or API-side
  publish/fix (`videos.update`). This is a conscious re-consent with a
  broader token: it can *delete* videos. Re-run consent, save the new
  token, store it with the same care.

> Publishing path depends on this choice: with Stage-1 scopes, the script either
> schedules at upload (`private` + `publishAt`) or hands a private draft to you
> to publish in Studio. With `youtube.force-ssl` it can also flip `private →
> public` itself via `videos.update` — see the traps in
> [04](04-processing-thumbnail-captions-playlist-publish.md).
>
> **Implemented reality (28 Dec 2026, `tools/youtube/auth.py`):** the pipeline
> accepts a saved token whose scopes **cover** the required set (superset
> allowed), so the single deliberately-consented Stage-2 token serves
> upload-only runs too — one secrets folder, no re-login between modes.
> Tokens missing a required scope still refuse before any quota is spent.
> Re-login is needed only if Google expires/revokes the refresh token
> (personal-mode apps have no 7-day expiry — see §2/§4), the token file is
> deleted, or a broader scope set is requested for the first time.

## 2. Personal vs External/Testing vs Production — token lifetime

| Mode | Who can sign in | Verification needed | Refresh-token lifetime |
|---|---|---|---|
| **Personal** (recommended here) | Only the one Google Account that created the app | None; no unverified-app screen; no user cap | **No 7-day expiry** |
| External + **Testing** | Only listed test users (≤100) | None during testing (warning screen shown) | **Expires 7 days after consent** for non-basic scopes — the classic weekly `invalid_grant` trap |
| External + **In production** | Any Google Account | Sensitive/restricted scopes need Google verification before strangers can use it without warnings (≤100-user cap applies while unverified) | Long-lived (subject to §4) |

Personal mode fits CoderAnimeMe perfectly: one creator, one channel, one
computer. Its limits: the signing account is fixed forever, it can't be
switched to External later (create a separate project if you ever share an
app), and if the channel is a Brand Account, the creator account must be
one that manages that Brand Account (the consent flow lets you pick the
channel).

## 3. The one-time consent flow (Desktop app, on your PC)

Using Google's Python libraries (`google-auth-oauthlib`):

1. Script loads `client_secrets.json` and builds an
   `InstalledAppFlow` with your chosen scope list.
2. `flow.run_local_server(port=0)` opens your browser at Google's consent
   screen and listens on an ephemeral `localhost` port for the redirect.
3. You sign in as the **channel-managing account**, review the exact scopes
   (read them! this is your security checkpoint), pick the channel if
   asked, and approve.
4. Google redirects the browser code back to the local script, which
   exchanges it for an **access token** (valid ~1 hour) + a **refresh token**
   (long-lived), and writes both to `token.json` next to `client_secrets.json`.
5. Every later run: load `token.json`, silently use the access token, and
   refresh it via the refresh token when expired. No browser needed.

For a phone running Termux, use `tools.youtube.auth --phone --consent-only`.
That mode prints a consent URL and asks for the full loopback redirect URL to be
pasted into a hidden prompt when Android Browser cannot reach Termux's local
server. It saves the token without calling `channels.list`; run the identity
check separately only when that read request is wanted.

Notes & traps:

- The **authorization code** in the redirect (`4/0A...`) is single-use and
  expires in minutes — it's *not* the credential. The refresh token
  (`1//...` in `token.json`) is.
- If you switch Publishing status (Testing → Production) *after* consenting,
  old refresh tokens keep their old behaviour — re-consent and save a fresh
  token after any mode change. (Personal mode sidesteps this entirely.)
- Repeated consent rounds create many refresh tokens for the same client;
  minting more than ~100 for one account+client can silently invalidate the
  oldest. Don't loop the login in tests — reuse `token.json`.
- Brand Account channels: make sure the account you consent with manages
  the Brand Account, and confirm the *channel picker* shows CoderAnimeMe.

## 4. How refresh tokens die (in every mode)

Handle `invalid_grant` ("expired or revoked") as a normal, recoverable
event — the script should stop, print "please re-run login", and exit
cleanly rather than crash-looping (remember: even failed calls cost quota).

Causes: you revoked the app in your Google Account permissions; password
change/session revocation on some flows; token unused for ~6 months;
account-level revocation; Testing-mode 7-day expiry (External only);
minting >100 refresh tokens for the same client/account.

Recovery is always the same: re-run the consent flow (§3), save the new
`token.json`. In Personal mode there's no verification queue to wait in.

## 5. Security posture for the token files

- `client_secrets.json` + `token.json` = full upload access to the channel
  within the granted scopes. Same care as a password; arguably more, since
  nobody types it anywhere (no login alerts).
- Keep both **outside** the Git repo (see doc 01 §3), never in a shared
  Drive folder, never pasted into chat/issues.
- If a token might have leaked: revoke the app at
  <https://myaccount.google.com/permissions>, delete `token.json`,
  re-consent; and rotate the client secret in the Cloud Console
  (Clients → your client → Add secret, then delete the old one once the new
  token works).
- This repo's `.gitignore` blocks `client_secrets.json`, `client_secret*.json`,
  `token.json`, `.env` — verify with `git check-ignore -v` before first commit
  of any uploader code (checklist in doc 08).

---

**Next:** [03-upload-flow-resumable.md](03-upload-flow-resumable.md) —
building the `videos.insert` request and surviving flaky networks.
