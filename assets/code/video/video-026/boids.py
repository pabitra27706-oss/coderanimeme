# Video-026 LONG - Boids Flock (landscape 1280x720)
# Sixty-four birds flock through a dusk sky (Revision #2):
# scattered wide at the start, swirling as one disc, then
# streaming elongated past a rocky island they split around.
# Revision #3: the tightest squeeze no longer crushes the disc
# into a solid blob (birds stay countable), and the moon dot
# draws in its own white instead of inheriting the pine fill.
# The flock centre rides a closed Lissajous ribbon at constant
# speed (arc-length table); every cycle is whole, so frame
# 1200 equals frame 0: a seamless loop.
import bisect
import colorsys
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
N = 64
AX, AY = 440, 170
ROT = 0.42  # ribbon tilt
R_MAX = 72
TRAIL_FRAC = 0.30
BG_TOP = (0.12, 0.30, 0.52)
BG_BOT = (0.03, 0.08, 0.20)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
FRAME = [0]
T = {}
RNG = random.Random(SEED + 31)
BOIDS = []
for i in range(N):
    BOIDS.append({
        "ang": i * 2.399963,                       # golden-angle sunflower
        "rad": R_MAX * math.sqrt((i + 0.5) / N),
        "shade": RNG.uniform(-0.06, 0.06),
        "wob_k": 6 + (i % 4),
        "wob_m": 5 + (i % 3),
        "wob_ph": RNG.uniform(0, math.tau),
    })


def _path(u):
    x = AX * math.sin(u)
    y = AY * math.cos(u)
    c, sn = math.cos(ROT), math.sin(ROT)
    return (x * c - y * sn, x * sn + y * c)


def _build_table():
    n = 720
    pts = [_path(2 * math.pi * k / n) for k in range(n)]
    cum = [0.0]
    for k in range(n):
        x1, y1 = pts[k]
        x2, y2 = pts[(k + 1) % n]
        cum.append(cum[-1] + math.hypot(x2 - x1, y2 - y1))
    return pts, cum


TABLE_PTS, TABLE_CUM = _build_table()
TOTAL = TABLE_CUM[-1]


def _at(s):
    s %= TOTAL
    k = bisect.bisect_right(TABLE_CUM, s) - 1
    n = len(TABLE_PTS)
    seg = TABLE_CUM[k + 1] - TABLE_CUM[k] or 1.0
    frac = (s - TABLE_CUM[k]) / seg
    x1, y1 = TABLE_PTS[k % n]
    x2, y2 = TABLE_PTS[(k + 1) % n]
    return (x1 + (x2 - x1) * frac, y1 + (y2 - y1) * frac)


def _island(frac, off):
    """Island centre: offset sideways from the ribbon path so
    the flock streams past and wraps its near flank."""
    s = frac * TOTAL
    px, py = _at(s)
    ax, ay = _at(s + 3)
    bx, by = _at(s - 3)
    tx, ty = ax - bx, ay - by
    m = math.hypot(tx, ty) or 1.0
    return (px - ty / m * off, py + tx / m * off)


OBS_C = _island(0.917, -95)  # island obstacle (Rev #2)
OBS_R = 78


