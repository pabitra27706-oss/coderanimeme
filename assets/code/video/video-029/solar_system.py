# Video-029 LONG - Solar System (landscape 1280x720)
# The sun at the centre, eight planets on elliptical orbits.
# Every motion is analytic in the frame number with integer
# laps per run, so frame 1200 is exactly frame 0 (seamless).
# Orbit periods follow Kepler ordering (inner = faster);
# sizes and distances are compressed to fit the frame.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
CENTRE = (-30, 6)
SQUASH = 0.80
SUN_R = 40
BG = (0.03, 0.04, 0.10)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
ORBIT_COL = (0.28, 0.34, 0.52)
SUN_COL = (1.00, 0.75, 0.25)
SUN_CORE = (1.00, 0.87, 0.45)
RAY_COL = (0.95, 0.62, 0.18)
RING_COL = (0.82, 0.72, 0.52)
MOON_R = 21
MOON_LAPS = 42
MOON_PHASE0 = 1.1
SATURN_RING_RX = 44
SATURN_RING_RY = 12
# name, orbit rx, planet radius, laps per run, phase0, colour
PLANETS = [
    ("Mercury", 66, 5, 30, 0.35, (0.62, 0.60, 0.58)),
    ("Venus", 92, 9, 20, 2.79, (0.92, 0.78, 0.55)),
    ("Earth", 122, 10, 14, 5.24, (0.30, 0.55, 0.95)),
    ("Mars", 156, 7, 10, 1.40, (0.88, 0.45, 0.30)),
    ("Jupiter", 212, 24, 5, 3.67, (0.85, 0.65, 0.42)),
    ("Saturn", 278, 17, 3, 5.76, (0.88, 0.78, 0.55)),
    ("Uranus", 330, 13, 2, 2.09, (0.55, 0.85, 0.90)),
    ("Neptune", 380, 12, 1, 4.36, (0.35, 0.50, 0.95)),
]
FRAME = [0]
T = {}
RNG = random.Random(SEED + 41)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def planet_pos(p, f):
    _, rx, _, laps, ph0, _ = p
    th = ph0 + 2 * math.pi * laps * f / FRAMES
    return (CENTRE[0] + rx * math.cos(th),
            CENTRE[1] + rx * SQUASH * math.sin(th))


def earth_pos(f):
    return planet_pos(PLANETS[2], f)


def moon_pos(f):
    ex, ey = earth_pos(f)
    th = MOON_PHASE0 + 2 * math.pi * MOON_LAPS * f / FRAMES
    return (ex + MOON_R * math.cos(th), ey + MOON_R * SQUASH * math.sin(th))


def asteroid_pos(a, f):
    rx, laps, ph0 = a[0], a[1], a[2]
    th = ph0 + 2 * math.pi * laps * f / FRAMES
    return (CENTRE[0] + rx * math.cos(th),
            CENTRE[1] + rx * SQUASH * math.sin(th))


def sun_ray_angle(f):
    return 2 * math.pi * 2 * f / FRAMES


def star_level(s, f):
    return 0.65 + 0.35 * math.sin(
        2 * math.pi * s[3] * f / FRAMES + s[4])


ASTEROIDS = []
for _ in range(70):
    ASTEROIDS.append((RNG.uniform(176, 198), RNG.choice([7, 8]),
                      RNG.uniform(0, 2 * math.pi),
                      RNG.choice([2, 3, 3, 4]), RNG.uniform(0.0, 0.4)))
STARS = []
for _ in range(130):
    STARS.append((RNG.uniform(-SCREEN_W / 2 + 8, SCREEN_W / 2 - 8),
                  RNG.uniform(-SCREEN_H / 2 + 8, SCREEN_H / 2 - 8),
                  RNG.choice([2, 3, 3, 4]),
                  RNG.choice([3, 5, 8, 13]), RNG.uniform(0, 2 * math.pi)))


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


def dot_at(t, x, y, size, col):
    t.penup()
    t.goto(x, y)
    t.dot(size, col)
    t.penup()


def fill_poly(t, pts, col):
    t.penup()
    t.goto(pts[0])
    t.pencolor(col)
    t.fillcolor(col)
    t.begin_fill()
    t.pendown()
    for p in pts[1:]:
        t.goto(p)
    t.end_fill()
    t.penup()


def ellipse_pts(cx, cy, rx, ry, n=90, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n),
             cy + ry * math.sin(a0 + (a1 - a0) * k / n))
            for k in range(n + 1)]


def draw_backdrop():
    t = T["backdrop"]
    for p in PLANETS:
        pts = ellipse_pts(CENTRE[0], CENTRE[1], p[1], p[1] * SQUASH)
        t.penup()
        t.goto(pts[0])
        t.pencolor(ORBIT_COL)
        t.pensize(1)
        t.pendown()
        for q in pts[1:]:
            t.goto(q)
        t.penup()


def draw_stars(f):
    t = T["stars"]
    t.clear()
    for s in STARS:
        col = lerp((0.10, 0.12, 0.22), (0.90, 0.95, 1.00), star_level(s, f))
        dot_at(t, s[0], s[1], s[2], col)


