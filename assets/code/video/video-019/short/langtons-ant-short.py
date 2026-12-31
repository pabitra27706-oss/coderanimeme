# Video-019 SHORT - Langton's Ant (portrait 720x1280)
# ~27 seconds. One ant, two rules: white -> turn right, flip
# black; black -> turn left, flip white. Chaos blooms across a
# tall field; the ant wraps around the edges (toroidal grid).
import math
import time
import turtle

FRAMES, SLEEP = 600, 0.045
STEPS_PER_FRAME = 4
WIPE_FRAMES = 35                  # field cleared again over these frames
SEED = 2026
BG = (0.05, 0.06, 0.12)
FIELD = (0.90, 0.90, 0.94)
CELL_COL = (0.07, 0.07, 0.11)
GRID_DOT = (0.72, 0.74, 0.82)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
RED = (1.00, 0.25, 0.25)
COLS, ROWS, CELL = 29, 40, 20
LEFT, TOP = -290, 460
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]
FRAME = [0]
T = {}
WIPED = [0]


def simulate(n_steps):
    black = set()
    c, r, d = COLS // 2, ROWS // 2, 0
    flips = 0
    for _ in range(n_steps):
        if (c, r) in black:
            black.discard((c, r))
            d = (d - 1) % 4
        else:
            black.add((c, r))
            d = (d + 1) % 4
        flips += 1
        dc, dr = DIRS[d]
        c = (c + dc) % COLS
        r = (r + dr) % ROWS
    return {"black": black, "ant": (c, r, d), "flips": flips}


def cell_xy(c, r):
    return (LEFT + c * CELL, TOP - (r + 1) * CELL)


def fill_cell(t, c, r, colour):
    x, y = cell_xy(c, r)
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.goto(x + CELL, y)
    t.goto(x + CELL, y + CELL)
    t.goto(x, y + CELL)
    t.goto(x, y)
    t.end_fill()
    t.penup()


def wipe_rows(target):
    """Repaint the top rows in field colour: the pattern clears itself
    from the top down over the last WIPE_FRAMES frames, so the loop
    point hands a clean field back to frame 1."""
    while WIPED[0] < target:
        r = WIPED[0]
        for c in range(COLS):
            fill_cell(T["cells"], c, r, FIELD)
        WIPED[0] = r + 1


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


def step_ant(state):
    black, c, r, d = state
    if (c, r) in black:
        black.discard((c, r))
        fill_cell(T["cells"], c, r, FIELD)
        d = (d - 1) % 4
    else:
        black.add((c, r))
        fill_cell(T["cells"], c, r, CELL_COL)
        d = (d + 1) % 4
    dc, dr = DIRS[d]
    return (black, (c + dc) % COLS, (r + dr) % ROWS, d)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def draw_ant(state, f):
    _black, c, r, d = state
    t = T["ant"]
    t.clear()
    x, y = cell_xy(c, r)
    cx, cy = x + CELL / 2, y + CELL / 2
    rad = 6 + 4 * math.sin(math.tau * 3 * f / FRAMES)
    t.penup()
    t.goto(cx, cy - rad * 1.6)
    t.pencolor(lerp(BG, GOLD, 0.8))
    t.pensize(2)
    t.pendown()
    t.circle(rad * 1.6)
    t.penup()
    dc, dr = DIRS[d]
    hx, hy = cx + dc * CELL * 0.50, cy - dr * CELL * 0.50
    bx1, by1 = cx - dc * CELL * 0.34 - dr * CELL * 0.34, \
        cy + dr * CELL * 0.34 - dc * CELL * 0.34
    bx2, by2 = cx - dc * CELL * 0.34 + dr * CELL * 0.34, \
        cy + dr * CELL * 0.34 + dc * CELL * 0.34
    t.penup()
    t.goto(bx1, by1)
    t.pencolor(RED)
    t.fillcolor(RED)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.goto(hx, hy)
    t.goto(bx2, by2)
    t.goto(bx1, by1)
    t.end_fill()
    t.penup()
    t.goto(hx, hy)
    t.dot(max(5, CELL // 2), RED)
    t.goto(cx, cy)
    t.dot(12, WHITE)


def counter(state, steps_done):
    t = T["score"]
    t.clear()
    black, _c, _r, d = state
    names = "NESW"
    text(t, 0, -478, "filled cells: %d" % len(black), 22, WHITE)
    text(t, 0, -522, "steps: %d" % steps_done, 22, GOLD)
    text(t, 0, -566, "ant heading: %s" % names[d], 22, WHITE)


def static_art():
    t = T["field"]
    x1 = LEFT + COLS * CELL
    y1 = TOP - ROWS * CELL
    t.penup()
    t.goto(LEFT, y1)
    t.pencolor(FIELD)
    t.fillcolor(FIELD)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.goto(x1, y1)
    t.goto(x1, TOP)
    t.goto(LEFT, TOP)
    t.goto(LEFT, y1)
    t.end_fill()
    t.penup()
    for c in range(1, COLS):
        for r in range(1, ROWS):
            t.goto(LEFT + c * CELL, TOP - r * CELL)
            t.dot(2, GRID_DOT)
    b = T["header"]
    b.penup()
    b.goto(LEFT, y1)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(x1, y1)
    b.goto(x1, TOP)
    b.goto(LEFT, TOP)
    b.goto(LEFT, y1)
    b.penup()
    b.penup()
    b.goto(-310, -610)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(310, -610)
    b.goto(310, -405)
    b.goto(-310, -405)
    b.goto(-310, -610)
    b.penup()
    text(b, 0, -442, "ANT RULES", 24, GOLD)
    text(b, 0, 585, "LANGTON'S ANT", 36, GOLD)
    text(b, 0, 548, "two tiny rules, endless surprise", 17,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("field", "cells", "ant", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    state = (set(), COLS // 2, ROWS // 2, 0)
    steps_done = 0
    wipe_start = FRAMES - WIPE_FRAMES
    for f in range(FRAMES):
        if f < wipe_start:
            for _ in range(STEPS_PER_FRAME):
                state = step_ant(state)
                steps_done += 1
            if f % 15 == 0:
                counter(state, steps_done)
        else:
            done = f - wipe_start + 1
            wipe_rows(int(round(ROWS * done / WIPE_FRAMES)))
        draw_ant(state, f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
