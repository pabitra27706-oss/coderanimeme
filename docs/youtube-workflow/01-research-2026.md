# 🔍 Research 2026 — why this workflow is shaped this way

Researched 26 Dec 2026. Sources are linked so you can verify every claim.
Community-reported numbers are labelled as such (YouTube publishes no official
retention/CTR benchmarks).

## 1. Shorts = discovery, long-form = trust (the "barbell" model)

- The winning 2026 strategy is a **barbell**: Shorts reach cold audiences;
  long-form builds the trust/session time that converts. They are judged by
  *different* ranking systems, so treat them as two funnels, not one. [1](https://blog.eepartnergroup.com/blog/youtube-content-strategy)
- **Atomisation:** one long shoot → 3–5 vertical cutdowns, each with its own
  hook. Steady-state: 1 long-form/week + 3–4 Shorts atomised from it. [1](https://blog.eepartnergroup.com/blog/youtube-content-strategy)
- **Our adaptation:** CoderAnimeMe starts Shorts-first (Video-003 proved the
  format: 28 s, 9:16). When a topic needs explaining, we shoot the long-form
  *first*, then cut Shorts from it — same recording session, double output.

## 2. The hook is everything — and it differs by format

| | Shorts | Long-form |
|---|---|---|
| Decision window | **Frame 1 / first 1–2 s** — swipe or stay. No logo, no intro, no "hey guys". [2](https://1of10.com/blog/youtube-shorts-analytics/) | **15–35 s** hook sweet spot (1,000-video study); under 10 s lacks investment, over 45 s retention collapses. [3](https://increditors.com/youtube-hook-frameworks-2026-data/) |
| Promise | Show motion + payoff immediately; open a loop (unfinished action) so the ending feeds the beginning. [2](https://1of10.com/blog/youtube-shorts-analytics/) | **Proof-first cold open:** show the final result, then rewind to "how". [1](https://blog.eepartnergroup.com/blog/youtube-content-strategy) |
| Title | Barely matters in feed (your "CTR" = viewed-vs-swiped-away). [2](https://1of10.com/blog/youtube-shorts-analytics/) | ≤60 chars, specific outcome + number; thumbnail ≤3–5 words, 1 focal point, high contrast, readable in 2 s on a phone. [4](https://biolinky.co/blog/youtube-long-form-strategy) [5](https://u2l.ai/blog/grow-youtube-channel) |

**Our adaptation:** every CoderAnimeMe video — even 28 s Shorts — *starts on
the finished output* (the glowing card, the flower), cuts to the CodeType
typing, then returns to the output. That is proof-first inside a Short.

## 3. Metrics that actually decide reach

- **Shorts (since 31 Mar 2025 a "view" = play started, no minimum watch):**
  master metrics are *viewed vs swiped away* (community "working" 70–79 %,
  "strong" ≥80 %) and *average % viewed* (≥90 % on <35 s, looping past 100 %
  is the strongest signal <35 s). Cliff at 2 s = hook failed; steady slide =
  pacing; mid-drop = promise not delivered. [2](https://1of10.com/blog/youtube-shorts-analytics/)
- **Long-form:** first-30-s/minute retention, average view duration, session
  contribution, CTR (working 4–10 %; <3 % = fix packaging, not content). [1](https://blog.eepartnergroup.com/blog/youtube-content-strategy) [4](https://biolinky.co/blog/youtube-long-form-strategy)
- **Pattern interrupts every 15–20 s** (cut, zoom, graphic, new angle) +
  burned-in captions (many watch muted) keep retention alive. [1](https://blog.eepartnergroup.com/blog/youtube-content-strategy)

**Our adaptation:** Arena writes the script *before* any recording, timed to
the voiceover clock; the upload package includes a retention guess ("this
moment at 0:07 is the re-hook") so future titles/hooks improve from data.

## 4. Packaging: test, don't guess

- Use YouTube's built-in **Test & Compare** (A/B thumbnails) on important
  uploads; decide only after ~5,000–10,000 impressions per variant. [1](https://blog.eepartnergroup.com/blog/youtube-content-strategy)
- Thumbnail + hook must be designed **together**: if the thumbnail shows a
  before/after, frame 1 must be that "after". [3](https://increditors.com/youtube-hook-frameworks-2026-data/)

## 5. Faceless/code-first production pipelines studied

| Pipeline | Idea we adopted | Idea we deferred |
|---|---|---|
| Remotion automated pipeline (script → TTS per scene → Whisper captions → `<Sequence>` timeline → MP4) [6](https://rendercomp.com/blog/faceless-youtube-videos-remotion-automation/) | **Script-first, voice-clock timeline**: one `short.json`/`brief` is the single source of truth; scenes sized to narration, not the other way round | Full Remotion render — CodeType Studio already renders the typing canvas; add Remotion only if we need scripted motion-graphics scenes |
| `faceless-shorts-kit` (agent + Remotion template) [7](https://github.com/elKazel/faceless-shorts-kit) | **1 human approval** (final files only — steps.md one-stop rule, updated 28 Dec 2026), `AGENTS`-style entry file (= our `skill.md`), one folder per short with all assets | Fish Audio dependency — we use one locked Arena channel voice (`voice-06`, picked once) instead |
| `faceless-video-engine` (daily autonomous pipeline) [8](https://github.com/pedrop-cell/faceless-video-engine) | Research-first (never invent facts), critic-pass rewrite, hook title-card on frame 1, **ffmpeg fallback** so a render never dies | Fully unattended uploading — *you* upload to YouTube (safer, and your channel) |
| "Stop editing manually: Remotion + FFmpeg" [9](https://dev.to/hussaingo/stop-editing-videos-manually-how-i-render-animation-with-remotion-ffmpeg-33m4) | "If I'll do it >3 times, make it a parameter/script" → our ffmpeg recipes + `tools/video/` scripts | — |

## 6. What this means for CoderAnimeMe (decision record)

1. **Shorts-first, proof-first, loop endings** — retention is a swipe economy.
2. **Script + voice clock first** — narration uses the locked channel voice (`voice-06`); CodeType speed (typing versions only) is *calculated* from the script length (formula in `05-presets-and-specs.md`).
3. **One approval stop** — you approve only the final files in Drive (updated 28 Dec 2026; see steps.md).
4. **Real output only** — the demo you record is the hero; AI images may decorate
   a thumbnail background but must never fake the code's result.
5. **One folder per video in Drive + one JSON per video on the site** — the
   website (`assets/data/videos/video-XXX.json`) stays the public catalogue.
6. **Atomise later:** if a long-form video is ever made, cut 3–5 Shorts from
   the same shoot before deleting the project files.
