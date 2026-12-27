# Video-007 — Love Hearts ❤️ Enhanced (Python Turtle) · Gate 1 pack built 27 Dec 2026

> Status: **Gate 1 concept APPROVED by creator** ("Let's do it but in enhanced way like
> add more love / a arrow falling hearts good background", 27 Dec 2026, after Arena checked
> `videoplayback (1).mp4`). Format: **1 long-form tutorial + 1 Short** (channel barbell,
> like Videos 004–006). Creator can drop the long-form before recording if preferred — the
> Short typing clip is the only must-have recording.
> Code written + mock-turtle verified + output rendered by Arena. **No voiceover yet**
> (Gate 2, after creator's CodeType typing clips). Follows `skill.md` + `docs/youtube-workflow/`.

> Rev (creator feedback): **arrow removed**, pacing slowed with fill starting only after the outline completes (14 s previews), 🐱 added to the message.

## Concept

**One-line promise:** *"Draw one heart, reuse it everywhere — 5 hearts, raining mini hearts and a starry sky, all pure Python Turtle."*

- **Working title:** `Draw Love Hearts in Python ❤️ | Falling Mini Hearts`
  - Alt A: `I Love You, Drawn in Python ❤️ | Turtle Tutorial`
  - Alt B: `One Heart Function, Endless Love | Python Turtle`
- **Short title:** `I Love You 💘 drawn with code #shorts`
- **Enhanced well beyond the reference (creator's asks):**
  1. **More love** — 5 hearts from one function: big red heart + pink tilted companions
  2. **Falling hearts** — 18 mini heart turtles rain down the side bands (never hiding the text)
  3. **Good background** — deep-navy sky + 90 seeded stars + purple halo (glow in the render)
- **How it works (teaching order = typing order):**
  1. **Stage** — `Screen` + navy `SKY`, `random.seed(7)` so the sky is the same every run, editable `MESSAGE`
  2. **The heart trick** — `heart(t, f, c)`: `lt(40)`, `fd(f)`, `circle(c, 210)`, `rt(138)`, `circle(c, 210)`, `fd(f)` inside `begin_fill/end_fill` — the path closes to ~1 unit (mock-verified)
  3. **Reuse** — `place_heart(t, x, y, f, c, tilt)`: jump, aim, draw. Everything else is just new x/y/size/tilt/colour
  4. **Stars** — a 90-dot loop sprinkled over the sky
  5. **Rain** — 18 tiny turtles in a list of dicts (x/y/size/tilt/speed); each step moves down, wraps to the top; side bands keep rain off the message
  6. **Showtime** — `main()`: stars → big heart → more hearts → message + underline → 90 falling frames
- **Skills taught:** functions that take a turtle, `begin_fill`/`end_fill`, loops + `dot`, lists of dicts, `random` with a seed, animation with `clear()` + `update()`, `tracer(0)`.
- **Remixable:** `MESSAGE`, every heart's size/tilt/colour, rain count + speed, sky colour (table in `short/GUIDE.md`).
- **Loop:** finished poster (frame 1) → typing → hearts draw → text → rain falls → hold = frame 1.

## ✅ Honest source note (this reference code is honest)

Arena analysed `videoplayback (1).mp4` (13.7 s, another creator's "MONU"-watermarked
screen recording, silent 720×1280) and transcribed it frame-by-frame:
`heart(f, c)` with `lt(40) / fd(f) / circle(c, 210) / rt(138) / circle(c, 210) / fd(f)`,
called as `heart(140, 70)` at `(-50, -70)` and `heart(100, 50)` at `(70, 70)` after
`left(40)`, then `write("I Love You", font=("arial", 50, "bold"))` at `(-175, -150)` plus a
hand-drawn underline. Unlike the Video-006 reference, **these numbers really work**:
mock-turtle simulation closes the path to ~1 unit and reproduces the shown two-heart
layout. Our Video-007 keeps that verified heart math and the two original hearts'
placement style, then adds the creator-requested enhancements (3 more hearts,
falling rain, starry sky, explicit underline, seeded randomness). Code is ours, output was
rendered by Arena from the code's exact drawing calls — no frames/audio from the reference
file; the download is kept only as a study reference, never publish it.

## Files taught on camera

- `love_hearts.py` — commented teaching version (4,397 chars / 164 lines) for the long-form typing at ~60 cps.
- `short/love-hearts-short.py` — comment-free Short cut (2,074 chars / 76 lines), same drawing and numbers, for the 9:16 typing at ~100 cps.
- Arena-rendered outputs (from the code's exact drawing calls): `love-output-portrait-720x1280.mp4` + `love-output-landscape-1280x720.mp4` (14 s: outline → fill → more hearts → rain previews), posters + GIF preview. Final 1080p output segments are rendered at Gate 2 from the same calls.

## Format

- **Long-form 16:9 ≈ 3:00** — finished poster frame 1, build in chapters, rain payoff + remix at the end.
- **Short (~35 s)** — poster frame 1 → typing build → hearts draw → rain + message hold (seamless loop back to frame 1).
- Publish long first, then set it as the Short's related video.

## Chapters (tentative — finalised at Gate 2)

```
00:00 The finished love letter (frame 1)
00:15 Setup: night-sky stage + your message
00:40 The heart trick: why 210° + 138° closes a heart
01:10 place_heart() + the starry sky
01:35 Falling hearts: 18 tiny turtles rain
02:05 Build it: big heart + more love
02:35 Message + rain — payoff
02:50 Remix it + recap — Code. Create. Grow.
```

Retention: re-hooks at **00:40** (the closing math),
**02:05** (one function multiplying into five hearts), **02:35** (rain payoff).

## Voiceover script (DRAFT — final timing at Gate 2, narration in typing order)

> **[00:00 · finished poster]** This love letter was not drawn by hand, and there is no picture inside the program. One little function draws a perfect heart — then we reuse it five times, and let tiny hearts rain from a starry sky. All pure Python Turtle.
>
> **[00:15 · setup typing]** First, the stage. A deep navy sky, a pen that hides itself, and one magical line: random seed seven — so every run gets the same stars and the same rain. And meet MESSAGE, the words under the hearts. Change this one line, and the whole card becomes yours.
>
> **[00:40 · heart() function]** Now the secret. Turn left forty, walk forward, then draw a big arc of two hundred and ten degrees — that's the first lobe. Turn right one hundred and thirty-eight to aim across the top dip, draw the second lobe, and walk home. Fill it, and the path has closed into a heart — to within about one unit. Two arcs and a turn. That's the whole trick.
>
> **[01:10 · place_heart() + stars()]** One function is good. A reusable function is better. place heart jumps to any x and y, aims the turtle at any tilt, and draws. Then a tiny loop sprinkles ninety stars across the sky with dot. From here on, every new heart is just four numbers.
>
> **[01:35 · make_rain() + step_falling()]** Now the rain. Eighteen tiny turtles, each with its own little dictionary: position, size, tilt, and falling speed. Every step, each heart moves down a bit, redraws itself, and wraps back to the top when it leaves the screen. They fall in side bands, so they never hide your message.
>
> **[02:05 · main(): hearts]** In main we simply call what we built. Stars first. Then the big red heart, one hundred and fifty by seventy-five. And more love: the same function at new sizes, new tilts, new pinks — five hearts from one idea.
>
> **[02:35 · message + rain payoff]** The message writes itself — I Love You, cat and all — and gets underlined. And then — the rain. Ninety frames of tiny hearts falling around your finished card. Try it: change MESSAGE to a name, make the hearts purple, speed up the rain. Full code linked below. Code. Create. Grow.

## Short script (~35 s, final at Gate 2)

> One function draws a heart: turn forty, walk forward, two arcs of two hundred and ten degrees — and the path closes itself. Reuse it five times, at different sizes and tilts. Then eighteen tiny heart turtles rain down a starry sky, and the words appear: I Love You — cat emoji and all. Change the message. Change the sizes. Make it yours. Code. Create. Grow.

## Recording plan (Phase 3 — creator, phone only)

See `recording-instructions.md`. Summary: **no output recording needed** (Arena renders it);
creator records only CodeType typing clips on the phone and uploads to Drive
`02_recordings-from-you/`, then says "uploaded" → Gate 2 edit.

## Thumbnail brief (Phase 4c — Arena generates 2, creator picks)

- Base: REAL finished poster frame (`love-poster-landscape.png`).
- Text (≤3 words, huge): **I LOVE YOU ❤️** — alt: **5 HEARTS!**
- Long-form 1280×720 + text-free backup. Short: poster frame-1 centre-safe.

## Upload sketch (full package at Gate 3, like Video-005/006's MD in 03_exports)

- **Title:** Draw Love Hearts in Python ❤️ | Falling Mini Hearts
- **Pinned comment:** "Change MESSAGE to someone's name — what will YOUR hearts say? 💘 Full code linked!"
- **Tags:** python turtle, love heart python, draw heart with code, python tutorial for beginners, creative coding, coderanimeme
- Tick YouTube's AI-content disclosure for the AI voiceover. Phase 7 site entries after publishing.

## Gates

1. 🚦 **Gate 1 pack built** (concept approved 27 Dec 2026 — enhanced spec above). *No voiceover before recordings.*
2. Creator records CodeType clips (phone) → uploads → "uploaded".
3. 🚦 **Gate 2:** edit with voice-01, burned captions, motion zooms + 2 thumbnail picks.
4. 🚦 **Gate 3:** final files + descriptions/captions MD in `03_exports` → creator publishes → Phase 7 site entries.
