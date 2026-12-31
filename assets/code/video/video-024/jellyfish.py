# Video-024 LONG - Jellyfish Pulse (landscape 1280x720)
# Three jellyfish drift and pulse through deep blue water.
# Every motion is a whole number of cycles per run (swim
# paths, bell pulses, tentacle waves, bubbles, light rays),
# so frame 1200 is frame 0: a seamless loop. Watch the bell
# squeeze narrow, then whoosh - it rises on every pulse.
# Revision #2 (realism): translucent layered bells, ribbon
# tentacles with natural sine trails, soft tapered light
# rays, sandy seabed, stronger pulse bob. No cartoon face.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
BG_TOP = (0.12, 0.38, 0.60)
BG_BOT = (0.02, 0.09, 0.24)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
RAY_COL = (0.15, 0.43, 0.62)
BUB_COL = (0.75, 0.92, 1.00)
PLANK_COL = (0.55, 0.75, 0.90)
FRAME = [0]
T = {}
W2, H2 = 1280, 720


def _jelly(cx, cy, ax, ay, cyc_x, cyc_y, phase_y, radius,
           pulses, bell, inner, tent, face=False):
    return {"cx": cx, "cy": cy, "ax": ax, "ay": ay,
            "cyc_x": cyc_x, "cyc_y": cyc_y, "phase_y": phase_y,
            "R": radius, "pulses": pulses, "bell": bell,
            "inner": inner, "tent": tent, "face": face}


JELLIES = [
    _jelly(0, 10, 300, 120, 1, 2, 0.6, 100, 20,
           (0.98, 0.55, 0.75), (1.00, 0.78, 0.88),
           (0.95, 0.65, 0.85)),
    _jelly(-400, 170, 120, 70, 2, 3, 2.1, 56, 26,
           (0.45, 0.85, 0.95), (0.75, 0.97, 1.00),
           (0.60, 0.92, 0.98)),
    _jelly(480, -170, 70, 70, 2, 2, 4.0, 70, 16,
           (0.70, 0.55, 0.98), (0.85, 0.78, 1.00),
           (0.78, 0.68, 1.00)),
]
NTENT = 11


def pulse_phase(j, f):
    return 2 * math.pi * j["pulses"] * f / FRAMES


def jelly_pose(j, f):
    """(x, y, pulse01, half_width, dome_height) at frame f."""
    pp = pulse_phase(j, f)
    pulse = 0.5 + 0.5 * math.cos(pp)
    x = j["cx"] + j["ax"] * math.sin(
        2 * math.pi * j["cyc_x"] * f / FRAMES)
    y = j["cy"] + j["ay"] * math.sin(
        2 * math.pi * j["cyc_y"] * f / FRAMES + j["phase_y"])
    y += 22 * math.cos(pp)          # propulsion bob on the pulse
    w = j["R"] * (1 - 0.22 * pulse)
    h = j["R"] * 0.92 * (1 + 0.14 * pulse)
    return x, y, pulse, w, h


def tentacle_points(j, k, f):
    x, y, pulse, w, h = jelly_pose(j, f)
    spread = -0.85 + 1.7 * k / (NTENT - 1)
    base_x = x + spread * w
    stretch = 1 + 0.16 * math.cos(pulse_phase(j, f) - 0.6)
    length = j["R"] * (1.35 + 0.30 * ((k * 37) % 5) / 4) * stretch
    wave = 2 * math.pi * (2 * j["pulses"]) * f / FRAMES + k * 0.7
    pts = []
    for s in range(9):
        d = s / 8
        xx = base_x + math.sin(wave + d * 4.2) * (4 + 13 * d) * (1.45 if k in (4, 5, 6) else 1.0)
        yy = y - 4 - d * length
        pts.append((xx, yy))
    return pts


def tentacle_tip(j, k, f):
    return tentacle_points(j, k, f)[-1]


