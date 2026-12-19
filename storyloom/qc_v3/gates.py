"""Storyloom v3 gate registry — κοινός πυρήνας short+long, ΟΛΑ hard gates.

Κανόνας Θανάση 19/12/2026: ποιότητα πάνω από ταχύτητα, acceptance criteria
= hard gates με μέτρηση, ποτέ warnings. Στο v3 final profile δεν υπάρχει
severity warn: κάθε gate περνάει ή κόβει (exit 1). Λειπόμενη μέτρηση =
FAIL MISSING_MEASUREMENT, ποτέ PASS.

Αριθμοί ζουν ΜΟΝΟ στα templates/short.json + templates/long.json (μία πηγή
ανά format, ίδιος κώδικας). Εδώ ζουν: metric, σύγκριση, πηγή ορίου, fix.

source_type:
  measured — REA Keyframes dataset (storyloom-rea/outputs/dataset.csv, n=12)
             ή μετρημένα δικά μας masters/fixtures (v2, Blender anchors, ASR)
  feedback — ρητή προτίμηση Θανάση 19/12/2026 (storyloom-v3-plan)
  policy   — μηδενική ανοχή από σχεδιασμό (π.χ. flat 2D hero, safe zone)
  plan     — acceptance στόχος v3 χωρίς ακόμη μετρημένη κατανομή· δηλώνεται
             ως τέτοιος, αλλά στο final profile κόβει όπως όλα (κανόνας
             Θανάση)· αλλαγή μόνο με μέτρηση + γραπτό λόγο, ποτέ σιωπηλά.
"""
from __future__ import annotations

from dataclasses import dataclass

BOTH = ("short", "long")
SHORT = ("short",)
LONG = ("long",)


@dataclass(frozen=True)
class Gate:
    id: str
    category: str
    formats: tuple
    metric: str          # dotted path στο manifest["metrics"]
    kind: str            # min|max|max_exclusive|range|max_abs_deviation_from
    threshold_key: str
    unit: str
    source: str
    source_type: str
    rationale_el: str
    fix_el: str


def _g(id, cat, fmt, metric, kind, key, unit, source, stype, why, fix):
    return Gate(id, cat, fmt, metric, kind, key, unit, source, stype, why, fix)


