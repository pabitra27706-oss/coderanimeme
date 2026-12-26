# Video-004 — Edit notes (Gate 2 draft, 26 Dec 2026)

**Long-form draft built:** `final-1080p.mp4` · 1920×1080 · 30 fps · **3:37** · voice loudness −14 LUFS ·
Status: **Gate 3 approved by creator** ("It's great, I am going to upload it", 26 Dec 2026) — creator publishing with `upload-package.md` + `captions.srt`; send the YouTube URL back for Phase 7 site update.
Short: clean folder `short/` (`lotus-short.py` — no comments, nothing unnecessary — + `GUIDE.md`) mirrored to a new Drive folder `CoderAnimeMe - Video-004S - Lotus Short`. Creator records `typing-short.mp4` (9:16 @ 85 cps) into its `02_recordings-from-you/`.

## Actual timeline / YouTube chapters
| Time | Chapter (burned-in label) |
|---|---|
| 00:00 | The finished lotus (hook) |
| 00:25 | 1 - Imports, origin and rotate |
| 00:54 | 2 - One petal from a sine curve |
| 01:26 | 3 - Draw the petal: curl and vein |
| 01:52 | 4 - Ellipses, sparkles and curved stem |
| 02:16 | 5 - Setup, ripples and leaves |
| 02:39 | 6 - Three layers of petals |
| 03:05 | Run it + make it yours (payoff, variations, recap) |

## Sources & build
- Typing: `Lotas_1080p_landscape-16-9.mp4` (creator's 16:9 CodeType export, 2:03) — segments stretched/frozen to narration; faint keyboard audio stripped.
- Output: creator's Pydroid screen recording (0:03.5) — shown at the payoff (cropped, phone bars removed).
- Hook/payoff stills: `lotus-preview.png` (real render of the code's drawing calls) on channel navy, slow zoom.
- Voice: channel voice `voice-00` (creator-picked at Gate 2 audition), 8 chunks reordered to typing order
  (helpers first, `main()` setup later — matching the actual clip).
- Chapters: paste the table above into the YouTube description at publish (Gate 3 package).

## Final voiceover script (as generated)
1. This lotus was drawn entirely by Python code. No images, no drawing app, just Turtle, one sine curve, and fifteen rotations of the same petal. In this tutorial I will build it with you, layer by layer. First, one petal. Then, the rotation that fans it out. Then three layers of pink, a curved stem, leaves, and ripples on dark water.
2. Every flower here starts from a single point, the origin, right in the middle of the window. The imports give us maths and Turtle. Then comes the most important little function in the whole program: rotate. It takes any point and any angle in degrees, and returns that point turned clockwise around the centre. Zero degrees points straight up. Fifty eight degrees leans a petal far out to the side.
3. Now the heart of the flower, one petal. As s moves from zero to one, we climb from base to tip. Sideways, the half width is our width times the sine of pi times s, raised to the power 1.15. Sine starts at zero, peaks in the middle, and returns to zero at the tip. That is exactly a pointed petal: narrow at the base, full in the middle, pointed at the end. We walk up the left edge, then back down the right.
4. Draw petal puts it all together. It rotates every outline point, fills the shape with pink, and strokes it with a darker vein colour. Two details make it feel alive. The bend value pushes each tip gently outward, more for the outer petals, so the flower opens instead of standing stiff. And the vein draws one fine line from the base toward the tip, the centre crease of a real petal.
5. Ellipses are closed curves, cousins of the petal. We use them for sparkles, water ripples, and the little cup at the base. The stem is different: a quadratic Bezier curve through three points. Twenty small steps along that curve, and Turtle draws a smooth green stem from the flower down to the water.
6. Now the main function sets the stage: a tall window, deep navy background, and colours in 255 mode, so hex codes like our channel pink just work. Sixteen deterministic sparkles appear first. Then two cyan ellipses become ripples, and the leaves are simply petals rotated sideways at the waterline, in green.
7. Now the bloom itself. Three layers, drawn back to front. Seven tall petals in deep pink at the back. Five softer petals in the middle. Three pale petals in front. One petal function, called fifteen times, with three sizes and a pink gradient. That is the whole secret of most generative flowers. Finally, a dark pink cup hides every petal base.
8. Run the file, and the layers bloom in order, back to front. Now make it yours. Change the angles for a tighter bud. Swap the pinks for white and gold. Or add a fourth layer. Every experiment is a one line change. So remember: sine makes the petal, rotation makes the fan, layers make the flower. The full code is linked below. Copy it, run it, and make your own lotus. Code. Create. Grow.

## Video-004S Short — draft built (26 Dec 2026, **Gate 2 approved by creator**)
- Source: creator's `Lotas_1080p_portrait-9-16 (1).mp4` (Drive `1cMxOP8e1GAIrN8ARrc52j8a4c2ErQJc3`, 37.1s 1080x1920 @85cps) — full `lotus-short.py` typed start-to-finish; faint click audio stripped.
- Timeline (42.3s): 00:00 hook still "PURE PYTHON LOTUS" (3.2s) · 00:03 typing (34.8s @1.04x) · 00:38 payoff = same hook still (4.2s) — last frame = first frame, seamless loop.
- Voice: `voice-00`, 40.4s, sentences reordered to clip order (stem/leaves before colour layers, matching file order); burned phrase captions word-weighted to voice; loudness ~-15 LUFS measured.
- File: `videos-work/video-004/short-final-1080p.mp4` (5.67MB) → Drive Short folder `03_exports/` as `Video-004S_Lotus_short_1080p.mp4` (`1ew6GkFQIast61XzgOdnTN1rnYohF7bx2`). Creator approved the draft (26 Dec 2026) and uploads it themselves with the GUIDE caption/hashtags; send the Shorts URL back for the Phase 7 site update (together with the long-video URL).
- **Published 2026-12-26:** long https://youtu.be/vBZ3SB-QHrM · Short https://youtube.com/shorts/raetueC1Tgc
- **Phase 7 done:** `assets/data/videos/video-004.json` + `video-004s.json` registered (featured, newest first) in `assets/data/index.json`; Short thumbnail `thumbnail-short.jpg` added.
