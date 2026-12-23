---
name: storyloom-remake
description: Storyloom remake — ενιαίος πυρήνας short+long, voice-first, word-locked, με αριθμητικά targets από Fern, Keyframes και REA clean-room (16–18/12/2026). Χρησιμοποίησέ το για κάθε θέμα, packaging, script, φωνή, storyboard, render, ήχο, QC και δημοσίευση Storyloom. Δώσέ το ολόκληρο σε κάθε subagent που αγγίζει επεισόδιο.
---

# Storyloom Remake

Αυτό το skill αντικαθιστά τη λογική patch-πάνω-σε-patch του παλιού `storyloom-fern-grade`.
Δεν είναι προσθήκη σε εκείνο. Είναι ξαναγραμμένο από την αρχή γύρω από έναν πυρήνα.
Το παλιό skill μένει στο δίσκο ως ιστορικό· δεν διαβάζεται ως οδηγία όταν υπάρχει αυτό.

Πηγές αριθμών, πάντα με όνομα δίπλα στον αριθμό:

- **Fern** — `~/workspace/your_files/fern-storyloom-report-2026-12-16.md`: κατάλογος 152 βίντεο, δείγμα 28, βαθιά ανάλυση 8 βίντεο / 187,6 λεπτά / 31.364 λέξεις, 16/12/2026.
- **Round 2** — `~/workspace/your_files/fern-storyloom-round2-report-2026-12-16.md`: canada draft 453,4s, QC PASS 0/0.
- **Keyframes** — `~/workspace/your_files/keyframes-storyloom-report-2026-12-18.md`: 15 explainers, 12 με δεύτερη pipeline, 18/12/2026.
- **Phase A/B** — `~/workspace/your_files/keyframes-phase-ab-report-2026-12-18.md`: μετρήσεις πριν/μετά στο ίδιο master.
- **REA clean-room** — `~/workspace/your_files/rea-cleanroom-report-2026-12-18.md`: δικό μας εργαλείο `~/workspace/storyloom-rea/`, 12 reels, 58.132.945 views συνολικά, 18/12/2026.

Κανένας αριθμός χωρίς πηγή δεν γίνεται gate. Κανένα gate χωρίς μέτρηση σε δικό μας master δεν γίνεται error.

---

## 1. Ο ενιαίος πυρήνας

Short και long δεν είναι δύο pipelines. Είναι ο ίδιος πυρήνας με δύο config.

```
packaging → script (προτάσεις) → φωνή → word timings → storyboard (events σε λέξεις)
→ render (άγκυρα/κόσμος) → sound-first mix → QC (αριθμοί + μάτια) → publish → retention μάθηση
```

Τέσσερις αρχές, σε αυτή τη σειρά προτεραιότητας:

1. **Voice-first.** Η φωνή και τα word timings υπάρχουν πριν σχεδιαστεί εικόνα.
   Η εικόνα γεννιέται δεμένη στη λέξη· δεν μοντάρεται εκ των υστέρων.
   Απόδειξη: Keyframes word-lock median 80ms, 96% events εντός 0,3s από έναρξη λέξης
   (Keyframes §3)· REA clean-room 96,95% εντός 0,3s, median 80ms (REA).
2. **Μία πρόταση, μία εικόνα.** Κάθε πρόταση φέρνει οπτικό γεγονός: reveal,
   μεταμόρφωση, label, count-up ή camera move. Πρόταση χωρίς γεγονός είναι warning.
   Phase A/B έφτασε 110/110 coverage, αλλά reveal-bearing μόνο 23/110 — ο στόχος
   είναι να ανεβαίνει το reveal-bearing, όχι να κρύβεται πίσω από span logic.
3. **Σκηνή πριν την εξήγηση, απόδειξη ορατή.** Κάθε αφηρημένη πληροφορία δένεται
   σε χώρο, αντικείμενο, πρόσωπο, χάρτη ή έγγραφο που βλέπουμε. Έγγραφο με
   υπογραμμισμένη τη μία φράση που μετράει και ορατή προέλευση· ο θεατής δεν
   διαβάζει το έγγραφο, βλέπει ότι υπάρχει πηγή.
4. **Πυκνότητα χωρίς νεκρό χρόνο, ανάσα χωρίς σιωπή.** Γεγονός κάθε ~1,6–3s,
   συνεχής κίνηση, συνεχές μουσικό χαλί. Η ανάσα δίνεται από μακρύτερο shot,
   αλλαγή φωνής και μουσική αλλαγή, όχι από ακουστικό κενό.

Διαφορά short/long είναι μόνο config (§3), ποτέ διαφορετικός κώδικας λογικής.
Αν μια αλλαγή χρειάζεται `if short: άλλη λογική`, είναι λάθος σχεδιασμός·
γίνεται παράμετρος στο config.

### Τι κρατάμε από το παρελθόν ως υποδομή (όχι ως λογική περιεχομένου)

- Ένα master ανά run, αγγλικά default, ελληνικά μόνο όταν ζητηθούν ρητά.
  Κάθε νέο αρχείο με `-en` variant και language entry, αλλιώς drift.
- Μία πηγή thresholds στο config/style, μία πηγή palette, μία κλίμακα τυπογραφίας.
  Κώδικας που ξαναγράφει αριθμό αντί να τον διαβάζει είναι bug.
- Gate registry: νέο gate = μία εγγραφή + ένα test, αλλιώς orphan.
  Metadata = error· pixel rules = warn μέχρι measured distribution σε δικά μας frames.
- Archive split evidence / place-establishing (§9), single shared finishing pass,
  draft-first, bilingual discipline, warn-first.
- Blender 4.5.15 LTS pinned ως tested fallback (5.3.1 σπάει builder, Fern §14).
  Αναβάθμιση μόνο όταν περάσει builder test suite, ποτέ μέσα σε redesign look.
- Free-first, latest stable αλλού. Πληρωμένο μόνο με ρητή έγκριση Θανάση.
  Licence, ύπαρξη, συντήρηση επαληθεύονται πριν προταθεί εργαλείο.

---

## 2. Τι απαγορεύεται / τι δεν αντιγράφουμε

Μαθαίνουμε τεχνική. Δεν δημοσιεύουμε υλικό τρίτων ως δικό μας.

**Απαγορεύεται:**

- Branding, λογότυπα, tagline, ονόματα, corkboard «WANTED», μαύρο-κόκκινο ως
  ταυτότητα καναλιού, συγκεκριμένα thumbnail layouts του Fern (Fern §3, §12).
- Μπλε selection-box caption με handles και χαρακτήρας-μασκότ του Keyframes
  (Keyframes §3, §6). Παίρνουμε την αρχή «λέξη-δείκτης», όχι το κουτί.
- Assets, 3D μοντέλα, χαρακτήρες, μουσική, SFX, φωνή ή voice clone πραγματικού
  προσώπου, transcripts, κείμενα, εικόνες, frames Fern/Keyframes.
