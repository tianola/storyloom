# Storyloom — Πλάνο 2026-12-15

Βασισμένο στο audit της 2026-12-15 για το `F:\AI-PROJECTS\longform-explainer`.
Στόχος: να βγει το πρώτο αγγλικό master του canada-ai-cyber με ασφάλεια, χωρίς να χαθεί δουλειά, και μετά το Storyloom να γίνει επαναλήψιμο εργαλείο παραγωγής αντί για συλλογή από branches και πειράματα.

Κανόνες που κρατάμε σε όλο το πλάνο:

- Ένα master ανά run. Αγγλικά default, ελληνικά μόνο όταν τα ζητήσεις ρητά.
- Free only. Τίποτα paid και κανένα upload χωρίς έγκρισή σου.
- Κανένα render ωρών πριν περάσουν τα φθηνά gates.
- Καμία διαγραφή untracked, stash, worktree ή branch πριν γίνει inventory και backup λίστα.
- Κάθε φάση τελειώνει με επαλήθευση, όχι με υπόσχεση.

## Σύνοψη φάσεων

| Φάση | Τι πετυχαίνουμε | Εκτίμηση δουλειάς | Gate για να προχωρήσουμε |
|---|---|---:|---|
| 0 | Ασφάλεια δουλειάς και inventory | 30–60 λεπτά | Λίστα untracked/stashes/worktrees με απόφαση keep/archive/delete |
| 1 | Διόρθωση blockers ffmpeg και path bug | 1–3 ώρες | ffmpeg τρέχει από SSH, spec stale bug κλειστό |
| 2 | Πράσινα tests | 1–4 ώρες | 0 failures ή ρητές εξαιρέσεις με λόγο |
| 3 | Merge english-master στο main | 30 λεπτά | main = αγγλικά default, PC συγχρονισμένο |
| 4 | Ξεμπλοκάρισμα shots/archive gate | 1–2 ώρες + απόφασή σου | EN shots stage περνάει νόμιμα, χωρίς χαλάρωση QC στα κρυφά |
| 5 | Αγγλικό draft end to end | περίπου 73 λεπτά render + έλεγχος | Υπάρχει EN draft master και QC report |
| 6 | Review και διορθώσεις | 1 συνεδρία | Λίστα διορθώσεων κλειστή ή αποδεκτή |
| 7 | Full master | περίπου 7 ώρες render, ιδανικά βράδυ | EN 1080p master + QC + οπτικός έλεγχος |
| 8 | Καθάρισμα Git/χώρου | 1–2 ώρες | Τουλάχιστον 40 GB πίσω, χωρίς απώλεια |
| 9 | Τεκμηρίωση και doctor command | 2–3 ώρες | Νέος agent καταλαβαίνει το παρόν σε 5 λεπτά |
| 10 | Επόμενο επεισόδιο επαναλήψιμα | επόμενο project | Νέο επεισόδιο ξεκινάει από template, όχι από μνήμη |

Οι χρόνοι είναι εκτιμήσεις δουλειάς, όχι υποσχέσεις ημερολογίου. Τα renders είναι μετρημένα: draft 720p περίπου 72,6 λεπτά για όλο το επεισόδιο, full 1080p περίπου 421 λεπτά.

---

## Φάση 0 — Ασφάλεια πριν αγγίξουμε οτιδήποτε

Γιατί πρώτα: υπάρχουν 73 untracked entries, 3 modified αρχεία, 2 stashes, 13 worktrees και redesign candidates. Το μεγαλύτερο ρίσκο σήμερα δεν είναι bug. Είναι να χαθεί δουλειά από καθάρισμα.

Βήματα:

1. Inventory untracked με μέγεθος και ημερομηνία, χωρισμένο σε: canada-ai-cyber, redesign candidates, character/scruff, QC reviews, skills, scratch.
2. Inventory των 2 stashes: τι περιέχουν, αν υπάρχει ήδη αλλού, αν χρειάζονται.
3. Inventory worktrees: branch, τελευταίο commit, μέγεθος, merged ή όχι.
4. Backup λίστα σε αρχείο, και αντίγραφο των κρίσιμων untracked εκτός repo, σε φάκελο που θα ονομάσουμε καθαρά με ημερομηνία.
5. Απόφαση για κάθε ομάδα: keep στο repo, archive εκτός repo, delete.

Gate: καμία διαγραφή πριν υπάρξει αυτή η λίστα και την εγκρίνεις.

## Φάση 1 — Διόρθωση των δύο blockers

### 1A. ffmpeg

