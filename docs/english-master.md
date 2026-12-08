# English master (branch `english-master`)

One video per run, in the language asked for. **English is the default;
Greek only on explicit request (`--lang el`).** There is no dual output:
no run builds both languages, no run emits two masters side by side.

This flips the rework's Greek-default design. File naming does NOT change:
English artefacts keep the `-en` suffix, Greek artefacts keep the plain
names. Only the DEFAULT changes, everywhere: every `--lang` flag, every
`lang=` parameter, and `workflow/language.json` `"default"` are `"en"`.

A bare `python tools/make_episode.py --episode work/X` builds the ENGLISH
master (`<episode>-en.mp4`) and requires `script/narration-en.md`;
`--lang el` builds the Greek master (`<episode>.mp4`) and requires
`script/narration.md`.

## Per-language file table

`workflow/episode.py` is the only place that spells a per-language path
(`lang_suffix()`: `""` for `el`, `"-en"` for `en`). Every path helper there
takes `lang="en"` (English default, so a bare call resolves the English
file). `workflow/language.json` documents the same map in its `"files"`
object; tools call `workflow/episode.py`, not the map.

| artefact | Greek (`--lang el`) | English (default) |
|---|---|---|
| narration manifest | `vo/manifest.json` | `vo/manifest-en.json` |
| storyboard | `storyboard.json` | `storyboard-en.json` |
| shots | `shots.json` | `shots-en.json` |
| shot lengths | `shot_lengths.json` | `shot_lengths-en.json` |
| word timing | `word_timing.json` | `word_timing-en.json` |
| mouth timing | `mouth_timing.json` | `mouth_timing-en.json` |
| cut list | `cut.json` | `cut-en.json` |
| resolved cut | `cut.resolved.json` | `cut-en.resolved.json` |
| video-system spec | `video-system-spec.json` | `video-system-spec-en.json` |
| full narration audio | `vo/full-audio.wav` | `vo/full-audio-en.wav` |
| full audio + bed | `vo/full-audio-with-bed.wav` | `vo/full-audio-with-bed-en.wav` |
| full-audio stamp | `vo/full-audio.stamp` | `vo/full-audio-en.stamp` |
| levelling report | `vo/levelling.json` | `vo/levelling-en.json` |
| graded video | `video-graded.mp4` | `video-graded-en.mp4` |
| master | `<episode>.mp4` | `<episode>-en.mp4` |
| broadcast | `dist/<episode>-broadcast.mp4` | `dist/<episode>-en-broadcast.mp4` |
| QC report | `qc/qc-report.json` | `qc/qc-report-en.json` |
| 3D renders | `renders/3d/<beat>.mp4` | `renders/3d-en/<beat>.mp4` |
| segments | `segments/` | `segments-en/` |

Language-INDEPENDENT (shared, never suffixed): `archive.json`,
`episode.json`, `script/claims.json`, `research/sources.md`,
`script/shots-hint.json`, `assets/*`, `renders/archive/` clips,
`vo/levelled/` (utterance wav filenames already carry the `-en` suffix),
the video-system files under `workflow/`.

Why 3D renders are per-language: the storyboard bakes labels into the
frames, and `storyboard-en.json` carries English labels. An English render
that overwrote `renders/3d/<beat>.mp4` would corrupt the Greek master.

Per-language state: `qc/make-episode.json` keys records by
`f"{stage}:{lang}"` (`script:en`, `script:el`, ...). Reading falls back to
the bare `state[stage]` key only when `lang == "el"` (that is the old
format, and it counts as the Greek record). Writing an `el` run updates
both the bare key and the `"stage:el"` key; writing an `en` run writes only
the `"stage:en"` key. An English run never marks a Greek stage done, or
the reverse.

## Building canada-ai-cyber

canada-ai-cyber declares the Piper adapter in `episode.json`, so its
narration stage runs `tools/narrate_piper.py` (not the Kokoro
`python/narrate.py`). Both take `--lang` with the same default.

