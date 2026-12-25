# CLAUDE.md

Storyloom remake (2026-12-18). Πριν από κάθε δουλειά επεισοδίου διάβασε
`docs/DESIGN-BIBLE.md` και `docs/ARCHITECTURE.md`. Οι αριθμοί ζουν στο
`storyloom/config.json` (modes short/long) και στο `workflow/style.json`
(house style)· κώδικας που ξαναγράφει αριθμό αντί να τον διαβάζει είναι bug.

- Voice-first: φωνή και exact word timing πρώτα, εικόνα δεμένη στη λέξη.
- Κείμενο αφήγησης: διάβασε πρώτα `docs/NARRATION.md`. Γράφεται όπως μιλάει άνθρωπος σε φίλο.
- Μία πρόταση μία εικόνα, άγκυρα-μεταμόρφωση αντί montage, κοπή μόνο σε
  αλλαγή κόσμου, κανένα αδήλωτο still >2s, accent `#d9822b` = hidden layer.
- Ήχος −14 LUFS, true peak ≤−1 dBTP. QC μέτρηση στο master + contact sheet.
- Ένα master ανά run, αγγλικά default, draft-first, full render μόνο με
  έγκριση. Χωρίς paid εργαλείο χωρίς ρητή έγκριση του Θανάση (έχει εγκρίνει
  το ElevenLabs για φωνές).
- Reel: διάβασε πρώτα `.claude/skills/storyloom-reels/SKILL.md` (τι κάνουμε, τι όχι, βήματα). Κάθε γνώμη του
  Θανάση για reel γράφεται εκεί, στο ΝΑΙ ή στο ΟΧΙ.
- Μουσική και εφέ μόνο από το sound pack (`workflow/sound_pack.json`). Τα
  αρχεία ήχου δεν μπαίνουν ποτέ στο git: το repo είναι δημόσιο.
- Τι σβήστηκε στο remake και πώς ανακτάται: `REMOVED.md`
  (tag `pre-remake-20261218`).