- Αγορά Keyframes pack ως βάση pipeline ή υπηρεσίας: English-only timing,
  licence απαγορεύει redistribution και competing automated editing service,
  all-sales-final, Remotion δεύτερο stack με headcount licence 25$/θέση για
  ομάδες 4+ (Keyframes §1, §6). Τιμές pack 39–249$ δεν είναι τιμές υπηρεσίας.
- Εκτέλεση κώδικα JuneYaooo/rea-video χωρίς ρητή έγκριση· το δικό μας clean-room
  `storyloom-rea` είναι το εργαλείο μέτρησης (REA, Phase A/B).
- Θέμα/τίτλος «hunt/FBI» ως κόλπο κλικ όταν ιστορία και πηγές δεν το σηκώνουν.
  Το πλαίσιο κυνηγιού δίνει διάμεσα 7,46 εκατ. έναντι 3,95 εκατ. «How…» (Fern §2),
  αλλά είναι παρατηρησιακή συσχέτιση, όχι άδεια ψεύτικου τίτλου.
- True peak πάνω από 0 dBTP (Fern ως +3,0, Keyframes +1,81 σε 1/12) — ποτέ.
- Απουσία manual captions (Fern 0/8 manual) — εμείς κρατάμε soft captions πάντα.
- F5-TTS, XTTS-v2 για monetized χρήση (non-commercial weights, Fern §14).
  Chatterbox μόνο πείραμα (retired, watermark). Piper μόνο με licence audit ανά φωνή.
- Photoreal PBR ως default (αργό σε RX 580, uncanny/likeness ρίσκο), Mixamo σώματα
  ως ταυτότητα (μόνο animations retarget), MPFB close-up (μόνο secondary/background).

**Δεν αντιγράφουμε ως αριθμό:**

- Keyframes 210–230 wpm σε long-form. Σε 8–28 λεπτά κουράζει· long μένει ~165.
- Keyframes μηδέν κοπές σε long-form. Σε long η αλλαγή κόσμου είναι δομική.
- Fern κόστος licensing πολλών μουσικών βιβλιοθηκών (0,6–1,6 κομμάτια/λεπτό).
  Κρατάμε τη λειτουργία — αλλαγή κατάστασης ανά πράξη — με δική μας/CC0 μουσική.
- Hard cuts/min ως στόχο από detector. REA έβγαλε 162 έναντι 102 κοπές στην ίδια
  ύλη λόγω threshold (REA). Σταθερό σήμα είναι events + word-lock + no-dead-air.

---

## 3. Config short / long

| Παράμετρος | Short (60–90s) | Long (7–30 λεπτά) | Πηγή |
|---|---|---|---|
| Διάρκεια στόχος | 60–90s, hits 78–92s | πρώτα 7–12′, μετά 12–20′ μόνο με πυκνότητα· Fern 2026 διάμεση 28,1′ | Keyframes §3· Fern §2 |
| Canvas | 1080×1920 vertical | 1920×1080 | Keyframes· Fern §6 |
| WPM | 200–220, στόχος ~211 | 155–175, στόχος ~165 (Fern διάμεσος 164,5, εύρος 153–180) | REA 211· Fern §5 |
| Λέξεις πρώτα 30s | ~105–107 | 50–86, στόχος ~68, ποτέ >90 | REA 105, Keyframes 107· Fern §4 |
| Λέξεις πρώτα 6s | ~21,5 | — (hook σκηνή 0–15s) | REA |
| Πρώτη λέξη | 0,0–0,2s | 1–4s (Fern 1,1–4,2s), πρώτο κάδρο ήδη σκηνή | Keyframes §3· Fern §4 |
| Πρόταση | 8–12 λέξεις | 10–13 μέσος, p90 ≤21, warn >32, error >45 | Fern §5 |
| Οπτικά events | ≥15/min, στόχος ~19/min (REA 18,86/min, ένα ανά ~3,2s)· ισχυρά Keyframes 36,6/min | visual change events από cut+action+label+camera· κοπές 12–16/min | REA· Keyframes §3· Fern §6 |
| Κοπές | 0–2 σκληρές· άγκυρα μεταμορφώνεται | διάμεσο shot 2–4s (Fern 2,4s), μέσο ~4–5s, βάση 2–5s | Keyframes 0,5/min· Fern §6 |
| Hook κοπές/events 1ο λεπτό | ≥2 events/6s, ≥4/12s, πρώτο event ~1,3s | πυκνότερο από υπόλοιπο· πρόσφατο Fern 37–38/λεπτό, παλαιότερο 14–20· στόχος ≥18, μετά κανονικοποίηση | REA· Fern §6, Phase A/B |
| Still | max <2,0s, median max ~0,55s | κανένα αδήλωτο still >2s· δηλωμένο hold εξαιρείται με λόγο | REA· Keyframes §6 |
| Σκοτεινό καρέ | ~62–67,5% median | σκοτεινή βάση, διάμεση φωτεινότητα ~0,30, ~35% σκοτεινά pixels | REA 67,5%· Fern §7 |
| Loudness | −14 LUFS ±0,5 | −14 LUFS ±1, TP ≤−1,0 dBTP, LRA στενό ~2,4–3,8 | REA −14,23· Fern §9 |
| Σιωπές >0,7s | 0 | 0–2 ανά επεισόδιο, μόνο δηλωμένη παύση πριν reveal | Fern §9· Keyframes §3 |
| Captions | λέξη-λέξη, 1–5 λέξεις ορατές, δικό μας στυλ δείκτη | soft stream, ≤2 γραμμές × 42 χαρακτήρες, cue 1,0–6,5s | Keyframes §3· Fern §12 |

Κανόνας διάρκειας long: μεγαλώνει επειδή η ιστορία έχει περισσότερους κύκλους,
όχι επειδή τεντώνεται το ίδιο υλικό. Πρώτα πυκνότητα, μετά διάρκεια (Fern §2).

---

## 4. Packaging — πριν το script

Packaging είναι είσοδος, όχι διακόσμηση στο τέλος. Ήταν το μεγαλύτερο κενό
(Fern §3, §13) και παραμένει gate, όχι checklist εκτός pipeline.

- Τίτλος ~6 λέξεις, ~33 χαρακτήρες (Fern διάμεσος 152 τίτλων), δηλωτικός,
  Title Case, μία ιστορία, ένα διακύβευμα. Μόνο 4/152 ερωτηματικό, 5/152 άνω-κάτω.
  Υπερθετικό (38% τίτλων) μόνο αν αποδεικνύεται ακραία περίπτωση.
  Αριθμός/ποσό μόνο τεράστιο, στρογγυλό, αληθινό, γραμμένο ολόκληρο.
