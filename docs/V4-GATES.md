# V4-GATES — motivation gates στον πυρήνα (Wi-Fi proof)

**Αρχή: motivated/deterministic everything. Κανένα event χωρίς αιτία.
Acceptance criteria = hard gates.**

Τα v3 gates (56) μετρούν το **αποτέλεσμα**: πυκνότητα, ισχύς, κάμερα,
captions, ήχος. Δεν μπορούν να μετρήσουν **αιτία** — ένα βίντεο μπορεί να
περνάει και τα 56 με camera moves «για ενέργεια», cuts επειδή πέρασε χρόνος
και whoosh επειδή ήρθε το beat. Τα v4 gates είναι **προσθετικά και
pre-render**: κάθε event δηλώνει στο motivation manifest γιατί υπάρχει
(trigger word, cause, meaning, continuity from→to, physics, type,
timestamp) και ο validator απορρίπτει το manifest αν έστω ένα event δεν το
αποδεικνύει. Χωρίς PASS manifest δεν ξεκινάει render.

Scope εφαρμογής: **μόνο Wi-Fi proof** μέχρι κρίση Θανάση. Κανένα rollout.

## Τα gates (41 ονομασμένα codes, όλα hard)

### Δομή / schema
| Gate | Κανόνας |
|---|---|
| `M4-SCHEMA-ROOT` / `M4-SCHEMA-VERSION` | manifest object, `schema_version = "4.0"` |
| `M4-MISSING-FIELD` / `M4-UNKNOWN-FIELD` | όλα τα υποχρεωτικά πεδία παρόντα· άγνωστα πεδία FAIL (extensions μόνο `x_`) |
| `M4-INVALID-TYPE` / `M4-INVALID-ENUM` | σωστοί τύποι, enum τιμές μόνο από τη λίστα |
| `M4-DUPLICATE-ID` | μοναδικά event ids |
| `M4-TIMESTAMP-ORDER` / `M4-TIMESTAMP-RANGE` | ταξινομημένα timestamps εντός διάρκειας |
| `M4-TRANSCRIPT` | timed transcript παρόν, μονότονο, εντός διάρκειας |
| `M4-OBJECT-REGISTRY` | registry tracked objects, μοναδικά ids |
| `M4-STATE-INCOMPLETE` | κάθε continuity state πλήρες, απαριθμεί **όλα** τα objects |

### Trigger word
| Gate | Κανόνας |
|---|---|
| `M4-TRIGGER-NOT-IN-TRANSCRIPT` | trigger word + index δείχνουν πραγματικά ειπωμένη λέξη εκεί |
| `M4-TRIGGER-SYNC` | timestamp πάνω στη λέξη (−0,05/+0,35s) |

### Αιτιολόγηση (cause / meaning / physics)
| Gate | Κανόνας |
|---|---|
| `M4-CAUSE-INCOMPLETE` | cause kind από κλειστή λίστα (όχι emphasis/energy) + περιγραφή ≥6 λέξεις |
| `M4-MEANING-INCOMPLETE` | meaning kind + περιγραφή ≥6 λέξεις |
| `M4-CAUSE-MEANING-IDENTICAL` | cause ≠ meaning |
| `M4-MOTIVATION-VAGUE` | απαγορευμένο filler λεξιλόγιο («looks cool», «keep attention»…) |
| `M4-MOTIVATION-UNANCHORED` | το cause ονομάζει trigger word ή tracked object |
| `M4-MOTIVATION-BOILERPLATE` | κανένα copy-paste cause/meaning ανάμεσα σε events |
| `M4-PHYSICS-INCOMPLETE` | physics model + περιγραφή ≥5 λέξεις |
| `M4-PHYSICS-INCOMPATIBLE` | μοντέλο συμβατό με τύπο (camera⇒optics, cut⇒spatial, music⇒acoustic…) |

