# Storyloom — Tools Audit A: Blender/render, signal/volumetrics, cloud render

Ημερομηνία ελέγχου: 2026-12-20. Εύρος: Wi-Fi vertical short, 1080×1920, 2191 frames
(73.041s × 30fps), bundle `~/workspace/storyloom-cloud-render/bundle-v6/`
(zip sha256 `a55756c7…5ffb`, 24 αρχεία), skill `storyloom-v6-production`.
Κανόνας Θανάση: όλα latest, αντικατάσταση μόνο με αποδεδειγμένα καλύτερο
test/οπτική σύγκριση, αλλιώς τεκμηρίωση γιατί μένει. Free-first. Καλά κομμάτια
άθικτα. Κανένα βαρύ render στο PC, το Kaggle benchmark δεν διακόπηκε, καμία
αλλαγή στο bundle.

**Συμπέρασμα σε μία γραμμή:** η τρέχουσα στοίβα (Blender 5.3.1 Eevee TAA64 +
RT 1:1 denoise + volumetrics 128 + motion blur, Kaggle T4×2 πρώτα, Modal ≤1 USD
εναλλακτικά) είναι ήδη η latest/free-first βέλτιστη με τα σημερινά δεδομένα.
Καμία εναλλακτική δεν αποδείχθηκε καλύτερη χωρίς render test, άρα **καμία
αντικατάσταση τώρα**. Τρία πράγματα αξίζουν A/B probe μετά το benchmark
(compositor Bloom, volumetric tile 2, Cycles 64spp σε 1 frame) και ένα είναι
αποδεδειγμένα καλύτερο με αριθμητική: η κατανομή shots στις 2 GPU (LPT).
Έτοιμο probe script, ξεχωριστό από το bundle:
`~/workspace/your_files/storyloom-tools-audit-A-probe.py` (self-test πέρασε,
βλ. §5).

---

## 1. Τι τρέχει σήμερα (από τον κώδικα του bundle, όχι από μνήμη)

Από `blender_scene_v6.py` μέσα στο zip (γραμμές 78–130) και `render_shots.py`:

- Engine: Eevee (`BLENDER_EEVEE_NEXT` try → `BLENDER_EEVEE` fallback, σωστό για 5.x).
- TAA render samples 64 (από `--samples 64`), raytracing SCREEN, resolution_scale 1
  (1:1), screen_trace_quality 1.0, thickness 0.2, trace_max_roughness 0.6,
  denoise spatial+temporal+bilateral όλα ON.
- Shadows: ray_count 3, step_count 8, resolution_scale 1.0.
- Volumetrics: samples 128, shadow_samples 32, tile_size 4, volumetric shadows ON.
  Signal layer A: Principled Volume ellipsoid, density 0.045 (0.012–0.045 με
  body/wall shadow cut), anisotropic forward scatter. Layers B/C: wave-packet
  particles + ray tubes. CSI από ίδιο ray set. Κανένας κύκλος/γραμμή.
- Motion blur shutter 0.5, steps 8. DOF jitter ON. TAA reprojection ON.
  Persistent data ON. GI cubemap 1024 / visibility 64.
- Color: AgX, look «AgX - Medium High Contrast», exposure −0.55.
- Output: PNG sequence ανά frame (resume: skip αν υπάρχει αρχείο >10KB),
  **χωρίς compositor** (0 αναφορές composit/glare/EXR στη σκηνή), χωρίς passes.
- Cloud: Kaggle T4×2, dual-GPU shot split odd/even, `--gpu-backend opengl`
  headless, libEGL check με apt fallback, llvmpipe = hard fail, benchmark
  6 frames [31, 400, 493, 1051, 1597, 1984], probe 30 frames, μετά full.
  Modal μόνο αν Kaggle αποτύχει, cap 1 USD.

## 2. Πίνακας: τρέχουσα / τελευταία / εναλλακτικές / απόφαση + απόδειξη

