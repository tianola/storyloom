# Storyloom v7 — Code Map (read-only χαρτογράφηση, 2026-12-20)

Μέθοδος: μόνο ανάγνωση μέσω SSH/Python στο PC (`F:\AI-PROJECTS\longform-explainer`) και στο `G:\storyloom-v6fix\`. Καμία αλλαγή κώδικα, κανένα render, καμία δημοσίευση/push/merge. Όλα τα `file:line` αναφέρονται στο F: repo εκτός αν γράφει ρητά `G:`.

> Σημείωση πλήθους θεμάτων: η ανάθεση λέει «4 θέματα» αλλά απαριθμεί πέντε (dopamine loops, hawk-eye, visual alignment ανά λέξη, video-system tokens/lint, Blender Director patterns). Καλύπτονται και τα πέντε (§10.1–10.5).

---

## 0. Κρίσιμο συμπέρασμα: source of truth για το v6fixed είναι ΔΙΧΑΣΜΕΝΟ

Δεν υπάρχει ένα source of truth. Υπάρχουν δύο, με διαφορετικό ρόλο:

| Κομμάτι | Πού ζει | Απόδειξη |
|---|---|---|
| Committed v6 (storyboard, manifest, gates, core, make, cloud v1) | F: repo, branch `storyloom-remake`, HEAD `6fbf6bc` | `git log` §1· `work/shorts-v6/*` tracked, καθαρά στο status |
| Το πραγματικό **v6fixed** που renderαρίστηκε στο PC (lean profile, φωτεινότερη σκηνή, camera/labels/signal fixes) | **Μόνο στο `G:\storyloom-v6fix\`, εκτός git** | `G:work/shorts-v6/blender_scene_v6.py` 73.546 B / 1.393 γραμμές / sha256[:12] `6d99be3133ce` έναντι F: 63.053 B / 1.201 γραμμές / `f898da25580a`· diff **+297/−105 γραμμές** |
| Cloud worker νεότερης γενιάς (Blender 5.3.1, chunk mode, device probe) | Μόνο G: | `G:work/shorts-v6/cloud/render_shots.py` 15.436 B vs F: 7.474 B· `kaggle_run_v6.py` 11.241 B vs F: 2.461 B |
| `human3d.py` νεότερο αντίγραφο | Μόνο G: | G: `tools/blender/models/human3d.py` 61.173 B `1ee31ae8ead8` vs F: 60.464 B `449d48b5a30f` (tracked, καθαρό στο F:) |
| Ίδια αρχεία και στα δύο (hash ταυτόσημα) | F: = G: | `v6_core.py` `860afa04e78d`, `gates_v6.py` `980668916f6f`, `storyboard.json` `6b9604f11824`, `motivation-manifest.json` `60806cda814e`, `framing-probe.json` `d29068101d71`, `workflow/blender_signal/signal_explainer.py` `091edcca8ce4`, `signal_spec.py` `e66f60f18501`, `student.blend` `aa51f86c4b9b`, `Inter-Bold.ttf` `288316099b1e` |
| Encode του v6fixed (ASS word-highlight ×0,92, audio, mp4) | **Μόνο G:, χωρίς script** | `G:subs_wordhighlight_92.ass` δηλώνει στο header `(make_ass.py)` αλλά **δεν υπάρχει `make_ass.py` ούτε στο F: ούτε στο G:** (αναζήτηση ονόματος σε όλο το δέντρο)· δεν υπάρχει `make_v6.py` στο G:, ούτε encode `.bat`/`.py`. Μόνο το `G:render.bat` (frames) σώζεται. |

**Συνέπεια για v7:** πριν από οποιαδήποτε δουλειά v7 πάνω στη σκηνή, το G: delta πρέπει να μπει στο repo (απόφαση Θανάση — εδώ μόνο καταγράφεται). Αν το v7 ξεκινήσει από το F: HEAD, ξεκινά από την **προ-fix** σκηνή: σκοτεινότερη (exposure −0,55), RT on, χωρίς lean, χωρίς 3D labels, με ray tubes. Αν ξεκινήσει από G:, ξεκινά από κώδικα χωρίς ιστορικό, χωρίς tests και χωρίς encode script.

Τι ακριβώς άλλαξε το G: στη σκηνή (diff F:→G:, επιλεγμένα):
- Lean profile opt-in: `G:blender_scene_v6.py:35-39` `LEAN = os.environ.get('STORYLOOM_PROFILE','') == 'lean'`· TAA8/shadow4/res0.5/vol8/GI128-8/DOF off (`G::110-123`, `G::1130-1138`).
- Render profile v3: RT **off** (F: `use_raytracing=True` στο `blender_scene_v6.py:86-88`), motion blur off, persistent data, PNG compression 15 (`G::89-123`).
- Φωτεινότητα: exposure −0,55 → 0,0 (`G::146`), background 0,32 → 0,85, light energies ~×2 (`G::869-873` έναντι F: `~737-741`), signal emit 3,2/alpha 0,82 → 1,35/0,55, Fresnel density 0,045 → 0,10 (`G::968`).
- Signal: ray tubes μηδενισμένα — `r_a = 0  # audit fix: no line tubes` (`G::927`)· packet/particle μεγέθη αλλαγμένα.
- Camera: V6-01/V6-17/V6-21 reframed, track shots +V6-13/V6-14, συνεχόμενο push-in 6% + lens +4% σε κάθε shot (`G::691-697`), arrival dolly εξαιρεί V6-10/V6-23.
- Νέα 3D text labels μέσα στη σκηνή: CSI / IEEE 802.11bf / Wi-Fi Sensing / 3 TX / 3 RX (`G::483-487` περίπου, `_label(...)`).
- Region markers σε ανατομικές θέσεις (24 σημεία σώματος) αντί πλέγματος 4×6.
- CPU opts: hide/transform/RNA caches, shared meshes, inactive rigs `hide_viewport` (`G::187-197, 468-487, 770-814`).

---

## 1. Git κατάσταση

- Branch: `storyloom-remake`, HEAD `6fbf6bc` «Storyloom v6 Wi-Fi proof: 23-shot measured framing, IK gait/contacts, 3-layer signal, v6 gates, Kaggle benchmark/bundle (no PC render)». Remote: `origin https://github.com/tianola/storyloom.git`.
- Ιστορικό (νεότερο→παλαιότερο): `6fbf6bc` v6 · `27b95f8` v5 · `1bebd1a` v4 · `fefa847` v3 5 shorts · `e81d327` gaps v2 · `952e38d` gaps core · `43cf795` density + 4 shorts · `61ca28e` quality core + Wi-Fi final · `aa658e2` remake proof · `d48d4f3` remake core · `0dd773b` (tag `pre-remake-20261218`) keyframes A/B.
- HEAD commit: 16 αρχεία, +5.177 γραμμές — `docs/V6-GATES.md`, `tests/test_v6_wifi.py`, όλο το `work/shorts-v6/` (README, scene 1.201γρ, make 790γρ, core 392γρ, gates 208γρ, storyboard/manifest/sound-plan/framing-probe, cloud/*).
- Working tree: **764 entries** — 10 modified tracked (όλα Canada: `work/canada-ai-cyber*/qc/*.json`, `storyboard-en.json`, `vo/captions-en.srt/.vtt`, `words-en.json` κ.λπ.) και **754 untracked** (Canada fern qc/stills, shorts v2 anchors, character/scruff πειράματα, `.agents/`, `_scratch/`, `qc/`, `storyloom/sound_v5.py.bak-asr`, `tools/blender/assets/`, `work/wifi-sensing-v6/` κ.λπ.).
- Κρίσιμο: `work/shorts-v6/` και `storyloom/` είναι **καθαρά** (καμία τοπική τροποποίηση στο F:). Δηλαδή το v6fixed delta **δεν** είναι uncommitted αλλαγή στο repo — είναι μόνο στο G:.
- `work/wifi-sensing-v6/` στο F: είναι untracked και περιέχει μόνο cloud bundle: `cloud/storyloom-v6-bundle.zip` (17,1 MB), `bundle-manifest.json` (sha256 `5683f757…`, 24 entries — η F: έκδοση των αρχείων, π.χ. scene 63.053 B), `dataset/kernel-metadata.json`. Κανένα render/QC output v6 στο F:.
- Πολλά άλλα branches/worktrees υπάρχουν (claude/*, codex/episode-techniques, dashboard `20c84e1`, english-master, fern-grade-redesign, main `22c8b04` ahead 6) — εκτός scope, δεν αγγίχτηκαν.

---

## 2. Δομή `storyloom/` core modules

Όλα tracked. Γραμμές = μέγεθος αρχείου.

| Module | Γρ. | Ρόλος / κλειδιά σημεία |
|---|---|---|
| `config.json` + `config.py` | 322 / 97 | Κεντρικά tokens v3: palette, moves, sound, modes short/long (canvas/fps/wpm/hook/rhythm/caption), qc word-lock, quality/finish/depth, gates (narration/ASR/3D/captions/blender_anchor/REA). `config.py:17 load_config`, `:61 mode()`, `:68 validate_config` |
| `voice.py` | 120 | Words=ρολόι: `Word/Sentence`, `words_from_timing:45`, `wpm:83`, `hook_budget:94` |
| `plan.py` | 124 | `plan_from_words:79`, key-word ανά πρόταση `:68` |
| `moves.py` | 72 | Presets (`reveal/transform/anchor-pan/count-up/label-pin/push-in/world-cut/payoff` `:36-46`), bezier ease `:29`, `preset_timing:49` από config |
| `shots_v3.py` | 292 | Shot grammar: `SCALES/CAMERA_MOVES/TRANSITIONS/EXPLAINERS :29-33`, cycles `:78-83`, `plan_shots:92` (hook ≥3 shots/6s), `validate:180` |
| `captions.py` | 116 | Soft SRT από exact marks, `MAX_CHARS=42/MAX_LINES=2 :17-18`, `srt_tokens:107` |
| `captions_v3.py` | 270 | Burned bottom word-highlight: χρώματα `:30-33`, `CaptionConfig :54-66`, `chunk_phrases:86`, `render_caption:213`, `to_ass:238` |
| `narration_speed.py` / `narration_v3.py` | 211 / 334 | WPM measure/gate, `bind_events` (trigger word→exact mark), `recommend_speed:190` (v3), calibration power-law k≈1,75 (`narration_v3.py:36,57`) |
| `pronunciation.py` + `pronunciation-fixes.json` | 60 / — | TTS-input respellings μόνο, ίδιο token count (`pronunciation.py:2-8,38`) |
| `sound.py` | 46 | Cue sheet + loudnorm/check (γενικό) |
| `sound_v3.py` | 1.349 | Synth SFX/bed engine + μετρήσεις/gates: `Config:47`, LUFS/LRA/TP/onsets `:240-400`, `SFX_SPECS:591` |
| `sound_v4.py` / `sound_v5.py` | 254 / 282 | Episode-specific: bed schedule, cues, declared silences, `mix_v4:177` / `mix_v5:146`, `gates_v5:108`. **Wi-Fi-specific, hardcoded χρόνοι** |
| `motivation_v4/` (schema 188 + validator 795 + cli) | — | Γενικό motivation manifest schema/validator: event/cause/meaning/physics kinds, trigger_word+index έλεγχος (`validator.py:363-380`), zoom/dolly διάκριση (`:684-712`) |
| `motivation_v5.py` | 121 | Wi-Fi v5/v6 manifest gate: cause ≥40 chars, forbidden patterns, allowed labels/heroes, cuts≤6, peaks≤4, locked≥25%, fixtures R/P (`:10-121`) |
| `density.py` | 138 | Density contract gate: `CONTRACT:20`, `audit:49` (materials/set/anatomy/micro-anim/typography/sound/human/event-density/word-lock/loudness/dark/packaging) |
| `qc.py` | 236 | REA clean-room μέτρηση master: `analyze:62`, `gate:150` (word-lock median/within `:158-170`, hook events `:206-215`) |
| `qc_v3/` (gates 377 + engine 190 + measure 178 + templates) | — | 56 hard gates short+long, κατηγορίες narration/hook/motion/captions/visuals/sound/sync (`gates.py:377`) |
| `visual_gates_v3.py` | 285 | Ring score, visual thresholds, caption contrast/OCR readback (`:48,95,204,220`) |
| `three_d_gate.py` | 166 | 3D manifest/frame metrics gate (`THRESHOLDS:26`, `evaluate:100`) |
| `asr_gate.py` | 364 | faster-whisper WER gate: `PASS_MAX_WER=0.08 :48`, `DEFAULT_MODEL="base.en" :50`, `run_gate:289` |
| `finish.py` | 183 | Shared finishing: `Finisher:49` (grade/vignette/grain), gradient wall/plaster/dust `:152-183` |
| `render.py` | 261 | Smoke/anchor renderer PIL + loudnorm 2-pass (`render_smoke:170`, `_loudnorm_second_pass:214`) |
| `wifi.py` | 941 | Παλιός Wi-Fi episode renderer (PIL scene) — **όχι** η v6 διαδρομή |
| `packaging.py`, `cli.py` | 40 / 151 | Packaging check, CLI |

Εκτός `storyloom/`, σχετικά: `workflow/` (long-form: `style.json` 81,7 KB, `video_system.json`, `word_lock.py`, `fern_grade.py`, `render_profiles.py`, `blender_anchors.py`, `blender_signal/`), `tools/` (`video_system.py`, `qc_script.py` 53,7 KB, `word_marks.py`, `qc_frame_diff.py`, `blender/storyboard_beats.py` 83,5 KB, `blender/video_system_apply.py`, `blender/models/human3d.py` + `camera_plan.py`/`look.py`/`lighting.py`), `docs/` (ARCHITECTURE, DESIGN-BIBLE, DENSITY-SYSTEM, GAPS/V3/V4/V5/V6-GATES).

**Δύο παράλληλοι κόσμοι:** (α) long-form Canada/Fern (`workflow/` + `tools/` + `tools/blender/storyboard_beats.py`, video-system, style contract) και (β) shorts v3→v6 (`storyloom/` core + `work/shorts-vN/make_vN.py` + `work/shorts-v6/blender_scene_v6.py`). Το v6fixed ανήκει στον (β) και **δεν** χρησιμοποιεί video-system/style.json/render_profiles του (α) — επαληθεύτηκε με `git grep video_system`: καμία αναφορά σε `storyloom/` ή `work/shorts-v6/`.

---

## 3. Αρχεία v6 / v6fix (script, storyboard, manifests, captions, voice, sound, scene, make, frame_gate)

### 3.1 F: `work/shorts-v6/` (tracked, HEAD)
- `README.md` (72γρ) — scope, τι ήταν λάθος στο v5, measured probes, «not yet proven».
- `v6_core.py` (392γρ) — pure-Python single source: `FPS/DUR/WIDTH/HEIGHT :14-16`, 23 `SHOTS :30-78` (id/start/end/subject/kind/word/transition/cause), framing bands `:80-91`, gait `:125-372`, signal ray model `:236-348`.
- `blender_scene_v6.py` (1.201γρ) — η σκηνή (βλ. §0 για G: delta). Imports: `v6_core`, `workflow/blender_signal/signal_explainer as se`, `tools/blender/models/human3d` έμμεσα (`blender_scene_v6.py:24-31`). Word anchors hardcoded `W=dict(...) :37-47`.
- `make_v6.py` (790γρ) — orchestrator: `WORDS` anchors `:32-47`, `build_manifest:63`, `pre_render_gate:253`, `build_audio:307`, `render_frames:330`, `LABELS/HEROES :374-383`, `grade:386`, `overlay_and_encode:396`, `rea_measure:545`, `visual_regression:584`, `qc:617`, `publish_pack:708`, main `:773-790` (`--pre-render-only`, `--cloud-frames DIR`, `--force-frames`).
- `gates_v6.py` (208γρ) — `validate_storyboard:18`, `validate_framing_measurements:40`, `validate_signal_measurements:85`, `validate_gait:105`, `validate_signal_model:166`, `validate_all:199`.
- `storyboard.json` — 23 shots, geography, signal exaggerations· **παράγεται** από `make_v6.pre_render_gate:260-272` (γράφεται κάθε run).
- `motivation-manifest.json` — 75 events (visual 26, camera 18, sfx 14, music 6, cut 5, label 3, hero 3)· παράγεται από `build_manifest` + `pre_render_gate:258-259`.
- `sound-plan.json` — 14 cues + bed schedule + declared silences· παράγεται από `storyloom.sound_v5` (`make_v6.py:273-279`).
- `framing-probe.json` — measured framing rows από `--probe-framing`.
- `probe_gait.py` (100γρ) — depsgraph gait measurement χωρίς render.
- `cloud/` — `render_shots.py` (178γρ, Blender **4.5.15** `BLENDER_VER:22`), `kaggle_run_v6.py` (62γρ), `make_bundle_v6.py`, `README-CLOUD.md`.

### 3.2 Κληρονομημένα από v3/v5 (η πραγματική πηγή script/voice/captions)
Το v6 **δεν έχει δικό του script/voice/captions**. Όλα έρχονται από v3, αμετάβλητα (`make_v6.py:17` «Voice, sound, captions, grade, labels, heroes text: unchanged from v5», `work/shorts-v6/README.md:3-7`):
- Script: `work/wifi-sensing-v3/script/script-en.txt` — 25 γραμμές, 237 λέξεις («Your router has no camera, yet it can notice you moving.» … «Check whether motion sensing is enabled on your gateway.»).
- Voice: `work/wifi-sensing-v3/voice-en.wav` (72,34s) + per-line `vo/L01..L25-en.wav`, `vo/manifest-en.json` (voice `af_heart`, speed **1.327**, 24 kHz), `vo/word_marks-en.json`, `vo/word-marks-provenance-en.json`.
- Transcript/word timings: `work/wifi-sensing-v3/transcript.json` — 1 segment, 237 words με start/end (π.χ. Your 0,04–0,19, camera, 0,915–1,415). Αυτό διαβάζει το overlay (`make_v6.py:402-405`).
- Captions soft: `work/wifi-sensing-v3/captions-en.srt` — muxάρεται ως mov_text στο F: encode (`make_v6.py:471-476`) και αντιγράφεται στο OUT (`:481-483`).
- Sound: `storyloom/sound_v5.py` cues/bed/silences (`:16-47`) πάνω στο v3 voice (`make_v6.build_audio:310-318`).
- Human: `work/wifi-sensing-v5/human3d/student.blend` (ίδιο hash με G: αντίγραφο).
- v5 ενδιάμεσα: `work/shorts-v5/{make_v5.py,blender_scene_v5.py,motivation-manifest.json,sound-plan.json,storyboard.json}`, `work/wifi-sensing-v5/{mix-en.wav (73,041s), qc-v5.json, captions-en.srt, renders/silent.mp4, …}` + untracked asr/finish πειράματα.

### 3.3 G: `G:\storyloom-v6fix\` (εκτός git)
- `render.bat` — το μόνο σωσμένο render script (βλ. §8).
- `frames/f_0001.png … f_2189/f_2190/f_2191.png` — **2.191 frames** (= 73,041s × 30fps, στρογγυλοποιημένο).
- `wifi-v6-fixed-pc.mp4` 184,5 MB · `wifi-v6-fixed-pc-FULL.mp4` 113,0 MB · `wifi-v6-fixed-pc-preview.mp4` 36,1 MB (720×1280) · `wifi-v6-fixed-pc-contact.jpg`.
- `audio.m4a` 3,25 MB, AAC 48 kHz stereo, **73,041s** (unscaled mix).
- `subs_wordhighlight_92.ass` 31.016 B, 252 γραμμές — burned word-highlight, χρόνοι ήδη ×1/0,92 (τελευταίο cue 78,18–78,76s).
- `fonts/Inter-*.ttf` (6 αρχεία), `assets/makehuman/**` textures, `test/test2/test531/f_0031.png` (probe frames), `logs/chunk0-3.log` (**0 bytes** — άδεια, καμία απόδειξη χρόνων/σφαλμάτων από logs).
- `work/shorts-v6/{blender_scene_v6.py (G: έκδοση), v6_core.py, gates_v6.py, storyboard.json, motivation-manifest.json, framing-probe.json, cloud/{render_shots.py, kaggle_run_v6.py, README-CLOUD.md (μεγαλύτερο)}}` — **χωρίς** `make_v6.py`, `sound-plan.json`, `probe_gait.py`, `make_bundle_v6.py`.
- `work/wifi-sensing-v6/human3d/student.blend`, `tools/blender/models/human3d.py` (G: έκδοση), `workflow/blender_signal/{signal_explainer.py, signal_spec.py}` (ίδια με F:).
- Επίσης στο G: root: `blender-5.3.1/` + zip, `storyloom-v6-bundle.zip` — **δεν** χρησιμοποιήθηκαν στο PC render (το `render.bat` καλεί Blender 4.5.15 από F:).

### 3.4 frame_gate
Δεν υπάρχει module/αρχείο με όνομα `frame_gate` στο repo (`git grep frame_gate` → 0). Το πλησιέστερο:
- `tools/qc_frame_diff.py` — frame-diff QC still vs storyboard reference, report-only, δέχεται `--spec video-system-spec.json` (`:1-4`)· test `python/test_qc_frame_diff.py`.
- `storyloom/qc_v3/measure.py:57-105` motion metrics από frame diffs· `workflow/motion_measure.py` pure frame-difference series· `tools/qc_keyframes.py:233` lag-1 frame-diff peaks.
- Στο v6 make: `rea_measure` frame-diff p90 (`make_v6.py:545-581`) — μέτρηση, όχι ξεχωριστό gate αρχείο.

---

## 4. Υπάρχοντα gates (τι ελέγχεται, πού, με τι όρια)

| Gate | Πού | Τι / όρια (επιλεγμένα) | Τρέχει στο v6; |
|---|---|---|---|
| Motivation v5/v6 manifest | `storyloom/motivation_v5.py:18-71` + `make_v6.py:253-304` | cause ≥40 chars & όχι generic, word anchor υποχρεωτικό, visible event, forbidden (`ui_tick/gap-filler/trigger punch/hook punch…`), labels/heroes μόνο allowlist, sfx=14 & bed=6 (assert `make_v6.py:287-288`), cuts≤6, peaks≤4, locked≥25%, declared silences, anti-stack ανά λέξη· fixtures R (random) & P (pastel) **πρέπει να FAIL** (`motivation_v5.py:94-121`, `make_v6.py:297-303`) | Ναι, pre-render |
| Motivation v4 (γενικό) | `storyloom/motivation_v4/schema.py` + `validator.py` (795γρ) | cause/meaning/physics kinds, trigger_word+index == transcript, camera/cut/zoom αιτιολόγηση, zoom focal ≥1,25×, scale cut ≥1,5×, vague-phrase ban | Όχι στο v6 make (long-form/γενικό)· test `tests/test_motivation_v4.py` |
| Framing v6 | `work/shorts-v6/gates_v6.py:40-84`, bands `v6_core.py:80-91` | 23 shots contiguous 0–73,041s, subject/kind/word/cause, cuts≤6· size person 0,55–0,70H / object 0,50–0,75W / macro 0,70–0,95W / payoff 0,45–0,70H, cy 0,42–0,54, cx 0,30–0,70, occlusion≤0,10, competitors≤4, scale ratio p90/p10≥1,5· missing rows = FAIL | Ναι, με `framing-probe.json` |
| Signal v6 | `gates_v6.py:85-104,166-198` | signal pixel share 0,02–0,08, paths≤1 (payoff≤4), ray core≥3px@1080, circular banned· attenuation μονότονη με dB, still body⇒still CSI, packets TX→RX, Fresnel plausible | Μοντέλο ναι· **pixel μέτρηση όχι** — `signal-measurements.json` δεν υπάρχει, το QC το απαιτεί (`make_v6.py:683-684`) άρα F: QC **FAIL by design** μέχρι να μετρηθεί σε frames |
| Gait/contacts v6 | `gates_v6.py:105-165` | ύψος 1,65–1,85m, cadence 90–130, stance 0,55–0,65, bob/sway/breath/lag bands, analytic slide≤8mm, no teleport εκτός cuts, breath-CSI corr≥0,90 | Ναι (analytic)· depsgraph probe ξεχωριστά |
| Word-lock | `workflow/word_lock.py:90-201`, `storyloom/qc.py:158-170`, `density.py:118-119`, `config.json:168-172` | event→exact word mark· median target 100ms / warn-error 160ms, within 0,3s share target 90% / floor 80%· qc_v3 sync gates median≤80ms, within≥~100% (`qc_v3/gates.py:355-373`) | Έμμεσα (anchors hardcoded)· **όχι** ως ξεχωριστή μέτρηση στο `make_v6.qc` |
| Captions | `captions_v3.py:54-66,86-117`, `qc_v3/gates.py:186-228`, `make_v6.py:667-668` | bottom share≥98%, safe zone 0 violations, font≥15px@320, word-highlight≥95% cues, ≤5 λέξεις/cue (config ≤4), **tokens == script tokens**, contrast≥4,5 | Tokens==script ναι στο v6 QC· τα υπόλοιπα μόνο qc_v3 (δεν τρέχει στο make_v6) |
| ASR | `storyloom/asr_gate.py:48-50,289-328`, `make_v6.py:626-630,669-671` | base.en WER pass≤8% (γενικό)· **v6 QC αυστηρότερο: ≤4%** | Ναι, post-render |
| Narration speed | `narration_v3.py:61-186`, `config.json:69-72,254-261`, `make_v6.py:672-673` | short 190–200 wpm, ≥18 λέξεις/6s, ≥90/30s, first word≤0,2s· v6 QC 185–200 wpm σε DUR=73,041 | Ναι (wpm μόνο)· **σπάει στο v6fixed 79,38s** (βλ. §8) |
| REA | `make_v6.py:545-581,652-657`, `motivation_v5.py:73-92`, `config.json:308-317` | strength median≥16, changed p90≥16%, still 3–15%, max still≤1,2s (5fps 180×320 diffs) | Ναι, post-render |
| Visual regression | `make_v6.py:584-614,658-666` | mean lum 0,14–0,24, median lum≤0,20, dark≥40%, bright≤4%, pastel≤3%, sat≤0,16, detail≥0,8×v3 | Ναι, post-render |
| Audio | `sound_v5.gates_v5:108`, `sound_v3.gates:400`, `make_v6.py:642-651` | LUFS −14,3…−13,7, TP≤−1,0, LRA 2,8–5,0, corr 0,70–0,97, side/mid≥5%, cue stem levels, silences | Ναι |
| Density | `storyloom/density.py:20-138`, `docs/DENSITY-SYSTEM.md` | 12 gaps (materials/set/anatomy/micro/typography/sound/human/density/word-lock/loudness/dark/packaging), unmeasured=FAIL | Όχι στο make_v6 (άλλα shorts/long) |
| qc_v3 56 gates | `storyloom/qc_v3/gates.py:50-373` + templates short/long | narration/hook/motion/captions/visuals/labels/grade/sound/sync, όλα hard, κανένα warning | **Δεν τρέχει** στο make_v6 — το v6 QC είναι δικό του υποσύνολο (`make_v6.py:617-705`) |
| 3D / visual / caption-OCR | `three_d_gate.py`, `visual_gates_v3.py` | objects≥90, materials≥18, layers≥3, internal≥8, detail/colour bins, ring score, caption contrast/OCR | Όχι στο make_v6 |
| Script novelty/stakes | `tools/qc_script.py:236-466` | **warnings μόνο, ποτέ error**· novelty signals + stakes (character/risk/urgency/big question/head fake) ανά chapter/beat | Όχι στα shorts (long-form script QC) |
| Fern loops/rehook | `workflow/fern_grade.py:15-20,98-134` | loops≥3, max open 240s, rehook ανά chapter — **warnings** | Όχι στα shorts |
| Video-system lint | `tools/video_system.py:134-256,409-492` | required sections/fonts/palette hex+OKLCH, per-beat look/font/colour/timing/move, palette drift vs `style.json` = error | Όχι στα shorts (βλ. §10.4) |
| Frame-diff | `tools/qc_frame_diff.py`, `qc_v3/measure.py` | still vs reference / still-share / scene proxy | Μόνο REA εκδοχή στο v6 |

Συνοπτικά: το v6 pre-render gate είναι ισχυρό (motivation+framing+gait+signal-model+fixtures). Το post-render QC του make_v6 είναι **υποσύνολο** των qc_v3/density/3D gates και επιπλέον **απαιτεί αρχείο που δεν υπάρχει** (`signal-measurements.json`), οπότε με τον F: κώδικα το v6 δεν μπορεί να βγάλει PASS. Το G: v6fixed δεν έχει κανένα QC output (ούτε qc-v6.json, ούτε publish pack) — μόνο mp4/contact.

---

## 5. Πού ορίζονται look / fonts / colours / timing / moves / camera / sound

**Δεν υπάρχει ένα token source για τα shorts.** Υπάρχουν τρία στρώματα που επικαλύπτονται και εν μέρει διαφωνούν:

### 5.1 Κεντρικά (αλλά όχι δεσμευτικά για το v6 render)
- `storyloom/config.json:5-13` palette (`#0d0d0d/#f2efe9/#9a958c/#d9822b/#e0a458`), `:14-44` moves timing/easing, `:45-56` sound targets, `:57-166` modes, `:184-251` quality/finish/depth/typography, `:252-321` gates.
- `workflow/video_system.json` (long-form) — look `fern-minimal`, Inter fonts, palette hex+OKLCH, timing, elements, moves_by_cut. Canvas **1920×1080** — λάθος για shorts.
- `workflow/style.json` (81,7 KB, long-form) — palette/materials/lighting/camera/rhythm/hook/voice κ.λπ. Πηγή αλήθειας για video-system drift check (`tools/video_system.py:217-256`).

### 5.2 Scattered constants που πραγματικά καθορίζουν το v6fixed
| Τομέας | Ορισμός | Σημείωση |
|---|---|---|
| Canvas/fps/duration | `v6_core.py:14-16` (30fps, 73,041s, 1080×1920) **και** `make_v6.py:31` (ίδια, διπλή δήλωση) | Δύο πηγές, ίδιοι αριθμοί σήμερα |
| Shots/subjects/words/causes | `v6_core.py:30-78` | Η μόνη αληθινή «σκηνοθεσία» v6 |
| Framing bands | `v6_core.py:80-91` | — |
| Camera positions/lens | `blender_scene_v6.py:542-566` `CAM` table + `SUBCAM :569-…`, arrival dolly 0,45s `:594-604`, track shots | Hardcoded ανά shot, εκτός core· G: άλλαξε 3 shots + push-in |
| Competitor hiding | `blender_scene_v6.py` `SHOT_HIDE` (G::1143-…) / `apply_layers` | Per-shot λίστες |
| Word anchors (scene) | `blender_scene_v6.py:37-47` `W=dict(...)` | **Τρίτο** αντίγραφο χρόνων (μετά transcript + `make_v6.WORDS:32-47` + `sound_v5.CUES`) |
| Materials/colours 3D | `workflow/blender_signal/signal_explainer.py:39-42` (`ACCENT/WARM/SIGNAL_BLUE/SIGNAL_CYAN` linear), `mat():51`, `RIG` lights `:539`, builders `:598`· scene overrides `blender_scene_v6.py:~100-140` | AgX + Medium High Contrast `blender_scene_v6.py:94-95` (G::144-145), exposure F: −0,55 / G: 0,0 |
| Grade overlay | `make_v6.py:386-393` `grade()` (brightness 1,09, colour 0,36, contrast 1,26, unsharp, point curve) + `Finisher` vignette 0,14/grain 22 (`:400-401`) | Διαφωνεί με config quality (vignette 0,42/grain 24, `config.json:187-191`) |
| Captions burned (F:) | `captions_v3.py:30-66` χρώματα + geometry + Inter Bold | Accent pill `#d9822b` |
| Captions burned (G: v6fixed) | `G:subs_wordhighlight_92.ass` style `WordHi`: Inter **80px**, primary white, highlight `&H002EB0FF` (πορτοκαλί ~#FFB02E σε ASS ABGR), outline 5, MarginV 326, scale 112% στη λέξη | **Διαφορετικό σύστημα** από captions_v3 (72px, pill)· χωρίς generator script |
| Labels/heroes overlay | `make_v6.py:374-383` (κείμενο/χρόνοι/θέση/μέγεθος), σχεδίαση `:436-453`, hook question `:426-435`, progress bar `:458-459` | G: πρόσθεσε και 3D labels στη σκηνή — διπλό σύστημα labels αν τρέξει και το make overlay |
| Fonts | `captions_v3.py:35-47` (Inter-Bold candidates), `tools/fonts/Inter*.ttf`, G: `fonts/` αντίγραφα | Ίδιο αρχείο, δύο θέσεις |
| Moves/easing | `config.json:14-44` + `moves.py:36-72` | **Δεν χρησιμοποιούνται** από blender_scene_v6 (δικά του `seg/clamp/lerp :50-69`, dolly 0,45s) |
| Sound cues/bed | `sound_v5.py:16-47` (χρόνοι/word/LUFS/pan/peak), synth `sound_v3.py`/`sound_v4.py` | Wi-Fi hardcoded· sound-plan.json είναι παράγωγο |
| Signal look | `v6_core.py:236-348` (μοντέλο) + scene layers (Fresnel density F: 0,045 / G: 0,10, packets, tubes F: on / G: off) | Μοντέλο στο core, look στη σκηνή |
| Render profile | F: scene `:81-95` + `--samples` default 16 (`:1184`)· G: lean env + per-shot apply (`G::1125-1138`)· long-form `workflow/render_profiles.py` full TAA24/draft TAA12 | Τρία ασύνδετα profile συστήματα |

---

## 6. Narration: πώς γίνεται, πού είναι το atempo −8%

- Engine: **Kokoro-82M ONNX, voice `af_heart`**, local synth. Απόδειξη: `work/shorts-v3/make_v3.py:51 VOICE="af_heart"`, `:104-158 synth_voice()` — `tools/word_marks.py` `timed_engine(models/kokoro/kokoro-v1.0.onnx, voices-v1.0.bin)`, exact word marks από duration tensor, per-line wavs, manifest+provenance. Licence ledger: `make_v6.py:761`.
- Calibration: `make_v3.py:161-202 voice_calibrated()` — synth→measure→adjust, στόχος 191–199 wpm, per-line speed blending, **«Never time-stretch»** (`:165`). Ίδια αρχή: `narration_v3.py:134` «κατέβασε Kokoro speed, re-voice (όχι time-stretch)», `qc_v3/gates.py:58`.
- Wi-Fi v3/v6 voice: speed **1.327** σταθερό σε όλες τις γραμμές (`vo/manifest-en.json`), 237 λέξεις, voice 72,34s + tail → DUR 73,041s, ~195 wpm.
- Respelling: `storyloom/pronunciation.py` μόνο στο TTS input, captions/script κρατούν σωστή ορθογραφία.
- **atempo −8% (×0,92): δεν υπάρχει πουθενά στον κώδικα.** `git grep atempo` → 0 hits σε storyloom/work/tools/workflow/tests· `git grep 0.92` → κανένα σχετικό hit. Υπάρχει μόνο ως **αποτέλεσμα** στο G::
  - `audio.m4a` = 73,041s (αρχικό mix, ασυμπίεστο χρονικά).
  - Και τα τρία mp4 = **79,382s** ≈ 73,041 / 0,92 = 79,392 (διαφορά 10ms, frame rounding).
  - ASS χρόνοι ήδη κλιμακωμένοι ×1/0,92 (όνομα `_92`, τελευταίο cue 78,76s).
  - Άρα στο encode έγινε ταυτόχρονα video stretch (setpts ή fps reinterpretation) + audio atempo=0,92 + ASS burn με κλιμακωμένους χρόνους. Η εντολή **δεν σώζεται** πουθενά που ελέγχθηκε.
- Συνέπειες που πρέπει να ξέρει το v7: (α) παραβιάζει τον κανόνα «never time-stretch» του pipeline· (β) wpm πέφτει ~195→~179, κάτω από το gate 185–200 (`make_v6.py:673`) και 190–200 (config)· (γ) duration gate `|dur−73,041|<0,15` (`make_v6.py:639`) αποτυγχάνει· (δ) όλα τα word anchors/cues/bed χρόνοι ισχύουν πλέον μόνο μετά από ×1/0,92· (ε) gait/cadence/breathing/signal ταχύτητες επίσης επιβραδύνονται 8% (cadence 109→~100 spm, ακόμα εντός band).

---

## 7. Tests που υπάρχουν

- `pyproject.toml`: pytest `testpaths=["python"]`, ruff μόνο `F821/F811/E9`, exclude `work/assets/models`.
- **85 tracked test αρχεία**: 82 στο `python/test_*.py` (long-form/tools: captions, density, gaps, keyframes, qc_script, video_system, video_system_apply, render_profiles, word_marks, camera_moves, style_contract, fern_*, rollout_*, κ.λπ.) + 3 στο `tests/`.
- Σχετικά με v6/shorts:
  - `tests/test_v6_wifi.py` (122γρ, 9 tests): storyboard 23/contiguous/5 cuts, framing gate pass+reject-missing, signal bands, gait constants/slide, IK foot target, walk continuity, attenuation/CSI, breath-CSI corr, validate_all με probe. **Δεν** καλύπτει scene render, make overlay/encode, captions ASS, atempo, lean profile, G: delta.
  - `tests/test_motivation_v5.py` (30γρ): v5 manifest pass, fixture R/P fail.
  - `tests/test_motivation_v4.py` (15,8 KB): schema/validator, trigger word, zoom focal.
  - `python/test_v3_core.py`, `test_density_gate.py`, `test_gaps_gates.py`, `test_captions.py`, `test_asr_normalisation.py`, `test_video_system.py`, `test_video_system_apply.py`, `test_qc_frame_diff.py`, `test_camera_moves.py`, `test_word_marks.py`.
- Κενό: κανένα test τρέχει το `make_v6.py` end-to-end, κανένα δεν ελέγχει ότι storyboard/manifest/sound-plan στο repo == παράγωγα του make, κανένα δεν πιάνει drift F:↔G: ή transcript↔WORDS↔W↔CUES χρόνων.

---

## 8. Πώς έγινε το v6fixed render/encode και πώς ξανατρέχει

### 8.1 Frames (αποδεδειγμένο, σωσμένο script)
`G:\storyloom-v6fix\render.bat` αυτούσιο νόημα:
```bat
set STORYLOOM_PROFILE=lean
start "v6fix0" /min "F:\AI-PROJECTS\longform-explainer\tools\blender-4.5.15-windows-x64\blender.exe" -b --python "G:\storyloom-v6fix\work\shorts-v6\blender_scene_v6.py" -- --human-dir "G:\storyloom-v6fix\work\wifi-sensing-v6\human3d" --out "G:\storyloom-v6fix\frames" --range 1:548 --samples 16 > "G:\storyloom-v6fix\logs\chunk0.log" 2>&1
... chunk1: 549:1096, chunk2: 1097:1644, chunk3: 1645:2191 (ίδιες εντολές)
```
- **Blender 4.5.15** (F: tools), όχι 5.3.1. Eevee, 1080×1920 (defaults `G:blender_scene_v6.py:1370-1372`), 4 παράλληλες διεργασίες, chunks ~548 frames.
- `--samples 16` **δεν** σημαίνει TAA16 στο lean: η σκηνή το κόβει σε `min(samples,8)` (`G::1326,1341`) και per-shot `taa_render_samples = 8 if LEAN else 16` (`G::1135`). Άρα **TAA8**.
- Lean profile πλήρες: RT off, motion blur off, shadow 1 ray/4 steps/res 0.5, volumetric samples 8 (field shots) / 1 (λοιπά) tile 16, GI 128/8, DOF off, TAA reprojection on, persistent data, PNG compression 15 (`G::89-123,1125-1138`).
- Χωρίς `--factory-startup`/`-noaudio` στο G: bat (το F: make τα βάζει, `make_v6.py:358`).
- Αποτέλεσμα: 2.191 PNG `f_0001…f_2191`. Logs άδεια (0 B) — χρόνος render μη τεκμηριωμένος από αρχεία.

### 8.2 Encode (ανακατασκευή από metadata — η εντολή δεν σώζεται)
ffprobe στα G: mp4:
| Αρχείο | Video | Audio | Duration |
|---|---|---|---|
| `wifi-v6-fixed-pc.mp4` | h264 1080×1920 30fps, 18,39 Mbps | AAC 48k stereo 200 kbps | 79,382s |
| `wifi-v6-fixed-pc-FULL.mp4` | h264 1080×1920 30fps, 11,18 Mbps | ίδιο | 79,382s |
| `wifi-v6-fixed-pc-preview.mp4` | h264 720×1280 30fps, 3,47 Mbps | AAC 166 kbps | 79,382s |
| `audio.m4a` | — | AAC 48k stereo 354 kbps | 73,041s |

Τεκμηριωμένα συμπεράσματα (όχι εικασίες πέρα από αυτά):
1. Πηγή εικόνας τα 2.191 frames, πηγή ήχου mix 73,041s (ίδια διάρκεια με v5 `mix-en.wav`· το `audio.m4a` είναι AAC εκδοχή του).
2. Και εικόνα και ήχος επιβραδύνθηκαν ×0,92 (79,382s) και κάηκαν ASS word-highlight captions με κλιμακωμένους χρόνους. Το ASS header λέει ρητά: «Burn ONLY. Do not mux a soft subtitle stream».
3. Δεν υπάρχει soft subtitle stream στα mp4 (μόνο video+audio) — αντίθετα από F: make encode που muxάρει mov_text (`make_v6.py:472-476`).
4. Δύο 1080p encodes με διαφορετικό bitrate (18,4 vs 11,2 Mbps) — πιθανότατα δύο CRF/preset περάσματα· ποιο είναι «το» master δεν δηλώνεται πουθενά. Το preview είναι scale 720×1280.
5. **Άγνωστα/μη αναπαραγώγιμα από αρχεία:** ακριβές ffmpeg filtergraph (setpts/atempo/ass/fontsdir), grade/finish overlay (έγινε PIL grade+labels+heroes+hook όπως `make_v6.overlay_and_encode` ή καθαρό ffmpeg ass burn;), CRF/preset, loudnorm, faststart, BT.709 tags. Το ASS style (Inter 80, highlight #FFB02E, MarginV 326) **δεν** ταιριάζει με `captions_v3` (72px accent pill), άρα το encode **δεν** ήταν το F: `overlay_and_encode` ως έχει.

### 8.3 Πώς ξανατρέχει σήμερα (δύο διαδρομές, καμία πλήρης)
**Διαδρομή Α — committed F: (αναπαραγώγιμη, αλλά όχι v6fixed):**
```bat
.venv\Scripts\python.exe work\shorts-v6\make_v6.py --pre-render-only
.venv\Scripts\python.exe work\shorts-v6\make_v6.py --cloud-frames <DIR με f_*.png>
:: ή χωρίς --cloud-frames: τοπικό Blender 4.5.15, 4 chunks, --samples 16 (TAA16, RT on, exposure -0.55)
```
Παράγει `work/wifi-sensing-v6/{mix-en.wav, renders/silent.mp4 (libx264 medium CRF17), wifi-sensing-v6-en.mp4 (AAC 384k + mov_text), preview CRF20, contact/thumbnail/side-by-side, qc-v6.json}` (`make_v6.py:396-484,773-790`). QC θα FAIL χωρίς `signal-measurements.json`.

**Διαδρομή Β — G: v6fixed frames (αναπαραγώγιμη) + encode (μη σωσμένο):**
```bat
G:\storyloom-v6fix\render.bat
:: μετά: encode χειροκίνητα — frames + audio.m4a + subs_wordhighlight_92.ass, stretch x0.92
```
Για να ξαναβγεί **το ίδιο** mp4 χρειάζεται να ανακατασκευαστεί και να σωθεί το encode script (και το `make_ass.py`). Μέχρι τότε το v6fixed mp4 είναι artifact, όχι αναπαραγώγιμο build.

**Cloud διαδρομή (G: έκδοση):** `G:cloud/render_shots.py` Blender **5.3.1** linux, `--mode chunk/benchmark/probe/shots/device-probe`, profile string `1080x1920 pc-v5-profile taa16 eevee-rt-off…` (`:239`) αλλά scene lean το κόβει σε TAA8 αν τεθεί env· `G:cloud/kaggle_run_v6.py` chunk parallelism GPU×procs. Η F: cloud έκδοση είναι παλαιότερη (Blender 4.5.15, χωρίς chunk mode).

---

## 9. Χάρτης εξαρτήσεων v6 (μία ματιά)

```
script-en.txt (v3) ──Kokoro af_heart 1.327──> voice-en.wav + word_marks + transcript.json (237 words)
                                                    │              │                 │
                              sound_v5 cues/bed ────┘              │                 │
                                                    mix (73.041s)  │                 │
v6_core.SHOTS ──> storyboard.json + motivation-manifest.json       │                 │
       │                                                           ▼                 ▼
       └──> blender_scene_v6.py (CAM/SUBCAM/SHOT_HIDE/W anchors)  captions (PIL ή ASS)
                    │  Blender 4.5.15 Eevee lean TAA8 (G:)              │
                    └──> frames f_0001..2191 ──overlay/grade/encode──> mp4 (+atempo 0.92 στο G:)
gates: motivation_v5 + gates_v6 (pre) · REA/visual/ASR/audio/captions==script (post, make_v6.qc)
```

---

## 10. Τα πέντε θέματα v7: υπάρχουσα κάλυψη, κενό, ακριβές σημείο προσθήκης

### 10.1 Dopamine loops στο script (stakes / big question / head fake / re-hook / open loops)
- **Υπάρχουσα κάλυψη:**
  - Long-form script QC: `tools/qc_script.py:236-364` novelty+stakes signals (character/risk/urgency/**big question**/**head fake**) ανά chapter/beat — αλλά **warnings μόνο** (`:381-382,448-466`), για chapters/beats long-form, όχι shorts script.
  - Fern retention: `workflow/fern_grade.py:20` loops config (min 3, max open 240s, rehook ανά chapter), `:98-134` warnings· `workflow/style.json:192,798-857` hook kinds/shapes («micro open loops»), stakes≤20s.
  - Shorts hook gates: `config.json:73-83` (first word≤0,2s, ≥18 λέξεις/6s, contradiction/question/answer-key≤6s, events≥3/6s), `qc_v3/gates.py:87-123`, `voice.hook_budget:94`.
  - Το ίδιο το Wi-Fi script έχει έμμεση δομή (contradiction L01, negations L02/L09, turn L10 «But researchers pushed much further», caveat L15-L17, thesis L23-L24, CTA L25) και bed states σηματοδοτούν turns (`sound_v5.py:14-17`) — αλλά **πουθενά δηλωμένο ως loops**.
