# Storyloom v13 progress (21/12/2026)

- Order: implement v13 Wi-Fi proof only. Exactly the approved
  final script (27 lines, 223 words, ripple plant/payoff).
  Only script/voice/timing/captions + minimal dependent
  labels/HUD/anchors/gates. Protect v12 animation/signal/
  visuals/scales/explainer/sound/bottom subtitles. Other four
  untouched, no publication/merge, no hf.co download/approval,
  no Modal spend.
- Safety first: v12 one-time scheduled tasks
  (StoryloomV12Push/Rerender2/Rerender/Make/Render, next run
  23:55-23:59) found Ready and Disabled before they could
  overwrite v12 outputs. Not re-armed.
- Branch `v13-script-hook` from v12 `ec030a2`;
  `work/shorts-v12` copied to `work/shorts-v13` (files renamed
  v13), output `work/wifi-sensing-v13`, frames
  `G:\storyloom-v13\frames` (new, empty). Voice OUT trap fixed:
  `voice_v13.py` writes to wifi-sensing-v13, not v11.
- Voice attempt 1 (paragraph/beat groups): 100.905 s, 132.8 wpm,
  ASR 0 substitutions / 1 deletion / 32 insertions, but sentence
  gaps inside groups measured 50-100 ms: pauses still missing.
  Probe: ellipsis in TTS text adds only ~50-140 ms. Rejected.
- Voice attempt 2 (sentence units, designed pauses): 49 units,
  pauses 140-560 ms by joint, measured gaps 155-726 ms.
  105.493 s, 126.9 wpm, sanity pass, ASR WER 0.0 (0/0/0 over
  223 tokens). Kokoro am_michael speed 1.00, no DSP. No script
  word changed; respellings pronunciation-only.
- Wiring: anchors rebound to new tokens (ripple plant/payoff),
  HUD + 3D label P1 -> RIPPLE, beat sheet/architecture/
  motivation/line visuals/QC strings updated, 25 hardcoded
  acting keys + 3 face beats rebased to anchors (poses
  unchanged), V7-22 offset sensor-8.20 so payoff opens line 25.
- Pre-render PASS (only natural-pace wpm waivers), framing probe
  23 shots, audio PASS after mix-bus calibration (bed +1.5 dB,
  ratio 2.0; LRA 5.4 -> 4.93, LUFS -14.10, TP -1.64).
- Render 4 chunks scheduled task: 3190/3190 frames. Encode FULL
  106.343 s / preview / contact / side-by-side v12-v13.
- First QC FAIL gates_v7 S1 field thickness V7-03 4px, V7-05
  12px. Stills probe: gain 1.9 overshot share band, gain 1.30
  calibrated (same field model). Also fixed hardcoded v12 V7-06
  subcam 10.95 -> measures-0.85. Rerender frames 204-297,
  435-493 only. Final QC V13_DONE pass=True EXIT 0: captions
  226/226, ASR master WER 0.009 (1 sub, 1 del), REA 10/11,
  frame audit 3190/3190 black 0 still 0, gates_v7 [].
- Report + deliverables in ~/workspace/your_files/storyloom-v13/.
  Gate remains Thanasis watching/listening; no hook/naturalness
  claim from metrics. No publication/merge/rollout.
