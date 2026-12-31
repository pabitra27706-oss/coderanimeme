# Video-011 LONG - A* vs Dijkstra Maze Race (landscape 1280x720)
# Same maze, two racers. Dijkstra checks cells in every direction;
# A* guesses toward the goal, so it explores far fewer cells.
# Both find the SAME shortest path - A* just searches smarter.
# Fixed seeds: the mazes and races are identical on every run.
import heapq
import math
import random
import time
import turtle

COLS, ROWS, CELL = 21, 13, 40
LEFT, TOP = -620, 270            # maze top-left corner (turtle coords)
SEEDS = (11, 23)                 # two races, two mazes
BRAID = 0.25                     # extra openings knocked in the walls
EXP_SUB = 3                      # frames per explored cell
BURST_FRAMES, WIPE_FRAMES = 130, 36
SLEEP = 0.03                     # pause per frame while recording
BG = (0.05, 0.06, 0.15)
CELL_BG, WALL = (0.11, 0.15, 0.27), (0.96, 0.97, 1.00)
START_COL, GOAL_COL = (0.25, 0.95, 0.35), (1.00, 0.80, 0.10)
DIJ_COL, DIJ_PATH = (0.92, 0.42, 0.08), (1.00, 0.58, 0.12)
ASTAR_COL, ASTAR_PATH = (0.06, 0.68, 0.78), (0.20, 1.00, 0.65)
WHITE, PANEL_LINE = (1.00, 1.00, 1.00), (0.45, 0.55, 0.85)
PART_COLS = [ASTAR_PATH, GOAL_COL, (1.00, 0.45, 0.75),
             (0.45, 0.80, 1.00), WHITE]
START, GOAL = (0, 0), (COLS - 1, ROWS - 1)
MAZE_W, MAZE_H = COLS * CELL, ROWS * CELL
FRAME = [0]                      # animation frame counter
T = {}                           # turtles, created in main()


def gen_maze(seed):
    """Randomised-DFS perfect maze, then knock out extra openings."""
    rng = random.Random(seed)
    adj = {(c, r): set() for c in range(COLS) for r in range(ROWS)}
    visited, stack = {START}, [START]
    while stack:
        c, r = stack[-1]
        opts = [(c + dc, r + dr) for dc, dr in
                ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= c + dc < COLS and 0 <= r + dr < ROWS
                and (c + dc, r + dr) not in visited]
        if not opts:
            stack.pop()
            continue
        nxt = rng.choice(opts)
        adj[(c, r)].add(nxt)
        adj[nxt].add((c, r))
        visited.add(nxt)
        stack.append(nxt)
    braid = random.Random(seed * 7919 + 13)
    for c in range(COLS):
        for r in range(ROWS):
            for dc, dr in ((1, 0), (0, 1)):
                nb = (c + dc, r + dr)
                if (nb[0] < COLS and nb[1] < ROWS
                        and nb not in adj[(c, r)]
                        and braid.random() < BRAID):
                    adj[(c, r)].add(nb)
                    adj[nb].add((c, r))
    return adj


def solve(adj, use_astar):
    """Return (exploration order, shortest path) for one racer."""
    def guess(cell):             # A* leans toward the goal, Dijkstra doesn't
        return (abs(cell[0] - GOAL[0]) + abs(cell[1] - GOAL[1])
                if use_astar else 0)
    dist, prev, order, seen = {START: 0}, {}, [], set()
    counter = 0
    heap = [(guess(START), 0, counter, START)]
    while heap:
        _f, g, _n, cell = heapq.heappop(heap)
        if cell in seen:
            continue
        seen.add(cell)
        order.append(cell)
        if cell == GOAL:
            break
        for nb in sorted(adj[cell]):
            ng = g + 1
            if nb not in dist or ng < dist[nb]:
                dist[nb] = ng
                prev[nb] = cell
                counter += 1
                heapq.heappush(heap, (ng + guess(nb), ng, counter, nb))
    path, cell = [], GOAL
    while cell != START:
        path.append(cell)
        cell = prev[cell]
    path.append(START)
    return order, path[::-1]


def centre(cell):
    c, r = cell
    return (LEFT + (c + 0.5) * CELL, TOP - (r + 0.5) * CELL)


def fill_rect(t, x0, y0, x1, y1, colour):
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


def fill_cell(t, cell, colour, inset=3):
    c, r = cell
    fill_rect(t, LEFT + c * CELL + inset, TOP - (r + 1) * CELL + inset,
              LEFT + (c + 1) * CELL - inset, TOP - r * CELL - inset, colour)


def line(t, p, q, colour, width):
    t.penup()
    t.goto(p[0], p[1])
    t.pencolor(colour)
    t.pensize(width)
    t.pendown()
    t.goto(q[0], q[1])
    t.penup()


