# Storyloom v10 voice — code map (read-only χαρτογράφηση, 2026-12-20)

Πηγή: PC `F:\AI-PROJECTS\longform-explainer`, branch `v9-story-architecture`,
commit `123457f` (επιβεβαιωμένα live μέσω SSH). Το working tree είναι dirty σε
άλλα work dirs (canada/fern/shorts-v2 κ.ά.), αλλά `work/shorts-v9` δεν έχει
diff. Τοπικό stage `~/workspace/storyloom-v7/stage` = αντίγραφο v7 μόνο
(`work/shorts-v7`, `storyloom/{director,story_loops,video_system_v7,visual_alignment}.py`,
tests v7/v8) — **δεν** περιέχει v9/HUD/`story_architecture`, άρα δεν αρκεί για v10.

Βασικοί αριθμοί v9 (επαληθευμένοι): voice 79.381 s + `TAIL_S=0.85` =
`duration_s=80.231`, 30 fps, `need=int(80.231*30)=2406` frames
(`G:\storyloom-v9\frames` έχει ακριβώς 2406 `f_*.png`), 237 λέξεις, 27 γραμμές,
179.23 wpm, speed 1.25, QC pass (28 gates), mix −14.06 LUFS / TP −1.62 dBTP.

## 1. Πού παράγεται η φωνή (Kokoro)

`work/shorts-v9/voice_v9.py` (134 γραμμές, tracked):

- Σταθερές: `VOICE="af_heart"`, `TARGET_WPM=180`, `WPM_BAND=(177,183)`,
  `RESPELL={IEEE→"I triple E", 802.11bf→"eight oh two dot eleven B F", P1→"P one"}`
  (μόνο για TTS input· τα marks συμπτύσσονται πίσω στο script token).
- `tts_line(line)` → (tts_text, spans script-token → tts-token range).
- `synth_all(engine, lines, speed)` → ανά γραμμή `spoken_line` + `word_marks`
  από `tools/word_marks.py`, offset συσσώρευση, marks
  `{word,start_s,end_s,line}` (end ≥ start+0.02), line rows `{id,text,tts,start_s,end_s,samples}`.
- `measure_wpm(marks)` = λέξεις / (last_end − first_start). **Όχι** time-stretch:
  calibration loop στο `main()` (έως 5 προσπάθειες, αρχικό speed 1.25,
  `speed *= 180/wpm`) μέχρι 177–183 wpm, αλλιώς `VOICE_CALIBRATION_FAIL`, exit 3.
- Engine: `tools/word_marks.py:timed_engine(models/kokoro/kokoro-v1.0.onnx,
  models/kokoro/voices-v1.0.bin)` — kokoro-onnx με επιπλέον output τον duration
  tensor (`/encoder/Cast_output_0`), ώστε τα word marks να βγαίνουν από το ίδιο
  το μοντέλο (phoneme durations), όχι από ASR. `spoken_line()`/`word_marks()`
  εκεί: phonemise ανά λέξη, align με τα spoken phonemes.
- Έξοδοι (γράφονται **πάνω** στα υπάρχοντα, χωρίς backup/hash):
  `work/wifi-sensing-v9/voice-en.wav` (24 kHz mono int16) και
  `work/wifi-sensing-v9/word_marks-en.json`
  `{voice,speed,wpm,sample_rate:24000,duration_s,marks[237],lines[27]}`.
- Script: `work/shorts-v9/script/script-en.txt` (27 γραμμές, μία πρόταση/γραμμή).

Εντολή: `python work\shorts-v9\voice_v9.py` (από repo root· χρειάζεται
interpreter με `kokoro_onnx`, `onnx`, `numpy`).

## 2. Script / word marks → timing (ένα ρολόι)

`work/shorts-v9/make_v9.py` (1308 γραμμές) + `beats_v9.py`:

