# Wi-Fi Sensing — Publish Pack (EN master, 19/12/2026)

**Δεν δημοσιεύτηκε πουθενά.** Κανάλι προορισμού: **blocker** — δεν βρέθηκε
τεκμηριωμένος Storyloom original προορισμός σε repo/config/docs· στη μνήμη
υπάρχει μόνο ClippinEvrythinggg για AI Shorts clips (άλλο project). Απόφαση
Θανάση που λείπει: ποιο κανάλι/πλατφόρμα για original Storyloom shorts.

## Packaging
- **Title:** Your Router Can Sense You (5 words, 26 chars)
- **Thumbnail (final):** NO CAMERA / IT STILL SENSES MOVEMENT
  (συμπληρώνει τον τίτλο, δεν τον επαναλαμβάνει· variants: THROUGH WALL,
  ROOM = SENSOR — 3 για Test & Compare, νικητής watch time)
- **Promise:** router χωρίς κάμερα αντιλαμβάνεται κίνηση — εκπληρώνεται
  0–2,5s (πρώτη πρόταση), stakes/privacy έως 20s, payoff «room = sensor» 68s.
- **Hook:** αντίφαση frame 0 (router+φιγούρα+camera icon), ερώτηση σιωπηρή
  6–12s (CSI), απάντηση-κλειδί στη λέξη.

## Περιγραφή (έτοιμη για επικόλληση, EN)
Your router has no camera. It can still notice you moving.

Wi-Fi signals bounce off walls, furniture and people, and receivers measure
those reflections as channel state information (CSI). In lab systems even
breathing changes the pattern; some home gateways already turn it into motion
alerts. Researchers at MIT turned radio reflections into a walking skeleton
through a wall, and at Carnegie Mellon Wi-Fi signals mapped 24 body regions.
That was a controlled lab, not your living room — but in September 2025
sensing became an official IEEE standard. The camera was never the only way
to watch a room. Check whether motion sensing is enabled on your gateway.

Sources:
- IEEE Std 802.11bf-2025, Amendment 4: Enhancements for Wireless LAN Sensing
  (published 26 September 2025) — https://ieeexplore.ieee.org/document/11184214
- MIT CSAIL, RF-Pose: artificial intelligence senses people through walls —
  https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls
- Geng, Huang, De la Torre (Carnegie Mellon), DensePose From WiFi —
  https://arxiv.org/html/2301.00250
- Rogers, How to use WiFi-based motion sensing —
  https://www.rogers.com/support/home-security/how-to-use-wifi-based-motion-sensing
- Mosleh et al. (NIST), Monitoring Respiratory Motion With Wi-Fi CSI —
  https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935107

Made with original animation and a synthesized voice (Kokoro, Apache-2.0).
Music and sound effects are synthesized in-house; no stock footage.
Corrections: none yet — errors will be corrected here with a timestamp.

#WiFi #Privacy #Technology #IEEE #SmartHome #Shorts

## Claims audit (κάθε γραμμή)
| Γραμμή | Claim | Πηγή / κατάσταση |
|---|---|---|
| L01–L02 | Router χωρίς κάμερα αντιλαμβάνεται κίνηση, όχι πρόσωπο/όνομα | Rogers WiFi Motion: ανιχνεύει κίνηση από αλλαγές σήματος gateway↔devices, opt-in, off by default. Verified με όριο: μόνο συμβατά gateways/λειτουργία ενεργή — το script το κλείνει με L08/L25. |
| L03–L05 | Σήματα ανακλώνται· receiver μετρά· CSI | NIST CSI paper + IEEE 802.11bf scope. Verified. |
| L06 | Πέρασμα αλλάζει pattern | Rogers + CSI μηχανισμός. Verified. |
| L07 | Αναπνοή σε lab systems | NIST BreatheSmart (COTS Wi-Fi CSI respiratory motion). Verified ως lab. |
| L08 | Home gateways → motion alerts | Rogers Xfinity Gateway Gen3/4 WiFi Motion notifications. Verified. |
| L09 | Χωρίς φακό/μικρόφωνο, disrupted signals | Rogers περιγραφή μηχανισμού. Verified. |
| L10–L12 | MIT custom radio, skeleton, through wall | MIT CSAIL RF-Pose (neural net, radio reflections, stick figure, through wall, χωρίς κάμερα μετά training). Verified. |
| L13–L14 | CMU 24 body regions, 3TX+3RX | DensePose From WiFi abstract/setup. Verified. |
| L15–L16 | Controlled lab, training/placement/radio access | CMU layouts/dataset όρια + MIT training διαδικασία. Verified ως caveat. |
| L17 | Δεν σε φιλμάρει κρυφά | Framing/συμπέρασμα από μηχανισμό (όχι εικόνα). Δηλωμένη framing. |
| L18–L19 | Σεπτέμβριος 2025 official standard, IEEE amendment WLAN | IEEE: Date of Publication 26 September 2025, Amendment 4 WLAN Sensing. Verified. |
| L20 | Devices request measurements, exchange feedback presence | IEEE scope: request/setup transmissions, exchange sensing feedback. Verified (presence = εφαρμογή, όχι λέξη scope). |
| L21 | Wellness/security/occupancy-aware homes | Εφαρμογές WLAN sensing στη βιβλιογραφία (presence/wellness/security). Framing με «could help». |
| L22 | Routine data σε private spaces | Συμπέρασμα privacy από presence/motion δεδομένα. Framing. |
| L23–L24 | Camera όχι μόνος τρόπος· room = sensor | Ρητορικό payoff, στηρίζεται στα παραπάνω. Framing. |
| L25 | Check gateway motion sensing setting | Rogers: feature off by default, ενεργοποίηση από app. Verified ως CTA. |

