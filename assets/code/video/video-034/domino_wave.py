# Video-034 LONG - Domino Wave (landscape 1280x720)
# A row of dominoes topples left to right with a gravity
# ease, rests flat, then stands back up right to left -
# a seamless ping-pong loop: frame 1200 is exactly frame 0.
# Bunting sways, dust motes drift, and each landing pops
# a small gold sparkle.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
N_DOM = 13
SPACING = 68
DOM_W = 34
DOM_H = 185
TABLE_Y = -120
MAX_ANGLE = math.radians(80)
FALL_T0, STAGGER, FALL_DUR = 10, 32, 150
RISE_T0, RISE_DUR = 640, 150
BG_TOP = (0.07, 0.08, 0.20)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
T = {}
RNG = random.Random(SEED + 34)
MOTES = [(RNG.uniform(-620, 620), RNG.uniform(-60, 300),
          RNG.uniform(6, 14)) for _ in range(22)]


def fall_start(i):
    return FALL_T0 + i * STAGGER


def rise_start(i):
    return RISE_T0 + (N_DOM - 1 - i) * STAGGER


def angle_at(i, f):
    fs = fall_start(i)
    if f < fs:
        return 0.0
    fe = fs + FALL_DUR
    if f < fe:
        u = (f - fs) / FALL_DUR
        return MAX_ANGLE * u * u
    rs = rise_start(i)
    if f < rs:
        return MAX_ANGLE
    if f < rs + RISE_DUR:
        u = (f - rs) / RISE_DUR
        return MAX_ANGLE * (1.0 - u * u)
    return 0.0


def dom_x(i):
    return -(N_DOM - 1) * SPACING / 2 + i * SPACING


def rot(px, py, th):
    c, s = math.cos(th), math.sin(th)
    return (px * c + py * s, -px * s + py * c)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


DISC_R = 215

DISC_STEPS_REL = [(1.00, (0.18, 0.16, 0.31)), (0.95, (0.20, 0.18, 0.34)),
                (0.89, (0.23, 0.21, 0.39)), (0.82, (0.26, 0.24, 0.44))]
GROOVE_FRAC = 0.49
HIGHLIGHT_FRAC = 0.35


def plank_ys():
    ys = []
    y = TABLE_Y - 52
    while y > -SCREEN_H / 2 + 40:
        ys.append(y)
        y -= 44
    return ys


def hsv(h, s, v):
    h = h % 1.0
    i = int(h * 6)
    f = h * 6 - i
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    i %= 6
    return [(v, t, p), (q, v, p), (p, v, t),
            (p, q, v), (t, p, v), (v, p, q)][i]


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


def poly(t, pts, fill, line=None, width=1):
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(line if line else fill)
    t.fillcolor(fill)
    t.pensize(width)
    t.begin_fill()
    for p in pts[1:]:
        t.pendown()
        t.goto(p[0], p[1])
    t.end_fill()
    t.penup()


def rect(t, x, y, w, h, col):
    poly(t, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], col)


def disc(t, cx, cy, r, col):
    pts = [(cx + r * math.cos(2 * math.pi * k / 20),
            cy + r * math.sin(2 * math.pi * k / 20)) for k in range(20)]
    poly(t, pts, col)


def draw_backdrop():
    t = T["backdrop"]
    # wall gradient bands
    top = SCREEN_H / 2
    bands = 14
    for k in range(bands):
        y0 = TABLE_Y + (top - TABLE_Y) * k / bands
        y1 = TABLE_Y + (top - TABLE_Y) * (k + 1) / bands
        rect(t, -SCREEN_W / 2, y0, SCREEN_W, y1 - y0 + 1,
             lerp((0.16, 0.14, 0.28), BG_TOP, k / (bands - 1)))
    # stage-light disc on the wall behind the dominoes
    for _rf, _dc in DISC_STEPS_REL:
        disc(t, 0, TABLE_Y + DOM_H * 0.55, DISC_R * _rf, _dc)
    # table: bright surface strip then dark body
    rect(t, -SCREEN_W / 2, TABLE_Y - 14, SCREEN_W, 14, (0.48, 0.32, 0.20))
    rect(t, -SCREEN_W / 2, -SCREEN_H / 2, SCREEN_W,
         TABLE_Y - 14 + SCREEN_H / 2, (0.24, 0.16, 0.12))
    # planked front: bevel strip, seam lines, lit surface edge
    rect(t, -SCREEN_W / 2, TABLE_Y - 22, SCREEN_W, 8, (0.34, 0.23, 0.16))
    for _py in plank_ys():
        rect(t, -SCREEN_W / 2, _py, SCREEN_W, 3, (0.17, 0.11, 0.08))
    rect(t, -SCREEN_W / 2, TABLE_Y - 3, SCREEN_W, 3, (0.62, 0.44, 0.28))


