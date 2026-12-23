# Storyloom v12 — Code map (βάση: v11 Wi-Fi proof)

Έλεγχος μόνο για ανάγνωση στο PC, repo `F:\AI-PROJECTS\longform-explainer`,
στις 21/12/2026. Δεν άλλαξε κανένα αρχείο στο PC και δεν έγινε καμία λήψη.
Όλα τα μονοπάτια παρακάτω είναι σχετικά με τη ρίζα του repo και οι αριθμοί
γραμμών είναι του τρέχοντος v11 κώδικα.

## 1. Τρέχουσα κατάσταση v11

- Branch: `v11-kokoro-michael-natural`, ίδιο με
  `origin/v11-kokoro-michael-natural`.
- HEAD: `c12ddab109129833be28debaa48c6eab6d7e071c` (21/12/2026 02:53 +02:00),
  «Storyloom v11 Wi-Fi proof: Kokoro am_michael natural voice, paragraph
  groups, no DSP (Thanasis chose sample; 115.2s, QC 30/30, no
  publication/merge)».
- Αλυσίδα: `70afea5` v7-achieved → `63db6ff` v8 animation/scale →
  `123457f` v9 story architecture → `589fd6b` v10 voice →
  `c12ddab` v11 Kokoro Michael.
- Το working tree δεν είναι καθαρό: 322 εγγραφές (306 untracked, 10 modified,
  6 deleted), αλλά καμία δεν αφορά `work/shorts-v11/`, `tests/test_v11_voice.py`,
  `tools/blender/models/human3d.py` ή `workflow/blender_signal/`. Το v12 δεν
  πρέπει να αγγίξει ούτε να «καθαρίσει» αυτές τις προϋπάρχουσες αλλαγές.
- Μοτίβο εκδόσεων: κάθε έκδοση είναι αντίγραφο φακέλου. Το
  `work/shorts-v11/blender_scene_v11.py` είναι byte-ίδιο με
  `work/shorts-v9/blender_scene_v9.py` και
  `work/shorts-v10/blender_scene_v10.py` (SHA-256 prefix `876cb9cbbdcb`,
  83.498 bytes, 1.548 γραμμές). Ίδια byte-ίδια είναι και τα
  `v7_core.py` (`bd29d3854ed4`) και `gates_v7.py` (`1168e515d167`) με το v9.
  Άρα η εικόνα/κίνηση/σήμα του v11 είναι στην πράξη η σκηνή v8/v9· στο v11
  άλλαξαν μόνο φωνή και χρόνοι.
- Έξοδος v11: `work/wifi-sensing-v11/` (FULL
  `wifi-sensing-v11-en.mp4`, preview, contact, side-by-side, `qc-v11.json`
  με 30/30 gates PASS, `voice-en.wav`, `word_marks-en.json`, `mix-en.wav`,
  ASS υποτίτλων/HUD). Frames: `G:\storyloom-v11\frames`, 3.456 frames,
  115,2 s, 30 fps, 1080×1920.

## 2. Αρχιτεκτονική σε μία ματιά

```
script/script-en.txt (27 γραμμές)
  -> voice_v11.py + voice_synth.py (Kokoro am_michael, τοπικό μοντέλο)
  -> work/wifi-sensing-v11/voice-en.wav + word_marks-en.json
  -> make_v11.build_timing() + beats_v11.py (anchors/shots/walk/stand)
  -> timing.json  (μία πηγή χρόνου για όλα)
  -> v7_core.py διαβάζει timing.json (shots, anchors, walk, stand)
  -> blender_scene_v11.py (Blender: set + χαρακτήρας + σήμα + κάμερα)
       εισάγει: v7_core, workflow/blender_signal/signal_explainer.py,
                tools/blender/models/human3d.py (μέσα στο build_body)
  -> render_v11.bat (Blender 4.5.15, lean TAA8, 4 chunks) -> PNG frames
  -> make_v11.py: build_audio (sound_v7) + encode (ffmpeg, ASS burn)
                  + contact/side-by-side + qc (30 gates)
```

