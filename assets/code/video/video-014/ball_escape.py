# Video-014 LONG - Ball Escape (landscape 1280x720)
# Bright balls bounce elastically inside a big box. A gold wall
# splits the box with ONE magic gap: every ball is tuned so it
# only ever crosses that wall inside the gap, escapes into the
# right lane, bounces there, and slips back in. Speeds are whole
# traversals per run, so frame 1200 equals frame 0: perfect loop.
import math
import random
import time
import turtle

FRAMES, SLEEP = 1200, 0.03
SEED = 2026
BG = (0.04, 0.05, 0.11)
WALL = (0.55, 0.62, 0.92)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
X0, X2 = -610, 330                 # box left/right (full width W)
Y0, Y1 = -250, 255                 # box bottom/top (full height H)
W, H = X2 - X0, Y1 - Y0
X1 = (X0 + X2) // 2                # gold divider wall x
GAP_CY, GAP_HALF = 0, 52           # the one magic gap
BALL_R, TRAIL = 21, 16
N_BALLS = 14
# (a, k): ball crosses the box width a times and its height 2*a*k
# times per loop, so it is exactly back where it started on frame
# 1200 and the loop closes. k only changes the bounce rhythm.
SPEED_TYPES = [(2, 1), (3, 1), (2, 2), (3, 1), (2, 1),
               (2, 2), (3, 1), (2, 1), (3, 1)]
PALETTE = [(1.00, 0.35, 0.35), (0.35, 0.55, 1.00), (0.40, 1.00, 0.55),
           (1.00, 0.80, 0.25), (0.75, 0.45, 1.00), (0.30, 0.90, 0.95),
           (1.00, 0.55, 0.80), (1.00, 1.00, 1.00), (0.65, 1.00, 0.40)]
FRAME = [0]
T = {}


def fold(u, length):
    u = u % (2 * length)
    return u if u < length else 2 * length - u


def make_balls(seed):
    """Unfolded trajectories: x = fold(X0u + vx*f), y likewise."""
    rng = random.Random(seed)
    d1 = X1 - X0                       # = W/2, divider plane offset
    gap_lo_off = (GAP_CY - GAP_HALF) - Y0
    gap_hi_off = (GAP_CY + GAP_HALF) - Y0
    balls = []
    for i in range(N_BALLS):
        a, k = SPEED_TYPES[i % len(SPEED_TYPES)]
        vx = 2 * W * a / FRAMES
        vy = 2 * H * (2 * a * k) / FRAMES
        x0u = rng.uniform(0, 2 * W)
        # first divider crossing time; tune y phase so every
        # crossing happens at the same folded y inside the gap
        f_cross = ((d1 - x0u) % W) / vx
        yc_off = rng.uniform(gap_lo_off + 14, gap_hi_off - 14)
        yc_u = yc_off if rng.random() < 0.5 else 2 * H - yc_off
        y0u = (yc_u - vy * f_cross) % (2 * H)
        balls.append((x0u, y0u, vx, vy, PALETTE[i % len(PALETTE)]))
    return balls


def ball_pos(ball, f):
    x0u, y0u, vx, vy, _c = ball
    return (X0 + fold(x0u + vx * f, W), Y0 + fold(y0u + vy * f, H))


def escape_events(balls):
    """(frame, crossing_y) each time a ball heads right through the gap."""
    d1 = X1 - X0
    events = []
    for ball in balls:
        x0u, _y0u, vx, _vy, _c = ball
        m = math.floor((x0u - d1) / (2 * W)) - 1
        while True:
            f = (d1 + 2 * W * m - x0u) / vx
            if f >= FRAMES:
                break
            if f >= 0:
                events.append((f, ball_pos(ball, f)[1]))
            m += 1
    return sorted(events)


def lane_count(balls, f):
    return sum(1 for b in balls if ball_pos(b, f)[0] > X1)


