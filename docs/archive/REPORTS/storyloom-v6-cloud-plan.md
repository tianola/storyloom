# Storyloom Wi-Fi v6 — σχέδιο cloud render (Kaggle πρώτα, Modal εναλλακτικά)

Ημερομηνία ελέγχου: 2026-12-20. **Δεν έγινε κανένα paid run, δεν ξοδεύτηκε τίποτα, δεν ζητήθηκαν credentials.**
Ελέγχθηκαν: `~/workspace/storyloom-cloud-render/README.md`, `kaggle/kaggle_run.py`,
`kaggle/storyloom-kaggle.ipynb`, `modal/modal_app.py`, `worker/render_beats.py`,
`make_bundle.py`, `bundle/manifest.json` + το ίδιο το `bundle/storyloom-bundle.zip`.
Και τα τέσσερα Python scripts περνούν `py_compile`. Αυτό όμως **δεν** σημαίνει ότι μπορούν
να renderάρουν το Wi-Fi v6 — δες το μπλοκάρισμα Νο 1, που είναι το σοβαρότερο.

---

## 1. Το κρίσιμο εύρημα: το υπάρχον bundle ΔΕΝ είναι το Wi-Fi v6

Το cloud πακέτο που υπάρχει σήμερα χτίστηκε 2026-12-15 για **άλλο έργο**: το αγγλικό
επεισόδιο `canada-ai-cyber` (19 beats, οριζόντιο). Αποδείξεις από τα ίδια τα αρχεία:

- `bundle/manifest.json`: 68 αρχεία, 4.106.941 bytes raw, zip 1,9 MiB. Μέσα υπάρχουν
  `work/canada-ai-cyber/{episode,storyboard-en,shot_lengths-en,shots-en,video-system-spec-en,word_timing-en,archive}.json`
  και `workflow/video_system_canada_ai_cyber.json`. **Κανένα αρχείο Wi-Fi.**
- `worker/render_beats.py` έχει σκληροκωδικοποιημένα: `EPISODE = "work/canada-ai-cyber"`,
  `ALL_BEATS = beat-01..beat-19`, `fps = 30`, `--lang en`, entrypoint
  `tools/blender/storyboard_beats.py`, και διαβάζει διάρκειες από `shot_lengths-en.json`.
- `kaggle/kaggle_run.py` και `modal/modal_app.py` έχουν επίσης `ALL_BEATS` 19 beats.
- Το Wi-Fi short είναι άλλο pipeline: κάθετο 1080×1920, το v5 βγήκε 73,041 s με
  24/24 gates PASS (πηγή: `~/workspace/your_files/storyloom-v5-progress.md`), ο κώδικάς του
  ζει στο PC στον κλάδο `storyloom-remake` και **δεν υπάρχει σε αυτό το VM** σε μορφή
  bundle. Δεν ξέρουμε από εδώ: ποιο είναι το render entrypoint του v6, αν το 3D κομμάτι
  είναι Blender/Eevee ή άλλο renderer, ποια assets (dark realistic router κ.λπ.) χρειάζεται,
  σε πόσα shots/frame ranges σπάει, ποιο fps.

**Συμπέρασμα χωρίς ωραιοποίηση:** αν τρέξουμε σήμερα το Kaggle notebook ή το Modal app
όπως είναι, στην καλύτερη περίπτωση θα renderάρουν beats του canada-ai-cyber — όχι το
Wi-Fi v6. Άρα η σειρά δουλειάς είναι: (α) νέο bundle v6 από το PC, (β) προσαρμογή worker
σε shots/frame-ranges του short, (γ) probe, (δ) full. Ο λογαριασμός Kaggle/Modal είναι
το εύκολο κομμάτι· το bundle είναι το πραγματικό μπλοκάρισμα.

### Τι πρέπει να περιέχει το bundle v6 (checklist για το PC)

Από το repo στο PC (κλάδος `storyloom-remake`, η κατάσταση που θα γίνει v6) πρέπει να
απομονωθεί το ελάχιστο σύνολο για **βουβό** render εικόνας, όπως ακριβώς έγινε για το
canada (ήχος/captions/assemble μένουν τοπικά):

1. Render entrypoint + όλος ο κώδικας που κάνει import (με έλεγχο imports σε καθαρό
   Linux, όχι μόνο στο PC — το μάθημα του `tools/pixel/people.py` που έσπαγε κάθε beat
   με `ModuleNotFoundError` βρέθηκε ακριβώς έτσι στις 15/12).
