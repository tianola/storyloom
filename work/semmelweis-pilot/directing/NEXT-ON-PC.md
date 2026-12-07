# Semmelweis v6: τι μένει και τι τρέχεις στο PC

Κατάσταση στις 2026-12-07, από το repo, χωρίς render:

- Το v5 master (151,6 s) είναι το τελευταίο rendered αποτέλεσμα. Η κατάσταση είναι στο `qc/pilot-gate-status.md`.
- Αυτός ο φάκελος είναι η πρόταση v6: `cut.proposed.json` (51 shots), `storyboard.proposed.json` (21 3D beats), `narration.proposed.md` (29 γραμμές). Τα `cut.json`, `storyboard.json` και `renders/` δεν έχουν αλλάξει.
- `validate_proposal.py`: 59/59 PASS στο cloud.
- Το `script/narration.md` είναι ήδη το κείμενο v6 (ίδιο με το `narration.proposed.md`), ενώ το `vo/manifest.json` έχει ακόμα τις φωνές v5. Γι' αυτό το στάδιο `narration` φαίνεται «inputs changed» στο `make_episode --dry-run`: την επόμενη φορά που θα τρέξει, θα ζητήσει από το ElevenLabs τις γραμμές που δεν υπάρχουν στο `vo/eleven-cache` (το u003′ και το u005′).

## Τι χρειάζεται απόφαση του Thanasys

1. Το shot list (`visual-pass.md`, §8) και το storyboard (§9). Αν δεν υπάρχει αντίρρηση, η πρόταση προχωρά ως έχει.
2. Το κείμενο των u003′ και u005′ (`visual-pass.md`, §3). Η φωνή τους χρεώνει ElevenLabs credits, οπότε χρειάζεται ρητό «ναι» πριν τρέξει το στάδιο `narration`.
3. Προαιρετικά: το `frame_critic.py`. Στέλνει stills στο Claude API και θέλει `ANTHROPIC_API_KEY` (χρεώνεται). Με τον κανόνα «όλα δωρεάν» δεν το τρέχουμε χωρίς έγκριση. Το `--dry-run` δείχνει τι θα έστελνε, χωρίς κλήση.

## Εντολές στο PC (`F:\AI-PROJECTS\longform-explainer`)

Έλεγχος, χωρίς κόστος:

```
git fetch origin claude/project-thread-4phxup
git checkout claude/project-thread-4phxup
python work/semmelweis-pilot/directing/validate_proposal.py     # αναμένεται 59/59
python tools/make_episode.py --episode work/semmelweis-pilot --dry-run
```

Μετά την έγκριση του shot list και του storyboard:

```
copy work\semmelweis-pilot\cut.json work\semmelweis-pilot\cut.v5.json
copy work\semmelweis-pilot\directing\cut.proposed.json work\semmelweis-pilot\cut.json
copy work\semmelweis-pilot\storyboard.json work\semmelweis-pilot\storyboard.v5.json
copy work\semmelweis-pilot\directing\storyboard.proposed.json work\semmelweis-pilot\storyboard.json
```

Τα στάδια τρέχουν με `--from narration`, όχι με απλό `make_episode`. Το στάδιο `script` (`qc_script.py`) βγάζει από σχεδίασμα δύο σφάλματα, `length` και `story` payoff (ο pilot είναι σύντομο δείγμα και τελειώνει με ανοιχτή ερώτηση), και το `make_episode` σταματά στο πρώτο στάδιο που αποτυγχάνει. Το v5 χτίστηκε με τον ίδιο τρόπο: στο `qc/make-episode.json` δεν υπάρχει εγγραφή για το `script`.

Μετά το «ναι» για τις δύο φωνές (χρειάζεται το κλειδί ElevenLabs στο περιβάλλον του PC):

```
python tools/make_episode.py --episode work/semmelweis-pilot --only narration
```

Το u004 και το u006 είναι το κείμενο των v5 u003 και u005 και θα βρεθούν στην cache. Αν το αποτέλεσμα δείξει κλήση για περισσότερες από δύο γραμμές, σταμάτα και ρώτα.

Μετά, τα στάδια χωρίς ElevenLabs:

```
python tools/make_episode.py --episode work/semmelweis-pilot --from captions
```

Το `render` βάζει στην άκρη τα παλιά media και ξαναχτίζει τα beats στο Blender με Cycles στη CPU (ο RX 580 δεν έχει HIP), άρα παίρνει ώρες. Το `qc` τρέχει στο τέλος του `make_episode`. Αναμενόμενο: `qc-report.json` με 0 errors, όπως στο v5. Τα δύο σφάλματα `length` και `story` ανήκουν στο script gate και δεν εμφανίζονται εκεί.
