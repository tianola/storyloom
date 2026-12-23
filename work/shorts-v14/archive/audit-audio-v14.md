# Storyloom v13 — Audio Audit για v14 (μόνο έλεγχος, καμία αλλαγή)

Ημερομηνία ελέγχου: 22/12/2026. Αρχείο: `~/workspace/your_files/storyloom-v13/wifi-sensing-v13-en.mp4`
(FULL, 1080×1920, 106.343 s, AAC-LC 48 kHz stereo, 348 kbps μετρημένο / 384k ονομαστικό).
Διαβάστηκαν πρώτα: `report-v13.md`, `script-final.txt` (27 γραμμές / 223 λέξεις), `qc-v13.json`,
`voice-report.json` (49 sentence units), `mix-report.json`, `pre-render-gates.json`, και τοπικά
`timing.json`, `sound-plan.json`, `word_marks-en.json` (223 word marks), `sound_v7.py`, `make_v13.py`.

**Stems:** δεν υπάρχουν τοπικά στο workspace (ούτε voice/bed/cue wav). Υπάρχουν μόνο στο PC
(`F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v13\`, π.χ. `voice-en.wav`, `mix-en.wav`).
Άρα ο διαχωρισμός φωνής/bed/SFX έγινε έμμεσα: word marks + sentence/pause windows + band analysis +
τα stem νούμερα του `mix-report.json`. Καμία λήψη hf.co, κανένα τοπικό ASR model διαθέσιμο
(δεν υπάρχει whisper τοπικά) — το ASR μέρος βασίζεται στο QC ASR (base.en) της καθαρής φωνής και του master.
Το preview έχει **bit-identical ήχο** με το FULL (diff RMS = −400 dB, corr = 1.0): ό,τι ισχύει εδώ ισχύει και εκεί.

**Κανόνας ερμηνείας:** καμία μέτρηση εδώ δεν αποδεικνύει φυσικότητα/hook. Αυτά μένουν gate του Θανάση στο FULL.
Τα νούμερα είναι intelligibility / balance / QC guardrails, με αιτία για κάθε εύρημα.

---

## 1. Συνολική ετυμηγορία

Το master είναι **τεχνικά νόμιμο αλλά ακουστικά άνισο**: integrated loudness σωστό, κανένα clipping,
ASR σχεδόν καθαρό — όμως η φωνή δεν είναι σταθερά μπροστά. Τρία δομικά προβλήματα εξηγούν σχεδόν όλα τα ευρήματα:

1. **Υπερβολική ενέργεια στα μπάσα** (58.6% της ενέργειας κάτω από 200 Hz, 30.4% κάτω από 60 Hz).
   Τρώει headroom, φουσκώνει pause/cue windows, και εξαφανίζεται στο ηχείο κινητού (−6.4 dB απώλεια στη
   phone simulation), αφήνοντας τη φωνή λεπτότερη απ' όσο δείχνει το −14 LUFS.
2. **Οι σχεδιασμένες παύσεις γεμίζουν στο mix.** Στην καθαρή φωνή οι παύσεις είναι σωστές (140–560 ms),
   αλλά στο master πολλές παύσεις έχουν RMS ίσο ή δυνατότερο από την πρόταση πριν (bed duck release +
   cue tails/reverb). Η έμφαση που σχεδιάστηκε με σιωπή δεν ακούγεται ως σιωπή.
3. **Bus compression + limiter δουλεύουν σε κάθε πρόταση.** Σχεδόν κάθε sentence peak είναι ακριβώς
   −1.80 dBFS (το ceiling του `true_peak_limit`). Η φωνή ακουμπάει ταβάνι παντού, ενώ ταυτόχρονα
   οι γραμμές-κλειδιά (thesis L25, ορισμός L5/L6, standard L22) είναι οι πιο ήσυχες σε dialogue band.
   Έμφαση ανεστραμμένη: τα cues και τα μπάσα δυνατά, το νόημα ήσυχο.

Τίποτα από αυτά δεν θέλει ξαναγράψιμο script ή νέα φωνή. Θέλει mix-level διόρθωση στο v14,
με προστασία των καλών: script/φωνή/timing/captions/cue ταυτότητες/bed states μένουν.

---

## 2. Μετρήσεις master (ανεξάρτητη επαλήθευση, ffmpeg ebur128 + loudnorm + python BS.1770)

| Μέτρηση | Τιμή μετρημένη εδώ | QC v13 | Κρίση |
|---|---|---|---|
| Integrated loudness | **−14.11 LUFS** (ebur128 −14.1, loudnorm input −14.17) | −14.10 | ✅ Σωστό για −14 reference (YouTube/Instagram). Απόκλιση +0.11 LU αμελητέα. |
| True peak | **−1.2 dBTP** (ebur128), 4× oversample L −1.21 @10.911 s, R −1.49 @54.699 s | −1.64 | ⚠️ Το QC νούμερο είναι **προ-encode**. Η AAC ανέβασε το peak κατά ~0.44 dB. Ακόμα ασφαλές (≤ −1.0), αλλά το gate μετράει λάθος αρχείο. |
| Sample peak | L −1.22 dBFS @10.911 s, R −1.76 dBFS @12.696 s | −1.76 (μόνο R ουσιαστικά) | ⚠️ Το αριστερό tick ξεπερνάει το ceiling −1.8 κατά 0.58 dB. |
| LRA | **4.94 LU** (low −16.34, high −11.40) | 4.93 | ✅ Εντός gate ≤5.0, αλλά οριακά — και αγοράστηκε με bed +1.5 dB + bus ratio 2.0, δηλαδή συμπιέζοντας τις παύσεις. |
| Short-term (3 s) | max **−9.61 LUFS @43.9 s**, p95 −11.40, p50 −15.08, p10 −16.34, min −17.91 @91.6 s | p10 −16.33 / p95 −11.39 | ⚠️ Spike +4.5 LU πάνω από integrated στο skeleton/wall σημείο. Χαμηλό σημείο 91.6 s (sleep/leave/return) −3.8 LU κάτω. |
| Momentary (400 ms) | max **−6.46 LUFS @43.1 s**, p99 −8.11, p95 −10.41, p50 −15.07, p5 −25.73 | — | ⚠️ +7.6 LU πάνω από integrated. Δεύτερο spike −7.12 @101.8 s (room resonance). |
| Clipping | 0 samples ≥0.99, 0 ≥0.891 (−1 dB), flat factor 0 | clipping 0 | ✅ Κανένα clipping/distortion από κορεσμό. |
| Limiter squash | 4,590 samples > −2.0 dBFS· max run \|x\|>0.8 = 64 samples @101.987 s (R) | — | ⚠️ Όχι clipping, αλλά ο limiter κρατάει την κυματομορφή ψηλά για ~1.3 ms εκεί. |
| DC offset | 0.00032 | — | ✅ Αμελητέο. |
| Stereo correlation | 0.881 | 0.881 | ✅ Καλή mono συμβατότητα στη βάση. |
| L/R balance | R δυνατότερο κατά 0.42 dB RMS | −0.42 | ✅ Μικρό, αλλά βλ. cue pans παρακάτω. |
| Side/mid ενέργεια | 6.38% | 6.39% | ✅ Συντηρητικό πλάτος συνολικά (η φωνή κέντρο). |
| Mono fold | −14.86 LUFS dual-mono, απώλεια **0.75 LU** | 0.43 (άλλη μέθοδος) | ✅ Αποδεκτή απώλεια, καμία ακύρωση φωνής. |
| Φάσμα (ενέργεια) | <60 Hz **30.4%**, 60–200 **28.2%**, 200–500 17.8%, 500–2k 16.4%, 2–4k 3.1%, 4–8k 2.8%, 8–12k 0.2% | low200_share 0.559 | ❌ Το 55.9% του QC επιβεβαιώνεται και είναι χειρότερο με ενέργεια: **58.6% κάτω από 200 Hz**. Dialogue band 300–3400 Hz μόνο −4.95 dB κάτω από το σύνολο σε RMS, δηλαδή η φωνή μοιράζεται το headroom με sub που δεν ακούγεται σε κινητό. |
| Spectral centroid | 520 Hz (energy-weighted) | 2516 Hz (άλλη μέθοδος) | ⚠️ Το QC centroid δεν περιγράφει πού είναι η ενέργεια. Μην το χρησιμοποιείς ως guardrail. |
| AAC φάσμα | 12–16k −38 dB rel, 16–20k −41 dB | — | ✅ Κανένα σκληρό cutoff που να κόβει συριστικά. |

### Phone-speaker simulation (mono, HP 500 Hz / LP 8 kHz, 2nd order)

- Συνολική απώλεια **−6.40 dB RMS** vs mono. Δηλαδή στο ηχείο κινητού το βίντεο ακούγεται
  αισθητά πιο ήσυχο/λεπτό απ' όσο υπόσχεται το −14 LUFS, επειδή το LUFS μετράει και μπάσα που το ηχείο δεν βγάζει.
- Χειρότερες γραμμές σε απώλεια: **L27 −10.65 dB** (toggle/resonance sub), L3 −8.73, L2 −8.30, L14 −7.75.
- Dialogue-band (300–3400 Hz) RMS ανά γραμμή: πιο ήσυχες **L5 −22.59, L25 −22.50, L22 −22.33, L14 −22.29**·
  πιο δυνατές L13 −18.82, L7 −19.09, L12 −19.49. **Spread 3.8 dB** στη ζώνη που καταλαβαίνει το αυτί/κινητό.
  Σε θόρυβο/χαμηλή ένταση, L5/L22/L25 θα χαθούν πρώτες — και είναι ορισμός, standard, thesis.

---

## 3. Πίνακας ευρημάτων (finding → time → severity → evidence → exact fix / proof)

Severity: **S1** = χαλάει κατανόηση/έμφαση σε πραγματική ακρόαση · **S2** = ακούγεται λάθος/άνισο ·
**S3** = μικρό/τεχνικό · **OK** = αποδεδειγμένα σωστό, προστατεύεται.

| # | Finding | Time | Sev | Evidence (μέτρηση) | Exact fix για v14 / proof ότι είναι σωστό |
|---|---|---|---|---|---|
| A1 | Cue tails γεμίζουν τις παύσεις-έμφαση: skeleton/wall | 43.04–44.87 | **S1** | Παύση μετά «skeleton.» RMS −11.48, LUFS −6.31 (mid-pause) — **δυνατότερη από την πρόταση** (−14.79 RMS). Παύση μετά «wall.» −10.61 RMS / −6.87 LUFS. Momentary max όλου του βίντεο −6.46 @43.1, short-term max −9.61 @43.9. | C8 joint_blips −4 dB και decay ώστε να τελειώνει πριν την παύση (tail ≤150 ms μετά το word end)· cue reverb send 0.5→0.25 για C8/C9· στόχος: pause RMS ≥10 dB κάτω από πρόταση. Μην αλλάξεις cue ταυτότητα/χρόνο. |
| A2 | Room resonance πνίγει το payoff και φουσκώνει την επόμενη ερώτηση | 101.06–103.50 | **S1** | Παύση μετά «sensor.» RMS −7.94 / LUFS −7.05 (πιο δυνατό σημείο 10ms RMS όλου του αρχείου: −4.76 @101.68). Η επόμενη πρόταση «So who gets that pattern?» μετράει −10.31 LUFS — όχι επειδή η φωνή είναι δυνατή, αλλά από το sub tail. F0 εκεί μετράει 76 Hz = το resonance, όχι φωνή. | C13 −6 dB, HPF 70 Hz στο cue, decay ολοκλήρωση πριν το 101.96· η ερώτηση πρέπει να μετράει ~−14 LUFS μόνη της. Το payoff κρατάει βάρος από σιωπή πριν, όχι από boom πάνω στη φωνή. |
| A3 | Ripple plant: το field_disturb σκεπάζει την παύση και το «home?» | 3.71–5.99 | **S1** | «ripple.» word LUFS −9.82 (cue+φωνή), παύση μετά RMS −10.12 / LUFS −8.20, ενώ η πρόταση είναι −14.28 RMS. «home?» word −17.02 LUFS — η ερώτηση-διακύβευμα είναι 7 LU κάτω από το ripple boom. Phone loss στη λέξη ripple 11.46 dB. | C1 −3 dB, HPF 80 Hz, tail τέλος πριν το 4.42. Στόχος: «home?» να είναι το δυνατότερο σημείο του hook, όχι το cue. |
| A4 | Breath cue + χαμένο «it.» | 27.73–29.16 | **S1** | Master ASR: deletion «it» (breathing can move **it**). Παύση μετά RMS −12.84 / LUFS −8.81, δυνατότερη από πρόταση (−15.41). C6 stem −12.23 vs target −14, final ST −11.31. Η καθαρή φωνή είχε WER 0.0 — το mix έφαγε τη λέξη. | C6 −3 dB, duck βαθύτερο πάνω στη φωνή (ή μετακίνηση ενέργειας εκτός 300–3400 Hz), tail τέλος πριν το 28.84 («it.» end). Επανέλεγχος ASR master: deletion πρέπει να μηδενιστεί. |
| A5 | «wall» ακούγεται «while» στο master ASR | 44.23–44.76 | **S1** | Master ASR substitution wall→while· καθαρή φωνή σωστή. Εκεί παίζουν ταυτόχρονα C8 tail (A1) + C9 wall_ab πάνω στη λέξη. Word LUFS −11.72 αλλά dialogue-band μολυσμένο από blips. | Λύνεται κυρίως από A1. Επιπλέον C9 −2 dB και έναρξη 30–50 ms **μετά** το word onset ώστε το /w/ να ακουστεί καθαρό. ASR re-check υποχρεωτικό. |
| A6 | Bed pumps up στις παύσεις (duck release) σε όλο το βίντεο | παντού | **S1** | Παύσεις με RMS ≥ πρότασης: μετά L9 alerts (−15.60 vs −15.88), «No microphone.» (−15.95 vs −16.08), «Not your router.» (−15.26 vs −15.34), custom radio (−15.63 vs −16.22), twenty-four regions (−15.76 vs −15.52), «Not your living room.» (−17.56 vs −17.19), presence (−15.24 vs −16.76). Median pause LUFS −25.06 αλλά εύρος −38.4…−6.3 = 32 LU ασυνέπεια. | Duck hold: το bed μένει ducked σε όλη την παύση και ανεβαίνει μόνο μετά την επόμενη πρόταση (release ≥600 ms, όχι μέσα στην παύση). Στόχος μετρήσιμος: κάθε pause RMS 10–16 dB κάτω από την προηγούμενη πρόταση. Αυτό επαναφέρει όλες τις σχεδιασμένες παύσεις χωρίς αλλαγή timing. |
| A7 | Αντίστροφα: νεκρές τρύπες bed | 25.63–26.88, 62.73–64.12, 71.17–72.54, 98.21–99.90, 103.50–103.80 | S2 | Mid-pause LUFS −35.26 (Stand still), −35.00 (training), −38.39 (Why care now), −35.20 (returned changed), −35.11 (who gets). Silence runs <−35 dBFS έως 0.47 s. Το bed σχεδόν εξαφανίζεται εκεί, ενώ αλλού πνίγει (A6). | Bed floor: ελάχιστο επίπεδο bed στις παύσεις περίπου −32…−30 LUFS, ποτέ κάτω. Ίδια διόρθωση με A6 (duck curve με floor+hold), όχι ξεχωριστό patch ανά σημείο. |
| A8 | Thesis/ορισμός/standard είναι οι πιο ήσυχες γραμμές | L25 92.86–96.19, L5 15.57–18.08, L6a 18.30–20.73, L22 80.37–84.42 | **S1** | Sentence LUFS: L25 −16.01 (πιο ήσυχη πρόταση), L5 −15.81, L6a −15.78, L22 −15.74· median −14.40. Dialogue-band: L25/L5/L22 οι τρεις πιο ήσυχες. Το «A camera was never the only way…» — η πρόταση-κλειδί — είναι 1.6 LU κάτω από median και 4.5 LU κάτω από L13. | Sentence-level dialogue levelling πριν το bus: κάθε πρόταση σε dialogue-band στόχο ±1 dB (π.χ. L25/L5/L6a/L22 +1.5…+2 dB, cue-φουσκωμένες όχι). Όχι συνολικό normalize — ανά πρόταση, με προστασία φυσικής δυναμικής μέσα στην πρόταση. |
| A9 | Τελικές λέξεις προτάσεων πέφτουν και χάνονται | 1.96, 14.91, 50.73, 60.53, 70.40, 90.38, 95.83 | S2 | Dialogue-band RMS λέξεων: «you.» (filming you) **−42.87**, «room.» (lab room) −35.05, «seeing?» −32.11, «you.» (off you) −31.43, «weaker.» −31.35, «sleep,» −29.73, «information.» −29.26. Σύγκριση: «Walk» −13.99, «No» −14.58. Το τέλος πρότασης — εκεί που είναι το νόημα — είναι έως 28 dB κάτω από τις δυνατές λέξεις σε dialogue band. | Μερικώς Kokoro sentence-unit drop-off (προστατεύεται η φωνή, δεν αλλάζει). Mix fix: levelling A8 + bed duck A6 θα αναδείξουν τα τέλη. Αν μείνει, ήπιο upward expansion μόνο σε word-final windows — ποτέ DSP στη φωνή συνολικά χωρίς ακρόαση Θανάση. |
| A10 | Limiter ceiling σε κάθε πρόταση | παντού | S2 | 47/49 προτάσεις peak −1.72…−1.83 dBFS. Αιτία στον κώδικα: voice→−16 LUFS, bus comp ratio 2.0 threshold −15, iterate loudness→−14 με lookahead limiter −1.3, μετά true-peak limit −1.8 (`sound_v7.py:145-166`). Η φωνή δεν έχει κορυφές — έχει ταβάνι. | Μείωσε bus drive: στόχος limiter GR μόνο σε cue spikes, όχι σε κάθε πρόταση. Πρακτικά: HPF sub (A11) + cue trims (A1–A3) ελευθερώνουν headroom· μετά ξαναμέτρα πόσα sentence peaks ακουμπάνε ceiling. Στόχος <10/49. |
| A11 | Sub/bass υπερβολή, διπλομέτρημα στον κώδικα | παντού, χειρότερα 35–70 s | **S1** | 58.6% ενέργεια <200 Hz· 35–70 s: 38.3% <60 Hz. Κώδικας: bed sum target −28.5 LUFS, αλλά το sub stem προστίθεται **δύο φορές** (μία στο loop, μία `+ sub*0.55`, `sound_v7.py:92-95`), duck sub μόνο 0.30. Phone loss −6.4 dB. | Αφαίρεσε το διπλό sub (κράτα μία συνεισφορά), HPF 60–80 Hz σε bed+cues (όχι φωνή), στόχος low200 share ≤0.35. Αυτό μόνο του δίνει headroom για A8/A10 χωρίς να ανέβει το LUFS. |
| A12 | Reflection ticks ξεπερνούν ceiling, σκληρά HF transients | 10.91, 12.16, 12.69 | S2 | Sample peak όλου του αρχείου L −1.22 @10.911 (tick πριν το «walls.» 11.135)· jumps >0.8 @10.91/12.16· R peak −1.76 @12.696. C3 target −16 αλλά final ST −13.46. | C3 −3 dB, soft attack 3–5 ms / lowpass στα ticks. Τα ticks πρέπει να ακούγονται ως επιφάνειες, όχι ως clicks πάνω από τη φωνή. |
| A13 | Region-count ticks σκληρά πάνω στο «twenty-four body regions» | 53.66–54.61 | S2 | Jumps έως 1.34 (max όλου του αρχείου @54.382), 33 jumps >0.8 συγκεντρωμένα 53.66–54.61 και 104.99–105.10. C10 centroid stem 7857 Hz, HF ticks πάνω σε consonants. «regions.» dialogue-band −27.20 (ήσυχο τέλος). | C10 −3 dB, attack soften, ίσως ticks μόνο στα κενά μεταξύ λέξεων. Ο αριθμός 24 πρέπει να ακούγεται από τη φωνή, τα ticks είναι συνοδεία. |
| A14 | Toggle click: χαμηλό LUFS αλλά βίαιο transient, δεξιά μόνο | 104.996–105.10 | S2 | C14 target −9, stem −15.70, final ST −18.62 (9.6 LU κάτω από target) — αλλά sample jumps 0.87–1.24 μόνο στο R @104.996/105.009/105.086/105.099, δηλαδή 4 clicks μέσα στο «switch?». Pan 0.5 + side widening ×2.30. Σε mono/phone το click χάνει σώμα και μένει τσίμπημα. | Κέντραρε (pan ≤0.2), σώμα 800 Hz–2 kHz αντί για καθαρό HF click, ένα click στο word onset αντί για σειρά. Στόχος final ST ~−14, peak jump <0.4. |
| A15 | Cue target misses συστηματικά (η μέτρηση κρύβει το πρόβλημα) | C2, C12, C13, C14 | S2 | Stem ST vs target: C2 −11.08 vs −6, C12 −14.89 vs −10.5, C13 −3.74 vs −6, C14 −15.70 vs −9. Αιτία: cue calibrated μόνο του, μετά duck 0.88×, reverb, bus comp/limiter· και `stem_st_lufs` μετράει **όλο το music stem** σε 2 s window (max), όχι το cue. | Στο v14 μέτρα cue μόνο του **μετά** από duck/bus, στο τελικό master window του word. Αλλιώς τα targets είναι διακοσμητικά. |
| A16 | Body thump σχεδόν μόνο sub — αόρατο σε κινητό | 7.515 | S3 | C2 window 85.7% ενέργεια <200 Hz, centroid 135 Hz, final ST −12.91 vs target −6. Σε phone simulation το thump πρακτικά δεν υπάρχει. | Πρόσθεσε 150–400 Hz σώμα στο thump ή αποδέξου το ως headphone-only accent και κατέβασέ το. Μην το κυνηγάς με gain. |
| A17 | Alert chime δυνατό και δεξιά | 31.84–32.40 | S3 | «alerts.» word −9.42 LUFS, cue window L/R −18.36/−11.05 (7.3 dB δεξιά), παύση μετά −14.72 LUFS. Pan 0.55 × side widening 2.30. | Pan 0.55→0.3, −2 dB. Το chime είναι ειδοποίηση, όχι πρωταγωνιστής. |
| A18 | Footsteps τρώνε την παύση μετά το Walk | 22.50–24.04 | S3 | Παύση μετά «Walk across the room.» RMS −13.28 vs πρόταση −13.97 — καμία ανάσα πριν το «pattern jumps». C5 final ST −12.17 vs target −14. | C5 −2 dB, footsteps να τελειώνουν στο word end του «room.» |
| A19 | HUD stage αλλαγές έως ~1 s αργά | 7.515→8.0, 16.421→17.0, 72.807→73.0, 101.058→102.0 | S2 | `hud_dialogues` γράφει 1 dialogue ανά ακέραιο δευτερόλεπτο· τα stages (BODY/MEASURER/STANDARD/ROOM SENSOR + 100%) εμφανίζονται στο επόμενο ολόκληρο δευτερόλεπτο, όχι στη λέξη. Το «sensor» 100% έρχεται 0.94 s μετά τη λέξη — συνεπές με το REA word-sync miss sensor (10/11). | Σπάσε τα HUD dialogues στα anchor times (stage change = νέο dialogue στο anchor, percent μπορεί να μένει 1 s). Καμία αλλαγή σε κείμενο/στυλ HUD. |
| A20 | Τέλος χωρίς fade to zero | 105.61–106.343 | S3 | Μετά το «switch?» (word end 105.611) tail RMS −20→−30 dB, τελευταίο sample L −0.0034 / R +0.0083, last 1 ms max 0.012 (−38 dB). Δεν υπάρχει afade στο encode. Σε loop/stop μπορεί να ακουστεί μικρό click. Επίσης voice group end 105.493 ≠ word end 105.611 — το tail μετράει από λάθος σημείο. | Fade-out 200–300 ms στο τέλος του mix (μετά το 106.0), τελευταίο sample = 0. Κράτα το 0.85 s resolve hold. |
| A21 | Αρχή: bed swell πριν το «Wait.» | 0.00–0.176 | S3 | Πρώτο sample ~0 (κανένα click ✅), αλλά RMS ανεβαίνει −35.95→−18.22 στα πρώτα 150 ms πριν τη λέξη (0.176). Hook word καθυστερεί 176 ms με bed από κάτω. | Προαιρετικό: trim lead-in ώστε «Wait.» ~80–100 ms, ή bed fade-in κάτω από τη λέξη. Μικρό — μόνο αν δεν πειραχτεί timing αλλού. |
| A22 | QC true-peak gate μετράει pre-encode αρχείο | — | S3 | QC TP −1.64, master AAC −1.2. Gate ≤−1.0 περνάει ακόμα, αλλά με 0.44 dB ψευδή ασφάλεια. | Στο v14 μέτρα TP/LUFS **στο τελικό mp4** μετά το AAC, ceiling pre-encode −2.0 dBTP για περιθώριο. |
| A23 | LRA gate αναγκάζει συμπίεση παύσεων | — | S2 | LRA 5.4→4.93 αγοράστηκε με bed +1.5 dB + ratio 2.0 (report-v13). Δηλαδή το gate τιμωρεί ακριβώς τις σχεδιασμένες παύσεις που θέλει το script. | Απόφαση Θανάση: είτε LRA gate ≤5.5 για shorts με σχεδιασμένες παύσεις, είτε κράτα 5.0 και αποδέξου A6/A10. Μην ξαναγοράσεις LRA με bed gain. |
| OK1 | Integrated −14.11 LUFS, LRA 4.94, corr 0.881, mono loss 0.75 LU | όλο | OK | Επαληθεύτηκαν ανεξάρτητα (ebur128/loudnorm/python συμφωνούν ±0.06 LU). | Προστατεύεται. Στόχος v14 ίδιο −14.0±0.3, με dialogue μπροστά αντί για sub. |
| OK2 | Κανένα clipping, DC, ή AAC cutoff | όλο | OK | 0 samples ≥0.99, DC 0.00032, φάσμα ζωντανό έως 20k. | Προστατεύεται. |
| OK3 | ASR intelligibility καθαρής φωνής τέλεια, master σχεδόν | όλο | OK | Voice WER 0.0 (223/223)· master WER 0.009 (1 sub wall, 1 del it — και τα δύο από mix, βλ. A4/A5). Confusables ripple/CSI/MIT/Wi-Fi/2025/IEEE 802.11bf/gateways/occupancy/skeleton σωστά στην καθαρή φωνή. | Script/φωνή/respellings δεν πειράζονται. Τα 2 master λάθη διορθώνονται στο mix. |
| OK4 | Captions sync ακριβές | όλο | OK | ASS από exact word marks, ένα dialogue ανά λέξη, highlight στη λέξη, captions = script 226/226 tokens. Κανένα soft subtitle stream. | Προστατεύεται αυτούσιο. Μόνο HUD timing (A19) αλλάζει. |
| OK5 | Cue έναρξη = word onset | 14/14 cues | OK | Κάθε cue start = anchor word start (π.χ. C14 104.996 = «switch?» start, C8 42.488 = «skeleton.» start). Καμία αιτιώδης απόκλιση έναρξης. | Προστατεύεται. Τα προβλήματα είναι level/tail/pan, όχι sync έναρξης. |
| OK6 | Σχεδιασμένες παύσεις σωστές στην πηγή | 49 προτάσεις | OK | Pause design 140–560 ms, word gaps έως 0.726 s (return→A), κανένα overlap λέξεων, 126.9 wpm. | Timing δεν πειράζεται. Το mix πρέπει να τις αφήσει να ακουστούν (A6). |
| OK7 | Bed states/ταυτότητες και declared silences | 6 states, 14 cues | OK | Intro/calm/tension/outro/theme/outro στα σωστά meaning turns· stem LUFS −23.06…−28.11. Tension bed (−23.06) είναι το δυνατότερο — συνεπές με lab section, αλλά συνεισφέρει σε A1/A5. | States/γεωγραφία προστατεύονται· αλλάζει μόνο duck/floor/HPF. |

---

## 4. Ανά γραμμή (line LUFS στο master, dialogue-band RMS, phone loss)

Line LUFS περιλαμβάνει cues/bed μέσα στη γραμμή — γι' αυτό L2/L13/L27 φαίνονται δυνατές (cue tails, όχι φωνή).

| Line | Time | LUFS | Dialogue-band RMS | Phone loss | Σχόλιο |
|---|---|---|---|---|---|
| L1 Wait/router seeing | 0.00–2.40 | −14.81 | −20.04 | 4.80 | «seeing?» τέλος ήσυχο (A9) |
| L2 ripple/home | 2.82–5.78 | −11.93 | −20.24 | 8.30 | Φουσκωμένη από C1· «home?» −17.02 word |
| L3 no camera/body | 6.05–9.70 | −13.93 | −21.90 | 8.73 | Thump sub (A16) |
| L4 bounces list | 10.08–15.23 | −14.20 | −20.12 | 5.42 | Ticks ceiling (A12)· «you.» −31.43 dband |
| L5 receiver/pattern | 15.57–18.08 | −15.81 | **−22.59** | 6.16 | Πιο ήσυχη dialogue γραμμή (A8) |
| L6 CSI name | 18.30–22.04 | −14.68 | −21.18 | 5.98 | L6a −15.78· «CSI.» δυνατό −12.14 ✅ έμφαση σωστή |
| L7 walk/jumps | 22.50–25.29 | −12.90 | −19.09 | 6.37 | Footsteps τρώνε παύση (A18) |
| L8 stand still/breathing | 25.63–28.74 | −13.66 | −19.60 | 4.65 | «it.» χαμένο στο ASR (A4)· νεκρή παύση πριν (A7) |
| L9 gateways/alerts | 29.16–32.40 | −13.48 | −20.53 | 5.70 | Chime δεξιά/δυνατό (A17)· «gateways» −18.13 word |
| L10 no lens/mic/pattern | 32.68–36.91 | −14.71 | −20.50 | 6.27 | «No» δυνατά ✅· παύση μετά microphone γεμάτη |
| L11 how far | 37.47–39.10 | −14.78 | −20.84 | 6.24 | Re-hook σωστό επίπεδο |
| L12 MIT/skeleton | 39.44–43.04 | −12.74 | −19.49 | 5.30 | «MIT,» −15.75 word· skeleton cue spike (A1) |
| L13 wall/nothing | 43.28–46.08 | **−11.53** | −18.82 | 5.80 | Πιο δυνατή γραμμή — από cues, όχι φωνή (A1/A5) |
| L14 not router/weaker | 46.50–51.15 | −15.31 | −22.29 | 7.75 | «weaker.» −21.41 word LUFS, τέλος χάνεται |
| L15 twenty-four regions | 51.65–55.21 | −13.98 | −21.14 | 6.82 | Ticks σκληρά (A13) |
| L16 three/three | 55.49–58.73 | −13.52 | −21.19 | 7.21 | «receivers» cue C11 LF βαρύ |
| L17 lab room/living room | 59.15–62.45 | −15.09 | −20.31 | 5.61 | «room.» τέλη −35.05/−29.03 dband |
| L18 training/placement/access | 62.73–67.23 | −14.98 | −20.73 | 5.27 | Νεκρή παύση training (A7) |
| L19 so no/not filming | 67.53–70.61 | −14.98 | −20.58 | 5.43 | «you.» −42.87 dband — χειρότερο τέλος (A9) |
| L20 why care/standard | 71.17–76.77 | −15.17 | −21.59 | 6.12 | «now?» −28.30 dband· stamp C12 υπό target |
| L21 presence/picture | 77.05–80.09 | −15.36 | −21.30 | 6.16 | Παύση μετά δυνατότερη από πρόταση (A6) |
| L22 IEEE 802.11bf | 80.37–84.42 | −15.74 | −22.33 | 7.20 | Όνομα-κλειδί ήσυχο (A8)· «IEEE» −18.50 word |
| L23 wellness/security/occupancy | 84.88–88.55 | −15.27 | −21.52 | 7.27 | Λίστα επίπεδη, χωρίς cue (declared) — levelling θα βοηθήσει |
| L24 sleep/leave/return | 88.89–92.30 | −15.26 | −21.24 | 5.79 | Short-term min 91.6 s εδώ· «sleep,» ήσυχο |
| L25 camera never only way | 92.86–96.19 | **−16.01** | −22.50 | 6.15 | Thesis = πιο ήσυχη πρόταση (A8) |
| L26 ripple returned/sensor | 96.57–101.58 | −14.78 | −21.66 | 7.26 | Resonance tail (A2)· HUD 100% αργά (A19) |
| L27 who gets/controls switch | 101.96–105.49 | −12.45 | −22.50 | **10.65** | LUFS φουσκωμένο από sub· dialogue ήσυχο· click R (A14) |

**Emphasis verdict:** σωστή έμφαση μόνο σε «CSI.» (+2.3 LU πάνω από median), «No»×3, «Walk».
Ανεστραμμένη σε thesis L25, standard L22, home?/seeing?/now? (ερωτήσεις με ήσυχα τέλη),
και σε όλα τα cue-φουσκωμένα σημεία όπου το δυνατότερο πράγμα δεν είναι η λέξη αλλά το εφέ.
F0/intonation δεν μετρήθηκε αξιόπιστα από το master (bed/cue μόλυνση, π.χ. 76 Hz στο resonance) —
η προσωδία κρίνεται μόνο με αυτί στο FULL, όπως ήδη δηλώνει το report-v13.

**Sync verdict:** voice↔captions ακριβές (word marks), cue έναρξη↔λέξη ακριβές, bed turns στα meaning turns.
Μόνη απόκλιση: HUD stage/100% έως 0.94 s αργά (A19) και cue **tails** που συνεχίζουν μέσα σε παύσεις/επόμενες
λέξεις (A1–A4, A18) — δηλαδή sync έναρξης σωστό, sync λήξης λάθος.

**Stereo/mono verdict:** βάση υγιής (corr 0.881, mono −0.75 LU). Προβλήματα τοπικά από pan×widening:
C1 R +4.6 dB, C7 R +7.3 dB, C14 R-only clicks, C8/C9/C12 L +3…3.9 dB. Σε mono αυτά τα cues αλλάζουν
χαρακτήρα· σε κινητό τα sub cues (C2/C13/C1) εξαφανίζονται και μένει μόνο η φωνή πιο ήσυχη.

**Start/end verdict:** αρχή χωρίς click, μικρό bed swell πριν το hook (A21). Τέλος με resolve hold σωστής
διάρκειας αλλά χωρίς fade to zero (A20). Κανένα απότομο κόψιμο φωνής.

---

## 5. Προτεινόμενη σειρά διόρθωσης v14 (mix μόνο, με προστασία καλών)

1. **Sub/HPF πρώτα** (A11): ένα sub, HPF 60–80 Hz bed+cues, low200 ≤0.35. Ελευθερώνει headroom για όλα τα υπόλοιπα.
2. **Duck με hold+floor** (A6/A7): παύσεις 10–16 dB κάτω από πρόταση, bed floor −32…−30 LUFS. Επαναφέρει σχεδιασμένες παύσεις.
3. **Cue trims/tails** (A1–A5, A12–A14, A17, A18): C8 −4, C13 −6, C1/C6/C3/C10 −3, C9/C7/C5 −2 dB· tails τελειώνουν πριν παύση/επόμενη λέξη· ticks/click soften+κέντρο.
4. **Sentence dialogue levelling** (A8/A9): ±1 dB dialogue-band ανά πρόταση, L25/L5/L6a/L22 επάνω.
5. **Bus ελαφρύτερο** (A10): limiter μόνο σε spikes· sentence ceiling hits <10/49.
6. **HUD split στα anchors** (A19), **end fade** (A20), **TP gate στο τελικό mp4** (A22, ceiling −2.0 pre-encode).
7. **Επαλήθευση v14:** ASR master WER στόχος 0.0 (wall/it πίσω), pause RMS table, phone loss στόχος ≤4 dB,
   momentary max ≤−9 LUFS, short-term max ≤−11, dialogue spread ≤2 dB. Μετά αυτί Θανάση στο FULL — αυτό είναι το gate.

Ανοιχτή απόφαση για Θανάση: LRA gate (A23). Και επιβεβαίωση ότι τα stems στο PC είναι διαθέσιμα για το v14 mix
(τοπικά δεν υπάρχουν· χωρίς stems, οι διορθώσεις γίνονται μόνο από κώδικα/ξανα-mix στο PC).

*Μέθοδος: ffmpeg ebur128/loudnorm/astats, python (numpy/scipy) BS.1770 K-weighted momentary/short-term/integrated,
sentence/line/word windows από voice-report + word marks, pause windows, band/Welch analysis, derivative click scan,
4× oversample true peak, mono/phone simulation, ανάγνωση sound_v7.py/make_v13.py για αιτίες. Καμία αλλαγή σε βίντεο/κώδικα.*
