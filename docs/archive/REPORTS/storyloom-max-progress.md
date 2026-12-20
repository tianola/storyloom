# Storyloom Max Progress — 19/12/2026

Ενημέρωση σε κάθε ολοκλήρωση. Coordinator απαντά ερωτήσεις experts όπου γνωρίζει,
μόνο πραγματική απόφαση Θανάση σημειώνεται εδώ και συνεχίζονται τα υπόλοιπα.

| Βήμα | Owner | Status | Απόδειξη | Blocker |
|---|---|---|---|---|
| Ultra πλάνο 775 γραμμές | planner | DONE | storyloom-ultra-quality-plan-2026-12-19.md | — |
| Packs 4 θεμάτων | research | DONE | storyloom-shorts-next4-packs.md | — |
| Wi-Fi final 1080x1920+publish pack | wifi expert | DONE | final mp4, QC 0 errors, REA median 31ms, commit 61ca28e | απόφαση Θανάση 01:46 μόνο αρχείο όχι δημοσίευση, git corrupt object προϋπάρχον |
| Παραγωγή 4 drafts | production | DONE | QC PASS 4/4, density PASS, commit 43cf795 | 2.5D όχι φωτογραφικό 3D |
| Materials+lighting | expert | DONE | 28 υλικά, 10 rigs, tests 24/24, sparse 0/8 | detail warns radar/webcam |
| Dressing+anchor | expert | DONE | tests 21 pass, sparse 0/15, transforms 86 | schematic proof, Blender integration εκκρεμεί |
| Motion+typography | expert | DONE | tests 15/15, still 0.0s, OCR 320px exact | tesseract λείπει VM, template OCR |
| Sound+grade | expert | DONE | tests 17/17, LUFS -14.0, TP -3.4, gates PASS | proof voice synthetic proxy |
| Cast+packaging | expert | DONE | tests 15/15, 5 thumbnails 320px, 0 errors | Wi-Fi claims ledger PC εκκρεμεί |
| Pipeline/QC consistency | expert | DONE | 29 gates, tests 18/18, fixtures PASS/FAIL | integration πυρήνα εκκρεμεί |
| Integration πυρήνα PC | coordinator | DONE | finish.py+density.py gates, commits 61ca28e+43cf795, tests 21+7 | expert modules VM έτοιμα για μεταφορά |
| QC/REA 5 βίντεο | coordinator | DONE | Wi-Fi 0 errors, 4 drafts PASS, word-sync 31-56ms 100% | ASR gate 4 drafts δεν έτρεξε |
| Δημοσίευση Wi-Fi | coordinator | OUT OF SCOPE | απόφαση Θανάση 01:46 μόνο upload-ready αρχείο | μέχρι νεότερης εντολής |

## Ερωτήσεις για Θανάση
- ΚΛΕΙΣΤΟ 01:46: Θανάσης «μόνο έτοιμο αρχείο, όχι δημοσίευση ακόμα».

## Wi-Fi expert update (01:22)
- DONE: πυρήνας `storyloom/finish.py` (ScaledDraw/shadows/foreground parallax/
  gradient/plaster/dust/grade-vignette-grain) κοινός short+long· `render.py`
  στο ίδιο core· config `quality`· QC κόβει draft canvas/χωρίς soft captions/
  mono/<48kHz, WARN hook/dark/clipping/saturation· packaging promise/variants·
  sound cue audit· DESIGN-BIBLE quality πίνακας.
- DONE: Wi-Fi scene density (parallax 3 επιπέδων, PCB ανατομία άγκυρας, set
  dressing, micro-animations, ανθρώπινη φιγούρα, label hierarchy, soft
  captions, ήχος hit/event + 3 act states). Stills πριν/μετά + thumbnail
  3 variants 320px κοιτάχτηκαν· 2 finish bugs βρέθηκαν/διορθώθηκαν από stills.
- DONE: targeted tests PC 21 passed (quality+wifi+remake core).
- DONE: claims με πρωτογενείς πηγές (IEEE 802.11bf-2025 26/09/2025, MIT
  RF-Pose, CMU 24 regions 3TX+3RX, Rogers/Xfinity WiFi Motion, NIST CSI
  breathing, Kokoro Apache-2.0).
- RUNNING: τελικό render 1080×1920, QC/REA/ASR, publish pack, commits.
- BLOCKER (Θανάση): κανάλι Storyloom original ασαφές σε repo/config/docs·
  δεν δημοσιεύεται πουθενά μέχρι απόφαση καναλιού/πλατφόρμας.
- DONE Wi-Fi final: 1080×1920 native render 72,1s, QC WARN 0 errors
  (hook detector 3/12s, declared 4/12s), REA word-sync median 31ms/100%,
  ASR WER 3,8%, -14,08 LUFS / -1,43 dBTP, soft captions eng.
- DONE commit `61ca28e` branch storyloom-remake (16 αρχεία, όχι push/merge).
  Σημείωση: git pack corrupt object προϋπάρχον (wifi.py/config.json HEAD
  blobs)· staged μέσω hash-object+update-index. density.py άλλου expert
  δεν αγγίχτηκε.
- Αρχεία: your_files/storyloom-remake-short-wifi-final.mp4,
  -thumbnail.png, -publish-pack.md, storyloom-wifi-before-after.jpg.
