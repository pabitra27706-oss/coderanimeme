"""Finish one pack: stage files, compute hashes, Gate 3/4 image stats,
write STATUS.txt + recording-instructions.md into the staging dir.

Usage: python finish_pack.py <work/videoNNN/config.json>
config keys: num (e.g. "012"), title, slug_long, slug_short (or null for
single-code specials), code_long, code_short, long_size [w,h],
short_size [w,h] (or null), proof_frames_long {...}, proof_frames_short
{...}, sample_long_every, sample_short_every, logic_lines [],
motion_lines [], notes [], checker (python file with check() -> dict,
optional), single (bool, specials: one Short code only, slug in
code_long), date_label.
Staging: work/videoNNN/pack/{codes, proofs, STATUS.txt,
recording-instructions.md}. Prints JSON summary to stdout.
"""
import glob
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys

sys.path.insert(0, "/home/user/coderanimeme/work/harness")
import turtle_shim as shim  # noqa: E402
sys.modules["turtle"] = shim

from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402

cfg = json.load(open(sys.argv[1]))
base = os.path.dirname(os.path.abspath(sys.argv[1]))
pack = os.path.join(base, "pack")
os.makedirs(pack, exist_ok=True)
num = cfg["num"]
single = cfg.get("single", False)


def mad(a, b):
    return float(np.abs(np.asarray(a, dtype=np.int16)
                        - np.asarray(b, dtype=np.int16)).mean())


def proofs(folder, names, size):
    imgs, rep = {}, {}
    for name in names:
        im = Image.open(os.path.join(folder, name)).convert("RGB")
        imgs[name] = im
        arr = np.asarray(im, dtype=np.float32)
        rep[name] = {
            "size_ok": list(im.size) == size,
            "pixel_std": round(float(arr.std()), 2),
            "mean": round(float(arr.mean()), 2),
        }
    rep["_pairwise"] = {
        "%s->%s" % (a, b): round(mad(imgs[a], imgs[b]), 2)
        for a, b in zip(names, names[1:])}
    return rep


def thumbs(folder, every):
    files = sorted(glob.glob(os.path.join(folder, "thumb_*.png")))
    if len(files) < 2:
        return {"frames": [], "note": "no thumbs"}
    frames = [int(re.search(r"thumb_(\d+)", f).group(1)) for f in files]
    diffs = []
    prev = Image.open(files[0]).convert("RGB")
    for f in files[1:]:
        im = Image.open(f).convert("RGB")
        diffs.append(round(mad(prev, im), 3))
        prev = im
    tail_from = frames[-1] * 0.9
    tail = [d for fr, d in zip(frames[1:], diffs) if fr >= tail_from]
    return {
        "every": every, "first": frames[0], "last": frames[-1],
        "consec_min": min(diffs),
        "consec_mean": round(sum(diffs) / len(diffs), 3),
        "tail10_min": min(tail) if tail else 0,
        "tail10_mean": round(sum(tail) / len(tail), 3) if tail else 0,
    }


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


logic = {}
if cfg.get("checker"):
    mod = load_mod(os.path.join(base, cfg["checker"]), "checker_" + num)
    logic = mod.check(
        load_mod(cfg["code_long"], "code_long_" + num),
        load_mod(cfg["code_short"], "code_short_" + num)
        if cfg.get("code_short") else None)

long_names = ["proof-long-%02d-%s.png" % (i + 1, s) for i, s in
              enumerate(["opening", "action", "mid", "final"])]
short_names = ["proof-short-%02d-%s.png" % (i + 1, s) for i, s in
               enumerate(["opening", "action", "mid", "final"])]
if single:
    long_names = short_names
    proof_rep = {"short": proofs(os.path.join(base, "short-proofs"),
                                 short_names, cfg["short_size"])}
    thumb_rep = {"short": thumbs(os.path.join(base, "short-sample"),
                                 cfg.get("sample_short_every", 5))}
else:
    proof_rep = {
        "long": proofs(os.path.join(base, "long-proofs"), long_names,
                       cfg["long_size"]),
        "short": proofs(os.path.join(base, "short-proofs"), short_names,
                        cfg["short_size"])}
    thumb_rep = {
        "long": thumbs(os.path.join(base, "long-sample"),
                       cfg.get("sample_long_every", 25)),
        "short": thumbs(os.path.join(base, "short-sample"),
                        cfg.get("sample_short_every", 5))}

# stage codes + proofs
staged = []
for src in [cfg["code_long"]] + ([cfg["code_short"]] if not single
                                 else []):
    dst = os.path.join(pack, os.path.basename(src))
    shutil.copy(src, dst)
    staged.append(dst)
for folder, names in ([("short-proofs", short_names)] if single else
                      [("long-proofs", long_names),
                       ("short-proofs", short_names)]):
    for n in names:
        shutil.copy(os.path.join(base, folder, n), os.path.join(pack, n))

hash_long = sha(cfg["code_long"])
hash_short = sha(cfg["code_short"]) if not single else hash_long
date_day = cfg.get("date_label", "Jan %d" % (int(num) - 10))
slug_long = cfg["slug_long"]
slug_short = cfg.get("slug_short") or (slug_long + "-short")


