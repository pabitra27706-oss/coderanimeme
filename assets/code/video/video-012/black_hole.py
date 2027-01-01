# Video-012 LONG - Black Hole Accretion Disk (landscape 1280x720)
# 150 particles orbit a black hole on a tilted disk. Inner orbits
# are faster (more revolutions), jets stream from the poles, the
# photon ring pulses. Every orbit count is a whole number, so the
# last frame matches the first. Fixed seed: identical run always.
import math
import random
import time
import turtle

CX, CY = -210, 10                 # black hole centre
R_MIN, R_MAX = 105, 340           # accretion disk radii
HORIZON_R, PHOTON_R = 64, 74     # event horizon / photon ring
TILT = 0.52                       # disk squash (viewed at an angle)
N_PARTS, BASE_ORBITS = 520, 8
FRAMES, SLEEP = 1400, 0.03
JET_CYCLE, JET_LEN = 350, 320     # jet particles recycle every 350f
PULSE_CYCLES = 40                 # photon-ring pulses per run
SEED = 2026
BG = (0.03, 0.04, 0.11)
WHITE, GOLD = (1.00, 1.00, 1.00), (1.00, 0.80, 0.10)
FRAME = [0]
T = {}


def disk_colour(r):
    if r < 145:
        return (1.00, 0.95, 0.80)     # inner: white-hot
    if r < 230:
        return (1.00, 0.72, 0.25)     # middle: gold
    return (0.95, 0.45, 0.12)         # outer: orange


def make_disk(seed):
    rng = random.Random(seed)
    parts = []
    for _ in range(N_PARTS):
        r = R_MIN + (R_MAX - R_MIN) * rng.random() ** 0.8
        orbits = max(2, round(BASE_ORBITS * (R_MIN / r) ** 1.5))
        parts.append((r, rng.uniform(0, math.tau), orbits,
                      rng.randint(5, 10), disk_colour(r)))
    return parts


def disk_pos(p, f):
    r, a0, orbits, _size, _col = p
    a = a0 + math.tau * orbits * f / FRAMES
    return (CX + r * math.cos(a), CY + r * math.sin(a) * TILT,
            math.sin(a) < 0)


def make_jets(seed):
    rng = random.Random(seed)
    jets = []
    for _ in range(90):
        jets.append((rng.choice((-1, 1)), rng.uniform(-26, 26),
                     rng.randrange(JET_CYCLE), rng.uniform(0, math.tau)))
    return jets


def jet_pos(j, f):
    side, spread, off, phase = j
    s = ((f + off) % JET_CYCLE) / JET_CYCLE
    wiggle = 4 * math.sin(math.tau * 24 * f / FRAMES + phase) * s
    return (CX + spread * (0.4 + 1.6 * s) + wiggle,
            CY + side * s * JET_LEN, s)


def make_stars(seed):
    rng = random.Random(seed)
    stars = []
    for _ in range(46):
        x = rng.uniform(-630, 240)
        y = rng.uniform(-350, 350)
        if abs(x - CX) < 360 and abs(y - CY) < 200:
            continue
        stars.append((x, y, rng.uniform(0, math.tau)))
    return stars

def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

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


def pulse(f):
    t = T["ring"]
    t.clear()
    wob = math.sin(math.tau * PULSE_CYCLES * f / FRAMES)
    for r, col, w in ((PHOTON_R + 7 + 2 * wob, (0.42, 0.30, 0.10), 4),
                      (PHOTON_R + 2 * wob, (1.00, 0.90, 0.55), 4),
                      (PHOTON_R - 4 + 2 * wob, (1.00, 1.00, 0.92), 2)):
        t.penup()
        t.goto(CX, CY - r)
        t.pencolor(col)
        t.pensize(w)
        t.pendown()
        t.circle(r)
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
        t.dot(max(2, int(7 * b)), (0.75 * b, 0.82 * b, 1.00 * b))
    t.penup()


def draw_disk(f, parts):
    back, front = T["disk_back"], T["disk_front"]
    back.clear()
    front.clear()
    for p in parts:
        r, a0, orbits, size, col = p
        a = a0 + math.tau * orbits * f / FRAMES
        x, y, is_front = disk_pos(p, f)
        t = front if is_front else back
        delta = 16.0 / max(r, 1.0)
        x0 = CX + r * math.cos(a - delta)
        y0 = CY + r * math.sin(a - delta) * TILT
        t.penup()
        t.goto(x0, y0)
        t.pencolor(mixc(BG, col, 0.45))
        t.pensize(max(2, size - 2))
        t.pendown()
        t.goto(x, y)
        t.penup()
        t.goto(x, y)
        t.dot(size, col)
    back.penup()
    front.penup()