- Thumbnail: μία ιδέα, ένα κυρίαρχο subject, 0–3 λέξεις μεγάλα κεφαλαία που
  **συμπληρώνουν** τον τίτλο, ποτέ δεν τον επαναλαμβάνουν (Fern §3: 9/28 χωρίς
  κείμενο ή μόνο λογότυπο). Σκοτεινή δική μας βάση, ένα χρώμα-υπογραφή ιστορίας,
  αναγνώσιμο σε πλάτος κινητού 320px, τίποτα ψεύτικο που δεν υπάρχει στο βίντεο.
  Fern μετρημένο 31% σχεδόν-μαύρα, 8,4% κόκκινο — κρατάμε γραμματική, όχι παλέτα.
- Short: packaging = frame 0 + πρώτη πρόταση. Αντικείμενο ήδη στο frame 0,
  αντίφαση 0–6s (Keyframes §3). Χωρίς αντίφαση, δεν υπάρχει short.
- Τρεις παραλλαγές thumbnail από hero render (Pillow), όχι stock/AI εικόνα.
  Test & Compare: νικητής watch time, όχι CTR· ένα στοιχείο αλλάζει κάθε φορά.
- `packaging[-en].json`: title candidates, thumbnail concept, focal, λέξεις,
  χρώματα, promise line. Ανά γλώσσα· ποτέ ελληνικές λέξεις σε αγγλικό master.
- **Promise gate:** υπόσχεση τίτλου εκπληρώνεται ≤30s, stakes ≤20s.
  Αν δεν δείχνεται στα 30s, αλλάζει τίτλος ή hook, όχι η αλήθεια.

---

## 5. Hook

### Long (Fern §4, ίδιο και στα 8/8)

1. Καμία εισαγωγή καναλιού, κανένα logo πριν την αξία. Πρώτο κάδρο σκηνή.
2. Cold open in medias res, ενεστώτας, σφραγίδα χρόνου/τόπου πρώτη πρόταση ή label.
3. Stakes 15–30s. Αριθμός-άγκυρα νωρίς, πάντα verified claim.
4. Πλαίσιο 30–60s. Ρητή υπόσχεση/ερώτηση 35–95s, αφού αποδειχθεί ότι αξίζει.
5. Branding/credits 40–115s, μετά το hook. Sponsor πολύ αργότερα (§10).
6. Φωνή άλλου ανθρώπου μέσα στο πρώτο λεπτό όπου υπάρχει — απόδειξη, όχι γέμισμα.
7. Πρώτη πρόταση χωρίς soft opener («in this video», «today», «welcome»).
   Gap/ερώτηση ≤20s. Shock hook ⇒ πρώτη γραμμή cite verified claim υποχρεωτικά.
8. Hook μοντάζ πυκνότερο: πρώτο τρίτο πάντα πυκνότερο (7/8 Fern).
   Κάθε κοπή νέα πληροφορία, όχι θόρυβος.

Round 2 hook: 80 λέξεις/30s, 24 shots/1ο λεπτό· Phase A/B μετά transforms
17 shots/1ο λεπτό, κάτω από στόχο 18 (warning). Άρα transforms δεν τρώνε hook density.

### Short (Keyframes §3, REA)

Αντίφαση 0–6s με αντικείμενο στο frame 0 → ερώτηση 6–12s → απάντηση-κλειδί
~11s οπτικά πάνω στη λέξη → beats 4–8s → CTA ως σκηνή στο τέλος, όχι κάρτα.
Πρώτη λέξη 0,0–0,2s. ~21 λέξεις/6s. Αν το hook χρειάζεται εξήγηση πριν την
αντίφαση, το θέμα δεν είναι short· γίνεται long ή πετιέται.

---

## 6. Script, loops, φωνή, word timings

- Μονάδα γραφής = πρόταση, όχι γραμμή 12–19s (παλιό draft: 34 γραμμές,
  διάμεση 12,5s, δηλαδή 3–5 προτάσεις Fern ανά γραμμή, Fern §5).
- Ερωτήσεις ~0,4/λεπτό (Fern διάμεσος, εύρος 0–1,0), σε καμπές μόνο.
  Κάτω από 0,35/λεπτό warn. Στροφές but/yet/however ≥1,4/λεπτό στόχος
  (Fern παρατηρημένο 0,5–1,9/λεπτό· round 2 πέτυχε 3,44/min — μην το κάνεις θόρυβο).
- Αριθμοί/μεγέθη ~2 tokens/λεπτό (Fern 2,1, εύρος 1,7–3,4). Αριθμητικές
  προτάσεις ≤32%, run ≤6. Ψηφία/σύμβολα στην αφήγηση error· η φωνή διαβάζει λέξεις.
- Δομή κύκλων long: hook-σκηνή → προέλευση → πρώτες επιτυχίες → μεγαλύτερος
  στόχος → αντίδραση συστήματος → κατάρρευση/συνέπειες → legacy/ανοιχτό ερώτημα.
  Κάθε κύκλος κλείνει payoff και ανοίγει μεγαλύτερο loop.
- **Loops ως σύστημα:** `loops:[{open,close,kind}]` + rehooks ανά κεφάλαιο με
  line ids. Κάθε κεφάλαιο ανοίγει κάτι που κλείνει αργότερα· κανένα loop ανοιχτό
  χωρίς re-hook· payoffs μοιρασμένα. Κύριο question ≤30s, guess πρώτο 20%,
  reversal 25–70% μετά guess με turn word ίδια γραμμή, κύριο payoff μετά 80%.
  Ένα ζεύγος question/payoff μόνο του είναι αποτυχία σχεδιασμού (Fern §4).
- Κάθε γραμμή sourced σε verified claim ή δηλωμένη framing. Sensitive term ⇒
  claim υποχρεωτικά. ≥2 named people/institutions με γραμμή που τους ονομάζει.
  Novelty + stakes ανά beat· beat χωρίς κανένα είναι warn που απαντιέται, όχι αγνοείται.
  (Round 2 stakes warning beat-15 έμεινε ανοιχτό — τέτοια warnings δεν θάβονται.)
- Ενεστώτας σκηνές, παρελθόν πλαίσιο. Δεύτερο πρόσωπο σχεδόν ποτέ.
  Πρώτο πληθυντικό μόνο όταν είμαστε πρωταγωνιστές.
- Research πριν script: link ανά γεγονός (Keyframes voice-first pipeline §3).
  Πέντε εναλλακτικά hooks στο short πριν επιλεγεί ένα· στο long τουλάχιστον τρία.

### Φωνή και timings — η καρδιά

- Default Kokoro-82M Apache-2.0 τοπικά, exact marks primary.
  Faster-whisper word timestamps ανεξάρτητος έλεγχος. Estimate timing
  (p90 σφάλμα 0,28s) δεν φτάνει για word-sync — απαγορεύεται ως βάση event.