Κρίσιμο: οι χρόνοι δεν γράφονται στη σκηνή. Η σκηνή διαβάζει anchors/shots
από το `timing.json` μέσω `v7_core.py:17-29`. Αν η φωνή μείνει ίδια, το
`timing.json` μένει ίδιο και καμία χρονική επαναρύθμιση δεν χρειάζεται.

## 3. Σκηνή και animation ανθρώπου

Κύριο αρχείο: `work/shorts-v11/blender_scene_v11.py`, μία κλάση `V7`
(γραμμές 69-1509).

| Περιοχή | Γραμμές | Τι κάνει |
|---|---|---|
| Header/εισαγωγές/anchors | 1-44 | Δηλώνει τι άλλαξε σε v6/v8/v9· `W`, `SHOT_T`, `WALK_END` από `v7_core`· lean profile από env |
| `V7.__init__` | 70-203 | Eevee/AgX/exposure −0,32, compositor saturation 0,88, υλικά σήματος 158-190, καλεί `build_set` + `build_lights_camera` |
| `build_set` | 206-559 | Όλο το δωμάτιο και όλα τα αντικείμενα σήματος/εξηγητή (βλ. §4, §6) |
| `build_groups` | 561-599 | Ομάδες απόκρυψης ανά shot (ανταγωνιστικά layers) |
| `build_body` | 601-636 | Ο χαρακτήρας (βλ. παρακάτω) |
| `build_lights_camera` | 638-671 | Φώτα από `signal_explainer.RIG`, κάμερα 44 mm, DOF f/5.6, cue light |
| `body_state` | 674-687 | Ποιο instance, πού (x, y=0,95), περιστροφή, walk segment ή stand |
| `CAM` / `SUBCAM` / `TRACK_SHOTS` | 689-733 | Πίνακας κάμερας 23 shots + sub-framings σε λέξη (explainer zoom V7-01/V7-06) |
| `_cam_for_shot` / `cam_at` | 735-767 | Tracking σώματος, dolly άφιξης 0,45 s, συνεχής push-in |
| `set_beam` / `set_pulse` | 769-805 | Βοηθητικά σήματος· το `set_pulse` δεν καλείται ποτέ (νεκρός κώδικας) |
| `skeleton_joints` | 807-838 | Διαδικαστικός σκελετός εκτίμησης, ανεξάρτητος από το rig |
| `_hide`/`_xf`/`_set` | 840-862 | Cache για να μη χτυπιέται το depsgraph κάθε frame |
| `apply(t)` | 864-1273 | Όλη η χορογραφία ανά frame (σώμα, κάμερα, φώτα, explainer, σήμα, CSI, σκελετός, regions, lab, έγγραφο, timeline, toggle) |
| `SHOT_HIDE` / `apply_layers` | 1275-1375 | Απόκρυψη ανταγωνιστών ανά shot, labels σε λέξη, απόκρυψη σώματος σε 6 shots |
| `subject_box` / `probe_framing` | 1377-1470 | Μέτρηση framing χωρίς render (προβολή κουτιού υποκειμένου) |
| `render_stills` / `render_range` / `main` | 1472-1548 | CLI: `--human-dir` (υποχρεωτικό), `--stills`, `--frames`, `--range`, `--probe-framing` |

### 3.1 Ο χαρακτήρας όπως είναι σήμερα

- `build_body` (601-636): φορτώνει έξι instances του ίδιου χαρακτήρα
  `student`, variant 1 — ένα standing και ένα ανά walk segment (5 segments
  στο `timing.json`) — με
  `human3d.instance(...)`, `human3d.set_pose(inst, 'stand', 1)` και
  `human3d.play_walk(inst, start_frame)` ώστε κάθε κύκλος βάδισης να ξεκινά
  στη λέξη που τον προκαλεί. Μετά: remap υφών MakeHuman (615-628), χρώμα
  μαλλιών (629-633) και `rig.scale = core.RIG_SCALE` (634-636).
- Asset: `--human-dir` δείχνει στο `work/wifi-sensing-v5/human3d`, που
  περιέχει μόνο `student.blend` (3.238.413 bytes). Δεν υπάρχει δεύτερος
  χαρακτήρας ή variant στο δίσκο για αυτή τη σκηνή.
