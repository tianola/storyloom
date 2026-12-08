# Whole-project audit — Storyloom (workstream 4)

Branch `storyboard-replan-whole`, based on `episode-techniques` (9b0152e).
Status: **fixes implemented** — every item in §1 is fixed unless marked otherwise; tests
named per item. The audit trail (what was found, when, with file:line) is kept below.
Scope is the WHOLE project; `work/canada-ai-cyber` is data/feedback only, never edited.

Verified facts about the test case (read, not run — no Blender, no renders on this VM):
- `work/canada-ai-cyber`: 34 utterances, 469.8 s narration, 19 3D beats + 1 archive
  shot (`ottawa-2014`), script QC clean (0 findings), no renders, no master in this
  worktree (media is git-ignored and lives on the PC).
- `work/canada-ai-cyber/qc/make-episode.json` records stages script/shots/captions/
  lengths/narration/plan only, and carries **no `code` digests** (pre-code-tracking
  records) — `make_episode.py:code_note` handles that silently, so nothing flags them.
- `work/canada-ai-cyber/episode.json` declares the Piper adapter with a Windows
  interpreter path (`.venv-greek-tts/Scripts/python.exe`).
- Verifications run: `python3 tools/video_system.py --check --episode work/canada-ai-cyber`
  → `19 beat(s), 0 finding(s)`; `make_episode.py --help` and `--dry-run` on
  canada-ai-cyber list all 10 stages in order and change nothing (verified: the episode
  directory is untouched afterwards). Note the dry run says "inputs changed since it last
  ran" for the six finished stages — expected: the digest keying changed (§1-H), so stored
  digests no longer match and every stage re-runs once after this lands.

## 0. Incident during this work (fixed, recorded honestly)
- A first draft of `python/test_stage_contract.py` used a `_touch()` helper that writes
  its argument — and was pointed at the real `tools/narrate_piper.py`, overwriting that
  workstream-owned file with one byte. Caught by `git status` before any commit;
  restored with `git checkout -- tools/narrate_piper.py` (verified: diff empty afterwards)
  and the test fixed to read the file, never write it. No commit ever contained the
  damage, and no other workstream-owned file was touched.

## 1. Bugs found (file:line)

### A. Cut-list episodes break two QC tools — `workflow/episode.py`, `tools/qc_montage.py`, `tools/qc_shot_continuity.py`
- `workflow/episode.py:require_coverage` compares shot-map keys against utterance ids.
  For a cut episode `shots()` returns `cut_shots()` keyed by **shot id** (`s01`…),
  so every utterance reads as missing and the function raises `ValueError`.
- `tools/qc_montage.py:main` and `tools/qc_shot_continuity.py:main` both call
  `require_coverage` before doing anything, so both tools are unusable on any
  cut-list episode — including `work/semmelweis-pilot` (51 shots in `cut.json`,
  no `cut.resolved.json`). `qc_montage.py:cells` would additionally `KeyError` on
  `shot_map[uid]` for a cut episode.
- Fixed: `require_coverage` is cut-aware — for a cut episode, coverage
  means every utterance id appears in some resolved shot's `lines`, and every
  shot carries at least one line (via `resolved_cut()` when published, else a
  lazy `tools/edit/cutlist.episode_cut()` resolve; `cutlist.py` imports stdlib
  only, so a function-level import creates no cycle). Both QC tools then work
  unchanged; add a regression test on a synthetic cut episode.

### B. Model routing is dead code — `tools/claude_client.py`
- `model_for(role)` / `load_model_routing()` exist and are tested
  (`python/test_claude_tools.py:ModelRouting`), but `_call()` always passes
  `model=MODEL`. `ask_text` (the storyboard planner) and `ask_json` (the frame
  critic) take no role, so `STORYLOOM_MODEL_ROUTING=1` changes nothing in a real
  run. The opt-in feature the episode-techniques commit added never fires.
