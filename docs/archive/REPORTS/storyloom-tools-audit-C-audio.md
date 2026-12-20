# Storyloom tools audit C — narration/TTS, word timing, captions, sound/music/SFX

Ημερομηνία ελέγχου: 2026-12-20. Scope: Wi-Fi short, αγγλική αφήγηση, Kokoro local ~195 wpm, exact word timing, captions κάτω με word highlight, procedural SFX/music bed, −14 LUFS.
Κανόνας απόφασης (Θανάσης): φωνή/ήχος που άρεσαν = καλά κομμάτια, άθικτα. Αντικατάσταση ΜΟΝΟ με αποδεδειγμένα καλύτερο αποτέλεσμα σε ακουστική σύγκριση + όλα τα gates. Free-first, εμπορική άδεια επαληθευμένη στα weights (όχι μόνο στον κώδικα), συντήρηση ελεγμένη.

## Σύνοψη αποφάσεων

| Τομέας | Τρέχον | Απόφαση | Challenger για test (όχι αντικατάσταση) |
|---|---|---|---|
| TTS | Kokoro-82M local | **ΜΕΝΕΙ** | Qwen3-TTS 1.7B CustomVoice — μόνο blind A/B |
| Word timing | Native token timestamps Kokoro | **ΜΕΝΕΙ** (είναι η πηγή αλήθειας) | MFA μόνο ως QC verifier |
| Captions | ASS/libass, κάτω, word highlight | **ΜΕΝΕΙ** | — |
| SFX | Procedural, causal, sample-accurate | **ΜΕΝΕΙ** | Freesound CC0 / Pixabay μόνο για real-foley στρώμα αν λείπει υφή |
| Music bed | Procedural bed | **ΜΕΝΕΙ** | ACE-Step 1.5 — μόνο αν το bed κριθεί αδύναμο |
| Loudness | −14 LUFS / −1 dBTP | **ΜΕΝΕΙ**, με two-pass + ανεξάρτητη επαλήθευση | pyloudnorm ως cross-check στο QC |

Κανένα εργαλείο δεν αποδείχθηκε καλύτερο στα χαρτιά για αυτό το συγκεκριμένο pipeline. Οι λόγοι είναι δομικοί, όχι συνήθεια: το Kokoro είναι το μόνο που δίνει ταυτόχρονα (α) φωνή που ήδη άρεσε, (β) Apache-2.0 weights, (γ) native exact word timing από το ίδιο forward pass, (δ) deterministic, CPU-ελαφρύ, offline. Κάθε challenger χάνει τουλάχιστον ένα από αυτά και κερδίζει μόνο υποθετική φυσικότητα που πρέπει να αποδειχθεί ακουστικά.

---

## 1. TTS / narration

