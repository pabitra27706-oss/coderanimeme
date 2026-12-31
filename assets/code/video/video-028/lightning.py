# Video-028 LONG - Lightning (landscape 1280x720)
# A stormy night: rain falls, clouds drift, and six fractal
# lightning bolts (midpoint displacement) strike the hills,
# each with branch forks, a sky flash and an impact spark.
# Seamless loop: the strike schedule repeats every 400 frames
# and every moving layer is analytic in the frame number, so
# frame 1200 is exactly frame 0.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
PERIOD = 400
STRIKE_OFFSETS = (70, 250)
FLICKER = [0.55, 1.00, 0.35, 0.85, 0.25, 0.55, 0.15]
FLASH = [0.45, 0.85, 0.35, 0.60, 0.20, 0.40, 0.10]
STRIKE_LEN = len(FLICKER)
BG = (0.05, 0.06, 0.16)
SKY_TOP = (0.07, 0.09, 0.24)
SKY_HOR = (0.16, 0.18, 0.33)
SKY_MID = (0.10, 0.12, 0.26)
FLASH_COL = (0.55, 0.62, 0.95)
FLASH_WASH = 0.45
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
BOLT_GLOW = (0.30, 0.45, 1.00)
BOLT_MID = (0.55, 0.75, 1.00)
BOLT_CORE = (0.95, 0.98, 1.00)
CLOUD_FAR_COL = (0.11, 0.13, 0.22)
CLOUD_NEAR_COL = (0.08, 0.10, 0.18)
RAIN_COL = (0.55, 0.70, 0.95)
HILL_COL = (0.07, 0.115, 0.085)
RIDGE_COL = (0.09, 0.12, 0.19)
TREE_X = -400
CLOUD_Y = 252
CLOUD_SPAN = 1700
RAIN_SPAN_X = 1400
RAIN_RANGE_Y = 800
RAIN_LAPS_X = 3
RAIN_LAPS_Y = 12
RAIN_N = 150
STREAK = 26
FRAME = [0]
T = {}
RNG = random.Random(SEED + 31)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def hill_height(x):
    return (-258 + 26 * math.sin(0.006 * x + 1.2)
            + 13 * math.sin(0.017 * x + 0.5)
            + 6 * math.sin(0.043 * x))


def ridge_height(x):
    return -222 + 22 * math.sin(0.004 * x + 2.0) + 10 * math.sin(0.013 * x)


TREE_TOP = (TREE_X + 22, hill_height(TREE_X) + 150)
TARGETS = [(TREE_TOP[0], TREE_TOP[1], True),
           (-40, hill_height(-40), False),
           (330, hill_height(330), False),
           (-185, hill_height(-185), False)]


def wrap_x(v, span):
    return ((v + span / 2) % span) - span / 2


def bolt_for(rng, a, b, nseg, rough):
    """Midpoint-displacement polyline from a to b (endpoints exact)."""
    pts = [a, b]
    disp = rough * math.hypot(b[0] - a[0], b[1] - a[1])
    while len(pts) < nseg + 1:
        new = [pts[0]]
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            dx, dy = q[0] - p[0], q[1] - p[1]
            ln = math.hypot(dx, dy) or 1.0
            off = rng.gauss(0, disp * 0.45)
            new.append((mx - dy / ln * off, my + dx / ln * off))
            new.append(q)
        pts = new
        disp *= 0.5
    return pts


def clamp_pt(p):
    x = max(-SCREEN_W / 2 + 30, min(SCREEN_W / 2 - 30, p[0]))
    y = max(p[1], hill_height(x) + 6)
    return (x, y)


