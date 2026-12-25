"""Does a narration read like a person talking?

The user rejected two scripts on 2026-12-24 for sounding written by an AI ("Here is the promise: we will
separate three things"). What set them apart from the two reference videos, counted on the transcripts:

                              contractions per 100 words
    AI FOR SAVAGES reel       3.6
    fern, 28 minutes          1.4   (narrator and interviews)
    our rejected long         0.0
    our rejected reel         0.0

`problems` catches that and the stock phrases. It cannot tell a good script from a dull one: read the text
aloud as well (docs/NARRATION.md). The limits are in workflow/style.json, script.spoken, and the phrases in
workflow/language.json, stock_phrases.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
CONTRACTION = re.compile(r"\b(?:\w+n't|\w+'(?:re|ve|ll|d|m)|(?:it|that|there|here|he|she|what|who|where|how|let)'s)\b", re.I)
# "It's not X. It's Y", "not just X but Y"
CONTRAST = {
    "en": re.compile(r"\b(?:is|are|was|were)(?: not|n't)\b[^.?!;]*[.;,]\s+(?:it|that|this|they|he|she)(?:'s|'re| is| are| was| were)\b"
                     r"|\bnot (?:just|only|merely|simply)\b[^.?!]*\bbut\b|\bnot because\b[^.?!]*\bbut because\b", re.I),
    "el": re.compile(r"\bδεν (?:είναι|ήταν)\b[^.;!]*[.,]\s+(?:είναι|ήταν)\b|\bόχι (?:μόνο|απλώς)\b[^.;!]*\bαλλά\b", re.I),
}
# "Here is the promise: ...": a short lead-in and a colon is a device of the page
LEAD_IN = re.compile(r"(?:^|(?<=[.?!;]\s))([^\s:.?!;]+(?:\s[^\s:.?!;]+){0,6}):\s")
SENTENCE_END = {"en": re.compile(r"(?<=[.?!])\s+"), "el": re.compile(r"(?<=[.!?;\u037e])\s+")}


def _load(name):
    return json.loads((ROOT / "workflow" / name).read_text(encoding="utf-8"))


def limits():
    return _load("style.json")["script"]["spoken"]


def phrases(lang):
    return [re.compile(p, re.I) for p in _load("language.json")["stock_phrases"][lang]]


def problems(lines, lang="en"):
    """[(line index or None, what is wrong)] for a list of narration lines."""
    rule, found = limits(), []
    lines = [line.replace("\u2019", "'") for line in lines]
    words = sum(len(WORD.findall(line)) for line in lines)
    contrasts = []
    stock = phrases(lang)
    for i, line in enumerate(lines):
        for pattern in stock:
            hit = pattern.search(line)
            if hit:
                found.append((i, f"stock phrase {hit.group(0)!r}: say the fact itself"))
        hit = LEAD_IN.search(line)
        if hit:
            found.append((i, f"{hit.group(1) + ':'!r} announces the next words; nobody talks like that, say them"))
    text, starts = "", []
    for line in lines:
        starts.append(len(text))
        text += line.strip() + " "

    def line_at(position):
        return max(i for i, start in enumerate(starts) if start <= position)

    contrasts = [m for m in CONTRAST[lang].finditer(text)]
    allowed = int(words * rule["contrasts_per_1000_words"] / 1000)
    for hit in contrasts[allowed:]:
        found.append((line_at(hit.start()), f"{hit.group(0)[:60]!r} knocks down a claim nobody made; say what is true"))
    run, position = 0, 0
    for sentence in SENTENCE_END[lang].split(text.strip()):
        short = 0 < len(WORD.findall(sentence)) <= rule["fragment_words"]
        run = run + 1 if short else 0
        if run == rule["fragments_in_a_row"] + 1:
            found.append((line_at(position), f"{run} sentences in a row of {rule['fragment_words']} words or less, up to "
                          f"{sentence!r}: that is a trailer, join them"))
        position = text.find(sentence, position) + len(sentence)
    if lang == "en" and words >= rule["contractions_from_words"]:
        rate = 100 * len(CONTRACTION.findall(text)) / words
        if rate < rule["contractions_per_100_min"]:
            found.append((None, f"{rate:.1f} contractions per 100 words, people use at least {rule['contractions_per_100_min']}: "
                          "write it's, that's, don't, they're where you would say them"))
    return found