| # | Κομμάτι | Τρέχουσα | Τελευταία έκδοση (επαληθευμένη) | Εναλλακτικές που εξετάστηκαν | Απόφαση + απόδειξη |
|---|---|---|---|---|---|
| 1 | Blender | 5.3.1 | **5.3.1, 8 Δεκ 2026**, corrective, 67 bug fixes· 5.3.0 στις 10 Νοε 2026· LTS 5.2 (έως Ιούλ 2028) / 4.5 (έως Ιούλ 2027). GPL, δωρεάν, ενεργή συντήρηση | LTS 5.2.6/4.5.18, 5.4 alpha | **ΜΕΝΕΙ.** Είναι ήδη latest stable. LTS = παλαιότερο feature set, αντίθετο με την εντολή «όλα latest»· alpha απαγορεύεται για production. Πηγές [1][2][3] |
| 2 | Render engine | Eevee (rasterizer + screen-space RT) | Eevee 5.3: Material Lighting nodes, panoramic cameras | Cycles path tracer (OptiX/CUDA), Workbench | **ΜΕΝΕΙ Eevee**, Cycles μόνο ως 1-frame A/B probe (§4). Απόδειξη §3.1 |
| 3 | Denoising (Eevee) | RT denoise spatial+temporal+bilateral, 1:1 | Ίδιο στο 5.3 | OptiX denoiser, OpenImageDenoise 2.5.1, DLSS 4.5 Ray Reconstruction | **ΜΕΝΕΙ.** OptiX/OIDN/DLSS είναι Cycles/viewport εργαλεία, δεν εφαρμόζονται στο Eevee final render. Πηγές [4][5][6] |
| 4 | Volumetrics | Froxel 128 samples, tile 4, shadows 32 | Ίδιο μοντέλο στο 5.3 | Tile 2, samples 256, Cycles true volumetrics, fake alpha planes | **ΜΕΝΕΙ**, tile 2 ως A/B probe. Απόδειξη §3.2 |
| 5 | Color | AgX + Medium High Contrast, exp −0.55 | AgX default από 4.0· ACES 1.3/2.0 + ACEScg από 5.0 | ACES 2.0, Khronos PBR Neutral, Filmic (deprecated), Standard | **ΜΕΝΕΙ AgX**, ACES 2.0 ως οπτικό A/B. Απόδειξη §3.3 |
| 6 | Compositing | **Κανένα** | 5.3: effects stack, Bloom built-in asset· 5.0: node-group API | Glare/Bloom threshold, EXR multilayer + comp μετά, εξωτερικό comp (Natron/Resolve) | **ΠΡΟΣΘΗΚΗ ΜΟΝΟ ΜΕΤΑ ΑΠΟ A/B.** Είναι το μόνο πραγματικό κενό (§3.4), αλλά χωρίς οπτική σύγκριση δεν μπαίνει |
| 7 | Output format | PNG sequence | PNG/EXR ίδια | OpenEXR multilayer DWAA, direct MP4 | **ΜΕΝΕΙ PNG.** EXR μόνο αν μπει comp/grade μετά· direct MP4 απορρίπτεται (crash = χαμένο render). Πηγή [7] |
| 8 | Cloud primary | Kaggle T4×2 free, ~30h/εβδομάδα | T4×2 **μόνη** GPU επιλογή από 15 Σεπ 2026 (P100 retired), phone verification, session ≤12h | Colab free, Lightning AI, HF ZeroGPU, SheepIt | **ΜΕΝΕΙ Kaggle.** Απόδειξη §3.5. Σημείωση: README του bundle λέει ακόμη «benchmark κάθε GPU option, π.χ. P100» — ξεπερασμένο, διόρθωση στην επόμενη αναθεώρηση bundle μετά το benchmark |
| 9 | Cloud fallback | Modal ≤1 USD | Starter $0 + $30/μήνα credits, κάρτα απαιτείται· T4 ~$0.54–0.59/h, L4 ~$0.74–0.80/h (πηγές διαφωνούν, §3.5) | Vast.ai/RunPod (paid, κάρτα, χωρίς free tier), render farms | **ΜΕΝΕΙ Modal με cap.** Το cap 1 USD προστατεύει ανεξάρτητα από την ακριβή τιμή |
| 10 | Render farms | — | SheepIt: Blender 5.3 από Νοε 2026, δωρεάν points | SheepIt, RenderStreet ($59.97/μήνα, GPU $4.49/h), blender.farm (10 free credits ≈3h20), Fox ($25 coupon), RebusFarm | **ΑΠΟΡΡΙΠΤΟΝΤΑΙ.** SheepIt: custom Python scripts απαγορευμένα → η σκηνή μας γεννιέται από Python, δεν τρέχει· αρχεία σε εθελοντές· points θέλουν render άλλων στο PC (απαγορευμένο εδώ). Οι υπόλοιπες paid χωρίς λόγο όσο Kaggle δωρεάν. Πηγές [8][9][10] |
| 11 | Dual-GPU split | Odd/even shots | — | LPT greedy partition | **LPT αποδεδειγμένα καλύτερο αριθμητικά** (§5), υλοποιημένο στο ξεχωριστό probe αρχείο, ΟΧΙ στο bundle πριν επιβεβαιωθούν per-shot χρόνοι από benchmark |
| 12 | GPU backend | `--gpu-backend opengl` headless | Vulkan default σε Linux στο 5.3 | Vulkan headless | **ΜΕΝΕΙ OpenGL.** Αποδεδειγμένο EGL path στο Kaggle· Vulkan headless σε datacenter T4 χωρίς display είναι αδοκίμαστο ρίσκο χωρίς όφελος ποιότητας. Πηγή [2] |

