# Storyloom v10 — Voice performance / expressive TTS έρευνα

Ημερομηνία έρευνας: 20/12/2026  
Κρίση προς επίλυση: η v9 φωνή/ταχύτητα μπερδεύει και κουράζει. Ζητούμενο δεν είναι «πιο γρήγορη ή πιο καθαρή TTS», αλλά φυσική ανθρώπινη ερμηνεία: αληθινές παύσεις, αναπνοή, επιμήκυνση/χρώμα φωνηέντων ανά νόημα, φόβος/τρόμος/έκπληξη/χαρά/στεναχώρια, και χρώμα φωνής που αντικατοπτρίζει το περιεχόμενο. Τρέχουσα βάση: Kokoro `af_heart`, περίπου 179 wpm.

> Δεν προτείνεται κλωνοποίηση πραγματικού προσώπου. Όπου ένα μοντέλο χρειάζεται reference audio, αυτό πρέπει να είναι είτε η ενσωματωμένη/συνθετική «house voice» του μοντέλου, είτε φωνή με ρητή συναίνεση και δικαιώματα, είτε συνθετικά παραγμένο δείγμα που δεν μιμείται αναγνωρίσιμο πρόσωπο.

## 1. Απόφαση με μία ματιά

**Η Kokoro δεν μπορεί να γίνει η κύρια expressive φωνή μόνο με ρυθμίσεις.** Είναι εξαιρετική, φθηνή και εμπορικά καθαρή βάση, αλλά δεν έχει emotion/style tokens, paralinguistic tags ή voice cloning· η προσωδία ελέγχεται κυρίως από κείμενο, στίξη, ταχύτητα και επιλογή/blending φωνής. Η επιβράδυνση από 179 σε ~150 wpm και η σωστή σκηνοθεσία παύσεων θα τη βελτιώσουν πολύ, αλλά δεν θα δημιουργήσουν φόβο, τρόμο, χαρά ή στεναχώρια με πειστικό φωνηεντικό χρώμα.

**Πρώτη υποψήφια για v10 A/B: Chatterbox Turbo + Chatterbox original.**  
- Turbo: 350M, αγγλικά, MIT, paralinguistic tags `[sigh] [gasp] [cough] [laugh] [whisper] [breath]` και χαμηλό compute/VRAM.
- Original: 500M, MIT, ρητό `exaggeration` για ένταση συναισθήματος και `cfg_weight` για pacing/προσκόλληση· υψηλότερο exaggeration τείνει να επιταχύνει, άρα συνδυάζεται με χαμηλότερο cfg.
- Στο PC του Θανάση (Ryzen 7 5700X, 64 GB RAM, RX 580 8 GB) η ρεαλιστική διαδρομή είναι CPU ή GGUF/Vulkan όπου υπάρχει ώριμο runtime, όχι CUDA/ROCm. Η RX 580 είναι Polaris/GCN4 και το ROCm την εγκατέλειψε· το Vulkan μέσω ggml/llama.cpp είναι η πρακτική GPU διαδρομή για GGUF μοντέλα.

**Δεύτερη υποψήφια: Orpheus 3B GGUF.** Έχει σταθερές αγγλικές φωνές και inline tags `<laugh> <chuckle> <sigh> <cough> <sniffle> <groan> <yawn> <gasp>`, άρα δεν εξαρτάται τόσο από reference voice. Είναι όμως 3B, βαρύτερο, και η άδεια θέλει προσοχή: δηλώνεται Apache-2.0, αλλά βασίζεται σε Llama 3.2 3B, οπότε πρέπει να τηρηθούν και οι όροι Llama («Built with Llama», όριο 700M MAU κ.λπ.) μέχρι να επιβεβαιωθεί το ακριβές LICENSE του checkpoint που θα χρησιμοποιηθεί.

**Τρίτη, ειδική υποψήφια: Zonos-v0.1.** Είναι η μόνη από τις κύριες open επιλογές με ρητό emotion vector για happiness, sadness, disgust, fear, surprise, anger, other, neutral, μαζί με speaking rate και pitch variation, υπό Apache-2.0. Αυτό ταιριάζει ακριβώς στο ζητούμενο συναίσθημα. Το πρόβλημα είναι πρακτικό: 1.6B, επίσημα Linux + πρόσφατη NVIDIA 6 GB+ VRAM, και συνήθως speaker embedding/reference. Για RX 580/Windows είναι υποψήφια για CPU/cloud δοκιμή ή GGUF πείραμα, όχι πρώτη παραγωγική επιλογή.

**Dia** είναι δυνατή για dialogue/nonverbals `(laughs) (gasps) (sighs) (inhales)` κ.λπ., Apache-2.0, αλλά 1.6B, English-only, με κίνδυνο ασυνέπειας φωνής αν δεν κλειδωθεί με audio prompt/seed και με λιγότερο προβλέψιμο έλεγχο για μονόφωνο explainer.

**Απορρίπτονται για εμπορική παραγωγή:** F5-TTS και XTTS-v2, λόγω μη εμπορικών βαρών, όσο καλά κι αν ακούγονται. **Piper** είναι γρήγορη/flat και με παγίδα αδειών ανά φωνή. **StyleTTS2** έχει ενδιαφέρον style diffusion, αλλά τα pretrained checkpoints έχουν όρο disclosure/permission και GPL phonemizer στο inference path. **Parler-TTS** είναι Apache-2.0 και ελέγχεται με περιγραφή, αλλά η συνέπεια ταυτότητας/συναισθήματος ανά πρόταση είναι ασθενέστερη για μακρύ explainer. **ElevenLabs v3** είναι το paid ceiling αναφοράς για audio tags/acting, μόνο για σύγκριση ή αν ο Θανάσης εγκρίνει κόστος.

