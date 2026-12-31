# Video-037 LONG - Pixel Rocket (landscape 1280x720)
# A pixel-art rocket counts down, ignites with a flickering
# pixel flame and billowing smoke, then climbs on an
# accelerating curve past clouds and the moon into a dark
# starfield, exiting the top of the frame. Restart-type
# loop: the launch scene fades out to black over the last
# frames and fades back up from black after the restart, so
# the wrap is a clean dissolve instead of a 120-MAD cut.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
UNIT = 7
BASE_Y = -235
IGNITE_F = 150
LIFTOFF_F = 240
ACCEL = 1750.0 / (FRAMES - LIFTOFF_F) ** 2
CAMF = 0.65
PAD_X = 60
FADE_OUT = 48                      # scene dissolves to black ...
FADE_IN = 34                       # ... and back up from black
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
FADE = [1.0]
BREATH = [1.0]
T = {}
PALETTE = {
    'R': (0.90, 0.25, 0.20), 'F': (0.72, 0.18, 0.22),
    'W': (0.92, 0.93, 0.95), 'B': (0.25, 0.55, 0.90),
    'O': (0.95, 0.55, 0.15), 'G': (0.45, 0.47, 0.52),
    'C': (0.72, 0.76, 0.82),
}
ROCKET_MAP = [
    ".......R.......",
    "......RCR......",
    "......RCR......",
    ".....WWCWW.....",
    ".....WCCCW.....",
    "....WWCCCWW....",
    "....WWCWCWW....",
    "....WWBBBWW....",
    "....WWBBBWW....",
    "....WWCBCWW....",
    "....WWBCBWW....",
    "....WWCCCWW....",
    "....WWWCWWW....",
    "....OOOOOOO....",
    "....WWWWWWW....",
    "...FWWWWWWWF...",
    "...FWWWWWWWF...",
    "..FFCCCCCCCFF..",
    "..FFWWWWWWWFF..",
    ".FFFWWWWWWWFFF.",
    ".FFFWWWWWWWFFF.",
    ".FFFWCCCCCWFFF.",
    ".FFFWCCCCCWFFF.",
    ".FFFWCGGGCWFFF.",
    ".FFFWCGGGCWFFF.",
    "..FF.CGGGC.FF..",
    "..FF.CGGGC.FF..",
    "......GGG......",
]
MAP_W = len(ROCKET_MAP[0])
ROCKET_H = len(ROCKET_MAP) * UNIT
RNG = random.Random(SEED + 37)
STARS = [(RNG.uniform(-620, 620), RNG.uniform(150, 2300),
          RNG.uniform(1.5, 3.5), RNG.uniform(0, 6.28)) for _ in range(110)]
CLOUDS = [(RNG.uniform(-560, 560), RNG.uniform(280, 760),
           RNG.uniform(0.8, 1.3)) for _ in range(9)]
CLOUDS = [(cx + 260 if (-580 < cx < -270 and 430 < wy < 540) else cx, wy, sc)
          for (cx, wy, sc) in CLOUDS]
# smoke particles: (birth, x0, wy0, vx, vy, life, r0)
SMOKE = []
_j = 0
_b = 165
while _b < 640:
    _side = -1 if _j % 2 == 0 else 1
    SMOKE.append((_b, PAD_X + _side * RNG.uniform(10, 40),
                  RNG.uniform(0, 25), _side * RNG.uniform(1.2, 2.8),
                  RNG.uniform(-0.8, 0.2), RNG.uniform(70, 120),
                  RNG.uniform(5, 9)))
    _b += RNG.randint(4, 8)
    _j += 1
_b = 250
while _b < 900:
    SMOKE.append((_b, PAD_X + RNG.uniform(-14, 14), None,
                  RNG.uniform(-0.7, 0.7), RNG.uniform(-2.2, -1.2),
                  RNG.uniform(60, 100), RNG.uniform(4, 7)))
    _b += RNG.randint(5, 10)
    _j += 1
