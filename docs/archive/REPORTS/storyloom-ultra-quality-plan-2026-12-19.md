# Storyloom — Ultra Quality Plan + Audit (19/12/2026)

> Σκοπός: να κλείσει το χάσμα ανάμεσα στο σημερινό «καθαρό flat 2D draft που περνάει QC»
> και σε φωτογραφική/3D πυκνότητα επιπέδου μεγάλης εταιρείας είδους, **χωρίς** να χαθεί
> αυτό που ήδη δουλεύει: voice-first, word-lock, μία άγκυρα που μεταμορφώνεται,
> −14 LUFS, packaging πριν το script, ειλικρίνεια claims.
>
> **Διευκρίνιση Θανάση 19/12 01:19 — πεδίο εφαρμογής:** αυτό δεν είναι πλάνο χειροκίνητου
> γυαλίσματος 5 βίντεο. Είναι **upgrade όλου του project**: πυρήνας, pipeline, templates,
> gates, skill και docs, ώστε **short και long να βγαίνουν αυτόματα στο ίδιο max επίπεδο**
> από το ίδιο σύστημα, με regression tests που εμποδίζουν οπισθοχώρηση και QC που
> **κόβει** κατώτερο αποτέλεσμα αντί να το περνάει με warnings που θάβονται.
> Τα WIFI + 4 packs είναι η **απόδειξη του συστήματος** (proof set), όχι ο σκοπός.
> Συνέπεια επόμενων επεισοδίων = τεκμηριωμένη: κάθε νέο επεισόδιο κληρονομεί templates/
> thresholds/presets και αποδεικνύει συμμόρφωση με ίδια proof frames + ίδια gates (§15–§17).
>
> Αυτό το αρχείο είναι **πλάνο + audit**, όχι render και όχι commit. Άλλοι agents υλοποιούν.
> Κάθε βήμα έχει: **τεχνική · εργαλείο free-first + licence · κώδικας/module · test ·
> οπτική απόδειξη (proof frame) · μέτρηση + acceptance threshold · εφαρμογή στα 5 θέματα**.
> Αν ένα βήμα δεν έχει και τα επτά, δεν θεωρείται ορισμένο.

**Τα 5 θέματα εφαρμογής σε όλο το πλάνο**

| Κωδικός | Θέμα | Άγκυρα | Πηγή script |
|---|---|---|---|
| **WIFI** | Your Router Notices You Moving (Wi-Fi sensing) | router σε δωμάτιο, πορτοκαλί πεδίο CSI, σκελετός πίσω από τοίχο | `~/workspace/storyloom-remake-short/` (25 προτάσεις, 237 λέξεις) |
| **GPS** | Einstein Keeps Your Blue Dot Honest | μπλε κουκκίδα σε γυάλινη οθόνη κινητού | Pack 1, `storyloom-shorts-next4-packs.md` (27 προτάσεις, 246 λέξεις) |
| **RADAR** | Radar Melted Candy, Invented Microwave Cooking | καραμέλα σε τσέπη εργαστηρίου | Pack 2 (27 προτάσεις, 249 λέξεις) |
| **WEBCAM** | First Webcam Watched Only Coffee | γυάλινη καφετιέρα Trojan Room | Pack 3 (27 προτάσεις, 253 λέξεις) |
| **QR** | QR Codes Began In Car Factories | QR square σε μεταλλικό εξάρτημα αυτοκινήτου | Pack 4 (28 προτάσεις, 253 λέξεις) |

**Πηγές αριθμών (πάντα με όνομα δίπλα στον αριθμό)**

- **Skill** `~/workspace/custom-skills/storyloom-remake/SKILL.md` — ενιαίος πυρήνας short+long.
- **Fern** `fern-storyloom-report-2026-12-16.md` — 152 βίντεο κατάλογος, δείγμα 28, βαθιά 8 βίντεο/187,6′/31.364 λέξεις.
- **Round 2** `fern-storyloom-round2-report-2026-12-16.md` — canada draft 453,4s.
- **Keyframes** `keyframes-storyloom-report-2026-12-18.md` — 15 explainers, 12 με δεύτερη pipeline.
- **Phase A/B** `keyframes-phase-ab-report-2026-12-18.md` — πριν/μετά στο ίδιο master 453,431s.
- **REA clean-room** `rea-cleanroom-report-2026-12-18.md` — δικό μας `~/workspace/storyloom-rea/`, 12 reels, 58.132.945 views.
- **Packs** `storyloom-shorts-next4-packs.md` (19/12) — 4 έτοιμα packs με claims/πηγές ανά γεγονός.

**Σήμανση thresholds — κρίσιμο για να μην ξαναγίνει hallucination**

- **[M]** = μετρημένο σε Fern/Keyframes/REA/δικό μας master. Μπορεί να γίνει gate.
- **[P]** = προτεινόμενο acceptance threshold αυτού του πλάνου. Ξεκινά **warn-first**,
  γίνεται error μόνο αφού μετρηθεί κατανομή σε ≥3 δικά μας masters (skill §1, §12).
  Κανένας [P] αριθμός δεν παρουσιάζεται ως «έτσι το κάνει το Fern/Keyframes».
- Σύγκρουση ορίων δεν λύνεται χαλαρώνοντας σιωπηλά: γράφεται λόγος + μέτρηση στο config
  (precedent Phase A/B: cuts/min ceiling 20 δεν χαλάρωσε, έπεσε με transforms·
  `max_shot_seconds` 20→24 με γραπτή αιτιολόγηση).

---

## 0. Audit — πού στεκόμαστε πραγματικά (19/12/2026)

### 0.1 Τι ήδη δουλεύει και δεν πειράζεται ως λογική

| Σύστημα | Απόδειξη | Κρίση |
|---|---|---|
| Voice-first + word-lock (short) | WIFI proof 72,1s, Kokoro 199,2 wpm, word-sync median **25ms**, 100% εντός 0,3s, max still 0,5s, −14,09 LUFS, QC PASS 0 | Πάνω από στόχο skill (median <100ms, ≥90% εντός 0,3s [M Keyframes 80ms/96%, REA 80ms/96,95%]). **Δεν ξαναγράφεται.** |
| Word-lock (long) | Phase A/B: median 103,5→**97,0ms**, 88,06% εντός 0,3s, declared ambiguous/missing 2/0→**0/0**, sentence-image 110/110 αλλά reveal-bearing μόνο **23/110** | Median εντός στόχου, % κάτω από 90%, reveal-bearing είναι το πραγματικό κενό — όχι το coverage. |
| Άγκυρα-μεταμόρφωση αντί κοπής | Phase A/B: 182→142 shots, 40 transforms, cuts/min 23,66→**18,49** εντός 8–20 χωρίς χαλάρωση ceiling | Αποδεδειγμένο. Στο short: 0–2 σκληρές κοπές [M Keyframes median 0,5/min]. |
| Moves presets | Entry 350–500ms bezier(0.16,1,0.3,1), exit μισός, stagger 0,09s, anticipation 80–120ms, overshoot 3–6% επιλεκτικά (Phase B) | Υπάρχει βιβλιοθήκη· λείπει επέκταση σε micro-animation/υλικά/φως (§5). |
| Hidden-layer accent | Canonical `#d9822b` = πάντα αόρατο/κρίσιμο στρώμα, warm `#e0a458` μόνο practical light (Phase B) | Σημασιολογία κλειδωμένη. Κάθε νέο χρώμα χωρίς σημασία σβήνεται. |
| Ήχος template | −14 LUFS (REA median −14,23, εύρος 0,25 LU [M]), TP ≤−1,0 dBTP, LRA στενό | Σωστό και καλύτερο από Fern TP ως +3,0 / Keyframes +1,81 [M] — δεν αντιγράφεται. |
| Packaging/script packs | 4 packs: αντίφαση 0–6s, ~21 λέξεις/6s, ~105/30s, claims+link ανά γεγονός, ρίσκα claims δηλωμένα | Έτοιμα σε επίπεδο κειμένου. Λείπει οπτική υλοποίηση πυκνότητας. |
| Tests υποδομής | Remake: 1.264 passed/4 skipped· Phase A/B targeted 153 passed | Gate registry + warn-first + μία πηγή thresholds/palette/τυπογραφίας κρατιούνται. |

### 0.2 Το κεντρικό κενό, με μία πρόταση

Το WIFI proof είναι **«clean 2D flat motion, not Fern/Keyframes photographic density»**
(καταγραφή 18/12) και περιμένει έγκριση για final 1080×1920. Δηλαδή: **ο χρόνος είναι
σωστός, η ύλη είναι φτωχή.** Ο θεατής βλέπει διάγραμμα που κινείται σωστά στη λέξη,
όχι αντικείμενο με υλικό, βάθος, φως, σκιά, περιβάλλον και ανθρώπινη κλίμακα.
Τα 9 κενά παρακάτω είναι ακριβώς αυτή η ύλη, σπασμένη σε μετρήσιμα βήματα.
Αν κλείσουν μόνο 2–3 από τα 9, το αποτέλεσμα θα φαίνεται πάλι flat — είναι πακέτο.

### 0.3 Δευτερεύοντα κενά από τα reports (δεν ξεχνιούνται)

1. **Counter/hero αριθμός μικρός χαμηλά στο πάτωμα** (Phase A/B οπτική κρίση:
   «125,000 documents» διαβάζεται, δεν είναι hero) → §6.
2. **Hook density long 17/18 shots 1ο λεπτό** (warning Phase A/B)· transforms δεν τρώνε hook → §10.
3. **Max cue gap 45s** warning, cues χωρίς επαλήθευση audibility → §7.
4. **`empty_shot` 257,1s + stakes beat-15** warnings που προϋπήρχαν και «δεν αγγίχτηκαν» →
   κανόνας: τέτοια warnings απαντιούνται γραπτά, δεν θάβονται (skill §6, §12).
5. **Canada long master απέτυχε νέο QC** για 3 αδήλωτα stills >2s (word-lock 99ms,
   89,2% εντός 0,3s) — δεν άλλαξε master· long δεν ξαναχτίστηκε → §11/§14, όχι προτεραιότητα short.
6. **Sparse detail**: Round 2 detail median 9,16%, sparse <2% σε 4,6% samples [M] — βάση σύγκρισης §3.
7. **Labels**: Fern αναγνώσιμο label ~31% frames (εύρος 11–56%) [M] έναντι παλιού draft
   14 labels/1,98 ανά λεπτό· πρόβλημα δεν είναι πλήθος αλλά άγκυρο ονόματος/τόπου/ποσού ανά beat → §6.
8. **Cast 0 από default** στο παλιό draft (0/19 beats), Round 2 20/20 cast+environment → §8.
9. **Render κόστος RX 580**: draft ~0,31s/frame (~73′/επεισόδιο long), full ~1,8s/frame
   (~421′) [M Fern §13]. Άρα draft-first + reference stills έγκριση πριν full, πάντα.
   Photoreal PBR ως default απαγορεύεται (αργό, uncanny/likeness) — στόχος είναι
   **στυλιζαρισμένη φωτογραφική πυκνότητα**: πραγματικά υλικά/φως/βάθος, όχι φωτορεαλισμός προσώπων.

### 0.4 Τι απαγορεύεται να αντιγραφεί (skill §2, σύνοψη για υλοποιητές)

Branding/λογότυπα/tagline Fern, μαύρο-κόκκινο ως ταυτότητα, corkboard «WANTED»,
συγκεκριμένα thumbnail layouts· μπλε selection-box caption με handles + μασκότ Keyframes
(παίρνουμε αρχή «λέξη-δείκτης», όχι κουτί)· assets/μοντέλα/μουσική/SFX/φωνή/transcripts τρίτων·
αγορά Keyframes pack ως βάση (English-only, licence απαγορεύει redistribution/competing
automated service, Remotion headcount)· εκτέλεση JuneYaooo/rea-video χωρίς ρητή έγκριση·
τίτλος «hunt/FBI» χωρίς πηγές· TP >0 dBTP· απουσία manual captions· F5-TTS/XTTS-v2 monetized·
Keyframes 210–230 wpm σε long (long ~165 [M Fern 164,5])· μηδέν κοπές σε long.

### 0.5 Ορισμός «ultra quality» για αυτό το πλάνο (ελέγξιμος, όχι επίθετο)

