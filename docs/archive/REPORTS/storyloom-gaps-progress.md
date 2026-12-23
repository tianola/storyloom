# Storyloom Gaps Progress — 19/12/2026

| Βήμα | Owner | Status | Απόδειξη | Blocker |
|---|---|---|---|---|
| Πλάνο gaps | coordinator | DONE | storyloom-gaps-plan-2026-12-19.md | — |
| Gap1 Blender 3D templates+stills | blender-3d expert | DONE (expert) | 5 anchors, stills οπτικά ελεγμένα coordinator, gate tests 5/5, 32spp+RT 2,40s/frame | integration+v2 renders coordinator |
| Gap2 QR/Radar narration speed | narration expert | DONE (expert) | QR 195,1→212,8 wpm, Radar 199,7→211,6, pitch +0,09 ημιτόνια, ASR 4,69% και τα δύο, gate tests 18/18 | Wi-Fi FAIL/GPS WARN στο νέο gate → v2 re-voice απόφαση coordinator |
| Gap3 ASR gate 5 βίντεο | asr expert | DONE (expert), webcam WARN ανοιχτό | WER Wi-Fi 4,22 GPS 2,87 Radar 7,56 QR 7,63 Webcam 9,64 WARN, gate PASS≤8 WARN8-12 FAIL>12, tests 12/12, fixtures 0%/90,9% | webcam κλείνει μόνο v2 re-voice+re-run· caption bug 3 cues διόρθωση πυρήνα |
| Gap4 Git fsck+backup+repair | git expert | DONE | fsck exit0, 383/383 objects verified, bundle 11GB verify ok, refs/stashes identical | όχι gc/repack χωρίς fsck· backups 19,9+11+14,1GB διαγραφή μόνο απόφαση Θανάση |
| Integration πυρήνα PC | integration expert | DONE commit 952e38d | gates narration/ASR/3D + captions split-never-truncate + pronunciation + density manifest + CLI final profile + docs/skill· tests core subset 76 passed· hybrid: Blender anchor 90f/anchor 32spp+RT time-warped σε word timings + 2.5D captions/labels/hero/finish | κανένα push/merge/gc |
| v2 φωνές | integration expert | RUNNING iter6 | Wi-Fi 216,6wpm final ASR 4,64 PASS· GPS 215,2 final 6,56 PASS· Webcam 217,5 voice ~6,8· QR 212,7/Radar 217,2 voice ASR μέτρηση· A/B: hyphen/CAPS respellings βλάπτουν, comma-prosody + synonym swaps (splashed/ordinariness/car papers) βοηθούν | QR/Radar WER ≤8 final mix |
| Blender anchor sequences | integration expert | DONE | 5/5 anchors 90f 32spp+RT Scheduled Task, stills v2 320px οπτικά ελεγμένα (captions/label/hero αναγνώσιμα, anatomy ορατή, όχι slop) | full v2 renders μετά τελικές φωνές |
| v2 renders+QC | integration expert | RUNNING | Wi-Fi/GPS rendered Scheduled Task, density/narration/3D/ASR PASS, QC WARN saturation/black-clip → grade fix (color 0.86+shadow lift) re-render· Webcam render σε εξέλιξη | QR/Radar render μετά φωνή PASS |

## Ερωτήσεις για Θανάση
- Καμία προς το παρόν. Δημοσίευση εκτός scope (απόφαση 01:46).

## Κανόνας 03:01
Δεν βιαζόμαστε· σωστά όλα. Ό,τι δεν περνάει μέτρηση/οπτικό έλεγχο
ξαναγίνεται. Κανένα «ολοκληρώθηκε με gaps».

## PAUSE 05:35 EET (εντολή Θανάση)
Όλα τα βαριά PC renders/jobs παγώνουν άμεσα, ασφαλές suspend χωρίς
απώλεια δουλειάς. Κανένα νέο βαρύ job. Συνέχιση ΜΟΝΟ όταν το πει ο
Θανάσης.

