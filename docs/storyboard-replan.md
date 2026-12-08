# Storyboard replan — work/canada-ai-cyber (storyboard-replan-creative)

Deterministic replan, no model call. `--ask-api` was **not** run: no LLM API key exists
in the environment (verified: no `ANTHROPIC`/`OPENAI`/`GOOGLE`/`MISTRAL`/`OPENROUTER` key,
no `.env.local`), and no key was invented, fetched or hardcoded. The replan is drawn from
the video-system spec (`workflow/video_system_canada_ai_cyber.json`), the storyboard data,
the script and its claims — the same inputs `--ask-api` would have received, minus the
model. When a key exists, `tools/plan_storyboard.py --ask-api` can re-plan from the same
brief; this file is the record of what was decided without it.

## Scope: the whole project, this episode as the test case

This replan is one part of a whole-project rework of Storyloom, not an episode-only
exercise. The techniques and the gates below are framed project-wide — usable by any
episode — and canada-ai-cyber is the worked example that proves them. The evidence for
the project-wide claims is in the section "Whole-project findings" near the end: the
motion-carry gate was run on every episode with a storyboard (jensen-huang and
the-light-machine pass it; euv-machine, ask-chatgpt and the semmelweis-pilot fail it
with real dead cuts), the per-beat novelty gate was run on the pilot's cut beats, and
three of the bugs below were found by running the gates on other episodes, not on this
one. What stays episode-specific is marked as such; everything else is a project rule
that happens to have been tested first on canada-ai-cyber.

## What was wrong with the old board

The old `storyboard.json` was a list of scenes with labels, not a plan. Every beat used
the default cut (no beat declared one), so the film read as 19 identical travelling moves;
it carried 24 labels in 7.8 minutes of 3D (3.1 a minute, the contract allows 2.0); it had
no explicit shots, no actions, no cast — nothing for the camera, the sound or a character
to do. The video system existed beside it instead of driving it: the per-beat cuts lived
only in `workflow/video_system_canada_ai_cyber.json`, which the planner never reads, so
`plan_storyboard.py --check` failed on the board (too much text, no montage beat) while
`video_system.py --check` passed on the system. Two files disagreeing, both green in
isolation. The replan makes them one plan: every beat declares its cut in both files, and
they agree (checked by `python/test_replan.py`).

## The creative direction

The film is a machine the viewer walks through, and the machine keeps answering the wrong
question until the end. Four decisions carry that, all of them structural rather than
decorative — the user asked for out-of-the-box, not for a safer version of the same film:

1. **The chain, and the chain run backwards.** Beats 06–07 build the attack as a chain
   of tasks (flow-diagram, then the layer stack it stands on). Beat 15 answers with the
   response chain — the same flow-diagram scene, travelled last-to-first. The same machine
   run in reverse: isolate, keep the logs, patch, restore. A viewer who watched the
   attack chain recognises the response chain without being told.
2. **The doors.** Beat 11 introduces the film's central image — many doors, one broken
   lock each — and beat 19 closes on it. The metaphor is introduced in the middle, not
   saved for the end, so the closing line lands on an image the viewer already owns.
   The guide (the explorer sprite) stands among the doors in beat 11 and waits, worried,
   beside them in beat 19.
3. **The number returns.** Beat 01 opens on the document and the number 125.000; beat 18
   returns to the same sheet, the same number, a different mark — the public record still
   cannot say which step the AI did. A bookend, not a recap.
4. **The reversal smashes the rhythm.** Beats 01–05 are slow (one montage hook, then
   travel). Beat 06 — the reversal, where the narration breaks the guess that an AI
   hacked a country alone — is a montage: each "Δεν είπε" is a cut. Beats 09 and 13 are
   the other two montages: the Cyber Centre warning, and the blank pages where a
   technical report should be. Montage is punctuation here, not pace: 4 montage beats,
   15 travel beats, 0 steady beats. Steady is gone entirely — a steady beat's 4.5 s cuts
   carry no motion, and the new motion-carry gate (below) would call them dead cuts.

