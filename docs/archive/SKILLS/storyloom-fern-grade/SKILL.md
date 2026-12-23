---
name: storyloom-fern-grade
description: Produce a Storyloom documentary episode at Fern-grade production logic with Storyloom's own identity — packaging, hook, script, shots, camera, typography, color, sound and QC with numeric targets measured 2026-12-16. Use for any Storyloom episode script, storyboard, render, packaging or QC work, and give it to every subagent working on an episode.
---

# Storyloom Fern-grade production

Χρησιμοποίησε αυτό το skill για κάθε δουλειά επεισοδίου Storyloom: θέμα, packaging, script, storyboard, render, ήχο, QC. Δώσέ το ολόκληρο σε κάθε subagent που αγγίζει επεισόδιο, μαζί με τα recorded mistakes και decisions, γιατί ο subagent δεν κληρονομεί τη συνομιλία.

Πρώτα διάβασε την πλήρη μελέτη στο `~/workspace/your_files/fern-storyloom-report-2026-12-16.md` και, στο repo, το `workflow/style.json` (house contract `fern-minimal`, μόνη πηγή thresholds), το `workflow/gates.py` (registry 67 gates) και το `docs/PRODUCTION-GUIDE.md`. Αν ένας αριθμός ζει στο style.json, διάβασέ τον από εκεί· κώδικας που ξαναγράφει αριθμό αντί να τον διαβάζει είναι bug.

## Απαγορεύεται να αντιγραφεί

- Branding, λογότυπα, tagline, ονόματα, corkboard «WANTED», μαύρο-κόκκινο ως ταυτότητα καναλιού, συγκεκριμένα thumbnail layouts του Fern.
- Assets, 3D μοντέλα, χαρακτήρες, μουσική, SFX, φωνή ή voice clone οποιουδήποτε πραγματικού προσώπου, transcripts, κείμενα, εικόνες και frames του Fern.
- Θέμα ή τίτλος «hunt/FBI» ως κόλπο κλικ όταν η ιστορία και οι πηγές δεν το σηκώνουν.
- Κρατάμε μόνο τη λογική: σκηνή πριν την εξήγηση, πυκνότητα, ορατή απόδειξη, ένα χρώμα-υπογραφή ανά ιστορία, μουσική ως score, branding και sponsor μετά την αξία, δημόσιες πηγές και διορθώσεις. Όλα με δική μας ταυτότητα, δική μας φωνή και δικά μας assets.

## Βασικοί κανόνες εργασίας

- Ένα master ανά run. Αγγλικά default, ελληνικά μόνο όταν ζητηθούν ρητά. Κάθε νέο αρχείο θέλει `-en` variant και language entry, αλλιώς Greek/English drift.
- Free-first και latest stable. Πληρωμένο εργαλείο, subscription ή trial που μπορεί να χρεώσει μόνο με ρητή έγκριση του Θανάση. Επαλήθευσε licence, ύπαρξη και συντήρηση πριν προτείνεις εργαλείο.
- Blender 4.5.15 LTS pinned ως explicit tested fallback, γιατί η 5.3.1 σπάει τον builder. Μην αναβαθμίζεις Blender μέσα σε redesign look. Αναβάθμιση μόνο όταν περάσει ο builder test suite.
- Draft-first πάντα. Full 1920×1080 κοστίζει περίπου 1,8s/frame και επεισόδιο περίπου 421 λεπτά· draft περίπου 0,31s/frame και 73 λεπτά. Reference stills και έγκριση πριν το full render.
- Νέο gate σημαίνει μία εγγραφή στο `workflow/gates.py` registry και ένα test, αλλιώς είναι orphan. Metadata είναι error· pixel rules είναι warn μέχρι να μετρηθούν σε δικά μας frames· promote σε error μόνο με measured distribution στο finding.
- Μην πειράζεις χωρίς απόφαση: stage contract, gate registry μοτίβο, style.json ως μόνη πηγή thresholds, archive evidence/place-establishing split, single shared finishing pass, draft/full profiles, bilingual discipline, warn-first policy. Το TypeScript κομμάτι του repo είναι ξεχωριστή επιφάνεια.
- Μην ανακοινώνεις έτοιμο ή διορθωμένο κάτι από πρόθεση. Άνοιξε το πραγματικό artifact, master, contact sheet ή provider state και επιβεβαίωσε. Αν η κατάσταση είναι αβέβαιη, πες το καθαρά.
- Απάντηση στον Θανάση σε κανονικές πλήρεις ελληνικές προτάσεις, με done/remaining και ακριβή λίστα αλλαγών σε μακρά δουλειά.

## Packaging: τίτλος και thumbnail πριν το script gate

