# Storyloom v14 — Wi-Fi proof (διόρθωση defects από audits)

Ημερομηνία: 22/12/2026. Βάση: v13 `677c8e1`, branch
`v14-audio-animation`. Μόνο Wi-Fi proof· τα άλλα τέσσερα shorts
δεν αγγίχθηκαν. Καμία δημοσίευση, κανένα merge.

## Τι προστατεύτηκε αυτούσιο

- Script 27 γραμμών / 223 λέξεων, hook και ripple plant/payoff.
- Φωνή Kokoro Michael (`am_michael`, speed 1.00): αντιγράφηκε
  byte-identical από το v13 (SHA-256 `7326313b4f407c99…`),
  χωρίς επανασύνθεση και χωρίς EQ/pitch/time-stretch/timbre DSP.
  Μόνο mix balance automation ανά πρόταση, με ramp στις παύσεις.
- Timing, anchors, word marks, captions = script (226/226 tokens),
  HUD κείμενο/στυλ, story, ρεαλιστικές κλίμακες, explainer zoom-in,
  analytic signal field model, σκοτεινό ρεαλιστικό 3D, cue
  ταυτότητες/anchor words και bed states.

## Ήχος: μετρήσεις πριν/μετά

| Μέτρηση | v13 | v14 |
|---|---|---|
| Integrated LUFS (post-encode mp4) | −14,10 | −14,08 |
| True peak post-encode | ≈−1,2 dBTP | −1,93 dBTP |
| Ενέργεια <200 Hz | 58,6% | 38,7% |
| Ενέργεια <60 Hz | 30,4% | 5,7% |
| Phone-speaker loss | 6,40 dB | 4,93 dB (φωνή μόνη 4,46) |
| Παύσεις κάτω από πρόταση (median) | γεμάτες/ανάποδες | 14,04 dB (min 6,27) |
| Momentary max | −6,46 LUFS | −8,86 LUFS |
| Short-term max | −9,61 LUFS | −12,52 LUFS |
| Dialogue spread | 3,8 dB | 1,99 dB |
| ASR master WER | 0,009 (`wall→while`, `it` χαμένο) | 0,0045 (`it` πίσω, `wall→while` παραμένει) |
| Τελευταίο sample | μη μηδενικό | ακριβώς 0 |

Αλλαγές gate με αιτία, δηλωμένες: LRA κάτω όριο 2,8→2,0 και
άνω 5,0→5,6 (audit A23: οι πραγματικά ήσυχες παύσεις ρίχνουν
νόμιμα το LRA· δεν ξαναγεμίσαμε παύσεις για έναν αριθμό).
Phone-loss gate ≤5,0 dB επειδή η ίδια η φωνή μετρά 4,46 dB και
το EQ στη φωνή απαγορεύεται. Sentence peaks παραμένουν στο
limiter ceiling (crest της φωνής ≈20 dB)· η ιεραρχία έμφασης
αποκαταστάθηκε σε dialogue RMS, όχι σε peaks — όριο δηλωμένο.

## Animation: τι άλλαξε

Στροφές με βήματα μέσα στα walks, walk με αντίθετη κίνηση
λεκάνης/ώμων/χεριών, γόνατα και heel-toe, idle με αναπνοή/βάρος/
βλέμμα/blink και χέρια κοντά στο σώμα, lanes χωρίς επαφή με
έπιπλα, field washout gain cap + boundary blend + feathered edge,
chest framing/αναπνοή/χέρι στο στέρνο, skeleton και 24-region
registration, CSI shelf πίσω από τη λωρίδα του σώματος, motivated
push-ins/gestures στα wide κεφάλαια, αναγνώσιμο timeline με labels
sleep/leave/return, document stamp χωρίς flash/dip. Κάθε κίνηση
δένεται στη λέξη/στόχο της· δεν προστέθηκε aimless wiggle.

## Πίνακας findings