def star(t, cx, cy, radius, colour):
    t.penup()
    t.goto(cx, cy - radius)
    t.pencolor(colour)
    t.fillcolor(colour)
    t.pensize(1)
    t.pendown()
    t.begin_fill()
    for i in range(1, 21):
        ang = math.radians(-90 + i * 18)
        rr = radius if i % 2 == 0 else radius * 0.45
        t.goto(cx + rr * math.cos(ang), cy + rr * math.sin(ang))
    t.end_fill()
    t.penup()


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


def pulse():
    """White goal star + breathing ring. Moves every single frame."""
    t = T["goal"]
    t.clear()
    gx, gy = centre(GOAL)
    f = FRAME[0]
    r = 16 + 4 * math.sin(f * 0.22)
    t.penup()
    t.goto(gx, gy - r)               # circle() centres left of heading
    t.pencolor(WHITE)
    t.pensize(3)
    t.pendown()
    t.circle(r)
    t.penup()
    star(t, gx, gy, 10 + 2 * math.sin(f * 0.22 + 1), WHITE)


def runner(key, x, y, colour):
    t = T[key]
    t.clear()
    t.penup()
    t.goto(x, y)
    t.dot(24, colour)
    t.dot(10, WHITE)
    t.penup()


def each_frame(dpos, apos):
    runner("dij_run", dpos[0], dpos[1], DIJ_PATH)
    runner("astar_run", apos[0], apos[1], ASTAR_PATH)
    pulse()
    step()


def wall_segments(adj):
    segs = []
    for r in range(ROWS):
        for c in range(COLS):
            x0, x1 = LEFT + c * CELL, LEFT + (c + 1) * CELL
            yt, yb = TOP - r * CELL, TOP - (r + 1) * CELL
            if (c, r - 1) not in adj[(c, r)]:
                segs.append(((x0, yt), (x1, yt)))
            if (c - 1, r) not in adj[(c, r)]:
                segs.append(((x0, yt), (x0, yb)))
            if c == COLS - 1:
                segs.append(((x1, yt), (x1, yb)))
            if r == ROWS - 1:
                segs.append(((x0, yb), (x1, yb)))
    return segs


def draw_walls(adj, upto):
    T["wall"].clear()
    for p, q in wall_segments(adj)[:upto]:
        line(T["wall"], p, q, WALL, 4)


def setup_board(adj, full_walls):
    """Fresh maze: empty cells, START/GOAL flags, then walls."""
    for key in ("wall", "dij", "astar", "pathd", "patha",
                "dij_run", "astar_run", "burst"):
        T[key].clear()
    board = T["board"]
    board.clear()
    for r in range(ROWS):
        for c in range(COLS):
            fill_cell(board, (c, r), CELL_BG, 1)
    fill_cell(board, START, START_COL, 3)
    fill_cell(board, GOAL, GOAL_COL, 3)
    if full_walls:
        draw_walls(adj, len(wall_segments(adj)))


def scoreboard(dc, ac, dtotal, atotal, status, wins, status_size=22,
               show_saved=False):
    t = T["score"]
    t.clear()
    text(t, 435, 185, "A* explored: %d" % ac, 23, ASTAR_PATH)
    text(t, 435, 140, "Dijkstra explored: %d" % dc, 23, DIJ_PATH)
    if status:
        text(t, 435, 55, status, status_size, WHITE)
    text(t, 435, -25, "Race wins:  A* %d - %d Dijkstra" % wins,
         19, (0.85, 0.88, 1.00))
    if show_saved:
        text(t, 435, -95, "A* searched %d fewer cells" % (dtotal - atotal),
             18, ASTAR_PATH)
        text(t, 435, -138, "Same shortest path!", 18, GOAL_COL)
    else:
        text(t, 435, -95, "Orange checks every way", 17, DIJ_PATH)
        text(t, 435, -138, "Cyan guesses to the goal", 17, ASTAR_PATH)


def static_panel():
    t = T["panel"]
    fill_rect(t, 252, -252, 618, 272, (0.08, 0.10, 0.21))
    t.penup()
    t.goto(252, -252)
    t.pencolor(PANEL_LINE)
    t.pensize(3)
    t.pendown()
    t.goto(618, -252)
    t.goto(618, 272)
    t.goto(252, 272)
    t.goto(252, -252)
    t.penup()
    text(t, 435, 232, "SCOREBOARD", 27, WHITE)
    text(T["header"], -200, 318, "A* vs DIJKSTRA", 42, GOAL_COL)
    text(T["header"], -200, 288, "MAZE RACE - who reaches the goal first?",
         19, (0.82, 0.86, 1.00))


