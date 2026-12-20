"""Storyloom v10 voice-performance gates (numpy only, deterministic).

Measures what Thanasis actually judged in v9: rate, real pauses,
pitch/energy colour changing with content, pace variation between
beats.  A monotone, pause-free delivery (the v9 shape) must FAIL
these gates by name; fixtures below prove it.  Thresholds come from
the v10 research (overall 145-160 wpm with pauses, articulation
160-178, sentence pauses 420-720 ms at reveals, F0 range several
semitones for expressive speech vs ~1-2 for flat TTS).
"""
from __future__ import annotations

import math

import numpy as np


def _frames(pcm: np.ndarray, sr: int, win_ms=40, hop_ms=20):
    win, hop = int(sr * win_ms / 1000), int(sr * hop_ms / 1000)
    if len(pcm) < win:
        return np.zeros((0, win)), hop
    idx = np.arange(0, len(pcm) - win + 1, hop)
    return pcm[idx[:, None] + np.arange(win)[None, :]], hop


def f0_track(pcm: np.ndarray, sr: int):
    """Autocorrelation F0 per 20 ms hop; returns (f0_hz, rms_db)."""
    x = pcm.astype(np.float64) / 32768.0 if pcm.dtype == np.int16 \
        else pcm.astype(np.float64)
    frames, _ = _frames(x, sr)
    if len(frames) == 0:
        return np.array([]), np.array([])
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    rms_db = 20 * np.log10(rms + 1e-9)
    lo, hi = int(sr / 400), int(sr / 70)      # 70-400 Hz voice band
    f0 = np.zeros(len(frames))
    window = np.hanning(frames.shape[1])
    for i, fr in enumerate(frames):
        if rms_db[i] < -48:
            continue
        fr = (fr - fr.mean()) * window
        corr = np.correlate(fr, fr, mode="full")[len(fr) - 1:]
        if corr[0] <= 0:
            continue
        seg = corr[lo:hi]
        lag = int(np.argmax(seg)) + lo
        if seg.max() / corr[0] > 0.55:       # periodic enough
            # parabolic interpolation around the peak
            if 0 < lag < len(corr) - 1:
                a, b, c = corr[lag - 1], corr[lag], corr[lag + 1]
                denom = a - 2 * b + c
                shift = 0.5 * (a - c) / denom if denom else 0.0
            else:
                shift = 0.0
            f0[i] = sr / (lag + shift)
    return f0, rms_db


def analyse(pcm: np.ndarray, sr: int, marks: list[dict],
            spans: list[dict] | None = None) -> dict:
    dur = len(pcm) / sr
    words = len(marks)
    span = marks[-1]["end_s"] - marks[0]["start_s"] if marks else dur
    gaps = [marks[i + 1]["start_s"] - marks[i]["end_s"]
            for i in range(len(marks) - 1)]
    if spans:
        # directed line spans: exact sentence silence, immune to
        # ASR word-boundary jitter (Chatterbox marks)
        line_gaps = [spans[i + 1]["start_s"] - spans[i]["end_s"]
                     for i in range(len(spans) - 1)]
    else:
        line_gaps = [marks[i + 1]["start_s"] - marks[i]["end_s"]
                     for i in range(len(marks) - 1)
                     if marks[i + 1]["line"] != marks[i]["line"]]
    # pause time from the waveform itself (silence runs >180 ms),
    # engine-independent: ASR marks inflate gaps, exact marks hide
    # comma pauses inside a word span
    x = pcm.astype(np.float64) / 32768.0 if pcm.dtype == np.int16 \
        else pcm.astype(np.float64)
    hop = int(sr * 0.01)
    nfr = len(x) // hop
    rms = np.sqrt(np.mean(x[:nfr * hop].reshape(nfr, hop) ** 2, axis=1)
                  + 1e-12)
    silent = rms < 10 ** (-48 / 20)
    pause_time, run = 0.0, 0
    for v in list(silent) + [False]:
        if v:
            run += 1
        else:
            if run * 0.01 > 0.18:
                pause_time += run * 0.01
            run = 0
    artic_span = max(span - pause_time, 0.01)
    f0, rms_db = f0_track(pcm, sr)
    hop_s = 0.02
    voiced = f0 > 0
    if voiced.sum() > 20:
        st = 12 * np.log2(f0[voiced] / np.median(f0[voiced]))
        f0_med = float(np.median(f0[voiced]))
        f0_range = float(np.percentile(st, 90) - np.percentile(st, 10))
        f0_sd = float(np.std(st))
        energy_sd = float(np.std(rms_db[voiced]))
    else:
        f0_med = f0_range = f0_sd = energy_sd = 0.0
    silence_share = float(np.mean(rms_db < -48)) if len(rms_db) else 0.0
    # per-line colour: rate, pitch, energy must move with content
    line_rows = []
    for ln in sorted({m["line"] for m in marks}):
        lm = [m for m in marks if m["line"] == ln]
        lspan = max(lm[-1]["end_s"] - lm[0]["start_s"], 0.01)
        a = int(lm[0]["start_s"] / hop_s)
        b = max(a + 1, int(lm[-1]["end_s"] / hop_s))
        lf = f0[a:b]
        lf = lf[lf > 0]
        le = rms_db[a:b][f0[a:b] > 0] if b <= len(rms_db) else np.array([])
        line_rows.append({
            "line": ln, "words": len(lm),
            "rate_wpm": round(len(lm) / (lspan / 60), 1),
            "f0_median_hz": round(float(np.median(lf)), 1) if len(lf) else 0.0,
            "energy_db": round(float(np.mean(le)), 2) if len(le) else 0.0,
        })
    rates = np.array([r["rate_wpm"] for r in line_rows], dtype=float)
    lf0 = np.array([r["f0_median_hz"] for r in line_rows if r["f0_median_hz"]])
    lenergy = np.array([r["energy_db"] for r in line_rows if r["energy_db"]])
    return {
        "duration_s": round(dur, 3), "words": words,
        "wpm_overall": round(words / (span / 60), 2) if span else 0,
        "wpm_articulation": round(words / (artic_span / 60), 2),
        "pause_ratio": round(pause_time / span, 4) if span else 0,
        "silence_share": round(silence_share, 4),
        "gaps_over_250ms": int(sum(1 for g in gaps if g > 0.25)),
        "max_gap_ms": round(1000 * max(gaps), 0) if gaps else 0,
        "sentence_gap_min_ms": round(1000 * min(line_gaps), 0) if line_gaps else 0,
        "sentence_gap_mean_ms": round(1000 * float(np.mean(line_gaps)), 0) if line_gaps else 0,
        "sentence_gap_max_ms": round(1000 * max(line_gaps), 0) if line_gaps else 0,
        "f0_median_hz": round(f0_med, 1),
        "f0_range_st_p90_p10": round(f0_range, 2),
        "f0_sd_st": round(f0_sd, 2),
        "energy_sd_db": round(energy_sd, 2),
        "line_rate_sd_wpm": round(float(np.std(rates)), 2) if len(rates) else 0,
        "line_rate_min_wpm": round(float(np.min(rates)), 1) if len(rates) else 0,
        "line_rate_max_wpm": round(float(np.max(rates)), 1) if len(rates) else 0,
        "line_f0_range_st": round(float(12 * math.log2(lf0.max() / lf0.min())), 2)
        if len(lf0) > 1 else 0.0,
        "line_energy_range_db": round(float(lenergy.max() - lenergy.min()), 2)
        if len(lenergy) > 1 else 0.0,
        "lines": line_rows,
    }


