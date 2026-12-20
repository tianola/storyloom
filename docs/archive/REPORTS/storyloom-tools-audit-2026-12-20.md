# Storyloom pipeline tools audit — 2026-12-20

Εντολή Θανάση 03:30 EET: όλα latest, εναλλακτικά καλύτερα εργαλεία με έρευνα, αντικατάσταση μόνο αποδεδειγμένα καλύτερη σε test/οπτική σύγκριση. Καλά κομμάτια άθικτα, μόνο Wi-Fi proof, καμία δημοσίευση, κανένα βαρύ render PC, Kaggle benchmark αδιάκοπο.

## Σύνοψη αποφάσεων

| Τομέας | Τρέχον | Απόφαση |
|---|---|---|
| Render | Blender 5.3.1 Eevee TAA64 RT1:1 volumetrics128 MB0.5/8 AgX | ΜΕΝΕΙ latest stable· Cycles/ACES2/bloom/voltile2 μόνο A/B probe μετά benchmark |
| Cloud | Kaggle T4x2 free 30h, Modal ≤1$ fallback | ΜΕΝΕΙ· SheepIt/Colab/Lightning/ZeroGPU απορρίπτονται τεκμηριωμένα· LPT dual-GPU split −3,4% makespan υιοθέτηση με μετρημένα βάρη |
| Rig/gait | Rigify + procedural IK slide 1,4mm cadence 109 | ΜΕΝΕΙ· 100STYLE CC BY 4.0 μόνο A/B αναφορά· AMASS/SMPL/LAFAN1 εμπορικά απαγορευμένα |
| Physics | Blender native | ΜΕΝΕΙ· Jolt/MuJoCo χωρίς integration, Ragdoll/Cascadeur πληρωμένα χωρίς πρόβλημα |
| TTS | Kokoro Apache-2.0 native word timing | ΜΕΝΕΙ pin+hash· Qwen3-TTS μόνο blind A/B Θανάση· F5/XTTS/Piper/Chatterbox απορρίπτονται άδεια/συντήρηση |
| Alignment | native timing πηγή αλήθειας | ΜΕΝΕΙ· MFA μόνο QC deviation gate· stable-ts archived, MMS CC BY-NC |
| Captions | ASS/libass karaoke κάτω | ΜΕΝΕΙ |
| SFX/music | procedural causal deterministic | ΜΕΝΕΙ· MusicGen CC BY-NC απόρριψη· ACE-Step μόνο blind bed challenger |
| Loudness | −14 LUFS/−1dBTP two-pass loudnorm | ΜΕΝΕΙ + pyloudnorm cross-check QC |
| ASR QC | faster-whisper base.en WER gate | ΜΕΝΕΙ pin 1.2.1· ισχυρότερα μοντέλα ακυρώνουν κατώφλι· κλείδωμα calibration ζεύγους |
| Encode | libx264 CRF17 medium | ΜΕΝΕΙ μετρημένο· AV1/NVENC χωρίς όφελος· ρητά BT.709+GOP15+faststart |
| REA/OCR | clean-room REA | ΜΕΝΕΙ· PySceneDetect cross-check, PaddleOCR vs Tesseract test, pinned QC venv |
| Thumbnail | Pillow procedural | ΜΕΝΕΙ, upgrade 13.0.0 security |

## Αποδεδειγμένα gaps προς διόρθωση (επόμενη έκδοση μετά benchmark/probe)
1. Compositor ανύπαρκτος: bloom variant A/B, απόφαση Θανάση side-by-side.
2. Color tags unknown στο v5 master → BT.709 ρητά, GOP 15, faststart, sidecar SRT.
3. ASR calibration ασυνέπεια base.en/≤4% vs medium.en/≤8% → ένα κλειδωμένο ζεύγος.
4. QC venv pinned (cv2/faster-whisper/tesseract απόντα στο VM) αλλιώς hard gates περιβαλλοντικά.
5. ffmpeg 8.1.2→9.1 μόνο μετά regression· black/freeze/silence detect.
6. Bundle README «benchmark κάθε GPU» ξεπερασμένο (P100 retired 2026-09-15).
7. Skill ασυμφωνία Mixamo vs Rigify: διόρθωση license ledger αλήθειας.
8. Kokoro upstream ήσυχο από 2025-08: pin έκδοση+weights hash.

## Λεπτομέρειες ανά expert
- [A render/cloud](sandbox://workspace/your_files/storyloom-tools-audit-A-render-cloud.md) + probe script
- [B animation/physics](sandbox://workspace/your_files/storyloom-tools-audit-B-animation-physics.md)
- [C audio](sandbox://workspace/your_files/storyloom-tools-audit-C-audio.md)
- [D QC/encode](sandbox://workspace/your_files/storyloom-tools-audit-D-qc-encode.md)

## Σειρά εκτέλεσης
Benchmark → probe 30 καρέ → A/B probes (bloom/aces2/voltile2, 100STYLE, OCR) στο ίδιο Kaggle session → απόφαση Θανάση → bundle αναθεώρηση → full render. Καμία αντικατάσταση χωρίς απόδειξη.