- Τίτλος περίπου 6 λέξεις και 33 χαρακτήρες, δηλωτικός, Title Case, μία συγκεκριμένη ιστορία με ένα διακύβευμα. Template αρχής «The…», «How…», «Why…» ή ισοδύναμο δικό μας, χωρίς clickbait ερώτηση και χωρίς κραυγή κεφαλαίων. Υπερθετικό μόνο αν το βίντεο αποδεικνύει ότι είναι η ακραία περίπτωση. Αριθμός ή ποσό στον τίτλο μόνο τεράστιο, στρογγυλό και αληθινό, γραμμένο ολόκληρο.
- Thumbnail μία ιδέα και ένα κυρίαρχο subject, 0–3 λέξεις σε μεγάλα κεφαλαία που συμπληρώνουν τον τίτλο και ποτέ δεν τον επαναλαμβάνουν. Σκοτεινή ουδέτερη βάση δική μας με ένα χρώμα-υπογραφή της ιστορίας, αναγνώσιμο σε πλάτος κινητού, τίποτα ψεύτικο που δεν υπάρχει στο βίντεο.
- Παράγαγε τρεις παραλλαγές με Pillow από hero render του επεισοδίου, όχι stock ή AI εικόνα. Κατάγραψε το αποτέλεσμα YouTube Test & Compare στο archive· νικητής είναι το watch time, όχι το CTR, και αλλάζεις ένα στοιχείο κάθε φορά.
- Packaging ανά γλώσσα. Ποτέ ελληνικές λέξεις σε αγγλικό master ή αντίστροφα. Δήλωσε `packaging[-en].json` με title candidates, thumbnail concept, focal, λέξεις, χρώματα και promise line.
- Η υπόσχεση του τίτλου εκπληρώνεται έως 30s και τα stakes έως 20s. Αν δεν μπορείς να το δείξεις στα πρώτα 30s, άλλαξε τίτλο ή hook, όχι την αλήθεια.

## Hook: τα πρώτα 115 δευτερόλεπτα

- Καμία εισαγωγή καναλιού, κανένα logo πριν την αξία. Πρώτη λέξη στα 1–4s, πρώτο κάδρο ήδη σκηνή.
- Ακολουθία: σκηνή 0–15s, ανατροπή και stakes 15–30s, πλαίσιο 30–60s, ρητή υπόσχεση ή ερώτηση 35–95s, κεφάλαιο 1. Branding και credits μετά το hook, περίπου 40–115s.
- Cold open in medias res σε ενεστώτα, με σφραγίδα χρόνου και τόπου στην πρώτη πρόταση ή σε label κάτω αριστερά.
- 50–86 λέξεις στα πρώτα 30s, στόχος περίπου 68, και ποτέ πάνω από 90. Αριθμός-άγκυρα νωρίς: ποσό, μέγεθος, ημερομηνία ή πλήθος, πάντα με verified claim.
- Πρώτη πρόταση χωρίς soft opener τύπου «in this video», «today», «welcome». Gap ή ερώτηση έως 20s. Αν το hook είναι shock, η πρώτη γραμμή cite verified claim υποχρεωτικά.
- Φωνή άλλου ανθρώπου μέσα στο πρώτο λεπτό όπου υπάρχει: κλήση, συνέντευξη ή αρχειακός ήχος. Σπάει τη μονοφωνία και λειτουργεί ως απόδειξη.
- Hook μοντάζ πυκνότερο από το υπόλοιπο επεισόδιο. Στόχος πρόσφατου επιπέδου 25–38 κοπές στο πρώτο λεπτό όταν το θέμα το σηκώνει, μετά κανονικοποίηση. Μην το κάνεις θόρυβο· κάθε κοπή δείχνει νέα πληροφορία.

## Script και open loops

- Ρυθμός αφήγησης 155–175 wpm, στόχος περίπου 165. Μακρύτερο επεισόδιο αντισταθμίζεται με ταχύτητα και κύκλους, όχι με αραίωση.
- Προτάσεις 10–13 λέξεις μέσος όρος, p90 έως περίπου 21. Warn πάνω από 32 λέξεις, error πάνω από 45, όπως ήδη ορίζει το contract. Μία πρόταση είναι μία πληροφορία και ένα μικρό hook για την επόμενη.
- Γράφε σε μονάδες πρότασης, όχι σε γραμμές 12–19s. Κάθε πληροφορία δένεται σε δικό της shot, label ή ήχο.
- Ερωτήσεις περίπου 0,4/λεπτό, συγκεντρωμένες σε σημεία καμπής, ποτέ ρητορικό γέμισμα. Κάτω από 0,35/λεπτό είναι warn.
- Στροφές «but/yet/however/turns out» τουλάχιστον 1,4/λεπτό. Αριθμητικές προτάσεις έως 32% και run αριθμητικών έως 6. Αριθμοί και μεγέθη στην αφήγηση περίπου 2 tokens/λεπτό, περισσότερα μόνο όταν το θέμα είναι η κλίμακα.
- Δομή κύκλων: hook-σκηνή, προέλευση, πρώτες επιτυχίες, μεγαλύτερος στόχος, αντίδραση συστήματος, κατάρρευση ή συνέπειες, legacy ή ανοιχτό ερώτημα. Κάθε κύκλος κλείνει με payoff και ανοίγει μεγαλύτερο loop.
- Open loops ως σύστημα, όχι ένα ζεύγος. Δήλωσε `loops:[{open,close,kind}]` και rehooks ανά κεφάλαιο με line ids. Κάθε κεφάλαιο ανοίγει κάτι που κλείνει αργότερα, κανένα loop δεν μένει ανοιχτό χωρίς re-hook, και τα payoffs μοιράζονται αντί να μαζεύονται στο τέλος. Κύριο question έως 30s, guess στο πρώτο 20%, reversal στο 25–70% μετά το guess με turn word στην ίδια γραμμή, κύριο payoff μετά το 80%.
- Κάθε γραμμή sourced σε verified claim ή δηλωμένη framing. Γραμμή με sensitive term θέλει claim υποχρεωτικά. Ψηφία και σύμβολα στην αφήγηση είναι error· η φωνή διαβάζει λέξεις.
- Τουλάχιστον 2 named people ή institutions με τη γραμμή που τους ονομάζει, και το follow εμφανίζεται σε τουλάχιστον 60% των κεφαλαίων.
- Novelty και stakes ανά beat. Beat χωρίς κανένα novelty ή κανένα stakes στοιχείο είναι warn που απαντιέται σε εικόνα ή script, όχι αγνοείται σιωπηλά.
- Ενεστώτας στις σκηνές, παρελθόν στο πλαίσιο. Δεύτερο πρόσωπο σχεδόν ποτέ. Πρώτο πληθυντικό μόνο όταν είμαστε οι ίδιοι πρωταγωνιστές.

