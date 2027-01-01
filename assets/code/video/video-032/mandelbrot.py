# Video-032 LONG - Mandelbrot (landscape 1280x720)
# The Mandelbrot set, computed once at startup into a dot
# field. Per frame: a bright band sweeps smoothly through the
# escape-time bands (the band edge moves every single frame
# instead of jumping one whole band every 15) and a gold probe
# rides the main cardioid edge, its trail fading behind it.
# Seamless: band and probe both complete whole cycles per run
# (frame 1200 == frame 0).
import colorsys
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
PANEL_C = (140, -20)
PANEL_HW, PANEL_HH = 330, 252
NX, NY = 110, 84
VIEW_RE = (-2.15, 0.85)
VIEW_IM = (-1.15, 1.15)
MAX_ITER = 90
WAVE_K = 13
WAVE_VMIN = 6
WAVE_CYCLES = 24
BAND_WIDTH = 2.2
PROBE_T0 = 0.6
DOT = 6
BG = (0.04, 0.05, 0.13)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
INSIDE_COL = (0.10, 0.11, 0.24)
WAVE_COL = (1.00, 0.80, 0.30)
FRAME = [0]
T = {}


def escape_count(re_, im_):
    zr = zi = 0.0
    for k in range(MAX_ITER):
        zr, zi = zr * zr - zi * zi + re_, 2 * zr * zi + im_
        if zr * zr + zi * zi > 4.0:
            return k
    return MAX_ITER


def cell_complex(i, j):
    u = i / (NX - 1)
    v = j / (NY - 1)
    return (VIEW_RE[0] + u * (VIEW_RE[1] - VIEW_RE[0]),
            VIEW_IM[0] + v * (VIEW_IM[1] - VIEW_IM[0]))


def complex_to_px(re_, im_):
    u = (re_ - VIEW_RE[0]) / (VIEW_RE[1] - VIEW_RE[0])
    v = (im_ - VIEW_IM[0]) / (VIEW_IM[1] - VIEW_IM[0])
    return (PANEL_C[0] + (u - 0.5) * 2 * PANEL_HW,
            PANEL_C[1] + (v - 0.5) * 2 * PANEL_HH)


def base_colour(v):
    if v >= MAX_ITER:
        return INSIDE_COL
    t = v / MAX_ITER
    return colorsys.hsv_to_rgb((0.60 - 0.45 * t) % 1.0, 0.85, 0.94)


def wave_pos(f):
    """Continuous band position in escape-time units (whole cycles:
    WAVE_K * WAVE_CYCLES per run, so frame FRAMES == frame 0)."""
    return WAVE_K * WAVE_CYCLES * f / float(FRAMES - 1)


def probe_complex(f):
    t = PROBE_T0 + 2 * math.pi * (f % FRAMES) / FRAMES
    return (math.cos(t) / 2 - math.cos(2 * t) / 4,
            math.sin(t) / 2 - math.sin(2 * t) / 4)


def probe_px(f):
    return complex_to_px(*probe_complex(f))


GRID_V = []
GRID_C = []
GRID_XY = []
for j in range(NY):
    for i in range(NX):
        v = escape_count(*cell_complex(i, j))
        GRID_V.append(v)
        GRID_C.append(base_colour(v))
        GRID_XY.append(complex_to_px(*cell_complex(i, j)))
# only escape-time cells carry the band; inside cells stay flat
BAND_IDX = [idx for idx, v in enumerate(GRID_V)
            if WAVE_VMIN <= v < MAX_ITER]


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


def dot_at(t, x, y, size, col):
    # set the pen colour too: dot(size, colour) then looks identical in
    # every renderer instead of inheriting the last stroke colour
    t.pencolor(col)
    t.fillcolor(col)
    t.penup()
    t.goto(x, y)
    t.dot(size, col)
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_field():
    t = T["backdrop"]
    for idx, (x, y) in enumerate(GRID_XY):
        dot_at(t, x, y, DOT, GRID_C[idx])
    x0, y0 = PANEL_C[0] - PANEL_HW, PANEL_C[1] - PANEL_HH
    t.penup()
    t.goto(x0, y0)
    t.pencolor((0.55, 0.62, 0.82))
    t.pensize(2)
    t.pendown()
    t.goto(x0 + 2 * PANEL_HW, y0)
    t.goto(x0 + 2 * PANEL_HW, y0 + 2 * PANEL_HH)
    t.goto(x0, y0 + 2 * PANEL_HH)
    t.goto(x0, y0)
    t.penup()


def draw_wave(f):
    """Smooth travelling band: each escape-time dot is brightened by a
    bell curve around the current band position, so the band slides a
    little every frame instead of jumping a whole band every 15."""
    t = T["fx"]
    t.clear()
    pos = wave_pos(f)
    for idx in BAND_IDX:
        d = ((GRID_V[idx] - pos) % WAVE_K)
        if d > WAVE_K / 2.0:
            d -= WAVE_K
        k = 1.0 - abs(d) / BAND_WIDTH
        if k <= 0.04:
            continue
        x, y = GRID_XY[idx]
        dot_at(t, x, y, DOT, lerp(GRID_C[idx], WAVE_COL, k * k))


def draw_probe(f):
    t = T["fx"]
    for s in range(14, 0, -1):
        x, y = probe_px(f - 3 * s)
        col = lerp(BG, GOLD, 1.0 - s / 15)
        dot_at(t, x, y, max(2, 7 - s // 3), col)
    x, y = probe_px(f)
    t.penup()
    t.goto(x, y - 12)
    t.pencolor(GOLD)
    t.pensize(2)
    t.pendown()
    t.circle(12)
    t.penup()
    dot_at(t, x, y, 5, WHITE)


def draw_counter(f):
    t = T["counter"]
    t.clear()
    re_, im_ = probe_complex(f)
    sign = "+" if im_ >= 0 else "-"
    words = "c = ({:.2f} {} {:.2f}i)".format(re_, sign, abs(im_))
    text(t, -430, 130, words, 19, WHITE)
    text(t, -430, 92, "z -> z^2 + c, iterated", 15, GOLD)


def draw_hud_static():
    t = T["hud"]
    text(t, -430, 305, "MANDELBROT", 30, GOLD)
    text(t, -430, 272, "the fractal zoo, on one screen", 15, WHITE)
    text(t, -190, -332, "gold probe rides the cardioid edge", 13, DIM)
    text(t, 430, -332, "bright bands = equal escape times", 13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "fx", "counter", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_field()
    draw_hud_static()
    for f in range(FRAMES):
        draw_wave(f)
        draw_probe(f)
        draw_counter(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
