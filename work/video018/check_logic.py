"""Gate 3 logic checks for Video-018 (called by finish_pack.py)."""
import math


def _one(mod, label):
    out = {}
    out[label + " blob count"] = len(mod.BLOBS)
    # loop seam: blob + bubble positions identical after FRAMES
    seam = 0.0
    for i in range(len(mod.BLOBS)):
        x0, y0, r0 = mod.blob_pos(i, 0)
        x1, y1, r1 = mod.blob_pos(i, mod.FRAMES)
        seam = max(seam, abs(x1 - x0), abs(y1 - y0), abs(r1 - r0))
    for b in mod.BUBBLES:
        x0, y0, _ = mod.bubble_pos(b, 0)
        x1, y1, _ = mod.bubble_pos(b, mod.FRAMES)
        seam = max(seam, abs(x1 - x0), abs(y1 - y0))
    out[label + " loop seam max err"] = round(seam, 6)
    out[label + " loop seamless"] = seam < 0.01
    # blobs stay inside the glass and inside the canvas
    inside = True
    for i in range(len(mod.BLOBS)):
        for f in range(0, mod.FRAMES, 13):
            x, y, r = mod.blob_pos(i, f)
            if abs(x - mod.LCX) + r > mod.glass_hw(y) + 30:
                inside = False
            if not (mod.GY_BOT - 2 <= y <= mod.GY_TOP + 2):
                inside = False
    out[label + " blobs inside glass"] = inside
    # every blob both rises and sinks during the run
    tides = True
    for i in range(len(mod.BLOBS)):
        ys = [mod.blob_pos(i, f)[1] for f in range(0, mod.FRAMES, 7)]
        if max(ys) - min(ys) < 80:
            tides = False
    out[label + " every blob rides a full tide"] = tides
    # motion every frame: some blob moves measurably each frame
    moving = True
    for f in range(0, mod.FRAMES - 1, 29):
        moved = False
        for i in range(len(mod.BLOBS)):
            xa, ya, _ = mod.blob_pos(i, f)
            xb, yb, _ = mod.blob_pos(i, f + 1)
            if math.hypot(xb - xa, yb - ya) > 0.4:
                moved = True
        if not moved:
            moving = False
    out[label + " goo moves every sampled frame"] = moving
    out[label + " bubble count"] = len(mod.BUBBLES)
    return out


def check(long_mod, short_mod):
    out = {}
    out.update(_one(long_mod, "long"))
    if short_mod is not None:
        out.update(_one(short_mod, "short"))
    return out
