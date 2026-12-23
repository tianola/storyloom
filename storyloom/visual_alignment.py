"""Storyloom v7 visual alignment: every content word, shown on time.

Kallaway Visual Alignment made measurable (research sections 2.2/2.5
and similar-techniques 6/9): for each content word (noun, number,
action verb, name) the manifest declares what is visibly on screen
when the word is spoken, in which shot, and when that visual event
starts relative to the exact word mark.  Gates:

- coverage >= 90 % of content words have a visible counterpart;
- lag: visual event starts -200..+300 ms from the word, never
  more than +500 ms after it (Mayer temporal contiguity);
- contradictions == 0: no visual that says a different story than
  the narration at that moment (coherence);
- every number spoken has a visible number/label at that moment;
- mute test data: every beat declares a visible state change, so
  the story reads with the sound off (show-don't-tell gate).

The manifest is generated from the exact Kokoro word marks plus a
declared word->visual table; this module only validates, so the
same gate serves shorts and long-form.
"""
from __future__ import annotations

import re

COVERAGE_MIN = 0.90
LAG_MIN_MS = -200
LAG_MAX_MS = 300
LAG_HARD_MAX_MS = 500

# Function words carry no picture; content words do.  This list is
# deliberately small and explicit: anything not listed is treated as
# a content word, so coverage cannot be gamed by reclassification.
FUNCTION_WORDS = frozenset("""
a an the and or but if then than so as at by for from in into of off
on onto out over to under up upon with within without is are was were
be been being am do does did done have has had having can could may
might must shall should will would it its this that these those there
here what which who whom whose when where why how all any both each
few more most other some such no nor not only own same too very just
your yours you yours we our ours they them their theirs he she his
her hers i me my mine still already even also back again once
""".split())

_TOKEN = re.compile(r"[a-z0-9][a-z0-9.\-]*")


def norm_token(word: str) -> str:
    return word.strip().lower().strip(".,!?;:\"'()[]")


def content_words(script: str) -> list[str]:
    return [t for t in (norm_token(w) for w in script.split())
            if t and t not in FUNCTION_WORDS]


def is_number_word(token: str) -> bool:
    return bool(re.search(r"\d", token)) or token in {
        "zero", "one", "two", "three", "four", "five", "six",
        "seven", "eight", "nine", "ten", "eleven", "twelve",
        "twenty", "thirty", "forty", "fifty", "hundred", "thousand",
        "twenty-four", "twenty-five",
    }


def validate_alignment(script: str, word_marks: list[dict],
                       manifest: list[dict],
                       beats: list[dict] | None = None) -> dict:
    """Validate a word->visual manifest against exact word marks.

    word_marks: [{word, start_s, end_s}] in script order.
    manifest:   [{word_index, word, visual, shot, visual_start_s,
                  event_kind: "event"|"present",
                  contradiction: bool, visible_number: bool}]
                  "event" rows start a visual on the word and are
                  lag-checked; "present" rows declare the named
                  subject already on screen at the word (verified by
                  the framing probe), so coverage is checked but no
                  entry lag exists to measure.
    beats:      optional [{id, visible_state_change}] for mute test.
    """
    f: list[str] = []
    script_tokens = [norm_token(w) for w in script.split()]
    if len(word_marks) != len(script_tokens):
        f.append(f"A0 word marks {len(word_marks)} != script tokens "
                 f"{len(script_tokens)} (captions/marks drift)")
    for i, (mark, tok) in enumerate(zip(word_marks, script_tokens)):
        if norm_token(str(mark.get("word", ""))) != tok:
            f.append(f"A0 mark {i} {mark.get('word')!r} != script "
                     f"token {tok!r}")
            break

    content_idx = [i for i, t in enumerate(script_tokens)
                   if t and t not in FUNCTION_WORDS]
    by_index = {}
    for row in manifest:
        by_index.setdefault(int(row["word_index"]), []).append(row)

    covered = 0
    lags_ms: list[float] = []
    contradictions = 0
    for i in content_idx:
        rows = by_index.get(i) or []
        rows = [r for r in rows
                if str(r.get("visual") or "").strip()
                and str(r.get("shot") or "").strip()]
        if not rows:
            continue
        covered += 1
        mark = word_marks[i] if i < len(word_marks) else {}
        if rows[0].get("event_kind", "event") != "event":
            if any(r.get("contradiction") for r in rows):
                contradictions += 1
            if is_number_word(script_tokens[i]) and not any(
                    r.get("visible_number") for r in rows):
                f.append(f"A3 number word {script_tokens[i]!r} spoken "
                         f"without a visible number/label")
            continue
        lag = (float(rows[0]["visual_start_s"])
               - float(mark.get("start_s", 0))) * 1000.0
        lags_ms.append(lag)
        if lag < LAG_MIN_MS or lag > LAG_HARD_MAX_MS:
            f.append(f"A2 word {i} {script_tokens[i]!r} visual lag "
                     f"{lag:.0f}ms outside {LAG_MIN_MS}.."
                     f"{LAG_HARD_MAX_MS}ms")
        if any(r.get("contradiction") for r in rows):
            contradictions += 1
        if is_number_word(script_tokens[i]) and not any(
                r.get("visible_number") for r in rows):
            f.append(f"A3 number word {script_tokens[i]!r} spoken "
                     f"without a visible number/label")
    coverage = covered / len(content_idx) if content_idx else 0.0
    if coverage < COVERAGE_MIN:
        missing = [script_tokens[i] for i in content_idx
                   if i not in by_index][:20]
        f.append(f"A1 content-word coverage {coverage:.1%} "
                 f"< {COVERAGE_MIN:.0%}; missing e.g. {missing}")
    if contradictions:
        f.append(f"A4 {contradictions} contradicting visuals "
                 f"(must be 0; coherence)")
    in_window = (sum(1 for x in lags_ms if LAG_MIN_MS <= x <= LAG_MAX_MS)
                 / len(lags_ms)) if lags_ms else 0.0
    if lags_ms and in_window < 0.90:
        f.append(f"A2 only {in_window:.0%} of visuals inside "
                 f"{LAG_MIN_MS}..+{LAG_MAX_MS}ms window (< 90%)")
    for b in beats or []:
        if not str(b.get("visible_state_change") or "").strip():
            f.append(f"A5 beat {b.get('id')} has no visible state "
                     f"change (mute test fail)")

    metrics = {
        "content_words": len(content_idx),
        "covered": covered,
        "coverage": round(coverage, 4),
        "contradictions": contradictions,
        "lag_ms_median": (round(sorted(lags_ms)[len(lags_ms) // 2], 1)
                          if lags_ms else None),
        "lag_in_window_share": round(in_window, 4),
    }
    return {"passed": not f, "failures": f, "metrics": metrics}


def fixture_unaligned() -> tuple[str, list[dict], list[dict]]:
    """Pre-v7 pattern: narration over generic B-roll. Must FAIL."""
    script = ("Your router notices movement through walls and "
               "researchers mapped twenty-four body regions.")
    marks = [{"word": w, "start_s": i * 0.4, "end_s": i * 0.4 + 0.35}
             for i, w in enumerate(script.split())]
    manifest = [  # one generic visual, late, contradicting
        {"word_index": 1, "word": "router", "visual": "generic room",
         "shot": "broll", "visual_start_s": 3.0,
         "contradiction": True, "visible_number": False},
    ]
    return script, marks, manifest