## 3. Τεκμηρίωση ανά απόφαση

### 3.1 Eevee vs Cycles/OptiX σε T4

Η T4 (Turing, 2018) έχει 2.560 CUDA cores, 320 Tensor cores, **40 RT cores
1ης γενιάς**, 16GB GDDR6, 8.1 TFLOPS FP32 [11]. Οι RT cores αξιοποιούνται μόνο
από Cycles/OptiX· το Eevee screen tracing τρέχει σε shaders (CUDA cores), άρα
στο Eevee οι RT/Tensor cores κάθονται — αυτό είναι αλήθεια και ήταν γνωστό.
Το ερώτημα είναι αν το Cycles δίνει καλύτερη εικόνα ανά ώρα quota:

- **Look δεν είναι drop-in.** Η σκηνή είναι ρυθμισμένη για Eevee: Principled
  Volume density 0.045 σε froxel μοντέλο, emission materials, fake signal
  shadow με density cut, area lights με Eevee εντάσεις. Σε Cycles το ίδιο
  density/φωτισμός δίνει άλλη εικόνα (true volumetric scattering, GI bounces,
  SSS/ transmission συμπεριφορά). Θα ήθελε re-tune όλου του look — δηλαδή
  αγγίζει «καλά κομμάτια» που ο Θανάσης είπε άθικτα, και το dark realistic
  look που ενέκρινε στο v3/v5 είναι Eevee look.
- **Ταχύτητα:** 2191 frames × 1080×1920. Ακόμη και αισιόδοξα 10s/frame σε
  Cycles 64spp = 6.1h σε μία T4, 3h σε δύο — μέσα στο quota αλλά 10–50× το
  Eevee αν το benchmark δείξει ~0.2–1s/frame. Στα 30s/frame = 18h, σπάει σε
  sessions και καίει το εβδομαδιαίο quota για ένα short. Χωρίς μετρημένο
  sec/frame από το τρέχον benchmark, κάθε αριθμός είναι εικασία — γι' αυτό
  Cycles μπαίνει μόνο ως probe 6 frames (variant `cycles64` στο probe script)
  **μετά** το benchmark, και μόνο αν περισσεύει quota.
- **Πού θα κέρδιζε Cycles:** αληθινά volumetrics με body occlusion (το fake
  density cut θα γινόταν φυσικό), GI, γυαλί/dispersion (νέο στο 5.3, άσχετο
  εδώ). Πού χάνει: noise/flicker σε animation με χαμηλά samples, χρόνος,
  re-tune. Για stylized-dark explainer με emission σήμα, το Eevee RT 1:1 +
  TAA64 + denoise είναι η σύγχρονη σωστή επιλογή· το Cycles είναι για
  photoreal stills/αρχιτεκτονική.