- Βιβλιοθήκη: `tools/blender/models/human3d.py` (1.254 γραμμές). Η σκηνή
  χρησιμοποιεί μόνο τρεις συναρτήσεις της: `instance` (290-322),
  `set_pose` (366-396), `play_walk` (399-423). Το συμβόλαιο του asset είναι:
  armature με `rig_id`, body mesh `mb_*` με shape keys, parts (ρούχα/μαλλιά),
  poses JSON στο rig (`human3d_poses`), action `walk`, και οστά
  `thigh_parent.L/R`, `foot_ik.L/R` για το IK.
- Υπάρχουν αλλά δεν χρησιμοποιούνται καθόλου από τη σκηνή v11:
  `set_face`/`face_idle` (465-511), `gaze`/`aim_eyes`/`eye_aim` (514-677),
  `nod`/`word_beats`/`gestures`/`relax_hands`/`arm_idle` (663-769),
  `talk`/`blinks`/`idle` (781-900), `reach`/`point_at`/`gesture`/
  `head_turns`/`lean`/`bend` (989-1230), `bake_walk` (426-452),
  `skin_look` καλείται μόνο εσωτερικά στο `load_template` (83-109).
  Δηλαδή πρόσωπο, βλέμμα, χέρια και χειρονομίες είναι σήμερα ακίνητα πέρα
  από το FK walk clip.
- Κατασκευή asset (εκτός σκηνής, κοινή υποδομή):
  `tools/blender/human3d_mpfb.py` (MPFB/MakeHuman, poses 517-588, walk
  591-621), `tools/blender/human3d_mocap.py` (BVH retarget),
  `tools/blender/human3d_poses.py`, `tools/blender/human3d_build.py`,
  `tools/human3d_assets.py`. Τα χρησιμοποιούν και άλλες σκηνές
  (`tools/blender/storyboard_beats.py`, σκηνές v5-v10), άρα αλλαγή εκεί
  δεν είναι αλλαγή «μόνο v12».
- Κίνηση ανά frame (`apply`, 864-931): επιλογή ενεργού instance και
  απόκρυψη των υπόλοιπων από το depsgraph (871-881)· βάδιση με
  bob/sway/pelvis yaw από `v7_core`, roll ±2,5°, forward lean 1,6°,
  breath-coupled chest (886-900)· IK foot planting με αντιστάθμιση
  bob/sway/yaw (901-919), χέρια μόνο FK clip· idle με αναπνοή ως scale
  1,8% και weight-shift roll (920-930), πόδια καρφωμένα.
- Χρόνοι/θέσεις σώματος: `make_v11.build_timing` (90-111) ορίζει 5 walk
  segments (`walk_hook`, `walk_body`, `walk_room`, `walk_mit`, `walk_wall`)
  και 8 stand spans, δεμένα σε anchors. Αυτά γράφονται στο `timing.json`
  και διαβάζονται από `v7_core` και `body_state`. Αν αλλάξει μόνο η ποιότητα
  animation, αυτά μένουν ίδια.
- Φυσική βάδισης: `v7_core.py:60-161` και `284-322`. Σταθερές μετρημένες
  πάνω στο συγκεκριμένο `student` rig: `STATURE_M=1.661`, `RIG_SCALE=1.07`
  (ύψος 1,777 m), κύκλος 33 frames/1,10 s, cadence ~109 βήματα/λεπτό,
  `STEP_M=0.616`, `ROOT_SPEED≈1.20 m/s`, stance 60%, bob 0,04 m,
  sway 0,03 m, αναπνοή 14/λεπτό, `FOOT_PHASE_OFFSET=-0.182`,
  `TOE_CLEARANCE_M=0.045`, heel-toe pitch στο `foot_target` (295-322).
  Νέο rig ή νέο walk clip χωρίς επανμέτρηση αυτών ξαναφέρνει foot skating.