Ένα short περνάει ultra quality όταν **ταυτόχρονα**:
(α) όλα τα [M] gates του skill §12 πράσινα ή warning με γραπτή απάντηση·
(β) κάθε proof frame §0.6 περνάει grayscale focal + 320px + «μεγάλη εταιρεία είδους» μάτι·
(γ) κανένα frame δεν διαβάζεται ως flat slide: ≥3 στρώματα βάθους, ≥1 υλικό με
roughness/normal variation, contact shadow, practical/rim φως, set dressing εκτός focal,
micro-animation ζωντανό, ανθρώπινη κλίμακα ή δηλωμένη απουσία της με λόγο·
(δ) licence ledger πλήρες, claims sourced, promise εκπληρωμένη ≤30s.
Ένα από τα τέσσερα μόνο του = draft, όχι ultra.

### 0.6 Κοινό proof-frame πακέτο ανά επεισόδιο (ισχύει σε όλα τα §1–§9)

Πριν full render, ο υλοποιητής παραδίδει **reference stills** (draft profile, ίδιο seed/density
με full) και περιμένει έγκριση look (skill §11 βήμα 6):

| ID | Frame | Τι αποδεικνύει |
|---|---|---|
| PF-0 | Frame 0 (thumbnail/hook) | Αντικείμενο ήδη παρόν, αντίφαση, focal σε 320px + grayscale |
| PF-1 | ~3s (πρώτο event στη λέξη-κλειδί) | Word-lock οπτικά, υλικό/φως άγκυρας |
| PF-2 | ~11s (απάντηση-κλειδί) | Hidden layer `#d9822b` σημασιολογία, hero typography |
| PF-3 | Exploded/εσωτερικό άγκυρας | Ανατομία §4, set dressing §3, βάθος §2 |
| PF-4 | Hero number/count-up | Typography §6, counter ως hero όχι πάτωμα |
| PF-5 | Ανθρώπινη κλίμακα | Χέρι/χαρακτήρας/περιβάλλον §8 |
| PF-6 | Payoff/reversal | Grade/grain/vignette §9, accent πειθαρχία |
| PF-7 | Τελευταίο frame (επιστροφή άγκυρας) | Κλείσιμο κύκλου, ίδια γωνία/grade με PF-0 |
| PF-C | Contact sheet 1fps + hook sheet | Still/empty/framing σε όλη τη διάρκεια |

Κανόνας: αλλαγή look χωρίς ζεύγος πριν/μετά stills στα ίδια timecodes δεν εγκρίνεται.
Αρχείο που δείχνεις = αρχείο που μέτρησες (digest/timestamp, παγίδα builder-skip Round 2).

### 0.7 Κοινό τεχνικό πλαίσιο (μία πηγή αλήθειας)

- **Canvas short** 1080×1920, long 1920×1080· draft short 720×1280 επιτρέπεται μόνο για proof,
  final πάντα 1080×1920. FPS δηλωμένο στο config, ίδιο σε timing/QC (REA caveat 30 vs 60fps).
- **Blender 4.5.15 LTS pinned** ως tested fallback (5.3.1 σπάει builder, Fern §14)·
  αναβάθμιση μόνο με builder test suite πράσινο, ποτέ μέσα σε redesign look.
  Eevee default για short πυκνότητα· Cycles μόνο timeboxed stills/OIDN archive διάσωση με δήλωση.
- **Μία πηγή** thresholds στο `workflow/style.json` (ή διάδοχο config remake), μία palette
  (παραγόμενες OKLCH/linear/hex, drift=error), μία κλίμακα τυπογραφίας, μία βιβλιοθήκη moves.
  Κώδικας που ξαναγράφει αριθμό αντί να τον διαβάζει = bug (skill §1).
- **Gate registry**: νέο gate = μία εγγραφή + ένα test, αλλιώς orphan. Metadata=error,
  pixel rules=warn μέχρι measured distribution.
- **Free-first**: πληρωμένο μόνο με ρητή έγκριση Θανάση· licence/ύπαρξη/συντήρηση
  επαληθεύονται την ημέρα εμπορικής χρήσης, ledger ανά επεισόδιο (§13.4). Αυτό δεν είναι νομική συμβουλή.
- **Hardware budget** Ryzen 7 5700X / RX 580 8GB / 64GB RAM: instancing, LOD, texture
  ≤2048 hero / ≤1024 dressing [P], ένα key light + practicals χωρίς shadow-casting παντού,
  Eevee samples draft/full δηλωμένα, render χρόνος/frame μετριέται και δηλώνεται πριν full.

---

## 1. Κενό 1 — Φωτογραφική/3D πυκνότητα και υλικά (materials)

**Audit:** WIFI proof = flat χρώματα/σχήματα χωρίς roughness, normal, φθορά, υφή επιφάνειας.
Fern/Keyframes αίσθηση «πραγματικού» έρχεται από υλικό+φως+βάθος, όχι από περισσότερα σχήματα.
Packs ήδη ζητούν γυαλί/μέταλλο/ύφασμα/λάδι/χαρτί — κανένα δεν υλοποιείται με flat fill.

### 1.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο free-first + licence | Module | Test | Proof frame | Μέτρηση / threshold |
|---|---|---|---|---|---|---|
| 1.1 | **Material library πυρήνα**: κάθε επιφάνεια δηλώνει `material_id` από κλειστή βιβλιοθήκη (glass, brushed_metal, matte_plastic, fabric, paper, rubber, ceramic, wood, asphalt_wet, skin_stylized, liquid, emissive_hidden). Κανένα ad-hoc χρώμα σε beat. Principled BSDF: base/roughness/metallic/normal/AO από texture ή procedural nodes. | Blender 4.5.15 LTS Eevee (GPL)· textures Poly Haven / ambientCG (**CC0**, επαλήθευση ανά asset + ledger)· procedural = δικό μας, μηδέν licence ρίσκο | `workflow/materials.py` + `assets/materials/*.json` (παράμετροι, όχι .blend blob χωρίς πηγή) | Unit: κάθε `material_id` στο storyboard υπάρχει στη βιβλιοθήκη· κανένα literal hex εκτός palette· snapshot παραμέτρων | PF-1 macro άγκυρας: γυαλί/μέταλλο διαβάζεται χωρίς label | [P] 100% ορατών επιφανειών focal με δηλωμένο material· 0 flat-fill focal αντικείμενα· texture hero ≤2048, dressing ≤1024 |
| 1.2 | **Micro-detail υφής**: normal/bump + roughness variation + φθορά άκρων (edge wear procedural), δαχτυλιές/γρατζουνιές μόνο όπου η ιστορία το ζητά (οθόνη, εξάρτημα με λάδι). Όχι noise παντού = slop. | Blender Shader Nodes (GPL)· δικά μας procedural groups versioned | `workflow/materials.py:detail_groups` | Render still A/B με/χωρίς detail, ίδιο φως· μάτι + edge-density μέτρηση | PF-3 exploded: βίδες/καλώδια/πάνελ με φθορά | [P] detail density mid-frame ≥ βάση Round 2 median 9,16% [M] ως warn floor, sparse <2% ≤4,6% samples [M βάση]· promote μετά 3 masters |
| 1.3 | **Γυαλί/reflection υλικά ειδικά**: transmission ή Eevee screen-space reflection + fresnel, πάχος, βρωμιά ελεγχόμενη. Γυαλί που δεν αντανακλά τίποτα = πλαστικό διάγραμμα. | Eevee SSR/refraction (GPL)· HDRI Poly Haven CC0 μόνο ως reflection source, όχι ορατό background χωρίς δήλωση | `workflow/materials.py:glass_preset` | Still με κινούμενη πηγή φωτός: reflection μετακινείται· κανένα μαύρο γυαλί | PF-0 GPS οθόνη / WEBCAM pot / QR κινητό | [P] κάθε hero γυαλί δείχνει ≥1 αναγνωρίσιμη reflection πηγής στο PF-0/PF-1 (οπτικό gate) |
| 1.4 | **Υγρά/λιωμένο/ατμός ως υλικό**: viscosity look με glossy + subsurface φτηνό (Eevee), σταγόνες instanced, ατμός = alpha planes/particles με depth fade, όχι λευκά blobs. | Blender particles/Geometry Nodes (GPL)· δικά μας sprites | `workflow/fx_materials.py` | Still + 2s clip: ατμός δεν κόβει captions, δεν γίνεται still | RADAR καραμέλα λιώνει· WEBCAM ατμός· GPS βρεγμένη άσφαλτος | [P] κανένα FX να καλύπτει >15% κάδρου ή caption safe area (μέτρηση alpha mask) |
| 1.5 | **LOD + instancing budget**: hero άγκυρα high detail, dressing instanced low, background silhouette. Ίδιο look draft/full, μόνο samples/resolution αλλάζουν. | Blender Geometry Nodes instancing (GPL) | `workflow/scene_budget.py` | Draft vs full still diff: ίδια σιλουέτα/υλικά· χρόνος/frame μετρημένος | PF-C contact: κανένα beat ξαφνικά φτωχό | [P] draft ≤0,5s/frame short 720×1280, full δηλωμένος πριν render· υπέρβαση = μείωση dressing instances, ποτέ υλικού άγκυρας |

### 1.2 Εφαρμογή στα 5 θέματα

- **WIFI:** router = matte πλαστικό με micro-texture, LED emissive, καλώδια rubber, τοίχος
  σοβάς με roughness variation, καναπές fabric, πάτωμα ξύλο. Πεδίο CSI = emissive hidden
  layer `#d9822b`, όχι flat πορτοκαλί κύκλοι. Σκελετός = stylized, όχι photoreal άνθρωπος.
- **GPS:** γυάλινη οθόνη με δαχτυλιές/reflection παραθύρου, μεταλλικό πλαίσιο, δορυφόρος
  θερμική μόνωση/πάνελ/καλώδια, Γη με σύννεφα/terminator. Μπλε κουκκίδα = emissive UI πάνω σε γυαλί.
- **RADAR:** ύφασμα τσέπης/ραφές, λιωμένη καραμέλα glossy τεντωμένη, magnetron πτερύγια
  μέταλλο, χαρτί πατέντας/μελάνι, Radarange βιομηχανικό μέταλλο, popcorn matte+ατμός.
- **WEBCAM:** γυαλί pot με στάθμη/σταγόνες/ατμό, πλαστικό/μέταλλο μηχανής, CRT γυαλί+scanlines,
  λάμπα μέταλλο. Grainy feed = υλικό οθόνης, captions μένουν καθαρά.
- **QR:** μέταλλο εξαρτήματος με λάδι/γρατζουνιές, χαρτονένια ετικέτα, QR modules ανάγλυφα
  πλακίδια (όχι flat print όταν ανοίγουν), γυαλί κινητού, αυτοκόλλητο/κόλλα στο payoff.

**Slop tells που κόβει το QC:** flat fill σε hero, ίδιο roughness παντού, γυαλί χωρίς
reflection, noise χωρίς λόγο, texture stretching σε macro, AI-stock υφή χωρίς ledger.

---

## 2. Κενό 2 — Βάθος, parallax, φωτισμός, σκιές, reflections

**Audit:** ένα επίπεδο = slide (skill §8). Fern: χαμηλού κλειδιού φωτισμός, practicals,
ρηχό βάθος πεδίου, σκοτεινή βάση διάμεση φωτεινότητα ~0,30, ~35% σκοτεινά pixels [M]·
Keyframes σχεδόν μαύρο 62–67,5% dark [M REA], ένα θερμό accent = αόρατο στρώμα.
Storyloom παλιό dark median 33% — ούτε σκοτεινό-κινηματογραφικό ούτε φωτεινό-καθαρό.