The cast is one figure, the explorer, in three beats (06, 11, 19): pointing at the chain,
pointing at the doors, waiting at the doors. He is the guide the brief asks for, doing
something in every appearance, never standing beside a diagram.

## The numbers

| | old board | replanned board |
|---|---|---|
| beats | 19 | 19 (same IDs, same order) |
| cuts declared | 0 | 19 (4 montage, 15 travel, 0 steady) |
| labels | 24 (3.1/min, over the 2.0 budget) | 14 (1.8/min, budget 15.6) |
| explicit shots | 0 | 73 |
| actions | 0 | 15 (6 tied to a spoken word) |
| cast entries | 0 | 3 (explorer, beats 06/11/19) |
| word-tied labels | 0 | 4 |
| scenes used | 9 | 9 (same vocabulary, restructured) |

Every label is tied to its word with `word:` where the word timing allows it (4 labels,
6 actions); the two exceptions are documented, not hidden: beat 04's "Επηρεάστηκαν" is
timed, not word-tied, because the guillemets around the word in `word_timing.json`
defeat `word:` lookup (bug B-7 below), and beat 09's label is timed because the narration
never says the word "κενά" — it says "αδυναμιών".

## Per-beat changes

- **beat-01** (29 s, document, montage): was 3 labels, no cut. Now the hook: 15 shots
  (4 s establishing wide, then the 1.4–2.6 s montage rhythm), 2 labels — the number on
  `word:έγγραφα`, the film's question on `word:εργαλείο` — and the mark action on
  `word:επηρέασε`. Dropped "4.600 άτομα": the narrator says the second number, the
  document carries only the first.
- **beat-02** (11 s, flow-diagram, travel): was 0 labels, no cut. Now an explicit
  two-shot travel wide→first→last through the three nodes, run action at 0.3. No labels:
  the nodes are the words.
- **beat-03** (31 s, timeline, travel): was 0 labels. Now wide→start→end, run action on
  `word:NEXCOL` — the name that turns suspicion into a breach.
- **beat-04** (25 s, document, travel): was 3 labels. Now 1 label ("Επηρεάστηκαν",
  timed at 0.1) and one slow push-in wide→mark. The whole beat is one word.
- **beat-05** (26 s, statement, travel): was 1 label. Now no text at all: the
  road-closure analogy is spoken, the field only breathes. The cut before it is the last
  fast one for a while.
- **beat-06** (32 s, flow-diagram, montage): was 0 labels. Now the reversal montage —
  17 shots, one cut per denial — the run action at 0.55 as the chain starts, and the
  explorer pointing on `word:αλυσίδα`. He is visible only because his cast entry carries
  `"span": [0.45, 0.7]` (14.4–22.4 s): without a span or a shot the builder shows an
  actor only during shot 0's bounds, and the point at ~17.6 s would have been keyframed
  while he was hidden (see "Whole-project findings").
- **beat-07** (29 s, layer-stack, travel): was 0 labels. Now one unbroken 29 s descent
  wide→top as the slabs drop bottom-first, stack action at 0.2, "Σύνοψη" highlighted —
  the step a model actually does.
- **beat-08** (26 s, scale-compare, travel): was 1 label. Now no label: the picture is
  the thesis (one cube against a hundred) and the fill lands on `word:κλίμακα`.
- **beat-09** (28 s, server-racks, montage): was 2 labels. Now 1 label ("Γνωστά κενά")
  and the second montage — quick cuts down the rack hall, drawer opening as "γνωστά κενά"
  arrives.
