# Video-021 SHORT - Ocean Sunset (portrait 720x1280)
# ~27 seconds, closed sun cycle. Sun sinks from high sky to
# touch the horizon over tall layered waves and climbs smoothly
# back; its light shimmers down the water in a full bright
# reflection column that stays completely visible all the way.
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
BG = (0.16, 0.10, 0.28)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
SUNX, SUNR = 0, 62
HORIZON = -140
SUN_START, SUN_END = 40, HORIZON + 8
SEA = (0.05, 0.13, 0.28)
REF_SPAN, REF_LAPS, REF_ROWS = 250, 4, 48
REF_MIN_BRIGHT = 0.62
FRAME = [0]
T = {}
WAVES = [            # (base_y, amplitude, wave_cycles, phase_cycles)
    (-195, 9, 4, 4), (-270, 11, 3, 5), (-355, 13, 3, 6), (-450, 15, 2, 7)]


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def sky_colour(y):
    if y < 250:
        return lerp((1.00, 0.55, 0.25), (0.85, 0.35, 0.50),
                    (y - HORIZON) / 390)
    return lerp((0.85, 0.35, 0.50), (0.16, 0.10, 0.28),
                (y - 250) / 390)


def wave_y(layer, x, f):
    base, amp, wcyc, pcyc = WAVES[layer]
    return base + amp * math.sin(
        math.tau * wcyc * x / 720 + math.tau * pcyc * f / FRAMES
        + layer * 1.7)


def make_clouds(seed):
    rng = random.Random(seed)
    clouds = []
    for _ in range(5):
        laps = rng.choice([1, 1, 2])
        clouds.append((rng.uniform(0, 800), laps,
                       rng.uniform(300, 500), rng.uniform(26, 42),
                       rng.choice([2, 3])))
    return clouds


CLOUDS = make_clouds(SEED)


def cloud_x(i, f):
    x0, laps, _y, _r, _b = CLOUDS[i]
    return -400 + ((x0 + 800 * laps * f / FRAMES) % 800)


def make_birds(seed):
    rng = random.Random(seed)
    birds = []
    for _ in range(3):
        birds.append((rng.uniform(0, 820), rng.choice([1, 2]),
                      rng.uniform(360, 510), rng.choice([24, 30, 36])))
    return birds


BIRDS = make_birds(SEED + 7)


def bird_x(i, f):
    x0, laps, _y, _flap = BIRDS[i]
    return -410 + ((x0 + 820 * laps * f / FRAMES) % 820)


def sun_r(f):
    return SUNR * (1 + 0.04 * math.sin(math.tau * 3 * f / FRAMES))


def make_sparkles(seed):
    rng = random.Random(seed)
    out = []
    for i in range(56):
        if i < 20:      # extra sparkles feed the reflection column
            x = rng.uniform(SUNX - 130, SUNX + 130)
        else:
            x = rng.uniform(-340, 340)
        out.append((x, rng.uniform(-600, -170),
                    rng.uniform(0, math.tau), rng.uniform(2.5, 5)))
    return out


SPARKLES = make_sparkles(SEED + 11)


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


def rect(t, x0, y0, x1, y1, colour):
    t.penup()
    t.goto(x0, y0)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    t.goto(x1, y0)
    t.goto(x1, y1)
    t.goto(x0, y1)
    t.goto(x0, y0)
    t.end_fill()
    t.penup()


def draw_sky_sea():
    t = T["backdrop"]
    bands = 92
    for i in range(bands):
        y0 = HORIZON + (640 - HORIZON) * i / bands
        y1 = HORIZON + (640 - HORIZON) * (i + 1) / bands
        rect(t, -360, y0, 360, y1, sky_colour((y0 + y1) / 2))
    # sea gradient: lighter near the horizon, deep at the bottom
    for i in range(10):
        y1 = HORIZON - 50 * i
        col = lerp((0.04, 0.10, 0.24), (0.13, 0.23, 0.39), 1 - i / 9)
        rect(t, -360, y1 - 50, 360, y1, col)


def cycle_phase(f):
    """0 -> 1 (sun sinks) over the first half, 1 -> 0 (sun climbs
    back) over the second half, so frame FRAMES meets frame 0."""
    p = f / FRAMES
    return 2 * p if p <= 0.5 else 2 * (1 - p)


def sun_y(f):
    """Sun sinks from SUN_START to just above the horizon and rises
    smoothly back over the same path (smoothstep ease both ways)."""
    t = cycle_phase(f)
    e = t * t * (3 - 2 * t)
    return SUN_START + (SUN_END - SUN_START) * e


def draw_sun(f):
    t = T["sun"]
    t.clear()
    r = sun_r(f)
    for gi in range(12, 0, -1):
        frac = 0.35 + 1.35 * gi / 12
        col = lerp((1.00, 0.90, 0.62), (0.97, 0.50, 0.24), gi / 12)
        rr = r * frac
        t.penup()
        t.goto(SUNX, sun_y(f) - rr)
        t.pencolor(col)
        t.fillcolor(col)
        t.pensize(1)
        t.pendown()
        t.begin_fill()
        t.circle(rr)
        t.end_fill()
    # clip the sinking sun at the horizon line, repainting the
    # sea gradient bands so the clip is invisible
    for i in range(10):
        y1 = HORIZON - 50 * i
        col = lerp((0.04, 0.10, 0.24), (0.13, 0.23, 0.39), 1 - i / 9)
        rect(t, SUNX - 170, y1 - 50, SUNX + 170, y1, col)
    t.penup()


