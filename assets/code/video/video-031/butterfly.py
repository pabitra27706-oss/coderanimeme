# Video-031 LONG - Butterfly (landscape 1280x720)
# A monarch butterfly loops over a flower meadow on a closed
# Lissajous flight path, wings flapping (fold-morph), with a
# ground shadow, drifting pollen and clouds. Every motion is
# analytic with integer cycles per run, so frame 1200 is
# exactly frame 0 (seamless).
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
FLY_C = (40, -10)
FLY_AX, FLY_AY = 360, 115
FLY_FX, FLY_FY = 1, 2
FLY_PHX, FLY_PHY = 0.6, 1.9
FLAPS = 30
BASE_SCALE = 1.0
BG = (0.30, 0.48, 0.80)
SKY_TOP = (0.22, 0.42, 0.82)
SKY_HOR = (0.68, 0.81, 0.95)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DARK = (0.16, 0.10, 0.08)
FORE_COL = (0.95, 0.55, 0.15)
HIND_COL = (0.92, 0.48, 0.12)
SPOT_COL = (1.00, 0.92, 0.72)
MEADOW_COL = (0.32, 0.56, 0.32)
RIDGE_COL = (0.48, 0.66, 0.48)
SHADOW_COL = (0.26, 0.49, 0.26)
FOOT_COL = (0.12, 0.22, 0.12)
FOOT_TEXT_COL = (0.86, 0.91, 0.82)
FORE_RAW = [(12, 2), (34, 30), (44, 66), (36, 98), (12, 112),
        (-8, 88), (-12, 44), (-4, 12)]
HIND_RAW = [(-4, 4), (-20, 18), (-42, 34), (-52, 52), (-38, 66),
        (-16, 52), (-4, 24)]
FORE_ROOT = (6, 10)
HIND_ROOT = (-8, 12)
SPOTS_FORE = [(22, 72, 7), (6, 92, 5), (28, 38, 5)]
SPOTS_HIND = [(-30, 44, 5), (-18, 30, 4)]
VEINS_FORE = [[(10, 14), (24, 50), (34, 82)], [(8, 8), (14, 40), (18, 74)]]
VEINS_HIND = [[(-12, 16), (-28, 36), (-42, 54)]]
SUN_STEPS = [(116, (0.97, 0.84, 0.42)), (92, (0.99, 0.89, 0.53)),
             (72, (1.00, 0.93, 0.64)), (54, (1.00, 0.96, 0.77))]
UNDER_COL = (0.74, 0.80, 0.90)
VEIN_COL = (0.52, 0.26, 0.09)


def chaikin(pts, iters=2):
    for _ in range(iters):
        out = []
        n = len(pts)
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            out.append((0.75 * p[0] + 0.25 * q[0],
                        0.75 * p[1] + 0.25 * q[1]))
            out.append((0.25 * p[0] + 0.75 * q[0],
                        0.25 * p[1] + 0.75 * q[1]))
        pts = out
    return pts


FORE = chaikin(FORE_RAW)
HIND = chaikin(HIND_RAW)
FRAME = [0]
T = {}
RNG = random.Random(SEED + 61)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


FORE_FAR = lerp(FORE_COL, DARK, 0.12)
HIND_FAR = lerp(HIND_COL, DARK, 0.12)


def hill_height(x):
    return -218 + 16 * math.sin(0.008 * x + 1.0) + 8 * math.sin(0.02 * x)


def ridge_height(x):
    return -252 + 24 * math.sin(0.004 * x + 2.0) + 12 * math.sin(0.011 * x)


def state_at(f):
    """(x, y, heading, flap, scale) of the butterfly at frame f."""
    ax = 2 * math.pi * FLY_FX * f / FRAMES + FLY_PHX
    ay = 2 * math.pi * FLY_FY * f / FRAMES + FLY_PHY
    x = FLY_C[0] + FLY_AX * math.sin(ax)
    y = FLY_C[1] + FLY_AY * math.sin(ay)
    heading = math.atan2(FLY_AY * FLY_FY * math.cos(ay),
                         FLY_AX * FLY_FX * math.cos(ax))
    flap = 0.16 + 0.84 * (0.5 + 0.5 * math.cos(
        2 * math.pi * FLAPS * f / FRAMES))
    scale = BASE_SCALE * (0.95 - 0.08 * math.sin(ay))
    return (x, y, heading, flap, scale)


