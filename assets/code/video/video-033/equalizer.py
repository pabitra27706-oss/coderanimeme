# Video-033 LONG - Equalizer (landscape 1280x720)
# A music visualizer with no audio: 24 bars dance to a
# synthetic beat (sum of integer-cycle harmonics per bar),
# a kick envelope pumps the low bands, and gold peak caps
# lag and fall behind the bar tops. Every height is analytic
# and periodic, so frame 1200 is exactly frame 0 (seamless).
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
N_BARS = 24
BAR_W = 30
BAR_GAP = 14
BASE_Y = -215
MAX_H = 470
BEATS = 80
WAVE_LAPS = 3
WHITE_WAVE_COL = (1.00, 1.00, 1.00)
WAVE_SHADE = 0.75
BG = (0.05, 0.05, 0.12)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
T = {}
RNG = random.Random(SEED + 77)
FREQS = [RNG.randint(6, 40) for _ in range(N_BARS)]
PHASES = [[RNG.uniform(0, 2 * math.pi) for _ in range(3)]
          for _ in range(N_BARS)]


def kick_env(f):
    return (0.5 + 0.5 * math.cos(2 * math.pi * BEATS * f / FRAMES)) ** 6


def bar_height(i, f):
    fr = FREQS[i]
    p = PHASES[i]
    s1 = math.sin(2 * math.pi * fr * f / FRAMES + p[0])
    s2 = math.sin(2 * math.pi * 2 * fr * f / FRAMES + p[1])
    s3 = math.sin(2 * math.pi * (3 * fr + 1) * f / FRAMES + p[2])
    s = (s1 + 0.55 * s2 + 0.30 * s3) / 1.85
    kw = max(0.0, 1.0 - i / (N_BARS * 0.45))
    h = 0.52 + 0.42 * s + 0.20 * kick_env(f) * kw
    return max(0.06, min(1.0, h))


def wave_band(i, f):
    # bright band sweeping left-to-right, WAVE_LAPS full trips per run
    return (0.5 + 0.5 * math.cos(
        2 * math.pi * (WAVE_LAPS * f / FRAMES - i / N_BARS))) ** 4


def wave_boost(i, f):
    w = wave_band(i, f)
    keep = 1.0 - w * WAVE_SHADE
    return tuple(min(1.0, max(0.0, c * keep)) for c in WHITE_WAVE_COL)


def wave_tint(col, i, f):
    w = wave_band(i, f)
    return tuple(min(1.0, max(0.0, c - w * WAVE_SHADE)) for c in col)


def peak_at(i, f):
    return max(bar_height(i, f),
               bar_height(i, (f - 6) % FRAMES) * 0.965,
               bar_height(i, (f - 14) % FRAMES) * 0.92,
               bar_height(i, (f - 24) % FRAMES) * 0.86,
               bar_height(i, (f - 38) % FRAMES) * 0.78)


def grad_colour(h):
    if h < 0.55:
        t = h / 0.55
        a, b = (0.25, 0.95, 0.55), (1.00, 0.85, 0.25)
    else:
        t = (h - 0.55) / 0.45
        a, b = (1.00, 0.85, 0.25), (0.98, 0.30, 0.25)
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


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


def rect(t, x, y, w, h, col):
    t.penup()
    t.goto(x, y)
    t.pencolor(col)
    t.fillcolor(col)
    t.begin_fill()
    t.pendown()
    t.goto(x + w, y)
    t.goto(x + w, y + h)
    t.goto(x, y + h)
    t.goto(x, y)
    t.end_fill()
    t.penup()


def bar_x(i):
    total = N_BARS * (BAR_W + BAR_GAP) - BAR_GAP
    return -total / 2 + i * (BAR_W + BAR_GAP)


def draw_backdrop():
    t = T["backdrop"]
    # faint vertical grid lines behind the bars
    t.pencolor((0.12, 0.12, 0.22))
    t.pensize(1)
    for k in range(9):
        gy = BASE_Y + MAX_H * k / 8
        t.penup()
        t.goto(-560, gy)
        t.pendown()
        t.goto(560, gy)
        t.penup()
    # glowing baseline
    t.pencolor((0.35, 0.45, 0.75))
    t.pensize(3)
    t.penup()
    t.goto(-560, BASE_Y)
    t.pendown()
    t.goto(560, BASE_Y)
    t.penup()


SEG_H, SEG_GAP = 16, 4
GHOST = (0.10, 0.12, 0.22)


def draw_bars(f):
    t = T["bars"]
    t.clear()
    step = SEG_H + SEG_GAP
    nseg = int(MAX_H / step)
    for i in range(N_BARS):
        h = bar_height(i, f)
        lit = int(h * nseg)
        x = bar_x(i)
        for s in range(nseg):
            if s < lit:
                col = wave_tint(grad_colour((s + 1) / nseg), i, f)
            else:
                col = GHOST
            rect(t, x, BASE_Y + s * step, BAR_W, SEG_H, col)
        # gold peak-hold marker
        pk = peak_at(i, f) * MAX_H
        rect(t, x - 2, BASE_Y + pk, BAR_W + 4, 5, GOLD)


def draw_hud():
    t = T["hud"]
    text(t, -430, 305, "EQUALIZER", 32, GOLD)
    text(t, -430, 272, "music you can see", 15, WHITE)
    text(t, 430, 305, "peak-hold caps", 14, DIM)
    text(t, 0, -332, "24 bands · synthetic beat · gold caps fall slow",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "bars", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud()
    for f in range(FRAMES):
        draw_bars(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
