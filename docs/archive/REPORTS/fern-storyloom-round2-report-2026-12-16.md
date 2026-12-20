# Storyloom Fern-grade round 2 — αναφορά γραμμής F

Ημερομηνία: 16/12/2026. Branch: `fern-grade-redesign`. Επεισόδιο: `work/canada-ai-cyber-fern`. Τίτλος: **The Breach Canada Cannot Explain**. Blender: 4.5.15 LTS. Δεν έγινε push, δεν έγινε merge στο main, δεν αγγίχτηκε ελληνικό master, δεν χρησιμοποιήθηκε paid εργαλείο ή υπηρεσία και δεν διαγράφηκε τίποτα· παλιά renders μετακινήθηκαν σε stash/backup φακέλους.

## Αποτέλεσμα

- Master draft: `F:\AI-PROJECTS\longform-explainer\work\canada-ai-cyber-fern\canada-ai-cyber-fern-en.mp4`
- Διάρκεια master: 453,431 δευτερόλεπτα. Μέγεθος: 445.966.087 bytes.
- Streams master: H.264 1920×1080 30fps, AAC stereo 48kHz, mov_text captions.
- Preview: `canada-ai-cyber-en-fern-round2-draft-720.mp4`, H.264 1280×720 30fps, AAC stereo 48kHz, 453,428 δευτερόλεπτα, 89.145.210 bytes, συνολικό bitrate περίπου 1.573 kbps. Φτιάχτηκε με ffmpeg `h264_amf`, στόχος video 1400k, και επαληθεύτηκε με ffprobe στο PC και στο VM με ίδιο μέγεθος.
- Τελικό episode QC: **PASS, 0 errors, 0 warnings**. Framing: μηδέν. Empty shots: μηδέν.
- Fern-grade QC: 0 errors, 2 warnings, και τα δύο rhythm advisory: known cuts 23,66/min εκτός ορίου 8–20 και longest shot 21,0s πάνω από 20s. Αυτό συγκρούεται με το episode QC detector gate, που απαιτεί longest detected shot τουλάχιστον 20s, median το πολύ 3,5s και τουλάχιστον 12% shots κάτω από 1,5s. Δεν χαλαρώθηκε κανένα gate· η σύγκρουση καταγράφεται ως ανοιχτό θέμα ρύθμισης ορίων.

## Σύγκριση v1 και v2

| Μέτρηση | v1 | v2 round 2 |
| --- | ---: | ---: |
| Διάρκεια | 484,8s | 453,4s |
| Narration wpm | 149,8 | 160,7 |
| Known shots | 121 | 183 στο fern QC, 182 3D storyboard shots |
| Known cuts/min | 14,64 | 23,66 στο fern QC |
| Known median shot | δεν δόθηκε στο baseline | 2,2s |
| Known longest shot | δεν δόθηκε στο baseline | 21,0s held pages |
| Known long share | 6,6% | 0,5% |
| Known short share | δεν δόθηκε στο baseline | 54,6% με ορισμό fern QC |
| Detected cuts | δεν δόθηκε στο baseline | 154 |
| Detected cuts/min | δεν δόθηκε στο baseline | 20,38 |
| Detected median shot | δεν δόθηκε στο baseline | 2,45s |
| Detected shots κάτω από 1,5s | δεν δόθηκε στο baseline | 39, δηλαδή 25,3% |
| Detected longest shot | δεν δόθηκε στο baseline | 20,97s |
| Labels | δεν δόθηκε στο baseline | 15, δηλαδή 1,94/min στο fern QC |
| Distinct scenes | δεν δόθηκε στο baseline | 13 σε 20 beats |
| Cast beats | δεν δόθηκε στο baseline | 20/20 |
| Environment beats | δεν δόθηκε στο baseline | 20/20 |
| Loudness | −14,05 LUFS | −14,04 LUFS |
| True peak | −1,25 dBTP | −1,40 dBTP |
| LRA | 3,00 LU | 2,70 LU |
| Σιωπές πάνω από 0,7s | 0 | 0 |
| Sparse detail κάτω από 2% | 7,4% samples | 4,6% samples |
| Sparse detail κάτω από 4% | 27,0% samples | 15,5% samples |
| Detail median | 7,69% | 9,16% |
| Detail mean | 8,16% | 9,44% |
| Dark median | 40,0% | 33,0% |
| Dark πάνω από 70% | 6,3% samples | 6,9% samples |

Οι sparse/detail/dark μετρήσεις έγιναν με το ίδιο `metrics.py`, 2fps και 320×180. Το v2 είχε 907 samples και το v1 970 samples, ανάλογα με τη διάρκεια.

## Script και narration

