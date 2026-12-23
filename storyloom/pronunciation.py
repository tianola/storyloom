# -*- coding: utf-8 -*-
"""TTS-input respellings for names Kokoro/ASR mangle (Gap 3, 19/12/2026).

Applied ONLY to the Kokoro input text ("spoken" form); captions, script
and on-screen text keep the correct spelling. Every respelling preserves
the token count of the original, because exact word marks are read from
the duration tensor per spoken token and zipped back onto script words
(tools/word_marks.py: "a respelling keeps the word count").

Source measurements: asr-gate expert, base.en WER on all 5 masters +
small.en cross-check; full list with heard-as evidence in
pronunciation-fixes.json next to this module. Keep a respelling only if
the ASR gate recovers the word after re-voice; re-run the gate always.
"""
from __future__ import annotations

import re

# script token -> spoken token (same token count, punctuation preserved
# by apply_respelling)
RESPELLINGS = {
    # A/B measured 19/12/2026 v2 round 1: hyphenated/CAPS respellings
    # (DEN-soh, MAG-ne-trons, PAT-ent, RAY-thee-on, SAT-uh-lites,
    # KWEN-tin, mun-DAN-i-tee, VEE-i-kul) made Kokoro spell letters or
    # split words and WER got WORSE (radar voice 17.2%). They are gone.
    # Only respellings that survived measurement stay; everything else
    # is fixed by per-line speed, not spelling.
    "DENSO": "Dennso",                  # A/B: line-initial Denso heard "and so";
                                        # Dennso recovered exact (0% line WER)
    "Jardetzky": "Jardetsky",           # phonetic spelling, one token
    "IEEE": "I-triple-E",               # spoken form; ASR normalization
                                        # maps "i triple e" back to ieee
}

_CONTEXT = set()


def apply_respelling(text: str) -> str:
    """Return the Kokoro input form of one narration line.

    Token count is preserved exactly; trailing punctuation stays attached.
    """
    tokens = text.split()
    out = []
    for i, tok in enumerate(tokens):
        m = re.match(r"^([A-Za-z][A-Za-z\-]*)([.,:;?!\"']*)$", tok)
        if m and m.group(1) in RESPELLINGS:
            word = m.group(1)
            if word == "Der":
                nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
                nxt = re.sub(r"[^A-Za-z\-]", "", nxt)
                if (word, nxt) not in _CONTEXT:
                    out.append(tok)
                    continue
            out.append(RESPELLINGS[word] + m.group(2))
        else:
            out.append(tok)
    spoken = " ".join(out)
    assert len(spoken.split()) == len(tokens), (text, spoken)
    return spoken
