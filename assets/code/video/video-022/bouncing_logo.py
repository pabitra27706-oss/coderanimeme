# Video-022 LONG - Bouncing Logo (landscape 1280x720)
# The classic bouncing-logo screensaver: a big rounded CODE
# badge ricochets around the screen, changing colour at every
# wall hit, trailing ghost plates behind it, flashing at each
# bounce while the HITS counter climbs. Revision #3: the HITS
# counter now holds its final value through the loop point and
# fades back in after the restart, so it never snaps to zero.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
BG = (0.04, 0.05, 0.12)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
LOGO_W, LOGO_H = 250, 110
MARGIN = 12
XMIN = -640 + LOGO_W // 2 + MARGIN
XMAX = 640 - LOGO_W // 2 - MARGIN
YMIN = -360 + LOGO_H // 2 + MARGIN
YMAX = 360 - LOGO_H // 2 - MARGIN
WC = XMAX - XMIN
HC = YMAX - YMIN
KX, KY = 3, 4                     # half-traversals per run (x, y)
PALETTE = [((1.00, 0.30, 0.30), "CRIMSON RED"),
           ((0.30, 0.70, 1.00), "ELECTRIC BLUE"),
           ((0.35, 1.00, 0.55), "NEON GREEN"),
           ((1.00, 0.80, 0.25), "SUNNY GOLD"),
           ((0.80, 0.45, 1.00), "ROYAL PURPLE"),
           ((0.30, 0.95, 0.95), "POOL CYAN"),
           ((1.00, 0.55, 0.80), "BUBBLEGUM PINK")]
FRAME = [0]
T = {}
# logo starts dead centre so the opening frame reads instantly
X0U = WC * 0.5
Y0U = HC * 0.5
VX = 2 * WC * KX / FRAMES
VY = 2 * HC * KY / FRAMES
GAP = 10                          # blank frames while the count resets
FADE_IN = 24                      # counter fades back up over these frames
FADE_OUT = 24                     # counter fades down before the loop point


def fold(u, length):
    u = u % (2 * length)
    return u if u < length else 2 * length - u


def logo_pos(f):
    return (XMIN + fold(X0U + VX * f, WC),
            YMIN + fold(Y0U + VY * f, HC))


