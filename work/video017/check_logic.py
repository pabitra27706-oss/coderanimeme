"""Gate 3 logic checks for Video-017 (called by finish_pack.py)."""
import math


def _one(mod, label):
    out = {}
    out[label + " samples"] = len(mod.SAMPLES)
    out[label + " terms kept"] = len(mod.TERMS)
    # reconstruction error vs the true star outline
    err2 = 0.0
    for j, (sx, sy) in enumerate(mod.SAMPLES):
        th = math.tau * j / len(mod.SAMPLES)
        x, y = mod.curve_point(th)
        err2 += (x - sx) ** 2 + (y - sy) ** 2
    rms = math.sqrt(err2 / len(mod.SAMPLES))
    out[label + " reconstruction RMS err (star units)"] = round(rms, 4)
    out[label + " reconstruction close"] = rms < 0.06
    # loop: theta 0 vs 2pi identical; triangle playback symmetric
    x0, y0 = mod.curve_point(0.0)
    x1, y1 = mod.curve_point(math.tau)
    out[label + " loop seam err"] = round(
        max(abs(x1 - x0), abs(y1 - y0)), 9)
    out[label + " loop seamless"] = abs(x1 - x0) < 1e-9 and abs(y1 - y0) < 1e-9
    out[label + " theta_of(0)=0"] = mod.theta_of(0) == 0.0
    out[label + " theta peaks at FWD"] = abs(
        mod.theta_of(mod.FWD) - math.tau) < 1e-9
    out[label + " reverse symmetric"] = all(
        abs(mod.theta_of(mod.FWD + k) - mod.theta_of(mod.FWD - k)) < 1e-12
        for k in (1, 7, 40))
    # chain tip lands exactly on the curve point (data space)
    tip_err = 0.0
    for th in (0.0, 0.7, 2.1, 4.0):
        centres = mod.chain_centres(th)
        # convert chain tip (pixels) back to data space
        tx = (centres[-1][0] - mod.CX) / mod.SCALE
        ty = (centres[-1][1] - mod.CY) / mod.SCALE
        # centre offset accounts for the n=0 term
        tx -= mod.CENTRE_OFF[0] / mod.SCALE
        ty -= mod.CENTRE_OFF[1] / mod.SCALE
        # add back n=0 contribution directly for a fair compare
        gx, gy = mod.curve_point(th)
        tip_err = max(tip_err, abs(tx + mod.CENTRE_OFF[0] / mod.SCALE - gx),
                      abs(ty + mod.CENTRE_OFF[1] / mod.SCALE - gy))
    out[label + " chain tip on curve err"] = round(tip_err, 6)
    out[label + " chain tip on curve"] = tip_err < 0.01
    # traced fraction monotonic in the forward half
    mono = all(mod.theta_of(i + 1) >= mod.theta_of(i)
               for i in range(0, mod.FWD, 17))
    out[label + " forward trace monotonic"] = mono
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_one(short_mod, "short"))
    return out
