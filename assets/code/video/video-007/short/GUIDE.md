# ❤️ Love Hearts — Short GUIDE (Video-007S)

Clean, comment-free Short cut. One file, runs anywhere Python Turtle runs.

## Run it (phone-friendly)
1. Open `love-hearts-short.py` in Pydroid / your Python app — or type it in CodeType and preview.
2. Run ▶️ — five hearts, falling mini hearts and your message, in a starry sky.

## How it works (the whole trick in 5 ideas)
| Idea | What happens |
|---|---|
| `circle(c, 210)` … `rt(138)` … `circle(c, 210)` | Two round lobes + one turn = a heart path that closes ~perfectly |
| `place(t, x, y, f, c, tilt)` | Jump + aim + draw — reuse the heart function at any size/tilt/colour |
| `"I Love You 🐱"` + underlined `goto`s | The message — swap in your own words (stretch the underline to match) |
| 18 rain dicts + `h["y"] -= h["speed"]` | Tiny heart turtles fall, wrap to the top; side bands keep them off the message |
| `random.seed(7)` | Same stars, same rain, every run |

## Remix it (numbers to play with)
| Try | New look |
|---|---|
| `write("Happy Birthday", …)` | Your own message (stretch the underline `goto`s to match) |
| `place(pen, -55, -95, 200, 100)` | A much bigger hero heart |
| `place(pen, 85, 60, 105, 52, -35)` | Hearts leaning the other way |
| `fillcolor("#b517ff")` / `"#00c2ff"` | Purple or cyan hearts — match the channel! |
| `range(18)` → `range(35)`, speed `uniform(2, 5)` → `(3, 7)` | Heavier, faster heart rain |
| `bgcolor((0.10, 0.02, 0.18))` | Deep purple night instead of navy |

## Note
The full commented teaching version is `../love_hearts.py` (same drawing, same numbers).
Output clips for the video were rendered by Arena from this code's exact drawing calls —
verified with a mock-turtle harness (every heart path closes to ~1 unit, long & short
files draw identically). The reference clip we studied (`Love.py`) uses the same honest
heart math; our version adds the extra hearts, falling rain and starry sky.
No other creator's recording was reused.
