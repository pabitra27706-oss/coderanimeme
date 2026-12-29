# Video-018 SHORT - Lava Lamp (portrait 720x1280)
# ~27 seconds, loops seamlessly. Gooey warm blobs ride slow
# tides up and down a tall lamp glass, stretching as they move,
# tiny bubbles rising. Whole-cycle motion: seamless loop.
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
BG = (0.10, 0.04, 0.14)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
CAP = (0.45, 0.32, 0.12)
GLASS = (0.75, 0.80, 1.00)
LCX = 0
GY_TOP, GY_BOT = 365, -275
HW_MID, HW_END = 168, 66
N_BUBBLES = 26
FRAME = [0]
T = {}
PALETTE = [(1.00, 0.35, 0.25), (1.00, 0.50, 0.20), (1.00, 0.65, 0.25),
           (0.95, 0.30, 0.45), (1.00, 0.45, 0.55), (0.90, 0.25, 0.20)]


def glass_hw(y):
    ay = abs(y - (GY_TOP + GY_BOT) / 2)
    half_span = (GY_TOP - GY_BOT) / 2
    if ay >= half_span:
        return HW_END
    return HW_MID + (HW_END - HW_MID) * (ay / half_span)


def make_blobs(seed):
    rng = random.Random(seed)
    blobs = []
    for i in range(6):
        blobs.append({
            "n": rng.choice([2, 3, 3, 4, 5]),
            "phase": rng.uniform(0, math.tau),
            "amp": rng.uniform(150, 230),
            "sway_n": rng.choice([3, 4, 5, 6]),
            "sway_phase": rng.uniform(0, math.tau),
            "r": rng.uniform(30, 46),
            "pulse_n": rng.choice([4, 5, 6, 8]),
            "pulse_phase": rng.uniform(0, math.tau),
            "col": PALETTE[i % len(PALETTE)],
        })
    return blobs


BLOBS = make_blobs(SEED)
YC = (GY_TOP + GY_BOT) / 2


def shaped(u):
    return (math.sin(u) + 0.30 * math.sin(2 * u + 1.1)) / 1.25


def blob_pos(i, f):
    b = BLOBS[i]
    u = math.tau * b["n"] * f / FRAMES + b["phase"]
    y = YC + shaped(u) * b["amp"]
    r = b["r"] * (1 + 0.18 * math.sin(
        math.tau * b["pulse_n"] * f / FRAMES + b["pulse_phase"]))
    sway = math.sin(math.tau * b["sway_n"] * f / FRAMES
                    + b["sway_phase"])
    allowed = max(4.0, glass_hw(y) - r)
    x = LCX + sway * allowed * 0.85
    return (x, y, r)


def make_bubbles(seed):
    rng = random.Random(seed)
    span = GY_TOP - GY_BOT - 20
    out = []
    for _ in range(N_BUBBLES):
        laps = rng.choice([3, 4, 5, 6])
        out.append((rng.uniform(-1, 1), rng.uniform(0, span),
                    span * laps / FRAMES, rng.uniform(2.5, 5)))
    return out


BUBBLES = make_bubbles(SEED + 3)


def bubble_pos(b, f):
    sway_f, off, v, r = b
    span = GY_TOP - GY_BOT - 20
    y = GY_BOT + 10 + ((off + v * f) % span)
    x = LCX + sway_f * (glass_hw(y) - 8) * 0.8
    return (x, y, r)


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
    t.penup()


def poly(t, pts, colour, width=1, fill=None):
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(colour)
    t.pensize(width)
    if fill is not None:
        t.fillcolor(fill)
        t.pendown()
        t.begin_fill()
        for p in pts[1:]:
            t.goto(p[0], p[1])
        t.end_fill()
    else:
        t.pendown()
        for p in pts[1:]:
            t.goto(p[0], p[1])
    t.penup()


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_blobs(f):
    t = T["goo"]
    t.clear()
    for i in range(len(BLOBS)):
        x, y, r = blob_pos(i, f)
        col = BLOBS[i]["col"]
        x1, y1, _r1 = blob_pos(i, f + 3)
        x0, y0, _r0 = blob_pos(i, f - 3)
        dx, dy = x1 - x0, y1 - y0
        norm = math.hypot(dx, dy) or 1.0
        dx, dy = dx / norm, dy / norm
        for off, rr in ((-0.55, r * 0.78), (0.55, r * 0.78), (0.0, r)):
            t.penup()
            t.goto(x + dx * off * r, y + dy * off * r)
            t.dot(int(rr * 2), col)
        t.penup()
        t.goto(x - r * 0.3, y + r * 0.35)
        t.dot(max(4, int(r * 0.4)),
              tuple(c + (1.0 - c) * 0.45 for c in col))
    t.penup()


def draw_bubbles(f):
    t = T["bubbles"]
    t.clear()
    if f % 3:
        return
    for b in BUBBLES:
        x, y, r = bubble_pos(b, f)
        t.penup()
        t.goto(x, y)
        t.dot(max(2, int(r * 2)), (0.75, 0.80, 0.95))
    t.penup()


def counter(f):
    t = T["score"]
    t.clear()
    rising = 0
    for i in range(len(BLOBS)):
        if blob_pos(i, f + 2)[1] > blob_pos(i, f - 2)[1]:
            rising += 1
    text(t, 0, -508, "rising now: %d" % rising, 22, GOLD)
    text(t, 0, -552, "sinking now: %d" % (len(BLOBS) - rising),
         22, WHITE)


def static_art():
    t = T["lamp"]
    ys = [GY_BOT + (GY_TOP - GY_BOT) * i / 20 for i in range(21)]
    left = [(LCX - glass_hw(y), y) for y in ys]
    right = [(LCX + glass_hw(y), y) for y in reversed(ys)]
    poly(t, left + right, GLASS, 3, fill=(0.16, 0.07, 0.22))
    poly(t, [(LCX - 100, GY_TOP), (LCX + 100, GY_TOP),
             (LCX + 58, GY_TOP + 40), (LCX - 58, GY_TOP + 40)],
         CAP, 1, fill=CAP)
    poly(t, [(LCX - 132, GY_BOT), (LCX + 132, GY_BOT),
             (LCX + 86, GY_BOT - 58), (LCX - 86, GY_BOT - 58)],
         GOLD, 1, fill=(0.55, 0.38, 0.14))
    b = T["header"]
    b.penup()
    b.goto(-310, -605)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(310, -605)
    b.goto(310, -415)
    b.goto(-310, -415)
    b.goto(-310, -605)
    b.penup()
    text(b, 0, -452, "LAVA LAMP", 24, GOLD)
    text(b, 0, -592, "goo blobs: %d" % len(BLOBS), 17, WHITE)
    text(b, 0, 585, "LAVA LAMP", 38, (1.00, 0.55, 0.40))
    text(b, 0, 548, "gooey tides in a lamp", 18, (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("lamp", "bubbles", "goo", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        if f % 15 == 0:
            counter(f)
        draw_bubbles(f)
        draw_blobs(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
