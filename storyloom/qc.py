"""Reality QC: measure the finished master, do not trust the plan.

Clean-room REA logic (~/workspace/storyloom-rea, written from scratch for
Storyloom; no JuneYaooo/rea-video code) integrated as the QC module:
ffmpeg decode at sample fps, frame-diff motion events, still runs, dark
share, loudness, and word-sync of motion events against exact word starts.
Gate thresholds come from config.json, per mode.
"""
from __future__ import annotations

import json
import re
import statistics
import subprocess
from pathlib import Path

from .sound import check_loudness


def probe(path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        text=True)
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    rate = str(video.get("avg_frame_rate", "30/1"))
    fps = eval(rate) if "/" in rate else float(rate)  # ffprobe rational, e.g. 30/1
    return {"duration_s": round(float(data["format"]["duration"]), 3),
            "width": video["width"], "height": video["height"],
            "fps": round(float(fps), 3), "codec": video["codec_name"]}


def loudness(path) -> dict:
    proc = subprocess.run(["ffmpeg", "-i", str(path), "-af", "loudnorm=print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True)
    match = re.search(r'\{\s*"input_i".*?\}', proc.stderr, re.S)
    if not match:
        return {}
    data = json.loads(match.group(0))
    return {"lufs_i": float(data["input_i"]), "true_peak_dbtp": float(data["input_tp"]),
            "lra": float(data["input_lra"])}


def _peaks(times, values, threshold, min_dist_s=1.0):
    out, last = [], -1e9
    for i in range(1, len(values) - 1):
        if values[i] >= values[i - 1] and values[i] >= values[i + 1] \
                and values[i] > threshold and times[i] - last >= min_dist_s:
            out.append(i)
            last = times[i]
    return out


def analyze(path, words=None, sample_fps=10) -> dict:
    """Measure a master. words: list[voice.Word] for word-sync, optional."""
    import numpy as np

    path = Path(path)
    meta = probe(path)
    duration = meta["duration_s"]
    width, height = (180, 320) if meta["height"] > meta["width"] else (320, 180)
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "quiet", "-i", str(path),
         "-vf", f"fps={sample_fps},scale={width}:{height}",
         "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    times, diffs, dark = [], [], []
    prev, idx = None, 0
    frame_bytes = width * height
    while True:
        buf = proc.stdout.read(frame_bytes)
        if len(buf) < frame_bytes:
            break
        frame = np.frombuffer(buf, dtype=np.uint8).astype(np.float64)
        # 5x5 block average: film grain must not read as motion (phase-A method)
        small = frame.reshape(height // 5, 5, width // 5, 5).mean(axis=(1, 3))
        if prev is not None:
            times.append(round(idx / sample_fps, 3))
            diffs.append(float(np.mean(np.abs(small - prev))))
        dark.append(float(np.mean(frame < 40)))
        prev, idx = small, idx + 1
    proc.wait()
    threshold = float(np.percentile(diffs, 90)) if diffs else 0.0
    # a motion event must also clear an absolute floor, else a near-static
    # film invents events out of its own noise percentile
    threshold = max(threshold, 0.8)
    events = [{"t": round(float(times[i]), 2), "strength": round(float(diffs[i]), 2)}
              for i in _peaks(times, diffs, threshold, 1.0)]
    still_runs, start = [], None
    for i, value in enumerate(diffs):
        if value < 0.35 and start is None:
            start = i
        if value >= 0.35 and start is not None:
            if times[i - 1] - times[start] >= 0.3:
                still_runs.append([round(times[start], 2), round(times[i - 1], 2)])
            start = None
    if start is not None and times and times[-1] - times[start] >= 0.3:
        still_runs.append([round(times[start], 2), round(times[-1], 2)])
    sync = {}
    if words and events:
        starts = [w.start for w in words]
        dists = [min(abs(e["t"] - s) for s in starts) for e in events]
        sync = {"median_dist_s": round(float(statistics.median(dists)), 3),
                "within_0_3_pct": round(100 * sum(1 for d in dists if d <= 0.3) / len(dists), 1),
                "words": len(words)}
    return {
        "file": path.name, **meta,
        "motion_events": events,
        "events_per_min": round(len(events) / duration * 60, 2) if duration else 0.0,
        "still_share_pct": round(100 * sum(1 for d in diffs if d < 0.35) / len(diffs), 2) if diffs else 0.0,
        "max_still_s": round(max((b - a for a, b in still_runs), default=0.0), 2),
        "still_runs": still_runs,
        "dark_median_pct": round(100 * float(statistics.median(dark)), 1) if dark else 0.0,
        "loudness": loudness(path),
        "word_sync": sync,
        "hook": {"events_first_6s": sum(1 for e in events if e["t"] < 6),
                 "events_first_12s": sum(1 for e in events if e["t"] < 12),
                 "first_event_t": events[0]["t"] if events else None},
    }


def gate(measured: dict, mode, declared_holds=()) -> dict:
    """PASS / WARN / FAIL with named findings. Declared holds (start,end,reason)
    exempt their still run; undeclared still over the mode ceiling fails."""
    findings = []
    qc = mode.qc
    sync = measured.get("word_sync") or {}
    if sync:
        median_ms = sync["median_dist_s"] * 1000
        if median_ms > qc["word_lock_median_ms_warn"]:
            findings.append({"level": "error", "code": "word-lock-median",
                             "message": f"word-lock median {median_ms:.0f}ms, warn above {qc['word_lock_median_ms_warn']}ms (target {qc['word_lock_median_ms_target']}ms)"})
        elif median_ms > qc["word_lock_median_ms_target"]:
            findings.append({"level": "warn", "code": "word-lock-median",
                             "message": f"word-lock median {median_ms:.0f}ms, target <= {qc['word_lock_median_ms_target']}ms"})
        within = sync["within_0_3_pct"] / 100
        if within < qc["word_lock_within_share_warn"]:
            findings.append({"level": "error", "code": "word-lock-within",
                             "message": f"{sync['within_0_3_pct']}% of events within 0.3s of a word, warn below {qc['word_lock_within_share_warn'] * 100:.0f}%"})
        elif within < qc["word_lock_within_share_target"]:
            findings.append({"level": "warn", "code": "word-lock-within",
                             "message": f"{sync['within_0_3_pct']}% within 0.3s, target {qc['word_lock_within_share_target'] * 100:.0f}%"})
    still_max = mode.rhythm["still_max_undeclared_seconds"]
    for a, b in measured.get("still_runs", []):
        if b - a > still_max and not any(a >= h[0] - 0.1 and b <= h[1] + 0.1 for h in declared_holds):
            findings.append({"level": "error", "code": "undeclared-still",
                             "message": f"still {a}-{b}s ({b - a:.1f}s) over {still_max}s with no declared hold"})
    if measured["duration_s"] >= 30 and measured["events_per_min"] < mode.rhythm["events_per_min_min"]:
        findings.append({"level": "warn", "code": "event-rhythm",
                         "message": f"{measured['events_per_min']} events/min below {mode.rhythm['events_per_min_min']}"})
    if measured["dark_median_pct"] < qc["dark_share_median_min"] * 100:
        findings.append({"level": "warn", "code": "dark-base",
                         "message": f"dark median {measured['dark_median_pct']}%, dark base target >= {qc['dark_share_median_min'] * 100:.0f}%"})
    findings.extend(check_loudness(measured.get("loudness") or {}, mode))
    verdict = "FAIL" if any(f["level"] == "error" for f in findings) else \
        "WARN" if findings else "PASS"
    return {"verdict": verdict, "findings": findings, "measured": measured}
