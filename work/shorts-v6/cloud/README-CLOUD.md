# Storyloom v6 — free cloud render (Kaggle first, Modal <= 1 USD)

Thanasis has Kaggle + Modal accounts (confirmed 2026-12-20). Free
only on Kaggle; Modal only inside a 1 USD cap if Kaggle fails.

## 1. GPU benchmark (do this first, once per free GPU option)
Same bundle, same scene, same 6 frames (1080x1920, samples 16) on
every GPU option the account offers (e.g. T4 x2, P100). Compare
`benchmark.json`: sec_per_frame_steady, estimated full render,
GPU name, frame hashes (quality must match; hashes may differ in
last bits across drivers, sizes/luminance must be near-identical).
Pick the fastest free option for the v6 render.

Kaggle notebook settings: Accelerator = GPU option under test,
Internet = ON. Attach dataset with `storyloom-v6-bundle.zip`.
Cell:
```python
import os
os.environ["STORYLOOM_MODE"] = "benchmark"
exec(open("/kaggle/input/<dataset>/kaggle_run_v6.py").read())
```
(Or paste `kaggle_run_v6.py` from the bundle as the cell.)
Download `/kaggle/working/out/benchmark.json` + the 6 PNGs.

## 2. Probe (30 frames) on the chosen GPU
`STORYLOOM_MODE=probe`. Check: NVIDIA GPU named (not llvmpipe),
libEGL ok, frames look right (framing, signal, body), sec/frame.

## 3. Full render
`STORYLOOM_MODE=shots`, `STORYLOOM_SHOTS=all` (2191 frames; split
across 2 GPUs automatically when present). Or per-shot batches
`STORYLOOM_SHOTS=V6-01,V6-02,...` across sessions if quota requires.
Download PNGs to the PC, then assemble locally (no local render):
```
python work/shorts-v6/make_v6.py --cloud-frames <frames-dir>
```

## Modal fallback (only if Kaggle blocked, hard cap 1 USD)
Set workspace spending limit to 1 USD first, one container, timeout
from benchmark estimate x1.5, same bundle + render_shots.py.
Needs: Modal token approval from Thanasis.

## Blockers that need Thanasis
- Kaggle username (for dataset/kernel metadata ids) and any
  phone-verification prompt Kaggle shows on first GPU/internet use.
- Approving the notebook run in his account (login is his).