MOON = (420, 820, 52)
SMOKE.sort(key=lambda p: p[0])
# pad vapour wisps: (angle, phase, radius, size)
WISPS = [(RNG.uniform(0, 6.28), RNG.uniform(0, 6.28),
          RNG.uniform(16, 34), RNG.uniform(3, 6)) for _ in range(7)]


def fade_k(f):
    """1.0 mid-movie, 0.0 at both ends: the launch dissolves to black
    before the restart and comes back up from black, so the loop point
    is black-to-black instead of a cut from deep space to the pad."""
    left = FRAMES - 1 - f
    out = 1.0 if left >= FADE_OUT else left / float(FADE_OUT)
    inn = 1.0 if f >= FADE_IN else f / float(FADE_IN)
    return min(out, inn)


def breath_k(f):
    """Gentle exposure breathing for the pad hold: a 2.5% swell over the
    pre-ignition frames, gone before the flame takes over, so the countdown
    is never a dead-still picture (no extra geometry, ~zero cost)."""
    if f >= 210:
        return 1.0
    ramp = min(1.0, max(0.0, (210 - f) / 70.0))
    return 1.0 + 0.025 * ramp * math.sin(f * 0.19)


def fade_col(col):
    k = FADE[0] * BREATH[0]
    if 0.999 <= k <= 1.001:
        return col
    # clamp: colormode(1.0) rejects a channel above 1.0, and a 1.004 white
    # would otherwise be drawn as an invalid (black) colour
    return (min(1.0, max(0.0, col[0] * k)),
            min(1.0, max(0.0, col[1] * k)),
            min(1.0, max(0.0, col[2] * k)))


def disp(f):
    if f <= LIFTOFF_F:
        return 0.0
    return ACCEL * (f - LIFTOFF_F) ** 2


def cam_y(f):
    return disp(f) * CAMF


def rocket_screen_y(f):
    return BASE_Y + disp(f) - cam_y(f)


def alt01(f):
    return max(0.0, min(1.0, disp(f) / 1500.0))


def shudder(f):
    if f < IGNITE_F or f > LIFTOFF_F + 120:
        return 0.0
    if f < LIFTOFF_F:
        ramp = (f - IGNITE_F) / (LIFTOFF_F - IGNITE_F)
    else:
        ramp = max(0.0, 1 - (f - LIFTOFF_F) / 120)
    return 2.2 * ramp * math.sin(f * 2.3)


def flame_len(f):
    if f < IGNITE_F:
        return 0.0
    ramp = min(1.0, (f - IGNITE_F) / 40)
    fl = 0.82 + 0.18 * math.sin(f * 1.7) + 0.10 * math.sin(f * 4.3 + 1.7)
    return 95 * ramp * fl


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def text(t, x, y, words, size, colour, align="center"):
    t.penup()
    t.goto(x, y)
    col = fade_col(colour)
    t.pencolor(col)
    t.fillcolor(col)
    t.write(words, align=align, font=("Arial", size, "bold"))
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def rect(t, x, y, w, h, col, line=None, width=1):
    t.penup()
    t.goto(x, y)
    t.pencolor(fade_col(line if line else col))
    t.fillcolor(fade_col(col))
    t.pensize(width)
    t.begin_fill()
    t.pendown()
    t.goto(x + w, y)
    t.goto(x + w, y + h)
    t.goto(x, y + h)
    t.goto(x, y)
    t.end_fill()
    t.penup()