Πρόβλημα: το ffmpeg δείχνει σε WinGet symlink και από SSH/automation βγάζει WinError 448, untrusted mount point. Αν αυτό σπάσει στο assemble, χάνεται render ωρών.

Βήματα:

1. Βρες το πραγματικό `ffmpeg.exe` πίσω από το symlink.
2. Βάλε σταθερό, πραγματικό binary σε path που δεν εξαρτάται από WinGet Links, ιδανικά σε εργαλεία του PC ή μέσα σε ignored φάκελο του project.
3. Κάνε το pipeline να βρίσκει ffmpeg με σειρά: env var, σταθερό path, PATH. Όχι τυφλή εμπιστοσύνη στο PATH.
4. Το preflight/capabilities να εκτελεί πραγματικά `ffmpeg -version` και ένα μικρό encode test, όχι μόνο να ελέγχει ότι υπάρχει αρχείο.
5. Επαλήθευση από SSH και από interactive session.

Gate: `ffmpeg -version` και μικρό encode δουλεύουν και από SSH.

### 1B. Windows path separator bug

Πρόβλημα: spec με `workflow/video_system.json` χαρακτηρίζεται stale επειδή ο έλεγχος περιμένει `workflow\video_system.json`.

Βήματα:

1. Κανονικοποίηση paths πριν από σύγκριση, με μία κοινή συνάρτηση.
2. Ίδια κανονικοποίηση σε `video_system_apply`, `plan_storyboard` και `qc_render_spec`, ώστε να μην ξαναεμφανιστεί αλλού.
3. Regression test με forward slash, backslash και mixed path.

Gate: τα 10 αποτυχημένα `test_video_system_apply` tests περνάνε.

## Φάση 2 — Πράσινα tests

Σημερινή βάση: 45 failed, 1.164 passed, 38 skipped, 14 errors.

Βήματα με σειρά ομάδων, όχι ένα ένα τυχαία:

1. Ξανατρέξε compose, graphics encode, music bed, episode audio και captions μετά τη διόρθωση ffmpeg. Αναμένεται να κλείσει μεγάλο μέρος των failures.
2. Διόρθωσε capabilities/preflight ώστε να πιάνει σπασμένο ffmpeg και σπασμένο venv.
3. Διόρθωσε Piper voice paths από config.
4. Κοίτα model library, pattern/skills map, plan storyboard και Jensen Huang motion regression.
5. Βάλε ruff στο περιβάλλον που τρέχει τα tests, ώστε τοπικά και CI να ελέγχουν το ίδιο.
6. Τρέξε όλο το suite στο PC και σημείωσε αποτέλεσμα με ημερομηνία.

Gate: 0 failures και 0 errors, ή μικρή λίστα εξαιρέσεων που εγκρίνεις ρητά με λόγο και ημερομηνία επανεξέτασης. Τα skipped πρέπει να έχουν λόγο, όχι να κρύβουν σπασμένο toolchain.

## Φάση 3 — Merge english-master

Το `english-master` είναι ένα commit μπροστά από το `main`, με 60 αρχεία. Η κατεύθυνση είναι αυτή που ζήτησες: ένα master ανά run, αγγλικά default.

Βήματα:

1. Merge μόνο μετά τα πράσινα tests.
2. Ενημέρωση README/STATE ώστε το main να λέει την αλήθεια.
3. Συγχρονισμός PC στο νέο main.
4. Dry-run EN και EL για επιβεβαίωση ότι οι εντολές δείχνουν σωστά paths.

Gate: το PC είναι στο main, dry-run αγγλικών δείχνει τα σωστά επόμενα stages, ελληνικά τρέχουν μόνο με `--lang el`.

## Φάση 4 — Ξεμπλοκάρισμα shots και archive gate

Αυτό είναι το γνωστό μπλοκάρισμα από 2026-12-08: το shots-hint βάζει archive shot ottawa-2014 στο u004, αλλά το u004 δεν ονομάζει Parliament Hill/Ottawa σε καμία γλώσσα. Στα ελληνικά περνάει επειδή υπάρχει ήδη `shots.json` και το stage παρακάμπτεται. Στα αγγλικά πρέπει να παραχθεί από την αρχή και το gate το σταματάει.

Έχεις δύο καθαρές επιλογές:

### Επιλογή Α — Αλλαγή hint ή κειμένου

Αλλάζουμε το hint ή το u004 ώστε το archive shot να ταιριάζει με αυτό που λέει η αφήγηση.

- Πλεονέκτημα: μικρή αλλαγή, γρήγορη.
- Μειονέκτημα: μπορεί να χειροτερέψει editorially το επεισόδιο για να ικανοποιήσει gate.

