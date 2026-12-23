# -*- coding: utf-8 -*-
"""Soft captions (SRT) from exact word marks — shared core, short + long.

Contract: <=2 lines x 42 chars per cue, and NO word is ever dropped.
The pre-2026-12-19 wrapping kept ``wrapped[:2]`` and silently truncated
the last word of any line needing a third wrapped row (measured: gps
cue 2 "...every single [day]", gps cue 15 "...nanoseconds of [error]",
radar cue 4 "...Allied radar [equipment]" — asr-gate README, Gap 3).
Now a long line splits into consecutive cues, each timed from the exact
word marks of the words it contains, so caption tokens == script tokens
by construction (asserted in tests and in ``captions_srt`` itself).
"""
from __future__ import annotations

from pathlib import Path

MAX_CHARS = 42
MAX_LINES = 2


def wrap_words(words, max_chars=MAX_CHARS):
    """Greedy wrap a word list into rows of <= max_chars. Lossless."""
    rows, cur = [], ""
    for word in words:
        if len(cur) + len(word) + 1 > max_chars and cur:
            rows.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        rows.append(cur)
    return rows


def _stamp(s):
    ms = int(round(s * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def line_cues(words, max_chars=MAX_CHARS, max_lines=MAX_LINES):
    """words: [(text, start, end), ...] for one narration line.

    Returns [(start, end, [row, ...]), ...] — one cue normally, more when
    the line needs > max_lines wrapped rows. Cue times come from the
    first/last word actually shown in that cue.
    """
    if not words:
        return []
    rows = wrap_words([w[0] for w in words], max_chars)
    # map each wrapped row back to its word span (wrap is greedy/lossless)
    spans, idx = [], 0
    for row in rows:
        n = len(row.split())
        spans.append((idx, idx + n))
        idx += n
    cues = []
    for i in range(0, len(rows), max_lines):
        chunk_rows = rows[i:i + max_lines]
        lo = spans[i][0]
        hi = spans[i + len(chunk_rows) - 1][1]
        cues.append((words[lo][1], words[hi - 1][2], chunk_rows))
    return cues


def captions_srt(lines, out_srt):
    """lines: dicts with 'words' [(text,start,end)] or Word objects, or
    {'text','start','end'} (word times interpolated evenly — only when
    exact marks genuinely do not exist). Writes SRT, returns path.
    Raises AssertionError if caption tokens != script tokens."""
    cues, script_tokens = [], []
    for line in lines:
        words = _line_words(line)
        script_tokens.extend(w[0] for w in words)
        cues.extend(line_cues(words))
    caption_tokens = [tok for _, _, rows in cues
                      for row in rows for tok in row.split()]
    assert caption_tokens == script_tokens, (
        "caption tokens != script tokens: "
        f"{caption_tokens!r} vs {script_tokens!r}")
    blocks = [f"{i}\n{_stamp(a)} --> {_stamp(b)}\n" + "\n".join(rows) + "\n"
              for i, (a, b, rows) in enumerate(cues, 1)]
    Path(out_srt).write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def _line_words(line):
    raw = line.get("words") if isinstance(line, dict) else None
    if raw:
        out = []
        for w in raw:
            if hasattr(w, "text"):            # storyloom.voice.Word
                out.append((w.text, w.start, w.end))
            else:                              # (text, start, end) tuple
                out.append((w[0], float(w[1]), float(w[2])))
        return out
    text = line["text"] if isinstance(line, dict) else line.text
    start = float(line["start"] if isinstance(line, dict) else line.start)
    end = float(line["end"] if isinstance(line, dict) else line.end)
    toks = text.split()
    if not toks:
        return []
    step = (end - start) / len(toks)
    return [(tok, start + i * step, start + (i + 1) * step)
            for i, tok in enumerate(toks)]


def srt_tokens(srt_path):
    """All caption tokens in an SRT file, in order (for equality tests)."""
    import re
    text = Path(srt_path).read_text(encoding="utf-8")
    tokens = []
    for block in re.split(r"\n\s*\n", text.strip()):
        rows = block.strip().splitlines()
        if len(rows) >= 3 and "-->" in rows[1]:
            tokens.extend(" ".join(rows[2:]).split())
    return tokens
