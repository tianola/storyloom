# Storyloom v7 — Kallaway Comprehension Maxxing & Dopamine Addiction Loop

**Ημερομηνία ελέγχου πηγών:** 2026-12-20  
**Αντικείμενο:** Reel 1 Kallaway «Comprehension Maxxing» και Reel 2 many.talks.biz «Dopamine Addiction Loop», με έρευνα πέρα από τα captions.  
**Περιορισμός:** Μόνο έρευνα. Καμία αλλαγή κώδικα, καμία δημοσίευση.  
**Γλώσσα/χρήση:** Εφαρμογή σε Storyloom explainer 60–90 δευτερολέπτων, με παράδειγμα Wi-Fi sensing.

> **Κεντρικό συμπέρασμα σε μία πρόταση:** Τα δύο reels δεν είναι δύο ανεξάρτητα συστήματα· είναι δύο όψεις του ίδιου Kallaway μοντέλου — το πρώτο κρατά τον θεατή να *καταλαβαίνει* κάθε δευτερόλεπτο (visual alignment + broad-to-narrow), το δεύτερο κρατά τον θεατή να *προβλέπει* κάτι ανοιχτό κάθε δευτερόλεπτο (stakes → big question → head fake → re-hook). Για Storyloom v7 η σωστή σύνθεση είναι: **καμία ανοιχτή ερώτηση χωρίς κατανόηση, και καμία εξήγηση χωρίς ανοιχτή ερώτηση.**

---

## 0. Τι επαληθεύτηκε, τι δεν επαληθεύτηκε — πρώτα αυτό

### 0.1 Επαληθευμένο από δημόσιες πηγές (ελέγχθηκε 2026-12-20)

1. **Reel 1 είναι Kallaway.** Το URL που δόθηκε, https://www.instagram.com/p/DgKyckoxQfg/ , αντιστοιχεί σε reel του @kallawaymarketing με τίτλο/θέμα «Best Storytelling Hack / Comprehension Maxing», με τα δύο βήματα Visual Alignment και Hawk Eye Narratives και παράδειγμα MrBeast (100 κύκλοι / 100 άνθρωποι / $500,000). Η ίδια ύλη υπάρχει εκτενέστερα σε YouTube βίντεο του Kallaway, του οποίου δημόσιο transcript βρέθηκε στο PickScribe: https://pickscribe.com/v/96HQjrqA_s4
2. **Reel 2 είναι αναπακετάρισμα Kallaway, όχι πρωτότυπο framework του many.talks.biz.** Το https://www.instagram.com/p/Dgh0T2_KxNa/ παρουσιάζει «THE DOPAMINE LOOP» 4 βημάτων (stakes, big question, head fake, re-hook), παράδειγμα «sell a house / 2 weeks», «DID HE HIT 10K?», blackjack, και προωθεί Claude skill «STORY LOOP» + «POZY PLUGIN» με comment «LOOP». Τα ίδια ακριβώς 4 βήματα, το ίδιο παράδειγμα σπιτιού, το ίδιο 10K και το ίδιο blackjack εμφανίζονται σε reels του ίδιου του Kallaway και στο YouTube βίντεό του «The Neuroscience of Addictive Storytelling (And How to Master It)» https://youtu.be/KyC8r-zitVE . Άρα η πρωτογενής πηγή για το Reel 2 είναι ο Kallaway· το many.talks.biz είναι δευτερογενής αναδιατύπωση/animated εκδοχή με lead magnet.
3. **Υπάρχει δημόσιο story-loop skill.** Βρέθηκε δημόσιο GitHub skill `story-loop-writer` που δηλώνει ρητά ότι μαθεύτηκε από το παραπάνω Kallaway YouTube βίντεο και κωδικοποιεί τα 4 βήματα με διαδικασία, decision rules, pacing και audit checklist: https://github.com/doulav/test_app_6/blob/HEAD/.claude/skills/story-loop-writer/SKILL.md . Δεν επαληθεύτηκε ότι αυτό είναι το ίδιο αρχείο που μοιράζει το many.talks.biz μέσω DM· είναι δημόσιο ομόλογο, όχι απόδειξη ταυτότητας.
4. **Υπάρχει δημόσιο explainer-reel skill για comprehension maxxing.** Το ClaudeAtlas καταχωρεί skill «explainer-reel-maker-word-synced-motion-graphics» που περιγράφει word-synced graphics, visual alignment ανά φράση και hawk-eye narrative, με split-screen talking head: https://claudeatlas.com/skills/2boysfromtown/explainer-reel-maker-word-synced-motion-graphics/ . Είναι τρίτη πηγή, όχι επίσημο Kallaway προϊόν.
5. **Τα επίσημα κανάλια/προϊόντα Kallaway που εμφανίζονται στις περιγραφές των YouTube βίντεό του** είναι Sandcastles, Shortform Academy, WavyWorld (Skool) και kallaway.co. Δεν βρέθηκε δημόσιο επίσημο έγγραφο «8 storytelling principles» ανοιχτά προσβάσιμο χωρίς comment/DM· το reel το προσφέρει ως lead magnet («comment Story»). Άρα το περιεχόμενο εκείνου του doc **δεν επαληθεύτηκε**.
6. **Wi-Fi sensing γεγονότα** επαληθεύτηκαν από MIT CSAIL, arXiv Carnegie Mellon και IEEE (λεπτομέρειες §7). Η κρίσιμη διόρθωση: **το MIT RF-Pose δεν ήταν οικιακό Wi-Fi router**· ήταν custom low-power FMCW radio σε συχνότητες Wi-Fi. **Το Carnegie Mellon DensePose From WiFi ήταν πραγματικό Wi-Fi, αλλά στον ίδιο χώρο, χωρίς δοκιμή μέσα από τοίχο.** Το IEEE 802.11bf-2025 είναι πραγματικό δημοσιευμένο standard (26 Σεπτεμβρίου 2025), αλλά **δεν σημαίνει ότι οι σημερινοί routers βλέπουν σκελετούς**.

### 0.2 Ρητά ΜΗ επαληθευμένο / αδύναμη τεκμηρίωση

- **«Scientifically impossible to skip» / «addictive» ως επιστημονικός ισχυρισμός:** ΔΕΝ επαληθεύεται. Είναι marketing διατύπωση. Καμία peer-reviewed μελέτη δεν αποδεικνύει ότι τα 4 βήματα κάνουν βίντεο «αδύνατο να παραλειφθεί». Το ίδιο το δημόσιο story-loop skill προειδοποιεί: «Treating the dopamine claims as settled science in the copy itself» είναι gotcha· χρησιμοποίησε το loop ως working model, όχι ιατρικό ισχυρισμό.
- **Ακριβής «dopamine spike» ανά βήμα σε θεατή short-form:** ΔΕΝ μετρήθηκε σε αυτά τα reels. Η νευροεπιστήμη πρόβλεψης (Schultz κ.ά.) είναι πραγματική, αλλά η αντιστοίχιση «stakes = τόση ντοπαμίνη, head fake = μεγαλύτερη» είναι ερμηνεία του Kallaway, όχι μέτρηση.
- **Retention νούμερα τύπου «80% στα 3s = viral» από aggregator blogs:** Αλληλοσυγκρούονται και συχνά δεν δίνουν πρωτογενή δεδομένα. Στην §6 δίνονται ως *κατευθυντήρια* μόνο, με ρητή προειδοποίηση, και προτείνεται gate βασισμένο στο δικό μας baseline.
- **Zeigarnik ως «ο εγκέφαλος θυμάται τα ανοιχτά loops»:** Η σύγχρονη μετα-ανάλυση 2025 το αποδυναμώνει σοβαρά (ratio 0.99). Αυτό που αντέχει είναι η τάση επανέναρξης/ολοκλήρωσης (Ovsiankina, ~67%). Βλ. §5.2. Μην το επικαλείσαι ως αποδεδειγμένο νόμο μνήμης.
- **Το περιεχόμενο του DM skill/plugin του many.talks.biz (Pozy/Postiz):** Δεν λήφθηκε, δεν ελέγχθηκε, δεν επαληθεύτηκε ότι δουλεύει ή ότι είναι ασφαλές. Μόνο η δημόσια περιγραφή του στο reel επαληθεύτηκε.
- **Follower/view ισχυρισμοί Kallaway («1M followers, 1B views»):** Αναφέρονται από τον ίδιο στα transcripts/περιγραφές· δεν ελέγχθηκαν ανεξάρτητα και δεν χρειάζονται για την εφαρμογή.
- **Ημερομηνίες/μετρικές Instagram από search index:** Τα search αποτελέσματα έδειξαν ποικίλες ημερομηνίες αναδημοσίευσης του ίδιου περιεχομένου. Για την έρευνα μετρά το περιεχόμενο και η πρωτογενής YouTube πηγή, όχι η ημερομηνία κάθε repost.