def draw_bunting(f):
    t = T["fx"]
    t.clear()
    sway = 5 * math.sin(2 * math.pi * 6 * f / FRAMES)
    y_base = 208
    x0, x1 = -600, 600
    sag = 42
    # string
    t.penup()
    t.pencolor((0.85, 0.80, 0.65))
    t.pensize(2)
    prev = None
    for k in range(25):
        u = k / 24
        x = x0 + (x1 - x0) * u
        y = y_base - sag * 4 * u * (1 - u) + sway * math.sin(math.pi * u)
        if prev is not None:
            t.pendown()
            t.goto(x, y)
        else:
            t.goto(x, y)
        prev = (x, y)
    t.penup()
    # flags
    cols = [(0.95, 0.35, 0.30), (1.00, 0.80, 0.30), (0.30, 0.85, 0.45),
            (0.35, 0.60, 0.95), (0.80, 0.45, 0.90)]
    for k in range(18):
        u = (k + 0.5) / 18
        x = x0 + (x1 - x0) * u
        y = y_base - sag * 4 * u * (1 - u) + sway * math.sin(math.pi * u)
        w2, fh = 26, 44
        poly(t, [(x - w2, y), (x + w2, y), (x, y - fh)], cols[k % 5])


def draw_motes(f):
    t = T["fxm"]
    t.clear()
    for (mx, my, sp) in MOTES:
        x = -640 + ((mx + 640 + sp * f / FRAMES * 1280 * 2) % 1280)
        disc(t, x, my + 4 * math.sin(2 * math.pi * 3 * f / FRAMES + mx),
             2.2, (0.85, 0.78, 0.55))


def draw_dominoes(f):
    t = T["dom"]
    t.clear()
    for i in range(N_DOM):
        th = angle_at(i, f)
        x = dom_x(i)
        piv = (x + DOM_W / 2, TABLE_Y)
        # shadow stretching across the table as it falls
        sh = DOM_H * math.sin(th) * 0.82
        poly(t, [(x - DOM_W / 2 - 4, TABLE_Y + 3),
                 (piv[0] + sh, TABLE_Y + 3),
                 (piv[0] + sh - 10, TABLE_Y - 6),
                 (x - DOM_W / 2 + 2, TABLE_Y - 6)], (0.10, 0.10, 0.16))
        col = hsv(0.02 + 0.80 * i / (N_DOM - 1), 0.72, 0.88)
        dark = (col[0] * 0.55, col[1] * 0.55, col[2] * 0.55)
        corners = []
        for (lx, ly) in [(-DOM_W, 0), (0, 0), (0, DOM_H), (-DOM_W, DOM_H)]:
            rx, ry = rot(lx, ly, th)
            corners.append((piv[0] + rx, piv[1] + ry))
        poly(t, corners, col, dark, 3)
        # centre groove between the pip rows + lit top edge
        _g1 = rot(-DOM_W + 5, GROOVE_FRAC * DOM_H, th)
        _g2 = rot(-5, GROOVE_FRAC * DOM_H, th)
        t.penup()
        t.goto(piv[0] + _g1[0], piv[1] + _g1[1])
        t.pencolor(dark)
        t.pensize(3)
        t.pendown()
        t.goto(piv[0] + _g2[0], piv[1] + _g2[1])
        t.penup()
        _h1 = rot(-DOM_W + 3, DOM_H - 4, th)
        _h2 = rot(-3, DOM_H - 4, th)
        t.penup()
        t.goto(piv[0] + _h1[0], piv[1] + _h1[1])
        t.pencolor(lerp(col, WHITE, HIGHLIGHT_FRAC))
        t.pensize(4)
        t.pendown()
        t.goto(piv[0] + _h2[0], piv[1] + _h2[1])
        t.penup()
        # face dots
        for ly in (DOM_H * 0.68, DOM_H * 0.30):
            rx, ry = rot(-DOM_W / 2, ly, th)
            disc(t, piv[0] + rx, piv[1] + ry, 8, WHITE)
        # landing sparkle
        land = fall_start(i) + FALL_DUR
        age = f - land
        if 0 <= age < 12:
            rx, ry = rot(0, DOM_H, MAX_ANGLE)
            cxp, cyp = piv[0] + rx, piv[1] + ry
            rr = 6 + age * 2.2
            fade = 1 - age / 12
            for a in range(6):
                ang = a * math.pi / 3 + age * 0.3
                poly(t, [(cxp, cyp),
                         (cxp + rr * math.cos(ang), cyp + rr * math.sin(ang)),
                         (cxp + rr * 0.45 * math.cos(ang + 0.5),
                          cyp + rr * 0.45 * math.sin(ang + 0.5))],
                     lerp(GOLD, (1, 1, 1), fade * 0.4))


def draw_hud():
    t = T["hud"]
    text(t, 0, 300, "DOMINO WAVE", 34, GOLD)
    text(t, 0, 262, "topple, rest, rise again", 16, WHITE)
    text(t, 0, -332, "13 dominoes · falls left to right · rises right to left",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG_TOP)
    turtle.tracer(0)
    for key in ("backdrop", "dom", "fx", "fxm", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud()
    for f in range(FRAMES):
        draw_dominoes(f)
        draw_bunting(f)
        draw_motes(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
