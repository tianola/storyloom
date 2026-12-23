# Storyloom v13 — technical map (read-only audit of v12)

Audit date: 2026-12-21. PC repo `F:\AI-PROJECTS\longform-explainer`, branch
`v12-character-signal`, HEAD `ec030a241eff27db5d4b8e405b6a4433bfc09c88`.
No PC file was changed by this audit. The working tree already had unrelated
modified/untracked files; `work/shorts-v12` itself is tracked, while
`work/wifi-sensing-v12` outputs are untracked.

## 0. The minimal-change rule

To protect animation/signal/visuals, v13 should be a **copy** of
`work/shorts-v12` into a new `work/shorts-v13`, with a new output directory
`work/wifi-sensing-v13` and a new frame directory (e.g. `G:\storyloom-v13\frames`).
Do not edit v12 in place and do not reuse the v12 frame directory: the Blender
renderer skips any existing `f_*.png` larger than 10,000 bytes
(`blender_scene_v12.py:1794-1795`), so reused frames would silently keep the old
timing/labels.

Keep these invariants if at all possible:

- **27 script lines** (voice asserts exactly 27; beats/visuals/QC are line-numbered).
- **23 shots** `V7-01`…`V7-23`, same subjects/kinds/transitions/causes.
- **Same anchor keys and same anchor tokens, including punctuation and case**
  (see §3). Anchor lookup is exact `(line, word)`; a changed comma breaks it.
- Same semantic beat per line, so `LINE_VISUALS`, architecture, HUD stages,
  sound cues and 3D labels stay truthful without touching Blender.
- Same walk/stand geography and fixed walk durations (see §4).

Under those invariants, a script/voice change only requires: script text,
voice synthesis, regenerated marks/timing/manifests, regenerated audio/ASS,
full re-render (because every anchor time moves), and QC. Blender scene code,
`v7_core` signal/gait/acting poses, `gates_v7.py` and `sound_v7.py` logic stay
untouched except for the hardcoded acting-key times in §6 and version strings.

## 1. Current v12 state (verified)

- Script: `work/shorts-v12/script/script-en.txt`, 27 lines, 237 words.
- Voice: Kokoro `am_michael`, speed 1.00, no DSP, paragraph groups,
  trim-keep 80 ms, peak −1.5 dB. Duration 114.35 s, 124.45 wpm.
- Video: 115.2 s = voice 114.35 + `TAIL_S` 0.85; 1080×1920, 30 fps,
  3,456 frames. `G:\storyloom-v12\frames` currently holds 3,456 PNGs.
- `work/wifi-sensing-v12/voice-en.wav` and `word_marks-en.json` are byte-identical
  to the v11 copies (sha256 prefixes `15ad16f4649fa916`, `f7b8c68d3776904a`):
  v12 copied the v11 voice unchanged, as its README says.
- `work/wifi-sensing-v12/qc-v12.json`: `pass: true`, all 30 QC gates pass.
- `pre-render-gates.json`: passed with 8 recorded waivers (natural-pace
  absolute-second/wpm thresholds; see §8).

### Trap: `voice_v12.py` writes to v11

`work/shorts-v12/voice_v12.py` is really the v11 voice script:
`OUT = REPO / "work/wifi-sensing-v11"` (line 36), docstring and final print say
v11. Running it as-is would **overwrite the v11 voice/marks/report**, and
`make_v12.py` would still read the old copies from `work/wifi-sensing-v12`
(`OUT` line 41, `load_marks()` lines 58-59). For v13, the copied voice script
must point `OUT` at `work/wifi-sensing-v13` before any synthesis.

## 2. Data flow (one clock)