### Επιλογή Β — Σωστός διαχωρισμός gate, προτεινόμενη

Χωρίζουμε τα archive shots σε δύο είδη:

- Evidence shots: πρέπει να αποδεικνύουν συγκεκριμένο ισχυρισμό και να ταιριάζουν με το κείμενο.
- Place-establishing shots: δείχνουν τόπο/πλαίσιο, επιτρέπονται όταν έχουν πηγή, άδεια, σωστή λεζάντα και δεν παρουσιάζονται ως απόδειξη.

Το gate συνεχίζει να ελέγχει πηγή, άδεια, διάρκεια, ποσοστό archive και λεζάντα. Δεν χαλαρώνει στα κρυφά. Γίνεται πιο σωστό.

Gate: EN shots stage περνάει, με τεκμηριωμένο λόγο για το ottawa shot.

Απόφαση που χρειάζομαι από εσένα: Α ή Β. Προτείνω Β.

## Φάση 5 — Αγγλικό draft end to end

Στόχος δεν είναι το τέλειο master. Στόχος είναι να αποδειχθεί ότι όλη η αλυσίδα δουλεύει στα αγγλικά.

Βήματα:

1. EN shots, captions, lengths, plan.
2. Ingest archive.
3. Render σε draft profile 720p, περίπου 73 λεπτά.
4. Assemble EN draft.
5. QC EN με report.
6. Montage/stills για γρήγορο οπτικό έλεγχο ανά beat.
7. Έλεγχος ήχου, υποτίτλων, labels και ρυθμού.

Gate: υπάρχει αγγλικό draft master που παίζει από αρχή μέχρι τέλος, με QC report. Αν σπάσει κάτι, σπάει φθηνά στο draft, όχι μετά από 7 ώρες.

## Φάση 6 — Review σαν θεατής, όχι σαν μηχανικός

Βλέπουμε το draft και σημειώνουμε μόνο ό,τι αλλάζει την εμπειρία:

- Καταλαβαίνεται η ιστορία χωρίς εξήγηση;
- Η φωνή ακούγεται φυσική και καθαρή;
- Τα labels διαβάζονται σε κινητό και τηλεόραση;
- Υπάρχουν beats που κρατάνε πολύ ή κινούνται άσκοπα;
- Το archive μπαίνει εκεί που βοηθάει ή εκεί που έτυχε;
- Ο ρυθμός κρατάει μέχρι το τέλος;

Κάθε διόρθωση μπαίνει σε μία από τρεις κατηγορίες: must fix πριν full render, nice to have, επόμενο επεισόδιο.

Gate: τα must fix κλείνουν και ξανατρέχει μόνο ό,τι επηρεάζεται, όχι όλο το pipeline από την αρχή χωρίς λόγο.

## Φάση 7 — Full master

Βήματα:

1. Πριν το full render, ένα beat σε full quality για σύγκριση με draft.
2. Απόφαση profile: full 1080p περίπου 7 ώρες, ή ενδιάμεσο profile αν η διαφορά δεν φαίνεται. Αυτό το μετράμε, δεν το μαντεύουμε.
3. Render ιδανικά βράδυ, με έλεγχο ελεύθερου χώρου, ρεύματος, sleep settings και κανένα δεύτερο Blender/make_episode ταυτόχρονα.
4. Assemble, QC, loudness, captions check.
5. Τελικό αρχείο με καθαρό όνομα, checksum και backup σε δεύτερο σημείο.

Gate: αγγλικό 1080p master, QC report, checksum, και οπτικός έλεγχος αρχής/μέσης/τέλους.

## Φάση 8 — Καθάρισμα Git και χώρου

Γίνεται μετά την παραγωγή ή παράλληλα μόνο όπου είναι αποδεδειγμένα ασφαλές.

Στόχοι:

- `.git`: από 18,6 GB σε κανονικό μέγεθος, με προσεκτικό gc/prune μετά από επιβεβαίωση ότι τα unreachable objects δεν χρειάζονται. Αναμενόμενο κέρδος περίπου 18 GB.
- Nested worktrees: περίπου 32 GB. Κρατάμε μόνο ό,τι είναι ενεργό.
- `.venv-xpu`: 4,19 GB σπασμένο. Διαγραφή ή ξαναφτιάξιμο, όχι και τα δύο μισά.
- Branches: από 28 local σε λίγα ορατά και ενεργά. Τα merged `claude/*` αρχειοθετούνται/διαγράφονται μετά από λίστα.
- Διπλά tracked archive images: περίπου 106 MB, μικρό αλλά εύκολο.
- Παλιά logs και scratch στο root: καθάρισμα αφού επιβεβαιωθεί ότι δεν χρειάζονται.

