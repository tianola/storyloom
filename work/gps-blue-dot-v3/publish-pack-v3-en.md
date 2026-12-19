# Publish pack v3 — Einstein Keeps Your Blue Dot Honest
Slug: gps-blue-dot · English master v3 (shot grammar + 3D signal scenes,
captions bottom, narration ~195wpm, redesigned sound) · preview
720x1280 · thumbnail 1080x1920 (x3 variants)
Δεν δημοσιεύτηκε. Existing v1/v2 masters untouched.

## Title
Einstein Keeps Your Blue Dot Honest

## Thumbnail
Text: TIME DRIFTS / sub: 38 MICROSECONDS A DAY
Files: thumbnail-v3-1.png (main), thumbnail-v3-2.png, thumbnail-v3-3.png

## Description
Your blue dot is a clock problem. GPS satellites gain about 38 microseconds a day from relativity, and engineers correct for it before your map can work.

Sources: Ohio State Astronomy (Pogge, citing Ashby) and GPS.gov - full links in the sources list below.

#GPS #Relativity #Einstein #Technology #ScienceShorts

## Sources
- https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps.html?v=1
- http://www.gps.gov/gps

## Claim notes / caveats
The ~10 km/day figure is a classic simplified estimate (Ohio State/Ashby), labelled 'estimate' on screen; not a literal daily drift of every modern map. No claim Einstein designed GPS; no fake equation shown as proof.

## Measured (v3 master, hard gates)
- Duration 76.39s · 246 words · 193.2 wpm
- Shots 32 (25.1/min) · cuts 24 (18.9/min) · camera 100%
- QC v3 gates: {'pass': 55, 'fail': 0, 'total': 55} failed=[]
- REA: strength median 44.39 · changed p90 45.64% · scene proxy 23.56/min · camera 35.08% · still 0.0%
- REA fails: []
- Sound: LRA 3.42 · <200Hz 0.521 · stereo 0.978
- ASR WER 3.69% · captions==script True
- Final OK: True

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth, af_heart. No voice clone.
- 3D anchor + signal scenes: Blender 4.5.15 Eevee, 100% procedural
  (workflow/blender_anchors.py + workflow/blender_signal/), no external assets.
- Music/SFX: synthesised in code (storyloom/sound_v3.py), no samples.
- Fonts: Inter (OFL) from tools/fonts. No stock/AI imagery, no logos.
- Facts: sources above; caveats honoured in script and labels.