```text
script/script-en.txt
  -> voice_synth.script_lines() + tts_line() respellings
  -> voice_v12.synth_groups()  (Kokoro duration-tensor word marks)
  -> work/wifi-sensing-v1X/{voice-en.wav, word_marks-en.json,
                            voice-meta.json, voice-report.json}
  -> make_v12.build_timing()   (anchors from marks + beats.SHOTS offsets)
  -> work/shorts-v1X/timing.json        <-- single timing source
  -> v7_core.py reads timing.json at import (FPS/DUR/ANCHORS/SHOTS/WALK/STAND)
  -> blender_scene_v12.py  W = core.ANCHORS, SHOT_T = core.SHOT_START
  -> make_v12.pre_render_gate() writes storyboard.json, scene_spec.json,
       beat-sheet.json, alignment-manifest.json, motivation-manifest.json,
       sound-plan.json, OUT/pre-render-gates.json
  -> make_v12.build_audio()  sound_v7.mix_v7(voice, anchors, shot starts)
       -> OUT/mix-en.wav, mix-report.json
  -> render chunks (Blender) -> frames f_0001.png ...
  -> make_v12.encode()  ASS captions+HUD burned over frames + mix
       -> OUT/wifi-sensing-v1X-en.mp4, preview 720x1280, contact, side-by-side
  -> make_v12.qc() -> OUT/qc-v1X.json
```

Generated files that must **never be hand-edited** for v13 (regenerate instead):
`timing.json`, `storyboard.json`, `scene_spec.json`, `beat-sheet.json`,
`alignment-manifest.json`, `motivation-manifest.json`, `sound-plan.json`,
`subs_wordhighlight_v12.ass`, all of `work/wifi-sensing-v12/*`.
Note `storyboard.json`/`scene_spec.json` in the repo are outputs of
`pre_render_gate()` (`make_v12.py:699-725`), not inputs. The only declarative
inputs are `script/script-en.txt`, `beats_v12.py`, `voice_v12.py` (+
`voice_synth.py` respellings), and the hardcoded story data inside
`make_v12.py` (`beat_sheet`, `architecture`, `motivation_manifest`,
`hud_dialogues`).

## 3. Script -> voice -> word marks

### Script

`voice_synth.script_lines()` reads non-empty lines of
`work/shorts-v12/script/script-en.txt`. Line numbers are load-bearing
everywhere (anchors, visuals, captions, ASR cues).

### Voice synthesis (`voice_v12.py`, copied for v13)

- `VOICE = "am_michael"`, `SPEED = 1.0`, `TRIM_KEEP_MS = 80`, `PEAK_DB = -1.5`.
- `GROUPS` (lines 44-52): 7 paragraph groups
  `[1-3] 620ms, [4-6] 520ms, [7-10] 680ms, [11-14] 560ms, [15-18] 600ms,
  [19-22] 560ms, [23-27] 0`. Pauses are structural (turn of thought); inside a
  group, punctuation pauses come from Kokoro. If line meanings change, group
  boundaries/pauses are the voice-direction knob — change them here only.
- `assert len(lines) == 27` (line 60). A different line count requires editing
  this assert, `GROUPS`, `beats_v12.ANCHOR_WORDS` line numbers,
  `LINE_VISUALS`, and `make_v12.beat_sheet` line ranges — avoid if possible.
- Local model only: `models/kokoro/kokoro-v1.0.onnx` + `voices-v1.0.bin`
  via `tools/word_marks.py` (`timed_engine`, `spoken_line`, `word_marks`).
- Respelling for TTS lives in `voice_synth.RESPELL` (lines 29-31):
  `IEEE -> "I triple E"`, `802.11bf -> "eight oh two dot eleven B F"`,
  `P1 -> "P one"`. Token spans map respelled tokens back to script tokens, so
  marks/captions keep the script spelling. Any new acronym/number that Kokoro
  would misread needs a `RESPELL` entry; do not respell in the script itself
  (captions must equal script).
- Marks: one per script token, `{word, line, start_s, end_s}`, exact
  duration-tensor times, group-trim shift applied. Current: 237 marks,
  first `Your` 0.091 s, last `switch?` ends 114.35 s.
- `sanity()` gates: marks tokens == script tokens, monotonic starts,
  max word gap ≤ 1.2 s, peak ≤ 0.99, wpm 115-170. Sanity only, explicitly
  not naturalness.
- ASR intelligibility in `main()`: `storyloom.asr_gate.run_gate` with
  per-line cue windows clamped at neighbour midpoints.
- Outputs (to the corrected v13 `OUT`): `voice-en.wav`, `word_marks-en.json`
  (`voice`, `speed`, `wpm`, `sample_rate` 24000, `duration_s`, `marks`,
  `lines`), `voice-meta.json`, `voice-report.json` (`dsp: "none"` is checked
  by QC gate `voice_no_dsp`; sanity block checked by `voice_sanity`).

