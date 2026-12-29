"""Run one turtle code under the shim (subprocess, one pass).

Usage: SHIM_MODE=sample|proofs SHIM_OUTDIR=dir [SHIM_PROOF_MAP=json]
       [SHIM_SAMPLE_EVERY=n] python shim_run.py <code.py>
Prints one JSON line: {"total_frames": N, "canvas": "WxH"}
"""
import json
import runpy
import sys
import time

sys.path.insert(0, "/home/user/coderanimeme/work/harness")
import turtle_shim as shim  # noqa: E402

sys.modules["turtle"] = shim
time.sleep = lambda *a, **k: None  # pacing is for recording, not gates

code = sys.argv[1]
runpy.run_path(code, run_name="__main__")
print(json.dumps({"total_frames": shim.STATE["frame"],
                  "canvas": "%dx%d" % (shim.CANVAS["w"], shim.CANVAS["h"])}))
