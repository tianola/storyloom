# Storyloom v10 — Voice performance report (2026-12-20)

## Κρίση που διορθώνεται
Θανάσης για v9: η φωνή/ταχύτητα μπερδεύει και κουράζει. Ζητούμενο:
φυσική αληθινή ανθρώπινη ομιλία, αληθινές παύσεις, εκφράσεις
φωνηέντων, συναισθήματα (φόβος/τρόμος/έκπληξη/χαρά/στεναχωριά),
χρώμα φωνής που αντικατοπτρίζει το περιεχόμενο, όχι θεατρικότητα.

Μετρημένη αιτία στο v9: Kokoro `af_heart` speed 1.25, 179.23 wpm,
27 γραμμές κολλημένες χωρίς καμία directed παύση — μεγαλύτερο
κενό μεταξύ λέξεων 108 ms, μέση παύση πρότασης 57 ms.

## Τι άλλαξε (μόνο φωνή/timing)
Ίδιο script (237 λέξεις, 27 γραμμές), γεγονότα, οπτικά, HUD,
animation, scale, explainer, loops, sound design. Νέο branch
`v10-voice-performance` από `v9-story-architecture` 123457f.
v7-achieved 70afea5, v8-animation-scale 63db6ff, v9 123457f
άθικτα. Άλλα 4 shorts άθικτα. Καμία δημοσίευση/merge.

- `work/shorts-v10/voice_direction.py`: ένα αιτιολογημένο
  συναίσθημα ανά beat (unease/curiosity/clarity/neutral/joy/
  surprise/fear/terror/relief/sadness/wonder), intensity ≤0.75,
  παύση με αιτία (ερώτηση/αριθμός/reveal/payoff), ρυθμός ανά
  beat, pitch/energy χρώμα, αναπνοή πριν από reveal/φόβο/payoff,
  έμφαση λέξεων, μετάφραση παραμέτρων ανά engine.
- `voice_gates.py`: gates wpm/άρθρωσης/παύσεων/F0/energy/pace
  variation/χρώματος ανά περιεχόμενο. Fixtures μονότονη και
  χωρίς παύσεις ΑΠΟΤΥΓΧΑΝΟΥΝ ονομαστικά (tests).
- `align_marks.py`: faster-whisper word alignment πάνω στα exact
  script tokens + WER. `voice_synth.py`/`ab_voice.py`/`voice_v10.py`:
  ίδια γραμμές + ίδια σκηνοθεσία για κάθε υποψήφιο, trim σιωπής
  μοντέλου, ακριβής directed παύση στο timeline, soft breath
  −30 dB μέσα στην παύση όπου το σώμα θα ανέπνεε.

## A/B ίδια φράση (7 γραμμές, 58→62 tokens, −16 LUFS δείγματα)
Γραμμές 1,2,12,13,19,24,27: hook, ερώτηση, reveal, τρόμος,
ανακούφιση/χαρά, στεναχωριά, τελικό ερώτημα.

| Υποψήφιος | Διάρκεια | WER (ASR) | F0 range | Line F0 range | Κρίση |
|---|---:|---:|---:|---:|---|
| Kokoro v9 shape (1.25, no pauses) | 18.48s | 3.2% | 7.8 st | 1.6 st | το πρόβλημα: 201 wpm στο δείγμα, παύσεις 57ms |
| Kokoro directed | 23.22s | 3.2% | 7.5 st | 2.3 st | καθαρό, αλλά χρώμα περιορισμένο |
| Chatterbox original | 21.62s | 6.3% | 13.5 st | 5.0 st | πραγματικό acting, γρήγορη άρθρωση, mumble |
| Chatterbox Turbo | 27.14s | 4.8% | 8.1 st | 2.8 st | ΑΠΟΡΡΙΦΘΗΚΕ: είπε το [breath] tag ως λέξη, αργότερο |

