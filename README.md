# Storyloom

Turns a topic into a long-form documentary: researched script, narration, a living 3D world with people, archive footage, graphics, sound and a final edit. The current episode is canada-ai-cyber (`work/canada-ai-cyber/`).

It is built for one Windows PC (Ryzen 7 5700X, RX 580, Blender 4.5 LTS, ffmpeg). Rendering, ElevenLabs voices and Blender run there. The portable part (planning, edit logic, QC, graphics, tests) runs anywhere, and CI runs it on every push.

## Pipeline

`tools/make_episode.py` runs ten stages in order and skips any stage whose inputs, outputs and code have not changed (state in `<episode>/qc/make-episode.json`).

| Stage | What it does | Main code |
| --- | --- | --- |
| `script` | script gate | `tools/qc_script.py` |
| `narration` | voices (Kokoro, ElevenLabs) | `python/narrate.py`, `python/eleven.py` |
| `shots` | shot table (`shots.json`, or an authored `cut.json`) | `tools/plan_shots.py` |
| `captions` | word times, subtitles, mouth timing | `tools/captions.py`, `tools/lip_sync.py` |
| `lengths` | seconds per beat | `tools/assemble_episode.py` |
| `plan` | storyboard from a planner (`--ask-api` uses Claude) | `tools/plan_storyboard.py` |
| `ingest` | archive footage | `tools/archive_ingest.py` |
| `render` | Blender beats | `tools/rollout_render.py`, `tools/blender/` |
| `assemble` | cut, grade, sound, captions | `tools/assemble_episode.py`, `tools/edit/` |
| `qc` | master check | `tools/qc_episode.py` |

```
python tools/make_episode.py --episode work/<name> --dry-run     # what would run, changes nothing
python tools/make_episode.py --episode work/<name> --ask-api     # plan with Claude (needs ANTHROPIC_API_KEY)
python tools/make_episode.py --episode work/<name> --from render
python tools/make_episode.py --episode work/<name> --force --only assemble
```

A change to a stage's code never re-runs a finished stage by itself, since a render takes hours. The run prints a note instead, and you decide with `--force --only <stage>`.

Longer guide (Greek): `docs/PRODUCTION-GUIDE.md`. Current state and open problems: `.memory/STATE.md`.

## Layout

- `workflow/`: episode, style, archive and capability contracts (data in JSON, loaded by Python).
- `tools/`: stage tools. `blender/` (sets, people, lighting), `edit/` (cut list), `graphics/`, `compose/`, `pixel/`, `ai/` (video-to-video test notebook), `sourcing/`.
- `python/`: narration adapters and the Python tests (`test_*.py`).
- `src/`, `tests/`: the older TypeScript SVG pipeline, idle since 2026-11-15.
- `work/<episode>/`: one folder per episode. Media is git-ignored.
- `docs/`: guides, research notes, credits (`human3d-credits.md`).

## Develop

```
pip install numpy pillow pytest anthropic ruff
python -m pytest -q python                                   # portable tests
ruff check python tools workflow --select F821,F811,E9 --exclude work
```

Tests that need Blender, Manim, Tesseract or downloaded assets skip off the PC (`python/toolchain.py`). On the PC set `STORYLOOM_REQUIRE_TOOLCHAIN=1` so a skip becomes a failure, and `BLENDER_EXE` to the Blender 4.5 binary.

## Rules

- Everything must be free: open-source tools, CC0 or CC-BY assets, open weights, free tiers. Nothing paid or uploaded without the owner's approval.
- Keys live in the environment or the git-ignored `.env.local`. Never print or commit them.
- Never run two Blender or `make_episode` runs at once.
- QC gates are not sacred: when a gate blocks a new need, redesign the gate so it covers that need (see `docs/qc-gates-replan.md`). Never silently loosen or delete a check to get a render through.
