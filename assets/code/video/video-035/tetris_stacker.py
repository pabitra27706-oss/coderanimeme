# Video-035 LONG - Tetris Stacker (landscape 1280x720)
# Simplified Tetris: ten tetrominoes drop one by one into a
# well (each falls straight down in its column - no steering),
# stack into a perfect 4-row block, flash, sweep the finished
# rows away, and clear. The second cycle plays the mirror
# image, so the run ends with an empty well exactly as it
# began (seamless restart).
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
COLS, ROWS = 10, 16
CELL = 30
WELL_X0 = -150
FLOOR_Y = -270
PIECE_FRAMES, FALL_FRAMES = 60, 44
FLASH_BLINK, FLASH_SWEEP = 6, 10
CYCLES = 2
BG = (0.05, 0.05, 0.11)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
T = {}
BASE = {
    'I': [(0, 0), (1, 0), (2, 0), (3, 0)],
    'O': [(0, 0), (1, 0), (0, 1), (1, 1)],
    'T': [(0, 0), (1, 0), (2, 0), (1, 1)],
    'S': [(1, 1), (2, 1), (0, 0), (1, 0)],
    'Z': [(0, 1), (1, 1), (1, 0), (2, 0)],
    'L': [(0, 0), (1, 0), (2, 0), (2, 1)],
    'J': [(0, 0), (1, 0), (2, 0), (0, 1)],
}
COLOUR = {
    'I': (0.20, 0.85, 0.95), 'O': (0.95, 0.85, 0.25),
    'T': (0.75, 0.40, 0.95), 'S': (0.30, 0.90, 0.40),
    'Z': (0.95, 0.30, 0.30), 'L': (0.95, 0.60, 0.20),
    'J': (0.30, 0.45, 0.95),
}
# (shape, column, rotation index) - tiles rows 0-3 exactly
SEQUENCE = [('I', 0, 1), ('T', 1, 0), ('L', 4, 0), ('J', 7, 0),
            ('T', 1, 1), ('O', 3, 0), ('Z', 5, 1), ('S', 7, 1),
            ('L', 8, 3), ('I', 2, 0)]


def _rots(cells):
    out, cur = [], cells
    for _ in range(4):
        mx = min(x for x, y in cur)
        my = min(y for x, y in cur)
        norm = tuple(sorted((x - mx, y - my) for x, y in cur))
        if norm not in out:
            out.append(norm)
        cur = [(y, -x) for x, y in cur]
    return out


SHAPES = {k: _rots(v) for k, v in BASE.items()}


MIRROR_NAME = {'L': 'J', 'J': 'L', 'S': 'Z', 'Z': 'S',
               'I': 'I', 'O': 'O', 'T': 'T'}


def mirror_seq(seq):
    out = []
    for name, col, rot in seq:
        cells = SHAPES[name][rot]
        mcells = tuple(sorted((max(x for x, y in cells) - x, y)
                               for x, y in cells))
        mname = MIRROR_NAME[name]
        mrot = SHAPES[mname].index(mcells)
        mcol = (COLS - 1) - (col + max(x for x, y in cells))
        out.append((mname, mcol, mrot))
    return out


SEQUENCE2 = mirror_seq(SEQUENCE)
SEQS = [SEQUENCE, SEQUENCE2]


def drop_cells(name, col, rot, filled):
    cells = [(col + x, 12 + y) for x, y in SHAPES[name][rot]]
    if any(x < 0 or x >= COLS for x, y in cells):
        return None
    while all(y - 1 >= 0 and (x, y - 1) not in filled for x, y in cells):
        cells = [(x, y - 1) for x, y in cells]
    return frozenset(cells)


def cycle_landings(cyc):
    filled, out = frozenset(), []
    for (name, col, rot) in SEQS[cyc]:
        land = drop_cells(name, col, rot, filled)
        out.append(land)
        filled = filled | land
    return out


LANDINGS = [cycle_landings(c) for c in range(CYCLES)]
RNG = random.Random(SEED + 35)
STARS = [(RNG.uniform(-620, 620), RNG.uniform(-330, 330)) for _ in range(40)]


def piece_state(f):
    f %= FRAMES
    cyc_len = PIECE_FRAMES * 10
    cyc = f // cyc_len
    cf = f % cyc_len
    idx = cf // PIECE_FRAMES
    within = cf % PIECE_FRAMES
    if idx == 9 and within >= FALL_FRAMES:
        # last piece has landed: blink + sweep the finished rows
        phase = 'flash'
    elif within < FALL_FRAMES:
        phase = 'fall'
    else:
        phase = 'pause'
    return cyc, idx, within, phase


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


def outline_rect(t, x, y, w, h, col, width=2):
    t.penup()
    t.goto(x, y)
    t.pencolor(col)
    t.pensize(width)
    t.pendown()
    t.goto(x + w, y)
    t.goto(x + w, y + h)
    t.goto(x, y + h)
    t.goto(x, y)
    t.penup()


def cell_xy(col, row):
    return WELL_X0 + col * CELL, FLOOR_Y + row * CELL


def draw_block(t, col, rowf, name, ghost=False):
    x, y = cell_xy(col, rowf)
    if ghost:
        gc = lerp(COLOUR[name], BG, 0.55)
        outline_rect(t, x + 3, y + 3, CELL - 6, CELL - 6, gc, 2)
        return
    colr = COLOUR[name]
    rect(t, x + 1, y + 1, CELL - 2, CELL - 2, colr,
         (colr[0] * 0.5, colr[1] * 0.5, colr[2] * 0.5), 2)
    rect(t, x + 4, y + CELL - 10, CELL - 8, 6,
         lerp(colr, WHITE, 0.35))
    rect(t, x + 4, y + 4, CELL - 8, 5, lerp(colr, (0, 0, 0), 0.25))