## Shots, ρυθμός και κάμερα

- Στόχος κανονικού επεισοδίου: διάμεσο shot 2–4s, μέσο shot περίπου 4–5s, κοπές περίπου 12–16/λεπτό μετρημένες με την ίδια μέθοδο σε κάθε επεισόδιο. Πρώτο τρίτο πυκνότερο από το υπόλοιπο. Βάση shots 2–5s με σκόπιμες στάσεις όπου μιλάει άνθρωπος ή χτίζεται κλίμακα· longest hold τουλάχιστον 20s και τουλάχιστον 12% shots κάτω από 1,5s, όπως ήδη ζητά το QC.
- Primary ρυθμός από το γνωστό cutlist και storyboard ανά beat και κεφάλαιο. Ο detector είναι μόνο έλεγχος συγχρονισμού και recall, ποτέ η πηγή αλήθειας ρυθμού.
- Beat δεν είναι shot. Beat 20–29s χωρίς δηλωμένα shots είναι αποτυχία σχεδιασμού, όχι travel. Δήλωσε shots ανά beat με views, anchors και moves. Montage κοπές άνισες 1,2–2,6s· uniform cut length είναι slop tell.
- Κάμερα σχεδόν ποτέ στατική: συνεχές αργό push-in, pan ή orbit ακόμη και σε χάρτες, έγγραφα και boards. Όρια contract: drift 0,6°/s με cap 4°/s, push/pull 2%/s με cap 15%, pan ceiling 1 frame width ανά 7s, shot κάτω από 2,5s locked, close-up κρατά γωνία προηγούμενου shot ±5°. Handheld noise με seed μόνο σε ρεπορταζιακά shots, ποτέ σε χάρτες και διαγράμματα.
- Μεταβάσεις κυρίως hard cuts, στο όριο πρότασης ή 2 frames πριν τη λέξη-κλειδί. Μαλακή μετάβαση μόνο ως zoom μέσα σε χάρτη, μοντέλο ή έγγραφο και match σε οθόνη ή φωτογραφία. Fade μόνο πριν από τίτλο κεφαλαίου ή credits.
- Ομιλητής στο κάδρο 0,5s πριν μιλήσει, πρώτο shot νέου τόπου τουλάχιστον 4s, όχι πάνω από 4 συνεχόμενα shots κάτω από 2,5s εκτός montage, narrator bust πάντα στην ίδια πλευρά.
- Framing variance τουλάχιστον 4 framings ανά σκηνή και όχι 3 ίδια framing+palette στη σειρά. Ίδιο template με άλλες παραμέτρους χωρίς δήλωση είναι slop.
- Aspect και canvas από το contract, 1920×1080. Μην αλλάζεις aspect ως brand κίνηση χωρίς μέτρηση σε κινητό.

## Οπτική γλώσσα, χρώμα, τυπογραφία, labels