---

## 1. Χάρτης πηγών: από πού έρχεται κάθε τεχνική

| Τεχνική | Πρωτογενής δημόσια πηγή που βρέθηκε | Δευτερογενείς/skill πηγές | Επίπεδο εμπιστοσύνης |
|---|---|---|---|
| Comprehension Maxxing | Kallaway YouTube transcript (PickScribe) https://pickscribe.com/v/96HQjrqA_s4 ; Reel https://www.instagram.com/p/DgKyckoxQfg/ | BuildOS αναλύσεις Kallaway· explainer-reel skill ClaudeAtlas | Υψηλή για τον ορισμό· καμία για «αποδεδειγμένο retention lift» |
| Visual Alignment / Visual Matching | Ίδιο transcript, παράδειγμα MrBeast | Mayer temporal/spatial contiguity (επιστημονικό ανάλογο) | Υψηλή ορισμός· μέτρια-υψηλή επιστημονική στήριξη αρχής |
| Hawk Eye Narratives | Ίδιο transcript, παράδειγμα Interstellar establishing shot | — | Υψηλή ορισμός |
| Dopamine Addiction Loop (4 βήματα) | Kallaway YouTube https://youtu.be/KyC8r-zitVE ; Kallaway reels με ίδιο περιεχόμενο | many.talks.biz reel https://www.instagram.com/p/Dgh0T2_KxNa/ · δημόσιο story-loop-writer skill GitHub | Υψηλή ότι είναι Kallaway framework· χαμηλή για νευροεπιστημονική κυριολεξία |
| Dopamine Ladder (6 σκαλοπάτια) | Kallaway YouTube «How to Become a Storytelling Genius (Dopamine Ladders)» μέσω BuildOS ανάλυσης https://build-os.com/blogs/source-analyses/kallaway-storytelling-genius-dopamine-ladders | BuildOS skill story-driven-content-craft | Μέτρια (ανάλυση τρίτου, όχι transcript) |
| Story Loop skill | Δημόσιο GitHub https://github.com/doulav/test_app_6/blob/HEAD/.claude/skills/story-loop-writer/SKILL.md | many.talks.biz DM προσφορά (μη επαληθευμένη) | Υψηλή για το δημόσιο αρχείο |

**Σημείωση ορολογίας:** Στο reel γράφεται «Comprehension Maxxing», στο transcript «comprehension maxing», αλλού «visual matching» αντί «visual alignment». Είναι οι ίδιοι όροι με παραλλαγές ορθογραφίας· στην αναφορά κρατάμε **Comprehension Maxxing / Visual Alignment / Hawk Eye** όπως στο Reel 1.

---

## 2. Reel 1 — Comprehension Maxxing

### 2.1 Ακριβής ορισμός (Kallaway)

Από το transcript: comprehension είναι «how well a viewer actually understands what you're saying». Ο θεατής ξεκινά, κατά το μοντέλο του, στο 100% κατανόησης και κάθε πρόταση/γραφικό/λέξη μπορεί να τη ρίξει. Όταν η κατανόηση πέφτει αρκετά («comprehension loss»), ο θεατής φεύγει — «nobody likes being confused». Comprehension Maxxing είναι η συστηματική προσπάθεια να κρατηθεί η κατανόηση στο μέγιστο σε κάθε δευτερόλεπτο, ώστε η retention καμπύλη να μην καταρρέει από σύγχυση.

Δύο βήματα στο reel:
1. **Visual Alignment** — κάθε visual ταιριάζει ακριβώς με τις λέξεις που ακούγονται εκείνη τη στιγμή.
2. **Hawk Eye Narratives** — η αφήγηση πάει broad/high πρώτα (context), μετά στενεύει σε συγκεκριμένο σημείο (point/tactics).

Στο εκτενέστερο YouTube προστίθενται συγγενείς τακτικές που ενισχύουν το ίδιο: visual examples/metaphors (δεύτερη ευκαιρία κατανόησης), common ground γρήγορα, απλούστερες λέξεις («smart 8-year-old» τεστ), visual stun gun / visual switching για προσοχή. Αυτές δεν είναι στο reel, αλλά είναι μέρος του ίδιου συστήματος και χρήσιμες για v7 — σημειώνονται ως επέκταση, όχι ως περιεχόμενο του Reel 1.

### 2.2 Visual Alignment ανά λέξη — ορισμός και μηχανισμός

**Ορισμός:** Για κάθε πρόταση — στην πράξη για κάθε φράση/λέξη-κλειδί — το οπτικό που βλέπει ο θεατής *εκείνο το δευτερόλεπτο* δείχνει το ίδιο πράγμα που λέει η αφήγηση, ώστε ο θεατής να «complete the comprehension puzzle in their own head» χωρίς επιπλέον μετάφραση.

**Παράδειγμα Kallaway/MrBeast:** Λέει «100 circles with 100 people inside» → δείχνει zoom-out με 100 κύκλους/ανθρώπους. Λέει «weeks, months, or even a year» → δείχνει time-lapse με εποχές/χιόνι. Λέει «$500,000» → δείχνει τα χρήματα. Η τακτική ερώτηση παραγωγής: «for every sentence I'm saying, what is the best possible visual I could be using to increase understanding?» Με την επιφύλαξη του ίδιου: «Sometimes no visual is best, but almost always there's something you can add.»

**Γιατί δουλεύει (επιστημονικό ανάλογο, όχι απόδειξη του reel):** Αυτό είναι πρακτική εφαρμογή αρχών Mayer για multimedia learning:
- **Temporal contiguity:** αντίστοιχη αφήγηση και animation ταυτόχρονα, όχι διαδοχικά, βελτιώνουν μάθηση.
- **Spatial contiguity:** αντίστοιχες λέξεις/εικόνες κοντά, όχι μακριά (split-attention cost).
- **Signaling:** cues που αναδεικνύουν την οργάνωση του ουσιώδους.
- **Coherence:** αφαίρεση ξένου υλικού· διακοσμητικά visuals που δεν εξηγούν αυξάνουν extraneous load.
- **Redundancy (προειδοποίηση):** γραφικά + αφήγηση + πλήρες on-screen κείμενο που αντιγράφει την αφήγηση μπορεί να βλάψει· σύντομες λέξεις-κλειδιά δίπλα στο γραφικό είναι εξαίρεση. Για Storyloom αυτό σημαίνει: captions ναι για προσβασιμότητα/ήχο-off, αλλά μην βάζεις τρίτο ανταγωνιστικό κείμενο που λέει άλλο πράγμα.
Πηγές Mayer: https://psycnet.apa.org/record/2015-00153-012 και σύνοψη https://medicine.nus.edu.sg/medixperience/scholarly-article/mayers-12-principles-of-multimedia-instruction

**Κρίσιμη διάκριση για v7:** Visual alignment ΔΕΝ σημαίνει «κάτι κινείται συνέχεια» ούτε «κυριολεκτική εικονογράφηση κάθε άρθρου/συνδέσμου». Σημαίνει: **κάθε ουσιαστικό, αριθμός, ρήμα δράσης και αιτιακή σχέση που φέρει νόημα έχει οπτικό αντίστοιχο τη στιγμή που ακούγεται, και κανένα οπτικό δεν λέει διαφορετική ιστορία.** Το «ανά λέξη» του task ερμηνεύεται ως ανά λέξη-φορέα νοήματος (content word), όχι ανά «the/and/of».

### 2.3 Hawk Eye Narratives — broad-to-narrow

**Ορισμός:** Δομή σαν γεράκι που κυνηγά: πρώτα ψηλά/πλατιά (survey/context: πού είμαστε, γιατί μετράει, ποιο είναι το σύνολο), μετά βουτιά στενά σε ένα συγκεκριμένο σημείο (το πρόσωπο, ο μηχανισμός, η τακτική). Στο σινεμά: establishing shot πριν το close-up/dialogue· παράδειγμα Kallaway η σκηνή Interstellar με drone/καλαμποκοχώραφα → φορτηγό/διάλογος. Στην εκπαιδευτική εκδοχή: **context → theory → examples/tactics**, high-to-low.

**Δύο αποτυχίες που ορίζει ο ίδιος:**
- Βουτιά στα tactics πολύ νωρίς χωρίς orientation → comprehension loss.
- Παραμονή μόνο high-level strategy χωρίς βουτιά → όχι πραγματικά χρήσιμο.

Στο reel προστίθεται πρακτικός περιορισμός: το setup είναι **μία-δύο γραμμές, όχι ένα λεπτό**. Για 60–90s explainer αυτό μεταφράζεται σε broad context μέσα στα πρώτα ~5–10 δευτερόλεπτα, όχι εισαγωγή 30 δευτερολέπτων.