- **Κενό:** κανένα loop ledger για shorts (open/close/rehook ανά γραμμή με word anchor), κανένας έλεγχος ότι κάθε open loop κλείνει ή re-hookάρεται, καμία σύνδεση script structure ↔ storyboard/manifest/sound peaks. Το qc_script δεν τρέχει ποτέ πάνω σε `script-en.txt` των shorts.
- **Ακριβές σημείο προσθήκης:** νέο pure module δίπλα στο core, π.χ. `storyloom/loops.py` (ledger schema: loop_id, open_word/open_t, question, stakes, head_fake, close_word/close_t, rehooks[]) + validator· δεδομένα ανά επεισόδιο δίπλα στο script (π.χ. `work/wifi-sensing-v3/script/loops.json` ή στο v7 episode dir)· κλήση από `make_v6.pre_render_gate` μετά το motivation gate (`make_v6.py:280-296`) και test στο `tests/`. Επαναχρησιμοποίηση σημάτων από `tools/qc_script.py:253-334` αντί αντιγραφής — αλλά εκεί είναι warnings· για shorts πρέπει απόφαση αν γίνεται hard gate.

### 10.2 Hawk-eye (broad-to-narrow / πού κοιτάει το μάτι)
- **Υπάρχουσα κάλυψη:**
  - Framing v6 είναι το πλησιέστερο: ένα subject/shot, cy/cx bands, size bands, competitors≤4, scale ratio≥1,5 (`v6_core.py:80-91`, `gates_v6.py:40-84`), measured probe 23/23 (`work/shorts-v6/README.md:50-52`).
  - Shot scale grammar: `shots_v3.py:29-33,78-83` (ECU/CU/MS/WS/XWS/MACRO/DIAGRAM + cycles), motivation_v4 shot_scale/camera_zone/focal_mm (`schema.py:130,187`).
  - Gaze ανθρώπων (όχι θεατή): `tools/blender/models/human3d.py:514-630 gaze()`, `storyboard_beats.py:633-686,1091-1115` gaze report.
  - Focal hierarchy long-form: `tools/blender/techniques/lighting.py:215-403`, `docs/DESIGN-BIBLE.md:64`.
  - `git grep hawk|saliency|eye-track|fixation` → **0** σχετικά hits.