def _make_bubbles(count, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(count):
        out.append((rng.uniform(-620, 620), rng.uniform(-350, 350),
                    rng.uniform(4, 11), rng.randint(1, 3),
                    rng.randint(2, 5), rng.uniform(0, 6.28)))
    return out


BUBBLES = _make_bubbles(40, SEED + 11)


def bubble_pos(b, f):
    x0, y0, r, laps, wob_c, wob_p = b
    yy = -H2 / 2 + ((y0 + H2 / 2 + H2 * laps * f / FRAMES) % H2)
    xx = x0 + 6 * math.sin(2 * math.pi * wob_c * f / FRAMES + wob_p)
    return xx, yy


def _make_plankton(count, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(count):
        out.append((rng.uniform(-630, 630), rng.uniform(-350, 350),
                    rng.choice((-2, -1, 1, 2)), rng.choice((-1, 1)),
                    rng.randint(3, 6)))
    return out


PLANKTON = _make_plankton(50, SEED + 23)


def plankton_pos(p, f):
    x0, y0, laps_x, laps_y, size = p
    xx = -W2 / 2 + ((x0 + W2 / 2 + W2 * laps_x * f / FRAMES) % W2)
    yy = -H2 / 2 + ((y0 + H2 / 2 + H2 * laps_y * f / FRAMES) % H2)
    return xx, yy


RAY_X = [-460, -150, 180, 470]


def ray_dx(i, f):
    return 14 * math.sin(2 * math.pi * 2 * f / FRAMES + i * 1.3)


SEAWEED = [(-560, 95), (-390, 70), (-120, 110), (90, 80),
           (330, 100), (560, 75)]


def seaweed_tip(i, f):
    x0, hgt = SEAWEED[i]
    return (x0 + 12 * math.sin(2 * math.pi * 2 * f / FRAMES + i * 1.3),
            -H2 / 2 + hgt)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def shade(col, f):
    return tuple(max(0.0, min(1.0, c * f)) for c in col)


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


def poly_fill(t, pts, fill, pen=None, width=1):
    t.penup()
    t.goto(pts[0])
    t.pencolor(pen if pen is not None else fill)
    t.fillcolor(fill)
    t.pensize(width)
    t.pendown()
    t.begin_fill()
    for p in pts[1:]:
        t.goto(p)
    t.goto(pts[0])
    t.end_fill()
    t.penup()


def poly_line(t, pts, colour, width):
    t.penup()
    t.goto(pts[0])
    t.pencolor(colour)
    t.pensize(width)
    t.pendown()
    for p in pts[1:]:
        t.goto(p)
    t.penup()


def _ribbon(t, pts, hw0, hw1, col0, col1):
    """Filled tapered ribbon along pts (Revision #2): width
    hw0->hw1 and colour col0->col1 root-to-tip, drawn as soft
    per-segment quads - translucent tentacles and blades."""
    n = len(pts)
    left, right = [], []
    for si in range(n):
        d = si / (n - 1)
        x0, y0 = pts[max(0, si - 1)]
        x1, y1 = pts[min(n - 1, si + 1)]
        dx, dy = x1 - x0, y1 - y0
        m = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / m, dx / m
        hw = hw0 + (hw1 - hw0) * d
        left.append((pts[si][0] + nx * hw, pts[si][1] + ny * hw))
        right.append((pts[si][0] - nx * hw, pts[si][1] - ny * hw))
    for si in range(n - 1):
        d = (si + 0.5) / (n - 1)
        col = lerp(col0, col1, d)
        poly_fill(t, [left[si], left[si + 1], right[si + 1],
                      right[si]], col, col, 1)


def draw_jelly(j, f):
    idx = JELLIES.index(j)
    t = T["jelly%d" % idx]
    t.clear()
    x, y, pulse, w, h = jelly_pose(j, f)
    # ribbon tentacles behind the bell (Revision #2)
    for k in range(NTENT):
        pts = tentacle_points(j, k, f)
        centre = k in (4, 5, 6)
        base_col = j["inner"] if centre else j["tent"]
        _ribbon(t, pts, 7.5 if centre else 4.2, 0.8,
                lerp(base_col, WHITE, 0.10),
                lerp(base_col, WHITE, 0.45))
    # translucent bell: outer dome washed toward the local
    # water colour (no alpha channel in turtle - the wash plus
    # a glowing inner core and pale rim read as translucency)
    water = lerp(BG_TOP, BG_BOT,
                 max(0.0, min(1.0, (H2 / 2 - y) / H2)))
    dome = []
    for si in range(25):
        a = math.pi - si * math.pi / 24
        dome.append((x + w * math.cos(a), y + h * math.sin(a)))
    skirt = []
    for si in range(1, 13):
        xx = x + w - si * (2 * w / 12)
        yy = y - 4 - 5 * abs(math.sin(si * math.pi / 3))
        skirt.append((xx, yy))
    outer = lerp(j["bell"], water, 0.32)
    poly_fill(t, dome + skirt, outer,
              lerp(j["bell"], WHITE, 0.30), 2)
    # glowing inner core dome
    iw, ih = w * 0.74, h * 0.78
    inner_dome = []
    for si in range(17):
        a = math.pi - si * math.pi / 16
        inner_dome.append((x + iw * math.cos(a),
                           y + h * 0.16 + ih * math.sin(a)))
    core = lerp(j["inner"], WHITE, 0.22)
    poly_fill(t, inner_dome + [(x + iw, y + h * 0.16),
                               (x - iw, y + h * 0.16)],
              core, core, 1)
    # bright heart of the glow: a third nested dome, so the
    # bell lightens toward its centre (no face, no spots)
    hw2, hh2 = w * 0.50, h * 0.58
    heart = []
    for si in range(17):
        a = math.pi - si * math.pi / 16
        heart.append((x + hw2 * math.cos(a),
                      y + h * 0.20 + hh2 * math.sin(a)))
    hcol = lerp(j["inner"], WHITE, 0.45)
    poly_fill(t, heart + [(x + hw2, y + h * 0.20),
                          (x - hw2, y + h * 0.20)],
              hcol, hcol, 1)
    # luminous rim tracing the scalloped skirt
    rim = [(x + w, y - 3)] + skirt + [(x - w, y - 3)]
    poly_line(t, rim, lerp(j["bell"], WHITE, 0.50), 3)
    # sheen: pale highlight cluster upper-left of the dome
    sheen = lerp(WHITE, j["bell"], 0.45)
    for gx, gy, gs in ((-0.52, 0.62, 13), (-0.38, 0.78, 8),
                       (-0.64, 0.45, 7)):
        t.penup()
        t.goto(x + gx * w, y + gy * h)
        t.dot(max(3, int(gs * w / 100)), sheen)

def draw_sea(f):
    t = T["sea"]
    t.clear()
    for i, tx in enumerate(RAY_X):
        dx = ray_dx(i, f)
        # soft tapered rays: three stacked bands narrowing to
        # a point and fading toward the local water (Rev #2)
        for seg in range(5):
            y0 = 360 - seg * 49
            y1 = y0 - 49
            xl0 = tx + dx + (360 - y0) * 0.39
            xl1 = tx + dx + (360 - y1) * 0.39
            w0 = 12 + 34 * ((y0 - 115) / 245)
            w1 = 12 + 34 * ((y1 - 115) / 245)
            col = lerp((0.40, 0.68, 0.84), (0.18, 0.46, 0.64),
                       seg / 4)
            poly_fill(t, [(xl0, y0), (xl0 + w0, y0),
                          (xl1 + w1, y1), (xl1, y1)], col, col, 1)
    for p in PLANKTON:
        xx, yy = plankton_pos(p, f)
        t.penup()
        t.goto(xx, yy)
        t.dot(p[4], PLANK_COL)
    for i, (x0, hgt) in enumerate(SEAWEED):
        tip_x, tip_y = seaweed_tip(i, f)
        pts = []
        for s in range(7):
            d = s / 6
            pts.append((x0 + (tip_x - x0) * d * d, -H2 / 2 + hgt * d))
        _ribbon(t, pts, 6, 1, (0.13, 0.50, 0.33),
                (0.30, 0.72, 0.48))


def draw_bubbles(f):
    t = T["bubbles"]
    t.clear()
    for b in BUBBLES:
        xx, yy = bubble_pos(b, f)
        t.penup()
        t.goto(xx, yy - b[2])
        t.pencolor(BUB_COL)
        t.pensize(2)
        t.pendown()
        t.circle(b[2])
        t.penup()
        t.goto(xx - b[2] * 0.35, yy + b[2] * 0.35)
        t.dot(2, WHITE)


def static_art():
    t = T["backdrop"]
    bands = 36
    for i in range(bands):
        y1 = 360 - i * (720 / bands)
        y0 = y1 - 720 / bands - 1
        col = lerp(BG_TOP, BG_BOT, i / (bands - 1))
        poly_fill(t, [(-640, y0), (640, y0), (640, y1), (-640, y1)],
                  col, col, 1)
    # sandy seabed mounds with a few darker rocks (Rev #2)
    sand = []
    for si in range(41):
        xx = -640 + si * 32
        sand.append((xx, -344 + 9 * math.sin(si * 0.9)
                     + 5 * math.sin(si * 2.3)))
    poly_fill(t, sand + [(640, -360), (-640, -360)],
              (0.16, 0.31, 0.34), (0.16, 0.31, 0.34), 1)
    rng = random.Random(SEED + 5)
    for _ in range(7):
        t.penup()
        t.goto(rng.uniform(-600, 600), -352 + rng.uniform(0, 14))
        t.dot(rng.randint(16, 34), (0.09, 0.20, 0.27))
    pass  # title is drawn on the hud layer


def draw_hud():
    t = T["hud"]
    t.clear()
    text(t, 410, 318, "JELLYFISH PULSE", 30, GOLD)
    text(t, 410, 286, "squeeze... whoosh!", 16, WHITE)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG_BOT)
    turtle.tracer(0)
    for key in ("backdrop", "sea", "bubbles",
                "jelly1", "jelly2", "jelly0", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        draw_sea(f)
        for j in JELLIES[1:] + JELLIES[:1]:
            draw_jelly(j, f)
        draw_bubbles(f)
        draw_hud()
        step()
    turtle.done()


if __name__ == "__main__":
    main()