def body_point(state, lx, ly):
    x, y, th, _, sc = state
    lx, ly = lx * sc, ly * sc
    c, s = math.cos(th), math.sin(th)
    return (x + lx * c - ly * s, y + lx * s + ly * c)


def wing_point(state, wx, wy):
    flap = state[3]
    fx = wx - abs(wy) * 0.16 * (1.0 - flap)
    return body_point(state, fx, wy * flap)


def wrap_x(v, span):
    return ((v + span / 2) % span) - span / 2


CLOUD_SPAN = 1500
POLLEN_SPAN = 1400
POLLEN_RANGE = SCREEN_H + 80
CLOUDS = []
for _ in range(3):
    puffs = [(RNG.uniform(-120, 120), RNG.uniform(-6, 14),
              RNG.uniform(26, 48)) for _ in range(6)]
    CLOUDS.append((RNG.uniform(-CLOUD_SPAN / 2, CLOUD_SPAN / 2),
                   RNG.choice([158, 182, 200]), 1, puffs))
POLLEN = [(RNG.uniform(-POLLEN_SPAN / 2, POLLEN_SPAN / 2),
           RNG.uniform(0, POLLEN_RANGE), RNG.choice([2, 3, 5]),
           RNG.uniform(0, 2 * math.pi)) for _ in range(34)]


def cloud_centre(cloud, f):
    return (wrap_x(cloud[0] + CLOUD_SPAN * cloud[2] * f / FRAMES,
                   CLOUD_SPAN), cloud[1])


def pollen_pos(p, f):
    x = wrap_x(p[0] + POLLEN_SPAN * f / FRAMES, POLLEN_SPAN) \
        + 8 * math.sin(2 * math.pi * p[2] * f / FRAMES + p[3])
    y = ((p[1] + POLLEN_RANGE * f / FRAMES) % POLLEN_RANGE) \
        - POLLEN_RANGE / 2 + 20 \
        + 6 * math.sin(2 * math.pi * p[2] * f / FRAMES + p[3])
    return (x, y)


FLOWERS = []
for _ in range(16):
    fx = RNG.uniform(-620, 620)
    fy = hill_height(fx) + RNG.uniform(4, 30)
    FLOWERS.append((fx, fy, RNG.uniform(20, 30)))
GRASS = []
for _ in range(46):
    gx = RNG.uniform(-630, 630)
    GRASS.append((gx, hill_height(gx) + RNG.uniform(0, 22),
                  RNG.uniform(-9, 9)))
FG_FLOWERS = []
for _ in range(22):
    _fx = RNG.uniform(-SCREEN_W / 2 + 30, SCREEN_W / 2 - 30)
    FG_FLOWERS.append((_fx, hill_height(_fx) - RNG.uniform(26, 120),
                       RNG.uniform(13, 21)))
FG_GRASS = []
for _ in range(60):
    _gx = RNG.uniform(-SCREEN_W / 2 + 24, SCREEN_W / 2 - 24)
    FG_GRASS.append((_gx, hill_height(_gx) - RNG.uniform(8, 140),
                     RNG.uniform(-8, 8)))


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


def dot_at(t, x, y, size, col):
    t.penup()
    t.goto(x, y)
    t.dot(size, col)
    t.penup()


def fill_poly(t, pts, col, edge=None, pensize=1):
    t.penup()
    t.goto(pts[0])
    t.pencolor(edge if edge else col)
    t.fillcolor(col)
    t.pensize(pensize)
    t.begin_fill()
    t.pendown()
    for p in pts[1:]:
        t.goto(p)
    t.end_fill()
    t.penup()


def ellipse_pts(cx, cy, rx, ry, n=24):
    return [(cx + rx * math.cos(2 * math.pi * k / n),
             cy + ry * math.sin(2 * math.pi * k / n))
            for k in range(n + 1)]