def _raw_pose(i, f):
    """Flock centre + swirling offset (Revision #2).

    The flock centre rides the ribbon twice per run. Each bird
    sits on a golden-angle sunflower disc around the centre; the
    disc rotates (swirl, 6 whole turns), breathes wide at the
    start of the run (scattered) and tightens while stretching
    along the direction of travel later (streaming). Birds are
    pushed around the island obstacle so the stream visibly
    splits around it, then soft-clamped to the screen.
    """
    t01 = f / FRAMES
    b = BOIDS[i]
    s = (2 * TOTAL * t01) % TOTAL
    px, py = _at(s)
    ax, ay = _at(s + 3)
    bx, by = _at(s - 3)
    tx, ty = ax - bx, ay - by
    m = math.hypot(tx, ty) or 1.0
    tx, ty = tx / m, ty / m
    nx, ny = -ty, tx
    phi = b["ang"] + math.tau * 6 * t01
    rs = 1.60 + 0.55 * math.cos(math.tau * t01)       # 2.15 -> 1.05 -> 2.15
    st = 1 + 0.7 * (0.5 + 0.5 * math.sin(
        math.tau * t01 - math.pi / 2))                # 1 -> 1.7 -> 1
    sq = 1 / math.sqrt(st)
    along = math.cos(phi) * b["rad"] * rs * st
    across = math.sin(phi) * b["rad"] * rs * sq
    along += 1.8 * math.sin(math.tau * b["wob_k"] * t01 + b["wob_ph"])
    across += 1.4 * math.cos(math.tau * b["wob_m"] * t01
                             + b["wob_ph"] * 1.7)
    x = px + tx * along + nx * across
    y = py + ty * along + ny * across
    # stream around the island obstacle (Revision #2). In the
    # island frame (a along the heading, b lateral), birds
    # inside the clear ring are pushed out along their ray by
    # a power law that keeps their ordering, and birds in the
    # wider influence zone are swept tangentially around the
    # island on the side they pass (fading downstream), so the
    # flock visibly splits and wraps the island, never bunching.
    ox, oy = OBS_C
    da, db = x - ox, y - oy
    r = math.hypot(da, db)
    clear = OBS_R + 30
    infl = clear * 1.7
    if r < infl:
        if r < 0.01:
            x = ox - tx * (clear + 16) + nx * 10
            y = oy - ty * (clear + 16) + ny * 10
        else:
            a = da * tx + db * ty
            b = da * nx + db * ny
            ua = a / r
            if r < clear:
                k = (2 * clear - r) / r   # mirror across clear ring
                a *= k
                b *= k
            side = 1.0 if b >= 0 else -1.0
            depth = (infl - r) / infl
            up = 0.5 - 0.5 * ua             # 1 upstream, 0 downstream
            ang = -side * 1.05 * depth * depth * up
            ca, sa = math.cos(ang), math.sin(ang)
            ra = a * ca - b * sa
            rb = a * sa + b * ca
            rr = math.hypot(ra, rb)
            if rr < clear + 4:             # safety floor (deep birds)
                f4 = (clear + 4) / rr
                ra *= f4
                rb *= f4
            x = ox + ra * tx + rb * nx
            y = oy + ra * ty + rb * ny
    # soft screen clamp so scattered birds never leave the stage
    x = max(-SCREEN_W / 2 + 22, min(SCREEN_W / 2 - 22, x))
    y = max(-SCREEN_H / 2 + 22, min(SCREEN_H / 2 - 22, y))
    return (x, y)


def heading_vec(i, f):
    x1, y1 = pose(i, f + 2)
    x0, y0 = pose(i, f - 2)
    return (x1 - x0, y1 - y0)


_FRAME_CACHE = {}


def _frame(f):
    """All bird positions for frame f (Revision #2).

    Raw poses come from _raw_pose (disc + island deflection);
    a few relaxation passes then separate any pair closer
    than 14 px, re-applying the island floor and screen clamp
    each pass, so birds split around the island without ever
    overlapping. Pure function of f (cached per frame).
    """
    got = _FRAME_CACHE.get(f)
    if got is not None:
        return got
    pts = [[x, y] for (x, y) in (_raw_pose(i, f) for i in range(N))]
    floor = OBS_R + 26
    for _pass in range(4):
        moved = False
        for a in range(N):
            for b in range(a + 1, N):
                dx = pts[b][0] - pts[a][0]
                dy = pts[b][1] - pts[a][1]
                d2 = dx * dx + dy * dy
                if d2 < 196.0:
                    d = math.sqrt(d2)
                    if d < 0.01:
                        dx, dy, d = 1.0, 0.0, 1.0
                    push = (14.0 - d) * 0.58
                    ux, uy = dx / d, dy / d
                    pts[a][0] -= ux * push
                    pts[b][0] += ux * push
                    pts[a][1] -= uy * push
                    pts[b][1] += uy * push
                    moved = True
        for i in range(N):
            x, y = pts[i]
            dx, dy = x - OBS_C[0], y - OBS_C[1]
            dd = math.hypot(dx, dy)
            if dd < floor:
                if dd < 0.01:
                    dx, dy, dd = 1.0, 0.0, 1.0
                x = OBS_C[0] + dx / dd * floor
                y = OBS_C[1] + dy / dd * floor
            x = max(-SCREEN_W / 2 + 22, min(SCREEN_W / 2 - 22, x))
            y = max(-SCREEN_H / 2 + 22, min(SCREEN_H / 2 - 22, y))
            pts[i][0], pts[i][1] = x, y
        if not moved:
            break
    _FRAME_CACHE[f] = pts
    return pts


def pose(i, f):
    x, y = _frame(f)[i]
    return (x, y)


def boid_colour(i):
    q = i / (N - 1)
    val = max(0.05, min(1.0, 1.00 - 0.30 * q + BOIDS[i]["shade"]))
    r, g, b = colorsys.hsv_to_rgb(0.11, 0.55, val)
    return (r, g, b)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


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


