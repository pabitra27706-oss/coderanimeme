# Video-019 LONG - Langton's Ant (landscape 1280x720)
# One tiny ant, two simple rules: on white turn right and flip
# the cell black; on black turn left and flip it white. Chaos
# blooms into a repeating diagonal "highway". Toroidal grid, so
# the ant wraps around the edges and never leaves the screen.
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
STEPS_PER_FRAME = 5
WIPE_FRAMES = 45                  # field cleared again over these frames
SEED = 2026
BG = (0.05, 0.06, 0.12)
FIELD = (0.90, 0.90, 0.94)
CELL_COL = (0.07, 0.07, 0.11)
GRID_DOT = (0.72, 0.74, 0.82)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
RED = (1.00, 0.25, 0.25)
COLS, ROWS, CELL = 66, 38, 13
LEFT, TOP = -620, 235
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]      # N E S W
FRAME = [0]
T = {}
WIPED = [0]


def simulate(n_steps):
    """Run the ant rule for n_steps from a blank grid (torus)."""
    black = set()
    c, r, d = COLS // 2, ROWS // 2, 0
    flips = 0
    for _ in range(n_steps):
        if (c, r) in black:
            black.discard((c, r))
            d = (d - 1) % 4                     # black: turn left
        else:
            black.add((c, r))
            d = (d + 1) % 4                     # white: turn right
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
    """One rule step; redraws the flipped cell immediately."""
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


def draw_ant(state, f):
    _black, c, r, d = state
    t = T["ant"]
    t.clear()
    x, y = cell_xy(c, r)
    cx, cy = x + CELL / 2, y + CELL / 2
    # pulsing glow ring under the ant (whole cycles per loop)
    rad = 5 + 3 * math.sin(math.tau * 3 * f / FRAMES)
    t.penup()
    t.goto(cx, cy - rad * 1.6)
    t.pencolor(lerp(BG, GOLD, 0.8))
    t.pensize(2)
    t.pendown()
    t.circle(rad * 1.6)
    t.penup()
    # body arrow pointing along heading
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
    t.dot(max(4, CELL // 2), RED)
    t.goto(cx, cy)
    t.dot(10, WHITE)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def counter(state, steps_done):
    t = T["score"]
    t.clear()
    black, _c, _r, d = state
    names = "NESW"
    text(t, 445, -58, "filled cells: %d" % len(black), 22, WHITE)
    text(t, 445, -108, "steps: %d" % steps_done, 22, GOLD)
    text(t, 445, -158, "ant heading: %s" % names[d], 22, WHITE)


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
    b.goto(270, -255)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(620, -255)
    b.goto(620, 150)
    b.goto(270, 150)
    b.goto(270, -255)
    b.penup()
    text(b, 445, 102, "ANT RULES", 26, GOLD)
    text(b, 445, -205, "white: turn right, flip black", 16, WHITE)
    text(b, 445, -232, "black: turn left, flip white", 16, WHITE)
    text(b, -191, 292, "LANGTON'S ANT", 34, GOLD)
    text(b, -191, 258, "two tiny rules, endless surprise", 17,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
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