def text(t, x, y, words, size, colour):
    t.penup()
    t.goto(x, y)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.write(words, align="center", font=("Arial", size, "bold"))
    t.penup()


def line(t, p, q, colour, width):
    t.penup()
    t.goto(p[0], p[1])
    t.pencolor(colour)
    t.pensize(width)
    t.pendown()
    t.goto(q[0], q[1])
    t.penup()


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def step():
    FRAME[0] += 1
    turtle.update()
    time.sleep(SLEEP)


def draw_walls():
    t = T["walls"]
    for p, q in (((X0, Y0), (X2, Y0)), ((X2, Y0), (X2, Y1)),
                 ((X2, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
        line(t, p, q, WALL, 6)
    line(t, (X1, Y0), (X1, GAP_CY - GAP_HALF), GOLD, 9)
    line(t, (X1, GAP_CY + GAP_HALF), (X1, Y1), GOLD, 9)


def draw_balls(f, balls):
    t = T["balls"]
    t.clear()
    for ball in balls:
        col = ball[4]
        for j in range(TRAIL):
            p1 = ball_pos(ball, f - j - 1)
            p2 = ball_pos(ball, f - j)
            tt = (TRAIL - j) / TRAIL * 0.95
            line(t, p1, p2, lerp(BG, col, tt), max(2, int(BALL_R * tt * 1.35)))
        x, y = ball_pos(ball, f)
        t.penup()
        t.goto(x, y)
        t.dot(BALL_R * 2, col)
        t.dot(BALL_R, WHITE)
    t.penup()


def draw_fx(f, events):
    t = T["fx"]
    t.clear()
    pulse = 7 + 3 * math.sin(math.tau * 4 * f / FRAMES)
    for gy in (GAP_CY - GAP_HALF, GAP_CY + GAP_HALF):
        t.penup()
        t.goto(X1, gy)
        t.dot(int(pulse * 2), GOLD)
    t.penup()
    for ef, ey in events:
        age = f - ef
        if 0 <= age < 30:
            base = lerp(BG, GOLD, 1 - age / 30)
            for dr, ww, ring_col in ((0, 3, base),
                                     (-9, 2, lerp(BG, WHITE,
                                                  min(1.0, (1 - age / 30) * 1.2))),
                                     (-18, 2, lerp(BG, GOLD,
                                                  0.7 * (1 - age / 30)))):
                r = 6 + age * 3.6 + dr
                if r <= 1:
                    continue
                t.penup()
                t.goto(X1, ey - r)
                t.pencolor(ring_col)
                t.pensize(ww)
                t.pendown()
                t.circle(r)
                t.penup()


def counter(f, balls):
    t = T["score"]
    t.clear()
    lane = lane_count(balls, f)
    text(t, 505, -58, "in the box: %d" % (N_BALLS - lane), 22, GOLD)
    text(t, 505, -108, "in escape lane: %d" % lane, 22, WHITE)


def static_art():
    draw_walls()
    b = T["header"]
    b.penup()
    b.goto(385, -285)
    b.pencolor((0.45, 0.55, 0.85))
    b.pensize(3)
    b.pendown()
    b.goto(625, -285)
    b.goto(625, 95)
    b.goto(385, 95)
    b.goto(385, -285)
    b.penup()
    text(b, 505, 48, "SCOREBOARD", 24, GOLD)
    text(b, 505, -190, "gold wall: 1 magic gap", 16, WHITE)
    text(b, 505, -222, "slip out... and back in", 16, WHITE)
    text(b, -140, 312, "BALL ESCAPE", 40, GOLD)
    text(b, -140, 282, "through the one magic gap", 18,
         (0.82, 0.88, 1.00))


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("walls", "balls", "fx", "header", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    balls = make_balls(SEED)
    events = escape_events(balls)
    for f in range(FRAMES):
        if f % 15 == 0:
            counter(f, balls)
        draw_balls(f, balls)
        draw_fx(f, events)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
