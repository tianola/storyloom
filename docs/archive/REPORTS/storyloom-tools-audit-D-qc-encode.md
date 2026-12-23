# Storyloom Tools Audit D — QC/ASR/REA, Assembly/Encode, Packaging/Thumbnail

Ημερομηνία έρευνας: 2026-12-20. Εύρος: μόνο QC/ASR/REA, assembly/encode, packaging/thumbnail.
Κανόνας: αντικατάσταση μόνο με αποδεδειγμένα καλύτερο test στο δικό μας υλικό· αλλιώς μένει και εξηγείται γιατί.
Κανένα βαρύ render στο PC· τα tests έγιναν στο VM, σε απόσπασμα 2s. Καλά κομμάτια άθικτα.

## 0. Τρέχουσα κατάσταση (μετρημένη, όχι από μνήμη)

- Wi-Fi v5 master: 1080×1920, 30fps, H.264 High, yuv420p, 23,58 Mbps video, AAC 48kHz stereo 354 kbps,
  mov_text subtitles, 73,04s, 218.628.793 bytes, moov στην αρχή (faststart OK),
  **color tags: unknown/unknown/unknown** (ffprobe 2026-12-20) — πραγματικό gap, βλ. §4.
- Assembly (make_v3.py): `libx264 -crf 17 -preset medium`, AAC 384k, preview 720×1280 CRF18 medium.
- ASR gate: faster-whisper, αλλά **ασυνέπεια calibration**: `asr_check.py` = medium.en, gate ≤8%·
  v5 spec S1 = ≤4,0%· v5 πραγματικό αποτέλεσμα = **base.en, per-utterance, WER 2,95%** (237 λέξεις, 7 λάθη).
  Τρία διαφορετικά ζεύγη μοντέλο/κατώφλι. Αυτό πρέπει να κλειδώσει σε ένα δηλωμένο ζεύγος πριν από κάθε αλλαγή εργαλείου.
- REA: clean-room `~/workspace/storyloom-rea/` (OpenCV+numpy+ffmpeg, τοπικό, χωρίς δίκτυο),
  12 βίντεο αναλυμένα, summary: median cuts 5,79/min, events 18,86/min, still 14,5%, word-sync 96,95% εντός 0,3s.
- OCR gate: tesseract **αν υπάρχει**· στο VM δεν υπάρχει, άρα το caption OCR readback είναι σιωπηλά optional.
  Gate που δεν τρέχει δεν είναι gate.
- VM περιβάλλον: ffmpeg 8.1.2, Pillow 10.2.0, numpy 1.26.4· faster-whisper/OpenCV/tesseract/torch **μη εγκατεστημένα**
  (μοντέλα base/small/medium.en υπάρχουν σε HF cache). NVENC encoders δηλωμένοι αλλά χωρίς GPU: `Cannot load libcuda.so.1`.
  libvmaf filter **απουσιάζει** από το build.

## 1. Κύριος πίνακας

