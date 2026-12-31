# Video-039 LONG - Living Clock (landscape 1280x720)
# An ornate clock with a mind of its own: the hour hand
# makes exactly one turn while the minute hand makes twelve
# (true 12:1 gearing), a comet "second hand" laps three
# times per minute with a sparkling trail, and every hand
# wobbles faintly as if alive. A digital readout races
# through twelve hours. Whole-number turns everywhere, so
# frame 1200 is exactly frame 0 (seamless).
import math
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
CENTRE = (120, -20)
RADIUS = 265
HOUR_REVS, MIN_REVS, SEC_REVS = 1, 12, 36
STAR_REVS, DOTRING_REVS = 3, -2
WOBBLE_DEG = 1.3
BG = (0.05, 0.05, 0.11)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FACE = (0.09, 0.11, 0.20)
FACE_EDGE = (0.07, 0.08, 0.16)
FACE_CORE = (0.17, 0.21, 0.35)
FACE_STEPS = 7
BEZEL_W = 26
GLOW_STEPS = [(26, (0.075, 0.075, 0.145)), (17, (0.09, 0.10, 0.18)),
              (9, (0.105, 0.115, 0.205))]
FRAME = [0]
T = {}


def hand_angle(revs, f, phase=0.0):
    a = -2 * math.pi * revs * f / FRAMES + math.pi / 2 + phase
    return a


def wobble(f, phase):
    return math.radians(WOBBLE_DEG) * math.sin(
        2 * math.pi * 7 * f / FRAMES + phase)


def hour_angle(f):
    return hand_angle(HOUR_REVS, f) + wobble(f, 0.0)


def minute_angle(f):
    return hand_angle(MIN_REVS, f) + wobble(f, 1.3)


def comet_angle(f):
    return hand_angle(SEC_REVS, f) + wobble(f, 2.9)


def dotring_angle(f):
    return 2 * math.pi * DOTRING_REVS * f / FRAMES


def star_angle(f):
    return hand_angle(STAR_REVS, f)


def minutes_at(f):
    return 720.0 * (f % FRAMES) / FRAMES


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def text(t, x, y, words, size, colour, align="center"):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align=align, font=("Arial", size, "bold"))
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def poly(t, pts, col, width=1, line=None):
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(line if line else col)
    t.fillcolor(col)
    t.pensize(width)
    t.begin_fill()
    for p in pts[1:]:
        t.pendown()
        t.goto(p[0], p[1])
    t.end_fill()
    t.penup()


