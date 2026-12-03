# PROJECT
- Current entry point: `.memory/HANDOFF.md`; current production details: `work/canada-ai-cyber/HANDOFF.md`; dated changes: `docs/RECENT-UPDATES.md`.
- Greek narration addition (Dec. 3): local Piper adapter `tools/narrate_piper.py`, isolated `.venv-greek-tts`, model under `models/piper/`. It emits the existing manifest format but is not yet selected automatically by make_episode.
- Root: `F:/AI-PROJECTS/longform-explainer`; local studio for research, narrated documentary and engineering explainer videos.
- Stack: Python 3 + Blender 4.5 + FFmpeg for documentary episodes; Node 24/TypeScript + Zod + SQLite + `@resvg/resvg-js` for the separate deterministic SVG pipeline; Kokoro ONNX narration adapter.
- Main layout: `workflow/` episode/archive/style contracts; `tools/blender/models/` reusable 3D kit; `tools/blender/*_beats.py` episode builders; `tools/assemble_episode.py` assembler; `tools/qc_episode.py` master QC; `python/` tests and adapters; `src/` TypeScript app.
- Jensen episode: `work/jensen-huang/`; current GPU explainer pilot: `work/explainer-pilot/inside-gpu.mp4`.
- Blender looks: matte `kit.stage`/`kit.label` (fern-minimal, `workflow/style.json`) and dark explainer `look.orbit_stage`/`look.tag`/`look.dark_stage` in `tools/blender/models/look.py`; models in `hardware.py`, `sets.py`.
- Git initialized; commits are used for checkpoints. Large media, environments and model assets are ignored.
- Keep this file limited to stable architecture/stack changes. Current work belongs in `STATE.md` and `HANDOFF.md`.
