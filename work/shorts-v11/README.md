# Storyloom v11 Wi-Fi proof (Kokoro Michael natural)

Base: v10-voice-performance (589fd6b). Script, events, visuals,
HUD, animation, realistic scale, explainer-inside-machine, loops
and sound design intact; only voice and therefore timing change.
Other four shorts untouched. No publication/merge.

Thanasis verdicts: v10 Chatterbox voice "not natural at all"
(2026-12-21 00:03); naturalness is judged against reality by
listening, not by numbers/code gates. From the v11 samples he
chose `kokoro-michael-natural` (02:09): Kokoro `am_michael`,
speed 1.00, trim 80 ms, peak -1.5 dB, no DSP.

v11 voice (`voice_v11.py`):
- Exactly the chosen voice/speed/recipe, local model only
  (`models/kokoro`), no downloads.
- Synthesised in 7 paragraph/beat groups instead of 27 isolated
  lines, so identity/breath/intention continue across sentences;
  punctuation pauses come from the model. One structural pause
  (520-680 ms) at each narrative joint between groups.
- No rubberband, pitch/gain direction, shaped breath or voice EQ
  (the v10 mix EQ is removed; bed/cues re-time to the new anchors).
- Exact duration-tensor word marks; captions == script.
- Measured (sanity only, never proof of naturalness): voice
  114.35 s, 124.45 wpm, ASR WER 5.04% voice alone, max word
  gap 0.741 s. Film 115.2 s / 3456 frames (v10: 96.6 s) because
  the chosen natural pace is slower; that is the honest cost of
  not time-stretching or speeding the voice he chose.
- Pre-render gates: all structural checks pass; 8 absolute-second/
  wpm failures calibrated to the v10 pace are recorded verbatim as
  waivers in `pre-render-gates.json` (shared gate code unchanged,
  fixtures still FAIL as required).

Pipeline: voice_v11.py -> make_v11.py --pre-render-only ->
framing probe (Blender --probe-framing, 23 shots) ->
render_v11.bat (lean TAA8, 4 chunks, interactive Scheduled Task
StoryloomV11Render) -> make_v11.py --frames G:\storyloom-v11\frames
(encode FULL 1080x1920/preview/contact/v10-vs-v11 side-by-side +
QC: frame audit, REA, ASR, captions, -14 LUFS).

Gate: Thanasis listening to the FULL. No rollout to the other
four without his verdict.
