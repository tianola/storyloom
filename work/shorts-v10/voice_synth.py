"""Storyloom v10 line synthesis + directed assembly (shared A/B/final).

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

import voice_direction as vd  # noqa: E402

SR = 24000
RESPELL = {"IEEE": "I triple E",
           "802.11bf": "eight oh two dot eleven B F",
           "P1": "P one"}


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


# ------------------------------------------------------------- Kokoro
def kokoro_lines(lines: list[str], rows: list[dict], directed: bool,
                 tmp: Path):
    """Returns (line_pcms, exact_marks_relative, params)."""
    sys.path.insert(0, str(REPO / "tools"))
    from word_marks import spoken_line, timed_engine, word_marks
    engine = timed_engine(REPO / "models/kokoro/kokoro-v1.0.onnx",
                          REPO / "models/kokoro/voices-v1.0.bin")
    pcms, marks_rel, params = [], [], []
    tmp.mkdir(parents=True, exist_ok=True)
    for line, row in zip(lines, rows):
        speed = row["kokoro_speed"] if directed else 1.25
        tts, spans = tts_line(line)
        pcm, spoken = spoken_line(engine, tts, "af_heart", speed)
        tts_marks = word_marks(engine, tts, spoken)
        # trim offset must shift marks identically
        trimmed = trim_silence(pcm.astype(np.float64))
        # find trim start by matching length from the head keep rule
        head = len(pcm) - len(trimmed)
        # trim_silence cuts head+tail; recompute head exactly:
        x = pcm.astype(np.float64)
        peak = np.max(np.abs(x)) or 1.0
        idx = np.where(np.abs(x) > peak * 10 ** (-48 / 20))[0]
        head = max(0, idx[0] - int(SR * 0.05)) if len(idx) else 0
        shift = head / SR
        if directed and abs(row["pitch_st"]) > 0.05:
            src = tmp / f"kokoro_l{row['line']:02d}.wav"
            dst = tmp / f"kokoro_l{row['line']:02d}_pitch.wav"
            write_wav(src, trimmed.astype(np.int16))
            ratio = 2 ** (row["pitch_st"] / 12)
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(src),
                 "-af", f"rubberband=pitch={ratio:.5f}", str(dst)],
                check=True)
            shifted, _ = read_wav(dst)
            if len(shifted) < len(trimmed):
                shifted = np.pad(shifted, (0, len(trimmed) - len(shifted)))
            trimmed = shifted[:len(trimmed)]
        pcms.append(trimmed)
        lm = []
        for tok, (a, b) in zip(line.split(), spans):
            lm.append({"word": tok,
                       "start_s": round(tts_marks[a][1] - shift, 3),
                       "end_s": round(tts_marks[b - 1][2] - shift, 3),
                       "line": row["line"]})
        marks_rel.append(lm)
        params.append({"line": row["line"], "speed": speed,
                       "pitch_st": row["pitch_st"] if directed else 0,
                       "gain_db": row["gain_db"] if directed else 0})
        print(f"kokoro L{row['line']:02d} speed={speed} "
              f"dur={len(trimmed)/SR:.2f}s", flush=True)
    return pcms, marks_rel, params


# ---------------------------------------------------------- Chatterbox
def chatterbox_lines(lines: list[str], rows: list[dict], turbo: bool):
    import torch
    if turbo:
        from chatterbox.tts_turbo import ChatterboxTurboTTS as Cls
    else:
        from chatterbox.tts import ChatterboxTTS as Cls
    t0 = time.time()
    model = Cls.from_pretrained(device="cpu")
    print(f"chatterbox{'_turbo' if turbo else ''} loaded "
          f"{time.time()-t0:.1f}s sr={model.sr}", flush=True)
    pcms, params = [], []
    for line, row in zip(lines, rows):
        torch.manual_seed(1000 + row["line"])
        tts, _ = tts_line(line)
        if turbo and row["turbo_tag"]:
            tts = f"{row['turbo_tag']} {tts}"
        t0 = time.time()
        if turbo:
            wav = model.generate(tts, temperature=0.8)
        else:
            wav = model.generate(
                tts, exaggeration=row["exaggeration"],
                cfg_weight=row["cfg_weight"], temperature=0.8)
        x = wav.squeeze().detach().cpu().numpy().astype(np.float64)
        if model.sr != SR:  # resample linear (24k expected)
            n = int(len(x) * SR / model.sr)
            x = np.interp(np.linspace(0, len(x) - 1, n),
                          np.arange(len(x)), x)
        pcms.append(x * 32767)
        params.append({"line": row["line"],
                       "exaggeration": row["exaggeration"],
                       "cfg_weight": row["cfg_weight"],
                       "turbo_tag": row["turbo_tag"] if turbo else "",
                       "gen_s": round(time.time() - t0, 1),
                       "dur_s": round(len(x) / SR, 2)})
        print(f"chatterbox L{row['line']:02d} {row['emotion']} "
              f"dur={len(x)/SR:.2f}s gen={time.time()-t0:.1f}s",
              flush=True)
    return pcms, params
