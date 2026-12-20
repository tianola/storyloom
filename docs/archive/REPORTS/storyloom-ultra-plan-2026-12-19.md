# Storyloom Ultra Quality Plan — 19/12/2026

Εντολή Θανάση: όλα τα κενά Keyframes στον πυρήνα, σχολαστικά, χωρίς απλοποίηση,
max ultra overengineered, κάθε μελλοντικό short ΚΑΙ long ίδιο επίπεδο αυτόματα.
Wi-Fi + 4 θέματα (GPS Einstein, radar microwave, webcam coffee, QR factories)
είναι απόδειξη συστήματος, όχι one-offs.

## Κανόνες εκτέλεσης
- Κάθε κομμάτι: τεχνική, εργαλείο free-first με licence, κώδικας στον πυρήνα
  (όχι episode hack), regression test, οπτική απόδειξη frame/contact sheet,
  μέτρηση acceptance. Χωρίς αυτά δεν είναι done.
- QC κόβει κατώτερο: gate error, όχι warning, όπου υπάρχει measured distribution.
- Word-lock/QC δεν θυσιάζονται: median <100ms, ≥90% εντός 0,3s, still <2s,
  LUFS -14±0,5 short, events ≥15/min short.
- Experts δουλεύουν σε απομονωμένους φακέλους ~/workspace/storyloom-ultra/<piece>/
  με module+test+proof, coordinator integration στο PC branch storyloom-remake,
  conflict resolution, τελικό QC/REA στα 5 βίντεο.

## Expert κομμάτια
1. 3D/materials: υλικά PBR-lite procedural, roughness/metalness/normal detail,
   υφές χωρίς εξωτερικά assets, acceptance detail median/sparse frames.
2. Lighting/depth: 3+ στρώματα, parallax κάμερα, key/practical/rim, σκιές,
   reflections, fog/ατμόσφαιρα, acceptance dark%/contrast/focal grayscale.
3. Set dressing: πυκνότητα ανά χώρο, exclusion zone focal, seed δηλωμένο,
   acceptance sparse<2% samples πτώση, empty shot 0.
4. Anchor anatomy: εσωτερικά μέρη ανοίγουν/exploded/hidden layer accent #d9822b,
   μεταμόρφωση χωρίς κοπή, acceptance transforms count, anchor διάρκεια.
5. Micro-animation: συνεχής κίνηση κάθε στοιχείο, easing presets αριθμητικά,
   stagger/anticipation/follow-through, acceptance still max, motion events.
6. Typography: Inter κλίμακα, labels 1-4 λέξεις, counter hero, safe area,
   acceptance OCR readback, label off-screen 0, 320px αναγνώσιμο.
7. Sound design: hit ανά event at_word, bed states, ducking, acceptance
   cue gap, onsets, LUFS/TP, σιωπές >0,7s = 0 short.
8. Cast/human scale: χέρι/χαρακτήρας/κλίμακα όπου ταιριάζει, stylized συνεπής,
   acceptance cast beats δηλωμένα, uncanny οπτικός έλεγχος.
9. Grade/texture: grain/vignette/grade ένα shared pass, acceptance clipping,
   κορεσμός, συνέπεια χρώματος.
10. Pipeline/QC consistency: gates registry, templates short+long, regression
    tests, skill/docs, acceptance full suite, QC κόβει fixture κατώτερο.
11. Packaging: τίτλος/thumbnail/frame0/metadata/πηγές ανά θέμα, acceptance
    promise ≤30s, thumbnail 320px, claims ledger.

## Integration σειρά
Plan → experts παράλληλα → coordinator merge modules στον πυρήνα →
Wi-Fi final 1080x1920 → 4 drafts → QC/REA και στα 5 → contact sheets
πριν/μετά → publish pack Wi-Fi, blocker καναλιού αν ασαφές → αναφορά gaps.
