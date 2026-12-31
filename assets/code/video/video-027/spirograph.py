# Video-027 LONG - Spirograph (landscape 1280x720)
# The classic hypotrochoid: a pen fixed in a little gear
# rolls around the inside of a big ring and draws a perfect
# 25-point flower. Ring 100 teeth, wheel 52, pen hole at 46:
# the curve closes after 13 laps of the centre (theta = 26pi).
# Restart loop: the drawing completes, sparkles, then the
# finished flower dissolves back into the dark and the pen
# starts a fresh one - a smooth restart instead of a hard cut.
# The sparkles keep moving all through the hold and the fade.
import colorsys
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
R_TEETH, R_WHEEL, PEN_D = 100, 52, 46
CENTRE = (110, -5)
SCALE = 2.45
SEG = 1600
DRAW_END = 1020
FADE_FRAMES = 55
K = (R_TEETH - R_WHEEL) / R_WHEEL
THETA_CLOSE = 2 * math.pi * (R_WHEEL // math.gcd(R_TEETH, R_WHEEL))
BG = (0.05, 0.06, 0.16)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
RING_COL = (0.55, 0.60, 0.78)
GEAR_COL = (0.75, 0.82, 0.95)
FRAME = [0]
T = {}
RNG = random.Random(SEED + 53)
SPARKLES = [(RNG.uniform(-1, 1), RNG.uniform(-1, 1))
            for _ in range(10)]


def fade_at(f):
    # 1.0 while the pen is drawing, then the finished flower dissolves
    # into the background over the last FADE_FRAMES frames, so the loop
    # restarts from an almost blank sheet with no hard cut.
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
    return int(SEG * f / DRAW_END)


def stroke_colour(j, f):
    shimmer = 0.0
    if f >= DRAW_END:
        shimmer = 0.08 * math.sin((f - DRAW_END) * 0.05)
    r, g, b = colorsys.hsv_to_rgb(
        (0.78 * j / SEG + shimmer) % 1.0, 0.85, 0.95)
    return (r, g, b)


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


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_curve(f):
    t = T["curve"]
    t.clear()
    k = fade_at(f)
    n = points_drawn(f)
    if n < 2:
        return
    t.pensize(3)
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


def draw_gear(f):
    t = T["gear"]
    t.clear()
    th = theta_at(f)
    cx, cy = gear_centre(th)
    gr = R_WHEEL * SCALE
    t.penup()
    t.goto(cx, cy - gr)
    t.pencolor(GEAR_COL)
    t.pensize(3)
    t.pendown()
    t.circle(gr)
    t.penup()
    arm = -K * th
    for s in range(3):
        a = arm + s * 2 * math.pi / 3
        t.penup()
        t.goto(cx, cy)
        t.pencolor(GEAR_COL)
        t.pensize(2)
        t.pendown()
        t.goto(cx + gr * 0.92 * math.cos(a),
               cy + gr * 0.92 * math.sin(a))
        t.penup()
    px, py = curve_point(th)
    t.penup()
    t.goto(cx, cy)
    t.pencolor(GOLD)
    t.pensize(4)
    t.pendown()
    t.goto(px, py)
    t.penup()
    t.goto(px, py)
    t.dot(13, GOLD)
    t.goto(cx, cy)
    t.dot(9, GEAR_COL)


def draw_sparkles(f):
    t = T["fx"]
    t.clear()
    if f < DRAW_END:
        return
    k = fade_at(f)
    if k <= 0.02:
        return
    px, py = curve_point(THETA_CLOSE)
    age = (f - DRAW_END) % 40
    for k2, (ox, oy) in enumerate(SPARKLES):
        rr = 14 + 26 * ((age + k2 * 7) % 40) / 40
        ang = k2 * 2.4 + (f - DRAW_END) * 0.05
        t.penup()
        t.goto(px + rr * ox * math.cos(ang),
               py + rr * oy * math.sin(ang))
        t.dot(4, dim(GOLD, k))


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
    for k in range(42):
        a = 2 * math.pi * k / 42
        t.penup()
        t.goto(cx + (ring_r + 7) * math.cos(a),
               cy + (ring_r + 7) * math.sin(a))
        t.dot(11, RING_COL)
    orbit = (R_TEETH - R_WHEEL) * SCALE
    for k in range(60):
        a = 2 * math.pi * k / 60
        t.penup()
        t.goto(cx + orbit * math.cos(a), cy + orbit * math.sin(a))
        t.dot(3, (0.25, 0.30, 0.48))
    text(t, -415, 318, "SPIROGRAPH", 32, GOLD)
    text(t, -415, 286, "one wheel + one pen = magic", 16, WHITE)
    text(t, 430, -300, "ring 100 \u00b7 wheel 52 \u00b7 pen 46", 15, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "curve", "gear", "fx"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        draw_curve(f)
        draw_gear(f)
        draw_sparkles(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