## 2. Γιατί κουράζει το 179 wpm και ποιος είναι ο στόχος

Το πρόβλημα δεν είναι μόνο ο αριθμός. 179 wpm με πυκνή πληροφορία, λίγες παύσεις, σταθερό pitch και ίδια ενέργεια σε κάθε πρόταση σημαίνει ότι ο ακροατής δεν προλαβαίνει να «κλείσει» νοήματα. Οι πηγές narration συγκλίνουν περίπου:

- explainer/product: 150–160 wpm,
- documentary/corporate: 140–155 wpm,
- audiobook: περίπου 150–160 wpm,
- πάνω από ~170 wpm η συγκράτηση πέφτει, ακόμη κι αν οι λέξεις ακούγονται καθαρά.

Για Storyloom v10 προτείνεται:

| Μέτρηση | Στόχος v10 | Σχόλιο |
|---|---:|---|
| Συνολικός ρυθμός με παύσεις | **145–158 wpm** | Κύριος αριθμός για βίντεο. |
| Articulation rate χωρίς παύσεις | 160–178 wpm | Η φωνή δεν πρέπει να «σέρνεται» μέσα στις λέξεις. |
| Hook / έκπληξη / χαρά | 155–168 wpm συνολικά, σύντομα | Ενέργεια χωρίς μόνιμη βιασύνη. |
| Φόβος / τρόμος / αποκάλυψη | 128–148 wpm, με παύση πριν | Το βάρος έρχεται από σιωπή, χαμηλότερη ενέργεια, βραχύτερες φράσεις. |
| Στεναχώρια | 132–150 wpm | Μικρότερο pitch range, μαλακότερη επίθεση, μεγαλύτερα τελειώματα φωνηέντων. |
| Τεχνική εξήγηση | 140–152 wpm | Ιδίως σε αριθμούς, ονόματα, μηχανισμούς. |

Δεν αρκεί global `speed=0.85`. Αν απλώς τεντωθεί η ίδια επίπεδη ερμηνεία, θα ακουστεί αργή TTS. Χρειάζονται **breath groups** 5–14 λέξεων, παύσεις με αιτία, αλλαγή ενέργειας ανά beat και μικρές μεταβολές ρυθμού μέσα στην παράγραφο.

### Παύσεις με αιτία, όχι διακόσμηση

| Σημείο | Αρχική παύση | Αιτία |
|---|---:|---|
| Κόμμα / μικρή παρενθετική | 160–300 ms | Συντακτική αναπνοή, όχι πλήρης στάση. |
| Τέλος πρότασης | 420–720 ms | Κλείσιμο νοήματος. |
| Πριν από αποκάλυψη/ανατροπή | 650–1.100 ms | Δημιουργεί προσδοκία· η επόμενη φράση μπαίνει καθαρά. |
| Μετά από σοκ/αριθμό-κλειδί | 600–1.000 ms | Χρόνος επεξεργασίας. |
| Αλλαγή σκηνής/θέματος | 800–1.300 ms | Νέο κεφάλαιο στο μυαλό του ακροατή. |
| Δισταγμός φόβου | 250–600 ms μέσα στη φράση | Μόνο όταν το σενάριο δείχνει αβεβαιότητα/κίνδυνο. |

Οι παύσεις πρέπει να μπαίνουν στο μοντάζ ως μετρήσιμα κενά ή να ζητούνται από το μοντέλο, αλλά να **επαληθεύονται στο waveform**. Πολλά TTS «καταπίνουν» στίξη/ellipsis απρόβλεπτα.

## 3. Συγκριτικός πίνακας