- **DLSS 4.5 Ray Reconstruction** (νέο στο 5.3): Cycles **viewport** denoiser,
  θέλει driver ≥620, δεν εφαρμόζεται σε final Eevee render ούτε σε headless
  Kaggle με άγνωστο driver [1][4]. Απορρίπτεται τεκμηριωμένα, όπως ήδη λέει
  το skill.

### 3.2 Volumetrics / signal

Το Eevee froxel μοντέλο: samples κατά βάθος, tile size = μέγεθος cell σε
pixels· μικρότερο tile = υψηλότερη ποιότητα + VRAM [12]. Τρέχον: tile 4 →
270×480×128 = **16.6M cells**. Tile 2 → 540×960×128 = **66.4M cells (4×)**,
πιο αιχμηρές ακμές όγκου αλλά 4× μνήμη/κόστος στο volumetric pass. Samples
256 διπλασιάζει το βάθος. Κανένα από τα δύο δεν αποδείχθηκε ότι χρειάζεται:
το σήμα είναι σκόπιμα απαλό ellipsoid (density 0.045), όχι καπνός με λεπτομέρεια·
η αιχμηρότητα έρχεται από particles/ray tubes. Άρα tile 2 = A/B probe σε
signal frames (400/493), απόφαση από εικόνα + sec/frame, όχι από θεωρία.
Εναλλακτικές τεχνικές (alpha planes, fresnel shells) απορρίπτονται: το skill
απαγορεύει κύκλο/γραμμή/shell outline και το volumetric Fresnel είναι
εγκεκριμένο καλό κομμάτι. Gaussian Splats (νέο στο 5.3) άσχετα: είναι για
photo reconstruction, όχι procedural σήμα [1].

### 3.3 Color: AgX vs ACES 2.0

AgX: default από Blender 4.0, 16.5 stops, desaturates highlights αντί να τα
κλιπάρει — καλό για cyan emission σε σκοτεινό φόντο [13][14]. ACES 2.0
(Blender 5.0+, output transforms Απρ 2025): πιο ουδέτερο, ηπιότερο highlight
rolloff, film/TV standard, θέλει ιδανικά ACEScg working space [14][15].
Khronos PBR Neutral: για product/PBR ακρίβεια, όχι cinematic dark look.
Filmic: deprecated. **Κανένα δεν είναι αντικειμενικά «καλύτερο»** — είναι look
απόφαση. Το AgX Medium High Contrast + exposure −0.55 είναι το εγκεκριμένο
look· αλλαγή σε ACES χωρίς οπτική σύγκριση στα ίδια frames θα ήταν ακριβώς η
«εύκολη απόφαση». Variant `aces2` στο probe για side-by-side. Σημείωση: αν
ποτέ μπει grade μετά το render, τότε EXR scene-linear + ACES αποκτά νόημα·
σήμερα με PNG baked look, όχι.

### 3.4 Compositing — το μόνο πραγματικό κενό

Η σκηνή **δεν έχει καθόλου compositor**: emission σήμα/LED χωρίς bloom/glow.
Η έρευνα v6 ανέφερε «compositor Glare/Bloom με threshold ώστε να ανθίζει μόνο
το σήμα/LED» αλλά δεν υλοποιήθηκε στο bundle. Στο 5.3 το Bloom είναι built-in
compositor effect (effects stack) [1][7], στο 5.0+ API node-group με Group
Output [7]. Threshold bloom (~0.8) πάνω σε emission 2.8–3.2 θα έδινε στο σήμα
φυσική λάμψη χωρίς να πειράξει σώμα/δωμάτιο — πιθανή βελτίωση αναγνωσιμότητας
του σήματος, που είναι ο πυρήνας του short. **Αλλά** ρίσκο: halo = slop,
«κύκλος» εντύπωση γύρω από router, θόλωση CSI bars. Γι' αυτό variant `bloom`
στο probe (threshold 0.8, strength 0.35, size 0.5, guarded API με καταγραφή
αποτυχίας), απόφαση μόνο από side-by-side εικόνες που θα δει ο Θανάσης.
Εξωτερικό comp (Natron — GPL, συντήρηση αδύναμη· DaVinci Resolve free —
proprietary) απορρίπτεται: επιπλέον βήμα/εγκατάσταση για κάτι που το Blender
κάνει native στο ίδιο render pass.