English (default) — from the repo root on the PC:

```powershell
python tools/make_episode.py --episode work/canada-ai-cyber --dry-run
python tools/make_episode.py --episode work/canada-ai-cyber
```

Greek — the same, with the flag:

```powershell
python tools/make_episode.py --episode work/canada-ai-cyber --lang el --dry-run
python tools/make_episode.py --episode work/canada-ai-cyber --lang el
```

Stage by stage (what the orchestrator runs; `--lang` is passed to every
stage):

| stage | command (English; add `--lang el` for Greek) |
|---|---|
| script | `python tools/qc_script.py --episode work/canada-ai-cyber --lang en` |
| narration | `.venv-greek-tts/Scripts/python.exe tools/narrate_piper.py --episode work/canada-ai-cyber --lang en` |
| shots | `python tools/plan_shots.py --episode work/canada-ai-cyber --lang en` |
| captions | `python tools/word_marks.py --episode work/canada-ai-cyber --lang en` then `python tools/captions.py --episode work/canada-ai-cyber --lang en` |
| lengths | `python tools/assemble_episode.py --episode work/canada-ai-cyber --shot-lengths-only --lang en` |
| plan | `python tools/plan_storyboard.py --episode work/canada-ai-cyber --check --lang en` (storyboard-en.json already exists) |
| ingest / render | `python tools/rollout_render.py --episode work/canada-ai-cyber --lang en ingest` / `... render` |
| assemble | `python tools/assemble_episode.py --episode work/canada-ai-cyber --lang en` |
| qc | `python tools/qc_episode.py --episode work/canada-ai-cyber --lang en --master work/canada-ai-cyber/canada-ai-cyber-en.mp4 --json work/canada-ai-cyber/qc/qc-report-en.json` |

A new episode is scaffolded in one language only, English by default:

```powershell
python -m workflow.init_episode --root work --slug episode-new --title "New film"
python -m workflow.init_episode --root work --slug episode-new --title "New film" --lang el
```

The default init writes `script/narration-en.md` (and `episode.json`
`"language": "English"`); `--lang el` writes `script/narration.md`
(`"language": "Greek"`). No init writes both scripts.

Current state of canada-ai-cyber (2026-12-08): the English side already
has `script/narration-en.md`, `script/chapters-en.json`,
`script/story-en.json`, `script/narration-request-en.json`,
`storyboard-en.json`, `vo/captions-en.srt/.vtt`, `vo/words-en.json`, and
`qc/script-qc-en.json`. It is still missing `shots-en.json`,
`vo/manifest-en.json`, `shot_lengths-en.json`, `word_timing-en.json`, and
`video-system-spec-en.json` — the English build has to run narration,
shots, captions, lengths, and plan before it can render.

## PC one-beat test plan

This is the plan, not the execution: the parent gates the PC test
separately. One beat only — never a full episode render from this plan.

Prerequisite: this workstream landed on the foundation commit
(`620794f`), and the sibling workstream (the `--lang` threading of the
edit/assemble/render chain) is integrated on top of it, so the whole
chain resolves its paths for the requested language — `rollout_render.py`,
`assemble_episode.py` (including the cut-list reader in
`tools/edit/assemble.py`), the render-spec gate, and the pixel reference
stills (`qc/render-spec-reference[-en]/`). Steps 1–3 below need nothing
else. In particular, `make_episode.py` already passes `--lang` to
`rollout_render.py` for ingest/render.

1. Dry run first — it changes nothing:

```powershell
python tools/make_episode.py --episode work/canada-ai-cyber --dry-run
```

Expected: every stage listed in order, `qc_script.py` and
`rollout_render.py` named, no files changed, exit 0.

2. Run the stages up to plan:

```powershell
python tools/make_episode.py --episode work/canada-ai-cyber --only script,narration,shots,captions,lengths,plan
```