- Σκοτεινή ουδέτερη βάση δική μας, ένα χρώμα-υπογραφή ανά ιστορία, το πολύ 3 χρώματα ανά shot και accent ποτέ το μεγαλύτερο εμβαδόν. Το χρώμα είναι πληροφορία: ποιος, πού, κίνδυνος, τι άλλαξε. Κορεσμός χαμηλός έως μέτριος εκτός από το accent.
- Μία πηγή palette με παραγόμενες τιμές OKLCH, linear και hex. Palette drift είναι error, όχι warning. Episode look μόνο ως δηλωμένο accent swap.
- Ένα key light ανά shot, derived από camera axis, ποτέ literal sun location. Πρακτικές πηγές φωτός μέσα στη σκηνή, matte materials, relief από raking light και γεωμετρία, όχι gloss. Απόφυγε photoreal PBR· είναι αργό σε RX 580 και δίνει slop αίσθηση. Στυλ με 2–3 tone steps και rim light.
- Grade σε δύο στάδια μόνο: film_finish στο render και ένα shared look_pass στο assemble. Δεύτερο grade pass ή per-shot grain απαγορεύεται.
- Μία κλίμακα τυπογραφίας από μία πηγή για display, title, label, lower third, caption, source card και poster. Inter οικογένεια, display τίτλος περίπου 0,20 frame height, label τουλάχιστον 0,06 frame height ως mobile floor, number 0,10. Κανένα module δεν φορτώνει font ή χρώμα literal εκτός συστήματος.
- Labels 1–4 λέξεις: όνομα, ημερομηνία και τόπος, ποσό, χώρα. Μικρά date/place/name stamps μπορούν να είναι συχνά και δένουν σε anchor με leader line και plate· μεγάλα text pieces μένουν σπάνια, συνολικά labels+HUD+counters έως 2,0/λεπτό 3D χρόνου και έως 4 labels ανά beat, label έως 32 χαρακτήρες. Στόχος αναγνώσιμου άγκυρου σε περίπου 25–35% των frames, χωρίς text spam.
- Label εμφανίζεται πάνω στη λέξη που το ονομάζει, fade-in περίπου 0,5s, pinned στο anchor, ποτέ κομμένο από frame edge. Έγγραφο δείχνεται ολόκληρο με υπογραμμισμένη τη μία φράση που μετράει και ορατή προέλευση. Ο θεατής βλέπει την πηγή, δεν διαβάζει το έγγραφο.
- Μεγάλη τυπογραφία μόνο σε τίτλους κεφαλαίων και ερωτήσεις. Chapter cards και title cards είναι first-class shot kind με word timing και safe area που δεν συγκρούεται με player captions.

## Μείγμα μέσων, cast και archive

- Το μείγμα ακολουθεί το θέμα, όχι σταθερά ποσοστά. Ενδεικτικά από την έρευνα: 3D σκηνή 14–56%, χάρτες και διαγράμματα 6–42%, έγγραφα και οθόνες 3–47%, archive και stock 11–36%, interview 0–28% όπου υπάρχει ζωντανός πρωταγωνιστής ή ειδικός.
- Κάθε αφηρημένη πληροφορία δένεται σε χώρο, αντικείμενο ή πρόσωπο. Χάρτης και μοντέλο είναι το επιχείρημα, όχι εικονογράφηση. Geographic map με coastlines, borders, labels και zoom από χώρα σε πόλη όταν ο τόπος μετράει· schematic map μόνο με SCHEMATIC tag.
- Απόφαση cast συνειδητή ανά επεισόδιο: guide character, άνθρωποι, ή faceless με focal objects. Ποτέ 0 cast από default. Δικοί μας stylized χαρακτήρες ως ταυτότητα, MPFB μόνο για background και secondary, Mixamo μόνο για animations retarget, ποτέ έτοιμα Mixamo σώματα ως ταυτότητα.
- Archive evidence παίζει μόνο κάτω από γραμμή που το ονομάζει συγκεκριμένα. Place-establishing μόνο με author hint, συγκεκριμένο τόπο, ορατό date label και editorial note. Κανένα archive share για να γεμίσει ποσοστό και κανένα archival clip για να αποφευχθεί το χτίσιμο shot.
- Archive σχεδόν ακατέργαστο, ώστε η αντίθεση καθαρού 3D και βρώμικου αρχείου να σηματοδοτεί ανακατασκευή έναντι τεκμηρίου. Source card on-screen 3s κάτω αριστερά όπου απαιτείται, fair-use quotation έως 12s με attribution window 8s, source concentration έως 35%, rights ledger πλήρες πριν το render.
- Σημείωση ανθρώπινης παραγωγής νωρίς και διακριτικά όπου υπάρχουν αναπαραστάσεις, με δική μας διατύπωση.

## Ήχος, μουσική, SFX και φωνή

