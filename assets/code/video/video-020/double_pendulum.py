# Video-020 LONG - Double Pendulum (landscape 1280x720)
# Two hinged arms swing under gravity, solved with RK4. The
# motion is chaotic: near-identical starts diverge wildly.
# Glowing trails follow both bobs; the panel shows the angles
# and total energy (which physics keeps constant). Fixed seed.
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
FWD = FRAMES // 2                 # play forward, then the same physics back
SEED = 2026
BG = (0.04, 0.05, 0.11)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
ARM = (0.85, 0.88, 1.00)
BOB1 = (1.00, 0.45, 0.25)
BOB2 = (0.30, 0.90, 0.95)
PX, PY = -230, 60                 # pivot mount point
SCALE = 140                       # pixels per metre
L1 = L2 = 1.0
M1, M2, G = 1.0, 1.0, 9.81
DT = 0.05                         # physics seconds per frame
SUB = 8
TH0 = (2.0, 2.45, 0.0, 0.0)       # th1, th2, w1, w2
TRAIL2, TRAIL1 = 110, 55
FRAME = [0]
T = {}
HIST = []


def deriv(s):
    th1, th2, w1, w2 = s
    d = th1 - th2
    den = 2 * M1 + M2 - M2 * math.cos(2 * d)
    dw1 = (-G * (2 * M1 + M2) * math.sin(th1)
           - M2 * G * math.sin(th1 - 2 * th2)
           - 2 * math.sin(d) * M2 * (w2 * w2 * L2
                                     + w1 * w1 * L1 * math.cos(d))) \
        / (L1 * den)
    dw2 = (2 * math.sin(d) * (w1 * w1 * L1 * (M1 + M2)
                              + G * (M1 + M2) * math.cos(th1)
                              + w2 * w2 * L2 * M2 * math.cos(d))) \
        / (L2 * den)
    return (w1, w2, dw1, dw2)


def rk4(s, h):
    k1 = deriv(s)
    k2 = deriv(tuple(s[i] + k1[i] * h / 2 for i in range(4)))
    k3 = deriv(tuple(s[i] + k2[i] * h / 2 for i in range(4)))
    k4 = deriv(tuple(s[i] + k3[i] * h for i in range(4)))
    return tuple(s[i] + h * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) / 6
                 for i in range(4))


def simulate():
    s = TH0
    hist = [s]
    for _ in range(FWD + 1):
        for _ in range(SUB):
            s = rk4(s, DT / SUB)
        hist.append(s)
    return hist


def frame_g(f):
    """Forward then reverse: the last frame flows back into frame 1,
    so the loop point never snaps the arms to the start pose."""
    return f if f <= FWD else FRAMES - f


def energy(s):
    th1, th2, w1, w2 = s
    ke = 0.5 * M1 * (L1 * w1) ** 2 \
        + 0.5 * M2 * ((L1 * w1) ** 2 + (L2 * w2) ** 2
                      + 2 * L1 * L2 * w1 * w2 * math.cos(th1 - th2))
    pe = -(M1 + M2) * G * L1 * math.cos(th1) - M2 * G * L2 * math.cos(th2)
    return ke + pe


def bob_positions(s):
    th1, th2, _w1, _w2 = s
    x1 = PX + SCALE * L1 * math.sin(th1)
    y1 = PY - SCALE * L1 * math.cos(th1)
    x2 = x1 + SCALE * L2 * math.sin(th2)
    y2 = y1 - SCALE * L2 * math.cos(th2)
    return (x1, y1), (x2, y2)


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


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_trail(g, which, hero):
    t = T["trail"]
    n = TRAIL2 if which == 2 else TRAIL1
    for j in range(n, 0, -1):
        if g - j < 0:
            continue
        p1 = bob_positions(HIST[g - j])[which - 1]
        p2 = bob_positions(HIST[g - j + 1])[which - 1]
        tt = 1 - j / n
        seg(t, p1, p2, lerp(BG, hero, tt * 0.95),
            max(2, int(2 + 3 * tt)))


def draw_arms(g):
    t = T["arms"]
    t.clear()
    (x1, y1), (x2, y2) = bob_positions(HIST[g])
    seg(t, (PX, PY), (x1, y1), ARM, 6)
    seg(t, (x1, y1), (x2, y2), ARM, 6)
    t.penup()
    t.goto(PX, PY)
    t.dot(16, GOLD)
    t.goto(x1, y1)
    t.dot(42, BOB1)
    t.dot(20, WHITE)
    t.goto(x2, y2)
    t.dot(34, BOB2)
    t.dot(16, WHITE)
    t.penup()


def counter(g):
    t = T["score"]
    t.clear()
    th1, th2, _w1, _w2 = HIST[g]
    e_pct = 100 * energy(HIST[g]) / energy(TH0)
    text(t, 385, -58, "arm 1: %d deg" % int(math.degrees(th1) % 360),
         22, BOB1)
    text(t, 385, -108, "arm 2: %d deg" % int(math.degrees(th2) % 360),
         22, BOB2)
    text(t, 385, -158, "energy: %.1f%%" % e_pct, 22, GOLD)


def static_art():
    t = T["mount"]
    t.penup()
    t.goto(PX - 150, PY + 26)
    t.pencolor((0.55, 0.60, 0.90))
    t.pensize(6)
    t.pendown()
    t.goto(PX + 150, PY + 26)
    t.penup()
    t.goto(PX, PY + 26)
    t.pensize(5)
    t.pendown()
    t.goto(PX, PY)
    t.penup()
    b = T["header"]
    b.penup()
    b.goto(150, -255)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(620, -255)
    b.goto(620, 150)
    b.goto(150, 150)
    b.goto(150, -255)
    b.penup()
    text(b, 385, 102, "PHYSICS", 26, GOLD)
    text(b, 385, -205, "energy stays constant", 17, WHITE)
    text(b, 385, -232, "tiny changes, wild paths", 17, WHITE)
    text(b, 385, 305, "DOUBLE PENDULUM", 32, GOLD)
    text(b, 385, 268, "chaos on a hinge", 18, (0.82, 0.88, 1.00))


def main():
    global HIST
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("mount", "trail", "arms", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    HIST = simulate()
    static_art()
    for f in range(FRAMES):
        g = frame_g(f)
        if f % 15 == 0:
            counter(g)
        t = T["trail"]
        t.clear()
        draw_trail(g, 1, BOB1)
        draw_trail(g, 2, BOB2)
        draw_arms(g)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
