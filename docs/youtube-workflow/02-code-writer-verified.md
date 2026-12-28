# ✅ Code-writer (CodeType Studio) — verification, 26 Dec 2026

You said *"Code-writer is completely fixed, you can check"* — Arena checked.
**Verdict: fixed and live.** Evidence below, so this claim is auditable, not trusted blindly.

## Live checks performed

| Check | Result |
|---|---|
| Repo | [`pabitra27706-oss/Code-writer`](https://github.com/pabitra27706-oss/Code-writer) — "Help to animate code writing." |
| Default branch | `main` · Last push **2026-12-26 13:49 UTC** (today) |
| GitHub Pages | Status **`built`**, source `main:/`, HTTPS enforced, public |
| Live app | https://pabitra27706-oss.github.io/Code-writer/ — fetched successfully; full UI renders (Code pane, Language, 8 themes, Font Size "+ recording", Speed 1–200 chars/sec, Humanized/Typos/Sound/Minimap, Ratio/Quality/Format, End Buffer, Watermark, REC overlay, "Recording Complete!" flow) |
| Open issues | **0** open issues (`gh issue list`) |
| Open PRs | **0** open PRs (latest PR #2 merged today) |
| Languages | JavaScript 207 KB · CSS 53 KB · HTML 40 KB — zero dependencies |

## Fixes landed today (26 Dec 2026, from `main`)

1. `13:15` — Fix recording font size + typing sound, VS Code clone UI, more sizes/ratios
2. `13:26` — Fix typing speed accuracy: deadline scheduler + batched rendering
3. `13:32` — Round 4 audit: fix code persistence, emoji/tab parsing, share-link order + PNG export
4. `13:45` — Fix recording speed lurch: deadline scheduler wait, skip hidden DOM renders, cache backgrounds
5. `13:49` — Merge PR #2 (`arena/6d6d6f24-code-writer`)

Why these matter for *our* videos: (1)+(4) mean the recorded MP4 now types at
the **exact chars/sec you set** (no mid-video lurch) and the font size in the
recording matches the preview — the two bugs that would have ruined a
voice-synced edit. (3) means your code/settings survive a reload mid-session.

## CoderAnimeMe preset (typing versions only — see `05-presets-and-specs.md`)

> Note (28 Dec 2026): typing recordings are no longer requested — finals are output-only by default. This preset applies only if a typing version is explicitly requested.

| Setting | Shorts (default) | Long-form |
|---|---|---|
| Ratio | **9:16** | 16:9 |
| Quality / Format | **1080p · MP4 (H.264)** | 1080p (2K optional) · MP4 |
| Speed | Calculated: `chars ÷ target typing seconds` (usually 45–80 cps) | 40–60 cps |
| Humanize | ON | ON |
| Typos | ON (≤ a few) — charming; OFF if code must stay clean for teaching | OFF |
| Sound | ON only if no voiceover track will cover it; else OFF (voice is cleaner) | OFF |
| Font size | Large / X-Large (phone readability) | Large |
| Theme | Tokyo Night (matches channel pink/cyan on dark) | Tokyo Night |
| End buffer | 2 s | 2 s |
| Watermark | `@coderanimeme` bottom-right, ~50 % opacity | same |
| Shortcuts | `Space` play · `R` record · `F` fullscreen · `Ctrl+S` download | same |

**Rule:** record the **output demo on your device** (browser/Python) as the
hero clip, and CodeType only for the *typing* clip — exactly like Video-003.
Never screen-record CodeType through a second recorder; use its own
**Record → MP4** (that is what the fixes above repaired).

## Service-worker note for future Code-writer deploys

The repo's own README warns: bump `CACHE_VERSION` in `sw.js` per deploy,
otherwise returning visitors may see the old cached app. Not a bug today —
just a remember-before-next-fix note.