def draw_backdrop():
    t = T["backdrop"]
    bands = 36
    bh = SCREEN_H / bands
    for i in range(bands):
        col = lerp(SKY_HOR, SKY_TOP, i / (bands - 1))
        y0 = -SCREEN_H / 2 + i * bh
        fill_poly(t, [(-SCREEN_W / 2, y0), (SCREEN_W / 2, y0),
                      (SCREEN_W / 2, y0 + bh + 1),
                      (-SCREEN_W / 2, y0 + bh + 1)], col)
    for _sr, _sc in SUN_STEPS:
        dot_at(t, 475, 225, _sr, _sc)
    ridge = [(x, ridge_height(x)) for x in range(-660, 661, 20)]
    ridge += [(660, -380), (-660, -380)]
    fill_poly(t, ridge, RIDGE_COL)
    hill = [(x, hill_height(x)) for x in range(-660, 661, 16)]
    hill += [(660, -380), (-660, -380)]
    fill_poly(t, hill, MEADOW_COL)
    petal_cols = [(0.95, 0.60, 0.70), (1.00, 1.00, 1.00),
                  (0.80, 0.65, 0.95), (0.98, 0.80, 0.40)]
    _xs = list(range(-int(SCREEN_W / 2) - 20, int(SCREEN_W / 2) + 21, 16))
    _bot = -SCREEN_H / 2 - 20
    band1 = [(x, hill_height(x) - 58) for x in _xs] + [(_xs[-1], _bot),
                                                      (_xs[0], _bot)]
    fill_poly(t, band1, lerp(MEADOW_COL, FOOT_COL, 0.45))
    band2 = [(x, hill_height(x) - 128) for x in _xs] + [(_xs[-1], _bot),
                                                       (_xs[0], _bot)]
    fill_poly(t, band2, lerp(MEADOW_COL, FOOT_COL, 0.22))
    for i, (fx, fy, fh) in enumerate(FG_FLOWERS):
        t.penup()
        t.goto(fx, fy)
        t.pencolor((0.20, 0.42, 0.20))
        t.pensize(2)
        t.pendown()
        t.goto(fx, fy + fh)
        t.penup()
        col = petal_cols[(i + 1) % len(petal_cols)]
        for k in range(5):
            a = 2 * math.pi * k / 5
            dot_at(t, fx + 4.5 * math.cos(a), fy + fh + 4.5 * math.sin(a),
                   6, col)
        dot_at(t, fx, fy + fh, 5, (1.00, 0.75, 0.25))
    t.pencolor((0.20, 0.42, 0.20))
    t.pensize(2)
    for (gx, gy, lean) in FG_GRASS:
        for dx in (-5, 0, 5):
            t.penup()
            t.goto(gx, gy)
            t.pendown()
            t.goto(gx + dx + lean, gy + 11)
            t.penup()
    for i, (fx, fy, fh) in enumerate(FLOWERS):
        t.penup()
        t.goto(fx, fy)
        t.pencolor((0.20, 0.42, 0.20))
        t.pensize(2)
        t.pendown()
        t.goto(fx, fy + fh)
        t.penup()
        col = petal_cols[i % len(petal_cols)]
        for k in range(5):
            a = 2 * math.pi * k / 5
            dot_at(t, fx + 6 * math.cos(a), fy + fh + 6 * math.sin(a),
                   8, col)
        dot_at(t, fx, fy + fh, 7, (1.00, 0.75, 0.25))
    t.pencolor((0.22, 0.45, 0.22))
    t.pensize(2)
    for (gx, gy, lean) in GRASS:
        for dx in (-6, 0, 6):
            t.penup()
            t.goto(gx, gy)
            t.pendown()
            t.goto(gx + dx + lean, gy + 13)
            t.penup()


def draw_clouds(f):
    t = T["clouds"]
    t.clear()
    for cloud in CLOUDS:
        cx, cy = cloud_centre(cloud, f)
        for (dx, dy, r) in cloud[3]:
            # shaded underside puff first: gives the cloud a belly
            t.penup()
            t.goto(cx + dx, cy + dy - r * 1.35)
            t.pencolor(UNDER_COL)
            t.fillcolor(UNDER_COL)
            t.begin_fill()
            t.pendown()
            t.circle(r)
            t.end_fill()
            t.penup()
            col = lerp((0.80, 0.85, 0.93), (0.96, 0.97, 1.00),
                       (dy + 6) / 20)
            t.penup()
            t.goto(cx + dx, cy + dy - r)
            t.pencolor(col)
            t.fillcolor(col)
            t.begin_fill()
            t.pendown()
            t.circle(r)
            t.end_fill()
            t.penup()


def draw_shadow(f):
    t = T["shadow"]
    t.clear()
    x, y, _, flap, sc = state_at(f)
    sy = hill_height(x) - 6
    rx = 64 * sc * (0.65 + 0.35 * flap)
    fill_poly(t, ellipse_pts(x, sy, rx, rx * 0.24, 28), SHADOW_COL)


def draw_pollen(f):
    t = T["pollen"]
    t.clear()
    for p in POLLEN:
        x, y = pollen_pos(p, f)
        dot_at(t, x, y, 3, (1.00, 0.92, 0.65))


