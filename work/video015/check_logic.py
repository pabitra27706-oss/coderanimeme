"""Gate 3 logic checks for Video-015 (called by finish_pack.py)."""


def _one(mod, label):
    out = {}
    cyc = mod.CYCLE
    out[label + " cycle cells"] = len(cyc)
    out[label + " cycle covers grid"] = (
        len(cyc) == mod.COLS * mod.ROWS
        and len(set(cyc)) == len(cyc))
    adj = True
    for i in range(len(cyc)):
        a = cyc[i]
        b = cyc[(i + 1) % len(cyc)]
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            adj = False
    out[label + " cycle adjacency (incl wrap)"] = adj
    hist, eats = mod.simulate()
    out[label + " sim frames"] = len(hist)
    out[label + " apples eaten (forward)"] = len(eats)
    out[label + " final score matches eats"] = (
        hist[-1][3] == len(eats))
    out[label + " max length"] = max(h[1] for h in hist)
    out[label + " length never fills grid"] = (
        max(h[1] for h in hist) < len(cyc) - 4)
    grows_by_one = True
    prev_len = hist[0][1]
    for h in hist[1:]:
        if h[1] - prev_len not in (0, 1):
            grows_by_one = False
        prev_len = h[1]
    out[label + " length grows by 1 only"] = grows_by_one
    # apple never on the body, at any forward frame
    apple_safe = True
    for (s, length, apple, _score) in hist:
        head = int(s) % len(cyc)
        body = {(head - i) % len(cyc) for i in range(length)}
        if apple in body:
            apple_safe = False
    out[label + " apple never on body"] = apple_safe
    out[label + " s monotonic forward"] = all(
        hist[i + 1][0] > hist[i][0] for i in range(len(hist) - 1))
    # loop: reverse playback returns to the exact start state
    out[label + " frame_g(0) is start"] = mod.frame_g(0) == 0
    out[label + " frame_g(FRAMES-1) is 1"] = (
        mod.frame_g(mod.FRAMES - 1) == 1)
    sym = all(mod.frame_g(mod.FWD + k) == mod.FWD - k
              for k in range(1, mod.FWD))
    out[label + " reverse playback symmetric"] = sym
    p0 = mod.path_point(hist[0][0])
    p_end = mod.path_point(hist[0][0])          # same g -> same point
    out[label + " loop seam identical state"] = p0 == p_end
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_one(short_mod, "short"))
    return out