- Round 2 απόδειξη: 34/34 γραμμές ASR, καμία interpolated, word timing error
  median 0,213s / p90 0,457s — γι' αυτό exact marks, όχι estimate.
- Παύσεις σύνθεσης ως τιμές εκκίνησης για ακρόαση: 120–250ms εντός πρότασης,
  350–600ms beat change, 700–1000ms πριν reveal. Voice chain HPF 70–80Hz,
  ήπιο compression, de-ess, limiter πριν mix.
- ASR intelligibility gate με threshold και per-line report. Φωνή που δεν
  καταλαβαίνεται ακυρώνει όλα τα υπόλοιπα.
- Caption drift median <150ms. Timing αρχείο ανά επεισόδιο στο archive με line ids.
- Ambiguous word reference (`word:X` που εμφανίζεται πολλές φορές) = warning,
  ποτέ guessed. Χρησιμοποίησε `word:X@uNNN` / `#n` / `:end` (Phase A).
  Missing = None, ποτέ εφευρεμένο timing.

---

## 7. Storyboard, moves, άγκυρα, κάμερα

### Events δηλωμένα σε λέξεις

Κάθε event στο storyboard δηλώνει: `at_word`, είδος (reveal/transform/label/
count-up/camera/cut), preset, hold + hold_reason αν κρατάει.
Event χωρίς λέξη δεν μπαίνει render.

**Word-lock gate (master, όχι storyboard):**
median απόσταση event-to-word <100ms, ≥90% εντός 0,3s, warn στο 80%.
Keyframes 80ms/96%· REA 80ms/96,95%· Phase A/B δικό μας 97,0ms median,
88,06% εντός 0,3s — κοντά, όχι ακόμη στόχος. Προσοχή ερμηνείας: στα ~165 wpm
υπάρχει έναρξη λέξης κάθε ~0,36s, άρα «εντός 0,3s» μόνο του είναι αδύναμη
απόδειξη· median + declared audit (ambiguous/missing = 0) είναι τα διακριτικά.

### Moves presets — προ-αποφασισμένα, όχι μαντεψιά ανά beat

Η φθηνή αίσθηση έρχεται όταν ο agent μαντεύει χίλια πράγματα (Keyframes §3).
Άρα μία βιβλιοθήκη, αριθμοί στο config, κανένα ad-hoc easing ανά beat:

| Preset | Αριθμοί | Πηγή |
|---|---|---|
| Entry | 350–500ms ease-out bezier(0.16,1,0.3,1), χωρίς overshoot default | Keyframes easing ~0,6s entry, proxy median 0,43s· Phase B |
| Exit | μισός χρόνος entry (~175–250ms) | Keyframes exit ~0,2s |
| Stagger | 0,09s ανά στοιχείο | Phase B |
| Anticipation | 80–120ms | Phase B |
| Follow-through | overshoot 3–6% μόνο επιλεκτικά | Phase B |
| Hold | συνεχές push-in· επιφάνεια διπλασιάζεται σε ~3s στο παράδειγμα | Keyframes §3 |
| Anchor pan/zoom | 0,1–0,3s αλλαγή εστίασης αντί κοπής | Keyframes §3 |
| Count-up | 0,5–0,8s ease-out πάνω στη λέξη αριθμού, τελική τιμή κρατιέται | Phase B 0,7s· POC |

Easing width στόχος median ~0,375s (REA). Νέο preset μόνο με μέτρηση + test.

### Άγκυρα και μεταμόρφωση έναντι κοπής

- Short: μία άγκυρα μένει, στρώματα ανοίγουν/exploded/hidden layer αλλάζει.
  Σκηνή 40–92s χωρίς κοπή είναι κανονικό (Keyframes).
- Long: άγκυρα-μεταμόρφωση σε document/server/scale beats όπου το αντικείμενο
  ήδη υπάρχει· κοπή για αλλαγή κόσμου. Phase A/B: 182→142 shots, 40 transforms,
  cuts/min 23,66→18,49 εντός ορίου 8–20 χωρίς χαλάρωση ceiling.
  Δηλαδή περισσότερες κοπές δεν ήταν ποτέ η απάντηση (Keyframes §5).
- Beat δεν είναι shot. Beat 20–29s χωρίς δηλωμένα shots/events είναι αποτυχία,
  όχι «travel». Montage κοπές άνισες 1,2–2,6s· uniform cut length = slop tell.
- Κάμερα σχεδόν ποτέ στατική: μόνο 8–25% δειγμάτων σχεδόν ακίνητα (Fern §6).
  Push-in/pan/orbit ακόμη και σε χάρτες, έγγραφα, boards.
  Όρια: drift 0,6°/s cap 4°/s, push/pull 2%/s cap 15%, pan ≤1 frame width/7s,
  shot <2,5s locked, close-up γωνία προηγούμενου ±5°. Handheld seed μόνο
  ρεπορταζιακά, ποτέ χάρτες/διαγράμματα.
- Μεταβάσεις hard cuts σε όριο πρότασης ή 2 frames πριν λέξη-κλειδί.
  Μαλακή μόνο zoom σε χάρτη/μοντέλο/έγγραφο, match σε οθόνη/φωτογραφία.
  Fade μόνο πριν τίτλο κεφαλαίου/credits.
- Ομιλητής στο κάδρο 0,5s πριν μιλήσει· πρώτο shot νέου τόπου ≥4s·
  ≤4 συνεχόμενα shots <2,5s εκτός montage· narrator bust ίδια πλευρά.
- Framing variance ≥4 framings/σκηνή, όχι 3 ίδια framing+palette στη σειρά.
  Ίδιο template άλλες παράμετροι χωρίς δήλωση = slop.
- Longest hold: δηλωμένο held explanatory shot ≥20s επιτρέπεται και ζητείται
  όπου χτίζεται κλίμακα/μιλάει άνθρωπος· ceiling 24s με γραπτή αιτιολόγηση
  (Phase A/B: 21s held pages είναι design). Αδήλωτο μακρύ shot = defect.
  Τουλάχιστον 12% shots <1,5s στο long detector έλεγχο (round 2: 25,3%).

---

## 8. Οπτική γλώσσα

- Σκοτεινή ουδέτερη δική μας βάση, ένα χρώμα-υπογραφή ανά ιστορία, ≤3 χρώματα/shot,
  accent ποτέ μεγαλύτερο εμβαδόν. Κορεσμός χαμηλός–μέτριος (Fern 0,18–0,41·
  Keyframes 0,08–0,20) εκτός accent.
- **Hidden-layer σημασιολογία:** canonical accent `#d9822b` σημαίνει πάντα το
  αόρατο/κρίσιμο στρώμα, συνέπεια σε όλο το επεισόδιο (Phase B: document
  highlight, server drawer, scale fill· warm `#e0a458` μόνο practical light).
  Χρώμα χωρίς σημασία = διακόσμηση = σβήνεται.