| Μοντέλο | Έλεγχος έκφρασης | Άδεια κώδικα / βαρών | Μέγεθος / hardware | Αγγλικά / φωνή | Timestamps | Κρίση για Storyloom |
|---|---|---|---|---|---|---|
| **Kokoro-82M v1.0** | Speed, voice choice/blending, στίξη/phonemes. **Όχι emotion tags.** | Apache-2.0 και στα βάρη. Εμπορική χρήση επιτρέπεται με attribution. | 82M, CPU εύκολα, 24 kHz. | 54 φωνές/8 γλώσσες· αγγλικά ισχυρότερα. `af_heart` grade A, `af_bella` A−. | Μπορεί να εξαχθούν από phoneme durations ή forced alignment. | Baseline/fallback. Όχι λύση acting. |
| **Chatterbox original** | `exaggeration` 0–~1+, `cfg_weight`, temperature. Υψηλό exaggeration = πιο δραματικό αλλά ταχύτερο. | **MIT** κώδικας και βάρη. PerTh watermark σε κάθε έξοδο. | 500M· περίπου 3–5 GB VRAM σε CUDA αναφορές· CPU δυνατό αλλά αργότερο. | English· zero-shot reference. | Όχι αξιόπιστα native word timestamps· WhisperX/MFA. | **Κύρια δοκιμή έντασης συναισθήματος.** |
| **Chatterbox Turbo** | Paralinguistic tags `[laugh] [chuckle] [cough] [sigh] [gasp] [whisper] [breath]` κ.ά. | **MIT**. PerTh watermark. | 350M· ~1.3–2.3 GB VRAM σε κατάλληλο runtime· υπάρχουν GGUF Q8/BF16. CPU/Vulkan πιθανά ανά runtime. | English· δική του/default ή reference φωνή ανά υλοποίηση. | Forced alignment. | **Κύρια δοκιμή φυσικών αντιδράσεων/αναπνοής.** |
| **Chatterbox Multilingual** | Exaggeration/cfg, 23+ γλώσσες incl. Greek. | MIT. | 500M. | Πολύγλωσσο. | Forced alignment. | Μόνο αν χρειαστεί ελληνική έκδοση· για αγγλικά προτιμάται Turbo/original. |
| **Orpheus 3B** | Inline `<laugh> <chuckle> <sigh> <cough> <sniffle> <groan> <yawn> <gasp>`, σταθερές φωνές tara/leah/jess/leo/dan/mia/zac/zoe. | Δηλώνεται Apache-2.0, αλλά Llama 3.2 base· τήρηση και Llama terms μέχρι έλεγχο checkpoint. Gated weights σε κάποιες διανομές. | 3B· GGUF Q4/Q8, Q8 ~4 GB, πρακτικά ~8 GB VRAM σε αναφορές· Vulkan/RX 580 πιθανό με llama.cpp/ggml + SNAC decoder. | English, σταθερές φωνές. | Forced alignment· token timing δεν ισοδυναμεί word timing. | **Δεύτερη δοκιμή**, ιδίως αν Chatterbox reference είναι πρόβλημα. |
| **Zonos-v0.1** | **Emotion vector**: happiness/sadness/disgust/fear/surprise/anger/other/neutral· speaking rate, pitch std, fmax, quality. Audio prefix για whisper κ.λπ. | Apache-2.0 βάρη/κώδικας v0.1. | 1.6B transformer/hybrid· επίσημα Linux + NVIDIA 3000+, 6 GB+ VRAM· 44.1 kHz. | English + λίγες γλώσσες· speaker embedding/reference 5–30 s. | Forced alignment. | Καλύτερος ρητός έλεγχος φόβου/χαράς, αλλά hardware/reference ρίσκο. |
| **Dia-1.6B** | `[S1]/[S2]`, nonverbals `(laughs) (sighs) (gasps) (coughs) (groans) (inhales) (exhales)` κ.λπ., audio conditioning. | Apache-2.0· απαγόρευση impersonation/misinformation στους όρους χρήσης. | 1.6B· GPU προτιμάται· CPU αργό. | English-only· φωνή μπορεί να αλλάζει χωρίς prompt/seed. | Forced alignment. | Dialogue/αντιδράσεις, όχι πρώτη επιλογή μονόφωνου explainer. |
| **Sesame CSM-1B** | Contextual: προηγούμενο audio+text καθορίζει ρυθμό/pitch/συναίσθημα, breaths/hesitations. Χωρίς απλά emotion tags. | Apache-2.0, gated· βάση Llama-3.2-1B επίσης gated. | 1B + 100M decoder· CUDA αναφορά. | English· χωρίς έτοιμες σταθερές φωνές, random identity χωρίς context. | Forced alignment. | Ενδιαφέρον conversational, αδύναμο για ελεγχόμενη παραγωγή. |
| **Parler-TTS Mini/Large** | Περιγραφή: gender, pitch, speaking rate, expressivity, reverberation· punctuation για breaks. Expresso fine-tune για emotion prompts. | Apache-2.0 κώδικας/βάρη/δεδομένα. | Mini 880M, Large 2.2–2.3B· GPU προτιμάται. | English· 34 named speakers για συνέπεια ή random voice. | Forced alignment. | Καθαρή άδεια, αλλά έλεγχος συναισθήματος έμμεσος/ασυνεπής. |
| **StyleTTS2** | Style diffusion· `alpha` timbre, `beta` prosody, `embedding_scale` πιο emotional/conditional, diffusion steps. | Κώδικας MIT· pretrained: disclosure synthetic ή permission φωνής· GPL phonemizer σε επίσημο path. | Μικρό/μεσαίο, CPU/GPU δυνατό· 24 kHz. | English, reference style. | Forced alignment ή duration model. | Μόνο με νομική/φωνητική εκκαθάριση· όχι πρώτη επιλογή. |
| **F5-TTS** | Reference prosody, flow matching· όχι ρητά emotion tags. | Κώδικας MIT, **βάρη CC BY-NC 4.0**. | ~0.3B class, GPU προτιμάται. | English/Chinese κυρίως. | Forced alignment. | **Όχι εμπορικά** με pretrained βάρη. |
| **XTTS-v2** | Reference emotion/style, cross-lingual. | Κώδικας MPL-2.0, **βάρη Coqui Public Model License, non-commercial**. Coqui έκλεισε, δεν υπάρχει εύκολη εμπορική άδεια. | ~467M, GPU/CPU. | 17 γλώσσες, cloning από ~6 s. | Forced alignment. | **Όχι εμπορικά.** |
| **Piper** | `length_scale` ταχύτητα, `noise_scale`, `noise_w` μεταβλητότητα· όχι pitch/emotion. | Engine GPL-3.0-or-later· **κάθε φωνή ξεχωριστή άδεια/αλυσίδα fine-tune**. Lessac research-only. | 5–32M ανά voice, CPU εξαιρετικά γρήγορο, ONNX. | Πολλές γλώσσες/φωνές. | Phoneme/duration ή alignment. | Flat· μόνο emergency/offline, με voice από commercial-use list. |
| **ElevenLabs v3** | Audio tags `[whispers] [laughs] [sighs] [excited] [nervous] [sad] [angry]` κ.λπ., multi-speaker dialogue. | Proprietary· commercial rights σε paid plans, free όχι. | Cloud, κόστος ανά character/credit, retakes χρεώνονται. | 70+ γλώσσες, μεγάλη βιβλιοθήκη. | API/alignment ανά προϊόν· επαλήθευση στο σχέδιο. | Paid ceiling αναφοράς, όχι default χωρίς έγκριση κόστους. |