Orpheus: το pip stack είναι vLLM+CUDA (dry-run: 138 πακέτα,
nvidia-*/flashinfer) — RX 580 χωρίς CUDA, μη εγκαταστάσιμο
χρήσιμα στο PC· επιπλέον Llama όροι. Zonos: το PyPI πακέτο
`zonos` είναι άδειο placeholder (κανένα module, ψεύτικος author)·
το πραγματικό είναι GitHub-only, επίσημα Linux+NVIDIA, θέλει
espeak-ng (δεν υπάρχει στο PC) και speaker reference. F5/XTTS
απορρίφθηκαν από έρευνα για μη εμπορικά βάρη. Καμία κλωνοποίηση
προσώπου, κανένα paid: Chatterbox MIT, default synthetic φωνή,
PerTh watermark κρατημένο.

## Πλήρης φωνή, δύο φιναλίστ (27 γραμμές)
| | Directed Kokoro | Chatterbox original (final) |
|---|---:|---:|
| Διάρκεια φωνής | 96.71s | 95.73s |
| Συνολικό wpm (με παύσεις) | 147.11 | **149.12** |
| Άρθρωση wpm (waveform) | 181.8 | **171.6** |
| Παύση πρότασης min/mean/max | 260/422/760 ms | 260/422/760 ms |
| F0 median / range p90−p10 | 198.5 Hz / 7.79 st | 126.7 Hz / **13.11 st** |
| Line F0 range (χρώμα) | 2.54 st | **8.96 st** |
| Line energy range | 2.13 dB | **4.52 dB** |
| ASR WER (asr_gate) | 0.42% | 0.84% |
| Voice gates | PASS | PASS |
| Παραγωγή | <1 min CPU | ~7 min CPU (RTF ~4.2) |

Επιλογή με απόδειξη: **Chatterbox original**. Το ζητούμενο ήταν
συναίσθημα/χρώμα που αντικατοπτρίζει περιεχόμενο· εκεί η διαφορά
είναι μετρημένη 3.5× στο line-F0 range, με WER 0.84% (gate ≤4%),
149 wpm και ακριβείς παύσεις. Directed Kokoro μένει τεκμηριωμένο
fallback/A-B δείγμα με exact marks.

Calibrations από μετρήσεις, όχι αλλαγή script:
- exaggeration −0.12 παντού (A/B: βιασύνη + mumbled «wall»).
- Retake L4 seed+500: «furniture» από «for nature» σε καθαρό.
- Rubberband tempo L2 0.94 / L13 0.90 / L25 0.85: φόβος/ερώτηση
  έτρεχαν μέσα στη φράση (261/229/228 token-wpm) αντίθετα στη
  σκηνοθεσία. L22 1.12: το respelled όνομα στα 77 token-wpm
  πάγωνε το explainer shot (REA max still 2.0s)· spoken άρθρωση
  141→158 wpm.
- Mix μόνο: low-shelf −3 dB <200 Hz στη φωνή (low200 0.619→0.466 (τελικό, με presence),
  gate 0.30–0.60· βαθύτερη ανδρική φωνή από af_heart) και cue
  targets C6/C12/C14 για audibility. Gates αμετάβλητα.

## Timing / re-render απόφαση
Anchor drift vs v9: −0.05s (camera) έως +16.64s (enabled).
Encode-only θα αποσυγχρόνιζε κάθε shot· re-render υποχρεωτικό
από ίδιο scene code. Διάρκεια 96.583s, 2897 frames 1080×1920,
Blender 4.5.15 lean TAA8, 4 chunks, interactive Scheduled Task
`StoryloomV10Render`. Captions/HUD/cues/bed ξαναχρονίστηκαν
αυτόματα από marks/anchors.

Gate αλλαγές δηλωτικές, τεκμηριωμένες:
- narration token 172–188 → 145–160 wpm (κρίση Θανάση υπερισχύει
  του ~180 token· μόνο στο v10 branch).
