# Storyloom v13 — Wi-Fi proof (ripple script / hook)

Ημερομηνία: 21/12/2026. Branch: `v13-script-hook` από v12
`ec030a2`. Μόνο Wi-Fi proof: τα άλλα τέσσερα άθικτα, καμία
δημοσίευση, κανένα merge, καμία λήψη hf.co, κανένα Modal spend.

**Gate: ο Θανάσης ακούει/βλέπει το FULL.** Καμία μέτρηση εδώ
δεν ισχυρίζεται ότι το hook ή η φυσικότητα πέτυχαν· τα νούμερα
είναι μόνο sanity/intelligibility/QC guardrails.

## Τι άλλαξε και τι προστατεύτηκε

Άλλαξε μόνο: script (ακριβώς το τελικό draft, 27 γραμμές,
223 λέξεις), φωνή/timing, captions (= script), και ό,τι
εξαρτάται από το script: anchors tokens, HUD/3D ετικέτα
P1 -> RIPPLE, line visuals, beat sheet/architecture/motivation,
QC strings, rebased acting/face key times (ίδιες πόζες),
mix-bus calibration για LRA.

Προστατεύτηκε: v12 animation/acting poses, analytic signal
field, οπτικά/κλίμακες, explainer zoom-in, 23 shots/γεωγραφία,
sound cues/bed states, υπότιτλοι κάτω (Inter 80, word highlight),
gate thresholds και waiver patterns.

Ασφάλεια: τα v12 one-time scheduled tasks (23:55-23:59) βρέθηκαν
Ready και απενεργοποιήθηκαν πριν πατήσουν v12 outputs· δεν
επανενεργοποιήθηκαν. Νέος φάκελος frames
`G:\storyloom-v13\frames`, output `work\wifi-sensing-v13`,
voice OUT διορθωμένο (δεν γράφει πια στο v11).

## Audit σύνοψη (γιατί έφταιγε το παλιό script)

Από `audit-script.md`: το παλιό script ήταν έκθεση γεγονότων
(Reporter), όχι ιστορία με loops. Οκτώ ονόματα για το ίδιο
πράγμα (signal/reflections/measurement/pattern/changes/
disrupted/fingerprint...), αντωνυμίες χωρίς άγκυρα, αρνήσεις
πριν από καταφάσεις, δύο γραμμές-label (CSI, 802.11bf),
επανάληψη «όχι κάμερα» τρεις φορές, τρία κλεισίματα, stake
μόνο στη γραμμή 24, hook τρία θραύσματα + ανεξήγητο P1.
Στίξη μόνο κόμμα/τελεία σε paragraph groups: το Kokoro δεν
είχε beats να εκτελέσει, άρα παύσεις/έμφαση έλειπαν από το
input, όχι από τη φωνή. Οι τεχνικές υπήρχαν ως συστατικά
περιεχομένου, όχι ως μηχανική (καθυστέρηση, αντίθεση,
σήμανση, επιστροφή).

## Φωνή: δύο προσπάθειες, μετρημένες

1. Paragraph/beat groups: 100.905 s, 132.8 wpm, ASR 0
   substitutions / 1 deletion / 32 insertions, αλλά παύσεις
   μεταξύ προτάσεων μέσα σε group 50-100 ms. Probe: αποσιώπηση
   στο TTS κείμενο προσθέτει μόνο ~50-140 ms. Απορρίφθηκε:
   οι παύσεις έλειπαν ακόμα.
2. Sentence units (49 προτάσεις) με σχεδιασμένη παύση μετά από
   κάθε πρόταση: λίστες 140-180 ms, απλές 200-280, ερωτήσεις
   280-380, reveals/στροφές 420-560. Μετρημένες παύσεις
   155-726 ms. Kokoro `am_michael`, speed 1.00, no DSP, trim
   80 ms, peak -1.5 dB. Αποτέλεσμα: **105.493 s, 126.9 wpm,
   sanity pass, ASR WER 0.0 (0/0/0 σε 223 tokens)**.
   Respellings μόνο εκφοράς (CSI/MIT/IEEE/802.11bf)· καμία λέξη
   script δεν άλλαξε, captions = script. Confusables που
   ελέγχθηκαν από ASR: ripple, CSI, MIT, Wi-Fi, 2025, IEEE
   802.11bf, gateways, occupancy, skeleton: όλα ακούστηκαν
   σωστά (errors []). Αυτό είναι intelligibility, όχι
   φυσικότητα.

