"""Gate 3 logic checks for Video-013 (called by finish_pack.py)."""


def _one(mod, label):
    out = {}
    out[label + " total rays"] = mod.total_rays()
    ok_len, ok_top, ok_seam = True, True, True
    green_dom, fringe_ok = True, True
    for c in range(len(mod.CURTAINS)):
        for x in mod.ray_rays(c):
            for f in (0, mod.FRAMES // 3, mod.FRAMES - 1):
                if mod.ray_length(x, c, f) <= 20:
                    ok_len = False
                # curtain tops stay in the upper sky band
                if not (-700 < mod.ray_top(x, c, f) < 640):
                    ok_top = False
            if abs(mod.ray_x(x, c, 0) - mod.ray_x(x, c, mod.FRAMES)) > 1e-6:
                ok_seam = False
            if abs(mod.ray_top(x, c, 0)
                   - mod.ray_top(x, c, mod.FRAMES)) > 1e-6:
                ok_seam = False
            for seg in (0, 1):
                col = mod.seg_colour(seg, x, 0, 0)
                if not col[1] > col[0]:   # green channel dominates
                    green_dom = False
            fc = mod.seg_colour(2, x, 0, 0)
            if not fc[2] > fc[1]:         # fringe segment is violet-leaning
                fringe_ok = False
    out[label + " ray lengths positive"] = ok_len
    out[label + " ray tops in canvas"] = ok_top
    out[label + " loop seam exact (x/top)"] = ok_seam
    out[label + " green/teal dominant segs 0-1"] = green_dom
    out[label + " violet only fringe seg"] = fringe_ok
    out[label + " sway moves rays"] = (
        abs(mod.ray_x(0, 0, 0) - mod.ray_x(0, 0, mod.FRAMES // 4)) > 3)
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_one(short_mod, "short"))
    return out