- Script: 34 γραμμές, 1216 λέξεις.
- Narration στο δίσκο: 453,927 δευτερόλεπτα, 160,7 wpm. Η αποστολή ανέφερε 442,9s και 164,7wpm, αλλά η μετρημένη τρέχουσα αφήγηση στο manifest είναι 453,9s και 160,7wpm· αναφέρεται η μετρημένη τιμή.
- Sentence mean: 11,1 λέξεις. Median: 11. P90: 15.
- Λέξεις στα πρώτα 30 δευτερόλεπτα: 80.
- Turns: 26, δηλαδή 3,44/min. Questions: 4, δηλαδή 0,53/min.
- Script QC: 0 errors, 1 warning `stakes` στο beat-15, επειδή λείπουν character, risk, urgency, big question και head fake.
- Captions και word marks ξαναέτρεξαν με faster-whisper: 34/34 γραμμές ASR, καμία interpolated. Word timing estimate error: median 0,213s, p90 0,457s, max 0,956s.
- Narration δεν ξανασυντέθηκε. Full audio, music bed και shot lengths ξαναφτιάχτηκαν φρέσκα στο assemble. Bed: 458,9s κάτω από narration 453,9s.

## Scene mix, cast και environments

- Distinct scenes: 13. Pages 2, flow-diagram 3, geo-map 1, timeline 1, document-viewer 3, campus 1, layer-stack 1, scale-compare 2, server-racks 2, neural-network 1, people-row 1, org-radial 1, statement 1.
- Top scene share: 15%.
- Cast beats: 20/20. Roles: official 8, guide 2, researcher 5, engineer 6, citizen 4, student 1, security 4.
- Environment beats: 20/20. Document 5, office 4, map 1, studio 1, campus 1, server 5, street 1, stage 2.
- Labels: 15. Sound cues: 19. Hook shots στο πρώτο λεπτό: 24.

## Tests και ruff

- CI ruff set: `ruff check python tools workflow --select F821,F811,E9 --exclude work`, αποτέλεσμα καθαρό.
- Full Python suite χωρίς `test_scene_catalog.py`: 1324 passed, 4 skipped, 465 subtests passed.
- `test_scene_catalog.py` χωριστά, επειδή τρέχει Blender catalog για όλες τις σκηνές: 1 passed.
- Σύνολο: 1325 passed, 4 skipped.
- Πρώτο full run είχε 1 failure στο `test_replan.py`, επειδή περίμενε παλιό palette warning. Το test διορθώθηκε στην αυστηρότερη round-2 συμπεριφορά: canonical accent `#d9822b`, palette drift error, findings κενά. Δεν χαλαρώθηκε gate.
- Μετά τις rhythm και framing διορθώσεις, targeted tests: 104 passed, 160 subtests, ruff καθαρό.

## Commits

Όλα στο `fern-grade-redesign`, χωρίς push και χωρίς merge:

1. `ec2f32a` — Fern round2 look: layered environments, cast family, canonical palette
2. `f29b4fb` — Fern round2 map/document: Natural Earth geo_map and document_viewer scenes
3. `345735a` — Fern round2 timing/pacing: exact word marks, measured wpm, split-line captions
4. `27aef94` — Fern round2 integration: environment/cast storyboard, split shots, docs and Canada episode
5. `1e1d628` — Fern round2 framing fixes: geo labels inside frame, document source card clear of page view
6. `06af63a` — Fern round2 rhythm fix: denser varied cuts, 21s held pages shot, framing-clean document footer
7. `066bf67` — Fern round2 empty-shot fix: counting grid on scale-compare plinth from frame one
8. `e76f8ea` — Fern round2 final QC: episode PASS 0 errors 0 warnings, fern-grade rhythm report

Δεν έγιναν commit renders, segments ή μεγάλα vo wav. Παλιά και άσχετα untracked αρχεία, όπως παλιά `work/canada-ai-cyber`, `.agents` και `_scratch`, έμειναν εκτός commits. Τα επτά παλιά modified αρχεία `work/canada-ai-cyber/...` έμειναν επίσης εκτός.

## Render ιστορικό και διορθώσεις

Το πρώτο render attempt στις 18:52 έδωσε QC PASS με 14 warnings, αλλά απορρίφθηκε. Ελέγχοντας τα αρχεία βρέθηκε ότι μόνο το beat-02b ήταν νέο και τα άλλα 19 beats είχαν γίνει skip ως already rendered, επειδή ο builder ελέγχει απλώς ύπαρξη mp4 και το `make_episode --force` δεν περνά force στον Blender builder. Άρα εκείνο το master ήταν υβριδικό, κυρίως v1 visuals με νέα αφήγηση και νέο geo-map. Δεν παραδόθηκε ως round-2 render.

Μετά από αυτό, τα παλιά beats και segments μετακινήθηκαν σε stash, όχι διαγραφή, και έγινε πλήρες render και των 20 beats. Το πλήρες v2 πριν από rhythm fix είχε QC FAIL με 4 errors και 8 warnings: static hold στο beat-08, αργό cut rhythm, λίγα montage shots, κανένα hold τουλάχιστον 20s, πέντε framing και τρία empty shots.

Έγιναν πραγματικές διορθώσεις χωρίς χαλάρωση gates:

- Geo-map labels μπήκαν μέσα σε safe area: `UNITED STATES` και credit `Made with Natural Earth` μετακινήθηκαν και μίκρυναν.
- Document source card και footer μετακινήθηκαν ώστε να μη κόβονται.
- Αφαιρέθηκαν document phrase views και layer close-ups που έκοβαν κείμενο.
- Beat-07 έμεινε σε top/wide views αντί για layer close-ups που έκοβαν `Access`, `Search` και `Summary`.
- Storyboard rhythm ξαναγράφτηκε σε 16 beats με varied shot durations, πρώτο shot 4,2s για ανάγνωση τόπου, μετά εναλλαγές wide/close/anchor και πυκνότερα montage σημεία.
- Beat-13 pages έγινε held shot 21,0s με drift, ώστε να υπάρχει πραγματικό hold.
- Scale-compare plinth απέκτησε counting grid από το πρώτο frame, ώστε το άδειο board να διαβάζεται ως grid που περιμένει να γεμίσει και όχι ως blank slab.
- Framing check με Blender σε 20/20 beats: κανένα framing finding.
- Τελικό QC μετά από re-render μόνο επηρεαζόμενων beats, assemble και QC: PASS, 0 errors, 0 warnings.

Backup και stash σημεία στο PC:

- `work/canada-ai-cyber-fern/fern-round2-f/phase0-working-tree.diff`
- `work/canada-ai-cyber-fern/fern-round2-f/phase0-git-status.txt`
- `work/canada-ai-cyber-fern/fern-round2-f/BACKUP-MANIFEST.json`
- `work/canada-ai-cyber-fern/fern-round2-f/v1-master-canada-ai-cyber-fern-en.mp4`
- `work/canada-ai-cyber-fern/_pre-720-stash/20261216-185358`
- `work/canada-ai-cyber-fern/fern-round2-f/pre-rhythm-fix-beats/`
- `work/canada-ai-cyber-fern/fern-round2-f/pre-rhythm-fix-segments/`
- `work/canada-ai-cyber-fern/fern-round2-f/pre-grid-beats/`
- `work/canada-ai-cyber-fern/fern-round2-f/pre-grid-segments/`

## Οπτική κρίση

Κοίταξα contact sheet v1 έναντι v2 σε αναλογικά ίδια σημεία και hook sheet 0–115s ανά 5 δευτερόλεπτα.

Το v2 είναι καθαρά καλύτερο από το v1. Στο v1 κυριαρχούσε σκοτεινό grid void, floating boxes και pages, αραιά κάδρα και κομμένα κείμενα. Στο v2 υπάρχει cast σχεδόν παντού, document με πραγματικό αναγνώσιμο κείμενο και reconstruction stamp, geo-map Καναδά με πραγματικές ακτές και Ottawa marker, server close-ups με focal hierarchy, campus/street environment, people σε foreground και scale grid που διαβάζεται ως counting board. Δεν είδα κομμένα labels στα contact sheets και το framing gate είναι μηδέν.

Η ειλικρινής αδυναμία είναι ότι ακόμη δεν είναι Fern-grade φωτογραφική πυκνότητα. Το hook στα πρώτα περίπου 25 δευτερόλεπτα παραμένει αφηρημένες beige pages με μικρό cast. Τα timeline frames είναι ακόμη αραιά, με μεγάλα labels αλλά λίγο περιεχόμενο. Το scale grid, αν και διορθωμένο, παραμένει σκόπιμα άδειο πριν γεμίσει. Το document wide έχει μικρό κείμενο, αν και τα punch views το σώζουν. Ο cast είναι low-poly με απλά πρόσωπα και το dark blue grid εξακολουθεί να κυριαρχεί σε πολλά πλάνα. Ο ρυθμός είναι γρήγορος σε όλο το επεισόδιο, με detected median 2,45s, οπότε μπορεί να κουράζει αν δεν υπάρχει ανάσα εκτός από το held pages shot.

Συμπέρασμα: επαγγελματικό draft με καθαρή παραγωγική λογική, όχι slop, αλλά όχι ακόμη τελικό Fern επίπεδο σε πλούτο σκηνικών, φωτογραφική υφή και hook εικόνα.

## Τι μένει

- Script stakes warning στο beat-15 παραμένει ανοιχτό.
- Fern rhythm advisory warnings παραμένουν δύο, λόγω σύγκρουσης ορίων ανάμεσα σε fern QC και episode detector QC. Χρειάζεται απόφαση αν το known cuts όριο θα ανέβει ή αν ο ρυθμός θα αραιώσει σε επόμενο round.
- Full 1080p render δεν έγινε· αυτό είναι draft render με beats 1280×720 και master upscale 1920×1080.
- Push και merge δεν έγιναν και δεν πρέπει να γίνουν χωρίς ρητή εντολή.
- Παλιά modified και untracked αρχεία εκτός round 2 έμειναν όπως ήταν.
- Επόμενη οπτική βελτίωση, αν ζητηθεί, πρέπει να στοχεύσει hook pages, timeline dressing, πλουσιότερα environments και λιγότερο κυρίαρχο dark grid, όχι άλλη χαλάρωση QC.
