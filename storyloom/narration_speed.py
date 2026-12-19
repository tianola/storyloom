# -*- coding: utf-8 -*-
"""Narration-speed gate for Storyloom shorts (core gate, stdlib only).

Contract v3 (feedback Thanasis 19/12/2026, overrides gaps ~211):
  narration ~10% slower than Wi-Fi v2 216.3 -> ~195 wpm, hard band
  190-200 wpm, >=90 words in first 30 s, >=18 words in first 6 s
  (hook, scaled), first word at 0.0-0.2 s. FAIL outside the band
  either side (too fast is a failure now, not a virtue).

wpm definition matches make.py qc(): words / video_duration_s * 60, where
video duration = voice duration + 0.7 s tail. Word counts use word START
times (< 6 s / < 30 s), exactly as make.py qc() counts them.

Accepted timing inputs (auto-detected):
  * v2 timing.json        {"video_duration_s": ..., "lines": [{"words": [[w,a,b],...]}]}
  * transcript.json       {"segments": [{"words": [{"w","start","end"}]}]}  (+ --duration)
  * {"words": [[w,a,b], ...], "duration_s": ...}                            (fixtures)
  * a directory holding vo/manifest-en.json + vo/word_marks-en.json
    (PC episode layout; video duration = voice + 0.7 s tail)

CLI:  python narration_speed.py check <timing.json|episode-dir> [--duration S]
      exit 0 = PASS/WARN, exit 1 = FAIL, exit 2 = bad input.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

TAIL_S = 0.7  # make.py render(): duration = voice_dur + 0.7


@dataclass(frozen=True)
class Thresholds:
    min_wpm: float = 190.0        # v3 hard band low (Thanasis 19/12)
    target_wpm: float = 195.0     # 216.3 x 0.90
    max_wpm: float = 200.0        # v3 hard band high: faster = FAIL
    min_words_30s: int = 90       # scaled to 195wpm (was 100 @211)
    min_words_6s: int = 18        # hook words scaled (was 21 @211)
    max_first_word_s: float = 0.2  # warn only


DEFAULT = Thresholds()


def thresholds_from_config(config: dict) -> Thresholds:
    """Thresholds from storyloom/config.json gates.narration_speed (one
    source of numbers); falls back to the measured defaults above."""
    g = ((config or {}).get("gates") or {}).get("narration_speed") or {}
    return Thresholds(
        min_wpm=float(g.get("min_wpm", DEFAULT.min_wpm)),
        target_wpm=float(g.get("target_wpm", DEFAULT.target_wpm)),
        max_wpm=float(g.get("max_wpm", DEFAULT.max_wpm)),
        min_words_30s=int(g.get("min_words_30s", DEFAULT.min_words_30s)),
        min_words_6s=int(g.get("min_words_6s", DEFAULT.min_words_6s)),
        max_first_word_s=float(g.get("max_first_word_s",
                                     DEFAULT.max_first_word_s)))


def measure(words, duration_s):
    """words: [(word, start_s, end_s), ...]; duration_s: video duration."""
    if not words:
        raise ValueError("no words in timing")
    if duration_s is None or duration_s <= 0:
        raise ValueError("duration_s must be positive")
    starts = [float(a) for _, a, _ in words]
    ends = [float(b) for _, _, b in words]
    if any(b < a for a, b in zip(starts, ends)):
        raise ValueError("word end before its start")
    if starts != sorted(starts):
        raise ValueError("word starts are not monotonic")
    n = len(words)
    return {
        "words": n,
        "duration_s": round(float(duration_s), 3),
        "wpm": round(n / duration_s * 60, 1),
        "words_first_6s": sum(1 for a in starts if a < 6.0),
        "words_first_30s": sum(1 for a in starts if a < 30.0),
        "first_word_s": round(starts[0], 3),
        "last_word_end_s": round(ends[-1], 3),
        "max_word_gap_s": round(max(
            (starts[i + 1] - ends[i] for i in range(n - 1)), default=0.0), 3),
    }


def gate(measured, thresholds=DEFAULT):
    """Return {'verdict': PASS|WARN|FAIL, 'findings': [...], 'measured': ...}."""
    t = thresholds
    findings = []

    def fail(code, detail):
        findings.append({"level": "FAIL", "code": code, "detail": detail})

    def warn(code, detail):
        findings.append({"level": "WARN", "code": code, "detail": detail})

    if measured["wpm"] < t.min_wpm:
        fail("wpm_below_min",
             f"{measured['wpm']} wpm < {t.min_wpm} wpm floor "
             f"({measured['words']} words / {measured['duration_s']}s)")
    elif measured["wpm"] > t.max_wpm:
        fail("wpm_above_max",
             f"{measured['wpm']} wpm > {t.max_wpm} wpm ceiling "
             f"(v3 band {t.min_wpm}-{t.max_wpm}, target {t.target_wpm})")
    if measured["words_first_30s"] < t.min_words_30s:
        fail("words_30s_below_min",
             f"{measured['words_first_30s']} words start in first 30s "
             f"< {t.min_words_30s}")
    if measured["words_first_6s"] < t.min_words_6s:
        fail("hook_words_below_min",
             f"{measured['words_first_6s']} words start in first 6s "
             f"< {t.min_words_6s} (hook)")
    if measured["first_word_s"] > t.max_first_word_s:
        warn("first_word_late",
             f"first word at {measured['first_word_s']}s > {t.max_first_word_s}s")
    verdict = ("FAIL" if any(f["level"] == "FAIL" for f in findings)
               else "WARN" if findings else "PASS")
    return {"verdict": verdict, "findings": findings, "measured": measured,
            "thresholds": {"min_wpm": t.min_wpm, "target_wpm": t.target_wpm,
                           "max_wpm": t.max_wpm,
                           "min_words_30s": t.min_words_30s,
                           "min_words_6s": t.min_words_6s,
                           "max_first_word_s": t.max_first_word_s}}


def check(words, duration_s, thresholds=DEFAULT):
    return gate(measure(words, duration_s), thresholds)


def bind_events(lines):
    """Verify every storyboard line's trigger word binds to an exact mark.

    lines: [{"id", "trigger_word", "words": [[w, a, b], ...]}, ...]
    Returns event list; raises ValueError on a missing trigger. Multiple
    occurrences bind to the first (make.py load_lines behaviour) and are
    reported in 'trigger_occurrences' so ambiguity is visible, not silent.
    """
    events = []
    for ln in lines:
        trig = ln["trigger_word"].lower()
        hits = [w for w in ln["words"]
                if w[0].strip('.,:;?"').lower() == trig]
        if not hits:
            raise ValueError(f"{ln['id']}: trigger word {ln['trigger_word']!r} "
                             f"not found in line words")
        events.append({"line_id": ln["id"], "trigger_word": ln["trigger_word"],
                       "trigger_at_s": hits[0][1],
                       "trigger_occurrences": len(hits)})
    return events


# ---------- input loaders ----------

def load_timing(path, duration_s=None):
    """Return (words, duration_s) from any supported timing input."""
    p = Path(path)
    if p.is_dir():
        man = json.loads((p / "vo" / "manifest-en.json").read_text(encoding="utf-8"))
        marks = json.loads((p / "vo" / "word_marks-en.json").read_text(encoding="utf-8"))
        sr = man["sampleRate"]
        words = []
        for u in man["utterances"]:
            off = u["startSample"] / sr
            words += [(w, off + a, off + b) for w, a, b in marks[u["id"]]["words"]]
        return words, (duration_s if duration_s is not None
                       else man["totalSamples"] / sr + TAIL_S)
    data = json.loads(p.read_text(encoding="utf-8"))
    if "lines" in data:  # v2 timing.json
        words = [(w, a, b) for ln in data["lines"] for w, a, b in ln["words"]]
        dur = duration_s if duration_s is not None else data.get("video_duration_s")
    elif "segments" in data:  # transcript.json (REA)
        words = [(w["w"], w["start"], w["end"])
                 for seg in data["segments"] for w in seg["words"]]
        dur = duration_s if duration_s is not None else data.get("duration_s")
    elif "words" in data:  # fixture / generic
        words = [(w, a, b) for w, a, b in data["words"]]
        dur = duration_s if duration_s is not None else data.get("duration_s")
    else:
        raise ValueError(f"unrecognised timing format: {p}")
    if dur is None:
        raise ValueError("no duration in file; pass --duration (video seconds)")
    return words, dur


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("path")
    c.add_argument("--duration", type=float, default=None,
                   help="video duration s (overrides file value)")
    c.add_argument("--min-wpm", type=float, default=DEFAULT.min_wpm)
    c.add_argument("--min-words-30s", type=int, default=DEFAULT.min_words_30s)
    c.add_argument("--min-words-6s", type=int, default=DEFAULT.min_words_6s)
    a = ap.parse_args(argv)
    try:
        words, dur = load_timing(a.path, a.duration)
        result = check(words, dur, Thresholds(
            min_wpm=a.min_wpm, min_words_30s=a.min_words_30s,
            min_words_6s=a.min_words_6s))
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
        print(json.dumps({"verdict": "ERROR", "detail": str(e)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
