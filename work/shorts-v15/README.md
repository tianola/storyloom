# Storyloom v15 Wi-Fi proof (narration speed + voice reverb only)

Base: v14-audio-animation `d58375e`, branch
`v15-voice-speed-reverb`. Thanasis after watching v14
(22/12/2026 06:28 EET): narration a bit slow, at least +20%
speech speed; voice reverb a bit too much, about -30%.

Only changes: (1) Kokoro Michael re-synthesised at calibrated
speed 1.25 (probe speech-only: 1.00=90.953s, 1.25=75.602s,
+20.3% articulation; 1.27 rejected, clean ASR WER 4.04%),
designed pauses scaled /1.20, measured wpm 126.9 -> 152.66
(+20.3%), total 106.343 -> 88.569 s, no rubberband/pitch/EQ
DSP. (2) Voice reverb wet 0.05 -> 0.035 = x0.70 = -30%
(-3.10 dB) in sound_v7.mix_v7; bed/cue reverb unchanged.
(3) Bus ratio 1.35 -> 1.25 as mix calibration consequence
(deeper duck tried, made cues inaudible, reverted).

Everything else protected: script/hook, voice identity,
visuals, animation logic, signal field, HUD, scales,
explainer, bottom subtitles, cues, bed states. Word-lock
retiming throughout; side-by-side/strips anchor-matched.
Other four shorts untouched, no publication/merge/hf.co/Modal.

Pipeline: voice_v15.py -> make_v15.py --pre-render-only ->
--audio-only -> render_v15.bat (Blender 4.5.15 lean TAA8,
4 chunks, G:\storyloom-v15\frames, 2657 frames) ->
make_v15.py --frames (encode + QC). Full numbers and exact
gate state: report-v15.md. Gate: Thanasis ear/eye on FULL.