### 3.5 Cloud: Kaggle / Modal / εναλλακτικές free

- **Kaggle:** T4×2 (16GB έκαστη) είναι η μόνη GPU επιλογή από 15 Σεπ 2026,
  P100 retired· ~30h/εβδομάδα quota, session ≤12h, phone verification για
  GPU+internet [16][17][18]. **Ασυμφωνία πηγών στο quota counting:** μία πηγή
  λέει 1h wall με T4×2 = 1h quota (staff answer) [18], άλλη 1h wall = 2
  GPU-hours ≈15h wall/εβδομάδα [19]. Δεν λύνεται από εδώ — θα φανεί στο
  `kaggle quota`/settings του λογαριασμού μετά το benchmark. Και στις δύο
  περιπτώσεις το full render (2191 frames) χωράει άνετα αν το Eevee είναι
  <2s/frame. Επίσης προσοχή: Kaggle AUP αναφέρει «activity unrelated to ML
  data science» ως abuse [16] — το render είναι προσωπικό project σε δικό του
  λογαριασμό, χαμηλό ρίσκο, αλλά είναι λόγος να υπάρχει το Modal fallback
  έτοιμο και να μην καίγεται quota άσκοπα (π.χ. Cycles full χωρίς λόγο).
- **Modal:** Starter $0/μήνα + $30 credits/μήνα, κάρτα απαιτείται ακόμη και
  στο free [20][21]. Τιμές: πηγή 12 Δεκ 2026 δίνει T4 $0.54/h, L4 $0.74/h
  [22]· πηγές Νοε 2026 δίνουν T4 $0.59/h, L4 $0.80/h [20][21]. Η διαφορά
  είναι μικρή και το σκληρό cap 1 USD + spending limit την καθιστά αδιάφορη:
  ακόμη και 1h L4 + CPU/RAM μένει ≤1 USD. Επαλήθευση τιμής στη σελίδα Modal
  πριν το πρώτο run, όπως ήδη προβλέπει το README.
- **Colab free:** μία T4 όταν υπάρχει, quota αδημοσίευτο, idle timeouts, GPU
  όχι εγγυημένη [23][24]. Χειρότερο από Kaggle (1 GPU αντί 2, καμία
  προβλεψιμότητα). Μόνο ως τρίτο fallback αν Kaggle+Modal πέσουν.
- **Lightning AI:** πηγές διαφωνούν ριζικά — Σεπ/Οκτ 2026 «έως 30 credits,
  ~75h T4» [24][25], αλλά έλεγχος 11 Δεκ 2026 λέει free Studio CPU-only,
  GPUs από $0.55/h [23]. Μη αξιόπιστο ως free εναλλακτική σήμερα· δεν
  προτείνεται χωρίς φρέσκο έλεγχο λογαριασμού.
- **HF ZeroGPU:** 5 λεπτά/ημέρα free, για Spaces demos, 60s/call [23][24].
  Ακατάλληλο για 2191 frames.
- **SheepIt/render farms:** βλ. πίνακα #10. Το SheepIt είναι γνήσια δωρεάν
  και υποστηρίζει Blender 5.3/Eevee [8][9], αλλά απαγορεύει custom Python
  scripts [10] — η σκηνή μας είναι Python-generated (blender_scene_v6.py +
  human3d.py), άρα ασύμβατο χωρίς bake σε .blend animation (μεγάλη αλλαγή
  pipeline, αρχεία σε εθελοντές, points από render στο PC του Θανάση).
  Απορρίπτεται τεκμηριωμένα.

### 3.6 Denoising λεπτομέρεια

