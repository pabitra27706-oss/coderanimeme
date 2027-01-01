# Video-040 LONG - Fireflies (landscape 1280x720)
# A summer night alive with light: seeded fireflies wander
# on smooth analytic paths (sums of whole-cycle sines),
# pulse their glow on whole-cycle flashes and leave fading
# trails. Stars twinkle, a crescent moon hangs over layered
# meadow hills, and every motion completes a whole number
# of cycles per run, so frame 1200 is exactly frame 0.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
SCREEN_W, SCREEN_H = 1280, 720
N_FLY = 26
N_STAR = 46
MOON = (480, 240, 38)
GLOWS = [(0.85, 1.00, 0.45), (1.00, 0.85, 0.40), (0.55, 1.00, 0.80)]
MOON_GLOW = [(1.9, (0.10, 0.12, 0.20)), (1.5, (0.13, 0.15, 0.24)),
             (1.22, (0.17, 0.19, 0.28))]
HALO_STEPS = [(13.0, 20.0, 0.14, 0.34), (9.0, 15.0, 0.28, 0.50),
              (5.0, 8.0, 0.48, 0.46)]
GRASS_COLS = [(0.05, 0.12, 0.07), (0.07, 0.16, 0.09)]
GRASS_N = 90
BG = (0.03, 0.05, 0.12)
SKY_TOP = (0.04, 0.06, 0.17)
SKY_BOT = (0.05, 0.16, 0.14)
SKY_MID = (0.045, 0.11, 0.155)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
DIM = (0.55, 0.62, 0.82)
FRAME = [0]
T = {}
FLIES = []
STARS = []
GRASS = []


def make_flies():
    rnd = random.Random(SEED)
    for _ in range(N_FLY):
        FLIES.append(dict(
            bx=rnd.uniform(-470, 470), by=rnd.uniform(-250, 120),
            ax=rnd.uniform(35, 80), ay=rnd.uniform(25, 55),
            wx=rnd.randint(1, 3), wy=rnd.randint(1, 3),
            px=rnd.uniform(0, 6.2832), py=rnd.uniform(0, 6.2832),
            dx=rnd.uniform(20, 50), dy=rnd.uniform(15, 40),
            wdx=1, wdy=rnd.randint(1, 2),
            pdx=rnd.uniform(0, 6.2832), pdy=rnd.uniform(0, 6.2832),
            k=rnd.randint(3, 8), phi=rnd.uniform(0, 6.2832),
            hue=rnd.randrange(3)))


def make_stars():
    rnd = random.Random(SEED + 7)
    for _ in range(N_STAR):
        STARS.append((rnd.uniform(-SCREEN_W / 2 + 20, SCREEN_W / 2 - 20),
                      rnd.uniform(70, SCREEN_H / 2 - 24),
                      rnd.uniform(1.6, 2.8), rnd.randint(2, 5),
                      rnd.uniform(0, 6.2832)))


def make_grass():
    rnd = random.Random(SEED + 21)
    for _ in range(GRASS_N):
        x = rnd.uniform(-SCREEN_W / 2 + 16, SCREEN_W / 2 - 16)
        GRASS.append(dict(
            x=x, by=ridge_y(x, 1) - rnd.uniform(0, 8),
            h=rnd.uniform(26, 54), w=rnd.uniform(2.2, 3.4),
            lean=rnd.uniform(-6, 6), amp=rnd.uniform(5, 10),
            cyc=rnd.randint(2, 4), ph=rnd.uniform(0, 6.2832),
            ci=rnd.randrange(2)))


def blade_tip(bl, f):
    u = 2 * math.pi * bl["cyc"] * f / FRAMES
    return (bl["x"] + bl["lean"] + bl["amp"] * math.sin(u + bl["ph"]),
            bl["by"] + bl["h"])


def pos(fl, f):
    u = 2 * math.pi * f / FRAMES
    x = (fl["bx"] + fl["ax"] * math.sin(u * fl["wx"] + fl["px"])
         + fl["dx"] * math.sin(u * fl["wdx"] + fl["pdx"]))
    y = (fl["by"] + fl["ay"] * math.sin(u * fl["wy"] + fl["py"])
         + fl["dy"] * math.sin(u * fl["wdy"] + fl["pdy"]))
    return (x, y)


def pulse(fl, f):
    u = 2 * math.pi * f / FRAMES
    s = 0.5 + 0.5 * math.sin(u * fl["k"] + fl["phi"])
    return s ** 1.4


def star_alpha(st, f):
    u = 2 * math.pi * f / FRAMES
    s = 0.5 + 0.5 * math.sin(u * st[3] + st[4])
    return 0.25 + 0.75 * s * s


def mix(a, b, t):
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


def poly(t, pts, col, width=1):
    t.penup()
    t.goto(pts[0][0], pts[0][1])
    t.pencolor(col)
    t.fillcolor(col)
    t.pensize(width)
    t.begin_fill()
    for p in pts[1:]:
        t.pendown()
        t.goto(p[0], p[1])
    t.end_fill()
    t.penup()


