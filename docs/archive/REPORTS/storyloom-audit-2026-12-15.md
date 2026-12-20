# Storyloom — Audit 2026-12-15

Project: `F:\AI-PROJECTS\longform-explainer` στο PC `thanasys`
Τρόπος ελέγχου: read-only μέσω SSH. Δεν άλλαξα, δεν διέγραψα και δεν έκανα commit σε τίποτα. Έτρεξα μόνο dry-runs και το test suite.

## Συμπέρασμα σε μία παράγραφο

Το Storyloom είναι ένα σοβαρό, ώριμο pipeline ντοκιμαντέρ με καλή αρχιτεκτονική για έναν άνθρωπο και ένα PC: 10 stages με stage contract, QC gates, bilingual Greek/English σχεδιασμό, 1.259 tests και CI. Το πρόβλημα δεν είναι η ιδέα ούτε ο πυρήνας. Το πρόβλημα είναι η συσσώρευση γύρω του: το αγγλικό master δεν έχει παραχθεί ποτέ, το branch που το επιτρέπει δεν έχει γίνει merge στο `main`, το test suite στο PC βγάζει σήμερα 45 failures και 14 errors, το `.git` έχει φουσκώσει στα 18,6 GB από loose/garbage objects, υπάρχουν 13 worktrees που πιάνουν άλλα ~32 GB, και το περιβάλλον έχει τρία venv με διαφορετικούς ρόλους, από τα οποία το ένα είναι σπασμένο. Με καθάρισμα μίας ημέρας και διόρθωση 2–3 συγκεκριμένων bugs, το project γυρίζει σε κατάσταση που μπορείς να εμπιστευτείς για παραγωγή.

## Τι είναι

- Pipeline που μετατρέπει θέμα σε long-form documentary: script, narration, shots, captions, lengths, plan, ingest, render, assemble, qc.
- Entry point: `tools/make_episode.py`, με skip logic όταν inputs/outputs/code δεν άλλαξαν.
- Ενεργό επεισόδιο: `work/canada-ai-cyber`, 19 beats.
- Stack: Python κυρίως, Blender 4.5 για 3D render, ffmpeg για assemble, Piper/Kokoro/ElevenLabs για φωνή, παλιό TypeScript/SVG pipeline στο `src/` ανενεργό από 2026-11-15.
- Κανόνας free-only, keys σε `.env.local`, CI σε GitHub Actions για portable tests, ruff και TypeScript.

## Μεγέθη

| Μέτρηση | Τιμή |
|---|---:|
| Tracked αρχεία | 2.194 |
| Tracked Python | 253 αρχεία, ~64.800 γραμμές |
| Test αρχεία | 81, με 1.259 tests |
| Tracked PNG/JSON | 985 PNG, 524 JSON |
| Κύριος φάκελος, χωρίς nested worktrees | 45,3 GB, 104.417 αρχεία |
| Nested `.claude/worktrees` | άλλα ~31,9 GB σε 10 worktrees |
| Συνολικό αποτύπωμα στο F: | περίπου 77 GB |
| F: ελεύθερος χώρος | 78 GB από 233 GB, δηλαδή 33,4% |
| `.git` | 18,58 GB |
| `tools/` | 11,98 GB, κυρίως vendored Blender |
| `work/` | 7,19 GB |
| `.venv-xpu` | 4,19 GB, σπασμένο |
| `assets/` | 1,94 GB |
| `models/` | 0,76 GB |

## Κατάσταση Git