- **Κενό:** καμία έννοια «πρώτο σημείο που πιάνει το μάτι» ανά shot (saliency/contrast/motion onset), καμία broad→narrow αλληλουχία ως δηλωμένη καμπύλη (τα 23 shots έχουν kind αλλά κανείς δεν ελέγχει τη σειρά μεγεθών ως αφήγηση), κανένας έλεγχος ότι το ονομαζόμενο αντικείμενο είναι και το πιο salient όταν ονομάζεται, καμία μέτρηση σε rendered frames (μόνο projection probe + object-index masks που λείπουν).
- **Ακριβές σημείο προσθήκης:** επέκταση `v6_core.SHOTS` tuple με πεδία `eye_target`/`scale_intent` (ή παράλληλο dict στο core) + νέος validator στο `gates_v6.py` δίπλα στο `validate_framing_measurements:40` (σειρά kind/size ως broad-narrow καμπύλη, άλμα μεγέθους ανά μετάβαση) + μέτρηση saliency/mask στο post-render QC δίπλα στο `visual_regression` (`make_v6.py:584-614`), τροφοδοτώντας το ίδιο `signal-measurements.json`-style αρχείο που ήδη λείπει. Camera υλοποίηση παραμένει `CAM/SUBCAM` στη σκηνή.

### 10.3 Visual alignment ανά λέξη (η εικόνα δείχνει αυτό που λέγεται, όταν λέγεται)
- **Υπάρχουσα κάλυψη — η ισχυρότερη από τα πέντε:**
  - Exact word marks από Kokoro duration tensor (`make_v3.py:104-158`, `tools/word_marks.py`), transcript 237 λέξεων με start/end.
  - Κάθε shot δεμένο σε naming word (`v6_core.py:30-78` πεδίο word + cause), κάθε manifest event σε word anchor (`make_v6.py:54-60,63-241`), motivation gate απαιτεί word anchor + visible event (`motivation_v5.py:28-31`).
  - SUBCAM sub-framings «each on its naming word» (`blender_scene_v6.py:567-569`), labels/heroes σε word χρόνους (`make_v6.py:374-383`), sound cues σε word anchors (`sound_v5.py:30-45`).
  - Word-lock μέτρηση: `workflow/word_lock.py:175-201`, `qc.py:158-170`, density/qc_v3 sync gates (median≤80-160ms, within 0,3s).
  - Captions word-highlight συγχρονισμένα (PIL `captions_v3.py:106-117`, ASS G: ανά λέξη).