- Master −14 LUFS integrated ±1, true peak έως −1,0 dBTP με headroom κωδικοποίησης, AAC 384k, stereo, τουλάχιστον 48 kHz. Δύο περάσματα loudnorm linear και μέτρηση με ebur128 ή pyloudnorm. Ποτέ true peak πάνω από 0 dBTP.
- Συνεχές μουσικό χαλί χωρίς ακουστικά κενά, αλλά με αλλαγή κατάστασης ανά πράξη και κεφάλαιο: theme, intensity, drop. Ένα bed για όλη την ταινία είναι αποτυχία. Στόχος λειτουργίας 0,6–1,6 μουσικές καταστάσεις ανά λεπτό, με δική μας synthesised ή CC0 μουσική και licence ledger, όχι δανεισμένες βιβλιοθήκες επί πληρωμή.
- Μουσική περίπου −9 dB κάτω από τη φωνή σε LUFS απόσταση, ducking μετρημένο: lift περίπου +5 dB στις παύσεις, threshold 0,03, ratio 2,5, attack 40ms, release 300ms, ή sidechaincompress με αντίστοιχες τιμές. Music floor lift τουλάχιστον 2,0 dB αλλιώς bed missing.
- SFX cue sheet ανά beat με timing σε λέξη ή frame, είδος, ένταση και πηγή ή synthesised fallback: diegetic ήχος σε κάθε δράση, whoosh ή impact σε μεταβάσεις τίτλων και χαρτών, room tone ανά σκηνή, riser και boom σε reversal. Effects περίπου 14–24 LU κάτω από τη φωνή. Κάθε cue επαληθεύεται ότι ακούγεται στη σωστή στιγμή και ένταση.
- Σιωπή σπάνια και σκόπιμη, κυρίως παύση 0,7–1,0s πριν από reveal. Ανάσα δίνεται από μακρύτερο shot, αλλαγή φωνής και μουσική αλλαγή. Σιωπές πάνω από 0,7s μετριούνται και δηλώνονται.
- Φωνή default Kokoro-82M, Apache-2.0, τοπικά. Piper μόνο με licence audit ανά φωνή και MODEL_CARD στο archive. ElevenLabs μόνο paid με έγκριση. F5-TTS και XTTS-v2 απαγορεύονται για monetized χρήση λόγω non-commercial weights. Chatterbox μόνο πείραμα, retired και με watermark.
- Script για φωνή: κοντές προτάσεις, στίξη ως οδηγία παύσης, phrase-level σύνθεση με ελεγχόμενες παύσεις περίπου 120–250ms εντός πρότασης, 350–600ms σε beat change, 700–1000ms πριν από reveal, ως τιμές εκκίνησης για ακρόαση. Voice chain HPF περίπου 70–80Hz, ήπιο compression, de-ess, limiter πριν το mix.
- Exact word timing υποχρεωτικό για word-synced reveals, labels, cuts και SFX. Estimate timing με p90 σφάλμα 0,28s δεν φτάνει· χρησιμοποίησε Kokoro exact marks ή forced alignment με faster-whisper.
- Captions soft stream υποχρεωτικό, σωστό language tag, cues έως 2 γραμμές επί 42 χαρακτήρες και 1,0–6,5s. Manual-quality captions είναι σημείο όπου είμαστε καλύτεροι από το Fern· μην το θυσιάζεις.

## Sourcing, credits, sponsor, περιγραφή

- Κάθε claim verified σε sources με status, κάθε γραμμή sourced ή framing, κάθε asset στο licence ledger με πηγή, licence, ημερομηνία, attribution text και αρχείο απόδειξης. Χωρίς ledger δεν δημοσιεύεται.
- Δημόσια περιγραφή ως τεκμηρίωση: σύντομο premise, sources σελίδα ή doc ανά επεισόδιο, corrections με timestamp όταν χρειάζεται, music και SFX credits ανά πηγή, credits ομάδας. Όχι tag spam. Attribution OSM υποχρεωτικό όπου χρησιμοποιείται Blosm.
- Διόρθωση λάθους δημόσια με timestamp μόλις επιβεβαιωθεί. Η αξιοπιστία είναι μέρος του προϊόντος.
- Sponsor μόνο μετά το hook και μετά την αξία, συνήθως μετά τα 3 λεπτά, 45–75s, μέσα στον κόσμο του βίντεο όπου γίνεται, με ορατή σήμανση διαφήμισης. Σε ευαίσθητο ή meta θέμα sponsor στο τέλος ή καθόλου. Ποτέ sponsor πριν την υπόσχεση.

## QC και quality gate οπτικού ελέγχου

Το QC περνά μόνο όταν περνούν και οι αριθμοί και τα μάτια. Αριθμοί χωρίς οπτικό έλεγχο και οπτικός έλεγχος χωρίς αριθμούς είναι και τα δύο ανεπαρκή.

Αριθμητικά gates, warn-first μέχρι measured distribution:

- Script: διάρκεια στον στόχο επεισοδίου, πρόταση, κεφάλαια 3+ των 45–240s, turns, questions, numeric share και run, hook, loops, novelty και stakes ανά beat, packaging promise έως 30s.
- Ρυθμός: known-cut διάμεσο shot, CoV, short share, longest hold ανά beat και κεφάλαιο, visual change rate, framing variance, template reuse. Detector μόνο για sync offset έως 0,1s και recall τουλάχιστον 70%.
- Εικόνα: motion score ανά shot με static hold error κάτω από 1,3 σε shot πάνω από 10s, hook motion πρώτων 10s, empty shot, framing και label off-screen, accent share, black/white clipping, κορεσμός, συνέχεια χρώματος, OCR readback labels και τίτλων, contrast και safe area σε πραγματικά frames.
- Ήχος: LUFS και true peak, music floor, silence gaps, cue audibility, ASR WER με threshold και per-line report, caption timing drift διάμεσος κάτω από 150ms.
- Archive και licence: rights ledger πλήρες, mix μετρημένο σε screen seconds, archive shot έως 6s warn, cut loudness delta έως 3 LU, shared finish ακριβώς στο contract.

