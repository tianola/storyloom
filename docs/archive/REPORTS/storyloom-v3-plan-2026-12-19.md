# Storyloom v3 Plan — 19/12/2026 (feedback Θανάση 10:20 EET)

Κανόνας: ποιότητα/ορθότητα πάνω από ταχύτητα πάντα. Acceptance criteria =
hard gates με μέτρηση/οπτική απόδειξη, ποτέ warnings. Ένα proof πρώτα
(Wi-Fi v3 full render) δίπλα σε Keyframes reference, μετά rollout στα
άλλα 4 + core. Καμία δημοσίευση/push/merge/paid/gc. Παλιά βίντεο άθικτα.

## Feedback → acceptance criteria
1. Narration ~10% πιο αργά: 216,3 → ~195 wpm (ζώνη 190–200), φυσική
   prosody, ASR PASS ≤8% WER, word-lock 100% εντός 0,3s. Narration gate
   πυρήνα ανανεώνεται στη νέα προτίμηση (όχι πια ≥211), τεκμηριωμένα.
2. 3D visuals/assets: κρατιούνται/επεκτείνονται (του αρέσουν full).
3. Visual συχνότητας 2D κύκλος: ΚΑΤΑΡΓΕΙΤΑΙ. Αντικατάσταση 3D/μηχανικό
   explainer (κύματα/CSI/ανατομία σήματος). Gate: κανένα flat 2D hero.
4. SFX/instrumentals/music: ξανασχεδιασμός από μηδέν, REA Keyframes
   sound, SFX σε κάθε γεγονός, μηχανικοί ήχοι, −14 LUFS, onsets A/B.
5. Ακινησία: πολλές περισσότερες σκηνές, cut scenes, zoom-ins/optics,
   κάμερα συνεχώς σε κίνηση, explainer μηχανισμοί που ανοίγουν, κάθε
   πρόταση δική της εικόνα, γεγονός δεμένο σε λέξη. Gates: events/min,
   cuts/min, camera moves/min, still share/max still (στόχοι από REA).
6. Hook 0–6s: αντίφαση, αντικείμενο frame 0, ερώτηση, απάντηση στη λέξη.
7. Captions κάτω, word-by-word/highlight, αναγνώσιμα 320px, safe zones.
8. Over-extra παντού: detailed/over-mechanical/over-explained/
   over-visualized/over-feeling, χωρίς φτηνή διακόσμηση.

## Βήματα
1. REA diff Wi-Fi v2 vs Keyframes 12 → storyloom-v3-rea-diff-2026-12-19.md
2. Experts παράλληλα (narration+sound / motion-scenes / visuals-captions /
   pipeline-QC / REA) → modules+tests+απόδειξη στο ~/workspace/storyloom-v3/
3. Integration πυρήνα PC + Wi-Fi v3 proof full 1080×1920, όλα gates PASS,
   contact/frames δίπλα σε Keyframes reference, preview+full στο your_files.
4. Μόνο μετά proof: rollout GPS/Webcam/Radar/QR v3, packs, commit.