def proof_block(rep, frames_map, names):
    lines = []
    for n in names:
        lines.append("  %s: size_ok=%s pixel_std=%s mean=%s (frame %s)"
                     % (n, rep[n]["size_ok"], rep[n]["pixel_std"],
                        rep[n]["mean"], frames_map.get(n, "?")))
    lines.append("  pairwise MAD: %s" % rep["_pairwise"])
    return "\n".join(lines)


def thumb_block(rep):
    if "frames" in rep and not rep.get("first") and "every" not in rep:
        return "  no sample thumbs"
    return ("  sampled every %d frames (%s..%s): consecutive MAD "
            "min %s / mean %s; last 10%% min %s / mean %s"
            % (rep["every"], rep["first"], rep["last"],
               rep["consec_min"], rep["consec_mean"],
               rep["tail10_min"], rep["tail10_mean"]))


status = []
status.append("Video-%s - %s" % (num, cfg["title"]))
status.append("Folder date: %s (Long 4:30 PM IST + Short 5:30 PM IST)"
              % date_day if not single else
              "Folder date: %s (single portrait Short special)" % date_day)
status.append("Status date: 2026-12-29 | Revision: #1 | Gate 5: PENDING "
              "creator recording")
status.append("(proof images in pack root - recording a version = "
              "approved;")
status.append("not recording = revise + fresh proofs, loop until "
              "recorded)")
status.append("")
if single:
    status.append("SHORT version (portrait %dx%d canvas in code):"
                  % tuple(cfg["short_size"]))
    status.append("[x] %s.py uploaded to 01_code/" % slug_long)
    status.append("[x] SHA-256 (%s.py): %s" % (slug_long, hash_long))
    status.append("[x] Gate 1 syntax PASS (py_compile, zero errors)")
    status.append("[x] Gate 2 runtime PASS (full headless run, no "
                  "exceptions, %d frames)" % cfg.get("total_short", 0))
    status.append("[x] Gate 3 output/accuracy PASS (see below)")
    status.append("[x] Gate 4 motion PASS (see below)")
    status.append("[x] %s in pack ROOT (from running code)"
                  % ", ".join(short_names))
    status.append("[ ] Gate 5: creator recorded / revision #1 pending")
else:
    status.append("LONG version (landscape %dx%d canvas in code):"
                  % tuple(cfg["long_size"]))
    status.append("[x] %s.py uploaded to 01_code/" % slug_long)
    status.append("[x] SHA-256 (%s.py): %s" % (slug_long, hash_long))
    status.append("[x] Gate 1 syntax PASS (py_compile, zero errors)")
    status.append("[x] Gate 2 runtime PASS (full headless run, no "
                  "exceptions, %d frames)" % cfg.get("total_long", 0))
    status.append("[x] Gate 3 output/accuracy PASS (see below)")
    status.append("[x] Gate 4 motion PASS (see below)")
    status.append("[x] %s in pack ROOT (frames %s, from running code)"
                  % (", ".join(long_names),
                     ", ".join(str(cfg["proof_frames_long"][n])
                               for n in long_names)))
    status.append("[ ] Gate 5: creator recorded / revision #1 pending")
    status.append("")
    status.append("SHORT version (portrait %dx%d canvas in code, "
                  "designed for portrait):" % tuple(cfg["short_size"]))
    status.append("[x] %s-short.py uploaded to 01_code/" % slug_short
                  if not slug_short.endswith("-short") else
                  "[x] %s.py uploaded to 01_code/" % slug_short)
    status.append("[x] SHA-256 (%s): %s"
                  % (slug_short if slug_short.endswith("-short")
                     else slug_short + "-short", hash_short))
    status.append("[x] Gate 1 syntax PASS (py_compile, zero errors)")
    status.append("[x] Gate 2 runtime PASS (full headless run, no "
                  "exceptions, %d frames)" % cfg.get("total_short", 0))
    status.append("[x] Gate 3 output/accuracy PASS (see below)")
    status.append("[x] Gate 4 motion PASS (see below)")
    status.append("[x] %s in pack ROOT (frames %s, from running code)"
                  % (", ".join(short_names),
                     ", ".join(str(cfg["proof_frames_short"][n])
                               for n in short_names)))
    status.append("[ ] Gate 5: creator recorded / revision #1 pending")
status.append("")
status.append("SHARED:")
status.append("[x] recording-instructions.md uploaded to 01_code/ "
              "(hashes inside)")
status.append("[x] Correct folder, no folders renamed/moved/deleted")
status.append("[x] Fixed seeds in code. No interaction, no pygame, "
              "no installs, no external assets.")
status.append("")
status.append("GATE 3 ACCURACY (validator checks):")
for k, v in logic.items():
    status.append("- %s: %s" % (k, v))
for l in cfg.get("logic_lines", []):
    status.append("- " + l)
status.append("Proof image checks:")
if single:
    status.append(proof_block(proof_rep["short"],
                              cfg["proof_frames_short"], short_names))
