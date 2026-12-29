# Video-013 LONG - Aurora Night Sky (landscape 1280x720)
# Bright green/teal curtains ripple sideways, a brightness wave
# travels down the rays, stars twinkle, violet is only a thin
# fringe at the curtain edge. All motion runs on whole cycles,
# so the last frame matches the first. Fixed seed.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
BG = (0.03, 0.05, 0.12)
MOUNTAIN = (0.09, 0.12, 0.24)
SNOW = (0.75, 0.85, 1.00)
WHITE, GOLD = (1.00, 1.00, 1.00), (1.00, 0.85, 0.30)
# curtain: (x_start, x_end, top_base_y, ray_length, ray_step)
CURTAINS = [(-620, 90, 175, 350, 14), (130, 620, 235, 310, 14),
            (-520, -140, 255, 250, 18)]
SEG_COLOURS = [(0.35, 1.00, 0.55), (0.10, 0.85, 0.70),
               (0.55, 0.35, 0.95)]       # green, teal, violet fringe
FRAME = [0]
T = {}


def ray_x(x, c, f):
    sway = 16 * math.sin(math.tau * 3 * f / FRAMES + x * 0.010 + c * 2.1)
    return x + sway


def ray_top(x, c, f):
    return CURTAINS[c][2] + 26 * math.sin(
        x * 0.008 + c * 1.7 + math.tau * 2 * f / FRAMES)


def ray_length(x, c, f):
    base = CURTAINS[c][3]
    return base * (0.78 + 0.22 * math.sin(
        x * 0.020 + c + math.tau * 4 * f / FRAMES))


def ray_rays(c):
    x0, x1, _y, _l, step = CURTAINS[c]
    xs = []
    x = x0
    while x <= x1:
        xs.append(x)
        x += step
    return xs


def total_rays():
    return sum(len(ray_rays(c)) for c in range(len(CURTAINS)))


def seg_colour(seg, x, y, f):
    b = 0.72 + 0.28 * math.sin(math.tau * 6 * f / FRAMES - y * 0.010
                               + x * 0.004)
    col = SEG_COLOURS[seg]
    return (col[0] * b, col[1] * b, col[2] * b)


def make_stars(seed):
    rng = random.Random(seed)
    return [(rng.uniform(-630, 630), rng.uniform(-170, 350),
             rng.uniform(0, math.tau)) for _ in range(70)]


def make_mountains(seed):
    rng = random.Random(seed)
    pts = [(-640, -360)]
    x = -640
    while x < 640:
        x += rng.uniform(70, 150)
        pts.append((min(x, 640), rng.uniform(-250, -165)))
        x += rng.uniform(40, 90)
        pts.append((min(x, 640), rng.uniform(-320, -255)))
    pts.append((640, -360))
    return pts


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
    t.penup()


def line(t, p, q, colour, width):
    t.penup()
    t.goto(p[0], p[1])
    t.pencolor(colour)
    t.pensize(width)
    t.pendown()
    t.goto(q[0], q[1])
    t.penup()


def fill_poly(t, pts, colour):
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(colour)
    t.fillcolor(colour)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    for p in pts[1:]:
        t.goto(p[0], p[1])
    t.end_fill()
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_curtains(f):
    t = T["curtain"]
    t.clear()
    for c in range(len(CURTAINS)):
        for x0 in ray_rays(c):
            x = ray_x(x0, c, f)
            yt = ray_top(x0, c, f)
            length = ray_length(x0, c, f)
            y1 = yt - length * 0.45
            y2 = yt - length * 0.85
            y3 = yt - length
            line(t, (x, yt), (x, y1), seg_colour(0, x, yt, f), 7)
            line(t, (x, y1), (x, y2), seg_colour(1, x, y1, f), 6)
            line(t, (x, y2), (x, y3), seg_colour(2, x, y2, f), 4)
    t.penup()


def twinkle(f, stars):
    if f % 6:
        return
    t = T["stars"]
    t.clear()
    for x, y, phase in stars:
        b = 0.55 + 0.45 * math.sin(math.tau * 12 * f / FRAMES + phase)
        t.penup()
        t.goto(x, y)
        t.dot(max(2, int(7 * b)), (0.80 * b, 0.88 * b, 1.00 * b))
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    waves = int(6 * f / FRAMES)
    text(t, 455, -292, "rays rippling: %d" % total_rays(), 20, GOLD)
    text(t, 455, -325, "brightness waves: %d" % waves, 20, WHITE)


def static_art(mountains):
    fill_poly(T["mountain"], mountains, MOUNTAIN)
    for i, (x, y) in enumerate(mountains[1:-1]):
        if y > -210:      # snow cap on the high peaks
            t = T["mountain"]
            t.penup()
            t.goto(x - 16, y - 18)
            t.dot(10, SNOW)
            t.penup()
    # crescent moon with a soft pulsing halo ring
    t = T["moon"]
    t.penup()
    t.goto(520, 255 - 26)
    t.pencolor((0.95, 0.95, 0.88))
    t.fillcolor((0.95, 0.95, 0.88))
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.circle(26)
    t.end_fill()
    t.penup()
    t.goto(532, 255 - 22)
    t.pencolor(BG)
    t.fillcolor(BG)
    t.pendown()
    t.begin_fill()
    t.circle(22)
    t.end_fill()
    t.penup()
    # counter box (on the static header turtle so counter() clears
    # only the score turtle's text)
    b = T["header"]
    b.penup()
    b.goto(298, -352)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(622, -352)
    b.goto(622, -262)
    b.goto(298, -262)
    b.goto(298, -352)
    b.penup()
    text(T["header"], -320, 322, "AURORA", 40, (0.45, 1.00, 0.65))
    text(T["header"], -320, 288, "curtains ripple and glow", 18,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("stars", "curtain", "mountain", "moon", "header",
                "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art(make_mountains(SEED))
    stars = make_stars(SEED + 5)
    for f in range(FRAMES):
        if f % 30 == 0:
            counter(f)
        twinkle(f, stars)
        draw_curtains(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
