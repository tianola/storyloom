# QC gates replan — project section (workstream 4)

The user overrode the old boundary on 2026-12-08: QC gates are NOT sacred. A gate that
blocks a new need is redesigned so it covers that need; a gate is never silently loosened
or deleted to get a render through. This file is the record of every project-level gate
changed, added or removed in the whole-project rework, with why. The machine-readable
half lives in `workflow/gates.py` — one entry per gate, and `python/test_gates.py`
fails if a stage-contract gate is not registered there.

The episode-level gates (canada-ai-cyber storyboard + creative QC) are another
workstream's section in this file; this section covers the project only.

## Added

### stage-contract gates — one per stage (`workflow/stage_contract.py`)
- **Why:** each stage used to re-derive its own inputs, outputs and code. `make_episode.py`
  held the tables inline, `qc_episode.py` re-derived the shot table, `rollout_render.py`
  re-derived the beat list — and each copy could disagree with the orchestrator about what
  a stage is. A stage that disagrees with its own orchestrator about its inputs is a stage
  that gets skipped when it should run.
- **What it now checks:** `workflow/stage_contract.py` declares, once, for every stage:
  `inputs_of` (files whose content decides validity), `outputs_of` (files whose existence
  proves the stage ran), `code_patterns` (the code the stage was built with, episode-aware),
  and `contract()` (the human-readable half the registry reads). `make_episode.py` is a
  thin orchestrator over it; `narration_spec`, `shot_table`, `beat_renders` and
  `has_characters` moved to `workflow/episode.py` beside the other episode-structure
  questions. The old names stay re-exported from `make_episode.py`, so existing callers
  and tests keep importing them from there.
- **What it no longer checks:** nothing — this replaces duplicated derivations, not checks.

### stale-output detection — `stale-output` (error) + `master_stale` (error)
- **Why:** resumability was digest-only. A digest proves the inputs' *content* has not
  changed; it says nothing about an output written *before* its inputs — a restored backup,
  a clock skew, a hand edit that kept the bytes. An output older than its inputs was
  silently reused as a finished stage, and a master older than its manifest was judged as
  if it were the current film.
