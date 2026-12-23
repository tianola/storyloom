# Storyloom v10 Wi-Fi proof (voice performance)

Base: v9-story-architecture (123457f). Script, events, visuals,
HUD, animation, scale, explainer, loops and sound design intact;
only voice performance and therefore timing change. Other four
shorts untouched. No publication/merge.

Thanasis verdict on v9: voice/speed confused and tired him.
Measured cause: 179.23 wpm, lines concatenated with no directed
pause (largest inter-word gap 108 ms, mean sentence gap 57 ms).

v10 system:
- `voice_direction.py` — one justified emotion per beat (unease,
  curiosity, surprise, terror, relief, sadness, joy, fear...),
  caused pauses (question/number/reveal/payoff), per-beat pace,
  pitch/energy colour, breath before reveals. Intensity capped
  non-theatrical.
- `voice_synth.py` / `ab_voice.py` — same lines + same direction
  for every candidate: v9 Kokoro, directed Kokoro (per-line
  speed/pitch/gain + pauses/breath), Chatterbox original
  (exaggeration/cfg per emotion), Chatterbox Turbo (tags).
  Turbo rejected with evidence: spoke the [breath] tag, slowest.
  Orpheus pip stack is vLLM+CUDA (no CUDA on RX 580); Zonos is
  official Linux+NVIDIA and speaker-reference based.
- `voice_gates.py` — wpm 145-160 overall, articulation, real
  sentence pauses, F0/energy colour, pace variation; monotone and
  pause-free fixtures FAIL by name (`tests/test_v10_voice.py`).
- `align_marks.py` — faster-whisper word alignment + WER mapping
  onto exact script tokens (Chatterbox has no duration tensor;
  Kokoro marks stay exact from the model).
- `voice_v10.py` — full synth/assemble/evaluate/finalize per
  candidate; winner writes `work/wifi-sensing-v10/voice-en.wav`
  + `word_marks-en.json` in the schema make_v10 consumes.

Pipeline: voice_v10.py (winner) -> make_v10.py --pre-render-only
(all v7/v8/v9 gates, fixtures must FAIL) -> anchor drift vs v9
(seconds, so re-render is required; encode-only would desync
every shot) -> framing probe -> render_v10.bat (lean TAA8,
4 chunks, scheduled task interactive on PC) -> make_v10.py
--frames G:\storyloom-v10\frames (encode FULL 1080x1920/preview/
contact/v9-vs-v10 side-by-side + QC incl. voice gates, REA,
frame audit, ASR WER, -14 LUFS).