2. Τα 3D assets του v3/v5 look (router, υφές, HDRI αν υπάρχει) — μεγέθη και hashes στο
   manifest. Αν τα assets είναι μεγάλα (>500 MB), το Kaggle dataset θέλει σκέψη για
   χρόνο upload· το όριο saved output είναι 20 GB, το dataset upload δεν είναι το πρόβλημα,
   ο χρόνος είναι.
3. Storyboard/motivation manifest του v6, word timings, shot list με **frame ranges**
   (start/end frame ανά shot), ανάλυση 1080×1920, fps ρητά γραμμένο.
4. Fonts που χρησιμοποιούνται στην εικόνα (αν υπάρχουν burn-in στοιχεία).
5. `requirements` με pinned εκδόσεις για ό,τι δεν είναι stdlib/Blender-bundled Python.
6. **Όχι** στο bundle: αφήγηση/φωνή, μουσική/SFX, credentials, API keys, `.env`.
7. Determinism: seed σταθερό, καμία εξάρτηση από ώρα/τυχαίο χωρίς seed, ώστε το cloud
   frame να συγκρίνεται με το τοπικό.

Και ο worker πρέπει να αλλάξει από «beats canada» σε γενικό: `--episode`/`--shots`
παράμετρος, frame-range sharding (μισά shots σε κάθε T4, ή frame ranges αν ένα shot
είναι πολύ μακρύ), έξοδος ανά shot σε mp4 **ή** PNG sequence. Προτίμηση: PNG sequence
ανά shot για το full (καμία απώλεια/διπλή συμπίεση, εύκολος έλεγχος missing frames),
mp4 μόνο για το probe. Αυτό είναι απόφαση ποιότητας, όχι ευκολίας: το τελικό encode
γίνεται μία φορά τοπικά στο assemble.

---

## 2. Κατάσταση λογαριασμών σε αυτό το VM (μετρημένη, όχι υποτιθέμενη)

- `kaggle` CLI: **δεν είναι εγκατεστημένο**. `~/.kaggle/kaggle.json`: **δεν υπάρχει**.
- `modal` CLI: **δεν είναι εγκατεστημένο**. `~/.modal.toml`: **δεν υπάρχει**.
  Υπάρχει `modal_auth.py` (token flow) αλλά κανένα αποθηκευμένο token εδώ.
- Άρα: δεν έχουμε απόδειξη ότι υπάρχει λογαριασμός Kaggle με phone verification ή
  λογαριασμός Modal με κάρτα. Αυτό μόνο ο Θανάσης μπορεί να το επιβεβαιώσει/κάνει —
  βήμα-βήμα στην §5. Δεν ζητάμε να μας στείλει κωδικούς/tokens σε chat.

---

## 3. Kaggle πρώτα (δωρεάν, free-first)

### 3.1 Τι δίνει και τι απαιτεί (με πηγές, έλεγχος 2026-12-20)

- GPU: **T4 x2** (δύο NVIDIA T4, 16 GB η καθεμία, 4 CPU, ~29 GB RAM). Το P100
  αποσύρθηκε 15/9/2026· το T4 x2 είναι η μόνη δωρεάν GPU επιλογή.
- Quota: **~30 GPU ώρες/εβδομάδα** («30 hours or sometimes higher depending on demand
  and resources»), reset Σάββατο 00:00 UTC. Μία ώρα σε T4 x2 χρεώνει **μία** ώρα quota,
  όχι δύο — δηλαδή και οι δύο κάρτες δουλεύουν με χρέωση μίας.
- Session: έως **12 ώρες** ανά GPU session· saved output `/kaggle/working` **20 GB**.
- **Phone verification υποχρεωτική** για GPU **και** για internet access στο notebook.
  Χωρίς αυτήν, το accelerator δεν ξεκλειδώνει.
- Idle session συνεχίζει να τρώει quota μέχρι το idle timeout — κλείνουμε/σταματάμε
  το session μόλις τελειώσει το run, δεν το αφήνουμε ανοιχτό.

