# Video-023 SHORT - Sorting Race (portrait 720x1280)
# ~27 seconds. Four sorting algorithms race on one shuffled
# deck of 26 bars; whoever needs the fewest operations wins.
# Restart loop: the bars fade out after the hold and fade back
# in on the fresh shuffle, so the restart is a dissolve, not a cut.
# Revision #2: per-algorithm lane hues, swap-flash rings,
# bigger brighter bars, finishing colour sweep per lane.
import colorsys
import math
import random
import time
import turtle

FRAMES, SLEEP = 600, 0.045
SEED = 2026
N = 26
INTRO = 50
FPE = 1
FADE_IN, FADE_OUT = 16, 30
BG = (0.05, 0.06, 0.14)
GOLD = (1.00, 0.80, 0.30)
WHITE = (1.00, 1.00, 1.00)
GREEN = (0.35, 1.00, 0.55)
DIM = (0.55, 0.62, 0.82)
CMP_COL = (1.00, 0.85, 0.25)
SWAP_COL = (1.00, 0.92, 0.70)
WAVE_COL = (1.00, 0.95, 0.55)
BAR_X0, BAR_X1 = -330, 330
PITCH = (BAR_X1 - BAR_X0) / N
BAR_W = 22
BASE_H = 18
MAX_H = 118
LANE_HUES = [0.02, 0.52, 0.72, 0.12]   # per-algorithm identity (Rev #2)
FLASH_FRAMES = 10                     # swap-flash lifetime
SWEEP_FRAMES = 75                     # finishing sweep duration
LANE_CENTRES = [420, 175, -70, -315]
NAMES = ["BUBBLE", "SELECTION", "INSERTION", "QUICK"]
FRAME = [0]
T = {}
RNG = random.Random(SEED)
SHUFFLE = list(range(1, N + 1))
RNG.shuffle(SHUFFLE)


def fade_at(f):
    # dissolve in at the start and out at the end: the restart is a
    # 30-frame fade instead of a hard cut from sorted bars to a new deck
    fin = min(1.0, f / float(FADE_IN))
    fout = min(1.0, (FRAMES - 1 - f) / float(FADE_OUT))
    return min(fin, fout)


def dimc(col, k):
    return (BG[0] + (col[0] - BG[0]) * k,
            BG[1] + (col[1] - BG[1]) * k,
            BG[2] + (col[2] - BG[2]) * k)


def trace_bubble(deck):
    a = list(deck)
    ev = []
    n = len(a)
    for p in range(n):
        swapped = False
        for j in range(n - 1 - p):
            ev.append(("cmp", j, j + 1))
            if a[j] > a[j + 1]:
                ev.append(("swap", j, j + 1))
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return ev


def trace_selection(deck):
    a = list(deck)
    ev = []
    n = len(a)
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            ev.append(("cmp", m, j))
            if a[j] < a[m]:
                m = j
        if m != i:
            ev.append(("swap", i, m))
            a[i], a[m] = a[m], a[i]
    return ev


def trace_insertion(deck):
    a = list(deck)
    ev = []
    n = len(a)
    for i in range(1, n):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            ev.append(("cmp", j, i))
            ev.append(("set", j + 1, a[j]))
            a[j + 1] = a[j]
            j -= 1
        ev.append(("set", j + 1, key))
        a[j + 1] = key
    return ev


def trace_quick(deck):
    a = list(deck)
    ev = []

    def qs(lo, hi):
        if lo >= hi:
            return
        pivot = a[hi]
        i = lo - 1
        for j in range(lo, hi):
            ev.append(("cmp", j, hi))
            if a[j] <= pivot:
                i += 1
                if i != j:
                    ev.append(("swap", i, j))
                    a[i], a[j] = a[j], a[i]
        if i + 1 != hi:
            ev.append(("swap", i + 1, hi))
            a[i + 1], a[hi] = a[hi], a[i + 1]
        qs(lo, i)
        qs(i + 2, hi)

    qs(0, len(a) - 1)
    return ev