GATES: tuple[Gate, ...] = (
    # ---------- narration ----------
    _g("narration.wpm", "narration", BOTH, "narration.wpm", "range", "wpm_range",
       "wpm",
       "Feedback Θανάση 19/12: ~10% πιο αργά από Wi-Fi v2 216,3 → ~195, ζώνη "
       "190–200 (καταργεί το ≥211 του v2). REA ws_wpm_speech median 211,3, "
       "εύρος 188,1–226,3 — η ζώνη είναι προτίμηση, όχι αντιγραφή REA. "
       "Long: Fern median 164,5 → 155–175 (αμετάβλητο).",
       "feedback",
       "Λέξεις/λεπτό επί διάρκειας βίντεο (φωνή+tail), όπως μετρήθηκε το 216,3.",
       "Re-voice σε βαθμονομημένο Kokoro speed (synth→measure→adjust), ποτέ resample."),
    _g("narration.words_first_6s", "narration", SHORT, "narration.words_first_6s",
       "min", "words_first_6s_min", "λέξεις",
       "Παράγωγο ζώνης 190–200wpm: 19–20 λέξεις/6s· όριο 18 αφήνει μία ανάσα. "
       "REA hook_words_first_6s median 21,5 στα 211wpm (κλιμακωμένο ≈19,8).",
       "feedback",
       "Λέξεις με έναρξη <6s από exact word marks.",
       "Πυκνότερο hook script, πρώτη λέξη 0,0–0,2s, χωρίς εισαγωγή."),
    _g("narration.first_word", "narration", BOTH, "narration.first_word_s",
       "range", "first_word_s_range", "s",
       "Short 0,0–0,2s (Keyframes, v2 μετρημένο 0,04s)· long 1–4s (Fern 1,1–4,2s).",
       "measured", "Χρόνος πρώτης λέξης.", "Cold open in medias res."),
    _g("narration.asr_wer", "narration", BOTH, "narration.asr_wer_pct", "max",
       "asr_wer_pct_max", "% WER",
       "ASR gate 19/12: base.en per-utterance, καθαρά masters 2,87–7,63%, "
       "webcam 9,64% WARN τότε → στο v3 hard ≤8% (καμία WARN ζώνη). Fixtures "
       "0,0% / 90,9%. Πιο αργή φωνή 190–200 βοηθάει την καταληπτότητα.",
       "measured",
       "WER faster-whisper base.en vs ground-truth script στο τελικό mix.",
       "Pronunciation respellings (μόνο TTS input), prosody ανά γραμμή, voice +1–2dB, re-run."),
    _g("narration.pitch_shift", "narration", BOTH, "narration.pitch_shift_semitones",
       "max_abs_deviation_from", "pitch_shift_target", "ημιτόνια",
       "Narration-speed 19/12: Kokoro speed re-voice +0,09 ημιτόνια (φυσικό), "
       "naive resample +9% ≈ +1,5 (chipmunk). Όριο ±0,5 ανάμεσα, με περιθώριο.",
       "measured",
       "F0 median shift vs βασική φωνή· φυσική prosody, όχι chipmunk.",
       "Re-synth με speed, ποτέ time-stretch/resample της φωνής."),

    # ---------- hook 0–6s ----------
    _g("hook.object_frame0", "hook", BOTH, "hook.object_frame0", "min",
       "bool_required", "0/1",
       "Feedback/πλάνο v3 §6: αντικείμενο στο frame 0. Declared storyboard audit.",
       "feedback", "Το hook αντικείμενο ορατό στο πρώτο καρέ.",
       "Ξαναστήσιμο frame 0: αντικείμενο+αντίφαση, όχι τίτλος/λογότυπο."),
    _g("hook.contradiction_by", "hook", BOTH, "hook.contradiction_by_s", "max",
       "contradiction_by_s_max", "s",
       "Πλάνο v3 §6: αντίφαση 0–6s short· long stakes ≤20s/promise ≤30s (skill §4).",
       "feedback", "Χρόνος που δηλώνεται η αντίφαση του hook.",
       "Αντίφαση στην πρώτη πρόταση, δεμένη σε λέξη."),
    _g("hook.question_by", "hook", BOTH, "hook.question_by_s", "max",
       "question_by_s_max", "s",
       "Πλάνο v3 §6: ερώτηση μέσα στο hook 0–6s short· long ≤30s.",
       "feedback", "Χρόνος ερώτησης hook.", "Ερώτηση πριν κλείσει το hook παράθυρο."),
    _g("hook.answer_on_word", "hook", BOTH, "hook.answer_on_word", "min",
       "bool_required", "0/1",
       "Πλάνο v3 §6: απάντηση πάνω στη λέξη (event εντός 0,3s της λέξης-απάντησης, "
       "declared audit με exact word marks).",
       "feedback", "Το visual της απάντησης πέφτει στη λέξη της.",
       "at_word binding στο storyboard, έλεγχος word-sync."),
    _g("hook.events_6s", "hook", SHORT, "hook.events_6s", "min",
       "hook_events_6s_min", "events",
       "REA hook_events_first_6s median 2, max 5· v3 δομή (αντικείμενο+αντίφαση+"
       "ερώτηση/απάντηση) απαιτεί ≥3 beats — feedback πάνω από REA median.",
       "feedback", "Οπτικά events στα πρώτα 6s.",
       "Τρία hook beats δεμένα σε λέξεις, όχι ένα αργό reveal."),
    _g("hook.events_12s", "hook", SHORT, "hook.events_12s", "min",
       "hook_events_12s_min", "events",
       "REA hook_events_first_12s median 4, max 7· v3 over-extra ≥5.",
       "feedback", "Οπτικά events στα πρώτα 12s.", "Πύκνωμα beats 6–12s."),
    _g("hook.shots_first_min", "hook", LONG, "hook.shots_first_min", "min",
       "hook_shots_first_min_min", "shots",
       "Fern πρόσφατο 37–38 shots/1ο λεπτό, παλαιότερο 14–20· στόχος ≥18 (skill §3).",
       "measured", "Shots στο πρώτο λεπτό long.", "Πυκνότερο hook, transforms με πληροφορία."),
    _g("hook.promise", "hook", BOTH, "hook.promise_s", "max", "promise_s_max", "s",
       "Promise gate skill §4: υπόσχεση τίτλου ≤30s.", "measured",
       "Χρόνος εκπλήρωσης υπόσχεσης packaging.", "Αλλάζει τίτλος ή hook, όχι η αλήθεια."),

    # ---------- motion / ακινησία ----------
    _g("motion.scenes_per_min", "motion", BOTH, "motion.scenes_per_min", "min",
       "scenes_per_min_min", "σκηνές/min",
       "Feedback: πολλές περισσότερες σκηνές, κάθε πρόταση δική της εικόνα. "
       "Στα 195wpm πρόταση ~13 λέξεων ≈4s → ~15–26 προτάσεις/min· όριο 20 "
       "short = σχεδόν κάθε πρόταση νέα σκηνή. Long 8 = κάτω όριο cuts Fern. "
       "Σκηνή = νέο visual setup (cut ή πλήρες transform), declared audit.",
       "feedback", "Διακριτές σκηνές ανά λεπτό.",
       "Νέα σκηνή ανά πρόταση· explainer μηχανισμοί που ανοίγουν."),
    _g("motion.cuts_per_min", "motion", BOTH, "motion.cuts_per_min", "range",
       "cuts_per_min_range", "cuts/min",
       "REA cuts_per_min median 5,79, mean 8,10, max 18,69· feedback ζητά cut "
       "scenes → short ≥6 (πάνω από REA median), ceiling 20. Long 8–20 (Fern). "
       "Από known cutlist, ποτέ detector ως πηγή αλήθειας (detector = cross-check).",
       "feedback", "Κοπές ανά λεπτό.", "Cut scenes με νέα πληροφορία ανά κοπή."),
    _g("motion.events_per_min", "motion", BOTH, "motion.events_per_min", "min",
       "events_per_min_min", "events/min",
       "REA events_per_min median 18,86, εύρος 11,91–21,38· v3 hard ≥18 short "
       "(κοντά στο median, όχι το παλιό ελάχιστο 15). Long ≥12 (REA min).",
       "measured", "Οπτικά events (reveal/transform/label/count/camera) ανά λεπτό.",
       "Ένα γεγονός ανά πρόταση, δεμένο σε λέξη."),
    _g("motion.camera_move_share", "motion", BOTH, "motion.camera_move_share_pct",
       "min", "camera_move_share_pct_min", "% χρόνου",
       "Feedback: «κάμερα συνεχώς σε κίνηση», zoom-ins/optics. Χωρίς REA στήλη — "
       "declared audit από camera tracks: % διάρκειας με pan/zoom/dolly/optic "
       "κίνηση πάνω από ελάχιστη ταχύτητα. Short ≥70%, long ≥50%.",
       "feedback", "Ποσοστό χρόνου με πραγματική κίνηση κάμερας.",
       "Camera move σε κάθε σκηνή· στατικό κάδρο μόνο δηλωμένο hold με λόγο."),
    _g("motion.camera_moves_per_min", "motion", BOTH, "motion.camera_moves_per_min",
       "min", "camera_moves_per_min_min", "moves/min",
       "Feedback zoom-ins/optics ανά σκηνή: με ≥20 σκηνές/min, ≥8 διακριτά "
       "camera moves/min short (≥6 long) ώστε η κίνηση να μην είναι ένα αργό drift.",
       "feedback", "Διακριτές κινήσεις κάμερας ανά λεπτό.",
       "Push-in/pull-out/orbit ανά beat, easing από config."),
    _g("motion.max_same_frame", "motion", BOTH, "motion.max_same_frame_s", "max",
       "max_same_frame_s_max", "s",
       "REA max_still_s median 0,55, max 2,0· παλιό gate <2,0 με warn <1,0 → "
       "v3 hard ≤1,0 (το warn όριο γίνεται hard). Μέτρηση frame-diff "
       "(qc.measure STILL_EPS) μετά εξαίρεση δηλωμένων holds.",
       "measured", "Μεγαλύτερο συνεχόμενο σχεδόν-ίδιο καρέ.",
       "Micro-animation/camera move/transform στο διάστημα."),
    _g("motion.still_share", "motion", BOTH, "motion.still_share_pct", "max",
       "still_share_pct_max", "% χρόνου",
       "REA still_pct median 14,49, mean 17,48· short ≤15 (≈median), long ≤20. "
       "Pixel-still μόνο του δεν πιάνει στατική κάμερα με αργό warp — γι' αυτό "
       "συνυπάρχουν camera/scenes gates.",
       "measured", "Ποσοστό χρόνου σχεδόν-ακίνητων καρέ.",
       "Συνεχής κίνηση στοιχείων+κάμερας."),
    _g("motion.median_max_still", "motion", BOTH, "motion.median_max_still_s",
       "max", "median_max_still_s_max", "s",
       "REA median max still ~0,55s (skill §3)· από warn γίνεται hard στο v3.",
       "measured", "Διάμεσο μέγιστο still ανά shot.", "Κίνηση σε κάθε στοιχείο."),
    _g("motion.sentence_image_coverage", "motion", BOTH,
       "motion.sentence_image_coverage_pct", "min",
       "sentence_image_coverage_pct_min", "% προτάσεων",
       "Feedback: κάθε πρόταση δική της εικόνα. Declared audit: % προτάσεων με "
       "νέο visual event μέσα στη διάρκειά τους· ≥90% (μία εξαίρεση στις δέκα).",
       "feedback", "Κάλυψη προτάσεων από δική τους εικόνα.",
       "Storyboard ανά πρόταση, event at_word."),

    # ---------- captions ----------
    _g("captions.bottom_share", "captions", BOTH, "captions.bottom_share_pct",
       "min", "captions_bottom_share_pct_min", "% cues",
       "Feedback: captions κάτω. Cue μετράει bottom αν το bbox του είναι στη "
       "ζώνη 72–92% ύψους (short)· ≥98% cues. Wi-Fi v2: band 5–10% (πάνω) → FAIL.",
       "feedback", "Ποσοστό caption cues στην κάτω ζώνη.",
       "Captions κάτω, πάνω από platform UI, ποτέ πάνω."),
    _g("captions.safe_zone", "captions", BOTH, "captions.safe_zone_violations",
       "max", "safe_zone_violations_max", "cues",
       "Policy: κανένα caption εκτός safe zone (x 5–95%, y ≤92% short ώστε να "
       "μην κρύβεται από UI· long y ≤95%).",
       "policy", "Cues εκτός safe zone.", "Safe-area layout, έλεγχος 320px."),
    _g("captions.font_320", "captions", BOTH, "captions.font_px_at_320", "min",
       "caption_font_px_at_320_min", "px@320",
       "Feedback: αναγνώσιμα στα 320px. Font ≥15px όταν το καρέ κλιμακωθεί σε "
       "320px πλάτος (≈49px στα 1080 short)· declared από caption style + "
       "οπτικός έλεγχος still 320px.",
       "feedback", "Μέγεθος γραμματοσειράς caption σε προεπισκόπηση 320px.",
       "Μεγαλύτερη γραμματοσειρά, λιγότερες λέξεις ανά cue."),
    _g("captions.word_highlight", "captions", BOTH,
       "captions.word_highlight_share_pct", "min",
       "word_highlight_share_pct_min", "% cues",
       "Feedback/πλάνο §7: word-by-word/highlight captions· ≥95% cues.",
       "feedback", "Cues με highlight ανά λέξη συγχρονισμένο στη φωνή.",
       "Word timings → highlight, όχι στατικό block."),
    _g("captions.max_words_per_cue", "captions", BOTH,
       "captions.max_words_per_cue", "max", "caption_max_words_per_cue", "λέξεις",
       "Αναγνωσιμότητα 320px + word-by-word ρυθμός: ≤5 λέξεις ανά εμφανιζόμενο "
       "cue. (Wi-Fi v2 soft cues έως 12 λέξεις — sentence blocks.)",
       "plan", "Μέγιστες λέξεις ανά εμφανιζόμενο caption cue.",
       "Σπάσιμο cues, split-never-truncate."),
    _g("captions.script_equality", "captions", BOTH,
       "captions.script_equality_pct", "min", "script_equality_pct_min",
       "% tokens",
       "Caption bug 19/12: 3 cues έχαναν τελευταία λέξη· caption==script token "
       "equality 100% hard (policy).",
       "policy", "Ταύτιση caption tokens με script tokens.",
       "Διόρθωση wrapping· test token-equality στον πυρήνα."),
    _g("captions.contrast", "captions", BOTH, "captions.contrast_ratio", "min",
       "caption_contrast_min", ":1",
       "Αναγνωσιμότητα: contrast κειμένου/φόντου ≥4,5:1 (WCAG AA κείμενο), "
       "μετρημένο σε caption plate/still.",
       "policy", "Contrast ratio caption.", "Plate/σκιά/χρώμα μέχρι ≥4,5:1."),

    # ---------- visuals / density / 3D ----------
    _g("visuals.flat_2d_hero", "visuals", BOTH, "visuals.flat_2d_hero_count",
       "max", "flat_2d_hero_max", "heroes",
       "Feedback: ο 2D κύκλος συχνότητας ΚΑΤΑΡΓΕΙΤΑΙ, κανένα flat 2D hero. "
       "Declared audit ανά hero beat (flat vector/shape χωρίς 3D/μηχανική δομή).",
       "feedback", "Hero beats που είναι flat 2D γραφικό.",
       "3D/μηχανικός explainer: κύματα/CSI/ανατομία σήματος."),
    _g("visuals.hero_3d_share", "visuals", BOTH, "visuals.hero_3d_share_pct",
       "min", "hero_3d_share_pct_min", "% hero χρόνου",
       "Feedback: 3D visuals κρατιούνται/επεκτείνονται, του αρέσουν full. "
       "≥80% hero χρόνου πραγματικό 3D/μηχανικό explainer (declared manifest).",
       "feedback", "Ποσοστό hero χρόνου με 3D/μηχανικό explainer.",
       "Blender anchors + μηχανισμοί που ανοίγουν, όχι 2.5D κάλυμμα."),
    _g("visuals.detail_median", "visuals", BOTH, "visuals.detail_median_pct",
       "min", "detail_median_pct_min", "% detail",
       "REA detail_pct median 13,38, min 7,79· Round 2 βάση 9,16. Short hard "
       "≥10 (πάνω από βάση, κάτω από REA median), long ≥9,16.",
       "measured", "Διάμεσο edge-detail % (ορισμός qc.measure/3D gate).",
       "Πυκνότητα υλικών/στρωμάτων, set dressing με πληροφορία."),
    _g("visuals.sparse_sample", "visuals", BOTH, "visuals.sparse_sample_pct",
       "max_exclusive", "sparse_sample_pct_max", "% samples",
       "Ultra plan acceptance sparse<2% samples· βάση Round 2 4,6%.",
       "plan", "Samples με detail<2%.", "Dressing/reframing ανά shot."),
    _g("visuals.empty_shots", "visuals", BOTH, "visuals.empty_shots", "max",
       "empty_shots_max", "shots",
       "Policy: empty shot 0 (χωρίς focal ≥~4%, χωρίς νέα πληροφορία/hold).",
       "policy", "Άδεια shots.", "Dressing/anchor/κοπή ανά shot."),
    _g("visuals.three_d_objects", "visuals", BOTH, "visuals.three_d_objects_min",
       "min", "three_d_objects_min", "objects",
       "Blender 3D gate 19/12: πραγματικά anchors 150–320 parts, floor 90· "
       "flat 2.5D fixture αποτυγχάνει μακριά.",
       "measured", "Ελάχιστα objects ανά 3D anchor scene manifest.",
       "Πραγματική 3D κατασκευή, όχι shell icon."),
    _g("visuals.three_d_internal", "visuals", BOTH,
       "visuals.three_d_internal_parts_min", "min", "three_d_internal_min",
       "parts",
       "Blender 3D gate: internal anatomy parts ≥8 (anchors με ανατομία που "
       "ανοίγει), hidden layer παρών.",
       "measured", "Εσωτερικά μέρη ανατομίας ανά anchor.",
       "Explainer μηχανισμός που ανοίγει, hidden layer ορατό."),
    _g("labels.off_screen", "visuals", BOTH, "labels.off_screen", "max",
       "labels_off_screen_max", "labels",
       "Policy: label ποτέ κομμένο από edge.", "policy",
       "Labels εκτός safe area.", "Pinned anchor+leader+plate, έλεγχος 320px."),
    _g("labels.max_words", "visuals", BOTH, "labels.max_words_per_label", "max",
       "label_max_words", "λέξεις",
       "Labels 1–4 λέξεις (skill §8).", "measured",
       "Μέγιστες λέξεις σε label.", "Stamp+αφήγηση, όχι πρόταση σε label."),
    _g("labels.max_chars", "visuals", BOTH, "labels.max_chars", "max",
       "label_max_chars", "χαρακτήρες",
       "Labels ≤32 χαρακτήρες (skill §8).", "measured",
       "Μέγιστο μήκος label.", "Συντόμευση· hero αριθμός ≠ label."),
    _g("labels.per_min", "visuals", BOTH, "labels.labels_per_min", "max",
       "labels_per_min_max", "labels/min",
       "Labels+HUD+counters ≤2,0/min (skill §8)· από warn γίνεται hard.",
       "measured", "Ρυθμός labels.", "Αφαίρεση labels χωρίς νέα πληροφορία."),
    _g("grade.dark_pct", "visuals", BOTH, "grade.dark_pixel_median_pct", "range",
       "dark_pixel_median_pct_range", "% σκοτεινά",
       "REA dark_pct median 67,45, εύρος 42,6–85,0 (n=12) → short 45–85 "
       "(επαναβαθμονόμηση από dataset· το παλιό 62–67,5 ήταν στενότερο από "
       "την κατανομή). Long ~35% Fern → 25–45. Πάνω από 85 = void (3D gate 88).",
       "measured", "Διάμεσο % σκοτεινών pixels (luma<0,18).",
       "Ένα shared look_pass, lighting 3 στρώματα."),
    _g("grade.saturation", "visuals", BOTH, "grade.saturation_median", "range",
       "saturation_median_range", "κορεσμός 0–1",
       "Keyframes 0,08–0,20 short· Fern 0,18–0,41 long εκτός accent (skill §8).",
       "measured", "Διάμεσος κορεσμός εκτός accent.", "Μία palette πηγή, drift=error."),
    _g("grade.black_clip", "visuals", BOTH, "grade.black_clip_pct", "max",
       "black_clip_pct_max", "% pixels",
       "Clipping έλεγχος ≤2%· operational στο ultra, hard στο v3 final (κανόνας "
       "Θανάση) μέχρι μετρημένη κατανομή σε v3 masters.",
       "plan", "Pixels κολλημένα στο μαύρο.", "Grade/lighting στο shared pass."),
    _g("grade.white_clip", "visuals", BOTH, "grade.white_clip_pct", "max",
       "white_clip_pct_max", "% pixels",
       "Clipping έλεγχος ≤2%· operational στο ultra, hard στο v3 final.",
       "plan", "Pixels κολλημένα στο λευκό.", "Grade/lighting στο shared pass."),

    # ---------- sound ----------
    _g("sound.lufs", "sound", BOTH, "sound.lufs", "max_abs_deviation_from",
       "lufs_target", "LUFS",
       "REA lufs median −14,23, εύρος −14,41…−14,16· v2 masters −14,06…−14,09. "
       "v3: −14±0,5 και στα δύο format (task/πλάνο §4).",
       "measured", "Integrated loudness τελικού αρχείου (loudnorm/ebur128).",
       "Loudnorm 2 περασμάτων linear, μέτρηση στο τελικό αρχείο."),
    _g("sound.true_peak", "sound", BOTH, "sound.true_peak_dbtp", "max",
       "true_peak_dbtp_max", "dBTP",
       "TP ≤−1,0 (skill §3/§10)· REA median −0,48 και +1,81 ΔΕΝ αντιγράφονται. "
       "v2 μετρημένο −1,47…−1,49.",
       "measured", "True peak master.", "Limiter πριν mix, ξαναμέτρηση."),
    _g("sound.sfx_onsets_per_min", "sound", BOTH, "sound.sfx_onsets_per_min",
       "min", "sfx_onsets_per_min_min", "SFX/min",
       "Feedback: SFX σε κάθε γεγονός, μηχανικοί ήχοι. Με events ≥18/min, "
       "declared cue sheet SFX ≥15/min short (≥10 long). ΣΗΜ: REA onsets "
       "~101/min είναι mix onsets (φωνή+SFX+μουσική), ΟΧΙ SFX-only — δεν "
       "χρησιμοποιείται ως SFX όριο.",
       "feedback", "Δηλωμένα SFX cues ανά λεπτό από cue sheet.",
       "Cue ανά event at_word, μηχανικός ήχος ανά δράση."),
    _g("sound.sfx_event_coverage", "sound", BOTH, "sound.sfx_event_coverage_pct",
       "min", "sfx_event_coverage_pct_min", "% events",
       "Feedback: SFX σε κάθε γεγονός → ≥90% visual events με SFX εντός 0,15s "
       "(declared audit cue sheet × storyboard).",
       "feedback", "Κάλυψη events από SFX.", "Cue sheet πριν render, έλεγχος ανά event."),
    _g("sound.music_bed_presence", "sound", BOTH, "sound.music_bed_presence_pct",
       "min", "music_bed_presence_pct_min", "% χρόνου",
       "Feedback: instrumentals/music ξανασχεδιασμός, bed παρόν· ≥95% διάρκειας "
       "με music bed stem ενεργό (stem audit, όχι mix εκτίμηση).",
       "feedback", "Ποσοστό χρόνου με music bed.", "Συνεχές χαλί με ducking κάτω από φωνή."),
    _g("sound.music_bed_character", "sound", BOTH, "sound.music_bed_character",
       "min", "bool_required", "0/1",
       "Feedback: REA Keyframes sound χαρακτήρας, μηχανικοί ήχοι. Declared "
       "audit rubric (README): instrumental bed, μηχανικό/ηλεκτρονικό χαρακτήρα, "
       "ducking, καμία φτηνή stock λούπα· A/B onsets πριν final.",
       "feedback", "Music bed περνάει rubric χαρακτήρα (declared audit).",
       "Ξανασχεδιασμός bed από μηδέν, A/B πριν final."),
    _g("sound.silences", "sound", BOTH, "sound.silences_over_0_7s", "max",
       "silences_over_0_7s_max", "σιωπές",
       "Short σιωπές >0,7s = 0· long ≤2 δηλωμένες παύσεις (skill §3/§10). "
       "Μέτρηση silencedetect −45dB (qc.measure).",
       "measured", "Σιωπές >0,7s.", "Συνεχές χαλί, cue ανά event."),
    _g("sound.max_cue_gap", "sound", BOTH, "sound.max_cue_gap_s", "max",
       "max_cue_gap_s_max", "s",
       "Max cue gap operational 15s short/20s long στο ultra → hard στο v3 "
       "final· Phase A/B gap 45s ήταν το αντιπαράδειγμα.",
       "plan", "Μεγαλύτερο διάστημα χωρίς ηχητικό cue.", "Cue sheet ανά beat/event."),

    # ---------- sync ----------
    _g("sync.pct_within_300ms", "sync", BOTH, "sync.pct_within_300ms", "min",
       "word_sync_pct_within_300ms_min", "% events",
       "Task/πλάνο: word-sync 100% εντός 0,3s. REA median 96,95% — το δικό μας "
       "declared σύστημα με exact marks πέτυχε 100% και στα 5 v2, άρα hard 100.",
       "feedback", "Events εντός 0,3s από έναρξη λέξης τους.",
       "Exact word marks, at_word binding· estimate timing απαγορεύεται."),
    _g("sync.median_ms", "sync", BOTH, "sync.median_ms", "max",
       "word_sync_median_ms_max", "ms",
       "REA ws_median_dist median 0,08s, max 0,10· v2 δικά μας 23–34ms. "
       "Όριο ≤80ms = REA median.",
       "measured", "Διάμεση απόσταση event-to-word-start.", "Declared audit ανά event."),
    _g("sync.ambiguous", "sync", BOTH, "sync.ambiguous", "max",
       "word_sync_ambiguous_max", "refs",
       "Policy: ambiguous word refs = 0 (skill §6/§7).", "policy",
       "Αναφορές λέξης χωρίς disambiguation.", "word:X@uNNN/#n/:end."),
    _g("sync.missing", "sync", BOTH, "sync.missing", "max",
       "word_sync_missing_max", "refs",
       "Policy: missing = 0, ποτέ εφευρεμένο timing.", "policy",
       "Events χωρίς βρεθείσα λέξη.", "Διόρθωση script/timings ή αφαίρεση event."),
)

GATES_BY_ID = {g.id: g for g in GATES}
CATEGORIES = ("narration", "hook", "motion", "captions", "visuals", "sound", "sync")