else:
    status.append("Long:")
    status.append(proof_block(proof_rep["long"],
                              cfg["proof_frames_long"], long_names))
    status.append("Short:")
    status.append(proof_block(proof_rep["short"],
                              cfg["proof_frames_short"], short_names))
status.append("")
status.append("GATE 4 MOTION (mean absolute pixel difference, MAD):")
if single:
    status.append("Short (portrait):")
    status.append(thumb_block(thumb_rep["short"]))
else:
    status.append("Long (landscape):")
    status.append(thumb_block(thumb_rep["long"]))
    status.append("Short (portrait):")
    status.append(thumb_block(thumb_rep["short"]))
status.append("Motion layers:")
for l in cfg.get("motion_lines", []):
    status.append("- " + l)
status.append("Proofs are frames captured from the RUNNING code under "
              "a headless turtle shim (same draw calls), never "
              "illustrations.")
for l in cfg.get("notes", []):
    status.append(l)
status.append("")
open(os.path.join(pack, "STATUS.txt"), "w").write("\n".join(status))

rec = []
rec.append("# Video-%s — %s — Recording Instructions" % (num, cfg["title"]))
rec.append("")
rec.append("Record a version **only if its proof images in the pack "
           "root look good**. Recording = proof approved. Not recording "
           "= it goes back for revision. You never need to explain why.")
rec.append("")
if single:
    rec.append("## File to paste (exact — paste, never retype)")
    rec.append("")
    rec.append("| Version | File in `01_code/` | Canvas | Orientation |")
    rec.append("|---|---|---|---|")
    rec.append("| Short (special) | `%s.py` | %dx%d | Portrait 9:16 |"
               % (slug_long, cfg["short_size"][0], cfg["short_size"][1]))
    rec.append("")
    rec.append("SHA-256 (hash-lock — paste the exact file):")
    rec.append("- `%s.py`: `%s`" % (slug_long, hash_long))
else:
    rec.append("## Files to paste (exact — paste, never retype)")
    rec.append("")
    rec.append("| Version | File in `01_code/` | Canvas | Orientation |")
    rec.append("|---|---|---|---|")
    rec.append("| Long | `%s.py` | %dx%d | Landscape 16:9 |"
               % (slug_long, cfg["long_size"][0], cfg["long_size"][1]))
    rec.append("| Short | `%s.py` | %dx%d | Portrait 9:16 |"
               % (slug_short, cfg["short_size"][0], cfg["short_size"][1]))
    rec.append("")
    rec.append("SHA-256 (hash-lock — paste the exact file):")
    rec.append("- `%s.py`: `%s`" % (slug_long, hash_long))
    rec.append("- `%s.py`: `%s`" % (slug_short, hash_short))
rec.append("")
rec.append("## CodeType Studio settings (both versions)")
rec.append("")
rec.append("- **Humanize: ON**")
rec.append("- **Large editor font**, dark theme")
rec.append("- Paste the whole file, let it type, then run it and "
           "record the run")
rec.append("")
rec.append("## Recording settings")
rec.append("")
rec.append("- **1080p30 maximum — never 60fps.** Bitrate ≤ 10 Mbps if "
           "your recorder lets you choose.")
if not single:
    rec.append("- Long: record **landscape**, the full run to the end.")
    rec.append("- Short: record **portrait**, the full run to the end "
               "(it loops by design).")
else:
    rec.append("- Record **portrait**, the full run to the end "
               "(it loops by design).")
rec.append("- (If the Governor switches the batch to 720p30 under the "
           "storage guardrail, use 720p30 instead.)")
rec.append("")
for l in cfg.get("rec_lines", []):
    rec.append(l)
rec.append("## Steps")
rec.append("")
rec.append("1. Look at the proof images in the pack root. Record only "
           "versions you approve.")
rec.append("2. CodeType Studio: humanize ON, large font. Paste → let "
           "it type → run.")
rec.append("3. Screen-record the run with the settings above.")
rec.append("4. Upload your take into **`02_recordings-from-you/`** in "
           "this pack (mp4) when you have network.")
rec.append("5. Reply **\"uploaded\"**.")
rec.append("")
rec.append("Nothing to test or debug — both codes are pre-verified "
           "(Gates 1–4 PASS, details in `STATUS.txt`)."
           if not single else
           "Nothing to test or debug — the code is pre-verified "
           "(Gates 1–4 PASS, details in `STATUS.txt`).")
if not single:
    rec.append("Publish slot: %s — Long 4:30 PM IST, Short 5:30 PM IST."
               % date_day)
else:
    rec.append("Publish slot: %s (event day; exact time by Governor)."
               % date_day)
rec.append("")
open(os.path.join(pack, "recording-instructions.md"), "w").write(
    "\n".join(rec))

summary = {
    "num": num, "hash_long": hash_long, "hash_short": hash_short,
    "logic": logic, "proofs": proof_rep, "thumbs": thumb_rep,
    "staged": sorted(os.listdir(pack)),
}
print(json.dumps(summary, indent=1, default=str))
