# Publish pack v3 — First Webcam Watched Only Coffee
Slug: first-webcam-coffee · English master v3 (shot grammar + 3D signal scenes,
captions bottom, narration ~195wpm, redesigned sound) · preview
720x1280 · thumbnail 1080x1920 (x3 variants)
Δεν δημοσιεύτηκε. Existing v1/v2 masters untouched.

## Title
First Webcam Watched Only Coffee

## Thumbnail
Text: EMPTY AGAIN? / sub: THE FIRST WEBCAM
Files: thumbnail-v3-1.png (main), thumbnail-v3-2.png, thumbnail-v3-3.png

## Description
The first webcam did not watch people. It watched a shared coffee pot, three frames a minute, so researchers would not walk to an empty machine.

Source: University of Cambridge, Gonville & Caius - full link in the sources list below.

#Webcam #InternetHistory #Coffee #Technology #HistoryShorts

## Sources
- https://www.cai.cam.ac.uk/news/caian-coffee-pot-and-webcam-award-winning-combination

## Claim notes / caveats
'First webcam' depends on definition: 1991 local network, 1993 web - script separates the two explicitly. The auctioned pot was the longest-serving one, not necessarily the original 1991 pot; script says 'longest-serving'. No fake newspaper headlines shown.

## Measured (v3 master, hard gates)
- Duration 76.33s · 253 words · 198.9 wpm
- Shots 33 (25.9/min) · cuts 24 (18.9/min) · camera 100%
- QC v3 gates: {'pass': 55, 'fail': 0, 'total': 55} failed=[]
- REA: strength median 47.84 · changed p90 47.18% · scene proxy 22.77/min · camera 30.37% · still 0.0%
- REA fails: []
- Sound: LRA 3.12 · <200Hz 0.518 · stereo 0.978
- ASR WER 5.22% · captions==script True
- Final OK: True

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth, af_heart. No voice clone.
- 3D anchor + signal scenes: Blender 4.5.15 Eevee, 100% procedural
  (workflow/blender_anchors.py + workflow/blender_signal/), no external assets.
- Music/SFX: synthesised in code (storyloom/sound_v3.py), no samples.
- Fonts: Inter (OFL) from tools/fonts. No stock/AI imagery, no logos.
- Facts: sources above; caveats honoured in script and labels.
