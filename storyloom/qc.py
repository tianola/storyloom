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
from fractions import Fraction
from pathlib import Path

from .sound import check_loudness


def _fps(video) -> float:
    """ffprobe rates are rationals ("30000/1001"); "0/0" means it could not tell."""
    for key in ("avg_frame_rate", "r_frame_rate"):
        try:
            rate = Fraction(video.get(key) or "0")
        except (ValueError, ZeroDivisionError):
            continue
        if rate > 0:
            return float(rate)
    return 0.0


def probe(path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        text=True)
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), {})
    subs = [s for s in data["streams"] if s["codec_type"] == "subtitle"]
    return {"duration_s": round(float(data["format"]["duration"]), 3),
            "width": video["width"], "height": video["height"],
            "fps": round(_fps(video), 3), "codec": video["codec_name"],
            "audio_codec": audio.get("codec_name"),
            "audio_channels": int(audio.get("channels") or 0),
            "audio_sample_rate": int(audio.get("sample_rate") or 0),
            "audio_bit_rate": int(audio.get("bit_rate") or 0),
            "subtitle_streams": len(subs),
            "subtitle_languages": [s.get("tags", {}).get("language") for s in subs]}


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
    # colour reality: saturation + black/white clipping on sampled frames
    proc2 = subprocess.Popen(
        ["ffmpeg", "-v", "quiet", "-i", str(path),
         "-vf", "fps=2,scale=90:160" if meta["height"] > meta["width"] else "fps=2,scale=160:90",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    cw, ch = (90, 160) if meta["height"] > meta["width"] else (160, 90)
    sats, blacks, whites = [], [], []
    while True:
        buf = proc2.stdout.read(cw * ch * 3)
        if len(buf) < cw * ch * 3:
            break
        fr = np.frombuffer(buf, dtype=np.uint8).astype(np.float64).reshape(-1, 3) / 255.0
        mx, mn = fr.max(axis=1), fr.min(axis=1)
        sats.append(float(np.mean(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0))))
        lum = fr.mean(axis=1)
        blacks.append(float(np.mean(lum < 0.02)))
        whites.append(float(np.mean(lum > 0.98)))
    proc2.wait()
    color = {"saturation_mean": round(float(np.mean(sats)), 3) if sats else None,
             "black_clip_pct": round(100 * float(np.mean(blacks)), 2) if blacks else None,
             "white_clip_pct": round(100 * float(np.mean(whites)), 2) if whites else None}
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
        "loudness": loudness(path), "color": color,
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
    # --- quality bar (2026-12-19): measured reality cuts below-bar masters.
    # Only fields actually measured are judged, so synthetic unit fixtures
    # without stream data are not failed for data they never claimed.
    gates = (mode.config.get("quality", {}) or {}).get("gates", {})
    if gates.get("final_canvas_exact") and measured.get("width"):
        if (measured["width"], measured["height"]) != mode.canvas:
            findings.append({"level": "error", "code": "final-canvas",
                             "message": f"master {measured['width']}x{measured['height']}, "
                                        f"final canvas is {mode.canvas[0]}x{mode.canvas[1]} "
                                        f"(draft/upscale does not ship)"})
    if gates.get("subtitle_stream_required") and "subtitle_streams" in measured:
        if not measured["subtitle_streams"]:
            findings.append({"level": "error", "code": "subtitle-stream",
                             "message": "no soft caption stream in master"})
    if measured.get("audio_channels") is not None and "audio_channels" in measured:
        if measured["audio_channels"] < gates.get("audio_channels_min", 2):
            findings.append({"level": "error", "code": "audio-channels",
                             "message": f"{measured['audio_channels']} audio channel(s), "
                                        f"need >= {gates.get('audio_channels_min', 2)}"})
        if measured.get("audio_sample_rate", 0) < gates.get("audio_sample_rate_min", 48000):
            findings.append({"level": "error", "code": "audio-sample-rate",
                             "message": f"audio {measured.get('audio_sample_rate')} Hz, "
                                        f"need >= {gates.get('audio_sample_rate_min', 48000)}"})
    hook = measured.get("hook") or {}
    if mode.name == "short" and hook:
        if hook.get("events_first_6s", 0) < gates.get("hook_events_first_6s_min", 2):
            findings.append({"level": "warn", "code": "hook-events-6s",
                             "message": f"{hook.get('events_first_6s')} motion events in first 6s, "
                                        f"target >= {gates.get('hook_events_first_6s_min', 2)}"})
        if hook.get("events_first_12s", 0) < gates.get("hook_events_first_12s_min", 4):
            findings.append({"level": "warn", "code": "hook-events-12s",
                             "message": f"{hook.get('events_first_12s')} motion events in first 12s, "
                                        f"target >= {gates.get('hook_events_first_12s_min', 4)} "
                                        f"(detector count; declared triggers audited separately)"})
    dark_range = gates.get("dark_median_pct_range")
    if dark_range and measured.get("dark_median_pct") is not None:
        if not dark_range[0] <= measured["dark_median_pct"] <= dark_range[1]:
            findings.append({"level": "warn", "code": "dark-range",
                             "message": f"dark median {measured['dark_median_pct']}%, "
                                        f"house range {dark_range[0]}-{dark_range[1]}%"})
    color = measured.get("color") or {}
    if color.get("black_clip_pct") is not None and color["black_clip_pct"] > gates.get("black_clip_pct_max", 35):
        findings.append({"level": "warn", "code": "black-clipping",
                         "message": f"black clipping {color['black_clip_pct']}% of sampled pixels"})
    if color.get("white_clip_pct") is not None and color["white_clip_pct"] > gates.get("white_clip_pct_max", 8):
        findings.append({"level": "warn", "code": "white-clipping",
                         "message": f"white clipping {color['white_clip_pct']}% of sampled pixels"})
    if color.get("saturation_mean") is not None and color["saturation_mean"] > gates.get("saturation_mean_max", 0.45):
        findings.append({"level": "warn", "code": "saturation",
                         "message": f"mean saturation {color['saturation_mean']}, "
                                    f"house ceiling {gates.get('saturation_mean_max', 0.45)}"})
    verdict = "FAIL" if any(f["level"] == "error" for f in findings) else \
        "WARN" if findings else "PASS"
    return {"verdict": verdict, "findings": findings, "measured": measured}