| Περιοχή | Τρέχουσα | Τελευταία έκδοση (πηγή/ημ/νία) | Εναλλακτικές εξετασμένες | Απόφαση + απόδειξη |
|---|---|---|---|---|
| ASR runtime | faster-whisper (έκδοση μη pinαρισμένη, μη εγκατεστημένη στο VM) | 1.2.1, 2025-10-31, MIT [1] | WhisperX 3.8.6 (2026-05-25, BSD-2) [2]· whisper.cpp v1.9.5 [1]· NeMo/Parakeet [3] | **ΜΕΝΕΙ + pin 1.2.1.** Ίδιο μοντέλο/ρυθμίσεις κάθε φορά απαιτεί το spec S1· αλλαγή runtime αλλάζει το WER χωρίς να αλλάξει η αφήγηση. |
| ASR μοντέλο gate | base.en (v5) / medium.en (asr_check) — ασυνέπεια | distil-large-v3.5: short-form OOD WER 7,08% vs turbo 7,30%, 1,46× RTFx, MIT, English-only [4]· Parakeet-TDT-0.6B-v2: 6,05% avg WER, CC-BY-4.0 [3] | large-v3-turbo 809M, WER 7,25–7,30% [4]· Parakeet v3 25 γλώσσες, 6,34% [3] | **ΜΕΝΕΙ base.en ως gate καταληπτότητας** (αδύναμο μοντέλο = αυστηρότερος έλεγχος· δυνατό μοντέλο κρύβει ελαττώματα αφήγησης). Distil/Parakeet μόνο ως δεύτερος cross-check μετά από A/B στο ίδιο wav (§2). Πρώτα κλείδωμα: ένα μοντέλο, ένα κατώφλι, δηλωμένα στο report. |
| Word timestamps | faster-whisper word marks / TTS timing | WhisperX forced alignment wav2vec2, <100ms drift [2] | — | **ΔΕΝ μπαίνει WhisperX.** Βαρύ (torch+pyannote), και λέξεις με ψηφία/σύμβολα δεν alignάρονται αξιόπιστα [2] — ακριβώς το «802.11bf» του S3. Το πρόβλημά μας δεν είναι timestamp drift. |
| WER υπολογισμός | custom normalize/wer στον κώδικα | jiwer 4.0.0, 2025-06-19, Apache-2.0 [5] | — | **Υιοθέτηση υπό test:** τρέξιμο jiwer πάνω στα ίδια ref/hyp του v5· αντικατάσταση μόνο αν δώσει ίδιο 2,95% (±0,01). Τυποποιημένος ορισμός > custom. |
| REA ανάλυση | clean-room OpenCV/numpy/ffmpeg | PySceneDetect 0.7.4, 2026-12-05, BSD-3 [6]· OpenCV 5.0/5.1 (2026) [7] | PySceneDetect Content/AdaptiveDetector | **ΜΕΝΕΙ REA.** Οι μετρικές μας (still runs, easing width, word-sync, loudness, hook) δεν υπάρχουν έτοιμες αλλού. PySceneDetect μόνο ως cross-check cuts σε ένα βίντεο· αν διαφωνεί συστηματικά, διερεύνηση, όχι αντικατάσταση. OpenCV 5.x = major, μόνο με regression test στα 12 outputs. |
| OCR captions/thumbnail | tesseract optional, απόν στο VM | PaddleOCR 3.8.0, 2026-12-03, Apache-2.0, PP-OCRv6 [8]· Tesseract 5.5.5, 2026-11-26, Apache-2.0 [8] | EasyOCR 1.7.2 (2024-09, στάσιμο) [8]· RapidOCR/ONNX | **Test PaddleOCR vs Tesseract** σε caption crops 320px + thumbnail· αντικατάσταση μόνο με χαμηλότερο CER στο δικό μας υλικό. EasyOCR απορρίπτεται (2+ χρόνια χωρίς release, βαρύ torch). Μέχρι το test: tesseract γίνεται **υποχρεωτικό** στο final profile, όχι optional. |
| Video QC φίλτρα | custom gates + REA | ffmpeg 9.1 «Gauss», 2026-11-20 [9] (τρέχον VM 8.1.2) | blackdetect/freezedetect/silencedetect (ήδη στο 8.1.2) | **Προσθήκη** black/freeze/silence detect ως hard gates (δωρεάν, ήδη διαθέσιμα). Upgrade ffmpeg 8.1.2→9.1 μόνο μετά από regression στο assembly (βελτιώσεις AAC encoder στο 9.1 [9] μας αφορούν, αλλά δεν αλλάζουμε encoder αθόρυβα). |
| Encode quality metric | SSIM ad-hoc / κανένα | libvmaf 3.2.1, 2026-09-14, BSD+Patent· VMAF v1 models Ιούνιος 2026 [10] | PSNR/SSIM (ήδη στο ffmpeg) | **Προσθήκη μόνο για encode A/B**, όχι content QC (full-reference: θέλει master). Το build δεν έχει libvmaf· θέλει build με `--enable-libvmaf`. Μέχρι τότε SSIM, δηλωμένο ως proxy. |
| Upload encode | libx264 CRF17 medium, 23,6 Mbps | SVT-AV1 4.3.0 Νοέμβριος 2026, BSD-3-Clause-Clear [11]· YouTube: H.264 High 4:2:0 BT.709, 1080p SDR 8 Mbps σύσταση (όχι cap) [12] | SVT-AV1 preset 4–6 (~46–58% λιγότερα bits σε ίσο VMAF [13])· NVENC H.264 (+5–10% bits vs x264 medium [14])· NVENC AV1 (−30–40% [14], θέλει RTX40+) | **ΜΕΝΕΙ H.264 CRF17.** Το YouTube ξανακωδικοποιεί· AV1 upload δεν δίνει τίποτα στον θεατή, μόνο μικρότερο upload και πολύ αργότερο encode (§3 test). NVENC: χωρίς GPU στο VM, RX 580 στο PC δεν έχει NVENC, T4 Kaggle παλιάς γενιάς. Τα 23,6 Mbps είναι headroom για το re-encode, όχι σπατάλη. |
| Assembly tags/GOP | moov μπροστά OK· color unknown | YouTube: BT.709, closed GOP μισό fps, CABAC, 2 B-frames [12] | — | **Διόρθωση (αποδεδειγμένο gap):** `-color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 15 -movflags +faststart` ρητά. Μηδενικό κόστος ποιότητας. |
| Subtitles | mov_text embedded | — | sidecar SRT/VTT | **Προσθήκη sidecar SRT** στο publish pack· το embedded mov_text δεν γίνεται αξιόπιστα caption track στο YouTube. Το burned-in κάτω παραμένει κύριο. |
| Thumbnail | Pillow procedural, 1080×1920, 3 variants | Pillow 13.0.0, 2026-10-16, MIT-CMU (security fixes) [15]· YouTube Shorts thumb σύσταση 2160×3840, min ύψος 640, JPG/PNG ≤50MB [12] | Canva/online editors· sharp (Node) | **ΜΕΝΕΙ Pillow procedural** (deterministic, δικό μας hero frame, καμία άδεια τρίτου). **Upgrade Pillow 10.2→13.0.0** (security). ΔΕΝ κάνουμε upscale 1080→2160 (ψεύτικη ανάλυση)· αν θέλουμε 2160×3840, render hero σε 2× από την αρχή. |
| Packaging | publish pack md, τίτλος/thumb text/πηγές | YouTube Test & Compare έως 3 thumbnails [12] | — | **ΜΕΝΕΙ.** Τα 3 variants ήδη ταιριάζουν στο Test & Compare. Καμία αλλαγή χωρίς δεδομένα CTR. |

