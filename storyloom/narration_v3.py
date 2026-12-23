# -*- coding: utf-8 -*-
"""Storyloom v3 narration pacing gate (stdlib only, για τον πυρήνα).

Γιατί νέα ζώνη 190–200 wpm (τεκμηρίωση):
  * Wi-Fi v2 final μετρήθηκε 216,3 wpm (237 λέξεις / 65,74 s βίντεο).
  * Feedback Θανάση 19/12/2026: αφήγηση ~10% πιο αργά.
    216,3 × 0,90 = 194,7 → στόχος 195 wpm, ζώνη αποδοχής 190–200.
  * Η REA/Keyframes διάμεσος ήταν 211 wpm — είναι αναφορά αγοράς, όχι
    εντολή· η προτίμηση του δημιουργού υπερισχύει. Στα 195 wpm η
    αφήγηση μένει πυκνή (τυπική αφήγηση ντοκιμαντέρ 150–165 wpm),
    άρα δεν χάνεται το no-dead-air χαρακτήρα του format.
  * Hook/30s αναβαθμονομήθηκαν αναλογικά (195/211 = 0,924):
    21 λέξεις/6s → ~19,4 αναμενόμενες· 105/30s → ~97.
    FAIL κάτω από 18/6s και 90/30s, WARN κάτω από 19/6s και 95/30s.
    Τα παλιά floors (21/6s, 100/30s) θα απέρριπταν μαθηματικά κάθε
    σωστή αφήγηση στα 195 wpm, γι' αυτό αλλάζουν μαζί με τη ζώνη.
  * Πάνω από 200 wpm = FAIL (πολύ γρήγορα, αυτό διόρθωσε το feedback),
    κάτω από 190 = FAIL (χάνεται η πυκνότητα του format).
    WARN εντός 2 wpm από τα άκρα, ώστε η βαθμονόμηση να στοχεύει κέντρο.

Μέθοδος μέτρησης (ίδια με v2 / make.py qc()):
  wpm = λέξεις / διάρκεια βίντεο × 60, διάρκεια = φωνή + 0,7 s tail.
  Λέξεις/6s και /30s μετρούνται από word START < 6 / < 30.
  Τα word marks πρέπει να είναι exact (duration tensor), όχι εκτίμηση.

Prosody gates (φυσικότητα, όχι μόνο ταχύτητα):
  * πρώτη λέξη > 0,2 s WARN, > 0,5 s FAIL (hook χωρίς νεκρό αέρα)
  * μέγιστο κενό μεταξύ λέξεων > 0,8 s WARN, > 1,2 s FAIL (dead air)
  * median διάρκεια λέξης εκτός 0,16–0,40 s WARN (ένδειξη time-stretch
    ή αφύσικης σύνθεσης· στα 195 wpm αναμένονται ~0,24 s)

ASR gate: WER ≤ 8% PASS (faster-whisper medium.en, χωρίς script prompt,
WER έναντι ακριβούς script). Η συνάρτηση wer() εδώ είναι η αναφορά·
το τρέξιμο του ASR γίνεται από το pipeline (asr_check.py).

Βαθμονόμηση speed: η απόκριση Kokoro duration ∝ speed^-k, k≈1,75
μετρημένο στο gaps calibration (QR/Radar). recommend_speed() δίνει
αφετηρία· η απόκριση είναι σκαλοπατητή, άρα ΠΑΝΤΑ synth → measure →
adjust, ποτέ τυφλή εμπιστοσύνη στον τύπο. Απαγορεύεται time-stretch/
resample για αλλαγή ρυθμού (chipmunk): μόνο re-voice με speed παράμετρο
του μοντέλου, που αλλάζει duration prediction, όχι pitch.

CLI: python3 narration_v3.py check <timing.json|episode-dir> [--duration S]
     exit 0 = PASS/WARN, 1 = FAIL, 2 = bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

TAIL_S = 0.7  # make.py render(): duration = voice_dur + 0.7
SPEED_RESPONSE_K = 1.75  # μετρημένο: duration ~ speed^-1.7..1.8 (gaps calibration)


@dataclass(frozen=True)
class Thresholds:
    min_wpm: float = 190.0        # FAIL κάτω (χάνεται πυκνότητα format)
    max_wpm: float = 200.0        # FAIL πάνω (feedback: πολύ γρήγορα)
    target_wpm: float = 195.0     # 216,3 × 0,90 = 194,7
    edge_warn_wpm: float = 2.0    # WARN εντός 2 wpm από άκρο ζώνης
    min_words_6s: int = 18        # FAIL hook (αναμενόμενες ~19,4 στα 195)
    warn_words_6s: int = 19
    min_words_30s: int = 90       # FAIL (αναμενόμενες ~97 στα 195)
    warn_words_30s: int = 95
    warn_first_word_s: float = 0.2
    max_first_word_s: float = 0.5
    warn_word_gap_s: float = 0.8
    max_word_gap_s: float = 1.2
    median_word_dur_range: tuple = (0.16, 0.40)
    max_asr_wer_pct: float = 8.0


DEFAULT = Thresholds()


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
    gaps = [starts[i + 1] - ends[i] for i in range(n - 1)]
    return {
        "words": n,
        "duration_s": round(float(duration_s), 3),
        "wpm": round(n / duration_s * 60, 1),
        "words_first_6s": sum(1 for a in starts if a < 6.0),
        "words_first_30s": sum(1 for a in starts if a < 30.0),
        "first_word_s": round(starts[0], 3),
        "last_word_end_s": round(ends[-1], 3),
        "max_word_gap_s": round(max(gaps, default=0.0), 3),
        "median_word_dur_s": round(statistics.median(
            [b - a for a, b in zip(starts, ends)]), 3),
        "gaps_over_0.5s": sum(1 for g in gaps if g > 0.5),
    }


def gate(measured, thresholds=DEFAULT, asr_wer_pct=None):
    """Return {'verdict': PASS|WARN|FAIL, 'findings': [...], 'measured': ...}.

    asr_wer_pct: προαιρετικό· αν δοθεί και > 8% → FAIL (hard gate).
    """
    t = thresholds
    findings = []

    def fail(code, detail):
        findings.append({"level": "FAIL", "code": code, "detail": detail})

    def warn(code, detail):
        findings.append({"level": "WARN", "code": code, "detail": detail})

    wpm = measured["wpm"]
    if wpm < t.min_wpm:
        fail("wpm_below_band",
             f"{wpm} wpm < {t.min_wpm} (ζώνη {t.min_wpm}–{t.max_wpm}, "
             f"στόχος {t.target_wpm}; {measured['words']} λέξεις / "
             f"{measured['duration_s']}s) — ανέβασε Kokoro speed, re-voice")
    elif wpm > t.max_wpm:
        fail("wpm_above_band",
             f"{wpm} wpm > {t.max_wpm} (ζώνη {t.min_wpm}–{t.max_wpm}, "
             f"στόχος {t.target_wpm}) — πολύ γρήγορα κατά feedback, "
             f"κατέβασε Kokoro speed, re-voice (όχι time-stretch)")
    elif wpm < t.min_wpm + t.edge_warn_wpm or wpm > t.max_wpm - t.edge_warn_wpm:
        warn("wpm_near_edge",
             f"{wpm} wpm εντός {t.edge_warn_wpm} από άκρο ζώνης "
             f"{t.min_wpm}–{t.max_wpm}· στόχευσε {t.target_wpm}")
    if measured["words_first_6s"] < t.min_words_6s:
        fail("hook_words_below_min",
             f"{measured['words_first_6s']} λέξεις στα πρώτα 6s "
             f"< {t.min_words_6s} (hook)")
    elif measured["words_first_6s"] < t.warn_words_6s:
        warn("hook_words_low",
             f"{measured['words_first_6s']} λέξεις/6s < {t.warn_words_6s}")
    if measured["words_first_30s"] < t.min_words_30s:
        fail("words_30s_below_min",
             f"{measured['words_first_30s']} λέξεις στα πρώτα 30s "
             f"< {t.min_words_30s}")
    elif measured["words_first_30s"] < t.warn_words_30s:
        warn("words_30s_low",
             f"{measured['words_first_30s']} λέξεις/30s < {t.warn_words_30s}")
    if measured["first_word_s"] > t.max_first_word_s:
        fail("first_word_late",
             f"πρώτη λέξη στα {measured['first_word_s']}s "
             f"> {t.max_first_word_s}s")
    elif measured["first_word_s"] > t.warn_first_word_s:
        warn("first_word_late",
             f"πρώτη λέξη στα {measured['first_word_s']}s "
             f"> {t.warn_first_word_s}s")
    if measured["max_word_gap_s"] > t.max_word_gap_s:
        fail("dead_air_gap",
             f"μέγιστο κενό λέξεων {measured['max_word_gap_s']}s "
             f"> {t.max_word_gap_s}s (dead air)")
    elif measured["max_word_gap_s"] > t.warn_word_gap_s:
        warn("word_gap_long",
             f"μέγιστο κενό λέξεων {measured['max_word_gap_s']}s "
             f"> {t.warn_word_gap_s}s")
    lo, hi = t.median_word_dur_range
    if not lo <= measured["median_word_dur_s"] <= hi:
        warn("median_word_dur_unusual",
             f"median διάρκεια λέξης {measured['median_word_dur_s']}s "
             f"εκτός {lo}–{hi}s (ύποπτο time-stretch/σύνθεση)")
    if asr_wer_pct is not None and asr_wer_pct > t.max_asr_wer_pct:
        fail("asr_wer_above_max",
             f"ASR WER {asr_wer_pct}% > {t.max_asr_wer_pct}% — "
             f"per-line re-voice σε χαμηλότερο speed για τις γραμμές "
             f"που σπάει το ASR, μετά ξαναμέτρηση")
    verdict = ("FAIL" if any(f["level"] == "FAIL" for f in findings)
               else "WARN" if findings else "PASS")
    return {"verdict": verdict, "findings": findings, "measured": measured,
            "asr_wer_pct": asr_wer_pct,
            "thresholds": {k: getattr(t, k) for k in t.__dataclass_fields__}}


def check(words, duration_s, thresholds=DEFAULT, asr_wer_pct=None):
    return gate(measure(words, duration_s), thresholds, asr_wer_pct)


def recommend_speed(current_speed, measured_wpm, target_wpm=195.0,
                    k=SPEED_RESPONSE_K, max_step=0.06):
    """Αφετηρία βαθμονόμησης από power-law απόκριση Kokoro.

    wpm ∝ speed^k (k≈1,75 μετρημένο) → speed_new =
    speed_old × (target/measured)^(1/k), με clamp βήματος ±0,06 γιατί
    η απόκριση είναι σκαλοπατητή. Υποχρεωτικά: synth → measure → adjust.
    """
    if current_speed <= 0 or measured_wpm <= 0:
        raise ValueError("speed/wpm must be positive")
    raw = current_speed * (target_wpm / measured_wpm) ** (1.0 / k)
    clamped = min(max(raw, current_speed - max_step),
                  current_speed + max_step)
    return {"current_speed": current_speed, "measured_wpm": measured_wpm,
            "target_wpm": target_wpm, "k": k,
            "recommended_speed": round(clamped, 3),
            "unclamped_speed": round(raw, 3),
            "note": "αφετηρία μόνο· synth → measure → adjust, ποτέ τυφλά"}


# ---------- ASR WER (αναφορά για το gate) ----------

_NUM_WORDS = {"zero": "0", "one": "1", "two": "2", "three": "3",
              "four": "4", "five": "5", "six": "6", "seven": "7",
              "eight": "8", "nine": "9", "ten": "10", "eleven": "11",
              "twelve": "12", "thirteen": "13", "fourteen": "14",
              "fifteen": "15", "sixteen": "16", "seventeen": "17",
              "eighteen": "18", "nineteen": "19", "twenty": "20",
              "thirty": "30", "forty": "40", "fifty": "50",
              "sixty": "60", "seventy": "70", "eighty": "80",
              "ninety": "90", "hundred": "100", "thousand": "1000"}


def normalize_text(text):
    """Lowercase, αφαίρεση στίξης, αριθμοί-λέξεις → ψηφία (και αντίστροφα
    οι ψηφιακές μορφές μένουν)· ίδιο normalization ref και hyp."""
    text = text.lower().replace("-", " ").replace("'", "")
    tokens = re.findall(r"[a-z0-9]+", text)
    return [_NUM_WORDS.get(tok, tok) for tok in tokens]


def wer(reference, hypothesis):
    """Word error rate % (Levenshtein σε λέξεις, normalized)."""
    ref, hyp = normalize_text(reference), normalize_text(hypothesis)
    if not ref:
        raise ValueError("empty reference")
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i]
        for j, h in enumerate(hyp, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (r != h)))
        prev = cur
    return round(prev[-1] / len(ref) * 100, 2)


def bind_events(lines):
    """Επαλήθευση word-lock: κάθε trigger word δένεται σε exact mark.

    lines: [{"id", "trigger_word", "words": [[w, a, b], ...]}, ...]
    Missing trigger → ValueError (ποτέ guessed timing). Πολλαπλές
    εμφανίσεις δένονται στην πρώτη και αναφέρονται (ambiguity ορατή).
    """
    events = []
    for ln in lines:
        trig = ln["trigger_word"].lower()
        hits = [w for w in ln["words"]
                if w[0].strip('.,:;?"').lower() == trig]
        if not hits:
            raise ValueError(f"{ln['id']}: trigger word "
                             f"{ln['trigger_word']!r} not found in line words")
        events.append({"line_id": ln["id"],
                       "trigger_word": ln["trigger_word"],
                       "trigger_at_s": hits[0][1],
                       "trigger_occurrences": len(hits)})
    return events


# ---------- input loaders (ίδια formats με v2) ----------

def load_timing(path, duration_s=None):
    """Return (words, duration_s) από κάθε υποστηριζόμενο timing input."""
    p = Path(path)
    if p.is_dir():
        man = json.loads((p / "vo" / "manifest-en.json")
                         .read_text(encoding="utf-8"))
        marks = json.loads((p / "vo" / "word_marks-en.json")
                           .read_text(encoding="utf-8"))
        sr = man["sampleRate"]
        words = []
        for u in man["utterances"]:
            off = u["startSample"] / sr
            words += [(w, off + a, off + b)
                      for w, a, b in marks[u["id"]]["words"]]
        return words, (duration_s if duration_s is not None
                       else man["totalSamples"] / sr + TAIL_S)
    data = json.loads(p.read_text(encoding="utf-8"))
    if "lines" in data:  # timing.json
        words = [(w, a, b) for ln in data["lines"] for w, a, b in ln["words"]]
        dur = duration_s if duration_s is not None else data.get(
            "video_duration_s")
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
    c.add_argument("--duration", type=float, default=None)
    c.add_argument("--asr-wer", type=float, default=None,
                   help="ASR WER %% αν έχει μετρηθεί (gate ≤8%%)")
    r = sub.add_parser("recommend-speed")
    r.add_argument("--speed", type=float, required=True)
    r.add_argument("--wpm", type=float, required=True)
    r.add_argument("--target", type=float, default=195.0)
    a = ap.parse_args(argv)
    if a.cmd == "recommend-speed":
        print(json.dumps(recommend_speed(a.speed, a.wpm, a.target),
                         ensure_ascii=False, indent=2))
        return 0
    try:
        words, dur = load_timing(a.path, a.duration)
        result = check(words, dur, asr_wer_pct=a.asr_wer)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
        print(json.dumps({"verdict": "ERROR", "detail": str(e)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2,
                     default=lambda o: list(o) if isinstance(o, tuple) else o))
    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
