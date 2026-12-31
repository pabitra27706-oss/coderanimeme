# Video-021 LONG - Ocean Sunset (landscape 1280x720)
# A glowing sun sinks from high in the sky to touch the
# horizon over layered waves (restart-type cycle). Its light
# shimmers down the water in a full bright reflection column
# that stays completely visible the whole descent; clouds
# drift, birds flap home. Revision #2: sun visibly lowers
# stage by stage while the reflection never dims out.
# Revision #3: the sun cycle is now a closed loop - it sinks to
# the horizon and climbs smoothly back - so the last frame hands
# straight over to frame 1 with no snap-back.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
BG = (0.16, 0.10, 0.28)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
SUNX, SUNR = -160, 54
HORIZON = -60
SUN_START, SUN_END = 55, HORIZON + 8
SEA = (0.05, 0.13, 0.28)
REF_SPAN, REF_LAPS, REF_ROWS = 285, 5, 52   # shimmer falls whole laps
REF_MIN_BRIGHT = 0.62             # column never dims out
FRAME = [0]
T = {}
WAVES = [            # (base_y, amplitude, wave_cycles, phase_cycles)
    (-105, 8, 5, 4), (-160, 10, 4, 5), (-225, 12, 3, 6), (-295, 14, 3, 7)]


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def sky_colour(y):
    """Warm horizon -> pink -> deep indigo at the top."""
    if y < 150:
        return lerp((1.00, 0.55, 0.25), (0.85, 0.35, 0.50),
                    (y - HORIZON) / 210)
    return lerp((0.85, 0.35, 0.50), (0.16, 0.10, 0.28),
                (y - 150) / 210)


def wave_y(layer, x, f):
    base, amp, wcyc, pcyc = WAVES[layer]
    return base + amp * math.sin(
        math.tau * wcyc * x / 1280 + math.tau * pcyc * f / FRAMES
        + layer * 1.7)


def make_clouds(seed):
    rng = random.Random(seed)
    clouds = []
    for _ in range(5):
        laps = rng.choice([1, 1, 2])
        clouds.append((rng.uniform(0, 1400), laps,
                       rng.uniform(120, 250), rng.uniform(24, 40),
                       rng.choice([2, 3])))
    return clouds


CLOUDS = make_clouds(SEED)


def cloud_x(i, f):
    x0, laps, _y, _r, _b = CLOUDS[i]
    return -700 + ((x0 + 1400 * laps * f / FRAMES) % 1400)


def make_birds(seed):
    rng = random.Random(seed)
    birds = []
    for _ in range(3):
        birds.append((rng.uniform(0, 1500), rng.choice([1, 2]),
                      rng.uniform(150, 260), rng.choice([24, 30, 36])))
    return birds


BIRDS = make_birds(SEED + 7)


def bird_x(i, f):
    x0, laps, _y, _flap = BIRDS[i]
    return -750 + ((x0 + 1500 * laps * f / FRAMES) % 1500)


def sun_r(f):
    return SUNR * (1 + 0.04 * math.sin(math.tau * 3 * f / FRAMES))


def make_sparkles(seed):
    rng = random.Random(seed)
    out = []
    for i in range(64):
        if i < 24:      # extra sparkles feed the reflection column
            x = rng.uniform(SUNX - 120, SUNX + 120)
        else:
            x = rng.uniform(-620, 620)
        out.append((x, rng.uniform(-330, -75),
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
    bands = 84
    for i in range(bands):
        y0 = HORIZON + (360 - HORIZON) * i / bands
        y1 = HORIZON + (360 - HORIZON) * (i + 1) / bands
        rect(t, -640, y0, 640, y1, sky_colour((y0 + y1) / 2))
    # sea gradient: lighter near the horizon, deep at the bottom
    for i in range(10):
        y1 = HORIZON - 30 * i
        col = lerp((0.04, 0.10, 0.24), (0.13, 0.23, 0.39), 1 - i / 9)
        rect(t, -640, y1 - 30, 640, y1, col)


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
        y1 = HORIZON - 30 * i
        col = lerp((0.04, 0.10, 0.24), (0.13, 0.23, 0.39), 1 - i / 9)
        rect(t, SUNX - 150, y1 - 30, SUNX + 150, y1, col)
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
        for x in range(-640, 641, 40):
            p = (x, wave_y(layer, x, f))
            if prev is not None:
                seg(t, prev, p, col, 3 + layer)
            prev = p
    t.penup()


def draw_clouds(f):
    t = T["clouds"]
    t.clear()
    for i, (_x0, _laps, yb, r, _b) in enumerate(CLOUDS):
        x = cloud_x(i, f)
        if x < -560 or x > 560:
            continue
        y = yb + 7 * math.sin(math.tau * 2 * f / FRAMES + i * 1.9)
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
        if x < -620 or x > 640:
            continue
        y = yb + 9 * math.sin(math.tau * 3 * f / FRAMES + i * 2.4)
        w = 19 + 6 * math.sin(math.tau * flap * f / FRAMES + i)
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
    text(t, 460, -58, "tide phase: %d deg" % deg, 22, GOLD)
    text(t, 460, -100, "sun above horizon: %d px"
         % int(sun_y(f) - HORIZON), 19, WHITE)


def static_art():
    b = T["header"]
    rect(b, 300, -255, 625, 150, (0.10, 0.07, 0.20))
    b.penup()
    b.goto(300, -255)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(625, -255)
    b.goto(625, 150)
    b.goto(300, 150)
    b.goto(300, -255)
    b.penup()
    text(b, 462, 102, "SCENE", 26, GOLD)
    text(b, 462, -8, "waves: %d layers" % len(WAVES), 21, WHITE)
    text(b, 462, -162, "sun sinks, reflection stays", 17, WHITE)
    text(b, -400, 305, "OCEAN SUNSET", 34, (1.00, 0.65, 0.35))
    text(b, -400, 270, "waves, light and birds", 18,
         (0.95, 0.85, 0.80))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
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