- Τρέχον branch στο PC: `english-master`, commit `b8ae57c` από 2026-12-08, συγχρονισμένο με `origin/english-master`, ahead/behind 0/0.
- Το `main` είναι στο `5e612fc`. Το `english-master` είναι ακριβώς ένα commit μπροστά από το `main` και **δεν έχει γίνει merge**.
- Αυτό το ένα commit αλλάζει 60 αρχεία, +2.528 / −681 γραμμές, και κάνει τα paths language-aware end to end, με αγγλικά ως default και ένα master ανά run.
- Working tree: 3 modified αρχεία στο `work/canada-ai-cyber` και 73 untracked entries. Στα untracked υπάρχουν redesign candidates, QC reviews, archive assets, character/scruff δουλειά και ολόκληρο `work/canada-ai-cyber-private-draft/`.
- Υπάρχουν 2 stashes από 2026-12-08 που δεν έχουν αποκατασταθεί ούτε διαγραφεί.
- Τοπικά branches: 28, από τα οποία 22 είναι `claude/*`. Remote branches: 26.
- Branches που δεν έχουν γίνει merge στο `main`: `english-master`, `dashboard`, `episode-techniques`, `codex/episode-techniques`, `claude/semmelweis-v6-render`.
- Worktrees: 13 συνολικά. Τα περισσότερα είναι παλιά πειράματα Semmelweis/Claude. Ένα μόνο worktree, το `continue-implementation-plan-9d914b`, πιάνει 19,34 GB.

### Το `.git` είναι το μεγαλύτερο εύρημα χώρου

- `git count-objects -vH`: loose objects 13,22 GiB, garbage 5,33 GiB, ενώ τα packs είναι μόνο 12,95 MiB.
- Υπάρχουν 15 `tmp_obj_*` αρχεία, σύνολο 5,34 GB, από 2026-12-03. Τα τρία μεγαλύτερα είναι 2,7 GB, 2,0 GB και 0,62 GB.
- Το μεγαλύτερο loose object είναι 4,5 GB από 2026-12-04.
- Τα tracked αρχεία στον δίσκο είναι μόνο 0,91 GB. Άρα τα 18,6 GB του `.git` δεν είναι το κανονικό ιστορικό του project. Είναι κυρίως υπολείμματα από διακομμένα `git add` μεγάλων media.
- Αυτό θέλει προσεκτικό `git gc`/prune αφού πρώτα επιβεβαιωθεί ότι δεν χρειάζεται κανένα unreachable object. Δεν το έτρεξα, γιατί το audit ήταν read-only.

## Κατάσταση επεισοδίου canada-ai-cyber

- Ελληνικό master υπάρχει: `canada-ai-cyber.mp4`, 487 MB. Υπάρχει και `video-graded.mp4`, 471 MB, και `video-only.mp4`, 266 MB.
- Το ελληνικό QC report έχει μόνο 2 warnings: αργό shot στο beat-07 και cut detector που βρήκε 21 από 34 cuts.
- Αγγλικό master **δεν υπάρχει**: δεν υπάρχει `canada-ai-cyber-en.mp4`, ούτε `video-graded-en.mp4`, ούτε `qc/qc-report-en.json`.
- Στα αγγλικά έχουν ολοκληρωθεί μόνο `script:en` και `narration:en`, στις 2026-12-08 23:49–23:50.
- Dry-run αγγλικών σήμερα: θα έτρεχαν shots, captions, lengths, plan, ingest, render, assemble και qc, όλα ως never run.
- Dry-run ελληνικών σήμερα: όλα τα stages θα ξαναέτρεχαν λόγω αλλαγμένων inputs, εκτός ingest/render/qc που φαίνονται never run στο state file, παρότι ελληνικό master υπάρχει. Αυτό δείχνει ότι το master παράχθηκε εκτός του καταγεγραμμένου state ή το state δεν ενημερώθηκε πλήρως.
- Λείπουν αγγλικά `shots-en.json`, `cut-en.json` και `video-system-spec-en.json`. Υπάρχουν `storyboard-en.json`, `vo/manifest-en.json` και αγγλικοί υπότιτλοι.
- Κόστος render από μετρήσεις 2026-12-08: full 1080p επεισόδιο περίπου 421 λεπτά, δηλαδή 7 ώρες. Draft 720p περίπου 72,6 λεπτά. Το draft profile είναι ο μόνος ρεαλιστικός τρόπος καθημερινής δουλειάς σε αυτό το PC.

## Tests και ποιότητα κώδικα

Έτρεξα στο PC, με system Python 3.14.8:

