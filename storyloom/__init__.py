"""Storyloom remake core: one voice-first engine for short-form and long-form.

The film is born tied to the word. Voice and exact word timing come first;
every visual event is declared on a word, one sentence brings one image, a
single anchor transforms instead of montage cutting, and the finished master
is measured (word-lock, stills, loudness, dark base) before it is believed.

Render backends stay where they already work: Blender beats for long-form
(tools/blender, tools/rollout_render.py, tools/assemble_episode.py) and the
Pillow/ffmpeg anchor renderer in storyloom.render for short-form and smoke
beats. This package is the planning + QC brain both backends obey.
"""
__all__ = ["config", "voice", "moves", "plan", "sound", "packaging", "qc", "render", "cli"]
__version__ = "1.0.0"
