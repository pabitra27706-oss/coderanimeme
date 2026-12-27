# Video-006 — Rainbow Mandala 🌈 (Python Turtle) · Gate 1 approved 27 Dec 2026

> Status: ✅ **Gate 1 APPROVED by creator** ("Let's create it", 27 Dec 2026, after Arena
> checked `videoplayback.mp4`). Format: **1 long-form tutorial + 1 Short** (channel barbell,
> like Videos 004–005). Creator can drop the long-form before recording if preferred —
> the Short typing clip is the only must-have recording.
> Code written + mock-tested + output rendered by Arena. **No voiceover yet** (Gate 2,
> after creator's CodeType typing clips). Follows `skill.md` + `docs/youtube-workflow/`.

## Concept

**One-line promise:** *"150 rainbow arcs on an invisible ring weave a glowing mandala —
13 lines of Python Turtle, zero images."*

- **Working title:** `Rainbow Mandala with 150 Arcs 🌈 | Python Turtle`
  - Alt A: `I Wove a Rainbow in Python | Turtle Mandala`
  - Alt B: `150 Arcs. One Ring. Pure Python.`
- **Short title:** `150 Arcs Weave a Rainbow 🌈 #shorts`
- **How it works (teaching order = typing order):**
  1. **Ring placement** — 150 angles (`i * 2.4°`) spread around the circle; `setpos(110·cos, 110·sin)` jumps the pen to each ring point (the Video-004 sine lesson, reused!)
  2. **Heading** — `setheading(angle + 270)` points the turtle along the ring so every arc sweeps inward the same way
  3. **The weave** — `circle(90, 270)`: a fat 270° arc per step; neighbours overlap into a woven torus with a hollow centre
  4. **Rainbow** — `hsv_to_rgb(h, 1, 1)`, `h += 0.004` per arc: violet → pink → red → orange → yellow → green around the ring
- **Skills taught:** `hsv_to_rgb`, sin/cos ring placement, `setheading`, arc radii/extents, hue cycling — a real step up from Video-001/002 patterns.
- **Remixable:** ring radius, arc radius/extent, heading offset, start hue (table in `short/GUIDE.md`).
- **Loop:** finished mandala (frame 1) → typing → mandala redraws → hold = frame 1 again.

## ⚠️ Honest source note (why our numbers differ from the reference clip)

Arena analysed `videoplayback.mp4` (11.8 s, another creator's "MONU"-watermarked screen
recording). Its typed code (`circle(140-i, 90); lt(90)`) **cannot** produce the shown
mandala under real Turtle semantics — CPython `turtle.py` docstring: *"the direction of
the turtle is changed by the amount of extent"*; simulated, those numbers draw only a
quadrant wedge (bounds x 0–140). The clip's run must have used different numbers than
typed. So Video-006 parameters were re-derived by search and verified with a mock-turtle
harness: **the code below provably draws the poster/output we ship** (150 arcs, bounds
±290 units, long & short files identical ops). No frames/audio were taken from the
reference file; the downloaded copy is kept only as a study reference in Drive-inbox —
never publish it.

## Files taught on camera

- `rainbow_spiral.py` — commented teaching version (2,134 chars / 65 lines) for the long-form typing at ~50 cps.
- `short/rainbow-short.py` — comment-free Short cut (400 chars / 20 lines) for the 9:16 typing at ~40–50 cps.
- Arena-rendered outputs (from the code's exact drawing calls): `rainbow-output-portrait-1080x1920.mp4` (11 s draw+hold), `rainbow-output-landscape-1920x1080.mp4` (10 s), posters + GIF preview.

## Format

- **Long-form 16:9 ≈ 2:30** — finished mandala frame 1, build ring-by-ring with chapters, remix payoff at the end.
- **Short (~30 s)** — poster frame 1 → typing build → mandala redraws → hold (seamless loop).
- Publish long first, then set it as the Short's related video.

## Chapters (tentative — finalised at Gate 2)

```
00:00 The finished mandala (it weaves itself)
00:15 One ring, 150 arcs: the plan
00:35 Setup: colours, hue, speed
00:55 The ring trick: sin & cos placement
01:20 Heading + the 270° arc weave
01:50 Run it: watch the mandala weave
02:10 Remix numbers: your own pattern
02:35 Recap — Code. Create. Grow.
```

Retention: re-hooks at **00:55** (pen jumps around ring — "how is it drawing there?"),
**01:50** (full weave payoff), **02:10** (remix = second payoff).

## Voiceover script (DRAFT — final timing at Gate 2, narration in typing order)

> **[00:00 · finished mandala, slow zoom]** This rainbow mandala was not drawn by hand, and there is no image inside it. One hundred and fifty little arcs weave it, one after another, around an invisible ring. In the next two minutes, we build it together.
>
> **[00:15 · roadmap]** The plan has four ideas: place points on a ring using sine and cosine, point the turtle along the ring, draw one fat arc, and repeat with a slightly different colour. By the end, change three numbers and grow a totally different pattern.
>
> **[00:35 · setup typing]** Start with the settings: a deep navy background, thick pens, fastest speed, and our rainbow engine — a hue number that starts at violet and creeps up by point-zero-zero-four every step. Tracer off, so the whole mandala appears at once when we say update.
>
> **[00:55 · ring placement]** Here is the ring trick. For every step, we calculate an angle — two point four degrees more each time, so 150 steps spread evenly around the full circle. Cosine gives the x, sine gives the y, and the pen jumps to that exact point on the ring without drawing. We met sine and cosine in the lotus video; here they place our weaving loom.
>
> **[01:20 · heading + arc]** Now point the turtle along the ring, pen down, pick the colour from the hue, and draw: a 90-radius arc bending 270 degrees. Because every arc starts on the ring facing the same relative direction, they overlap like woven ribbons — thick torus outside, clean hollow centre. One line of arc becomes fabric.
>
> **[01:50 · run/output]** Run it, and the mandala weaves itself around the ring, violet melting to pink, red, orange, yellow, and green. Notice the centre stays empty — the arcs only kiss its edge. That hole is not drawn; it is what the weave leaves behind.
>
> **[02:10 · remix]** Now make it yours. Turn the heading to 225 degrees for a galaxy swirl. Shrink the ring for a denser weave. Flatten the arc to 180 for a thinner band. Same loop, different loom.
>
> **[02:35 · recap/CTA]** So remember: sine and cosine place it, the heading aims it, the arc weaves it, hue paints it. Full code linked below — copy it, run it, weave your own. Subscribe, and code with me. Code. Create. Grow.

## Short script (~30 s, final at Gate 2)

> 150 arcs. One invisible ring. Zero images. Watch: sine and cosine place each arc on the ring, the heading aims it inward, and a 270-degree arc weaves the next ribbon strand. Hue shifts a tiny bit every step — violet to pink to red to orange to green. One loop, and the mandala weaves itself. Full code linked. Code. Create. Grow.

## Recording plan (Phase 3 — creator, phone only)

See `recording-instructions.md`. Summary: **no output recording needed** (Arena renders it);
creator records only CodeType typing clips on the phone and uploads to Drive
`02_recordings-from-you/`, then says "uploaded" → Gate 2 edit.

## Thumbnail brief (Phase 4c — Arena generates 2, creator picks)

- Base: REAL finished-mandala poster frame (`rainbow-poster-landscape.png`).
- Text (≤3 words, huge): **150 ARCS!** — alt: **RAINBOW WEAVE**
- Long-form 1280×720 + text-free backup. Short: poster frame-1 centre-safe.

## Upload sketch (full package at Gate 3, like Video-005's MD in 03_exports)

- **Title:** Rainbow Mandala with 150 Arcs 🌈 | Python Turtle
- **Pinned comment:** "Ring radius 80, arc radius 120 — what pattern will YOU weave? 🌈 Full code linked!"
- **Tags:** python turtle, rainbow mandala python, hsv_to_rgb, python tutorial for beginners, creative coding, generative art, draw with python, coderanimeme
- Tick YouTube's AI-content disclosure for the AI voiceover. Phase 7 site entries after publishing.

## Gates

1. 🚦 **Gate 1 ✅ approved** (concept + format, 27 Dec 2026). *No voiceover before recordings.*
2. Creator records CodeType clips (phone) → uploads → "uploaded".
3. 🚦 **Gate 2:** edit with voice-01, burned captions, motion zooms + 2 thumbnail picks.
4. 🚦 **Gate 3:** final files + descriptions/captions MD in `03_exports` → creator publishes → Phase 7 site entries.