## 4. Άδειες: τι σημαίνει πρακτικά

1. **Καθαρές για εμπορική χρήση, με attribution/notice:** Kokoro Apache-2.0, Chatterbox MIT, Zonos-v0.1 Apache-2.0, Dia Apache-2.0, Parler-TTS Apache-2.0.
2. **Καθαρή με επιπλέον όρο βάσης:** Orpheus και CSM, επειδή συνδέονται με Llama. Δεν αρκεί να γράφει ένα blog «Apache». Πριν από παραγωγή, αποθηκεύεται το ακριβές LICENSE/model card του checkpoint και, για Orpheus, τηρείται «Built with Llama» όπου απαιτείται.
3. **Υπό όρους:** StyleTTS2 pretrained disclosure/permission· Piper ανά φωνή και αλυσίδα εκπαίδευσης.
4. **Μη εμπορικά βάρη:** F5-TTS CC BY-NC 4.0, XTTS-v2 CPML. Δεν χρησιμοποιούνται ούτε για «προσωρινή» monetized έκδοση, ούτε για να παραχθεί reference που μετά θα κλωνοποιηθεί από άλλο μοντέλο για να ξεπλυθεί η άδεια.
5. Η άδεια μοντέλου **δεν** δίνει δικαιώματα προσωπικότητας. Reference από ηθοποιό/YouTuber/γνωστή φωνή απαγορεύεται χωρίς γραπτή συναίνεση, ακόμη κι αν το μοντέλο είναι MIT/Apache.
6. Το Chatterbox βάζει PerTh watermark. Αυτό δεν είναι λόγος απόρριψης· είναι provenance. Δεν επιχειρούμε αφαίρεσή του.
7. Για YouTube/πλατφόρμες, η δήλωση AI/altered content ακολουθεί τους κανόνες της πλατφόρμας και τη νομοθεσία, ανεξάρτητα από την άδεια TTS.

## 5. Hardware: Ryzen 7 5700X + RX 580 8 GB + 64 GB RAM

Η κρίσιμη αλήθεια: **η RX 580 δεν είναι CUDA GPU και δεν υποστηρίζεται πλέον από σύγχρονο ROCm** επειδή είναι Polaris/GCN4. Άρα πολλά επίσημα PyTorch παραδείγματα που γράφουν `device="cuda"` δεν θα τρέξουν ως έχουν. Οι ρεαλιστικές διαδρομές είναι:

| Διαδρομή | Τι τρέχει καλά | Περιορισμός |
|---|---|---|
| CPU PyTorch/ONNX | Kokoro, Piper, Chatterbox Turbo/original σε batch, Parler Mini ίσως, StyleTTS2 | Ο 5700X με 64 GB είναι επαρκής για offline προτάσεις· μετράμε RTF, δεν υποθέτουμε realtime. |
| GGUF + Vulkan (ggml/llama.cpp) | Orpheus GGUF, Chatterbox Turbo GGUF όπου το runtime υποστηρίζει πλήρως decoder/vocoder | Η ύπαρξη GGUF αρχείου δεν εγγυάται πλήρες TTS pipeline. Θέλει smoke test. |
| Cloud GPU / Kaggle | Zonos, Dia, CSM, Parler Large, μαζικά A/B | Μόνο με έγκριση/όρια credits· τα αποτελέσματα πρέπει να κατεβαίνουν και να αρχειοθετούνται. |
| DirectML | Θεωρητικά ONNX σε Windows | Αστάθεια/ελλιπή ops σε πολλά TTS· όχι βάση παραγωγής χωρίς απόδειξη. |

Για v10, η φωνή είναι offline batch εργασία. Δεν χρειάζεται realtime. Χρειάζεται **σταθερότητα, επαναληψιμότητα και χρόνος ανά λεπτό αφήγησης**. Gate: παραγωγή 60 δευτερολέπτων τελικής φωνής σε ≤3 λεπτά στο PC ή σε εγκεκριμένο cloud, χωρίς χειροκίνητες διορθώσεις ανά πρόταση.

## 6. Acting direction: το σενάριο πρέπει να γίνει παρτιτούρα

Το μεγαλύτερο κέρδος δεν θα έρθει από ένα magic emotion slider. Θα έρθει από εσωτερικό markup ανά beat, που μεταφράζεται ντετερμινιστικά σε κάθε engine. Κάθε πρόταση/φράση παίρνει:

```yaml
beat_id: wifi_014
text: "And then, the signal simply disappeared."
intent: reveal
emotion: fear        # neutral|curiosity|surprise|joy|sadness|fear|terror|relief
intensity: 0.65      # 0..1
pace: slow           # very_slow|slow|natural|brisk|urgent
energy: low          # low|medium|high
pitch_direction: fall
pause_before_ms: 800
pause_after_ms: 650
emphasis: ["disappeared"]
breath_before: true
vowel_stretch: ["disappeared"]
delivery_note: "quiet, controlled fear; not screaming"
```

### Χάρτης συναισθήματος σε ακουστική συμπεριφορά