def draw_jets(f, jets):
    t = T["jets"]
    t.clear()
    for j in jets:
        x, y, s = jet_pos(j, f)
        side = j[0]
        bright = 1.0 - s
        t.penup()
        t.goto(x, y)
        t.dot(max(4, int(18 * bright + 4)),
              mixc(BG, (0.55, 0.80, 1.00), 0.18 + 0.30 * bright))
        t.penup()
        t.goto(x, y)
        t.dot(max(3, int(10 * bright + 3)),
              (0.55 * (0.4 + 0.6 * bright), 0.80 * (0.4 + 0.6 * bright),
               0.4 + 0.6 * bright))
        t.penup()
        t.goto(x, y - side * (14 * bright + 4))
        t.pencolor(mixc(BG, (0.55, 0.80, 1.00), 0.35 * bright))
        t.pensize(2)
        t.pendown()
        t.goto(x, y)
        t.penup()
    t.penup()


def draw_disk_guides():
    """Soft glow backdrop plus dense elliptical orbit bands (static)."""
    t = T["guides"]
    for rr, tt in ((R_MAX + 80, 0.07), (R_MAX + 58, 0.14),
                   (R_MAX + 39, 0.21), (R_MAX + 23, 0.29)):
        t.penup()
        t.goto(CX + rr, CY)
        t.pencolor(mixc(BG, (0.38, 0.20, 0.07), tt))
        t.fillcolor(mixc(BG, (0.38, 0.20, 0.07), tt))
        t.pensize(1)
        t.pendown()
        t.begin_fill()
        for i in range(1, 73):
            a = math.tau * i / 72
            t.goto(CX + rr * math.cos(a), CY + rr * math.sin(a) * TILT)
        t.end_fill()
        t.penup()
    radii = list(range(int(R_MIN - 12), int(R_MAX) + 1, 17))
    for k, r in enumerate(radii):
        frac = k / max(1, len(radii) - 1)
        col = mixc(BG, (1.00, 0.62, 0.18), 0.62 - 0.42 * frac)
        t.penup()
        t.goto(CX + r, CY)
        t.pencolor(col)
        t.pensize(3 if r < R_MIN + 60 else 2)
        t.pendown()
        for i in range(1, 73):
            a = math.tau * i / 72
            t.goto(CX + r * math.cos(a), CY + r * math.sin(a) * TILT)
        t.penup()


def draw_horizon():
    t = T["horizon"]
    t.penup()
    t.goto(CX, CY - HORIZON_R)
    t.pencolor((0.02, 0.02, 0.05))
    t.fillcolor((0.0, 0.0, 0.0))
    t.pensize(2)
    t.pendown()
    t.begin_fill()
    t.circle(HORIZON_R)
    t.end_fill()
    t.penup()


def scoreboard(f):
    t = T["score"]
    t.clear()
    inner = disk_pos((R_MIN, 0.0, BASE_ORBITS, 0, None), f)
    orbits_done = BASE_ORBITS * f / FRAMES
    text(t, 460, 185, "disk particles: %d" % N_PARTS, 22, GOLD)
    text(t, 460, 140, "inner orbits: %.1f" % orbits_done, 22, WHITE)
    text(t, 460, 95, "outer orbits: %.1f" % (2 * f / FRAMES), 22,
         (0.95, 0.55, 0.20))
    text(t, 460, 30, "closer = faster!", 21, (0.55, 0.80, 1.00))
    text(t, 460, -60, "photon ring pulses", 19, (0.85, 0.88, 1.00))
    text(t, 460, -120, "jets stream from the poles", 17,
         (0.70, 0.82, 1.00))


def static_art():
    t = T["panel"]
    t.penup()
    t.goto(302, -262)
    t.pencolor((0.45, 0.55, 0.85))
    t.pensize(3)
    t.pendown()
    t.goto(622, -262)
    t.goto(622, 282)
    t.goto(302, 282)
    t.goto(302, -262)
    t.penup()
    text(t, 474, 248, "BLACK HOLE", 28, GOLD)
    text(T["header"], -210, 322, "ACCRETION DISK", 34, WHITE)
    text(T["header"], -210, 290, "particles orbit faster up close",
         17, (0.82, 0.86, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("stars", "guides", "disk_back", "jets", "horizon", "disk_front",
                "ring", "panel", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    draw_disk_guides()
    draw_horizon()
    parts = make_disk(SEED)
    jets = make_jets(SEED + 7)
    stars = make_stars(SEED + 13)
    for f in range(FRAMES):
        if f % 20 == 0:
            scoreboard(f)
        twinkle(f, stars)
        draw_disk(f, parts)
        draw_jets(f, jets)
        pulse(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