- **beat-10** (17 s, document, travel): was 2 labels. Now 1 ("Δεν αποδεικνύει
  ευπάθεια"), mark action on `word:αποδεικνύει`. Dropped "Δοκιμές": a title the narration
  does not need on screen.
- **beat-11** (27 s, scale-compare, travel): was 1 label. Kept the label ("Πολλές
  πόρτες"), fill on `word:πόρτες`, explorer pointing among the doors. This is where the
  film's image is introduced.
- **beat-12** (28 s, neural-network, travel): was 3 labels. Now 2:
  "Ασυνήθιστη κίνηση", "Ψευδείς συναγερμοί". Dropped "Καταγραφή δικτύου".
  Narrator names the log; picture does not need to. Travel goes wide→input→output,
  into the layers and out the analyst's screen.
- **beat-13** (17 s, pages, montage): was 1 label. Kept it ("Χωρίς τεχνική έκθεση") and
  made the beat the third montage: 8 shots over blank pages. The cuts say there is
  nothing here to quote. The shots are written out explicitly because the house montage
  generator never leaves "wide" on a 3-view pool (bug B-6).
- **beat-14** (29 s, server-racks, travel): was 2 labels. Now 1 ("Απόσυρση υπηρεσιών"),
  drawer opening at 0.6, one slow move. Same racks as beat 09, opposite rhythm:
  exposure is measured by what gets pulled.
- **beat-15** (28 s, flow-diagram, travel): was 0 labels. Now the reversed chain
  (wide→last→first), run at 0.3 — the response, the attack machine run backwards.
- **beat-16** (17 s, layer-stack, travel): was 0 labels. Now one descent wide→top,
  stack at 0.3, "Ενημερώσεις" highlighted — the unglamorous step that closes beat 09's
  known gaps.
- **beat-17** (23 s, server-racks, travel): was 2 labels. Now 1 ("Τμηματοποίηση"), 5
  racks instead of 3 — the network is bigger because it is divided — drawer at 0.5 for
  the isolation. Dropped "Απομόνωση": that word belongs to beat 15.
- **beat-18** (31 s, document, travel): was 2 labels. Kept both; second label now
  carries the point:
  "125.000 έγγραφα" (`word:έγγραφα`), "Δημόσιο υλικό ελλιπές" — timed 0.8.
  Mark lands there. The bookend.
- **beat-19** (15 s, statement, travel): was 1 label. Kept it ("Περισσότερες πόρτες",
  on `word:πόρτες`), mood warm, explorer worried beside the doors at 0.2. The last text
  in the film.

## The video system now drives the board

`workflow/video_system_canada_ai_cyber.json` per-beat entries now carry four things each:
the cut (agreeing with the storyboard, checked), the one accent colour that leads the
beat (danger 5, cool 8, warm 4, accent gold 2 — one accent per shot, per the system rule),
a note stating the beat's job, and a free SFX cue (`uisfx`, CC0, with a synthesised
fallback). `tools/sound_design.py:sfx_cues_from_system` reads those cues into a cue sheet:
19 cues, each landing on the beat's first action or label (or its midpoint), each with a
provenance record. No sound file is downloaded or named as if it were already taken — the
cue names the search term ("knock", "paper", "slide", "impact"), and the exact file is
logged when it is taken, the way the repo already ingests assets.

The spec was regenerated deterministically:
`tools/video_system.py --episode work/canada-ai-cyber --system
workflow/video_system_canada_ai_cyber.json --out work/canada-ai-cyber/video-system-spec.json`
(19 beats, 0 findings). The brief was regenerated too
(`tools/plan_storyboard.py --episode work/canada-ai-cyber --brief`): the old brief was
stale in seven beat durations, pointed at a Windows path, and predated the `cut` field.

Two builder facts, read out of the shared code the board depends on, changed how the
shots are written — they are project rules, not episode taste:

- **Travelling shots glide; they do not drift.** `tools/blender/storyboard_beats.py:
  view_to_shot` validates `move` on every shot but ignores it on a travelling shot
  (a shot with `to`); what a travel consumes is `glide`, and `glide: "log"` gives the
  logarithmic radius easing (31 keys) "so the end does not rush"
  (`tools/blender/models/look.py:456`). The old board's travelling shots carried
  `"move": "drift"` — a silent no-op. Every travelling shot in the replan carries
  `"glide": "log"` and no `move` (19 shots, pinned by
  `python/test_replan.py::ReplanShape::test_travelling_shots_glide_log_and_carry_no_move`).
  A montage opening wide (4.0 s) gets its drift from the builder's default
  (`drift_amount` with `move=None` → drift, ≤0.6°/s capped 4°) — no key needed.
- **An actor is only on screen during its shot or span.** `place_actor`
  (`tools/blender/storyboard_beats.py:536`) shows a cast actor without `shot` or
  `span` only during shot 0's bounds. Beats 11 and 19 are single-shot travels, so the
  explorer is visible for the whole beat there; beat 06 is a 17-shot montage, so his
  entry carries `"span": [0.45, 0.7]`. The motion-carry gate enforces the same rule:
  an act outside the actor's visible window does not count as motion (G-8 in
  `docs/qc-gates-replan.md`).