### 2.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 2.1 | **Τρία στρώματα βάθους υποχρεωτικά**: foreground silhouette χαμηλό contrast, midground focal, background dressing χαμηλός κορεσμός. Storyboard δηλώνει `depth_layers` ανά beat· beat με 1 στρώμα = warning με λόγο. | Blender collections + camera rigs δικά μας (GPL) | `workflow/depth.py`, storyboard schema | Schema test: κάθε beat ≥3 στρώματα ή `depth_exception` με λόγο | PF-0/PF-3: foreground θολό, focal καθαρό, background διαβάζεται | [P] ≥90% beats 3 στρώματα· 0 beats χωρίς δήλωση |
| 2.2 | **Parallax κάμερα**: συνεχές push-in/pan/orbit ακόμη σε χάρτες/έγγραφα· όρια skill: drift 0,6°/s cap 4°/s, push/pull 2%/s cap 15%, pan ≤1 frame width/7s, shot <2,5s locked, close-up γωνία ±5°. Anchor pan/zoom 0,1–0,3s αντί κοπής [M Keyframes]. | Δικά μας camera rigs, moves presets Phase B | `workflow/moves.py` (επέκταση), `workflow/camera_plan.py` | Unit όρια ταχύτητας· motion measure στο master | PF-1→PF-2 ίδια σκηνή, βάθος μετακινείται | [M] στατική κάμερα μόνο 8–25% δειγμάτων (Fern)· [P] short static samples ≤25% warn |
| 2.3 | **Ένα key light/shot + practicals + rim**: key από camera axis, practical πηγές ορατές στη σκηνή (οθόνη, λάμπα, LED, παράθυρο), rim διαχωρισμός focal από background, matte 2–3 tone steps. Ομοιόμορφος φωτισμός = φθηνός (Keyframes αρχή). | Eevee lights (GPL)· AgX bundled OCIO pinned | `workflow/lighting.py` presets ανά `scene_mood` | Still grayscale: focal ξεχωρίζει χωρίς χρώμα | PF-0 grayscale ζεύγος | [P] focal/background luminance contrast ≥1,8:1 στο PF-0 (μέτρηση regions)· accent ποτέ μεγαλύτερο εμβαδόν, ≤3 χρώματα/shot [M skill] |
| 2.4 | **Σκιές επαφής (contact shadows)**: αντικείμενο πατάει κάπου — AO/contact shadow κάτω από άγκυρα, χέρι, pot, εξάρτημα. Αιωρούμενο αντικείμενο σε void = POC αδυναμία Keyframes §7, απαγορεύεται ως final. | Eevee AO/shadow maps (GPL) | `workflow/lighting.py:shadow_budget` | Still: σκιά επαφής ορατή σε PF-0/PF-5· shadow acne check | PF-5 χέρι/αντικείμενο σε επιφάνεια | [P] 100% hero αντικειμένων με contact shadow ή δηλωμένο διάστημα/τροχιά λόγο (δορυφόρος) |
| 2.5 | **Reflections με πηγή**: κάθε reflective επιφάνεια αντανακλά κάτι της σκηνής (παράθυρο, practical, accent layer), όχι τυχαίο HDRI τοπίο. Reflection αλλάζει με parallax. | Eevee SSR + reflection probes (GPL)· HDRI CC0 ledger | `workflow/lighting.py:probes` | Δύο frames με κίνηση κάμερας: reflection μετακινείται σωστά | GPS οθόνη, QR μέταλλο, WEBCAM CRT | Οπτικό gate PF-0/PF-1· [P] 0 hero reflections με ξένο περιβάλλον |
| 2.6 | **Ατμόσφαιρα βάθους**: fog/volumetric φτηνό, dust particles στο φως, depth-of-field ελεγχόμενο (focal πάντα καθαρό, foreground/background θόλωμα). Όχι blur που κρύβει φτωχή γεωμετρία παντού. | Eevee volumetrics/DOF (GPL) | `workflow/atmosphere.py` | Still: label/caption περιοχή εκτός DOF blur | RADAR εργαστήριο σκόνη· GPS σήματα· WIFI πεδίο | [P] focal sharpness check (Laplacian region) πάνω από dressing regions· captions ποτέ θολά |

### 2.2 Εφαρμογή στα 5 θέματα

- **WIFI:** foreground άκρη καναπέ/πόρτας θολή, router mid, τοίχος+σκελετός background·
  practical LED router + λάμπα δωματίου, rim στον σκελετό μόνο όταν αποκαλύπτεται.
- **GPS:** χέρι/τιμόνι foreground, κινητό mid, δρόμος/δορυφόρος background parallax·
  reflection παραθύρου στο γυαλί, terminator φωτός στη Γη, volumetric κώνοι σήματος.
- **RADAR:** τσέπη/χέρι foreground macro, magnetron mid, εργαστήριο background· practical
  λάμπες εποχής, ατμός/σκόνη στο key light, σκιά Radarange που δηλώνει μάζα 750 lb.
- **WEBCAM:** κούπα foreground, pot mid, διάδρομος/πόρτες background· CRT glow practical,
  Anglepoise θερμό φως νύχτας, grainy feed αντίθεση με καθαρό πραγματικό pot.
- **QR:** κινητό/δάχτυλο foreground, εξάρτημα mid, γραμμή παραγωγής background· scanner
  φως ως practical, λάδι που αντανακλά, modules με σκιές ανά πλακίδιο στο exploded.

**Slop tells:** void background, αιώρηση χωρίς σκιά, flat frontal φως, rim παντού,
DOF που θολώνει label, reflection άσχετου τοπίου, accent μεγαλύτερο από focal.

---

## 3. Κενό 3 — Set dressing (περιβάλλον που αποδεικνύει τόπο)

**Audit:** POC Keyframes §7: «κάδρο αραιό, χωρίς environment και cast, ακριβώς το void
που το Round 2 διόρθωσε». Round 2 έφτασε cast+environment 20/20 beats, αλλά detail
median 9,16% [M] δείχνει αραιότητα. Dressing δεν είναι διακόσμηση: είναι απόδειξη
τόπου/εποχής/κλίμακας. Διακόσμηση χωρίς πληροφορία σβήνεται (skill §8 empty frame).

### 3.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 3.1 | **Environment template ανά τόπο**: δωμάτιο, εργαστήριο, διάδρομος, εργοστάσιο, κουζίνα, δρόμος/πόλη, τροχιά — παραμετρικά δωμάτια με τοίχους/δάπεδο/ανοίγματα, όχι ένα κενό stage με props. Επαναχρησιμοποιείται short+long. | Blender Geometry Nodes (GPL)· props δικά μας/Kenney·Quaternius **CC0** με ledger ανά asset | `workflow/environments.py` + `assets/environments/` | Template render stills σε 3 γωνίες· κανένα template χωρίς δάπεδο/τοίχο/πρακτικό φως | PF-3 ευρύ: τόπος αναγνωρίζεται χωρίς label | [P] κάθε beat δηλώνει `environment_id`· 0 beats σε void χωρίς `void_reason` (π.χ. τροχιά/αφηρημένο στρώμα) |
| 3.2 | **Dressing scatter με seed**: Geometry Nodes scatter, seed δηλωμένο, exclusion zone γύρω focal, ίδιο seed/density draft και full (skill §8). Πυκνότητα ανά στρώμα βάθους, όχι ομοιόμορφη σκόνη props. | Geometry Nodes (GPL) | `workflow/dressing.py` | Ίδιο seed = ίδιο still (digest)· αλλαγή seed = δηλωμένη αλλαγή look | PF-C: dressing συνεπές σε beats ίδιου τόπου | [P] dressing objects background ≥8, foreground ≥1, focal exclusion ακτίνα δηλωμένη· empty-frame gate §14 |
| 3.3 | **Εποχή/τόπος χωρίς ψεύτικο archive**: props εποχής (CRT, Radarange, παλιό κινητό 2002) ως δικά μας μοντέλα, χωρίς logos τρίτων ως ταυτότητα, χωρίς ψεύτικα πρωτοσέλιδα/εξισώσεις. | Δικά μας μοντέλα· Natural Earth **public domain** χάρτες· OSM **ODbL** attribution όπου Blosm | `workflow/environments.py:period_kits` | Licence/brand scan λίστα props ανά επεισόδιο | RADAR 1945 εργαστήριο· WEBCAM 1991 διάδρομος | [M skill] 0 logos/branding τρίτων ως ταυτότητα· κάθε prop ledger ή «δικό μας» |
| 3.4 | **Συνέχεια χώρου (continuity)**: ίδιο δωμάτιο ίδια διάταξη σε επιστροφή άγκυρας PF-7=PF-0 γωνία/props· αλλαγή δεκαετίας δηλώνεται οπτικά (κουζίνες RADAR, οθόνες WEBCAM). | Scene state στο storyboard | `workflow/continuity.py` | Diff PF-0/PF-7 props· continuity report | PF-0 vs PF-7 ζεύγος | [P] 0 props που εμφανίζονται/εξαφανίζονται χωρίς event στη λέξη |

### 3.2 Εφαρμογή στα 5 θέματα

- **WIFI:** σαλόνι: καναπές, τραπέζι, λάμπα, πόρτα, τοίχος που γίνεται ημιδιάφανος·
  δεύτερος χώρος πίσω από τοίχο για lab payoff, δηλωμένα διαφορετικός (όχι ίδιο σαλόνι).
- **GPS:** αυτοκίνητο (τιμόνι, κλειδιά, καφές θολά), δρόμος/κτίρια χαμηλά, εργαστήριο
  τεχνικού, επίγεια κεραία με έδαφος/χόρτα. Τροχιά = δηλωμένο void με Γη/αστέρια.
- **RADAR:** εργαστήριο 1945, γραμμή παραγωγής, εστιατόριο/ίδρυμα Radarange, κουζίνες
  1955→1967→σήμερα ως parallax δεκαετιών χωρίς νοσταλγικό sepia slop.
- **WEBCAM:** Trojan Room διάδρομος, γραφεία ορόφων, desktop γωνία, νυχτερινό παράθυρο,
  βάθρο δημοπρασίας, γραφείο περιοδικού — χωρίς ψεύτικους τίτλους εφημερίδων.
- **QR:** γραμμή παραγωγής αυτοκινήτων, ράφι φακών επαφής, τραπέζι εστιατορίου, σταθμός/
  κατάστημα σάρωσης, πόρτα payoff με εργοστάσιο πίσω.

**Slop tells:** props που δεν λένε τόπο/εποχή, ίδιο template άλλες παράμετροι χωρίς δήλωση,
dressing που κλέβει focal, exclusion zone παραβιασμένη, εποχή με αναχρονισμό.

---

## 4. Κενό 4 — Εσωτερική ανατομία άγκυρας (exploded / hidden layer)

**Audit:** Η άγκυρα που μεταμορφώνεται είναι η καρδιά Keyframes (σκηνή 40–92s χωρίς κοπή
[M]) και Phase B transforms. Το κενό: η δική μας άγκυρα συχνά αλλάζει σχήμα/χρώμα αντί να
ανοίγει σε πραγματικά εσωτερικά μέρη με ονόματα. Χωρίς ανατομία, το «αόρατο στρώμα»
είναι απλώς πορτοκαλί overlay.

### 4.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 4.1 | **Anchor anatomy spec ανά θέμα**: άγκυρα = ιεραρχία μερών (`anchor.parts[]`: όνομα, λειτουργία, material, reveal λέξη, accent ναι/όχι). Κάθε μέρος που ανοίγει έχει λόγο στην αφήγηση· μέρος χωρίς πρόταση δεν μοντελοποιείται. | Storyboard schema δικό μας | `workflow/anchor.py`, schema `anchor_parts` | Schema: κάθε part με `at_word` + claim/framing· ορφανά parts = error | PF-3 exploded με labels μερών | [P] ≥3 εσωτερικά μέρη ανά άγκυρα short, ≥1 hidden-layer μέρος accent· 0 διακοσμητικά μέρη |
| 4.2 | **Exploded view preset**: μέρη απομακρύνονται σε άξονα με stagger 0,09s [M Phase B], leader lines, εσωτερικό φως, επιστροφή συναρμολόγηση. Entry 350–500ms ease-out, exit μισός [M]. | Moves presets + Blender constraints (GPL) | `workflow/moves.py:exploded` | Timing test: πρώτο μέρος στη λέξη-κλειδί ±word-lock gate | PF-3 + frame επιστροφής | [M] word-lock median <100ms, ≥90% εντός 0,3s· [P] exploded διάρκεια 0,8–1,6s, ποτέ still >2s |
| 4.3 | **Hidden layer σημασιολογία αυστηρή**: `#d9822b` μόνο αόρατο/κρίσιμο (CSI πεδίο, χρόνος/διόρθωση, μικροκύματα ενέργεια, στάθμη/ζωντανό σήμα, δεδομένα/destination κίνδυνος). Warm `#e0a458` μόνο practical. Accent share μετριέται ανά shot. | Μία palette πηγή, OKLCH/linear/hex | `workflow/palette.py`, QC accent share | Pixel μέτρηση accent % ανά proof frame | PF-2 hidden layer αποκαλύπτεται | [P] accent 2–18% κάδρου σε reveal frames, ποτέ μεγαλύτερο εμβαδόν από focal [M skill]· drift χρώματος = error |
| 4.4 | **Cutaway/τομή χωρίς ψεύτικη τεχνική ακρίβεια**: schematic τομή δηλώνεται οπτικά (στυλ/ετικέτα SCHEMATIC όπου χρειάζεται, skill χάρτες), δεν προσποιείται CAD/ακτινογραφία πραγματικού προϊόντος. | Δικά μας μοντέλα· schematic tag | `workflow/anchor.py:cutaway` | Claims audit: κανένα μέρος δεν ισχυρίζεται λειτουργία χωρίς πηγή | GPS ατομικό ρολόι· QR στρώματα δεδομένων | 0 μέρη με ψεύτικη λειτουργία· schematic δηλωμένο όπου απλοποίηση |

