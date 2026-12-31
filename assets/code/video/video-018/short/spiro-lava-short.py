# Video-018 SHORT - Spiro Lava Rings (portrait 720x1280)
# FULL PROJECT CHANGE (creator 29 Dec 2026: "alter the plan
# and do something like 27th concept. Change full project.")
# The old Lava Lamp Blobs project is retired. New build uses
# the approved Video-027 Spirograph formula on a hot theme:
# two counter-rotating orange-red rings, a pen drawing THICK
# GLOWING overlapping loops progressively; where loops cross,
# brighter pooled glow zones pulse (the lava merge feeling -
# no lamp glass, no goo blobs). Rising embers behind.
# Ring 90 teeth, wheel 42, pen hole 36: closes after 7 laps
# (theta = 14pi) with 15 points and rich self-overlaps.
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
SCREEN_W, SCREEN_H = 720, 1280
R_TEETH, R_WHEEL, PEN_D = 90, 42, 36
CENTRE = (0, 40)
SCALE = 3.3
SEG = 1600
DRAW_END = 480
FADE_FRAMES = 45
K = (R_TEETH - R_WHEEL) / R_WHEEL
THETA_CLOSE = 2 * math.pi * (R_WHEEL // math.gcd(R_TEETH, R_WHEEL))
TWO_PI = 2 * math.pi
BG = (0.15, 0.05, 0.07)
ORANGE = (1.00, 0.45, 0.10)
HOTPINK = (1.00, 0.35, 0.60)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.95, 0.65, 0.50)
RING_COL = (0.95, 0.40, 0.15)
GEAR_COL = (1.00, 0.60, 0.25)
UNDER_COL = (0.45, 0.16, 0.05)
POOL_HOT = (1.00, 0.85, 0.45)
PALETTE = [(1.00, 0.45, 0.10), (1.00, 0.20, 0.25),
           (1.00, 0.35, 0.60), (1.00, 0.80, 0.20)]
FRAME = [0]
T = {}
RNG = random.Random(SEED + 18)
EMBER_SPAN = 1240.0
# embers rise a whole number of screen-spans per loop, so they sit in the
# same place on the last frame as on frame 1 (no jump at the loop seam)
EMBERS = [(RNG.uniform(-340, 340), RNG.uniform(-620, 620),
           EMBER_SPAN * (1 + i % 5) / FRAMES, RNG.uniform(0, 6.28),
           RNG.choice([3, 4, 5])) for i in range(42)]


def fade_at(f):
    # 1.0 while the rings are being drawn, then the finished pattern
    # dissolves into the dark background over the last FADE_FRAMES frames
    # so the loop restarts from an almost empty frame instead of cutting.
    left = FRAMES - 1 - f
    if left >= FADE_FRAMES:
        return 1.0
    return left / float(FADE_FRAMES)


def dim(col, k):
    return (BG[0] + (col[0] - BG[0]) * k,
            BG[1] + (col[1] - BG[1]) * k,
            BG[2] + (col[2] - BG[2]) * k)


def curve_point(theta):
    x = (R_TEETH - R_WHEEL) * math.cos(theta) \
        + PEN_D * math.cos(K * theta)
    y = (R_TEETH - R_WHEEL) * math.sin(theta) \
        - PEN_D * math.sin(K * theta)
    return (CENTRE[0] + SCALE * x, CENTRE[1] + SCALE * y)


def gear_centre(theta):
    rr = (R_TEETH - R_WHEEL) * SCALE
    return (CENTRE[0] + rr * math.cos(theta),
            CENTRE[1] + rr * math.sin(theta))


def theta_at(f):
    return THETA_CLOSE * min(f, DRAW_END) / DRAW_END


def points_drawn(f):
    if f >= DRAW_END:
        return SEG
    return min(SEG, 24 + int(SEG * f / DRAW_END))


def ring_angle(f):
    return TWO_PI * f / FRAMES


def gear_angle(f):
    return -TWO_PI * 6 * f / FRAMES


