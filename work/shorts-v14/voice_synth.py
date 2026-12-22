"""Storyloom v13 shared helpers: respelling, trim, wav IO.

Every candidate engine receives the same script lines, the same
respellings and the same voice_direction rows.  Model trailing
silence is trimmed, then the directed pause is inserted exactly, so
the silence the listener hears is the directed silence.  Breath is
a soft shaped-noise inhale at -30 dB under the line peak, placed
inside the pause only where direction says the body breathes; the
Turbo candidate uses its native [breath] tag instead.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))


SR = 24000
# Respelling is pronunciation only: marks/captions keep the exact
# script token.  Acronyms are spelled letter by letter so Kokoro
# cannot swallow them as words; the standard number is spoken as
# digits.  Wi-Fi / 2025 are left to the model and checked by ASR.
RESPELL = {"IEEE": "I triple E",
           "802.11bf": "eight oh two dot eleven B F",
           "CSI": "C S I",
           "MIT": "M I T"}


def tts_line(line: str) -> tuple[str, list[tuple[int, int]]]:
    out, spans = [], []
    for tok in line.split():
        bare = tok.strip(".,!?;:")
        suffix = tok[len(tok.rstrip(".,!?;:")):]
        if bare in RESPELL:
            repl = RESPELL[bare].split()
            if suffix:
                repl[-1] += suffix
            spans.append((len(out), len(out) + len(repl)))
            out.extend(repl)
        else:
            spans.append((len(out), len(out) + 1))
            out.append(tok)
    return " ".join(out), spans


def script_lines() -> list[str]:
    return [l.strip() for l in
            (HERE / "script/script-en.txt").read_text("utf-8").splitlines()
            if l.strip()]


def trim_silence(pcm: np.ndarray, sr: int = SR, thresh_db=-48.0,
                 keep_ms=50) -> np.ndarray:
    x = pcm.astype(np.float64)
    if len(x) == 0:
        return pcm
    peak = np.max(np.abs(x)) or 1.0
    thresh = peak * 10 ** (thresh_db / 20)
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return pcm
    keep = int(sr * keep_ms / 1000)
    a = max(0, idx[0] - keep)
    b = min(len(x), idx[-1] + keep)
    return pcm[a:b]


def breath_pcm(sr: int, dur_s: float, peak: float, seed: int) -> np.ndarray:
    """Soft inhale: lowpassed noise, slow attack, no click."""
    rng = np.random.default_rng(seed)
    n = int(sr * dur_s)
    noise = rng.standard_normal(n)
    # two one-pole lowpasses ~ breath band, no hiss edge
    for alpha in (0.18, 0.10):
        out = np.empty_like(noise)
        acc = 0.0
        for i, v in enumerate(noise):
            acc += alpha * (v - acc)
            out[i] = acc
        noise = out
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * np.clip(t, 0, 1)) ** 1.5
    env[: int(sr * 0.03)] *= np.linspace(0, 1, int(sr * 0.03))
    x = noise * env
    x /= (np.max(np.abs(x)) or 1.0)
    return (x * peak).astype(np.float64)


def assemble(line_pcms: list[np.ndarray], rows: list[dict],
             sr: int = SR, breath: bool = True,
             gains_db: list[float] | None = None):
    """Trim, gain, directed pause, breath -> (pcm_int16, line_spans)."""
    parts, spans = [], []
    offset = 0.0
    for i, (pcm, row) in enumerate(zip(line_pcms, rows)):
        pcm = trim_silence(pcm.astype(np.float64), sr)
        if gains_db is not None and gains_db[i]:
            pcm = pcm * 10 ** (gains_db[i] / 20)
        peak = np.max(np.abs(pcm)) or 1.0
        if breath and row["breath_before"] and i > 0:
            # breath lives in the previous pause: shorten the silence
            # already appended by replacing its tail with the inhale
            pause_prev = rows[i - 1]["pause_after_ms"] / 1000
            bdur = min(0.38, max(0.18, pause_prev - 0.14))
            b = breath_pcm(sr, bdur, peak * 10 ** (-30 / 20),
                           seed=7000 + row["line"])
            silence = parts[-1]
            nb = min(len(b), len(silence) - int(sr * 0.06))
            if nb > sr * 0.1:
                silence[-nb - int(sr * 0.06):-int(sr * 0.06)] += b[-nb:]
        start = offset
        parts.append(pcm)
        offset += len(pcm) / sr
        spans.append({"line": row["line"], "start_s": round(start, 3),
                      "end_s": round(offset, 3),
                      "emotion": row["emotion"],
                      "pause_after_ms": row["pause_after_ms"]})
        if i < len(line_pcms) - 1:
            pause = row["pause_after_ms"] / 1000
            parts.append(np.zeros(int(sr * pause)))
            offset += pause
    full = np.concatenate(parts)
    peak = np.max(np.abs(full))
    if peak > 32000:
        full = full * (32000 / peak)
    return full.astype(np.int16), spans


def write_wav(path: Path, pcm: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.astype("<i2").tobytes())


def read_wav(path: Path):
    with wave.open(str(path), "rb") as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), \
            w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    dtype = {2: "<i2", 4: "<i4"}[sw]
    x = np.frombuffer(raw, dtype=dtype).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sw == 4:
        x /= 65536
    return x, sr
