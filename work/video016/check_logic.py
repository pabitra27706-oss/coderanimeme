"""Gate 3 logic checks for Video-016 (called by finish_pack.py)."""
import math


def _one(mod, label):
    out = {}
    # loop seam: every sampled point returns to its start
    seam = 0.0
    for k in range(mod.FOLDS):
        for i in range(13):
            t = math.tau * i / 12
            x0, y0 = mod.mandala_point(t, 0, k)
            x1, y1 = mod.mandala_point(t, mod.FRAMES, k)
            seam = max(seam, abs(x1 - x0), abs(y1 - y0))
    out[label + " loop seam max err (px)"] = round(seam, 6)
    out[label + " loop seamless"] = seam < 0.01
    # six-fold symmetry: fold k is fold 0 rotated by k*60 degrees
    sym = 0.0
    for k in range(mod.FOLDS):
        for i in range(9):
            t = math.tau * i / 8
            bx, by = mod.mandala_point(t, 137, 0)
            kx, ky = mod.mandala_point(t, 137, k)
            dx, dy = bx - mod.CX, by - mod.CY
            ca = math.cos(k * math.tau / mod.FOLDS)
            sa = math.sin(k * math.tau / mod.FOLDS)
            rx = mod.CX + dx * ca - dy * sa
            ry = mod.CY + dx * sa + dy * ca
            sym = max(sym, abs(rx - kx), abs(ry - ky))
    out[label + " six-fold rotation symmetry err"] = round(sym, 6)
    out[label + " six-fold symmetry exact"] = sym < 0.01
    # petal bumps: count radius maxima around the curve
    prev = None
    maxima = 0
    vals = [mod.mandala_radius(math.tau * i / 720, 0) for i in range(720)]
    for i in range(720):
        if vals[i] > vals[i - 1] and vals[i] >= vals[(i + 1) % 720]:
            maxima += 1
    out[label + " petal bumps counted"] = maxima
    out[label + " petal bumps == PETALS"] = maxima == mod.PETALS
    radii = [mod.mandala_radius(math.tau * i / 360, 99) for i in range(360)]
    out[label + " radius range sane"] = (
        min(radii) > mod.R0 * 0.15 and max(radii) < mod.R0 * 1.05)
    out[label + " rotation is whole turns"] = float(
        mod.ROT_TURNS).is_integer()
    # colours differ across the curve and over time (Gate 4 support)
    c0 = mod.seg_colour(0.0, 0)
    c1 = mod.seg_colour(0.25, 0)  # half a colour cycle away
    c2 = mod.seg_colour(0.0, mod.FRAMES // 4)
    out[label + " colour varies along curve"] = (
        max(abs(a - b) for a, b in zip(c0, c1)) > 0.2)
    out[label + " colour varies over time"] = (
        max(abs(a - b) for a, b in zip(c0, c2)) > 0.2)
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_one(short_mod, "short"))
    return out