## Poster direction

`work/canada-ai-cyber/poster.json`: dark mat, the document, the number **125.000** as the
one large focal element (no face — this film has no people on screen), two words
("125.000", "έγγραφα"), three colours (mat, ink, danger), thick outlines, A/B test
planned, honest (it promises the breach and the number, nothing about what the AI did).
It passes the redesigned poster checklist 7/7 under `--strict`. The direction, not the
render: the poster is art-directed here, built when the episode is finished. The A/B
variant to test against it: the same document in cool blue ("cool" accent) with the word
"Επηρεάστηκαν" — the number against the word.

## Stale data fixed in the episode

- **`script/story.json` (created).** The script gate requires it and it did not exist,
  so `qc_script.py` errored before it could judge the story at all. It now declares:
  question `u002` (the real question, opened ~12 s in), payoff `u034` (the closing
  reframe), follow `εργαλείο` (the tool — the thing the viewer follows), guess `u002`
  (the "AI hacked a country alone" reading, stated to be denied), reversal `u011` ("Δεν
  είπε ότι ένα μοντέλο πήρε μόνο του την απόφαση να επιτεθεί"), hook `contradiction`
  with the first shot's image, and `people: []` — deliberately empty, see B-4. This
  fixes the "no story.json" error; the remaining script-gate errors are documented
  bugs, not missing data (B-1, B-2, B-3, B-4).
- **`archive.json`: `depicts` added.** The ottawa-2014 record named no depicted thing,
  so the archive-evidence check failed. It now says what the photograph shows:
  `["Parliament Hill, Ottawa"]`, with `role: "place-establishing"` — the shot
  establishes where the government sits; it is not evidence of the intrusion, per the
  record's own editorial notes. Note: `plan_storyboard.py --check` still reports this
  record, because the line under it (u004) never names Ottawa and the matcher cannot
  match Greek at all (B-5). The data is now truthful; the gate needs the redesign in
  `docs/qc-gates-replan.md`.
- **`qc/script-qc.json` (regenerated).** The copy on disk predated the story and
  novelty checks entirely (it reported 0 findings with stats from an older gate). It
  now reflects the current gate: 6 errors (all documented below) and 7 warnings, of
  which 6 are the new per-beat novelty/stakes warnings.

## Bugs found and fixed, with file:line

- **B-6 — `workflow/storyboard.py:default_shots` (montage pool step).** The montage
  generator cycles views with `pool[(i * 3) % len(pool)]`. When the pool length is
  divisible by 3, the step never leaves the first view: for `pages` the pool is
  `[wide, close, at:front]` (length 3) and every montage shot is `wide`. A montage
  that never changes view is a slideshow. Fixed in the replan by writing beat 13's
  shots out explicitly, cycling `pool[i % 3]`; the generator itself is not this
  workstream's file, so the fix there is recorded for the owning workstream
  (`docs/qc-gates-replan.md`, "found, not fixed").
- **B-7 — `workflow/storyboard.py:when` (guillemet stripping).** `word:` lookup strips
  `.,;:!?"'` from the timed word but not `«»`, so `word:επηρεάστηκαν` never matches the
  timed word `«επηρεάστηκαν»` in beat 04. Worked around in the replan (timed label and
  action); the stripping set is recorded for the owning workstream.
- **B-8 — `tools/sound_design.py:_cue_at` (unresolvable `word:` crashed).** Found while
  writing the cue sheet: a `word:` action with no timing resolved to `None` and
  `None / seconds` raised `TypeError`. Fixed: an unresolvable word falls through to the
  next anchor (label, then midpoint) instead of crashing. Covered by
  `python/test_sound_design.py::BeatSfxCues`.
- **B-9 — `tools/qc_frame_diff.py:compare` (mean-only verdict).** The verdict used only
  the frame's mean difference, so one badly wrong region hid inside eight good ones — a
  wrong label in the middle of the frame passed because the background matched. Fixed:
  the verdict now also fails when any single region exceeds `REGION_THRESHOLD` (0.15).
  Covered by `python/test_qc_frame_diff.py::RegionGate`.
- **B-10 — `tools/assemble_episode.py:motion_checklist` (no beat-level carry check).**
  The motion lint measured single cards, never the cuts between shots: a board could
  pass it with every cut dead. Fixed by adding `motion_carry_findings` /
  `motion_carry_report` (every internal cut and every beat opening must carry motion)
  and the replan passes it with 54 cuts, 0 dead. Covered by
  `python/test_replan.py::MotionCarryGate`. The gate was then hardened against the
  whole project (B-11–B-14 below); the current definition is in G-8 of
  `docs/qc-gates-replan.md`.

## Bugs found project-wide and fixed (my files, found by running the gates on other episodes)

- **B-11 — `tools/assemble_episode.py:motion_carry_findings` (single held shot ignored
  declared motion).** The single-held-shot branch reported the beat dead without
  looking at its actions or labels: euv-machine's `b02-again` — one held shot, with a
  flatten and an ignite action in its first 0.12 s — read as a still. Fixed: a held
  shot is alive when the camera moves in it (a push or pull) or the beat declares
  motion in it. euv-machine went from 34 dead cuts to 19 on this fix alone.
- **B-12 — `tools/assemble_episode.py:motion_carry_findings` (held-shot `move` ignored).**
  The gate treated every incoming held shot as still, but the builder moves held shots
  by `camera_plan.drift_amount`: a push or pull of ≥2.5 s is a deliberate, visible
  camera move, while the house drift (≤0.6°/s, restarting at every shot) is ambient
  breathing and a locked or sub-2.5 s shot does not move at all. Fixed with
  `_shot_moves`: travels always move; a held shot moves only on a push or pull of
  ≥2.5 s. The drift deliberately does *not* count — counting it would make every held
  cut pass for free and the gate would stop measuring anything. The semmelweis-pilot's
  storyboard verdict went from 11 dead to 8 on this fix (its push-ins at beat-04
  12.6 s and beat-06 4.9/9.4 s now carry; its locked shots still fail, honestly).
- **B-13 — `tools/assemble_episode.py:_motion_at` (acted motion invisible to the gate).**
  The gate counted cast acts as moments wherever they were keyframed, and could not
  see motion that runs rather than lands. Two failures: an act keyframed while its
  actor was hidden counted as motion (the beat-06 explorer bug, had the span not been
  added), and a talking, walking or hopping actor — motion for the whole line or the
  whole visible window — counted for nothing, so the semmelweis-pilot (a drama: the
  narrator is an on-screen character who talks) failed 26 cuts it should not have.
  Fixed: `_cast_window` (span, shot, else first shot) filters acts, and `_motion_at`
  now also takes intervals — a walk or hop across the actor's visible window, and an
  on-screen speaker's mouth line (`mouth_timing.json`, filtered to speakers actually
  on screen in that beat). Voiceover does not count; blinks do not count (the builder
  blinks every actor by default). ask-chatgpt went from 54 dead to 33 on the
  walk/hop intervals; the pilot from 26 to 11 on speaking intervals (then to 8 with
  B-12).