Voice-only change (same script): touch only the copied voice script
(`OUT`, and `VOICE`/`SPEED`/`GROUPS` if directed) and re-run; script, beats,
labels, HUD text all stay. Everything downstream still regenerates because
anchor times move.

## 4. Timing: anchors, shots, walk/stand (`make_v12.build_timing`, lines 79-124)

- `anchors_from_marks()` (66-76): for each `beats.ANCHOR_WORDS[key] =
  (line, word)`, take the **first** mark with that exact line+token and use
  its `start_s`. Missing token = hard `SystemExit`. There are 50 anchors:
  `router, camera, moving, home, p1_plant, p1_payoff, body, bounces, walls,
  furniture, floors, people, measures, csi, walk, changes, breathing, alerts,
  disrupted, devices, further, but_researchers, mit, skeleton, wall, custom,
  thousand, cmu, twentyfour, transmitters, receivers, lab, training,
  placement, access, september, standard, ieee, amendment, request, feedback,
  presence, wellness, security, occupancy, routines, sensor, fingerprint,
  controls, enabled, check`.
  Exact tokens include punctuation, e.g. `camera,`, `moving.`, `home:`,
  `CSI.`, `Walk`, `twenty-four`, `occupancy-aware`, `switch?`, and
  `enabled -> (27, "switch?")`, `check -> (27, "who")`,
  `amendment -> (22, "sensing.")`, `cmu -> (15, "Carnegie")`.
  **If the script changes any of these tokens or their line, update
  `beats_v12.ANCHOR_WORDS` in the same edit** — and check every consumer of
  that anchor key (§6, §7).
- Duration: `duration_s = voice duration + TAIL_S (0.85)`, rounded to ms.
  Frame count = `int(duration_s * 30)`; encode/QC require that many frames.
- Shot starts: `beats.SHOTS` rows are
  `(id, subject, kind, naming word, transition, start anchor, start offset s,
  cause, cue target, salient, camera, lighting, world_change)`.
  Start = anchor time + fixed negative offset (camera arrives before the
  naming word; offsets range −0.05…−4.35 s, e.g. V7-22 `sensor −4.35`,
  V7-10 `alerts −2.73`, V7-07 `csi −2.05`, V7-23 `enabled −2.35`).
  End = next shot start (last = duration). If the new voice compresses the
  gap before an anchor below its offset, shots can invert/overlap —
  `gates_v7.validate_storyboard` fails on gap/overlap; fix by adjusting that
  shot's offset in `beats_v12.SHOTS`, not by editing `timing.json`.
- Walk segments are anchor-relative with **fixed durations and geography**:
  `walk_hook` moving +0.76 s to x=2.11 dir −1; `walk_body` body +1.293 s to
  1.20; `walk_room` walk +1.837 s to −0.35 dir +1; `walk_mit`
  but_researchers +1.614 s to −1.55; `walk_wall` skeleton−0.35 … skeleton+1.35
  to 0.38. Gate A1 checks distance = root speed × time and foot slide
  ≤ 0.008 m, so do not change durations/distances casually; they are tuned to
  the gait (`v7_core` ROOT_SPEED ≈1.20 m/s, cadence, stance fraction).
- Stand spans are derived from walk ends + shot starts V7-15/V7-18 + duration,
  with fixed x/yaw per span. No manual edit needed if anchors move.
- `timing.json` also carries `voice_duration_s`, `voice_speed`, `wpm` copied
  from the marks file; QC `narration_wpm_sanity` requires 115-170.

`v7_core.py` loads `timing.json` at import (lines 17-29) and exposes
`FPS/DUR/ANCHORS/SHOTS/SHOT_START/WALK_SEGMENTS/STAND_SPANS`. Blender, gates
and probes all read through it. Consequence: **regenerate timing before any
Blender/gate run**, and restart processes after regenerating (import-time read).

## 5. Captions and HUD (both generated in `make_v12.py`, burned as ASS)

### Captions (`make_ass`, lines 861-926)