def draw_sun(f):
    t = T["sun"]
    t.clear()
    cx, cy = CENTRE
    glow = 132 + 12 * math.sin(2 * math.pi * 4 * f / FRAMES)
    dot_at(t, cx, cy, glow, lerp(BG, (0.55, 0.38, 0.12), 0.22))
    dot_at(t, cx, cy, glow * 0.72, lerp(BG, (0.75, 0.52, 0.16), 0.32))
    base_ang = sun_ray_angle(f)
    for k in range(12):
        a = base_ang + k * math.pi / 6
        tip_r = SUN_R + 26 + 6 * math.sin(
            2 * math.pi * 3 * f / FRAMES + k * 1.1)
        p1 = (cx + SUN_R * 0.92 * math.cos(a - 0.12),
              cy + SUN_R * 0.92 * math.sin(a - 0.12))
        p2 = (cx + tip_r * math.cos(a), cy + tip_r * math.sin(a))
        p3 = (cx + SUN_R * 0.92 * math.cos(a + 0.12),
              cy + SUN_R * 0.92 * math.sin(a + 0.12))
        fill_poly(t, [p1, p2, p3], RAY_COL)
    dot_at(t, cx, cy, 2 * SUN_R, SUN_COL)
    dot_at(t, cx, cy, int(2 * SUN_R * 0.72), SUN_CORE)


def ring_arc(t, cx, cy, a0, a1):
    pts = ellipse_pts(cx, cy, SATURN_RING_RX, SATURN_RING_RY, 28, a0, a1)
    t.penup()
    t.goto(pts[0])
    t.pencolor(RING_COL)
    t.pensize(3)
    t.pendown()
    for q in pts[1:]:
        t.goto(q)
    t.penup()


def draw_planets(f):
    t = T["planets"]
    t.clear()
    for a in ASTEROIDS:
        x, y = asteroid_pos(a, f)
        dot_at(t, x, y, a[3], lerp((0.35, 0.32, 0.28), (0.62, 0.57, 0.50),
                                   a[4]))
    for p in PLANETS:
        name, _, size, _, _, col = p
        x, y = planet_pos(p, f)
        if name == "Saturn":
            ring_arc(t, x, y, 0.0, math.pi)
        dot_at(t, x, y, 2 * size, col)
        if name == "Mercury":
            dot_at(t, x + size * 0.3, y + size * 0.2, size, (0.45, 0.43, 0.41))
        elif name == "Venus":
            dot_at(t, x - size * 0.3, y + size * 0.3, size,
                   (0.97, 0.87, 0.68))
        elif name == "Earth":
            dot_at(t, x + size * 0.3, y + size * 0.25, int(size * 1.1),
                   (0.35, 0.75, 0.40))
            dot_at(t, x, y + size * 0.72, max(3, size // 2), WHITE)
            ex, ey = x, y
            orbit = ellipse_pts(ex, ey, MOON_R, MOON_R * SQUASH, 36)
            t.penup()
            t.goto(orbit[0])
            t.pencolor((0.40, 0.46, 0.62))
            t.pensize(1)
            t.pendown()
            for q in orbit[1:]:
                t.goto(q)
            t.penup()
            mx, my = moon_pos(f)
            dot_at(t, mx, my, 6, (0.78, 0.78, 0.82))
        elif name == "Mars":
            dot_at(t, x, y + size * 0.78, 3, (0.95, 0.90, 0.85))
            dot_at(t, x - size * 0.3, y - size * 0.2, size, (0.72, 0.32, 0.22))
        elif name == "Jupiter":
            for dy, hh, bc in ((-9, 5, (0.72, 0.52, 0.33)),
                               (0, 6, (0.92, 0.74, 0.50)),
                               (9, 5, (0.72, 0.52, 0.33))):
                half = math.sqrt(max(size * size - dy * dy, 1)) - 1.5
                fill_poly(t, [(x - half, y + dy - hh / 2),
                              (x + half, y + dy - hh / 2),
                              (x + half, y + dy + hh / 2),
                              (x - half, y + dy + hh / 2)], bc)
            dot_at(t, x + size * 0.35, y - size * 0.35, int(size * 0.55),
                   (0.82, 0.38, 0.28))
        elif name == "Uranus":
            dot_at(t, x - size * 0.3, y + size * 0.3, size,
                   (0.72, 0.93, 0.96))
        elif name == "Neptune":
            dot_at(t, x + size * 0.25, y - size * 0.1, size,
                   (0.50, 0.65, 1.00))
        if name == "Saturn":
            ring_arc(t, x, y, math.pi, 2 * math.pi)


def draw_hud():
    t = T["hud"]
    text(t, -430, 305, "SOLAR SYSTEM", 30, GOLD)
    text(t, -430, 272, "eight planets, one sun", 15, WHITE)
    text(t, 0, -332, "Kepler speeds · sizes not to scale", 13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "stars", "sun", "planets", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud()
    for f in range(FRAMES):
        draw_stars(f)
        draw_sun(f)
        draw_planets(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