def bounce_count(f):
    """Wall hits up to frame f (analytic, from unfolded coords)."""
    bx = int((X0U + VX * f) // WC) - int(X0U // WC)
    by = int((Y0U + VY * f) // HC) - int(Y0U // HC)
    return bx + by


END_COUNT = bounce_count(FRAMES - 1)      # the value the loop ends on


def bounce_events():
    """(frame, x, y) of every wall hit, for burst rings."""
    events = []
    m = int(X0U // WC)
    while True:
        f = (m * WC - X0U) / VX
        if f >= FRAMES:
            break
        if f >= 0:
            x = XMIN if m % 2 == 0 else XMAX
            events.append((f, x, logo_pos(f)[1]))
        m += 1
    m = int(Y0U // HC)
    while True:
        f = (m * HC - Y0U) / VY
        if f >= FRAMES:
            break
        if f >= 0:
            y = YMIN if m % 2 == 0 else YMAX
            events.append((f, logo_pos(f)[0], y))
        m += 1
    return sorted(events)


EVENTS = bounce_events()


def corner_events():
    """Near-corner hits (both walls within 2 frames)."""
    out = []
    xs = [e for e in EVENTS]
    for i, (f1, x1, y1) in enumerate(xs):
        for f2, x2, y2 in xs[i + 1:]:
            if f2 - f1 > 2:
                break
            if abs(f2 - f1) <= 2 and i % 1 == 0 and f2 != f1:
                out.append((f1, x1, y2))
    return out


CORNERS = corner_events()


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
    t.penup()


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def colour_at(f):
    return PALETTE[bounce_count(f) % len(PALETTE)][0]


def logo_angle(f):
    """Slight whole-cycle tilt of the plate (Revision #2)."""
    return math.radians(7 * math.sin(math.tau * 2 * f / FRAMES))


def plate_pts(cx, cy, hw, hh, rad, ang):
    pts = []
    for ccx, ccy, a0 in ((hw - rad, hh - rad, 0),
                         (-(hw - rad), hh - rad, 90),
                         (-(hw - rad), -(hh - rad), 180),
                         (hw - rad, -(hh - rad), 270)):
        for k in range(5):
            a = math.radians(a0 + 90 * k / 4)
            pts.append((ccx + rad * math.cos(a),
                        ccy + rad * math.sin(a)))
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + px * ca - py * sa, cy + px * sa + py * ca)
            for px, py in pts]


def fill_plate(t, cx, cy, hw, hh, col, ang=0.0):
    rad = min(22, hh - 6)
    pts = plate_pts(cx, cy, hw, hh, rad, ang)
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(col)
    t.fillcolor(col)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    for px, py in pts[1:]:
        t.goto(px, py)
    t.end_fill()
    t.penup()


def draw_logo(f):
    """Big rounded CODE plate with motion-trail ghosts (Rev #2).

    Two fading ghost plates trail behind the logo along its path,
    the plate tilts slightly as it flies, and the two text lines
    sit well inside the rounded badge.
    """
    t = T["logo"]
    t.clear()
    hw, hh = LOGO_W // 2, LOGO_H // 2
    # motion trail: ghost plates at recent positions, fading back
    for back, blend in ((14, 0.38), (7, 0.60)):
        gx, gy = logo_pos(f - back)
        gcol = lerp(BG, colour_at(f - back), blend)
        fill_plate(t, gx, gy, hw, hh, gcol, logo_angle(f - back))
    x, y = logo_pos(f)
    col = colour_at(f)
    ang = logo_angle(f)
    fill_plate(t, x, y, hw, hh, col, ang)
    # lighter inner border following the rounded plate
    pts = plate_pts(x, y, hw - 9, hh - 9, min(16, hh - 12), ang)
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(lerp(col, WHITE, 0.55))
    t.pensize(3)
    t.pendown()
    for px, py in pts[1:]:
        t.goto(px, py)
    t.goto(pts[0][0], pts[0][1])
    t.penup()
    text(t, x, y - 4, "CODE", 38, WHITE)
    text(t, x, y - 36, "ANIMEME", 16, WHITE)


def draw_fx(f):
    """Bounce flashes (Revision #2): every wall hit pops a bright
    flash dot plus an expanding gold ring at the contact point;
    near-corner hits get a bigger white double ring."""
    t = T["fx"]
    t.clear()
    for ef, ex, ey in EVENTS:
        age = f - ef
        if 0 <= age < 22:
            r = 10 + age * 4.0
            t.penup()
            t.goto(ex, ey - r)
            t.pencolor(lerp(BG, GOLD, 1 - age / 22))
            t.pensize(3)
            t.pendown()
            t.circle(r)
            t.penup()
            t.penup()
            t.goto(ex, ey)
            t.dot(max(4, int((1 - age / 22) * 34) + 6),
                  lerp(BG, WHITE, 1 - age / 22))
    for ef, ex, ey in CORNERS:
        age = f - ef
        if 0 <= age < 26:
            for dr, ww in ((0, 4), (-12, 3)):
                r = 12 + age * 5.0 + dr
                if r <= 1:
                    continue
                t.penup()
                t.goto(ex, ey - r)
                t.pencolor(lerp(BG, WHITE, 1 - age / 26))
                t.pensize(ww)
                t.pendown()
                t.circle(r)
                t.penup()
    t.penup()


def counter_fade(f):
    """1 while the counter is fully on screen, 0 at the loop point.

    The counter dims out over the last FADE_OUT frames, stays blank for
    GAP frames after the restart - the held end value is swapped for the
    fresh count inside that blank window - then fades back up.
    """
    left = FRAMES - 1 - f
    out = 1.0 if left >= FADE_OUT else left / float(FADE_OUT)
    inn = 0.0 if f < GAP else min(1.0, (f - GAP) / float(FADE_IN))
    return min(out, inn)


def shown_count(f):
    """Final value is held through the loop; the reset is never seen."""
    return END_COUNT if f < GAP else bounce_count(f)


def counter(f):
    """Big climbing HIT counter - holds the end value at the loop."""
    t = T["score"]
    t.clear()
    k = counter_fade(f)
    if k <= 0.02:
        return
    n = shown_count(f)
    idx = n % len(PALETTE)
    text(t, 470, 306, "HITS: %d" % n, 29, lerp(BG, GOLD, k))
    text(t, 470, 272, PALETTE[idx][1], 19, lerp(BG, PALETTE[idx][0], k))


def static_art():
    t = T["backdrop"]
    rng = random.Random(SEED + 3)
    for _ in range(70):
        t.penup()
        t.goto(rng.uniform(-630, 630), rng.uniform(-350, 350))
        t.dot(3, (0.16, 0.20, 0.34))
    t.penup()
    t.goto(-640, -360)
    t.pencolor((0.35, 0.40, 0.65))
    t.pensize(3)
    t.pendown()
    t.goto(640, -360)
    t.goto(640, 360)
    t.goto(-640, 360)
    t.goto(-640, -360)
    t.penup()
    text(t, -440, 312, "BOUNCING LOGO", 30, GOLD)
    text(t, -440, 282, "will it ever hit the corner?", 16,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "fx", "logo", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        counter(f)
        draw_fx(f)
        draw_logo(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