- `beats_v9.ANCHOR_WORDS`: anchor key → (line, word) π.χ. `"sensor":(26,"sensor.")`,
  `"enabled":(27,"switch?")` (45 anchors). `beats_v9.SHOTS`: 23 shots V7-01…V7-23
  με (subject, kind, naming word, transition, start anchor, start offset s, cause,
  cue target, salient, camera, lighting, world_change). Οι χρόνοι **δεν** γράφονται
  ποτέ στο beats — μόνο offsets ως προς anchor word (π.χ. V7-07 CSI ξεκινά
  `csi −2.05 s`, V7-10 `alerts −2.73 s`).
- `make_v9.load_marks()` διαβάζει `OUT/word_marks-en.json` (`OUT=work/wifi-sensing-v9`).
- `anchors_from_marks(marks)`: (line,word)→start_s· αν λείπει anchor word →
  `SystemExit` (σκληρή αποτυχία σε αλλαγή script).
- `build_timing()`: `dur=round(voice_duration+TAIL_S,3)`, shot starts =
  anchor+offset, shot end = επόμενο start (τελευταίο = dur), `walk_segments`
  (5, δεμένα σε anchors moving/body/walk/but_researchers/skeleton με σταθερές
  διάρκειες 0.76/1.293/1.837/1.614/1.70 s) και `stand_spans` (8) επίσης από
  anchors/shot starts. Γράφει `work/shorts-v9/timing.json`
  `{fps,width,height,duration_s,voice_duration_s,voice_speed,wpm,anchors,shots,walk_segments,stand_spans}`.
- `v7_core.py` διαβάζει το `timing.json` κατά το import (`FPS,DUR,ANCHORS,SHOTS,
  WALK_SEGMENTS,STAND_SPANS`) — αυτό διαβάζει και η Blender σκηνή.
  `frame_range(shot)`: `f0=round(start*30)+1`, `f1=round(end*30)`.

## 3. Captions ASS + HUD timing

Όλα στο `make_v9.py`, παράγονται στο encode, καμένα (burned), **όχι** soft stream:

- `make_ass(marks, timing)`: chunks ≤4 λέξεις εντός μίας script γραμμής, ένα
  Dialogue ανά λέξη, start=mark.start, end=επόμενη λέξη ή end+0.12 (κομμένο στο
  επόμενο chunk). Style `WordHi` Inter 80, τρέχουσα λέξη `#FFB02E` σε 112%
  (`\fscx112`), MarginV 326. Έξοδος `work/wifi-sensing-v9/subs_wordhighlight_v9.ass`.
- `hud_dialogues(timing)`: promise-clock HUD, style `HudClock` Inter 44, top
  (Alignment 8, MarginV 54), ένα Dialogue ανά 1.0 s από 0 έως duration:
  `P1 JOURNEY {pct}% - {stage}`. Το pct από
  `storyloom/story_architecture.py:clock_value(t,start,end,freezes)` (μονότονο,
  παγωμένο στα declared explainer freeze spans, 100% στο anchor `sensor`).
  Stages αλλάζουν στα anchors: ROUTER 0 → BODY `body` → RECEIVER `measures` →
  LAB `further` → STANDARD `september` → ROOM SENSOR `sensor`· μέσα σε freeze
  span το label γίνεται `EXPLAINER PAUSE`. Το HUD δεν χρησιμοποιεί ποτέ
  `\fscx112`, ώστε το captions==script extraction να μην μολύνεται.
- `architecture(timing)` (make_v9:286) δηλώνει promise_clock (start 0, end
  `sensor`, freeze_spans), function-before-name, number anchors κ.λπ. για τα gates.

Συμπέρασμα: captions και HUD **ξαναχρονίζονται αυτόματα** από marks/anchors σε
κάθε encode — καμία χειροκίνητη δουλειά, κανένα re-render για αυτά.

## 4. Sound cues / loudness

- `work/shorts-v9/sound_v7.py`: `CUE_DEFS` 14 cues (C1 field_disturb@`moving` …
  C14 toggle_click@`enabled`) με (kind, anchor key, target short-term LUFS, pan,
  peak?). `cues_from_anchors(anchors)`, `bed_from_anchors(anchors, shot_start)`
  (6 bed states: intro 0, calm@`bounces`, tension@V7-12, outro@V7-17,
  theme@V7-18, outro@V7-22).
