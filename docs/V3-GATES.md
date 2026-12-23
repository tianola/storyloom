# Storyloom v3 gates — 19/12/2026 (feedback Θανάση)

Κανόνας: ποιότητα/ορθότητα πάνω από ταχύτητα πάντα. Acceptance criteria =
hard gates με μέτρηση/οπτική απόδειξη, ποτέ warnings. Ό,τι δεν περνάει
ξαναγίνεται· κανένα «ολοκληρώθηκε με gaps». Καμία δημοσίευση/push/merge/
paid/gc χωρίς απόφαση Θανάση. Masters/Greek master/stashes άθικτα.

## Τι άλλαξε από v2 (και γιατί)

| Θέμα | v2 | v3 |
|---|---|---|
| Narration | ≥211 wpm | **190–200 wpm, στόχος 195** (~10% αργότερα από 216,3· γρηγορότερα = FAIL) |
| Visual συχνότητας | 2D ομόκεντροι κύκλοι hero | **καταργημένο**· Blender 3D signal scenes (wavefront/field/multipath/CSI/body) + anchor, flat 2D hero = 0 |
| Κίνηση | 1 locked wide, 0 cuts, camera 1,5% | shot grammar: σκηνή/πρόταση, cuts 6–20/min, scenes ≥20/min, camera 100% (push/pull/pan/orbit/macro), zoom optics |
| Captions | πάνω-κέντρο | **κάτω** (κέντρο 0,755H, safe zone, highlight λέξης, ≥15px@320) |
| Ήχος | mono, LRA 1,18, <200Hz 21,6% | bed states + μηχανικά SFX σε κάθε γεγονός + sub, stereo, **LRA ≥2,0, <200Hz ≥35%**, −14 LUFS |
| Hook | ασθενές πρώτο event | αντικείμενο frame 0, ερώτηση ≤6s ορατή, αντίφαση, απάντηση στη λέξη, ≥3 events/6s |
| QC | density/narration/ASR/3D | **56 hard gates** (`storyloom/qc_v3`, short+long templates) + REA extra gates στο master |

## Πού ζει τι στον πυρήνα

- `storyloom/qc_v3/` — registry/engine/measure/templates (μία πηγή ορίων ανά format). Λειπόμενη μέτρηση = FAIL.
- `storyloom/shots_v3.py` — shot planner/validator grammar.
- `storyloom/narration_v3.py` + `narration_speed.py` (ζώνη 190–200) — φωνή.
- `storyloom/sound_v3.py` — bed/SFX/mix + gates (LUFS/TP/LRA/low200/stereo/cue gap).
- `storyloom/captions_v3.py` — captions κάτω, phrase chunking, ASS export.
- `storyloom/visual_gates_v3.py` — no-flat-hero + caption legibility gates.
- `workflow/blender_signal/` — 3D signal explainer builder (5 σκηνές × topic variants).
- `work/shorts-v3/make_v3.py` — παραγωγή shorts v3 (voice/render/QC/pack), νέα αρχεία `work/<slug>-v3/`.
- `storyloom/config.json` — v3 αριθμοί (wpm, caption bottom, cuts, REA gates).

## REA extra gates (μετριούνται στο master, `make_v3.rea_measure`)

Event strength median ≥12 · max ≥40 · changed-area p90 ≥12%, median ≥4% ·
scene proxy hist>0,25 ≥10/min, >0,4 ≥3/min · camera shift>1px ≥5% ·
still ≤15%, max still ≤0,8s · saturation ≤0,28 · LRA ≥2,0 · <200Hz ≥35%.
Βάση: REA diff Wi-Fi v2 vs Keyframes 12 (`storyloom-v3-rea-diff-2026-12-19.md`):
strength 4,0 vs 20,4, changed p90 5,4% vs 26,4%, scene 0 vs 21,1/min,
camera 1,5% vs 10,8%, LRA 1,1 vs 2,45, <200Hz 21,6% vs 49,6%.

## Τεκμηριωμένες επαναβαθμονομήσεις (όχι σιωπηλές χαλαρώσεις)

- `labels_per_min_max` 2,0 → **24**: label ανά πρόταση είναι core design
  (Wi-Fi v2 25 labels/65,7s = 22,8/min· το παράπονο ήταν θέση/μέγεθος,
  όχι πλήθος· REA ζητά labels pinned + hero moments ≥8). Cap 24 ≈
  1 label/πρόταση στα 195wpm, κόβει HUD spam πέρα από ρυθμό πρότασης.
- Sound LRA gate 1,5 (expert) → **2,0** (REA στόχος): ενισχύθηκε η
  δυναμική (sub stem, ευρύτερη macro, act gain ride φωνής) αντί να
  χαλαρώσει το gate. Expert mix 1,64 → integration μετρημένο ≥2,0.
- Narration hook floors κλιμακώθηκαν αναλογικά στη ζώνη 195wpm
  (21→18 λέξεις/6s, 100→90/30s).

## Διαδικασία

1. Wi-Fi v3 proof πρώτα: full 1080×1920, όλα gates PASS, contact/frames
   δίπλα σε Keyframes reference, οπτικός έλεγχος 320px.
2. Μόνο μετά proof PASS: rollout GPS/Webcam/Radar/QR ίδια gates.
3. Αλλαγή ορίου = λόγος + μέτρηση στο ίδιο commit. Νέο gate = registry +
   template + test που το κόβει + πηγή αριθμού.