def validate(pcm: np.ndarray, sr: int, marks: list[dict],
             script_lines: list[str],
             spans: list[dict] | None = None) -> dict:
    m = analyse(pcm, sr, marks, spans=spans)
    failures = []

    def gate(name, ok, detail):
        if not ok:
            failures.append(f"{name}: {detail}")

    tokens = [t for line in script_lines for t in line.split()]
    gate("marks_exact", [x["word"] for x in marks] == tokens,
         f"{len(marks)} marks vs {len(tokens)} script tokens")
    gate("marks_monotonic",
         all(marks[i]["start_s"] < marks[i]["end_s"] <=
             marks[i + 1]["start_s"] + 0.001
             for i in range(len(marks) - 1)),
         "word marks overlap or run backwards")
    gate("wpm_overall_145_160", 145 <= m["wpm_overall"] <= 160,
         f"{m['wpm_overall']} wpm")
    gate("wpm_articulation_155_182", 155 <= m["wpm_articulation"] <= 182,
         f"{m['wpm_articulation']} wpm")
    gate("sentence_pauses_real", m["sentence_gap_min_ms"] >= 240,
         f"shortest sentence gap {m['sentence_gap_min_ms']}ms")
    gate("sentence_pauses_mean", m["sentence_gap_mean_ms"] >= 300,
         f"mean sentence gap {m['sentence_gap_mean_ms']}ms")
    gate("pause_not_a_hole", m["sentence_gap_max_ms"] <= 1100,
         f"longest sentence gap {m['sentence_gap_max_ms']}ms")
    gate("pause_ratio", 0.05 <= m["pause_ratio"] <= 0.28,
         f"{m['pause_ratio']}")
    gate("pitch_colour", m["f0_range_st_p90_p10"] >= 3.2,
         f"F0 p90-p10 {m['f0_range_st_p90_p10']} st (flat voice)")
    gate("pitch_variation", m["f0_sd_st"] >= 1.1,
         f"F0 sd {m['f0_sd_st']} st")
    gate("energy_variation", m["energy_sd_db"] >= 2.2,
         f"energy sd {m['energy_sd_db']} dB")
    gate("pace_varies_by_beat", m["line_rate_sd_wpm"] >= 3.5,
         f"line rate sd {m['line_rate_sd_wpm']} wpm")
    gate("colour_moves_with_content",
         m["line_f0_range_st"] >= 1.4 or m["line_energy_range_db"] >= 2.0,
         f"line F0 range {m['line_f0_range_st']} st, "
         f"energy range {m['line_energy_range_db']} dB")
    return {"passed": not failures, "failures": failures, "metrics": m}


def fixture_flat(sr: int = 24000):
    """v9-shaped failure: 180 wpm, no pauses, constant pitch/energy."""
    lines = ["Your body is inside this router signal moving now."] * 4
    marks, t = [], 0.0
    for ln, line in enumerate(lines, 1):
        for tok in line.split():
            marks.append({"word": tok, "start_s": round(t, 3),
                          "end_s": round(t + 0.30, 3), "line": ln})
            t += 1 / 3  # 180 wpm, 33 ms gaps
    dur = t + 0.2
    tt = np.arange(int(dur * sr)) / sr
    pcm = (0.35 * np.sin(2 * np.pi * 190 * tt)
           + 0.12 * np.sin(2 * np.pi * 380 * tt))
    return (pcm * 32767).astype(np.int16), sr, marks, lines


def fixture_no_pauses(sr: int = 24000):
    """Expressive pitch but sentences slammed together: must FAIL."""
    pcm, sr, marks, lines = fixture_flat(sr)
    tt = np.arange(len(pcm)) / sr
    f0 = 190 + 45 * np.sin(2 * np.pi * 0.7 * tt)
    phase = np.cumsum(2 * np.pi * f0 / sr)
    pcm = (0.35 * np.sin(phase) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.5 * tt))
           * 32767).astype(np.int16)
    return pcm, sr, marks, lines
