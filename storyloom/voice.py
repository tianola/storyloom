"""Voice-first: words are the clock. Everything else is scheduled on them."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

_SENTENCE_END = re.compile(r"[.!?…][\"'”’)]?$")


@dataclass(frozen=True)
class Word:
    text: str
    start: float
    end: float
    uid: str = ""

    @property
    def clean(self) -> str:
        return self.text.strip(".,!?;:\"'“”‘’()[]").lower()


@dataclass
class Sentence:
    words: list[Word]

    @property
    def text(self) -> str:
        return " ".join(w.text for w in self.words)

    @property
    def start(self) -> float:
        return self.words[0].start

    @property
    def end(self) -> float:
        return self.words[-1].end

    @property
    def duration(self) -> float:
        return self.end - self.start


def words_from_timing(data, beat: str | None = None) -> list[Word]:
    """Accept the repo word_timing shape {beat: [{word,start,end,uid}]},
    a flat list of those dicts, or REA transcript segments."""
    rows: list[dict] = []
    if isinstance(data, dict) and "segments" in data:
        for seg in data["segments"]:
            rows.extend(seg.get("words", []))
    elif isinstance(data, dict):
        keys = [beat] if beat else list(data)
        for key in keys:
            rows.extend(data.get(key, []))
    elif isinstance(data, list):
        rows = data
    words = []
    for r in rows:
        text = r.get("word") or r.get("w") or r.get("text") or ""
        if text:
            words.append(Word(str(text), float(r["start"]), float(r.get("end", r["start"])),
                              str(r.get("uid", ""))))
    return sorted(words, key=lambda w: w.start)


def load_words(path, beat: str | None = None) -> list[Word]:
    return words_from_timing(json.loads(Path(path).read_text(encoding="utf-8")), beat=beat)


def sentences(words: list[Word]) -> list[Sentence]:
    out, cur = [], []
    for w in words:
        cur.append(w)
        if _SENTENCE_END.search(w.text):
            out.append(Sentence(cur))
            cur = []
    if cur:
        out.append(Sentence(cur))
    return out


def wpm(words: list[Word]) -> float:
    if len(words) < 2:
        return 0.0
    span = words[-1].end - words[0].start
    return round(len(words) / span * 60, 1) if span > 0 else 0.0


def words_before(words: list[Word], seconds: float) -> int:
    return sum(1 for w in words if w.start < seconds)


def hook_budget(words: list[Word], mode) -> list[dict]:
    """Hook findings against the mode budget. Measured basis: Keyframes hook
    ~21 words/6s, 107/30s, first word 0.0-0.2s; Fern ~68 words/30s, stakes
    by 20s, promise by 30s."""
    findings = []
    if not words:
        return [{"level": "error", "code": "hook-no-voice", "message": "no words: voice comes first"}]
    hook = mode.hook
    first = words[0].start
    if first > hook["first_word_max_s"]:
        findings.append({"level": "warn", "code": "hook-first-word-late",
                         "message": f"first word at {first:.2f}s, budget <= {hook['first_word_max_s']}s"})
    if mode.name == "short":
        n6, n30 = words_before(words, 6), words_before(words, 30)
        if n6 < hook["words_first_6s_min"]:
            findings.append({"level": "warn", "code": "hook-words-6s",
                             "message": f"{n6} words in first 6s, budget >= {hook['words_first_6s_min']}"})
        if words[-1].end >= 30 and n30 < hook["words_first_30s_min"]:
            findings.append({"level": "warn", "code": "hook-words-30s",
                             "message": f"{n30} words in first 30s, budget >= {hook['words_first_30s_min']}"})
    else:
        n30 = words_before(words, 30)
        lo, hi = hook["words_first_30s"]
        if words[-1].end >= 30 and not lo <= n30 <= hi:
            findings.append({"level": "warn", "code": "hook-words-30s",
                             "message": f"{n30} words in first 30s, budget {lo}-{hi} (target {hook['words_first_30s_target']})"})
    return findings
