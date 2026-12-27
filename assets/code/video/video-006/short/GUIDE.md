# 🌈 Rainbow Mandala — Short GUIDE (Video-006S)

Clean, comment-free Short cut. One file, runs anywhere Python Turtle runs.

## Run it (phone-friendly)
1. Open `rainbow-short.py` in Pydroid / your Python app — or type it in CodeType and preview.
2. Run ▶️ — a rainbow mandala weaves itself in a few seconds.

## How it works (the whole trick in 4 ideas)
| Idea | What happens |
|---|---|
| `a = i * 2.4` | 150 angles spread evenly around a full circle (360 ÷ 150 = 2.4°) |
| `setpos(110*cos…, 110*sin…)` | Jump to that point on an invisible ring (pen up = no line) |
| `setheading(a + 270)` | Point along the ring, ready to sweep inward |
| `circle(90, 270)` + `h += 0.004` | Draw a big 270° arc, then shift hue a little along the rainbow |

150 arcs later the ring is woven into a glowing mandala with a hollow centre. 🎨

## Remix it (numbers to play with)
| Try | New pattern |
|---|---|
| `setheading(a + 225)` | Swirlier galaxy strands |
| `circle(90, 180)` | Thinner band, bigger hole |
| `setpos(80 * …)` (ring 110 → 80) | Smaller hole, denser weave |
| `circle(120, 270)` | Fatter arcs, tighter weave |
| `h = 0.0` | Starts at red instead of violet |
| `pensize(2)` | Thinner, finer lines |
| `range(200)` + `a = i * 1.8` | Denser mandala (360 ÷ 200 = 1.8) |

## Note
The full commented teaching version is `../rainbow_spiral.py` (same drawing, same numbers).
Output clips for the video were rendered by Arena from this code's exact drawing calls —
no other creator's recording was reused. (In the reference clip we studied, the typed
numbers could not produce the shown mandala under real Turtle semantics, so these
parameters were re-derived and tested until the run matches the render.)