- Σκελετός εκτίμησης και regions δεν διαβάζουν το rig: `skeleton_joints`
  (807-838) υπολογίζει αρθρώσεις διαδικαστικά με σταθερές αναλογίες και lag
  0,10 s· τα 24 region markers έχουν σταθερές συντεταγμένες (473-485) και
  τοποθετούνται σε σταθερό x=0,15 (1198). Αν αλλάξουν αναλογίες/στάση του
  χαρακτήρα, αυτά θα ξεκολλήσουν από το σώμα αν δεν συγχρονιστούν.

## 4. Σήμα όπως είναι σήμερα

Το σήμα είναι τρία layers από ένα ray set, αλλά το ένα layer είναι σβηστό:

- Μοντέλο: `v7_core.py:164-279`. `FREQ_HZ=2.4e9`, `WAVELENGTH_M=0.125`,
  `PACKET_SPEED=2.5 m/s`, `PACKET_BURST_HZ=2.5`, `MATERIAL_DB`
  (drywall 3, brick 10, concrete 18, body 6, sofa 4, floor 2,
  reflection 3 dB), `fresnel_radius_m` (189-195, ×1,5 οπτικά),
  `attenuation` (198-203), `ray_paths` (206-222: direct μέσω σώματος +
  ανακλάσεις ανά επιφάνεια), `csi_bars` (225-247: |H(f)| από τα ίδια rays,
  breath/walk modulation), `packet_positions` (250-279).
- Υλικά: `blender_scene_v11.py:158-190` (`beam_cyan`, `beam_warm`,
  `beam_dim`, `joint`, `bone`, `packet`, `region` κ.ά. μέσω
  `signal_explainer.mat`).
- Αντικείμενα (`build_set`): CSI bars 4×24 (331-343), surface plates
  (430-438, δεν render-άρονται ποτέ, 518-522), beams 16 κυλινδρικά segments
  (439-449), pulses (450-453, κρυμμένα από την αρχή 202-203), packet ball
  (454-455), joints/bones σκελετού (456-472), 24 regions (473-485),
  Fresnel volume ellipsoid με Principled Volume (486-510), 96 particle
  spheres (511-517), labels CSI/IEEE/SEP/1000x/3TX/3RX/P1 (540-557).
- Χορογραφία (`apply`, 991-1143): ray set και surfaces (995-999)· ποιο
  μονοπάτι ονομάζεται τώρα, δεμένο σε λέξεις (1000-1038, payoff έως 4
  μονοπάτια)· disturbance/bend στο σώμα (1028-1029)· **ray tubes με radius
  0** (1044-1051: `r_a = 0  # audit fix: no line tubes`, δεύτερο segment 0,
  `lab_c` 0) — δηλαδή το Layer C υπάρχει ως αντικείμενα αλλά δεν φαίνεται·
  packet/P1 request-feedback και glow σε close-ups (1052-1077)· Layer A
  Fresnel volume με density cut από σώμα/τοίχο και multipliers ×3,2 σε
  explainer close-ups, ×6,0 στο through-wall V7-14 (1078-1102)· Layer B
  particles πάνω στα ενεργά μονοπάτια (1103-1119)· CSI bars από το ίδιο ray
  set (1120-1138)· RX LEDs (1139-1143).
- Κοινή βιβλιοθήκη: `workflow/blender_signal/signal_explainer.py`
  (858 γραμμές). Η σκηνή v11 χρησιμοποιεί μόνο `Scene` (room/router/box/
  cyl/sphere), `mat`, `RIG`, `add_light`, `SIGNAL_CYAN`, `ACCENT`, `_MATS`.
  Οι συναρτήσεις wavefront shells/field ribbons/multipath/CSI field/body
  perturbation (369-596) και `signal_spec.py` δεν χρησιμοποιούνται από το
  v11. Αλλαγή στην κοινή βιβλιοθήκη θα επηρεάσει και τις σκηνές v5-v10 αν
  ξανατρέξουν· για v12 μόνο, η αλλαγή μπαίνει στη σκηνή v12.

## 5. Make / encode / render