## Licence ledger
| Asset | Πηγή | Licence | Απόδειξη |
|---|---|---|---|
| Φωνή af_heart | Kokoro-82M (hexgrad) | Apache-2.0 weights | github.com/hexgrad/kokoro |
| Font Inter/InterDisplay | rsms/inter, tools/fonts | SIL OFL 1.1 | github.com/rsms/inter |
| Animation/χαρακτήρες/set | Δική μας σχεδίαση Pillow | Δικό μας | storyloom/wifi.py, finish.py |
| Μουσική/SFX/room tone | Δική μας σύνθεση numpy | Δικό μας | wifi._mix_wav |
| Archive/stock/εικόνες τρίτων | Κανένα | — | contact sheet |
| Ονόματα IEEE/MIT/Carnegie Mellon | Αναφορά γεγονότος, χωρίς logos | Factual reference | sources παραπάνω |
| Pillow / numpy / ffmpeg | Εργαλεία render | HPND / BSD / LGPL-GPL build | τοπική εγκατάσταση PC |
| Fern/Keyframes υλικό | Κανένα | — | τεχνική μόνο, καθαρή υλοποίηση |

## Μετρήσεις master
- Αρχείο: 72,1s, 1080×1920, 30fps, H.264, AAC stereo 48kHz (~252 kbps
  μετρημένο, encoder cap κάτω από στόχο 384), soft caption stream eng.
- Μέγεθος 74.162.102 bytes, SHA-256
  `9b856091bf7ef9d2b48f15f52c95acaf3e3a154e29ff6c0ecbeafd04fd660c66`
  (ίδιο PC και τοπικό αντίγραφο).
- QC πυρήνα: **WARN** (0 errors, 1 warning hook-events-12s: detector 3/12s
  έναντι στόχου 4· declared triggers 4/12s — 2,09/4,36/6,66/10,13s — audit
  περνά, detector συγχωνεύει L03/L04). Word-sync median 33ms, 100% εντός
  0,3s. Events 23,3/min. Max still 0,0s, still share 0,14%. Dark median
  73,3%. Saturation 0,264, black clip 21,2%, white clip 0%.
- Loudness −14,08 LUFS, true peak −1,43 dBTP, LRA 1,3.
- REA clean-room: cuts 0,83/min, events 24,13/min, word-sync median 31ms /
  100% εντός 0,3s, 199,3 wpm, 100 λέξεις/30s, 24 λέξεις/6s, gaps>0,4s: 0,
  still 2,08% max 0s, audio onsets 110.
- ASR (faster-whisper base.en, ανά utterance): **WER 3,8%** σε 239 tokens.
- Λέξεις 237, φωνή 71,4s, 199,2 wpm. Πρώτη λέξη 0,04s.
- Οπτικά: contact sheet τελικού + πριν/μετά + thumbnail 320px/grayscale
  κοιτάχτηκαν. Label/caption κοψίματα: κανένα ορατό.

## Αρχεία
- Final: storyloom-remake-short-wifi-final.mp4 (1080×1920, native render)
- Thumbnail: storyloom-remake-short-wifi-thumbnail.png (+2 variants στο PC)
- Contact sheet πριν/μετά: storyloom-wifi-before-after.jpg
- Repo: branch storyloom-remake, work/wifi-sensing/, commits παρακάτω.
  Όχι push/merge. Masters Canada/Greek άθικτα.

## Ειλικρινές gap
2.5D Pillow πυκνότητα με βάθος/υφή/φως, όχι φωτογραφικό 3D. Επόμενο βήμα
αν ζητηθεί: Blender hero scene με ίδια gates σε stills πριν full render.