- **B-14 — the gates read the storyboard for cut-list episodes (stale data).** Both
  `motion_carry_findings` and `qc_script.py:beat_texts` read `storyboard.json` /
  `shots.json` only. For a v6 cut-list episode (semmelweis-pilot) those files are
  legacy data naming beats the cut no longer uses — the gate judged a film that no
  longer exists. Fixed: `motion_carry_from_cut` reads the resolved cut
  (`cutlist.beat_shots` for shots, `beat_spans` for lengths, overlays as arriving
  labels, the cut kind inferred the way `workflow/storyboard.py:cut_of` infers it),
  and `beat_texts` now prefers the cut's `beat_spans` (published `cut.resolved.json`,
  else live-resolved `cut.json`) with a soft fallback to `shots.json` when the cut
  fails to resolve. The pilot's per-beat novelty now runs on its 21 cut beats
  (17/21 novelty, 15/21 stakes, 10 warnings) instead of 7 legacy beats, and its
  motion-carry verdict from the cut is 17 dead (with mouths/cast mapped by shared
  lines). The mapping between cut beat names (`v6-*`) and storyboard beat names
  (`beat-*`) lives with the caller — the gate takes board/words/mouths keyed by the
  cut's beat names.

## Whole-project findings (the gate results on every episode, as they stand)