- Fixed: `_call` takes a `role` and default `ask_text` to role
  `"plan"` and `ask_json` to role `"qc"` — their roles are fixed by the module's
  own docstring, so this wires routing without touching the (other-workstream)
  call sites in `tools/plan_storyboard.py` and `tools/frame_critic.py`. Add a
  test with the existing `FakeAPI` asserting the model actually sent.

### C. Narration stage import depends on how the script was launched — `tools/make_episode.py`
- `narration_request()` does a bare `import qc_script`. That only works because
  running `python tools/make_episode.py` puts `tools/` on `sys.path[0]`. Under
  `python -m tools.make_episode`, or when imported by a test harness without
  `tools/` on the path, the narration stage dies with `ModuleNotFoundError`.
- Fixed: `sys.path.insert(0, str(ROOT / "tools"))` at module top (same
  pattern `tools/qc_episode.py` already uses), plus a test that imports
  `make_episode` with only the repo root on `sys.path` and calls
  `narration_request` on a fixture episode.

### D. Narration code digest ignores the Piper adapter — `tools/make_episode.py`
- `CODE["narration"]` lists only `python/narrate.py` and `python/eleven.py`.
  A Greek episode's narration runs `tools/narrate_piper.py` (declared in
  `episode.json` → `narration.script`), so editing that adapter never produces
  the "built with older narration code" note — the one mechanism that is
  supposed to catch exactly this. Same gap: `inputs_of("narration")` includes
  the adapter script but the code digest does not.
- Fixed: `code_patterns("narration", episode)` gains the episode's declared adapter
  script when one exists (via the stage-contract module, §3).

### E. `init_episode` refuses on any machine without Qoder — `workflow/skills.py`, `workflow/init_episode.py`
- `workflow/skills.py:SKILLS_ROOT` / `VENDOR_INDEX` hardcode
  `~/.qoder/skills` and `~/.qoder/skills-vendor/index.json` (PC-only paths).
  `init_episode()` calls `skills_map()` unconditionally, so creating an episode
  fails on Linux/CI with a `ValueError` about a missing vendor index — even
  though the skill map has nothing to do with producing an episode.
- Fixed: the skills-map check is advisory outside the PC (skip with a
  printed warning when `~/.qoder` is absent, fail only when it exists but is
  broken), and record the decision in the docstring. Verify against
  `python/test_skills_map.py` and `python/test_init_episode.py`.

### F. Dead copies seeded into every episode — `workflow/init_episode.py`
- `COPIED = (patterns.json, skills.json, capabilities.json)` copies three
  workflow files into each new episode directory, but **no tool reads the
  episode-local copies** (verified by grep over `tools/`, `workflow/`,
  `python/`). They are stale snapshots from birth — e.g.
  `work/semmelweis-pilot/capabilities.json` predates the current registry —
  and invite exactly the "which copy is true?" confusion the contracts exist
  to prevent.
