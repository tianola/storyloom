"""Word-lock: every declared visual event names the word it lands on.

The anchor language is the one `tools/edit/cutlist.py` already speaks, extended
with the beat-local forms the storyboard has always used:

    word:documents            first occurrence in the scope it is resolved in
    word:the#2                second occurrence in that scope
    word:known@u018           the occurrence inside utterance u018
    word:the@u014#2           second occurrence inside u014
    word:six@u003:end         the *end* of that word, not its onset

Resolution is pure: the caller passes the words (a beat's `word_timing` list, a
film-wide `vo/words[-en].json` list, or a `{uid: {"words": [[w, s, e]]}}`
word-marks table) and gets back the time plus findings. A bare `word:x` that
occurs more than once in its scope is *ambiguous*: it still resolves to the
first occurrence (that is what the builder has always rendered), but the
finding says so, because an event that silently lands on the wrong "known"
is a timing bug nobody can see in a storyboard diff. A word that does not
occur at all is *missing* and resolves to None — never to a guessed time.
"""
from __future__ import annotations

import re
import statistics

# word:<text>[#n][@uNNN][#n][:end] — both #n positions are accepted so the
# cutlist spelling (@u014#2) and the beat-local spelling (#2) read the same.
_WORD = re.compile(
    r"^word:(?P<w>[^@#:]+?)(?:#(?P<n1>\d+))?(?:@(?P<uid>u\d+)(?:#(?P<n2>\d+))?)?"
    r"(?P<end>:end)?$")


def norm(word):
    """The cutlist normalisation, extended to Greek letters so a Greek beat
    resolves the same way an English one does."""
    return re.sub(r"[^0-9a-zα-ωά-ώ']", "", str(word).lower().replace("’", "'"))


def parse(spec):
    """A word anchor as data, or None when `spec` is not one.

    -> {"word", "uid", "nth", "end", "raw"}; `nth` is None when the author did
    not say which occurrence, which is exactly what makes ambiguity visible.
    """
    if not isinstance(spec, str):
        return None
    m = _WORD.match(spec.strip())
    if not m:
        return None
    nth = m["n1"] or m["n2"]
    return {"word": m["w"].strip(), "uid": m["uid"],
            "nth": int(nth) if nth else None, "end": bool(m["end"]), "raw": spec}


def is_word_anchor(spec):
    return parse(spec) is not None


def normalise_words(words):
    """Any of the three word tables this pipeline writes, as one list of
    {"word", "start", "end", "uid"} dicts (`end`/`uid` may be None)."""
    out = []
    if isinstance(words, dict):
        # word_marks[-en].json: {uid: {"words": [[word, start, end], ...]}}
        for uid, entry in words.items():
            rows = entry.get("words", []) if isinstance(entry, dict) else entry
            for row in rows:
                if isinstance(row, dict):
                    out.append({"word": row.get("word", row.get("w", "")),
                                "start": float(row.get("start", row.get("s", 0.0))),
                                "end": row.get("end", row.get("e")),
                                "uid": row.get("uid", uid)})
                else:
                    out.append({"word": row[0], "start": float(row[1]),
                                "end": float(row[2]) if len(row) > 2 else None,
                                "uid": uid})
        return out
    for row in words or []:
        if isinstance(row, dict):
            out.append({"word": row.get("word", row.get("w", "")),
                        "start": float(row.get("start", row.get("s", 0.0))),
                        "end": row.get("end", row.get("e")),
                        "uid": row.get("uid")})
        else:
            out.append({"word": row[0], "start": float(row[1]),
                        "end": float(row[2]) if len(row) > 2 else None, "uid": None})
    return out