def disc(t, cx, cy, r, col):
    pts = [(cx + r * math.cos(2 * math.pi * k / 16),
            cy + r * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    col = fade_col(col)
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(col)
    t.fillcolor(col)
    t.begin_fill()
    for p in pts[1:]:
        t.pendown()
        t.goto(p[0], p[1])
    t.end_fill()
    t.penup()


def sky_colours(f):
    a = alt01(f)
    zen = lerp((0.30, 0.50, 0.82), (0.03, 0.03, 0.10), a)
    hor = lerp((0.62, 0.76, 0.92), (0.10, 0.12, 0.26), a)
    return hor, zen


def draw_sky(f):
    t = T["sky"]
    t.clear()
    hor, zen = sky_colours(f)
    bands = 26
    for k in range(bands):
        y0 = -360 + 720 * k / bands
        rect(t, -640, y0, 1280, 720 / bands + 1,
             lerp(hor, zen, k / (bands - 1)))
    # stars fade in with altitude
    a = alt01(f)
    for (sx, wy, sr, ph) in STARS:
        sy = wy - cam_y(f) * 0.85 - 200
        if -360 < sy < 360:
            tw = 0.75 + 0.25 * math.sin(f * 0.11 + ph)
            col = lerp(lerp(hor, zen, 0.6), WHITE,
                       max(0.0, min(1.0, a * 1.4)) * tw)
            disc(t, sx, sy, sr, col)


def draw_world(f):
    t = T["world"]
    t.clear()
    cam = cam_y(f)
    # moon (parallax layer)
    mx, my, mr = MOON
    sy = my - cam * 0.5 - 200
    if -420 < sy < 420:
        disc(t, mx, sy, mr, (0.88, 0.89, 0.92))
        for (dx, dy, cr) in [(-18, 10, 9), (14, -8, 7), (6, 18, 5)]:
            disc(t, mx + dx, sy + dy, cr, (0.74, 0.75, 0.80))
    # clouds (parallax layer)
    for (cx0, wy, sc) in CLOUDS:
        sy = wy - cam * 0.82 - 200
        if -400 < sy < 400:
            col = lerp((0.95, 0.97, 1.0), (0.30, 0.32, 0.42), alt01(f))
            for (dx, dy, w, h) in [(0, 0, 90, 22), (-32, -6, 60, 16),
                                   (30, -4, 66, 18), (-8, 12, 56, 16)]:
                rect(t, cx0 + dx * sc, sy + dy * sc, w * sc, h * sc, col)
    # ground, hills, pad and tower (full camera rate)
    gy = BASE_Y - cam
    if gy > -700:
        rect(t, -640, gy - 140, 1280, 140, (0.30, 0.42, 0.28))
        rect(t, -640, gy - 6, 1280, 6, (0.42, 0.55, 0.36))
        for hx in (-480, -300, 330, 520):
            pts = [(hx - 90, gy), (hx + 90, gy), (hx, gy + 34)]
            t.penup()
            t.goto(pts[0][0], pts[0][1])
            hills = fade_col((0.34, 0.48, 0.32))
            t.pencolor(hills)
            t.fillcolor(hills)
            t.begin_fill()
            t.pendown()
            t.goto(pts[1][0], pts[1][1])
            t.goto(pts[2][0], pts[2][1])
            t.end_fill()
            t.penup()
        # launch pad slab + mount
        rect(t, PAD_X - 95, gy - 18, 190, 18, (0.55, 0.56, 0.60))
        rect(t, PAD_X - 40, gy, 80, 14, (0.40, 0.41, 0.46))
        # service tower with blinking beacon
        tx0 = PAD_X - 165
        rect(t, tx0, gy, 16, 210, (0.50, 0.52, 0.58))
        for lv in range(5):
            rect(t, tx0 - 3, gy + 30 + lv * 38, 22, 5, (0.38, 0.40, 0.46))
        rect(t, tx0 - 4, gy + 210, 24, 8, (0.42, 0.44, 0.50))
        if (f // 30) % 2 == 0:
            disc(t, tx0 + 8, gy + 224, 5, (0.95, 0.25, 0.20))
        # gantry arm reaching toward the rocket
        ry = rocket_screen_y(f)
        if alt01(f) < 0.05:
            rect(t, tx0 + 16, ry + 96, PAD_X - 52 - (tx0 + 16), 8,
                 (0.50, 0.52, 0.58))


def draw_smoke(f):
    t = T["smoke"]
    t.clear()
    cam = cam_y(f)
    for (birth, x0, wy0, vx, vy, life, r0) in SMOKE:
        age = f - birth
        if age < 0 or age > life:
            continue
        if wy0 is None:
            wy0 = disp(birth) + 6
        px = x0 + vx * age
        py = wy0 + vy * age - cam + BASE_Y
        r = r0 + age * 0.28
        fade = age / life
        col = lerp((0.80, 0.82, 0.88), (0.48, 0.55, 0.68), fade)
        disc(t, px, py, r, col)


def draw_rocket(f):
    t = T["rocket"]
    t.clear()
    by = rocket_screen_y(f)
    bx = PAD_X + shudder(f) - (MAP_W * UNIT) / 2
    # cold-vapour wisps around the pad before ignition (cheap secondary
    # motion: they drift and breathe every frame, no extra geometry)
    if f < IGNITE_F:
        for (ang, ph, rad, sz) in WISPS:
            wx = PAD_X + rad * math.cos(ang + f * 0.035)
            wy = by - 12 + rad * 0.45 * math.sin(ang * 1.7 + f * 0.031 + ph)
            disc(t, wx, wy, sz + 1.2 * math.sin(f * 0.27 + ph),
                 (0.86, 0.90, 0.96))
    # flame pixels below the nozzle (cols 5..9 of the map)
    fl = flame_len(f)
    if fl > 2:
        noz_x = bx + 5 * UNIT
        rows_fl = int(fl / UNIT)
        fcols = [(1.0, 0.98, 0.90), (1.0, 0.85, 0.35),
                 (0.98, 0.55, 0.15), (0.92, 0.30, 0.12)]
        for lvl in range(rows_fl):
            taper = 1 - lvl / max(1, rows_fl)
            for c in range(5, 10):
                edge = abs(c - 7)
                if taper * 2 + 0.35 > edge * 0.55:
                    flick = 0.9 + 0.1 * math.sin(f * 3.1 + c * 1.7 + lvl)
                    if flick < 0.82 and lvl > rows_fl * 0.5:
                        continue
                    rect(t, noz_x + (c - 5) * UNIT, by - (lvl + 1) * UNIT,
                         UNIT, UNIT, fcols[min(3, lvl // 3)])
    # pixel body
    for ri, row in enumerate(ROCKET_MAP):
        y = by + (len(ROCKET_MAP) - 1 - ri) * UNIT
        for ci, ch in enumerate(row):
            if ch != '.':
                rect(t, bx + ci * UNIT, y, UNIT, UNIT, PALETTE[ch])


def draw_hud(f):
    t = T["hud"]
    t.clear()
    text(t, -430, 305, "PIXEL ROCKET", 32, GOLD)
    text(t, -430, 272, "3... 2... 1... liftoff!", 15, WHITE)
    if f < IGNITE_F:
        left = IGNITE_F - f
        text(t, 470, 305, "T-%d" % (left // 50 + 1), 30, GOLD)
    elif f < LIFTOFF_F:
        text(t, 470, 305, "IGNITION", 24, (0.98, 0.55, 0.15))
    elif f < LIFTOFF_F + 70:
        text(t, 470, 305, "LIFTOFF!", 28, (0.98, 0.55, 0.15))
    else:
        text(t, 470, 305, "ALT %d m" % int(disp(f) * 2), 22, WHITE)
    text(t, 0, -332, "pixel rocket \u00b7 exhaust smoke \u00b7 night at the edge of space",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    hor, _ = sky_colours(0)
    screen.bgcolor(hor)
    turtle.tracer(0)
    for key in ("sky", "world", "smoke", "rocket", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    for f in range(FRAMES):
        FADE[0] = fade_k(f)
        BREATH[0] = breath_k(f)
        draw_sky(f)
        draw_world(f)
        draw_smoke(f)
        draw_rocket(f)
        draw_hud(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
