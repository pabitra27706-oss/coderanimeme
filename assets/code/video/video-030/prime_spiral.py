# Video-030 LONG - Prime Spiral (landscape 1280x720)
# The Ulam spiral: natural numbers wind outward from the
# centre; every prime cell lights gold as the spiral reaches
# it. Cells are drawn once, incrementally, as revealed.
# Restart-type loop: the spiral completes, primes twinkle
# through the hold, then the revealed cells are wiped away
# over the last WIPE frames (the ghost grid comes back on top
# and the counter dissolves), so the wrap meets a near-empty
# grid - not a hard cut from a full spiral.
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
CENTRE = (215, -8)
CELL = 15
GRID_HALF = 20
MAXN = (2 * GRID_HALF + 1) ** 2
DRAW_END = 950
WIPE = 70                     # reveal wipe before the restart
FADE_IN = 18                  # the counter is blank for these frames
BG = (0.05, 0.06, 0.16)
GRID_BG = (0.03, 0.04, 0.11)
GOLD = (1.00, 0.78, 0.28)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
PATH_COL = (0.30, 0.34, 0.52)
CORE_COL = (1.00, 0.90, 0.55)
COMP_COL = (0.44, 0.48, 0.65)
GHOST_COL = (0.15, 0.17, 0.27)
FRAME = [0]
T = {}


def build_spiral(maxn):
    """Ulam spiral grid positions for numbers 1..maxn (index n-1)."""
    pos = [(0, 0)]
    x = y = 0
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    step_len = 1
    di = 0
    while len(pos) < maxn:
        for _ in range(2):
            dx, dy = dirs[di % 4]
            di += 1
            for _ in range(step_len):
                x += dx
                y += dy
                pos.append((x, y))
                if len(pos) >= maxn:
                    return pos
        step_len += 1
    return pos


def build_primes(maxn):
    is_p = [True] * (maxn + 1)
    is_p[0] = is_p[1] = False
    for i in range(2, int(maxn ** 0.5) + 1):
        if is_p[i]:
            for j in range(i * i, maxn + 1, i):
                is_p[j] = False
    prefix = [0] * (maxn + 1)
    for n in range(1, maxn + 1):
        prefix[n] = prefix[n - 1] + (1 if is_p[n] else 0)
    return is_p, prefix


POS = build_spiral(MAXN)
ISPRIME, PREFIX = build_primes(MAXN)
PRIMES_LIST = [n for n in range(1, MAXN + 1) if ISPRIME[n]]
LASTP = [0] * (MAXN + 1)
for _n in range(1, MAXN + 1):
    LASTP[_n] = _n if ISPRIME[_n] else LASTP[_n - 1]


def cell_px(n):
    gx, gy = POS[n - 1]
    return (CENTRE[0] + gx * CELL, CENTRE[1] + gy * CELL)


def revealed_at(f):
    if f >= DRAW_END:
        return MAXN
    return 1 + (MAXN - 1) * f // DRAW_END


def wipe_frac(f):
    """0 while the spiral lives, 1 by the last frame: the cells are
    wiped away top-down so the wrap meets the near-empty grid that
    frame 1 shows."""
    start = FRAMES - WIPE
    if f < start:
        return 0.0
    return min(1.0, (f - start + 1) / float(WIPE))


def counter_fade(f):
    """Counter appears just after the restart and dissolves with the
    wipe, so neither the first nor the last frame carries a counter."""
    if f < FADE_IN:
        return 0.0
    k = min(1.0, (f - FADE_IN) / 20.0)
    w = wipe_frac(f)
    if w > 0.0:
        k = min(k, 1.0 - w)
    return k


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
    t.penup()
    t.goto(x, y)
    t.dot(size, col)
    t.penup()


def fill_rect(t, x0, y0, x1, y1, col):
    t.penup()
    t.goto(x0, y0)
    t.pencolor(col)
    t.fillcolor(col)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.goto(x1, y0)
    t.goto(x1, y1)
    t.goto(x0, y1)
    t.goto(x0, y0)
    t.end_fill()
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_backdrop():
    t = T["backdrop"]
    for n in range(1, MAXN + 1):
        x, y = cell_px(n)
        dot_at(t, x, y, 2, GHOST_COL)
    half = GRID_HALF * CELL + 12
    x0, y0 = CENTRE[0] - half, CENTRE[1] - half
    t.penup()
    t.goto(x0, y0)
    t.pencolor((0.30, 0.34, 0.50))
    t.pensize(2)
    t.pendown()
    t.goto(x0 + 2 * half, y0)
    t.goto(x0 + 2 * half, y0 + 2 * half)
    t.goto(x0, y0 + 2 * half)
    t.goto(x0, y0)
    t.penup()