- Built purely from word marks: chunks of ≤4 words **within one script line**,
  wrapped over two lines (`\N` after the first half), one `Dialogue` per word,
  start = word start, end = next word start (last in chunk: end +0.12 s,
  clamped to next chunk start).
- Style `WordHi`: Inter 80, white, current word `#FFB02E` at 112%
  (`\fscx112\fscy112`), outline 5, `MarginV 326`, margins 49/167. Bottom
  subtitles, burn-only; no soft subtitle stream (QC gate
  `no_soft_subtitle_stream`, scene_spec `soft_subtitle_stream: false`).
- QC `captions_equal_script` extracts the highlighted (`fscx112`) word from
  each Dialogue and compares normalized tokens to the script. Therefore:
  caption text change = script change only; never edit the ASS. Keep the
  112% highlight mechanism or that gate (and HUD/caption separation) breaks.
- Long words/lines: chunking is by word count, not width. A script change
  with much longer words can overflow the 1080 width at Inter 80 — check the
  contact sheet / stills, and shorten words rather than shrinking the style.

### HUD (`hud_dialogues`, lines 929-957 + `architecture`, 299-325)

- Style `HudClock`: Inter 44, top (`Alignment 8`, `MarginV 54`), amber,
  deliberately **without** `fscx112` so captions==script extraction is not
  polluted.
- One Dialogue per second: `P1 JOURNEY {pct}% - {label}`.
  Percent from `storyloom.story_architecture.clock_value`, start 0,
  end = `sensor` anchor (100% on “sensor”), frozen during explainer shots
  V7-01 and V7-06, where the label becomes `EXPLAINER PAUSE`.
- Stage labels are anchor-bound in `hud_dialogues`:
  `0.0 ROUTER -> body BODY -> measures RECEIVER -> further LAB ->
  september STANDARD -> sensor ROOM SENSOR`.
- QC gate `hud_promise_clock` hard-checks the ASS contains `HudClock`,
  `P1 JOURNEY 100%` and `EXPLAINER PAUSE`. Renaming the HUD (e.g. dropping
  P1) requires changing `hud_dialogues`, `architecture.promise_clock`
  (`label`, `source`, protagonist plant/payoff anchors), the QC gate string,
  and the story-architecture gates that validate plant/payoff/clock —
  that is a story change, not a label tweak. Minimal v13: keep HUD text and
  stages; they retime automatically from anchors.
- `director_spec` declares `hud: {position: top, size_px: 44}` and
  `caption_size_px: 80`; tokens lint/director gates validate the spec, so
  style changes must be mirrored there.

## 6. Animation/signal protection: what retimes itself, what does not

Retimes automatically from `timing.json` (no code change when anchors move):

- Blender `W = core.ANCHORS`, `SHOT_T = core.SHOT_START`
  (`blender_scene_v12.py:51-52`). All `seg(t, W[...], ...)` /
  `seg(t, SHOT_T[...], ...)` events: label reveals, CSI bars, alert, skeleton
  build, wall, regions count (`twentyfour + i*0.045`), lab columns, condition
  plates (`training/placement/access`), document/stamp/seal (`standard`),
  timeline ticks (`routines + i*0.11`), toggle flip (`enabled`), lighting
  states (lab/privacy/caveat/occupancy), field envelope/shadow, camera
  sub-framings. Blender uses 28 anchor keys and shot starts
  V7-12/15/17/18/19/21/22.
- `v7_core.ACTING_KEYS`: 54 intention keys; most are anchor-relative
  (`_A["bounces"]`, `_A["walls"]`, … 26 anchor keys) with channel lags in
  `ACTING_LAG` (gaze 0 ms … elbow 240-320 ms). Poses/intentions unchanged.
- Sound: `sound_v7.CUE_DEFS` 14 cues bound to anchor keys
  (moving, body, bounces, csi, walk, breathing, alerts, skeleton, wall,
  twentyfour, receivers, standard, sensor, enabled); bed states bound to
  `bounces`, V7-12, V7-17, V7-18, V7-22 starts. Mix retimes itself;
  `build_audio` pads/truncates voice to duration and gates on LUFS/TP/etc.
  Voice enters with no EQ (`make_v12.py:839`).

Does **not** retime itself — the one real animation risk in a voice/script change:

- **25 of the 54 acting keys have hardcoded absolute times** in
  `v7_core.ACTING_KEYS` (lines 513-646): 0.0, 8.6, 10.9, 20.5, 24.6, 28.6,
  32.8, 36.8, 38.7, 39.3, 42.6, 45.2, 50.2, 52.0, 56.0, 58.8, 63.2, 68.2,
  70.6, 71.2, 77.5, 98.0, 104.0, 106.5, 114.8. These are holds/settles/
  negations placed between anchors at v11/v12 pace. If the new voice shifts
  anchors by more than ~0.3 s locally, these keys can land on the wrong word
  or invert order vs neighbouring anchor keys. Minimal fix: rebase each
  hardcoded key to its neighbouring anchor/shot start ± the same relative
  offset it has today (compute offset from current `timing.json`), keeping
  pose values and intention text identical. `gates_v7.validate_acting`
  checks key count, intention length, channel bounds, gaze-leads stagger,
  timeline coverage and pops >6°/frame — it does not check semantic word
  alignment, so this needs a human/still check at the affected beats.
- Fixed offsets inside Blender events (e.g. stamp `standard−0.72…+0.42`,
  regions `+i*0.045` = 1.08 s for 24, timeline `+i*0.11`) assume enough time
  before the next anchor/shot. A much faster local delivery can overlap the
  next shot; check `motivation_manifest` hero times (`twentyfour+1.08`,
  `receivers+0.4`) and shot ends after regenerating timing.
- `framing-probe.json` (23 rows) is a **stale-able input**: `pre_render_gate`
  and `qc` read it if present; nothing regenerates it. It is produced by
  Blender `--probe-framing` (prints `FRAMING_JSON {...}`; capture to the file
  manually). If shot timing/camera changes materially, regenerate it;
  otherwise the framing gate validates the old timing. For a pure
  script/voice retime with identical shots, subject boxes are time-sampled
  per shot, so regenerate to be exact — it is a no-render Blender run.

## 7. 3D labels and manifest-only labels

Rendered 3D text (`blender_scene_v12.py:556-573`, visibility 1653-1663):

| Label | Visible when |
|---|---|
| `CSI` | shot V7-07 and t ≥ `csi` |
| `P1` | shots V7-01 and V7-22 only |
| `SEP 2025` | shot V7-18 and t ≥ `september` |
| `1000x weaker` | shot V7-14 and t ≥ `thousand` |
| `3 TX` / `3 RX` | shot V7-16 only |
| `IEEE 802.11bf`, `Wi-Fi Sensing` | created but **always hidden** (function-before-name; the name lives in captions/HUD/manifest) |

Changing any of these strings is a Blender edit + full re-render of affected
shots; changing their trigger word means changing the `W[...]` key there and
the matching anchor definition. Minimal v13: keep them; they retime via anchors.

Manifest-only texts (in `motivation_manifest`, lines 605-628; validated by
motivation gates, not rendered as 3D text): `MIT LAB`, `CARNEGIE MELLON`,
`SEP 2025`, heroes `24/24`, `3 TX + 3 RX`, `802.11bf`. If script facts change
(numbers, institutions, date), update these plus `beat_sheet` promises/loops/
head-fakes/rehooks and `architecture` numbers/terms/claims (lines 127-430) —
those are hardcoded story data with anchor-bound times. `beats_v12.py` also
hardcodes per-line `LINE_VISUALS` (142-197), `EVENT_WORDS` (200-208),
`NUMBER_VISIBLE_WORDS` (209-212) and `SOURCES` (214-218); alignment/motivation
gates fail if script words no longer match them.

## 8. Gates

Pre-render (`make_v12.pre_render_gate`, 687-824), run before any render:

- `story_loops.validate_beat_sheet`, `visual_alignment.validate_alignment`
  (script+marks+alignment manifest+mute beats), `director.validate_scene_spec`,
  `video_system_v7.lint_spec`, `motivation_v5.validate_manifest`,
  `story_architecture.validate_architecture`, `gates_v7.validate_all`
  (storyboard F0/F2, framing F1/F3/F4 if probe present, gait B/A/D,
  signal model G7, field model F1-F6, acting A1-A5).