## 2. ASR: γιατί δεν αλλάζει το gate μοντέλο

Το WER gate μετρά **καταληπτότητα αφήγησης**, όχι ικανότητα ASR. Parakeet v2 (6,05% avg WER [3]) και
distil-large-v3.5 (7,08% short-form OOD [4]) είναι δυνατότερα μοντέλα από base.en· θα έριχναν το WER
χωρίς να βελτιωθεί η φωνή, ακυρώνοντας το κατώφλι ≤4% που βαθμονομήθηκε σε base.en (v5: 2,95%).
Επιπλέον Parakeet = NeMo/PyTorch βαρύ stack, ενώ το faster-whisper τρέχει CPU int8.
WhisperX απορρίπτεται για ψηφία/σύμβολα στο alignment [2] («802.11bf», «twenty-four» είναι S3 keywords).

**Test που θα δικαιολογούσε αλλαγή** (δεν έγινε· θέλει εγκατάσταση + ίδιο wav, ελαφρύ, όχι PC render):
ίδιο καθαρό voice wav, base.en vs medium.en vs distil-large-v3.5 vs Parakeet-v2, ίδιο normalization,
WER + keyword 14/14 + χρόνος. Αλλαγή μόνο αν το νέο μοντέλο πιάνει ελάττωμα που το base.en χάνει
(π.χ. keyword λάθος που base.en «διορθώνει» από context) — όχι απλώς χαμηλότερο WER.

**Άμεση διόρθωση χωρίς test:** κλείδωμα ενός ζεύγους. Πρόταση: base.en, per-utterance, beam 5,
vad off, gate ≤4,0% (το v5 spec S1), δηλωμένα σε κάθε report· το παλιό ≤8%/medium.en αποσύρεται ρητά.