Eevee RT denoise (spatial reuse + temporal accumulation + bilateral) είναι ο
σωστός denoiser για screen-space RT· το manual σημειώνει ότι βοηθά σταθερότητα
αλλά μπορεί να over-blur [4] — με 1:1 resolution + TAA64 το ρίσκο είναι χαμηλό
και το flicker gate θα το πιάσει στο probe. OptiX denoiser: NVIDIA-only,
Cycles, θέλει OptiX device επιλεγμένο από 4.2 [4]. OIDN: Intel, Apache-2.0,
latest 2.5.1 (2026), GPU-accelerated σε GTX16/RTX/Intel Xe-HPG/Apple Silicon
[4][6] — η T4 δεν είναι στη λίστα RTX, πιθανό CPU fallback σε Cycles probe,
άλλο ένα κόστος του Cycles δρόμου. OIDN 3 με temporal denoising ανακοινώθηκε
για H2 2026 [6] αλλά δεν είναι η έκδοση που φέρνει το Blender 5.3.1· δεν
κυνηγάμε ξεχωριστή εγκατάσταση denoiser έξω από το Blender.

## 4. Τι ΔΕΝ αλλάζει και γιατί (σύνοψη για έγκριση)

Blender 5.3.1, Eevee profile ολόκληρο (TAA64, RT 1:1 denoise, shadows 3/8,
volumetrics 128/tile4/shadows32, motion blur 0.5/8, DOF jitter, reprojection,
persistent data), AgX look, PNG sequence, OpenGL headless, Kaggle πρώτα,
Modal ≤1 USD. Όλα είναι latest stable, free, με άδεια καθαρή (Blender GPL,
output του Θανάση δικό του [3]· OIDN Apache-2.0 αν ποτέ χρησιμοποιηθεί [6]).

## 5. Υλοποιημένο σε ξεχωριστό αρχείο (όχι στο bundle)

`storyloom-tools-audit-A-probe.py`:

1. **A/B probe** (τρέχει μόνο cloud, μετά το benchmark): variants `base`,
   `bloom`, `aces2`, `voltile2`, προαιρετικά `cycles64`, στα ίδια 6 benchmark
   frames, γράφει `probe-ab.json` με sec/frame steady, sha256, bytes, mean
   luminance + εκτίμηση full render. Αποτυχίες API καταγράφονται, δεν
   κρύβονται. Η οπτική απόφαση είναι του Θανάση στα PNG.
2. **LPT dual-GPU partition** — το μόνο αποδεδειγμένα καλύτερο: τρέχον
   odd/even = 38.04s vs 35.00s περιεχομένου (1141 vs 1050 frames, makespan
   1141)· LPT greedy = 36.74s vs 36.30s (~1102 vs 1089, makespan −3.4%)
   **αν** το κόστος/frame ήταν ομοιόμορφο. Self-test εκτελέστηκε τοπικά
   (pure python, χωρίς render): `SELFTEST_OK`, έξοδος bins στο §5 του script.
   Επειδή το πραγματικό κόστος ανά shot διαφέρει (signal/volumetric shots
   βαρύτερα), η υιοθέτηση στο bundle γίνεται μόνο αφού το benchmark/probe
   δώσει per-shot χρόνους — τότε η ίδια συνάρτηση με βάρη = μετρημένα
   sec/shot αντί για δευτερόλεπτα περιεχομένου.

## 6. Επόμενα βήματα (σειρά, χωρίς να διακοπεί τίποτα)

1. Ολοκλήρωση Kaggle benchmark → sec/frame steady + επιβεβαίωση quota counting.
2. Probe 30 frames (υπάρχον gate) → framing/signal/body οπτικός έλεγχος.
3. A/B probe (§5) στο ίδιο Kaggle session αν περισσεύει quota: base/bloom/
   aces2/voltile2 (24 frames σύνολο). Cycles64 μόνο αν Eevee sec/frame
   αφήνει μεγάλο περιθώριο.
4. Απόφαση Θανάση από side-by-side → μόνο τότε bundle αναθεώρηση (μαζί με
   διόρθωση README για P100 και LPT split με μετρημένα βάρη).
5. Full render Kaggle· Modal μόνο αν Kaggle αποτύχει, cap 1 USD.

## Πηγές (έλεγχος 2026-12-20)