### 4.2 Εφαρμογή στα 5 θέματα

- **WIFI:** router ανοίγει: κεραίες, PCB, τσιπ, LED· πεδίο CSI ως στρώμα ανάμεσα σε
  συσκευές· τοίχος γίνεται ημιδιάφανος, σκελετός 24 περιοχών (CMU) ως ξεχωριστό lab στρώμα.
- **GPS:** κινητό exploded (γυαλί, PCB, κεραία, τσιπ), δορυφόρος πάνελ/ατομικό ρολόι,
  σφαίρες απόστασης που τέμνονται, δύο βέλη χρόνου −7/+45 µs που συγχωνεύονται +38.
- **RADAR:** magnetron exploded (πτερύγια, κάθοδος-σχηματικά, καλώδια), Radarange
  εσωτερικό (ράφια, σωλήνες νερού ψύξης), σύγχρονος φούρνος μικρότερος magnetron.
- **WEBCAM:** κάμερα σε retort stand μέρη, frame grabber/PCB, CRT εσωτερικό σχηματικά,
  pot τομή στάθμης· browser layer ως γυάλινο στρώμα πάνω από πραγματικό pot.
- **QR:** modules σηκώνονται σε στρώματα δεδομένων δύο αξόνων, barcode ράβδοι 3D που
  σπάνε/τεντώνουν, κρυφό destination στρώμα πίσω από αυτοκόλλητο.

**Slop tells:** exploded χωρίς ονόματα/λειτουργία, πορτοκαλί παντού, μέρη που αιωρούνται
χωρίς άξονα/leader, «τεχνικό» εσωτερικό που είναι τυχαία κουτιά/καλώδια.

---

## 5. Κενό 5 — Micro-animations (ζωντανό ανάμεσα στα events)

**Audit:** Events ≥15/min στόχος ~19/min short [M REA 18,86/min], ισχυρά Keyframes
36,6/min + μικρά 56,2/min, γεγονός κάθε 1,1–1,6s, still median 2,7% [M Keyframes],
max still <2,0s, median max ~0,55s [M REA]. Ανάμεσα στα events η δική μας εικόνα
«περιμένει»· εκεί γεννιέται το flat/slideshow αίσθημα ακόμη με σωστό word-lock.

### 5.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 5.1 | **Micro-animation βιβλιοθήκη presets** (προ-αποφασισμένα, όχι μαντεψιά ανά beat): pulse, flicker LED, drift σκόνης, ατμός, στάθμη υγρού, περιστροφή αργή, scanner sweep, cursor, count-up, breathing scale, signal ripple. Κάθε preset: amplitude, περίοδος, easing, πότε απαγορεύεται. | Moves module δικό μας· Blender drivers/Geometry Nodes (GPL) | `workflow/micro.py` + config `moves.micro` | Unit: κάθε preset αριθμοί από config· κανένα ad-hoc easing σε beat | 2s clip ανά preset σε contact sheet | [M] easing width median ~0,375s REA· entry 350–500ms, exit μισός, stagger 0,09s |
| 5.2 | **Κάθε beat δηλώνει micro**: storyboard `micro: [preset ids]` ή `micro_none_reason` (δηλωμένο hold). Hold = συνεχές push-in, ποτέ παγωμένο frame. | Storyboard schema | `workflow/storyboard.py` validation | Schema test: beat χωρίς micro/hold λόγο = warning | PF-C 1fps: τίποτα παγωμένο | [M] αδήλωτο still >2s = 0· [P] still share short ≤5% warn (Keyframes median 2,7% [M] ως αναφορά) |
| 5.3 | **Micro δεν ανταγωνίζεται event/φωνή**: amplitude χαμηλό, συχνότητα εκτός ρυθμού λέξεων, accent micro μόνο hidden layer. Micro που τραβά μάτι από focal = σβήνεται. | — (σχεδιαστικός κανόνας + QC) | `workflow/micro.py:budget` | Motion measure: micro ενέργεια < event ενέργεια ανά beat | Grayscale PF-2: focal πρώτο | [P] micro motion amplitude ≤30% event amplitude στο ίδιο beat (μέτρηση frame-diff regions) |
| 5.4 | **Φυσική μικρο-κίνηση υλικών**: υγρό slosh, καραμέλα τεντώνει, popcorn σκάει, modules pulse, σήμα ripple — δευτερεύουσα κίνηση δεμένη σε αιτία, όχι random wiggle. Overshoot 3–6% μόνο επιλεκτικά [M Phase B]. | Blender shape keys/particles (GPL) | `workflow/micro.py:secondary` | Clip review: αιτία→κίνηση διαβάζεται χωρίς ήχο | RADAR pop· WEBCAM στάθμη· QR scanner | 0 random wiggle presets· κάθε secondary με δηλωμένη αιτία στο storyboard |

### 5.2 Εφαρμογή στα 5 θέματα

- **WIFI:** LED router αναβοσβήνει, πεδίο ripple όταν περνά σώμα, σκελετός αναπνέει
  ελαφρά, σκόνη στο φως λάμπας, στάθμη σήματος micro-bars.
- **GPS:** κουκκίδα pulse, σήματα τρεμοπαίζουν, δορυφόρος περιστρέφεται, ρολόι tick
  οπτικό, count-up 38/30ns/10km, σύννεφα Γης κινούνται.
- **RADAR:** καραμέλα γυαλίζει/τεντώνει, kernels τρέμουν πριν σκάσουν, ατμός, conveyor/
  ιμάντας, πόρτα φούρνου φως, ημερολόγια time-lapse micro.
- **WEBCAM:** στάθμη καφέ, φυσαλίδες, ατμός, refresh 3/min grainy, cursor, λάμπα
  flicker ελάχιστο, counter 1.000.000 count-up.
- **QR:** scanner line sweep, modules pulse στο κλείδωμα, conveyor, ετικέτες
  πολλαπλασιάζονται, αυτοκόλλητο άκρη ξεκολλά αργά πριν payoff.

**Slop tells:** παγωμένο hold, wiggle παντού, micro που κλέβει focal, loop ορατό ως loop,
κίνηση χωρίς αιτία.

---

## 6. Κενό 6 — Typography (ιεραρχία, hero numbers, labels, captions)

**Audit:** Μία οικογένεια Inter/Archivo OFL, μία κλίμακα: display ~0,20 frame height,
label ≥0,06 mobile floor, number 0,10 [M skill]. Πραγματικότητα παλιά: Blender label
default 0,052, HUD 0,05, counter 0,07, modules φόρτωναν font απευθείας, assembler cards
δικά τους χρώματα (Fern §7). Counter μικρός στο πάτωμα (Phase A/B). Labels Fern 1–4
λέξεις, ~31% frames [M]· όριο labels+HUD+counters ≤2,0/λεπτό 3D χρόνου, ≤4/beat,
≤32 χαρακτήρες [M skill] — προστασία από text spam, όχι στόχος αραιότητας.

### 6.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 6.1 | **Μία πηγή τυπογραφίας**: font file, βάρη, κλίμακα, χρώματα κειμένου, plate/leader στυλ μόνο από config· κανένα module literal font/χρώμα/μέγεθος. | Inter/Archivo **OFL**· Pillow (HPND) για thumbnail/cards | `workflow/typography.py` + config `type_scale` | Grep/unit: literals εκτός config = error· OCR readback proof frames | PF-4 hero number· PF-0 thumbnail κείμενο | [M] display ~0,20, label ≥0,06, number 0,10 frame height· [P] hero number ≥0,12 short vertical |
| 6.2 | **Hero number ως hero element**: αριθμός-κλειδί μεγάλος, δίπλα/πάνω άγκυρα με leader line, count-up 0,5–0,8s ease-out πάνω στη λέξη αριθμού, τελική τιμή κρατιέται [M Phase B 0,7s]. Ποτέ μικρός στο πάτωμα. | Moves count-up preset | `workflow/typography.py:hero_number` | Frame στη λέξη αριθμού: τιμή σωστή, μονάδα σωστή, estimate tag όπου χρειάζεται | GPS +38 µs· RADAR 750 lb· QR about 7,000 | [P] hero number αναγνώσιμο σε 320px πλάτος· ένα hero τη φορά |
| 6.3 | **Labels pinned, όχι floating text**: 1–4 λέξεις, όνομα/ημερομηνία/τόπος/ποσό, leader line + plate, fade ~0,5s, πάνω στη λέξη που το ονομάζει, ποτέ κομμένο από edge, ποτέ πάνω σε πρόσωπο/captions. Μικρά stamps συχνά, μεγάλα text pieces σπάνια. | Blender text/plates δικά μας | `workflow/labels.py` | Safe-area + off-screen + collision με captions/πρόσωπο tests | PF-2/PF-3 labels μερών | [M] ≤2,0/λεπτό, ≤4/beat, ≤32 χαρακτ.· αναγνώσιμο άγκυρο στόχος ~25–35% frames (Fern ~31% [M]) warn |
| 6.4 | **Captions δικό μας στυλ δείκτη**: short λέξη-λέξη 1–5 λέξεις ορατές, τρέχουσα λέξη επισημασμένη **χωρίς** μπλε selection-box/handles Keyframes· long soft stream ≤2 γραμμές×42 χαρακτ., cue 1,0–6,5s [M skill]. Safe area vertical (UI πλατφόρμας). | Kokoro timings + assembler δικό μας· font OFL | `workflow/captions.py` | Caption drift median <150ms [M skill]· collision labels· 320px ανάγνωση | PF-1 με captions + label ταυτόχρονα | Drift <150ms error· 0 caption-label collisions σε proof frames |
| 6.5 | **Document typography**: έγγραφο ολόκληρο, highlight sweep στη φράση πάνω στη λέξη, προέλευση ορατή, redaction/stamp δηλωμένα· θεατής βλέπει πηγή, δεν διαβάζει έγγραφο. Όχι phrase views που κόβουν κείμενο. | Document viewer primitive δικό μας | `workflow/documents.py` | Highlight timing = word-lock· OCR: τίτλος εγγράφου σωστός | RADAR πατέντα· WEBCAM ημερομηνία· QR ISO label | Highlight στη λέξη εντός word-lock gate· 0 ψεύτικα έγγραφα/τίτλοι |

### 6.2 Εφαρμογή στα 5 θέματα

- **WIFI:** hero `24` περιοχές σώματος, `802.11bf` label μόνο όταν λέγεται, CSI label
  pinned στο πεδίο· thumbnail `NO CAMERA` συμπληρώνει τίτλο.
- **GPS:** hero `+38 µs/day`, `30 ns`, `~10 km/day estimate` με estimate tag υποχρεωτικά,
  `−7/+45` μικρότερα από hero· thumbnail `TIME DRIFTS`.
- **RADAR:** hero `750 lb`, ημερομηνίες 1945/1947/1955/1967 stamps, τιμές $1,295/$495
  εποχής με label εποχής· thumbnail `750 POUNDS`.
- **WEBCAM:** hero `3 frames/min`, `1,000,000` counter, ημερομηνία 22 Nov 1993,
  `£3,350`· thumbnail `EMPTY AGAIN?`.
- **QR:** hero `about 7,000` (about υποχρεωτικό), `~20` barcode αντίθεση, `ISO/IEC 18004 · 2000`,
  destination warning ευανάγνωστο· thumbnail `7,000 CHARACTERS`.

**Slop tells:** text wall, hero αριθμός μικρός, label κομμένο/πάνω σε πρόσωπο, caption
σύγκρουση, font drift, αριθμός χωρίς μονάδα/estimate, thumbnail κείμενο που επαναλαμβάνει τίτλο.

---

## 7. Κενό 7 — Sound hits (sound-first, cue ανά event)

**Audit:** Ήχος αποφασισμένος πριν frame (Keyframes §3). Master −14 LUFS ±0,5 short,
TP ≤−1,0, AAC 384k stereo ≥48kHz, loudnorm δύο περασμάτων [M skill]. REA audio
onsets ~1,8/s [M], Fern μουσικές καταστάσεις 0,6–1,6/λεπτό λειτουργία χωρίς κόστος
βιβλιοθηκών [M]. Κενά: ένα bed όλη ταινία παλιά, cues χωρίς timing/ένταση επαλήθευση,
max cue gap 45s warning Phase A/B.