Οπτικό quality gate, υποχρεωτικό πριν δηλωθεί έτοιμο:

- Κοίτα contact sheet όλου του επεισοδίου, hook sheet 0–115s ανά 5s, mid-still κάθε beat και thumbnail σε πλάτος κινητού. Κοίτα τα ίδια τα frames, όχι μόνο τα νούμερα.
- Έλεγξε κάθε γωνία: label κομμένο ή εκτός οθόνης, κείμενο πάνω σε πρόσωπο, subject πολύ μικρό, άδειο κάδρο, πολύ σκοτεινό, geometry σφάλμα, αναχρονισμός, mannequin uncanny, χρώμα που συγκρούεται, caption σύγκρουση.
- Σύγκρινε με την υπόσχεση packaging: το πρώτο κάδρο και τα πρώτα 30s δείχνουν αυτό που υπόσχεται τίτλος και thumbnail. Αν όχι, ξανακάνε hook ή packaging πριν το full render.
- Ρώτα αν θα περνούσε ως δουλειά μεγάλης εταιρείας του είδους ή αν φαίνεται παλιό, παιδικό, generic ή AI slop. Αν φαίνεται slop, ξανακάνε το πριν το δείξεις, με καταγεγραμμένο λόγο ανά αλλαγή.
- Επαλήθευσε στο πραγματικό master: διάρκεια, streams, captions, loudness, πρώτο και τελευταίο frame, και ότι το αρχείο που δείχνεις είναι το αρχείο που μέτρησες, με digest όπου υπάρχει.

## Round 2 κανόνες (16/12/2026, γραμμή D)

Πλήρης έρευνα εργαλείων με licence/τιμή/συντήρηση στο `~/workspace/fern-round2-tools.md`. Οι κανόνες παρακάτω προστίθενται, δεν αντικαθιστούν τους παραπάνω.

### Environment depth και focal hierarchy

- Κάθε σκηνή έχει τρία στρώματα βάθους: foreground (silhouette/πλαίσιο, χαμηλό contrast), midground focal (το subject που ονομάζει η αφήγηση), background set dressing (χαμηλός κορεσμός, μικρότερη αντίθεση). Shot με ένα μόνο επίπεδο είναι flat και διαβάζεται ως slide.
- Focal hierarchy: ένα κυρίαρχο subject ανά shot, accent χρώμα μόνο στο focal ή στο στοιχείο που άλλαξε, ποτέ το μεγαλύτερο εμβαδόν. Έλεγχος σε grayscale και σε πλάτος κινητού 320px: αν δεν φαίνεται αμέσως τι κοιτάμε, το shot ξαναστήνεται.
- Set dressing με Geometry Nodes instancing και δηλωμένο seed, exclusion zone γύρω από focal anchor, density και instance cap από style.json. Draft και full ίδιο seed και ίδια density. Realize instances μόνο με μετρημένο λόγο.
- Practical lights μέσα στη σκηνή δίνουν βάθος· ένα key light ανά shot από camera axis, rim για διαχωρισμό focal από background. Matte materials, 2–3 tone steps.

### Map και document standards

- Geographic map default Natural Earth (public domain): coastlines, borders, τουλάχιστον ένα place label, scale cue, βορράς πάνω εκτός δηλωμένης εξαίρεσης. Zoom χώρα→πόλη σε μία συνεχή κίνηση, όχι cut. Route accent line σχεδιάζεται στον χρόνο αφήγησης, labels pinned με leader line και plate.
- City-scale μόνο Blosm base με OSM ODbL attribution στη δημόσια περιγραφή· BlenderGIS μόνο backup GIS με λόγο στο archive. Schematic map μόνο με ορατό SCHEMATIC tag. Αμφισβητούμενα σύνορα: πηγή και ημερομηνία στο archive.
- Document δείχνεται ολόκληρο, highlight sweep στη μία φράση που μετράει πάνω στη λέξη που την ονομάζει (exact timing), προέλευση ορατή (μέσο, ημερομηνία, σελίδα). Ο θεατής βλέπει την πηγή, δεν διαβάζει το έγγραφο. Redaction/stamp δηλωμένα primitives, όχι διακόσμηση.

### Cast

- Απόφαση cast συνειδητή ανά επεισόδιο και δηλωμένη στο storyboard: guide character, άνθρωποι, ή faceless με focal objects. Ποτέ 0 cast από default.
- Ταυτότητα = δικοί μας stylized χαρακτήρες με Rigify template. Mixamo μόνο animations retarget, ποτέ έτοιμα σώματα ως ταυτότητα. MPFB μόνο secondary/background, μακριά από κάμερα, matte palette override, decimate, κανένα close-up. Asset pack licence έλεγχος ανά pack, ledger ανά clip/asset.

### Palette single source