## Πίνακας τεχνικής

| Τεχνική | Ακριβής γραμμή | Πώς υλοποιείται | Γιατί |
|---|---|---|---|
| Hook αντίφαση 0-3 s | 1 «Wait. What is your router seeing?» | Router explainer frame 0, RIPPLE label ορατή, ερώτηση μόνη της με παύση 420 ms μετά | Ρήμα που δεν ταιριάζει σε router + hold· ο θεατής μπαίνει με απορία, όχι θέμα |
| Plant ονομασμένο | 2 «Remember this ripple.» | Ripple plant anchor 3.707 s, HUD RIPPLE JOURNEY ξεκινά, field disturbance shot | Ένα σταθερό αντικείμενο με όνομα που μπορεί να επιστρέψει, αντί ανεξήγητου P1 |
| Stakes νωρίς | 2 «Can it tell you are home?» | Ερώτηση σπιτιού/παρουσίας πριν από κάθε μηχανισμό, παύση 280 ms | Προσωπικό διακύβευμα πριν ζητηθεί προσοχή για φυσική |
| Head fake | 3 «No camera.» / 10 «No lens. No microphone.» / 19 «not filming you» | Διάψευση κάμερας αμέσως, ξανά ως ρυθμός, κλείσιμο στη 19 | Η διάψευση κάνει το hook πιο παράξενο: αν δεν βλέπει, πώς ξέρει |
| Σταθερός αναφερόμενος | 2 ripple -> 5/7/10/27 pattern | Ίδια λέξη-άγκυρα σε όλο το βίντεο, anchors δεμένοι σε αυτή | Ο θεατής κρατά ένα αντικείμενο· τέλος στα οκτώ ονόματα |
| Μία ιδέα / σύντομη πρόταση | Όλο, π.χ. 4 «It bounces off walls. Off furniture. Off floors. And off you.» | 49 sentence units, staccato λίστα 140 ms, κάθε επιφάνεια event στη λέξη της | Η φωνή δεν πνίγεται, εικόνα/υπότιτλοι ακολουθούν λέξη-λέξη |
| Function-before-name CSI | 5 pattern -> 6 «Its name is channel state information. CSI.» | CSI bars shot ανοίγει πριν το όνομα, label ακριβώς στο CSI, παύση 460 ms μετά | Το όνομα κολλάει σε κατανοητή λειτουργία |
| Question ladder / re-hooks | 1 seeing? -> 2 home? -> 11 «But how far can this go?» -> 20 «Why care now?» -> 26 «Remember the ripple?» -> 27 who gets/controls | Κάθε απάντηση ανοίγει στενότερη ερώτηση· re-hook δηλωμένο μετά από κάθε closure στα gates | Καμία ερώτηση ξεκρέμαστη, προσοχή ανανεώνεται στα σημεία διάλεξης |
| Anchored numbers | 14 «one thousand times weaker» / 15 «twenty-four body regions» / 16 «Three... Three...» / 20 «September 2025» | 1000x label στη λέξη, 24 markers count-up, 3 TX/3 RX tips, SEP 2025 label | Κάθε αριθμός έχει σύγκριση/setup/πηγή και οπτικό event, κανένας γυμνός |
| Midpoint deficit | 14 «Not your router. A custom radio...» + 17 «one lab room. Not your living room.» | Caveat μόνο του με παύση 500 ms, lab withdraw shot | Το εντυπωσιακό αποτέλεσμα δεν ήταν το Wi-Fi σου· το δεύτερο μισό γίνεται αναγκαίο |
| Τίμια όρια στη ροή | 8 «In a lab» / 14 custom radio / 17-18 lab room, training, placement, access | Όριο δίπλα στον ισχυρισμό που περιορίζει, condition plates στις λέξεις | Ακρίβεια ως ιστορία, όχι disclaimer στο τέλος |
| Function-before-name standard | 21 «Devices can report presence, without a picture.» -> 22 «That standard is IEEE 802.11bf.» | Packet/presence shot πριν το όνομα, όνομα τελευταίο με παύση 460 ms | Λειτουργία -> όνομα, το όνομα δεν κουβαλά μόνο του νόημα |
| Κόστος προσωπικό | 24 «when you sleep, leave, and return.» | Timeline ticks από sleep, privacy darken, παύση 560 ms μετά | Το stake γίνεται ρουτίνα του θεατή, όχι αφηρημένα private spaces |
| Payoff / bookend | 25 «A camera was never the only way...» + 26 «Remember the ripple? It returned changed. The room became the sensor.» | Wide room payoff shot από γραμμή 25, RIPPLE label επιστρέφει, HUD 100% στο sensor | Η πρώτη ερώτηση απαντιέται με επιστροφή του plant, αλλαγμένο |
| Τελική ερώτηση-σκηνή | 27 «So who gets that pattern? And who controls the switch?» | Toggle shot, flip ακριβώς στο switch, παύση 300 ms μεταξύ ερωτήσεων | Κλείσιμο loop με σκηνή ελέγχου, όχι δύο ερωτήσεις σε μία ανάσα |
| Word-lock events | ripple/body/walls/CSI/Walk/alerts/skeleton/wall/twenty-four/standard/sensor/switch | Anchors από exact word marks, cue light/sound/labels στις λέξεις | Κάθε κίνηση/ήχος/εικόνα με αιτία στη λέξη, κανένα decorative motion |

