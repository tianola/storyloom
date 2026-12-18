"""Motion events and still runs from a frame-difference series (pure).

The measurement method, documented once so before/after numbers are the same
measurement: the master is decoded at 10 fps, scaled to 320x180 greyscale,
block-averaged 5x5 to 64x36 (the shared film grain otherwise reads as motion
everywhere — a frozen frame scores ~0.7 mean-abs at full res), and two
difference series are taken from the block frames:

* lag-1 (0.1 s) for *events*: a local peak over the contract threshold with a
  0.3 s refractory is a visual event (a cut, a reveal, a transform landing).
* lag-5 (0.5 s) for *stillness*: a sample under the still threshold means the
  picture half a second later is the same picture; consecutive still samples
  are a still run.

Thresholds live in style.json (`fern_grade.keyframes`); this module only
turns a series into events, runs and per-shot verdicts.
"""
from __future__ import annotations

import statistics


def block_average(frames, block=5):
    """[[[grey]]] -> block-averaged frames (grain killer). Pure lists."""
    out = []
    for frame in frames:
        h = len(frame) // block * block
        w = len(frame[0]) // block * block if frame else 0
        rows = []
        for y in range(0, h, block):
            row = []
            for x in range(0, w, block):
                total = sum(frame[y + dy][x + dx]
                            for dy in range(block) for dx in range(block))
                row.append(total / (block * block))
            rows.append(row)
        out.append(rows)
    return out


def diff_series(frames, lag=1):
    """Mean absolute difference between frames `lag` apart."""
    out = []
    for a, b in zip(frames, frames[lag:]):
        total, count = 0.0, 0
        for row_a, row_b in zip(a, b):
            for va, vb in zip(row_a, row_b):
                total += abs(float(va) - float(vb))
                count += 1
        out.append(total / count if count else 0.0)
    return out


def motion_events(diffs, fps=10.0, threshold=2.0, refractory_s=0.3):
    """[(time_s, peak_diff)] local peaks over threshold, refractory-spaced."""
    events = []
    refractory = max(1, round(refractory_s * fps))
    i = 1
    while i < len(diffs) - 1:
        if diffs[i] > threshold and diffs[i] >= diffs[i - 1] and diffs[i] >= diffs[i + 1]:
            events.append((round((i + 1) / fps, 3), round(float(diffs[i]), 3)))
            i += refractory
        else:
            i += 1
    return events


def still_runs(diffs, fps=10.0, threshold=0.5, lag=5):
    """[(start_s, seconds)] runs of still samples in a lag-`lag` series.

    A run of n still samples covers n/fps seconds of picture that does not
    change over the lag window; the run's start is its first sample's time.
    """
    runs = []
    start = None
    for i, d in enumerate(diffs):
        if d < threshold:
            if start is None:
                start = i
        elif start is not None:
            runs.append((round(start / fps, 3), round((i - start) / fps, 3)))
            start = None
    if start is not None:
        runs.append((round(start / fps, 3), round((len(diffs) - start) / fps, 3)))
    return runs


def still_summary(diffs, fps=10.0, threshold=0.5, lag=5):
    """{still_share, max_still_s, median_run_s, runs, runs_over_2s}."""
    runs = still_runs(diffs, fps, threshold, lag)
    lengths = [seconds for _, seconds in runs]
    still_samples = sum(1 for d in diffs if d < threshold)
    return {"still_share": round(still_samples / len(diffs), 4) if diffs else None,
            "max_still_s": max(lengths) if lengths else 0.0,
            "median_run_s": round(statistics.median(lengths), 3) if lengths else 0.0,
            "runs": len(runs),
            "runs_over_2s": sum(1 for s in lengths if s > 2.0)}


def per_shot_still(diffs, shots, fps=10.0, threshold=0.5, lag=5, max_still_s=2.0):
    """Still verdicts inside each storyboard shot (sliding window per shot).

    `shots`: [{beat, index, start, end, declared_hold}]. A still run is
    clipped to the shot it sits in — a run crossing a cut is two shorter
    stills, not one long one. -> [{**shot, still_share, max_still_s, warn}]
    where warn is an undeclared still over `max_still_s`.
    """
    out = []
    for shot in shots:
        a = max(0, int(shot["start"] * fps))
        b = min(len(diffs), int(shot["end"] * fps))
        window = diffs[a:b]
        runs = still_runs(window, fps, threshold, lag)
        longest = max((s for _, s in runs), default=0.0)
        out.append({**shot,
                    "still_share": round(sum(1 for d in window if d < threshold)
                                         / len(window), 4) if window else None,
                    "max_still_s": longest,
                    "warn": bool(longest > max_still_s
                                 and not shot.get("declared_hold"))})
    return out
