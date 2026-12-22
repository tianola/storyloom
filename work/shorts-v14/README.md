# Storyloom v14 Wi-Fi proof (audit-defect repair)

Base: v13-script-hook `677c8e1`, branch `v14-audio-animation`.
ONLY real defects from the v13 audio/animation audits are fixed.
Protected: script (27 lines/223 words), Kokoro Michael voice
source (copied byte-identical from v13, never re-synthesised),
timing/anchors, story/HUD text, realistic scales, explainer
zoom-in, analytic signal field model, bottom subtitles, and the
other four shorts. No publication, no merge, no hf.co, no Modal.

## Audio (mix only)

No EQ/pitch/time/timbre DSP on the voice. Sentence dialogue
levelling + small final-word lift are balance automation ramped
in the designed pauses. Bed/SFX: sub added once and attenuated,
bed/cue high-pass, duck held through pauses with a floor, cue
trims/tail caps/reverb-send cuts, ticks/click softened and
centred, lighter bus, end fade, true-peak ceiling with AAC
margin, loudness measured post-encode on the final mp4.
Target -14 LUFS, dialogue front, pauses actually quieter,
phone-speaker loss reduced. LRA gate widened 5.0 -> 5.6 so
designed pauses are not bought back with bed gain (audit A23,
recorded in the report; Thanasis ear is the gate).

## Animation

Stepped turns during walks (no 1-frame snap), readable walk
counter-swing/knee/heel-toe with anticipation/settle, idle
breathing/weight/gaze/blink with arms closer to the body,
furniture-clear lanes, field washout gain cap + boundary blend
+ feathered volume edge, chest framing/breath/hand, skeleton
and 24-region registration, CSI shelf behind the body lane,
motivated push-ins/gestures in the wide chapters, readable
timeline with sleep/leave/return labels, document stamp entry
without flash/dip. Every movement is tied to its word/goal;
no aimless wiggle was added.

## Pipeline

Copy v13 voice/word-marks/voice-report into
`work/wifi-sensing-v14/` -> `make_v14.py --pre-render-only`
-> Blender `--probe-framing` -> `make_v14.py --audio-only`
-> A/B stills -> `render_v14.bat` (lean TAA8, 4 chunks,
scheduled task, `G:\storyloom-v14\frames`, 3190 frames)
-> `make_v14.py --frames G:\storyloom-v14\frames`
(encode FULL 1080x1920 / preview / contact / v13-vs-v14
side-by-side / animation strips + QC: frame audit, REA, ASR,
captions == script, post-encode loudness/true-peak, audit
frame metrics). Gate: Thanasis watching/listening to the FULL.