- Μία πηγή palette στο style.json με παραγόμενες τιμές OKLCH, linear και hex. Blender materials, Pillow thumbnails, ffmpeg overlays, Manim diagrams και cards διαβάζουν από εκεί· literal χρώμα εκτός πηγής είναι error.
- Palette drift error, όχι warning. Episode look μόνο δηλωμένο accent swap. AgX view transform με bundled OCIO config της pinned Blender· κανένα custom OCIO ή ACES πριν απόφαση αναβάθμισης Blender.
- Μία οικογένεια τυπογραφίας Inter/Archivo OFL, μία κλίμακα, pin font files με licence. Δεύτερη οικογένεια απαγορεύεται χωρίς απόφαση.

### Exact timing

- Word-synced label, cut, SFX, highlight και reveal δένουν σε exact word timing: Kokoro exact marks primary, faster-whisper word timestamps ως ανεξάρτητος έλεγχος. Estimate timing δεν φτάνει.
- Caption drift διάμεσος κάτω από 150ms, ASR WER per line με threshold, cue audibility επαληθεύεται στο τελικό master. Timing αρχείο ανά επεισόδιο στο archive με line ids.

### Pacing

- Ρυθμός primary από known cutlist ανά beat και κεφάλαιο· detector μόνο sync/recall έλεγχος. Διάμεσο shot 2–4s, κοπές 12–16/λεπτό κανονικό επεισόδιο, hook πρώτο λεπτό πυκνότερο, σκόπιμες στάσεις όπου μιλάει άνθρωπος ή χτίζεται κλίμακα.
- Rolling 60s έλεγχος: turns, questions, novelty, visual change events (cut, action, label, camera move). Μέγιστο διάστημα χωρίς turn/question/reveal δηλωμένο και warn-first. Uniform cut length είναι slop tell.
- Κάθε beat δηλώνει shots· beat 20–29s χωρίς shots είναι αποτυχία σχεδιασμού. Montage κοπές άνισες.

### Empty-frame ορισμός και gate

- Άδειο κάδρο (empty frame) είναι shot όπου ισχύουν όλα: κανένα focal subject τουλάχιστον περίπου 4% εμβαδού κάδρου ή καθαρά αναγνώσιμο σε πλάτος κινητού· κανένα label, document, map element ή cast που φέρνει νέα πληροφορία· motion score κάτω από static-hold threshold· και κανένα δηλωμένο intentional hold στο storyboard (interview απάντηση, χτίσιμο κλίμακας, παύση πριν reveal).
- Gate warn-first: μέτρηση σε mid-still κάθε shot με OpenCV metrics (accent share, edge density, luminance) και επιβεβαίωση με μάτι στο contact sheet. Δηλωμένο hold δεν είναι άδειο· αδήλωτο άδειο shot διορθώνεται με set dressing, reframing, label anchor, cast presence ή cut — ποτέ με διακόσμηση χωρίς πληροφορία.
- Promote σε error μόνο με measured distribution από δικά μας επεισόδια, όπως κάθε pixel rule.

### Οπτικό gate v2 έναντι v1

- v1: αριθμητικά gates + contact sheet look. v2 κρατά και τα δύο και προσθέτει: σύγκριση v1/v2 stills δίπλα-δίπλα για κάθε αλλαγή look (ίδιο frame, ίδιο crop), έλεγχο hook frames και thumbnail σε πλάτος κινητού 320px, grayscale έλεγχο focal hierarchy, empty-frame report ανά shot, και γραπτό λόγο ανά αλλαγή.
- Αλλαγή look χωρίς ζεύγος v1/v2 δεν εγκρίνεται. Έγκριση σε draft stills πριν από οποιοδήποτε full render. Αν το v2 δεν είναι ορατά καλύτερο από το v1 σε κινητό, μένει το v1.

## Εργαλεία adopt και skip, σύντομα

Adopt δωρεάν: Blender 4.5.15 LTS με Eevee, Geometry Nodes scatter/set dressing με seed και Compositor ένα pass· Natural Earth public domain default χάρτης, Blosm base μόνο city-scale με ODbL attribution, BlenderGIS μόνο backup GIS· δικά μας Python camera rigs με πρότυπα Add Camera Rigs και Camera Shakify· δικοί μας stylized χαρακτήρες με Rigify, MPFB μόνο secondary/background, Mixamo μόνο animations retarget· Sonniss GDC SFX με ledger ανά αρχείο· Freesound μόνο CC0/CC-BY· ffmpeg loudnorm δύο περασμάτων, sidechaincompress, ebur128 και overlay· pyloudnorm· Kokoro-82M με exact marks· Piper μόνο audited ανά φωνή· PySceneDetect και OpenCV headless μόνο QC, Pillow thumbnail variants, faster-whisper alignment/WER, pysubs2 captions, librosa· Inter και Archivo υπό SIL OFL από μία πηγή· AgX με bundled OCIO pinned· YouTube Test & Compare και retention analytics mapped σε beats.

Δοκιμή timeboxed με stills: Manim Community μόνο μαθηματικά diagrams, WhisperX μόνο ξεχωριστό venv, OIDN μόνο Cycles/archive, Real-ESRGAN μόνο διάσωση μικρού archive still με δήλωση.

