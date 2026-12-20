"""Storyloom v9 voice: Kokoro af_heart at ~180 wpm, no time-stretch.

Speed is achieved only through the Kokoro speed parameter (the v6
x0.92 atempo is abolished).  Calibration: synth all lines, measure
wpm from the exact word marks (first word start to last word end),
rescale speed, repeat until 177-183 wpm.  Word marks come from the
model duration tensor via tools/word_marks.py, so captions, anchors
and alignment all read the same clock.

TTS respellings change token count (IEEE -> "I triple E"); marks for
a respelled span are collapsed back onto the single script token so
script/captions keep correct spelling and token equality holds.
"""
from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO))

VOICE = "af_heart"
TARGET_WPM = 180.0
WPM_BAND = (177.0, 183.0)
# script token -> TTS input (pronunciation.py principle: TTS only)
RESPELL = {
    "IEEE": "I triple E",
    "802.11bf": "eight oh two dot eleven B F",
    "P1": "P one",  # protagonist wave id, illustrative label
}


def tts_line(line: str) -> tuple[str, list[tuple[int, int]]]:
    """Return (tts_text, spans) where spans map script token index ->
    (tts_token_start, tts_token_end_exclusive)."""
    out: list[str] = []
    spans: list[tuple[int, int]] = []
    for tok in line.split():
        bare = tok.strip(".,!?;:")
        suffix = tok[len(tok.rstrip(".,!?;:")):]
        if bare in RESPELL:
            repl = RESPELL[bare].split()
            if suffix:
                repl[-1] = repl[-1] + suffix
            spans.append((len(out), len(out) + len(repl)))
            out.extend(repl)
        else:
            spans.append((len(out), len(out) + 1))
            out.append(tok)
    return " ".join(out), spans


def synth_all(engine, lines: list[str], speed: float):
    """Synth every line; return (pcm_int16, marks, line_rows)."""
    import numpy as np
    from word_marks import spoken_line, word_marks

    pcm_parts, marks, rows = [], [], []
    offset = 0.0
    for i, line in enumerate(lines):
        tts, spans = tts_line(line)
        pcm, spoken = spoken_line(engine, tts, VOICE, speed)
        tts_marks = word_marks(engine, tts, spoken)
        script_tokens = line.split()
        assert len(spans) == len(script_tokens)
        for tok, (a, b) in zip(script_tokens, spans):
            start = tts_marks[a][1] + offset
            end = tts_marks[b - 1][2] + offset
            marks.append({"word": tok, "start_s": round(start, 3),
                          "end_s": round(max(end, start + 0.02), 3),
                          "line": i + 1})
        dur = len(pcm) / 24000.0
        rows.append({"id": f"L{i + 1:02d}", "text": line, "tts": tts,
                     "start_s": round(offset, 3),
                     "end_s": round(offset + dur, 3),
                     "samples": int(len(pcm))})
        pcm_parts.append(pcm)
        offset += dur
    return np.concatenate(pcm_parts), marks, rows


def measure_wpm(marks: list[dict]) -> float:
    span = marks[-1]["end_s"] - marks[0]["start_s"]
    return len(marks) / (span / 60.0)


def write_wav(path: Path, pcm, sr: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.astype("<i2").tobytes())


def main() -> int:
    from word_marks import timed_engine

    script_path = HERE / "script" / "script-en.txt"
    lines = [l.strip() for l in script_path.read_text("utf-8").splitlines()
             if l.strip()]
    engine = timed_engine(REPO / "models/kokoro/kokoro-v1.0.onnx",
                          REPO / "models/kokoro/voices-v1.0.bin")
    speed = 1.25  # v9 script measured 176.61 wpm @1.225 -> ~180.2 @1.25
    for attempt in range(5):
        pcm, marks, rows = synth_all(engine, lines, speed)
        wpm = measure_wpm(marks)
        print(f"attempt {attempt} speed={speed:.4f} wpm={wpm:.2f} "
              f"words={len(marks)} voice_s={len(pcm) / 24000:.3f}",
              flush=True)
        if WPM_BAND[0] <= wpm <= WPM_BAND[1]:
            break
        speed *= TARGET_WPM / wpm  # higher Kokoro speed = faster (measured)
    else:
        print("VOICE_CALIBRATION_FAIL wpm outside band")
        return 3
    out = REPO / "work/wifi-sensing-v9"
    write_wav(out / "voice-en.wav", pcm)
    (out / "word_marks-en.json").write_text(json.dumps(
        {"voice": VOICE, "speed": round(speed, 4), "wpm": round(wpm, 2),
         "sample_rate": 24000, "duration_s": round(len(pcm) / 24000, 3),
         "marks": marks, "lines": rows}, indent=1), encoding="utf-8")
    print(f"VOICE_OK speed={speed:.4f} wpm={wpm:.2f} "
          f"duration_s={len(pcm) / 24000:.3f} first_word="
          f"{marks[0]['start_s']} last_end={marks[-1]['end_s']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