def make_particles(cx, cy, count, seed, spread=7.0):
    rng = random.Random(seed)
    parts = []
    for _ in range(count):
        ang = rng.uniform(0, 2 * math.pi)
        sp = rng.uniform(2.0, spread)
        parts.append([cx, cy, math.cos(ang) * sp,
                      math.sin(ang) * sp + rng.uniform(1.0, 4.0),
                      rng.choice(PART_COLS), rng.randint(5, 10), 0])
    return parts


def move_particles(parts):
    alive = []
    for p in parts:
        p[2] *= 0.985
        p[3] = p[3] * 0.99 - 0.15
        p[0] += p[2]
        p[1] += p[3]
        p[6] += 1
        if p[1] > TOP - MAZE_H - 4 and p[0] < LEFT + MAZE_W + 24 \
                and p[6] < 110:
            alive.append(p)
    return alive


def draw_burst_t(gxy, parts, progress, frame_no):
    """Progressing celebration: growing rings + falling confetti."""
    t = T["burst"]
    t.clear()
    for p in parts:
        t.penup()
        t.goto(p[0], p[1])
        t.dot(p[5], p[4])
    t.penup()
    for shrink, grow, col in ((0.0, 1.0, GOAL_COL), (0.35, 0.6, ASTAR_PATH)):
        prog = max(0.0, (progress - shrink) / (1.0 - shrink)) * grow
        r = prog * 110
        if r > 4:
            t.penup()
            t.goto(gxy[0], gxy[1] - r)
            t.pencolor(col)
            t.pensize(max(2, int(4 * (1 - prog) + 1)))
            t.pendown()
            t.circle(r)
            t.penup()
    for k in range(8):                    # sparkles orbit the goal
        ang = frame_no * 0.06 + k * math.pi / 4
        rr = 40 + 8 * math.sin(frame_no * 0.2 + k)
        t.penup()
        t.goto(gxy[0] + rr * math.cos(ang), gxy[1] + rr * math.sin(ang))
        t.dot(7, GOAL_COL)
    t.penup()


def run_race(adj, wins):
    dij_order, dij_path = solve(adj, False)
    astar_order, astar_path = solve(adj, True)
    save = len(dij_order) - len(astar_order)
    gx, gy = centre(GOAL)
    dt, at = len(dij_order), len(astar_order)
    scoreboard(0, 0, dt, at, "Racing...", wins)
    # Phase 1: both fronts race cell by cell. A* reaches the goal
    # first, then waits (pulsing) while Dijkstra finishes checking.
    sc = centre(START)
    prev_d = (sc[0] - 9, sc[1] - 9)
    prev_a = (sc[0] + 9, sc[1] + 9)
    for tick in range(max(dt, at)):
        if tick < dt:
            fill_cell(T["dij"], dij_order[tick], DIJ_COL, 4)
            nc = centre(dij_order[tick])
            new_d = (nc[0] - 9, nc[1] - 9)
        else:
            new_d = prev_d
        if tick < at:
            fill_cell(T["astar"], astar_order[tick], ASTAR_COL, 8)
            nc = centre(astar_order[tick])
            new_a = (nc[0] + 9, nc[1] + 9)
        else:
            new_a = prev_a
        if at - 1 <= tick < dt - 1:
            status = "A* AT THE GOAL!"
        elif tick == dt - 1:
            status = "Dijkstra arrives..."
        else:
            status = "Racing..."
        for sub in range(EXP_SUB):
            f = (sub + 1) / EXP_SUB
            dp = (prev_d[0] + (new_d[0] - prev_d[0]) * f,
                  prev_d[1] + (new_d[1] - prev_d[1]) * f)
            ap = (prev_a[0] + (new_a[0] - prev_a[0]) * f,
                  prev_a[1] + (new_a[1] - prev_a[1]) * f)
            if sub == 0:
                scoreboard(min(tick + 1, dt), min(tick + 1, at),
                           dt, at, status, wins)
            each_frame(dp, ap)
        prev_d, prev_a = new_d, new_a
    dpos, apos = prev_d, prev_a
    # Phase 2: Dijkstra traces its equal shortest path, quietly.
    for i in range(1, len(dij_path)):
        line(T["pathd"], centre(dij_path[i - 1]), centre(dij_path[i]),
             DIJ_PATH, 6)
        dp = centre(dij_path[i])
        each_frame((dp[0] - 9, dp[1] - 9), apos)
    scoreboard(dt, at, dt, at, "A* wins by %d cells!" % save, wins)
    # Phase 3: the A* winning-path sprint, paced late, cell by cell.
    for i in range(1, len(astar_path)):
        p0, p1 = centre(astar_path[i - 1]), centre(astar_path[i])
        prev_tip = p0
        for sub in range(3):
            f = (sub + 1) / 3
            tip = (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)
            line(T["patha"], prev_tip, tip, ASTAR_PATH, 9)
            prev_tip = tip
            each_frame(dpos, (tip[0] + 9, tip[1] + 9))
    wins = (wins[0] + 1, wins[1])
    scoreboard(dt, at, dt, at, "A* WINS!", wins, 34, show_saved=True)
    # Phase 4: winner burst in three waves - motion to the last frame.
    parts = make_particles(gx, gy, 70, 4000 + save)
    for i in range(BURST_FRAMES):
        if i == 42:
            parts += make_particles(gx, gy, 60, 5000 + save, 8.5)
        if i == 82:
            parts += make_particles(gx, gy, 45, 6000 + save, 6.0)
        if i == 30:
            scoreboard(dt, at, dt, at, "A* WINS!", wins, 40, True)
        if i == 70:
            scoreboard(dt, at, dt, at, "%d fewer cells!" % save,
                       wins, 26, True)
        draw_burst_t((gx, gy), parts, i / BURST_FRAMES, FRAME[0])
        ang = FRAME[0] * 0.12
        runner("astar_run", gx + 34 * math.cos(ang),
               gy + 34 * math.sin(ang), ASTAR_PATH)
        runner("dij_run", gx - 34 * math.cos(ang),
               gy - 34 * math.sin(ang), DIJ_PATH)
        pulse()
        step()
        parts = move_particles(parts)
    return wins