```text
python -m pytest -q -p no:cacheprovider python
45 failed, 1164 passed, 38 skipped, 14 errors, 450 subtests passed in 186.00s
```

Άρα το 92,5% των tests περνάει, αλλά το suite **δεν είναι πράσινο στο PC**. Οι αποτυχίες δεν είναι τυχαίες. Μαζεύονται σε ομάδες:

1. **ffmpeg μέσω WinGet symlink σπασμένο από SSH/automation.** Το `ffmpeg.exe` δείχνει σε `C:\Users\thana\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe` και η εκκίνησή του βγάζει `WinError 448: The path cannot be traversed because it contains an untrusted mount point`. Αυτό εξηγεί μεγάλο μέρος των failures σε compose, graphics encode, music bed, episode audio και captions. Δεν επαλήθευσα αν δουλεύει σε interactive session του PC. Από SSH πάντως δεν δουλεύει, άρα assemble/qc automation από εδώ θα σπάσει.
2. **Windows path separator bug στο video-system spec.** Test αποτυγχάνει επειδή το spec γράφει `workflow/video_system.json` ενώ ο έλεγχος περιμένει `workflow\video_system.json` και το χαρακτηρίζει stale. Αυτό είναι πραγματικό bug, όχι θέμα περιβάλλοντος, και χτυπάει 10 tests στο `test_video_system_apply.py`. Σε Windows PC αυτό μπορεί να μπλοκάρει render plan χωρίς λόγο.
3. **Capabilities/preflight δεν πιάνει την πραγματική κατάσταση.** Τα tests που ελέγχουν ότι ένα υγιές μηχάνημα αναγνωρίζεται ως υγιές αποτυγχάνουν. Αν το preflight δεν βλέπει σπασμένο ffmpeg, τότε δεν προστατεύει από render ωρών που θα σπάσει στο τέλος.
4. **Piper voice paths.** Δύο bilingual tests αποτυγχάνουν στον έλεγχο voice paths από config, παρότι τα Piper models υπάρχουν στο `models/piper/`.
5. Μικρότερες ομάδες: model library Blender, pattern/skills map σε νέο επεισόδιο, plan storyboard spec check, Jensen Huang motion regression.

Θετικά σημεία κώδικα:

- Κανένα TODO/FIXME/HACK στα tracked Python αρχεία εκτός `work/`.
- Κανένα bare `except:`.
- Μόνο 9 `except Exception` σε 7 αρχεία.
- Μόνο 1 `shell=True`, στο `tools/plan_storyboard.py`.
- Δεν βρέθηκαν πραγματικά secrets σε tracked text αρχεία. Τρία χτυπήματα τύπου AKIA ήταν μέσα σε base64 audio cache JSON, όχι keys.
- Το `python/requirements.txt` είναι hash-pinned, πολύ καλή πρακτική.
- Υπάρχει CI με Python tests, ruff και Node typecheck/tests.

Αρνητικά σημεία κώδικα:

- Μεγάλα αρχεία: `tools/blender/flight_clip_v2.py` 2.235 γραμμές, `tools/blender/models/world.py` 2.039, `storyboard_beats.py` 1.469, `assemble_episode.py` 1.120, `qc_episode.py` 1.072. Δεν είναι καταστροφή, αλλά οι αλλαγές εκεί θέλουν tests κάθε φορά.
- 341 `print()` σε 75 αρχεία. Για CLI pipeline είναι αποδεκτό, αλλά δυσκολεύει structured logging και dashboard.
- Το ruff δεν είναι εγκατεστημένο ούτε στο system Python ούτε στα venv, άρα ο έλεγχος που τρέχει στο CI δεν τρέχει τοπικά με την ίδια εντολή.
- Το παλιό TypeScript pipeline στο `src/` και `tests/` είναι ανενεργό από 2026-11-15, αλλά συνεχίζει να τρέχει στο CI και να μπερδεύει το τι είναι το project.

## Περιβάλλον PC

