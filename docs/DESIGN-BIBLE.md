# Storyloom — Design Bible (remake, 2026-12-18)

Μία πηγή αλήθειας για το πώς φτιάχνεται κάθε βίντεο Storyloom, short ή long.
Ό,τι μάθαμε από Fern (μελέτη 2026-12-16), Keyframes και REA clean-room
(2026-12-18) ζει εδώ και σε αριθμούς στο `storyloom/config.json`. Ό,τι
ξέραμε και δεν δούλευε σβήστηκε· η λίστα και η ανάκτηση είναι στο
`REMOVED.md`. Κρατάμε τεχνικές, ποτέ assets/branding/φωνή/μουσική τρίτων.

## Ο ένας κανόνας

**Voice-first.** Πρώτα έρευνα με πηγή ανά γεγονός, μετά script, μετά φωνή,
μετά exact word timing, μετά εικόνα δεμένη στη λέξη, μετά ήχος και captions,
μετά render, μετά μέτρηση στο τελικό master. Η εικόνα γεννιέται δεμένη στη
λέξη· δεν μοντάρεται εκ των υστέρων. Απόδειξη: στα Keyframes reels το 96%
των motion events πέφτει εντός 0,3s από έναρξη λέξης, διάμεσος απόσταση
80ms. Αυτό δεν γίνεται με το μάτι στο edit.

## Δύο modes, ένας πυρήνας

| Μέτρηση | Short (60–90s, 1080×1920 final· 720×1280 μόνο draft) | Long (documentary, 1920×1080) |
|---|---|---|
| Αφήγηση | 190–230 wpm | 155–175 wpm, στόχος ~165 |
| Hook | το πιο παράξενο αληθινό γεγονός 0–6s, ειπωμένο απλά, και η εξήγηση αρχίζει έως 12s· πρώτη λέξη ≤0,2s· ≥18 λέξεις/6s, ≥95/30s | σκηνή 0–15s, stakes ≤20s, έως 30s φαίνεται από την ιστορία τι θα μάθει ο θεατής, χωρίς να ανακοινωθεί· 50–86 λέξεις/30s, στόχος 68 |
| Κείμενο | μιλιέται σαν σε φίλο, `docs/NARRATION.md`, έλεγχος `storyloom/spoken.py` | ίδιο |
| Ρυθμός | γεγονός κάθε ~3s, ≥15 events/min, σκληρές κοπές ≤6/min | γεγονός κάθε ~4s, κοπές 8–20/min για αλλαγή κόσμου, διάμεσο shot 2–4s, held shot ≥20s |
| Still | κανένα αδήλωτο still >2s | ίδιο |
| Ήχος | −14 LUFS ±0,5, true peak ≤−1 dBTP | ίδιο |
| Caption | πάνω-κέντρο ~17% ύψους, φράση λέξη-λέξη, τρέχουσα λέξη με accent underline | soft stream, ≤2 γραμμές × 42 χαρακτήρες |

Το Fern κόβει (13,7 κοπές/min) γιατί σε 28 λεπτά χρειάζεται αλλαγή κόσμου.
Το Keyframes δεν κόβει (0,5/min) γιατί σε 90s η μεταμόρφωση μίας άγκυρας
κρατάει καλύτερα. Εμείς: **άγκυρα και μεταμόρφωση μέσα στο shot, κοπή μόνο
όταν αλλάζει ο κόσμος.** Περισσότερες κοπές δεν είναι η απάντηση· το round 2
ήδη έκοβε 23,66/min, πάνω και από τα δύο.

## Κανόνες παραγωγής

1. **Packaging πριν το script.** Τίτλος ~6 λέξεις/33 χαρακτήρες, δηλωτικός,
   μία ιστορία ένα διακύβευμα. Thumbnail μία ιδέα, ένα subject, 0–3 λέξεις
   που συμπληρώνουν τον τίτλο. Η υπόσχεση εκπληρώνεται έως 30s.
2. **Hook budget.** Το αντικείμενο-άγκυρα είναι ήδη στο frame 0. Καμία
   εισαγωγή καναλιού, κανένα logo πριν την αξία. Αριθμός-άγκυρα νωρίς, πάντα
   verified claim. Branding/sponsor μετά την αξία.
