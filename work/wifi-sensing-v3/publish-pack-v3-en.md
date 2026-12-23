# Publish pack v3 — Your Router Can Sense You
Slug: wifi-sensing · English master v3 (shot grammar + 3D signal scenes,
captions bottom, narration ~195wpm, redesigned sound) · preview
720x1280 · thumbnail 1080x1920 (x3 variants)
Δεν δημοσιεύτηκε. Existing v1/v2 masters untouched.

## Title
Your Router Can Sense You

## Thumbnail
Text: NO CAMERA / sub: IT STILL SENSES MOVEMENT
Files: thumbnail-v3-1.png (main), thumbnail-v3-2.png, thumbnail-v3-3.png

## Description
Your router has no camera. It can still notice you moving.

Wi-Fi signals bounce off walls, furniture and people, and receivers measure those reflections as channel state information (CSI). In lab systems even breathing changes the pattern; some home gateways already turn it into motion alerts. Researchers at MIT turned radio reflections into a walking skeleton through a wall, and at Carnegie Mellon Wi-Fi signals mapped 24 body regions. That was a controlled lab, not your living room — but in September 2025 sensing became an official IEEE standard. The camera was never the only way to watch a room. Check whether motion sensing is enabled on your gateway.

#WiFi #Privacy #Technology #IEEE #SmartHome #Shorts

## Sources
- https://ieeexplore.ieee.org/document/11184214
- https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls
- https://arxiv.org/html/2301.00250
- https://www.rogers.com/support/home-security/how-to-use-wifi-based-motion-sensing
- https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935107

## Claim notes / caveats
Lab systems, not home routers filming you; motion sensing is opt-in/off by default on home gateways. Skeleton/24-region results are controlled-lab research (MIT RF-Pose, CMU DensePose From WiFi).

## Measured (v3 master, hard gates)
- Duration 73.04s · 237 words · 194.7 wpm
- Shots 28 (23.0/min) · cuts 23 (18.9/min) · camera 100%
- QC v3 gates: {'pass': 55, 'fail': 0, 'total': 55} failed=[]
- REA: strength median 34.46 · changed p90 35.48% · scene proxy 21.37/min · camera 24.73% · still 0.0%
- REA fails: []
- Sound: LRA 3.4 · <200Hz 0.452 · stereo 0.971
- ASR WER 3.8% · captions==script True
- Final OK: True

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth, af_heart. No voice clone.
- 3D anchor + signal scenes: Blender 4.5.15 Eevee, 100% procedural
  (workflow/blender_anchors.py + workflow/blender_signal/), no external assets.
- Music/SFX: synthesised in code (storyloom/sound_v3.py), no samples.
- Fonts: Inter (OFL) from tools/fonts. No stock/AI imagery, no logos.
- Facts: sources above; caveats honoured in script and labels.