def stroke_colour(j, f):
    shimmer = 0.0
    if f >= DRAW_END:
        shimmer = 0.10 * math.sin((f - DRAW_END) * 0.05)
    u = (2.5 * j / SEG + shimmer) % len(PALETTE)
    i = int(u)
    frac = u - i
    a = PALETTE[i]
    b = PALETTE[(i + 1) % len(PALETTE)]
    return (a[0] + (b[0] - a[0]) * frac,
            a[1] + (b[1] - a[1]) * frac,
            a[2] + (b[2] - a[2]) * frac)


def seg_cross(a, b, c, d):
    rx, ry = b[0] - a[0], b[1] - a[1]
    sx, sy = d[0] - c[0], d[1] - c[1]
    den = rx * sy - ry * sx
    if abs(den) < 1e-12:
        return None
    t = ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / den
    u = ((c[0] - a[0]) * ry - (c[1] - a[1]) * rx) / den
    if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
        return (a[0] + t * rx, a[1] + t * ry)
    return None


def find_pools():
    step = 2
    pts = [curve_point(THETA_CLOSE * j / (SEG - 1))
           for j in range(0, SEG, step)]
    m = len(pts)
    found = []
    min_d = 6.0 * SCALE
    for i in range(m):
        a, b = pts[i], pts[(i + 1) % m]
        for j in range(i + 3, m):
            if i == 0 and j == m - 1:
                continue
            c, d = pts[j], pts[(j + 1) % m]
            if max(a[0], b[0]) < min(c[0], d[0]) \
                    or max(c[0], d[0]) < min(a[0], b[0]) \
                    or max(a[1], b[1]) < min(c[1], d[1]) \
                    or max(c[1], d[1]) < min(a[1], b[1]):
                continue
            p = seg_cross(a, b, c, d)
            if p is None:
                continue
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) >= min_d
                   for q, _ in found):
                found.append((p, max(i, j) * step))
    return found


POOLS = find_pools()


def pool_scale(f):
    # whole pulses per loop so the pooling glow is in the same state at
    # the end of the run as at the start
    return 0.75 + 0.45 * (0.5 + 0.5 * math.sin(TWO_PI * 9 * f / FRAMES))


def ember_pos(k, f):
    x0, y0, speed, phase, _size = EMBERS[k]
    y = -620.0 + ((y0 + 620.0 + speed * f) % EMBER_SPAN)
    x = x0 + 14 * math.sin(TWO_PI * 3 * f / FRAMES + phase)
    return (x, y)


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


def draw_embers(f):
    t = T["embers"]
    t.clear()
    boost = 2.2 if f >= DRAW_END else 1.0
    for k in range(len(EMBERS)):
        ex, ey = ember_pos(k, f)
        size = EMBERS[k][4]
        pulse = 0.7 + 0.3 * math.sin(TWO_PI * 11 * f / FRAMES + k * 1.7)
        sz = max(1, int(round(size * pulse * boost)))
        col = (ORANGE, (1.00, 0.65, 0.15), (1.00, 0.25, 0.20))[k % 3]
        t.penup()
        t.goto(ex, ey)
        t.dot(sz, col)


def draw_curve(f):
    t = T["curve"]
    t.clear()
    k = fade_at(f)
    n = points_drawn(f)
    if n < 2:
        return
    t.pensize(14)
    prev = curve_point(0.0)
    under = dim(UNDER_COL, k)
    for j in range(1, n):
        pt = curve_point(THETA_CLOSE * j / (SEG - 1))
        t.penup()
        t.goto(prev)
        t.pencolor(under)
        t.pendown()
        t.goto(pt)
        prev = pt
    t.penup()
    t.pensize(7)
    prev = curve_point(0.0)
    for j in range(1, n):
        th = THETA_CLOSE * j / (SEG - 1)
        pt = curve_point(th)
        t.penup()
        t.goto(prev)
        t.pencolor(dim(stroke_colour(j, f), k))
        t.pendown()
        t.goto(pt)
        prev = pt
    t.penup()


def draw_pools(f):
    t = T["pools"]
    t.clear()
    k = fade_at(f)
    n = points_drawn(f)
    sc = pool_scale(f)
    for (px, py), born in POOLS:
        if n <= born:
            continue
        t.penup()
        t.goto(px, py)
        t.dot(int(round(26 * sc)), dim((0.55, 0.20, 0.08), k))
        t.goto(px, py)
        t.dot(int(round(15 * sc)), dim(ORANGE, k))
        t.goto(px, py)
        t.dot(int(round(7 * sc)), dim(POOL_HOT, k))


