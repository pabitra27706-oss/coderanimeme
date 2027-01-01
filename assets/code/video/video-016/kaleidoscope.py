# Video-016 LONG - Kaleidoscope (landscape 1280x720)
# A six-fold mandala drawn from one petal curve copied around
# the centre. The whole pattern slowly rotates while its petals
# breathe and the colours cycle. Every motion runs on whole
# cycles, so frame 1200 equals frame 0. Fixed seed.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
BG = (0.04, 0.04, 0.10)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
CX, CY = -140, -10
R0 = 215
FOLDS = 6                       # six-fold symmetry
PETALS = 7                      # radial bumps in the base curve
M_POINTS = 110                  # points along the base curve
ROT_TURNS = 2                   # whole turns per run (loop)
PETAL_CYCLES = 3                # petal breathing cycles per run
COLOUR_CYCLES = 2
FRAME = [0]
T = {}


def mandala_radius(t, f):
    return R0 * (0.62 + 0.38 * math.sin(
        PETALS * t + math.tau * PETAL_CYCLES * f / FRAMES))


def mandala_point(t, f, k=0):
    ang = t + math.tau * ROT_TURNS * f / FRAMES + k * math.tau / FOLDS
    r = mandala_radius(t, f)
    return (CX + r * math.cos(ang), CY + r * math.sin(ang))


def seg_colour(s_frac, f):
    tt = math.tau * (COLOUR_CYCLES * s_frac + COLOUR_CYCLES * f / FRAMES)
    return tuple(max(0.12, min(1.0, 0.55 + 0.45 * math.sin(tt + ph)))
                 for ph in (0.0, 2.1, 4.2))


def make_stars(seed):
    rng = random.Random(seed)
    return [(rng.uniform(-625, 625), rng.uniform(-335, 335),
             rng.uniform(0, math.tau)) for _ in range(36)]


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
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


def draw_mandala(f):
    t = T["mandala"]
    t.clear()
    for k in range(FOLDS):
        prev = mandala_point(0.0, f, k)
        for i in range(1, M_POINTS + 1):
            tt = math.tau * i / M_POINTS
            cur = mandala_point(tt, f, k)
            seg(t, prev, cur, seg_colour(i / M_POINTS, f), 4)
            prev = cur
    t.penup()


def draw_fx(f):
    t = T["fx"]
    t.clear()
    # pulsing centre rings
    for i, rr in enumerate((26, 44, 62)):
        rad = rr * (1 + 0.10 * math.sin(
            math.tau * 4 * f / FRAMES + i * 1.3))
        t.penup()
        t.goto(CX, CY - rad)
        t.pencolor(GOLD if i % 2 else WHITE)
        t.pensize(3)
        t.pendown()
        t.circle(rad)
        t.penup()
    # outer dot ring counter-rotating (one whole turn per run)
    for j in range(24):
        ang = math.tau * j / 24 - math.tau * f / FRAMES
        x = CX + (R0 + 48) * math.cos(ang)
        y = CY + (R0 + 48) * math.sin(ang)
        b = 0.65 + 0.35 * math.sin(math.tau * 2 * f / FRAMES + j)
        t.penup()
        t.goto(x, y)
        t.dot(11, (1.00 * b, 0.82 * b, 0.35 * b))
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
        t.dot(max(2, int(6 * b)), (0.80 * b, 0.86 * b, 1.00 * b))
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    deg = int(360 * ROT_TURNS * f / FRAMES) % 360
    text(t, 477, -58, "rotation: %d deg" % deg, 22, WHITE)


def static_art():
    b = T["header"]
    b.penup()
    b.goto(330, -285)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(625, -285)
    b.goto(625, 150)
    b.goto(330, 150)
    b.goto(330, -285)
    b.penup()
    text(b, 477, 102, "PATTERN", 26, GOLD)
    text(b, 477, -8, "symmetry: six-fold", 21, WHITE)
    text(b, 477, -120, "petals: %d" % PETALS, 21, WHITE)
    text(b, 477, -185, "one curve, drawn", 17, WHITE)
    text(b, 477, -215, "copied six ways", 17, WHITE)
    text(b, CX, 318, "KALEIDOSCOPE", 36, GOLD)
    text(b, CX, 284, "six-fold symmetry dance", 18, (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("stars", "mandala", "fx", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    stars = make_stars(SEED + 5)
    for f in range(FRAMES):
        if f % 15 == 0:
            counter(f)
        twinkle(f, stars)
        draw_mandala(f)
        draw_fx(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