def strike_geometry(occ):
    rng = random.Random(SEED + 7919 * occ + 13)
    tx, ty, exact = TARGETS[occ % len(TARGETS)]
    sx = tx + rng.uniform(-60, 60)
    sy = CLOUD_Y + rng.uniform(-10, 4)
    ex = tx if exact else tx + rng.uniform(-8, 8)
    ey = ty if exact else hill_height(ex)
    start, end = (sx, sy), (ex, ey)
    main = bolt_for(rng, start, end, 24, 0.24)
    main = [main[0]] + [clamp_pt(p) for p in main[1:-1]] + [main[-1]]
    branches = []
    height = sy - end[1]
    for _ in range(rng.randint(2, 3)):
        idx = rng.randint(8, 20)
        origin = main[idx]
        ang = -math.pi / 2 + rng.choice([-1, 1]) * rng.uniform(0.5, 0.95)
        ln = rng.uniform(0.16, 0.30) * height
        bend = (origin[0] + ln * math.cos(ang),
                origin[1] + ln * math.sin(ang))
        bpts = bolt_for(rng, origin, clamp_pt(bend), 8, 0.30)
        branches.append((idx, [bpts[0]] + [clamp_pt(p) for p in bpts[1:]]))
    # jittered second variant for the flicker frames
    jit = [(rng.uniform(-6, 6), rng.uniform(-6, 6)) for _ in main]
    jit[0] = jit[-1] = (0.0, 0.0)
    main_b = [(p[0] + j[0], p[1] + j[1]) for p, j in zip(main, jit)]
    branches_b = []
    for idx, bpts in branches:
        jx, jy = jit[idx]
        branches_b.append((idx, [(p[0] + jx + rng.uniform(-4, 4),
                                  p[1] + jy + rng.uniform(-4, 4))
                                 if k else p for k, p in enumerate(bpts)]))
    sparks = [rng.uniform(0, 2 * math.pi) for _ in range(6)]
    return {"main": main, "branches": branches,
            "main_b": main_b, "branches_b": branches_b,
            "end": end, "sparks": sparks}