- **Κενό:** alignment δηλώνεται ανά **shot/event**, όχι ανά **λέξη**: από 237 λέξεις, μόνο ~40 anchors χρησιμοποιούνται (`make_v6.WORDS`, scene `W`, cues). Καμία κάλυψη/μέτρηση «τι ποσοστό λέξεων-ουσιαστικών/ρημάτων έχει ορατό αντίστοιχο τη στιγμή που ακούγεται», κανένας έλεγχος ότι το subject είναι **ορατό/αναγνωρίσιμο** στο frame της λέξης του (μόνο projection probe σε μία στιγμή ανά shot, `blender_scene_v6.py:1088-1100`), τριπλή αντιγραφή χρόνων (transcript/WORDS/W/CUES) χωρίς drift test, και το ×0,92 stretch σπάει όλους τους απόλυτους χρόνους χωρίς ενημέρωση κανενός anchor αρχείου.
- **Ακριβές σημείο προσθήκης:** alignment ledger παραγόμενο από transcript + SHOTS + manifest (word_index → expected visible subject → shot) σε νέο `storyloom/alignment.py` ή επέκταση `gates_v6.py`· pre-render έλεγχος κάλυψης/χρόνων στο `pre_render_gate` (`make_v6.py:253-304`) με **μία** πηγή χρόνων (transcript) αντί hardcoded dicts· post-render δειγματοληπτικός έλεγχος ορατότητας (object-index masks στα frames της λέξης) δίπλα στο signal measurement που ήδη απαιτείται (`make_v6.py:677-684`). Πρώτα όμως απόφαση για το 0,92: είτε anchors κλιμακώνονται παντού από μία σταθερά, είτε re-voice σε χαμηλότερο Kokoro speed.

