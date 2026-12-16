# Storyloom tools — adopt / trial / skip

Rule: free-first, latest stable, paid only with explicit approval.
Licence, price and maintenance verified 2026-12-16; re-check the official
page on the day of commercial use. Every asset used in an episode goes
into that episode's licence ledger (source, licence, date, attribution).

## Adopt
- Blender 4.5.15 LTS pinned (Eevee, Geometry Nodes, Compositor), GPL.
  Do not upgrade inside a look redesign; upgrade only when the builder
  test suite passes.
- Natural Earth 5.1.x for geographic maps (public domain).
  Blosm base only for city-scale OSM massing (GPL code, ODbL data,
  attribution required). BlenderGIS only as GIS backup (GPL-3.0).
- Own stylized characters + Rigify (GPL, bundled). Mixamo animations
  only, retargeted (royalty-free; no raw redistribution, no AI training).
  MPFB secondary/background only (GPL code, CC0 core assets, check packs).
- Sonniss GDC bundle SFX (royalty-free EULA; no resale as SFX, no AI
  training; ledger records bundle year and download date).
  Freesound CC0/CC-BY only, checked per file.
- Kokoro-82M default English voice (Apache-2.0). Piper only with a
  per-voice licence audit and MODEL_CARD in the archive.
- ffmpeg loudnorm two-pass, sidechaincompress, ebur128; pyloudnorm (MIT).
- faster-whisper (MIT) for word timing check and ASR WER.
  PySceneDetect (BSD-3) and OpenCV headless (Apache-2.0) for QC only —
  never the source of truth for rhythm.
- Pillow thumbnail variants (3) + YouTube Test & Compare.
- Inter + Archivo (SIL OFL 1.1), one typography scale from style.json.
- AgX view transform, bundled OCIO config of the pinned Blender.
- pysubs2 (MIT) for soft captions from exact word timing.

## Trial (timeboxed, decision with stills)
- Manim Community (MIT) only for genuinely mathematical diagrams.
- WhisperX only in a separate venv if alignment precision requires it.
- OIDN (Apache-2.0) only for Cycles stills or archive cleanup.
- Real-ESRGAN (BSD-3, unmaintained since 2024) only to rescue a small
  archive still, declared in the ledger. Never on the master.

## Skip
- Remotion (headcount licence, second stack), Motion Canvas/Revideo now.
- ElevenLabs, music libraries, paid Blender addons, vidIQ/TubeBuddy,
  Canva/Photoshop thumbnails, paid upscalers — paid, no proven value.
- F5-TTS, XTTS-v2 (non-commercial weights), Chatterbox as a base.
- Google 3D Tiles, Mixamo bodies as identity, rembg default model
  (CC BY-NC), custom OCIO / ACES before a Blender upgrade decision.
