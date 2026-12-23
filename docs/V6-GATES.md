# Storyloom v6 gates (added to v5, nothing relaxed)

All v5 gates in docs/V5-GATES.md apply unchanged (audio LUFS/TP/LRA/
corr/side-mid, visual lum/dark/bright/pastel/sat/detail, REA,
captions = script, narration wpm, ASR WER, motivation manifest with
14 cues / 6 bed states / cuts <= 6 / peaks <= 4 / locked >= 25%,
fixtures R and P must FAIL). make_v6 asserts cue/bed counts
explicitly so version=v6 cannot bypass the v5 count checks.

Added v6 gates (work/shorts-v6/gates_v6.py):
- Storyboard: exactly 23 shots, contiguous 0-73.041 s, every shot
  has subject/kind/word/cause, hard cuts <= 6.
- Framing (measured rows, missing = FAIL): size band by kind
  (person 0.55-0.70 frame height, object 0.50-0.75 width,
  macro 0.70-0.95 width, payoff 0.45-0.70 height), subject centre
  cy 0.42-0.54, cx 0.30-0.70, occlusion <= 0.10, competitors <= 4,
  scale ratio p90/p10 >= 1.5.
- Signal (measured on rendered frames): signal pixel share
  0.02-0.08, simultaneous paths <= 1 (payoff V6-22 <= 4), ray core
  >= 3 px at 1080 wide, circular signal region banned.
- Gait/contacts: height 1.65-1.85 m, cadence 90-130 (target
  100-120), stance fraction 0.55-0.65, bob/sway/breathing/lag in
  research bands, walk distance = root speed x time, analytic foot
  slide <= 0.008 m, no teleport except at declared cuts,
  breath-CSI correlation >= 0.90. Blender probe additionally
  measures depsgraph stance slide (v6: 1.4 mm), bob, counter-swing,
  toe penetration.
- Signal model: attenuated amplitudes in (0,1], strictly decreasing
  with material dB, still body => still CSI, packets travel TX->RX,
  Fresnel radius plausible.

Measurement schemas:
- framing-probe.json: [{shot, kind, t, cx, cy, size_frac, w_frac,
  h_frac, occlusion_frac, competitors}] from --probe-framing;
  final check re-measures with object-index masks on cloud frames.
- signal-measurements.json: [{shot, share, paths, core_px_1080,
  circular}] from rendered frames; QC fails until it exists.