Skip ή μόνο με έγκριση: Remotion (headcount licence, δεύτερο stack), Motion Canvas/Revideo τώρα, ElevenLabs και μουσικές βιβλιοθήκες επί πληρωμή, F5-TTS, XTTS-v2, Chatterbox ως βάση, paid Blender addons, Google 3D Tiles, Mixamo σώματα ως ταυτότητα, vidIQ και TubeBuddy, Canva και Photoshop για thumbnails, paid upscalers, rembg default model, custom OCIO/ACES πριν απόφαση Blender upgrade.

## Τελική αναφορά επεισοδίου

Κάθε αναφορά επεισοδίου δηλώνει: packaging και promise, διάρκεια, λέξεις και wpm, λέξεις πρώτων 30s, κοπές/λεπτό και διάμεσο shot από known cuts, labels ανά λεπτό, cast και archive ποσοστά, LUFS, true peak και LRA, μουσικές καταστάσεις, QC errors και warnings με ονόματα, τι κοίταξες οπτικά και σε ποια μεγέθη, licence ledger κατάσταση, και done/remaining με ακριβείς αλλαγές. Αν κάτι δεν μετρήθηκε, γράψε ότι δεν μετρήθηκε. Μην το παρουσιάζεις ως περασμένο.

## Keyframes κανόνες, έρευνα 18/12/2026

Πηγή: getkeyframes.com, packs για Claude Code/Codex με Remotion, δημιουργός @speedy_devv. Αναλύθηκαν 15 explainers, 12 με δεύτερη pipeline. Report: ~/workspace/your_files/keyframes-storyloom-report-2026-12-18.md . Παίρνουμε τεχνικές, όχι assets, branding, μπλε selection-box caption ή μασκότ.

- Word-lock: κάθε οπτικό event δηλωμένο σε λέξη από exact word marks. Μέτρηση στο τελικό master, στόχος median απόσταση event-to-word κάτω από 100ms και 90% εντός 0,3s. Keyframes μετρημένο median 80ms, 96% εντός 0,3s.
- Μία πρόταση, μία εικόνα: κάθε πρόταση φέρνει reveal, μεταμόρφωση, label ή camera move. Πρόταση χωρίς οπτικό γεγονός είναι warning στο storyboard check.
- Moves presets, προ-αποφασισμένα, όχι μαντεψιά ανά beat: είσοδος 350–500ms ease-out bezier(0.16,1,0.3,1), έξοδος στο μισό χρόνο, stagger 0,09s, anticipation 80–120ms, follow-through overshoot 3–6% μόνο όπου ταιριάζει, push-in σε holds, pan/zoom 0,1–0,3s αντί για κοπή όπου η άγκυρα μένει.
- Άγκυρα και μεταμόρφωση: σε document, server και scale beats το αντικείμενο μένει στο κάδρο και στρώματα ανοίγουν, exploded ή hidden layer, αντί για κοπή σε νέο κόσμο. Long-form κρατά κοπές για αλλαγή κόσμου, Keyframes μηδέν κοπές δεν μεταφέρεται αυτούσιο.
- Hidden layer accent: το canonical accent #d9822b σημαίνει πάντα το αόρατο ή κρίσιμο στρώμα, με συνέπεια σε όλο το επεισόδιο. Χρώμα με σημασιολογία, όχι διακόσμηση.
- Still gate: κανένα αδήλωτο still πάνω από 2s στο master, στόχος median μεγαλύτερου still κάτω από 1s. Δηλωμένο hold εξαιρείται με λόγο.
- Count-up δεμένο στη λέξη του αριθμού, 0,5–0,8s, ease-out, τελική τιμή κρατιέται. Sound cue αποφασισμένο πριν το frame, hit στο event frame. CTA και payoff ως σκηνή, όχι κάρτα.
- Loudness template −14 LUFS με true peak −1 dBTP πάντα. Keyframes true peak πάνω από 0 σε 2/12 δεν αντιγράφεται. WPM long-form μένει Fern περίπου 160–165, Keyframes 210–230 μόνο για Shorts/teasers.
- Rejected-fixes αρχείο ανά επεισόδιο: κάθε απορριφθείσα διόρθωση με λόγο, ώστε να μην επαναλαμβάνεται.

## REA clean-room κανόνες (18/12/2026)
- Εργαλείο: `~/workspace/storyloom-rea/` (δικό μας clean-room, όχι JuneYaooo/rea-video). Τρέξε batch σε κάθε draft πριν δημοσίευση: word-sync εντός 0,3s στόχος ≥90%, median ≤100ms, events ≥15/min σε short-form, max still <2s, LUFS −14±0,5, hook ≥2 events/6s.
- Keyframes συνταγή από 12 βίντεο/58,1M views: voice-first, μία άγκυρα που μεταμορφώνεται, γεγονός κάθε ~3s, σκοτεινή σκηνή ~67%, easing ~0,375s, 211 wpm μόνο σε short-form, όχι long-form.
- Report: `~/workspace/your_files/rea-cleanroom-report-2026-12-18.md`, dataset `~/workspace/storyloom-rea/outputs/dataset.csv`.
