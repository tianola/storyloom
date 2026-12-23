# Storyloom v4 — Motivation Audit: Wi-Fi v3 ΜΟΝΟ (19/12/2026)

Αρχείο: `storyloom-short-wifi-sensing-v3-FULL-1080x1920.mp4` — 73,04s, 1080×1920, 30fps,
28 shots, 25 γραμμές αφήγησης, 237 λέξεις. Καμία αλλαγή σε βίντεο/κώδικα, κανένα rollout,
καμία δημοσίευση. Αυτό είναι audit αιτιολόγησης, όχι νέο render.

## Ετυμηγορία σε μία παράγραφο

Ο Θανάσης έχει δίκιο και αποδεικνύεται από τον ίδιο τον κώδικα παραγωγής, όχι από γνώμη:
στο `work\shorts-v3\make_v3.py` (`plan_shots`, γραμμές 261–297) η κάμερα, το zoom και το
focal point κάθε shot επιλέγονται από σταθερούς κύκλους με `i % len(...)` — δηλαδή από τον
αριθμό σειράς του shot, όχι από τη λέξη, το αντικείμενο ή τη φυσική του μηχανισμού. Το αν
ένα shot δείχνει router (anchor) ή signal scene αποφασίζεται από την ισοτιμία
`want_signal = (i % 2 == 1)`. Τα zoom-through transitions μπαίνουν αριθμητικά για να πέσουν
τα hard cuts κάτω από το gate των 19/min. Πέντε SFX `ui_tick` μπαίνουν επειδή το κενό
μεταξύ cues ξεπερνά τα 3,8s. Οι αλλαγές music bed μπαίνουν σε κλάσματα γραμμών
(0, 1/5, 2/5, 3/5, 4/5, n−2, n−1). Το v3 έλυσε το πρόβλημα του v2 («πυκνότητα χωρίς
κλίμακα») αντικαθιστώντας το με το αντίστροφο: **κλίμακα και κίνηση χωρίς αιτία**. Κάθε
shot κινείται, αλλά σχεδόν καμία κίνηση δεν θα άλλαζε αν άλλαζε η πρόταση.

## Μέθοδος και όρια ειλικρίνειας

- Πηγές: storyboard.json + qc-manifest-v3.json + mix-report.json + transcript.json από
  `F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v3\` (μέσω SSH, read-only),
  `make_v3.py` (1250 γραμμές, διαβάστηκαν οι κρίσιμες ενότητες), publish pack,
  REA diff 19/12, progress file.
- Επαλήθευση στο ίδιο το αρχείο: subtitle track εξήχθη (25 cues, ταυτίζεται με transcript)·
  ffmpeg scene detection στο preview 720×1280 (10fps, threshold 0,18) βρήκε 17 από τις 27
  μεταβάσεις (2,6 / 5,9 / 12,7 / 18,1 / 20,8 / 23,8 / 27,4 / 33,8 / 36,1 / 38,1 / 39,3 /
  42,2 / 47,2 / 52,5 / 59,1 / 65,5 / 69,8s)· οι υπόλοιπες είναι zoom-through blends ή
  αλλαγές με παρόμοια παλέτα και δεν ξεχωρίζουν ως hard scene change — αυτό είναι εύρημα,
  όχι αποτυχία μέτρησης: 10 «cuts» δεν διαβάζονται ως αλλαγή κόσμου.
- Οπτικός έλεγχος: contact sheet με ένα frame από τη μέση κάθε shot (28 frames), ελεγμένο
  οπτικά. Από εκεί προκύπτουν οι παρατηρήσεις «δεν φαίνεται σώμα/σκελετός/τοίχος» κ.λπ.
- Το REA εργαλείο (`~/workspace/storyloom-rea/`) **δεν έτρεξε τοπικά**: λείπει το `cv2`
  στο VM (`ModuleNotFoundError`). Τα REA νούμερα που αναφέρονται (strength median 34,46,
  changed p90 35,48%, camera 24,73%, still 0%) είναι από το qc-manifest/publish pack,
  δηλαδή δηλωμένα από την παραγωγή, όχι επανμετρημένα εδώ.
- SFX: η λίστα cues/timing είναι από το mix-report.json (30 cues). Δεν άκουσα απομονωμένα
  stems· η κρίση αφορά ύπαρξη/αιτία/timing του cue, όχι την ηχοχρωματική του ποιότητα.
  Αν ένα cue είναι στην πράξη ανεπαίσθητο στη μίξη, το verdict του παραμένει για τον
  σχεδιασμό, αλλά η ενόχληση του θεατή θα ήταν μικρότερη.
- Verdict ορισμοί (αυστηροί, όπως ζήτησε ο Θανάσης):
  - **MOTIVATED**: συγκεκριμένη λέξη/γεγονός προκαλεί το event· η μορφή/κατεύθυνσή του
    αντιστοιχεί στη φυσική ή νοηματική αιτία· αποκαλύπτει κάτι νέο ή αλλάζει κατάσταση.
  - **WEAK**: γενική έμφαση/μετάβαση που «ταιριάζει περίπου», αλλά η ίδια κίνηση/ήχος θα
    ταίριαζε σε οποιαδήποτε άλλη πρόταση· δεν αποκαλύπτει τίποτα συγκεκριμένο.
  - **RANDOM-DECORATIVE**: ανατέθηκε από κύκλο/ισοτιμία/αριθμητικό gate/gap-filler, ή
    αντιφάσκει με το περιεχόμενο (π.χ. pull-back τη στιγμή αποκάλυψης σκελετού), ή
    αναφέρεται σε αντικείμενο που δεν φαίνεται.

## Σύνοψη αριθμών

Καταμετρήθηκαν **175 διακριτά events** (κάμερα, πηγή/σκηνή, μετάβαση, label, hero,
trigger punch+border, hook, hairline, SFX, music bed):

| Κατηγορία | Σύνολο | MOTIVATED | WEAK | RANDOM-DECORATIVE |
|---|---|---|---|---|
| Κίνηση κάμερας | 28 | 1 (4%) | 12 (43%) | **15 (54%)** |
| Πηγή/σκηνή shot | 28 | 4 (14%) | 16 (57%) | 8 (29%) |
| Μετάβαση (timing+τύπος) | 27 | 10 (37%) | 13 (48%) | 4 (15%) |
| Labels | 25 | 1 (4%) | 12 (48%) | 12 (48%) |
| Hero αριθμοί | 3 | 2 | 1 | 0 |
| Trigger punch + border flash | 25 | 0 | 5 | **20 (80%)** |
| Hook question | 1 | 0 | 1 | 0 |
| Progress hairline | 1 | 1 | 0 | 0 |
| SFX cues | 30 | 9 (30%) | 12 (40%) | 9 (30%) |
| Music bed states | 7 | 3 | 3 | 1 |
| **Σύνολο** | **175** | **31 (17,7%)** | **75 (42,9%)** | **69 (39,4%)** |

- **Μόνο 17,7% των events είναι πλήρως αιτιολογημένα. 82,3% είναι αδύναμα ή τυχαία.**
- Έλεγχος ευαισθησίας: αν αφαιρεθούν τα micro-events (labels + punch/border, 50 events)
  και μείνουν μόνο τα «μεγάλα» (κάμερα+σκηνή+μετάβαση+SFX+bed = 120), πάλι μόνο
  **22,5% MOTIVATED, 30,8% RANDOM**. Το συμπέρασμα δεν εξαρτάται από τον τρόπο καταμέτρησης.
- Πυκνότητα: 175 events / 73s = **2,4 αποφάσεις κίνησης/ήχου/κειμένου ανά δευτερόλεπτο**,
  μέσο shot 2,6s, κάμερα κινούμενη στο 100% του χρόνου (δηλωμένο), still 0%.
  Στο trigger κάθε γραμμής στοιβάζονται ταυτόχρονα έως 5–6 events: zoom punch, border
  flash, label slide-in, SFX, caption highlight (και hero σε 3 γραμμές). Αυτό είναι το
  «μπούκωμα» που περιέγραψε ο Θανάσης, με αριθμό.
- Τα 4 zoom-through (15,76 / 30,10 / 44,20 / 62,42s) είναι 100% αριθμητικά: μπήκαν για
  να πέσουν τα cuts από 27 σε 23 (cap 19/min). Ειρωνικά, τα δύο σημαντικότερα σημεία
  αλλαγής κόσμου (MIT 30,10s, privacy turn 62,42s) είναι ακριβώς αυτά που θολώνουν
  αντί να κόβουν καθαρά.

## Η ρίζα: πώς παράγονται οι κινήσεις (απόδειξη από κώδικα)

`make_v3.py`, `plan_shots` (γραμμές 261–315), αυτούσια λογική:

```python
zooms   = [1.18, 1.85, 1.42, 2.35, 1.30, 2.0, 1.55, 1.22, 2.2, 1.65]
focals  = [(0.50,0.54), (0.38,0.48), (0.62,0.58), (0.50,0.64),
           (0.34,0.56), (0.66,0.50), (0.50,0.46), (0.42,0.62)]
