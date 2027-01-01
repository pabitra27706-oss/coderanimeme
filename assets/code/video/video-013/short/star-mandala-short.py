# Video-013 SHORT - Celestial Spiro Star Mandala (portrait 720x1280)
# FULL PROJECT CHANGE (creator 29 Dec 2026: "alter the plan
# and do something like 27th concept. Change full project.")
# The old Aurora Night Sky project is retired. New build uses
# the approved Video-027 Spirograph formula: a visible ring
# machine whose pen draws a symmetrical 8-point star mandala
# progressively, segment by segment, gold/teal/cyan/violet,
# on a deep navy night sky with twinkling stars and orbiting
# star dots. Ring 96 teeth, wheel 60, pen hole 52: the curve
# closes after 5 laps (theta = 10pi) with 8 petal points.
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
SCREEN_W, SCREEN_H = 720, 1280
R_TEETH, R_WHEEL, PEN_D = 96, 60, 52
CENTRE = (0, 60)
SCALE = 3.0
SEG = 1600
DRAW_END = 480
FADE_FRAMES = 45
K = (R_TEETH - R_WHEEL) / R_WHEEL
THETA_CLOSE = 2 * math.pi * (R_WHEEL // math.gcd(R_TEETH, R_WHEEL))
ORBIT_DOTS = 10
BG = (0.03, 0.05, 0.14)
GOLD = (1.00, 0.80, 0.30)
TEAL = (0.25, 0.90, 0.85)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.65, 0.90)
RING_COL = (0.85, 0.68, 0.30)
GEAR_COL = (0.45, 0.85, 0.82)
HALO_COL = (0.42, 0.33, 0.10)
PALETTE = [(1.00, 0.80, 0.30), (0.25, 0.95, 0.85),
           (0.35, 0.65, 1.00), (0.72, 0.45, 1.00)]
FRAME = [0]
T = {}
RNG = random.Random(SEED + 13)
TWO_PI = 2 * math.pi
# twinkle speeds are whole cycles per loop, so the star field is in the
# same state on the last frame as on frame 1 (no jump at the loop seam)
STARS = [(RNG.uniform(-340, 340), RNG.uniform(-620, 620),
          RNG.choice([2, 3, 3, 4]), RNG.uniform(0, 6.28),
          TWO_PI * (5 + i % 9) / FRAMES) for i in range(70)]


def fade_at(f):
    # 1.0 while the mandala is drawing, then it dissolves into the
    # night sky over the last FADE_FRAMES frames. The loop therefore
    # restarts from an almost empty sky instead of cutting hard from
    # a finished mandala back to a blank one.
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
    u = (2.0 * j / SEG + shimmer) % len(PALETTE)
    i = int(u)
    frac = u - i
    a = PALETTE[i]
    b = PALETTE[(i + 1) % len(PALETTE)]
    return (a[0] + (b[0] - a[0]) * frac,
            a[1] + (b[1] - a[1]) * frac,
            a[2] + (b[2] - a[2]) * frac)


def find_tips():
    radii = []
    for j in range(SEG):
        x, y = curve_point(THETA_CLOSE * j / (SEG - 1))
        radii.append(math.hypot(x - CENTRE[0], y - CENTRE[1]))
    peak = max(radii)
    tips = []
    for j in range(SEG):
        if radii[j] >= radii[j - 1] and radii[j] > radii[(j + 1) % SEG] \
                and radii[j] > 0.95 * peak:
            tips.append(curve_point(THETA_CLOSE * j / (SEG - 1)))
    return tips


TIP_POINTS = find_tips()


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


def draw_stars(f):
    t = T["stars"]
    t.clear()
    for idx, (sx, sy, s0, phase, speed) in enumerate(STARS):
        size = int(round(s0 * (0.55 + 0.45 * math.sin(f * speed + phase))))
        if size < 1:
            continue
        col = WHITE if idx % 3 else (0.65, 0.90, 1.00)
        t.penup()
        t.goto(sx, sy)
        t.dot(size, col)