## PAUSE 19/12 05:35 EET (εντολή Θανάση)
Βαριά PC jobs παγωμένα: make_v2 QR render python PID 27288 + parent 21472
suspended (CPU παγωμένο, threads Suspended), ffmpeg PID 30672 είχε ήδη
τελειώσει πριν το suspend. Scheduled tasks StoryloomAnchorsV2/PipFW/
V2RenderA-F disabled ώστε να μην ξεκινήσει νέο βαρύ job. Συνέχιση ΜΟΝΟ
όταν το πει ο Θανάσης (resume processes + re-enable tasks).

## PAUSE 19/12/2026 05:36 EET (εντολή Θανάση 05:35)
- Βαριά δουλειά PC ΠΑΓΩΜΕΝΗ, κανένα νέο βαρύ job μέχρι να το πει ο Θανάσης μέσω coordinator.
- Έτρεχε: Scheduled Task StoryloomV2RenderF, QR v2 render (make_v2.py --slug qr-car-factories --render), frame 2100/2124 στο log work/shorts-v2/render-v2f.log.
- Suspend χωρίς kill: NtSuspendProcess status 0x0 σε python PIDs 21472 (.venv launcher) + 27288 (render process, CPU 290,6s, WS ~302MB). Blender δεν έτρεχε. ffmpeg PID 4892 είχε ήδη τελειώσει/εξαφανιστεί στον έλεγχο μετά το suspend — το encode ήταν στο τέλος (2100/2124)· loudnorm 2nd pass/preview/contact/thumbnails QR ΔΕΝ έχουν γίνει.
- Όλα τα Storyloom Scheduled Tasks disabled: AnchorsV2, V2RenderA-F, PipFW (disable δεν σκοτώνει running, απλώς δεν ξεκινά νέο).
- Resume (μόνο με εντολή Θανάση): NtResumeProcess στα PIDs 21472+27288 (αν ζουν ακόμη· αν το PC έκανε restart, τα suspended χάθηκαν) → το bat συνεχίζει μόνο του σε Radar render. Αν το QR render σκάσει με broken pipe επειδή το ffmpeg έφυγε, ξανατρέξε QR render από την αρχή (~5min) και μετά Radar. Μετά: QC/ASR QR+Radar, previews/thumbnails/publish packs στο your_files, commit v2 artifacts.
- Κατάσταση gates πριν pause: Wi-Fi/GPS/Webcam v2 ALL PASS (QC/density/narration/3D/ASR/captions)· QR/Radar νέες φωνές (214,3/216,5 wpm) + bed 0,32 + script swaps, render/QC εκκρεμούν. Full regression 1296 passed. Core commit 952e38d, κανένα push/merge/gc.

## RESUME 19/12 08:49 EET (εντολή Θανάση)
Resume PIDs 10928/21472/27288: QR render ολοκληρώθηκε DONE exit 0
08:51:33, preview φτιάχτηκε, Radar render ξεκίνησε αυτόματα από το
ίδιο .bat (frame 0/2070, ffmpeg τρέχει). Τίποτα δεν χάλασε από το
pause. Scheduled tasks μένουν disabled (trigger 23:59 θα ξαναέτρεχε
renders τα μεσάνυχτα) μέχρι απόφαση coordinator.

## RESUME συνέχεια 19/12 08:57–09:00 EET
- Radar render DONE exit 0 08:57:23 (RENDER-F-DONE), preview φτιάχτηκε.
- Radar v2 QC+ASR+pack: ALL PASS final_ok true (214,4→216,5 wpm,
  ASR WER 7,14%, loudness -14,09 LUFS, word-sync 34ms/100%).
- QR v2 QC+ASR+pack: qc/density/narration/3D/captions PASS
  (214,4 wpm, 106 λέξεις/30s, -14,07 LUFS, word-sync 31ms/100%),
  ASR WARN WER 10,44% → final_ok false. ΔΕΝ παραδίδεται έτσι:
  στοχευμένη διόρθωση φωνής (ταχύτητες γραμμών/prosody/bed) με
  A/B ASR μέτρηση πριν re-render, κατά κανόνα 03:01.
- Wi-Fi/GPS/Webcam v2 qc-v2.json: ALL PASS final_ok true
  (ASR 4,64/3,69/5,62%), επιβεβαιωμένα από αρχεία, όχι re-render.