Πηγές: https://fastero.com/blog/kaggle-gpu ·
https://gabrubuilds.com/guides/kaggle-free-gpu/ ·
https://linux.simulator.rankcore.ai/blog/free-gpu-tpu-on-kaggle-notebooks ·
https://medium.com/@hari12.nhk/kaggles-free-gpus-for-ai-experiments-what-you-actually-get-abff5684a53c
(οι επίσημες σελίδες Kaggle docs φορτώνουν με JavaScript· τα παραπάνω διασταυρώνουν
Kaggle docs/ανακοινώσεις Νοεμβρίου 2026. Το ακριβές quota του λογαριασμού φαίνεται
στο Settings του ίδιου του λογαριασμού — αυτό υπερισχύει κάθε άρθρου.)

### 3.2 Κενά στο υπάρχον Kaggle πακέτο (πέρα από το λάθος bundle)

1. **Internet ON δεν αναφέρεται πουθενά.** Ο worker κατεβάζει Blender ~360 MiB από
   mirrors μέσα στο session. Χωρίς Internet=On στο notebook, το download αποτυγχάνει
   αμέσως. Πρέπει να γραφτεί ρητά στο notebook και στο README.
2. **libEGL/libGL στο Kaggle δεν εξασφαλίζεται.** Ο worker εγκαθιστά
   `ffmpeg libegl1 libgl1 ...` μόνο αν λείπει το ffmpeg (`ensure_ffmpeg`). Η εικόνα του
   Kaggle έχει σχεδόν σίγουρα ffmpeg ήδη, άρα το apt install **δεν θα τρέξει ποτέ** και
   αν λείπει libEGL, το headless Eevee θα πέσει σε software OpenGL ή θα σκάσει. Διόρθωση:
   ξεχωριστός έλεγχος `ldconfig -p | grep libEGL` και εγκατάσταση ανεξάρτητα από ffmpeg,
   ή ρητός έλεγχος στο probe cell πριν το render (δες §3.4).
3. **Δεν υπάρχουν metadata για CLI push.** Μηδέν αρχεία `dataset-metadata.json` /
   `kernel-metadata.json` στον φάκελο. Άρα σήμερα υπάρχει μόνο η χειροκίνητη οδός από
   UI. Για επαναλήψιμη δουλειά (κάθε v6 iteration) θέλουμε CLI: templates στην §3.3.
4. `find_input()` κάνει `rglob` και παίρνει το πρώτο αλφαβητικά — αν προσαρτηθούν δύο
   datasets με ίδιο όνομα αρχείου, μπορεί να πάρει λάθος bundle σιωπηλά. Να καρφωθεί
   σε συγκεκριμένο slug path.
5. Το notebook δεν έχει probe για GPU/EGL πριν το render, ούτε έλεγχο quota πριν/μετά.
6. Persist: σε interactive session τα outputs κατεβαίνουν χειροκίνητα· για να σωθούν
   ως notebook output θέλει **Save & Run All (commit)**. Να αποφασιστεί ρητά ποια οδός:
   πρόταση — probe interactive, full με Save & Run All ώστε να μην χαθεί τίποτα αν
   κλείσει το tab.

### 3.3 Έτοιμα templates/εντολές Kaggle (μετά το phone verification)

Εγκατάσταση και σύνδεση CLI (ο Θανάσης κάνει το login· κανένα token σε chat):

```bash
pip install kaggle          # ή pipx install kaggle
kaggle auth login           # ανοίγει browser, OAuth — προτιμότερο
# εναλλακτικά: Settings > API στο kaggle.com, token KGAT_... σε ~/.kaggle/access_token (chmod 600)
kaggle datasets list -m     # smoke test: πρέπει να απαντήσει χωρίς 401/403
```

Πηγή CLI/auth: https://fastero.com/blog/kaggle-api

Dataset (private — **χωρίς** `--public`), φάκελος `kaggle-dataset/` με
`storyloom-wifi-v6-bundle.zip`, `render_shots.py` (ο νέος worker), `kaggle_run.py`:

```json
// kaggle-dataset/dataset-metadata.json
{
  "title": "storyloom-wifi-v6",
  "id": "<KAGGLE_USERNAME>/storyloom-wifi-v6",
  "licenses": [{"name": "other"}]
}
```

```bash
kaggle datasets create -p kaggle-dataset            # πρώτη φορά, private
kaggle datasets version -p kaggle-dataset -m "v6 bundle <hash>"   # κάθε ανανέωση
kaggle datasets files <KAGGLE_USERNAME>/storyloom-wifi-v6          # επαλήθευση περιεχομένου
```

