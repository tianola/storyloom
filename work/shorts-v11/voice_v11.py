"""Storyloom v11 voice: Kokoro am_michael natural, paragraph groups.

Thanasis chose the kokoro-michael-natural sample on 2026-12-21
(am_michael, speed 1.00, per-line, trim 80 ms, peak -1.5 dB, no
DSP).  The full voice keeps that exact voice/speed/no-DSP recipe,
but synthesises in paragraph/beat groups instead of 27 isolated
lines, so identity, breath and intention continue across sentences
and punctuation pauses come from the model itself.  Between groups
there is one structural pause (turn of thought), sized by the
narrative joint, not a metronome.  No rubberband, no pitch/gain
direction, no shaped breath, no EQ: emotion is whatever the chosen
voice does with the words and punctuation, judged by Thanasis
listening -- metrics below are sanity only, never proof of
naturalness.

Outputs work/wifi-sensing-v11/voice-en.wav + word_marks-en.json
(exact duration-tensor marks) + voice-meta.json + voice-report.json
(ASR WER + sanity).  Local model only; no downloads.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools"))

import voice_synth as vs  # noqa: E402  (tts_line/script_lines/trim/wav)

OUT = REPO / "work/wifi-sensing-v11"
VOICE = "am_michael"
SPEED = 1.0
TRIM_KEEP_MS = 80          # exactly as the chosen sample
PEAK_DB = -1.5             # exactly as the chosen sample

# Paragraph/beat groups: one continuous intention each.
# (lines, pause_after_ms, why this joint)
GROUPS = [
    ([1, 2, 3], 620, "hook, question, answer: one arc, then turn"),
    ([4, 5, 6], 520, "mechanism named CSI, short joint to demo"),
    ([7, 8, 9, 10], 680, "what it already does; breath before push"),
    ([11, 12, 13, 14], 560, "researchers/MIT/wall/caveat together"),
    ([15, 16, 17, 18], 600, "CMU/array/lab limits, then relief"),
    ([19, 20, 21, 22], 560, "relief, standard, exchange named"),
    ([23, 24, 25, 26, 27], 0, "consequence, payoff, final question"),
]


def synth_groups():
    from word_marks import spoken_line, timed_engine, word_marks
    engine = timed_engine(REPO / "models/kokoro/kokoro-v1.0.onnx",
                          REPO / "models/kokoro/voices-v1.0.bin")
    lines = vs.script_lines()
    assert len(lines) == 27, len(lines)
    parts, marks, spans, group_rows = [], [], [], []
    offset = 0.0
    for gi, (idxs, pause_ms, why) in enumerate(GROUPS):
        # respelled TTS text per line, joined as one paragraph;
        # token spans map back to script tokens line by line
        tts_parts, token_owner = [], []   # (line, script_token, a, b)
        cursor = 0
        for ln in idxs:
            tts, spans_tts = vs.tts_line(lines[ln - 1])
            tts_parts.append(tts)
            for tok, (a, b) in zip(lines[ln - 1].split(), spans_tts):
                token_owner.append((ln, tok, cursor + a, cursor + b))
            cursor += len(tts.split())
        text = " ".join(tts_parts)
        pcm, spoken = spoken_line(engine, text, VOICE, SPEED)
        tts_marks = word_marks(engine, text, spoken)
        assert len(tts_marks) == cursor, (len(tts_marks), cursor)
        # trim group edges exactly like the sample (keep 80 ms)
        x = pcm.astype(np.float64)
        peak = np.max(np.abs(x)) or 1.0
        above = np.where(np.abs(x) > peak * 10 ** (-48 / 20))[0]
        keep = int(vs.SR * TRIM_KEEP_MS / 1000)
        head = max(0, int(above[0]) - keep)
        tail = min(len(x), int(above[-1]) + keep)
        trimmed = x[head:tail]
        shift = head / vs.SR
        g_start = offset
        for ln, tok, a, b in token_owner:
            marks.append({
                "word": tok, "line": ln,
                "start_s": round(offset + tts_marks[a][1] - shift, 3),
                "end_s": round(offset + tts_marks[b - 1][2] - shift, 3)})
        # per-line spans from marks (for captions/QC cues)
        for ln in idxs:
            lm = [m for m in marks if m["line"] == ln]
            spans.append({"line": ln, "start_s": lm[0]["start_s"],
                          "end_s": lm[-1]["end_s"], "group": gi + 1})
        parts.append(trimmed)
        offset += len(trimmed) / vs.SR
        group_rows.append({"group": gi + 1, "lines": idxs,
                           "start_s": round(g_start, 3),
                           "end_s": round(offset, 3),
                           "pause_after_ms": pause_ms, "why": why})
        print(f"group {gi+1} L{idxs[0]}-L{idxs[-1]} "
              f"dur={len(trimmed)/vs.SR:.2f}s pause={pause_ms}ms",
              flush=True)
        if pause_ms:
            parts.append(np.zeros(int(vs.SR * pause_ms / 1000)))
            offset += pause_ms / 1000
    full = np.concatenate(parts)
    # peak-normalise only, exactly like the sample (-1.5 dB)
    peak = np.max(np.abs(full)) or 1.0
    full = full * (10 ** (PEAK_DB / 20) * 32767 / peak)
    return full.astype(np.int16), marks, spans, group_rows, lines


def sanity(pcm, marks, lines) -> dict:
    """Sanity only: words/marks/clipping/gaps.  NOT naturalness."""
    failures = []
    script_tokens = [t for l in lines for t in l.split()]
    if [m["word"] for m in marks] != script_tokens:
        failures.append("marks tokens != script tokens")
    if any(marks[i + 1]["start_s"] < marks[i]["start_s"]
           for i in range(len(marks) - 1)):
        failures.append("marks not monotonic")
    gaps = [round(marks[i + 1]["start_s"] - marks[i]["end_s"], 3)
            for i in range(len(marks) - 1)]
    if gaps and max(gaps) > 1.2:
        failures.append(f"word gap {max(gaps)}s > 1.2s")
    peak = float(np.max(np.abs(pcm.astype(np.float64)))) / 32767
    if peak > 0.99:
        failures.append(f"peak {peak:.3f} clipping risk")
    span = marks[-1]["end_s"] - marks[0]["start_s"]
    wpm = len(marks) / (span / 60)
    if not 115 <= wpm <= 170:
        failures.append(f"wpm {wpm:.1f} outside sanity 115-170")
    return {"passed": not failures, "failures": failures,
            "wpm": round(wpm, 2), "words": len(marks),
            "max_word_gap_s": max(gaps) if gaps else 0,
            "peak": round(peak, 4),
            "note": "sanity only; naturalness judged by Thanasis"}


def main() -> int:
    pcm, marks, spans, groups, lines = synth_groups()
    OUT.mkdir(parents=True, exist_ok=True)
    vs.write_wav(OUT / "voice-en.wav", pcm)
    duration = round(len(pcm) / vs.SR, 3)
    rows = [{"id": f"L{s['line']:02d}", "text": lines[s["line"] - 1],
             "start_s": s["start_s"], "end_s": s["end_s"],
             "group": s["group"]} for s in spans]
    san = sanity(pcm, marks, lines)
    (OUT / "word_marks-en.json").write_text(json.dumps(
        {"voice": f"kokoro-{VOICE}-natural-groups", "speed": SPEED,
         "wpm": san["wpm"], "sample_rate": vs.SR,
         "duration_s": duration, "marks": marks, "lines": rows},
        indent=1), encoding="utf-8")
    (OUT / "voice-meta.json").write_text(json.dumps(
        {"candidate": "kokoro_am_michael_natural", "voice": VOICE,
         "speed": SPEED, "dsp": "none", "groups": groups,
         "spans": spans, "script": lines, "duration_s": duration},
        indent=1), encoding="utf-8")
    # ASR intelligibility (words only, not naturalness)
    from storyloom.asr_gate import run_gate
    # cue windows clamped at neighbour midpoints: lines inside a
    # paragraph group are continuous, padding would double-count
    cues = []
    for i, s in enumerate(spans):
        lo = 0.0 if i == 0 else (spans[i - 1]["end_s"]
                                 + s["start_s"]) / 2
        hi = (s["end_s"] + 0.35 if i == len(spans) - 1 else
              (s["end_s"] + spans[i + 1]["start_s"]) / 2)
        cues.append((lo, hi, lines[s["line"] - 1]))
    asr = run_gate(OUT / "voice-en.wav", "\n".join(lines), cues=cues)
    asr_d = asr if isinstance(asr, dict) else asr.__dict__
    report = {"engine": "kokoro_am_michael_natural", "voice": VOICE,
              "speed": SPEED, "dsp": "none",
              "recipe": "chosen sample recipe; paragraph groups; "
                        "trim 80ms; peak -1.5dB; no rubberband/"
                        "breath/EQ/pitch/gain direction",
              "duration_s": duration, "groups": groups,
              "sanity": san,
              "wer": float(asr_d.get("wer", 1)),
              "wer_detail": {k: str(v)[:500]
                             for k, v in asr_d.items()}}
    (OUT / "voice-report.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(f"VOICE_V11_OK dur={duration}s wpm={san['wpm']} "
          f"wer={report['wer']} sanity={san['passed']} "
          f"max_gap={san['max_word_gap_s']}s")
    for f in san["failures"]:
        print("  SANITY FAIL", f)
    return 0 if san["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
