# Video-013 SHORT - Aurora Night Sky (portrait 720x1280)
# ~27 seconds, loops seamlessly. Tall bright curtains ripple
# sideways, a brightness wave travels down the rays, stars
# twinkle over snowy mountains. Green/teal dominant, violet
# only a thin fringe. Whole-cycle motion: seamless loop.
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
BG = (0.03, 0.05, 0.12)
MOUNTAIN = (0.09, 0.12, 0.24)
SNOW = (0.75, 0.85, 1.00)
WHITE, GOLD = (1.00, 1.00, 1.00), (1.00, 0.85, 0.30)
CURTAINS = [(-340, 40, 345, 820, 12), (90, 340, 395, 740, 12)]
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
    return [(rng.uniform(-340, 340), rng.uniform(-450, 610),
             rng.uniform(0, math.tau)) for _ in range(60)]


def make_mountains(seed):
    rng = random.Random(seed)
    pts = [(-360, -640)]
    x = -360
    while x < 360:
        x += rng.uniform(60, 120)
        pts.append((min(x, 360), rng.uniform(-450, -380)))
        x += rng.uniform(35, 75)
        pts.append((min(x, 360), rng.uniform(-540, -480)))
    pts.append((360, -640))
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
            line(t, (x, yt), (x, y1), seg_colour(0, x, yt, f), 8)
            line(t, (x, y1), (x, y2), seg_colour(1, x, y1, f), 7)
            line(t, (x, y2), (x, y3), seg_colour(2, x, y2, f), 5)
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
        t.dot(max(2, int(8 * b)), (0.80 * b, 0.88 * b, 1.00 * b))
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    waves = int(6 * f / FRAMES)
    text(t, 0, -562, "rays rippling: %d" % total_rays(), 21, GOLD)
    text(t, 0, -598, "brightness waves: %d" % waves, 21, WHITE)


def static_art(mountains):
    fill_poly(T["mountain"], mountains, MOUNTAIN)
    for x, y in mountains[1:-1]:
        if y > -420:      # snow cap on the high peaks
            t = T["mountain"]
            t.penup()
            t.goto(x - 16, y - 18)
            t.dot(10, SNOW)
            t.penup()
    t = T["moon"]
    t.penup()
    t.goto(252, 468 - 24)
    t.pencolor((0.95, 0.95, 0.88))
    t.fillcolor((0.95, 0.95, 0.88))
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.circle(24)
    t.end_fill()
    t.penup()
    t.goto(263, 468 - 20)
    t.pencolor(BG)
    t.fillcolor(BG)
    t.pendown()
    t.begin_fill()
    t.circle(20)
    t.end_fill()
    t.penup()
    b = T["header"]
    b.penup()
    b.goto(-310, -628)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(310, -628)
    b.goto(310, -532)
    b.goto(-310, -532)
    b.goto(-310, -628)
    b.penup()
    text(T["header"], 0, 568, "AURORA", 40, (0.45, 1.00, 0.65))
    text(T["header"], 0, 528, "curtains ripple and glow", 18,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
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
