# Storyloom v4 — Wi-Fi proof only

Motivated/deterministic everything: no camera move, cut, visual, SFX or
music change without a named cause in the sentence.

- `storyboard.json` — 10 shots, 29 sentence-events, one geography
  (TX left → person centre → RX right), 4 camera moves.
- `camera-plan.json` / `sound-plan.json` — declared plans (storyboard
  directing wins on shot count; camera grammar = rules).
- `build_manifest.py` — full motivation manifest (237 words, 59 events).
- `motivation-manifest.json` — generated, validator PASS required.
- `blender_scene.py` — one Blender room; router/signal/CSI/skeleton
  inside the geography; locked camera except the 4 declared moves.
- `make_v4.py` — pre-render gate → audio (16 cues, 6 bed states) →
  Blender frames → labels/captions overlay → full/preview/contact/
  thumbnail/publish pack/QC (REA + ASR) in `work/wifi-sensing-v4/`.
- `fixtures/v3_style_random.json` — must FAIL the validator.

Run: `python work/shorts-v4/make_v4.py` (manual; scheduled tasks stay
Disabled). No rollout to other episodes, no publication/push/merge.
Gate changes vs v3 are documented in `docs/V4-GATES.md`.