N_STRIKES = (FRAMES // PERIOD) * len(STRIKE_OFFSETS)
STRIKES = [strike_geometry(i) for i in range(N_STRIKES)]


def strike_at(f):
    pf = f % PERIOD
    block = f // PERIOD
    for slot, off in enumerate(STRIKE_OFFSETS):
        if off <= pf < off + STRIKE_LEN:
            return (block * len(STRIKE_OFFSETS) + slot, pf - off)
    return None


def flash_level(f):
    s = strike_at(f)
    return FLASH[s[1]] if s else 0.0


def cloud_centre(cloud, f):
    x0, cy, laps = cloud[0], cloud[1], cloud[2]
    return (wrap_x(x0 + CLOUD_SPAN * laps * f / FRAMES, CLOUD_SPAN), cy)


def _clouds(n, cy, laps, rmin, rmax, spread, rng):
    out = []
    step = CLOUD_SPAN / n
    for i in range(n):
        x0 = -CLOUD_SPAN / 2 + step * (i + 0.5) + rng.uniform(-60, 60)
        cyy = cy + rng.uniform(-14, 14)
        puffs = []
        # main body puffs along the cloud belly (dy up, so the
        # underside scallops instead of a straight slab edge)
        for _ in range(rng.randint(9, 13)):
            puffs.append((rng.uniform(-spread, spread),
                          rng.uniform(6, 34),
                          rng.uniform(rmin, rmax),
                          rng.uniform(0.0, 0.50)))
        # underside puffs dropped lower: uneven cloud bottom,
        # one deliberately deep so every cloud belly scallops
        puffs.append((rng.uniform(-spread, spread), -rmin * 0.62,
                      rmin * 0.82, 0.10))
        for _ in range(rng.randint(3, 5)):
            puffs.append((rng.uniform(-spread, spread),
                          rng.uniform(-26, 2),
                          rng.uniform(rmin * 0.55, rmin * 0.95),
                          rng.uniform(0.10, 0.45)))
        out.append((x0, cyy, laps, puffs, 2 * spread + 30))
    return out


CLOUDS_FAR = _clouds(5, 288, 1, 42, 78, 130, RNG)
CLOUDS_NEAR = _clouds(4, 238, 2, 52, 95, 170, RNG)
CLOUDS = CLOUDS_FAR + CLOUDS_NEAR

RAIN = [(RNG.uniform(-RAIN_SPAN_X / 2, RAIN_SPAN_X / 2),
         RNG.uniform(0, RAIN_RANGE_Y)) for _ in range(RAIN_N)]
STREAK_DX = STREAK * RAIN_LAPS_X * RAIN_SPAN_X / (RAIN_RANGE_Y * RAIN_LAPS_Y)


def rain_pos(drop, f):
    x0, y0 = drop
    x = wrap_x(x0 - RAIN_LAPS_X * RAIN_SPAN_X * f / FRAMES, RAIN_SPAN_X)
    y = ((y0 - RAIN_RANGE_Y * RAIN_LAPS_Y * f / FRAMES) % RAIN_RANGE_Y) \
        - RAIN_RANGE_Y / 2 + 40
    return (x, y)


def build_tree():
    rng = random.Random(SEED + 99)
    bx, by = TREE_X, hill_height(TREE_X)
    segs = []
    leader = [(bx, by), (bx + 8, by + 52), (bx + 14, by + 96),
              (TREE_TOP[0], TREE_TOP[1])]
    for i in range(len(leader) - 1):
        segs.append((leader[i], leader[i + 1], 7 - 2 * i))
    for t, side in ((0.45, -1), (0.62, 1), (0.80, -1), (0.92, 1)):
        # point along the leader polyline (segments are long; use lerp
        # on the whole base->top line as a close approximation)
        ox = bx + (TREE_TOP[0] - bx) * t
        oy = by + (TREE_TOP[1] - by) * t
        ln = 58 * (1.15 - t)
        ang = -math.pi / 2 + side * rng.uniform(0.55, 0.95) + math.pi
        # branches reach up-and-out from the trunk
        ang = math.pi / 2 + side * rng.uniform(0.55, 0.95)
        ex = ox + ln * math.cos(ang)
        ey = oy + ln * math.sin(ang)
        segs.append(((ox, oy), (ex, ey), 4))
        mx = (ox + ex) / 2 + rng.uniform(-8, 8)
        my = (oy + ey) / 2 + rng.uniform(-4, 8)
        segs.append(((mx, my), (ex + rng.uniform(-14, 14),
                                ey + rng.uniform(4, 18)), 2))
    return segs


TREE_SEGS = build_tree()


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


def sky_bands(t, q):
    t.clear()
    bands = 26
    bh = SCREEN_H / bands
    for i in range(bands):
        col = lerp(SKY_HOR, SKY_TOP, i / (bands - 1))
        if q > 0:
            col = lerp(col, FLASH_COL, q * FLASH_WASH)
        y0 = -SCREEN_H / 2 + i * bh
        t.penup()
        t.goto(-SCREEN_W / 2, y0)
        t.pencolor(col)
        t.fillcolor(col)
        t.begin_fill()
        t.pendown()
        t.goto(SCREEN_W / 2, y0)
        t.goto(SCREEN_W / 2, y0 + bh + 1)
        t.goto(-SCREEN_W / 2, y0 + bh + 1)
        t.goto(-SCREEN_W / 2, y0)
        t.end_fill()
        t.penup()


def fill_poly(t, pts, col, pensize=1):
    t.penup()
    t.goto(pts[0])
    t.pencolor(col)
    t.fillcolor(col)
    t.pensize(pensize)
    t.begin_fill()
    t.pendown()
    for p in pts[1:]:
        t.goto(p)
    t.end_fill()
    t.penup()


def rect(t, x, y, w, h, col):
    fill_poly(t, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], col)


def draw_ground():
    t = T["ground"]
    ridge = [(x, ridge_height(x)) for x in range(-660, 661, 20)]
    ridge += [(660, -380), (-660, -380)]
    fill_poly(t, ridge, RIDGE_COL)
    mid = [((x), (ridge_height(x) + hill_height(x)) / 2 - 6)
           for x in range(-660, 661, 20)]
    mid += [(660, -380), (-660, -380)]
    fill_poly(t, mid, lerp(RIDGE_COL, HILL_COL, 0.5))
    hill = [(x, hill_height(x)) for x in range(-660, 661, 16)]
    hill += [(660, -380), (-660, -380)]
    fill_poly(t, hill, HILL_COL)
    # lone bare tree
    t.pencolor((0.04, 0.04, 0.07))
    for (x1, y1), (x2, y2), w in TREE_SEGS:
        t.pensize(w)
        t.penup()
        t.goto(x1, y1)
        t.pendown()
        t.goto(x2, y2)
        t.penup()
    # little house with a lit window
    hx, hy = 400, hill_height(430)
    rect(t, hx, hy - 6, 150, 92, (0.10, 0.10, 0.16))
    fill_poly(t, [(hx - 14, hy + 86), (hx + 164, hy + 86),
                  (hx + 75, hy + 138)], (0.16, 0.10, 0.14))
    rect(t, hx + 112, hy + 104, 16, 34, (0.10, 0.10, 0.16))
    rect(t, hx + 24, hy + 34, 22, 30, (1.00, 0.72, 0.32))
    rect(t, hx + 96, hy + 2, 30, 52, (0.05, 0.05, 0.09))
    t.pencolor((0.16, 0.10, 0.10))
    t.pensize(2)
    t.penup()
    t.goto(hx + 35, hy + 34)
    t.pendown()
    t.goto(hx + 35, hy + 64)
    t.penup()
    t.goto(hx + 24, hy + 49)
    t.pendown()
    t.goto(hx + 46, hy + 49)
    t.penup()


