"""Gate 3 (output/accuracy) + Gate 4 (motion) validator for Video-011.

Usage:
  .venv-harness/bin/python work/harness/validate_011.py
Expects sample thumbs in work/video011/long-sample2 (every 25) and
short-sample2 (every 5), proofs in long-proofs/ and short-proofs/.
Prints a JSON summary used to fill STATUS.txt.
"""
import importlib.util
import json
import sys
from collections import deque

sys.path.insert(0, "/home/user/coderanimeme/work/harness")
import turtle_shim as shim  # noqa: E402
sys.modules["turtle"] = shim

from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bfs_dist(adj, start, goal):
    dist = {start: 0}
    q = deque([start])
    while q:
        cell = q.popleft()
        if cell == goal:
            return dist[cell]
        for nb in adj[cell]:
            if nb not in dist:
                dist[nb] = dist[cell] + 1
                q.append(nb)
    return None


def check_race(mod, adj, label):
    do, dp = mod.solve(adj, False)
    ao, ap = mod.solve(adj, True)
    start, goal = mod.START, mod.GOAL
    cells = mod.COLS * mod.ROWS
    reached = bfs_dist(adj, start, goal)
    # connectivity: BFS over all cells
    seen = {start}
    q = deque([start])
    while q:
        cell = q.popleft()
        for nb in adj[cell]:
            if nb not in seen:
                seen.add(nb)
                q.append(nb)

    def valid_path(path):
        if path[0] != start or path[-1] != goal:
            return False
        if len(set(path)) != len(path):
            return False
        return all(b in adj[a] for a, b in zip(path, path[1:]))

    return {
        "label": label,
        "cells": cells,
        "connected_all_cells": len(seen) == cells,
        "dijkstra_visited": len(do),
        "astar_visited": len(ao),
        "saved": len(do) - len(ao),
        "astar_fewer": len(ao) < len(do),
        "orders_end_at_goal": do[-1] == goal and ao[-1] == goal,
        "orders_no_duplicates": len(set(do)) == len(do)
        and len(set(ao)) == len(ao),
        "dijkstra_path_valid": valid_path(dp),
        "astar_path_valid": valid_path(ap),
        "path_lengths_equal": len(dp) == len(ap),
        "path_is_bfs_shortest": len(dp) - 1 == reached,
        "paths_identical": dp == ap,
        "bfs_shortest_len_steps": reached,
    }


def colour_count(img, target, tol=28):
    a = np.asarray(img, dtype=np.int16)
    t = np.array(target, dtype=np.int16)
    return int((np.abs(a - t).sum(axis=2) < tol * 3).sum())


def mad(a, b):
    return float(np.abs(np.asarray(a, dtype=np.int16)
                        - np.asarray(b, dtype=np.int16)).mean())


def proofs_report(folder, names, size_expected):
    report = {}
    imgs = {}
    for name in names:
        im = Image.open("%s/%s" % (folder, name)).convert("RGB")
        imgs[name] = im
        arr = np.asarray(im, dtype=np.float32)
        report[name] = {
            "size": list(im.size),
            "size_ok": list(im.size) == size_expected,
            "pixel_std": round(float(arr.std()), 2),
            "mean_luminance": round(float(arr.mean()), 2),
            "unique_colours_sampled": int(
                len(np.unique(arr[::8, ::8].reshape(-1, 3), axis=0))),
            "mint_px": colour_count(im, (51, 255, 166)),
            "orange_px": colour_count(im, (235, 107, 20)),
            "cyan_px": colour_count(im, (15, 173, 199)),
            "gold_px": colour_count(im, (255, 204, 26)),
        }
    keys = list(names)
    report["_pairwise_mad"] = {
        "%s->%s" % (a.split("-")[2], b.split("-")[2]):
            round(mad(imgs[a], imgs[b]), 2)
        for a, b in zip(keys, keys[1:])}
    return report


def thumbs_report(folder, step):
    import glob
    import re
    files = sorted(glob.glob(folder + "/thumb_*.png"))
    frames = [int(re.search(r"thumb_(\d+)", f).group(1)) for f in files]
    diffs = []
    for f1, f2 in zip(files, files[1:]):
        diffs.append((frames[len(diffs)], round(mad(
            Image.open(f1).convert("RGB"),
            Image.open(f2).convert("RGB")), 3)))
    last_start = frames[-1] * 0.9 if frames else 0
    tail = [d for fr, d in diffs if fr >= last_start]
    return {
        "thumb_every_frames": step,
        "thumb_frames": [frames[0], frames[-1]] if frames else [],
        "consecutive_mad_min": min([d for _f, d in diffs], default=0),
        "consecutive_mad_mean": round(
            sum(d for _f, d in diffs) / max(1, len(diffs)), 3),
        "tail10pct_frames_from": int(last_start),
        "tail10pct_mad_min": min(tail, default=0),
        "tail10pct_mad_mean": round(sum(tail) / max(1, len(tail)), 3),
        "tail10pct_pairs": len(tail),
    }


long_mod = load("work/video011/maze_race.py", "maze_long")
short_mod = load("work/video011/maze-race-short.py", "maze_short")

out = {"gate3_logic": [], "gate3_4_proofs": {}, "gate4_motion": {}}
for seed in long_mod.SEEDS:
    out["gate3_logic"].append(
        check_race(long_mod, long_mod.gen_maze(seed), "long seed %d" % seed))
out["gate3_logic"].append(
    check_race(short_mod, short_mod.gen_maze(short_mod.SEED),
               "short seed %d" % short_mod.SEED))

out["gate3_4_proofs"]["long"] = proofs_report(
    "work/video011/long-proofs",
    ["proof-long-01-opening.png", "proof-long-02-action.png",
     "proof-long-03-mid.png", "proof-long-04-final.png"], [1280, 720])
out["gate3_4_proofs"]["short"] = proofs_report(
    "work/video011/short-proofs",
    ["proof-short-01-opening.png", "proof-short-02-action.png",
     "proof-short-03-mid.png", "proof-short-04-final.png"], [720, 1280])

out["gate4_motion"]["long"] = thumbs_report(
    "work/video011/long-sample2", 25)
out["gate4_motion"]["short"] = thumbs_report(
    "work/video011/short-sample2", 5)

# Short loop-point check: last thumb vs opening thumb
import glob as _g  # noqa: E402
sf = sorted(_g.glob("work/video011/short-sample2/thumb_*.png"))
if len(sf) >= 2:
    out["gate4_motion"]["short"]["loop_last_vs_opening_mad"] = round(mad(
        Image.open(sf[0]).convert("RGB"),
        Image.open(sf[-1]).convert("RGB")), 3)

print(json.dumps(out, indent=1))
