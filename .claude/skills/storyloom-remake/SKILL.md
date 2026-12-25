---
name: storyloom-remake
description: Produce a Storyloom video (short 60-90s or long documentary) with the voice-first remake core. Use for any episode script, storyboard, render, packaging or QC work.
---

Διάβασε `docs/DESIGN-BIBLE.md` ολόκληρο και `storyloom/config.json` για τους
αριθμούς του mode, και `docs/NARRATION.md` πριν γράψεις αφήγηση. Πυρήνας: `storyloom/` (voice, plan, moves, sound,
packaging, qc, render, cli). Long-form render: Blender μέσω
`tools/make_episode.py`. Short-form σε οποιοδήποτε θέμα: `tools/make_short.py --topic "..."` (draft), μετά `--episode work/short-<slug> --final`. Reel με κύβους: `tools/make_reel.py --episode work/reel-<slug>`, πρότυπο το `work/reel-paper-mill`. Smoke: `python -m storyloom.cli smoke`.
QC πάντα μέτρηση στο master (`storyloom.cli qc`) και contact sheet με μάτια.
Ένα master ανά run, αγγλικά default, draft-first, χωρίς paid χωρίς έγκριση.