def draw_reflection(f):
    """Full shimmering reflection column (Revision #2).

    Bright darting glints in widening rows from the horizon to
    near the bottom edge, over a soft central glow. Brightness
    never falls below REF_MIN_BRIGHT, so the column stays
    completely visible even when the sun has sunk to the horizon.
    Rows wrap whole laps: seamless within the cycle.
    """
    t = T["reflect"]
    t.clear()
    for i in range(REF_ROWS):
        yy = (i * REF_SPAN / REF_ROWS
              + REF_SPAN * REF_LAPS * f / FRAMES) % REF_SPAN
        y = HORIZON - 6 - yy
        depth = yy / REF_SPAN
        wob = 16 * math.sin(math.tau * 5 * f / FRAMES + i * 1.3)
        x = SUNX + wob
        b = REF_MIN_BRIGHT + (1 - REF_MIN_BRIGHT) * (1 - depth)
        shim = 0.85 + 0.15 * math.sin(math.tau * 7 * f / FRAMES + i * 2.1)
        ln = (32 + 102 * depth) * shim
        col = lerp(SEA, (1.00, 0.70, 0.34), b)
        seg(t, (x - ln * 0.55, y), (x + ln * 0.55, y),
            lerp(SEA, col, 0.45), max(3, int(10 * b)))
        for off, wf in ((-0.38, 0.34), (0.0, 0.42), (0.38, 0.34)):
            cx = x + off * ln + 10 * math.sin(
                math.tau * 9 * f / FRAMES + i * 0.9 + off * 7)
            wl = ln * wf
            seg(t, (cx - wl / 2, y), (cx + wl / 2, y), col,
                max(3, int(6 * b) + 1))


def draw_waves(f):
    t = T["waves"]
    t.clear()
    for layer in range(len(WAVES)):
        col = lerp(SEA, (0.78, 0.87, 1.00), 0.42 + 0.14 * layer)
        prev = None
        for x in range(-360, 361, 30):
            p = (x, wave_y(layer, x, f))
            if prev is not None:
                seg(t, prev, p, col, 4 + layer)
            prev = p
    t.penup()


def draw_clouds(f):
    t = T["clouds"]
    t.clear()
    for i, (_x0, _laps, yb, r, _b) in enumerate(CLOUDS):
        x = cloud_x(i, f)
        if x < -330 or x > 330:
            continue
        y = yb + 8 * math.sin(math.tau * 2 * f / FRAMES + i * 1.9)
        for dx, rr in ((-r * 1.25, r * 0.55), (-r * 0.65, r * 0.80),
                       (0, r), (r * 0.65, r * 0.80), (r * 1.25, r * 0.55)):
            t.penup()
            t.goto(x + dx, y)
            t.dot(int(rr * 2), (0.66, 0.36, 0.50))
        # warm lit undersides catching the sunset
        for dx, rr in ((-r * 0.9, r * 0.50), (0, r * 0.62),
                       (r * 0.9, r * 0.50)):
            t.penup()
            t.goto(x + dx, y - rr * 0.85)
            t.dot(int(rr * 2), (0.99, 0.60, 0.40))
    t.penup()


def draw_birds(f):
    t = T["birds"]
    t.clear()
    for i, (_x0, _laps, yb, flap) in enumerate(BIRDS):
        x = bird_x(i, f)
        if x < -340 or x > 350:
            continue
        y = yb + 10 * math.sin(math.tau * 3 * f / FRAMES + i * 2.4)
        w = 18 + 6 * math.sin(math.tau * flap * f / FRAMES + i)
        lift = 7 + 6 * math.sin(math.tau * flap * f / FRAMES + i)
        seg(t, (x - w, y + lift), (x, y), (0.12, 0.08, 0.18), 4)
        seg(t, (x, y), (x + w, y + lift), (0.12, 0.08, 0.18), 4)
    t.penup()


def draw_sparkles(f):
    t = T["spark"]
    t.clear()
    for x, y, phase, r in SPARKLES:
        b = 0.4 + 0.6 * abs(math.sin(math.tau * 6 * f / FRAMES + phase))
        t.penup()
        t.goto(x, y)
        t.dot(max(2, int(r * 2 * b)), lerp(SEA, WHITE, b * 0.8))
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    deg = int(360 * WAVES[0][3] * f / FRAMES) % 360
    text(t, 0, -478, "tide phase: %d deg" % deg, 23, GOLD)
    text(t, 0, -550, "sun above horizon: %d px"
         % int(sun_y(f) - HORIZON), 18, WHITE)


def static_art():
    b = T["header"]
    rect(b, -310, -610, 310, -415, (0.10, 0.07, 0.20))
    b.penup()
    b.goto(-310, -610)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(310, -610)
    b.goto(310, -415)
    b.goto(-310, -415)
    b.goto(-310, -610)
    b.penup()
    text(b, 0, -452, "SCENE", 24, GOLD)
    text(b, 0, -522, "waves: %d layers" % len(WAVES), 20, WHITE)
    text(b, 0, -588, "sun sinks, reflection stays", 16, WHITE)
    text(b, 0, 585, "OCEAN SUNSET", 36, (1.00, 0.65, 0.35))
    text(b, 0, 548, "waves, light and birds", 18, (0.95, 0.85, 0.80))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "sun", "reflect", "waves", "clouds",
                "birds", "spark", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_sky_sea()
    static_art()
    for f in range(FRAMES):
        if f % 15 == 0:
            counter(f)
        draw_sun(f)
        draw_reflection(f)
        draw_waves(f)
        draw_clouds(f)
        draw_birds(f)
        draw_sparkles(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