def draw_hud_static():
    t = T["hud"]
    text(t, -430, 305, "PRIME SPIRAL", 30, GOLD)
    text(t, -430, 272, "primes hide in the spiral", 15, WHITE)
    dot_at(t, -548, -28, 9, GOLD)
    dot_at(t, -548, -28, 4, CORE_COL)
    text(t, -468, -35, "prime", 14, WHITE)
    dot_at(t, -548, -62, 5, COMP_COL)
    text(t, -442, -69, "not prime", 14, WHITE)
    text(t, -430, -140, "watch the gold line up", 14, WHITE)
    text(t, -430, -162, "on diagonal streaks", 14, WHITE)
    text(t, 0, -332, "Ulam spiral \u00b7 gold = prime \u00b7 1,681 numbers", 13, DIM)


def reveal_upto(state, f):
    """Draw newly revealed cells; state = [drawn_count, recent_primes]."""
    target = revealed_at(f)
    cells = T["cells"]
    path = T["path"]
    while state[0] < target:
        n = state[0] + 1
        x, y = cell_px(n)
        if n > 1:
            px, py = cell_px(n - 1)
            path.penup()
            path.goto(px, py)
            path.pencolor(PATH_COL)
            path.pensize(2)
            path.pendown()
            path.goto(x, y)
            path.penup()
        if n == 1:
            dot_at(cells, x, y, 9, WHITE)
        elif ISPRIME[n]:
            dot_at(cells, x, y, 9, GOLD)
            dot_at(cells, x, y, 4, CORE_COL)
            state[1].append((n, f))
        else:
            dot_at(cells, x, y, 5, COMP_COL)
        state[0] = n


def draw_wipe(f):
    """Wipe the revealed cells away top-down, then repaint the ghost
    grid dots on top so the empty grid still reads as a grid."""
    w = wipe_frac(f)
    if w <= 0.0:
        return
    half = GRID_HALF * CELL
    x0, y0 = CENTRE[0] - half, CENTRE[1] - half
    ytop = y0 + 2 * half
    y1 = ytop - 2 * half * w
    for key in ("path", "cells"):
        # cover past the outermost ring on every side, otherwise the
        # edge row/column of cells survives the wipe
        fill_rect(T[key], x0 - 7, y1 - 7, x0 + 2 * half + 7, ytop + 7, GRID_BG)
    top = T["top"]
    top.clear()
    for n in range(1, MAXN + 1):
        x, y = cell_px(n)
        if y >= y1:
            dot_at(top, x, y, 2, GHOST_COL)


def draw_fx(f, state):
    t = T["fx"]
    t.clear()
    if wipe_frac(f) > 0.0:
        return
    drawn, recent = state
    if f < DRAW_END and drawn >= 1:
        x, y = cell_px(drawn)
        t.penup()
        t.goto(x, y - 11)
        t.pencolor(WHITE)
        t.pensize(2)
        t.pendown()
        t.circle(11)
        t.penup()
    keep = []
    for (n, f0) in recent:
        age = f - f0
        if age <= 12:
            keep.append((n, f0))
            x, y = cell_px(n)
            r = 5 + age * 0.9
            t.penup()
            t.goto(x, y - r)
            t.pencolor(lerp(GOLD, BG, min(age / 16, 0.75)))
            t.pensize(2)
            t.pendown()
            t.circle(r)
            t.penup()
    state[1] = keep
    if f >= DRAW_END:
        for idx, n in enumerate(PRIMES_LIST):
            if (idx * 7 + (f - DRAW_END)) % 60 < 10:
                x, y = cell_px(n)
                dot_at(t, x, y, 11, (1.00, 0.85, 0.45))


def draw_counter(f):
    t = T["counter"]
    t.clear()
    k = counter_fade(f)
    if k <= 0.02:
        return
    n = revealed_at(f)
    text(t, -430, 150, "n = {:,}".format(n), 30, lerp(GRID_BG, WHITE, k))
    text(t, -430, 108, "primes found: {}".format(PREFIX[n]), 18,
         lerp(GRID_BG, GOLD, k))
    text(t, -430, 68, "latest prime: {}".format(LASTP[n]), 16,
         lerp(GRID_BG, WHITE, k))
    text(t, -430, 38, "{}% prime so far".format(
        round(100.0 * PREFIX[n] / max(1, n))), 14,
        lerp(GRID_BG, DIM, k))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(GRID_BG)
    turtle.tracer(0)
    for key in ("backdrop", "path", "cells", "fx", "counter", "hud", "top"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud_static()
    state = [0, []]
    for f in range(FRAMES):
        reveal_upto(state, f)
        draw_wipe(f)
        draw_fx(f, state)
        draw_counter(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