### Type-specific (δηλωμένος λόγος = πραγματικό delta)
| Gate | Κανόνας |
|---|---|
| `M4-CAMERA-REASON` | camera/zoom reason ∈ reveal/follow/detail (zoom: reveal/detail) με ταιριαστό cause kind |
| `M4-CAMERA-TARGET` | target παρόν· follow ⇒ target πραγματικά κινείται |
| `M4-CAMERA-NO-MOVE` | η κάμερα πραγματικά κινείται (όχι focal-only μεταμφιεσμένο zoom) |
| `M4-ZOOM-NO-CHANGE` / `M4-ZOOM-IS-DOLLY` | focal ≥1,25× ή shot-scale αλλαγή· camera_zone σταθερή |
| `M4-CUT-CHANGE` | cut change ∈ space/time/scale/question με ταιριαστό cause (+meaning για question) |
| `M4-CUT-DELTA-MISMATCH` | η δηλωμένη αλλαγή πραγματική στο delta (scale ≥1,5×) |
| `M4-SFX-SOURCE` | physical source: registered object + φυσική δράση + cause `physical_action` |
| `M4-SFX-SOURCE-ABSENT` | το source object παρόν στη σκηνή |
| `M4-MUSIC-TURN` | meaning turn from≠to + cause `meaning_turn` + ταιριαστό meaning kind |
| `M4-MUSIC-NO-CHANGE` | πραγματική αλλαγή παραμέτρου `from≠to` |
| `M4-SHOT-PURPOSE` / `M4-SUBJECT-ABSENT` | shot purpose με ταιριαστό meaning· subject παρόν |
| `M4-VISUAL-TRANSFORMATION` / `M4-VISUAL-NO-CHANGE` | transformation enum· πραγματικό object delta |
| `M4-NOOP-EVENT` | κανένα event που δεν αλλάζει τίποτα |

### Continuity
| Gate | Κανόνας |
|---|---|
| `M4-CONTINUITY-CHAIN` | `from[i] == to[i-1]` ακριβώς· ο κόσμος δεν αλλάζει ανάμεσα σε events |
| `M4-CONTINUITY-TELEPORT` | κάθε appear/disappear/move/transform με explained μηχανισμό συμβατό με αλλαγή+τύπο |
| `M4-CONTINUITY-WORLD-MUTATION` | audio δεν αλλάζει κόσμο· zoom/camera-reveal-detail δεν κινούν objects· camera/zoom δεν αλλάζουν space |
| `M4-EXPLAINED-CHANGE-INVALID` | explained change πραγματικό, έγκυρο enum, μηχανισμός επιτρεπτός για τον τύπο |

## Σχέση με τα v3 gates

- Τα 56 v3 gates **δεν αλλάζουν** και δεν χαλαρώνουν. Τα v4 είναι άλλο
  στρώμα: v3 = «το αποτέλεσμα έχει την απαιτούμενη πυκνότητα/ισχύ/ποιότητα»,
  v4 = «κάθε event που παράγει αυτό το αποτέλεσμα έχει αιτία».
- Σειρά pipeline: script → storyboard με αιτιολόγηση → **manifest v4 PASS**
  → render → v3 QC + REA στο master. FAIL σε οποιοδήποτε στρώμα = δεν
  παραδίδεται, ξαναγίνεται. Κανένα «ολοκληρώθηκε με gaps».
- Ένα v3 storyboard χωρίς causes θα αποτύχει στο v4 gate. Αυτό είναι
  σκόπιμο: η αιτιολόγηση συμπληρώνεται στο storyboard, πριν το render,
  ποτέ ως εκ των υστέρων δικαιολογία.

## Απόδειξη

- `work/shorts-v4/fixtures/wifi_proof_valid.json` — Wi-Fi hook, 15 events, όλα τα types: **PASS**.
- `work/shorts-v4/motivation-manifest.json` — πλήρες script 237 λέξεων, 59 events: **PASS** (pre-render gate).
- `fixtures/v3_style_random.json` — camera «for energy», cut χωρίς αλλαγή,
  whoosh από «air», music χωρίς turn, teleport, trigger «explosion» που δεν
  ειπώθηκε: **FAIL**, 26 ονομασμένα gate failures.
- `tests/test_motivation_v4.py` — 61 tests πράσινα (59 validator mutation ανά gate + full-manifest + sound gates).

## Πρόταση επόμενου βήματος (όχι υλοποιημένο, όχι εγκεκριμένο)

