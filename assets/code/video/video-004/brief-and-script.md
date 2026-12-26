# Video-004 — Lotus with Python Turtle 🪷 (DRAFT · Gate 1)

Status: **awaiting your approval** — nothing recorded/voiced yet.

## Brief
- **Working title:** Lotus Flower with Python Turtle 🪷 | Code a Blooming Flower
  - Alt titles: "I Coded a Lotus Flower in Python!" · "Python Turtle Lotus in 34 Seconds"
- **Format:** Shorts 9:16, 1080×1920 · target ≈45 s (hook 3 s + typing ≈34 s + payoff)
- **One-line promise:** Watch a few lines of Python bloom into a layered lotus.
- **Frame 1:** the finished lotus (see `lotus-preview.png` — real render of the code's drawing calls)
- **Loop ending:** final full lotus → cut back to frame 1
- **Code:** `lotus.py` (full, readable, for download) + `lotus-video.py` (compact cut, 2,895 chars,
  for the CodeType typing clip — same output)
- **How it works:** one pointed-oval petal from a sine curve → rotated/fanned in 3 layers
  (deep pink back → soft pink front), tips curl outward → curved stem, 2 leaves, water ripples, sparkles.

## CodeType Studio settings (typing clip)
9:16 · 1080p · MP4 · **85 chars/sec** (≈34 s for 2,895 chars) · Humanize ON · Typos OFF ·
Sound OFF (voiceover covers) · Font Large · Tokyo Night · End buffer 2 s ·
Watermark `@coderanimeme`

## Script (draft — ≈95 words ≈40 s spoken)
> **[0:00 · finished lotus on screen]** Watch a few lines of Python bloom into a lotus.
> **[0:03 · rewind, typing begins]** No drawing skills needed — just math, angles, and one petal shape, repeated.
> **[typing beats]** First, a single petal: a sine curve that tapers to a point. Rotate it, and fan it out — deep pink at the back…
> **[layer 2]** …softer pink in the middle…
> **[layer 3]** …and pale pink in front, each tip curling gently outward.
> **[payoff · full lotus]** Add a curved stem, two leaves, and ripples of water. There it is — a lotus, drawn entirely by code.
> **[loop CTA]** Copy the code below, run it, and watch it bloom again. Code. Create. Grow.

## Shot list (your recording — only after Gate 1 approval)
1. `01-output.mp4` — run `lotus.py` fullscreen (480×850 window), record the finished lotus ~12 s.
2. `02-typing.mp4` — CodeType Studio with `lotus-video.py` + settings above (its own MP4 export).
3. Upload both to Drive `CoderAnimeMe - Video-004` → `02_recordings-from-you/`.

## Honest test note
Arena's sandbox has no display/tkinter, so `lotus.py` was tested with a mock-turtle
harness that records every drawing call and replays it to `lotus-preview.png`
(54 drawing ops, both files compile, compact cut verified vs full). The real
Turtle window only you can record — that's Phase 3.
