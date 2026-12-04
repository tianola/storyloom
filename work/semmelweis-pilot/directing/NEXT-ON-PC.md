# Semmelweis v6: τι μένει και τι τρέχεις στο PC

Τελευταία κατάσταση (2026-12-04, από το repo, χωρίς render):

- Το v5 master (151,6 s) είναι το τελευταίο rendered αποτέλεσμα. Η κατάσταση είναι στο `qc/pilot-gate-status.md`.
- Ο v6 directing φάκελος (αυτός) είναι πρόταση: `cut.proposed.json` (51 shots), `storyboard.proposed.json` (21 3D beats), `narration.proposed.md` (29 γραμμές). Δεν έχει αλλάξει τίποτα στα `cut.json`, `storyboard.json`, `vo/` ή `renders/`.
- `validate_proposal.py`: 59/59 PASS στο cloud (ελέγχει το schema, το hook, τα loops, τους ρυθμούς και το script).
- Δεν έχει γίνει ακόμα: έγκριση του shot list και του storyboard, νέα φωνή για u003′ και u005′, render v6.

## Τι χρειάζεται απόφαση του Thanasys

1. Το shot list (`visual-pass.md`, §8) και το storyboard (§9). Αν δεν υπάρχει αντίρρηση, η πρόταση προχωρά ως έχει.
2. Το κείμενο των u003′ και u005′ (`visual-pass.md`, §3). Η παραγωγή τους χρεώνει ElevenLabs credits, οπότε χρειάζεται ρητή έγκριση πριν από κάθε κλήση.

## Εντολές στο PC (`F:\AI-PROJECTS\longform-explainer`)

```
git fetch origin claude/project-thread-4phxup
git checkout claude/project-thread-4phxup
python work/semmelweis-pilot/directing/validate_proposal.py     # αναμένεται 59/59
python work/semmelweis-pilot/directing/build_proposal.py        # μόνο αν άλλαξε η φωνή v5
```

Μετά την έγκριση:

```
copy work\semmelweis-pilot\cut.json work\semmelweis-pilot\cut.v5.json
copy work\semmelweis-pilot\directing\cut.proposed.json work\semmelweis-pilot\cut.json
copy work\semmelweis-pilot\storyboard.json work\semmelweis-pilot\storyboard.v5.json
copy work\semmelweis-pilot\directing\storyboard.proposed.json work\semmelweis-pilot\storyboard.json
python tools\make_episode.py --episode work\semmelweis-pilot --dry-run
python tools\make_episode.py --episode work\semmelweis-pilot
python tools\frame_critic.py --episode work\semmelweis-pilot
```

Το `make_episode` παραλείπει τα στάδια των οποίων οι είσοδοι δεν άλλαξαν. Το `render` ξαναχτίζει μόνο τα beats που άλλαξαν. Μετά το render, το `qc_episode.py` πρέπει να βγάζει μόνο τα δύο αναμενόμενα σφάλματα του pilot (μήκος και story payoff).
