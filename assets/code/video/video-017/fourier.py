# Video-017 LONG - Fourier Drawing (landscape 1280x720)
# A star is drawn by a chain of rotating circles (epicycles).
# The star's outline is fitted with a discrete Fourier series;
# each circle adds one turning term and the tip of the chain
# traces the star. Forward trace, then reverse: perfect loop.
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
FWD = FRAMES // 2
TRACES = 4                        # full star passes per forward half
SEED = 2026
BG = (0.04, 0.05, 0.11)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
PINK = (1.00, 0.55, 0.80)
CX, CY = -170, -15
SCALE = 225
M_SAMPLES = 256
N_TERMS = 23                      # epicycles kept (incl. centre)
GUIDE_POINTS = 220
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
    """Uniform arc-length samples of the star outline (data space)."""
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
    """DFT of the samples; keep the N_TERMS largest harmonics."""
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
CHAIN = TERMS[1:]                 # circles, biggest first


def curve_point(theta):
    x = y = 0.0
    for n, mag, ph in TERMS:
        a = n * theta + ph
        x += mag * math.cos(a)
        y += mag * math.sin(a)
    return (x, y)


def theta_of(f):
    """Forward trace then reverse (triangle playback), 3 passes a side."""
    p = f / FWD if f <= FWD else (FRAMES - f) / FWD
    return math.tau * TRACES * p


def progress(f):
    """How much of the current pass is drawn (0..1)."""
    return (theta_of(f) / math.tau) % 1.0


def chain_centres(theta):
    """Pixel centres of every epicycle along the chain."""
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


def draw_chain(theta, f):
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
        t.dot(6, WHITE)
    t.penup()
    # small sparks orbiting the centre so quiet moments still move
    c0x, c0y = centres[0]
    for k in range(3):
        a = math.tau * (8 * f / FRAMES) + k * math.tau / 3
        t.penup()
        t.goto(c0x + 34 * math.cos(a), c0y + 34 * math.sin(a))
        t.dot(6, GOLD if k % 2 else PINK)
    t.penup()
    return centres[-1]


def draw_curve(theta, done, f):
    t = T["curve"]
    t.clear()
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
            seg(t, prev, p, GOLD, 5)
        prev = p
    tip = (CX + curve_point(theta)[0] * SCALE,
           CY + curve_point(theta)[1] * SCALE)
    pulse = 3 * math.sin(math.tau * 8 * f / FRAMES)
    t.penup()
    t.goto(tip[0], tip[1])
    t.dot(20 + pulse, GOLD)
    t.dot(10, WHITE)
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    pct = int(100 * progress(f))
    text(t, 385, -58, "star traced: %d%%" % pct, 23, GOLD)


def static_art():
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
    text(b, 385, 102, "EPICYCLES", 26, GOLD)
    text(b, 385, -8, "circles in chain: %d" % len(CHAIN), 21, WHITE)
    text(b, 385, -125, "big circles steer", 17, WHITE)
    text(b, 385, -155, "the small ones", 17, WHITE)
    text(b, CX, 300, "FOURIER DRAWING", 34, GOLD)
    text(b, CX, 264, "circles draw a star", 18, (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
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
        draw_curve(th, progress(f), f)
        draw_chain(th, f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