Notebook/kernel, φάκελος `kaggle-kernel/` με το `.ipynb` και:

```json
// kaggle-kernel/kernel-metadata.json
{
  "id": "<KAGGLE_USERNAME>/storyloom-wifi-v6-render",
  "title": "storyloom-wifi-v6-render",
  "code_file": "storyloom-kaggle.ipynb",
  "language": "python",
  "kernel_type": "notebook",
  "is_private": true,
  "enable_gpu": true,
  "enable_internet": true,
  "dataset_sources": ["<KAGGLE_USERNAME>/storyloom-wifi-v6"],
  "machine_shape": "NvidiaTeslaT4"
}
```

```bash
kaggle kernels push -p kaggle-kernel
kaggle kernels status <KAGGLE_USERNAME>/storyloom-wifi-v6-render
kaggle kernels output <KAGGLE_USERNAME>/storyloom-wifi-v6-render -p ./kaggle-out
```

Προσοχή: το `machine_shape`/accelerator id να επιβεβαιωθεί στο UI την πρώτη φορά ότι
όντως έδωσε **T4 x2** (δύο κάρτες στο `nvidia-smi`), όχι μία. Αν το CLI δώσει μία T4,
γυρνάμε σε UI επιλογή «GPU T4 x2» και το καταγράφουμε.

### 3.4 Probe cell πριν από οποιοδήποτε full render (υποχρεωτικό)

```python
import subprocess, glob, os
print(subprocess.run(["nvidia-smi","--query-gpu=name,memory.total,driver_version",
                      "--format=csv"], capture_output=True, text=True).stdout)
print("libEGL:", subprocess.run("ldconfig -p | grep -i libEGL || true",
                                shell=True, capture_output=True, text=True).stdout)
print(glob.glob("/kaggle/input/**/*", recursive=True))
# Blender headless EGL probe: 1 frame, και έλεγχος renderer string στα logs.
# Αν δούμε llvmpipe/software => ΔΕΝ προχωράμε σε full, είναι CPU render μεταμφιεσμένο.
os.environ["STORYLOOM_SHOTS"] = "probe"      # 30 frames από ένα shot, ένα ανά GPU
os.environ["STORYLOOM_PROFILE"] = "full"     # probe στο πραγματικό profile, όχι draft
```

Κριτήριο συνέχειας από το probe: και οι δύο T4 ορατές, renderer = NVIDIA (όχι
llvmpipe), s/frame μετρημένο, frame οπτικά ίδιο με τοπικό reference ίδιου timestamp.

### 3.5 Εκτίμηση χρόνου Kaggle για το v6 (με παραδοχές γραμμένες)

Βάση: v5 = 73,041 s. Αν το v6 κρατήσει ίδια διάρκεια και 30 fps → **2.191 frames**.
Τοπική αναφορά canada draft: 0,310 s/frame σε RX 580 (ίδια τάξη pixels: 1080×1920 =
1080p). Παραδοχή T4 Eevee 1,5–3× ταχύτερη ανά frame από RX 580 → 0,10–0,21 s/frame.
Αυτή η παραδοχή **δεν έχει μετρηθεί ποτέ** σε πραγματικό cloud run· το probe θα τη
μετρήσει. Με αυτήν:

| Σενάριο | Render (1 GPU) | Render (2×T4, shots μοιρασμένα) | + setup* | Quota |
|---|---|---|---|---|
| 0,10 s/frame | ~219 s | ~110 s | ~4–6 λεπτά σύνολο | <0,1 h |
| 0,15 s/frame | ~329 s | ~165 s | ~5–7 λεπτά σύνολο | <0,15 h |
| 0,21 s/frame | ~460 s | ~230 s | ~6–9 λεπτά σύνολο | <0,2 h |
| 0,31 s/frame (καμία επιτάχυνση) | ~679 s | ~340 s | ~8–12 λεπτά σύνολο | <0,25 h |

\* setup = download Blender ~360 MiB + extract + unpack bundle, μία φορά ανά session
(ο υπάρχων `kaggle_run.py` το κάνει σωστά μία φορά πριν τους δύο workers).
Ακόμη και στο χειρότερο σενάριο, ένα full v6 render τρώει **κάτω από 0,25 ώρα** από
τις ~30 εβδομαδιαίες. Δηλαδή το quota δεν είναι περιορισμός για shorts· περιορισμός
είναι μόνο το σωστό bundle και το EGL. Κόστος: **0 €**.