## 3. Encode test (VM, 2s απόσπασμα v5 στα 30s, 1080×1920)

Reference: CRF12 veryfast από το master (όχι ασυμπίεστο· άρα SSIM είναι σχετικό, όχι απόλυτο).

| Encode | Bytes (2s) | SSIM vs ref | Σημείωση |
|---|---|---|---|
| libx264 CRF17 medium (τρέχον) | 7.275.252 | 0,982829 | baseline |
| libx264 CRF17 slow | 7.264.748 (−0,14%) | 0,983176 | αμελητέο κέρδος· **medium μένει** |
| libx264 CRF20 medium | 4.383.176 (−40%) | 0,969211 | μικρότερο αλλά χάνει headroom re-encode |
| SVT-AV1 CRF28 preset6 tune=0 | 2.638.108 (−64%) | 0,963703 | πολύ μικρότερο, χαμηλότερο SSIM, ~1 λεπτό για 2s στο VM |
| SVT-AV1 CRF24 preset6 | δεν ολοκληρώθηκε | — | σκοτώθηκε ημιτελές μετά από >90s μόνο για αυτό το encode (1,5 vCPU VM) |
| NVENC H.264 | — | — | `Cannot load libcuda.so.1`, χωρίς GPU |

Προσοχή μεροληψίας: το reference είναι x264 CRF12, άρα το SSIM ευνοεί την οικογένεια x264.
Το συμπέρασμα «AV1 μικρότερο αρχείο» στέκει· το «AV1 καλύτερη ποιότητα σε ίσα bits» δεν αποδεικνύεται
από αυτό το test και δεν χρειάζεται: το upload αρχείο δεν είναι αυτό που βλέπει ο θεατής.

Συμπέρασμα ανεξάρτητα από τα νούμερα: για Short που το YouTube θα ξανακωδικοποιήσει σε δικό του
ladder, το κριτήριο δεν είναι bits/ποιότητα στο upload αρχείο αλλά **ποιότητα που επιβιώνει το
re-encode** + χρόνος/αξιοπιστία assembly. AV1 κερδίζει σε μέγεθος, χάνει σε χρόνο encode και σε
συμβατότητα preview/master, χωρίς όφελος θεατή. NVENC κερδίζει σε ταχύτητα που δεν είναι το
bottleneck (το render είναι), χάνει 5–10% bits σε ίση ποιότητα [14] και δεν υπάρχει στο hardware μας.

Preset slow vs medium στο ίδιο CRF17: υιοθετείται μόνο αν το test δείξει ουσιαστικά μικρότερο αρχείο
(>5%) σε ανεκτό χρόνο· αλλιώς medium μένει (assembly δεν πρέπει να γίνει δεύτερο render).

## 4. Αποδεδειγμένα gaps που διορθώνονται χωρίς αλλαγή εργαλείου

1. **Color tags unknown** στο v5 master → ρητά BT.709 tags (YouTube σύσταση [12]). Χωρίς tags,
   players/YouTube μαντεύουν· σε σκοτεινό υλικό αυτό αλλάζει μαύρα.
2. **ASR calibration ασυνέπεια** (base/medium, 4%/8%) → ένα κλειδωμένο ζεύγος, §2.
3. **OCR gate optional/απόν** → υποχρεωτικό στο final, αλλιώς δηλώνεται FAIL όχι σιωπηλό pass.
4. **Pillow 10.2.0** → 13.0.0 (security release 2026-10-16 [15]).
5. **ffmpeg 8.1.2** → 9.1 μετά από regression test assembly+QC σε ένα short· όχι αθόρυβα.
6. **Sidecar SRT** μαζί με mov_text.
7. **Environment gap:** στο VM το REA δεν τρέχει καν (`ModuleNotFoundError: cv2`, επαληθεύτηκε 2026-12-20),
   ούτε faster-whisper/tesseract υπάρχουν. Χρειάζεται pinned venv/requirements για QC
   (faster-whisper==1.2.1, opencv, Pillow>=13, tesseract binary) ώστε τα gates να τρέχουν παντού ίδια.
   Gate που εξαρτάται από το τι τυχαίνει να είναι εγκατεστημένο δεν είναι hard gate.

