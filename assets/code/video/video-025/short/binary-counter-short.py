# Video-025 SHORT - Binary Counter (portrait 720x1280)
# ~27 seconds, loops seamlessly. Eight bit-cards stacked tall
# count 0 up to 150 and back down: 300 counts x 2 frames =
# 600 frames, so the loop closes perfectly. Watch the cards
# flip-squash as each bit changes.
import colorsys
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
FPC = 2
PEAK = 150
STEPS = 2 * PEAK
WEIGHTS = [128, 64, 32, 16, 8, 4, 2, 1]
BG = (0.06, 0.08, 0.16)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
CARD_W, CARD_H = 340, 88
CARD_TOP = 440
CARD_PITCH = 106
FRAME = [0]
T = {}


def value_at_step(s):
    s %= STEPS
    return s if s <= PEAK else 2 * PEAK - s


def shown_value(f):
    s, sub = divmod(f, FPC)
    return value_at_step(s - 1) if sub < FPC - 1 else value_at_step(s)


def display_bits(f):
    s, sub = divmod(f, FPC)
    v_new = value_at_step(s)
    v_old = value_at_step(s - 1)
    out = []
    for i in range(8):
        bit = 7 - i
        nb = (v_new >> bit) & 1
        ob = (v_old >> bit) & 1
        if ob != nb:
            if sub == 0:
                out.append((ob, 1.0))
            elif sub == 1:
                out.append((nb, 0.30))
            else:
                out.append((nb, 1.0))
        else:
            out.append((nb, 1.0))
    return out


def card_center(i):
    return (0, CARD_TOP - i * CARD_PITCH)


def _flip_events():
    ev = []
    for s in range(STEPS):
        v_new = value_at_step(s)
        v_old = value_at_step(s - 1)
        for i in range(8):
            bit = 7 - i
            if ((v_new >> bit) & 1) != ((v_old >> bit) & 1):
                ev.append((s * FPC, i))
    return ev


FLIPS = _flip_events()


def lit_colour(i):
    r, g, b = colorsys.hsv_to_rgb((7 - i) / 7 * 0.83, 0.65, 0.95)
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


def rect(t, x0, y0, x1, y1, fill, pen, width=1):
    t.penup()
    t.goto(x0, y0)
    t.pencolor(pen)
    t.fillcolor(fill)
    t.pensize(width)
    t.pendown()
    t.begin_fill()
    t.goto(x1, y0)
    t.goto(x1, y1)
    t.goto(x0, y1)
    t.goto(x0, y0)
    t.end_fill()
    t.penup()


def draw_cards(f):
    t = T["cards"]
    t.clear()
    bits = display_bits(f)
    for i, (digit, scale) in enumerate(bits):
        cx, cy = card_center(i)
        hh = CARD_H * scale
        if digit:
            fill = lit_colour(i)
            pen = (0.85, 0.88, 1.00)
            dcol = (0.08, 0.10, 0.20)
        else:
            fill = (0.12, 0.15, 0.27)
            pen = (0.30, 0.36, 0.55)
            dcol = (0.42, 0.50, 0.72)
        rect(t, cx - CARD_W / 2, cy - hh / 2, cx + CARD_W / 2,
             cy + hh / 2, fill, pen, 3)
        text(t, cx, cy - 16 * scale, str(digit),
             max(10, int(44 * scale)), dcol)
        text(t, 238, cy - 7, str(WEIGHTS[i]), 20, DIM)


def draw_fx(f):
    t = T["fx"]
    t.clear()
    for sf, i in FLIPS:
        age = f - sf
        if 0 <= age < 10:
            cx, cy = card_center(i)
            r = 12 + age * 5.0
            t.penup()
            t.goto(cx, cy - r)
            t.pencolor(lerp(BG, GOLD, 1 - age / 10))
            t.pensize(3)
            t.pendown()
            t.circle(r)
            t.penup()


def draw_readout(f):
    t = T["score"]
    t.clear()
    v = shown_value(f)
    text(t, 0, -462, str(v), 64, GOLD)
    text(t, 0, -392, "in decimal", 15, DIM)
    parts = [str(w) for i, w in enumerate(WEIGHTS)
             if (v >> (7 - i)) & 1]
    line = "= " + " + ".join(parts) if parts else "= 0 - all clear!"
    text(t, 0, -520, line, 20, WHITE)
    s = (f // FPC) % STEPS
    going_up = s <= PEAK
    bob = 3 * math.sin(2 * math.pi * 25 * f / FRAMES)
    ax = -120
    if going_up:
        tri = [(ax, -562 + bob), (ax + 26, -562 + bob),
               (ax + 13, -546 + bob)]
        word = "counting up..."
    else:
        tri = [(ax, -546 + bob), (ax + 26, -546 + bob),
               (ax + 13, -562 + bob)]
        word = "counting down..."
    t.penup()
    t.goto(tri[0])
    t.pencolor(GOLD)
    t.fillcolor(GOLD)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    for p in tri[1:]:
        t.goto(p)
    t.goto(tri[0])
    t.end_fill()
    t.penup()
    text(t, 30, -586, word, 20, WHITE)


def static_art():
    t = T["backdrop"]
    rng = random.Random(SEED + 7)
    for _ in range(38):
        t.penup()
        t.goto(rng.uniform(-340, 340), rng.uniform(-620, 620))
        t.pencolor((0.14, 0.18, 0.32))
        t.fillcolor((0.14, 0.18, 0.32))
        t.write(rng.choice("01"), align="center",
                font=("Arial", rng.randint(18, 34), "bold"))
    t.penup()
    text(t, 0, 600, "BINARY COUNTER", 32, GOLD)
    text(t, 0, 566, "counting in powers of two - up... "
                    "and down!", 16, WHITE)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "fx", "cards", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        draw_fx(f)
        draw_cards(f)
        draw_readout(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