### 7.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof (ακουστική απόδειξη) | Threshold |
|---|---|---|---|---|---|---|
| 7.1 | **Cue sheet πριν render**: κάθε event `at_word` + `at_seconds` film clock, είδος, ένταση, πηγή/fallback. Diegetic σε κάθε δράση, whoosh/impact τίτλοι/χάρτες, room tone/σκηνή, riser/boom reversal. | Storyboard schema δικό μας | `workflow/sound_cues.py` | Schema: event χωρίς cue ή `cue_none_reason` = warning· ambiguous word = warning ποτέ guessed | Cue sheet + waveform με markers λέξεων | [P] ≥90% visual events με cue· max cue gap short ≤6s warn, long δηλωμένο (45s warning δεν αγνοείται) |
| 7.2 | **Sound hit βιβλιοθήκη presets**: tap, tick, count-up ticks, whoosh, lock-on thock, servo, stamp, scan beep, pop, drip — synthesized δικά μας πρώτα, CC0 δεύτερα. Κάθε hit: διάρκεια, ένταση σχετική φωνής, πότε απαγορεύεται (cartoon). | Synthesis δική μας (ffmpeg/Python)· Sonniss GDC / Freesound **CC0/CC-BY ανά αρχείο** ledger· ffmpeg LGPL/GPL ανά build | `workflow/sfx.py` + `assets/sfx/` ledger | Audibility test στο master: onset ανιχνεύεται στη σωστή στιγμή/ένταση | Solo stems: voice/music/sfx ακρόαση | [M skill] effects 14–24 LU κάτω φωνή· cue onset εντός ±80ms από event [P, ευθυγράμμιση word-lock] |
| 7.3 | **Μουσική καταστάσεις, όχι ένα bed**: theme/intensity/drop ανά πράξη/κεφάλαιο, συνεχές χαλί, αλλαγή σε reversal/payoff. Ducking: μουσική ~−9 dB κάτω φωνή, lift ~+5 dB παύσεις, threshold 0,03 ratio 2,5 attack 40ms release 300ms ή ισοδύναμο [M skill]. | Δική μας synthesised/CC0 μουσική ledger· ffmpeg sidechain | `workflow/music.py` | Music floor lift ≥2,0 dB αλλιώς bed missing [M skill]· καταστάσεις ανά beat report | Waveform/LUFS short-term γράφημα | [M] −14±0,5 LUFS short, TP ≤−1,0, LRA στενό ~2,4–3,8· σιωπές >0,7s short = 0 |
| 7.4 | **Φωνή chain + intelligibility**: HPF 70–80Hz, ήπιο compression, de-ess, limiter πριν mix· παύσεις σύνθεσης 120–250ms εντός πρότασης, 350–600ms beat, 700–1000ms πριν reveal ως τιμές εκκίνησης ακρόασης [M skill]. | Kokoro-82M **Apache-2.0** τοπικά· faster-whisper **MIT** έλεγχος | `workflow/voice.py` | ASR WER per-line με threshold + report· καμία interpolated γραμμή χωρίς δήλωση | ASR report ανά γραμμή | WER threshold δηλωμένο config, fail = ξανασύνθεση γραμμής· caption drift <150ms |

### 7.2 Εφαρμογή στα 5 θέματα (hits ήδη στα packs, εδώ γίνονται presets)

- **WIFI:** soft radio hum, ripple whoosh στο «moving», tick CSI, σκελετός low pulse,
  σιωπή-ανάσα πριν «not secretly filming», gateway click CTA.
- **GPS:** tap κουκκίδας, 4 timing blips, lock-on thock, pitch-down/up ticks −7/+45,
  merge hit στο «thirty-eight», unison tick συγχρονισμού.
- **RADAR:** sizzle καραμέλας, radar ping→microwave ding κλείσιμο, pop hits, stamp
  πατέντας, heavy creak 750 lb, door clunk Radarange.
- **WEBCAM:** coffee drip, CRT hum, 3 refresh blips, lamp click, count-up εκατομμυρίου,
  power-off click, call connect tone.
- **QR:** scan beep→factory clank, module clicks, error buzz barcode, successful scan
  chime με λάδι, sticker peel + music drop, destination alert χαμηλό.

**Slop tells:** hit σε κάθε λέξη (θόρυβος), cartoon SFX σε σοβαρό claim, μουσική που
πνίγει φωνή, cue που δεν ακούγεται, σιωπή που διαβάζεται ως τέλος, TP clipping.

---

## 8. Κενό 8 — Ανθρώπινη κλίμακα (cast, χέρι, σώμα, παρουσία)

**Audit:** Cast απόφαση δηλωμένη ανά επεισόδιο: guide/άνθρωποι/faceless με focal objects·
ποτέ 0 cast από default (παλιό 0/19, Round 2 20/20 [M]). Fern φιγούρες mannequin→photoreal
πρόσφατα· εμείς stylized δικοί μας Rigify χαρακτήρες ταυτότητα, MPFB μόνο secondary/
background, Mixamo μόνο animations retarget, photoreal close-up όχι default (skill §2, §8).
Χωρίς άνθρωπο/χέρι, αντικείμενο δεν έχει μέγεθος: 750 lb, 6 ft, pot, εξάρτημα δεν διαβάζονται.

### 8.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 8.1 | **Cast decision gate**: storyboard δηλώνει `cast_mode` + πού εμφανίζεται άνθρωπος/χέρι/σιλουέτα και γιατί· faceless μόνο με γραπτό λόγο + focal objects κλίμακας (πόρτα, καρέκλα, κούπα). | Schema δικό μας | `workflow/cast.py` validation | Beat χωρίς cast/scale cue σε θέμα με μέγεθος = warning | PF-5 ανθρώπινη κλίμακα | [P] short ≥3 beats με χέρι/σώμα/σιλουέτα ή δηλωμένη εξαίρεση· long cast+environment στόχος Round 2 20/20 ως αναφορά |
| 8.2 | **Χέρι-άγκυρα template**: stylized χέρι με φυσικές αναλογίες, δάχτυλα που κρατούν/αγγίζουν/δείχνουν χωρίς uncanny close-up· skin material stylized, νύχια/αρθρώσεις απλοποιημένα δηλωμένα. | Rigify (GPL bundled addon)· δικά μας μοντέλα· MPFB secondary μόνο, licence επαλήθευση | `workflow/cast.py:hand_rig` | Still 320px: χέρι διαβάζεται ως χέρι, δεν κλέβει focal· pose ανά beat | GPS χέρι κινητό· QR δάχτυλο πριν tap | Οπτικό gate uncanny· 0 photoreal πρόσωπα χωρίς απόφαση Θανάση |
| 8.3 | **Σώμα/χαρακτήρας stylized**: μία οικογένεια χαρακτήρων Storyloom (αναλογίες, υλικά, palette), πόζα ανά beat, ομιλητής στο κάδρο 0,5s πριν μιλήσει όπου υπάρχει, narrator bust ίδια πλευρά long [M skill]. | Rigify δικοί μας χαρακτήρες· Mixamo animations μόνο retarget, licence/ledger | `workflow/cast.py:characters` | Framing variance ≥4/σκηνή· ίδιο template χωρίς δήλωση = slop | RADAR μηχανικός δίπλα Radarange (6 ft) | [P] χαρακτήρας ύψος συνεπές με props (μέτρηση scene units)· 0 likeness πραγματικού προσώπου |
| 8.4 | **Κλίμακα με αντικείμενα αναφοράς**: πόρτα/καρέκλα/κούπα/τιμόνι/πάγκος με γνωστό μέγεθος δίπλα άγκυρα όταν άνθρωπος απουσιάζει· height ruler μόνο όταν η αφήγηση δίνει μέγεθος. | Environment templates §3 | `workflow/cast.py:scale_cues` | Still χωρίς label: θεατής εκτιμά μέγεθος σωστά (μάτι) | WEBCAM pot δίπλα κούπα· QR εξάρτημα δίπλα γάντι | Κάθε hero μέγεθος (750 lb, 20.000 km, 7.000 χαρακτ.) με οπτική κλίμακα αντίθεσης |

### 8.2 Εφαρμογή στα 5 θέματα

- **WIFI:** σώμα που περνά δωμάτιο (σιλουέτα/stylized), αναπνοή θώρακα lab, χέρι σε
  gateway/app CTA· σκελετός = δεδομένα, όχι άνθρωπος-φάντασμα τρόμου.
- **GPS:** χέρι κρατά κινητό αρχή/τέλος, τεχνικός γάντια ρυθμίζει ρολόι, άνθρωπος
  σηκώνει κινητό ανήσυχα στο payoff.
- **RADAR:** χέρι βγάζει καραμέλα τσέπης, μηχανικός δίπλα magnetron/Radarange 6 ft,
  σεφ χέρια επαγγελματικής κουζίνας, πιτσίλισμα αυγού σε ποδιά.
- **WEBCAM:** ερευνητές σιλουέτες/χέρια με κούπες, χέρια στήνουν κάμερα, επισκέπτες
  διάδρομος, χέρι πατά διακόπτη σβησίματος.
- **QR:** γάντια εργοστασίου, χέρι μηχανικού τεντώνει barcode, δάχτυλο σταματά πριν
  tap σε άγνωστο code — η ανθρώπινη απόφαση είναι το payoff.

**Slop tells:** mannequin χωρίς λόγο, χέρι με λάθος δάχτυλα σε macro, χαρακτήρας που
αιωρείται, κλίμακα που αντιφάσκει με αριθμό αφήγησης, πρόσωπο likeness χωρίς άδεια.

---

## 9. Κενό 9 — Grade, grain, vignette (ένα shared finishing pass)

**Audit:** Grade δύο στάδια μόνο: `film_finish` render + ένα shared `look_pass` assemble·
δεύτερο grade/per-shot grain απαγορεύεται [M skill]. Κενό Fern §7: δεν μετριέται accent
share, black/white clipping, κορεσμός, συνέχεια χρώματος εκτός archive boundaries.
Σκοτεινή βάση, ένα χρώμα-υπογραφή ιστορίας, ≤3 χρώματα/shot, κορεσμός χαμηλός–μέτριος
Fern 0,18–0,41 / Keyframes 0,08–0,20 εκτός accent [M].