### 10.4 Video-system tokens / lint
- **Υπάρχουσα κάλυψη:**
  - Πλήρες σύστημα long-form: `workflow/video_system.json` (look/fonts/palette hex+OKLCH/timing/elements/moves_by_cut), `tools/video_system.py` validator+generator+lint (`:134-256,355-492`), palette drift vs `style.json` = error, per-beat spec, freshness check (`:382-408`), Blender apply `tools/blender/video_system_apply.py` + `storyboard_beats.py:1446-1484`, render-spec gate `tools/qc_render_spec.py`, tests `python/test_video_system*.py`. Τεκμηρίωση `workflow/video_system.md:1-72`.
  - Shorts tokens: `storyloom/config.json` (§5.1) + `moves.py` presets.
- **Κενό:** το video-system **δεν αγγίζει τα shorts**: canvas 1920×1080, fern-minimal look, καμία αναφορά από `storyloom/`/`work/shorts-v6/`, lint «not wired into any QC gate» (`workflow/video_system.md:25-27`). Τα shorts tokens είναι διάσπαρτα (§5.2) και εν μέρει αντιφατικά (grade/finish/captions F: vs G:, DUR διπλό, anchors τριπλά). Κανένα lint δεν πιάνει hardcoded χρώμα/μέγεθος/χρόνο στη σκηνή ή στο make.
- **Ακριβές σημείο προσθήκης:** είτε (α) shorts profile μέσα στο υπάρχον σύστημα (`workflow/video_system_shorts.json` 1080×1920 + επέκταση `tools/video_system.py` resolve/lint να δέχεται shorts storyboard από `v6_core.SHOTS`), είτε (β) `storyloom/tokens.py`/`tokens.json` που καταναλώνουν scene+make+captions+sound και lint test που σκανάρει για literals εκτός tokens. Σημείο σύνδεσης: `make_v6.pre_render_gate` (fail πριν render) + `tests/test_v6_wifi.py` επέκταση. Απόφαση αρχιτεκτονικής πρώτα — τα δύο συστήματα (config.json vs video_system.json vs style.json) ήδη επικαλύπτονται.