- Μία πηγή palette, παραγόμενες OKLCH/linear/hex. Drift = error.
  Episode look μόνο δηλωμένο accent swap. AgX bundled OCIO pinned Blender.
- Τρία στρώματα βάθους: foreground silhouette χαμηλό contrast, midground focal,
  background dressing χαμηλός κορεσμός. Ένα επίπεδο = slide.
  Focal hierarchy έλεγχος grayscale + 320px: αν δεν φαίνεται τι κοιτάμε, ξαναστήνεται.
  Set dressing Geometry Nodes seed δηλωμένο, exclusion zone γύρω focal,
  ίδιο seed/density draft και full.
- Ένα key light/shot από camera axis, practical lights στη σκηνή, rim διαχωρισμός,
  matte, 2–3 tone steps. Grade δύο στάδια μόνο: film_finish render + ένα shared
  look_pass assemble. Δεύτερο grade/per-shot grain απαγορεύεται.
- Τυπογραφία μία πηγή, μία οικογένεια Inter/Archivo OFL, μία κλίμακα:
  display ~0,20 frame height, label ≥0,06 mobile floor, number 0,10.
  Κανένα module literal font/χρώμα εκτός συστήματος.
- Labels 1–4 λέξεις: όνομα, ημερομηνία/τόπος, ποσό, χώρα. Μικρά stamps συχνά,
  μεγάλα text pieces σπάνια: σύνολο labels+HUD+counters ≤2,0/λεπτό 3D χρόνου,
  ≤4/beat, ≤32 χαρακτήρες. Στόχος αναγνώσιμο άγκυρο ~25–35% frames
  (Fern ~31% frames με text, εύρος 11–56%). Label πάνω στη λέξη που το ονομάζει,
  fade ~0,5s, pinned anchor leader line + plate, ποτέ κομμένο από edge.
  Counter/hero αριθμός είναι hero element, όχι μικρό στο πάτωμα (Phase A/B αδυναμία).
- Μεγάλη τυπογραφία μόνο τίτλοι κεφαλαίων/ερωτήσεις. Chapter/title card
  first-class shot kind με word timing και safe area χωρίς σύγκρουση captions.
- **Empty frame:** κανένα focal ≥~4% κάδρου ή αναγνώσιμο σε κινητό ΚΑΙ κανένα
  label/document/map/cast με νέα πληροφορία ΚΑΙ motion κάτω static threshold
  ΚΑΙ κανένα δηλωμένο hold. Warn-first, mid-still OpenCV + μάτι contact sheet.
  Διόρθωση με dressing/reframing/anchor/cast/cut, ποτέ διακόσμηση χωρίς πληροφορία.
  Round 2 sparse detail <2%: 4,6% samples, detail median 9,16% — βάση σύγκρισης.

### Μείγμα μέσων, cast, χάρτες, έγγραφα

Μείγμα ακολουθεί θέμα, όχι ποσοστά-φόρμουλα. Fern εύρη: 3D 14–56%, χάρτες/
διαγράμματα 6–42%, έγγραφα/οθόνες 3–47%, archive/stock 11–36%, interview 0–28%.

- Cast απόφαση δηλωμένη ανά επεισόδιο: guide / άνθρωποι / faceless με focal objects.
  Ποτέ 0 cast από default (παλιό draft 0/19 beats· round 2 20/20 cast+environment).
  Δικοί μας stylized Rigify χαρακτήρες ταυτότητα.
- Geographic map Natural Earth public domain default: coastlines, borders,
  ≥1 place label, scale cue, βορράς πάνω, zoom χώρα→πόλη μία κίνηση,
  route accent στον χρόνο αφήγησης. Blosm μόνο city-scale με OSM ODbL attribution.
  Schematic μόνο με ορατό SCHEMATIC tag. Αμφισβητούμενα σύνορα: πηγή+ημερομηνία archive.
- Document viewer primitive: ολόκληρο έγγραφο, highlight sweep στη φράση πάνω
  στη λέξη, προέλευση ορατή, redaction/stamp δηλωμένα. Όχι phrase views που κόβουν κείμενο.
- Σημείωση ανθρώπινης παραγωγής νωρίς, διακριτικά, δική μας διατύπωση.

---

## 9. Archive, sourcing, licence

- Evidence archive μόνο κάτω από γραμμή που το ονομάζει συγκεκριμένα.
  Place-establishing μόνο author hint + συγκεκριμένος τόπος + ορατό date label
  + editorial note. Κανένα share για γέμισμα, κανένα clip για αποφυγή χτισίματος shot.
- Archive σχεδόν ακατέργαστο: αντίθεση καθαρού 3D / βρώμικου αρχείου = ανακατασκευή
  έναντι τεκμηρίου. Source card 3s κάτω αριστερά όπου απαιτείται, fair-use
  quotation ≤12s attribution window 8s, source concentration ≤35%, archive shot
  >6s warn, cut loudness delta ≤3 LU.
- Κάθε claim verified, κάθε γραμμή sourced/framing, κάθε asset licence ledger:
  πηγή, licence, ημερομηνία, attribution, αρχείο απόδειξης. Χωρίς ledger δεν δημοσιεύεται.
- Δημόσια περιγραφή τεκμηρίωση: premise 2–3 προτάσεις, sources doc/σελίδα
  (Fern 27/28), corrections timestamp, music/SFX credits ανά πηγή, credits ομάδας.
  Όχι tag spam (Fern tags 2/28). OSM attribution όπου Blosm.
- Διόρθωση λάθους δημόσια με timestamp μόλις επιβεβαιωθεί. Εμπιστοσύνη είναι σύστημα.

---

## 10. Ήχος — sound-first

Ήχος αποφασισμένος πριν υπάρξει frame (Keyframes §3). Cue sheet πριν render,
όχι μετά.

- Master −14 LUFS, TP ≤−1,0 dBTP, AAC 384k stereo ≥48kHz, loudnorm δύο
  περασμάτων linear, μέτρηση ebur128/pyloudnorm. Short εύρος στόχος ±0,5 LU
  (Keyframes εύρος μόλις 0,25 LU σε 15 βίντεο — template, όχι τύχη).
- Συνεχές χαλί, αλλαγή κατάστασης ανά πράξη/κεφάλαιο: theme/intensity/drop.
  Ένα bed όλη ταινία = αποτυχία. Λειτουργία 0,6–1,6 καταστάσεις/λεπτό,
  δική μας synthesised/CC0, licence ledger.
- Μουσική ~−9 dB κάτω φωνή LUFS απόσταση, ducking lift ~+5 dB παύσεις,
  threshold 0,03, ratio 2,5, attack 40ms, release 300ms ή sidechain ισοδύναμο.
  Music floor lift ≥2,0 dB αλλιώς bed missing.