| Μοντέλο | Weights άδεια (εμπορική;) | Μέγεθος / hardware | Word timing | Συντήρηση (έλεγχος 2026-12) | Ετυμηγορία |
|---|---|---|---|---|---|
| **Kokoro-82M v1.0** (2025-01-27) | Apache-2.0 κώδικας+weights — ναι | 82M, ~330MB, CPU άνετα, 24kHz | **Native**: `KPipeline` tokens με `start_ts/end_ts` ανά λέξη | Repo ήσυχο από 2025-08-06, PyPI kokoro 0.9.4 (2025-04) — ώριμο/σταθερό, όχι νεκρό οικοσύστημα (ONNX/MLX/CoreML ports ενεργά) | **ΜΕΝΕΙ** |
| Qwen3-TTS 0.6B/1.7B (2026-01-22) | Apache-2.0 (σε κάποιες κάρτες μόνο license tag — επανέλεγχος πριν χρήση) — ναι | 0.6–1.7B, GPU πρακτικά απαραίτητη, αργό χωρίς | Όχι native — χρειάζεται forced alignment εκ των υστέρων | Ενεργό, τελευταίο commit 2026-03-17 (έλεγχος 2026-11-12) | Μόνος σοβαρός challenger για blind A/B |
| Chatterbox / Turbo / Multilingual V3 | MIT κώδικας+weights — ναι, αλλά PerTh watermark σε κάθε output | 110M–0.5B, GPU προτιμάται | Όχι native | **Retired research από 2026-08, no longer maintained**, χωρίς support/updates | Όχι: cloning/emotion δεν ζητήθηκε, watermark + νεκρή συντήρηση = χειρότερο ρίσκο χωρίς αποδεδειγμένο κέρδος |
| Piper (piper1-gpl 1.9.x, 2026-12) | Engine GPL-3.0-or-later· **καμία άδεια στα voice models** — ανά φωνή από training data, πολλές lessac-based = research-only, απαγορεύεται εμπορική σύνθεση | CPU/edge, πολύ ελαφρύ | Phoneme-level δυνατό αλλά φωνή υποδεέστερη | Ενεργό (1.9.2, 2026-12-15), commercial-use voice list νέα | Όχι: υποβάθμιση ποιότητας φωνής + νομική παγίδα ανά φωνή. Λύνει πρόβλημα που δεν έχουμε (edge) |
| F5-TTS | Κώδικας MIT, **weights CC BY-NC 4.0 — ΟΧΙ εμπορικά** (Emilia dataset· ούτε fine-tune από το base το καθαρίζει) | ~336M, GPU | Όχι native | Ενεργό αλλά άδεια αποκλείει | **Απορρίπτεται** — monetized shorts = εμπορική χρήση |
| StyleTTS2 | Κώδικας MIT· pretrained με όρο disclosure («πες ότι είναι synthetic» εκτός αν έχεις άδεια φωνής)· inference θέλει GPL package | ~150M | Durations υπάρχουν αρχιτεκτονικά | Παλιό, πρόγονος του Kokoro | Όχι: το Kokoro ΕΙΝΑΙ η εξέλιξή του (StyleTTS2 + ISTFTNet) με καθαρή Apache άδεια. Καμία βελτίωση |
| Dia 1.6B / Dia2 | Apache-2.0 με forbidden-use όρους — ναι | 1.6B, GPU-only, English only | Όχι native | Τελευταίο commit 2025-11-19 | Όχι: φτιαγμένο για διάλογο 2 ομιλητών, όχι documentary narration· βαρύ, stochastic |
| XTTS-v2 (Coqui) | Coqui Public Model License — **μη εμπορική**, εταιρεία έκλεισε, δεν αναβαθμίζεται | ~470M | Όχι | Community-maintained | **Απορρίπτεται** (άδεια) |

Γιατί μένει το Kokoro, συγκεκριμένα για Storyloom:
1. **Η φωνή άρεσε ήδη** — είναι συμφωνημένο καλό κομμάτι. Αλλαγή φωνής = αλλαγή ταυτότητας καναλιού, θέλει απόδειξη, όχι περιέργεια.
2. **Exact timing δωρεάν**: τα token timestamps βγαίνουν από τα predicted phoneme durations (frame = 25ms, 600 samples @24kHz) του ίδιου pass που παράγει τον ήχο. Δεν είναι εκτίμηση aligner — είναι η ίδια η σύνθεση. Αυτό τροφοδοτεί captions, motivation manifest και camera-on-word. Κανένας challenger δεν το δίνει· όλοι θέλουν δεύτερο σύστημα alignment με σφάλμα δεκάδων ms.
3. **Ρυθμός ελεγχόμενος**: speed parameter → ~195 wpm στόχος (μετά το −10% που ζήτησε ο Θανάσης) χωρίς time-stretch artifacts.
4. **Deterministic + offline + CPU**: ίδιο input → ίδιο output, τρέχει παντού, μηδέν κόστος, μηδέν API εξάρτηση. Σημαντικό για reproducibility των gates.
5. **Άδεια καθαρή στα weights**: Apache-2.0, εμπορική χρήση, redistribution, fine-tune. Καμία παγίδα τύπου F5/Piper.

Ρίσκο που καταγράφεται: upstream repo ήσυχο από 2025-08. Αντιμετώπιση: pin έκδοσης kokoro + weights hash στο repo, ώστε το pipeline να μην εξαρτάται από μελλοντικές αλλαγές. Δεν είναι λόγος αντικατάστασης — ώριμο μοντέλο που δουλεύει δεν αλλάζει επειδή δεν βγάζει releases.

### Μόνο test που αξίζει (προαιρετικό, εκτός Wi-Fi proof)
Qwen3-TTS 1.7B CustomVoice blind A/B, ΜΟΝΟ αν ο Θανάσης θέλει να ακούσει εναλλακτική φωνή:
- Ίδιο script (Wi-Fi, 30–45s απόσπασμα), ίδιος στόχος ~195 wpm, loudness-matched ±0.1 LU, ίδια captions/SFX από πάνω.
- Blind ακρόαση από Θανάση χωρίς labels, τουλάχιστον 2 περάσματα σε διαφορετικές μέρες/ακουστικά.
- Metrics: ASR WER (ίδιος recognizer και στα δύο), timing error έναντι MFA, RTF/hardware κόστος, determinism (rerun → ίδιο hash; αν stochastic, καταγράφεται ως μειονέκτημα για gates).
- Αντικατάσταση μόνο αν: κερδίσει καθαρά την blind ακρόαση ΚΑΙ λυθεί το word timing με αποδεδειγμένο σφάλμα ≤ native Kokoro ΚΑΙ επαληθευτεί η Apache άδεια στην κάρτα του συγκεκριμένου checkpoint που θα χρησιμοποιηθεί.
- Αλλιώς μένει Kokoro και το test αρχειοθετείται ως «δοκιμάστηκε, δεν κέρδισε».