def draw_curve(f):
    t = T["curve"]
    t.clear()
    k = fade_at(f)
    n = points_drawn(f)
    if n < 2:
        return
    if f >= DRAW_END:
        t.pensize(9)
        prev = curve_point(0.0)
        halo = dim(HALO_COL, k)
        for j in range(1, SEG):
            pt = curve_point(THETA_CLOSE * j / (SEG - 1))
            t.penup()
            t.goto(prev)
            t.pencolor(halo)
            t.pendown()
            t.goto(pt)
            prev = pt
        t.penup()
    t.pensize(4)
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


def draw_machine(f):
    t = T["gear"]
    t.clear()
    ring_col = RING_COL
    gear_col = GEAR_COL
    gold = GOLD
    axle = (0.55, 0.45, 0.15)
    cx, cy = CENTRE
    ring_r = R_TEETH * SCALE
    ra = ring_angle(f)
    for k2 in range(36):
        a = ra + 2 * math.pi * k2 / 36
        t.penup()
        t.goto(cx + (ring_r + 8) * math.cos(a),
               cy + (ring_r + 8) * math.sin(a))
        t.dot(11, ring_col)
    hub_r = 58
    t.penup()
    t.goto(cx, cy - hub_r)
    t.pencolor(gear_col)
    t.pensize(3)
    t.pendown()
    t.circle(hub_r)
    t.penup()
    ga = gear_angle(f)
    for s in range(6):
        a = ga + s * math.pi / 3
        t.penup()
        t.goto(cx, cy)
        t.pencolor(gear_col)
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
    t.pencolor(gear_col)
    t.pensize(3)
    t.pendown()
    t.circle(gr)
    t.penup()
    arm = -K * th
    for s in range(3):
        a = arm + s * 2 * math.pi / 3
        t.penup()
        t.goto(gx, gy)
        t.pencolor(gear_col)
        t.pensize(2)
        t.pendown()
        t.goto(gx + gr * 0.92 * math.cos(a),
               gy + gr * 0.92 * math.sin(a))
        t.penup()
    px, py = curve_point(th)
    t.penup()
    t.goto(gx, gy)
    t.pencolor(gold)
    t.pensize(4)
    t.pendown()
    t.goto(px, py)
    t.penup()
    t.goto(px, py)
    t.dot(15, axle)
    t.goto(px, py)
    t.dot(9, gold)
    t.goto(gx, gy)
    t.dot(9, gear_col)
    t.goto(cx, cy)
    t.dot(10, gold)


def draw_fx(f):
    t = T["fx"]
    t.clear()
    gold = GOLD
    white = WHITE
    cx, cy = CENTRE
    ring_r = R_TEETH * SCALE
    for k2 in range(ORBIT_DOTS):
        a = TWO_PI * f / FRAMES + TWO_PI * k2 / ORBIT_DOTS
        t.penup()
        t.goto(cx + (ring_r + 42) * math.cos(a),
               cy + (ring_r + 42) * math.sin(a))
        t.dot(6, gold if k2 % 2 else white)
    px, py = curve_point(theta_at(f))
    if f < DRAW_END:
        for k2 in range(4):
            a = f * 0.35 + k2 * math.pi / 2
            rr = 12 + 6 * ((f + k2 * 5) % 20) / 20
            t.penup()
            t.goto(px + rr * math.cos(a), py + rr * math.sin(a))
            t.dot(3, gold if k2 % 2 else white)
        return
    age = (f - DRAW_END) % 40
    for k2, (tx, ty) in enumerate(TIP_POINTS):
        rr = 10 + 22 * ((age + k2 * 7) % 40) / 40
        ang = k2 * 2.4 + (f - DRAW_END) * 0.05
        t.penup()
        t.goto(tx + rr * math.cos(ang), ty + rr * math.sin(ang) * 0.8)
        t.dot(5, gold if (f // 6 + k2) % 2 else white)
        t.penup()
        t.goto(tx, ty)
        t.dot(4, white if (f // 6 + k2) % 2 else gold)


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
        t.dot(3, (0.20, 0.30, 0.55))
    text(t, 0, 585, "STAR MANDALA", 30, GOLD)
    text(t, 0, 550, "celestial spirograph \u00b7 gold + teal", 15, WHITE)
    text(t, 0, -590, "ring 96 \u00b7 wheel 60 \u00b7 pen 52 \u00b7 8 points", 14, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "stars", "curve", "gear", "fx"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        draw_stars(f)
        draw_curve(f)
        draw_machine(f)
        draw_fx(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
