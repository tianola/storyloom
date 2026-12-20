# Storyloom Wi-Fi v4 — publish pack (PROOF ONLY, not published)

Title options: Your Router Can Sense You (No Camera) / Wi-Fi Can See You Move
Description: Your router has no camera, yet it can notice you moving. How Wi-Fi
sensing works: reflections, CSI, MIT skeleton, Carnegie Mellon 24 regions,
IEEE 802.11bf. Check whether motion sensing is enabled on your gateway.
Tags: wifi sensing, 802.11bf, CSI, MIT, Carnegie Mellon, privacy, router

## What changed vs v3 (motivation audit)
- 28 random shots -> 10 storyboard shots, 8 declared cuts (S06 wall is no-cut),
  4 camera moves with named causes, locked camera everywhere else.
- One room geography TX left -> person centre -> RX right in home and labs.
- Skeleton actually shown (procedural, joint-by-joint), 24 regions counted on
  the body, 3 TX + 3 RX counted on hardware, wall occludes person not skeleton.
- Removed: trigger punch/border x25, numbered labels 01-25, 5 ui_tick
  gap-fillers, hook punch, ping-pong signal playback, zoom-through filler,
  anchor explode-by-progress, decorative room micro-motion.
- Sound: 30 cues -> 16 motivated cues, 6 bed states / 5 meaning-turn changes,
  declared silences (L02, L10, L15-L17, L19/L21/L22, L23).
- Voice unchanged v3 (237 words, 194.7 wpm), captions bottom word-highlight.

## Measured
- Motivation manifest: PASS {'music': 6, 'shot': 1, 'visual': 24, 'sfx': 16, 'cut': 8, 'camera': 4}; v3 random fixture FAIL.
- Audio: -14.09 LUFS, TP -2.01 dBTP,
  LRA 2.95, stereo corr 0.974,
  low200 0.516, cues 16,
  max cue gap 11.48s (declared silence).
- REA: strength median 13.77, changed p90
  13.85%, still 7.42%,
  max still 0.6s.
- QC pass: True (see qc-v4.json). No publication made.