## 2. Word timing / forced alignment

| Εργαλείο | Άδεια | Ακρίβεια word boundary | Συντήρηση | Ρόλος |
|---|---|---|---|---|
| **Kokoro native tokens** | Apache-2.0 | Exact by construction (durations της σύνθεσης) | — | **Πηγή αλήθειας, ΜΕΝΕΙ** |
| Montreal Forced Aligner (MFA 3.x) | Κώδικας MIT· pretrained models CC BY 4.0, Common Voice models CC0 | Καλύτερο στην κατηγορία: ~20–22ms mean deviation σε TIMIT, ~90% ≤50ms | Υγιές, v3.4.1 (2026-07-11) | **QC verifier μόνο**: ανεξάρτητος έλεγχος ότι τα native timings ταιριάζουν με τον πραγματικό ήχο |
| WhisperX | Κώδικας BSD-2-Clause· κάθε alignment model δική του άδεια (έλεγχος ανά model) | Μέτριο: αναφορές 34–126ms mean ανά setup· **παραλείπει tokens εκτός λεξικού (αριθμοί, £, ημερομηνίες)** | Υγιές, v3.8.6 (2026-05-25) | ASR/QC (WER gate), όχι timing πηγή |
| stable-ts | MIT | Whisper cross-attention, ~102ms mean σε benchmark | **Archived 2026-05-30, development indefinitely paused** | **Όχι νέα εξάρτηση** |
| torchaudio MMS_FA / ctc-forced-aligner | Κώδικας BSD-2, **weights CC BY-NC 4.0 — μη εμπορικά** | Καλό (WBE ~27ms) | — | **Απορρίπτεται** (άδεια) |
| aeneas | AGPL-3.0 | Παλιό DTW | Νεκρό από 2020 | Απορρίπτεται |

Κρίσιμο σημείο: forced alignment λύνει πρόβλημα που το Kokoro δεν έχει. Θα χρειαζόταν μόνο αν άλλαζε το TTS σε μοντέλο χωρίς native timings — δηλαδή η αλλαγή TTS δημιουργεί νέο υποσύστημα με σφάλμα, συντήρηση και άδειες. Αυτό μετράει στο κόστος κάθε challenger.
Προτεινόμενη προσθήκη (μικρή, τεκμηριωμένη): MFA ως ανεξάρτητο QC gate — native vs MFA deviation ανά λέξη, fail αν median >50ms ή κάποια λέξη >150ms. Δεν αλλάζει ήχο/captions, μόνο επαληθεύει. Αν το MFA setup αποδειχθεί βαρύ (Kaldi), εναλλακτικά WhisperX alignment μόνο για QC με επίγνωση του digit-skip.

## 3. Captions

| Εργαλείο | Άδεια | Word highlight | Ετυμηγορία |
|---|---|---|---|
| **ASS + libass (ffmpeg `ass`/`subtitles` filter)** | libass ISC· ffmpeg LGPL/GPL ανά build | `\k`/`\kf` karaoke tags ανά λέξη, ακριβής θέση κάτω, safe-area, outline/shadow | **ΜΕΝΕΙ** — deterministic, frame-accurate, μηδέν επιπλέον render pass |
| Remotion captions | Remotion license (δωρεάν individuals/small teams, πληρωμή πάνω από όριο) | Timing data μόνο, animation χτίζεις εσύ | Όχι: browser render ολόκληρου βίντεο για κάτι που το libass κάνει σε ένα filter· άδεια με όριο |
| captions.js | MIT | 28 kinetic animations, presets | Όχι τώρα: kinetic pop/bounce δεν ζητήθηκε· captions κάτω σταθερά με highlight είναι η συμφωνημένη μορφή. Μόνο αν ζητηθεί kinetic στυλ |
| drawtext ανά λέξη | ffmpeg | Όχι πρακτικά | Όχι |

Κανόνες που μένουν: captions κάτω (safe area πάνω από UI Shorts), μία γραμμή/μικρές ομάδες λέξεων, highlight στη λέξη που ακούγεται από native timing, καμία επικάλυψη events, έλεγχος σε 1080×1920 πραγματικό frame. Το ASS αρχείο παράγεται από τα ίδια timing δεδομένα με το motivation manifest — μία πηγή αλήθειας.