def disc(t, cx, cy, r, col):
    pts = [(cx + r * math.cos(2 * math.pi * k / 40),
            cy + r * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    poly(t, pts, col)


def ring_line(t, cx, cy, r, col, width):
    t.penup()
    t.pencolor(col)
    t.pensize(width)
    for k in range(65):
        a = 2 * math.pi * k / 64
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if k == 0:
            t.goto(x, y)
        else:
            t.pendown()
            t.goto(x, y)
    t.penup()


def line(t, a, b, col, width):
    t.penup()
    t.goto(a[0], a[1])
    t.pencolor(col)
    t.pensize(width)
    t.pendown()
    t.goto(b[0], b[1])
    t.penup()


def draw_backdrop():
    t = T["backdrop"]
    cx, cy = CENTRE
    # soft glow halo: stepped discs fading into the background
    for ext, col in GLOW_STEPS:
        disc(t, cx, cy, RADIUS + BEZEL_W + ext, col)
    # decorative bezel: outer band, gold pinstripe, inner bevel, studs
    disc(t, cx, cy, RADIUS + BEZEL_W, (0.18, 0.20, 0.32))
    ring_line(t, cx, cy, RADIUS + BEZEL_W - 6, GOLD, 3)
    disc(t, cx, cy, RADIUS + 6, (0.25, 0.27, 0.42))
    for k in range(12):
        a = k * math.pi / 6
        sr = RADIUS + BEZEL_W // 2 + 3
        disc(t, cx + sr * math.cos(a), cy + sr * math.sin(a),
             max(3, BEZEL_W // 6), GOLD if k % 2 == 0 else DIM)
    # gradient face: stepped discs from edge tone to core tone
    for s in range(FACE_STEPS):
        fr = 1.0 - s / FACE_STEPS
        disc(t, cx, cy, RADIUS * fr,
             lerp(FACE_EDGE, FACE_CORE, s / (FACE_STEPS - 1)))
    ring_line(t, cx, cy, RADIUS - 4, GOLD, 4)
    ring_line(t, cx, cy, RADIUS - 34, (0.35, 0.40, 0.60), 2)
    # minute ticks and hour markers
    for k in range(60):
        a = math.pi / 2 - k * math.pi / 30
        if k % 5 == 0:
            r0, r1, col, wdt = RADIUS - 52, RADIUS - 30, GOLD, 5
            disc(t, cx + (RADIUS - 62) * math.cos(a),
                 cy + (RADIUS - 62) * math.sin(a), 6, GOLD)
        else:
            r0, r1, col, wdt = RADIUS - 44, RADIUS - 32, DIM, 2
        line(t, (cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
             (cx + r1 * math.cos(a), cy + r1 * math.sin(a)), col, wdt)


def hand_poly(angle, length, width, tail=34):
    ca, sa = math.cos(angle), math.sin(angle)
    px, py = -sa, ca
    tip = (CENTRE[0] + length * ca, CENTRE[1] + length * sa)
    t1 = (CENTRE[0] - tail * ca + width * px,
          CENTRE[1] - tail * sa + width * py)
    t2 = (CENTRE[0] - tail * ca - width * px,
          CENTRE[1] - tail * sa - width * py)
    return [tip, t1, t2]


def draw_hands(f):
    t = T["hands"]
    t.clear()
    cx, cy = CENTRE
    # rotating dot ring (counter-rotating decoration)
    base = dotring_angle(f)
    for k in range(24):
        a = base + k * math.pi / 12
        disc(t, cx + (RADIUS - 84) * math.cos(a),
             cy + (RADIUS - 84) * math.sin(a), 3.5,
             (0.45, 0.55, 0.80) if k % 2 else (0.70, 0.75, 0.90))
    # comet trail (past positions of the comet tip)
    for j in range(14, 0, -1):
        a = comet_angle(f - j * 3)
        r = RADIUS * 0.88 * (1 - j * 0.012)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        disc(t, x, y, 6.5 * (1 - j / 18),
             lerp((0.55, 0.75, 1.0), GOLD, j / 14))
    # hour hand (ornate, wide) and minute hand (slimmer, longer)
    poly(t, hand_poly(hour_angle(f), RADIUS * 0.58, 11, 40),
         (0.95, 0.72, 0.30))
    disc(t, cx - 30 * math.cos(hour_angle(f)),
         cy - 30 * math.sin(hour_angle(f)), 10, (0.95, 0.72, 0.30))
    # comet second hand beneath the minute hand: thin line + glowing head
    a = comet_angle(f)
    tip = (cx + RADIUS * 0.88 * math.cos(a), cy + RADIUS * 0.88 * math.sin(a))
    line(t, (cx, cy), tip, (0.55, 0.80, 1.0), 2)
    disc(t, tip[0], tip[1], 9, (0.65, 0.85, 1.0))
    disc(t, tip[0], tip[1], 5, WHITE)
    poly(t, hand_poly(minute_angle(f), RADIUS * 0.78, 9, 46),
         (0.92, 0.93, 0.96))
    # centre hub: rotating star over a gold disc
    disc(t, cx, cy, 20, GOLD)
    sa = star_angle(f)
    pts = []
    for k in range(16):
        r = 16 if k % 2 == 0 else 8
        aa = sa + k * math.pi / 8
        pts.append((cx + r * math.cos(aa), cy + r * math.sin(aa)))
    poly(t, pts, (0.10, 0.10, 0.22))


def draw_hud(f):
    t = T["hud"]
    t.clear()
    mins = minutes_at(f)
    hh = int(mins // 60)
    mm = int(mins % 60)
    text(t, -440, 305, "LIVING CLOCK", 30, GOLD)
    text(t, -440, 272, "the hands are alive", 15, WHITE)
    text(t, -440, 238, "12 hours in 36 seconds", 13, DIM)
    text(t, 560, 305, "%02d:%02d" % (hh if hh else 12, mm), 30, GOLD)
    text(t, 465, 272, "hour hand 1 turn · minute 12", 13, DIM)
    text(t, 0, -332, "comet laps 3x per minute · faint wobble in every hand",
         13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "hands", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    for f in range(FRAMES):
        draw_hands(f)
        draw_hud(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
