# Storyloom whole-project rework — progress

Branch: `storyboard-replan-en` (off `episode-techniques` 9b0152e).
Status: IN PROGRESS. Nothing pushed, nothing merged, no PC touched, no Blender run.

## Why this exists

The user checked the VM repo on 2026-12-08 and found no visible progress after
~26 minutes: the repo was still on `episode-techniques` at 9b0152e, with no
`storyboard-replan-en` branch and no changed files. The work was real but
invisible — it lived uncommitted in four separate git worktrees. This file and
branch exist so progress is visible on disk from now on, committed
incrementally.

## Scope (user-corrected)

The rework is for the WHOLE longform-explainer project, not only the
canada-ai-cyber episode. The episode is data/feedback and a test case.
Re-read the whole codebase, all 10 pipeline stages, all tools, all shared
code. Redesign/fix the project as a whole; the episode replan (video system,
English variant, redesigned QC gates) is one part of that.

Rules: free-only, no keys, no push/merge, no PC, no Blender / make_episode
run. QC gates are redesigned radically where they no longer fit — not
loosened, replaced with better gates that cover the new needs. Every gate
change is documented in `docs/qc-gates-replan.md` with why.

## Workstreams (each in its own worktree, own branch)

| # | Worktree | Branch | Owns |
|---|----------|--------|------|
| 1 | `~/workspace/storyloom-wiring` | `storyboard-replan-wiring` | video system -> Blender render path; render QC gates |
| 2 | `~/workspace/storyloom-en` | `storyboard-replan-en-lang` | bilingual `--lang el/en`; English QC gates |
| 3 | `~/workspace/storyloom-replan` | `storyboard-replan-creative` | 19-beat storyboard replan; creative QC gates |
| 4 | `~/workspace/storyloom-whole` | `storyboard-replan-whole` | whole-project audit; project-level QC gates |

All four were told to commit incrementally (WIP commits) from 2026-12-08
~19:10 EET. Their branches are merged into this branch as they land.

## What is already done on disk (2026-12-08 ~19:10 EET)

Workstream 1 (wiring) — uncommitted changes in its worktree:
- `tools/video_system.py`, `tools/plan_storyboard.py`, `tools/rollout_render.py`,
  `tools/make_episode.py`, `tools/blender/storyboard_beats.py`,
  `tools/blender/models/look.py`, `tools/blender/models/camera_plan.py`,
  `tools/blender/video_system_apply.py` (new),
  `python/test_video_system.py`, `python/test_plan_storyboard.py`,
  `python/test_qc_render_spec.py`, `python/test_rollout_spec.py`,
  `python/test_video_system_apply.py` (new),
  `docs/qc-gates-replan.md` (new), `workflow/video_system.md`.

Workstream 2 (English) — uncommitted changes in its worktree:
- `tools/narrate_piper.py`, `tools/captions.py`, `tools/word_marks.py`,
  `tools/qc_script.py`, `tools/make_episode.py`, `tools/speech_numbers.py` (new),
  `python/test_bilingual.py` (new), `workflow/style.json`,
  `work/canada-ai-cyber/script/{chapters-en.json, narration-en.md,
  narration-request-en.json, story-en.json}` (new),
  `work/canada-ai-cyber/qc/{script-qc.json, script-qc-en.json}`,
  `docs/qc-gates-replan.md` (new).

Workstream 3 (creative replan) — uncommitted changes in its worktree:
- `work/canada-ai-cyber/{storyboard.json, storyboard-brief.md, archive.json}`,
  `work/canada-ai-cyber/qc/script-qc.json`,
  `workflow/video_system_canada_ai_cyber.json`,
  `tools/{assemble_episode,qc_frame_diff,qc_poster,qc_script,sound_design}.py`,
  `python/test_{qc_frame_diff,qc_poster,sound_design}.py`,
  `docs/qc-gates-replan.md` (new), `docs/storyboard-replan.md` (new).

Workstream 4 (whole-project audit) — no changed files yet at last check;
told to write `docs/whole-project-audit.md` and commit it.