def disc(t, cx, cy, r, col, segs=24):
    pts = [(cx + r * math.cos(2 * math.pi * k / segs),
            cy + r * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    poly(t, pts, col)


def ridge_y(x, layer):
    if layer == 0:
        return (-SCREEN_H / 2 + 165 + 38 * math.sin(x * 0.008 + 1.7)
                + 18 * math.sin(x * 0.021 + 0.4))
    return (-SCREEN_H / 2 + 105 + 30 * math.sin(x * 0.010 + 4.2)
            + 14 * math.sin(x * 0.026 + 2.0))


def draw_backdrop():
    t = T["backdrop"]
    # night sky gradient bands
    bands = 24
    span = SCREEN_H
    for i in range(bands):
        y0 = SCREEN_H / 2 - span * i / bands
        y1 = SCREEN_H / 2 - span * (i + 1) / bands
        poly(t, [(-SCREEN_W / 2, y1), (SCREEN_W / 2, y1),
                 (SCREEN_W / 2, y0), (-SCREEN_W / 2, y0)],
             mix(SKY_TOP, SKY_BOT, i / (bands - 1)))
    # crescent moon with a soft stepped glow halo
    mx, my, mr = MOON
    for rel, gc in MOON_GLOW:
        disc(t, mx, my, mr * rel, gc)
    disc(t, mx, my, mr, (0.92, 0.94, 0.88))
    disc(t, mx + mr * 0.45, my + mr * 0.28, mr * 0.82,
         mix(SKY_TOP, SKY_BOT, (SCREEN_H / 2 - my) / SCREEN_H))
    # layered meadow hills
    for layer, col in ((0, (0.045, 0.11, 0.09)), (1, (0.03, 0.075, 0.06))):
        pts = []
        x = -SCREEN_W / 2
        while x <= SCREEN_W / 2:
            pts.append((x, ridge_y(x, layer)))
            x += 16
        pts.append((SCREEN_W / 2, -SCREEN_H / 2))
        pts.append((-SCREEN_W / 2, -SCREEN_H / 2))
        poly(t, pts, col)
    # tiny meadow flowers on the front hill
    rnd = random.Random(SEED + 13)
    for _ in range(26):
        x = rnd.uniform(-SCREEN_W / 2 + 30, SCREEN_W / 2 - 30)
        y = ridge_y(x, 1) - rnd.uniform(4, 26)
        disc(t, x, y, rnd.uniform(1.8, 3.0),
             mix(BG, (1.0, 0.75, 0.80), rnd.uniform(0.25, 0.55)), segs=10)


def draw_flies(f):
    t = T["flies"]
    t.clear()
    # swaying grass blades along the front hill (behind the flies)
    for bl in GRASS:
        tx, ty = blade_tip(bl, f)
        poly(t, [(bl["x"] - bl["w"], bl["by"]), (bl["x"] + bl["w"], bl["by"]),
                 (tx, ty)], GRASS_COLS[bl["ci"]])
    for st in STARS:
        disc(t, st[0], st[1], st[2], mix(BG, WHITE, star_alpha(st, f) * 0.85),
             segs=8)
    for fl in FLIES:
        glow_col = GLOWS[fl["hue"]]
        for j in range(6, 0, -1):
            pf = f - j * 5
            px, py = pos(fl, pf)
            g = pulse(fl, pf) * (1 - j / 8)
            disc(t, px, py, 6.0 * (0.45 + 0.65 * g),
                 mix(SKY_MID, glow_col, 0.22 + 0.63 * g), segs=10)
        x, y = pos(fl, f)
        g = pulse(fl, f)
        for (r0, rg, t0, tg) in HALO_STEPS:
            disc(t, x, y, r0 + rg * g, mix(SKY_MID, glow_col, t0 + tg * g))
        disc(t, x, y, 3 + 2.8 * g,
             mix(SKY_MID, glow_col, min(1.0, 0.78 + 0.22 * g)))
        if g > 0.55:
            disc(t, x, y, 2.2, WHITE, segs=10)


def draw_hud():
    t = T["hud"]
    text(t, -440, 305, "FIREFLIES", 30, GOLD)
    text(t, -440, 272, "a summer night, alive with light", 15, WHITE)
    text(t, -440, 238, "26 fireflies \u00b7 swaying grass \u00b7 pulsing glow", 13, DIM)
    # pinned to the very bottom of the canvas: the lowest firefly halo
    # reaches y = -317.7, and this line now sits at -350 (top edge -336)
    # so the flock can never fly through the caption
    text(t, 0, -350, "every wander, flash and twinkle loops seamlessly",
         12, DIM)


def main():
    make_flies()
    make_stars()
    make_grass()
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "flies", "hud"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    draw_backdrop()
    draw_hud()
    for f in range(FRAMES):
        draw_flies(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