**Σχέση με Loewenstein:** Το broad context δεν είναι «αργό ξεκίνημα»· είναι η προϋπόθεση για να υπάρξει curiosity gap. Χωρίς αρκετό context, ο θεατής δεν μπορεί καν να διατυπώσει τι δεν ξέρει (βλ. §5.1). Άρα Hawk Eye και Big Question συνεργάζονται: πρώτα δίνεις τον χάρτη, μετά δείχνεις την τρύπα στον χάρτη.

### 2.4 Βήματα εφαρμογής σε 60–90s explainer (Reel 1)

1. **Γράψε το σενάριο σε γραμμές-φράσεις.** Κάθε γραμμή μία ιδέα, απλές λέξεις, ελεγχόμενη με τεστ «το καταλαβαίνει έξυπνος 12χρονος χωρίς να νιώσει χαζός;» (προσαρμογή του 8-year-old τεστ Kallaway για τεχνικό θέμα).
2. **Στήλη visual για κάθε γραμμή πριν το render.** Για κάθε content word/αριθμό/δράση: τι ακριβώς φαίνεται, πότε μπαίνει, πότε φεύγει. Αν η στήλη είναι κενή ή «γενικό B-roll», η γραμμή ξαναγράφεται ή το visual ξανασχεδιάζεται.
3. **Broad πρώτα, σε 1–2 γραμμές.** Πλαίσιο κόσμου + γιατί μετράει για τον θεατή (common ground: το σπίτι του, το router του).
4. **Μετά theory σε ένα βήμα τη φορά.** Κάθε νέος όρος (π.χ. CSI) ορίζεται τη στιγμή που εμφανίζεται, με visual ορισμό, όχι με ορισμό 20 δευτερόλεπτα αργότερα.
5. **Μετά example/tactic/απόδειξη.** Συγκεκριμένο εργαστήριο/αριθμός/όριο. Το στενό σημείο είναι η απόδειξη, όχι άλλη γενικότητα.
6. **Visual metaphor μόνο αν είναι ακριβής.** Μεταφορά που δίνει δεύτερη ευκαιρία κατανόησης (π.χ. «σαν ηχώ») επιτρέπεται μόνο αν δηλώνεται πού σπάει η μεταφορά. Αλλιώς είναι comprehension loss με ωραία εικόνα.
7. **Mute test + blind test.** Χωρίς ήχο: καταλαβαίνεις τη σειρά από visuals/captions; Χωρίς εικόνα: καταλαβαίνεις από αφήγηση μόνο; Αν ένα από τα δύο καταρρέει, alignment λείπει.

### 2.5 Μετρήσιμο gate — Reel 1 (προτεινόμενο QC, όχι νόμος της φύσης)

Τα παρακάτω κατώφλια είναι **λειτουργικά gates παραγωγής** που προτείνουμε για v7, με αιτιολόγηση. Δεν παρουσιάζονται ως δημοσιευμένα επιστημονικά όρια· κανένα paper δεν λέει «90% alignment = retention». Η αξία τους είναι ότι είναι ελέγξιμα πριν το render και συνδέονται με Mayer/Kallaway αρχές.

| Gate | Κατώφλι v7 | Πώς μετριέται | Αιτιολόγηση |
|---|---|---|---|
| Content-word alignment coverage | ≥90% των content words (ουσιαστικά, αριθμοί, ρήματα δράσης, ονόματα) έχουν οπτικό αντίστοιχο ορατό τη στιγμή εκφοράς | Πίνακας σενάριο↔visual ανά φράση· μετράς καλυμμένες/σύνολο | Κάτω από αυτό, ο θεατής μεταφράζει μόνος του· το 100% είναι ανέφικτο/γελοίο σε συνδέσμους και αφηρημένες λέξεις, γι' αυτό content words μόνο |
| Alignment lag | Το visual μπαίνει από −200ms έως +300ms από την έναρξη της λέξης-κλειδί· ποτέ >500ms μετά | Word timestamps (forced alignment) vs keyframe εμφάνισης | Temporal contiguity: ταυτόχρονο > διαδοχικό. Το ± παράθυρο είναι πρακτικό QC, όχι μετρημένο όριο αντίληψης· το >500ms ήδη νιώθει «άλλο πλάνο» |
| Contradiction count | 0 visuals που δείχνουν αντίθετο/άσχετο νόημα από την αφήγηση εκείνη τη στιγμή | Ανθρώπινος έλεγχος ανά πλάνο με ερώτηση «τι λέει η εικόνα μόνη της;» | Ένα αντιφατικό visual ακυρώνει δέκα σωστά· coherence principle |
| New-term rule | Κάθε νέος τεχνικός όρος ορίζεται οπτικά+λεκτικά μέσα σε ≤3s από πρώτη αναφορά· μέγιστο 3 νέοι όροι ανά 60–90s | Λίστα όρων με timestamp ορισμού | Pre-training principle Mayer· περισσότεροι όροι = comprehension debt που δεν αποπληρώνεται σε 90s |
| Hawk Eye order | Broad context ολοκληρωμένο έως το 15% της διάρκειας (≈9–13s στα 60–90s)· πρώτη στενή απόδειξη/μηχανισμός έως το 40% | Χρονομέτρηση beat sheet | Setup 1–2 γραμμές κατά Kallaway· αν το broad κρατήσει >15%, γίνεται η «αργή εισαγωγή» που ο ίδιος καταδικάζει |
| Comprehension paraphrase test | ≥4/5 αδαείς θεατές (ή, ελλείψει, 4/5 ανεξάρτητες αναγνώσεις με διαφορετικά personas) επαναδιατυπώνουν σωστά: (α) τι κάνει το σύστημα, (β) πώς, (γ) ένα όριο/τι ΔΕΝ κάνει | 3 ερωτήσεις μετά από μία προβολή, χωρίς rewind | Αυτό μετρά comprehension απευθείας, αντί να το υποθέτουμε από retention. Το (γ) πιάνει clickbait παρεξήγηση |
| Sentence simplicity | Μέση πρόταση ≤14 λέξεις· καμία πρόταση >22 λέξεις στην αφήγηση | Αυτόματη μέτρηση σεναρίου | Απλούστερες λέξεις/προτάσεις κατά Kallaway· μακριές προτάσεις κρύβουν δύο ιδέες και σπάνε alignment |
| Visual change cadence | Αλλαγή/κίνηση νοήματος κάθε 2–4s· κανένα στατικό πλάνο >6s χωρίς νέα πληροφορία | Shot list durations | Visual switching ως stun gun· αλλά αλλαγή χωρίς νόημα παραβιάζει coherence, γι' αυτό «κίνηση νοήματος», όχι τυχαίο zoom |

**Fail rule:** Αν αποτύχει contradiction=0 ή paraphrase test, το βίντεο δεν προχωρά σε render, όσο καλό κι αν είναι το hook. Retention χωρίς comprehension είναι ακριβώς το clickbait που το v7 πρέπει να αποφύγει.

### 2.6 Τι ΔΕΝ πρέπει να γίνει — Reel 1

- **Διακοσμητικό B-roll** που «γεμίζει» ενώ η αφήγηση εξηγεί μηχανισμό. Είναι coherence violation και ο θεατής το διαβάζει ως νόημα.
- **Κυριολεκτική εικονογράφηση που ψεύδεται:** π.χ. να δείχνεις φωτογραφική εικόνα ανθρώπου μέσα από τοίχο ενώ λες «σκελετός», υπονοώντας κάμερα. Το visual πρέπει να δείχνει *εκτίμηση/μοντέλο*, όχι φωτογραφία.
- **Αριθμοί χωρίς visual αριθμό:** αν λες «24 περιοχές σώματος» και δεν φαίνεται 24/χάρτης, έχασες alignment στο πιο ελέγξιμο σημείο.
- **Broad που γίνεται διάλεξη:** ιστορία του Wi-Fi για 30s πριν το σημείο. Hawk Eye δεν είναι «πρώτα όλα τα συμφραζόμενα του κόσμου».
- **Narrow χωρίς broad:** «Το CSI phase sanitization…» στο δευτερόλεπτο 2. Κανείς δεν έχει χάρτη, κανείς δεν μένει.
- **Captions που ανταγωνίζονται:** πλήρες κείμενο + γραφικό + αφήγηση με τρεις διαφορετικές διατυπώσεις. Redundancy/split-attention.


---

## 3. Reel 2 — Dopamine Addiction Loop (stakes, big question, head fake, re-hook)

### 3.1 Ακριβής ορισμός

