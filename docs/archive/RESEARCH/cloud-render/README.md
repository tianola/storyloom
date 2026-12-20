# Storyloom — δοκιμές cloud GPU render

Στόχος: να μετρήσουμε με πραγματικά νούμερα αν αξίζει να renderάρουμε τα
beats του canada-ai-cyber σε cloud GPU αντί για την RX 580, και αν ναι
να κερδίσουμε το αγγλικό επεισόδιο γρήγορα. Τοπικά μετρημένα:
draft beat-01 = 269,3s (870 frames, 0,310 s/frame), draft επεισόδιο
≈73 λεπτά, full επεισόδιο ≈421 λεπτά.

## Τι περιέχει αυτός ο φάκελος

- `bundle/storyloom-bundle.zip` — το ελάχιστο bundle που χρειάζεται ένα
  beat render (κώδικας builder, workflow, fonts, αρχεία αγγλικού
  επεισοδίου). Χτίζεται από το `bundle-src/` με `python3 make_bundle.py`.
- `bundle/manifest.json` — αρχεία, μεγέθη, hashes του bundle.
- `worker/render_beats.py` — κοινός Linux worker: κατεβάζει Blender
  4.5.15 (δοκιμασμένο fallback· η latest stable 5.3.1 σπάει τον
  builder, δες portability σημεία), ξεπακετάρει το bundle, renderάρει τα
  beats που του ζητήσεις με τον υπάρχοντα builder αμετάβλητο, γράφει
  `timings.json` (setup, ανά beat χρόνος/frames/s-per-frame).
- `modal/modal_app.py` — Modal app: ένα beat πρώτα, επεισόδιο μόνο με
  ρητό flag, εκτίμηση κόστους και σκληρό cap πριν τρέξει οτιδήποτε.
- `kaggle/kaggle_run.py` + `kaggle/storyloom-kaggle.ipynb` — Kaggle
  notebook που μοιράζει τα beats στις 2 T4 παράλληλα.

## Τι ανεβαίνει πού (privacy)

Στο cloud ανεβαίνει **μόνο** το bundle: κώδικας του builder, workflow
JSON, τα Inter fonts, και από το επεισόδιο τα `episode.json`,
`storyboard-en.json`, `shot_lengths-en.json`,
`video-system-spec-en.json`, `word_timing-en.json`, `shots-en.json`,
`archive.json`. Δεν ανεβαίνουν: αφήγηση/φωνή, μουσική, archive βίντεο,
renders, script κείμενα, credentials. Το assemble (ήχος, archive shot,
captions) μένει τοπικά στο PC, όπου ήδη υπάρχουν όλα. Τα beats που
γυρίζουν είναι βουβά mp4 ανά beat, ίδια με αυτά που γράφει το τοπικό
render στο `renders/3d-en/`, μαζί με τα sidecars τους.

## Δοκιμή 1 — Modal (η γρήγορη, παράλληλη)

Τι χρειάζεται από εσένα, Θανάση:

1. Λογαριασμός στο modal.com (Starter, δωρεάν, 30 δολάρια credits/μήνα).
2. **Κάρτα στον λογαριασμό** — η Modal την απαιτεί για GPU jobs ακόμη
   κι αν μείνουμε μέσα στα credits. Βάλε και workspace spending limit
   στο dashboard (π.χ. 5 δολάρια) πριν το πρώτο run.
3. Στον υπολογιστή όπου θα τρέξει η εντολή: `pip install modal` και
   `modal token new` (ανοίγει browser για έγκριση).

Μετά, από αυτόν τον φάκελο:

```
modal run modal/modal_app.py                # ΜΟΝΟ beat-01 draft, L4
modal run modal/modal_app.py --gpu T4       # σημείο σύγκρισης τιμής
modal run modal/modal_app.py --episode --i-approve-episode \
    --profile draft --max-spend-usd 5       # 19 beats, έως 10 GPU
```

Ασφάλεια κόστους: το script υπολογίζει worst-case εκτίμηση από τις
δημοσιευμένες τιμές (T4 $0,54/h, L4 $0,74/h, L40S $1,99/h, έλεγχος
2026-12-15, συν CPU/memory) και **αρνείται** να τρέξει αν ξεπερνά το
`--max-spend-usd` (default $2). Χωρίς `--i-approve-episode` το επεισόδιο
δεν ξεκινά ποτέ. Timeout 30 λεπτά ανά container, καμία επανάληψη
(retries=0).

