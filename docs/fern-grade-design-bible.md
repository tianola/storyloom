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

## Round 2 (2026-12-16): environment, cast, map/document, exact timing
11. Environment depth: every beat declares `environment`
    (studio/campus/office/server/document/map/street/stage or null void);
    look.shoot dresses foreground/midground/background/practicals from
    lighting.environment_plan. One focal subject, accent a hairline,
    readable in grayscale and at 320px mobile width.
12. Cast declared per beat (`cast: [{role, lead, screen, height}]`, 8 roles
    in characters.CAST, one stylized faceless family). cast_beats=0 is a
    failed decision. people-row builds declared roles via sets.people_row.
13. Geographic map default Natural Earth public domain (`geo-map` scene:
    coastlines, borders, place labels, country-to-city move); schematic
    only with SCHEMATIC tag. Document viewer shows the whole sheet,
    highlight sweep on the spoken word, provenance visible, reconstruction
    stamped as such. Standards: docs/MAP-DOCUMENT-STANDARDS.md.
14. Palette single source style.json, canonical accent #d9822b; drift is an
    error in lighting.palette_drift and tools/video_system.py alike.
15. Exact word timing: Kokoro marks primary, faster-whisper forced
    alignment for Piper (make_episode captions stage wires it; provenance
    sidecar + WER). Estimate timing never binds a label/cut/SFX.
16. Pacing declared: episode.json narration.length_scale {hook, body,
    hook_lines}; narrate_piper reads it, the request carries it per line,
    the manifest records it. Long travel glides split into known cuts on
    word boundaries (fern_grade.long_shot_splits), max shot ~12s.
17. Archive place-establishing holds only its first ~5-6s: a shots split
    hands the rest of the line to a map/document/timeline beat.
18. Empty-frame definition + visual gate v2 in docs/PRODUCTION-GUIDE.md;
    tool adopt/trial/skip in docs/TOOLS.md.
