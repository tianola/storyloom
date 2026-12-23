"""Kaggle notebook entry for Storyloom v6 (free GPU only).

Paste as one notebook cell, or run as a script kernel. Requires:
- GPU accelerator ON (benchmark each free option: T4 x2, P100, ...)
- Internet ON (Blender mirror download)
- dataset with storyloom-v6-bundle.zip attached as input
Env: STORYLOOM_MODE=benchmark|probe|shots (default benchmark),
     STORYLOOM_SHOTS=all|V6-01,... (shots mode)
With 2 GPUs, shots are split across both in parallel.
Output: /kaggle/working/out (frames + benchmark/timings json).
"""
import json, os, subprocess, sys, zipfile
from pathlib import Path

MODE = os.environ.get("STORYLOOM_MODE", "benchmark")
SHOTS = os.environ.get("STORYLOOM_SHOTS", "all")
WORK = Path("/kaggle/working")
OUT = WORK / "out"

zips = sorted(Path("/kaggle/input").rglob("storyloom-v6-bundle.zip"))
if not zips:
    raise SystemExit("BUNDLE_NOT_FOUND attach the v6 bundle dataset")
bundle = WORK / "bundle"
if not (bundle / "work/shorts-v6/blender_scene_v6.py").exists():
    with zipfile.ZipFile(zips[0]) as z:
        z.extractall(bundle)
print("bundle", zips[0], "mode", MODE, "shots", SHOTS, flush=True)

gpus = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True)
gpu_count = max(1, gpus.stdout.count("GPU "))
print(gpus.stdout, flush=True)

worker = bundle / "work/shorts-v6/cloud/render_shots.py"
sys.path.insert(0, str(bundle / "work/shorts-v6"))
import v6_core as core

if MODE == "shots" and gpu_count >= 2 and SHOTS == "all":
    ids = [s[0] for s in core.SHOTS]
    halves = [ids[0::2], ids[1::2]]
    procs = []
    for gi, half in enumerate(halves):
        procs.append(subprocess.Popen(
            [sys.executable, str(worker), "--bundle", str(bundle),
             "--out", str(OUT), "--mode", "shots",
             "--shots", ",".join(half), "--gpu-index", str(gi)]))
    codes = [p.wait() for p in procs]
    print("worker codes", codes, flush=True)
    if any(codes):
        raise SystemExit(f"WORKER_FAILED {codes}")
else:
    r = subprocess.run(
        [sys.executable, str(worker), "--bundle", str(bundle),
         "--out", str(OUT), "--mode", MODE, "--shots", SHOTS])
    if r.returncode != 0:
        raise SystemExit(f"WORKER_FAILED rc={r.returncode}")

frames = sorted(OUT.glob("f_*.png"))
print(f"DONE mode={MODE} frames={len(frames)} out={OUT}", flush=True)
for name in ("benchmark.json", "timings.json"):
    p = OUT / name
    if p.exists():
        print(name, p.read_text()[:2000], flush=True)
