# Video-038 LONG - Game of Life (landscape 1280x720)
# Conway's Game of Life on a toroidal grid, seeded with an
# R-pentomino (chaos), a glider (a traveller that wraps around
# the edges), a blinker and a block. It evolves forward, then
# rewinds through the stored generations back to the exact seed
# - a seamless ping-pong loop. Newborn cells flash gold;
# survivors age from green through blue to violet.
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
NX, NY = 44, 24
CELL = 23
CENTRE = (0, -32)
GEN_FRAMES = 4
FWD = 150
HUD_X = 612
BG = (0.05, 0.05, 0.11)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
T = {}
SEED_DEFS = [
    # R-pentomino (chaotic growth)
    ([(1, 0), (2, 0), (0, 1), (1, 1), (1, 2)], 8, 1),
    # glider (diagonal traveller, wraps the torus)
    ([(1, 2), (2, 1), (0, 0), (1, 0), (2, 0)], 6, 18),
    # blinker (period-2 oscillator)
    ([(0, 0), (1, 0), (2, 0)], 38, 4),
    # block (still life)
    ([(0, 0), (1, 0), (0, 1), (1, 1)], 40, 20),
]


def build_seed():
    cells = set()
    for offsets, dx, dy in SEED_DEFS:
        for (x, y) in offsets:
            cells.add(((dx + x) % NX, (dy + y) % NY))
    return frozenset(cells)


SEED_CELLS = build_seed()


def neighbours(x, y):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                yield ((x + dx) % NX, (y + dy) % NY)


def step_states(live, ages):
    counts = {}
    for (x, y) in live:
        for nb in neighbours(x, y):
            counts[nb] = counts.get(nb, 0) + 1
    new_live, new_ages = set(), {}
    for cell, cnt in counts.items():
        if cnt == 3 or (cnt == 2 and cell in live):
            new_live.add(cell)
            new_ages[cell] = ages.get(cell, -1) + 1
    return frozenset(new_live), new_ages


def build_history():
    states = [SEED_CELLS]
    ages_hist = [{c: 0 for c in SEED_CELLS}]
    live, ages = SEED_CELLS, ages_hist[0]
    for _ in range(FWD):
        live, ages = step_states(live, ages)
        states.append(live)
        ages_hist.append(ages)
    return states, ages_hist


STATES, AGES = build_history()


def disp_index(f):
    g = (f // GEN_FRAMES) % (2 * FWD)
    return g if g <= FWD else 2 * FWD - g


def age_colour(a):
    if a <= 0:
        return (0.98, 0.94, 0.72)
    if a == 1:
        return (0.55, 0.95, 0.55)
    if a == 2:
        return (0.30, 0.85, 0.65)
    if a <= 5:
        return (0.25, 0.70, 0.85)
    if a <= 10:
        return (0.35, 0.50, 0.95)
    return (0.58, 0.42, 0.92)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def text(t, x, y, words, size, colour, align="center"):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align=align, font=("Arial", size, "bold"))
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def rect(t, x, y, w, h, col, line=None, width=1):
    t.penup()
    t.goto(x, y)
    t.pencolor(line if line else col)
    t.fillcolor(col)
    t.pensize(width)
    t.begin_fill()
    t.pendown()
    t.goto(x + w, y)
    t.goto(x + w, y + h)
    t.goto(x, y + h)
    t.goto(x, y)
    t.end_fill()
    t.penup()


def panel_xy():
    return (CENTRE[0] - NX * CELL / 2, CENTRE[1] - NY * CELL / 2)


def draw_backdrop():
    t = T["backdrop"]
    x0, y0 = panel_xy()
    rect(t, x0 - 10, y0 - 10, NX * CELL + 20, NY * CELL + 20,
         (0.16, 0.18, 0.28))
    rect(t, x0 - 4, y0 - 4, NX * CELL + 8, NY * CELL + 8,
         (0.07, 0.09, 0.15))
    # faint empty-cell squares so the grid reads clearly
    for gx in range(NX):
        for gy in range(NY):
            rect(t, x0 + gx * CELL + 1, y0 + gy * CELL + 1,
                 CELL - 2, CELL - 2, (0.09, 0.11, 0.19))


def draw_cells(f):
    t = T["cells"]
    t.clear()
    g = disp_index(f)
    prev_g = disp_index(max(0, f - GEN_FRAMES)) if f >= GEN_FRAMES else None
    prev = STATES[prev_g] if prev_g is not None else frozenset()
    ages = AGES[g]
    x0, y0 = panel_xy()
    for (cx, cy) in STATES[g]:
        col = age_colour(ages.get((cx, cy), 0))
        if (cx, cy) not in prev:
            col = lerp(col, GOLD, 0.55)
        rect(t, x0 + cx * CELL + 2, y0 + cy * CELL + 2,
             CELL - 4, CELL - 4, col)


def draw_hud(f):
    t = T["hud"]
    t.clear()
    g = disp_index(f)
    rewind = (f // GEN_FRAMES) % (2 * FWD) > FWD
    text(t, -470, 305, "GAME OF LIFE", 30, GOLD)
    text(t, -470, 272, "born, survive, die - then rewind", 14, WHITE)
    # right-aligned at HUD_X so the counter can never be clipped at the
    # right edge of the 1280 px canvas, whatever the text length is
    text(t, HUD_X, 305, "GEN %03d%s" % (g, " << rewind" if rewind else ""),
         18, GOLD if not rewind else DIM, "right")
    text(t, HUD_X, 272, "cells %d" % len(STATES[g]), 14, WHITE, "right")
    text(t, 0, -332, "toroidal grid \u00b7 R-pentomino chaos \u00b7 glider wraps the edges",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "cells", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    for f in range(FRAMES):
        draw_cells(f)
        draw_hud(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
