# Storyloom v9 Wi-Fi proof (story architecture)

Base: v8-animation-scale (63db6ff). Scene/animation/scale/explainer/
sound/bottom captions/wpm intact; only declared hook/protagonist
label (P1 in V7-01/V7-22) + script architecture + ASS HUD changed.
Other four shorts untouched. No publication/merge.

Pipeline: voice_v9.py (Kokoro af_heart ~180.67 wpm, no stretch) ->
make_v9.py --pre-render-only (all v7/v8 gates + story_architecture
gates, fixtures must FAIL) -> framing probe (blender_scene_v9.py
--probe-framing) -> render_v9.bat (lean TAA8, 4 chunks, scheduled
task interactive on PC) -> make_v9.py --frames G:\storyloom-v9\frames
(encode FULL/preview/contact/v8-vs-v9 side-by-side + QC).
