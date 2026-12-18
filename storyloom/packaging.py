"""Packaging before script: title + thumbnail promise, fulfilled by 30s."""
from __future__ import annotations


def check_packaging(packaging: dict, mode) -> list[dict]:
    cfg = mode.config["packaging"]
    findings = []
    title = str(packaging.get("title", "")).strip()
    if not title:
        findings.append({"level": "error", "code": "packaging-title", "message": "no title"})
    else:
        words = len(title.split())
        if words > cfg["title_words_target"] + 3:
            findings.append({"level": "warn", "code": "packaging-title-length",
                             "message": f"title {words} words / {len(title)} chars, target ~{cfg['title_words_target']} words / {cfg['title_chars_target']} chars"})
        if title.isupper() and len(title) > 4:
            findings.append({"level": "warn", "code": "packaging-title-shout",
                             "message": "all-caps title reads as clickbait shout"})
    thumb_words = str(packaging.get("thumbnail_words", "")).strip()
    if thumb_words and len(thumb_words.split()) > cfg["thumbnail_words_max"]:
        findings.append({"level": "warn", "code": "packaging-thumbnail-words",
                         "message": f"thumbnail {len(thumb_words.split())} words, max {cfg['thumbnail_words_max']}, complementing not repeating the title"})
    if thumb_words and title and thumb_words.lower() in title.lower():
        findings.append({"level": "warn", "code": "packaging-thumbnail-repeat",
                         "message": "thumbnail words repeat the title instead of complementing it"})
    promise = packaging.get("promise_fulfilled_by_s")
    if promise is not None and float(promise) > cfg["promise_fulfilled_by_s"]:
        findings.append({"level": "warn", "code": "packaging-promise-late",
                         "message": f"promise fulfilled at {promise}s, budget by {cfg['promise_fulfilled_by_s']}s"})
    return findings
