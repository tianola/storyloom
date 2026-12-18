"""One sentence, one image. Anchor transformation instead of montage.

plan_from_sentences turns exact word timing into declared visual events:
every sentence gets an event on a chosen word (the number word for count-up,
the longest content word otherwise), gaps longer than the mode rhythm get a
micro-event (push-in / anchor-pan) on a real word inside the gap, and the
plan reports coverage + rhythm findings instead of hoping the edit is dense.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import moves as moves_mod
from .voice import Sentence, Word, hook_budget, sentences as split_sentences

_NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
    "nineteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety",
    "hundred", "thousand", "million", "billion", "first", "second", "third",
}
_STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "on", "that", "it", "is", "was",
         "were", "are", "be", "been", "with", "for", "as", "at", "by", "from", "this"}


@dataclass
class Event:
    at: float
    word: str
    preset: str
    sentence_index: int
    anchor: str = "anchor"
    note: str = ""

    def as_dict(self) -> dict:
        return {"at": round(self.at, 3), "word": self.word, "preset": self.preset,
                "sentence": self.sentence_index, "anchor": self.anchor, "note": self.note}


@dataclass
class Plan:
    mode: str
    duration: float
    events: list[Event] = field(default_factory=list)
    findings: list[dict] = field(default_factory=list)
    sentence_count: int = 0

    @property
    def events_per_min(self) -> float:
        return round(len(self.events) / self.duration * 60, 2) if self.duration else 0.0

    @property
    def coverage(self) -> float:
        covered = {e.sentence_index for e in self.events}
        return round(len(covered) / self.sentence_count, 3) if self.sentence_count else 0.0

    def as_dict(self) -> dict:
        return {"mode": self.mode, "duration_s": round(self.duration, 3),
                "sentences": self.sentence_count, "coverage": self.coverage,
                "events_per_min": self.events_per_min,
                "events": [e.as_dict() for e in self.events], "findings": self.findings}


_SCALE_WORDS = {"hundred", "thousand", "million", "billion"}


def _key_word(sentence: Sentence) -> tuple[Word, str]:
    # count-up locks to the scale word ("thousand"), not the first number-ish
    # word ("December second", "one government system" are not counts)
    scale = [w for w in sentence.words if w.clean in _SCALE_WORDS or re.search(r"\d", w.text)]
    if scale:
        return scale[-1], "count-up"  # "one hundred twenty-five thousand" locks on thousand
    content = [w for w in sentence.words if w.clean not in _STOP and len(w.clean) > 2]
    pool = content or sentence.words
    return max(pool, key=lambda w: len(w.clean)), "reveal"


def plan_from_words(words: list[Word], mode, anchor: str = "anchor") -> Plan:
    sents = split_sentences(words)
    duration = words[-1].end if words else 0.0
    plan = Plan(mode=mode.name, duration=duration, sentence_count=len(sents))
    plan.findings.extend(hook_budget(words, mode))
    for i, sent in enumerate(sents):
        word, preset = _key_word(sent)
        if i == 0:
            preset = "reveal" if preset != "count-up" else preset
            note = "anchor already in frame 0; first reveal on the contradiction word"
        else:
            note = "one sentence, one image"
        plan.events.append(Event(at=word.start, word=word.text, preset=preset,
                                 sentence_index=i, anchor=anchor, note=note))
    # rhythm: no dead gap longer than the mode allows; fill with a micro-event
    # declared on a real word inside the gap (push-in / anchor-pan), never a cut.
    gap_max = mode.rhythm["event_gap_max_seconds"]
    plan.events.sort(key=lambda e: e.at)
    filled: list[Event] = []
    bounds = [0.0] + [e.at for e in plan.events] + [duration]
    micro = 0
    for a, b in zip(bounds, bounds[1:]):
        t = a
        while b - t > gap_max:
            t += mode.rhythm["event_every_seconds"]
            inside = [w for w in words if t - 0.5 <= w.start < b]
            if not inside:
                break
            w = min(inside, key=lambda x: abs(x.start - t))
            sent_idx = next((i for i, s in enumerate(sents) if s.start <= w.start <= s.end), 0)
            filled.append(Event(at=w.start, word=w.text,
                                preset="push-in" if micro % 2 == 0 else "anchor-pan",
                                sentence_index=sent_idx, anchor=anchor,
                                note="micro-event: rhythm gap filled on a word, no cut"))
            micro += 1
            t = w.start
    plan.events = sorted(plan.events + filled, key=lambda e: e.at)
    if plan.coverage < mode.qc["sentence_image_coverage_min"]:
        plan.findings.append({"level": "warn", "code": "sentence-image-coverage",
                              "message": f"coverage {plan.coverage} below {mode.qc['sentence_image_coverage_min']}"})
    if duration >= 30 and plan.events_per_min < mode.rhythm["events_per_min_min"]:
        plan.findings.append({"level": "warn", "code": "event-rhythm",
                              "message": f"{plan.events_per_min} events/min below {mode.rhythm['events_per_min_min']}"})
    for e in plan.events:
        moves_mod.preset_timing(e.preset, mode.moves)  # validates preset names
    return plan