- Negative fixtures must all FAIL (generic loops, unaligned, off-system,
  undirected, random motivation, pastel measurements, architecture fixtures).
- Waivers: failures matching 7 patterns (`wpm outside (145, 160)`,
  `no small closure for`, `no re-hook within`, `after mention > 3.0s`,
  `contradiction not stated within 3s`, `macro question must open`,
  `question ladder gap`) are recorded as waived for the natural pace;
  anything else fails the gate. A faster/slower v13 voice may make some
  waivers unnecessary or create new unwaived failures — read
  `pre-render-gates.json`, do not widen waivers silently.
- Writes the generated JSONs listed in §2 plus `OUT/pre-render-gates.json`;
  raises `SystemExit` on unwaived failure.

Audio (`build_audio`, 827-853): `sound_v7.mix_v7` report `gates_failures`
must be empty (−14 LUFS class gates from `storyloom.sound_v5`).

Post-render QC (`make_v12.qc`, 1222-1404), 30 gates, writes `OUT/qc-v12.json`:
pre-render pass, 1080×1920, duration ±0.15 s, no soft subs, stereo,
LUFS −14.3…−13.7, true peak ≤ −1.0, sound gates, wpm 115-170, voice sanity,
voice `dsp == "none"`, REA strength/changed-area/still-share/max-still ≤1.2 s,
REA word-sync ≥8/11 naming words (moving, body, csi, walk, alerts, skeleton,
wall, twentyfour, standard, sensor, enabled; max frame diff within ±0.6 s
≥ max(12, 3×median)), frame audit (no black, count ≥ need, max still ≤1.2 s),
visual regression vs v6fixed reference (mean lum band; median-lum and dark%
explicitly WAIVED for the room-filling field; bright/pastel/saturation/detail
still gated), HUD clock strings, captions == script, ASR
(substitutions+deletions)/ref ≤ 4% (insertions recorded, not gated),
`gates_v7.validate_all` again with measured signal rows
(share/dotted_frac ≤0.05/core thickness ≥40 px/paths=0/no rings).
Note QC reads `G:\storyloom-v6fix\wifi-v6-fixed-pc-FULL.mp4` as the visual
reference and `work/wifi-sensing-v11/wifi-sensing-v11-en.mp4` for the
side-by-side (shots 0,1,6,13,14,17,21,22 at identical times) — for v13,
point the side-by-side at v12 and keep the v6fixed reference path valid.

Encode (`encode`, 960-1000): frames `f_%04d.png` at 30 fps + `mix-en.wav`,
ASS burn with `tools/fonts`, libx264 CRF18 medium, AAC 384k/48k stereo,
bt709, faststart, `-t duration`; preview scale 720×1280 CRF20; contact sheet
(one tile per shot) and side-by-side. `--reuse-encoded` skips re-encode if
FULL+preview exist — do not use it after a timing/label change.

## 9. Render chunks and scheduled tasks (current v12, verified)

`render_v12.bat`: `STORYLOOM_PROFILE=lean`, Blender 4.5.15
(`tools\blender-4.5.15-windows-x64\blender.exe`), 4 parallel `start /min`
chunks over `blender_scene_v12.py --human-dir work\wifi-sensing-v5\human3d
--out G:\storyloom-v12\frames --samples 16`, ranges 1:864, 865:1728,
1729:2592, 2593:3456 (864 frames each = 115.2 s × 30 / 4), logs in
`G:\storyloom-v12\logs\chunk{0..3}.log`.
Lean profile caps TAA at 8 regardless of `--samples 16`
(`render_range`: `min(samples, 8) if LEAN`; scene also forces
`taa_render_samples = 8 if LEAN`). Frame time mapping: frame f ↔ t=(f−1)/30.
Existing frames >10 KB are skipped (resume behaviour; also the stale-frame trap).

`make_v12_run.bat`: `python work\shorts-v12\make_v12.py --frames
G:\storyloom-v12\frames > G:\storyloom-v12\make-full.log`.
`rerender_ranges.bat` / `rerender2.bat`: sequential re-render of fixed ranges
(1:82, 506:661, 1441:1524, 1756:2382 / 1:82, 1924:2062) into the same frame
dir — note these only work if the target PNGs were deleted first (skip rule).
`push_v12.bat`: `git push -u origin v12-character-signal`.