- Cue sheet ανά beat/event: `at_word` + `at_seconds` film clock, είδος, ένταση,
  πηγή/fallback. Diegetic σε κάθε δράση, whoosh/impact τίτλοι/χάρτες,
  room tone/σκηνή, riser/boom reversal. Effects 14–24 LU κάτω φωνή.
  Κάθε cue επαληθεύεται audible σωστή στιγμή/ένταση στο master.
  Max cue gap δηλωμένο· Phase A/B warning gap 45s δεν αγνοείται.
  Audio onsets πυκνά στο short (~1,8/s, REA) αλλά κάτω από φωνή, ποτέ ανταγωνισμός.
- Σιωπή σπάνια, δηλωμένη, 0,7–1,0s πριν reveal. Σιωπές >0,7s μετριούνται.
- Sponsor μόνο μετά hook+αξία, συνήθως >3 λεπτά (Fern 3:20–8:57), 45–75s,
  μέσα στον κόσμο βίντεο όπου γίνεται, ορατή σήμανση. Ευαίσθητο/meta: τέλος ή καθόλου.

---

## 11. Workflow βήμα-βήμα

Κάθε βήμα έχει έξοδο-αρχείο και gate. Βήμα χωρίς αρχείο δεν έγινε.

1. **Θέμα + research.** Link ανά γεγονός, verified claims. Έξοδος: claims/sources.
   Gate: θέμα σηκώνει packaging υπόσχεση με πηγές; αλλιώς σταματάει εδώ.
2. **Packaging.** Τίτλοι, thumbnail concept/frame 0, promise line.
   Gate: promise ≤30s εφικτό, thumbnail 320px αναγνώσιμο.
3. **Script προτάσεις + loops.** Hooks εναλλακτικά, κύκλοι, loops/rehooks δηλωμένα.
   Gate: wpm εκτίμηση, πρόταση, ερωτήσεις, turns, novelty/stakes, sourcing.
4. **Φωνή.** Σύνθεση, exact word timings, ASR έλεγχος.
   Gate: WER threshold, caption drift <150ms, καμία interpolated γραμμή χωρίς δήλωση.
5. **Storyboard events σε λέξεις.** Κάθε πρόταση γεγονός, preset, άγκυρα/κοπή,
   cast/environment απόφαση, labels, cue sheet ήχου.
   Gate: sentence-image coverage + reveal-bearing αναφορά, ambiguous/missing=0,
   hook density, ρυθμός known-cut, framing variance.
6. **Reference stills + έγκριση look.** Hook frames, thumbnail κινητό, grayscale focal.
   Χωρίς έγκριση stills δεν γίνεται full render. Draft ~0,31s/frame, full ~1,8s/frame
   (Fern §13: draft επεισόδιο ~73′, full ~421′ σε RX 580) — κόστος δηλώνεται πριν.
7. **Draft render + assemble + mix.** Ένα finishing pass, loudnorm δύο περασμάτων.
8. **QC αριθμοί + μάτια** (§12). REA clean-room batch σε κάθε draft πριν δημοσίευση.
9. **Διόρθωση ή δημοσίευση.** Απορριφθείσα διόρθωση → rejected-fixes αρχείο με λόγο,
   ώστε να μην επαναλαμβάνεται. Αλλαγή look χωρίς ζεύγος πριν/μετά stills δεν εγκρίνεται.
10. **Publish + retention μάθηση.** Περιγραφή/sources/corrections, Test & Compare,
    retention drops αντιστοιχισμένα σε beats/προτάσεις για επόμενο script.
    Intro 30s, average percentage viewed — δικά μας δεδομένα, όχι scores τρίτων.

Subagent παίρνει αυτό το skill ολόκληρο + recorded mistakes/decisions + config
επεισοδίου. Δεν κληρονομεί συνομιλία· μην υποθέτεις ότι ξέρει.

---

## 12. QC gates

QC περνά μόνο αριθμοί **και** μάτια. Ένα από τα δύο μόνο του είναι ανεπαρκές.

### Αριθμητικά (warn-first, promote μόνο με measured distribution)

- **Packaging/script:** τίτλος, promise ≤30s, stakes ≤20s, λέξεις/30s, πρόταση,
  κεφάλαια ≥3 των 45–240s (long), turns, questions, numeric, loops/rehooks,
  novelty/stakes, sourcing.
- **Word-lock/still/sentence-image:** median <100ms, ≥90% εντός 0,3s (warn 80%),
  declared ambiguous/missing 0, αδήλωτο still >2s = 0, coverage + reveal-bearing.
  Μέθοδος pixels Phase A: decode 10fps 320×180 grey, 5×5 block-average 64×36
  ώστε grain να μη διαβάζεται motion· lag-1 peaks events, lag-5 stillness.
- **Ρυθμός:** primary known cutlist ανά beat/κεφάλαιο — διάμεσο shot, CoV
  (round 2 CoV 0,66→0,64), short share, longest δηλωμένο hold, visual change rate.
  Detector μόνο sync offset ≤0,1s και recall ≥70%, ποτέ πηγή αλήθειας.
  Cuts/min long εντός 8–20 ceiling· hook ≥18 shots/1ο λεπτό στόχος.
- **Εικόνα:** motion/shot, static hold, hook motion 10s, empty shot, framing/
  label off-screen, accent share, black/white clipping, κορεσμός, συνέχεια
  χρώματος εκτός archive boundaries, OCR readback, contrast, safe area.
- **Ήχος:** LUFS/TP/LRA, music floor, silence gaps, cue audibility/gap,
  ASR WER per-line, caption drift.
- **Archive/licence:** ledger πλήρες, mix screen seconds, shared finish ακριβώς contract.
- **REA batch short:** word-sync ≥90%/median ≤100ms, events ≥15/min, max still <2s,
  LUFS −14±0,5, hook ≥2 events/6s.

Σύγκρουση ορίων δεν λύνεται χαλαρώνοντας σιωπηλά. Round 2 fern QC 23,66 cuts/min
εκτός 8–20 ενώ detector QC ζητούσε longest ≥20s — λύθηκε με transforms και
γραπτή αιτιολόγηση ceiling 24s, όχι με διαγραφή gate. Κάθε αλλαγή ορίου γράφει
λόγο + μέτρηση στο config.

### Οπτικό gate

- Contact sheet όλου, hook sheet 0–115s ανά 5s (long) / 1fps storyboard (short),
  mid-still κάθε beat/shot, thumbnail/frame 0 σε 320px.
- Κάθε γωνία: label κομμένο, κείμενο σε πρόσωπο, subject μικρό, άδειο κάδρο,
  πολύ σκοτεινό, geometry, αναχρονισμός, uncanny, χρώμα σύγκρουση, caption σύγκρουση.