| episode | motion-carry (storyboard) | motion-carry (cut) | per-beat novelty |
|---|---|---|---|
| canada-ai-cyber | 19 beats, 54 cuts, 0 dead — passes | — (no cut) | 15/19 novelty, 17/19 stakes |
| jensen-huang | 17 beats, 0 dead — passes | — | not run |
| the-light-machine | 34 beats, 0 dead — passes | — | not run |
| euv-machine | 35 beats, 19 dead — fails | — | not run |
| ask-chatgpt | 39 beats, 33 dead — fails | — | not run |
| semmelweis-pilot | 7 beats, 8 dead — fails | 21 beats, 17 dead — fails | 17/21 novelty, 15/21 stakes |

The pattern is not noise: the two episodes that pass are the ones built as travels
with explicit shots; the failures are held views with nothing landing after the cut
(euv-machine's formula and gap beats, ask-chatgpt's close-up chains, the pilot's Vienna
establishing sequences — a series of still views of the city under voiceover, which is
a real finding for that episode's replan, not a gate artefact). The ask-chatgpt
verdict is consistent with what is already known about it: it is the cut the owner
rejected. These verdicts are pinned by `python/test_replan.py::ProjectWide` so a
replan of any of those episodes shows up here as a changed verdict.

Two more project-wide facts from reading the shared code the gates depend on:

- **`build_beat_framed` / `apply_forced` (builder, not my file).** A label whose anchor
  is off-screen forces a close-up rebuild (up to 3 attempts) that drops shots in a
  ~2.4 s window around the label — the rendered plan can differ from the authored
  board the motion-carry gate checks. The gate checks the authored plan; the forced
  plan exists only inside Blender. Recorded as a limitation of G-8.
- **`camera_plan.govern_travel`.** Travels faster than one frame width per 7 s land
  short with a CAMERA print at render time. A travel the gate counts as carrying can
  still land short — a render-time check for the wiring workstream, not a gate change.

## Bugs found, not fixed (outside this workstream's files)

- **B-1 — `workflow/style.json` (`script.episode_duration_target_key` is `null`).**
  `episode.json` authorises `[450, 540]` s under `duration_target_seconds`, but the
  contract names no key, so `tools/qc_script.py:episode_target` ignores it and the gate
  demands 600–900 s — about 294 words the recorded narration does not have. The
  episode's own target matches the recording (475 s estimated, 469.8 s of VO). Fix: set
  `episode_duration_target_key` to `"duration_target_seconds"` in `style.json`.
- **B-2 — `tools/qc_script.py:story_shape` / `check_turn` / `check_hook` (English-only
  measurement on Greek text).** Turn words, gap words and the reversal turn-word check
  are English regexes; the Greek narration scores 0.0 turns/minute, 0.0 questions a
  minute (the script asks its questions with `;`, the Greek question mark, and with
  "Τότε τι…" — no `?` anywhere), and the reversal line `u011` ("Δεν είπε…") can never
  contain an English turn word. `qc_script.py` is this workstream's file for
  novelty/stakes thresholds only, so the measurement fix is recorded, not made:
  merge Greek turn words (`αλλά`, `όμως`, `δεν`, `τελικά`, `αντίθετα`, …), Greek gap
  words and the `;` question mark into the measurement, and re-measure the 1.4/min
  threshold (calibrated on English reference films) against Greek narration before
  trusting it.
- **B-3 — `tools/qc_script.py:check_story` (`follow` matching).** The follow check is
  an exact word-boundary match, so `follow: "εργαλείο"` scores 2 of 4 chapters: the
  tool appears as `εργαλεία` (plural) in chapters 3 and 4, and Greek inflection
  defeats the match. The tool is followed in all four chapters in meaning; the gate
  measures two. Same fix class as B-2 (stem/inflection-aware matching for Greek).
- **B-4 — `tools/qc_script.py:check_story` (`people_min: 2`).** The gate requires two
  real people named in the narration. This episode names none: it is about a government
  system, an institution (the Cyber Centre) and unnamed officials. Meeting the gate
  would mean inventing a person, which documentary truth forbids — so `story.json`
  carries `people: []` honestly and the gate errors. The redesign is in
  `docs/qc-gates-replan.md` (an institution-driven episode needs an accountability
  gate, not a people quota).
- **B-5 — `tools/plan_shots.py:_norm` (ASCII-only normalisation).** `_norm` strips
  everything but `[a-z0-9]`, so a Greek depicts name normalises to blank and matches
  any Greek line vacuously, while an English name can never match a Greek line. The
  archive-evidence gate is therefore unpassable honestly for Greek narration (see the
  `ottawa-2014` note above) and passable vacuously with a Greek name. Fix: Unicode-aware
  normalisation plus inflection-tolerant matching, in `plan_shots.py`.

## What was deliberately NOT done

- **No `--ask-api` run, no key.** See the top of this file. The replan is deterministic
  and this file is the audit trail.
- **No Blender, no `make_episode.py`, no render.** The wiring workstream owns the
  render path; this replan is data and gates only. Nothing here was rendered or
  re-rendered.
- **No push, no merge.** The work sits on `storyboard-replan-creative` in the worktree.
- **No narration rewritten.** The per-beat novelty/stakes warnings name four beats the
  words do not carry (07, 08, 17, 19); the VO is already recorded, so the replan
  answers those beats in the picture instead of rewriting lines. Rewriting narration
  would mean re-recording.
- **No `shots.json` change.** The utterance→beat map is unchanged; shot IDs are stable.
  The replan changes what each beat shows, not which lines belong to it.
- **No `tools/blender/*`, `tools/video_system.py`, `tools/plan_storyboard.py`,
  `tools/rollout_render.py` edits.** The wiring workstream owns those.
- **No paid tools, no keys, no downloads.** Every SFX cue is uisfx CC0 with a
  synthesised fallback; nothing was downloaded.
- **No gate deleted to make a check pass.** The gates that still fail (`qc_script`
  length/turns/people/reversal/gap, `plan_storyboard` archive evidence) fail for
  documented reasons in B-1–B-5, with the replacement specified in
  `docs/qc-gates-replan.md` — not waived, not silenced.