def draw_flash(f, last_q):
    q = round(flash_level(f) * 20) / 20
    if q != last_q[0]:
        sky_bands(T["flash"], q)
        last_q[0] = q


def draw_clouds(f):
    t = T["clouds"]
    t.clear()
    q = flash_level(f)
    for ci, cloud in enumerate(CLOUDS):
        cx, cy = cloud_centre(cloud, f)
        base = CLOUD_FAR_COL if ci < len(CLOUDS_FAR) else CLOUD_NEAR_COL
        if q > 0:
            base = lerp(base, (0.30, 0.33, 0.48), q * 0.5)
        for (dx, dy, r, shade) in cloud[3]:
            col = lerp(base, (0.22, 0.25, 0.38), shade)
            t.penup()
            t.goto(cx + dx, cy + dy - r)
            t.pencolor(col)
            t.fillcolor(col)
            t.begin_fill()
            t.pendown()
            t.circle(r)
            t.end_fill()
            t.penup()


def draw_rain(f):
    t = T["rain"]
    t.clear()
    t.pencolor(RAIN_COL)
    t.pensize(2)
    for drop in RAIN:
        x, y = rain_pos(drop, f)
        t.penup()
        t.goto(x, y)
        t.pendown()
        t.goto(x + STREAK_DX, y + STREAK)
        t.penup()


def draw_bolt(f):
    t = T["bolt"]
    t.clear()
    s = strike_at(f)
    if s is None:
        return
    occ, phase = s
    inten = FLICKER[phase]
    g = STRIKES[occ]
    if phase % 2:
        main, branches = g["main_b"], g["branches_b"]
    else:
        main, branches = g["main"], g["branches"]
    for size, base in ((11, BOLT_GLOW), (5, BOLT_MID), (2.5, BOLT_CORE)):
        t.pensize(size)
        t.pencolor(lerp(SKY_MID, base, inten))
        for pts in [main] + [b for _, b in branches]:
            t.penup()
            t.goto(pts[0])
            t.pendown()
            for p in pts[1:]:
                t.goto(p)
            t.penup()
    ex, ey = g["end"]
    t.penup()
    t.goto(ex, ey)
    t.dot(6 + 10 * inten, lerp((0.5, 0.4, 0.2), (1.0, 0.9, 0.55), inten))
    t.pencolor(GOLD)
    t.pensize(2)
    for a in g["sparks"]:
        ln = 12 + 16 * inten
        t.penup()
        t.goto(ex, ey)
        t.pendown()
        t.goto(ex + ln * math.cos(a), ey + ln * math.sin(a))
        t.penup()


def draw_hud():
    t = T["hud"]
    text(t, -398, 310, "LIGHTNING", 34, GOLD)
    text(t, -398, 278, "the storm writes in fire", 15, WHITE)
    text(t, 0, -332, "midpoint bolts · seeded storm · six strikes a storm",
         14, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "flash", "clouds", "ground", "rain", "bolt",
                "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    sky_bands(T["backdrop"], 0.0)
    draw_ground()
    draw_hud()
    last_q = [0.0]
    for f in range(FRAMES):
        draw_flash(f, last_q)
        draw_clouds(f)
        draw_rain(f)
        draw_bolt(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