[1] Blender 5.3 release page (DLSS 4.5, Gaussian Splats, compositor effects,
Eevee nodes): https://www.blender.org/download/releases/5-3/
[2] Blender 5.3.1 corrective, 8 Δεκ 2026, 67 fixes· Vulkan default:
https://fxrender.com/blog/blender-5-3-1-corrective-release/ ·
https://quickpoly.com/blog/blender-53-for-3d-artists-the-features-that-actually-change-your-workflow
[3] Blender license GPL, output δικό του: https://www.blender.org/about/license/
[4] Denoise: OIDN vs OptiX, Eevee RT denoise, DLSS viewport/driver 620:
https://geturna.com/en/guides/blender-denoise
[5] Blender 5.3 DLSS denoiser viewport: https://store.steampowered.com/oldnews/?appids=365670&appgroupname=Blender&feed=steam_community_announcements
[6] OIDN 2.5.1 Apache-2.0, OIDN 3 temporal H2 2026:
https://github.com/RenderKit/oidn · https://www.cgchannel.com/2026/01/open-image-denoise-3-will-support-temporal-denoising/
[7] Compositor 5.x API/effects stack, EXR multilayer, frames-first:
https://irendering.net/compositing-an-animation-in-blender-guide/ ·
https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-rendering/SKILL.md
[8] Render farm σύγκριση Νοε 2026 (τιμές/trials): https://fxrender.com/blog/blender-render-farm-comparison/
[9] SheepIt review 17 Νοε 2026 (5.3 support, volunteers, 2048MB):
https://radarrender.com/rate-and-review-sheepit/
[10] SheepIt no custom scripts (FAQ, έλεγχος 29 Οκτ / 4 Δεκ 2026):
https://www.blender.farm/blog/free-blender-render-farm ·
https://geturna.com/en/guides/free-render-farm-blender
[11] NVIDIA T4 datasheet (2560 CUDA, 320 Tensor, 16GB, 8.1 TFLOPS FP32):
https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/tesla-t4/t4-tensor-core-datasheet-951643.pdf ·
40 RT cores: https://www.techpowerup.com/gpu-specs/tesla-t4.c3316
[12] Eevee volumetrics tile/samples: https://docs.blender.org/manual/es/2.81/render/eevee/render_settings/volumetrics.html
[13] AgX vs ACES/Filmic/PBR Neutral σε 5.3: https://fxrender.com/blog/blender-color-management-agx/
[14] ACES 2.0 + Blender 5.0 (έλεγχος 5 Δεκ 2026):
https://irendering.net/understanding-color-spaces-why-aces-is-the-industry-standard/
[15] AgX/ACES 2.0 render machine (25 Νοε 2026):
https://irendering.net/blender-5-color-management-render-machine-agx-aces-ocio/
[16] Kaggle T4×2, 30h, phone verification, P100 retired 15 Σεπ 2026
(έλεγχος 28 Νοε 2026): https://gabrubuilds.com/guides/kaggle-free-gpu/
[17] Kaggle GPU (ενημέρωση 13 Δεκ 2026): https://fastero.com/blog/kaggle-gpu
[18] Kaggle quota counting staff answer, Νοε 2026:
https://medium.com/@hari12.nhk/kaggles-free-gpus-for-ai-experiments-what-you-actually-get-abff5684a53c
[19] Αντίθετος ισχυρισμός quota counting (25 Νοε 2026):
https://skillseekho.pages.dev/guide/kaggle-free-gpu-guide
[20] Modal pricing Νοε 2026 ($30 credits, T4 $0.59, L4 $0.80, κάρτα):
https://devshot.co/blog/modal-pricing · https://badilhost.com/how-to-get-modal-credits-for-startups/
[21] Modal billing Δεκ 2026: https://dodopayments.com/blogs/modal-billing-model
[22] Modal τιμές έλεγχος 12 Δεκ 2026 (T4 $0.54, L4 $0.74, client 1.7.0):
https://freakyjolly.com/modal-gpu-tutorial/
[23] Free GPU σύγκριση έλεγχος 11 Δεκ 2026 (Colab/Lightning/ZeroGPU/Kaggle):
https://fastero.com/blog/free-gpu
[24] Free GPU limits Οκτ 2026: https://runpeek.app/guides/free-gpu-for-deep-learning
[25] Lightning credits Σεπ 2026 (παλαιότερο, αντιφάσκει με [23]):
https://github.com/shubhampandey567/ascent/blob/HEAD/docs/research/2026-09/notes/free-compute-apis.md
