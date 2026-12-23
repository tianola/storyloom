"""Storyloom v10 A/B: same script lines, same direction, 4 candidates.

  kokoro_v9        v9 shape: speed 1.25, no pauses, no colour
  kokoro_directed  per-beat speed/pitch/gain + directed pauses/breath
  chatterbox       original, exaggeration/cfg per emotion + pauses
  chatterbox_turbo paralinguistic tags + pauses, native breath

Run kokoro candidates with the repo .venv, chatterbox candidates
with the isolated TTS venv.  Output: work/wifi-sensing-v10/ab/<name>.wav
+ <name>.json (line spans, params, generation time).  Word marks and
WER come from align_marks.py so every candidate is measured alike.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import voice_direction as vd
import voice_synth as vs

OUT = vs.REPO / "work/wifi-sensing-v10/ab"


def main() -> int:
    name = sys.argv[1]
    lines_all = vs.script_lines()
    rows = [vd.BY_LINE[n] for n in vd.AB_LINES]
    lines = [lines_all[n - 1] for n in vd.AB_LINES]
    t0 = time.time()
    marks_rel = None
    if name == "kokoro_v9":
        pcms, marks_rel, params = vs.kokoro_lines(
            lines, rows, directed=False, tmp=OUT / "tmp")
        # v9 shape: no directed pauses at all
        flat = [dict(r, pause_after_ms=0, breath_before=False)
                for r in rows]
        pcm, spans = vs.assemble(pcms, flat, breath=False)
    elif name == "kokoro_directed":
        pcms, marks_rel, params = vs.kokoro_lines(
            lines, rows, directed=True, tmp=OUT / "tmp")
        gains = [r["gain_db"] for r in rows]
        pcm, spans = vs.assemble(pcms, rows, breath=True, gains_db=gains)
    elif name in ("chatterbox", "chatterbox_turbo"):
        pcms, params = vs.chatterbox_lines(
            lines, rows, turbo=name.endswith("turbo"))
        pcm, spans = vs.assemble(
            pcms, rows, breath=not name.endswith("turbo"))
    else:
        raise SystemExit(f"unknown candidate {name}")
    OUT.mkdir(parents=True, exist_ok=True)
    vs.write_wav(OUT / f"{name}.wav", pcm)
    marks = None
    if marks_rel is not None:
        marks = []
        for span, lm in zip(spans, marks_rel):
            for m in lm:
                marks.append({**m,
                              "start_s": round(span["start_s"] + m["start_s"], 3),
                              "end_s": round(span["start_s"] + m["end_s"], 3)})
    (OUT / f"{name}.json").write_text(json.dumps(
        {"candidate": name, "lines": vd.AB_LINES,
         "script": lines, "spans": spans, "params": params,
         "exact_marks": marks, "duration_s": round(len(pcm) / vs.SR, 3),
         "wall_s": round(time.time() - t0, 1)},
        indent=1), encoding="utf-8")
    print(f"AB_OK {name} dur={len(pcm)/vs.SR:.2f}s "
          f"wall={time.time()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