### 10.5 Blender Director patterns (camera/shot direction ως επαναχρησιμοποιήσιμο σύστημα)
- **Υπάρχουσα κάλυψη:**
  - Shorts v6: `CAM` table (pos/look/lens ανά shot), `SUBCAM` word-triggered sub-framings, arrival dolly 0,45s, track shots, hard cuts ≤6, `SHOT_HIDE` competitor hiding, `--probe-framing` projection gate (`blender_scene_v6.py:537-604,1053-1100,1185-1189`· G: +continuous push-in, +track V6-13/14).
  - Long-form director: `tools/blender/storyboard_beats.py` (83,5 KB — beats, shots, gaze, framing report `--check :1372,1524-1553`), `tools/blender/models/camera_plan.py` (hold/drift/check_move), `models/look.py:536-672` (camera+track-to), `techniques/lighting.py` focal hierarchy, `workflow/blender_anchors.py` parallax dolly, video-system camera moves (`slow-linear-drift/hold-with-drift/quick-cuts`).
  - Shot grammar αφηρημένα: `shots_v3.py` scales/moves/transitions/explainers + validate, `moves.py` presets, motivation_v4 camera reasons (reveal/follow/detail, `schema.py:88-108`).
- **Κενό:** κανένας κοινός «Director» — τρεις ασύνδετες υλοποιήσεις (v6 CAM table hardcoded στη σκηνή, storyboard_beats long-form, shots_v3 planner που το v6 δεν χρησιμοποιεί). Camera αποφάσεις v6 δεν παράγονται από κανόνες (subject kind/size band/word) αλλά είναι χειροκίνητες συντεταγμένες· αλλαγή subject = χειροκίνητο reframe + probe. Κανένα pattern library με ονόματα/παραμέτρους για shorts (arrival/track/push/subcam υπάρχουν ως κώδικας, όχι ως δηλωμένα patterns με gates).
- **Ακριβές σημείο προσθήκης:** εξαγωγή του director από τη σκηνή σε pure module δίπλα στο core (π.χ. `work/shorts-v6/director.py` ή `storyloom/director.py`): patterns ως δεδομένα (arrival_dolly/track/push_in/subcam_on_word/hard_cut με παραμέτρους χρόνου/easing/απόστασης από tokens §10.4), CAM table παραγόμενο/ελεγμένο από SHOTS+framing bands, η σκηνή μόνο εκτελεί. Gates στο `gates_v6.py` (pattern ανά shot δηλωμένο, διάρκεια/ταχύτητα κάμερας εντός ορίων, cut μόνο σε world-change). Επαναχρησιμοποίηση ιδεών από `camera_plan.py`/`storyboard_beats` framing report αντί νέας εφεύρεσης.