Γιατί L4 default: το Eevee είναι rasterizer. Η L40S κοστίζει 2,7 φορές
την L4 αλλά σε αυτό το φορτίο αναμένεται το πολύ 1,5–2 φορές ταχύτερη
ανά frame, άρα χάνει σε κόστος/frame και κερδίζει μόνο σε wall-clock.
Η T4 είναι φθηνότερη ανά ώρα αλλά Turing, η πιο αργή. Η δοκιμή ενός
beat σε L4 (και προαιρετικά T4) θα το επιβεβαιώσει με νούμερα.

## Δοκιμή 2 — Kaggle (πραγματικά δωρεάν)

Τι χρειάζεται από εσένα:

1. Λογαριασμός Kaggle με **phone verification** (χωρίς κάρτα).
   Δίνει περίπου 30 GPU ώρες/εβδομάδα σε 2x T4, sessions έως 12 ώρες,
   20 GB αποθηκευμένο output.
2. Δημιουργία **Dataset** (private) με τρία αρχεία:
   `bundle/storyloom-bundle.zip`, `worker/render_beats.py`,
   `kaggle/kaggle_run.py`.
3. Νέο Notebook: ανέβασε το `kaggle/storyloom-kaggle.ipynb`, βάλε
   accelerator **GPU T4 x2**, προσάρτησε το dataset ως Input, τρέξε
   τα cells. Πρώτα τρέχει probe `beat-01,beat-02` (ένα ανά GPU).
   Για όλο το επεισόδιο άλλαξε `STORYLOOM_BEATS` σε `all`.
4. Κατέβασε το output (`/kaggle/working/out`) από το notebook.

Σημείωση: το πρώτο run κατεβάζει Blender ~360 MiB μέσα στο session
(μετράει στο setup του timings.json). Τα mp4 των 19 beats draft είναι
τάξης δεκάδων MB συνολικά, πολύ κάτω από το όριο των 20 GB.

## Εκτιμήσεις (με παραδοχές, όχι υποσχέσεις)

Παραδοχή ταχύτητας: μία T4/L4 σε Eevee draft να είναι 1,5–3 φορές
ταχύτερη ανά frame από την RX 580 (0,310 s/frame τοπικά). Αυτό είναι
ακριβώς που θα μετρήσει η δοκιμή ενός beat· μέχρι τότε είναι εκτίμηση.

- **Modal, draft επεισόδιο:** 19 beats σε 10 L4 παράλληλα. Κάθε
  container κάνει 1–2 beats. Wall-clock εκτίμηση **5–15 λεπτά**
  (μαζί με setup), κόστος εκτίμηση **$0,30–$1,00**, δηλαδή μέσα στα
  μηνιαία credits με μεγάλη άνεση.
- **Modal, full επεισόδιο:** τοπικά 421 λεπτά. Παράλληλα σε 10 L4,
  wall-clock εκτίμηση **30–70 λεπτά**, κόστος **$2–$6**. Ακόμη μέσα
  στα $30 credits για ένα επεισόδιο τον μήνα.
- **Kaggle, draft επεισόδιο:** 2 T4 παράλληλα, wall-clock εκτίμηση
  **15–35 λεπτά**, κόστος **μηδέν**, με κατανάλωση περίπου 0,5–1 ώρα
  από τις 30 εβδομαδιαίες GPU ώρες (μετράει και τις δύο κάρτες).
- **Kaggle, full επεισόδιο:** wall-clock εκτίμηση **1,5–3,5 ώρες**,
  ακόμη μέσα σε ένα 12ωρο session και στο εβδομαδιαίο quota.

## Κριτήρια κρίσης

Η δοκιμή ενός beat κρίνεται σε τέσσερα πράγματα:

1. **s/frame** έναντι 0,310 τοπικά (draft beat-01). Κάτω από ~0,15
   σημαίνει ότι το cloud κερδίζει καθαρά ακόμη και σε μία GPU.
2. **Setup overhead**: χρόνος image/download/unpack ανά container.
   Αν είναι πάνω από ~3 λεπτά, η παραλληλία σε πολλά μικρά beats
   χάνει μέρος του κέρδους.