def poly_fill(t, pts, fill):
    t.penup()
    t.goto(pts[0])
    t.pencolor(fill)
    t.fillcolor(fill)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    for p in pts[1:]:
        t.goto(p)
    t.goto(pts[0])
    t.end_fill()
    t.penup()


def draw_boid(i, f, scale, colour):
    t = T["flock"]
    t01 = f / FRAMES
    x, y = pose(i, f)
    dx, dy = heading_vec(i, f)
    m = math.hypot(dx, dy) or 1.0
    dx, dy = dx / m, dy / m
    nx, ny = -dy, dx
    flap = 1 + 0.35 * math.sin(2 * math.pi * 24 * t01 + i * 0.9)
    nose = 17 * scale
    wing = 12 * scale * flap
    back = 13 * scale
    notch = 5 * scale
    pts = [(x + dx * nose, y + dy * nose),
           (x - dx * back + nx * wing, y - dy * back + ny * wing),
           (x - dx * notch, y - dy * notch),
           (x - dx * back - nx * wing, y - dy * back - ny * wing)]
    poly_fill(t, pts, colour)


def draw_flock(f):
    """Birds plus three fading trail ghosts (Revision #2): the
    ghosts sweep behind each bird so the swirl/stream currents
    read as flowing trails in every still frame."""
    t = T["flock"]
    t.clear()
    for i in range(N):
        col = boid_colour(i)
        draw_boid(i, f - 12, 0.42, lerp(BG_BOT, col, 0.22))
        draw_boid(i, f - 8, 0.58, lerp(BG_BOT, col, 0.38))
        draw_boid(i, f - 4, 0.78, lerp(BG_BOT, col, 0.62))
    for i in range(N):
        draw_boid(i, f, 1.0, boid_colour(i))


def static_art():
    t = T["backdrop"]
    bands = 36
    for k in range(bands):
        y1 = SCREEN_H / 2 - k * (SCREEN_H / bands)
        y0 = y1 - SCREEN_H / bands - 1
        col = lerp(BG_TOP, BG_BOT, k / (bands - 1))
        poly_fill(t, [(-SCREEN_W / 2, y0), (SCREEN_W / 2, y0),
                      (SCREEN_W / 2, y1), (-SCREEN_W / 2, y1)], col)
    rng = random.Random(SEED + 41)
    for _ in range(70):
        t.penup()
        t.goto(rng.uniform(-630, 630), rng.uniform(-350, 350))
        t.dot(2, (0.75, 0.85, 1.00))
    # rocky island obstacle the flock streams around (Rev #2)
    ox, oy = OBS_C
    for ring, col in ((1.14, (0.85, 0.90, 1.00)),
                      (1.00, (0.30, 0.27, 0.30)),
                      (0.68, (0.45, 0.40, 0.38))):
        rock = []
        for k in range(10):
            a = math.tau * k / 10
            rr = OBS_R * ring * (0.84 + 0.16 * math.sin(a * 3 + 1.2))
            rock.append((ox + rr * math.cos(a),
                         oy + rr * 0.78 * math.sin(a)))
        poly_fill(t, rock, col)
    # three little pines on top of the island
    for txo, tyo, ts in ((-30, 16, 1.0), (4, 28, 1.3), (38, 12, 0.9)):
        ts *= 1.0
        tx, ty = ox + txo, oy + tyo
        poly_fill(t, [(tx, ty + 30 * ts), (tx - 13 * ts, ty),
                      (tx + 13 * ts, ty)], (0.13, 0.42, 0.24))
        poly_fill(t, [(tx, ty + 44 * ts), (tx - 9 * ts, ty + 18 * ts),
                      (tx + 9 * ts, ty + 18 * ts)], (0.17, 0.50, 0.28))
    t.penup()
    t.goto(520, 250)
    t.pencolor((0.92, 0.94, 0.98))       # Revision #3: dot takes its own
    t.dot(52, (0.92, 0.94, 0.98))        # colour, not the last tree fill
    pass  # title is drawn on the hud layer


def draw_hud():
    t = T["hud"]
    t.clear()
    text(t, -410, 318, "BOIDS FLOCK", 32, GOLD)
    text(t, -410, 286, "separation + alignment + cohesion",
         16, WHITE)
    text(t, -410, 262, "streaming around the island", 14,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(SCREEN_W, SCREEN_H)
    screen.bgcolor(BG_BOT)
    turtle.tracer(0)
    for key in ("backdrop", "flock", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        draw_flock(f)
        draw_hud()
        step()
    turtle.done()


if __name__ == "__main__":
    main()