- Scheduled tasks AnchorsV2/PipFW/V2RenderA-E Disabled, V2RenderF
  ολοκλήρωσε (Running→Disabled μετά), μένουν disabled επίτηδες.
- QR v2 τελικό render+QC: ALL PASS final_ok true (211,0 wpm,
  101 λέξεις/30s, ASR 5,62%, -14,09 LUFS, word-sync 31ms/100%).
  Φωνή cand6 + comma-prosody spoken overrides στο make_v2.py.
- ΠΡΟΣΟΧΗ εύρημα contact-sheet review: WIFI_HERO fallback έβαζε
  Wi-Fi hero numbers σε QR L14 ("3 TX + 3 RX") και Webcam L14/L19
  ("3 TX + 3 RX"/"802.11bf"). Fix στον πυρήνα (μόνο wifi-sensing)
  + regression test test_wifi_hero_numbers_only_on_wifi_episode
  (15/15 gaps tests PASS). QR+Webcam re-render+QC ξανά.
- Previews/thumbnails/contact/packs Wi-Fi/GPS/Webcam/Radar/QR v2
  στο your_files, ffprobe 720x1280+audio+subs, thumbnails 320px
  οπτικά ελεγμένα (QR/Webcam ξαναμεταφέρονται μετά re-render).

## FINAL 19/12 2026 (resume συνέχεια ολοκληρώθηκε)
- Radar render DONE exit 0 08:57:23. QR/Webcam hero-fix re-render
  DONE exit 0, QC+ASR+pack ξανά: ALL PASS final_ok true και τα δύο.
- Και τα 5 v2 ALL PASS (qc/density/narration/three_d/captions==script/
  asr): Wi-Fi 65,74s 216,3wpm ASR 4,64% · GPS 68,62s 215,1wpm 3,69% ·
  Webcam 69,82s 217,4wpm 5,62% · Radar 69,00s 216,5wpm 7,14% ·
  QR 71,93s 211,0wpm 5,62%. Word-sync median 23–34ms, 100% ≤0,3s,
  loudness −14,06…−14,09 LUFS, TP −1,47…−1,49 dBTP, max still ≤0,5s.
- Heroes επαληθευμένα ανά slug: Wi-Fi heroes μόνο στο Wi-Fi· QR/Webcam
  contact sheets ξαναελέγχθηκαν οπτικά, κανένα "3 TX + 3 RX"/"802.11bf".
- Previews 720×1280 + thumbnails + contact + publish packs και των 5
  στο your_files (storyloom-short-<slug>-v2-*), ffprobe τοπικά+PC:
  masters 1080×1920, previews 720×1280, audio+subtitle streams παντού.
- git fsck --full exit 0 (μόνο dangling objects, καμία corruption/
  missing/error· κανένα gc/prune). Full regression: 1297 passed,
  4 skipped, 460 subtests, 2 Pillow DeprecationWarnings (getdata).
- Commit e81d327 στον storyloom-remake: 113 files (core make_v2/
  asr_gate/test + anchor manifests + ανά επεισόδιο storyboard/
  captions/transcript/word marks/qc/asr/pack/thumbnails/contact/
  stills-320). Renders/WAV/anchor PNGs local gitignored. Κανένα
  push/merge/paid/δημοσίευση· Canada modifications + stashes άθικτα.
- Scheduled tasks AnchorsV2/PipFW/V2RenderA-F: Disabled (μένουν έτσι
  επίτηδες, trigger 23:59). Κανένα render process δεν τρέχει.
- Ανοιχτά/προσοχή: git repair backups ~45GB διαγραφή μόνο με απόφαση
  Θανάση· dangling objects χωρίς gc· Canada tracked modifications +
  πολλά untracked dirs προϋπάρχουν άθικτα· QR narration ακριβώς στο
  όριο PASS 211,0wpm· Radar ASR 7,14% κοντά στο όριο 8%· hybrid
  Blender anchor + 2.5D captions/labels/hero/finish (όχι full-frame
  Blender). Δημοσίευση: καμία απόφαση δεν χρειάζεται τώρα (01:46
  «μόνο έτοιμο αρχείο»).
