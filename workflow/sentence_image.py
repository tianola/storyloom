"""One sentence, one image: does every sentence bring a visual event?

The script is written in sentence units; the picture owes each unit something
new — a cut, a reveal (label/action/counter), a transform (an anchor travel
instead of a cut) or a declared camera preset starting. A sentence under
which nothing at all starts is the long-form version of a slide: narration
over a picture that has already said what it had to say. It is a warning,
not an error — a held payoff sentence is a choice — but it is a *named*
choice, listed sentence by sentence so the author can defend or fix each one.

Pure logic: sentences and events are plain data with film-clock times; the
caller (tools/qc_keyframes.py) builds them from the narration, the word
marks and the storyboard.
"""
from __future__ import annotations

import re

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def split_sentences(line):
    """The sentences of one narration line, punctuation kept."""
    parts = [p.strip() for p in _SENTENCE_END.split(str(line).strip()) if p.strip()]
    return parts or ([str(line).strip()] if str(line).strip() else [])


def sentences_from_lines(lines, words):
    """[{uid, index, text, start, end}] with times from the exact word marks.

    `lines` is the narration in order (one utterance per line); `words` is the
    film-wide word table ({uid, word, start, end}). A sentence's span is its
    first word's onset to its last word's end; sentences are matched to words
    by count, which is exact when the marks cover the line (they do: the
    captions stage refuses a line it cannot mark).
    """
    by_uid = {}
    for w in words or []:
        by_uid.setdefault(w.get("uid"), []).append(w)
    out = []
    for i, line in enumerate(lines):
        uid = f"u{i + 1:03d}"
        rows = by_uid.get(uid, [])
        cursor = 0
        for j, text in enumerate(split_sentences(line)):
            count = len(text.split())
            span = rows[cursor:cursor + count]
            cursor += count
            if span:
                start, end = float(span[0]["start"]), float(span[-1].get("end") or span[-1]["start"])
            elif rows:
                start = end = float(rows[-1]["start"])
            else:
                start = end = None
            out.append({"uid": uid, "index": j + 1, "text": text,
                        "start": start, "end": end, "words": count})
    return out


def map_sentences(sentences, events):
    """Each sentence with the visual events that start inside it.

    `events`: [{time, kind, beat, name}] on the film clock. An event exactly
    on a sentence boundary belongs to the sentence it opens.
    -> [{**sentence, events: [...], kinds: [...]}]
    """
    ordered = sorted((e for e in events if e.get("time") is not None),
                     key=lambda e: e["time"])
    out = []
    for s in sentences:
        if s.get("start") is None:
            mine = []
        else:
            end = s["end"] if s["end"] is not None else s["start"]
            mine = [e for e in ordered if s["start"] - 1e-6 <= e["time"] < end - 1e-6
                    or abs(e["time"] - s["start"]) < 1e-6
                    # a transform/camera move spanning the sentence is a visual
                    # event throughout it, not only at its first frame
                    or (e["kind"] in ("transform", "camera")
                        and e.get("end") is not None
                        and e["time"] < end and e["end"] > s["start"])]
        out.append({**s, "events": mine,
                    "kinds": sorted({e["kind"] for e in mine})})
    return out


def findings(mapped):
    """[(severity, code, subject, message)] for sentences with no image."""
    out = []
    for s in mapped:
        if s["events"]:
            continue
        when = f"{s['start']:.1f}s" if s.get("start") is not None else "unmarked"
        out.append(("warn", "sentence_without_image", f"{s['uid']}#{s['index']}",
                    f"sentence at {when} brings no cut, reveal, transform or camera "
                    f"event: {s['text'][:90]!r}"))
    return out


def summary(mapped):
    """Counts the report prints: covered, uncovered, reveal-bearing."""
    total = len(mapped)
    covered = sum(1 for s in mapped if s["events"])
    reveal = sum(1 for s in mapped
                 if {"label", "action", "counter", "hud"} & set(s["kinds"]))
    return {"sentences": total, "with_event": covered,
            "without_event": total - covered,
            "with_reveal": reveal,
            "coverage_share": round(covered / total, 4) if total else None}