- `mix_v7(voice, anchors, shot_start, seed=11)`: voice normalize −16 LUFS,
  bed stems (pad/bass/arp/drums/sub) με ducking από τη φωνή, macro gains ανά
  bed state, cues τοποθετημένα στο anchor time με short-term LUFS στόχο,
  reverb send 0.05, τελικό normalize −14 LUFS, `true_peak_limit(ceiling −1.8)`.
  Βασίζεται σε `storyloom/sound_v3.py` (primitives) + `storyloom/sound_v5.py`
  (`gates_v5`, `sfx_v5`, `DECLARED_SILENCES`, `STATE_MACRO_DB`).
- `make_v9.build_audio(timing)`: διαβάζει `voice-en.wav`, resample σε `v3.SR`
  αν χρειαστεί, pad/trim σε `duration_s` samples, `mix_v7` →
  `work/wifi-sensing-v9/mix-en.wav` + `mix-report.json`· αν
  `gates_failures` → `AUDIO GATE FAIL`.
- Gates ήχου: integrated −14.3…−13.7 LUFS, true peak ≤ −1.0 dBTP (QC),
  συν τα `gates_v5` (LRA, correlation, silences κ.λπ.).
- `tools/loudness.py` (ffmpeg loudnorm two-pass) είναι για το long-form
  pipeline, **δεν** χρησιμοποιείται από το shorts-v9 mix.

Άρα και ο ήχος ξαναχρονίζεται αυτόματα από τα anchors. Μόνο η ίδια η φωνή
(voice-en.wav) και τα marks είναι είσοδος.

## 5. Loops / alignment / pre-render gates

`make_v9.pre_render_gate(timing)` — τρέχει **πριν** από audio/encode, γράφει
`storyboard.json`, `scene_spec.json`, `beat-sheet.json`, `alignment-manifest.json`,
`motivation-manifest.json`, `sound-plan.json` (όλα στο `work/shorts-v9/`, πάνω
στα tracked) και `OUT/pre-render-gates.json`. Checks:

| check | module / συνάρτηση | τι μετρά |
|---|---|---|
| story_loops | `storyloom/story_loops.py:validate_beat_sheet` | hook ≤9 λέξεις, stakes/big question ≤7 s, ≤2 concurrent loops, local loop ≤20 s, closure cadence ≤20 s, master close στο τελευταίο 20%, term define lag ≤3 s, forbidden claims |
| visual_alignment | `storyloom/visual_alignment.py:validate_alignment(script, marks, manifest)` | A0 marks==script tokens 1:1, coverage ≥0.90, visual lag −200…+300 ms (hard fail >+500 ms), ≥90% εντός παραθύρου, number words με visible number |
| director | `storyloom/director.py:validate_scene_spec` | scene spec |
| tokens_lint | `storyloom/video_system_v7.py:lint_spec` | design tokens |
| motivation | `storyloom/motivation_v5.py:validate_manifest` | κάθε κίνηση με αιτία |
| story_architecture | `storyloom/story_architecture.py:validate_architecture` | promise clock, plant/payoff, function-before-name, number anchors, midpoint, question ladder (SA1…SA9) |
| gates_v7 | `work/shorts-v9/gates_v7.py:validate_all(framing_rows)` | gait, signal model, framing probe (`framing-probe.json`) |

Fixtures που **πρέπει να αποτύχουν**: generic_loops, unaligned, off_system,
undirected, motivation_random, arch_generic/no_plant_payoff/no_clock/name_first/
number_no_anchor, pastel measurements. Αν κάτι περάσει fixture ή αποτύχει
check → `PRE-RENDER GATE FAIL`.

Κρίσιμο για v10: το alignment manifest **ξαναγεννιέται από τα νέα marks**
(`alignment_manifest(timing)`), οπότε τα gates περνούν ακόμη κι αν τα baked
frames είναι χρονισμένα στην παλιά φωνή. Κανένα gate δεν συγκρίνει νέο timing
με τα υπάρχοντα frames. Η μόνη πραγματική μέτρηση πάνω στο τελικό βίντεο είναι
το QC (REA word-sync, ASR WER, frame audit — §6).