Scheduled tasks present and **Ready**, with one-time triggers later today
(2026-12-21): `StoryloomV12Push` 23:55, `StoryloomV12Rerender2` 23:56,
`StoryloomV12Rerender` 23:57, `StoryloomV12Make` 23:58, `StoryloomV12Render`
23:59. Last runs today all result 0. These are leftover one-shot triggers;
for v13 create fresh tasks (or run the .bat files directly) with v13 paths —
do not re-arm the v12 tasks, and be aware the 23:55-23:59 triggers above may
still fire tonight (render/make would overwrite v12 outputs/logs; frames are
skipped, encode/QC would rerun).

For a new duration D: frames needed = `int(D*30)`; split into 4 contiguous
ranges covering 1..need; update the render .bat ranges (they are hardcoded to
3456). Chunk boundaries need not align to shots.

## 10. Exact v13 change checklist (minimal route)

1. Copy `work/shorts-v12` → `work/shorts-v13` (new branch). Rename
   `make_v12.py`/`voice_v12.py`/`beats_v12.py`/`blender_scene_v12.py` and the
   .bat files to v13 names, or keep filenames and only change paths/strings —
   but update every `v12` reference consistently: `make_*.py` has 24,
   `render_*.bat` 25 (output dir, frames dir, env var `STORYLOOM_V12_FRAMES`,
   ASS/MP4/QC filenames, side-by-side source, docstrings).
2. In the copied voice script: `OUT = work/wifi-sensing-v13` (fix the v11
   trap), keep `am_michael`/1.00/80 ms/−1.5 dB unless direction changes;
   adjust `GROUPS` only if line meanings/joints change.
3. Edit `script/script-en.txt` keeping 27 lines, anchor tokens exact (§4),
   same beat per line. Add `RESPELL` entries for any new acronym/number.
   If an anchor token must change: update `beats.ANCHOR_WORDS` and check
   consumers (Blender `W[...]`, `ACTING_KEYS`, `sound_v7.CUE_DEFS`,
   `hud_dialogues` stages, `architecture`, `motivation_manifest`,
   REA sync word list).
4. If facts/numbers/institutions/date change: update `beats.LINE_VISUALS`,
   `EVENT_WORDS`, `NUMBER_VISIBLE_WORDS`, `SOURCES`, and `make_*.py`
   `beat_sheet`/`architecture`/`motivation_manifest` texts; 3D label strings
   in Blender only if the rendered label itself changes.
5. Rebase the 25 hardcoded acting-key times to neighbouring anchors (§6),
   poses/intentions untouched. This is the only `v7_core.py` edit.
6. Run voice synthesis → verify marks tokens == script, sanity pass, listen
   (naturalness is Thanasis's ear, not metrics).
7. `python work\shorts-v13\make_v13.py --pre-render-only` → regenerates
   `timing.json` + storyboard/scene_spec/beat-sheet/alignment/motivation/
   sound-plan; check anchors, shot order (no inverted shots), waivers list.
   Regenerate `framing-probe.json` via Blender `--probe-framing` if timing
   moved materially, then re-run pre-render.
8. `--audio-only` (or full make later) → mix gates pass, LUFS in band.
9. Render 4 chunks into the **new** frame dir with ranges for the new frame
   count; verify `FRAME`/`RANGE_DONE` in chunk logs and exact PNG count.
10. `make_v13.py --frames G:\storyloom-v13\frames` → encode FULL/preview/
    contact/side-by-side (vs v12) + QC; all 30 gates pass, captions == script,
    HUD 100% on sensor, ASR word errors ≤4%.
11. Human check: contact sheet + side-by-side + stills at acting-key beats
    and label reveals; full watch by Thanasis is the final gate. No rollout
    to the other four shorts, no publication, without his verdict.

What stays untouched on this route: Blender scene/geometry/materials/signal
shader, gait/IK, acting poses, camera patterns, sound design/cue kinds,
caption/HUD styles, gate thresholds. Only times move, through the one clock
(`timing.json`) — which is exactly how v11→v12 protected the good parts.
