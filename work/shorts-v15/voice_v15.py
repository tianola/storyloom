"""Storyloom v13 voice: Kokoro am_michael natural, beat groups.

v13 changes ONLY script/voice/timing/captions plus the minimal
labels/HUD/anchors/gates that depend on the script (Thanasis
2026-12-21).  The script is the approved 27-line / 223-word
ripple plant-payoff draft, used exactly; captions equal it.

Thanasis chose the kokoro-michael-natural sample on 2026-12-21
(am_michael, speed 1.00, per-line, trim 80 ms, peak -1.5 dB, no
DSP).  The full voice keeps that exact voice/speed/no-DSP recipe,
but synthesises in sentence units: the v13 script is short
sentences, questions and reveals, and a measured probe showed
Kokoro gives only 50-100 ms between sentences inside a paragraph
(ellipsis adds only ~50-140 ms), which is exactly the missing
pauses/emphasis Thanasis flagged.  Each sentence is therefore
synthesised as one unit (same voice/speed/trim, no DSP) and the
pause after it is designed by the joint: list fragments stay
staccato, questions hang, reveals/turns hold longer.  Script and
captions are unchanged; only the silence between sentences is
directed, as group pauses were in v11.  No rubberband, no pitch/gain
direction, no shaped breath, no EQ: emotion is whatever the chosen
voice does with the words and punctuation, judged by Thanasis
listening -- metrics below are sanity only, never proof of
naturalness.

Outputs work/wifi-sensing-v15/voice-en.wav + word_marks-en.json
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

OUT = REPO / "work/wifi-sensing-v15"
VOICE = "am_michael"
SPEED = 1.25  # calibrated probe: 1.0=90.953s speech, 1.25=75.602s (+20.3% articulation); 1.27 gave clean-voice ASR WER 4.04% (function words swallowed), so 1.25 is the fastest intelligible calibrated point, still >=+20% total wpm with pauses /1.20
PAUSE_SCALE = 1.0 / 1.20  # designed pauses scale with speech so emphasis stays proportional, not erased
TRIM_KEEP_MS = 80          # exactly as the chosen sample
PEAK_DB = -1.5             # exactly as the chosen sample

# Sentence units + designed pause after each sentence.
# PAUSES[(line, sentence_no)] = (pause_after_ms, why this joint).
# Sized by joint, not a metronome: list fragment 140-180 ms,
# plain sentence 200-280, question hang 280-380, reveal/turn
# 420-560.  Audible word gap = pause + trim/model tail (~0-90 ms),
# always under the 1.2 s sanity gate.
PAUSES = {
    (1, 1): (200, "Wait. beat before the hook question"),
    (1, 2): (420, "hook question hangs before the ripple plant"),
    (2, 1): (240, "ripple planted, then the home question"),
    (2, 2): (280, "home question hangs, answer snaps: no camera"),
    (3, 1): (200, "no camera, then the mechanism"),
    (3, 2): (380, "body disturbs waves; turn to reflections"),
    (4, 1): (140, "bounce list staccato: walls"),
    (4, 2): (140, "bounce list staccato: furniture"),
    (4, 3): (140, "bounce list staccato: floors"),
    (4, 4): (340, "and off you: list lands on the viewer, then receiver"),
    (5, 1): (220, "receiver measures pattern, then its name"),
    (6, 1): (280, "function named in full, hold before CSI"),
    (6, 2): (460, "CSI reveal holds before the walk demo"),
    (7, 1): (180, "walk across the room, then the jump"),
    (7, 2): (340, "pattern jumps; contrast: stand still"),
    (8, 1): (240, "stand still, then breathing"),
    (8, 2): (420, "breathing moves it; turn to what already exists"),
    (9, 1): (280, "motion alerts already; then no lens"),
    (10, 1): (180, "no lens, staccato negation"),
    (10, 2): (180, "no microphone, staccato negation"),
    (10, 3): (560, "just a changing pattern; long hold before re-hook"),
    (11, 1): (340, "re-hook question hangs before MIT answer"),
    (12, 1): (240, "walking skeleton, then through a wall"),
    (13, 1): (200, "through a wall, then cameras saw nothing"),
    (13, 2): (420, "cameras saw nothing; caveat next"),
    (14, 1): (280, "not your router: correction lands"),
    (14, 2): (500, "custom radio weaker; hold before real Wi-Fi"),
    (15, 1): (280, "twenty-four regions, then the 3+3 setup"),
    (16, 1): (200, "three sent, then three listened"),
    (16, 2): (420, "setup complete; limits next"),
    (17, 1): (200, "one lab room, then not your living room"),
    (17, 2): (280, "not your living room; conditions next"),
    (18, 1): (180, "training, condition list"),
    (18, 2): (180, "exact placement, condition list"),
    (18, 3): (300, "access to the signal; relief next"),
    (19, 1): (260, "so no: relief beat"),
    (19, 2): (560, "not filming you; hold before why care now"),
    (20, 1): (300, "why care now question hangs"),
    (20, 2): (280, "September 2025 standard; function next"),
    (21, 1): (280, "presence without a picture; name next"),
    (22, 1): (460, "IEEE 802.11bf named; hold before uses"),
    (23, 1): (340, "uses listed; cost next"),
    (24, 1): (560, "sleep, leave, return; hold before payoff"),
    (25, 1): (380, "camera was never the only way; ripple returns"),
    (26, 1): (340, "remember the ripple question hangs"),
    (26, 2): (260, "it returned changed, then the room sensor"),
    (26, 3): (380, "room became the sensor; final questions"),
    (27, 1): (300, "who gets that pattern question hangs"),
    (27, 2): (0, "who controls the switch: end"),
}


def sentence_units(lines):
    """Split each script line into sentences (tokens ending .?!).

    Returns [(line, sentence_no, sentence_text)] in script order.
    The script itself is never altered; this only chooses the
    synthesis unit and where directed silence may sit."""
    units = []
    for ln, line in enumerate(lines, 1):
        cur, no = [], 1
        for tok in line.split():
            cur.append(tok)
            if tok[-1] in ".?!":
                units.append((ln, no, " ".join(cur)))
                cur, no = [], no + 1
        if cur:
            units.append((ln, no, " ".join(cur)))
    return units


def synth_units():
    from word_marks import spoken_line, timed_engine, word_marks
    engine = timed_engine(REPO / "models/kokoro/kokoro-v1.0.onnx",
                          REPO / "models/kokoro/voices-v1.0.bin")
    lines = vs.script_lines()
    assert len(lines) == 27, len(lines)
    parts, marks, spans, group_rows = [], [], [], []
    offset = 0.0
    units = sentence_units(lines)
    assert len(units) == len(PAUSES), (len(units), len(PAUSES))
    for gi, (ln, sno, sentence) in enumerate(units):
        pause_ms, why = PAUSES[(ln, sno)]
        pause_ms = round(pause_ms * PAUSE_SCALE)
        # respelled TTS text for this sentence; token spans map
        # back to the exact script tokens of this line
        text, spans_tts = vs.tts_line(sentence)
        token_owner = [(ln, tok, a, b) for tok, (a, b)
                       in zip(sentence.split(), spans_tts)]
        cursor = len(text.split())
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
        # per-line spans are built after all units (below)
        parts.append(trimmed)
        offset += len(trimmed) / vs.SR
        group_rows.append({"group": gi + 1, "lines": [ln],
                           "sentence": sno, "text": sentence,
                           "start_s": round(g_start, 3),
                           "end_s": round(offset, 3),
                           "pause_after_ms": pause_ms, "why": why})
        print(f"unit {gi+1} L{ln:02d}.{sno} "
              f"dur={len(trimmed)/vs.SR:.2f}s pause={pause_ms}ms",
              flush=True)
        if pause_ms:
            parts.append(np.zeros(int(vs.SR * pause_ms / 1000)))
            offset += pause_ms / 1000
    for ln in range(1, 28):
        lm = [m for m in marks if m["line"] == ln]
        spans.append({"line": ln, "start_s": lm[0]["start_s"],
                      "end_s": lm[-1]["end_s"],
                      "group": next(g["group"] for g in group_rows
                                    if g["lines"] == [ln])})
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
    if not 152.3 <= wpm <= 175:
        failures.append(f"wpm {wpm:.1f} below +20% target 152.3 (v14 126.9) or above 175")
    return {"passed": not failures, "failures": failures,
            "wpm": round(wpm, 2), "words": len(marks),
            "max_word_gap_s": max(gaps) if gaps else 0,
            "peak": round(peak, 4),
            "note": "sanity only; naturalness judged by Thanasis"}


def main() -> int:
    pcm, marks, spans, groups, lines = synth_units()
    OUT.mkdir(parents=True, exist_ok=True)
    vs.write_wav(OUT / "voice-en.wav", pcm)
    duration = round(len(pcm) / vs.SR, 3)
    rows = [{"id": f"L{s['line']:02d}", "text": lines[s["line"] - 1],
             "start_s": s["start_s"], "end_s": s["end_s"],
             "group": s["group"]} for s in spans]
    san = sanity(pcm, marks, lines)
    (OUT / "word_marks-en.json").write_text(json.dumps(
        {"voice": f"kokoro-{VOICE}-natural-sentence-units", "speed": SPEED,
         "wpm": san["wpm"], "sample_rate": vs.SR,
         "duration_s": duration, "marks": marks, "lines": rows},
        indent=1), encoding="utf-8")
    (OUT / "voice-meta.json").write_text(json.dumps(
        {"candidate": "kokoro_am_michael_natural", "voice": VOICE,
         "speed": SPEED, "pause_scale": PAUSE_SCALE, "dsp": "none", "groups": groups,
         "spans": spans, "script": lines, "duration_s": duration},
        indent=1), encoding="utf-8")
    # ASR intelligibility (words only, not naturalness)
    from storyloom.asr_gate import run_gate
    # cue windows clamped at neighbour midpoints so padding
    # cannot double-count the neighbouring line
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
              "speed": SPEED, "pause_scale": PAUSE_SCALE, "dsp": "none",
              "recipe": "chosen sample recipe; v15 calibrated speed, sentence units + designed pauses scaled /1.20; "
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
    print(f"VOICE_V15_OK dur={duration}s wpm={san['wpm']} "
          f"wer={report['wer']} sanity={san['passed']} "
          f"max_gap={san['max_word_gap_s']}s")
    for f in san["failures"]:
        print("  SANITY FAIL", f)
    return 0 if san["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