| Συναίσθημα | Ρυθμός/παύσεις | Pitch F0 | Ενέργεια/ένταση | Φωνήεντα/άρθρωση | Tags/παράμετροι |
|---|---|---|---|---|---|
| Περιέργεια | Natural, μικρή παύση πριν από ερώτηση | Άνοδος στο τέλος, μέτριο range | Medium | Καθαρά, ελαφριά επιμήκυνση σε λέξη-κλειδί | Chatterbox exaggeration 0.35–0.5 |
| Έκπληξη | Γρήγορη είσοδος, μετά στάση | Απότομη άνοδος, μεγαλύτερο range | High στιγμιαία | Ανοιχτά φωνήεντα, κοφτή επίθεση | `[gasp]` μόνο αν το απαιτεί η σκηνή· Orpheus `<gasp>` |
| Χαρά | Brisk αλλά όχι βιαστικό | Υψηλότερο μέσο F0, ζωντανό range | Medium-high | Χαμόγελο στη φωνή, φωτεινότερα φωνήεντα | `[chuckle]` σπάνια· exaggeration 0.5–0.7 |
| Στεναχώρια | Slow, μακριά τελειώματα | Χαμηλότερο, στενό range, πτώση | Low | Μαλακή επίθεση, μεγαλύτερη διάρκεια φωνηέντων, λιγότερη λάμψη | `[sigh]` πριν/μετά, όχι σε κάθε πρόταση |
| Φόβος | Slow, δισταγμοί, μικρότερες φράσεις | Ασταθές/ανεβασμένο ή σφιγμένο χαμηλό, ανά χαρακτήρα | Low-medium, συμπιεσμένη | Στενότερα φωνήεντα, αναπνοή ακουστή, consonants προσεκτικά | `[breath]`, `[whisper]` μόνο για μυστικό/κίνδυνο |
| Τρόμος | Πολύ αργή αρχή ή ξέσπασμα, μεγάλη σιωπή μετά | Μεγάλη μεταβολή, όχι συνεχές ουρλιαχτό | High σε κορύφωση, μετά πτώση | Φωνήεντα ανοίγουν/σπάνε ελεγχόμενα | Exaggeration 0.7+ με cfg χαμηλότερο· αποφυγή καρικατούρας |
| Ανακούφιση | Επιβράδυνση, εκπνοή | Πτώση και σταθεροποίηση | Medium-low | Μαλακότερα φωνήεντα | `[sigh]` ως εκπνοή, όχι λύπη |

Κανόνας: **ένα συναίσθημα ανά beat, μία κορύφωση ανά παράγραφο.** Αν κάθε πρόταση είναι «dramatic», καμία δεν είναι. Το explainer χρειάζεται κυρίως περιέργεια/έλεγχο, με φόβο/έκπληξη μόνο στα σημεία που το περιεχόμενο το δικαιολογεί.

### Φωνήεντα και έμφαση χωρίς ανοησίες

- Μην γράφουμε «sooo» παντού. Η ορθογραφική επιμήκυνση μπορεί να αλλάξει προφορά ή να ακουστεί παιδική. Δοκιμάζεται μόνο σε λέξη-κλειδί και μόνο αν το engine το αντέχει.
- Προτιμάται σύντομη φράση, παύση πριν, έμφαση μέσω μοντέλου, και φυσική πτώση/άνοδος pitch.
- Αριθμοί και τεχνικοί όροι: πρώτη εμφάνιση αργότερα, με παύση πριν/μετά. Όχι γρήγορη ανάγνωση «για να προλάβουμε».
- Ερωτήσεις πρέπει να ακούγονται ως ερωτήσεις. Αν το μοντέλο τις κάνει δηλώσεις, αλλάζει η διατύπωση/chunk ή γίνεται retake, όχι απλώς προστίθεται `?`.
- Κεφαλαία για έμφαση μόνο αν αποδειχθεί ότι το συγκεκριμένο engine τα ερμηνεύει· αλλιώς μπορεί να διαβάσει γράμματα ή να αγνοήσει.

### SSML και εσωτερικό markup

Το SSML ορίζει `<break time="400ms"/>`, `<prosody rate/pitch/volume>`, `<emphasis>`. Όμως τα σύγχρονα expressive μοντέλα συχνά **δεν** υποστηρίζουν πλήρες SSML· άλλα χρησιμοποιούν δικά τους tags. Άρα το Storyloom πρέπει να κρατά δικό του ουδέτερο markup και να το μεταφράζει:

- Kokoro/Piper: chunking + εξωτερικές παύσεις + speed ανά chunk.
- Chatterbox original: exaggeration/cfg/temperature ανά beat + εξωτερικές παύσεις.
- Chatterbox Turbo: paralinguistic tag μόνο όπου υπάρχει αιτία + εξωτερικές παύσεις.
- Orpheus: inline tag + σταθερή φωνή + εξωτερικές παύσεις.
- Zonos: emotion vector + speaking_rate + pitch_std.
- ElevenLabs: audio tag πριν από τη φράση που χρωματίζει.

Οι εξωτερικές παύσεις στο μοντάζ είναι η μόνη εγγυημένη παύση. Το μοντέλο δίνει ερμηνεία· το timeline δίνει ρυθμό.

### Breath insertion

1. Πρώτη επιλογή: native `[breath]`/`<gasp>`/`(inhales)` από το ίδιο μοντέλο/φωνή.
2. Δεύτερη: βιβλιοθήκη αναπνοών παραγμένων από την ίδια συνθετική φωνή, με παραλλαγές έντασης/διάρκειας.
3. Αναπνοή μπαίνει πριν από μακριά/σύνθετη φράση, μετά από κορύφωση, πριν από αποκάλυψη, ή όταν ο χαρακτήρας φοβάται/κουράζεται. Όχι μηχανικά κάθε 2 προτάσεις.
4. Στόχος στάθμης: περίπου −28 έως −18 dB κάτω από την κορυφή της φράσης, χωρίς click, χωρίς ίδιο sample επαναλαμβανόμενο αναγνωρίσιμα.
5. Αν η αναπνοή ακούγεται ως sound effect, αποτυγχάνει. Πρέπει να ακούγεται ως σώμα.