**Post-render cross-check manifest ↔ master:** τα REA-detected events στο
τελικό βίντεο (cuts, camera moves, SFX onsets) πρέπει να αντιστοιχούν σε
manifest events εντός χρονικής ανοχής. Detected event χωρίς manifest entry
σημαίνει unmotivated event στο πραγματικό βίντεο — FAIL, ακόμη κι αν το
manifest ήταν καθαρό. Αυτό κλείνει το κενό «καθαρό χαρτί, random render».
Απαιτεί καλιμπράρισμα ανοχών στο Wi-Fi proof πριν γίνει gate.

## Acceptance για το Wi-Fi proof

1. Manifest πλήρους Wi-Fi script: PASS όλα τα v4 gates.
2. Random fixture: FAIL (regression ότι το gate δαγκώνει).
3. Tests πράσινα στον πυρήνα μετά την ενσωμάτωση.
4. Rendered proof περνάει v3 QC **και** κρίση Θανάση.
5. Rollout στα άλλα 4: μόνο μετά από ρητή έγκριση Θανάση.

## Ενσωμάτωση πυρήνα (19/12/2026, Wi-Fi proof μόνο)

- `storyloom/motivation_v4/` — schema+validator+CLI (`python -m storyloom.motivation_v4.cli`).
- `tests/test_motivation_v4.py` — 59 validator tests + full-manifest + sound-gate tests.
- `work/shorts-v4/build_manifest.py` — full Wi-Fi manifest (όλο το script,
  237 λέξεις): 59 events = 1 shot + 8 cuts (S06 τοίχος χωρίς cut) + 4 camera
  moves (κλειδωμένη κάμερα αλλού) + 24 visual + 16 SFX + 6 music states.
  Pre-render gate στο `make_v4.py`: FAIL manifest = δεν ξεκινά render.
  Το v3-style random fixture απορρίπτεται (απόδειξη ότι το gate δαγκώνει).
- Renderer `work/shorts-v4/make_v4.py` + `blender_scene.py`: διαβάζει μόνο
  manifest/storyboard/sound-plan· καμία modulo/parity/ping-pong/punch/
  gap-filler λογική. Μία γεωγραφία TX αριστερά → σώμα κέντρο → RX δεξιά.

## Αλλαγές gates v3 → v4 (τεκμηριωμένες, καμία σιωπηλή χαλάρωση)

| Gate v3 | v4 | Λόγος |
|---|---|---|
| cue_gap_max 4,5s (ελάχιστη πυκνότητα) | **καταργείται** → max gap ≤12s + κάθε κενό >6s δηλωμένη σιωπή | γέννησε 5 ui_tick gap-fillers χωρίς γεγονός (audit) |
| events_per_min_min 15 | **καταργείται** → events/min ≤13,2 (max) | μπούκωμα: 30 cues/73s, στοιβαγμένα triggers |
| onset_rate_min 1,0/s | **καταργείται** ως density floor | μετρούσε ποσότητα, όχι αιτία· bed/φωνή δίνουν onsets |
| camera 100%, cuts 6–20/min, scenes ≥20/min | locked κάμερα νόμιμη· 4 moves + 8 cuts με αιτία· still ≤8%, max still ≤0,8s (REA) | κίνηση από μηχανισμό, όχι από κάμερα-μετρονόμο |
| labels ≤24/min | label μόνο όταν ονομάζει ορατό πράγμα· αρίθμηση καταργείται | 12/25 labels επαναλάμβαναν captions (audit) |
| LRA ≥2,0 | **LRA ≥2,5** (αυστηρότερο) | δυναμική από bed pullbacks, όχι SFX πυκνότητα |
| LUFS −14±0,5, TP ≤−1, stereo ≤0,98, low200 ≥0,35, captions κάτω, ASR ≤8%, wpm 190–200 | αμετάβλητα | ποιότητα v3 κρατιέται |
| REA strength median ≥12, changed p90 ≥12% | αμετάβλητα στόχοι | ισχύς από γεγονότα μηχανισμού |

Scope: μόνο Wi-Fi proof μέχρι κρίση Θανάση. Κανένα rollout, καμία δημοσίευση.