BUILDERS = [trace_bubble, trace_selection, trace_insertion, trace_quick]
TRACES = [build(SHUFFLE) for build in BUILDERS]
FINISH_FRAME = [INTRO + len(tr) * FPE for tr in TRACES]
WINNER = min(range(4), key=lambda i: FINISH_FRAME[i])
ORDER = sorted(range(4), key=lambda i: FINISH_FRAME[i])
LANES = []
for i in range(4):
    LANES.append({"tex": TRACES[i], "arr": list(SHUFFLE),
                  "ptr": 0, "cur": None, "flash": None})


def apply_event(arr, ev):
    kind, i, j = ev
    if kind == "swap":
        arr[i], arr[j] = arr[j], arr[i]
    elif kind == "set":
        arr[i] = j


def lane_colour(li, v):
    """Revision #2: each algorithm has its own bright hue;
    bar value shows as brightness within the lane (taller =
    brighter), so lanes read instantly and the sorted result
    still shows as a brightness staircase."""
    val = 0.40 + 0.60 * (v - 1) / max(1, N - 1)
    return colorsys.hsv_to_rgb(LANE_HUES[li], 0.85, val)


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


def draw_lane(li, f):
    cy = LANE_CENTRES[li]
    base = cy - 52
    lane = LANES[li]
    t = T["lane%d" % li]
    t.clear()
    k = fade_at(f)
    cur = lane["cur"]
    cmp_idx = set()
    if cur is not None and cur[0] == "cmp":
        cmp_idx = {cur[1], cur[2]}
    # finishing colour sweep (Revision #2): a bright wave runs
    # left-to-right over the sorted bars when the lane finishes;
    # bars behind the wavefront settle vivid green
    fin = FINISH_FRAME[li]
    sweeping = f >= fin
    wf = -1.0
    if sweeping:
        wf = min(1.0, (f - fin) / SWEEP_FRAMES) * N
    # swap flash state (Revision #2)
    fl = lane["flash"]
    fl_age = (f - fl[0]) if fl else 9999
    fl_on = fl is not None and fl_age < FLASH_FRAMES
    for i, v in enumerate(lane["arr"]):
        grow = min(1.0, max(0.0, (f - i * 0.8) / 10.0))
        h = (BASE_H + (MAX_H - BASE_H) * (v - 1) / (N - 1)) * grow
        x0 = BAR_X0 + i * PITCH + (PITCH - BAR_W) / 2
        if sweeping and f - fin >= SWEEP_FRAMES:
            col = GREEN
        elif sweeping and i < wf:
            col = lerp(WAVE_COL, GREEN, min(1.0, (wf - i) / 3.0))
        elif sweeping and abs(i + 0.5 - wf) < 1.1:
            col = WAVE_COL
        elif fl_on and i in (fl[1], fl[2]):
            t01 = fl_age / FLASH_FRAMES
            col = lerp(WHITE, lane_colour(li, v), t01 * t01)
        elif i in cmp_idx:
            col = CMP_COL
        else:
            col = lane_colour(li, v)
        rect(t, x0, base, x0 + BAR_W, base + h, dimc(col, k))
        if i in cmp_idx and not sweeping:
            rect(t, x0, base + h - 4, x0 + BAR_W, base + h, dimc(WHITE, k))
        # swap flash ring bursting over the bar top
        if fl_on and i in (fl[1], fl[2]):
            rr = 6 + fl_age * 2.0
            ccx = x0 + BAR_W / 2
            t.penup()
            t.goto(ccx, base + h + 6 - rr)
            t.pencolor(dimc(lerp(WAVE_COL, BG, fl_age / FLASH_FRAMES), k))
            t.pensize(3)
            t.pendown()
            t.circle(rr)
            t.penup()
    total = len(lane["tex"])
    frac = lane["ptr"] / total if total else 1.0
    rect(t, BAR_X0, base - 18, BAR_X1, base - 10, dimc((0.16, 0.19, 0.34), k))
    rect(t, BAR_X0, base - 18, BAR_X0 + (BAR_X1 - BAR_X0) * frac,
         base - 10, dimc(GOLD, k))