- System Python: 3.14.8, με pytest, numpy, Pillow, anthropic, αλλά χωρίς kokoro και ruff.
- `.venv`: Python 3.12.14, με kokoro/onnxruntime, αλλά χωρίς pytest, ruff και anthropic. Αυτό είναι το reproducible narration venv.
- `.venv-greek-tts`: Python 3.14.8, για Piper ελληνικά, χωρίς Pillow/pytest.
- `.venv-xpu`: 4,19 GB και σπασμένο. Βγάζει `uv trampoline failed to spawn Python child process`. Είναι νεκρός χώρος αν δεν χρησιμοποιείται πια.
- Blender υπάρχει vendored στο `tools/blender-4.5.15-windows-x64/blender.exe`, αλλά δεν είναι στο PATH και το `BLENDER_EXE` δεν είναι ορισμένο στο SSH περιβάλλον.
- Τα models υπάρχουν: Kokoro 310 MB, voices, Piper ελληνικά και αγγλικά από περίπου 60 MB το καθένα.
- Η τεκμηρίωση για interpreters υπάρχει στο `workflow/capabilities.json` και είναι καλή, αλλά η πράξη έχει drift: τρία venv, τρεις ρόλοι, κανένα με όλα τα εργαλεία.

## Τεκμηρίωση

- Το `README.md` είναι καλό και ενημερωμένο: pipeline, stages, εντολές, κανόνες.
- Το `docs/english-master.md` εξηγεί σωστά το ένα master ανά run και τα per-language paths.
- Το `.memory/STATE.md` είναι 61,5 KB και παλιό σε κρίσιμα σημεία. Λέει ακόμα για branch `storyboard-replan-whole` και καταστάσεις που έχουν ξεπεραστεί. Αυτό είναι επικίνδυνο για τον επόμενο agent, γιατί θα διαβάσει λάθος παρόν.
- Το `work/canada-ai-cyber/HANDOFF.md` είναι από 2026-12-03 και λέει ότι δεν υπάρχει master, ενώ ελληνικό master υπάρχει. Επίσης παλιό.
- Υπάρχουν μεγάλα docs: `PRODUCTION-GUIDE.md` 101 KB, `qc-gates-replan.md` 56 KB, `storyboard-replan.md` 28 KB. Η γνώση υπάρχει, αλλά είναι διασκορπισμένη και μέρος της έχει λήξει.

## Κίνδυνοι

1. **Να ξεκινήσει render ωρών και να σπάσει στο assemble** λόγω ffmpeg symlink. Αυτό είναι το πιο ακριβό σενάριο.
2. **Να χαθεί δουλειά από untracked αρχεία.** Υπάρχουν 73 untracked entries, redesign candidates και private draft. Ένα λάθος `git clean` θα τα έσβηνε.
3. **Να γεμίσει ο F:.** Το project πιάνει περίπου 77 GB με worktrees και `.git` garbage, σε δίσκο με 78 GB ελεύθερα.
4. **Να μπερδευτεί ο επόμενος agent** από παλιό STATE/HANDOFF και 28 branches.
5. **Να θεωρηθεί έτοιμο το αγγλικό επεισόδιο** επειδή υπάρχει branch, ενώ δεν έχει τρέξει κανένα stage μετά τη narration και δεν υπάρχει αγγλικό master.
6. **Να γίνει merge χωρίς πράσινα tests.** Το `english-master` είναι ένα commit, αλλά το suite στο PC δεν είναι πράσινο σήμερα.

## Προτάσεις με σειρά προτεραιότητας

### Πρώτα, πριν από οποιοδήποτε render

1. Διόρθωσε το ffmpeg ώστε να τρέχει και από SSH/automation, όχι μόνο interactive. Ιδανικά βάλε πραγματικό `ffmpeg.exe` σε σταθερό path του project ή στο `C:\DATA\tools\bin`, και κάνε το preflight να το εκτελεί πραγματικά με `-version`.
2. Διόρθωσε το path separator bug στο video-system spec, ώστε `workflow/video_system.json` και `workflow\video_system.json` να θεωρούνται ίδιο path σε Windows.
3. Ξανατρέξε τα αποτυχημένα test groups και μετά όλο το suite. Στόχος: 0 failures στο PC, ή ρητή λίστα εξαιρέσεων με λόγο.

