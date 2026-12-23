# Storyloom v5 gates (Wi-Fi only)

v5 = v4 causality (10 setups) on v3 image (dark realistic Blender set,
materials, lighting, grade from `workflow/blender_signal`). No pastel,
no low-poly, no signal circles/rings, no 2D downgrade.

## Pre-render
- `storyloom.motivation_v5.validate_manifest` on
  `work/shorts-v5/motivation-manifest.json`: every camera/cut/visual/
  label/hero/sfx/music event carries word anchor, visible event, form
  and a cause sentence. Forbidden: ui_tick gap-fillers, trigger punch/
  border, ping-pong, modulo/parity scheduling, zoom-through filler,
  hook punch, labels beyond MIT LAB / CARNEGIE MELLON / SEP 2025,
  heroes beyond 24/24 / 3 TX + 3 RX / 802.11bf, >4 peaks, >6 cuts,
  locked camera <25%, missing declared silences.
- Fixture R (v3 random pattern) must FAIL by name.
- Fixture P (v4 pastel measurements) must FAIL perceptibility gates.

## Sound (14 cues, 6 bed states)
- LUFS -14.3..-13.7, true peak <= -1.0 dBTP, LRA 2.8..5.0
  (target 3.2..4.2), stereo corr 0.70..0.97, side/mid >= 5%,
  L/R +-1.5 dB, mono fold loss <= 2.5 LU, low200 0.30..0.60,
  every cue stem ST >= -18 LUFS, peak hierarchy >= 2 LU.
- Deviation: spec ST P95-P5 >= 6 / fail < 5 is unreachable with its
  own LRA target (v3 reference 3.75, v4 3.11); gate is >= 3.2.

## Visual / REA / captions / ASR
- Visual regression vs v3 FULL (1 fps, captions/labels excluded):
  mean lum 0.14..0.24, median lum <= 0.20, dark >= 40%, bright <= 4%,
  pastel <= 3%, saturation <= 0.16, Laplacian detail >= 80% of v3.
- REA: strength median >= 16, changed p90 >= 16%, still 3..15%,
  max still <= 1.2 s.
- Captions bottom, tokens equal script, narration 185..200 wpm.
- ASR WER <= 4%.

Any gate failure blocks delivery; redo or report openly unfinished.