def wing_poly(t, state, outline, side, col):
    pts = [wing_point(state, x, side * y) for (x, y) in outline]
    fill_poly(t, pts, col, edge=DARK, pensize=2.5)


def inner_band(t, state, outline, root, side):
    rx, ry = root
    pts = [(rx + (x - rx) * 0.78, ry + (y - ry) * 0.78)
           for (x, y) in outline]
    wpts = [wing_point(state, x, side * y) for (x, y) in pts]
    t.penup()
    t.goto(wpts[0])
    t.pencolor(DARK)
    t.pensize(3)
    t.pendown()
    for q in wpts[1:]:
        t.goto(q)
    t.goto(wpts[0])
    t.penup()


def spot(t, state, sx, sy, r, side):
    cx, cy = wing_point(state, sx, side * sy)
    rr = r * state[4] * (0.35 + 0.65 * state[3])
    t.penup()
    t.goto(cx, cy - rr)
    t.pencolor(SPOT_COL)
    t.fillcolor(SPOT_COL)
    t.begin_fill()
    t.pendown()
    t.circle(rr)
    t.end_fill()
    t.penup()


def vein(t, state, pts, side):
    wpts = [wing_point(state, x, side * y) for (x, y) in pts]
    t.penup()
    t.goto(wpts[0])
    t.pencolor(VEIN_COL)
    t.pensize(2)
    t.pendown()
    for q in wpts[1:]:
        t.goto(q)
    t.penup()


def draw_butterfly(f):
    t = T["butterfly"]
    t.clear()
    st = state_at(f)
    for side in (1, -1):
        fore_col = FORE_COL if side > 0 else FORE_FAR
        hind_col = HIND_COL if side > 0 else HIND_FAR
        wing_poly(t, st, HIND, side, hind_col)
        wing_poly(t, st, FORE, side, fore_col)
        inner_band(t, st, HIND, HIND_ROOT, side)
        inner_band(t, st, FORE, FORE_ROOT, side)
        for _vp in VEINS_HIND:
            vein(t, st, _vp, side)
        for _vp in VEINS_FORE:
            vein(t, st, _vp, side)
        for (sx, sy, r) in SPOTS_HIND:
            spot(t, st, sx, sy, r, side)
        for (sx, sy, r) in SPOTS_FORE:
            spot(t, st, sx, sy, r, side)
    # body along the flight direction
    body = [body_point(st, 34 * math.cos(2 * math.pi * k / 24),
                       7.5 * math.sin(2 * math.pi * k / 24))
            for k in range(25)]
    fill_poly(t, body, DARK)
    dot_at(t, *body_point(st, 8, 0), 14, (0.32, 0.20, 0.11))
    hx, hy = body_point(st, 40, 0)
    hr = 9.5 * st[4]
    t.penup()
    t.goto(hx, hy - hr)
    t.pencolor(DARK)
    t.fillcolor(DARK)
    t.begin_fill()
    t.pendown()
    t.circle(hr)
    t.end_fill()
    t.penup()
    for side in (1, -1):
        ex, ey = body_point(st, 44, side * 4)
        dot_at(t, ex, ey, 3, GOLD)
        swing = 4 * math.sin(2 * math.pi * FLAPS * f / FRAMES - 0.9)
        p0 = body_point(st, 46, side * 3)
        p1 = body_point(st, 66, side * 15)
        p2 = body_point(st, 80, side * (24 + swing))
        t.penup()
        t.goto(p0)
        t.pencolor(DARK)
        t.pensize(2.5)
        t.pendown()
        for k in range(1, 9):
            u = k / 8
            qx = (1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * p1[0] \
                + u ** 2 * p2[0]
            qy = (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * p1[1] \
                + u ** 2 * p2[1]
            t.goto(qx, qy)
        t.penup()
        dot_at(t, p2[0], p2[1], 5, GOLD)


def draw_hud():
    t = T["hud"]
    text(t, -430, 305, "BUTTERFLY", 32, GOLD)
    text(t, -430, 272, "wings over the meadow", 15, WHITE)
    text(t, 0, -332, "loop-the-loop flight · wings beat 30 times", 13,
         FOOT_TEXT_COL)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "clouds", "shadow", "pollen", "butterfly",
                "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud()
    for f in range(FRAMES):
        draw_clouds(f)
        draw_shadow(f)
        draw_pollen(f)
        draw_butterfly(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
