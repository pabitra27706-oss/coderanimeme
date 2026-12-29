"""Gate 3 logic checks for Video-012 (called by finish_pack.py)."""
import math


def _check_one(mod, label):
    parts = mod.make_disk(mod.SEED)
    out = {}
    out[label + " particle count"] = len(parts)
    out[label + " radii in range"] = all(
        mod.R_MIN - 1 <= p[0] <= mod.R_MAX + 1 for p in parts)
    out[label + " orbits whole numbers >=2"] = all(
        float(p[2]).is_integer() and p[2] >= 2 for p in parts)
    max_err = 0.0
    for p in parts:
        x0, y0, _f0 = mod.disk_pos(p, 0)
        x1, y1, _f1 = mod.disk_pos(p, mod.FRAMES)
        max_err = max(max_err, abs(x1 - x0), abs(y1 - y0))
    out[label + " loop seam max pos err (px)"] = round(max_err, 6)
    out[label + " loop seamless"] = max_err < 0.01
    out[label + " horizon<photon<disk inner"] = (
        mod.HORIZON_R < mod.PHOTON_R < mod.R_MIN)
    out[label + " faster inside (inner orbits > outer)"] = (
        max(p[2] for p in parts if p[0] < mod.R_MIN + 20)
        > min(p[2] for p in parts if p[0] > mod.R_MAX - 20))
    jets = mod.make_jets(mod.SEED + 7)
    out[label + " jet cycle divides FRAMES"] = (
        mod.FRAMES % mod.JET_CYCLE == 0)
    out[label + " jet sides both used"] = (
        any(j[0] > 0 for j in jets) and any(j[0] < 0 for j in jets))
    # inner particle moves faster per frame than outer (arc px/frame)
    def speed(p):
        x0, y0, _ = mod.disk_pos(p, 0)
        x1, y1, _ = mod.disk_pos(p, 10)
        return math.hypot(x1 - x0, y1 - y0) / 10
    inner = min(parts, key=lambda p: p[0])
    outer = max(parts, key=lambda p: p[0])
    out[label + " inner arc-speed > outer"] = speed(inner) > speed(outer)
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_check_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_check_one(short_mod, "short"))
    return out
