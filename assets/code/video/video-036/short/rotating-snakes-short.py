# Video-036 SHORT - Rotating Snakes (portrait 720x1280)
# The classic peripheral-drift illusion: rings of asymmetric
# black/grey/white segments seem to crawl on their own. On
# top of the illusion each ring also rotates very slowly -
# alternating directions, a whole number of turns per run -
# so the motion is real as well as illusory, and frame 600
# is exactly frame 0 (seamless).
import math
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
SCREEN_W, SCREEN_H = 720, 1280
CENTRE = (0, -30)
STAR_R = 42
BG = (0.06, 0.06, 0.12)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
T = {}
RINGS = [(48, 82, 6, 3), (90, 126, 10, -4), (134, 174, 14, 3),
         (182, 222, 18, -4), (230, 272, 22, 3), (280, 338, 28, -4)]
SUB_FRACS = [0.40, 0.18, 0.16, 0.26]
SUB_COLOURS = [(0.08, 0.08, 0.14), (0.42, 0.48, 0.62),
               (0.96, 0.96, 0.98), (0.72, 0.75, 0.82)]
MARKER_COLOURS = [(0.34, 0.07, 0.06), (0.55, 0.18, 0.12),
                  (1.00, 0.42, 0.22), (0.82, 0.28, 0.18)]
MARKER_SEG = 0
STAR_TURNS = 4


def rotation_at(k, f):
    return 2 * math.pi * RINGS[k][3] * f / FRAMES


def segment_span(k):
    return 2 * math.pi / RINGS[k][2]




def marker_angle(k, f):
    return rotation_at(k, f) + MARKER_SEG * segment_span(k)


def star_rotation(f):
    return 2 * math.pi * STAR_TURNS * f / FRAMES


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def poly(t, pts, col, width=1, line=None):
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(line if line else col)
    t.fillcolor(col)
    t.pensize(width)
    t.begin_fill()
    for p in pts[1:]:
        t.pendown()
        t.goto(p[0], p[1])
    t.end_fill()
    t.penup()


def sector(t, cx, cy, r0, r1, a0, a1, col):
    steps = 3
    pts = []
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        pts.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a)))
    for s in range(steps, -1, -1):
        a = a0 + (a1 - a0) * s / steps
        pts.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a)))
    poly(t, pts, col, 1, col)


def disc(t, cx, cy, r, col):
    pts = [(cx + r * math.cos(2 * math.pi * k / 48),
            cy + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    poly(t, pts, col)


def ring_outline(t, cx, cy, r, col, width=2):
    t.penup()
    t.pencolor(col)
    t.pensize(width)
    for k in range(65):
        a = 2 * math.pi * k / 64
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if k == 0:
            t.goto(x, y)
        else:
            t.pendown()
            t.goto(x, y)
    t.penup()


def draw_backdrop():
    t = T["backdrop"]
    for (r0, r1, segs, turns) in RINGS:
        disc(t, CENTRE[0], CENTRE[1], r1 + 3, (0.10, 0.10, 0.18))
    disc(t, CENTRE[0], CENTRE[1], RINGS[-1][1] + 16, (0.09, 0.09, 0.16))
    ring_outline(t, CENTRE[0], CENTRE[1], 372, (0.16, 0.17, 0.28), 2)
    ring_outline(t, CENTRE[0], CENTRE[1], 422, (0.13, 0.14, 0.24), 2)


def draw_rings(f):
    t = T["rings"]
    t.clear()
    cx, cy = CENTRE
    for k, (r0, r1, segs, turns) in enumerate(RINGS):
        rot = rotation_at(k, f)
        span = segment_span(k)
        ccw = turns > 0
        order = range(4) if ccw else range(3, -1, -1)
        for s in range(segs):
            base = rot + s * span
            cols = MARKER_COLOURS if s == MARKER_SEG else SUB_COLOURS
            acc = 0.0
            for j in order:
                fr = SUB_FRACS[j]
                sector(t, cx, cy, r0, r1,
                       base + acc * span, base + (acc + fr) * span,
                       cols[j])
                acc += fr


def draw_centre(f):
    t = T["centre"]
    t.clear()
    cx, cy = CENTRE
    disc(t, cx, cy, STAR_R + 5, (0.10, 0.10, 0.18))
    disc(t, cx, cy, STAR_R, GOLD)
    rot = star_rotation(f)
    pts = []
    for k in range(16):
        r = STAR_R * 0.82 if k % 2 == 0 else STAR_R * 0.42
        a = rot + k * math.pi / 8
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(t, pts, (0.10, 0.10, 0.22))


def draw_hud():
    t = T["hud"]
    text(t, 0, 578, "ROTATING SNAKES", 32, GOLD)
    text(t, 0, 540, "the rings crawl on their own", 15, WHITE)
    text(t, 0, 508, "(they really rotate, too - very slowly)", 12, DIM)
    text(t, 0, 476, "red wedge = segment 0 of each ring", 12, DIM)
    text(t, 0, -452, "stare at the gold star in the middle...", 14, WHITE)
    text(t, 0, -480, "...then glance around: every ring seems to crawl",
         14, WHITE)
    text(t, 0, -600, "peripheral drift illusion · watch a neighbour ring",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "rings", "centre", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud()
    for f in range(FRAMES):
        draw_rings(f)
        draw_centre(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
