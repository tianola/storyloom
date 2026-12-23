# Storyloom v7 — G: delta import diff review (2026-12-20)

The delivered v6fixed lived only in `G:\storyloom-v6fix\`, outside git:
scene 73,546 B / 1,393 lines vs F: HEAD `6fbf6bc` 63,053 B / 1,201
lines, diff +297/−105 lines; encode had no script (`make_ass.py`
missing, atempo ×0.92 nowhere in code). v7 imports that delta into
`work/shorts-v7/` (new directory; `work/shorts-v6/` untouched) and
makes the encode reproducible. This file is the documented review.

## What the G: delta contained (kept in v7)

- Lean profile opt-in (`STORYLOOM_PROFILE=lean`): TAA8, shadow
  4 steps / res 0.5, volumetrics 8 field-only, GI 128/8, DOF off,
  RT off, motion blur off, persistent data, PNG compression 15.
- Brightness: exposure −0.55 → 0.0, world background 0.32 → 0.85,
  light energies ~×2, signal emit 3.2/alpha 0.82 → 1.35/0.55,
  Fresnel density 0.045 → 0.10.
- Signal: ray tubes zeroed (`r_a = 0`, no line tubes); volumetric
  Fresnel ellipsoid + travelling packets carry the signal.
- Camera: V6-01/17/21 reframed, track shots +V6-13/14, continuous
  push-in 6% + lens +4% per shot, arrival dolly exceptions.
- In-scene 3D labels: CSI / IEEE 802.11bf / Wi-Fi Sensing / 3 TX /
  3 RX; region markers at 24 anatomical positions.
- CPU: hide/transform/RNA caches, shared meshes, inactive rigs and
  hidden groups leave the depsgraph.

## What v7 changed on top (only these)

- Retiming: every hardcoded time replaced by word anchors from the
  exact Kokoro marks (`timing.json`, one clock); shot starts derive
  from naming words in `beats_v7.py`.
- Labels appear on their naming word (CSI, IEEE, SEP 2025 new,
  1000x weaker new) instead of for the whole shot.
- Framing gate compliance: the G: reframing was never probe-gated;
  V7-01/07/17/21 cameras pulled into the v6 size bands
  (probe: all 23 shots inside size/cy/cx bands), V7-04/05 probe
  sampling fixed to settled sub-framings, V7-14 subject box follows
  the tracked body. Privacy darken softened so the timeline cue
  target stays readable (signaling).
- Profile log line (`PROFILE_JSON`) prints Blender version, lean,
  TAA samples, engine, fps, duration on every run.
- Encode reconstructed as code: `make_v7.make_ass` (ASS word
  highlight, same style as v6fixed) + ffmpeg ASS burn + AAC +
  loudnorm-verified mix. No atempo, no soft subtitle stream.

## Blender version A/B (same frame, lean)

- 4.5.15 LTS: scene builds, frame 31 renders, TAA8 verified in log.
- 5.3.1: scene build FAILS in `tools/blender/models/human3d.py`
  `play_walk`: `AttributeError: 'Action' object has no attribute
  'fcurves'` (slotted actions). Not equivalent; porting human3d is
  a separate change with its own A/B. v7 renders on 4.5.15 lean,
  documented in the video-system token `render.blender_version`.

## Not imported

- Cloud worker generation in G: (`cloud/render_shots.py` 5.3.1,
  Kaggle chunk mode): PC lean render is the v7 path; no cloud
  spend, free tiers preserved.
- `human3d.py` G: copy (61,173 B vs F: 60,464 B): the F: tracked
  copy builds and renders the delivered look; the G: delta was not
  needed for the PC render and stays out until separately reviewed.
- The ×0.92 stretch and its scaled ASS: abolished. Narration is
  ~180 wpm from the Kokoro speed parameter (1.225, measured
  180.67 wpm from word marks), never time-stretched.