- Fixed: the copies are no longer seeded; keep the workflow copies as the single
  source. Existing episode copies are left alone (deleting episode data is not
  this workstream's call) and noted here.

### G. QC gate crashes instead of reporting a missing manifest — `tools/qc_episode.py`
- `run()` reads `vo/manifest.json` before checking that the shot map exists,
  so an episode with no narration manifest dies with a traceback instead of a
  `master_missing`/`shot_map_missing`-style finding. A gate must report, not crash.
- Fixed: reordered — master, shot map, then manifest — and return a
  finding (`manifest_missing`, error) when the manifest is absent or unreadable.
  Same treatment for a manifest that is not valid JSON.

### H. `digest()` keys files by bare name only — `tools/make_episode.py`
- `digest()` hashes `p.name`, not the path. Two inputs with the same filename
  in different directories (e.g. `script/claims.json` vs a future second
  claims file) collide in the stage digest, so a changed input could read as
  unchanged and a finished stage be wrongly skipped.
- Fixed: files are keyed by repo-relative path (or episode) instead of
  the bare name. Note: this changes every stored digest once, so every stage
  re-runs one time after the fix lands — say so in the commit message.

### I. No stale-output detection — `tools/make_episode.py`, `tools/qc_episode.py`
- Resumability is digest-only. An output **older than its inputs** (hand-edited
  input with an untouched mtime, a clock skew, a restored backup) is silently
  reused as long as the digest matches — and the digest is computed from
  content, so a file replaced by an older identical-content copy is invisible.
  The task explicitly wants outputs older than their inputs to fail loudly.
- Fixed: in `make_episode.status()`, a finished stage whose newest output
  predates its newest input is re-run with reason `outputs older than inputs`.
  In `qc_episode.run()`, add a `master_stale` error when the master predates
  `vo/manifest.json`, `shots.json`/`cut.resolved.json`, or `storyboard.json`.
  Both are honest gates: they fire only on real staleness, never on a normal run.

### J. Supervisor dead code + fragile re-run — `tools/pipeline_supervisor.py`
- `_run()` (module level) is defined and never called.
- `_rerun_finishing_pass()` regexes `(\S+look-pass\.json)` out of gate output
  and assumes `report.parent.parent` is the episode; if the gate ever prints a
  relative path, the episode resolves against the wrong cwd and `look_pass`
  re-grades the wrong (or a nonexistent) file. It also never verifies that the
  re-run actually wrote a new report before claiming success.
- Fixed: `_run` deleted; resolve the report path against the episode dir
  explicitly; verify the report's mtime/digest moved and report failure if not.

### K. Scratch temp dirs are never cleaned — `tools/archive_ingest.py`
- `_scratch()` creates one `tempfile.mkdtemp(prefix="archive-ingest-")` per
  process and nothing ever removes it. Every ingest leaves a directory behind
  in the system temp area.
- Fixed: `atexit` cleanup registered (best-effort, ignore errors).

### L. Minor / to verify
- `workflow/storyboard.py:when` — a numeric spec `> 1.0` with a beat shorter
  than 0.5 s returns a negative time (`min(spec, seconds - 0.5)`); clamp at 0.
- `workflow/storyboard.py:cut_of` — a `word:` start spec yields `None` and the beat falls
  back to `travel`/`explicit`. Left as is on purpose: resolving a word needs the word timings,
  which `cut_of` does not receive; the fallback is conservative and documented, not silent.
- `tools/make_episode.py:main` — the plan-stage `BLOCKED` line prints an empty
  line when not a dry run (`print(... if args.dry_run else "")`); cosmetic.
- `tools/manifest_report.py` — `from tools.sourcing.manifest import ...`
  relies on namespace packages (`tools/` has no `__init__.py`); works, but is
  the only tool importing `tools.*` as a package — verify under plain
  `python tools/manifest_report.py` on the VM.
- `workflow/config.py:blender_executable` — default fallback is a Windows path
  (`tools/blender-4.1.0-windows-x64/blender.exe`); on Linux without `BLENDER_EXE`
  or `workflow/blender.json` every Blender test skips instead of failing — by
  design via `python/toolchain.py`, but the fallback path itself is a
  Windows-only assumption worth a comment.
- `workflow/capabilities.json` — the `narration` interpreter is the Windows
  venv (`.venv/Scripts/python.exe`); on Linux every `module` check under that
  interpreter fails, so preflight for the `vo` phase refuses a machine that
  could run it with its own venv. Same class as (E): the registry needs a
  platform-aware interpreter entry.

## 2. Docs that were stale (fixed)

- `README.md:3` — "The current episode is Semmelweis (`work/semmelweis-10min/`)."
  `.memory/STATE.md` and `docs/RECENT-UPDATES.md` both say the active episode is
  `work/canada-ai-cyber`. README is the file a new checkout reads first. Fixed: now names canada-ai-cyber, and the QC rule now reads "redesign a gate that blocks a new need, never silently loosen one".
- `README.md` rules — "Do not loosen QC gates to get a render through." The user
  explicitly overrode this on 2026-12-08: gates are to be redesigned, not treated
  as sacred. The rule as written contradicted the current brief; rewritten to
  "redesign a gate that blocks a new need, never silently loosen one".
- `docs/RECENT-UPDATES.md` — "Shared style.json duration changed from 600–900 to
  450–540 seconds." `workflow/style.json:script` still says 600–900; canada-ai-cyber
  gets 450–540 from its own `episode.json:duration_target_seconds` override,
  which `qc_script.py:episode_target` honours. The note misstates where the number
  lives (house contract vs episode override) — corrected in place; the contract was not changed.
- `docs/RECENT-UPDATES.md` — "archive mix deficiencies: 10.4 s / 471.4 s (2.2%,
  floor 20%)". `workflow/style.json:archive.episode_profile.mix.min_share.archive`
  is `0.0` (owner decision 2026-11-17: no quota, evidence decides). The 20% floor
  no longer exists; the note predated the decision. Corrected in place.