- Πρώτο κάδρο + πρώτα 30s δείχνουν υπόσχεση packaging; αλλιώς ξανακάνε hook/packaging.
- Ερώτηση εταιρείας: θα περνούσε ως δουλειά μεγάλης εταιρείας είδους ή φαίνεται
  παλιό/παιδικό/generic/AI slop; slop ξανακάνεται πριν δειχθεί, με λόγο ανά αλλαγή.
- Επαλήθευση πραγματικού master: διάρκεια, streams, captions, loudness, πρώτο/
  τελευταίο frame, αρχείο που δείχνεις = αρχείο που μέτρησες, digest όπου υπάρχει.
  Builder skip παγίδα: ύπαρξη mp4 δεν σημαίνει νέο render (round 2 υβριδικό master
  απορρίφθηκε) — έλεγξε timestamps/digests beats πριν assemble.
- Ειλικρινής αδυναμία δηλώνεται: round 2/Phase A/B low-poly cast, hook pages αραιές,
  counter μικρός. «Επαγγελματικό draft, όχι ακόμη φωτογραφική πυκνότητα» είναι
  αποδεκτή αναφορά· «έτοιμο» χωρίς αυτό δεν είναι.

### Αναφορά επεισοδίου

Packaging/promise, διάρκεια, λέξεις/wpm, λέξεις 30s, known cuts/min + διάμεσο
shot, events/min, word-lock median/%, still max, labels/λεπτό, cast/archive %,
LUFS/TP/LRA, μουσικές καταστάσεις, QC errors/warnings με ονόματα, τι κοιτάχτηκε
οπτικά σε ποια μεγέθη, ledger κατάσταση, done/remaining ακριβείς αλλαγές.
Ό,τι δεν μετρήθηκε γράφεται «δεν μετρήθηκε», ποτέ «πέρασε».

---

## 13. Έσοδα — ρεαλιστικά, χωρίς υποσχέσεις

Κανένας αριθμός εισοδήματος εδώ δεν υπόσχεται τίποτα. Views τρίτων δεν είναι
πρόβλεψη δικών μας εσόδων: Keyframes hits 18,5 εκατ. αλλά και reel 244 views,
median ~69.913 (Keyframes §1)· Fern πάτωμα >1 εκατ./βίντεο χτίστηκε σε 152 βίντεο.

Τι δείχνουν τα δεδομένα για μοντέλο, όχι για ποσό:

- Keyframes δεν ζει από views μόνο· πουλάει packs 39–249$ σε creators, viral
  reels ως διαφήμιση (REA). Δωρεάν απόδειξη ικανότητας → προϊόν.
- Fern έσοδο κλίμακας έρχεται με εβδομαδιαίο ρυθμό (διάμεσο διάστημα 7 ημέρες,
  ~4/μήνα 2026), sponsor μετά αξία, βιβλιοθήκη — αργό, κύρος πρώτα.

Ρεαλιστικές οδοί, σειρά ταχύτητας (REA):

1. **Shorts/Reels τεχνολογίας ίδια συνταγή** για κοινό, μετά affiliate/sponsor.
   Χρειάζεται όγκος+συνέπεια· έσοδα όχι εγγυημένα, όχι άμεσα.
   Πρώτα 5 θέματα αντίφασης, παραγωγή σε σειρά, μέτρηση πριν δημοσίευση.
2. **Προϊόν creators** (templates/presets/pack δικό μας) μόνο μετά 5–10
   δημοσιευμένα δείγματα που αποδεικνύουν αποτέλεσμα. Χωρίς δείγματα, δεν πουλάμε υπόσχεση.
3. **Υπηρεσία επιχειρήσεις** (product demo): γρηγορότερο χρήμα αν βρεθεί πελάτης,
   αλλά θέλει πώληση. Τιμές pack ανταγωνισμού 39–59$ δεν είναι τιμή υπηρεσίας.
4. **Long-form Storyloom:** αργό, βιβλιοθήκη/κύρος/sponsor αργότερα, όχι άμεσο εισόδημα.

Ελέγχουμε ρυθμό παραγωγής, hook, word-lock — αυτά μετριούνται πριν δημοσίευση.
Δεν ελέγχουμε αλγόριθμο. Κάθε πρόταση εσόδων δηλώνει κόστος: agent χρόνος
(Keyframes αυτο-αναφορά ~2h25′ agent για 55s βίντεο, ~8% εβδομαδιαίου ορίου
plan 200$), render ώρες, licence, και ότι paid εργαλείο θέλει έγκριση.
Checklist δημοσίευσης/εσόδων: `~/workspace/storyloom-remake-publish-checklist.md`.

---

## 14. Εργαλεία

Adopt free-first: Blender 4.5.15 LTS Eevee/Geometry Nodes/Compositor ένα pass·
Natural Earth, Blosm base city μόνο, BlenderGIS backup· δικά μας camera rigs·
Rigify stylized cast, MPFB secondary, Mixamo animations μόνο· Sonniss GDC SFX
ledger/αρχείο, Freesound CC0/CC-BY μόνο· ffmpeg loudnorm/sidechain/ebur128·
pyloudnorm MIT· Kokoro-82M Apache-2.0· faster-whisper MIT· OpenCV/Pillow QC·
PySceneDetect BSD μόνο QC· Inter/Archivo OFL· YouTube Test & Compare·
δικό μας `storyloom-rea` clean-room.

Timeboxed δοκιμή με stills: Manim μαθηματικά diagrams, WhisperX ξεχωριστό venv,
OIDN Cycles/archive, Real-ESRGAN διάσωση archive still με δήλωση.

Skip/έγκριση: Remotion ως δεύτερο stack, Keyframes pack, ElevenLabs/μουσικές
βιβλιοθήκες paid, F5/XTTS, Chatterbox βάση, paid Blender addons, Google 3D Tiles,
vidIQ/TubeBuddy scores, Canva/Photoshop thumbnails, paid upscalers,
rembg default CC BY-NC model, custom OCIO/ACES πριν απόφαση Blender.

Licence/τιμές αλλάζουν· επανέλεγξε επίσημη σελίδα ημέρα εμπορικής χρήσης.
Αυτό δεν είναι νομική συμβουλή· προστασία είναι ledger ανά επεισόδιο.

---

## 15. Quality bar πυρήνα (19/12/2026, υπερισχύει)