## Gates / QC

- Pre-render gates: PASS. Μόνο waivers τα δύο ίδια natural-pace
  wpm (director + tokens_lint, 126.9 εκτός 145-160), patterns
  αμετάβλητα. Όλα τα negative fixtures απέτυχαν όπως απαιτείται.
- Framing probe: 23 shots, ξαναμετρημένο με τη νέα χρονική
  κλίμακα (και μετά τη διόρθωση subcam V7-06, βλ. κάτω).
- Audio: -14.10 LUFS, true peak -1.64 dBTP, LRA 4.93,
  correlation 0.881, cue_count 14, sound gates []. Πρώτο mix
  είχε LRA 5.4 (όριο 5.0) λόγω μεγαλύτερων παύσεων· probe
  variants διάλεξε bed +1.5 dB / bus ratio 2.0 -> LRA 4.93.
  Cue kinds/bed states/φωνή αμετάβλητα.
- Render: 4 chunks μέσω scheduled task, 3.190/3.190 frames
  1080x1920, κανένα frame <=10 KB, πρώτο f_0001 τελευταίο f_3190.
- Encode: FULL 106.343 s, 185.394.788 bytes· preview
  720x1280, 46.312.373 bytes· contact + side-by-side v12/v13
  ανά ίδιο shot subject.
- QC τελικό: **V13_DONE pass=True, EXIT 0**, όλα τα gates PASS:
  resolution/duration/stereo, LUFS/TP, voice sanity/no DSP,
  REA strength 30.78, changed p90 45.98, still share 6.03,
  max still 0.8 s, word sync 10/11 (miss: sensor),
  frame audit 3.190/3.190, black 0, still 0,
  captions = script 226/226 tokens,
  ASR master subs=1 dels=1 ins=0, raw WER 0.009
  (wall ακούστηκε while, ένα it χάθηκε)· η καθαρή φωνή πριν
  το mix ήταν WER 0.0.
  Visual waivers μόνο τα γνωστά v12 field luminance
  (mean 0.241, median 0.222, dark 24.4).
- Πρώτο QC απέτυχε ειλικρινά: gates_v7 S1 field thickness
  V7-03 4px / V7-05 12px (<40). Αιτία: νέα χρονική κλίμακα
  δειγματοληπτεί φάση envelope όπου gain 1.0 πέφτει κάτω από
  το cyan threshold. Stills probe: gain 1.9 υπερέβη share band
  (V7-03 median 0.246 > 0.20), gain **1.30** έδωσε median
  core/share V7-03 279px/0.090 και V7-05 139px/0.068.
  Ίδιο analytic field model, μόνο shot gain calibration.
  Τελικές μετρήσεις: V7-03 core 246px share 0.0753,
  V7-05 core 144px share 0.0704, gates_v7 [].
  Rerender μόνο frames 204-297 και 435-493.