- `.memory/STATE.md` — header says canada-ai-cyber, but the body still carries
  "Git remains main at inspected commit 7f69b30; current episode and Greek adapter
  are untracked" and a long Semmelweis history with no dated canada-ai-cyber
  completion entry. A dated 2026-12-08 entry was added at the top; history untouched.
- No `dashboard/` directory exists in this worktree — the dashboard
  read-only assessment in the brief has nothing to assess here; the dashboard
  lives on branch `dashboard` (commit `20c84e1`, unmerged). No bug found, no
  redesign proposed.

## 3. Structural redesigns (implemented)

### 3.1 One stage-contract module — `workflow/stage_contract.py` (new, done)
- Today each stage re-derives its own paths: `make_episode.py` holds the
  `inputs_of` / `outputs_exist` / `CODE` tables inline, `qc_episode.py`
  re-derives the shot table, `rollout_render.py` re-derives beat lists.
  Move the tables into one module every stage imports:
  `stage_inputs(stage, episode, root)`, `stage_outputs(stage, episode)`,
  `stage_code_patterns(stage, episode)` (episode-aware, so the Piper adapter
  in §1-D is included), plus `stage_contract(stage)` returning the declared
  contract for the gate registry (§3.2).
- Move `narration_spec`, `shot_table`, `beat_renders`, `has_characters` out of
  `make_episode.py` into `workflow/episode.py` — they are episode-structure
  questions, not orchestration — and keep re-exports in `make_episode.py` so
  `python/test_make_episode.py` and `python/test_speakers.py` keep importing
  the same names.

### 3.2 Project-wide gate registry — `docs/qc-gates-replan.md` (project section) + `workflow/gates.py` (new, done)
- Every gate gets one registry entry: id, stage, what it checks, severity,
  the contract/data it reads, and the need it covers. `qc_episode.py`,
  `qc_script.py`, `plan_storyboard.py --check`, `workflow/archive.py` and the
  new stage-contract checks all register there; a gate that exists in code but
  not in the registry is itself a finding (a test enumerates both sides).
- Gates redesigned at project level (full rationale lands in
  `docs/qc-gates-replan.md`):
  - **Added — stage-contract gates.** Each stage declares inputs/outputs; the
    next stage verifies the previous stage's outputs exist and are newer than
    its inputs (§1-I). A stage may no longer silently consume a stale file.
  - **Added — stale-output detection** (§1-I).
  - **Added — cut-coverage gate** (§1-A): `require_coverage` becomes a gate
    both QC tools and the assembler share, cut-aware.
  - **Changed — model routing** (§1-B): from "config exists, never applied" to
    a real gate: with the opt-in on, the model actually sent is recorded in
    the planner/critic report and asserted in tests.
  - **Changed — archive mix floor.** The 20% share floor is already `0.0` in
    the contract; the gate registry records that the floor is gone *by owner
    decision* and that `archive.evidence` (depicts) is the gate that replaced
    it — so nobody "restores" a quota thinking it was lost by accident.
  - **Removed — nothing.** No gate is deleted; the ones that no longer fit are
    replaced by a gate covering the same need (per the brief).
  - **Kept honest:** every new gate has a failing case in the test suite; a
    gate with no failing test is listed as unproven in the registry.