Το κενό Keyframes κλείνει στον πυρήνα, όχι ανά επεισόδιο: `storyloom/finish.py`
(ScaledDraw, soft shadows, blurred foreground parallax, gradient/plaster/dust,
ένα shared grade/vignette/grain pass) χρησιμοποιείται από κάθε short και long
renderer (`wifi.py`, `render.py`, μελλοντικά templates). Config `quality`
block· QC κόβει FAIL: draft/upscale canvas, χωρίς soft caption stream, mono ή
<48kHz, αδήλωτο still >2s, loudness/TP εκτός. WARN με όνομα: hook events
6s/12s, dark range, black/white clipping, saturation. Packaging: promise
δηλωμένο υποχρεωτικά, 3 thumbnail variants. Sound: hit σε κάθε event
(whoosh+hit+thump), act music states ≥3, room tone. Άγκυρα με εσωτερική
ανατομία που ανοίγει, set dressing πλούσιο, micro-animations συνεχώς,
ανθρώπινη κλίμακα με χέρια/παπούτσια/rim/breathing, label hierarchy,
thumbnail καθαρό σε 320px+grayscale. Regression `test_quality_core.py`.
Επεισόδιο που παρακάμπτει τον πυρήνα δηλώνει γιατί· αλλιώς κόβεται.
Υπόλοιπο gap ειλικρινά: 2.5D Pillow πυκνότητα, όχι φωτογραφικό 3D· Blender
long path αποδεικνύει ίδια gates σε stills πριν full render.

---

## 15. Density system — whole-project upgrade (19/12/2026)

Τα 4 shorts GPS/radar/webcam/QR είναι απόδειξη συστήματος, όχι one-offs.
Κάθε μελλοντικό short ΚΑΙ long κληρονομεί αυτόματα το ίδιο max-density
contract· το QC κόβει κατώτερο. Ποιότητα πάνω από ταχύτητα, κανένα κενό
απλοποιημένο.

- **Gate:** `storyloom/density.py` στο repo (`CONTRACT` thresholds μία πηγή,
  mode short/long = config, ίδιος πυρήνας). Διαβάζει declared storyboard
  vocabulary (anchor/overlays/cue/label/hero ανά γραμμή) + measured master.
  Αμέτρητο = FAIL. Regression: `python/test_density_gate.py` (dense
  short/long PASS· flat FAIL· unmeasured FAIL· still/word-lock/loudness FAIL).
- **Engine:** `work/shorts-next4/engine.py` — υλικά/υφές (μέταλλο, ύφασμα,
  χαρτί, ξύλο, σκυρόδεμα, πλαστικό, PCB, λάδι, γυαλί), 3 στρώματα βάθους
  με parallax κάμερα, key/rim/practical φως, contact shadows, floor
  reflection, set dressing ανά θέμα, εσωτερική ανατομία άγκυρας
  (exploded/opening μέρη), συνεχή micro-animations, typography hierarchy
  (captions λέξη-λέξη, pinned labels, count-up hero), ανθρώπινη κλίμακα
  (χέρι/φιγούρα), ένα shared grade/grain/vignette finish.
- **Pipeline:** `work/shorts-next4/make.py` + `episodes.py` data contract
  (script/trigger/label/hero/anchor/overlays/cue + claims/sources/caveats).
  Νέο επεισόδιο = νέα data entry, ίδια μηχανή. Kokoro exact marks,
  sound hit σε κάθε event πάνω στη trigger λέξη, ducking, loudnorm 2-pass,
  QC + density gate, contact sheet, 3 thumbnails, REA transcript, publish
  pack με licence ledger.
- **Τα 9 κενά ως gates:** υλικά ≥5 anchor kinds· βάθος/φως/σκιά/reflection
  + dark-base μετρημένο· set dressing ≥10 στοιχεία· ανατομία ≥20% γραμμών·
  micro-animation max still ≤2,0s μετρημένο· typography labels ≥80% +
  ≥2 hero· sound hit 1/event· ανθρώπινη κλίμακα ≥15%· shared finish.
  Συν events/min (≥15 short, ≥10 long), word-lock, −14 LUFS ±0,5,
  TP ≤−1,0, packaging (τίτλος ≤9 λέξεις, thumbnail ≤3, πηγές).
- **Long inheritance:** ίδιο `density.audit(mode="long")`, ίδια primitives
  και vocabulary· Blender beats δηλώνουν το ίδιο vocabulary ώστε το gate
  να ισχύει αμετάβλητο. Flat long αποτυγχάνει όπως flat short.
- **Acceptance:** οπτικό (contact sheet, hook stills, thumbnail 320px) +
  μετρημένο (qc-en.json + density gaps PASS + REA) ανά κενό. Τίποτα δεν
  βαφτίζεται done με failed/αμέτρητο κενό. Τεκμηρίωση: `docs/DENSITY-SYSTEM.md`.

---

## 16. Gaps closure gates (19/12/2026, υπερισχύει)

Τέσσερα gaps έκλεισαν στον πυρήνα, όχι ανά επεισόδιο. Τεκμηρίωση:
`docs/GAPS-GATES.md` στο repo· thresholds `storyloom/config.json` → `gates`.

- **Final profile:** final = QC + density + narration + ASR + 3D +
  captions==script ΟΛΑ PASS στο τελικό master. Narration/ASR WARN
  μπλοκάρει final (όχι μόνο FAIL). Κανένα «ολοκληρώθηκε με gaps».
- **Blender 3D anchors:** `workflow/blender_anchors.py`, 5 procedural
  anchors (router/gps/radar/webcam/qr), Eevee 32spp+RT. Hybrid render:
  90-frame anchor sequence ανά anchor, time-warp σε word timings
  (explode σε trigger words, micro ping-pong), captions/labels/hero/
  finish ανά frame (`work/shorts-v2/make_v2.py`). Full sequence
  90–150min/βίντεο μετρημένο· hybrid ίδιο anchor visual. Long renders
  μόνο Scheduled Task. Storyboard: `anchor3d` + `anchor_state` ανά beat.
  3D gate (`storyloom/three_d_gate.py`) κόβει 2.5D-only σε final.
- **Narration speed:** ≥211 wpm στόχος, FAIL <205 ή <100 λέξεις/30s ή
  <21 λέξεις/6s (`storyloom/narration_speed.py`). Kokoro speed response
  απότομη/σκαλοπατητή πάνω από 1.335 — synth→measure→adjust, per-line
  overrides, ποτέ γραμμικός υπολογισμός. Pitch έλεγχος (όχι chipmunk).
- **ASR gate:** faster-whisper base.en, WER ≤8% PASS, 8–12 WARN,
  >12 FAIL (`storyloom/asr_gate.py`), υποχρεωτικό πριν publish pack.
  Respellings ονομάτων μόνο στο TTS input, ίδιο token count
  (`storyloom/pronunciation.py`)· captions σωστή ορθογραφία. Επαναμέτρηση
  μετά από κάθε re-voice· voice-only WER ~1–2 μονάδες καλύτερο από mix.
- **Captions:** `storyloom/captions.py` — split σε consecutive cues,
  ποτέ truncation· caption tokens == script tokens test υποχρεωτικό.
- **Git:** repo επισκευασμένο (fsck exit 0, bundle verified)·
  ΑΠΑΓΟΡΕΥΕΤΑΙ `git gc`/`repack -a -d` χωρίς fsck αμέσως μετά
  (32-bit pack offset overflow με 5,1GB blob). Κανονικά commits ασφαλή.