- **What it now checks:** `make_episode.status()` re-runs a finished stage whose newest
  output predates its newest input (`outputs_older_than_inputs`, reason "outputs older
  than inputs"). `qc_episode.check_stale_master()` errors when the master predates
  `vo/manifest.json`, the shot table or `storyboard.json`.
- **What it no longer checks:** nothing. A fresh output on a normal run never fires either
  gate — both were tested both ways (`python/test_stage_contract.py:StaleOutputs`,
  `python/test_qc_episode.py:StaleMasterAndMissingManifest`).

### `manifest_missing` (error)
- **Why:** `qc_episode.run()` read `vo/manifest.json` before checking anything else, so
  an episode with no narration manifest died with a traceback instead of a verdict. A gate
  must report, not crash.
- **What it now checks:** a missing or unreadable manifest is a finding naming the file
  and the reason; the shot-map check runs first, so the report order is master → shot map
  → manifest → everything else.
- **What it no longer checks:** nothing.

### cut-aware coverage — `shot-coverage` (changed, was: legacy-only)
- **Why:** `workflow/episode.py:require_coverage` compared shot-map keys against utterance
  ids. For a cut-list episode `shots()` is keyed by shot id, so every utterance read as
  missing — `qc_montage.py` and `qc_shot_continuity.py` were unusable on any cut episode,
  including the Semmelweis pilot (51 shots, no `cut.resolved.json`).
- **What it now checks:** for a cut episode, coverage means every utterance is played over
  by at least one shot's `lines`, and every shot carries at least one line — read off the
  published resolved cut when the assembler wrote one, else resolved on the spot from the
  cut list and the voice. Legacy episodes are judged exactly as before.
- **What it no longer checks:** nothing; the legacy path is unchanged and tested.

## Changed

### model routing — `model-routing` (changed, was: configured but never applied)
- **Why:** `tools/claude_client.py:model_for()` answered correctly and was tested, but
  `_call()` always sent `MODEL`. `STORYLOOM_MODEL_ROUTING=1` changed nothing in a real
  run — the opt-in feature from the episode-techniques commit never fired.
- **What it now checks:** `_call` takes a role and sends `model_for(role)`; `ask_text`
  (the storyboard planner) defaults to role `"plan"`, `ask_json` (the frame critic) to
  role `"qc"`, so routing works without touching the call sites. The model actually sent
  is asserted on the wire by a test with a stubbed SDK (`test_claude_tools.py`).
- **What it no longer checks:** nothing — with the opt-in off every role is still `MODEL`.

### archive mix floor — `archive-mix` (changed, was: a 20% share floor in the notes)
- **Why:** the contract already says `min_share.archive = 0.0` (owner decision 2026-11-17:
  a floor made the planner fill the film with generic clips). But notes and memory still
  cited a 20% floor, so the next person to "fix" the gate would have restored a quota the
  owner removed on purpose.
- **What it now checks:** the registry records the floor as gone *by decision* and names
  `archive.evidence` (depicts — every archive record names the specific thing it shows
  and only plays under a line that names it) as the gate that replaced it. `docs/RECENT-UPDATES.md`
  was corrected in place; the contract was already right and was not changed.
- **What it no longer checks:** the share amount. Archive is judged where it exists
  (rhythm, rights, cohesion), not by an amount it must reach.

### narration code digest — part of `narration-manifest` / stage contract (changed)
- **Why:** `CODE["narration"]` listed only `python/narrate.py` and `python/eleven.py`.
  A Greek episode's narration runs `tools/narrate_piper.py`, declared in `episode.json`,
  so editing that adapter never produced the "built with older narration code" note — the
  one mechanism supposed to catch exactly that.
- **What it now checks:** `code_patterns("narration", episode)` includes the episode's
  declared adapter script, so a Piper change flags the narration stage as built with older
  code.
- **What it no longer checks:** nothing.

### digest keying — part of the stage contract (changed)
- **Why:** `digest()` hashed each input's bare filename, so two inputs with the same name
  in different directories hashed identically and a changed input could read as unchanged.
- **What it now checks:** files are keyed by their repo-relative path (full path for files
  outside the repo, e.g. test fixtures).
- **What it no longer checks:** nothing. Cost: every stored digest changes once, so every
  finished stage re-runs one time after this lands. That is the price of a digest that was
  wrong, paid once.

### `init_episode` skill check — no gate id (changed, was: refuse without Qoder)
- **Why:** `workflow/skills.py` hardcodes `~/.qoder/skills`; `init_episode()` called
  `skills_map()` unconditionally, so creating an episode failed on any machine without
  Qoder installed (Linux, CI) — for a check that has nothing to do with producing a film.
- **What it now checks:** the map is checked only where the skills exist. A machine with
  `~/.qoder` but a broken map still refuses; a machine that never had the skills gets a
  printed warning and the episode is created. The preflight (capabilities) is untouched —
  it is the machine check that matters for building.
- **What it no longer checks:** nothing on the PC; off the PC the skill check is skipped
  loudly rather than failed silently.

### episode seeding — no gate id (changed, was: copy workflow files into episodes)
- **Why:** `init_episode` copied `patterns.json`, `skills.json` and `capabilities.json`
  into every new episode, but no tool reads the episode-local copies — stale snapshots
  from birth, inviting "which copy is true?" confusion.
- **What it now checks:** nothing new; the workflow copies are the single source and are
  validated at creation time. Existing episode copies are left alone (deleting episode
  data is not this rework's call).
- **What it no longer checks:** nothing.

## Removed

None. No gate was deleted. The gates that no longer fit were replaced by gates covering
the same need (stale-output replaces silent reuse, cut-aware coverage replaces the
legacy-only check, evidence replaces the share quota). A removal would name the gate that
covers the need now; there is nothing to name here.

## Not changed, but recorded

- `tools/rollout_render.py:cost` (workstream 1's file, not edited): `cost()` times a beat
  without checking whether the builder skipped an already-rendered beat, so a skipped
  render writes a bogus cost table claiming the episode renders in minutes. Reported to
  the parent for workstream 1; no gate added here because the fix belongs in the file
  that owns the skip.
- The archive mix findings (`layer_unknown`, `archive_layer_missing`, `archive_share_low`,
  `archive_act_missing`, `archive_layer_opted_out`) keep their `rung` severity: the ladder
  decides, the gate only reports. Unchanged.
- `README.md`'s "Do not loosen QC gates" rule was rewritten to match the user's override:
  "redesign a gate that blocks a new need, never silently loosen one" — the rule as written
  contradicted the current brief.

## Honesty

Every added gate has a failing test (`proven_by` in `workflow/gates.py`); a gate with no
failing test is listed in the registry with an empty `proven_by` — an honest gap, not a
claim. `python/test_gates.py` fails if an added gate names no test, and fails if any
stage-contract gate is not registered at all.

---

## Language — bilingual episodes (workstream 2, 2026-12-08)

The episode is now two films that share a storyboard: Greek (default) and English (`--lang en`).
The gates changed because the old ones measured Greek with English words and could not see the
English variant at all.

### Changed: story metrics are measured in the script's language

- **What it now checks:** turns, questions, numbers and sentence ends use the word lists in
  `workflow/language.json` for the script's language — Greek turn words (αλλά, όμως, τελικά,
  δεν είπε, ...), Greek number words, the Greek question mark (`;` U+003B as the scripts write
  it, and `;` U+037E), Greek soft openers and gap words, and a per-language words-per-second
  (el 2.39, measured on canada-ai-cyber; en 2.36, provisional until the first English synthesis
  is measured). `tools/qc_script.py` also detects the language when no `--lang` is given, so
  the older English episodes (jensen-huang) keep gating as English.
- **Why:** the old gate measured every Greek script as 0 turns and 0 questions a minute (English
  turn words never occur in Greek; `?` never occurs because Greek questions end in `;`), and as
  0% numeric (English number words never occur in "εκατόν είκοσι πέντε χιλιάδες"). Those were not
  measurements, they were a language the gate did not speak. canada-ai-cyber now measures 1.41
  turns/min (el) and 1.5 (en), 0.13/0.12 questions/min, 10.1% numeric — real numbers, and the
  questions warning is a real warning about the script, not a counting bug.
- **What it no longer checks:** nothing was removed; the English lists still apply to English
  scripts. Two list fixes: "though" was added to the English turn words (Greek u019's όμως
  translates to "though", which the list lacked — the English run measured 1.37 turns/min until
  that was fixed), and the Greek number list dropped μια/μία/ένα/ένας, which are also the
  indefinite article and had put 35% of sentences in the numeric bucket.
- **What it does not check:** the sensitive-terms list is now per-language too (Greek terms for
  Greek scripts), but it is a keyword list, not a judgement about the line.

### Changed: the "real people" gate now counts institutions

- **What it now checks:** `script/story.json` (or `story-en.json`) may name people *or*
  institutions (`{"name": ..., "line": ...}`), each with the line that names them, and both count
  toward `people_min` (2).
- **Why:** the old gate demanded two named real people, which an event-driven explainer with no
  biographical subject can never satisfy honestly — canada-ai-cyber names no person at all. The
  need behind the gate is that facts happen to someone; here the actors are the Government of
  Canada and the Canadian Centre for Cyber Security, and the gate now checks that they are named
  in the lines that carry them. Inventing people to satisfy the old gate would have been worse
  than changing it.
- **What it no longer checks:** that the actors are people. It still checks that they are named,
  real, and tied to a line.

### Added: per-line language consistency (error)

- **What it checks:** every narration line and chapter title is in one language. An English line
  containing Greek (or Cyrillic/Arabic/Hebrew/CJK) text errors; a Greek line containing a Latin
  word not in the declared loanword list (`AI`, `NEXCOL`, `patch` in `workflow/language.json`)
  errors. A half-translated line is caught here, before synthesis wastes a voice on it.
- **Why:** the English variant is a translation, and a Greek line pasted into `narration-en.md`
  would otherwise synthesise as garbage (or silence) and only be caught by listening to the
  whole film.

### Added: voice, manifest and captions for the selected language (error when wrong, warn when absent)

- **What it checks (in `tools/qc_script.py`, both `--lang` runs):** the voice for the language
  exists in `workflow/language.json`; the manifest for that language, when it exists, names that
  voice, has that sample rate, has one utterance per script line, and its texts match the script
  line for line; each utterance lasts 0.3–120 s; the total is within 25% (warn) / 50% (error) of
  the script estimate. The captions for that language, when they exist, are non-empty, monotone,
  non-overlapping, end within 3 s of the narration, and say exactly what the script says. The
  expected voice follows the episode's narration adapter: Piper episodes are checked against
  `workflow/language.json`, Kokoro episodes against their narration request (af_heart, 24000 Hz).
- **Why:** this is the stale-output gate. `vo/manifest.json` in this worktree is 469.84 s while
  the handoff records 471.43 s and 472.78 s for later syntheses, and `qc/script-qc.json` predated
  the current script; nothing before this change compared a manifest or captions file against the
  script it claimed to be. A manifest that disagrees with the script now errors naming the lines.
- **Why warn, not error, when files are absent:** the script gate runs before synthesis, so a
  missing manifest or captions file is the normal pre-synthesis state, not a defect. A missing
  Piper model file is likewise a warning with the install command (models live on the PC, not in
  this VM). What errors is a file that *exists and is wrong* — that is the gate biting.
- **Estimated captions:** `vo/captions-en.vtt` currently carries estimated timing (word counts
  at 2.36 w/s, not audio) and says so in a NOTE; the gate warns on that marker instead of
  treating the file as timed captions. The warning clears when `tools/captions.py --lang en`
  regenerates the file after synthesis.

### Changed: digits are still an error, but the error now names the fix

- **What it checks:** a line with raw digits still errors (`speech` rule), in both languages.
- **Why the change:** the error used to say only "spell out ...". It now appends the spelling
  from `tools/speech_numbers.py` (e.g. `125,000` reads as "one hundred twenty-five thousand"),
  so the writer gets the fix with the finding. The module spells English integers to
  999,999,999, decimals, percentages and ordinals, and Greek integers with the episode's forms
  (feminine thousands, neuter hundreds); Greek ordinals are inflected and must be written by
  hand — the module says so rather than guessing. The narration itself is never rewritten
  silently: the spelled text lives in the script.

### Changed: the episode duration target now works

- **What changed:** `workflow/style.json` gained `"episode_duration_target_key":
  "duration_target_seconds"`. `tools/qc_script.py` already read that key to let an episode
  authorise its own [min, max]; the key was never defined, so the house 600–900 s applied and
  canada-ai-cyber (target 450–540 s in `episode.json`, ~470 s actual) failed its own length
  gate. The key is contract data, not a literal, so an episode still cannot opt into a target
  the house style does not know about.
- **What it no longer checks:** nothing; the house bounds still apply to episodes without a
  declared target.

### Changed: the soft-subtitle language tag follows the language

- **What changed:** `tools/captions.py --attach` used to tag every subtitle stream
  `language=eng`, including Greek ones. It now tags `ell` for Greek and `eng` for English
  (from `workflow/language.json`).

### Unchanged

- Novelty and stakes warnings: warnings only, never errors, same signals (now measured with the
  language's own number words and question marks).
- Claims and sourcing: `claims.json` and `research/sources.md` are shared between languages;
  every line still needs a verified claim or a `framing` declaration, and sensitive lines still
  need a verified source.
- The script gate still runs before synthesis and still exits 1 on any error.

## Downstream stages threaded (english-master, 2026-12-08)

The `--lang` interface now exists end to end: one run builds one master in the requested
language, English by default, Greek with `--lang el`. Every stage after captions resolves
its paths for that language — assemble, audio finish, cutlist, to_cut, lip_sync, plan_shots,
plan_storyboard, qc_episode, qc_montage, sound_design, asr_wer, storyboard_beats, rollout_render,
qc_render_spec, video_system, video_system_apply, qc_shot_continuity — and the stage contract
declares the per-language inputs and outputs for all ten stages. What this section used to
list as not done is done; what is left is recorded in `docs/english-master.md`.

- `python/narrate.py` (Kokoro) writes `manifest[-en].json` for the requested language: one run
  writes one manifest, so the old collision is gone — no dual-manifest machinery was built.
- `tools/video_system.py --check` validates `storyboard[-en].json` for the requested language.
  The English labels were derived mechanically from the current storyboard (map in
  `workflow/language.json` under `storyboard_labels_en`) and must be re-derived after the
  storyboard replan lands.
- `workflow/init_episode.py` scaffolds the episode in the requested language only
  (`script/narration-en.md` by default, `script/narration.md` with `--lang el`); it does not
  duplicate the episode into two languages.
- The pixel reference stills are per language now (`qc/render-spec-reference[-en]/`), so an
  English approval never overwrites the Greek one.
- The novelty/stakes word lists are English–Greek translations of each other now: the English
  lists were missing the direct equivalents of the Greek signals (citizens, breach, attack,
  intruder, vulnerability, gap, announcement, confirmation, warning, "before" for "πριν"), and
  the English narration of canada-ai-cyber scored 9 staked beats against the Greek 17 for the
  same film. With the translations it scores 18. The lists are heuristics over the words on
  the page, in both languages, and they never fail the gate.
- `tools/qc_script.py:check_cast` still requires an English Kokoro voice (`af_/am_/bf_/bm_`) or
  an ElevenLabs id for every speaking character. A Greek episode whose characters speak in
  Piper voices would fail that gate; the character system is ElevenLabs v3 by design and no
  episode exercises it in Greek, so this is flagged, not changed.

## Whole-project check (2026-12-08)

The variant gates were run in-process (no files written) against every episode with a script.
They work for any episode, not just canada-ai-cyber — and they immediately surfaced real stale
outputs elsewhere: `ask-chatgpt` captions differ from the script at word 7; `semmelweis-pilot`
captions overlap at 47.61 s and differ at word 33; `euv-machine` captions differ at word 1635;
`the-light-machine` captions differ at word 466; `jensen-huang` has a manifest but no captions
at all. The story errors on those episodes (numeric share, turns, missing `story.json`) are the
pre-existing story rules, unchanged by this workstream.

---

# QC gates — render-side replan

This is the render section of the QC-gate replan. It covers the gates that judge
whether a 3D render actually shows the film that was planned — the video-system look,
fonts, palette, timing, motion and camera — and the gates that used to judge it. The
script, narration, caption, poster and card-motion gates live elsewhere and are not
changed here.

The user overrode the old "never loosen QC gates" boundary for this rework: gates are
not sacred. A gate that blocks a new need is replaced by a better gate covering that
need; a gate that always passes, or could never pass, is not a gate. Nothing below
removes a check without naming what replaces it.

## The problem the old gates did not cover

Before this replan the video system only fed `plan_storyboard.py --ask-api`. The
Blender render path read the storyboard and the style contract and nothing else, so a
beat could be planned in one look and rendered in another and every gate still passed:
the luma QC in `rollout_render.py qc` compared rendered stills against a brightness
baseline, and nothing compared a render against the plan that produced it. The
beat-01 render of `canada-ai-cyber` proved it — the new render looked almost
identical to the pre-techniques render from 5/12, and the pipeline called it good.

Two of the old gates were also dead on arrival:

- `rollout_render.py qc` read `renders/3d/<beat>-mid.png`, but nothing in the render
  path ever wrote a mid still, so that stage could never pass on its own evidence.
- `film_finish()` in `tools/blender/storyboard_beats.py` only ran when a person stood
  in the shot, so an episode with no cast — `canada-ai-cyber` has none in any beat —
  never got its AgX grade, bloom, lift/gain or S-curve. The grade gate was
  cast-dependent by accident.

## Gates added

### 1. Render-spec gate — `tools/qc_render_spec.py`, `check_episode()`

**New need it covers:** the render must show the film the spec describes, per beat —
not just that a spec file exists, and not just that some frames came out.

**What it checks, per rendered beat, in two halves:**

- **Application** — the `<beat>.video-system.json` sidecar the render wrote must
  exist, must not be the legacy record, its storyboard/system digests must match the
  current spec, and the applied cut, camera move, grade, palette, fonts, label size,
  HUD size, frame count and canvas must equal the spec's per-beat plan. A beat with
  no mp4 is `no_render`; a beat rendered from an older spec is `stale_render`.
- **Pixels** — the rendered `renders/3d/<beat>-mid.png` still is compared, with
  `tools/qc_frame_diff.py`, against the approved reference in
  `qc/render-spec-reference/<beat>.png`. A reference approved under a different spec
  is `reference_stale` (re-approval is required, not a quiet pass); drift under the
  same spec is `pixels_drifted` with the biggest-difference region named.

**What it refuses:** a missing or stale spec refuses the whole check before any beat
is judged — a gate that cannot establish what the film should look like does not
grade the film against nothing.

**Approval:** `qc_render_spec.py --approve` copies the current mid stills into the
reference directory and writes a manifest with the spec digests. Approval is a human
act: it records *which* spec the stills were approved under, so a later look change
invalidates the approval instead of silently inheriting it. Approving with no stills
or a stale spec is refused.

**Wired in:** `rollout_render.py qc` runs this gate after the luma table and contact
sheet, prints `RENDER-SPEC` findings, writes `qc/render-spec.json`, and folds its
errors into the stage exit code. `tools/make_episode.py` lists
`tools/qc_render_spec.py` in the code inputs of the `render` and `qc` stages, so a
gate change re-runs both.

### 2. Spec-freshness gates — the render queue refuses a stale spec

**New need:** a rollout spends hours of GPU time. A spec that no longer describes
the storyboard must be caught before the spawn, not after the master is assembled.

**What they check:**

- `tools/rollout_render.py` `cost`, `render` and `finish` call
  `require_fresh_spec()`: the episode's spec must exist and its storyboard/system
  digests must match the files on disk. A missing or stale spec is a loud refusal
  naming the regeneration command. Attaching to a running render whose spec changed
  since spawn warns loudly (the frames already paid for are not killed; the
  render-spec gate flags the mixed beats).
- `tools/blender/storyboard_beats.py --video-system <spec>` is the strict per-beat
  form of the same gate: a missing or stale spec refuses the render. The check runs
  after storyboard validation, so an invalid storyboard is still refused first.
- `tools/plan_storyboard.py --check` runs `spec_check()`: an episode with its own
  system file owes a spec — missing or stale is an error. An episode without one gets
  advice only, not a failure; the default system is shared and adopting the spec is
  opt-in per film.
- `tools/make_episode.py` `inputs_of("plan")` and `inputs_of("render")` now include
  the spec and the system files, so a look change re-runs plan and render. The spec
  is deterministic (no timestamp), so identical content does not trigger a spurious
  re-render.

**Escape hatches (loud, recorded, never silent):** `--allow-stale-spec` and
`--no-video-system` on `storyboard_beats.py` (legacy render, explicitly opted out),
`--force-render-without-spec` on `rollout_render.py` (recorded in the rollout
state). The default with no flag is the old look with a warning, so existing tests
and other layers keep working.

### 3. Dry-run gate — `rollout_render.py plan`

**New need:** the wiring must be verifiable without Blender. The `plan` stage prints,
per beat, the look, grade, fonts, palette, sizes, timing, camera move and drift cap
the render will apply, and exits 1 when the spec is missing or stale. It is a
dry-run table, not a render, and it is the cheapest way to catch a wrong look.

## Gates changed

### Shape check counts the system's cuts — `tools/plan_storyboard.py`

**Why:** the storyboard does not name a cut per beat; the video system overrides the
cut per beat (`beat-01` is a montage in the system, a travel in the storyboard's
default). The old check counted only storyboard cuts and reported "no montage" for
a film whose first beat *is* a montage — a false positive that taught the author to
ignore the gate.

**What it now checks:** `shape_problems()` takes the effective cuts (system override
over storyboard cut over travel) and judges the film that will actually be rendered.
The conflict the other way — a beat with explicit shots *and* a system cut override —
is now an error, so the two sources cannot silently disagree.

**What it no longer checks:** nothing. The text-rate and archive-evidence checks are
unchanged; the canada episode still fails them on its own content (24 pieces of
on-screen text in 7.8 minutes of 3D, and the `ottawa-2014` archive record with no
`depicts` list). Those are episode-content failures for the storyboard workstream,
not gate failures.

### The grade is no longer cast-dependent — `tools/blender/storyboard_beats.py`

**Why:** see "dead on arrival" above. `film_finish()` now runs for every beat, with
the grade from the per-beat plan and the exposure step only when people are in the
shot. The old behaviour — grade, bloom, lift/gain, S-curve and vignette only when a
person stood in the frame — is gone, because it was never a rule, it was an
accident of where the call sat.

### Mid-still production — `tools/blender/storyboard_beats.py`

**Why:** the luma QC read `*-mid.png` and nothing produced it. The render path now
writes `<beat>-mid.png` (16 samples) alongside the clip, and the `<beat>.video-system.json`
sidecar. The luma gate itself is unchanged — it now has the stills it always assumed.

### Cost estimation — `tools/rollout_render.py`

**Why:** the old estimate was priced on a hardcoded "0.197 s/frame at 640x360"
baseline that no longer describes any render, and it quoted the whole episode
even when most beats were already rendered.

**What it now checks:** `previous_cost()` reads the last measured cost from
`qc/cost-<canvas>.json` if one exists, and says plainly that no previous cost is
recorded if none does — no invented baseline. `cost()` prices the **remaining**
frames (beats with no mp4) alongside the whole-episode estimate, and a beat with no
shot length is an error naming the beat instead of a bare `KeyError`.

## Gates kept

- **Luma QC** (`rollout_render.py qc`): still runs, still compares rendered stills
  against the luma baseline and writes the contact sheet. It is a brightness sanity
  check, not a look check — it no longer stands alone as the render gate, and that is
  the point.
- **Frame-diff QC** (`tools/qc_frame_diff.py`): unchanged as a tool. It is now used
  by the render-spec gate against approved references, with its own threshold.
- **Video-system lint** (`tools/video_system.py --check`): stricter than before —
  it now checks the resolved per-episode system (previously it always checked the
  default, so per-beat overrides were never checked), requires all three fonts,
  valid hex, `seconds` > 0, known move names and a cut from the vocabulary, and
  validates palette, timing and element sizes. Palette drift against
  `workflow/style.json` is a **warning, not an error**: the render applies the video
  system palette and the scenes still build with the contract's, and the two files
  have not been reconciled — failing every render on an unresolved reconciliation
  would block the pipeline while teaching nothing. The drift fires on every episode
  that uses the default system, which is the honest signal that the reconciliation
  is project-wide, not one film's problem.

## Gates removed

None. No check was deleted. Two gates that could never pass (mid-still luma, the
cast-dependent grade) were fixed so they run, and the luma gate stopped being the
only render check — which is a replacement of its *role*, not its removal.

## Whole-project vs episode

**Whole-project** (applies to every film in `work/`): the wiring, the strict
`--video-system` flag, the rollout spec-freshness gates, the render-spec gate, the
`plan` stage, the stricter video-system lint, the per-episode system resolution
(episode file wins over the default), the cost and mid-still fixes, and the palette
drift warning. Episodes without their own system file are not blocked by the spec
gate — they check cleanly against the default system and render the old look with a
warning unless a spec is supplied. Verified on `semmelweis-pilot` (7 beats),
`euv-machine` (35 beats) and `ask-chatgpt` (39 beats): each reports 1 finding, the
palette-drift warning, 0 errors.

**Episode** (`canada-ai-cyber`): the only film with its own system file
(`workflow/video_system_canada_ai_cyber.json`), the only film with a generated spec
(`work/canada-ai-cyber/video-system-spec.json`, 19 beats, 1920x1080@30), and the
film that exposed the two dead gates (no cast in any beat; no mid stills). Its
`--check` reports 19 beats, 0 errors; its `plan --check` still fails on episode
content (text rate, archive `depicts`), which is the storyboard workstream's to fix.
The render-spec gate reports 19 `no_render` errors until a render exists — that is
the gate working, not failing.

## Known gaps (recorded, not fixed here)

- **Title and card moves live in the assembler, not the Blender beat.** The spec's
  title element size and card sweep are recorded in the sidecar, but
  `tools/assemble_episode.py` does not read the spec — there is no title object in
  the Blender beat to apply them to. The render-spec gate checks the Blender half
  (look, palette, fonts, camera, label/HUD sizes); the card layer is the assembler's
  half and is not gated by this replan. (Not my file.)
- **Two grade systems.** `tools/look_pass.py` grades the assembled master with
  strengths from `workflow/style.json` `archive.cohesion.finish`; the Blender beat
  now grades with the video-system grade. They are not reconciled — same class of
  problem as the palette drift. (Not my file.)
- **The supervisor does not auto-regenerate a stale spec.** `tools/pipeline_supervisor.py`
  drives rollout stages and retries catalog fixes; a spec refusal is not in its
  fix catalog, so it is recorded and handed to a human. Adding a
  `video-system-stale` fix that runs `video_system.py --out` and retries would close
  that loop. (Not my file.)
- **Grade is prose matched by substring.** The system files carry the grade as a
  sentence ("AgX Medium High Contrast, matte finish…") and the wiring maps it by
  substring. Structured `view_transform`/`look` fields in the system files would be
  more honest; they were not added because the system files are shared with the
  storyboard workstream and the mapping is explicit and tested.
- **The second palette.** `tools/blender/models/look.py` `WARM` is a third gold,
  distinct from both the style contract's accent and the video system's. The render
  applies the spec palette; the scene builders still build with the contract's.
  Reconciliation is pending on both files — deliberately not silently changed here.

---

# QC gates, replanned (storyboard-replan-creative)

The old boundary — "never loosen QC gates" — was explicitly overridden for this replan:
gates are not sacred. If an old gate blocks a new need, it is replaced with a better gate
covering that need, never just deleted. Every change below says what new need it covers,
what it now checks, and what it no longer checks. A gate that always passes is not a
gate; a gate that always warns is noise. The gates that still fail at the end of this
replan are listed last, with the reason — none of them was waived, silenced or edited to
pass.

## Scope: project-wide gates, canada-ai-cyber as the worked example

These gates are written for the whole longform-explainer project, not for one episode:
per-beat novelty (G-1) and motion-carry (G-8) run on any episode's board or cut, and
were run on all of them — the verdicts are in "Project-wide results" below and pinned
by `python/test_replan.py::ProjectWide`. canada-ai-cyber is the episode that was
replanned to pass them; the other episodes' verdicts are findings for their own
replans, not failures of this one. Where a gate cannot yet see something (scene-internal
animation, the builder's forced close-up rebuild), the limitation is stated in the gate
itself instead of being silently absorbed.

## Changed gates

### G-1. Novelty/stakes: per chapter → per beat (changed)

- **Was:** `tools/qc_script.py:novelty_warnings` warned per chapter (4 chapters). A
  chapter of five beats could average out fine while one of its beats was a list of
  facts.
- **New need:** the replan is built beat by beat — each beat is one unit of attention,
  and a flat beat has to be named where it sits so the picture can answer it.
- **Now checks:** `beat_novelty_warnings` (same signals, same warning severity — never
  an error), per beat. The beats come from the cut when the episode has one — the cut
  is what the film was cut to, and a cut-list episode's `shots.json` is legacy data
  naming beats the cut no longer uses — resolved live from `cut.json` when no published
  `cut.resolved.json` exists yet, with a soft fallback to `shots.json` when the cut
  fails to resolve. A beat warns only when it carries *no* novelty
  signal at all, or *no* stakes element at all: warning on any missing signal would warn
  on all 19 beats, which is noise, not a gate. Coverage is reported in the stats
  (`novelty_beats_checked`, `novelty_beats_with_novelty`, `novelty_beats_with_stakes`).
- **No longer checks:** nothing was dropped — the chapter gate stays as the fallback
  for episodes with chapters but no `shots.json` yet.
- **Result on this episode:** 6 warnings on 4 beats (07, 08, 17, 19); 15/19 beats carry
  novelty, 17/19 carry stakes. The four flat beats are answered in the picture (the
  descending stack, the 1-vs-100 fill, the five divided racks, the doors with the
  worried guide), not by rewriting recorded narration.
- **Result project-wide:** on the semmelweis-pilot's 21 cut beats, 17/21 carry novelty,
  15/21 carry stakes, 10 warnings. The gate reads a cut-list episode off its cut
  instead of its legacy storyboard — that is the point of the cut preference above.
- **Tests:** `python/test_qc_script.py` (chapter behaviour unchanged),
  `python/test_replan.py::StoryAndSound::test_per_beat_novelty_coverage`,
  `python/test_replan.py::ProjectWide::test_beat_texts_prefers_the_cut_when_an_episode_has_one`.

### G-2. Novelty/stakes signals: English-shaped Greek → Greek-shaped Greek (changed)

- **Was:** the signal word lists knew some Greek, but missed the words this script
  actually uses for proof and risk: an announcement or a confirmation is how a Greek
  documentary proves something, and a breach is how it names a risk.
- **New need:** the per-beat gate (G-1) is only honest if its signals match the
  language being measured.
- **Now checks:** proof adds `επιβεβαίωσε/επιβεβαιώθηκε/επιβεβαιώνουν/επιβεβαίωση`,
  `ανακοίνωσε/ανακοίνωση`, `προειδοποιεί/προειδοποίησε/προειδοποίηση`,
  `μετρήσουμε/μετρήσει`; new-reveal adds `νέας/νέων`, `καινούργιο/καινούργια`;
  contrast adds `αντίστροφα`; risk adds `παραβίαση/παραβιάστηκε/παραβιάστηκαν`,
  `επίθεση/επίθεσης`, `εισβολέας/εισβολείς/εισβολέα`, `ευπάθεια/ευπάθειες`,
  `ευάλωτο/ευάλωτη`, `κενό/κενά`; character adds `πολίτες/πολίτης/πολίτη` (the citizens
  are the character at stake when nobody is named). All are morphological completions
  of words already in the lists, not new concepts.
- **No longer checks:** nothing — the English signals are untouched.
- **Tests:** `python/test_qc_script.py` (Greek rich/flat chapter tests still pass).

### G-3. Frame-diff verdict: mean-only → mean OR worst region (changed, stricter)

- **Was:** `tools/qc_frame_diff.py:compare` said "match" when the frame's *mean*
  difference was under threshold. One badly wrong region hid inside eight good ones.
- **New need:** the replan puts one decisive element per beat (a label, a number, a
  drawer); a wrong element in the middle of an otherwise matching frame is exactly the
  failure that matters, and the old verdict passed it.
- **Now checks:** the verdict is "differs" when the mean exceeds 0.05 *or* any single
  3×3 region exceeds `REGION_THRESHOLD` (0.15). The report carries both thresholds.
- **No longer checks:** nothing — the mean threshold is unchanged at 0.05.
- **Tests:** `python/test_qc_frame_diff.py::RegionGate`.

### G-4. Frame-diff loop: compare-only → loop with a next step (added)

- **Was:** the module compared one round and stopped. There was no answer to "what do
  I do now", and no record of whether the loop was closing.
- **New need:** the replan is checked against the spec beat by beat (see G-5); the loop
  needs bookkeeping, or a difference that survives three fixes gets a fourth render.
- **Now checks:** `next_fix(report)` — fix the biggest difference first (with the
  element that usually lives in that region as a hint), accept a match, or escalate to
  a human on the last round, never a fourth run. `loop_summary(reports)` — rounds, means,
  whether the means are falling, and the status (`accepted` / `fixing` / `escalated` /
  `open`). A loop whose mean is not falling is re-rendering the same mistake, and the
  summary says so.
- **No longer checks:** nothing — `MAX_ROUNDS = 3` and the refusal of round 4 are
  unchanged.
- **Tests:** `python/test_qc_frame_diff.py::LoopBookkeeping`.

### G-5. Frame-diff filing: free-floating report → filed against the spec (added)

- **Was:** a report said how far a still was from its reference, not what the still
  was supposed to be.
- **New need:** the replan is drawn from the video-system spec; a still is checked
  against the spec beat it was rendered from.
- **Now checks:** `--spec <video-system-spec.json> --beat <name>` files the report with
  `spec_beat` and `expected` (scene, cut, note). An unknown beat is refused (exit 2),
  so a still can never be filed against the wrong beat's expectations.
- **No longer checks:** nothing.
- **Tests:** `python/test_qc_frame_diff.py::SpecFiling`.

### G-6. Poster: "one large face" → "one large focal element" (changed)

- **Was:** `tools/qc_poster.py:poster_checklist` required exactly one large face. This
  film has no people on screen; its image is a document and a number. The old rule
  could only ever fail it, or force a face the film does not have.
- **New need:** a faceless documentary about a number needs a poster rule that judges
  what the poster actually is.
- **Now checks:** one large face, *or* — with no face at all — one declared focal
  number or object (`focal: "number" | "object"`). A face *and* a competing focal
  object fails: the poster's one thing is still one thing.
- **No longer checks:** the face is no longer the only possible focal element. The
  rest of the checklist (readable at small size, ≤3 words, thick outlines, A/B test,
  honest) is unchanged.
- **Tests:** `python/test_qc_poster.py` (face poster still passes; number-led poster
  passes; face+number fails).

### G-7. Poster: at most three colours (added)

- **Was:** no colour rule on the poster, while the video system allows at most three
  palette colours in a shot.
- **New need:** the poster is the first frame of the system; it should obey the system.
- **Now checks:** `colours` (the palette colours the poster uses, as a list) must be
  declared and at most 3. A missing declaration fails, like every other missing key.
- **No longer checks:** nothing.
- **Tests:** `python/test_qc_poster.py::test_four_colours_fail_and_three_pass_and_undeclared_fails`.
  The episode poster (`work/canada-ai-cyber/poster.json`) passes 7/7 under `--strict`.

### G-8. Motion-carry: card-only lint → every cut must carry motion (added)

- **Was:** `tools/assemble_episode.py:motion_checklist` measured single animated cards.
  It never looked at the cuts between shots, so a board could pass it with every cut
  dead — two still frames with narration over them.
- **New need:** the replan's whole rhythm is travel vs montage; a cut that carries no
  motion is the slideshow the film sounded like before the sound design existed. And
  the need is project-wide: every episode is cut the same way, so the gate has to read
  any episode's board — and any cut-list episode's cut — or it is a one-episode trick.
- **Now checks:** `motion_carry_findings` / `motion_carry_report` — one entry per
  internal cut and per beat opening, for any episode. A cut carries when:
  - the incoming shot travels (`to` — the camera moves the whole shot), or
  - the beat is a montage and the view changes (the change is the motion), or
  - the incoming held shot pushes or pulls for at least 2.5 s (a deliberate camera
    move, `camera_plan.drift_amount`), or
  - an action, a label or a cast act lands within 1 s after the cut, or
  - motion is already running at the cut: a cast member walking or hopping across its
    visible window, or an on-screen speaker mid-line (its mouth moves for the whole
    line, from `mouth_timing.json`).
  A beat opening carries when the beat starts travelling, is a montage, opens on a
  push/pull, or moves within its first 1.5 s. A single held shot is a dead beat unless
  the camera moves in it (push/pull) or the beat declares motion in it. A cast act
  counts only inside the actor's visible window (its `span`, its `shot`, else the first
  shot's bounds) — the builder shows an actor only there, so an act keyframed while
  the actor is hidden is motion nobody sees.
- **What deliberately does NOT count:** the house drift (≤0.6°/s, restarting at every
  shot — ambient breathing, not motion that carries a cut; counting it would make
  every held cut pass for free); a locked shot or a shot under 2.5 s (the builder does
  not move it at all); voiceover (a mouth line counts only when its speaker is on
  screen in that beat); blinks (the builder blinks every actor by default). The gate
  is honest because it can fail: a steady beat whose cuts land on nothing fails it,
  and a travel beat opening on a held view fails it.
- **Cut-list episodes:** `motion_carry_from_cut` reads a v6 episode off its resolved
  cut (`cutlist.beat_shots` for the shots, `beat_spans` for the lengths, overlays as
  arriving labels), inferring each beat's cut the way `workflow/storyboard.py:cut_of`
  infers it for a hand-cut board. The cut names beats differently from the storyboard
  (`v6-*` vs `beat-*`); board, word and mouth data are passed in keyed by the cut's
  beat names, mapped by their shared lines by the caller.
- **Limitations, stated not absorbed:** the gate reads the authored plan, not the
  builder's forced close-up rebuild (`build_beat_framed` / `apply_forced` can drop
  shots in a ~2.4 s window around an off-screen label — the rendered plan can differ
  from the board, and the forced plan exists only inside Blender). It also cannot see
  scene-internal continuous animation (a neural-network sweep, a model-layers pass):
  a beat whose scene animates without a declared action will read dead, and the fix
  is to declare the motion (add the action or label), not to waive the gate. A travel
  the gate counts as carrying can still land short at render time if it is faster
  than one frame width per 7 s (`camera_plan.govern_travel`) — a render-time check,
  not a gate change.
- **No longer checks:** nothing — the card checklist is untouched. Steady beats are
  not banned by the gate; they are absent from this replan because none of them could
  pass it without an action or label on every cut, and the picture does not need them.
- **Result on this episode:** 54 internal cuts, 0 dead; 19 beat openings, 0 dead.
- **Tests:** `python/test_replan.py::MotionCarryGate` (synthetic pass/fail boards plus
  the real episode) and `python/test_replan.py::ProjectWide` (the gate on every
  episode, and the cut-list path).

## Project-wide results (motion-carry, as the episodes stand)

| episode | board | cut | verdict |
|---|---|---|---|
| canada-ai-cyber | 19 beats, 54 cuts, 0 dead | — | passes |
| jensen-huang | 17 beats, 0 dead | — | passes |
| the-light-machine | 34 beats, 0 dead | — | passes |
| euv-machine | 35 beats, 19 dead | — | fails — held views, nothing landing after the cut |
| ask-chatgpt | 39 beats, 33 dead | — | fails — the rejected cut; close-up chains with no motion |
| semmelweis-pilot | 7 beats, 8 dead | 21 beats, 17 dead | fails — Vienna establishing sequences: still views under voiceover |

These are findings for those episodes' replans, not failures of this workstream: the
gate works the same way on all of them, and the two that pass are the ones built as
travels with explicit shots. The verdicts are pinned by
`python/test_replan.py::ProjectWide`.

### G-9. SFX cues: synth-only track → per-beat free-SFX cue sheet (added)

- **Was:** `tools/sound_design.py` synthesised every sound and knew the free libraries
  only as sources to try. No beat named the sound it needed.
- **New need:** the replan gives every beat a sound (a knock, a slide, a bell); the
  cue has to be planned, sourced free, and logged before it ships.
- **Now checks:** `sfx_cues_from_system` reads the per-beat `sfx` entries out of the
  video system into a cue sheet: one cue per beat, landing on the beat's first action
  or label (or its midpoint), each with a provenance record (uisfx CC0, catalogue URL,
  date). A cue from an unknown source, or without a licence, is refused instead of
  planned. No sound is downloaded by the module; the cue is the sourcing instruction.
- **No longer checks:** nothing — `plan_events` / `design_track` are untouched.
- **Result on this episode:** 19 cues, all uisfx CC0 with synthesised fallbacks.
- **Tests:** `python/test_sound_design.py::BeatSfxCues`.

### G-10. Text budget: enforced, and met by cutting (changed, stricter in effect)

- **Was:** the 2.0-labels-a-minute rule existed in `plan_storyboard.py:shape_problems`
  and the old board failed it (24 labels, 3.1/min).
- **New need:** the replan had to pass the rule it was written under.
- **Now checks:** the same rule, met: 14 labels in 7.8 min (1.8/min, budget 15.6).
  Pinned by `python/test_replan.py::ReplanShape::test_fourteen_labels_against_a_fifteen_point_six_budget`.
- **No longer checks:** nothing — the rule itself is unchanged; the board changed.

## Gates proposed, not implemented (this workstream does not own the code)

These are specified here so the owning workstream can implement them; they are not
claimed as done, and the checks that still fail are listed under them.

### P-1. Archive evidence: one rule → evidence vs place-establishing (implemented 2026-12-15)

- **The block:** `tools/plan_storyboard.py --check` reports `archive 'ottawa-2014'
  plays under u004, which never names ['Parliament Hill, Ottawa']`. The data is
  truthful — the photograph shows Parliament Hill, Ottawa — and the line under it is
  about the Canadian government announcing the intrusion. The shot establishes the
  place; it is not evidence of the intrusion (its own editorial notes say so).
- **The cause, twofold.** First, the rule makes no distinction: every archival record
  must play under a line that names the depicted thing. Second, the matcher cannot
  match Greek at all (`tools/plan_shots.py:_norm` strips everything but `[a-z0-9]`, so
  a Greek name matches any Greek line vacuously and an English name matches none).
- **Proposed replacement:** split the rule. *Evidence* clips keep the strict rule (the
  line must name the depicted thing). *Place-establishing* inserts (record carries
  `role: "place-establishing"`, as `ottawa-2014` now does) are judged instead on: the
  record names a specific place, the still carries a visible date label, and an
  editorial note says what it establishes. And `_norm` becomes Unicode-aware with
  inflection-tolerant matching, so the evidence rule can be honestly evaluated on
  Greek narration.
- **What it now checks / no longer checks:** implemented in `tools/plan_shots.py`
  (`record_problems`/`place_problems`, shared by `plan_storyboard.py:archive_evidence`)
  with the roles stated in `workflow/style.json` `archive.evidence.roles`. The gate checks
  the place, the date label and the note for establishing inserts; it no longer demands
  that the line under an establishing insert name the place. Establishing inserts are
  hint-placed only, never auto-placed. `_norm` is Unicode-aware with inflection-tolerant
  matching for long words. Pinned by `python/test_plan_shots.py`.

### P-2. Script measurement: English regexes → Greek-aware measurement (proposed)

- **The block:** `tools/qc_script.py` still errors on this episode for length (the
  house 600–900 s target, because `workflow/style.json` names no
  `episode_duration_target_key` for the episode's own `[450, 540]`), 0.0 turns/minute,
  the follow at 2 of 4 chapters, 0 real people, the reversal line with "no turn in
  it", and no gap in the first 20 s. All six are measurement artefacts of English
  regexes on Greek text, except the people one (P-3) and the length one (a contract key).
- **Proposed replacement:** merge Greek turn words (`αλλά`, `όμως`, `δεν`, `τελικά`,
  `αντίθετα`, …) and gap words into the measurement, count the Greek question mark
  (`;`) alongside `?`, and match `follow` inflection-tolerantly (the tool is followed
  in all four chapters as `εργαλείο`/`εργαλεία`). Then re-measure the 1.4 turns/minute
  threshold — calibrated on English reference films — against Greek narration before
  trusting it; a threshold that no Greek script can meet is a bug, not a standard.
  Set `episode_duration_target_key` to `"duration_target_seconds"` in `style.json` so
  an episode's authorised target is actually read.
- **Scope note:** `qc_script.py` is this workstream's file for novelty/stakes
  thresholds only, which is why this is proposed here and not implemented.

### P-3. People quota: two named people → accountability, not a quota (proposed)

- **The block:** the story gate requires two real people named in the narration. This
  episode names none — it is about a government system, an institution (the Cyber
  Centre) and unnamed officials. Meeting the gate would mean inventing a person.
- **Proposed replacement:** for an institution-driven episode, replace the people quota
  with an accountability check: the story names the accountable institution and the
  line that holds it to account (here: the Canadian government, u004; the Cyber
  Centre, u017). The check keeps its purpose — facts happen to someone — without
  demanding a person where the story has an institution.

### P-4. Montage generator: step 3 pool cycling (found, not fixed)

- **The block:** `workflow/storyboard.py:default_shots` cycles montage views with
  `pool[(i * 3) % len(pool)]`. When the pool length is divisible by 3, the montage
  never leaves the first view (for `pages`: every shot is `wide`). The replan works
  around it by writing beat 13's shots out explicitly; the generator still has the bug
  for the next planner that trusts it.

## Gates still failing after this replan (not waived)

| check | result | why it still fails |
|---|---|---|
| `plan_storyboard.py --check` | exit 0 (Greek, 19 beats) | archive evidence split implemented (P-1, 2026-12-15) |
| `qc_script.py` | exit 1, 6 errors | length key (P-2), turns 0.0 (P-2), follow 2/4 (P-2), people 0 (P-3), reversal turn (P-2), hook gap (P-2) |
| `qc_script.py` warnings | 7 warnings | 6 are the new per-beat novelty/stakes warnings (G-1); 1 is questions/minute (P-2) |

Everything else verified green: `video_system.py --check` (19 beats, 0 findings),
`qc_poster.py --strict` (7/7), motion-carry (54 cuts, 0 dead), and the unit tests listed
per gate above. The other episodes' motion-carry failures (see "Project-wide results")
are not listed here: they are findings for those episodes' replans, not gates this
replan failed.
