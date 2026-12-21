# Storyloom v12 Wi-Fi proof (character acting + analytic signal field)

Base: v11-kokoro-michael-natural (c12ddab). ONLY character and
signal change (Thanasis 2026-12-21 15:21: "μην αλλάξεις τίποτα
άλλο στον κώδικα, μόνο ό,τι χρειάζεται και πρέπει να αλλάξει για
animation και συχνότητες. Προστάτευσε όλα τα καλά μέρη.").
Voice Kokoro Michael (file hash identical to v11), script, HUD,
story, realistic scales, explainer zoom-in, sound, subtitles and
the other four shorts are untouched. No publication/merge/rollout.

Thanasis verdict on v11: character moves "περίεργα/αφύσικα/άσκοπα"
without real animation; frequencies are "χαζές φωτεινές γραμμές".

## Character (technique -> code -> gate -> proof)

- Intention per beat/word: 54-key cue sheet in `v7_core.ACTING_KEYS`,
  every key carries a stated intention sentence tied to a word anchor
  (presents the bounce, looks to the wall, hand to chest on
  "breathing", negation head-shakes, counting conditions, payoff
  open stance). Gate: `gates_v7.validate_acting` (intention length,
  channel bounds, timeline coverage, no pops >6 deg/frame).
- No aimless wiggle: whole-rig lean/roll/yaw/breath-scale sine
  deleted; breath lives in chest/shoulders/head with lag. Motion is
  keyframed (pose action for stand, NLA layer over the walk clip),
  smoothstep slow-in/out, speed-capped, moving holds.
- Gaze leads: eyes 0 ms, head roll 100 ms, arm 140 ms, weight
  160 ms, torso 200 ms, elbow 240-320 ms (stagger, anti-twinning).
  Gate A3 checks the order.
- Weight/COM: stand feet planted asymmetric stagger, COM weight
  shift + pelvis drop from the cue sheet with IK foot compensation
  (contacts do not slide). Walk: feet under hips (step width
  0.42 -> 0.25 m), stance slide ~0 measured, heel-toe pitch,
  toe-out L +5/R -6 deg, toe penetration fixed (toe z +0.0085 m),
  asymmetric arm counter-swing with elbow drag, head stabilised
  against pelvis bob/roll/yaw, chest counter-rotation.
  Proof: `probe_feet.py` world-coordinate measurements.
- Face: blink beats at gaze keys, worried at alerts/disrupted,
  smile at payoff, relaxed hands. Eye movement is subtle (rig
  limitation, declared); gaze reads through head/neck/chest.

## Signal (technique -> code -> gate -> proof)

- Analytic volumetric field |E|^2: complex sum of direct + 5 image
  sources (back wall/floor/ceiling/left/right, reflection phase pi)
  + sofa and body scatterers, in a Principled Volume shader built
  from the same equations as `v7_core.field_complex`. Nodes and
  antinodes are interference, not decoration. Gate F1: node/
  antinode intensity ratio > 20 (measured ~139). F3: fringe
  spacing ~lambda/2 measured along a ray.
- Gaussian packet envelope (sigma 0.34 m, front 1.35 m/s, period
  2.9 s) modulates the field; request/feedback beats re-centre it
  on TX/RX. Gate F4.
- Body/wall radio shadow + absorption in the shader and in
  `shadow_factor` (body -6 dB, wall -9 dB declared). Gate F2.
- CSI explainer: H(f_k) from the same multipath set
  (`core.csi_complex`); still body = exactly still CSI, breath
  (1.2 cm chest) and body motion rotate phase. Gate F5.
- No lines/rings/circles/laser/particle spheres: old layers hidden,
  zero beam paths drawn. Measured on rendered frames: cyan share,
  dotted_frac (isolated-pixel fraction, gate <= 0.05), field
  thickness >= 40 px at 1080 wide (a field, not a line).

## Declared visual scales / limits (honest)

- lambda_vis 0.42 m vs real 0.125 m at 2.4 GHz (~3.4x, same
  exaggeration class as v11); phase speed 0.38 m/s and envelope
  1.35 m/s are slow-motion, not c.
- Analytic image-source approximation, not FDTD/Sionna ray tracing;
  one sofa scatterer stands for furniture; body is one scatterer +
  shadow cone, not a full dielectric volume.
- Character is procedural keyframed acting on the existing rig,
  not mocap; no new models/assets downloaded. Skeleton readout is
  stylised but now follows the same gait model as the body.
- Naturalness/flawlessness is judged by Thanasis watching, never
  by these metrics; gates are guardrails against false claims.

Pipeline: copy v11 voice/marks unchanged -> make_v12.py
--pre-render-only -> render_v12.bat (lean TAA8, 4 chunks,
G:\storyloom-v12\frames) -> make_v12.py --frames
G:\storyloom-v12\frames (encode FULL 1080x1920/preview/contact/
v11-vs-v12 side-by-side + QC: frame audit, REA, ASR, captions,
-14 LUFS, signal measurements).

Gate: Thanasis watching the FULL. No rollout to the other four
without his verdict.