3. **Μία πρόταση, μία εικόνα.** Κάθε πρόταση φέρνει reveal, μεταμόρφωση,
   label ή camera move, δηλωμένο στη λέξη που το ονομάζει. Πρόταση χωρίς
   οπτικό γεγονός είναι warning στο storyboard check (`storyloom.plan`).
4. **Word-lock gate.** Κάθε event δηλωμένο σε λέξη από exact marks
   (Kokoro/faster-whisper, ποτέ estimate). Μέτρηση στο master: στόχος
   διάμεσος <100ms, 90% εντός 0,3s (`storyloom.qc`).
5. **Άγκυρα-μεταμόρφωση.** Ένα αντικείμενο μένει στο κάδρο, στρώματα
   ανοίγουν (exploded/hidden layer), η κάμερα κάνει pan/zoom 0,1–0,3s αντί
   για κοπή. Ιδανικό για document/server/scale beats.
6. **Moves presets, προ-αποφασισμένα.** Είσοδος 350–500ms ease-out
   bezier(0.16,1,0.3,1), έξοδος στο μισό, stagger 0,09s, anticipation
   80–120ms, overshoot 3–6% επιλεκτικά, push-in σε holds, count-up 0,5–0,8s
   πάνω στη λέξη του αριθμού. Η κίνηση δεν μαντεύεται ανά beat.
7. **Χρώμα με σημασιολογία.** Σκοτεινή βάση (~62% dark), ένα accent
   `#d9822b` που σημαίνει πάντα το αόρατο/κρίσιμο στρώμα. Ποτέ διακόσμηση,
   ποτέ το μεγαλύτερο εμβαδόν. `#e0a458` μόνο practical light.
8. **Ήχος template.** −14 LUFS σταθερά, true peak −1, μουσική ~9dB κάτω από
   φωνή με ducking, cue sheet αποφασισμένο πριν το frame με hit στο event
   frame, καμία νεκρή σιωπή >0,7s χωρίς δήλωση. True peak πάνω από 0 δεν
   αντιγράφεται ποτέ.
9. **Cast και περιβάλλον συνειδητά.** Ποτέ 0 cast από default· τρία στρώματα
   βάθους (foreground/midground focal/background), ένα κυρίαρχο subject,
   έλεγχος σε grayscale και πλάτος κινητού 320px.
10. **Χάρτης/έγγραφο είναι το επιχείρημα.** Natural Earth default, zoom
    χώρα→πόλη σε μία κίνηση· έγγραφο ολόκληρο με highlight στη μία φράση
    πάνω στη λέξη, προέλευση ορατή.
11. **Archive με κανόνες.** Evidence μόνο κάτω από γραμμή που το ονομάζει·
    place-establishing με date label και editorial note· rights ledger πλήρες
    πριν το render· κάθε claim verified, κάθε asset με licence.
12. **CTA/payoff ως σκηνή**, όχι κάρτα. Sponsor μετά το hook και την αξία.
13. **Rejected-fixes αρχείο ανά επεισόδιο.** Κάθε απορριφθείσα διόρθωση με
    λόγο, ώστε να μην επαναλαμβάνεται.
14. **Ένα master ανά run.** Αγγλικά default, ελληνικά μόνο ρητά. Draft-first·
    full render μόνο μετά από stills και έγκριση.

## QC πραγματικότητας

Το QC περνά μόνο όταν περνούν και οι αριθμοί και τα μάτια.

- Αριθμοί (`storyloom.qc`, REA clean-room λογική): word-lock median/within,
  events/min, max still και αδήλωτα still >2s, dark share, LUFS/true peak.
  Δηλωμένο hold εξαιρείται με λόγο· αδήλωτο still είναι error.
- Μάτια: contact sheet όλου του επεισοδίου, hook sheet, mid-still κάθε beat,
  thumbnail σε πλάτος κινητού. Label κομμένο, άδειο κάδρο, subject μικρό,
  caption σύγκρουση = ξαναστήσιμο, όχι σημείωση.
- Επαλήθευση στο πραγματικό master: διάρκεια, streams, captions, loudness,
  πρώτο/τελευταίο frame. Αν κάτι δεν μετρήθηκε, γράφεται ότι δεν μετρήθηκε.

## Τι δεν παίρνουμε

