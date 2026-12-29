"""Gate 3 logic checks for Video-014 (called by finish_pack.py)."""


def _one(mod, label):
    out = {}
    balls = mod.make_balls(mod.SEED)
    out[label + " ball count"] = len(balls)
    # loop seam: position at FRAMES must equal position at 0
    seam = 0.0
    for b in balls:
        x0, y0 = mod.ball_pos(b, 0)
        x1, y1 = mod.ball_pos(b, mod.FRAMES)
        seam = max(seam, abs(x1 - x0), abs(y1 - y0))
    out[label + " loop seam max err (px)"] = round(seam, 6)
    out[label + " loop seamless"] = seam < 0.01
    # brute-force divider crossings: every crossing must be in the gap
    gap_lo = mod.GAP_CY - mod.GAP_HALF
    gap_hi = mod.GAP_CY + mod.GAP_HALF
    crossings = 0
    in_gap = True
    escapes = 0
    for b in balls:
        prev = mod.ball_pos(b, 0)
        f = 0.25
        while f <= mod.FRAMES:
            cur = mod.ball_pos(b, f)
            if (prev[0] - mod.X1) * (cur[0] - mod.X1) < 0:
                t = (mod.X1 - prev[0]) / (cur[0] - prev[0])
                cy = prev[1] + t * (cur[1] - prev[1])
                crossings += 1
                if not (gap_lo - 1 <= cy <= gap_hi + 1):
                    in_gap = False
                if cur[0] > prev[0]:
                    escapes += 1
            prev = cur
            f += 0.25
    out[label + " divider crossings (brute force)"] = crossings
    out[label + " all crossings inside gap"] = in_gap
    out[label + " escapes (brute force)"] = escapes
    ev = mod.escape_events(balls)
    out[label + " escape events (analytic)"] = len(ev)
    out[label + " events match brute force"] = abs(len(ev) - escapes) <= 1
    # balls actually spend time in the lane and stay in the box
    lane_max = 0
    inside = True
    for f in range(0, mod.FRAMES, 37):
        lane_max = max(lane_max, mod.lane_count(balls, f))
        for b in balls:
            x, y = mod.ball_pos(b, f)
            if not (mod.X0 - 1 <= x <= mod.X2 + 1
                    and mod.Y0 - 1 <= y <= mod.Y1 + 1):
                inside = False
    out[label + " max balls in lane at once"] = lane_max
    out[label + " balls stay inside box"] = inside
    out[label + " speeds positive"] = all(b[2] > 0 and b[3] > 0
                                          for b in balls)
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_one(short_mod, "short"))
    return out