- Βρέθηκε και διορθώθηκε hardcoded v12 χρόνος: V7-06 explainer
  subcam 10.95 -> measures-0.85 (shot start, όπως v12 σχετικά
  με anchor). Framing probe ξαναπέρασε (V7-06 size 0.6017).
- Οπτικός έλεγχος contact/side-by-side: RIPPLE HUD + 3D label,
  υπότιτλοι κάτω με word highlight, CSI/SEP 2025/1000x labels,
  skeleton/wall, 24 regions, timeline, toggle· κανένα μαύρο ή
  παγωμένο frame.

## Όρια (τίμια)

- Hook/naturalness: gate Θανάσης. ASR/WER/pauses δεν τα
  αποδεικνύουν.
- Sentence units: κάθε πρόταση συντίθεται μόνη της· η
  συνέχεια ταυτότητας είναι ίδια φωνή/ταχύτητα, αλλά η
  προσωδία μεταξύ προτάσεων είναι σχεδιασμένη σιωπή, όχι
  μοντέλο αναπνοής. Αν ακουστεί κομμένη, αυτό είναι το σημείο.
- Το script δεν ονομάζει Carnegie Mellon (λέει real Wi-Fi)·
  η πηγή CMU μένει στο manifest/source, όχι ως ισχυρισμός
  στην οθόνη. MIT ονομάζεται στη γραμμή 12.
- «One thousand times weaker» χωρίς ρητό «than Wi-Fi» στη
  γραμμή· το context είναι «Not your router» αμέσως πριν.
- Signal/character όρια ίδια με v12: analytic field με
  δηλωμένες υπερβολές κλίμακας, procedural acting, όχι mocap.
- Wpm waiver: director/tokens gate θέλει 145-160 wpm, η
  επιλεγμένη φυσική φωνή είναι 126.9· waived όπως v11/v12,
  patterns αμετάβλητα.

## Αρχεία

- FULL: `wifi-sensing-v13-en.mp4` (1080x1920, 106.343 s)
- Preview: `wifi-sensing-v13-preview-720x1280.mp4`
- `contact-v13.jpg`, `side-by-side-v12-v13.jpg`
- `report-v13.md` (αυτό), `script-final.txt` (ακριβώς 27 γραμμές)
- `qc-v13.json`, `signal-measurements.json`,
  `pre-render-gates.json`, `voice-report.json`, `mix-report.json`
- PC: repo `F:\AI-PROJECTS\longform-explainer`, branch
  `v13-script-hook`, output `work\wifi-sensing-v13`,
  frames `G:\storyloom-v13\frames`, logs `G:\storyloom-v13\logs`.

## Script (ακριβώς)

```text
Wait. What is your router seeing?
Remember this ripple. Can it tell you are home?
No camera. Your body disturbs the radio waves.
It bounces off walls. Off furniture. Off floors. And off you.
A receiver measures that changing pattern.
Its name is channel state information. CSI.
Walk across the room. The pattern jumps.
Stand still. In a lab, breathing can move it.
Some home gateways already send motion alerts.
No lens. No microphone. Just a changing pattern.
But how far can this go?
At MIT, reflections formed a walking skeleton.
It worked through a wall. Cameras saw nothing.
Not your router. A custom radio, one thousand times weaker.
Then real Wi-Fi mapped twenty-four body regions.
Three transmitters sent. Three receivers listened.
But it worked in one lab room. Not your living room.
It needed training. Exact placement. And access to the signal.
So no. Your router is not filming you.
Why care now? In September 2025, sensing became a standard.
Devices can report presence, without a picture.
That standard is IEEE 802.11bf.
It could support wellness, security, and occupancy checks.
It could also reveal when you sleep, leave, and return.
A camera was never the only way to watch a room.
Remember the ripple? It returned changed. The room became the sensor.
So who gets that pattern? And who controls the switch?
```