### 9.1 Βήματα

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof frame | Threshold |
|---|---|---|---|---|---|---|
| 9.1 | **Look pass πυρήνα**: AgX, contrast curve, saturation cap, accent προστασία, black point χωρίς crushed focal, white χωρίς clipping label/γυαλί. Episode look μόνο δηλωμένο accent swap. | Blender Compositor ένα pass (GPL)· AgX bundled OCIO pinned· ffmpeg assemble | `workflow/look.py` + config `look` | Histogram/clipping μέτρηση proof frames· πριν/μετά ζεύγος | PF-0/PF-6/PF-7 ίδιο grade | [P] black clipping focal <2%, white clipping <1% pixels proof frames warn· κορεσμός median εντός 0,08–0,41 αναφοράς [M εύρη] |
| 9.2 | **Grain κινηματογραφικό ελεγχόμενο**: ένα grain στο shared pass, μέγεθος/ένταση από config, ποτέ per-shot, ποτέ τόσο που word-lock motion detector διαβάζει grain ως motion (Phase A block-average 64×36 ακριβώς γι' αυτό). | Compositor/ffmpeg noise δικό μας | `workflow/look.py:grain` | Still detector με grain on/off: ίδιο still αποτέλεσμα | PF-6 σκοτεινό: grain ορατό, captions καθαρά | [P] grain δεν αλλάζει still/word-lock μέτρηση >5%· captions/labels εκτός grain ή καθαρά |
| 9.3 | **Vignette με σκοπό**: σφίγγει σε payoff/κίνδυνο, χαλαρώνει σε reveal· ποτέ σταθερό μαύρο πλαίσιο που τρώει label/άκρα. Safe area έλεγχος μετά vignette. | Compositor (GPL) | `workflow/look.py:vignette` | Label στις γωνίες αναγνώσιμο μετά vignette | GPS πλημμύρα κουκκίδων· QR destination σκοτεινό | [P] vignette σκοτείνιασμα άκρων ≤35% luminance, label contrast gate §6 περνάει |
| 9.4 | **Συνέχεια χρώματος**: ίδιο τόπος ίδιο grade σε beats, archive σχεδόν ακατέργαστο με αντίθεση καθαρό 3D/βρώμικο αρχείο = ανακατασκευή έναντι τεκμηρίου· cut loudness/χρώμα delta μετριέται. | QC χρώματος δικό μας OpenCV **Apache-2.0**/Pillow | `workflow/qc_color.py` | Shot-to-shot palette delta εκτός δηλωμένων boundaries | Contact sheet: κανένα beat ξένο χρωματικά | [P] palette delta warn threshold από config· archive boundaries δηλωμένα, αλλιώς warning |

### 9.2 Εφαρμογή στα 5 θέματα

- **WIFI:** σκοτεινό δωμάτιο, ζεστό practical έναντι ψυχρού πεδίου, accent μόνο CSI·
  vignette σφίγγει στο privacy payoff, ανοίγει στο CTA.
- **GPS:** ψυχρό διάστημα/οθόνη έναντι θερμού accent χρόνου· grain ελάχιστο σε UI γυαλί.
- **RADAR:** εργαστήριο χαμηλού κλειδιού χωρίς sepia νοσταλγία· θερμότητα accent μόνο
  ενέργεια, κουζίνα φωτεινότερη καθώς γίνεται οικιακή.
- **WEBCAM:** διπλό grain νόημα (film + grainy feed) αλλά captions καθαρά· νύχτα λάμπα
  θερμή, feed σκοτεινό πριν λάμπα.
- **QR:** βιομηχανικό ψυχρό μέταλλο, accent δεδομένα/κίνδυνος· payoff destination
  vignette + music drop μαζί.

**Slop tells:** per-shot grade, grain που βρωμίζει captions, vignette που τρώει label,
κορεσμός παντού, accent ξεθωριασμένο/μετατοπισμένο από `#d9822b`, archive γυαλισμένο σαν 3D.

---

## 10. Script + Hook (πυρήνας, όχι ανά επεισόδιο μαντεψιά)

**Audit:** Μονάδα γραφής = πρόταση. Short 8–12 λέξεις/πρόταση, 200–220 wpm στόχος ~211
[M REA], ~21,5 λέξεις/6s, ~105/30s [M]. Long 10–13 μέσος, p90 ≤21, warn >32, error >45,
155–175 wpm στόχος ~165 [M Fern], 50–86 λέξεις/30s στόχος ~68 ποτέ >90.
Ερωτήσεις ~0,4/λεπτό long, turns but/yet/however ≥1,4/λεπτό στόχος, αριθμοί ~2 tokens/
λεπτό, αριθμητικές προτάσεις ≤32% run ≤6, ψηφία/σύμβολα στην αφήγηση = error [M skill].
Packs + WIFI ήδη εντός: 237–253 λέξεις, 25–28 προτάσεις, εκτίμηση 67–72s στα 210 wpm.

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof | Threshold |
|---|---|---|---|---|---|---|
| 10.1 | **Research πριν script**: link ανά γεγονός, verified claims με ID, ρίσκα claims γραπτά (π.χ. GPS ~10 km estimate, RADAR καραμέλα ανεκδοτολογική, WEBCAM first=ορισμός, QR about 7.000). Θέμα χωρίς packaging υπόσχεση με πηγές σταματάει εδώ. | Δικά μας claims αρχεία· πηγές packs | `workflow/claims.py` | Κάθε γραμμή sourced/framing· sensitive term ⇒ claim υποχρεωτικά | Claims πίνακας με link ανά γεγονός | 0 γραμμές χωρίς claim/framing· ≥2 named people/institutions long |
| 10.2 | **Hooks εναλλακτικά**: short 5 hooks πριν επιλεγεί ένα, long ≥3· αντίφαση 0–6s αντικείμενο frame 0 → ερώτηση 6–12s → απάντηση-κλειδί ~11s πάνω στη λέξη → beats 4–8s → CTA ως σκηνή [M Keyframes]. Long cold open in medias res, stakes 15–30s, πλαίσιο 30–60s, υπόσχεση 35–95s, branding 40–115s [M Fern]. | Script template πυρήνα | `templates/script_short.md`, `templates/script_long.md` | Hook budget μέτρηση λέξεων/6s, /30s πριν φωνή | PF-0 + πρώτη πρόταση μαζί | Short πρώτη λέξη 0,0–0,2s· long πρώτο κάδρο σκηνή, φωνή 1–4s· soft opener απαγορεύεται |
| 10.3 | **Loops ως σύστημα**: `loops:[{open,close,kind}]` + rehooks ανά κεφάλαιο με line ids· κύριο question ≤30s, guess πρώτο 20%, reversal 25–70%, payoff μετά 80% long· short payoff αλήθειας πριν CTA. Ένα ζεύγος question/payoff μόνο = αποτυχία σχεδιασμού. | Storyboard/script schema | `workflow/loops.py` | Loop ανοιχτό χωρίς rehook/close = error· novelty+stakes ανά beat | Loop χάρτης επεισοδίου | Κάθε κεφάλαιο ανοίγει/κλείνει κάτι· stakes warning απαντιέται γραπτά |
| 10.4 | **Sentence-image σχεδιασμός**: κάθε πρόταση δηλώνει event (reveal/transform/label/count-up/camera/cut) + preset + `at_word`. Reveal-bearing μετριέται χωριστά από coverage (23/110 Phase A/B είναι το μάθημα). | Storyboard schema §11 | `workflow/sentence_image.py` | Coverage + reveal-bearing report πριν render | Storyboard πίνακας πρόταση→εικόνα | [P] short reveal/transform-bearing ≥60% προτάσεων warn→error μετά 3 masters· long ανεβαίνει από 23/110 βάση |

**Εφαρμογή:** WIFI αντίφαση «no camera, yet notices moving» + payoff «not secretly
filming»· GPS «blue dot works because Einstein right about time» + estimate ειλικρίνεια·
RADAR καραμέλα→750 lb + «too neat» επιφύλαξη Library of Congress· WEBCAM «watched coffee,
not people» + ορισμός first 1991 local/1993 web· QR «restaurant square began in car
factories» + destination warning payoff. Κανένα hook δεν υπόσχεται ό,τι δεν δείχνεται ≤30s.

## 11. Word-lock (η καρδιά — μέτρηση στο master, όχι πρόθεση)

**Audit:** Keyframes median 80ms/96% εντός 0,3s [M], REA 80ms/96,95% [M], WIFI δικό μας
25ms/100% [M], Phase A/B long 97,0ms/88,06% [M]. Caveat: στα 165 wpm έναρξη λέξης κάθε
~0,36s, άρα «εντός 0,3s» μόνο του αδύναμη απόδειξη· median + declared audit διακριτικά.

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof | Threshold |
|---|---|---|---|---|---|---|
| 11.1 | **Φωνή πριν εικόνα**: Kokoro exact marks primary, faster-whisper ανεξάρτητος έλεγχος· estimate timing (p90 σφάλμα 0,28s) απαγορεύεται ως βάση event. Ambiguous `word:X` = warning, χρήση `word:X@uNNN`/`#n`/`:end`, missing=None ποτέ guessed. | Kokoro-82M Apache-2.0· faster-whisper MIT | `workflow/word_lock.py` (Phase A) | Ambiguous/missing report· ASR per-line | Word timings αρχείο με line ids στο archive | Declared ambiguous/missing = 0 error· caption drift <150ms |
| 11.2 | **Event δηλωμένο σε λέξη**: storyboard κάθε event `at_word`, είδος, preset, hold+hold_reason. Event χωρίς λέξη δεν μπαίνει render. Κόψιμο σε όριο πρότασης ή 2 frames πριν λέξη-κλειδί long. | Storyboard schema | `workflow/storyboard.py` | Schema validation πριν render | Storyboard→timing αντιστοίχιση | 100% events με `at_word` |
| 11.3 | **Μέτρηση pixels στο master**: decode 10fps 320×180 grey, 5×5 block-average 64×36 (grain≠motion), lag-1 peaks events, lag-5 stillness [M Phase A]. REA clean-room batch σε κάθε draft πριν δημοσίευση. | Δικό μας `storyloom-rea`· OpenCV Apache-2.0· ffmpeg | `tools/qc_keyframes.py`, `storyloom-rea analyze/batch` | Regression: γνωστό master δίνει γνωστά νούμερα ±ανοχή | REA report + storyboard 1fps | **Median <100ms, ≥90% εντός 0,3s, warn 80%** [M στόχος]· events short ≥15/min στόχος ~19· still max <2s |
| 11.4 | **Hook density προστασία**: transforms/micro δεν τρώνε hook· short ≥2 events/6s, ≥4/12s, πρώτο event ~1,3s [M REA]· long hook ≥18 shots/1ο λεπτό στόχος (17/18 warning Phase A/B), πρώτο τρίτο πυκνότερο 7/8 Fern [M]. | QC ρυθμού known cutlist primary, detector μόνο sync/recall | `workflow/qc_rhythm.py` | Known cutlist ανά beat/κεφάλαιο· detector recall ≥70%, sync offset ≤0,1s | Hook sheet 0–12s short / 0–115s long ανά 5s | Cuts/min long 8–20 ceiling· median shot long 2–4s· CoV report (Round 2 0,64 βάση) |

## 12. Packaging + Thumbnail (είσοδος, όχι διακόσμηση στο τέλος)

**Audit:** Μεγαλύτερο κενό Fern §3/§13 ιστορικά. Τίτλος ~6 λέξεις ~33 χαρακτήρες,
δηλωτικός Title Case, 4/152 ερωτηματικό, υπερθετικό 38% μόνο αποδεδειγμένο [M Fern].
Thumbnail μία ιδέα, ένα subject, 0–3 λέξεις που συμπληρώνουν τίτλο ποτέ επαναλαμβάνουν,
9/28 χωρίς κείμενο/μόνο λογότυπο [M], αναγνώσιμο 320px, τίποτα ψεύτικο που δεν υπάρχει
στο βίντεο. Short packaging = frame 0 + πρώτη πρόταση.

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof | Threshold |
|---|---|---|---|---|---|---|
| 12.1 | **`packaging[-en].json` gate**: title candidates, thumbnail concept, focal, λέξεις, χρώματα, promise line ανά γλώσσα· ποτέ ελληνικές λέξεις σε αγγλικό master. Χωρίς packaging δεν ξεκινά script. | Schema δικό μας | `workflow/packaging.py` | Promise ≤30s, stakes ≤20s έλεγχος έναντι script/storyboard | Packaging φύλλο + PF-0 | Promise/stakes gates error αν αδύνατα |
| 12.2 | **Thumbnail από hero render**: 3 παραλλαγές από PF-0 render (Pillow), όχι stock/AI εικόνα· ένα στοιχείο αλλάζει κάθε φορά, Test & Compare κριτής watch time όχι μόνο CTR. Σκοτεινή δική μας βάση, ένα χρώμα-υπογραφή, accent σημασιολογία. | Pillow HPND· Blender hero still | `workflow/thumbnail.py` | 320px + grayscale focal· κείμενο συμπληρώνει τίτλο (χειροκίνητη κρίση δηλωμένη) | 3 thumbnails σε 320px + 1080px | 0–3 λέξεις· focal ≥~4% κάδρου και αναγνώσιμο κινητό· 0 ψεύτικα στοιχεία |
| 12.3 | **Frame 0 = thumbnail υπόσχεση**: ίδιο αντικείμενο/γωνία/grade PF-0 και PF-7 επιστροφή· αν πρώτα 30s δεν δείχνουν υπόσχεση, αλλάζει τίτλος/hook όχι αλήθεια. | — | QC οπτικό §14 | PF-0 vs πρώτα 30s contact | Hook sheet | Promise gate §12.1 |

**Εφαρμογή:** WIFI `Your Router Notices You Moving` / `NO CAMERA`· GPS `Einstein Keeps
Your Blue Dot Honest` / `TIME DRIFTS`· RADAR `Radar Melted Candy, Invented Microwave
Cooking` / `750 POUNDS`· WEBCAM `First Webcam Watched Only Coffee` / `EMPTY AGAIN?`·
QR `QR Codes Began In Car Factories` / `7,000 CHARACTERS` (στο βίντεο πάντα `about`).

## 13. Metadata, δημοσίευση, licence, τεκμηρίωση

| # | Βήμα / τεχνική | Εργαλείο + licence | Module | Test | Proof | Threshold |
|---|---|---|---|---|---|---|
| 13.1 | **Description ως τεκμηρίωση**: premise 2–3 προτάσεις, sources doc/σελίδα (Fern 27/28 [M]), corrections timestamp, music/SFX credits ανά πηγή, credits ομάδας, σημείωση ανθρώπινης παραγωγής νωρίς διακριτικά. Όχι tag spam (Fern tags 2/28 [M]). | Template πυρήνα | `templates/description.md`, `workflow/publish.py` | Κάθε claim στο script υπάρχει σε sources· links ζωντανά έλεγχος πριν publish | Description draft + sources doc | 0 claims χωρίς πηγή· corrections ενότητα έτοιμη |
| 13.2 | **Hashtags/titles metadata**: packs descriptions έτοιμες English· τίτλος/ thumbnail/metadata ίδια γλώσσα master· ένα master ανά run, `-en` variant + language entry αλλιώς drift. | — | `workflow/publish.py` | Language drift scan (ελληνικά σε EN master = error) | Metadata JSON ανά επεισόδιο | Drift = error |
| 13.3 | **Archive/evidence πειθαρχία** (long κυρίως): evidence μόνο κάτω από γραμμή που το ονομάζει, place-establishing μόνο hint+τόπος+date label+editorial note, source card 3s, fair-use ≤12s attribution 8s, concentration ≤35%, archive >6s warn, cut loudness delta ≤3 LU [M skill]. | Ledger δικό μας | `workflow/archive.py` | Mix screen seconds report | Archive λίστα με γραμμή-άγκυρα | Χωρίς ledger δεν δημοσιεύεται |
| 13.4 | **Licence ledger ανά asset**: πηγή, licence, ημερομηνία, attribution, αρχείο απόδειξης για textures/props/HDRI/SFX/μουσική/font/χάρτη. CC0/CC-BY/ODbL/OFL/Apache/MIT/GPL σημειώνονται όπως είναι, επαλήθευση ημέρα χρήσης. | Ledger template | `templates/licence-ledger.csv`, QC gate | Ledger πλήρες = error gate· OSM attribution όπου Blosm | Ledger αρχείο επεισοδίου | 100% assets με εγγραφή ή «δικό μας» |
| 13.5 | **Publish + retention μάθηση**: Test & Compare, retention drops αντιστοιχισμένα σε beats/προτάσεις, intro 30s + average % viewed δικά μας δεδομένα. Rejected fixes αρχείο με λόγο ώστε λάθος να μην επαναλαμβάνεται. | YouTube Test & Compare | `workflow/retention.py`, `rejected-fixes.md` | Κάθε δημοσιευμένο έχει retention review ημερομηνία | Retention report επόμενο script | Κανένα συμπέρασμα από tiny sample/outlier — «insufficient evidence» όπου ισχύει |

## 14. QC — αριθμοί + μάτια, και QC που κόβει κατώτερο

**Αρχή διευκρίνισης Θανάση:** QC δεν είναι διακοσμητικό PASS. Κατώτερο από ultra
**κόβεται**: δεν γίνεται final render/δημοσίευση, επιστρέφει με συγκεκριμένο λόγο ανά
gate και proof frame. Warnings απαντιούνται γραπτά ή διορθώνονται· warning που
επαναλαμβάνεται σε 2 επεισόδια γίνεται error ή αλλάζει threshold με μέτρηση+λόγο στο config.

### 14.1 Αριθμητικά gates (warn-first, promote με measured distribution)

| Ομάδα | Gates | Threshold / πηγή |
|---|---|---|
| Packaging/script | τίτλος, promise, stakes, λέξεις/6s/30s, πρόταση, turns, questions, numeric, loops, novelty/stakes, sourcing | §10/§12 [M] |
| Word-lock/still | median, % εντός 0,3s, ambiguous/missing, αδήλωτο still, coverage+reveal-bearing | <100ms, ≥90%, 0, 0 >2s [M] |
| Ρυθμός | known cutlist median shot, CoV, short share, longest δηλωμένο hold, visual change rate, hook density | Long cuts/min 8–20, hook ≥18/1ο λεπτό στόχος, hold ceiling 24s με αιτιολόγηση [M Phase A/B] |
| Εικόνα πυκνότητας | depth layers, material δηλωμένα, contact shadow, accent share, empty frame, detail density, framing/label off-screen, clipping, κορεσμός, OCR readback, contrast, safe area | §1–§9 [P warn→error]· empty: focal <~4% + κανένα label/doc/map/cast + motion χαμηλό + κανένα hold |
| Ήχος | LUFS/TP/LRA, music floor, silence gaps, cue audibility/gap, ASR WER, caption drift | −14±0,5 short, TP ≤−1,0, drift <150ms [M] |
| Licence/archive | ledger πλήρες, mix seconds, shared finish ακριβώς ένα pass | Error χωρίς ledger |
| REA batch short | word-sync, events/min, max still, LUFS, hook events | ≥90%/≤100ms, ≥15/min, <2s, −14±0,5, ≥2/6s [M] |

### 14.2 Οπτικό gate (μάτια, υποχρεωτικό)

Contact sheet όλου, hook sheet, mid-still κάθε beat/shot, thumbnail/frame 0 σε 320px,
grayscale focal. Κάθε γωνία: label κομμένο, κείμενο σε πρόσωπο, subject μικρό, άδειο
κάδρο, πολύ σκοτεινό, geometry, αναχρονισμός, uncanny, χρώμα σύγκρουση, caption σύγκρουση,
flat υλικό, void, αιώρηση, accent λάθος σημασία. Ερώτηση εταιρείας: θα περνούσε ως
δουλειά μεγάλης εταιρείας είδους ή φαίνεται παλιό/παιδικό/generic/AI slop; slop
ξανακάνεται πριν δειχθεί, με λόγο ανά αλλαγή. Επαλήθευση πραγματικού master: διάρκεια,
streams, captions, loudness, πρώτο/τελευταίο frame, digest· ύπαρξη mp4 ≠ νέο render.

### 14.3 Αναφορά επεισοδίου (υποχρεωτική μορφή)

Packaging/promise, διάρκεια, λέξεις/wpm, λέξεις 6s/30s, known cuts/min + median shot,
events/min, word-lock median/%, still max/share, reveal-bearing %, labels/λεπτό + % frames,
cast/environment %, depth/material/accent μετρήσεις, LUFS/TP/LRA, μουσικές καταστάσεις,
cue gap, QC errors/warnings με ονόματα + γραπτή απάντηση, τι κοιτάχτηκε οπτικά σε ποια
μεγέθη, ledger κατάσταση, done/remaining ακριβείς αλλαγές. Ό,τι δεν μετρήθηκε γράφεται
«δεν μετρήθηκε», ποτέ «πέρασε». Ειλικρινής αδυναμία δηλώνεται: «επαγγελματικό draft,
όχι ακόμη φωτογραφική πυκνότητα» είναι αποδεκτή αναφορά· «έτοιμο» χωρίς αυτό δεν είναι.

---

## 15. Upgrade όλου του project — πυρήνας / pipeline / templates / gates / skill / docs

Αυτή είναι η ουσία της διευκρίνισης 01:19. Δεν φτιάχνουμε 5 ωραία βίντεο με το χέρι·
φτιάχνουμε σύστημα που **δεν μπορεί εύκολα να βγάλει κατώτερο**, short ή long.

### 15.1 Ένας πυρήνας, δύο config — ίδιο max αυτόματα

```
packaging → script (προτάσεις) → φωνή → word timings → storyboard (events σε λέξεις)
→ render (άγκυρα/κόσμος: υλικά+βάθος+φως+dressing+ανατομία+micro+cast)
→ sound-first mix → QC (αριθμοί + μάτια, κόβει κατώτερο) → publish → retention μάθηση
```

- Διαφορά short/long = **μόνο config** (canvas, wpm, διάρκεια, κοπές, captions μορφή,
  hook χρόνοι — πίνακας skill §3). Αν αλλαγή χρειάζεται `if short: άλλη λογική`, είναι
  λάθος σχεδιασμός· γίνεται παράμετρος config. Τα §1–§9 ισχύουν **ίδια** και στα δύο:
  long δεν είναι «φτωχότερο επειδή μακρύ», short δεν είναι «flat επειδή γρήγορο».
- Κάθε νέο template/preset/material/environment μπαίνει στον πυρήνα μία φορά και
  κληρονομείται από όλα τα επόμενα επεισόδια. Per-episode hack χωρίς επιστροφή στον
  πυρήνα = τεχνικό χρέος που καταγράφεται με ημερομηνία αφαίρεσης.
- Μία πηγή: thresholds, palette, typography, moves, materials, lighting, micro, sfx.
  Drift = error όπου μετριέται, warn όπου ακόμη χτίζεται κατανομή.

### 15.2 Τι ακριβώς αναβαθμίζεται (checklist υλοποιητή)

| Περιοχή | Παραδοτέο upgrade | Απόδειξη |
|---|---|---|
| Πυρήνας κώδικα | `materials.py`, `depth.py`, `lighting.py`, `environments.py`, `dressing.py`, `anchor.py`, `micro.py`, `typography.py`, `labels.py`, `documents.py`, `cast.py`, `look.py`, `sound_cues.py`, `sfx.py`, `music.py`, `packaging.py`, `thumbnail.py`, `publish.py` — pure modules όπου γίνεται, αριθμοί από config | Unit tests ανά module + gate registry εγγραφή |
| Pipeline | Storyboard schema με `depth_layers, environment_id, material_id, anchor_parts, micro, cast_mode, cue, label, hero_number`· validation πριν render· reference stills gate πριν full· REA batch σε κάθε draft | Schema tests· draft χωρίς stills έγκριση δεν προχωρά |
| Templates | `script_short/long`, `packaging.json`, `description.md`, `licence-ledger.csv`, `episode-report.md`, environment/period kits, anchor anatomy φύλλο | Νέο επεισόδιο ξεκινά από templates, όχι κενό αρχείο |
| Gates | §14 gates στο registry, warn→error προαγωγή με measured distribution ≥3 masters, warning επανάληψη 2 επεισόδια = απόφαση error/αλλαγή threshold με λόγο | Gate registry + QC report με ονόματα |
| Skill | Ενημέρωση `storyloom-remake/SKILL.md` με §1–§9 thresholds, proof frames, cast/material/depth κανόνες — αφού αποδειχθούν στο proof set, όχι πριν ως ευχή | Skill diff με πηγή αριθμού δίπλα σε κάθε threshold |
| Docs | Runbook παραγωγής βήμα-βήμα, rejected-fixes, licence οδηγός, render budget RX 580, «πώς προσθέτω material/environment/preset» | Νέος agent παράγει επεισόδιο μόνο από docs+skill, χωρίς συνομιλία |
| Assets | Material library, environment templates, hand/character rig, sfx presets — όλα ledger ή δικά μας, versioned | Ledger + stills βιβλιοθήκης |

### 15.3 Regression tests — να μην ξαναπέσει το επίπεδο

1. **Golden masters**: WIFI proof + Phase A/B canada + Round 2 μετρήσεις ως baseline·
   κάθε αλλαγή πυρήνα τρέχει word-lock/still/rhythm/loudness μέτρηση σε αυτά και
   συγκρίνει ±ανοχή δηλωμένη. Βελτίωση που σπάει word-lock απορρίπτεται.
2. **Golden stills**: PF-0…PF-7 ανά proof θέμα με digest· αλλαγή look χωρίς πριν/μετά
   ζεύγος στα ίδια timecodes δεν εγκρίνεται· visual diff πάνω από threshold = μάτι.
3. **Schema/config tests**: literals εκτός config, ορφανά gates, ambiguous word refs,
   labels off-screen, caption collision, ledger κενά — όλα fail στο CI/test run πριν render.
4. **Full suite καθαρό**: precedent Phase A/B 1.337 passed με 2 fails που διορθώθηκαν
   targeted χωρίς full re-run — αυτό δεν επαναλαμβάνεται ως «καθαρό χαρτί»· πριν merge
   full suite ξανά, αποτέλεσμα γραπτό.
5. **Draft/full συνέπεια**: ίδιο seed/density/materials· draft still που εγκρίθηκε =
   full still ίδια σιλουέτα/χρώματα, μόνο ανάλυση/samples αλλάζουν.

### 15.4 Συνέπεια επόμενων επεισοδίων (τεκμηριωμένη, όχι υπόσχεση)

- Κάθε επεισόδιο παραδίδει ίδιο πακέτο: packaging.json, claims+πηγές, script προτάσεις,
  word timings, storyboard events, cue sheet, PF-0…PF-7 + contact sheet, QC report §14.3,
  licence ledger, description/sources, rejected-fixes ενημέρωση.
- Subagent παίρνει skill ολόκληρο + recorded mistakes/decisions + config επεισοδίου·
  δεν κληρονομεί συνομιλία, μην υποθέτεις ότι ξέρει (skill §11).
- Νέο θέμα περνάει ίδια ερώτηση εισόδου: αντίφαση/σκηνή, άγκυρα με ανατομία, ανθρώπινη
  κλίμακα, hero number, hidden layer, promise ≤30s με πηγές. Αν λείπει ένα, θέμα
  ξανασχεδιάζεται ή γίνεται long ή πετιέται — δεν βγαίνει flat short για να βγει.
- Retention μάθηση επιστρέφει σε templates/hooks, όχι σε μαγικά scores τρίτων·
  tiny sample = «insufficient evidence».

## 16. Σειρά υλοποίησης (για άλλους agents, χωρίς render/commit από αυτό το πλάνο)

**Φάση 0 — Κλείδωμα βάσης (πριν οτιδήποτε οπτικό):** config μία πηγή, schema storyboard
επέκταση, gate registry εγγραφές §1–§9 warn-first, golden masters/stills baseline,
licence ledger template. Έξοδος: tests πράσινα, κανένα look ακόμη.

**Φάση 1 — Ύλη πυρήνα:** materials §1 + lighting/depth §2 + look §9 σε **ένα** test
δωμάτιο/άγκυρα (WIFI router) με PF-0/PF-1/PF-3 stills. Έξοδος: still που περνάει
grayscale/320px/εταιρεία μάτι ή ξανακάνεται· χρόνος/frame μετρημένος RX 580.

**Φάση 2 — Κόσμος:** environments/dressing §3 + cast/hand §8 + anchor anatomy §4 templates.
Έξοδος: WIFI πλήρες proof still set PF-0…PF-7, έγκριση look πριν full render.

**Φάση 3 — Ζωή + γράμματα + ήχος:** micro §5 + typography/labels/documents §6 + sfx/music §7
presets. Έξοδος: WIFI draft με REA batch + QC §14, σύγκριση με παλιό flat proof ίδιους χρόνους.

**Φάση 4 — Απόδειξη συστήματος στα 4 packs:** GPS→RADAR→WEBCAM→QR με ίδια templates,
καμία per-episode λογική· κάθε κενό που εμφανίζεται διορθώνεται στον πυρήνα και
ξανατρέχει regression στα προηγούμενα. Έξοδος: 5 proof sets, thresholds [P] με πρώτη
measured distribution, πρόταση warn→error προαγωγών με αριθμούς.

**Φάση 5 — Long εφαρμογή:** ίδιος πυρήνας σε canada/long beat δείγμα (document/server/
scale transforms ήδη υπάρχουν), hook density 17→≥18, counter hero, cue gap, empty/stakes
warnings απαντημένα. Έξοδος: long stills + QC χωρίς χαλάρωση ceiling.

**Φάση 6 — Skill/docs κλείδωμα:** skill ενημέρωση με αποδεδειγμένα thresholds, runbook,
rejected-fixes, publish checklist. Μόνο τότε «ultra» γίνεται κανόνας επόμενων επεισοδίων.

Παραλληλισμός ασφαλής: materials/environments/sfx/typography modules παράλληλα αφού
κλειδώσει schema/config Φάση 0· look/grade μόνο μετά materials+lighting stills·
packaging/thumbnail παράλληλα με script, ποτέ μετά render ως διακόσμηση.

**Κόστος/ρίσκο δηλωμένο πριν κάθε φάση:** agent χρόνος, render ώρες draft/full, licence
έλεγχος, paid εργαλείο μόνο έγκριση Θανάση. Keyframes αυτο-αναφορά ~2h25′ agent για 55s
βίντεο [M] = προειδοποίηση κόστους, όχι στόχος.

## 17. Ρίσκα και όρια

- **Photoreal παγίδα:** αργό RX 580, uncanny, likeness. Στόχος stylized φωτογραφική
  πυκνότητα· πρόσωπα close-up μόνο απόφαση Θανάση.
- **Πυκνότητα = θόρυβος:** dressing/micro/labels χωρίς πληροφορία κόβονται· focal
  hierarchy grayscale+320px σε κάθε PF.
- **Threshold hallucination:** [P] αριθμοί warn-first, promote μόνο measured· REA hard
  cuts ευαίσθητα σε threshold (162 έναντι 102 ίδια ύλη [M]) — σταθερό σήμα events+
  word-lock+no-dead-air, όχι cuts detector.
- **Claims ρίσκο ανά θέμα** δηλωμένο στα packs (estimate, ανεκδοτολογικό, ορισμός,
  about) — label/script κρατούν επιφύλαξη, thumbnail δεν την κρύβει.
- **Licence αλλαγές:** επαλήθευση ημέρα εμπορικής χρήσης· ledger προστασία, όχι νομική συμβουλή.
- **Έσοδα:** κανένας αριθμός δεν υπόσχεται· Keyframes hits 18,5 εκατ. αλλά reel 244
  views, median ~69.913 [M]· Fern πάτωμα >1 εκατ. χτίστηκε σε 152 βίντεο. Ελέγχουμε
  ρυθμό/hook/word-lock/πυκνότητα, όχι αλγόριθμο.

---

## Παράρτημα A — Master πίνακας κρίσιμων thresholds

| Μέτρηση | Short | Long | Πηγή |
|---|---|---|---|
| Διάρκεια | 60–90s, hits 78–92s | 7–12′ πρώτα, μετά 12–20′ με πυκνότητα | Keyframes· Fern [M] |
| WPM | 200–220, ~211 | 155–175, ~165 | REA· Fern 164,5 [M] |
| Λέξεις 6s / 30s | ~21,5 / ~105 | — / 50–86, ~68, ποτέ >90 | REA· Fern [M] |
| Πρώτη λέξη | 0,0–0,2s | 1–4s, πρώτο κάδρο σκηνή | Keyframes· Fern [M] |
| Events | ≥15/min, στόχος ~19, ισχυρά αναφορά 36,6 | visual change· κοπές 12–16/min αναφορά | REA· Keyframes· Fern [M] |
| Κοπές | 0–2 σκληρές | median shot 2–4s, cuts/min 8–20 ceiling | Keyframes· Phase A/B [M] |
| Word-lock | median <100ms, ≥90% εντός 0,3s | ίδιο | Keyframes 80/96, REA 80/96,95 [M] |
| Still | max <2,0s, median max ~0,55s | αδήλωτο >2s = 0, hold ceiling 24s αιτιολογημένο | REA· Phase A/B [M] |
| Hook | ≥2 events/6s, ≥4/12s, πρώτο ~1,3s | ≥18 shots/1ο λεπτό στόχος | REA· Phase A/B [M] |
| Σκοτεινό | ~62–67,5% median αναφορά | βάση σκοτεινή, φωτεινότητα ~0,30, ~35% dark | REA· Fern [M] |
| Loudness | −14±0,5 LUFS, TP ≤−1,0 | −14±1, TP ≤−1,0, LRA ~2,4–3,8 | REA· Fern· skill [M] |
| Σιωπές >0,7s | 0 | 0–2 δηλωμένες | Fern· Keyframes [M] |
| Labels | 1–4 λέξεις, ≤2,0/λεπτό, ≤4/beat, ≤32 χαρακτ., άγκυρο ~25–35% frames | ίδιο | Skill· Fern ~31% [M] |
| Typography | display ~0,20, label ≥0,06, number 0,10, hero ≥0,12 [P] | ίδιο σύστημα | Skill [M]+[P] |
| Depth/material/cast | ≥3 στρώματα ≥90% beats [P], 100% focal material [P], ≥3 cast/scale beats [P] | ίδιο πυρήνας | Αυτό το πλάνο [P] |
| Accent | `#d9822b` μόνο hidden, 2–18% reveal [P], ποτέ > focal | ίδιο | Phase B [M]+[P] |
| Captions | λέξη-λέξη 1–5, drift <150ms | soft ≤2×42, cue 1,0–6,5s | Skill [M] |
| Promise/stakes | ≤30s / ≤20s | ίδιο gate | Skill [M] |

## Παράρτημα B — Proof shotlist ανά θέμα (PF-0…PF-7 συγκεκριμένα)

- **WIFI:** PF-0 router+πεδίο+σκελετός τοίχος `NO CAMERA`· PF-1 σώμα διαταράσσει κύματα
  στο «moving»· PF-2 CSI label/πεδίο· PF-3 router exploded PCB/κεραίες· PF-4 hero `24`·
  PF-5 σώμα/χέρι gateway· PF-6 «not secretly filming» vignette· PF-7 ίδιο δωμάτιο CTA σκηνή.
- **GPS:** PF-0 κουκκίδα γυαλί `TIME DRIFTS`· PF-1 δακτύλιος στο «Einstein»· PF-2 σήματα/
  σφαίρες· PF-3 δορυφόρος ανοιγμένος ρολόι· PF-4 `+38 µs`· PF-5 χέρι τεχνικού/κινητό·
  PF-6 κουκκίδα γλιστρά `~10 km/day estimate`· PF-7 επιστροφή δρόμος κουκκίδα κλειδωμένη.
- **RADAR:** PF-0 καραμέλα τσέπη `750 POUNDS`· PF-1 λιώνει στο «melted»· PF-2 popcorn/
  αυγό· PF-3 magnetron exploded· PF-4 `750 lb` + άνθρωπος 6 ft· PF-5 χέρι/μηχανικός·
  PF-6 πατέντα/επιφύλαξη πηγής· PF-7 radar κεραία→φούρνος πιάτο αχνίζει.
- **WEBCAM:** PF-0 pot+grainy αντίγραφο `EMPTY AGAIN?`· PF-1 στάθμη στο «empty»· PF-2
  κάμερα/frame grabber· PF-3 CRT/desktop στρώματα· PF-4 `3/min` και `1,000,000`· PF-5
  χέρια/κούπες ερευνητών· PF-6 λάμπα νύχτας· PF-7 pot σε σύγχρονο τηλέφωνο/webcam.
- **QR:** PF-0 QR εξάρτημα λάδι `7,000 CHARACTERS`· PF-1 μενού→εξάρτημα· PF-2 barcode
  όριο `~20`· PF-3 modules exploded δύο άξονες· PF-4 `about 7,000`· PF-5 γάντι/δάχτυλο·
  PF-6 αυτοκόλλητο/destination· PF-7 QR πόρτα με εργοστάσιο πίσω.

## Παράρτημα C — Storyboard schema ελάχιστα πεδία ανά πρόταση/event

```yaml
sentence_id: L01
text_en: "..."
claim_ids: [C1]
at_word: "moving@u001"        # ambiguous/missing = warning/error, ποτέ guessed
event: reveal|transform|label|count_up|camera|cut
preset: entry_400ms           # από moves βιβλιοθήκη, αριθμοί config
anchor_part: router.pcb       # §4, ή null με λόγο
environment_id: living_room   # §3
depth_layers: [foreground, focal, background]
materials: [matte_plastic, glass]  # §1 ids, όχι hex
lighting: key_practical_rim   # §2 preset
micro: [led_flicker, dust_drift]   # §5 ή micro_none_reason
cast: hand|body|silhouette|none_declared  # §8
label: {text: "CSI", pinned_to: field, leader: true}  # §6, ≤4 λέξεις
hero_number: {value: "24", unit: "body regions", count_up_s: 0.7}
cue: {kind: ripple_whoosh, at_word: "moving@u001", gain_lu_below_voice: 18}  # §7
hold: false
hold_reason: null
accent_hidden_layer: true     # #d9822b μόνο εδώ
```

## Παράρτημα D — Sign-off checklist πριν final render / δημοσίευση

- [ ] Packaging gate: promise ≤30s, stakes ≤20s, thumbnail 320px+grayscale, 3 παραλλαγές.
- [ ] Claims: κάθε γραμμή sourced/framing, ρίσκα επιφυλάξεις σε script+label.
- [ ] Φωνή: exact marks, ASR per-line pass, drift <150ms, ambiguous/missing 0.
- [ ] Storyboard: κάθε πρόταση event, reveal-bearing report, depth/material/micro/cast/cue δηλωμένα.
- [ ] Proof stills PF-0…PF-7 + contact εγκρίθηκαν, πριν/μετά ζεύγη όπου άλλαξε look.
- [ ] Draft REA batch + QC αριθμοί §14.1, warnings απαντημένα γραπτά.
- [ ] Οπτικό gate §14.2 μάτια σε 320px και full, slop tells §1–§9 ελεγμένα.
- [ ] Ήχος: −14 LUFS, TP ≤−1,0, cue audibility, music καταστάσεις, σιωπές.
- [ ] Licence ledger πλήρες, description/sources/corrections έτοιμα, γλώσσα master καθαρή.
- [ ] Master επαλήθευση: digest, διάρκεια, streams, captions, πρώτο/τελευταίο frame.
- [ ] Regression: golden masters/stills χωρίς οπισθοχώρηση, full suite αποτέλεσμα γραπτό.
- [ ] Αναφορά επεισοδίου §14.3 πλήρης, «δεν μετρήθηκε» όπου ισχύει, done/remaining ακριβή.

*Τέλος πλάνου. Επόμενο βήμα υλοποίησης: Φάση 0 (§16) από άλλον agent, με αυτό το αρχείο
+ skill storyloom-remake ολόκληρο ως είσοδο. Κανένα render/commit έγινε για αυτό το πλάνο.*