## 5. Τι μένει άθικτο και γιατί

- REA clean-room: δικές μας μετρικές, τοπικό, χωρίς άδεια τρίτου, 12 βίντεο baseline.
- faster-whisper + base.en gate: βαθμονομημένο, ελαφρύ CPU, συγκρίσιμο ιστορικά.
- libx264 CRF17 medium upload master: headroom για YouTube re-encode, παντού συμβατό.
- Pillow procedural thumbnail από hero frame, 3 variants: deterministic, χωρίς stock/AI imagery.
- Loudness ~−14 LUFS, captions κάτω, motivation manifest: εκτός εύρους, δεν αγγίζονται.

## Πηγές (web, ελεγμένες 2026-12-20)

[1] faster-whisper 1.2.1 (2025-10-31, MIT), WhisperX 3.8.6, whisper.cpp v1.9.5 — https://ete.ua/en/faster-whisper-whisperx-chy-whisper-cpp-rushii-dlia-gpu/
[2] WhisperX 3.8.6 (2026-05-25, BSD-2), wav2vec2 alignment, ψηφία χωρίς timing — https://huiahub.com/blog/whisper-vs-whisperx · https://sumguy.com/faster-whisper-vs-whisperx/
[3] Parakeet-TDT-0.6B-v2/v3, WER 6,05%/6,34%, CC-BY-4.0, v3 25 γλώσσες (2025-08-14) — https://duowave.live/models/parakeet · https://build.nvidia.com/nvidia/parakeet-tdt-0_6b-v2/modelcard
[4] distil-large-v3.5 vs large-v3-turbo WER/RTFx, MIT — https://huggingface.co/distil-whisper/distil-large-v3.5
[5] jiwer 4.0.0 (2025-06-19, Apache-2.0) — https://pypi.org/project/jiwer/4.0.0/
[6] PySceneDetect 0.7.4 (2026-12-05, BSD-3) — https://github.com/Breakthrough/PySceneDetect
[7] OpenCV 5.0 (2026-06), Apache-2.0· Pillow quarterly — https://blog.mickeyzzc.top/en/posts/physical-world/opencv-ecosystem-survey/
[8] PaddleOCR 3.8.0 (2026-12-03) / Tesseract 5.5.5 (2026-11-26) / EasyOCR 1.7.2 (2024-09-24), όλα Apache-2.0 — https://paddleocr.dev/compare · https://idp-software.com/guides/open-source-ocr/
[9] FFmpeg 9.1 «Gauss» (2026-11-20) — https://ffmpeg.org/
[10] libvmaf 3.2.1 (2026-09-14), VMAF v1 (Ιούνιος 2026), BSD+Patent — https://github.com/Netflix/vmaf · https://www.forasoft.com/learn/video-quality/articles-vqm/vmaf-explained
[11] SVT-AV1 4.3.0 (Νοέμβριος 2026), BSD-3-Clause-Clear — https://www.forasoft.com/learn/video-quality/articles-vqm/codec-comparison-real-content · https://dev.encode.wiki/tools/software-encoders/svt-av1
[12] YouTube upload/thumbnail συστάσεις, ελεγμένες Νοέμβριος–Δεκέμβριος 2026 — https://gridstats.io/social-media-sizes/youtube/ · https://compilm.com/guides/youtube-launch-video/
[13] SVT-AV1 −46–58% bits vs x264 medium σε ίσο VMAF — https://www.forasoft.com/learn/video-quality/articles-vqm/encoder-comparison-x264-x265-svt-av1
[14] NVENC H.264 +5–10% bits vs x264 medium· NVENC AV1 −30–40% — https://blog.blazingcdn.com/en-us/hardware-vs-software-video-encoding-nvenc-qsv-and-x264
[15] Pillow 13.0.0 (2026-10-16, MIT-CMU, security) — https://taeganglee.com/en/oss/2026-11-23-oss-pillow-python-image-processing
