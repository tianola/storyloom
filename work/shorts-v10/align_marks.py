"""Forced-alignment word marks + ASR WER for a v10 voice wav.

faster-whisper (base.en, CPU int8) word timestamps, then a global
sequence alignment maps heard words onto exact script tokens inside
their directed line spans.  Script tokens the ASR missed get times
interpolated between neighbours inside the line span; the count of
interpolated tokens is reported, never hidden.  Used for Chatterbox
(no duration tensor) and to measure WER for every A/B candidate.
Kokoro final marks stay the exact duration-tensor marks.
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path


def norm(tok: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", tok.lower())


def align(wav: Path, script_lines: list[str], spans: list[dict],
          line_numbers: list[int]) -> dict:
    import wave as _wave
    import numpy as np
    with _wave.open(str(wav), "rb") as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    x /= 32768.0
    if sr != 16000:  # array input: faster-whisper decode_audio is
        # broken with av>=19 in this venv (see storyloom/asr_gate.py)
        x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * 16000 / sr)),
                      np.arange(len(x)), x).astype(np.float32)
    from faster_whisper import WhisperModel
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segments, _info = model.transcribe(
        x, word_timestamps=True, vad_filter=False,
        beam_size=5, language="en")
    heard = []
    for seg in segments:
        for w in seg.words or []:
            heard.append({"word": w.word.strip(),
                          "start_s": round(w.start, 3),
                          "end_s": round(w.end, 3),
                          "prob": round(w.probability, 3)})
    script_tokens = []
    for ln, line in zip(line_numbers, script_lines):
        for tok in line.split():
            script_tokens.append((ln, tok))
    # respelled tokens are heard as several words; expand for matching
    expand = {"IEEE": ["i", "triple", "e"],
              "802.11bf": ["eight", "oh", "two", "dot", "eleven", "b", "f"],
              "P1": ["p", "one"],
              "twenty-four": ["twenty", "four"],
              "twenty-five": ["twenty", "five"],
              "Wi-Fi": ["wi", "fi"],
              "occupancy-aware": ["occupancy", "aware"]}
    expected = []
    owner = []
    for i, (_ln, tok) in enumerate(script_tokens):
        bare = tok.strip(".,!?;:")
        words = expand.get(bare, [norm(tok)])
        expected.extend(words)
        owner.extend([i] * len(words))
    heard_expand = {"24": ["twenty", "four"], "2025": ["twenty", "twenty", "five"],
                    "802": ["eight", "oh", "two"], "11bf": ["eleven", "b", "f"],
                    "p1": ["p", "one"], "wifi": ["wi", "fi"],
                    "ieee": ["i", "triple", "e"]}
    heard_exp, heard_owner = [], []
    for hi, h in enumerate(heard):
        words = heard_expand.get(norm(h["word"]), [norm(h["word"])])
        heard_exp.extend(words)
        heard_owner.extend([hi] * len(words))
    heard_norm = heard_exp
    sm = difflib.SequenceMatcher(a=expected, b=heard_norm, autojunk=False)
    matched = {}
    for tag, i0, i1, j0, j1 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i1 - i0):
                matched.setdefault(owner[i0 + k], []).append(
                    heard[heard_owner[j0 + k]])
    span_by_line = {s["line"]: s for s in spans}
    marks, interpolated = [], 0
    for i, (ln, tok) in enumerate(script_tokens):
        if i in matched:
            start = matched[i][0]["start_s"]
            end = matched[i][-1]["end_s"]
        else:
            interpolated += 1
            span = span_by_line[ln]
            same = [j for j, (l2, _t) in enumerate(script_tokens)
                    if l2 == ln]
            frac0 = same.index(i) / len(same)
            frac1 = (same.index(i) + 1) / len(same)
            start = span["start_s"] + frac0 * (span["end_s"] - span["start_s"])
            end = span["start_s"] + frac1 * (span["end_s"] - span["start_s"])
        marks.append({"word": tok, "start_s": round(start, 3),
                      "end_s": round(max(end, start + 0.02), 3),
                      "line": ln})
    # clamp to directed line spans (breath/ASR jitter can pull a
    # mark into the pause before its line)
    for m in marks:
        span = span_by_line[m["line"]]
        m["start_s"] = round(max(m["start_s"], span["start_s"]), 3)
        m["end_s"] = round(min(max(m["end_s"], m["start_s"] + 0.02),
                               span["end_s"]), 3)
    # enforce monotonicity inside the audio
    for i in range(1, len(marks)):
        if marks[i]["start_s"] < marks[i - 1]["end_s"]:
            marks[i]["start_s"] = marks[i - 1]["end_s"]
            marks[i]["end_s"] = max(marks[i]["end_s"],
                                    marks[i]["start_s"] + 0.02)
    # WER on expanded expected vs heard
    ops = sm.get_opcodes()
    errors = sum(max(i1 - i0, j1 - j0) for tag, i0, i1, j0, j1 in ops
                 if tag != "equal")
    wer = errors / max(len(expected), 1)
    return {"marks": marks, "heard": heard,
            "transcript": " ".join(h["word"] for h in heard),
            "wer": round(wer, 4), "interpolated_tokens": interpolated,
            "expected_words": len(expected), "heard_words": len(heard)}


def main() -> int:
    wav, meta_path, out_path = (Path(sys.argv[1]), Path(sys.argv[2]),
                                Path(sys.argv[3]))
    meta = json.loads(meta_path.read_text("utf-8"))
    result = align(wav, meta["script"], meta["spans"], meta["lines"])
    out_path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"ALIGN_OK wer={result['wer']} "
          f"interpolated={result['interpolated_tokens']}/"
          f"{len(result['marks'])} transcript={result['transcript']!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