### Μετά, καθάρισμα χώρου και Git

4. Πάρε backup/λίστα των untracked και των 2 stashes, αποφάσισε τι κρατάς, και μετά καθάρισε worktrees που έχουν γίνει merge. Μόνο τα nested worktrees είναι περίπου 32 GB.
5. Κάνε προσεκτικό `git gc` αφού επιβεβαιωθεί ότι τα unreachable/loose objects δεν χρειάζονται. Αναμενόμενο κέρδος: περίπου 18 GB.
6. Σβήσε ή ξαναφτιάξε το `.venv-xpu`. Αν δεν χρησιμοποιείται, είναι 4,19 GB νεκρά.
7. Κλείσε ή αρχειοθέτησε τα παλιά `claude/*` branches που έχουν γίνει merge. Κράτα ορατά μόνο `main`, `english-master` μέχρι merge, `dashboard` αν το θες, και ό,τι είναι πραγματικά ενεργό.

### Μετά, παραγωγή

8. Αποφάσισε merge του `english-master` στο `main` μόνο αφού τα tests γίνουν πράσινα. Είναι ένα commit και η κατεύθυνση είναι σωστή.
9. Τρέξε τα αγγλικά stages σε draft profile πρώτα: shots, captions, lengths, plan, ingest, render draft, assemble, qc. Μην πας κατευθείαν σε full 1080p 7 ωρών.
10. Ενημέρωσε `.memory/STATE.md` και `HANDOFF.md` με το πραγματικό παρόν: ελληνικό master υπάρχει, αγγλικό όχι, branch, tests, ffmpeg θέμα, επόμενο βήμα.

### Βελτιώσεις που αξίζουν αργότερα

11. Βάλε ruff στο ίδιο περιβάλλον που τρέχει τα tests, ώστε τοπικά και CI να ελέγχουν το ίδιο πράγμα.
12. Αποφάσισε για το παλιό TypeScript `src/`: ή αρχειοθέτησέ το εκτός CI ή γράψε καθαρά ότι είναι legacy reference. Τώρα πληρώνεις CI χρόνο και σύγχυση.
13. Μείωσε τα διπλά tracked archive images. Βρέθηκαν 14 ομάδες διπλών μεγάλων αρχείων, περίπου 106 MB χαμένα, κυρίως ίδια εικόνες σε `euv-machine` και `the-light-machine`.
14. Πρόσθεσε ένα `doctor` command που ελέγχει ffmpeg, Blender, venv, models, ελεύθερο χώρο και git garbage πριν από κάθε παραγωγή.

## Τι δεν έλεγξα

- Δεν έτρεξα render, assemble ή narration. Το audit ήταν read-only.
- Δεν έτρεξα `git fsck` ούτε `git gc`.
- Δεν επαλήθευσα αν το ffmpeg δουλεύει σε interactive session του PC. Από SSH δεν δουλεύει.
- Δεν έλεγξα οπτικά την ποιότητα του ελληνικού master. Υπάρχει αρχείο και QC report με 2 warnings, αλλά αυτό δεν είναι ποιοτική κρίση.
- Δεν έτρεξα τα Node tests, γιατί το TypeScript pipeline είναι δηλωμένα ανενεργό και το `npm` από SSH έβγαλε WinError 448 στο shim.

## Τελική βαθμολογία

- Αρχιτεκτονική pipeline: 8/10
- Tests και QC σκέψη: 8/10
- Κατάσταση παραγωγής σήμερα: 5/10
- Υγιεινή Git/χώρου: 3/10
- Περιβάλλον PC: 5/10
- Τεκμηρίωση: 6/10, καλή αλλά με παλιά STATE/HANDOFF

Το project δεν θέλει ξαναγράψιμο. Θέλει καθάρισμα, δύο διορθώσεις και ένα πράσινο test run. Μετά μπορεί να παράγει.