## 6. Encode + QC (make_v7 / make_v9)

`make_v9.main()`: `build_timing()` → `pre_render_gate()` →
`--pre-render-only` σταματά εδώ → `build_audio()` → `--audio-only` σταματά →
`encode(timing, frames)` (`--frames PATH`, default env `STORYLOOM_V9_FRAMES`
ή `G:\storyloom-v9\frames`) → `qc(...)`, exit 0/3.

`encode()`:
- Γράφει το ASS (§3), `need=int(duration_s*30)`· αν frames < need →
  `frame count short; render missing chunks` (σκληρή αποτυχία).
- ffmpeg: `-framerate 30 -i f_%04d.png -i mix-en.wav -vf ass='…':fontsdir='tools/fonts'`
  libx264 medium crf18 yuv420p, AAC 384k/48kHz stereo, bt709, faststart,
  `-t duration_s` → `work/wifi-sensing-v9/wifi-sensing-v9-en.mp4`, μετά
  preview 720×1280 crf20 (audio copy), contact sheet, side-by-side vs v8.
- Σημείωση: αν υπάρχουν **περισσότερα** frames από need, απλώς αγνοούνται
  (διαβάζονται τα πρώτα need, `-t` κόβει). Αν λιγότερα, αποτυχία.

`qc()` gates (28 στο v9, όλα pass): pre_render, resolution 1080×1920,
duration ±0.15 s, no soft subtitle, stereo, LUFS, true peak, sound gates,
wpm 172–188, REA (event_strength_median ≥16, changed_area_p90 ≥16%,
still_share 3–15%, max_still ≤1.2 s, word_sync hits ≥8), frame audit
(no black, count ≥ need, max still run ≤1.2 s), visual lum/dark/bright/
pastel/sat + detail vs v6fixed, hud_promise_clock (HudClock + `P1 JOURNEY 100%`
+ `EXPLAINER PAUSE` στο ASS), captions_equal_script (tokens από ASS == script),
ASR WER ≤4% (`storyloom/asr_gate.py:run_gate`), gates_v7.

`make_v7.py` (stage + `work/shorts-v7`) είναι ο πρόγονος: ίδια δομή
(voice_v7 → timing → gates → sound_v7 → ASS χωρίς HUD → encode → QC),
duration 79.933 s (voice 79.083 + 0.85), frames `G:\storyloom-v7\frames` (2397).
Το v9 docstring λέει ακόμη «voice_v7/beats_v7» — stale, ο κώδικας εισάγει
`beats_v9`.