def draw_block_clearing(t, col, rowf, name, scale, sweep):
    # a landing cell shrinking into its own centre as the row clears
    x, y = cell_xy(col, rowf)
    size = (CELL - 2) * scale
    cx, cy = x + CELL / 2.0, y + CELL / 2.0
    colr = lerp(COLOUR[name], WHITE, 0.45 * sweep)
    rect(t, cx - size / 2.0, cy - size / 2.0, size, size, colr,
         lerp(colr, WHITE, 0.5), 1)


def draw_backdrop():
    t = T["backdrop"]
    # side wall gradients (plain panels with starfield dots)
    rect(t, -640, -360, 1280, 720, BG)
    for (sx, sy) in STARS:
        if abs(sx) > 185:
            outline_rect(t, sx, sy, 3, 3, (0.30, 0.34, 0.50), 1)
    # faint column guides inside the well
    for c in range(COLS + 1):
        x = WELL_X0 + c * CELL
        t.penup()
        t.goto(x, FLOOR_Y)
        t.pencolor((0.13, 0.14, 0.26))
        t.pensize(1)
        t.pendown()
        t.goto(x, FLOOR_Y + ROWS * CELL)
        t.penup()
    # well frame: side walls and floor slab
    rect(t, WELL_X0 - 12, FLOOR_Y - 12, 12, ROWS * CELL + 12,
         (0.35, 0.40, 0.60))
    rect(t, WELL_X0 + COLS * CELL, FLOOR_Y - 12, 12, ROWS * CELL + 12,
         (0.35, 0.40, 0.60))
    rect(t, WELL_X0 - 12, FLOOR_Y - 12, COLS * CELL + 24, 12,
         GOLD)


def draw_stack(f, cyc, idx, within, phase):
    t = T["stack"]
    t.clear()
    if phase != 'flash':
        for k in range(idx):
            name = SEQS[cyc][k][0]
            for (lx, ly) in LANDINGS[cyc][k]:
                draw_block(t, lx, ly, name)
        return
    # FLASH + CLEAR phase: blink the completed 4-row block first,
    # then sweep those rows away from the bottom up. By the last
    # frame of the cycle every landed cell is gone, so the well is
    # empty again exactly like frame 1 of the loop.
    k = within - FALL_FRAMES
    if k < FLASH_BLINK:
        blink = (f // 4) % 2 == 0
        for kk in range(10):
            for (lx, ly) in LANDINGS[cyc][kk]:
                x, y = cell_xy(lx, ly)
                rect(t, x + 1, y + 1, CELL - 2, CELL - 2,
                     WHITE if blink else GOLD)
        return
    sweep = (k - FLASH_BLINK) / float(FLASH_SWEEP - 1)
    for kk in range(10):
        name = SEQS[cyc][kk][0]
        for (lx, ly) in LANDINGS[cyc][kk]:
            p = sweep * 4 - ly
            if p >= 1.0:
                continue                 # this row has been cleared
            if p <= 0.0:
                draw_block(t, lx, ly, name)
            else:
                draw_block_clearing(t, lx, ly, name, 1.0 - p, sweep)


def draw_active(f, cyc, idx, within, phase):
    t = T["active"]
    t.clear()
    if phase == 'flash':
        return
    name = SEQS[cyc][idx][0]
    land = LANDINGS[cyc][idx]
    # ghost preview at the landing spot
    for (lx, ly) in land:
        draw_block(t, lx, ly, name, ghost=True)
    if phase == 'pause':
        u = 1.0
    else:
        u = within / FALL_FRAMES
    ease = u ** 1.3
    lift = (ROWS + 1) - max(ly for lx, ly in land)
    for (lx, ly) in land:
        draw_block(t, lx, ly + lift * (1 - ease), name)
    if phase == 'pause' and within < FALL_FRAMES + 3:
        for (lx, ly) in land:
            x, y = cell_xy(lx, ly)
            outline_rect(t, x + 1, y + 1, CELL - 2, CELL - 2, WHITE, 2)


def draw_stars(f):
    t = T["fx"]
    t.clear()
    span = 700
    for (sx, sy) in STARS:
        yy = -350 + ((sy + 350 - f * 2 * span / FRAMES) % span)
        if abs(sx) <= 185:
            continue
        outline_rect(t, sx, yy, 3, 3, (0.55, 0.60, 0.80), 1)


def draw_hud(f, cyc, idx, within, phase):
    t = T["hud"]
    t.clear()
    locked = cyc * 10 + (10 if phase == 'flash' else idx)
    lines = cyc * 4 + (4 if phase == 'flash' else 0)
    score = locked * 10 + lines * 100
    text(t, 0, 300, "TETRIS STACKER", 32, GOLD)
    text(t, 0, 266, "watch the well fill, then clear", 15, WHITE)
    text(t, -470, 150, "SCORE", 16, DIM)
    text(t, -470, 118, "%04d" % score, 26, WHITE)
    text(t, 470, 150, "LINES", 16, DIM)
    text(t, 470, 118, "%d" % lines, 26, WHITE)
    text(t, -470, 60, "ghost shows", 13, DIM)
    text(t, -470, 38, "the landing", 13, DIM)
    text(t, 470, 60, "10 pieces", 13, DIM)
    text(t, 470, 38, "fill 4 rows", 13, DIM)
    text(t, 0, -332, "every piece drops straight down \u00b7 cycle 2 is the mirror",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "stack", "active", "fx", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    for f in range(FRAMES):
        cyc, idx, within, phase = piece_state(f)
        draw_stack(f, cyc, idx, within, phase)
        draw_active(f, cyc, idx, within, phase)
        draw_stars(f)
        draw_hud(f, cyc, idx, within, phase)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
