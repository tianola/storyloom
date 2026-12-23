# Storyloom v6 — Wi-Fi proof (framing / gait / signal only)

Scope limit (Thanasis): agreed parts untouched — voice, narration
timing, sound cues/bed, captions at bottom, hook, dark v3 set/
materials/grade, labels, heroes, causal structure. Changes only to
animation/rig/gait, physics, framing/camera, signal asset, cloud
bundle. Wi-Fi only; other four shorts, masters, stashes untouched.
No full/heavy render on the PC: render in free cloud (Kaggle first,
Modal within 1 USD). No publication/push/merge.

## What was wrong in v5 (measured)
- Subject 3-8% of frame, centre cy ~60%, scale ratio 1.10x, 10+
  competing elements per shot.
- Rig scale 1.34 on a 1.661 m MPFB character = 2.23 m giant.
- Root speed ~0.31 m/s vs clip-matched ~1.5 m/s: foot skating.
  FK clip foot speed is sinusoidal (measured stance slide ~0.77 m/s
  even at matched average speed), so no root speed can plant it.
- Torso translation dropped by play_walk: frozen torso/head.
- Signal: many thin simultaneous beams, white surface plates,
  pulse dots; CSI bars sine-based, absent at pattern-change moments.

## v6 implementation
- `v6_core.py` — pure-Python single source: 23 audit shots, framing
  bands, gait constants measured from the real rig, IK foot targets,
  deterministic ray set, Fresnel radius, material attenuation, CSI
  from the same rays, packet positions. No bpy.
- `blender_scene_v6.py` — v5 scene copy with only: 23-shot camera
  table (one subject, arrival dolly 0.45 s, 5 hard cuts, track on
  walk shots), per-shot layer hiding (competitors <= 4), true body
  scale 1.07 (1.78 m), IK foot planting with bob/sway/yaw
  compensation, pelvis bob/sway/yaw + forward lean, idle breathing
  lean, 3-layer signal (volumetric Fresnel ellipsoid density 0.045
  anisotropy 0.7; 96 travelling wave-packet particles; attenuated
  ray tubes, one named path at a time, payoff <= 4), CSI bars from
  the ray set, skeleton at true scale with 0.10 s lag, region
  markers rescaled, texture remap for cloud bundle layout,
  `--probe-framing` projection probe.
- `gates_v6.py` — added gates, v5 gates unrelaxed (see
  docs/V6-GATES.md).
- `make_v6.py` — make_v5 with only: 23-shot storyboard/manifest,
  v6 pre-render gates + explicit 14-cue/6-bed assertion,
  `--cloud-frames` assembly, `--pre-render-only`, zoom crops removed,
  heroes lower-third, 23-tile contact sheet, v5-vs-v6 side-by-side,
  QC = all v5 gates + v6 gates.
- `probe_gait.py` — Blender depsgraph gait measurement (no render).
- `cloud/` — render worker, Kaggle runner, bundle builder, GPU
  benchmark probe (same 6 frames/profile on every free GPU option).

## Measured (2026-12-20, PC probes, no render)
- Framing probe: 23/23 shots pass; cy 0.43-0.53, cx 0.35-0.57,
  sizes in band (person 0.61-0.63, macro 0.86-0.95, object
  0.51-0.74, payoff 0.48), scale ratio >= 1.5x gate PASS.
- Gait probe (walk_room): height 1.777 m, cadence 109.1 steps/min,
  root speed 1.198 m/s, stance foot slide 1.4 mm (gate <= 8 mm),
  slide RMS 0.005-0.006 m/s, torso bob 0.030 m peak-to-peak,
  arm/leg counter-swing corr -0.80, min toe z +0.005 m (no floor
  penetration), contacts at heel-strike times from the IK model.
- Pre-render gate: manifest PASS (camera 18, cut 5, visual 26,
  label 3, hero 3, sfx 14, music 6), gates_v6 PASS, fixture R/P
  FAIL as required.

## Declared visual exaggerations (signal)
Fresnel radius x1.5, packet speed 2.5 m/s, burst 2.5 Hz, CSI phase
scale x40. Recorded in storyboard.json. No circles/rings/lines.

## Not yet proven (needs cloud frames)
Signal pixel share 2-8% and ray core >= 3 px (object-index masks on
rendered frames), Fresnel volume look/cost in Eevee, final visual
QC (all v5 gates) on the assembled video. Mixamo is NOT needed:
the MPFB Rigify rig + procedural FK arm/torso clip + procedural IK
foot planting already in the repo meet the gait gates; no account,
no mocap redistribution, no AMASS/SMPL.