3. **Εικόνα**: σύγκριση frames cloud vs τοπικό draft (ίδιο beat,
   ίδια δευτερόλεπτα). Διαφορές driver/Eevee μεταξύ NVIDIA και AMD
   είναι πιθανές· θέλουμε οπτικά ισοδύναμο, όχι bit-identical.
4. **Κόστος ανά επεισόδιο** από το timings.json και τις τιμές,
   έναντι των $30 credits (Modal) ή του quota (Kaggle).

Αν το beat-01 βγει καλό, το επόμενο βήμα είναι το επεισόδιο draft στο
Modal για να κερδίσουμε το αγγλικό master γρήγορα, και μετά απόφαση
για full profile στο cloud ή τοπικά.

## Γνωστά portability σημεία

- Ο builder δεν έχει Windows paths: fonts και spec λύνονται σχετικά
  με τη ρίζα του repo (`tools/blender/video_system_apply.py`,
  `tools/blender/models/kit.py`). Το μόνο Windows-specific είναι το
  `workflow/blender.json` (vendored blender.exe), που ο worker
  παρακάμπτει καλώντας απευθείας το Linux Blender.
- Headless Eevee σε Linux γίνεται μέσω EGL (Blender 3.4+). Ο worker
  ξεκαθαρίζει `DISPLAY` και βάζει
  `NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics`. Χωρίς το
  `graphics` capability το Eevee πέφτει σε software OpenGL ή σκάει —
  αυτό είναι το πρώτο πράγμα που θα δείξει η δοκιμή αν πάει στραβά,
  και η εναλλακτική είναι Xvfb (αργό, software) ή άλλη πλατφόρμα,
  όχι αλλαγή κώδικα.
- Τα beats αυτού του επεισοδίου είναι document/diagram σκηνές χωρίς
  ανθρώπους και world assets, οπότε τα 2 GB MakeHuman και τα Poly
  Haven assets **δεν** χρειάζονται στο bundle. Επεισόδιο με ανθρώπους
  ή world σκηνές θα θέλει μεγαλύτερο bundle. Προσοχή όμως: το
  `tools/pixel/` (people.py, sprites.py) χρειάζεται **πάντα**, γιατί
  το `place_cast` κάνει import το `people` χωρίς όρο — χωρίς αυτό
  κάθε beat πεθαίνει με ModuleNotFoundError πριν το render. Βρέθηκε
  2026-12-15 τρέχοντας πραγματικά τον builder σε Linux Blender· τα
  αρχεία pixel στο bundle-src ήρθαν από το GitHub main του repo
  (origin), οπότε πριν το πρώτο cloud run αξίζει ένα diff με το PC.
- Το download.blender.org απαντάει **403 σε datacenter IPs**
  (επαληθεύτηκε 2026-12-15), δηλαδή ακριβώς εκεί που τρέχουν Modal
  και Kaggle. Ο worker και το Modal image κατεβάζουν Blender από τα
  επίσημα mirrors (OCF Berkeley, NLUUG, Clarkson) και μόνο τελευταία
  από το origin.
- Επαλήθευση 2026-12-15 σε αυτό το VM (Linux, χωρίς GPU): το bundle
  ξεπακετάρεται και **και τα 19 beats χτίζονται** με
  `storyboard_beats.py --check` σε Blender 4.5.15, με framing
  σημειώσεις μόνο σε beat-03 (κείμενο κομμένο στην άκρη) και beat-09
  (tag εκτός οθόνης). Πραγματικό render δεν δοκιμάστηκε εδώ γιατί το
  VM δεν έχει libEGL/GPU· αυτό ακριβώς θα δείξει η δοκιμή ενός beat
  στο cloud.
- **Blender 5.3.1 (latest stable) δοκιμάστηκε και σπάει τον builder**
  (2026-12-15, ίδιο VM): το enum `BLENDER_EEVEE_NEXT` δεν υπάρχει
  πλέον (έγινε `BLENDER_EEVEE`) και μετά από αυτό το
  `Action.fcurves` δεν υπάρχει στα slotted actions. Άρα η μετάβαση
  σε 5.x θέλει δική της δουλειά στον builder του repo, με tests.
  Μέχρι τότε το cloud τρέχει 4.5.15 ως ρητό, δοκιμασμένο fallback,
  σύμφωνα με τον κανόνα latest-stable-εκτός-αν-σπάει.
- Το archive shot (ottawa-2014) δεν renderάρεται στο cloud· μπαίνει
  στο assemble τοπικά, όπως και τώρα.
