# Video-015 SHORT - Snake (portrait 720x1280)
# ~27 seconds, loops seamlessly. The snake follows an endless
# Hamiltonian cycle through a tall grid, eats apples and grows.
# Forward run, then the same run in reverse: frame 600 flows
# back into frame 0. Fixed seed.
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
FWD = FRAMES // 2
STEP = 1 / 2
SEED = 2026
BG = (0.04, 0.06, 0.11)
BANDS = [(0.06, 0.09, 0.17), (0.08, 0.12, 0.22)]
WALL = (0.55, 0.62, 0.92)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
GREEN = (0.40, 1.00, 0.55)
TEAL = (0.10, 0.70, 0.80)
RED = (1.00, 0.30, 0.30)
COLS, ROWS, CELL = 15, 20, 40
LEFT, TOP = -300, 470
L0 = 5
FRAME = [0]
T = {}
HIST, EATS = [], []


def build_cycle(cols, rows):
    cyc = [(c, 0) for c in range(cols)]
    for r in range(1, rows):
        cols_range = range(cols - 1, 0, -1) if r % 2 else range(1, cols)
        for c in cols_range:
            cyc.append((c, r))
    for r in range(rows - 1, 0, -1):
        cyc.append((0, r))
    return cyc


CYCLE = build_cycle(COLS, ROWS)
N = len(CYCLE)


def cell_center(cell):
    c, r = cell
    return (LEFT + c * CELL + CELL / 2, TOP - r * CELL - CELL / 2)


def path_point(u):
    i = math.floor(u)
    frac = u - i
    a = cell_center(CYCLE[i % N])
    b = cell_center(CYCLE[(i + 1) % N])
    return (a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac)


def spawn_apple(head_idx, length, rng):
    body = {(head_idx - i) % N for i in range(length)}
    idx = (head_idx + rng.randint(6, 13)) % N
    while idx in body or idx == head_idx:
        idx = (idx + 1) % N
    return idx


def simulate():
    rng = random.Random(SEED + 11)
    hist, eats = [], []
    s, length, score = 0.0, L0, 0
    apple = spawn_apple(0, length, rng)
    for g in range(FWD + 1):
        head_idx = int(s) % N
        if g > 0 and head_idx == apple:
            score += 1
            length = min(length + 1, N - 8)
            eats.append((g, cell_center(CYCLE[apple])))
            apple = spawn_apple(head_idx, length, rng)
        hist.append((s, length, apple, score))
        s += STEP
    return hist, eats


def frame_g(f):
    return f if f <= FWD else FRAMES - f


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
    t.penup()


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def rect(t, x0, y0, x1, y1, colour):
    t.penup()
    t.goto(x0, y0)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.goto(x1, y0)
    t.goto(x1, y1)
    t.goto(x0, y1)
    t.goto(x0, y0)
    t.end_fill()
    t.penup()


def seg(t, p, q, colour, width):
    t.penup()
    t.goto(p[0], p[1])
    t.pencolor(colour)
    t.pensize(width)
    t.pendown()
    t.goto(q[0], q[1])
    t.penup()

def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_snake(g):
    s, length, apple, _score = HIST[g]
    t = T["snake"]
    t.clear()
    for i in range(length - 1, 0, -1):
        tt = 1 - i / max(1, length)
        col = lerp(TEAL, GREEN, tt)
        wdt = max(3, int(CELL * 0.80 * (0.55 + 0.45 * tt)))
        seg(t, path_point(s - i), path_point(s - i + 1), col, wdt)
        x, y = path_point(s - i)
        t.penup()
        t.goto(x, y)
        t.dot(wdt, col)
    t.penup()
    hx, hy = path_point(s)
    nx, ny = path_point(s + 0.6)
    dx, dy = nx - hx, ny - hy
    norm = math.hypot(dx, dy) or 1.0
    dx, dy = dx / norm, dy / norm
    px, py = -dy, dx
    er = max(3, CELL // 8)
    for sign in (-1, 1):
        ex = hx + dx * CELL * 0.18 + sign * px * CELL * 0.26
        ey = hy + dy * CELL * 0.18 + sign * py * CELL * 0.26
        t.penup()
        t.goto(ex, ey)
        t.dot(er * 2, WHITE)
        t.goto(ex + dx * 2, ey + dy * 2)
        t.dot(er, BG)
    t.penup()


def draw_apple(g):
    _s, _l, apple, _score = HIST[g]
    x, y = cell_center(CYCLE[apple])
    t = T["apple"]
    t.clear()
    pulse = 1 + 0.14 * math.sin(g * 0.25)
    r = CELL * 0.34 * pulse
    t.penup()
    t.goto(x, y)
    t.dot(int(r * 2), RED)
    t.dot(max(3, int(r * 0.8)), (1.00, 0.65, 0.60))
    t.goto(x + r * 0.3, y + r * 0.9)
    t.dot(max(3, int(r * 0.55)), GREEN)
    t.penup()


def draw_fx(g):
    t = T["fx"]
    t.clear()
    for eg, (ex, ey) in EATS:
        d = abs(g - eg)
        if d <= 12:
            r = 4 + d * 2.4
            t.penup()
            t.goto(ex, ey - r)
            t.pencolor(lerp(BG, GOLD, 1 - d / 13))
            t.pensize(3)
            t.pendown()
            t.circle(r)
            t.penup()


def counter(g):
    t = T["score"]
    t.clear()
    _s, length, _a, score = HIST[g]
    text(t, 0, -472, "apples eaten: %d" % score, 23, WHITE)
    text(t, 0, -522, "snake length: %d" % length, 23, GREEN)


def static_art():
    t = T["field"]
    for r in range(ROWS):
        rect(t, LEFT, TOP - (r + 1) * CELL, LEFT + COLS * CELL,
             TOP - r * CELL, BANDS[r % 2])
    fx = LEFT + COLS * CELL
    fy = TOP - ROWS * CELL
    t.penup()
    t.goto(LEFT, fy)
    t.pencolor(WALL)
    t.pensize(5)
    t.pendown()
    t.goto(fx, fy)
    t.goto(fx, TOP)
    t.goto(LEFT, TOP)
    t.goto(LEFT, fy)
    t.penup()
    b = T["header"]
    b.penup()
    b.goto(-310, -605)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(310, -605)
    b.goto(310, -385)
    b.goto(-310, -385)
    b.goto(-310, -605)
    b.penup()
    text(b, 0, -422, "SCOREBOARD", 24, GOLD)
    text(b, 0, -575, "eat apples, grow longer", 17, WHITE)
    text(b, 0, 585, "SNAKE", 40, GREEN)
    text(b, 0, 548, "eat apples, grow longer", 18,
         (0.82, 0.88, 1.00))


def main():
    global HIST, EATS
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("field", "snake", "apple", "fx", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    HIST, EATS = simulate()
    static_art()
    for f in range(FRAMES):
        g = frame_g(f)
        if f % 15 == 0:
            counter(g)
        draw_apple(g)
        draw_snake(g)
        draw_fx(g)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