Known merge conflicts to expect when integrating: `tools/qc_script.py`
(workstreams 2 + 3), `tools/make_episode.py` (1 + 2),
`work/canada-ai-cyber/qc/script-qc.json` (2 + 3),
`docs/qc-gates-replan.md` (created by 1, 2 and 3 — merge the sections).

## Proven earlier today (PC, episode-techniques branch)

- video_system --check: 19 beats, 0 findings.
- Unit tests: 68 OK; card-motion: 8 OK; dry run: OK.
- Real beat-01 Blender render: 870 frames in 797.2 s (0.9163 s/frame);
  whole 14,070-frame episode ~215 min at that rate.
- Beat-01 looked almost identical to the pre-techniques render from 5/12
  (same document/card scene, only camera framing/timing differed, new 29 s
  vs old 26 s) — because the video system only fed `plan_storyboard.py
  --ask-api` and was NOT wired into the Blender render path. Fixing that
  gap is the core of this rework.
- No LLM API key exists in the VM environment, so `--ask-api` was not run;
  the replan is deterministic from the video-system spec + storyboard data.

## What is already done on disk (2026-12-08 evening)

All four workstreams finished and are merged into this branch:

| Merge commit | Branch merged | What it brought |
|---|---|---|
| `04f2624` | whole (`26beba5`) | Stage contract, cut-aware coverage, stale-output gates, model-routing fix |
| `2545fad` | bilingual (`693b8b6`) | `--lang el/en` end to end, English variant, speech-numbers, language gates |
| `e8c4b2e` | wiring (`ddec977`) | Video system into the Blender render path + rollout queue, render-spec gate |
| `b581768` | creative replan (`96770be`) | 19-beat storyboard replan, creative QC gates |

Merge resolutions worth remembering (all in the merge commits):
- `tools/make_episode.py`: kept the stage-contract delegation; `--lang` threaded
  through it; `workflow/stage_contract.py` gained language-aware inputs/outputs
  and `video_system_files()` as plan/render inputs.
- `tools/qc_script.py`: one unified language-aware chapter gate + per-beat gate
  (beat gate preferred when beats exist). The gate honestly rejected the replan's
  follow "εργαλείο" (2 of 4 chapters, needs >=60%); follow restored to plural
  "εργαλεία". `qc_script --lang el` now 0 errors, 9 warnings; `--lang en`
  0 errors, 15 warnings.
- `docs/qc-gates-replan.md`: project + language + render-side + creative sections.
- Cut-override vs explicit shots: the replan's per-beat cut overrides stand. The
  wiring lint needs real shot lengths to derive a cut from shots — without them
  every multi-shot beat reads as "explicit" and every override looks like a lie.
  `test_replan` now passes lengths and names the one remaining palette-drift
  warning explicitly. Beat-04 changed from "steady" to a single slow push-in
  ("travel"); the two wiring tests that expected "steady" now expect "travel".

Verification after the final merge: 256 unittest OK (skipped=1);
`video_system --check` 19 beats, 1 finding (palette-drift warning, 0 errors);
spec regenerated; `plan_storyboard --check` still reports pre-existing
episode-content findings only (on-screen text density, archive `ottawa-2014`
without a `depicts` list). Card-motion tests: see the consolidated report.

## What remains

1. Consolidated report: whole-project findings separate from episode
   findings; branch + commits; bugs fixed with file:line; bold decisions;
   QC gates changed with why; tests with exact results; what was NOT done;
   exact next PC steps (pull, render only beat-01 first, what to look at).
2. NOT done and not to do without the user asking: push `storyboard-replan-en`
   to GitHub, merge to main or to `episode-techniques`, touch the PC, run
   Blender / `make_episode`, restore the PC stash `pc-local-2026-12-08`.

## Blockers

None technical. The only problem so far was visibility: work hidden in
uncommitted worktrees. Fixed by this branch + incremental commits.
Workstream 3's agent was still running when its commits were merged; its
final report is pending and may add detail, but its code (96770be) is in.