Αγορά pack ως βάση (English-only, licence, δεύτερο stack)· ρυθμό 210–230 wpm
σε long-form· μηδέν κοπές σε long-form· μπλε selection-box caption και
μασκότ (ταυτότητα άλλου)· true peak πάνω από 0· vertical-first για το κύριο
επεισόδιο. Blender 4.5.15 LTS pinned ως tested fallback· αναβάθμιση μόνο
όταν περάσει ο builder test suite.

## Quality bar πυρήνα (2026-12-19, υπερισχύει)

Το κενό έναντι Keyframes δεν κλείνει ανά επεισόδιο· κλείνει στον πυρήνα,
ώστε κάθε μελλοντικό short ΚΑΙ long να το παίρνει αυτόματα. Wi-Fi sensing
short είναι η απόδειξη συστήματος, όχι one-off.

| Βήμα | Τεχνική / εργαλείο (free) | Κώδικας | Απόδειξη / μέτρηση |
|---|---|---|---|
| 1. Φωτογραφική/3D πυκνότητα, υλικά | gradient τοίχος, plaster/wood/rug υφή, PCB ανατομία | `storyloom/finish.py`, `wifi.py` | contact sheet πριν/μετά, stills |
| 2. Βάθος, parallax, φωτισμός, σκιές, reflections | 3+ επίπεδα (bg .35x / έπιπλα 1x / foreground 1.9x), blurred foreground, soft contact shadows, glossy floor, practical+rim light, light shaft | `finish.Finisher`, `ScaledDraw` | stills + dark/clipping QC |
| 3. Set dressing | ρολόι ζωντανό, smart speaker, κουρτίνα, βιβλία, κούπα ατμός, καλώδιο/πρίζα, καναπές/throw, φυτό | `wifi.room` | contact sheet |
| 4. Ανατομία/μεταμόρφωση άγκυρας | καπάκι σηκώνεται, PCB traces/SoC/shielding/πυκνωτές, heat shimmer, split σε TX/RX | `wifi._router(open_p)` | stills L05/L11–L16 |
| 5. Micro-animations συνεχώς | dust motes, LED halos, field particles, plant sway, clock second hand, steam, breathing, camera drift | `finish.dust_motes`, `wifi` | max still <2s, events/min |
| 6. Typography | label index+tick ιεραρχία, caption glass plate, thumbnail kicker/hero/sub | `wifi.label/thumbnail`, `packaging` | thumbnail 320px + grayscale |
| 7. Sound hits/event | whoosh-into + hit-on-word + thump, risers, count ticks, room tone, 3 act music states | `sound.cue_sheet/check_cue_sheet`, `wifi._mix_wav` | cue audit, LUFS/TP |
| 8. Ανθρώπινη κλίμακα/χαρακτήρας | αγκώνες/γόνατα/χέρια/παπούτσια/μαλλιά/rim/breathing/walk cycle | `wifi.figure` | stills |
| 9. Grade/grain/vignette/υφή | ένα shared finishing pass, deterministic grain | `finish.Finisher.finish` | saturation/clipping QC |
| + Script/hook/word-lock/QC/packaging | promise ≤30s, exact marks, soft caption stream, final canvas exact | `qc.gate`, `packaging.check_packaging` | QC report στο master |

**QC κόβει κατώτερο:** draft/upscale canvas, χωρίς soft captions, mono ή
<48kHz ήχος, αδήλωτο still >2s, loudness/true-peak εκτός template = FAIL.
Hook events, dark range, clipping, saturation = WARN με όνομα, ποτέ σιωπή.
Αριθμοί στο `storyloom/config.json` → `quality`. Regression:
`python/test_quality_core.py` + `test_wifi_episode.py` + `test_remake_core.py`.

**Συνέπεια επόμενων επεισοδίων:** νέο short/long που χρησιμοποιεί
`storyloom.finish` + `storyloom.qc` + `packaging` κληρονομεί finish, βάθος,
scaled strokes και gates χωρίς νέο κώδικα. Επεισόδιο που παρακάμπτει τον
πυρήνα πρέπει να δηλώνει γιατί· αλλιώς το QC το κόβει. Γνωστό υπόλοιπο gap:
η πυκνότητα είναι 2.5D Pillow, όχι φωτογραφικό 3D Blender· για long-form
το Blender path πρέπει να αποδείξει ίδια gates σε stills πριν full render.
