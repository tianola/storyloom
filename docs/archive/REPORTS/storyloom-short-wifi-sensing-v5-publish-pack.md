# Storyloom Wi-Fi v5 — publish pack (PROOF ONLY, not published)

Title: Your Router Can Sense You
Thumbnail text: NO CAMERA / IT SENSES YOU
Description: Your router has no camera, yet it can notice you moving. How Wi-Fi
sensing works: reflections, CSI, MIT skeleton through a wall, Carnegie Mellon
24 regions, IEEE 802.11bf. Check whether motion sensing is enabled on your gateway.
Tags: wifi sensing, 802.11bf, CSI, MIT, Carnegie Mellon, privacy, router

Sources:
- https://ieeexplore.ieee.org/document/11184214
- https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls
- https://arxiv.org/html/2301.00250
- https://www.rogers.com/support/home-security/how-to-use-wifi-based-motion-sensing
- https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935107

Claim notes: lab systems, not home routers filming you; motion sensing is
opt-in on home gateways. Skeleton/24-region results are controlled-lab
research (MIT RF-Pose, CMU DensePose From WiFi).

## What changed vs v3/v4
- v4 causality (10 setups) on v3 image: same dark room/router/materials/
  lighting/grade from workflow/blender_signal, MPFB human body, straight
  multipath beams only. No pastel, no low-poly mannequin, no signal
  circles/rings, no 2D downgrade.
- Removed: 28 modulo shots, anchor/signal parity, ping-pong, explode by
  progress, trigger punch/border x25, numbered labels, 5 ui_tick
  gap-fillers, zoom-through filler, bed fractions.
- Sound: 14 motivated cues with hierarchy peaks body/skeleton/room,
  declared silences, 6 meaning-turn bed states.
- Voice unchanged v3 (237 words, 198.8 wpm), captions bottom.

## Measured
- Motivation manifest: PASS {'camera': 9, 'cut': 3, 'hero': 3, 'label': 3, 'music': 6, 'sfx': 14, 'visual': 26};
  fixture R random FAIL (179 failures);
  fixture P pastel FAIL (['P5 stereo corr 0.974 > 0.97 near-mono', 'V3 REA strength median 13.77 < 16', 'V4 REA changed p90 13.85% < 16%', 'P1 C1 stem ST -20.0 < -18 inaudible', 'P1 C2 stem ST -20.0 < -18 inaudible', 'P1 C3 stem ST -20.0 < -18 inaudible', 'P1 C4 stem ST -20.0 < -18 inaudible', 'P1 C5 stem ST -20.0 < -18 inaudible', 'P1 C6 stem ST -20.0 < -18 inaudible', 'P1 C7 stem ST -20.0 < -18 inaudible', 'P1 C8 stem ST -20.0 < -18 inaudible', 'P1 C9 stem ST -20.0 < -18 inaudible', 'P1 C10 stem ST -20.0 < -18 inaudible', 'P1 C11 stem ST -20.0 < -18 inaudible', 'P1 C12 stem ST -20.0 < -18 inaudible', 'P1 C13 stem ST -20.0 < -18 inaudible', 'P1 C14 stem ST -20.0 < -18 inaudible']).
- Audio: -14.07 LUFS, TP -1.7 dBTP,
  LRA 4.24, stereo corr 0.871,
  side/mid 6.96%, low200 0.501,
  cues 14.
- REA: strength median 16.25, changed p90
  17.75%, still 9.89%,
  max still 0.6s.
- Visual vs v3: mean lum 0.166 (v3
  0.188), dark
  67.7%, pastel 2.05%, detail
  1288.5 vs v3
  1574.0.
- ASR: {'media': 'F:\\AI-PROJECTS\\longform-explainer\\work\\wifi-sensing-v5\\wifi-sensing-v5-en.mp4', 'model': 'base.en', 'method': 'per-utterance', 'hypothesis': 'Your router has no camera, yet it can notice you moving. Not your face, not your name, just your body disturbing radio waves. Every Wi-Fi signal bounces off walls, furniture, floors, and people. Your receiver measures those reflections to decode data correctly. that measurement has a name, Channel State Information, or CSI. Walk through the room and the pattern changes instantly. and lab systems, even breathing can alter that pattern. Some home gateways already turn those changes into motion alerts. No lens, no microphone, just disrupted signals between devices. but researchers pushed much further than simple motion detection. At MIT, a custom radio turned reflections into a walking skeleton. Kept working through a wall, where cameras saw nothing. Carnegie Mellon, Wi-Fi signals map 24 body', 'per_utterance_hypothesis': "['Your router has no camera, yet it can notice you moving.', 'Not your face, not your name, just your body disturbing radio waves.', 'Every Wi-Fi signal bounces off walls, furniture, floors, and people.', 'Your receiver measures those reflections to decode data correctly.', 'that measurement has a name, Channel State Information, or CSI.', 'Walk through the room and the pattern changes instantly.', 'and lab systems, even breathing can alter that pattern.', 'Some home gateways already turn those changes into motion alerts.', 'No lens, no microphone, just disrupted signals between devices.', 'but researchers pushed much further than simple motion detection.', 'At MIT, a custom radio turned reflections into a walking skeleton.', 'Kept working through a wall, where cameras saw nothing.', 'Carn", 'wer': '0.0295', 'wer_pct': '2.95', 'verdict': 'PASS', 'substitutions': '5', 'deletions': '2', 'insertions': '0', 'ref_tokens': '237', 'errors': "[{'type': 'sub', 'ref': 'in', 'hyp': 'and', 'at': 61}, {'type': 'del', 'ref': 'it', 'hyp': '', 'at': 109}, {'type': 'del', 'ref': 'at', 'hyp': '', 'at': 119}, {'type': 'sub', 'ref': 'mapped', 'hyp': 'map', 'at': 124}, {'type': 'sub', 'ref': 'replaced', 'hyp': 'replace', 'at': 133}, {'type': 'sub', 'ref': 'ieee', 'hyp': 'iaee', 'at': 173}, {'type': 'sub', 'ref': 'about', 'hyp': 'but', 'at': 205}]"}
- QC pass: True (see qc-v5.json). No publication made.

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth af_heart, unchanged v3.
- 3D: Blender 4.5.15 Eevee procedural v3 set/materials; MPFB2/MakeHuman
  body (CC0 system assets, suit/boots CC0), dark suit variant.
- Music/SFX: synthesised in code (storyloom/sound_v5.py), no samples.
- Fonts: Inter (OFL). No stock/AI imagery, no logos.
