# Video-017 SHORT - Fourier Drawing (portrait 720x1280)
# ~27 seconds, loops seamlessly. A star drawn by a chain of
# rotating circles (epicycles): a Fourier fit of the star
# outline, traced by the chain tip. Forward, then reverse,
# so the loop is perfect. Fixed shaping, no randomness needed.
import math
import time
import turtle

FRAMES, SLEEP = 600, 0.045
FWD = FRAMES // 2
SEED = 2026
BG = (0.04, 0.05, 0.11)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
PINK = (1.00, 0.55, 0.80)
CX, CY = 0, 30
SCALE = 252
M_SAMPLES = 256
N_TERMS = 23
GUIDE_POINTS = 200
FRAME = [0]
T = {}


def star_vertices():
    verts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rad = 1.0 if i % 2 == 0 else 0.42
        verts.append((rad * math.cos(ang), rad * math.sin(ang)))
    return verts


def star_samples():
    verts = star_vertices()
    edges = []
    total = 0.0
    for i in range(len(verts)):
        a, b = verts[i], verts[(i + 1) % len(verts)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        edges.append((a, b, ln))
        total += ln
    pts = []
    step = total / M_SAMPLES
    ei, acc = 0, 0.0
    for j in range(M_SAMPLES):
        want = j * step
        while acc + edges[ei][2] < want:
            acc += edges[ei][2]
            ei = (ei + 1) % len(edges)
        a, b, ln = edges[ei]
        fr = (want - acc) / ln if ln else 0.0
        pts.append((a[0] + (b[0] - a[0]) * fr,
                    a[1] + (b[1] - a[1]) * fr))
    return pts


SAMPLES = star_samples()


def compute_terms():
    coeffs = []
    for n in range(-M_SAMPLES // 2, M_SAMPLES // 2):
        re = im = 0.0
        for j, (x, y) in enumerate(SAMPLES):
            ang = -2 * math.pi * n * j / M_SAMPLES
            ca, sa = math.cos(ang), math.sin(ang)
            re += x * ca - y * sa
            im += x * sa + y * ca
        re /= M_SAMPLES
        im /= M_SAMPLES
        coeffs.append((n, math.hypot(re, im), math.atan2(im, re)))
    zero = next(c for c in coeffs if c[0] == 0)
    rest = sorted((c for c in coeffs if c[0] != 0),
                  key=lambda c: -c[1])[:N_TERMS - 1]
    terms = [zero] + sorted(rest, key=lambda c: -c[1])
    return terms


TERMS = compute_terms()
CENTRE_OFF = (SCALE * TERMS[0][1] * math.cos(TERMS[0][2]),
              SCALE * TERMS[0][1] * math.sin(TERMS[0][2]))
CHAIN = TERMS[1:]


def curve_point(theta):
    x = y = 0.0
    for n, mag, ph in TERMS:
        a = n * theta + ph
        x += mag * math.cos(a)
        y += mag * math.sin(a)
    return (x, y)


def theta_of(f):
    p = f / FWD if f <= FWD else (FRAMES - f) / FWD
    return math.tau * p


def chain_centres(theta):
    cx = CX + CENTRE_OFF[0]
    cy = CY + CENTRE_OFF[1]
    pts = [(cx, cy)]
    for n, mag, ph in CHAIN:
        a = n * theta + ph
        r = mag * SCALE
        cx += r * math.cos(a)
        cy += r * math.sin(a)
        pts.append((cx, cy))
    return pts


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


def draw_chain(theta):
    t = T["chain"]
    t.clear()
    centres = chain_centres(theta)
    for i, (n, mag, ph) in enumerate(CHAIN):
        cx, cy = centres[i]
        r = mag * SCALE
        if r < 1.5:
            continue
        t.penup()
        t.goto(cx, cy - r)
        t.pencolor(lerp(BG, (0.55, 0.65, 1.00), 0.45))
        t.pensize(1)
        t.pendown()
        t.circle(r)
        seg(t, centres[i], centres[i + 1],
            lerp(BG, PINK, 0.55), 2)
        t.goto(centres[i + 1][0], centres[i + 1][1])
        t.dot(7, WHITE)
    t.penup()
    return centres[-1]


def draw_curve(theta):
    t = T["curve"]
    t.clear()
    done = theta / math.tau
    prev = None
    for i in range(GUIDE_POINTS + 1):
        tt = math.tau * i / GUIDE_POINTS
        x, y = curve_point(tt)
        p = (CX + x * SCALE, CY + y * SCALE)
        if prev is not None:
            seg(t, prev, p, lerp(BG, GOLD, 0.22), 2)
        prev = p
    prev = None
    for i in range(GUIDE_POINTS + 1):
        frac = i / GUIDE_POINTS
        if frac > done:
            break
        tt = math.tau * frac
        x, y = curve_point(tt)
        p = (CX + x * SCALE, CY + y * SCALE)
        if prev is not None:
            seg(t, prev, p, GOLD, 6)
        prev = p
    tip = (CX + curve_point(theta)[0] * SCALE,
           CY + curve_point(theta)[1] * SCALE)
    t.penup()
    t.goto(tip[0], tip[1])
    t.dot(22, GOLD)
    t.dot(11, WHITE)
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    pct = int(100 * theta_of(f) / math.tau)
    text(t, 0, -472, "star traced: %d%%" % pct, 23, GOLD)


def static_art():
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
    text(b, 0, -422, "EPICYCLES", 24, GOLD)
    text(b, 0, -522, "circles in chain: %d" % len(CHAIN), 21, WHITE)
    text(b, 0, -575, "big circles steer the small ones", 16, WHITE)
    text(b, 0, 585, "FOURIER DRAWING", 36, GOLD)
    text(b, 0, 548, "circles draw a star", 18, (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("curve", "chain", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        th = theta_of(f)
        if f % 15 == 0:
            counter(f)
        draw_curve(th)
        draw_chain(th)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