Expected outputs (English, none of them touching a Greek file):
`qc/script-qc-en.json`, `vo/manifest-en.json` (34 utterances,
`en_US-lessac-medium`, `u001-en.wav` …), `shots-en.json`,
`vo/captions-en.srt`, `vo/captions-en.vtt`, `word_timing-en.json`,
`shot_lengths-en.json`, and the plan stage reporting the existing
`storyboard-en.json` as valid (`--check`). `qc/make-episode.json` gains
`script:en`, `narration:en`, `shots:en`, `captions:en`, `lengths:en`,
`plan:en` records; the Greek records and files are untouched
(`vo/manifest.json`, `shots.json`, `shot_lengths.json` keep their bytes).

3. Time one beat (this renders beat-01 and nothing else):

```powershell
python tools/rollout_render.py --episode work/canada-ai-cyber cost beat-01
```

Expected: `renders/3d-en/beat-01.mp4` on disk (870 frames), a cost line
in the output (`beat beat-01: … frames in …s -> … s/frame`), and no file
under `renders/3d/` created or modified. Compare the s/frame against the
earlier measurements: full profile beat-01 was 1561.8 s (1.795 s/frame)
before the replan and 797.2 s (0.92 s/frame) on the episode-techniques
branch; the draft profile is ~0.310 s/frame. A number far outside that
range means the wrong profile or the wrong storyboard rendered.

4. Stop there. Do NOT run `render` (all 19 beats, ~hours), `assemble`,
or `qc` from this plan — the full English master is out of scope for the
one-beat test. The remaining stages are verified by the unit tests
(`python/test_english_master.py`) until a full-episode run is scheduled.

If any step writes a plain (Greek) filename or a `renders/3d/` file, stop:
that is the bug this branch exists to prevent — an English run overwriting
Greek artefacts.

## Tests

- `python/test_english_master.py` (new, 42 tests): path helpers for every
  file in the table above, both languages plus the English default;
  stage-contract inputs/outputs for all ten stages per language;
  `make_episode` `commands()` carrying `--lang` for every stage;
  per-language state keys (`record_key`/`record_for`/`status`, bare
  records counting as Greek); `narrate.py` writing `manifest-en.json` by
  default (fake engine, no Kokoro model); `init_episode --lang`;
  `workflow/language.json` default and files map; `--help` defaults of
  `narrate_piper.py` and `word_marks.py` (verify-only).
- `python/test_english_master_stages.py` (18 tests): the same synthetic
  episode planned, cut, finished, lip-synced and gated in both languages,
  plus the integration fixes — the cut-list reader resolving/publishing/
  lengthing `cut[-en].json` per language, `beat_texts` and
  `beat_word_timing` following `lang` (with the shared Greek shot table as
  fallback), and the pixel reference stills kept apart per language.
- `python/test_bilingual.py` (extended): a bare `qc_script.check()` on an
  episode with `narration-en.md` gates English, and the `script-qc`
  report filename follows the language actually gated.
- The novelty/stakes word lists are English–Greek translations of each
  other now (`tools/qc_script.py`): the English lists were missing the
  direct equivalents of the Greek signals, so the English narration scored
  9 staked beats against the Greek 17 for the same film; with the
  translations it scores 18. Pinned by
  `python/test_replan.py::test_per_beat_novelty_coverage` (≥15).

Run (from the repo root):

```powershell
python -m unittest python.test_english_master python.test_english_master_stages python.test_bilingual
```

No Blender, no renders, no `make_episode` runs — unit tests only.

## Out of scope

- Reconciling the two grade systems / multiple palettes.
- The pipeline supervisor auto-regenerating a stale spec.
- Title/card moves living in the assembler rather than the Blender beat
  (the render-spec gate checks the Blender half; note it).
- `finish_voice` still writes the single unsuffixed intermediate
  `vo/full-audio-finished.wav` whatever the language; only the levelling
  report is per language. It is regenerated inside each assemble run, so
  it cannot leak across runs — it is a naming wart, not a blocker.
- Dual-manifest / dual-master machinery of any kind.
- A full English episode render on the PC (one beat only, gated
  separately by the parent — see the plan above).