Gate: τουλάχιστον 40 GB ελεύθερα παραπάνω στον F:, git status καθαρό ή με μόνο γνωστή ενεργή δουλειά, και κανένα αρχείο να μην λείπει από inventory.

## Φάση 9 — Τεκμηρίωση και doctor

Στόχος: ο επόμενος agent, ή εσύ μετά από μήνα, να καταλαβαίνει το project σε 5 λεπτά.

Βήματα:

1. Ενημέρωση `.memory/STATE.md` με το πραγματικό παρόν. Το παλιό ιστορικό μπαίνει σε archive, όχι μπροστά.
2. Ενημέρωση `HANDOFF.md` του canada-ai-cyber ή κλείσιμό του αν το επεισόδιο τελείωσε.
3. Ένα `doctor` command που ελέγχει: Python interpreters, venv, ffmpeg πραγματική εκτέλεση, Blender path, models, ελεύθερο χώρο, git garbage, branch, dirty files.
4. Απόφαση για παλιό TypeScript `src/`: archive εκτός CI ή ρητό legacy. Όχι άλλο μπέρδεμα.
5. Απόφαση για dashboard branch: merge, ξαναφτιάξιμο πάνω στο νέο main, ή κλείσιμο. Το dashboard αξίζει μόνο αν δείχνει αληθινή κατάσταση από state files.

Gate: τρέχεις doctor και σου λέει καθαρά αν το PC είναι έτοιμο για παραγωγή.

## Φάση 10 — Επόμενο επεισόδιο σαν σύστημα

Μετά το canada-ai-cyber, ο στόχος αλλάζει από «να βγει ένα βίντεο» σε «να βγαίνει επεισόδιο κάθε φορά με τον ίδιο τρόπο».

Βήματα:

1. Template νέου επεισοδίου με script, claims, sources, storyboard, archive manifest και QC από την αρχή.
2. Checklist δημοσίευσης: τίτλος, περιγραφή, chapters, thumbnail, captions, credits, άδειες archive/φωνής.
3. Μέτρηση χρόνου ανά stage σε κάθε επεισόδιο, ώστε να ξέρουμε πού φεύγει ο χρόνος.
4. Render speed πειράματα μόνο με μετρήσεις probe, όχι με ελπίδες.
5. Archive sourcing κανόνες: πηγή, άδεια, evidence ή establishing, λεζάντα.
6. Voice κανόνες: πότε Piper/Kokoro, πότε ElevenLabs, κόστος/credits, έγκριση πριν ξοδευτούν.

Gate: νέο επεισόδιο ξεκινάει χωρίς να ψάχνουμε παλιά chats για να θυμηθούμε πώς δουλεύει.

---

## Τι δεν κάνουμε

- Δεν ξαναγράφουμε το pipeline από την αρχή. Δουλεύει.
- Δεν κάνουμε full render πριν draft.
- Δεν διαγράφουμε worktrees/stashes/untracked για να «καθαρίσει» πριν inventory.
- Δεν χαλαρώνουμε QC gate στα κρυφά για να περάσει ένα shot.
- Δεν κάνουμε merge με κόκκινα tests.
- Δεν προσθέτουμε paid εργαλεία.
- Δεν ανοίγουμε νέο μεγάλο feature πριν βγει αγγλικό draft.

## Αποφάσεις που χρειάζονται από εσένα

1. Archive gate: επιλογή Α αλλαγή hint/κειμένου ή Β διαχωρισμός evidence/establishing. Προτείνω Β.
2. Μετά το draft review: full 1080p 7 ωρών ή ενδιάμεσο profile αν η διαφορά δεν φαίνεται.
3. Dashboard branch: merge, ξαναφτιάξιμο ή κλείσιμο, αφού πρώτα σταθεροποιηθεί το main.
4. Καθάρισμα: έγκριση λίστας διαγραφών όταν φτάσουμε στη Φάση 8.

## Προτεινόμενη σειρά εκτέλεσης από εδώ

1. Φάση 0 inventory και backup λίστα.
2. Φάση 1 ffmpeg και path bug.
3. Φάση 2 πράσινα tests.
4. Φάση 3 merge english-master.
5. Απόφασή σου για archive gate, μετά Φάση 4.
6. Φάση 5 αγγλικό draft.
7. Review μαζί.
8. Full master βράδυ.
9. Καθάρισμα και doctor.

Αν εγκρίνεις αυτό το πλάνο, ξεκινάω από Φάση 0 και Φάση 1, χωρίς διαγραφές και χωρίς render.