def resolve(spec, words):
    """Resolve one anchor against `words`.

    -> {"time", "word", "uid", "occurrence", "occurrences", "ambiguous",
        "missing", "spec"}; `time` is None only when the word is missing.
    `occurrence` is the 1-based index actually used.
    """
    anchor = parse(spec)
    if anchor is None:
        raise ValueError(f"not a word anchor: {spec!r}")
    rows = normalise_words(words)
    if anchor["uid"]:
        rows = [r for r in rows if r["uid"] == anchor["uid"]]
    target = norm(anchor["word"])
    hits = [r for r in rows if norm(r["word"]) == target]
    result = {"spec": spec, "word": anchor["word"], "uid": anchor["uid"],
              "occurrences": len(hits), "occurrence": None, "time": None,
              "ambiguous": False, "missing": False, "end": anchor["end"]}
    if not hits:
        result["missing"] = True
        return result
    nth = anchor["nth"] or 1
    if nth > len(hits):
        result["missing"] = True
        result["occurrence"] = nth
        return result
    hit = hits[nth - 1]
    result["occurrence"] = nth
    result["uid"] = hit["uid"] or anchor["uid"]
    result["ambiguous"] = anchor["nth"] is None and len(hits) > 1
    if anchor["end"] and hit["end"] is not None:
        result["time"] = float(hit["end"])
    else:
        result["time"] = float(hit["start"])
    return result


def findings_for(spec, words, where):
    """[(severity, code, where, message)] for one declared anchor."""
    r = resolve(spec, words)
    if r["missing"]:
        scope = f" in {r['uid']}" if r["uid"] else ""
        return [("warn", "word_lock_missing", where,
                 f"{spec!r} does not occur{scope} ({r['occurrences']} occurrence(s)); "
                 "the event has no word to land on")]
    if r["ambiguous"]:
        return [("warn", "word_lock_ambiguous", where,
                 f"{spec!r} occurs {r['occurrences']}x in its beat and names no occurrence; "
                 f"it lands on the first at {r['time']:.3f}s — write #n or @uNNN to say which")]
    return []


def declared_events(board, words_by_beat):
    """Every word-anchored event a storyboard declares, resolved beat-locally.

    Labels, actions, HUD lines, counters and word-started shots are the events
    the author word-locked on purpose; numeric times are not events here.
    -> [{beat, kind, name, spec, time, ambiguous, missing, occurrences}]
    """
    events = []
    for beat, spec in (board.get("beats") or {}).items():
        words = (words_by_beat or {}).get(beat, [])
        rows = []
        for label in spec.get("labels") or []:
            rows.append(("label", label.get("text", ""), label.get("at")))
        for action in spec.get("actions") or []:
            rows.append(("action", action.get("name", ""), action.get("at")))
        for hud in spec.get("hud") or []:
            rows.append(("hud", hud.get("text", ""), hud.get("at")))
        counter = spec.get("counter") or {}
        if counter:
            rows.append(("counter", counter.get("template", ""), counter.get("start")))
        for i, shot in enumerate(spec.get("shots") or []):
            rows.append(("shot", f"shot {i + 1} {shot.get('view', '')}", shot.get("start")))
        for kind, name, at in rows:
            if not is_word_anchor(at):
                continue
            r = resolve(at, words)
            events.append({"beat": beat, "kind": kind, "name": name, "spec": at,
                           "time": r["time"], "ambiguous": r["ambiguous"],
                           "missing": r["missing"], "occurrences": r["occurrences"],
                           "occurrence": r["occurrence"], "uid": r["uid"]})
    return events


def distance_stats(event_times, word_starts, within=0.3):
    """How far measured visual events sit from the nearest word onset.

    -> {events, median_ms, mean_ms, p90_ms, within_share, within_seconds}.
    The honest caveat, recorded wherever this is reported: narration at
    ~165 wpm puts a word onset every ~0.36 s, so even a random event is
    usually within 0.3 s of *some* word. The discriminating numbers are the
    median and the declared-event audit above, not the within share alone.
    """
    starts = sorted(float(s) for s in word_starts)
    times = [float(t) for t in event_times if t is not None]
    if not starts or not times:
        return {"events": len(times), "median_ms": None, "mean_ms": None,
                "p90_ms": None, "within_share": None, "within_seconds": within}
    import bisect
    dists = []
    for t in times:
        i = bisect.bisect_left(starts, t)
        near = [abs(t - starts[j]) for j in (i - 1, i) if 0 <= j < len(starts)]
        dists.append(min(near))
    dists.sort()
    return {"events": len(times),
            "median_ms": round(statistics.median(dists) * 1000, 1),
            "mean_ms": round(statistics.mean(dists) * 1000, 1),
            "p90_ms": round(dists[min(len(dists) - 1, int(0.9 * len(dists)))] * 1000, 1),
            "within_share": round(sum(d <= within for d in dists) / len(dists), 4),
            "within_seconds": within}