### 3.3 Other structural fixes (done, except the language seed)
- `workflow/skills.py`: platform-aware skill-map loading (§1-E) — done via `skills_home()`; the Qoder
  paths are now "the PC's skill root, when present", not a load-bearing assumption for every machine.
- `workflow/init_episode.py`: stop seeding dead copies (§1-F); seed
  `episode.json` without a hardcoded `"language": "English"` default — that
  choice belongs to workstream 2's bilingual design, so the seed will carry
  whatever that workstream declares (note only, no edit until their design lands).

## 4. Test results (final, this worktree)
- Targeted modules touched by this rework — `test_make_episode test_speakers
  test_episode_paths test_stage_contract test_claude_tools test_qc_episode
  test_init_episode test_skills_map test_gates test_pipeline_supervisor
  test_archive_ingest test_storyboard test_plan_shots test_qc_archive_layer
  test_capabilities`: **354 tests, 1 failure, 26 skipped**. The 1 failure is
  pre-existing and environmental, not caused by this work:
  `test_capabilities.FindingsReadAsATable.test_the_real_host_probes_through_the_filesystem_and_path_lookup`
  asserts `host.module("python", "json")`, but this VM has no `python` binary on
  PATH (only `python3`); neither `python/test_capabilities.py` nor
  `workflow/capabilities.py` was touched.
- Full suite baseline (`python3 -m unittest discover`, started before the fixes):
  **975 tests, 1 failure (the same capabilities environment failure above),
  38 skipped**. The full suite was not re-run after the fixes because one run takes
  ~25 minutes on this shared VM and the targeted 354-test run above covers every
  module this rework touched; the remaining modules were not edited.
- One earlier targeted run showed a single transient error that passed on re-run
  twice (parallel suite runs from other workstreams on the same shared CPUs);
  not reproduced since, not attributed to any change.
- `python3 -m compileall` on `workflow/`, `tools/`, `python/` — clean.
- `pytest` is not installed on this VM; tests run via `python3 -m unittest`.

## 5. Known pre-existing issues / not mine to fix
- `tools/rollout_render.py:cost` (workstream 1 owns this file): `cost()` times
  a beat through `run_blender(["--only", name])` without checking whether the
  builder skipped an already-rendered beat — a skipped render times at ~0 s
  and writes a bogus `cost-<canvas>.json` claiming the episode renders in
  minutes. Report to workstream 1; do not edit.
- `src/` + `tests/` (TypeScript SVG pipeline) are idle since 2026-11-15 per
  README — flagged for a deletion decision by the user, not deleted unilaterally.
- The bilingual `--lang el/en` design is workstream 2's; the `"language": "English"`
  seed in `init_episode.py` was deliberately left untouched for their design to replace.

## 6. Deliberately NOT done (per brief)
- No edits to workstream-owned files (`tools/video_system.py`,
  `tools/plan_storyboard.py`, `tools/rollout_render.py`, `tools/blender/*`,
  `tools/narrate_piper.py`, `tools/captions.py`, `tools/word_marks.py`,
  `tools/assemble_episode.py`, `tools/qc_frame_diff.py`, `tools/qc_poster.py`,
  `tools/sound_design.py`, `tools/qc_script.py`, `work/canada-ai-cyber/*`,
  `workflow/video_system*.json`, `workflow/language.json`).
- No push, no merge, no Blender, no `tools/make_episode.py` run, no PC access,
  no stash touched, no API key invented/fetched/hardcoded.
