# 01 — Google Cloud project setup (one-time)

> Goal: a **new, dedicated** Google Cloud project named for this one job,
> with the YouTube Data API v3 enabled and a **Desktop app** OAuth client —
> ideally in Google's new **Personal mode**, created by the same Google
> Account that owns/manages the CoderAnimeMe channel.

Everything here is free. You do this once, in a browser, on a computer.
No code yet.

---

## 0. Before you start — which Google Account?

- Use the **exact Google Account that manages the CoderAnimeMe channel**
  (owner of the channel, or an account with channel access if it's a
  Brand Account). Personal mode can *only* ever be authorized by the single
  account that created the app — signing in with any other account gives
  `client_user_mismatch`.
- Turn on **2-Step Verification** for that account if it isn't on. The token
  this setup produces can upload to your channel; treat the account like gold.

## 1. Create the project (Personal mode, recommended path)

Google's quickest route for a solo creator is the
[Personal mode onboarding page](https://console.cloud.google.com/auth/overview/personal):

1. Open <https://console.cloud.google.com/auth/overview/personal> while
   signed in as the channel-managing account.
2. If you have no Personal mode project yet, continuing creates one
   automatically (default name `personal-mode-app` — you can rename the
   display name later in project settings; the immutable project ID stays).
   Pick a clear name if offered, e.g. `coderanimeme-uploader`.
   If you already have one, select it or choose **Create a new project**.
3. **Application type: `Desktop app`** — this is for tools/scripts running
   on your own computer. (Not "Web application": that needs fixed redirect
   URIs and is for websites.)
4. Optional checkbox *"Use this client for an AI-powered agent"* — leave
   unchecked for a normal personal script; tick only if you later connect
   an AI agent tool that asks for it.
5. Accept the Terms of Service → **Continue**.
6. In the **OAuth client created** dialog, **Download JSON** immediately.
   The full client secret is shown/downloadable only at creation; afterwards
   the console shows only the last few characters.

> ⚠️ **Personal mode is a one-way door.** Once a project is Personal it
> cannot be changed to External/Internal, and an existing External project
> cannot be switched to Personal. That's fine for a solo channel — if you
> ever want to share the app with others, you'd create a *second* project
> for that. More on the trade-off in [02-oauth-scopes-and-tokens.md](02-oauth-scopes-and-tokens.md).

### Fallback: classic External setup (if Personal onboarding isn't offered)

1. [Google Cloud Console](https://console.cloud.google.com/) → project picker
   → **New Project** → name it `coderanimeme-uploader` → Create. (No billing
   needed for the YouTube API.)
2. **APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.
3. **Google Auth Platform → Get started** (or the older *OAuth consent
   screen*):
   - App name: `CoderAnimeMe Uploader`; User support email: your email
   - **Audience: External** (Internal is only for Google Workspace orgs)
   - Contact information: your email → agree to the User Data Policy → Create
4. **Audience → Test users → Add users** → add your channel account's email.
   Without this, your own sign-in is blocked with `access_denied`.
   (External apps start in **Testing** status — the 7-day token expiry
   problem described in doc 02. Publishing to Production later removes it
   but may require the extra branding/verification steps in doc 02.)
5. **Data Access → Add or Remove Scopes** → under *Manually add scopes*
   paste the full scope URL you decided on (start with
   `https://www.googleapis.com/auth/youtube.upload`, see doc 02) →
   **Add to Table → Update → Save**.
6. **Clients → Create Client** → type **Desktop app** → Create →
   **Download JSON**.

## 2. Enable the YouTube Data API v3 in the project

Personal-mode onboarding sometimes auto-enables APIs passed by a linking
tool; for a manual setup, enable it yourself:

1. In the same project: **APIs & Services → Library**
2. Search **YouTube Data API v3** → click its card → **Enable**
3. Confirm on the **APIs & Services → Enabled APIs** page that
   *YouTube Data API v3* is listed.

You do **not** need an API key for uploads (keys are only for reading public
data). Don't create one for this project unless a future read-only feature
needs it.

## 3. Save the credentials file — safely

The downloaded file looks like `client_secret_<random>.json` and contains
`client_id` + `client_secret`. Rename it to:

```
client_secrets.json
```

and store it **outside this Git repo**, e.g.:

- Windows: `C:\Users\<you>\.coderanimeme-youtube\client_secrets.json`
- macOS/Linux: `~/.coderanimeme-youtube/client_secrets.json`

Later, `token.json` (created at first consent) lives beside it. Both files
are passwords: keep them off GitHub, off shared Drive folders, and only on
your own computer. This repo's `.gitignore` already blocks
`client_secrets.json`, `client_secret*.json`, `token.json`, and `.env`
anywhere in the tree as a second line of defence.

Quick self-checks any time (from the repo root, nothing should print):

```bash
git status --porcelain | grep -iE 'secret|token|\.env'   # expect: no output
git check-ignore -v client_secrets.json token.json .env # expect: .gitignore lines
```

## 4. Check your quota page (know where it lives)

**APIs & Services → YouTube Data API v3 → Quotas & system limits** (or the
Cloud Console Quotas page filtered to this API). You'll see separate rows
for the Video Uploads bucket, the Search bucket, and the shared units pool
with today's usage — details and costs in
[06-quota-costs-and-error-handling.md](06-quota-costs-and-error-handling.md).
Default reset: midnight Pacific Time.

## 5. (Later, optional) Rename / tidy

- Project display name and app name can be edited in project settings /
  Branding. The **project ID** (the slug Google assigns) cannot change —
  that's fine, nothing in code should depend on typing it by hand.
- Keep exactly **one** project for this client (see rule in README).

---

**Next:** [02-oauth-scopes-and-tokens.md](02-oauth-scopes-and-tokens.md) —
choosing scopes *before* first consent, the browser sign-in flow, and how
refresh tokens live/die.