Αν το v6 αλλάξει διάρκεια/fps/resolution, οι αριθμοί ξαναϋπολογίζονται από
`frames × s/frame ÷ 2` — ο τύπος μένει, τα νούμερα όχι.

---

## 4. Modal εναλλακτικά, εντός ορίου 1 USD

### 4.1 Τι ισχύει (με πηγές) και η παγίδα της κάρτας

- Starter: 0 $/μήνα + **30 $/μήνα free credits**, έως 10 GPU ταυτόχρονα, χρέωση ανά
  δευτερόλεπτο, χωρίς ελάχιστη χρέωση.
- **Κάρτα υποχρεωτική ακόμη και στο Starter** («you must have a payment method on file
  in order to use Modal»). Άρα το Modal δεν είναι «χωρίς κάρτα δωρεάν» όπως το Kaggle·
  είναι δωρεάν εντός credits **με κάρτα καταχωρημένη**. Αυτό είναι απόφαση του Θανάση.
- Τιμές GPU: οι πηγές Νοεμβρίου 2026 δίνουν T4 0,000164 $/s (~0,59 $/h) και
  L4 0,000222 $/s (~0,80 $/h)· πηγές Δεκεμβρίου δίνουν χαμηλότερα (T4 0,54, L4 0,74).
  Για το cap χρησιμοποιούμε τις **υψηλότερες** (συντηρητικά): T4 0,59, L4 0,80 $/h,
  συν CPU 0,0000131 $/core/s και RAM 0,00000222 $/GiB/s. Με 4 cores + 16 GiB:
  CPU+RAM ≈ 0,317 $/h ανά container.
- Το υπάρχον `modal_app.py` έχει παλιές/χαμηλότερες τιμές (`RATES` T4 0,000150,
  L4 0,000206) και allowance CPU+RAM 0,00004 $/s. Η εκτίμησή του για canada episode
  draft βγαίνει 2,07 $ — δηλαδή με `--max-spend-usd 1` **θα αρνηθεί**, σωστά. Για v6
  θέλει ενημέρωση τιμών και νέο estimator ανά shots, όχι ανά 19 beats.

Πηγές: https://devshot.co/blog/modal-pricing · https://benchclaw.io/modal-pricing/ ·
https://aistackguides.com/blog/modal-pricing-2026 · https://fastero.com/blog/free-gpu

### 4.2 Πώς κλειδώνει πραγματικά το όριο 1 USD (όχι μόνο εκτίμηση)

Η εκτίμηση πριν το run δεν αρκεί· το πραγματικό φρένο είναι **timeout × containers ×
τιμή**. Σχεδιασμός για v6:

- **1 container** L4 (το short είναι μικρό· η παραλληλία σε 10 containers πληρώνει
  10× setup για να κερδίσει λεπτά που δεν χρειαζόμαστε), `timeout=900` s, `retries=0`.
- Χειρότερο δυνατό κόστος: 900 s × (0,000222 + 0,000088) ≈ **0,28 $**. Ακόμη και
  `timeout=1800` → ~0,56 $. Κάτω από 1 $ **εκ κατασκευής**, ό,τι κι αν πάει στραβά,
  αρκεί να μην υπάρχουν retries και δεύτερο container.
- Πριν το πρώτο run: workspace **spending limit** στο Modal dashboard (π.χ. 1 $ ή
  5 $ — απόφαση Θανάση· για αυτό το πείραμα προτείνεται 1 $) και έλεγχος ότι τα
  credits του μήνα είναι άθικτα, ώστε το πραγματικό κόστος να είναι 0 $ από κάρτα.
- Το Modal image ήδη κατεβάζει Blender από mirrors στο build (σωστά, γιατί το
  download.blender.org δίνει 403 σε datacenter IPs) και βάζει
  `NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics` — στο Modal αυτό έχει νόημα,
  γιατί εμείς ορίζουμε το image. Το bundle μπαίνει στο image με `add_local_file`,
  άρα κάθε νέο bundle = rebuild image· αποδεκτό για short, να μετρηθεί ο χρόνος build.

Εντολές (μόνο μετά από λογαριασμό+κάρτα+spending limit, και μετά την προσαρμογή του
app σε v6 shots· **δεν τρέχουμε το σημερινό canada app**):