### Pitch/energy contours μετά την παραγωγή

Μικρές διορθώσεις επιτρέπονται, αλλά δεν κατασκευάζουν acting:

- PSOLA/Praat ή ποιοτικό time-stretch για ±3–8% διάρκεια σε φράση.
- Pitch shift ±0.5–1.5 semitones σε ολόκληρο beat, με crossfade, μόνο αν δεν δημιουργεί chipmunk/formant artifact.
- Volume automation ±1–3 dB για κορύφωση/ψίθυρο, πριν από loudness normalization.
- De-esser/ EQ ήπια· η «ζεστασιά» δεν έρχεται από υπερβολικό bass boost.
- Τελικό loudness για βίντεο περίπου −14 LUFS integrated, true peak ≤−1 dBTP, σύμφωνα με το ήδη καλό v7 QC, αλλά η φωνή κρίνεται πριν από μουσική/SFX.

## 7. Word timestamps και συγχρονισμός εικόνας

Κανένα από τα κύρια expressive μοντέλα δεν πρέπει να θεωρηθεί ότι δίνει αξιόπιστα word timestamps παραγωγής χωρίς έλεγχο. Η ασφαλής αρχιτεκτονική:

1. Σύνθεση ανά beat/chunk με γνωστό `start_offset` στο timeline.
2. Forced alignment του γνωστού κειμένου πάνω στο παραγμένο audio με WhisperX/wav2vec2 ή Montreal Forced Aligner.
3. Έλεγχος: κάθε λέξη έχει start/end, μονότονη σειρά, κανένα null, απόκλιση subtitle ≤120 ms σε δειγματοληπτικό έλεγχο.
4. Οι παύσεις που προστίθενται εξωτερικά μετατοπίζουν τα timestamps ντετερμινιστικά.
5. Αν αλλάξει take, ξανατρέχει alignment. Δεν κρατάμε timestamps από άλλο take.

Το Whisper μόνο του δίνει segment/word estimates· το WhisperX κάνει δεύτερο πέρασμα forced alignment με wav2vec2 για word-level timing. Για αγγλικά είναι κατάλληλο. Σε CPU ο 5700X μπορεί να το τρέξει batch· σε GPU θέλει CUDA, άρα στο PC προτιμάται CPU/int8 ή cloud.

## 8. A/B protocol: ίδια φράση, ίδια συνθήκες, τυφλή κρίση

### 8.1 Υποψήφιοι γύρου 1

1. **K0:** Kokoro `af_heart`, τρέχουσα v9 ρύθμιση ~179 wpm. Αναφορά προβλήματος.
2. **K1:** Kokoro `af_heart` ή `af_bella`, directed: 145–155 wpm, breath groups, εξωτερικές παύσεις.
3. **C-Turbo:** Chatterbox Turbo, tags μόνο όπου προβλέπει το markup.
4. **C-Orig:** Chatterbox original, exaggeration/cfg ανά συναίσθημα.
5. **O3:** Orpheus 3B GGUF, μία σταθερή φωνή, tags.
6. **Z1:** Zonos-v0.1, emotion vector, μόνο αν στηθεί χωρίς να καεί χρόνος/credits.
7. **E11:** ElevenLabs v3, μόνο ως paid ceiling, ίδιο κείμενο/tags, αν εγκριθεί μικρό κόστος.
8. Προαιρετικά **Dia** για dialogue/nonverbal δείγμα, όχι για πλήρη αφήγηση.

Δεν μπαίνουν F5/XTTS στο εμπορικό A/B, για να μην κερδίσει μοντέλο που δεν μπορεί να χρησιμοποιηθεί.

### 8.2 Κείμενο δοκιμής

Ίδιο αγγλικό κείμενο 180–240 λέξεων, με beats:

1. Neutral explainer: μηχανισμός Wi-Fi/σήματος.
2. Περιέργεια: ερώτηση.
3. Έκπληξη: ανατροπή.
4. Φόβος: κίνδυνος/απώλεια ελέγχου.
5. Τρόμος: σύντομη κορύφωση, χωρίς ουρλιαχτό.
6. Στεναχώρια: συνέπεια/απώλεια.
7. Χαρά/ανακούφιση: λύση.
8. Αριθμοί/τεχνικοί όροι: `2.4 GHz`, `5 GHz`, ποσοστά, ονόματα.
9. Μακριά πρόταση που απαιτεί breath group.
10. Σύντομη πρόταση-γροθιά μετά από παύση.

Κάθε engine παίρνει το ίδιο νόημα και το ίδιο acting markup, μεταφρασμένο στη δική του σύνταξη. Δεν επιτρέπεται να αλλάξει το σενάριο για να κολακεύει ένα μοντέλο.

### 8.3 Παραγωγή takes

- 3 takes ανά engine για το ίδιο κείμενο, με σταθερό seed όπου υπάρχει.
- Ίδιο loudness πριν από ακρόαση: −16 LUFS για το A/B αρχείο, true peak ≤−1 dBTP, χωρίς μουσική/SFX.
- Ίδια εξωτερική παύση-στόχος όπου το markup ορίζει παύση· καταγράφεται η πραγματική παύση του μοντέλου πριν από διόρθωση.
- Τυφλή ονομασία αρχείων `A/B/C...`, τυχαία σειρά.
- Ο Θανάσης κρίνει πρώτα χωρίς να ξέρει engine: φυσικότητα, κούραση, συναίσθημα, κατανόηση, «θα το άκουγα 10 λεπτά;».
- Μετά αποκαλύπτονται μετρήσεις. Οι μετρήσεις δεν υπερισχύουν της ακρόασης, αλλά εξηγούν την κρίση.