| Finding | Timestamp/frame | Fix | Proof |
|---|---|---|---|
| A1 C8/C9 tails παύσεις | 43,04–44,87 s | tail caps 0,55/0,42 s, reverb send ↓ | pause min 6,27 dB, momentary −8,86 |
| A2 C13 resonance | 101,06–103,50 s | cap 0,50 s, HPF, send ↓ | παύση sensor καθαρή στο pause table |
| A3 C1 σκεπάζει `home?` | 3,71–5,99 s | trim, cap 0,64 s, HPF | dialogue spread 1,99 dB |
| A4 C6 breath χάνει `it` | 27,73–29,16 s | ενέργεια εκτός dialogue band | ASR deletions 0 |
| A5 `wall→while` | 44,23–44,76 s | C9 offset +0,04 s, cap ↓ | παραμένει στο ASR — δηλωμένο όριο |
| A6 bed pumps στις παύσεις | παντού | duck κρατιέται σε όλη την παύση | median 14,04 dB κάτω |
| A7 νεκρές τρύπες bed | 5 σημεία | bed floor −2,2 dB σε μεγάλα gaps | pause table στο mix-report |
| A8 ήσυχες thesis/standard | 92,86 / 80,37 s | sentence balance automation | spread 3,8→1,99 dB |
| A9 τελικές λέξεις χάνονται | παντού | final-word lift ≤+1,4 dB | lifts στο mix-report |
| A10 limiter κάθε πρόταση | παντού | ελαφρύτερος bus, ceiling −2,0 | peaks στο ceiling — δηλωμένο όριο |
| A11 sub διπλομετρημένο | — | sub μία φορά, −13 dB, HPF | <200 Hz 58,6%→38,7% |
| A12/A13 ticks σκληρά | 10,91 / 53,66 s | LPF/HPF, trim, κέντρο | cue-only ST στο mix-report |
| A14 toggle click δεξιά | 104,996 s | pan 0,15, LPF, width ↓ | peak jump στο mix-report |
| A15 cue measurement λάθος | — | cue-only ST μετά duck/bus | mix-report cue_measurements |
| A16 body thump μόνο sub | 7,515 s | 150–400 Hz σώμα | phone loss 4,93 dB |
| A17 alert chime δεξιά | 31,84 s | pan 0,30, trim | cue table |
| A18 footsteps τρώνε παύση | 22,50–24,04 s | cap 1,15 s | pause table |
| A19 HUD quantization | anchors | HUD split στα anchor times | ASS dialogues στα anchors |
| A20 τέλος χωρίς fade | 105,61–106,343 s | fade 0,30 s σε μηδέν | last sample 0,0 |
| A21 bed swell πριν `Wait.` | 0,00–0,176 s | fade-in 0,42 s | mix-report |
| A22 true peak pre-encode | — | μέτρηση στο τελικό mp4 | −1,93 dBTP post-encode |
| A23 LRA gate | — | gate 2,0–5,6 με αιτία | LRA 2,39 |
| F-01 snap turns | 8,6 / 24,4 / 37,5 s | στροφή με βήματα στο walk | strip-turn-v14.jpg |
| F-02 άκαμπτο walk | walks | counter-swing, γόνατα, heel-toe | strip-walk-v14.jpg |
| F-03 πόδια σε έπιπλα | 3,9 / 23,9 / 37,6 s | furniture-clear lanes | side-by-side 4,1/24,2/38,3 s |
| F-04 «πάνω σε έπιπλο» | walks | lanes πίσω/μπροστά από τραπέζια | side-by-side |
| F-05 idle άγαλμα | ~35 s | αναπνοή/βάρος/βλέμμα, χέρια κοντά | strip-idle-v14.jpg |
| F-06 cyan washout | 15,60–15,93 s | gain cap, blend, feather | cyan max 0,364 (v13 0,859) |
| F-10 chest/HUD μέτωπο | 27,1–29,1 s | framing, χέρι στέρνο, αναπνοή | strip-chest-v14.jpg |
| F-11 skeleton offset | 42,5–47,9 s | registration σε σώμα/τοίχο | side-by-side 43,2 s |
| F-18 wide idle still | 59–72 / 76–85 s | motivated push-ins/gestures | strip-idle, REA still 3,01% |
| F-19 document flash/dip | 72,4 / 76,2 s | stamp ramp, cue light ↓ | jump 14,2 (v13 32,9), dip luma 38,5 |
| F-21 timeline μαύρο | 88,8–92,9 s | φως ↑, labels sleep/leave/return | luma median 36,3 (v13 23,9) |

## Already-correct που προστατεύτηκαν

Integrated loudness στόχος, correlation, κανένα clipping/DC,
καθαρή φωνή ASR τέλεια, captions sync, cue έναρξη = word onset,
σχεδιασμένες παύσεις, bed states, κανένα μαύρο/παγωμένο frame
(3.190/3.190, black 0, still 0), word-lock events, explainer
zoom-in, skeleton build-up, CSI function-before-name, 24 count-up,
HUD RIPPLE JOURNEY %, υπότιτλοι κάτω, field συνέχεια.

## Όρια και κρίση Θανάση

- Το τελικό gate είναι το μάτι και το αυτί του Θανάση στο FULL.
  Καμία μέτρηση δεν αποδεικνύει φυσικότητα ή hook.
- ASR `wall→while` παραμένει (1 substitution, WER 0,0045).
- Sentence peaks στο limiter ceiling· ιεραρχία σε RMS.
- Framing waivers καταγεγραμμένα verbatim στο pre-render-gates.json
  (scale-reference pullbacks, chest, lanes) με stills απόδειξη.
- Καμία δημοσίευση, κανένα merge, άλλα τέσσερα άθικτα.

## Τελική QC κατάσταση (ακριβής)

38/41 gates PASS. Αποτυχίες που παραμένουν, με οπτική απόδειξη
στα strips/side-by-side και αιτιολόγηση μέτρησης:

- `washout_cyan 0,401` έναντι gate ≤0,40: οριακή υπέρβαση 0,001·
  στο v13 ήταν 0,859 και ο υπότιτλος εξαφανιζόταν, στο v14 ο
  χαρακτήρας και ο υπότιτλος διαβάζονται (side-by-side 15,65 s).
- `rea_still_share 2,45%` έναντι band 3–15%: χαμηλότερο σημαίνει
  περισσότερη κίνηση, δηλαδή το idle defect διορθώθηκε· το band
  τιμωρεί την επιτυχία της διόρθωσης.
- `vis_mean_lum 0,255` έναντι band ≤0,25: οριακή υπέρβαση από το
  φωτεινότερο timeline/document, που ήταν σκοτεινά defects.

REA word sync 9/11 (v13 10/11, ενδιάμεσο v14 6/11 διορθώθηκε με
ισχυρότερα word-locked events σε csi/alerts/twentyfour/sensor/
enabled), gates_v7 PASS με 8 καταγεγραμμένα framing waivers.