```bash
pip install modal
modal token new        # browser έγκριση από Θανάση· token μένει στο μηχάνημά του
modal run modal/modal_app.py --probe --max-spend-usd 1     # 30 frames, 1 container
modal run modal/modal_app.py --shots all --gpu L4 --max-spend-usd 1
```

Εκτίμηση χρόνου/κόστους Modal L4, 1 container, ίδια παραδοχή s/frame με §3.5 και
L4 τουλάχιστον όσο γρήγορη όσο T4 σε raster: render ~219–460 s + setup container
~30–90 s (Blender ήδη στο image) → **wall-clock ~5–10 λεπτά**, κόστος
**~0,10–0,19 $** (420 s → 0,13 $, 600 s → 0,19 $), εντός credits, δηλαδή 0 $ κάρτα
αν τα credits δεν έχουν εξαντληθεί. Σε T4 θα ήταν ~0,11–0,15 $ αλλά αργότερα·
η L4 κερδίζει σε χρόνο με αμελητέα διαφορά κόστους σε αυτό το μέγεθος.

### 4.3 Πότε Modal αντί Kaggle

Μόνο αν: (α) το phone verification Kaggle κολλήσει, (β) το EGL στο Kaggle πέσει σε
software ενώ στο Modal δουλέψει (ελεγχόμενο image), ή (γ) χρειαστεί ταχύτητα/
παραλληλία για πολλά shorts μαζί. Αλλιώς Kaggle: πραγματικά δωρεάν, χωρίς κάρτα.

---

## 5. Τι χρειάζεται από τον Θανάση, βήμα-βήμα (μόνο ό,τι δεν γίνεται από εδώ)

### 5.1 Kaggle (η προτεινόμενη οδός)

1. Πήγαινε στο kaggle.com και κάνε λογαριασμό (ή σύνδεση αν έχεις ήδη). **Μην**
   φτιάξεις δεύτερο λογαριασμό για quota — το Kaggle απαγορεύει duplicate accounts.
2. Πάνω δεξιά στο avatar → **Settings** → **Phone verification** → βάλε το κινητό σου,
   πάρε SMS κωδικό, επιβεβαίωσέ τον. Αυτό ξεκλειδώνει GPU + internet στα notebooks.
   Χωρίς αυτό το βήμα δεν υπάρχει cloud render στο Kaggle, τελεία.
3. Πες μας το **username** σου στο Kaggle (μόνο το username, κανέναν κωδικό) για να
   συμπληρωθούν τα metadata templates της §3.3.
4. Όταν ετοιμαστεί το bundle v6 από το PC: είτε τρέχεις εσύ τις εντολές CLI της §3.3
   στο PC σου (με `kaggle auth login` σε browser), είτε ανεβάζεις χειροκίνητα από UI:
   **Datasets → New Dataset** (private) με τα 3 αρχεία, μετά **Notebooks → New**,
   ανέβασε το `.ipynb`, δεξιά panel: **Accelerator = GPU T4 x2**, **Internet = On**,
   **Add Input** το dataset, τρέξε πρώτα το probe cell.
5. Μετά το run: κατέβασε το output και **σταμάτα το session** (μην το αφήσεις να τρώει
   quota idle). Σημείωσε quota πριν/μετά από Settings για επαλήθευση.

### 5.2 Modal (μόνο αν επιλεγεί η εναλλακτική)

1. Λογαριασμός στο modal.com (Starter).
2. **Κάρτα** στο billing — απαιτείται ακόμη και για τα free credits. Αν δεν θες κάρτα
   καταχωρημένη, το Modal αποκλείεται και μένουμε Kaggle.
3. **Workspace spending limit = 1 $** στο dashboard πριν οποιοδήποτε run.
4. Στο μηχάνημα που θα τρέξει την εντολή: `pip install modal`, `modal token new`
   (έγκριση σε browser από εσένα).

### 5.3 Από το PC (το πραγματικό μπλοκάρισμα, ανεξάρτητα πλατφόρμας)

1. Επιβεβαίωση: ποιο είναι το render entrypoint του Wi-Fi v6, renderer (Blender/Eevee;),
   έκδοση Blender στο PC, fps, shots/frame ranges, μεγέθη assets.
2. Εξαγωγή bundle v6 σύμφωνα με το checklist §1 + manifest με hashes.
3. Τοπικό reference: τα ίδια 30 probe frames renderαρισμένα στο PC, για σύγκριση
   εικόνας cloud vs τοπικό (ίδιο timestamp, ίδια ρύθμιση).