cameras = ["push_in", "pan_right", "pull_back", "macro_track",
           "pan_left", "push_in", "tilt_down", "orbit", "pull_back", "pan_right"]
want_signal = (i % 2 == 1)          # anchor / signal εναλλάξ, ανεξάρτητα περιεχομένου
zoom   = zooms[i % len(zooms)]      # κύκλος 10
focal  = focals[i % len(focals)]    # κύκλος 8
camera = cameras[i % len(cameras)]  # κύκλος 10
```

Συνέπειες που φαίνονται στο βίντεο:

1. **Η ίδια πρόταση αλλού στο βίντεο θα έπαιρνε άλλη κίνηση**, και διαφορετική πρόταση
   στην ίδια θέση παίρνει την ίδια. Αυτό είναι ο ορισμός του random για τον θεατή, έστω
   κι αν είναι ντετερμινιστικό για τον κώδικα.
2. **Η «semantic» επιλογή σκηνής ισχύει μόνο στα μονά shots** και μόνο με πρώτο keyword
   match: π.χ. «skeleton» (L11) πέφτει σε άρτιο shot → anchor router, ο σκελετός δεν
   εμφανίζεται ποτέ· «24 body regions» (L13) → το δεύτερο μισό παίρνει `wifi_multipath`
   επειδή το «signals» ταιριάζει πριν το «body» στη λίστα keywords· «wellness» (L21)
   δεν έχει keyword → `wifi_field_anatomy` από fallback κύκλο.
3. **Scale δεν είναι απόφαση**: MACRO/CU/MS/WS προκύπτει από το zoom του κύκλου
   (≥2,0 MACRO κ.λπ.). Το «MACRO» στο L03 είναι crop 2,35× πάνω σε αφηρημένες δέσμες —
   δεν δείχνει καμία λεπτομέρεια που να εξηγεί κάτι.
4. **Anchor εσωτερική κίνηση**: ο router «εκρήγνυται»/επανασυναρμολογείται με βάση το
   κλάσμα διάρκειας του επεισοδίου (`base = 6 + 62·smooth(0.04,0.30) − 34·smooth(0.62,0.74)
   + 30·smooth(0.82,0.95)`), όχι με βάση το τι λέγεται. Τα μέρη δεν ονομάζονται ποτέ.
   Αφορά και τα 14 anchor shots: RANDOM-DECORATIVE ως σύστημα.
5. **Signal scenes ping-pong**: `tri = abs((p*1.6) % 2 − 1)` — η ακολουθία παίζει μπρος
   και μετά **ανάποδα** μέσα στο ίδιο shot. Φυσικά λάθος: τα κύματα/ανακλάσεις δεν
   «ξετυλίγονται» προς τα πίσω. Αφορά και τα 14 signal shots: RANDOM ως σύστημα.
6. **Trigger punch + border**: σε κάθε trigger λέξη, πανομοιότυπο zoom kick +7% και
   πορτοκαλί πλαίσιο που αναβοσβήνει 0,28s. Καμία φυσική αιτία· είναι σήμα «τώρα
   πρόσεξε» χωρίς να δείχνει τι να προσέξεις.
7. **Labels με αρίθμηση 01–25**: ο αριθμός δεν σημαίνει τίποτα για τον θεατή (δεν είναι
   βήματα, δεν είναι κεφάλαια). Διακοσμητική γραφειοκρατία πάνω στην εικόνα.
8. **SFX gap-filler**: αν το κενό cues >3,8s, μπαίνει `ui_tick` στη λέξη που βρίσκεται
   στο μέσο του κενού (That / gateways / a / request / occupancy-aware). Ήχος χωρίς
   γεγονός, κυριολεκτικά.
9. **Music bed**: states σε κλάσματα γραμμών. Το «tension» πέφτει στο L16
   («Models need training…», 44,20s) — δηλαδή η ένταση ανεβαίνει στη στιγμή του caveat,
   όπου η αφήγηση ηρεμεί, και όχι στο MIT/privacy όπου θα είχε λόγο.
10. **Hook punch στα 0,55s**: zoom kick επειδή «πρώτο δυνατό event ≤1s» (gate), ενώ η
    λέξη-κλειδί «camera» είναι στα 0,92s και το «moving» στα 2,14s. Κίνηση πριν υπάρξει
    λόγος.

## Πίνακας 1 — Κάθε shot: σκηνή, κάμερα, μετάβαση (28 shots)

Verdict στήλες: **Σκ**=πηγή/σκηνή, **Κάμ**=κίνηση κάμερας, **Μετ**=μετάβαση εισόδου
(timing+τύπος). M=MOTIVATED, W=WEAK, R=RANDOM-DECORATIVE.
«Συνέχεια»: τι παραλαμβάνει από το προηγούμενο και τι παραδίδει στο επόμενο.

| # | t (s) | Γραμμή / λέξη εισόδου | Σκηνή · scale · κάμερα · zoom | Τι εξυπηρετεί / φυσική-νοηματική αιτία | Συνέχεια prev→next | Σκ | Κάμ | Μετ |
|---|---|---|---|---|---|---|---|---|
| S0 | 0,04–2,56 | L01 «Your router has no camera, yet it can notice you **moving**» | anchor · WS · push_in · 1,18 | Router στο κάδρο από frame 0 = σωστό hook αντικείμενο. Push-in όμως δεν αποκαλύπτει τίποτα (ίδιος router, μεγαλύτερος) και το «moving» δεν δείχνεται — κανένα σώμα/κίνηση στο δωμάτιο. | Έναρξη → παραδίδει ερώτηση «πώς;» | M | W | — |
| S1 | 2,56–4,41 | L02 «Not your face. Not your name.» | multipath · CU · pan_right · 1,85 | Δέσμες αντί για πρόσωπο/όνομα: η άρνηση δεν οπτικοποιείται (δεν υπήρχε πρόσωπο να σβηστεί). Pan δεξιά χωρίς στόχο. | Συνέχεια hook, όχι νέο γεγονός | W | R | W |
| S2 | 4,41–5,84 | L02 «Just your **body** disturbing radio waves» (split στο trigger) | anchor · MS · pull_back · 1,42 | Το split στο «body» είναι σωστό timing αποκάλυψης, αλλά η εικόνα γυρίζει στον router και **απομακρύνεται** τη στιγμή που μπαίνει το σώμα — σώμα δεν φαίνεται. Αντίθετη κίνηση από την αιτία. | Αποκάλυψη hook → μηχανισμός | W | R | M |
| S3 | 5,84–9,47 | L03 «Every Wi-Fi signal **bounces** off walls, furniture, floors, and people» | multipath · MACRO · macro_track · 2,35 | Η μόνη σκηνή με σωστό μηχανισμό (ανακλάσεις), αλλά macro crop 2,35× κρύβει ακριβώς τις επιφάνειες που απαριθμούνται: δεν ξεχωρίζουν τοίχος/έπιπλο/πάτωμα/άνθρωπος. Track «κατά μήκος διαδρομής» ως ιδέα σωστό, στην πράξη αφηρημένες γραμμές. | Μηχανισμός → μέτρηση | M | W | M |
| S4 | 9,47–12,67 | L04 «Your receiver **measures** those reflections…» | anchor · WS · pan_left · 1,30 | Ο δέκτης δεν ταυτοποιείται/σημαδεύεται· pan αριστερά αυθαίρετο (στο S1 ήταν δεξιά, χωρίς λόγο αλλαγής). | Ίδιος μηχανισμός, συνέχεια | W | R | W |
| S5 | 12,67–15,76 | L05 «That measurement has a name: … **CSI**» | wifi_csi · MACRO · push_in · 2,00 | **Το πιο αιτιολογημένο shot**: μπάρες CSI = η μέτρηση γίνεται ορατή, push-in πάνω στην ονομασία. Μόνο το focal (0,66) είναι από κύκλο. | Ονομασία → συνέπεια | M | M | M |
| S6 | 15,76–18,11 | L06 «Walk through the room, and the pattern **changes** instantly» | anchor · MS · tilt_down · 1,55, **zoom_through** | Περπάτημα και αλλαγή pattern δεν δείχνονται (router, χωρίς άνθρωπο/pattern). Tilt down θα είχε νόημα προς πόδια/πάτωμα — δεν υπάρχουν. Zoom-through αριθμητικό. | Συνέπεια → ευαισθησία | R | R | R |
| S7 | 18,11–20,75 | L07 «In lab systems, even **breathing** can alter that pattern» | wifi_csi · WS · orbit · 1,22 | CSI μπάρες = σωστή σκηνή pattern. Orbit όμως είναι μεγάλη περιστροφή για το πιο λεπτό φαινόμενο (αναπνοή): η κίνηση έπρεπε να είναι σχεδόν ακίνητη/περιοδική. Αντίφαση κλίμακας. | Ίδιο pattern, κλιμάκωση | M | R | W |
| S8 | 20,75–23,83 | L08 «Some home gateways already turn those changes into motion **alerts**» | anchor · MACRO · pull_back · 2,20 | Pull-back από macro θα μπορούσε να αποκαλύψει «σπίτι/gateway», αλλά alert/UI δεν εμφανίζεται ποτέ. Ξεκινά macro χωρίς λόγο λεπτομέρειας. | Εφαρμογή στο σπίτι → recap | W | W | M |
| S9 | 23,83–25,68 | L09 «No lens. No microphone.» | multipath · CU · pan_right · 1,65 | Επανάληψη άρνησης S1 με ίδια σκηνή/κίνηση από κύκλο (pan_right ξανά). Φακός/μικρόφωνο δεν δείχνονται να απουσιάζουν/σβήνουν. | Recap, όχι νέο γεγονός | W | R | W |
| S10 | 25,68–27,39 | L09 «Just **disrupted** signals between devices» (split) | anchor · WS · push_in · 1,18 | Split σε σωστή λέξη, αλλά «disrupted signals» σε σκηνή χωρίς σήματα. Push-in γενική έμφαση. | Recap → στροφή έρευνας | W | W | W |
| S11 | 27,39–30,10 | L10 «But researchers pushed much **further** than simple motion detection» | wifi_body · CU · pan_right · 1,85 | Στροφή πράξης, σωστό cut. Body scene όμως αφηρημένες δέσμες χωρίς σώμα· pan δεξιά τρίτη φορά, χωρίς κατεύθυνση «further». | Στροφή → MIT | W | W | M |
| S12 | 30,10–33,77 | L11 «At MIT, a custom radio turned reflections into a walking **skeleton**» | anchor · MS · pull_back · 1,42, **zoom_through** | **Χειρότερη αναντιστοιχία**: η κορύφωση (σκελετός) δείχνει router, απομακρύνεται, και μπαίνει με θολό zoom-through αντί για καθαρό cut σε νέο κόσμο. Keyword «skeleton» χάθηκε λόγω ισοτιμίας. | Κορύφωση → through wall | R | R | R |
| S13 | 33,77–36,05 | L12 «It kept working through a **wall**, where cameras saw nothing» | multipath · MACRO · macro_track · 2,35 | Διαδρομή σήματος ναι, τοίχος όχι — δεν υπάρχει τοίχος να διαπεραστεί, ούτε κάμερα που «βλέπει τίποτα». Ίδιο macro_track με S3 από κύκλο. | Ίδιο πείραμα MIT | W | W | W |
| S14 | 36,05–38,13 | L13 «At Carnegie Mellon, Wi-Fi signals mapped…» | anchor · WS · pan_left · 1,30 | Νέα μελέτη, σωστό cut timing, αλλά εικόνα πάλι router + pan αριστερά (ίδιο με S4). Τίποτα δεν λέει «Carnegie/σώμα/χάρτης». | Νέα μελέτη → αριθμός | R | R | M |
| S15 | 38,13–39,31 | L13 «**twenty-four** body regions» (split) | multipath · MACRO · push_in · 2,00 | Split στον αριθμό σωστό, hero «24 regions» σωστό, αλλά σκηνή multipath αντί body (keyword σειρά: «signals» πριν «body»). Push-in εξυπηρετεί τον αριθμό, όχι τις 24 περιοχές που δεν φαίνονται. | Αριθμός → setup | R | W | M |
| S16 | 39,31–42,17 | L14 «Three transmitters and three **receivers** replaced the camera input» | anchor · MS · tilt_down · 1,55 | Hero «3 TX + 3 RX» αιτιολογημένο. Οι 6 κεραίες όμως δεν μετριούνται/φωτίζονται στην εικόνα· tilt down σαρώνει χωρίς στόχο. | Ίδια μελέτη → caveat | W | W | W |
| S17 | 42,17–44,20 | L15 «That was a controlled **lab**, not your living room» | wifi_csi · WS · orbit · 1,22 | Στροφή τόνου (caveat) με σωστό cut, αλλά CSI μπάρες δεν είναι εργαστήριο και orbit επαναλαμβάνει S7. Η αντίθεση lab/σαλόνι δεν οπτικοποιείται. | Caveat → προϋποθέσεις | R | R | M |
| S18 | 44,20–47,23 | L16 «Models need **training**, placement, and the right radio access» | anchor · MACRO · pull_back · 2,20, **zoom_through** | Τρεις προϋποθέσεις, καμία οπτική λίστα/κλείδωμα. Pull-back+zoom-through από κύκλο/gate. Εδώ πέφτει και το music «tension» (βλ. Πίνακα 4). | Ίδιο caveat | R | R | R |
| S19 | 47,23–49,30 | L17 «So no, your router is **not** secretly filming you» | wifi_body · CU · pan_right · 1,65 | Η καθησύχαση έπρεπε να ηρεμεί οπτικά· αντίθετα νέο cut σε αφηρημένες δέσμες + pan. «Not filming» χωρίς κάμερα/εικόνα να σβήνει. | Caveat → standard | W | R | W |
| S20 | 49,30–52,50 | L18 «But in September 2025, sensing became an official **standard**» | anchor · WS · push_in · 1,18 | Νέα πράξη, σωστό cut. Push-in γενική έμφαση· ημερομηνία/έγγραφο/σφραγίδα δεν φαίνονται (μόνο label). | Standard → λεπτομέρεια | W | W | M |
| S21 | 52,50–55,48 | L19 «IEEE published a sensing **amendment** for wireless LANs» | wifi_wavefront · CU · pan_right · 1,85 | Hero «802.11bf» προσθέτει πληροφορία (σωστό). Wavefront σκηνή από fallback κύκλο, pan δεξιά τέταρτη φορά. | Ίδιο standard | W | R | W |
| S22 | 55,48–59,05 | L20 «Devices can request sensing measurements and exchange feedback about **presence**» | anchor · MS · pull_back · 1,42 | Pull-back «αποκαλύπτει δωμάτιο/παρουσία» ως ιδέα, αλλά συσκευές/αίτημα/feedback δεν δείχνονται. | Μηχανισμός standard → χρήσεις | W | W | W |
| S23 | 59,05–62,42 | L21 «That could help **wellness** monitoring, security, and occupancy-aware homes» | wifi_field_anatomy · MACRO · macro_track · 2,35 | Τρεις χρήσεις, καμία κατάσταση δωματίου. Σκηνή από fallback (κανένα keyword), macro_track τρίτη φορά. Το πιο «γεμιστικό» shot. | Χρήσεις → privacy | R | R | W |
| S24 | 62,42–65,47 | L22 «It also creates data about **routines** inside private spaces» | anchor · WS · pan_left · 1,30, **zoom_through** | Privacy στροφή θα άξιζε καθαρό cut + timeline ρουτίνας· παίρνει θολό zoom-through και pan αριστερά τρίτη φορά. Ρουτίνα/χρόνος δεν φαίνονται. | Privacy → payoff | W | R | R |
| S25 | 65,47–67,80 | L23 «The camera was **never** the only way to watch a room» | multipath · MACRO · push_in · 2,00 | Payoff πρόταση, push-in έμφαση χωρίς αποκάλυψη. Macro σε δέσμες δεν λέει «δωμάτιο». | Payoff συνέχεια | W | W | W |
| S26 | 67,80–69,75 | L24 «Sometimes, the room itself becomes the **sensor**» | anchor · MS · tilt_down · 1,55 | Tilt down προς δωμάτιο/router ως ιδέα κοντά, αλλά το δωμάτιο δεν μετασχηματίζεται σε αισθητήρα οπτικά. Εδώ πέφτει music «drop». | Payoff → CTA | W | W | W |
| S27 | 69,75–73,04 | L25 «**Check** whether motion sensing is enabled on your gateway» | wifi_body · WS · orbit · 1,22 | CTA χρειάζεται σταθερό, αναγνώσιμο gateway/toggle. Αντίθετα orbit σε αφηρημένες δέσμες+καρέκλα, gateway απόν. Ο θεατής δεν ξέρει τι να ελέγξει οπτικά. | Κλείσιμο | R | R | M |

**Μοτίβα Πίνακα 1:** pan_right ×4 (S1,S9,S11,S21), pan_left ×3 (S4,S14,S24),
macro_track ×3 (S3,S13,S23), pull_back ×5, push_in ×5, tilt_down ×3, orbit ×3 —
καμία κατεύθυνση δεν αντιστοιχεί σε διαδρομή σήματος, βλέμμα ή κίνηση σώματος.
Anchor ×14 / signal ×14 αυστηρή εναλλαγή: ο θεατής μαθαίνει τον ρυθμό «router–δέσμες–
router–δέσμες» και σταματά να τον διαβάζει ως πληροφορία. Μόνο 3 splits σε trigger
(L02,L09,L13) — τα υπόλοιπα cuts είναι απλώς «νέα πρόταση = νέο setup», ακόμα κι όταν
η σκέψη συνεχίζεται (L15–L17 caveat = 3 setups, L18–L20 standard = 3 setups,
L23–L24 payoff = 2 setups).

## Πίνακας 2 — Labels, hero, trigger punch/border, hook (ανά γραμμή)

Όλα εμφανίζονται στο trigger της γραμμής: label slide-in 0,42s πάνω-αριστερά με αριθμό
01–25, zoom punch +7%, πορτοκαλί border flash 0,28s. Το label σχεδόν πάντα επαναλαμβάνει
λέξεις που μόλις ακούστηκαν και ταυτόχρονα φαίνονται στα captions κάτω — τριπλή ίδια
πληροφορία (φωνή + caption + label), συν αρίθμηση χωρίς σημασία.

| Γρ. | Trigger t | Label | Hero | Label verdict + λόγος | Punch/border |
|---|---|---|---|---|---|
| L01 | 2,14 «moving» | 01 NO CAMERA | — | W — αντίφαση hook, αλλά λέγεται+caption· εμφανίζεται στο «moving», όχι στο «no camera» (0,92s) | W |
| L02 | 4,41 «body» | 02 NOT YOUR FACE | — | R — η πρόταση έχει ήδη προχωρήσει στο σώμα· label κοιτάει πίσω | R |
| L03 | 6,74 «bounces» | 03 SIGNAL BOUNCES | — | W — ονομάζει μηχανισμό, διπλή πληροφορία | W |
| L04 | 10,22 «measures» | 04 RECEIVER MEASURES | — | R — καθαρή επανάληψη caption | R |
| L05 | 15,22 «CSI» | 05 CSI | — | W — όρος που αξίζει κράτημα, αλλά ίδιο με caption | W |
| L06 | 17,21 «changes» | 06 PATTERN CHANGES | — | R — επανάληψη, pattern δεν φαίνεται | R |
| L07 | 19,41 «breathing» | 07 EVEN BREATHING | — | W — έμφαση έκπληξης, διπλή | R |
| L08 | 23,38 «alerts» | 08 MOTION ALERT | — | W — προϊόν/λειτουργία, αξίζει όνομα· alert UI απόν | W |
| L09 | 25,68 «disrupted» | 09 NO LENS | — | R — label για το πρώτο μισό, trigger στο δεύτερο | R |
| L10 | 28,61 «further» | 10 FURTHER THAN MOTION | — | R — αφηρημένη επανάληψη | R |
| L11 | 33,30 «skeleton» | 11 MIT SKELETON | — | W — ονομάζει αυτό που η εικόνα δεν δείχνει· το label καλύπτει την απουσία | W |
| L12 | 34,54 «wall» | 12 THROUGH WALL | — | W — ίδιο: label αντί για τοίχο | W |
| L13 | 38,13 «twenty-four» | 13 24 BODY REGIONS | 24 regions | W — αριθμός αξίζει κράτημα· label+hero+caption τριπλό | R |
| L14 | 40,54 «receivers» | 14 3 + 3 ANTENNAS | 3 TX + 3 RX | W — hero M (εξίσωση), label διπλό με hero | R |
| L15 | 42,90 «lab» | 15 CONTROLLED LAB | — | R — επανάληψη caveat | R |
| L16 | 44,75 «training» | 16 NEEDS TRAINING | — | R — μία από τρεις προϋποθέσεις, οι άλλες δύο αγνοούνται | R |
| L17 | 48,23 «not» | 17 NOT FILMING | — | W — καθησύχαση-κλειδί, διπλή | R |
| L18 | 52,02 «standard» | 18 OFFICIAL STANDARD | — | W — ορόσημο, διπλό | W |
| L19 | 53,78 «amendment» | 19 IEEE 802.11bf | 802.11bf | **M** — μόνο label που προσθέτει πληροφορία (αριθμός standard δεν λέγεται)· hero M, αλλά label+hero διπλά μεταξύ τους | R |
| L20 | 58,53 «presence» | 20 PRESENCE FEEDBACK | — | R — επανάληψη | R |
| L21 | 59,55 «wellness» | 21 WELLNESS + SECURITY | — | R — δύο από τρεις χρήσεις, αυθαίρετη επιλογή | R |
| L22 | 63,74 «routines» | 22 ROUTINE DATA | — | W — privacy έννοια, διπλή | R |
| L23 | 66,24 «never» | 23 NOT ONLY CAMERA | — | R — payoff δεν χρειάζεται πινακίδα | R |
| L24 | 69,32 «sensor» | 24 ROOM = SENSOR | — | W — εξίσωση-payoff, διπλή με φωνή | W |
| L25 | 69,75 «Check» | 25 CHECK YOUR GATEWAY | — | W — CTA κράτημα σωστό, gateway απόν από εικόνα | W |

Σύνολα: labels M1/W12/R12 · hero M2 (3 TX+3 RX, 802.11bf) / W1 (24 regions) ·
punch+border M0/W5/R20. Hook question «WHO IS WATCHING?» (0,15–5,9s, punch 0,55s):
**WEAK** — η ερώτηση έχει λόγο, αλλά μένει 5,75s πάνω από δύο γραμμές, ανταγωνίζεται
label+captions, και η «απάντηση» δεν δίνεται οπτικά ποτέ. Progress hairline: MOTIVATED
(λειτουργικό UI, όχι αφήγηση). Captions κάτω με word highlight: MOTIVATED, κρατιούνται.

## Πίνακας 3 — SFX cues (30, από mix-report.json)

| t (s) | Cue | Λέξη | Αιτία / τι θα έπρεπε να ακούγεται | Verdict |
|---|---|---|---|---|
| 2,14 | soft_radio_pulse | moving | Παλμός ραδιοσήματος όταν «notice moving» — μεταφορά, κανένα ορατό γεγονός | W |
| 4,41 | two_muted_stamps | body | Σφραγίδες για σώμα; οι αρνήσεις face/name πέρασαν πριν 1–2s χωρίς ήχο | R |
| 6,74 | path_ticks_stagger | bounces | Ticks ανακλάσεων — αντιστοιχεί σε διαδρομές | M |
| 10,22 | packet_lock_click | measures | «Κλείδωμα» μέτρησης, αφηρημένο click | W |
| 12,67 | ui_tick | That | **Gap-filler** (κενό >3,8s), λέξη χωρίς γεγονός | R |
| 15,22 | grid_rise_tone | CSI | Άνοδος grid στην ονομασία — ταιριάζει με μπάρες | W |
| 17,16 | footstep_wave_sweep | changes | Βήμα+sweep, αλλά περπάτημα δεν φαίνεται· sweep πριν τη λέξη | W |
| 19,41 | breath_sine_soft | breathing | Αναπνοή στον ήχο για αναπνοή στην αφήγηση | M |
| 21,21 | ui_tick | gateways | **Gap-filler** | R |
| 23,38 | alert_chime_soft | alerts | Chime ειδοποίησης για alert — σωστό, έστω χωρίς UI | M |
| 25,68 | icon_off_clicks | disrupted | Icons που σβήνουν δεν υπάρχουν στην εικόνα· και αργά (lens/mic πριν) | R |
| 27,71 | riser_low | further | Riser στροφής πράξης, ξεκινά 0,9s πριν — λειτουργικό | W |
| 31,05 | ui_tick | a | **Gap-filler** στη λέξη «a» — ο ορισμός ήχου χωρίς γεγονός | R |
| 33,30 | joint_ticks | skeleton | Αρθρώσεις σκελετού που δεν φαίνεται | W |
| 34,54 | wall_thud_field_hum | wall | Χτύπημα τοίχου — φυσική αντιστοιχία | M |
| 38,13 | count_up_ticks | twenty-four | Μέτρημα προς 24 — αντιστοιχεί στον αριθμό | M |
| 40,54 | node_pop_stagger | receivers | Nodes εμφανίζονται — κεραίες δεν μετριούνται οπτικά | W |
| 42,90 | marker_snap | lab | Marker snap χωρίς marker/εργαστήριο | R |
| 44,75 | lock_clicks | training | Κλειδώματα για εκπαίδευση μοντέλου — μεταφορά χωρίς εικόνα | W |
| 48,23 | field_settle | not | «Κατακάθισμα» στην καθησύχαση — τόνος σωστός, γεγονός κανένα | W |
| 52,02 | paper_rise_seal_stamp | standard | Σφραγίδα standard — αντιστοιχεί σε έγγραφο/ορόσημο | M |
| 53,78 | plate_click | amendment | Πλακέτα που δεν φαίνεται | R |
| 56,16 | ui_tick | request | **Gap-filler** | R |
| 58,53 | packet_pings | presence | Pings παρουσίας — μεταφορά δικτύου, plausible | W |
| 59,55 | room_state_soft_hits | wellness | Χτυπήματα καταστάσεων δωματίου που δεν αλλάζουν | W |
| 61,30 | ui_tick | occupancy-aware | **Gap-filler** | R |
| 63,74 | timeline_ticks | routines | Timeline που δεν φαίνεται | W |
| 66,24 | icon_exit_whoosh | never | Icon που φεύγει δεν υπάρχει | R |
| 69,32 | low_warm_hit | sensor | Payoff χτύπημα — τονικό, όχι γεγονός | W |
| 69,75 | toggle_click_end | Check | Toggle click στο CTA — αντιστοιχεί στην ενέργεια ελέγχου | M |

Σύνολο SFX: M9 / W12 / R9 (από τα R, τα 5 είναι κυριολεκτικά gap-fillers).
Μοτίβο: τα καλά cues είναι όσα μιμούνται φυσικό ήχο του γεγονότος (αναπνοή, τοίχος,
μέτρημα, σφραγίδα, toggle). Τα αδύναμα/τυχαία είναι «μηχανικά clicks/stamps/whoosh»
πάνω σε αφηρημένες έννοιες ή σε αντικείμενα που η εικόνα δεν δείχνει — ήχος που
υπόσχεται γεγονός που δεν συμβαίνει, άρα ο θεατής μαθαίνει να τον αγνοεί.

## Πίνακας 4 — Music bed states (7)

Schedule από κλάσματα γραμμών: intro L01, calm L06, theme L11, tension L16, calm L21,
drop L24, outro L25.

| t (s) | State | Γραμμή | Αιτία που θα έπρεπε να έχει | Verdict |
|---|---|---|---|---|
| 0,00 | intro | L01 hook | Είσοδος θέματος | M |
| 15,76 | calm | L06 walk/pattern changes | Ηρεμία ακριβώς όταν το pattern «changes instantly» — αντίθετη ενέργεια | W |
| 30,10 | theme | L11 MIT skeleton | Νέα πράξη/κορύφωση — σωστό, αλλά από σύμπτωση κλάσματος | M |
| 44,20 | tension | L16 training/placement | Ένταση στο caveat, όπου η αφήγηση κατεβάζει προσδοκίες· η ένταση έλειπε στο MIT/privacy | R |
| 59,05 | calm | L21 wellness/security | Ήρεμες χρήσεις — plausible, χωρίς σχεδιασμό | W |
| 67,80 | drop | L24 room=sensor | Payoff drop — λειτουργικό | W |
| 69,75 | outro | L25 CTA | Κλείσιμο | M |

## Μοτίβα random (συγκεντρωτικά)

1. **Zoom χωρίς αποκάλυψη**: push_in/pull_back ×10, μόνο 1 αποκαλύπτει (CSI). Τα υπόλοιπα
   μεγαλώνουν/μικραίνουν το ίδιο αφηρημένο θέμα. Pull-back σε αποκάλυψη (body S2,
   skeleton S12) είναι και αντίθετης κατεύθυνσης.
2. **Στροφή/pan χωρίς αιτία**: pan_right/left/tilt/orbit ×13, καμία κατεύθυνση δεν
   ακολουθεί σήμα, βλέμμα, σώμα ή ανάγνωση. Orbit στο πιο λεπτό (breathing) και στο CTA.
3. **Cut χωρίς αλλαγή κόσμου**: 13/27 μεταβάσεις WEAK — νέα πρόταση, ίδιος κόσμος,
   άλλη γωνία του ίδιου router/δεσμών. 10/27 δεν ανιχνεύονται καν ως scene change.
4. **Εναλλαγή-μετρονόμος**: anchor/signal 14/14 αυστηρά. Ο ρυθμός γίνεται προβλέψιμος
   και παύει να σημαίνει «τώρα μηχανισμός / τώρα αντικείμενο».
5. **Label αντί για εικόνα**: MIT SKELETON, THROUGH WALL, 24 BODY REGIONS — το κείμενο
   ονομάζει αυτό που η εικόνα όφειλε να δείξει. Όσο πιο δυνατό το γεγονός, τόσο πιο
   αφηρημένη η εικόνα.
6. **SFX χωρίς γεγονός**: 5 gap-filler ticks + clicks/stamps/whoosh για icons/markers/
   plates/timelines που δεν υπάρχουν.
7. **Στοιβαγμένο trigger**: punch+border+label+SFX+caption highlight ταυτόχρονα ×25.
   Όλα «σημαντικά» = τίποτα σημαντικό. Καμία ιεραρχία κορυφώσεων.
8. **Φυσική ανάποδα**: signal ping-pong (κύματα ξετυλίγονται), anchor explode κατά
   κλάσμα διάρκειας, orbit στην αναπνοή, tension στο caveat, calm στην αλλαγή pattern.
9. **Αρίθμηση/γραφειοκρατία**: labels 01–25, hero+label διπλά, hook ερώτηση 5,75s.
   Κείμενο που ανταγωνίζεται captions αντί να προσθέτει πληροφορία.
10. **Gates που παράγουν κίνηση**: cuts/min cap → zoom-through· cue gap → ui_tick·
    camera 100% → καμία ακινησία ποτέ, άρα καμία αντίθεση· events/min → στοιβαγμένα
    micro-events. Τα gates μετρούν ποσότητα, ο θεατής νιώθει απουσία αιτίας.

## Λίστα αφαίρεσης / επανασχεδιασμού για v4

### Αφαίρεση (χωρίς αντικατάσταση)
- Trigger punch + border flash και στις 25 γραμμές (ή κράτημα μόνο σε 2–3 πραγματικές
  κορυφώσεις, με μορφή που προκύπτει από το γεγονός).
- Αρίθμηση labels 01–25· labels που επαναλαμβάνουν caption (τουλάχιστον τα 12 R).
- Και τα 5 `ui_tick` gap-fillers και το gate «cue gap ≤3,8s» που τα γεννά.
- Hook punch 0,55s· hook question να μικρύνει σε διάρκεια ή να φύγει μόλις απαντηθεί.
- Signal ping-pong ανάποδα· anchor explode κατά κλάσμα διάρκειας.
- Zoom-through ως αριθμητικό γέμισμα· αν μπει, μόνο όπου η κάμερα πραγματικά περνάει
  μέσα από επιφάνεια (π.χ. μέσα από τοίχο στο L12).

### Επανασχεδιασμός με αιτία (ντετερμινιστικοί κανόνες, όχι κύκλοι)
1. **Κάθε shot γράφεται πρώτα ως πρόταση αιτίας**: «επειδή [λέξη/γεγονός], η κάμερα
   [κινείται έτσι] για να αποκαλύψει [νέο στοιχείο]». Αν η πρόταση δεν συμπληρώνεται,
   η κάμερα μένει **locked** — η ακινησία είναι νόμιμη επιλογή και δίνει αντίθεση.
2. **Κατεύθυνση = φυσική διαδρομή**: pan/track μόνο κατά μήκος διαδρομής σήματος,
   κίνησης σώματος ή σειράς ανάγνωσης· zoom-in μόνο σε αποκάλυψη λεπτομέρειας που
   ονομάζεται· zoom-out μόνο για αποκάλυψη πλαισίου (lab→σαλόνι, συσκευή→δωμάτιο).
3. **Cut μόνο σε αλλαγή κόσμου/γεγονότος/χρόνου** (δωμάτιο→CSI→MIT→lab→standard→CTA).
   Ίδια σκέψη = ίδιο setup, αλλαγή κατάστασης μέσα στο κάδρο. Στόχος τάξης 12–16
   setups με αιτία, όχι quota 28.
4. **Η εικόνα δείχνει το ουσιαστικό της πρότασης**: σώμα που διαταράσσει πεδίο (L02/L06),
   επιφάνειες ανάκλασης ονομασμένες μία-μία (L03), σκελετός που περπατά (L11),
   τοίχος που διαπερνιέται (L12), 24 περιοχές πάνω σε σώμα (L13), 3+3 κεραίες
   μετρημένες (L14), lab vs σαλόνι δίπλα-δίπλα (L15), έγγραφο/σφραγίδα 802.11bf
   (L18/L19), timeline ρουτίνας (L22), gateway toggle στο CTA (L25). Αν δεν μπορεί
   να δειχθεί, η πρόταση ξαναγράφεται ή το shot δηλώνεται αφηρημένο συνειδητά.
5. **Label μόνο όταν προσθέτει πληροφορία** που δεν ακούγεται/δεν φαίνεται
   (802.11bf, ημερομηνία, όνομα μελέτης)· ποτέ label+hero+caption το ίδιο.
6. **SFX μόνο σε ορατό γεγονός** με φυσικό ήχο (βήμα, αναπνοή, τοίχος, μέτρημα,
   σφραγίδα, toggle, alert). Αφηρημένη έννοια = σιωπή ή μουσική, όχι click.
7. **Music bed κατά πράξεις ιστορίας**, χειροκίνητα: hook ένταση → μηχανισμός σταθερός
   → MIT/CMU άνοδος → caveat κατέβασμα → standard άνοδος → privacy σκοτείνιασμα →
   payoff/CTA λύση. Όχι κλάσματα γραμμών.
8. **Ιεραρχία κορυφώσεων**: 3–4 μεγάλα events σε όλο το βίντεο (body reveal, skeleton,
   standard, room=sensor) με όλα τα μέσα· τα υπόλοιπα ήσυχα. Ένα event τη φορά ανά
   trigger, όχι πέντε.
9. **Νέα gates αιτίας αντί ποσότητας**: % shots με γραπτή πρόταση αιτίας = 100%·
   καμία κίνηση από κύκλο/parity· κανένα SFX χωρίς ορατό γεγονός· label που
   επαναλαμβάνει caption = fail· locked shots επιτρέπονται και μετριούνται ως
   αντίθεση, όχι ως stillness fail.

### Τι κρατιέται από v3
Captions κάτω με word highlight, narration ~195wpm, CSI σκηνή ως ιδέα (S5/S7),
hero εξισώσεις (3 TX + 3 RX, 802.11bf), τα 9 MOTIVATED SFX ως τύποι, split σε trigger
όπου υπάρχει πραγματική αποκάλυψη (body, 24), router ως anchor αντικείμενο στο hook.

## Τελική κρίση

Το v3 δεν είναι «τσαπατσούλικο» από αμέλεια· είναι **συστηματικά** τυχαίο: οι κύκλοι
`i % len(...)`, η ισοτιμία anchor/signal, τα αριθμητικά zoom-through, τα gap-filler
ticks και τα bed κλάσματα εγγυώνται κίνηση ανεξάρτητα από νόημα, και τα QC gates
(55/55 PASS) μετρούν ακριβώς αυτή την ποσότητα. Γι' αυτό πέρασε όλα τα gates και
ταυτόχρονα ο θεατής νιώθει random. Η διόρθωση v4 δεν είναι περισσότερη ή λιγότερη
κίνηση· είναι **αιτία πριν από κίνηση**, με locked κάμερα και σιωπή ως νόμιμες
επιλογές, και gates που ελέγχουν αιτιολόγηση αντί για πυκνότητα.
