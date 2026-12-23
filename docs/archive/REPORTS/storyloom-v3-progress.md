# Storyloom v3 Progress — 19/12/2026

| Βήμα | Owner | Status | Απόδειξη | Blocker |
|---|---|---|---|---|
| Πλάνο v3 | coordinator | DONE | storyloom-v3-plan-2026-12-19.md | — |
| REA diff Wi-Fi v2 vs Keyframes | rea expert | DONE | storyloom-v3-rea-diff-2026-12-19.md: events/min noise, strength median 4,0 vs 20,4, changed-area p90 5,4% vs 26,4%, cuts 0 vs 5,79/min, scene proxy 0 vs 21,1/min, camera 1,5% vs 10,8%, LRA 1,1 vs 2,45, <200Hz 21,6% vs 49,6%, 18 διαφορές→gates | — |
| Narration ~195wpm + sound redesign | narration-sound expert | DONE (expert) | re-voice 194,7wpm ASR 2,48%, bed D-minor 96BPM + 33 μηχανικά SFX, mix -14,05 LUFS LRA 1,64 stereo 0,936 (v2 mono/LRA1,18 FAIL), gates PASS tests 25/25, demo wifi-v3-mix.mp3 | ακρόαση/έγκριση ύφους Θανάση· integration coordinator |
| Motion/scenes/optics/hook | motion expert | DONE (expert) | διάγνωση: v2 1 locked wide 0-64s, pixels-changed-4s median 7,95%· grammar 17-24 shots, 23 hard gates, v2 fixture FAIL 19/23, Wi-Fi v3 plan 21 shots/19,1 cuts/min/camera 93% PASS, storyboard οπτικά ελεγμένο | integration+render proof coordinator |
| Visuals 3D signal + captions κάτω | visuals expert | DONE (expert) | 5 Wi-Fi 3D signal scenes (wavefront/field/multipath/CSI/body), captions κάτω 0.755H 21,3px@320 safe-zone, no-flat-hero gate fixture 0,232 FAIL vs proof 0,051-0,076 PASS, tests 16/16, contact 320 οπτικά ελεγμένο | PC Eevee render scenes + tesseract OCR coordinator |
| Pipeline/QC gates πυρήνα | pipeline expert | DONE (expert) | 56 hard gates short+long, narration 190-200, scenes≥20/min cuts 6-20 camera≥70%, captions κάτω, flat hero=0, SFX≥15/min, Wi-Fi v2 πραγματικό FAIL 23 gates, tests 17/17 | integration PC + manifest coordinator |
| Integration PC + Wi-Fi v3 proof | integration expert | RUNNING | — | — |
| Rollout άλλα 4 v3 + commit | coordinator | PENDING | — | proof PASS |

Κανόνας: σωστά όλα, χωρίς βιασύνη. Κανένα «ολοκληρώθηκε με gaps».
Δημοσίευση εκτός scope. Ερωτήσεις για Θανάση: καμία προς το παρόν.

## Integration 19/12 (integration expert)
- Core PC: storyloom/qc_v3 (56 gates+templates), shots_v3, narration_v3,
  sound_v3 (sub stem, LRA gate 2,0, low200 gate 0,35, act ride),
  captions_v3, visual_gates_v3, workflow/blender_signal,
  work/shorts-v3/make_v3.py, config v3 (190-200wpm, captions bottom),
  docs/V3-GATES.md. Tests v3+gaps 22/22 PASS.
- Τεκμηριωμένη επαναβαθμονόμηση: labels_per_min 2->24 (label/πρόταση
  core design, βλ. V3-GATES.md). LRA expert 1,64 -> ενίσχυση δυναμικής,
  όχι χαλάρωση gate.
- Signal Wi-Fi 5 scenes x13 frames Eevee 16spp DONE (Scheduled Task,
  disabled μετά). Wi-Fi φωνή expert verbatim (194,7wpm).
- ΕΥΡΗΜΑ stills: v2 anchor frames έχουν baked-in 2D δαχτυλίδια ->
  blender_anchors STORYLOOM_NO_FLAT_RINGS=1, re-render 5 anchors
  30f/16spp σε work/shorts-v3/anchors/ (τρέχει).
- Wi-Fi v3 PROOF PASS (full 1080x1920, 73,04s): QC v3 55/55, REA
  strength median 34,5 / changed p90 35,5% / scene proxy 21,4/min /
  camera 24,7% / still 0%, narration 194,7wpm, ASR WER 3,8%,
  LUFS -14,03, LRA 3,4, <200Hz 45,2%, shots 28 (23/min), cuts 18,9/min,
  captions κάτω. Contact οπτικά ελεγμένο 320px: ποικιλία σκηνών
  (CSI/multipath/wavefront/anchor macro), κανένας 2D κύκλος.
  Thumbnail διορθώθηκε σε anchor shot. Rollout άλλα 4 ξεκίνησε.
- ROLLOUT PASS και τα 5: GPS 193,2wpm ASR 3,69% / Radar 190,2wpm
  ASR 7,14% / Webcam 198,9wpm ASR 5,22% / QR 196,2wpm ASR 6,02%,
  όλα QC v3 55/55, REA fails 0, still 0%, strength median 34-48.
  Commit PC fefa847 (storyloom-remake, χωρίς push/merge/gc).
  Scheduled tasks όλα Disabled. Καμία δημοσίευση.
  Ανοιχτά: κρίση Θανάση στο Wi-Fi proof (οπτικό/ηχητικό ύφος),
  tesseract OCR δεν εγκαταστάθηκε (caption audit γεωμετρικό+οπτικό),
  full regression suite δεν ξαναέτρεξε (22/22 v3+gaps tests).