def wipe_transition(mid):
    """Gold sweep covers the maze, mid() runs hidden, sweep reveals."""
    half = WIPE_FRAMES // 2
    bottom = TOP - MAZE_H
    for i in range(half):
        frac = (i + 1) / half
        T["wipe"].clear()
        fill_rect(T["wipe"], LEFT - 6, bottom - 6, LEFT + MAZE_W + 6,
                  bottom + frac * MAZE_H, BG)
        line(T["wipe"], (LEFT - 6, bottom + frac * MAZE_H),
             (LEFT + MAZE_W + 6, bottom + frac * MAZE_H), GOAL_COL, 5)
        pulse()
        step()
    mid()
    for i in range(half):
        frac = 1 - (i + 1) / half
        T["wipe"].clear()
        if frac > 0:
            fill_rect(T["wipe"], LEFT - 6, bottom - 6, LEFT + MAZE_W + 6,
                      bottom + frac * MAZE_H, BG)
            line(T["wipe"], (LEFT - 6, bottom + frac * MAZE_H),
                 (LEFT + MAZE_W + 6, bottom + frac * MAZE_H), GOAL_COL, 5)
        pulse()
        step()
    T["wipe"].clear()


def runners_at_start():
    sx, sy = centre(START)
    runner("dij_run", sx - 9, sy - 9, DIJ_PATH)
    runner("astar_run", sx + 9, sy + 9, ASTAR_PATH)


def main():
    turtle.colormode(1.0)
    screen = turtle.Screen()
    screen.setup(1280, 720)
    screen.bgcolor(BG)
    turtle.tracer(0)
    for key in ("board", "wall", "dij", "astar", "pathd", "patha",
                "goal", "dij_run", "astar_run", "burst", "wipe",
                "header", "panel", "score"):
        t = turtle.Turtle()
        t.speed(0)
        t.hideturtle()
        T[key] = t
    static_panel()
    wins = (0, 0)
    # Race 1 opens with the walls drawing themselves in.
    adj1 = gen_maze(SEEDS[0])
    setup_board(adj1, full_walls=False)
    segs = len(wall_segments(adj1))
    for i in range(24):
        draw_walls(adj1, int(segs * (i + 1) / 24))
        runners_at_start()
        pulse()
        step()
    wins = run_race(adj1, wins)
    # Race 2: a fresh maze revealed by the wipe sweep.
    adj2 = gen_maze(SEEDS[1])
    totals2 = (len(solve(adj2, False)[0]), len(solve(adj2, True)[0]))

    def setup2():
        setup_board(adj2, full_walls=True)
        runners_at_start()
        scoreboard(0, 0, totals2[0], totals2[1], "Racing...", wins)
    wipe_transition(setup2)
    wins = run_race(adj2, wins)
    # Loop point: sweep back to the first maze, runners at the start.
    def setup1():
        setup_board(adj1, full_walls=True)
        runners_at_start()
        scoreboard(0, 0, len(solve(adj1, False)[0]),
                   len(solve(adj1, True)[0]), "Racing...", (0, 0))
    wipe_transition(setup1)
    for _ in range(6):
        pulse()
        step()
    turtle.done()


if __name__ == "__main__":
    main()