- `work/shorts-v11/make_v11.py` (1.400 γραμμές):
  - `build_timing` 74-119: anchors από word marks + shots/walk/stand →
    `timing.json`.
  - `beat_sheet` 122-290, `architecture` 294-425, `alignment_manifest`
    428-449, `director_spec` 452-481, `motivation_manifest` 484-679:
    παράγουν τα JSON manifests· δεν είναι χειροποίητα αρχεία.
  - `pre_render_gate` 682-816: γράφει `storyboard.json`, `scene_spec.json`,
    `beat-sheet.json`, `alignment-manifest.json`,
    `motivation-manifest.json`, `sound-plan.json` και τρέχει τα gates
    ιστορίας/ευθυγράμμισης/σκηνοθεσίας/motivation + `gates_v7`, με fixtures
    που πρέπει να αποτυγχάνουν και 8 waivers ρυθμού φυσικής φωνής
    (782-804).
  - `build_audio` 819-845: φωνή όπως συντέθηκε, χωρίς EQ, mix μέσω
    `sound_v7.mix_v7`, gate ήχου.
  - `make_ass` 853-918 + `hud_dialogues` 921-949: καμένοι υπότιτλοι
    λέξη-λέξη στο κάτω μέρος (Inter 80, MarginV 326, τρέχουσα λέξη
    #FFB02E 112%) και promise-clock HUD επάνω. Κανένα soft subtitle stream.
  - `encode` 952-992: ffmpeg frames + ASS burn + mix → FULL 1080×1920
    libx264 CRF 18, AAC 384k/48 kHz, bt709, faststart· preview 720×1280
    CRF 20· contact sheet και side-by-side.
  - `rea_measure` 1053-1100, `visual_regression` 1103-1127,
    `frame_audit` 1130-1158, `signal_measurements` 1161-1194, `qc`
    1197-1375 (30 gates), `main` 1378-1396
    (`--pre-render-only`, `--audio-only`, `--frames`, `--reuse-encoded`).
- `work/shorts-v11/render_v11.bat`: Blender
  `tools\blender-4.5.15-windows-x64\blender.exe`, `STORYLOOM_PROFILE=lean`
  (TAA8), 4 chunks των 864 frames, `--human-dir
  work\wifi-sensing-v5\human3d`, έξοδος `G:\storyloom-v11\frames`.
  Η σκηνή παραλείπει frame αν υπάρχει ήδη PNG >10 KB (`render_range`
  1496-1497), άρα αλλαγμένη σκηνή με ίδιο φάκελο frames θα ανακατέψει παλιά
  και νέα frames· το v12 χρειάζεται δικό του φάκελο frames.
- `work/shorts-v11/beats_v11.py` (218 γραμμές): `ANCHOR_WORDS` 16-44,
  `SHOTS` 48-138 (23 shots, υποκείμενο/είδος/λέξη/μετάβαση/αιτία),
  `LINE_VISUALS` 142-197, `EVENT_WORDS`/`NUMBER_VISIBLE_WORDS` 200-212.
  Αυτό είναι ιστορία/storyboard, όχι χαρακτήρας/σήμα.

## 6. Explainer και κλίμακες (προστατευμένα, αλλά γειτονικά)

- Ρεαλιστική κλίμακα (`build_set` 236-308): τραπέζι/κούπα ×0,45, router
  ×0,12 (0,28×0,16×0,04 m), RX ×0,22 (~0,21 m), `self.tx=(-1.45,0.12,1.14)`,
  `self.rx=(1.98,0.69,0.82)`. Αυτά τα δύο σημεία είναι η γεωμετρία του
  σήματος· αν μετακινηθούν, αλλάζει όλο το σήμα.
- Explainer μέσα στη μηχανή: `_exploded_base` 301-308 και `apply`
  964-990 (lid/PCB/SoC/heatsink/capacitors/eth στο V7-01, rx PCB/caps στο
  V7-06, δεμένα σε λέξεις), με camera zoom `SUBCAM` 721-732. Εκτός
  explainer segments οι μετατοπίσεις είναι μηδέν.
- Framing: `CAM` 694-718, `subject_box` 1377-1411, bands στο
  `v7_core.py:31-40` (cy 0,42-0,54· person 0,55-0,70 κ.λπ.). Αλλαγή ύψους
  χαρακτήρα ή μεγέθους σήματος μπορεί να σπάσει framing gates χωρίς να
  αλλάξει η κάμερα.

## 7. Tests και gates

- `pyproject.toml`: pytest τρέχει μόνο `python/` (82 αρχεία test)· τα
  `tests/` τρέχουν ρητά. Ruff: F821/F811/E9, με exclude `work/`.
- Σχετικά tests:
  - `tests/test_v11_voice.py`: script ίδιο με v10, groups καλύπτουν κάθε
    γραμμή μία φορά, recipe = επιλεγμένο sample, sanity αποτυγχάνει σε
    σπασμένα marks. Δείχνει στο `work/shorts-v11`.
  - `tests/test_v7_wifi.py`, `tests/test_v8_scale_animation.py`: δείχνουν
    στο `work/shorts-v7`, όχι στο v11. `tests/test_v6_wifi.py` στο
    `work/shorts-v6`. Άρα δεν υπάρχει test που να ελέγχει τη σκηνή v11
    καθαυτή· ελέγχονται οι ίδιοι αριθμοί στον παλιό φάκελο.
  - `tests/test_v9_story_architecture.py`, `tests/test_v7_core.py`,
    `tests/test_motivation_v5.py`: ιστορία/motivation, άθικτα.
- Gates μέσα στο pipeline:
  - `work/shorts-v11/gates_v7.py`: storyboard 23 shots (16-35), framing
    (38-80), signal measurements (83-115: field share 0,005-0,20, non-field
    ≤0,01, paths ≤1/payoff ≤4, core ≥3 px, όχι κυκλικό), gait (118-168:
    ύψος/cadence/stance/bob/sway/αναπνοή/lag/slide ≤8 mm/τηλεμεταφορές/
    breath-CSI corr ≥0,90), signal model (179-209: attenuation, CSI ακίνητο
    με ακίνητο σώμα, packets προς RX, Fresnel radius 0,2-0,9 m).
  - Pre-render gates ιστορίας: `storyloom/story_loops.py`,
    `visual_alignment.py`, `director.py`, `video_system_v7.py`,
    `motivation_v5.py`, `story_architecture.py` (μέσω `pre_render_gate`).
  - QC 30 gates (`make_v11.qc`): ανάλυση/διάρκεια/ήχος/LUFS/TP, REA
    word-sync/still, frame audit, visual regression έναντι v6fixed, HUD,
    captions==script, ASR, `gates_v7`.
- Αδυναμίες μέτρησης που πρέπει να ξέρει το v12:
  - `signal_measurements` (1161-1194) μετρά πραγματικά μόνο cyan share· τα
    `paths`, `core_px_1080=12`, `circular=False` είναι hardcoded (1192-1193).
    Αν το νέο σήμα δεν είναι cyan ή αλλάξει μονοπάτια, το gate θα μετρά
    λάθος πράγμα ή θα δηλώνει ψεύτικα περασμένο.
  - `probe_framing` δηλώνει `occlusion_frac=0.0` και competitors από τύπο
    (1467-1468), δεν μετρά pixels.
  - Τα gait gates είναι αναλυτικά πάνω στις σταθερές, όχι μέτρηση του
    render· νέο animation μπορεί να περάσει τα gates και να φαίνεται λάθος,
    ή το αντίστροφο. Χρειάζεται οπτικός έλεγχος stills/contact sheet.

## 8. Ελάχιστα σημεία αλλαγής — μόνο χαρακτήρας + σήμα

Ακολουθώντας το μοτίβο των εκδόσεων, το ασφαλές ελάχιστο είναι νέος φάκελος
`work/shorts-v12/` ως αντίγραφο του v11, με αλλαγές μόνο στα παρακάτω.
Έτσι το v11 μένει άθικτο για σύγκριση και τίποτα κοινό δεν αλλάζει.

### Χαρακτήρας (με σειρά προτεραιότητας)

1. `blender_scene_v12.py: build_body` (αντίστοιχο 601-636): ποιο asset/
   variant φορτώνεται, pose, walk clip, μαλλιά/υλικά, κλίμακα rig. Νέο
   asset μπαίνει σε δικό του `--human-dir`, όχι πάνω στο
   `work/wifi-sensing-v5/human3d/student.blend`.
2. `blender_scene_v12.py: apply` σώμα (αντίστοιχο 864-931): bob/sway/yaw/
   roll/lean, IK πόδια, idle/αναπνοή· εδώ μπαίνουν και όσα σήμερα λείπουν
   (χέρια, κεφάλι/βλέμμα, πρόσωπο) αν ζητηθούν, καλώντας τις υπάρχουσες
   συναρτήσεις του `human3d.py` χωρίς να αλλάξει η κοινή βιβλιοθήκη.
3. `v7_core.py` αντίγραφο, gait σταθερές (60-161, 284-322): μόνο αν
   αλλάξει rig/clip, με επανμέτρηση stature/cycle/step/phase offset.
4. Συγχρονισμός σκελετού/regions (σκηνή 456-485, 807-838, 1150-1200) μόνο
   όσο χρειάζεται για να ακολουθούν το νέο σώμα· η σημασιολογία τους
   (εκτίμηση, 24 regions) δεν αλλάζει.
5. Μόνο αν αλλάξει ύψος/αναλογίες: `subject_box` person (1379) και έλεγχος
   `CAM` track shots· αλλιώς κάμερα άθικτη.

### Σήμα (με σειρά προτεραιότητας)

1. `blender_scene_v12.py: apply` σήμα (αντίστοιχο 991-1143): ποια layers
   φαίνονται, πότε, με ποια ένταση· εδώ είναι και η απόφαση για τα σβηστά
   ray tubes (radius 0, 1044-1051) και τα νεκρά pulses/`set_pulse`.
2. `blender_scene_v12.py: build_set` αντικείμενα σήματος (331-343 CSI,
   430-517 beams/packet/joints/regions/Fresnel/particles) και υλικά
   (158-190): γεωμετρία/υλικό νέου σήματος, μέσα στη σκηνή v12, όχι στην
   κοινή `signal_explainer.py`.
3. `v7_core.py` αντίγραφο, μοντέλο σήματος (164-279): μόνο αν αλλάξει η
   φυσική/μαθηματική βάση (rays, attenuation, CSI, packets, Fresnel).
   Η αντιστοίχιση λέξη→μονοπάτι (σκηνή 1000-1038) και τα `field_shots`
   (1081-1083) μένουν ίδια αν δεν αλλάξει η ιστορία.
4. `make_v12.py: signal_measurements` (αντίστοιχο 1161-1194) και
   `gates_v12.py: validate_signal_measurements`: μόνο όσο χρειάζεται για
   να μετρούν το νέο σήμα αληθινά (χρώμα/paths/core), χωρίς χαλάρωση
   ορίων χωρίς μέτρηση.
5. `render_v12.bat` + φάκελος frames/εξόδου v12: μηχανική αλλαγή ονομάτων,
   ίδιο profile (Blender 4.5.15, lean TAA8, 4 chunks) εκτός αν αποδειχθεί
   άλλο με A/B.

### Τι δεν χρειάζεται να αλλάξει καθόλου

- `beats_v11.py` περιεχόμενο, `timing.json` τιμές, manifests: παράγονται
  ξανά ίδια από ίδια φωνή/anchors. Αντιγράφονται ως έχουν ή αναπαράγονται
  από το `make_v12 --pre-render-only` και ελέγχονται ότι δεν άλλαξαν.
- `make_v11.py` λογική εκτός ονομάτων έκδοσης/εξόδου/side-by-side βάσης:
  timing, manifests, audio, ASS/HUD, encode, QC μένουν ίδια.

## 9. Τι μένει άθικτο

- **Φωνή Kokoro Michael**: `voice_v11.py` (`VOICE="am_michael"`, `SPEED=1.0`,
  trim 80 ms, peak −1,5 dB, 7 paragraph groups 44-52, κανένα DSP) και
  `voice_synth.py` (τοπικό μοντέλο, respellings, exact marks). Καμία νέα
  σύνθεση δεν χρειάζεται για αλλαγή εικόνας· τα υπάρχοντα `voice-en.wav` και
  `word_marks-en.json` αρκούν. Καμία λήψη μοντέλου, κανένα hf.co.
- **Script**: `script/script-en.txt`, 27 γραμμές, byte-ίδιο από v9.
- **Ιστορία/αρχιτεκτονική**: loops, P1 plant/payoff, promise clock, HUD
  (`hud_dialogues`, `storyloom/story_architecture.py`), beats/shots,
  anchors, `LINE_VISUALS`, πηγές MIT/CMU/IEEE.
- **Υπότιτλοι**: `make_ass` στυλ/θέση/word-highlight, captions==script gate,
  κανένα soft stream.
- **Ήχος**: `sound_v7.py` (14 cues, 6 bed states, −14 LUFS), `storyloom/
  sound_v3.py`, `sound_v5.py`, mix χωρίς voice EQ. Ίδιοι anchors = ίδιο mix.
- **Κλίμακες/explainer**: ρεαλιστικά μεγέθη router/RX/επίπλων, zoom μέσα
  στη μηχανή V7-01/V7-06, exploded internals, γεωγραφία TX αριστερά /
  σώμα κέντρο / RX δεξιά / gateway foreground δεξιά.
- **Σκηνικό/φως/κάμερα**: δωμάτιο, υλικά, AgX grade, φώτα, `CAM`/`SUBCAM`,
  `SHOT_HIDE`, labels και οι λέξεις τους, έγγραφο/stamp, lab columns,
  condition plates, timeline, gateway/toggle.
- **Άλλα τέσσερα shorts**: GPS/radar/webcam/QR
  (`work/gps-blue-dot*`, `work/radar-candy*`, `work/first-webcam-coffee*`,
  `work/qr-car-factories*`, `work/shorts-next4/`, `work/shorts-v3/`) και ο
  κοινός πυρήνας `storyloom/` δεν αγγίζονται. Καμία δημοσίευση, κανένα
  merge, καμία επέκταση στα άλλα τέσσερα χωρίς κρίση του Θανάση στο Wi-Fi
  proof.
- **Παλιές εκδόσεις**: φάκελοι `work/shorts-v5` έως `work/shorts-v11` και οι
  έξοδοί τους μένουν ως ιστορικό/βάση σύγκρισης.

## 10. Παγίδες για την υλοποίηση v12

1. Ίδιος φάκελος frames = παλιά frames παραλείπονται σιωπηλά
   (`render_range` 1496-1497). Πάντα νέος φάκελος `G:\storyloom-v12\frames`.
2. Τα tests v6/v7/v8 δείχνουν σε παλιούς φακέλους· πράσινα tests δεν
   αποδεικνύουν τη σκηνή v12. Χρειάζεται test/gate που δείχνει στο v12 ή
   ρητός έλεγχος ότι οι αριθμοί δεν άλλαξαν.
3. Το signal gate μετρά cyan share και δηλώνει paths/core hardcoded· νέο
   σήμα άλλου χρώματος/μορφής θέλει νέα μέτρηση πριν κριθεί.
4. Σκελετός/regions είναι διαδικαστικά και σταθερά· δεν ακολουθούν μόνοι
   τους νέο σώμα.
5. Χέρια/πρόσωπο/βλέμμα δεν κινούνται σήμερα· «ρεαλιστικότερο animation»
   που αγγίζει μόνο πόδια αφήνει αυτό το κενό ορατό στα macro shots
   V7-09/V7-13.
6. Το `apply` τρέχει κάθε frame με caches depsgraph· νέα αντικείμενα
   σήματος/χαρακτήρα πρέπει να μπουν στις ομάδες απόκρυψης
   (`build_groups`/`SHOT_HIDE`) αλλιώς θα φαίνονται σε λάθος shots και θα
   κοστίζουν CPU σε κάθε frame.
7. Κοινές βιβλιοθήκες (`human3d.py`, `signal_explainer.py`, `storyloom/`)
   αλλάζουν μόνο με απόδειξη ότι η αλλαγή είναι κοινή ανάγκη· αλλιώς η
   αλλαγή ζει στον φάκελο v12.