---

## 6. Gates επαλήθευσης output (κανένα «έτοιμο» χωρίς αυτά)

### 6.1 Πριν το full (probe gate)

- [ ] `nvidia-smi`: 2× T4 (Kaggle) ή 1× L4 (Modal), driver version καταγεγραμμένο.
- [ ] Renderer string = NVIDIA hardware, **όχι** llvmpipe/software. Αν software: STOP.
- [ ] 30 probe frames: αριθμός ακριβής, ανάλυση 1080×1920, κανένα μαύρο/κομμένο frame.
- [ ] Οπτική σύγκριση probe vs τοπικό reference ίδιου timestamp: ίδιος dark realistic
      look, χωρίς pastel/circles (κανόνας v5), κείμενο όχι κομμένο στις άκρες.
- [ ] s/frame μετρημένο και γραμμένο· αναθεωρημένη εκτίμηση full πριν συνεχίσουμε.

### 6.2 Μετά το full cloud render (output gate, πριν το assemble)

```bash
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,r_frame_rate,nb_read_frames,codec_name \
  -show_entries format=duration,size -of default=noprint_wrappers=1 <shot.mp4>
ffmpeg -i <shot.mp4> -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null - 2>&1 | grep black
sha256sum *.mp4 timings.json > SHA256SUMS.txt
```

- [ ] Κάθε shot: frames = end−start+1 ακριβώς, διάρκεια = frames/fps, codec/resolution
      όπως ορίστηκε, μέγεθος > 0, hash στο manifest.
- [ ] Κανένα black segment εκτός από όσα ορίζει το storyboard ρητά.
- [ ] Contact sheet 1 frame/sec, οπτικός έλεγχος όλων των shots (όχι δείγμα).
- [ ] `timings.json`: setup, ανά shot χρόνος/s-per-frame, GPU name, Blender version.
- [ ] Kaggle: quota πριν/μετά· Modal: κόστος από dashboard ≤ 1 $ και εντός credits.

### 6.3 Τελικά gates τοπικά μετά το assemble (δεν παρακάμπτονται επειδή το render ήρθε από cloud)

Όλα τα gates του v5 κύκλου όπως ίσχυαν: motivation manifest (κάθε κίνηση/cut/ήχος με
αιτία), still limit, captions κάτω, loudness ~−14 LUFS, ASR WER εντός spec,
word-sync, visual regression vs v3/v5 look. Το cloud αλλάζει μόνο πού υπολογίζονται
τα frames· δεν αλλάζει κανένα κριτήριο ποιότητας.

---

## 7. Σειρά εκτέλεσης που προτείνεται

1. Θανάσης: Kaggle λογαριασμός + phone verification (§5.1, βήματα 1–3). Παράλληλα,
   από το PC: bundle v6 + τοπικό probe reference (§5.3).
2. Προσαρμογή worker σε v6 shots/frame-ranges + διόρθωση libEGL/internet/metadata
   κενών (§3.2), με tests σε καθαρό Linux (build χωρίς GPU, όπως έγινε 15/12).
3. Kaggle probe 30 frames (§3.4) → probe gate (§6.1). Αν EGL software ή s/frame
   χειρότερο από τοπικό: σταματάμε, διαγιγνώσκουμε, δεν καίμε quota σε full.
4. Kaggle full v6 (Save & Run All) → output gate (§6.2) → assemble τοπικά → §6.3.
5. Modal μόνο αν το βήμα 3 αποτύχει για λόγους πλατφόρμας (§4.3), με cap 1 $ εκ
   κατασκευής (§4.2) και ρητή έγκριση Θανάση για κάρτα/spending limit.

**Τι λείπει σήμερα, σε μία γραμμή:** bundle Wi-Fi v6 από το PC (δεν υπάρχει· το
υπάρχον είναι canada-ai-cyber), worker προσαρμοσμένος σε shots του short, Kaggle
λογαριασμός με phone verification (μη επιβεβαιωμένος), και ένα probe που να αποδείξει
hardware EGL + s/frame. Όλα τα υπόλοιπα — quota, χρόνος, κόστος — βγαίνουν άνετα:
Kaggle ~5–12 λεπτά και 0 €, Modal ~5–10 λεπτά και ~0,10–0,19 $ εντός credits με
σκληρό ταβάνι 0,28 $ από timeout.