## 4. SFX / music bed

| Πηγή | Άδεια | Sync/causality | Ετυμηγορία |
|---|---|---|---|
| **Procedural synthesis (τρέχον)** | Δικός μας κώδικας — μηδέν δικαιώματα τρίτων | **Sample-accurate** στο γεγονός/λέξη, ντετερμινιστικό, παραμετρικό ανά σκηνή | **ΜΕΝΕΙ** — είναι η υλοποίηση του κανόνα «κάθε ήχος έχει αιτία» |
| ACE-Step v1 / 1.5 | v1 Apache-2.0, 1.5 MIT (κώδικας+weights) — εμπορικά ναι | Stochastic, full-song μοντέλο, loop/duck θέλει δουλειά, 8GB+ VRAM | Μόνο challenger για music bed αν κριθεί αδύναμο· όχι για SFX |
| Stable Audio Open 1.0 / Small | Stability AI Community License: εμπορικά δωρεάν μόνο <1M USD ετήσιο έσοδο + registration, gated download | Έως 47s stereo, καλό για textures/loops | Υπό όρους· δεν χρειάζεται όσο το procedural δουλεύει· αν χρησιμοποιηθεί, καταγραφή registration + όρου στο ledger |
| MusicGen / AudioGen (Meta) | Κώδικας MIT, **weights CC BY-NC 4.0 — ΟΧΙ εμπορικά** | — | **Απορρίπτεται** |
| Freesound | Ανά αρχείο: CC0 (ελεύθερο), CC BY (credit), CC BY-NC (όχι εμπορικά) | Real foley υφή που η σύνθεση δεν δίνει | Επιτρεπτό μόνο CC0/CC BY με ledger ανά αρχείο (URL, άδεια, ημερομηνία λήψης)· προσοχή Content ID claims |
| Pixabay SFX/music | Pixabay Content License: εμπορικά ναι, χωρίς credit, όχι standalone redistribution | Ίδιο | Επιτρεπτό με ledger· κράτα download page ως απόδειξη· Content ID ρίσκο σε music |

Γιατί μένει procedural: το SFX στο Storyloom δεν είναι διακόσμηση, είναι ηχητική απόδειξη του μηχανισμού (signal, packet, handshake) συγχρονισμένη στο frame/λέξη. Κανένα generative μοντέλο δεν δίνει sample-accurate causal sync ούτε determinism για gates, και τα δύο δημοφιλέστερα (MusicGen/AudioGen) είναι νομικά απαγορευμένα για monetized χρήση. Real-foley στρώμα από CC0 επιτρέπεται μόνο ως προσθήκη υφής πάνω στο procedural, ποτέ αντικατάσταση του causal ήχου, και μόνο με license ledger.

Music bed test (προαιρετικό): ACE-Step 1.5 instrumental bed 60s, ίδιο loudness/ducking, blind σύγκριση με procedural bed κάτω από ίδια αφήγηση. Κριτήρια: δεν ανταγωνίζεται τη φωνή (spectral masking), loop χωρίς ακουστό κόψιμο, δεν τραβάει Content ID, deterministic αρκετά για επανάληψη. Αν δεν κερδίσει καθαρά, μένει procedural.

## 5. Loudness / mastering

- Στόχος **−14 LUFS integrated, −1.0 dBTP true peak ΜΕΝΕΙ**. Σημείωση ειλικρίνειας: το −14 είναι ευρέως χρησιμοποιούμενη σύμβαση πλατφορμών (YouTube/Spotify playback normalization), όχι επίσημο δημοσιευμένο spec του YouTube. Παραμένει σωστός στόχος για Shorts.
- Μέθοδος: **two-pass ffmpeg `loudnorm`** (measure → render με `measured_*` + `linear=true`, πάντα `-ar 48000` γιατί αλλιώς βγάζει 192kHz). Single-pass είναι εκτιμητής και πέφτει ~1–2 LU έξω σε μετρήσεις 2026-12-18.
- Επαλήθευση ανεξάρτητη από το εργαλείο που έκανε τη δουλειά: `ebur128=peak=true` στο τελικό αρχείο + **pyloudnorm** (MIT, ITU-R BS.1770-4, v0.2.0 2026-01) ως cross-check στο QC gate. Gate: integrated −14.0 ±0.5 LU, true peak ≤ −1.0 dBTP, LRA καταγεγραμμένο.
- Αν το linear gain σπρώχνει true peak πάνω από −1 dBTP, το loudnorm πέφτει σε dynamic — αυτό καταγράφεται στο report, δεν κρύβεται· προτιμάται ήπιο limiting πριν (ffmpeg `alimiter`) και επανμέτρηση, ώστε η μίξη που εγκρίθηκε να είναι η μίξη που παραδίδεται.
- Pedalboard (Spotify, GPL-3.0, v0.9.26 2026-10): καλό για compression/limiting/reverb αλλά GPL και επιπλέον εξάρτηση· τα ffmpeg φίλτρα (sidechaincompress για ducking bed κάτω από φωνή, alimiter, equalizer) καλύπτουν την ανάγκη χωρίς νέο ρίσκο. Δεν προστίθεται.
- Ducking: music bed sidechain από αφήγηση, SFX peaks ελεγχόμενα ώστε να μην τρώνε το headroom της φωνής· η φωνή είναι το σήμα, όλα τα άλλα υποστηρίζουν.