### 8.4 Μετρήσεις

Για κάθε take μετριούνται με Praat/parselmouth ή librosa + forced alignment:

| Μέτρηση | Πώς | Gate / ερμηνεία |
|---|---|---|
| Συνολικό wpm | Λέξεις / συνολική διάρκεια με παύσεις | 145–158 για κύριο δείγμα. |
| Articulation wpm | Λέξεις / διάρκεια χωρίς παύσεις >180 ms | 160–178· κάτω από 155 πιθανή «λάσπη». |
| Pause ratio | Χρόνος παύσεων / σύνολο | Περίπου 12–22%· 0% = βιασύνη, >28% = διάσπαση. |
| Παύσεις ανά λεπτό | Πλήθος >250 ms | Καταγράφεται· δεν υπάρχει μαγικός αριθμός χωρίς κείμενο. |
| Μεγαλύτερη παύση | Max σιωπή | Μόνο σε αποκάλυψη/σκηνή· αλλιώς ≤900 ms. |
| F0 median | Voiced frames, Praat | Σταθερή ταυτότητα φωνής ανά engine. |
| F0 range | p90−p10 σε semitones | Neutral περίπου 4–8 st· έκπληξη/τρόμος μεγαλύτερο, στεναχώρια μικρότερο. |
| F0 SD | Semitones γύρω από median | Πολύ χαμηλό = flat· πολύ υψηλό = αστάθεια/καρικατούρα. |
| Energy/intensity SD | dB σε voiced frames | Πρέπει να αλλάζει ανά beat, όχι ίδιος τοίχος έντασης. |
| Dynamic range φωνής | p95−p10 intensity | Ψίθυρος/κορύφωση διακριτά χωρίς clipping. |
| Breath audibility | Ακρόαση + waveform | Παρούσα όπου έχει αιτία, ποτέ ως effect. |
| WER / προφορά | ASR + ανθρώπινος έλεγχος | 0 λάθη σε αριθμούς/όρους-κλειδιά· συνολικό WER χαμηλό. |
| Voice consistency | Ακρόαση + speaker embedding προαιρετικά | Ίδιο πρόσωπο σε όλα τα beats. |
| RTF / χρόνος | Χρόνος παραγωγής / διάρκεια audio | Παραγωγικό gate ≤3× realtime στο PC ή εγκεκριμένο cloud. |
| Αποτυχίες | Clicks, κομμένες λέξεις, παράξενα φωνήεντα, tag που διαβάστηκε | Οποιοδήποτε tag διαβαστεί φωναχτά = fail take. |

### 8.5 Gates απόφασης

Ένα engine περνά μόνο αν ισχύουν όλα:

1. **Άδεια:** εμπορική χρήση τεκμηριωμένη από LICENSE/model card του ακριβούς checkpoint.
2. **Φυσικότητα:** ο Θανάσης το κρίνει ανθρώπινο/μη κουραστικό σε τυφλή ακρόαση.
3. **Συναίσθημα:** φόβος, έκπληξη, χαρά, στεναχώρια αναγνωρίζονται χωρίς να του πούμε το beat.
4. **Ρυθμός:** 145–158 wpm συνολικά στο κύριο δείγμα, με παύσεις που έχουν αιτία.
5. **Συνέπεια:** ίδια φωνή, ίδια προφορά, κανένα άλμα ταυτότητας ανά πρόταση.
6. **Τεχνικά:** 0 κομμένες λέξεις, 0 διαβασμένα tags, timestamps πλήρη, loudness/true peak εντός στόχου.
7. **Παραγωγή:** χρόνος/κόστος ανεκτά για 2–3 renders την ημέρα, χωρίς εξάρτηση από μη εγκεκριμένα credits.
8. **Μακρά ακρόαση:** δείγμα 3–5 λεπτών δεν κουράζει. Το 20δευτερόλεπτο demo δεν αρκεί.

Αν κανένα open engine δεν περάσει το acting gate, η απόφαση δεν είναι «κρατάμε Kokoro και ελπίζουμε». Οι επιλογές είναι: ElevenLabs paid με ρητή έγκριση κόστους, ή ανθρώπινη φωνή/ηθοποιός με δικαιώματα, ή νέο γύρος με Zonos/Dia/CSM σε cloud. Η Kokoro μένει fallback για ουδέτερα τμήματα μόνο αν η αλλαγή φωνής δεν σπάει την ταυτότητα.

## 9. Προτεινόμενη σειρά υλοποίησης για v10

1. **Πρώτα σκηνοθεσία, μετά μοντέλο.** Μετατροπή ενός υπάρχοντος Wi-Fi αποσπάσματος σε acting markup με beats, παύσεις, έμφαση, συναίσθημα.
2. **K1 directed Kokoro** για να απομονωθεί πόσο από το πρόβλημα είναι ρυθμός/παύσεις και πόσο acting.
3. **Chatterbox Turbo + original** στο ίδιο κείμενο. Turbo για breath/gasp/sigh, original για exaggeration ανά συναίσθημα.
4. **Orpheus GGUF** με σταθερή φωνή και tags, έλεγχος Vulkan/RX 580 ή CPU.
5. **Zonos** μόνο ως στοχευμένη δοκιμή emotion vector, αν τα παραπάνω δεν δώσουν φόβο/στεναχώρια.
6. **ElevenLabs v3** ένα μικρό ceiling δείγμα, μόνο με έγκριση κόστους, για να ξέρουμε πόσο απέχει το open αποτέλεσμα.
7. Κλείδωμα house voice, παραμέτρων ανά συναίσθημα, pause map και timestamp pipeline πριν από πλήρες βίντεο.
8. Πλήρες proof σε ένα βίντεο, κρίση Θανάση, μετά rollout. Καμία αλλαγή στα ήδη καλά οπτικά/μοντάζ επειδή άλλαξε η φωνή· μόνο συγχρονισμός όπου το απαιτεί ο νέος ρυθμός.