Render σκηνής: `work/shorts-v9/blender_scene_v9.py` (1548 γραμμές) διαβάζει
`v7_core` → `timing.json`· `frame_start=1`, `frame_end=int(DUR*30)`, κάμερα/
walk/signal keyframed σε anchor χρόνους (frame = `round(t*30)+1`).
`render_v9.bat`: Blender 4.5.15 (`tools\blender-4.5.15-windows-x64\blender.exe`),
`STORYLOOM_PROFILE=lean` (TAA8), 4 chunks 1:600/601:1200/1201:1800/**1801:2406**
hardcoded, `--human-dir work\wifi-sensing-v5\human3d`, out `G:\storyloom-v9\frames`.

## 7. Tests

- `tests/test_v9_story_architecture.py` (4 tests): honest sheet passes,
  fixtures fail, clock monotonic/freeze/endpoints, mutation fails.
  **Μόνο** architecture — τίποτα για voice/make_ass/HUD/encode.
- `tests/test_v7_wifi.py` (5): timing one-clock αλλά διαβάζει `work/shorts-v7`
  (όχι v9), gates_v7+framing, beat sheet/alignment, script honesty, gait/signal.
- `tests/test_v7_core.py` (7): story_loops, alignment, video_system, director.
- `tests/test_v8_scale_animation.py` (3), `python/test_word_marks.py` (4,
  fake engine, marks splitting + captions exact_marks).
- **Κενό**: κανένα test δεν αναφέρεται σε `shorts-v9`, `voice_v9`, `make_v9`,
  `make_ass`, `hud_dialogues` ή `encode`. Η επαλήθευση v9 είναι τα ίδια τα
  pre-render gates + QC του make_v9.

Εντολές (από repo root, δεν εκτελέστηκαν σε αυτή τη χαρτογράφηση):
`python -m pytest tests/test_v9_story_architecture.py tests/test_v7_wifi.py tests/test_v7_core.py python/test_word_marks.py -q`

## 8. Αλλαγή μόνο φωνής/timing χωρίς re-render σκηνής

Τι ξαναχρονίζεται μόνο του (χωρίς frames): captions ASS, HUD, sound cues/bed,
mix/loudness, όλα τα manifests/gates, contact/side-by-side. Τι είναι **baked**
στα 2406 frames: shot cuts, camera moves (ξεκινούν anchor+offset), walk/stand,
signal/CSI animation, toggle resolve στο τέλος. Άρα το ερώτημα είναι πόσο
μετακινήθηκαν τα anchors σε σχέση με την παλιά φωνή.

### Σενάριο Α — ίδιο script, άλλη Kokoro φωνή (π.χ. άλλο voice id)
Αλλαγή μόνο `VOICE` στο voice script (+ τυχόν `RESPELL`). Το calibration φέρνει
πάλι 177–183 wpm, marks ακριβή από duration tensor. Η συνολική διάρκεια θα
διαφέρει λίγο και τα επιμέρους anchors θα μετακινηθούν (διαφορετική
προσωδία/παύσεις ανά γραμμή, αφού κάθε γραμμή synth-άρεται ξεχωριστά και οι
offsets συσσωρεύονται).
- Χωρίς re-render **μόνο αν** max |Δanchor| και |Δshot_start| ≤ ~1 frame
  (33 ms) — πρακτικά απίθανο σε αλλαγή φωνής, ή αν γίνει αποδεκτή απόκλιση
  εντός alignment παραθύρου (−200…+300 ms) με οπτικό έλεγχο. Τα gates δεν θα
  το πιάσουν (§5)· χρειάζεται ρητό diff παλιού/νέου `timing.json` πριν το encode.
- Απορρόφηση διάρκειας από το tail: αν η νέα voice διαφέρει κατά Δ, θέσε
  `TAIL_S = 0.85 − Δ` ώστε `duration_s` να μείνει ακριβώς 80.231 και τα frames
  να παραμείνουν 2406. Όρια: tail ≥ ~0.3 s για το toggle resolve· άρα
  απορροφάται Δ έως περίπου +0.55 s (μακρύτερη φωνή) ή οποιοδήποτε αρνητικό Δ
  (κοντύτερη φωνή = μεγαλύτερο hold, αλλά ελέγχεται max_still ≤1.2 s στο QC
  και το REA still share). Αυτό λύνει τη **συνολική** διάρκεια, όχι τη
  μετακίνηση εσωτερικών anchors.

### Σενάριο Β — ίδια φωνή, άλλη ταχύτητα (speed)
Το calibration θα την ξαναφέρει στο 180 wpm· για σκόπιμα άλλο wpm πρέπει να
αλλάξουν `TARGET_WPM/WPM_BAND` και το QC gate `narration_wpm_180` (172–188).
Όλα τα anchors κλιμακώνονται σχεδόν γραμμικά → εσωτερική μετακίνηση μεγαλώνει
προς το τέλος (στο 76 s anchor, 2% αλλαγή = 1.5 s) → re-render απαραίτητο
εκτός αν η αλλαγή είναι <~0.1%.

### Σενάριο Γ — μη-Kokoro φωνή (ElevenLabs / Piper / ανθρώπινη)
Το `voice_v9.py` είναι hardcoded Kokoro. Χρειάζεται adapter που γράφει **ίδιο
schema**: `voice-en.wav` (οποιοδήποτε sr — το build_audio κάνει resample· mono
ή stereo) + `word_marks-en.json` με marks ανά script token σε σειρά, με `line`.
Πηγές marks: `tools/word_marks.py` έχει ήδη ElevenLabs alignment και
faster-whisper forced alignment (`align_asr_words`, `--engine faster-whisper`),
αλλά σε episode layout (`script/narration-request-en.json`, `vo/`) — όχι στο
shorts layout· θέλει μικρή γέφυρα. Επίσης `wpm`/`speed`/`duration_s` πρέπει να
συμπληρωθούν συνεπώς (το QC ελέγχει wpm 172–188, το build_timing διαβάζει
duration_s/speed/wpm).

### Σενάριο Δ — αλλαγή script
Σπάει σκληρά: `anchors_from_marks` SystemExit αν αλλάξει anchor λέξη/γραμμή·
θέλουν ενημέρωση `beats_v9.ANCHOR_WORDS`, `LINE_VISUALS`, architecture/loops
δηλώσεις, πιθανώς shots. Captions==script και ASR gate προσαρμόζονται μόνα τους.

### Τι χρειάζεται re-time vs re-render — σύνοψη
- **Re-time μόνο** (voice → timing → `--pre-render-only` → `--audio-only` →
  encode με υπάρχοντα frames): captions, HUD, cues, bed, mix, manifests.
  Προϋπόθεση: duration απορροφημένη στο tail ή κοντύτερη (frames περισσεύουν,
  κόβονται) **και** anchor drift αποδεκτό/μετρημένο.
- **Μερικό re-render**: αν μόνο η συνολική διάρκεια μεγαλώσει πέρα από το tail,
  render μόνο τα επιπλέον frames στο τέλος (`blender_scene_v9.py --range 2407:N`
  με νέο timing.json· το frame_end βγαίνει από το νέο DUR) — η τελευταία σκηνή
  είναι hold, άρα ασφαλές. Freeze-frame padding (tpad) είναι εναλλακτική χωρίς
  render αλλά ρισκάρει max_still/REA gates και φαίνεται.
- **Re-render από σημείο και μετά**: αν εσωτερικά anchors μετακινηθούν >~100–300 ms,
  render από το shot **πριν** το πρώτο μετακινημένο anchor (η κάμερα
  παρεμβάλλεται εντός shot· walk segments επίσης) έως το τέλος. Τα chunk ranges
  στο `render_v9.bat` είναι hardcoded (τελευταίο 1801:2406) — θέλουν αλλαγή για
  νέο N. Επειδή η σκηνή είναι deterministic ανά frame range, το μερικό render
  είναι τεχνικά καθαρό· στην πράξη, αν μετακινηθεί anchor νωρίς (π.χ. `moving`
  στα 2.57 s), ισοδυναμεί με full re-render 2406 frames.
- Πάντα μετά: full `make_v9.py --frames …` για encode+QC (REA word-sync και
  ASR WER είναι οι μόνες μετρήσεις που βλέπουν πραγματικό mismatch φωνής/εικόνας).

## 9. Κίνδυνοι

1. **Overwrite χωρίς backup**: `voice_v9.py` γράφει πάνω σε
   `wifi-sensing-v9/voice-en.wav` + `word_marks-en.json`· το `make_v9.py`
   γράφει πάνω σε tracked JSONs του `shorts-v9/` (timing/storyboard/scene_spec/
   beat-sheet/alignment/motivation/sound-plan) και σε mix/ASS/mp4. Τα outputs
   του `wifi-sensing-v9/` **δεν είναι tracked στο git** (μόνο `shorts-v9/` +
   test είναι) και τα frames ζουν στο `G:` — μια λάθος εκτέλεση στο v9 dir
   καταστρέφει τη baseline φωνή/marks χωρίς ανάκτηση από git.
2. **Gates τυφλά στο frame mismatch** (§5): pre-render gates περνούν με νέα
   marks ακόμη και με παλιά frames. Χωρίς ρητό anchor-diff, «pass» δεν σημαίνει
   συγχρονισμό.
3. **Hardcoded paths/αριθμοί**: `OUT`, `FRAMES` default, chunk ranges
   1801:2406, ASS/mp4 ονόματα v9, metadata title, `TAIL_S`, αρχικό speed 1.25
   με σχόλιο για το v9 script. Αντιγραφή φακέλου χωρίς αλλαγή αυτών = γράψιμο
   πάνω στο v9.
4. **Anchor ευθραυστότητα**: anchors δένονται σε (line, exact token με στίξη)
   π.χ. `"switch?"`, `"CSI."`. Μικρή αλλαγή στίξης στο script σπάει το build.
5. **Walk/stand σταθερές διάρκειες**: τα walk segments έχουν hardcoded
   διάρκειες/θέσεις· αν η νέα φωνή συμπιέσει το διάστημα μεταξύ anchors
   (π.χ. moving→body), walk μπορεί να επικαλύψει stand — δεν υπάρχει gate
   γι' αυτό πέρα από gait/framing.
6. **Dirty tree / stale docstrings**: το repo έχει πολλές uncommitted αλλαγές
   αλλού· το make_v9 docstring αναφέρει voice_v7/beats_v7. Μην εμπιστεύεσαι
   σχόλια, μόνο κώδικα.
7. **Τοπικό stage ανεπαρκές**: `~/workspace/storyloom-v7/stage` δεν έχει
   v9/HUD/architecture/asr_gate — δουλειά v10 από εκεί θα έχανε το HUD.
8. **Interpreter**: χρειάζεται kokoro_onnx+onnx+numpy (+ffmpeg, Blender 4.5.15
   στο `tools\` για render). Το `python` στο PATH του PC είναι 3.14.8· δεν
   επαληθεύτηκε σε αυτή τη χαρτογράφηση ότι αυτός ο interpreter έχει τα
   πακέτα (δεν εκτελέστηκε τίποτα).

## 10. Ελάχιστη αλλαγή για v10 (πρόταση, δεν εκτελέστηκε)

1. Αντίγραφο `work/shorts-v9` → `work/shorts-v10`, `voice_v9.py` → `voice_v10.py`
   με νέο `VOICE` (και αρχικό speed seed κοντά στο αναμενόμενο), `make_v9.py` →
   `make_v10.py` με αλλαγές μόνο: `OUT=work/wifi-sensing-v10`,
   `FRAMES` default `G:\storyloom-v10\frames` (env `STORYLOOM_V10_FRAMES`),
   ονόματα ASS/mp4/preview v10, metadata title αν αλλάξει, `TAIL_S` αν
   απορροφηθεί διάρκεια. `beats_v9.py`/`sound_v7.py`/`v7_core.py`/`gates_v7.py`
   αντιγράφονται αυτούσια (το v7_core διαβάζει το timing.json του δικού του φακέλου).
2. `python work\shorts-v10\voice_v10.py` → νέα voice-en.wav + word_marks.
3. `python work\shorts-v10\make_v10.py --pre-render-only` → νέο timing.json +
   gates. **Diff anchors/shot starts vs v9 timing.json** και απόφαση:
   drift ≤33 ms → encode με v9 frames· drift εντός ~300 ms → οπτική κρίση·
   αλλιώς re-render (μερικό ή full, §8) με ενημερωμένο `render_v10.bat`.
4. `python work\shorts-v10\make_v10.py --audio-only` (mix/loudness gates),
   μετά full run με `--frames` για encode + QC.
5. Tests: `pytest tests/test_v9_story_architecture.py` (architecture αμετάβλητη)
   + τα gates/QC του make_v10 ως πραγματική επαλήθευση· ιδανικά νέο test για
   anchor-diff και make_ass/hud (σήμερα δεν υπάρχει).

Καμία αλλαγή δεν έγινε σε PC ή repo κατά τη χαρτογράφηση (read-only SSH,
μόνο ανάγνωση αρχείων και git status/ls-files).