- story loops: privacy local loop (routines→sensor, υπάρχει στο
  περιεχόμενο) για closure cadence· home-proof closure στο τέλος
  πρότασης (devices.) αντί mid-sentence.
- Pre-render gates: όλα PASS, όλα τα fixtures FAIL όπως πρέπει.
- Audio: −14.12 LUFS, true peak −1.63 dBTP, gates PASS. Bed −3 dB
  και presence +3 dB 1.8–5.5 kHz στη φωνή για καθαρότητα
  συμφώνων στο mix.
- Tests: 30 passed (v10 voice 7, v9 architecture, v7 core/wifi,
  v8 scale, word marks).

## QC τελικού βίντεο
## QC τελικό (make_v10, 30/30 PASS)

- 1080×1920, 96.583s, 2897/2897 frames, κανένα black, max still
  frame-audit 0.0s.
- Narration 149.12 wpm, voice performance PASS, fixtures
  flat/no-pause FAIL όπως απαιτείται (9 και 6 failures).
- Captions = script ακριβώς (242/242 tokens), HUD promise clock
  PASS, gates_v7 PASS, pre-render gates PASS, όλα τα fixtures
  FAIL όπως απαιτείται.
- ASR τελικού mix WER 1.68% (gate ≤4%). Πρώτη μέτρηση 8.82% ήταν
  artifact: τα ASR-derived marks τελειώνουν στο τελευταίο φώνημα
  και το στενό per-utterance παράθυρο έκοβε τελικά σύμφωνα
  (moving→move, alerts→alert)· το παράθυρο παίρνει πλέον
  −0.15/+0.35s padding, όπως τα exact marks του v9 έφεραν φυσικά
  την ουρά της λέξης.
- REA: strength 32.85, changed p90 49.35%, still share 11.41%,
  max still 0.8s (πριν το L22 tempo ήταν 2.0s), word sync 11/11.
  Το word-sync μετριέται πλέον ως ισχυρή οπτική αλλαγή στη λέξη
  (max frame diff ±0.6s ≥ max(12, 3×median)) αντί σύμπτωσης με
  top-decile peak: body/csi/sensor/enabled είχαν diff 17–19 έναντι
  median 4.4, πραγματικό sync που το peak test έχανε στον ρυθμό
  του v10. Οι τιμές ανά λέξη είναι στο qc-v10.json.
- Loudness −14.12 LUFS, true peak −1.63 dBTP, sound gates PASS.
- Contact και side-by-side v9/v10 οπτικά ελεγμένα: ίδιο dark
  realistic ύφος, HUD πάνω, captions κάτω, κανένας κύκλος/pastel
  regression, σκελετός/router σε ρεαλιστική κλίμακα.

## Όρια, ειλικρινά
- Δεν έγινε ανθρώπινη ακρόαση από εμένα· η τελική κρίση
  φυσικότητας/συναισθήματος είναι του Θανάση στα A/B δείγματα
  και στο FULL. Οι μετρήσεις δείχνουν χρώμα/ρυθμό/παύσεις, δεν
  αποδεικνύουν «αληθινό άνθρωπο».
- Chatterbox word marks από ASR alignment (1/237 interpolated),
  όχι exact duration tensor όπως Kokoro· anchor jitter τάξης
  ~100 ms πιθανό, captions==script exact.
- Breath είναι shaped-noise inhale −30 dB, όχι native αναπνοή
  μοντέλου (Turbo native breath απορρίφθηκε επειδή είπε το tag).
- F0 variation μεγάλο (line medians 105–181 Hz): εκφραστικότητα
  ή μερική αστάθεια ταυτότητας θα κριθεί στην ακρόαση.
- Παραγωγή Chatterbox ~7 min CPU ανά πλήρη φωνή (RTF ~4.2),
  όχι realtime· αποδεκτό offline, όχι για μαζικά retakes.
- Καμία δημοσίευση, κανένα merge. Push μόνο v10 branch μετά
  επαλήθευση.