def advance_lanes(f):
    if f < INTRO:
        return
    target_all = (f - INTRO) // FPE
    for lane in LANES:
        tex = lane["tex"]
        target = min(len(tex), target_all)
        lane["cur"] = None
        while lane["ptr"] < target:
            ev = tex[lane["ptr"]]
            apply_event(lane["arr"], ev)
            lane["cur"] = ev
            if ev[0] == "swap":
                lane["flash"] = (f, ev[1], ev[2])
            elif ev[0] == "set":
                lane["flash"] = (f, ev[1], ev[1])
            lane["ptr"] += 1


def draw_labels(f):
    t = T["score"]
    t.clear()
    k = fade_at(f)
    for li in range(4):
        cy = LANE_CENTRES[li]
        lane = LANES[li]
        done = lane["ptr"] >= len(lane["tex"]) and f >= INTRO
        name_col = GREEN if done else lane_colour(li, N)
        text(t, -200, cy + 72, NAMES[li], 20, dimc(name_col, k))
        if f < INTRO:
            text(t, 205, cy + 72, "ready...", 15, dimc(DIM, k))
        elif done:
            text(t, 205, cy + 72, "%d ops \u2713" % len(lane["tex"]),
                 15, dimc(GREEN, k))
        else:
            text(t, 205, cy + 72, "%d/%d" % (lane["ptr"],
                 len(lane["tex"])), 15, dimc(DIM, k))
        if done:
            flag_wave(t, 302, cy + 84, f, k)
    if f >= FINISH_FRAME[WINNER]:
        text(t, 0, -432, "\u2605 FIRST TO FINISH: %s SORT \u2605" % NAMES[WINNER],
             22, dimc(GOLD, k))
        rest = "  \u00b7  ".join("%s %d" % (NAMES[i], len(TRACES[i]))
                            for i in ORDER[1:])
        text(t, 0, -468, "then: " + rest, 14, dimc(DIM, k))
    elif f >= INTRO:
        text(t, 0, -446, "racing...", 19, dimc(DIM, k))


def flag_wave(t, x, y, f, k):
    for r in range(3):
        for c in range(4):
            if (r + c) % 2 == 0:
                off = math.sin(f * 0.30 + c * 1.1) * 2.2
                rect(t, x + c * 7, y + r * 7 + off,
                     x + c * 7 + 7, y + r * 7 + 7 + off, dimc(WHITE, k))


def draw_winner_fx(f):
    t = T["fx"]
    t.clear()
    wf = FINISH_FRAME[WINNER]
    if f < wf:
        return
    k = fade_at(f)
    cy = LANE_CENTRES[WINNER]
    age = (f - wf) % 40
    r = 8 + age * 0.45
    t.penup()
    t.goto(316, cy + 94 - r)
    t.pencolor(dimc(lerp(BG, GOLD, 1 - age / 40), k))
    t.pensize(3)
    t.pendown()
    t.circle(r)
    t.penup()


def static_art():
    t = T["backdrop"]
    text(t, 0, 598, "SORTING RACE", 32, GOLD)
    text(t, 0, 562, "four algorithms, one shuffled deck - "
                    "who finishes first?", 15, (0.82, 0.88, 1.00))
    for li, cy in enumerate(LANE_CENTRES):
        t.penup()
        t.goto(-350, cy + 98)
        t.pencolor(lerp(BG, colorsys.hsv_to_rgb(
            LANE_HUES[li], 0.85, 1.0), 0.35))
        t.pensize(2)
        t.pendown()
        t.goto(350, cy + 98)
        t.penup()
    rect(t, -335, -556, -317, -538, CMP_COL)
    text(t, -269, -554, "comparing", 13, DIM)
    rect(t, -150, -556, -132, -538, SWAP_COL)
    text(t, -44, -554, "swapping / moving", 13, DIM)
    rect(t, 170, -556, 188, -538, GREEN)
    text(t, 226, -554, "finished", 13, DIM)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(720, 1280)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("backdrop", "fx", "score") + tuple(
            "lane%d" % i for i in range(4)):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_art()
    for f in range(FRAMES):
        advance_lanes(f)
        for li in range(4):
            draw_lane(li, f)
        draw_winner_fx(f)
        draw_labels(f)
        step()
    turtle.done()


if __name__ == "__main__":
    main()