## 6. Τι ΔΕΝ αλλάζει σε αυτό το audit
Φωνή Kokoro, ~195 wpm, native word timing, captions κάτω με highlight, procedural causal SFX, procedural bed, −14 LUFS/−1 dBTP, αγγλικά, μόνο Wi-Fi proof. Καμία αλλαγή κώδικα προτείνεται από αυτό το έγγραφο· οι μόνες προτεινόμενες προσθήκες είναι QC επαληθεύσεις (MFA deviation gate, pyloudnorm cross-check, license ledger) που δεν αγγίζουν τον ήχο που άρεσε.

## Πηγές (έλεγχος 2026-12-20, ημερομηνίες επαλήθευσης των πηγών σημειώνονται)
- Kokoro Apache-2.0, v1.0 2025-01-27, repo quiet 2025-08-06: https://www.assemblyai.com/blog/free-open-source-text-to-speech (licenses/commits checked 2026-11-12)· https://supavocal.com/models/kokoro-82m
- Kokoro native word timestamps: https://gronkagent.com/guides/kokoro-tts-python/ (run 2026-11-04)
- Chatterbox MIT + PerTh + retired 2026-08: https://github.com/resemble-ai/chatterbox · https://www.assemblyai.com/blog/free-open-source-text-to-speech
- F5-TTS CC BY-NC weights, StyleTTS2 disclosure/GPL dep, Piper ανά φωνή: https://voiceen.com/post/open-source-tts-commercial-licenses (checked 2026-12-18)
- Piper GPL-3.0, voice licensing, 1.9.x 2026-12: https://raw.githubusercontent.com/OHF-Voice/piper1-gpl/main/docs/LICENSING.md · https://texttospeechnews.com/articles/piper-1-9-streaming-commercial-voices/
- Qwen3-TTS/Dia Apache-2.0, μεγέθη, συντήρηση: https://www.assemblyai.com/blog/free-open-source-text-to-speech (2026-11-12)· https://www.cartesia.ai/learn/open-source-tts
- Alignment (MFA MIT/CC BY, WhisperX BSD-2 + digit-skip, stable-ts archived 2026-05-30, MMS CC BY-NC, ακρίβειες): https://www.speechdata.ai/blog/forced-alignment-speech-data · https://github.com/legend101zz/papertree/blob/HEAD/research/literature/14-audiobook-tts.md (research 2026-07-29)
- Captions ASS/libass vs Remotion/captions.js: https://captionsjs.dev/docs/guides/captions-js-vs-remotion-ass-drawtext
- MusicGen/AudioGen CC BY-NC, Stable Audio Open Community License <1M USD + registration: https://wearethemusicmakers.co/learn/run-open-music-models-locally (checked 2026-10-29)· https://www.clintjohnson.cloud/patchbay/ai-music/ai-music-model-licenses/ (2026-09-12)
- ACE-Step v1 Apache-2.0 / 1.5 MIT: https://github.com/ACE-Music/ACE-Step · https://www.hivebook.wiki/wiki/ace-step-open-music-generation-foundation-model (verified 2026-12-10)
- Freesound/Pixabay άδειες ανά αρχείο: https://mysoundlib.com/blog/free-sound-effects-for-video-editing/ (checked 2026-11-10)
- Loudness two-pass, −14 σύμβαση, 192kHz παγίδα: https://dev.to/linkguardtools/two-pass-ebu-r128-in-ffmpeg-hit-14-lufs-and-know-the-true-peak-you-actually-got-435n · https://infinityme.dev/blog/ffmpeg-loudnorm-lufs-test/ (run 2026-12-18)
- pyloudnorm MIT BS.1770-4, Pedalboard GPL-3.0: https://github.com/csteinmetz1/pyloudnorm/blob/master/pyproject.toml