Τέσσερα βήματα σε κύκλο, δανεισμένα κατ' αναλογία από casino psychology (blackjack/slot machine έναντι vending machine: η αβεβαιότητα, όχι η ανταμοιβή καθαυτή, κρατά την πρόβλεψη ενεργή):

1. **The Stakes** — χαρακτήρας που νοιάζεσαι να πετύχει (rootable character) + κάτι σε κίνδυνο (something at risk) + επείγον/ρολόι (urgency). Παράδειγμα: «αν δεν τελειώσω σε δύο εβδομάδες, πουλάω το σπίτι». Χωρίς stakes, κατά Kallaway/skill, η «prediction machine» δεν ανάβει.
2. **The Big Question** — συγκεκριμένη ανοιχτή ερώτηση με αρκετό context ώστε ο θεατής να *προβλέψει* απάντηση («Did he hit 10K?», «which card is next?»). Όχι αόριστο teaser («you won't believe this»)· το αόριστο δεν δίνει πρόβλεψη να σπάσει αργότερα.
3. **The Head Fake** — «art of contrast»: οδηγείς τον θεατή να περιμένει Α, παραδίδεις Β, όπου το Β είναι **απρόσμενο αλλά λογικό εκ των υστέρων**, με clues φυτεμένα νωρίτερα. Αναλογία mystery novel / plot twist / Fight Club στο reel. Το δημόσιο skill το διατυπώνει αυστηρά: predicted outcome, delivered outcome, planted clue — και τα τρία γραμμένα πριν δημοσιευτεί.
4. **The Re-Hook** — τη στιγμή που κλείνει ένα loop, ανοίγεις το επόμενο στην ίδια ανάσα/πρόταση («which would have been great, except…», «but here's the problem»). Καλές ιστορίες = ένα τόξο· μεγάλες ιστορίες = cascading loops. Η προσοχή πέφτει στις λύσεις, όχι στη μέση της έντασης· γι' αυτό μηδενικό dead air μετά από reveal.

Η νευροεπιστημονική αφήγηση που το συνοδεύει: «Dopamine is not the pleasure chemical, it's the prediction chemical»· πυροδοτείται στην anticipation/prediction, και το prediction error (αποτέλεσμα ≠ πρόβλεψη) δίνει το μεγαλύτερο σήμα. Αυτό έχει πραγματικό πυρήνα (Schultz, Dayan & Montague, Science 1997: dopamine neurons encode reward prediction error) αλλά η μεταφορά σε «κάθε head fake = μέγιστη ντοπαμίνη θεατή» είναι αναλογία, όχι μέτρηση. Βλ. §5.3.

### 3.2 Η σχέση με το Dopamine Ladder (για να μην μπερδευτούν)

Ο Kallaway έχει και δεύτερο μοντέλο, Dopamine Ladder 6 σκαλοπατιών (Stimulation 0–2s → Captivation 2–7s → Anticipation → Validation → Affection → Revelation), γνωστό εδώ μέσω BuildOS ανάλυσης. Δεν είναι το Reel 2, αλλά δίνει χρήσιμα χρονικά παράθυρα για short-form: visual hit στα 0–2s, ερώτηση εμφυτευμένη έως ~5–7s, anticipation με ελεγχόμενη διαρροή πληροφορίας, validation με μη-προφανή απάντηση. Για faceless explainer όπως Storyloom, τα σκαλοπάτια 5–6 (affection/revelation προς πρόσωπο δημιουργού) δεν κερδίζονται σε ένα βίντεο· μην τα υπόσχεσαι. Πηγή: https://build-os.com/blogs/source-analyses/kallaway-storytelling-genius-dopamine-ladders

### 3.3 Βήματα εφαρμογής σε 60–90s explainer (Reel 2)

Το δημόσιο story-loop skill δίνει pacing: κάτω από 60s/200 λέξεις = ένα master loop· 200–400 λέξεις = master + ένα local loop. Ένα 60–90s explainer στα ~2.5–3 λέξεις/δευτερόλεπτο είναι ~150–270 λέξεις, άρα: **ένα master loop + ένα έως δύο local loops**, όχι τέσσερα πλήρη loops. Υπερφόρτωση loops σε 90s = σύγχυση, δηλαδή παραβίαση Reel 1.

1. **Stakes στις πρώτες 1–2 γραμμές, προσωπικά σχετικά, όχι δραματικά ψεύτικα.** Για explainer τεχνολογίας, stakes = τι αλλάζει για τον θεατή αν είναι αλήθεια (ιδιωτικότητα σπιτιού, υγεία ηλικιωμένου γονιού, ασφάλεια). Όχι εφευρεμένος χαρακτήρας με ψεύτικο deadline.
2. **Big Question συγκεκριμένη και προβλέψιμη έως το ~7ο δευτερόλεπτο.** Ο θεατής πρέπει να μπορεί να πει «νομίζω η απάντηση είναι Χ». Αν δεν μπορεί να μαντέψει, δεν έδωσες context (Hawk Eye αποτυχία). Αν ξέρει σίγουρα, δεν υπάρχει gap.
3. **Context πριν το reveal.** Πριν κάθε σημαντικό reveal, σταμάτα και πρόσθεσε το setup που κάνει τον θεατή να δεσμευτεί σε πρόβλεψη. Reveal χωρίς προηγούμενη πρόβλεψη = πληροφορία, όχι head fake.
4. **Head fake με τριάδα ελέγχου:** πρόβλεψη θεατή / παραδοθέν / clue νωρίτερα. Αν λείπει clue, φύτεψέ το ή άλλαξε το twist. Ποτέ «μόνο εκπληκτικό».
5. **Re-hook στην ίδια πρόταση με το κλείσιμο.** Κάθε απάντηση γεννά την επόμενη ερώτηση πριν ο θεατής προλάβει να νιώσει «τελείωσε». Γέφυρες: «which would have been great, except», «but here's the problem with that», «and that's when…». Στα ελληνικά/αγγλικά Storyloom, κράτα μία γέφυρα ανά κλείσιμο, όχι τρεις.
6. **Τελευταίο re-hook κλείνει από τον θεατή, δεν κρεμάει.** Το τέλος ανοίγει ερώτηση δράσης/σκέψης ή επαναδιατυπώνει το μάθημα ως νέα ένταση· ποτέ cliffhanger που το βίντεο δεν πληρώνει. Αυτό είναι ρητός κανόνας και στο δημόσιο skill.
7. **Labelled draft πριν το καθαρό.** Γράψε [STAKES] [BIG QUESTION] [HEAD FAKE] [RE-HOOK] πάνω στο σενάριο και πίνακα head fakes· μετά αφαίρεσε labels. Αν δεν μπορείς να βάλεις labels, το loop δεν υπάρχει, υπάρχει ευχή.

**Τρεις τίμιοι τρόποι head fake χωρίς εφεύρεση γεγονότων** (από το δημόσιο skill, κρίσιμο για documentary explainer):
- Head-fake την **αιτία**, όχι το αποτέλεσμα: ο θεατής προβλέπει γιατί, η αληθινή αιτία είναι άλλη.
- Head-fake την **κλίμακα/χρονισμό**: το αποτέλεσμα αναμένεται, το μέγεθος/ταχύτητά του όχι.
- Head-fake το **μάθημα**: το προφανές ηθικό δίδαγμα ανατρέπεται από τα δεδομένα.
Αν κανένα δεν ισχύει αληθινά στο υλικό, τρέξε stakes+big question+τίμια απάντηση χωρίς ψεύτικο twist.

### 3.4 Μετρήσιμο gate — Reel 2

| Gate | Κατώφλι v7 | Πώς μετριέται | Αιτιολόγηση |
|---|---|---|---|
| Stakes completeness | 3/3 στοιχεία (χαρακτήρας/θεατής, κίνδυνος, επείγον ή συνέπεια) μέσα στις πρώτες 2 γραμμές / ≤7s | Checklist στο labelled draft | Ορισμός Kallaway· 2/3 = αδύναμο, 1/3 = θέμα χωρίς λόγο παρακολούθησης. Σε explainer, «urgency» μπορεί να είναι «ήδη συμβαίνει/τυποποιήθηκε», όχι ψεύτικο ρολόι |
| Big Question timing & specificity | Ερώτηση εμφυτευμένη ≤7s· θεατής μπορεί να διατυπώσει πρόβλεψη σε μία πρόταση | Τεστ: σταμάτα στο 7s, ρώτα «τι περιμένεις να μάθεις/τι μαντεύεις;» ≥4/5 δίνουν συγκεκριμένη πρόβλεψη | Captivation παράθυρο 2–7s (Ladder)· αόριστο teaser αποτυγχάνει εξ ορισμού |
| Open-loop concurrency | Μέγιστο 2 ταυτόχρονα ανοιχτά loops· ιδανικά 1 master + 1 local | Loop map με open/close timestamps | Περισσότερα = working memory overload και comprehension loss· συμβαδίζει με research digest σύνοψη «max 2 concurrent» (δευτερογενής πηγή, κατευθυντήρια) |
| Loop closure cadence | Μικρό κλείσιμο/μερική απάντηση κάθε 10–20s· master loop κλείνει στο τελευταίο 20% της διάρκειας, ποτέ πριν το 60% | Beat sheet timestamps | Μόνο ένα front-loaded loop αφήνει νεκρή μέση· κλείσιμο πολύ νωρίς καταρρέει το κίνητρο για το υπόλοιπο |
| Head fake integrity | Για κάθε head fake: γραμμένα prediction / delivered / planted clue· clue εμφανίζεται ≥5s πριν το reveal· 0 head fakes χωρίς clue | Πίνακας head fakes | Αυτό ξεχωρίζει contrast από random surprise/ψέμα. Χωρίς clue είναι cheat, κατά skill και κατά κοινή λογική mystery |
| Re-hook gap | Νέα ερώτηση ανοίγει ≤2s μετά από κάθε κλείσιμο loop· 0 σημεία «όλα λυμένα» πριν το τέλος | Timestamp διαφορά close→next open | «Attention drops at resolutions»· dead air μετά από reveal είναι το σημείο φυγής |
| Payoff non-obviousness | Η κύρια απάντηση δεν είναι αυτή που θα έγραφε έξυπνος θεατής πριν δει το βίντεο· αλλά εκ των υστέρων λέει «λογικό» | Δύο ερωτήσεις σε test viewers: πριν «τι μαντεύεις;», μετά «έβγαζε νόημα;» Στόχος: λάθος/μερική μαντεψιά + ≥4/5 «λογικό» | Validation rung: προφανές payoff = αδύναμο κλείσιμο· παράλογο payoff = clickbait |
| Promise-payoff match | 100% των ισχυρισμών hook/title/thumbnail απαντώνται/αποδεικνύονται μέσα στο βίντεο με πηγή· 0 bait-and-switch | Λίστα υποσχέσεων ↔ timestamp απόδειξης | «Clickbait is fine — bait-and-switch is not» στη Kallaway παράδοση· για Storyloom αυστηρότερο: ούτε clickbait που παραμορφώνει |
| Ending closure | Master question απαντημένη ρητά πριν το τέλος· τελευταίο re-hook είναι ερώτηση σκέψης/επόμενου βήματος, όχι αναπάντητο γεγονός | Checklist τέλους | Cliffhanger χωρίς πληρωμή καταστρέφει εμπιστοσύνη και paraphrase test |

### 3.5 Τι ΔΕΝ πρέπει να γίνει — Reel 2 (ψέμα head fake, clickbait)

- **Ψεύτικα stakes:** εφευρεμένος χαρακτήρας, εφευρεμένο deadline, «θα χάσω το σπίτι» χωρίς γεγονός. Σε documentary explainer τα stakes πρέπει να είναι αληθινή συνέπεια για τον θεατή.
- **Head fake που είναι ψέμα:** να υπονοείς Α που ξέρεις ότι είναι ψευδές για να «ανατρέψεις» σε Β. Επιτρέπεται να αφήσεις τον θεατή να προβλέψει Α από αληθινό αλλά ελλιπές context· δεν επιτρέπεται να δηλώσεις ψευδές Α ως γεγονός. Η διαφορά είναι η γραμμή ανάμεσα σε mystery και παραπλάνηση.
- **Random twist χωρίς clue:** έκπληξη που δεν βγάζει νόημα εκ των υστέρων. Προκαλεί «με κορόιδεψαν», όχι «aha».
- **Αόριστο big question:** «Δεν θα πιστέψεις τι κάνει το Wi-Fi σου» χωρίς συγκεκριμένη πρόβλεψη. Δεν υπάρχει τίποτα να σπάσει, άρα δεν υπάρχει head fake, μόνο θόρυβος.
- **Loop που δεν κλείνει ποτέ:** να κρατάς την απάντηση για «μέρος 2» ενώ υποσχέθηκες απάντηση. Re-hook ανοίγει *νέα* ερώτηση αφού πληρώσεις την παλιά· δεν αντικαθιστά την πληρωμή.
- **Casino γλώσσα ως επιστήμη στο σενάριο:** μην λες στον θεατή «η ντοπαμίνη σου τώρα εκρήγνυται». Χρησιμοποίησε το μοντέλο για δομή, όχι ως ιατρικό ισχυρισμό.
- **Υπερβολικά loops:** κάθε 5 δευτερόλεπτα νέο «αλλά περίμενε!». Σε 90s αυτό γίνεται παρωδία και σκοτώνει comprehension.

---

## 4. Σύνθεση v7: πώς κουμπώνουν τα δύο reels σε ένα beat sheet 60–90s

| Χρόνος (90s) | Χρόνος (60s) | Λειτουργία | Reel 1 κανόνας | Reel 2 κανόνας |
|---|---|---|---|---|
| 0–2s | 0–2s | Visual hit + stakes εικόνα | Alignment από πρώτο frame· κανένα logo/intro | Stakes ορατά, όχι μόνο λεκτικά |
| 2–7s | 2–5s | Broad context (1–2 γραμμές) + Big Question | Hawk Eye high· common ground (σπίτι/θεατής) | Big Question προβλέψιμη |
| 7–20s | 5–15s | Theory βήμα 1 + πρώτο μικρό κλείσιμο | Όρος ορίζεται οπτικά ≤3s | Local loop 1 ανοίγει/κλείνει μερικώς |
| 20–40s | 15–30s | Μηχανισμός + clue φύτεμα | Κάθε content word ευθυγραμμισμένο | Πρόβλεψη θεατή χτίζεται· clue μπαίνει |
| 40–60s | 30–45s | Head fake (αιτία/κλίμακα/μάθημα) + απόδειξη | Visual δείχνει εκτίμηση, όχι φωτογραφία | Prediction error με hindsight logic |
| 60–80s | 45–55s | Re-hook: όριο/συνέπεια/standard | Narrow απόδειξη, αριθμοί με visual | Νέο loop στην ίδια ανάσα |
| 80–90s | 55–60s | Master payoff + ερώτηση θεατή | Recap σε μία εικόνα | Κλείσιμο master, ανοιχτή σκέψη, όχι cliffhanger |

**Κανόνας προτεραιότητας όταν συγκρούονται:** Αν ένα head fake απαιτεί απόκρυψη πληροφορίας που κάνει τον θεατή να παρεξηγήσει γεγονός, κερδίζει το Reel 1 (comprehension/αλήθεια) και το head fake ξανασχεδιάζεται ως αιτία/κλίμακα/μάθημα. Retention ποτέ πάνω από κατανόηση σε Storyloom.

---

## 5. Τεκμηριωμένη έρευνα retention / comprehension / open loops

### 5.1 Curiosity gap — Loewenstein information-gap theory (1994)

Ο George Loewenstein πρότεινε ότι η περιέργεια είναι «cognitively induced deprivation» από αντιληπτό χάσμα ανάμεσα σε αυτό που ξέρεις και αυτό που θέλεις να ξέρεις. Συνέπειες κρίσιμες για σενάριο:
- **Ολική άγνοια δεν γεννά περιέργεια:** αν δεν ξέρεις τίποτα, δεν νιώθεις το σχήμα αυτού που λείπει. Άρα πρέπει να *προμηθεύσεις* context για να γίνει ορατό το gap — ακριβώς το Hawk Eye broad.
- **Σχεδόν πλήρης γνώση επίσης δεν γεννά:** gap πολύ μικρό.
- **Μικρή δόση πληροφορίας αυξάνει περιέργεια** («priming dose»), μετά έρχεται κορεσμός. Άρα μερική απάντηση κάθε 10–20s δεν «χαλάει» το loop· το τροφοδοτεί, αρκεί να ανοίγει νέο gap.
- Καταστάσεις που προκαλούν: τεθείσα ερώτηση, ακολουθία με αναμενόμενη αλλά άγνωστη λύση, παραβίαση προσδοκίας, πληροφορία που άλλοι κατέχουν, αμφισβήτηση προηγούμενης πεποίθησης. Αυτά αντιστοιχούν σχεδόν ένα-προς-ένα σε big question/head fake.
Πηγές: Loewenstein 1994, Psychological Bulletin 116(1), 75–98 (βιβλιογραφική αναφορά μέσω δευτερογενών πηγών που ελέγχθηκαν)· σύνοψη σε https://github.com/ericmjl/skills/blob/HEAD/skills/video-script-writing/references/research-digest.md και https://chengxueer.com/blog/what-ai-does-to-curiosity/ . Σημείωση: η προβλεπόμενη inverted-U σχέση με prior knowledge έχει μικτή υποστήριξη· κράτα την αρχή «gap ορατό και γεφυρώσιμο», όχι ακριβή καμπύλη.

### 5.2 Zeigarnik vs Ovsiankina — η διόρθωση που πρέπει να ξέρει το v7

Η δημοφιλής εκδοχή: «θυμόμαστε ημιτελείς εργασίες καλύτερα, άρα open loops κολλάνε στο μυαλό» (Zeigarnik 1927, διακοπτόμενες εργασίες ανακαλούνταν ~διπλάσια). Η μετα-ανάλυση Ghibellini & Meier (University of Bern), Humanities and Social Sciences Communications 2025, DOI 10.1057/s41599-025-05000-w, συγκέντρωσε 59 δημοσιεύσεις (38 Zeigarnik, 20 Ovsiankina, 1 και τα δύο) και βρήκε:
- **Zeigarnik memory advantage: ratio interrupted/completed recall = 0.99** (1.00 = καμία διαφορά), με ή χωρίς τα αρχικά δεδομένα 1927· effect size dz=0.15 όπου υπολογιζόταν. Συμπέρασμα συγγραφέων: «no memory advantage for unfinished tasks», η επίδραση «lacks universal validity».
- **Ovsiankina resumption: ~67.00%** επανέναρξη διακοπτόμενης εργασίας (66.79% χωρίς την αρχική μελέτη 1928), πάνω από 50% baseline. Αυτό αντέχει ως γενική τάση.
Πηγές: http://www.kog.psy.unibe.ch/unibe/portal/fak_humanwis/philhum_institute/inst_psych/psy_kog/content/e48297/e48316/e702309/e702310/pane702323/e756838/files1719838/s41599-025-05000-w_ger.pdf και σύνοψη https://vibeagentmaking.com/blog/the-effect-that-replicated-was-the-other-one/

**Εφαρμογή:** Μην δικαιολογείς open loops με «θα το θυμάται επειδή είναι ανοιχτό». Δικαιολόγησέ τα με: (α) ορατό information gap που θέλει να κλείσει τώρα (Loewenstein), (β) τάση ολοκλήρωσης αυτού που ξεκίνησε (Ovsiankina), (γ) πρόβλεψη που περιμένει επαλήθευση. Και κλείνε τα loops μέσα στο βίντεο· η μνήμη δεν θα κάνει τη δουλειά για σένα.

### 5.3 Dopamine και prediction error — τι είναι πραγματικό, τι είναι αναλογία

- **Πραγματικό:** Schultz, Dayan & Montague (Science, 1997) έδειξαν ότι dopamine neurons κωδικοποιούν reward prediction error: burst σε απρόσμενη ανταμοιβή, μετακίνηση σήματος στο predictive cue μετά από μάθηση, dip όταν αναμενόμενη ανταμοιβή παραλείπεται. Πληροφορία καθαυτή μπορεί να λειτουργεί ως ανταμοιβή σε πειράματα (Marvin & Shohamy 2016, information prediction errors ενισχύουν μάθηση: https://www.apa.org/pubs/journals/features/xge-xge0000140.pdf ).
- **Αναλογία:** «Stakes ανάβουν ντοπαμίνη, head fake δίνει το μεγαλύτερο spike, re-hook ξαναγεμίζει» σε θεατή Reels. Κανείς δεν μέτρησε ντοπαμίνη θεατών Kallaway. Η κατεύθυνση (πρόβλεψη/αβεβαιότητα/παραβίαση προσδοκίας τραβούν προσοχή) είναι συμβατή με την επιστήμη· τα μεγέθη και η βεβαιότητα δεν είναι.
- **Πρακτικό συμπέρασμα:** Σχεδίασε για πρόβλεψη και επαλήθευση, όχι για «ντοπαμίνη». Αν ο θεατής δεν προβλέπει τίποτα, δεν υπάρχει error· αν προβλέπει και επιβεβαιώνεται πάντα, δεν υπάρχει μάθηση· αν προβλέπει και διαψεύδεται χωρίς λογική, υπάρχει εκνευρισμός.

### 5.4 Comprehension / multimedia learning — Mayer

Βλ. §2.2. Οι αρχές coherence, signaling, spatial/temporal contiguity, segmenting, pre-training είναι το επιστημονικό υπόβαθρο που κάνει το visual alignment κάτι περισσότερο από γούστο. Σημείωση ορίων: η έρευνα Mayer είναι κυρίως εκπαιδευτικά multimedia με τεστ μεταφοράς μάθησης, όχι retention σε feed. Μεταφορά σε short-form είναι εύλογη αλλά όχι άμεση απόδειξη views. Γι' αυτό το paraphrase test (§2.5) είναι απαραίτητο: μετράς το δικό σου comprehension αντί να δανείζεσαι effect sizes.

### 5.5 Retention benchmarks — με προειδοποίηση

Βρέθηκαν αντικρουόμενα aggregator νούμερα, π.χ.:
- Μία ανάλυση 213 Shorts (ίδια κανάλια, 30+ views) βρήκε median average percentage viewed 42.6%, μισό κοινό χαμένο γύρω στα 9.9s, πτώση κυρίως 5–10s: https://www.asendify.co/blog/youtube-retention-benchmarks-2026/
- Άλλα blogs ισχυρίζονται «>80% στα 3s, >60% midpoint, >70% AVD» ως κατώφλια διανομής, χωρίς πρωτογενή δεδομένα: https://www.socialtub.co/viewer-retention-in-youtube-shorts-explained
- GitHub σύνοψη προτείνει target APV ~50%+ για 30–60s, ~40–45%+ για 60s+: https://github.com/vyralcontent/content-skills/blob/HEAD/skills/viral-youtube-shorts/references/shorts-retention.md

**Αυτά δεν συμφωνούν μεταξύ τους και δεν αποτελούν επίσημα platform thresholds.** Για v7 gate χρησιμοποίησε σχετικό, όχι απόλυτο: σύγκριση με median των προηγούμενων Storyloom shorts παρόμοιας διάρκειας, και διάγνωση σχήματος καμπύλης (cliff 0–3s = hook/alignment πρόβλημα· slow bleed μέσης = loop cadence πρόβλημα· cliff σε συγκεκριμένο δευτερόλεπτο = εκείνο το πλάνο/πρόταση). Απόλυτο νούμερο από blog δεν πρέπει να σκοτώσει ή να εγκρίνει βίντεο.


---

## 6. Ενοποιημένο QC gate v7 (μία σελίδα για παραγωγή)

Πριν render, όλα πρέπει να είναι «ναι» ή γραμμένη εξαίρεση με λόγο:

**Comprehension (Reel 1)**
- [ ] Alignment coverage ≥90% content words· lag −200/+300ms· contradictions = 0
- [ ] Broad context ≤15% διάρκειας· στενή απόδειξη έως 40%
- [ ] Νέοι όροι ≤3, ορισμένοι οπτικά ≤3s από αναφορά
- [ ] Μέση πρόταση ≤14 λέξεις, max 22
- [ ] Paraphrase test ≥4/5 σε τι/πώς/τι-ΔΕΝ-κάνει

**Loop (Reel 2)**
- [ ] Stakes 3/3 ≤7s, αληθινά, χωρίς εφευρεμένο χαρακτήρα/deadline
- [ ] Big Question ≤7s, προβλέψιμη (≥4/5 μαντεψιά)
- [ ] ≤2 ταυτόχρονα loops· μικρό κλείσιμο κάθε 10–20s· master κλείνει τελευταίο 20%
- [ ] Κάθε head fake: prediction/delivered/clue γραμμένα, clue ≥5s πριν, 0 χωρίς clue, 0 ψευδής δήλωση ως setup
- [ ] Re-hook ≤2s μετά κάθε κλείσιμο· τέλος κλειστό, όχι cliffhanger
- [ ] Promise-payoff 100% με timestamp απόδειξης και πηγή για κάθε γεγονός

**Αλήθεια**
- [ ] Κάθε γεγονός έχει πηγή στο σενάριο/περιγραφή· εργαστηριακό αποτέλεσμα δεν παρουσιάζεται ως οικιακό προϊόν
- [ ] Visual δεν υπονοεί περισσότερα από το γεγονός (φωτογραφία vs εκτίμηση, τοίχος vs ίδιος χώρος)

---

## 7. Παράδειγμα αλυσίδας: Wi-Fi sensing (μόνο επαληθευμένα γεγονότα)

### 7.1 Βάση γεγονότων με πηγές — τι μπορείς να πεις και τι όχι

**CSI — Channel State Information.** Κάθε Wi-Fi λήψη εκτιμά πώς το κανάλι αλλοίωσε το σήμα ανά subcarrier: amplitude και phase, συμπεριλαμβανομένων ανακλάσεων από τοίχους, έπιπλα και ανθρώπους. Όταν άνθρωπος κινείται, αυτές οι μετρήσεις αλλάζουν με μαθημένο, αναγνωρίσιμο τρόπο. Το μοντέλο δεν «βλέπει φωτογραφία»· αντιστρέφει στατιστικά την αλλαγή σε εκτίμηση θέσης/πόζας/αναπνοής. Πηγές σύνοψης με πρωτογενείς αναφορές: https://maxintel.org/wifi-sensing-through-walls-2026.html και https://packet.guru/blog/wifi-tracking

**MIT RF-Pose (2018) — μέσα από τοίχο, αλλά ΟΧΙ router.** Zhao, Li, Alsheikh, Tian, Zhao, Torralba & Katabi, MIT CSAIL, CVPR 2018: wireless signals σε συχνότητες Wi-Fi διαπερνούν τοίχους και ανακλώνται στο σώμα· deep network εκτιμά 2D πόζα/σκελετό. Εκπαίδευση με cross-modal supervision: κάμερα δίνει πόζες ως δάσκαλος, δίκτυο μαθαίνει από radio μόνο· μετά εκτιμά χωρίς κάμερα, ακόμη και πίσω από τοίχο χωρίς να έχει εκπαιδευτεί εκεί. **Κρίσιμο:** το σύστημα μετέδιδε low-power σήμα 1000 φορές ασθενέστερο από Wi-Fi με custom FMCW radio/antenna arrays, όχι οικιακό router. Απόδοση: AP 62.4 σε ορατές σκηνές έναντι 68.8 του vision teacher, 58.1 through-wall· ταυτοποίηση 83% ανάμεσα σε 100 άτομα από σκελετό· εμβέλεια ~40 feet· όριο: σώμα αδιαφανές σε αυτές τις συχνότητες, άνθρωπος κρύβει άνθρωπο. Πηγές: https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls και paper https://dspace.mit.edu/entities/publication/1417c36b-a409-49d8-826a-c24a68b56927

**Carnegie Mellon DensePose From WiFi (2022/2023) — πραγματικό Wi-Fi, ίδιος χώρος.** Geng, Huang & De la Torre, Carnegie Mellon Robotics Institute, arXiv:2301.00250, submitted 31 Dec 2022: deep network αντιστοιχίζει phase και amplitude Wi-Fi σημάτων σε UV coordinates μέσα σε 24 περιοχές ανθρώπινου σώματος· εκτιμά dense pose πολλαπλών ατόμων με μόνο Wi-Fi είσοδο, «comparable performance to image-based approaches» κατά τους συγγραφείς στο συγκεκριμένο protocol. **Κρίσιμα όρια:** preprint arXiv (δεν επαληθεύτηκε peer-reviewed δημοσίευση σε journal/conference από τις πηγές που ελέγχθηκαν)· setup με 3 transmit / 3 receive antennas, 30 subcarriers, εργαστηριακοί χώροι· **δεν δοκιμάστηκε μέσα από τοίχο**· απόδοση πέφτει σε άγνωστο layout/χώρο που δεν εκπαιδεύτηκε. Πηγή: https://arxiv.org/abs/2301.00250?context=cs

**IEEE 802.11bf-2025 — standard, όχι προϊόν σκελετού.** IEEE Std 802.11bf-2025, Amendment 4: Enhancements for Wireless LAN Sensing, approved 28 May 2025, **published 26 September 2025**. Τροποποιεί MAC και PHY service interfaces (HE/Wi-Fi 6, EHT/Wi-Fi 7, DMG/EDMG) για WLAN sensing σε license-exempt bands 1–7.125 GHz και πάνω από 45 GHz: συσκευές δηλώνουν sensing capabilities, στήνουν μετρήσεις, ανταλλάσσουν feedback. **Δεν** ορίζει AI μοντέλο πόζας, **δεν** σημαίνει ότι υπάρχοντες routers υποστηρίζουν το standard ή βλέπουν σκελετούς· οι IEEE σελίδες που ελέγχθηκαν δεν δίνουν λίστα υποστηριζόμενων routers. Πηγή: https://ieeexplore.ieee.org/document/11184214

**Τι ΔΕΝ μπορείς να πεις τίμια:**
- «Το router σου ήδη σε βλέπει σαν κάμερα μέσα από τοίχο.» Ψευδές ως γενίκευση: κίνηση/παρουσία σε ορισμένα προϊόντα ≠ σκελετός· εργαστηριακή πόζα ≠ οικιακή λειτουργία.
- «Το MIT το έκανε με απλό Wi-Fi router.» Λάθος hardware.
- «Το Carnegie Mellon είδε μέσα από τοίχο με δύο routers $30.» Ο ίδιος χώρος ήταν· το through-wall κομμάτι είναι MIT custom radio. Η σύγχυση των δύο είναι η πιο κοινή παραπληροφόρηση στο θέμα.
- «Το 802.11bf σημαίνει ότι από το 2025 όλα τα Wi-Fi κάνουν sensing πόζας.» Το standard τυποποιεί μετρήσεις/συνεδρίες· υιοθέτηση προϊόντων ξεχωριστό, μη επαληθευμένο εδώ.

### 7.2 Αλυσίδα 75 δευτερολέπτων (beat-by-beat, με labels)

Θέμα: «Router χωρίς κάμερα βλέπει κίνηση/σκελετό;» Απάντηση που πληρώνεται: «Όχι σαν κάμερα· ναι ως εκτίμηση από ανακλάσεις, σε εργαστήριο, με όρια — και τώρα υπάρχει standard για τις μετρήσεις.»

| Χρόνος | Αφήγηση (προτεινόμενη, αγγλικά για Storyloom) | Visual alignment (τι φαίνεται εκείνη τη λέξη) | Loop λειτουργία |
|---|---|---|---|
| 0–2s | «No camera. Still a skeleton.» | Μαύρο δωμάτιο, router, σκελετός-γραμμές κινείται πίσω από τοίχο· εικονίδιο κάμερας με Χ στη λέξη «camera», σκελετός στη λέξη «skeleton» | Stakes εικόνα + stimulation |
| 2–7s | «Your router already talks through walls. So what does it hear back?» | Broad: σπίτι τομή, κύματα από router διαπερνούν τοίχο, ανακλώνται σε άνθρωπο· ερώτηση κειμένου σύντομη | Hawk Eye broad + Big Question: προβλέψιμη («ήχο; εικόνα; τίποτα;») |
| 7–15s | «Every Wi-Fi signal arrives bent — weaker here, delayed there. That fingerprint is called CSI.» | Κύμα μπαίνει, βγαίνει αλλοιωμένο· δύο μετρητές amplitude/phase ανάβουν στις λέξεις· label «CSI» δίπλα στο κύμα, όχι σε γωνία | Theory βήμα 1· όρος ορισμένος ≤3s· μικρό κλείσιμο: «άρα υπάρχει αποτύπωμα» |
| 15–25s | «Move, and the fingerprint moves. A trained model can read that change as a body.» | Άνθρωπος σηκώνει χέρι· CSI γραμμές αλλάζουν συγχρονισμένα· σκελετός-εκτίμηση ακολουθεί με ελαφριά αβεβαιότητα/θολούρα στις αρθρώσεις | Local loop: πρόβλεψη «άρα βλέπει σαν κάμερα;» φυτεύεται· clue: «trained model», «estimate» οπτικά θολό |
| 25–40s | «In 2018, MIT estimated poses through a wall. But not with your router — with a custom radio, a thousand times weaker than Wi-Fi.» | «2018» + «MIT» labels· τοίχος· σκελετός πίσω· μετά router σβήνει/αντικαθίσταται από εργαστηριακή κεραία στη φράση «not with your router»· «1000× weaker» αριθμός ορατός | **Head fake αιτίας/hardware:** πρόβλεψη «router το έκανε» → παραδοθέν «custom radio»· clue νωρίτερα: «trained model/estimate», όχι προϊόν |
| 40–55s | «Carnegie Mellon did use real Wi-Fi — mapping signals to 24 body regions. Same room. No wall test.» | Δύο routers ίδιο δωμάτιο· σώμα χωρίζεται σε 24 χρωματιστές περιοχές, αριθμός «24» μετράει· τοίχος εμφανίζεται με Χ στη φράση «No wall test» | **Head fake κλίμακας/ορίου:** «πραγματικό Wi-Fi» επιβεβαιώνει μερικώς, όριο ανατρέπει την υπερβολή· re-hook: «άρα σπίτι μου ασφαλές;» |
| 55–70s | «In September 2025, sensing became an IEEE standard — 802.11bf. It standardizes the measurements, not a skeleton camera in your home.» | Ημερολόγιο «Sep 2025»· έγγραφο standard· μετρήσεις/συνεδρία συσκευών· σκελετός-κάμερα με Χ στο «not a skeleton camera» | Re-hook πληρωμένο με συνέπεια: τυποποίηση ≠ προϊόν· stakes επιστρέφουν (ιδιωτικότητα/υγεία) |
| 70–75s | «So the question isn't if radio can sense us. It's who gets to read the fingerprint.» | Επιστροφή στο σπίτι τομή, CSI αποτύπωμα παλμικό, ερώτηση μένει | Master payoff απαντημένο· τελευταίο re-hook σκέψης, όχι cliffhanger γεγονότος |

**Έλεγχος αλυσίδας έναντι gates:** Stakes 3/3; θεατής/σπίτι, κίνδυνος ιδιωτικότητας, επείγον «ήδη τυποποιήθηκε 2025». Big Question ≤7s προβλέψιμη. Loops: master «τι ακούει πίσω;» + local «router ή εργαστήριο;» = 2 max. Head fakes 2, αμφότερα με clue («trained/estimate», θολές αρθρώσεις) και κανένα ψευδές setup: ποτέ δεν δηλώθηκε ότι οικιακό router βλέπει σκελετό· αφέθηκε ο θεατής να το υποθέσει από αληθινή εικόνα εκτίμησης, και διορθώθηκε ρητά. Alignment: κάθε αριθμός (2018, 1000×, 24, Sep 2025, 802.11bf) έχει ορατό αριθμό/label τη στιγμή εκφοράς. Paraphrase στόχος: θεατής λέει τι (εκτίμηση κίνησης/πόζας από ανακλάσεις), πώς (CSI amplitude/phase + trained model), τι όχι (όχι φωτογραφία, όχι αποδεδειγμένα οικιακό router μέσα από τοίχο, όχι standard=προϊόν).

**Παραλλαγή τίτλου/hook τίμια:** «Wi-Fi Can Estimate a Skeleton — With Limits» αντί «Your Router Is Watching You Through Walls». Το δεύτερο υπόσχεται γεγονός που το βίντεο θα διαψεύσει· αυτό είναι bait-and-switch, ακόμη κι αν «δουλεύει» σε clicks.

---

## 8. Πηγές (URLs, ελεγχθέντα 2026-12-20)

### Πρωτογενείς / επίσημες
- Reel 1 Kallaway: https://www.instagram.com/p/DgKyckoxQfg/
- Reel 2 many.talks.biz: https://www.instagram.com/p/Dgh0T2_KxNa/
- Kallaway transcript Comprehension Maxing / Hawk Eye: https://pickscribe.com/v/96HQjrqA_s4
- Kallaway Dopamine Addiction Loop YouTube: https://youtu.be/KyC8r-zitVE
- Δημόσιο story-loop-writer skill: https://github.com/doulav/test_app_6/blob/HEAD/.claude/skills/story-loop-writer/SKILL.md
- MIT CSAIL RF-Pose: https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls
- MIT RF-Pose paper record: https://dspace.mit.edu/entities/publication/1417c36b-a409-49d8-826a-c24a68b56927
- Carnegie Mellon DensePose From WiFi arXiv: https://arxiv.org/abs/2301.00250?context=cs
- IEEE 802.11bf-2025: https://ieeexplore.ieee.org/document/11184214
- Ghibellini & Meier 2025 meta-analysis PDF: http://www.kog.psy.unibe.ch/unibe/portal/fak_humanwis/philhum_institute/inst_psych/psy_kog/content/e48297/e48316/e702309/e702310/pane702323/e756838/files1719838/s41599-025-05000-w_ger.pdf
- Marvin & Shohamy 2016 curiosity/information prediction error: https://www.apa.org/pubs/journals/features/xge-xge0000140.pdf
- Mayer & Fiore 2014 principles record: https://psycnet.apa.org/record/2015-00153-012

### Δευτερογενείς / αναλύσεις / σύνοψη (χρησιμοποιήθηκαν ως χάρτης, όχι ως απόδειξη)
- BuildOS Dopamine Ladder ανάλυση: https://build-os.com/blogs/source-analyses/kallaway-storytelling-genius-dopamine-ladders
- BuildOS Master Storyteller ανάλυση: https://build-os.com/blogs/source-analyses/kallaway-master-storyteller
- BuildOS 7 Storytelling Mistakes ανάλυση: https://build-os.com/blogs/source-analyses/kallaway-7-storytelling-mistakes
- Shortform-content skill (Kallaway Lego Bricks): https://github.com/arielshad/claude-plugins/blob/HEAD/plugins/powertools/skills/shortform-content/SKILL.md
- Explainer-reel skill καταχώριση: https://claudeatlas.com/skills/2boysfromtown/explainer-reel-maker-word-synced-motion-graphics/
- VidAspect σύνοψη Neuroscience of Addictive Storytelling: https://vidaspect.com/v/the-neuroscience-of-addictive-storytelling-and-how-to-master-it-ce4c6a
- YouTube Collector σύνοψη ίδιου βίντεο: https://youtubecollector.com/v/the-neuroscience-of-addictive-storytelling-and-how-to-master-it-KyC8r-zitVE
- Zeigarnik/Ovsiankina σύνοψη: https://vibeagentmaking.com/blog/the-effect-that-replicated-was-the-other-one/
- Video-script research digest: https://github.com/ericmjl/skills/blob/HEAD/skills/video-script-writing/references/research-digest.md
- Mayer principles σύνοψη NUS: https://medicine.nus.edu.sg/medixperience/scholarly-article/mayers-12-principles-of-multimedia-instruction
- Wi-Fi sensing σύνοψη με πρωτογενείς παραπομπές: https://maxintel.org/wifi-sensing-through-walls-2026.html
- Wi-Fi tracking/CSI σύνοψη: https://packet.guru/blog/wifi-tracking
- Retention benchmarks (αδύναμη/συγκρουόμενη τεκμηρίωση): https://www.asendify.co/blog/youtube-retention-benchmarks-2026/ · https://www.socialtub.co/viewer-retention-in-youtube-shorts-explained · https://github.com/vyralcontent/content-skills/blob/HEAD/skills/viral-youtube-shorts/references/shorts-retention.md

### Βιβλιογραφικές αναφορές χωρίς άμεσο URL ελέγχου πλήρους κειμένου
- Loewenstein, G. (1994). The psychology of curiosity: A review and reinterpretation. Psychological Bulletin, 116(1), 75–98.
- Schultz, W., Dayan, P., & Montague, P. R. (1997). A neural substrate of prediction and reward. Science, 275, 1593–1599.
- Zeigarnik, B. (1927) και Ovsiankina, M. (1928), μέσω μετα-ανάλυσης Ghibellini & Meier 2025.
- Zhao et al. (2018). Through-Wall Human Pose Estimation Using Radio Signals. CVPR 2018, MIT CSAIL.
- Geng, Huang & De la Torre (2022). DensePose From WiFi. arXiv:2301.00250, Carnegie Mellon.

---

## 9. Τελική κρίση για Storyloom v7

1. **Υιοθέτησε και τα δύο, με ιεραρχία:** Comprehension Maxxing είναι το φρένο αλήθειας· Dopamine Loop είναι ο κινητήρας πρόβλεψης. Κινητήρας χωρίς φρένο = clickbait. Φρένο χωρίς κινητήρα = σωστή διάλεξη που κανείς δεν τελειώνει.
2. **Μην αντιγράψεις τη γλώσσα «addictive/scientifically impossible»** σε σενάριο, τίτλο ή περιγραφή. Είναι μη επαληθευμένος ισχυρισμός και υπονομεύει documentary αξιοπιστία.
3. **Μην παρουσιάσεις το many.talks.biz ως πηγή framework** σε credits/έρευνα· πηγή είναι Kallaway, με δημόσιο story-loop skill ως υλοποίηση αναφοράς. Το DM plugin παραμένει μη επαληθευμένο.
4. **Το Wi-Fi παράδειγμα είναι ιδανικό τεστ v7** επειδή το τίμιο head fake είναι ενσωματωμένο στα γεγονότα: MIT μέσα από τοίχο αλλά όχι router· CMU πραγματικό Wi-Fi αλλά όχι τοίχος· standard πραγματικό αλλά όχι προϊόν. Αν το σενάριο χρειαστεί να κρύψει κάποιο από αυτά για να «δουλέψει», το σενάριο είναι λάθος, όχι τα γεγονότα.