def draw_machine(f):
    t = T["gear"]
    t.clear()
    cx, cy = CENTRE
    ring_r = R_TEETH * SCALE
    ra = ring_angle(f)
    for k in range(36):
        a = ra + 2 * math.pi * k / 36
        t.penup()
        t.goto(cx + (ring_r + 8) * math.cos(a),
               cy + (ring_r + 8) * math.sin(a))
        t.dot(11, RING_COL)
    hub_r = 52
    t.penup()
    t.goto(cx, cy - hub_r)
    t.pencolor(GEAR_COL)
    t.pensize(3)
    t.pendown()
    t.circle(hub_r)
    t.penup()
    ga = gear_angle(f)
    for s in range(6):
        a = ga + s * math.pi / 3
        t.penup()
        t.goto(cx, cy)
        t.pencolor(GEAR_COL)
        t.pensize(2)
        t.pendown()
        t.goto(cx + (hub_r - 6) * math.cos(a),
               cy + (hub_r - 6) * math.sin(a))
        t.penup()
    th = theta_at(f)
    gx, gy = gear_centre(th)
    gr = R_WHEEL * SCALE
    t.penup()
    t.goto(gx, gy - gr)
    t.pencolor(GEAR_COL)
    t.pensize(3)
    t.pendown()
    t.circle(gr)
    t.penup()
    arm = -K * th
    for s in range(3):
        a = arm + s * 2 * math.pi / 3
        t.penup()
        t.goto(gx, gy)
        t.pencolor(GEAR_COL)
        t.pensize(2)
        t.pendown()
        t.goto(gx + gr * 0.92 * math.cos(a),
               gy + gr * 0.92 * math.sin(a))
        t.penup()
    px, py = curve_point(th)
    t.penup()
    t.goto(gx, gy)
    t.pencolor(HOTPINK)
    t.pensize(4)
    t.pendown()
    t.goto(px, py)
    t.penup()
    t.goto(px, py)
    t.dot(16, (0.60, 0.25, 0.10))
    t.goto(px, py)
    t.dot(9, POOL_HOT)
    t.goto(gx, gy)
    t.dot(9, GEAR_COL)
    t.goto(cx, cy)
    t.dot(10, ORANGE)


def draw_fx(f):
    t = T["fx"]
    t.clear()
    if f < DRAW_END:
        return
    k = fade_at(f)
    px, py = curve_point(THETA_CLOSE)
    age = (f - DRAW_END) % 40
    for k2 in range(10):
        rr = 14 + 30 * ((age + k2 * 7) % 40) / 40
        ang = k2 * 2.4 + (f - DRAW_END) * 0.05
        t.penup()
        t.goto(px + rr * math.cos(ang), py + rr * math.sin(ang))
        t.dot(4, dim(POOL_HOT, k) if k2 % 2 else dim(ORANGE, k))


def static_art():
    t = T["backdrop"]
    cx, cy = CENTRE
    ring_r = R_TEETH * SCALE
    t.penup()
    t.goto(cx, cy - ring_r)
    t.pencolor(RING_COL)
    t.pensize(4)
    t.pendown()
    t.circle(ring_r)
    t.penup()
    orbit = (R_TEETH - R_WHEEL) * SCALE
    for k in range(60):
        a = 2 * math.pi * k / 60
        t.penup()
        t.goto(cx + orbit * math.cos(a), cy + orbit * math.sin(a))
        t.dot(3, (0.35, 0.18, 0.20))
    text(t, 0, 592, "SPIRO LAVA RINGS", 28, ORANGE)
    text(t, 0, 556, "counter-rotating lava machine", 15, WHITE)
    text(t, 0, -602, "ring 90 \u00b7 wheel 42 \u00b7 pen 36", 14, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "embers", "curve", "pools", "gear", "fx"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        draw_embers(f)
        draw_curve(f)
        draw_pools(f)
        draw_machine(f)
        draw_fx(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