## 10. Κίνδυνοι και ανοιχτά σημεία

- **Reference voice:** Chatterbox/Zonos/Dia μπορεί να χρειαστούν reference. Λύση χωρίς κλωνοποίηση προσώπου: default/synthetic house voice, ή δική μας ηχογράφηση με συναίνεση, ή συνθετικό δείγμα από Kokoro/Chatterbox που δεν μιμείται πρόσωπο. Πρέπει να ελεγχθεί αν το reference από Kokoro μεταφέρει επίπεδη προσωδία.
- **Watermark:** Chatterbox PerTh watermark παραμένει. Δεν αφαιρείται.
- **Orpheus άδεια:** Apache-2.0 δήλωση + Llama base. Απαιτείται έλεγχος ακριβούς checkpoint πριν από εμπορική χρήση.
- **GGUF ωριμότητα:** Chatterbox/Orpheus GGUF αρχεία υπάρχουν, αλλά το πλήρες TTS runtime σε RX 580/Vulkan πρέπει να αποδειχθεί με smoke test.
- **Emotion καρικατούρα:** exaggeration/tags εύκολα γίνονται θέατρο. Για explainer, ένταση 0.3–0.65 τις περισσότερες φορές, κορύφωση σπάνια.
- **Ασυνέπεια takes:** expressive μοντέλα είναι στοχαστικά. Χρειάζονται seed, 2–3 takes, επιλογή ανά beat και καταγραφή παραμέτρων.
- **Timestamps:** forced alignment σε κάθε τελικό take, όχι εμπιστοσύνη στο μοντέλο.

## 11. Πηγές

### Kokoro
- https://ondalabs.app/blog/kokoro-tts
- https://voyager.so/resources/models/kokoro
- https://aipedia.wiki/tools/kokoro/

### Chatterbox
- https://huggingface.co/ResembleAI/chatterbox/raw/main/README.md
- https://www.resemble.ai/models/chatterbox-turbo
- https://echora.audio/models/chatterbox-tts
- https://docs.nvidia.com/ace-for-games/chatterbox-tts/nvigi-chatterbox-model-card.html
- https://selfhost.directory/models/resembleai/chatterbox-turbo
- https://ai-game.dev/packages/aigd.tts-chatterbox-turbo

### Orpheus
- https://agentgid.com/assets/orpheus-tts/
- https://forgepc.co.uk/versus/orpheus-tts-vs-kokoro
- https://echora.audio/models/orpheus-tts
- https://www.dograh.com/hub/blogs/orpheus-tts-voice-agents

### Zonos
- https://www.zyphra.com/our-work/beta-release-of-zonos-v-0-1
- https://huggingface.co/Zyphra/Zonos-v0.1-hybrid/blob/main/README.md
- https://echora.audio/models/zonos-tts
- https://huggingface.co/cstr/zonos-v0.1-transformer-GGUF/blob/main/README.md

### Dia / Sesame CSM
- https://github.com/nari-labs/dia
- https://huggingface.co/nari-labs/Dia-1.6B-0626/blob/main/README.md
- https://venturebeat.com/ai/a-new-open-source-text-to-speech-model-called-dia-has-arrived-to-challenge-elevenlabs-openai-and-more
- https://aiwiki.ai/wiki/sesame_csm
- https://echora.audio/models/csm-1b

### Parler / StyleTTS2 / Piper
- https://github.com/huggingface/parler-tts
- https://huggingface.co/parler-tts/parler-tts-large-v1
- https://echora.audio/models/parler-tts
- https://pypi.org/project/styletts2/
- https://www.bland.ai/compare/bland-vs-styletts-2-for-tts
- https://freakyjolly.com/piper-tts-local/
- https://forgepc.co.uk/how-to/how-to-run-piper-tts-server

### Άδειες F5 / XTTS / γενική σύγκριση
- https://feedsmonitor.com/article/which-open-source-tts-models-can-you-use-commercially-6f2930f15e
- https://nextlevel.ai/blog/open-source-vs-proprietary-tts/
- https://voicemodeler.com/guides/open-source-text-to-speech

### ElevenLabs
- https://www.elvory.ai/ai/voice-generator/elevenlabs-v3
- https://aitooltesting.com/reviews/elevenlabs-review/
- https://litmustools.com/review/elevenlabs/

### Ρυθμός, παύσεις, SSML, timestamps, μέτρηση
- https://www.parlixa.com/blog/words-per-minute-voice-over
- https://speechstep.com/how-fast-should-you-talk
- https://foundervoice.app/guides/ideal-speaking-pace-words-per-minute
- https://elocra.pro/en/articles/en-audiobook-narration-pacing
- https://www.retellai.com/glossary/ssml
- https://www.w3.org/TR/spoken-html/
- https://sameralqaisi.me/speech-to-text/techniques/word-level-timestamps-and-subtitle-generation/
- https://medium.com/@dikzma/whisperx-tutorial-word-level-timestamps-for-captions-95f95b311cd7
- https://drivendata.co/blog/speech-for-ml

### RX 580 / Vulkan
- https://dev.to/aivisionslab/running-local-ai-on-an-amd-rx-580-in-2026-the-complete-vulkan-guide-52a5
- https://huggingface.co/aivisionslab/ai-local-rx580-stack
- https://ollama-windows-doctor.win/ollama-amd-gpu-windows
