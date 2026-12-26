# Video-004 — Lotus with Python Turtle 🪷 (LONG-FORM · Gate 1 approved)

Status: ✅ **COMPLETED — published 26 Dec 2026.** Long: https://youtu.be/vBZ3SB-QHrM (3:37) · Short: https://youtube.com/shorts/raetueC1Tgc (0:42) · Phase 7 site entries done (`video-004.json`, `video-004s.json`). Full record in `edit-notes.md`.

## Brief
- **Working title:** Lotus Flower with Python Turtle 🪷 | Full Beginner Tutorial
  - Alt titles: "Draw a Lotus Flower with Python Turtle (Step by Step)" · "I Coded a Blooming Lotus in Python"
- **Format:** Long-form 16:9, 1920×1080 · target **≈6 minutes** (proof-first hook <20 s, payoff promised, chapters)
- **Atomised Short:** after the long-form cut, Arena cuts a 9:16 Short from the same shoot
  (result → layer typing → payoff, loop ending). Optional extra clip below only if you enjoy recording it.
- **One-line promise:** Draw a layered pink lotus in Python Turtle — one sine-curve petal, rotated into fifteen.
- **Frame 1 / first 10 s:** the finished lotus, full frame (see `lotus-preview.png` — real render of the code's drawing calls).
- **Code taught on camera:** `lotus.py` (full, readable, downloadable). `lotus-video.py` is the compact
  same-output cut kept for the optional Short typing clip.
- **How it works:** one pointed-oval petal from a sine curve → rotation maths → curling tips + vein →
  3 fanned layers (deep pink back → soft pink front) → curved stem, leaves, ripples, sparkles.

## CodeType Studio settings (long-form typing clip — use `lotus.py`, NOT the compact cut)
16:9 · 1080p · MP4 · **50 chars/sec** (4,695 chars ≈ 94 s of typing, split into chapters in the edit) ·
Humanize ON · Typos OFF · Sound OFF (Arena voiceover covers) · Font Large · Tokyo Night ·
Newline pause 300 ms · End buffer 2 s · Watermark `@coderanimeme` · Minimap ON (teaching aid).
Shortcuts: `R` record · `Space` play · `F` fullscreen · `Ctrl+S` download.
**Use CodeType's own Record → MP4 export. Do not screen-record CodeType.**

## Chapters (tentative — finalised to the edit)
00:00 The finished lotus · 00:18 What we'll build · 00:45 Setup: screen & colours ·
01:20 One petal from a sine curve · 02:10 Rotate a point · 02:55 Draw the petal: curl & vein ·
03:45 Ellipses, sparkles & the curved stem · 04:35 Three layers of petals ·
05:20 Leaves, ripples & final touch · 05:45 Run it + variations to try · 06:10 Recap & next video

## Voiceover script (DRAFT — final timing set to the recordings at Gate 2)
> **[00:00 · finished lotus full-screen]** This lotus was drawn entirely by Python code. No images, no drawing app — just Turtle, a sine curve, and fifteen rotations of the same petal. In the next six minutes, I'll build it with you, layer by layer.
>
> **[00:18 · roadmap over lotus]** Here's our route: first, we turn a sine curve into one pointed petal. Then we learn the rotation maths that fans it around a centre. Then we stack three layers in pinks from deep to pale, add a curling tip and a vein to every petal, and finish with a curved stem, leaves, and ripples on dark water.
>
> **[00:45 · setup typing]** Start with the screen. We make a tall window, because a lotus is taller than it is wide, set the background to deep navy, and switch colours to 255 mode so we can use hex codes like our channel pink. `tracer(0)` means nothing appears until we say `update()` — perfect for later, when we want the flower to bloom layer by layer on camera.
>
> **[01:20 · petal math]** Now the heart of the whole flower: one petal. Watch the formula. As `s` moves from zero to one, we climb from base to tip — that's `length times s`. Sideways, the half-width is our width multiplied by the sine of pi times s, raised to the power 1.15. Sine starts at zero, peaks in the middle, and returns to zero at the tip. That is exactly a pointed petal: narrow at the base, full in the middle, pointed at the end. We walk up the left edge, then back down the right.
>
> **[02:10 · rotation]** A petal shape alone is just one leaf. To fan it, we rotate every point. This little function takes a point and an angle in degrees, and returns a new point turned clockwise around the flower's centre. Zero degrees points up; fifty-eight degrees leans the outer petals out to the sides. Same petal, same maths — only the angle changes.
>
> **[02:55 · draw petal]** `draw_petal` puts it together: rotate every outline point, fill it with pink, stroke it with a darker vein colour. Two details make it feel alive. The bend pushes each tip gently outward, more for the outer petals, so the flower opens instead of standing stiff. And the vein draws one fine line from base toward tip — the centre crease of a real petal.
>
> **[03:45 · ellipse/stem]** Ellipses are the same idea as petals but closed curves — we use them for sparkles, the cup at the base, and the ripples. The stem is a curve between three points: start, middle, end — a quadratic Bézier. Twenty small steps along that curve, and Turtle draws a smooth green stem.
>
> **[04:35 · layers]** Now the bloom. The back layer has seven tall petals in deep pinks. The middle layer repeats the trick with five shorter, softer petals. The front layer has just three pale petals. Notice: we never invent a new shape. One petal function, called fifteen times, with three sizes and a pink gradient. That's the whole secret of most generative flowers.
>
> **[05:20 · leaves/final]** Leaves are petals rotated sideways at the waterline — same function, green colours, origin down by the stem. Two cyan ellipses become ripples, and one dark-pink ellipse caps the base so no petal bottoms peek through.
>
> **[05:45 · run + variations]** Run the file and the layers bloom in order, back to front. Now make it yours: change the angles for a tighter bud, swap the pinks for white and gold, or add a fourth layer. Every one of those experiments is a one-line change.
>
> **[06:10 · recap/CTA]** So remember: sine makes the petal, rotation makes the fan, layers make the flower. The full code is linked below — copy it, run it, and make your own lotus. If this bloomed for you, subscribe and code with me. Code. Create. Grow.

## Recording (see `recording-instructions.md` — the foolproof version)
1. `01-output.mp4` — run `lotus.py` on your computer, record the Turtle window blooming + 5 s hold.
2. `02-typing-long.mp4` — CodeType Studio (16:9 settings above) typing `lotus.py`, its own MP4 export.
3. Optional: `03-typing-short.mp4` — CodeType 9:16 at 85 cps typing `lotus-video.py` (for the atomised Short).
Upload to Drive `02_recordings-from-you/`, then tell Arena "uploaded".

## Honest test note
Arena's sandbox has no display/tkinter, so `lotus.py` was tested with a mock-turtle
harness that records every drawing call and replays it to `lotus-preview.png`
(54 drawing ops; both files compile; compact cut verified against the full version).
The real Turtle window only you can record — that's Phase 3.
