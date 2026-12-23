# Storyloom Gaps Closure Plan — 19/12/2026 (εντολή Θανάση 02:44)

Στόχος: κλείσιμο ΟΛΩΝ των ανοιχτών gaps προηγούμενου κύκλου, whole-project,
όχι one-offs. Καμία δημοσίευση, κανένα push/merge/paid, masters/Greek
master/stashes άθικτα, υπάρχοντα βίντεο δεν αντικαθίστανται (νέα v2).

## Gap 1 — Φωτογραφικό 3D/Blender (expert: blender-3d)
- Blender anchor scene templates στον πυρήνα: materials (PBR procedural),
  lighting rigs, κάμερα/parallax, ανατομία άγκυρας που ανοίγει, set
  dressing, micro-animation, grade συμβατό με finish.py.
- Anchors 5 βίντεο: router (Wi-Fi), δορυφόρος/τηλέφωνο (GPS), radar/
  φούρνος μικροκυμάτων (Radar), webcam/φλιτζάνι (Webcam), QR scanner/
  αυτοκίνητο (QR). Procedural μόνο, άδειες ελεγμένες, free-first.
- Vendored Blender 4.5.15 PC, Eevee, RX 580. Stills πριν/μετά σε 320px
  οπτικά ελεγμένα ΠΡΙΝ full renders. Long renders μόνο Scheduled Task.
- Gate: density/3D-presence gate κόβει 2.5D-only output σε final profile.
- Παραδοτέο: module + tests + stills + μετρήσεις + integration οδηγίες.

## Gap 2 — Ταχύτητα αφήγησης QR/Radar (expert: narration-speed)
- QR 195,1 wpm, Radar 199,7 wpm/94 λέξεις-30s → στόχος ≥205 wpm,
  ιδανικά ~211, ≥100 λέξεις/30s. Re-voice/retiming Kokoro, όχι chipmunk:
  έλεγχος pitch/formant, WER μετά.
- Word-lock ξανά, events δεμένα σε λέξεις, QC.
- Gate πυρήνα: short κάτω από όριο wpm/hook-words = FAIL, με fixture.

## Gap 3 — ASR gate (expert: asr-gate)
- ASR και στα 5 βίντεο, WER ανά βίντεο, διόρθωση ό,τι αποτυγχάνει.
- Υποχρεωτικό gate στο pipeline: tests + κακό fixture που FAILάρει.
- Threshold τεκμηριωμένο από μετρήσεις (Wi-Fi γνωστό WER 3,8%).

## Gap 4 — Git corrupt object (expert: git-repair)
- fsck διάγνωση repo PC, ΠΡΩΤΑ verified bundle backup εκτός repo.
- Επισκευή χωρίς απώλεια ιστορικού/branches/stashes/masters, επαλήθευση
  fsck + commits 61ca28e/43cf795. Κανένα gc/prune χωρίς απόδειξη.
- Μη αναστρέψιμο βήμα = stop, σημείωση για Θανάση, υπόλοιπα συνεχίζουν.
- Οι άλλοι experts ΔΕΝ κάνουν git ops στο PC μέχρι verdict· coordinator
  ενσωματώνει/commits μετά.

## Integration (coordinator)
- Μεταφορά modules στον πυρήνα PC (core/templates/gates/skill/docs),
  regression tests, v2 renders 5 βίντεο (Blender 3D + διορθωμένη φωνή
  όπου χρειάζεται), QC/REA/ASR τελικά, contact sheets οπτικά.
- Progress: storyloom-gaps-progress.md σε κάθε milestone.

## Κανόνας ποιότητας (Θανάσης 03:01, υπερισχύει ταχύτητας)
«Δεν βιαζόμαστε, δεν θέλουμε να γίνει γρήγορα, θέλουμε να γίνει σωστά
όλα.» Ποιότητα/ορθότητα πάνω από χρόνο: κομμάτι που δεν περνάει
μέτρηση/οπτικό έλεγχο ξαναγίνεται αντί να παραδοθεί με gap. Κανένα
«ολοκληρώθηκε με gaps» — ή κλείνει με απόδειξη ή μένει ανοιχτό στο
progress με ακριβή λόγο.
