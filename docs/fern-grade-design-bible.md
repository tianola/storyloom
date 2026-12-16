# Storyloom design bible — fern-grade redesign (2026-12-16)

Logic measured from 28-video catalog + 8 deep reference documentaries
(187.6 min). Own identity only: no copied branding, assets, music or voice.

## Grammar
1. Cold open scene + time/place stamp (0-15s), stakes by 15-30s,
   explicit promise/question 35-115s, branding only after value.
2. Narration ~145-185 wpm, sentences mean 8-16 words, a turn or question
   at least every 75s, number anchors regularly.
3. Open loops: at least one per chapter, each naming open/close lines;
   chapter boundaries re-hook. Payoff late, loops close in escalating order.
4. Known-cut rhythm is primary: 8-20 cuts/min, hook >=18 shots in first
   minute, median shot 1.6-5s, unequal lengths (CoV >=0.35), held payoff
   shots are deliberate. Camera presets: cold_open_push, evidence_punch,
   map_dive, board_scan, montage_burst, held_payoff, steady_explain.
5. Labels 1-4 words, 0.8-3.2/min, on the word that names them.
   One type scale (InterDisplay-Bold / Inter-Bold / Inter-Regular).
6. Dark base + one signature colour per episode. style.json is the single
   palette source; drift is an error, not a warning.
7. Sound: continuous music bed ducked under voice, cue sheet per beat
   with licence/provenance + synth fallback, -16..-13.5 LUFS,
   true peak <= -1 dBTP, almost no silence >0.7s.
8. Packaging before render: 3 title + 3 thumbnail variants, titles
   ~33 chars / 6 words, thumbnail 1-3 words complementing (not repeating)
   the title, promise line declared and paid early. Thumbnails are built
   from a real hero frame (tools/packaging.py).
9. Scene mix follows subject: 3D / map-diagram / document-screen /
   archive / people. Cast is a declared decision, never a default absence.
10. Evidence visible: document with marked line, dated place stamp,
    sources; claims stay verified, framing declared.

## Enforcement
- workflow/fern_grade.py (pure logic) + style.json:fern_grade thresholds.
- tools/qc_script.py: retention + packaging findings (warn-first).
- tools/qc_fern_grade.py: per-episode report (script, pacing windows,
  known rhythm per beat, scene mix, labels, cues).
- workflow/gates.py: fern-retention, fern-packaging, fern-known-rhythm,
  fern-type-color, fern-sound-cues. Tests: python/test_fern_grade.py.