---

## 11. Ρίσκα / ανοιχτά που επηρεάζουν v7 (καταγραφή, όχι αποφάσεις)

1. **G: delta εκτός git** — η καλύτερη σκηνή υπάρχει μόνο σε ένα αντίγραφο εκτός repo, με άδεια logs και χωρίς encode script. Πρώτο βήμα v7 λογικά: εισαγωγή στο repo με diff review (απόφαση Θανάση).
2. **Encode μη αναπαραγώγιμο** — `make_ass.py` λείπει, ffmpeg εντολή λείπει, δύο master υποψήφια (18,4 vs 11,2 Mbps) χωρίς δήλωση ποιο είναι τελικό.
3. **×0,92 stretch** αντίκειται σε κανόνα pipeline και σπάει wpm/duration gates και όλους τους απόλυτους χρόνους. Αν η επιβράδυνση είναι επιθυμητή, ο δρόμος του pipeline είναι re-voice χαμηλότερου Kokoro speed + νέα marks/anchors.
4. **QC δεν μπορεί να περάσει** με F: κώδικα (`signal-measurements.json` λείπει) και το G: mp4 δεν έχει κανένα QC. Κανένα «PASS» δεν τεκμηριώνεται για το v6fixed από αρχεία.
5. **Τριπλές/διπλές πηγές χρόνων και tokens** (§5.2) χωρίς drift tests.
6. Working tree με 754 untracked — εύκολο να χαθεί δουλειά ή να μπερδευτεί source of truth (όπως έγινε με G:).
7. Blender έκδοση διχασμένη: PC render 4.5.15, cloud G: 5.3.1, F: cloud 4.5.15, long-form render_profiles μετρημένα σε 4.5.15. Ίδια σκηνή σε δύο εκδόσεις = πιθανή οπτική διαφορά χωρίς A/B καταγραφή στα αρχεία που ελέγχθηκαν.
