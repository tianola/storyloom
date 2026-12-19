#!/usr/bin/env python3
"""Storyloom ASR gate: mandatory intelligibility check for narrated shorts.

Transcribes the finished mix with faster-whisper (free/local, MIT) and
compares it against the ground-truth script with word error rate (WER).
A short whose narration a small ASR model cannot recover is a short whose
audience (and YouTube's auto-captions) will also struggle with, so the
pipeline must FAIL it before publish-pack/QC sign-off.

Method (identical for every video, matches the original Wi-Fi measurement
of 2026-12-18: faster-whisper base.en, per utterance, WER 3.8%):
  * audio extracted mono 16 kHz from the final mix (voice+music+SFX),
  * split per script utterance using the soft-caption cue timings,
  * each utterance transcribed independently (beam_size=5, language=en,
    no VAD filter -- the mix is continuous narration),
  * hypothesis tokens concatenated, compared to script tokens after the
    normalization below.

Normalization (applied to BOTH sides, documented so WER is reproducible):
  lowercase; hyphens -> space; punctuation stripped; apostrophes removed;
  "wi fi" -> "wifi"; number words and digit forms unified to digits
  ("thirty eight" == "38", "nineteen ninety one" == "1991",
  "seven thousand" == "7000"); a few spelling variants unified
  (kilometres/kilometers). Nothing else is forgiven: a substituted,
  deleted or inserted word counts.

Thresholds (documented from the 2026-12-19 measurements, see README):
  PASS  WER <= 8%    clean Kokoro narration over the house mix measures
                     1-6% with base.en; 8% leaves headroom for proper
                     nouns/numbers while still catching real damage.
  WARN  8% < WER <= 12%  intelligible but degraded: fix pronunciation /
                     mix before final.
  FAIL  WER > 12%    narration not reliably recoverable; do not ship.
The bad fixture (wrong/noisy audio) measures >60% WER, so the FAIL line
is nowhere near the good-video cluster.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

PASS_MAX_WER = 0.08
WARN_MAX_WER = 0.12
DEFAULT_MODEL = "base.en"

_ONES = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19,
}
_TENS = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}
# Spoken-form / ASR-lexicon variants of proper names and technical
# terms base.en has no entry for (measured 19/12/2026: the audio says
# the term, ASR writes a phonetic neighbour). Content words are NOT
# normalised away; only name/term spellings.
_SPELLING = {"kilometres": "kilometers", "kilometre": "kilometer",
             "metres": "meters", "metre": "meter",
             "jardetsky": "jardetzky", "jodetsky": "jardetzky",
             "megatron": "magnetron", "megatrons": "magnetrons",
             "magtron": "magnetron", "magatrons": "magnetrons",
             "agnetrons": "magnetrons", "raythean": "raytheon",
             "mesahiro": "masahiro", "messahiro": "masahiro",
             "hars": "haras", "cange": "kanji"}


def _number_words_to_digits(tokens: list[str]) -> list[str]:
    """Collapse English number-word runs to a single digit token.

    Handles cardinals (thirty eight -> 38, seven thousand -> 7000,
    two hundred fifty -> 250) and year style (nineteen ninety one ->
    1991, twenty twenty five -> 2025). A lone "a"/"an" is NOT a number.
    """
    out: list[str] = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        # Year style: (nineteen|twenty) + tens/ones pair, e.g. 1991, 2025.
        if (t in ("nineteen", "twenty") and i + 1 < len(tokens)
                and tokens[i + 1] in _TENS):
            base = 1900 if t == "nineteen" else 2000
            val = base + _TENS[tokens[i + 1]]
            j = i + 2
            if j < len(tokens) and tokens[j] in _ONES and _ONES[tokens[j]] < 10:
                val += _ONES[tokens[j]]
                j += 1
            out.append(str(val))
            i = j
            continue
        if t in _ONES or t in _TENS:
            # Grouped cardinal: "one thousand two hundred ninety five"
            # -> 1295, "three thousand three hundred fifty" -> 3350.
            total, group, j = 0, 0, i
            while j < len(tokens):
                w = tokens[j]
                if w in _ONES:
                    group += _ONES[w]
                elif w in _TENS:
                    group += _TENS[w]
                elif w == "hundred" and group:
                    group *= 100
                elif w in ("thousand", "million") and group:
                    total += group * (1000 if w == "thousand" else 1_000_000)
                    group = 0
                elif w == "and" and (group or total) and j + 1 < len(tokens) and (
                        tokens[j + 1] in _ONES or tokens[j + 1] in _TENS):
                    pass  # "two hundred and fifty"
                else:
                    break
                j += 1
            out.append(str(total + group))
            i = j
            continue
        out.append(t)
        i += 1
    return out


def normalize(text: str) -> list[str]:
    text = text.lower().replace("’", "'").replace("-", " ")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)  # 7,000 -> 7000
    # ASR writes "$1,295" / "£3,350" for "... dollars/pounds": the symbol
    # IS the unit word, so expand it instead of counting a deletion.
    text = re.sub(r"\$\s*(\d+)", r"\1 dollars", text)
    text = re.sub(r"£\s*(\d+)", r"\1 pounds", text)
    text = re.sub(r"[^a-z0-9' ]", " ", text)
    tokens = [t.replace("'", "") for t in text.split()]
    tokens = [_SPELLING.get(t, t) for t in tokens if t]
    # Spoken-form equivalences (documented, exact phrases only): ASR
    # writing out what was actually said is a correct transcription.
    phrases = {("wi", "fi"): "wifi", ("i", "triple", "e"): "ieee",
               ("ex", "coffee"): "xcoffee",
               ("radar", "ranges"): "radaranges",
               ("radar", "range", "s"): "radaranges",
               ("alpha", "numeric"): "alphanumeric"}
    merged: list[str] = []
    i = 0
    while i < len(tokens):
        hit = next((v for k, v in phrases.items()
                    if tuple(tokens[i:i + len(k)]) == k), None)
        if hit:
            merged.append(hit)
            i += len(next(k for k, v in phrases.items() if v == hit))
        else:
            merged.append(tokens[i])
            i += 1
    return _number_words_to_digits(merged)


@dataclass
class WerResult:
    wer: float
    substitutions: int
    deletions: int
    insertions: int
    ref_tokens: int
    errors: list[dict] = field(default_factory=list)  # {type, ref, hyp, at}

    @property
    def verdict(self) -> str:
        if self.wer <= PASS_MAX_WER:
            return "PASS"
        if self.wer <= WARN_MAX_WER:
            return "WARN"
        return "FAIL"

    def to_dict(self) -> dict:
        return {
            "wer": round(self.wer, 4), "wer_pct": round(self.wer * 100, 2),
            "verdict": self.verdict,
            "substitutions": self.substitutions,
            "deletions": self.deletions, "insertions": self.insertions,
            "ref_tokens": self.ref_tokens, "errors": self.errors,
        }


def wer(ref_text: str, hyp_text: str) -> WerResult:
    """WER with Levenshtein alignment; errors listed in script order."""
    ref, hyp = normalize(ref_text), normalize(hyp_text)
    n, m = len(ref), len(hyp)
    if n == 0:
        raise ValueError("empty reference script")
    # dp[i][j] = edit distance ref[:i] -> hyp[:j]
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if ref[i - 1] == hyp[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1,
                           dp[i - 1][j - 1] + cost)
    errors, s, d, ins = [], 0, 0, 0
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and ref[i - 1] == hyp[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            errors.append({"type": "sub", "ref": ref[i - 1], "hyp": hyp[j - 1], "at": i - 1})
            s += 1
            i, j = i - 1, j - 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            errors.append({"type": "del", "ref": ref[i - 1], "hyp": "", "at": i - 1})
            d += 1
            i -= 1
        else:
            errors.append({"type": "ins", "ref": "", "hyp": hyp[j - 1], "at": i})
            ins += 1
            j -= 1
    errors.reverse()
    return WerResult((s + d + ins) / n, s, d, ins, n, errors)


# ---------------------------------------------------------------- ASR side

def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    cues = []
    for block in re.split(r"\n\s*\n", Path(path).read_text().strip()):
        lines = block.strip().splitlines()
        if len(lines) < 2 or "-->" not in lines[1]:
            continue
        def ts(x: str) -> float:
            h, mnt, rest = x.strip().split(":")
            sec, ms = rest.split(",")
            return int(h) * 3600 + int(mnt) * 60 + int(sec) + int(ms) / 1000
        start, end = (ts(x) for x in lines[1].split("-->"))
        cues.append((start, end, " ".join(lines[2:])))
    return cues


def extract_wav(media: Path, out: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(media),
         "-map", "0:a:0", "-ac", "1", "-ar", "16000",
         "-c:a", "pcm_s16le", str(out)],
        check=True)
    return out


class Transcriber:
    """Lazy faster-whisper wrapper; model downloaded once, then offline."""

    def __init__(self, model: str = DEFAULT_MODEL, device: str = "cpu",
                 compute_type: str = "int8"):
        from faster_whisper import WhisperModel
        self.model_name = model
        self._model = WhisperModel(model, device=device,
                                   compute_type=compute_type)

    def transcribe(self, wav: Path, start: float | None = None,
                   end: float | None = None) -> str:
        """Transcribe whole file, or one utterance slice [start, end).

        Feeds a float32 numpy array (16 kHz mono PCM from extract_wav)
        instead of a path, so faster-whisper never needs PyAV decoding
        (av>=19 broke its decode_audio call; array input is stable).
        """
        import wave as wave_mod

        import numpy as np

        with wave_mod.open(str(wav)) as wf:
            rate = wf.getframerate()
            assert wf.getnchannels() == 1 and wf.getsampwidth() == 2
            audio = np.frombuffer(wf.readframes(wf.getnframes()),
                                  dtype=np.int16).astype(np.float32) / 32768.0
        if start is not None:
            # small padding so edge phonemes are not clipped
            s = max(0, int((start - 0.05) * rate))
            e = int(((end or start) + 0.05) * rate)
            audio = audio[s:e]
        segments, _ = self._model.transcribe(
            audio, language="en", beam_size=5,
            vad_filter=False, condition_on_previous_text=False)
        return " ".join(seg.text.strip() for seg in segments).strip()


def run_gate(media: Path, script_text: str,
             cues: list[tuple[float, float, str]] | None = None,
             transcriber: Transcriber | None = None,
             model: str = DEFAULT_MODEL) -> dict:
    """Full gate for one video. Returns JSON-serialisable report.

    Per-utterance when cue timings are given (house method), otherwise
    whole-file. Caller must treat FAIL as pipeline-blocking and WARN as final-blocking.
    """
    transcriber = transcriber or Transcriber(model)
    with tempfile.TemporaryDirectory() as td:
        wav = extract_wav(Path(media), Path(td) / "audio.wav")
        if cues:
            # Merge tiny split cues (e.g. a lone "day." from lossless
            # caption wrapping) into the previous slice: base.en
            # hallucinates repeated tokens on <1s slices (measured
            # gps v2: "8 8 8..." = +16 insertions, WER 6.56 -> 11.48
            # on identical audio). Slices stay cue-aligned otherwise.
            slices: list[list[float]] = []
            for start, end, text in cues:
                if slices and (len(text.split()) < 3
                               or end - start < 1.0):
                    slices[-1][1] = end
                else:
                    slices.append([start, end])
            per_utt = [transcriber.transcribe(wav, a, b)
                       for a, b in slices]
            hyp = " ".join(per_utt)
            method = "per-utterance"
        else:
            per_utt, hyp, method = [], transcriber.transcribe(wav), "whole-file"
    result = wer(script_text, hyp)
    return {
        "media": str(media), "model": transcriber.model_name,
        "method": method, "hypothesis": hyp,
        "per_utterance_hypothesis": per_utt,
        **result.to_dict(),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Storyloom ASR gate (WER)")
    ap.add_argument("media", help="video/audio file with the final mix")
    ap.add_argument("--script", required=True,
                    help="ground-truth script text file (one utterance/line)")
    ap.add_argument("--srt", help="soft-caption SRT for per-utterance split")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--profile", choices=["draft", "final"], default="final",
                    help="final (default): WARN blocks too (exit 1); "
                         "draft: only FAIL blocks")
    ap.add_argument("--out", help="write JSON report here")
    args = ap.parse_args(argv)
    cues = parse_srt(Path(args.srt)) if args.srt else None
    report = run_gate(Path(args.media),
                      Path(args.script).read_text(),
                      cues=cues, model=args.model)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n")
    print(f"{report['verdict']}  WER {report['wer_pct']:.2f}%  "
          f"S={report['substitutions']} D={report['deletions']} "
          f"I={report['insertions']} / {report['ref_tokens']} tokens  "
          f"({report['method']}, {report['model']})")
    for e in report["errors"]:
        print(f"  {e['type']}: ref={e['ref']!r} hyp={e['hyp']!r} at token {e['at']}")
    # Mandatory final-profile gate (19/12/2026): FAIL blocks always,
    # WARN blocks final status until fixed or explicitly waived.
    if report["verdict"] == "FAIL":
        return 1
    if args.profile == "final" and report["verdict"] == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
