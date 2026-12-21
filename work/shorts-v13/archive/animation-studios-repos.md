# Storyloom v12 — Ανθρώπινο animation άψογο: έρευνα στούντιο, repos, guides

Ημερομηνία έρευνας: 21/12/2026. Πεδίο: μόνο έρευνα. Καμία λήψη από hf.co, κανένα approval card, καμία αλλαγή κώδικα.

## 0. Η κρίση που πρέπει να λυθεί, μεταφρασμένη σε διάγνωση

Κρίση Θανάση: ο χαρακτήρας «κουνιέται περίεργα/αφύσικα, χωρίς real animation, άσκοπα χωρίς λογικό λόγο».

Αυτό δεν είναι ένα πρόβλημα, είναι τέσσερα, και λύνονται με διαφορετική σειρά:

1. **Άσκοπα / χωρίς λογικό λόγο** = δεν υπάρχει acting beat. Κάθε κίνηση πρέπει να έχει αιτία: σκέψη, στόχο, δύναμη, απώλεια ισορροπίας, επαφή. Αν δεν μπορείς να γράψεις σε μία πρόταση γιατί κινείται τώρα, η κίνηση διαγράφεται — δεν «διορθώνεται» με smoothing. Αυτός είναι και ο μόνιμος κανόνας Storyloom: κάθε κίνηση/cut/ήχος/εικόνα με πραγματική, ντετερμινιστική, εξηγήσιμη αιτία, ποτέ διακοσμητική τυχαία κίνηση.
2. **Περίεργα** = συνήθως twinning (αριστερά/δεξιά ίδια πόζα και ίδιο timing), όλα τα μέλη ξεκινούν/σταματούν στο ίδιο frame, μάτια-κεφάλι-ώμοι μαζί σαν κάμερα ασφαλείας, συμμετρική στάση χωρίς contrapposto.
3. **Αφύσικα** = βάρος λάθος: κέντρο μάζας (COM) εκτός βάσης στήριξης χωρίς λόγο, πόδια που γλιστρούν στη stance, pelvis χωρίς μεταφορά βάρους, timing που δεν δηλώνει μάζα, ευθείες τροχιές αντί για arcs, linear interpolation παντού.
4. **Χωρίς real animation** = procedural wiggle αντί για pose-to-pose acting ή καθαρισμένο mocap. Το sine σε κάθε άρθρωση δεν είναι animation· είναι θόρυβος με περίοδο. Real animation = key poses με πρόθεση + breakdowns που ορίζουν arc/overlap + spacing που δηλώνει βάρος, ή mocap με cleanup και animator polish από πάνω.

**Συμπέρασμα v12:** μην προσθέσεις περισσότερη κίνηση. Αφαίρεσε κάθε κίνηση χωρίς αιτία, βάλε πρώτα βάρος/επαφές/βλέμμα, μετά acting beats, μετά overlap/secondary. Η σειρά εργασίας των στούντιο είναι πάντα: πρόθεση → reference → blocking (key poses) → βάρος/επαφές → breakdowns/arcs → overlap/follow-through → secondary/life → polish. Ποτέ ανάποδα.

---

## 1. Τι κάνουν τα μεγάλα στούντιο — και τι αντιγράφουμε

### 1.1 Disney — τα 12 principles (Thomas & Johnston, *The Illusion of Life*, 1981)

Τα 12 principles γεννήθηκαν στο Disney τη δεκαετία του 1930 και καταγράφηκαν από τους Frank Thomas και Ollie Johnston το 1981· ισχύουν αυτούσια σε 3D. Πηγές: https://en.wikipedia.org/wiki/12_basic_principles_of_animation · https://www.lafilm.edu/blog/history-and-use-12-principles-of-animation/ · https://www.adobe.com/in/creativecloud/roc/blog/video/animation-principles.html

Για ρεαλιστικό άνθρωπο σε explainer (όχι cartoon), η ιεράρχηση αλλάζει: staging, timing/weight, anticipation, follow-through/overlap, arcs, secondary και appeal είναι κρίσιμα· squash & stretch και exaggeration μένουν **υποτονικά** (συμπίεση γονάτου στην προσγείωση, όχι λάστιχο).

### 1.2 Pixar — Lasseter: τα principles σε 3D, βάρος = timing, ο χαρακτήρας σκέφτεται

Ο John Lasseter (Pixar) έδειξε στο SIGGRAPH 1987 πώς τα παραδοσιακά principles εφαρμόζονται σε 3D computer animation, και στο SIGGRAPH '94 έδωσε τα πρακτικά «tricks»: weight & size, thinking character, moving holds, emotion, readability, ask why, references. Κεντρική θέση: δεν είναι το software που δίνει ζωή, είναι τα principles· και το βάρος ενός αντικειμένου το ορίζει κυρίως το **timing** της κίνησής του, όχι το rendering. Επίσης: δούλευε πάντα με δύο όψεις ταυτόχρονα (μπρος/πλάι), γιατί cycle που δείχνει σωστό από πλάι μπορεί να έχει χέρια μέσα στο σώμα και γόνατα ανάποδα από μπροστά. Πηγές: https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/lasseter_s94.htm · https://courses.cs.washington.edu/courses/cse458/23au/resources/lasseter.pdf · https://remy.parkland.edu/~dbock/Class/csc188/Lecture/CartoonPrinciples.html

Από Lasseter κρατάμε για v12 τρεις κανόνες-πύλες:
- **Ask why:** για κάθε beat γράφεται το γιατί πριν ανοίξει Blender.
- **Moving holds:** ποτέ παγωμένος χαρακτήρας· η «στάση» είναι αργή συνέχιση με αναπνοή/μικρομετατόπιση, όχι freeze.
- **Δύο όψεις πάντα** στον έλεγχο (front + side), αλλιώς το λάθος κρύβεται.

### 1.3 DreamWorks — acting πρώτα, reference πάντα, character bible

Animators της DreamWorks περιγράφουν την ίδια μέθοδο: η ουσία είναι η ειλικρινής acting επιλογή για τη στιγμή· overlaps/anticipations/arcs είναι «το κερασάκι», όχι το κέικ. Δουλεύουν με video reference (γυρίζουν τον εαυτό τους ή συνάδελφο, πολλές λήψεις, διαλέγουν), μετά blocking, μετά timing, μετά καθαρισμό καμπυλών από το σώμα προς τα πάνω στην ιεραρχία (body → spine → neck → head), τέλος arcs/spacings και λεπτομέρειες (δάχτυλα). Η συνέπεια χαρακτήρα κρατιέται με «Character Bible» (προσωπικότητα, πρόσωπα, βιβλιοθήκη πόζων) και leads που ελέγχουν το shot πριν/μετά. Πηγές: https://www.cgchannel.com/2011/11/qa-david-couchariere-animator-dreamworks/ · https://www.cgchannel.com/2010/12/qa-alexis-wanneroy-dreamworks-animation/ · https://blog.animschool.edu/2019/02/20/3d-animaton-interview-harrison-smith/ · https://www.animationmentor.com/blog/tutorial-choosing-dialogue-audio-for-acting-tests/

Για Storyloom αυτό μεταφράζεται σε: **μία σελίδα character bible ανά χαρακτήρα** (πώς στέκεται, πώς περπατά, τι κάνει με τα χέρια όταν σκέφτεται, πόσο γρήγορα γυρίζει το κεφάλι) + βιβλιοθήκη εγκεκριμένων key poses. Χωρίς αυτό, κάθε shot εφευρίσκει άλλον άνθρωπο.

### 1.4 Weta FX / ILM — performance capture ως αλήθεια ηθοποιού, animator polish από πάνω

Σε Weta/ILM το mocap δεν είναι τελικό προϊόν: είναι η «αλήθεια» της ερμηνείας που ο animator διατηρεί ενώ διορθώνει επαφές, βάρος, στάση και ό,τι δεν κατέγραψε το σύστημα. Η Weta στο *Avengers: Infinity War* έβαλε ενδιάμεσο «actor puppet» (ψηφιακό Josh Brolin) ανάμεσα στα facial mocap δεδομένα και τον Thanos, για να φαίνεται αμέσως πού αποκλίνει το αποτέλεσμα από την ερμηνεία. Το proof-of-concept τους ήταν σκόπιμα χωρίς καθόλου cleanup/keyframe από πάνω, για να αποδειχθεί ότι η λεπτή ερμηνεία περνάει· ο ηθοποιός έμαθε ότι μπορεί να παίζει **υποτονικά** — η υπερβολή στο capture απλώς μεγαλώνει. Γενικά: solving → retargeting → cleanup (κρυμμένοι markers, κενά, αστάθεια) → animation polish (επαφή, βάρος, στάση, έκφραση) με διατήρηση της acting επιλογής. Πηγές: https://vfxreactor.com/films/avengers-infinity-war-2018 · https://howtofilmschool.com/dictionary/performance-capture/ · https://www.cgw.com/publications/cgw/2009/volume-32-issue-12-dec-2009-/cg-in-another-world.aspx

Μάθημα v12: **mocap χωρίς polish = περίεργο· polish που καταστρέφει το timing του ηθοποιού = αφύσικο.** Και: reference/mocap υποτονικό, όχι θεατρικό — η κάμερα/explainer μεγεθύνει.

---

## 2. Πίνακας-πυρήνας: τεχνική → εφαρμογή Blender (procedural / mocap) → gate → A/B

Frames σε 24 fps (×1,25 για 30 fps). Τα νούμερα είναι αφετηρίες βαθμονόμησης από reference, **όχι απόδειξη φυσικότητας** — η φυσικότητα κρίνεται από το μάτι του Θανάση σε σύντομο δείγμα πριν από full render, όπως ακριβώς με τη φωνή.

| # | Τεχνική (στούντιο) | Εφαρμογή Blender — procedural | Εφαρμογή Blender — mocap | Gate (περνάει/κόβεται) | A/B απόδειξη |
|---|---|---|---|---|---|
| 1 | **Acting beat / ask why** (Pixar, DreamWorks) | Πριν από keys: cue sheet ανά φράση αφήγησης — πρόθεση σε 1 πρόταση, 1 key pose ανά φράση, 1–3 accents. Κίνηση χωρίς πρόταση = διαγραφή. | Διάλεξε clip που η πρόθεσή του ταιριάζει στο beat· αλλιώς μην το βάλεις «για ζωντάνια». | Κάθε beat έχει γραμμένη αιτία· κανένα beat χωρίς αιτία στο τελικό. | Ίδιο shot με/χωρίς το beat: αν χωρίς αυτό δεν χάνεται νόημα, το beat ήταν διακόσμηση. |
| 2 | **Staging / silhouette** (Disney) | Key pose διαβάζεται ως μαύρη σιλουέτα· μία ιδέα ανά πόζα· line of action C/S από κεφάλι ως πόδια· αρνητικός χώρος ανάμεσα σε χέρι-κορμό. | Έλεγξε σιλουέτα στα extremes του clip· αν δεν διαβάζεται, push πόζα σε additive layer, μην αλλάξεις timing. | Freeze σε οποιοδήποτε key: καταλαβαίνεις τι νιώθει/κάνει χωρίς πρόσωπο και χωρίς ήχο. | Silhouette render A (παλιό) vs B (νέο) δίπλα-δίπλα, ίδιο frame. |
| 3 | **Weight / COM / βάση στήριξης** (Pixar timing=βάρος, biomechanics) | COM πάνω από το πόδι στήριξης στη single support· pelvis μετατοπίζεται προς το πόδι που παίρνει βάρος· contrapposto: γοφοί κλίση αντίθετα από ώμους· συμπίεση pelvis 2–6 cm σε step-down/προσγείωση, settle 4–8 frames. | Μετά το retarget: έλεγξε pelvis height curve και lateral sway· διόρθωσε με additive layer, όχι ξαναγράφοντας το clip. | COM projection εντός support polygon σε στάση· εκτός μόνο αν υπάρχει ορατή αιτία (πτώση, ώθηση, τρέξιμο). | Top-view διάγραμμα COM vs πόδια A/B· και side view pelvis ύψος. |
| 4 | **Anticipation** (Disney) | Πριν από κύρια δράση: μικρή κίνηση αντίθετα 3–6 frames (reach), 4–8 frames (μεγάλη δράση), 1–2 μόνο για shock. Βλέμμα πάει πρώτο στον στόχο. | Αν το clip ξεκινά «απότομα», πρόσθεσε anticipation σε layer ή διάλεξε άλλο clip· μην τεντώσεις όλο το clip. | Κάθε μεγάλη δράση έχει ορατή προετοιμασία ή δηλωμένο λόγο απουσίας (έκπληξη). | Με/χωρίς anticipation, ίδιο timing δράσης: ποιο διαβάζεται πριν συμβεί. |
| 5 | **Follow-through & overlapping** (Disney) | Αλυσίδα με καθυστέρηση: hips → torso → shoulder → arm → wrist → fingers· μάτια → κεφάλι → ώμοι με stagger 2–4 frames· μαλλιά/ρούχο/χέρια συνεχίζουν 3–6 frames μετά το σταμάτημα, overshoot μικρό, settle. | Το mocap το έχει ήδη· το cleanup **δεν** πρέπει να το σβήσει με υπερβολικό smoothing (βλ. §5). | Τίποτα δεν ξεκινά/σταματά όλα μαζί· σε freeze στο τέλος δράσης, κάτι ακόμα κινείται. | Graph Editor: peaks αρθρώσεων μετατοπισμένα, όχι ευθυγραμμισμένα. |
| 6 | **Slow in/out + arcs** (Disney) | Bezier με auto-clamped handles· spacing πυκνό στα extremes, αραιό στη μέση· χέρια/κεφάλι σε καμπύλες τροχιές (Motion Paths έλεγχος)· ποτέ linear σε σώμα. | Key reduction μόνο μετά το cleanup και με έλεγχο ότι τα arcs έμειναν καθαρά. | Motion path χωρίς γωνίες/ευθείες-μηχανικές· καμία άρθρωση με σταθερή ταχύτητα από άκρη σε άκρη. | Motion paths overlay A/B στο ίδιο shot. |
| 7 | **Secondary action** (Disney) | Μικρή δράση που στηρίζει την κύρια: σφίξιμο γροθιάς, βλέμμα, αναπνοή, δάχτυλα. Ένα secondary ανά beat, όχι τρία. | Κράτα τα secondary του ηθοποιού· σβήσε ό,τι ανταγωνίζεται το beat. | Το secondary ενισχύει το νόημα· αν τραβάει το μάτι από το κύριο, κόβεται. | Με/χωρίς secondary σε mute: ποιο λέει καθαρότερα την ιστορία. |
| 8 | **Timing / spacing** (Disney/Pixar) | Βαρύ = αργό slow-in στην προσγείωση, βαθιά συμπίεση· ελαφρύ = γρήγορο, μικρό settle. Head turn ~8 frames· blink κλείσιμο 2, κλειστό 1, άνοιγμα 3· eye dart 1–2 frames. | Retime με time-warp προστατεύοντας contacts και gesture apexes· ποτέ απλό scale keys που μετακινεί επαφές. | Contacts σταθερά μετά από retime· κανένα «floaty» χωρίς αιτία βαρύτητας. | Ίδιο clip σε 2 timings, κρίση σε πραγματική ταχύτητα, όχι scrub. |
| 9 | **Appeal / asymmetry** (Disney) | Ποτέ mirrored πόζα: ένα χέρι ψηλότερα, κεφάλι κλίση ~4°, βάρος σε ένα πόδι, ώμοι ασύμμετροι. Twinning offset 2–4 frames μεταξύ πλευρών. | Αν το mocap είναι συμμετρικό (idle), σπάσε συμμετρία σε layer. | Freeze-frame: αριστερά ≠ δεξιά σε πόζα και timing. | Freeze A/B· έλεγχος twinning με νούμερα (διαφορά γωνιών/frames). |
| 10 | **Moving hold / idle ζωή** (Pixar) | Idle = στοίβα ανεξάρτητων κύκλων με ασύμμετρες περιόδους: αναπνοή 3–5 s (εισπνοή ~40%, εκπνοή ~60%, θώρακας/κλείδες +0,5–1,5 cm), postural sway μικρό, weight shift κάθε 3–8 s (pelvis lateral 2–5 cm, μετάβαση 18–36 frames), blink σε άλλο ρολόι από αναπνοή, δάχτυλα ποτέ πλήρως ίσια/κλειστά. | Idle mocap προτιμότερο από procedural· αν procedural, ποτέ ένας sine σε όλα. | Ποτέ παγωμένο >~1 s χωρίς drift/blink· ποτέ ορατή επανάληψη loop σε 10 s θέασης. | 10 s idle A (παλιό wiggle) vs B (στοίβα κύκλων), κρίση χωρίς ήχο. |
| 11 | **Βλέμμα οδηγεί** (acting) | Μάτια πρώτα (dart 1–2 frames), κεφάλι 3–5 frames μετά, ώμοι τελευταίοι· blink πάνω σε αλλαγή σκέψης/στροφή >~20°, όχι σε timer· κράτα πόζα/έκφραση 10–16 frames για να διαβαστεί. | Αν το mocap δεν έχει μάτια, πρόσθεσε eye layer χειροκίνητα πάνω στο beat. | Σε κάθε στροφή προσοχής: μάτια πριν από κεφάλι πριν από σώμα. | Frame-by-frame επαλήθευση σειράς σε 1 στροφή. |
| 12 | **Reference** (όλα τα στούντιο) | Γύρισε τον εαυτό σου/ηθοποιό, πολλές λήψεις, διάλεξε· μέτρησε frames σε contacts/apexes/blinks· reference = δεδομένα, όχι trace target· push πόζες 10–20% για καθαρότητα σε keyframed. | Ίδιο: το reference κρίνει αν το mocap clip ταιριάζει στο beat. | Υπάρχει reference αρχείο για κάθε νέο είδος δράσης πριν το blocking. | Reference vs blocking δίπλα-δίπλα, ίδια κάμερα. |

Πηγές πίνακα: principles https://animationreference.org/resources/12-principles-of-animation-reference · Lasseter https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/lasseter_s94.htm · DreamWorks μέθοδος https://www.cgchannel.com/2010/12/qa-alexis-wanneroy-dreamworks-animation/ · μάτια-οδηγός https://seemerce.com/en/learn/motion-video/motion-and-vfx/character-animation/ · idle στοίβα κύκλων και νούμερα https://skillmd.com/skills/axeldiaza2g/character-animation και https://geturna.com/en/guides/idle-animation-blender

**Προσοχή στις πηγές τύπου «skill»:** οι δύο τελευταίες είναι δευτερογενείς συνθέσεις, χρήσιμες για νούμερα-αφετηρίες, όχι αυθεντία στούντιο. Κάθε νούμερο από εκεί βαθμονομείται σε reference video πραγματικού ανθρώπου πριν γίνει σκληρό gate.


---

## 3. Βάρος και gait — η βιομηχανική που δεν συγχωρεί

Το περπάτημα είναι η πιο αυστηρή δοκιμασία: ο θεατής το ξέρει σωματικά. Κύκλος gait = από initial contact ενός ποδιού ως το επόμενο contact του ίδιου ποδιού. **Stance ~60%, swing ~40%, double support ~20% συνολικά** (δύο περίοδοι ~10%). Φάσεις stance: initial contact (0%), loading response (0–10%, απορρόφηση/weight acceptance), midstance (10–30%, single support), terminal stance (30–50%, heel rise), pre-swing (50–60%, unloading). Swing: initial (60–73%), mid (73–87%, ελάχιστο clearance), terminal (87–100%, προετοιμασία contact). Τρεις rockers (heel → ankle → forefoot) κυλούν το σώμα πάνω από το πόδι στήριξης. Το COM ανεβοκατεβαίνει **δύο φορές ανά stride** (χαμηλότερα στη double support, ψηλότερα στη midstance) και ταλαντώνεται πλάγια προς το πόδι στήριξης — σαν ανεστραμμένο εκκρεμές. Γόνατο: λυγίζει ~15° στη loading response για απορρόφηση, ισιώνει στη midstance, λυγίζει περισσότερο στην αρχή swing για clearance. Πηγές: https://orthoverse.org/simulators/gait-cycle/ · https://www.orthovellum.com/topics/gait-cycle-analysis · https://university2u.com/allied-health/prosthetics-orthotics/normal-gait-and-gait-measurement/ · https://physiotherapistindia.com/students/notes/biomechanics-and-kinesiology/normal-gait-cycle-study-guide/

### Εφαρμογή σε Blender procedural gait (αν επιλεγεί procedural αντί mocap)

1. **Blocking στις 4 χρυσές πόζες ανά βήμα:** contact, down (loading), passing (midstance), up (terminal stance) — και για τα δύο πόδια, offset μισό κύκλο. Constant interpolation στο blocking για να κριθεί timing/πόζα χωρίς «μαλακό» ψέμα.
2. **Pelvis πρώτα:** ύψος με δύο κορυφές/stride, lateral shift προς stance leg, rotation αντίθετη στους ώμους (counter-rotation), μικρή κλίση. Αν το pelvis είναι λάθος, κανένα πόδι δεν σώζει το περπάτημα.
3. **Πόδια σε IK, επαφές κλειδωμένες:** στη stance το πόδι ακίνητο στον κόσμο (μηδέν slide)· heel strike → foot flat → heel rise → toe-off με rockers, όχι επίπεδη σανίδα.
4. **Χέρια αντίθετα στα πόδια** (αριστερό χέρι μπροστά με δεξί πόδι), swing από ώμο με drag σε αγκώνα/καρπό/δάχτυλα, ασύμμετρο πλάτος.
5. **Κεφάλι σταθεροποιημένο** σε σχέση με ορίζοντα περισσότερο από τον κορμό· βλέμμα στον προορισμό, όχι στο πάτωμα (εκτός αν το beat το λέει).

### Gate gait (κόβει το shot αν αποτύχει)

- Foot slide στη stance: μετρήσιμο ~0 (στόχος < 5 mm μετατόπιση planted foot, βαθμονόμηση σε reference)· ορατό slide = αυτόματο fail, το βλέπει και μη-animator.
- Stance/swing αναλογία κοντά σε 60/40 σε κανονικό περπάτημα· double support υπάρχει (αν λείπει, είναι τρέξιμο ή λάθος).
- Pelvis ύψος: δύο κορυφές/stride, όχι μία (μία = χοροπηδητό), όχι μηδέν (μηδέν = ρομπότ σε ράγες).
- COM lateral προς stance leg σε κάθε βήμα· αν το σώμα μένει κεντραρισμένο ενώ περπατά, διαβάζεται ως μαριονέτα.
- Clearance swing ποδιού > 0 χωρίς υπερβολικό σήκωμα γονάτου (steppage = παθολογικό gait, εκτός αν είναι ο χαρακτήρας).

### A/B gait

Ίδιος χαρακτήρας, ίδια κάμερα/διάρκεια: A = τρέχον procedural, B = διορθωμένο κατά τα παραπάνω ή mocap clip καθαρισμένο. Κρίση σε πραγματική ταχύτητα + ένα αργό replay μόνο για επαφές. Ένα proof πρώτα (ένας χαρακτήρας, ένα περπάτημα), έγκριση Θανάση, μετά rollout — ποτέ και στα πέντε μαζί.

---

## 4. Blender Rigify IK/FK — σωστή χρήση ανά δουλειά

Το Rigify generated rig δίνει ανά άκρο: IK/FK slider (0=IK, 1=FK) με interactive blending, IK↔FK snapping, pole vector (rotational ή standard), IK stretch slider, FK limb isolation, IK following/parent switches. Πηγή: https://docs.blender.org/manual/en/3.0/addons/rigging/rigify/rig_features.html (manual· έλεγξε την έκδοση που αντιστοιχεί στο Blender του project πριν βασιστείς σε λεπτομέρεια UI).

| Δουλειά | Επιλογή | Γιατί |
|---|---|---|
| Πόδια σε στάση/περπάτημα, χέρι σε επιφάνεια/αντικείμενο | **IK**, stretch = 0 | Η επαφή κλειδώνει στον κόσμο· το σώμα κινείται γύρω της. Stretch > 0 σε ρεαλιστικό άνθρωπο = λάστιχο πόδι, απαγορεύεται εκτός cartoon beat. |
| Swing χεριού, χειρονομία, ρίψη, ελεύθερη κίνηση στον αέρα | **FK** | Τα arcs και το drag βγαίνουν φυσικά από περιστροφές αρθρώσεων· IK στον αέρα δίνει μηχανικές ευθείες. |
| Μετάβαση επαφή → ελεύθερο (πιάνει/αφήνει) | IK→FK **snapping** στο frame αλλαγής, key στο IK/FK slider | Χωρίς snap = pop πόζας. Το slider keyάρεται, αλλιώς η δράση παίζει λάθος αλλού. |
| Retarget mocap σε Rigify | Συνήθως **FK controls** (τα περισσότερα retarget εργαλεία χαρτογραφούν FK και keyάρουν το IK/FK switch), μετά FK→IK snap όπου χρειάζεται επαφή | Έτσι δουλεύει π.χ. το RetargetKit: auto-map, FK controls, switch keyαρισμένο, report τι άλλαξε. Πηγή: https://superhivemarket.com/products/retargetkit/docs |
| Pole vector | Standard pole με σταθερό στόχο για πόδια (γόνατο μπροστά)· rotational για χέρια όταν ο αγκώνας πρέπει να ακολουθεί κορμό | Pole που «κολυμπάει» = γόνατο/αγκώνας που περιστρέφεται περίεργα — κλασική αιτία «κουνιέται περίεργα». |

**Κανόνας:** κάθε άκρο δηλώνει σε κάθε beat αν είναι σε επαφή (IK) ή ελεύθερο (FK). Άκρο που δεν είναι ούτε σε επαφή ούτε σε ελεύθερη πρόθεση είναι η πηγή του αφύσικου.

### NLA layers — ο σωστός τρόπος για secondary/life

Το NLA editor δουλεύει με actions ως strips σε tracks-στρώματα· υψηλότερα tracks υπερισχύουν ή μπλέκονται (Replace/Add/Combine, Influence, Blend In/Out). Έτσι μπαίνουν αναπνοή, blink, eye layer, weight-shift και διορθώσεις mocap ως **additive layers** πάνω από τη βάση, χωρίς να καταστρέφεται η βάση και με δυνατότητα mute για A/B. Πηγές: https://docs.blender.org/manual/en/4.2/editors/nla/introduction.html · https://cgiacademyhub.com/blog/nla-editor-blender

Προτεινόμενη στοίβα Storyloom ανά shot:
1. `BASE` — blocking/mocap σώμα (Replace)
2. `WEIGHT` — διορθώσεις pelvis/COM/επαφών (Add/Combine)
3. `ACTING` — χειρονομίες/κεφάλι ανά beat (Replace σε επιλεγμένα κανάλια)
4. `EYES` — βλέμμα/blink (Add)
5. `LIFE` — αναπνοή/sway/finger drift (Add, χαμηλό Influence, ασύμμετρες περίοδοι)

Κάθε layer mute-άρεται για A/B: αν το shot δεν χειροτερεύει χωρίς ένα layer, το layer δεν έχει αιτία.

---

## 5. Mocap: retargeting και cleanup — η σειρά που δεν παραλείπεται

Pipeline στούντιο: capture → solve → cleanup → retarget → edit → layer → integrate. Για έτοιμα clips: import → έλεγχος → retarget → cleanup επαφών → animator polish → bake.

### 5.1 Import/retarget σε Blender

- BVH: `File > Import > Motion Capture (.bvh)`· FBX (Mixamo): import με automatic bone orientation. Όρισε `scene.render.fps` **πριν** το import mocap, αλλιώς το timing αλλάζει σιωπηλά.
- Retarget με world-space μεταφορά περιστροφής από rest pose (όχι απλή αντιγραφή Euler), αλλιώς bone rolls/άξονες δίνουν στριμμένα άκρα. Constraint-based (Copy Rotation + Bake Action με visual keying) ή dedicated add-on.
- Έλεγξε: κλίμακα (cm vs m), Y-up/Z-up, T-pose vs A-pose rest, root motion (hips travel) vs in-place — απόφαση **πριν** το cleanup, ανάλογα αν η κάμερα/σκηνή θέλει μετακίνηση στον χώρο ή cycle στη θέση.
- Πηγές: https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md (Apache-2.0 skill, Blender 5.x layered actions σημείωση) · https://techetips.com/how-to-animate-a-human-in-blender/ · https://converterflow.io/guides/mocap-for-blender

### 5.2 Cleanup — με αυτή τη σειρά, όχι ανάποδα

1. **Diagnose:** rotation flips, spikes, frozen frames, jitter, hyperextension, knee/elbow pops, floor penetration, foot slide. Πρώτα βρίσκεις, μετά φτιάχνεις.
2. **Repair κενά/spikes:** interpolation μόνο σε σύντομα κενά· ποτέ interpolation μέσα από επαφή (το πόδι θα διαπεράσει πάτωμα).
3. **Filter jitter:** zero-phase low-pass (Butterworth ~6–8 Hz είναι το σύνηθες mocap εύρος· υψηλότερα για χέρια/πόδια σε impacts). **Κίνδυνος:** υπερβολικό smoothing σβήνει anticipation, impacts και follow-through — το clip γίνεται «μαλακό και νεκρό». Φίλτρο μόνο όπου χρειάζεται, με όριο μέγιστης μετατόπισης.
4. **Επαφές/πόδια:** εντόπισε stance intervals (heel strike → heel lift), κλείδωσε planted foot σε IK (flatten X/Y, Z στο πάτωμα), άφησε 3–4 transition frames με ομαλά handles για να μην κάνει pop ο αστράγαλος. Αυτό λύνει foot slide και root drift μαζί.
5. **Root motion:** χώρισε οριζόντια μετακίνηση (root, Z=0) από pelvis bounce/lean, ώστε να μην διπλοεφαρμόζεται η μετακίνηση.
6. **Penetration:** χέρια/πόδια μέσα στο σώμα διορθώνονται σε additive layer με IK, στα χειρότερα frames, όχι ξαναγράφοντας όλο το clip.
7. **Retime/key reduction τελευταίο:** time-warp προστατεύοντας contacts/apexes· key reduction μόνο αφού καθαρίσει, με έλεγχο arcs.
8. **Animator polish:** push πόζες για staging, anticipation όπου λείπει, secondary, βλέμμα — διατηρώντας το timing του ηθοποιού.

Πηγές: https://hunyuanmotion.org/blog/fixing-foot-sliding-root-motion-ai-mocap · https://www.quickmagic.ai/Learning/getting-started/How-to-Get-Clean-Body-Tracking-Data-Anti-Penetration-and-Noise-Reduction-Tips · https://github.com/MondRubberduck/MoCleanUp (Blender add-on, στάδια diagnose/filter/drift/pin/body fixes/key reduction, Rigify + plain skeletons· έλεγξε άδεια/έκδοση στο repo πριν χρήση) · https://skillmd.com/skills/axeldiaza2g/character-animation (δευτερογενής σύνθεση pipeline/αριθμών)

### 5.3 Gate mocap (πριν μπει σε shot)

- [ ] Καμία επαφή με slide/penetration ορατή σε κανονική ταχύτητα
- [ ] Κανένα pop/flip σε άρθρωση σε frame-by-frame έλεγχο extremes
- [ ] Pelvis/COM λογικό (βλ. §3), root motion συμφωνημένο με σκηνή
- [ ] Timing ηθοποιού διατηρημένο (σύγκριση contacts πριν/μετά cleanup: ίδια frames ±1)
- [ ] Άδεια clip καταγεγραμμένη (πηγή, όροι, credit) — βλ. §6
- [ ] A/B: raw vs cleaned vs cleaned+polish, ίδιο shot· το polish πρέπει να κερδίζει σε staging χωρίς να χάνει σε φυσικότητα


---

## 6. Πηγές κίνησης free / commercial-safe — άδειες, με ειλικρίνεια

Κανόνας: «δωρεάν για κατέβασμα» ≠ «ασφαλές για εμπορική χρήση». Κάθε clip που μπαίνει σε Storyloom καταγράφεται με πηγή + άδεια + credit σε αρχείο αδειών του project. Καμία λήψη έγινε για αυτή την έρευνα.

### 6.1 Ασφαλείς για εμπορική χρήση (με όρους)

| Πηγή | Άδεια / όροι | Τι δίνει | Προσοχή |
|---|---|---|---|
| **CMU Graphics Lab Motion Capture Database** — https://mocap.cs.cmu.edu/ | Δωρεάν για έρευνα και **εμπορικά προϊόντα**· απαγορεύεται η **μεταπώληση των δεδομένων** καθαυτών, ακόμη και μετατρεμμένων· ζητείται acknowledgment (mocap.cs.cmu.edu, NSF EIA-0196217) | ~2.605 trials, BVH μετατροπές διαθέσιμες, 120 Hz αρχικά | Ποιότητα μεταβλητή· toe/hand joints θορυβώδη, δάχτυλα δεν καταγράφηκαν — αγνόησέ τα, βάλε δικά σου finger layer. Χρειάζεται cleanup (§5). |
| **100STYLE** (Mason, Starke, Komura) | **CC BY 4.0** — εμπορική χρήση με credit | 100 στυλ locomotion (walk/run/idle/transitions, styled: angry, old, rushed κ.λπ.) — ιδανικό για χαρακτήρες με προσωπικότητα στο περπάτημα | Credit υποχρεωτικό· ένας performer για όλα τα στυλ. Σύνοψη αδειών: https://github.com/studioigor/3d-animator-skill |
| **Mesh2Motion** | Art/rigs/animations **CC0**, code MIT | Ανθρώπινα clips, Mixamo bone names | Μέρος προέρχεται από CMU — κράτα CMU credit όπου ισχύει. Σύνοψη: https://github.com/studioigor/3d-animator-skill |
| **Quaternius Universal Animation Library** | Ιστορικά **CC0** για εκδόσεις που αποκτήθηκαν υπό CC0· **προσοχή:** αναφορές ότι η τρέχουσα σελίδα άλλαξε όρους (απαγόρευση αναδιανομής asset files) — επαλήθευσε τους **τρέχοντες** όρους στη σελίδα πριν κατέβασμα και κατέγραψε ημερομηνία/έκδοση όρων | Hand-keyed game moves, καθαρά loops | Μην βασιστείς σε παλιά CC0 δήλωση τρίτων για νέο κατέβασμα. Αναφορά αλλαγής: https://garage44.eu/jeroen/cartopolis/tree/LICENSE-THIRD-PARTY.md?rev=dc493c6d2ce7574ea796096411622ddd0ac3743f |
| **Adobe Mixamo** | Δωρεάν με Adobe ID, **royalty-free για προσωπικά/εμπορικά/non-profit**, incl. video games και movies· **απαγορεύεται** αναδιανομή raw character/animation files (asset packs/templates/stock)· **απαγορεύεται** χρήση για training ML· credit όχι υποχρεωτικό | Μεγάλη βιβλιοθήκη clips + auto-rigger, FBX | Κατέβασμα χειροκίνητα από τον Θανάση με δικό του λογαριασμό, ένα-ένα· ποτέ bulk scraping, ποτέ κωδικός σε agent. Πηγές: https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400 · https://starterloot.com/guides/is-mixamo-free-for-commercial-use/ (δευτερογενής σύνοψη Adobe πηγών, έλεγχος 11/12/2026 κατά τη σελίδα) |
| **Rokoko** (free packs + Vision/Create) | Free packs: χρήση και εμπορική, FBX Mixamo/UE/HumanIK skeletons· generated motion (text/video-to-motion) εμπορική χρήση κατά FAQ· library files όχι αναδιανομή/μεταπώληση ως αρχεία | Mocap packs, video-to-motion | Έλεγξε όρους ανά pack/σχέδιο πριν χρήση· λογαριασμός/φόρμες μπορεί να ζητηθούν. Πηγές: https://www.rokoko.com/resources/rokoko-mocap-free-magic-themed-animations · https://respawnstack.com/tools/rokoko (δευτερογενής σύνοψη όρων) |

### 6.2 ΜΗ ασφαλείς για εμπορικό Storyloom — μην χρησιμοποιηθούν

| Πηγή | Γιατί όχι |
|---|---|
| **AMASS / SMPL / SMPL-X** — https://amass.is.tue.mpg.de/license.html | Άδεια **μόνο μη-εμπορική** επιστημονική έρευνα/εκπαίδευση/καλλιτεχνικά projects· εμπορική χρήση και training για εμπορική χρήση ρητά απαγορευμένα· χρειάζεται ξεχωριστή εμπορική άδεια MPI. |
| **LAFAN1 (Ubisoft) / Bandai Namco datasets** | CC-BY-NC(-ND): μη-εμπορικά. Σύνοψη: https://github.com/studioigor/3d-animator-skill · https://raw.githubusercontent.com/TMHSDigital/Free-Game-Dev-Assets/main/docs/high-risk.md |
| **Human3.6M, SFU Mocap, BEDLAM/AGORA κ.λπ. ακαδημαϊκά** | Academic/research-only όροι. Ίδια σύνοψη κινδύνου παραπάνω. |
| **Τυχαία «free mocap dumps» / repacks** | Repack δεν δημιουργεί νέα άδεια· αν δεν διαβάζεται άδεια στην πηγή, αντιμετωπίζεται ως χωρίς άδεια. |

### 6.3 Repos/εργαλεία retargeting-cleanup (κώδικας, όχι δεδομένα)

| Repo/εργαλείο | Άδεια (κατά την έρευνα) | Χρήση v12 | Προσοχή |
|---|---|---|---|
| https://github.com/PabloTamarizCajas/Blender_Live_Animation_Retargeting | GPL-3.0 | Constraint-based retarget Mixamo/Rokoko/UE → Rigify, auto-map, JSON presets (mixamo_to_rigify), batch FBX, bake | Νέο repo (Δεκ 2026 κατά τα αποτελέσματα)· A/B proof πριν εμπιστοσύνη, μην αντικαθιστάς υπάρχον pipeline χωρίς απόδειξη. |
| https://github.com/MondRubberduck/MoCleanUp | Έλεγξε στο repo | Cleanup 6 σταδίων σε Rigify/plain skeletons, Blender 5.0+ | Πολύ νέο· δοκίμασε σε ένα clip, σύγκρινε contacts πριν/μετά. |
| https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md | Apache-2.0 (skill) | Οδηγός BVH/FBX import, retarget, cleanup σε Python, Blender 5.x layered actions | Οδηγός, όχι εγγύηση· επαλήθευσε API στην έκδοση Blender του project. |
| https://github.com/studioigor/3d-animator-skill | MIT | Licence-gated βιβλιοθήκη ανοιχτών mocap (CMU, 100STYLE, Mesh2Motion) με credits | Χρήσιμο ως πρότυπο καταγραφής αδειών· μην τρέξεις fetch χωρίς έγκριση/έλεγχο. |
| RetargetKit (Superhive) — https://superhivemarket.com/products/retargetkit/docs | Εμπορικό προϊόν | Retarget 11 οικογενειών rigs, Rigify FK + keyed IK/FK switch, restore | Πληρωμένο = μόνο με ρητή έγκριση Θανάση· free-first κανόνας. |

**Κανόνας αντικατάστασης εργαλείου (μόνιμος):** κανένα νέο repo/add-on δεν μπαίνει στο pipeline χωρίς A/B proof στο ίδιο clip/shot ότι είναι καλύτερο για αυτή τη δουλειά. Η έρευνα παραπάνω είναι υποψήφιοι, όχι αποφάσεις.

---

## 7. Body language για explainer χαρακτήρα (όχι ηθοποιός θεάτρου)

Ο Storyloom χαρακτήρας εξηγεί· το σώμα του πρέπει να **δείχνει τη σκέψη**, όχι να χορεύει.

- **Μία χειρονομία ανά ιδέα.** Χέρι δείχνει/κρατά/μετρά αυτό που λέει η αφήγηση εκείνη τη στιγμή· μετά επιστρέφει σε ηρεμία (moving hold). Συνεχές κούνημα χεριών = άσκοπο, κόβεται.
- **Ανοιχτή vs κλειστή στάση:** βεβαιότητα/παρουσίαση = ανοιχτός θώρακας, βάρος ισορροπημένο, βλέμμα στην κάμερα/αντικείμενο· αμφιβολία/πρόβλημα = βάρος σε ένα πόδι, χέρι σε πηγούνι/αυχένα, βλέμμα πλάγια, μικρή καμπούρα. Η αλλαγή στάσης **είναι** το beat — γίνεται μία φορά, καθαρά, με anticipation.
- **Απόσταση/προσανατολισμός:** γυρίζει προς αυτό που εξετάζει (μάτια → κεφάλι → ώμοι → βήμα αν χρειάζεται)· ποτέ δεν μιλάει σε αντικείμενο κοιτώντας αλλού χωρίς λόγο.
- **Χέρια ποτέ κρεμασμένα νεκρά, ποτέ mirrored:** ελαφρύ curl δαχτύλων, ασύμμετρες θέσεις, επαφή με σώμα/αντικείμενο όταν «σκέφτεται» (self-touch = σκέψη), ανοιχτές παλάμες σε παρουσίαση.
- **Κεφάλι:** tilt μικρό σε ερώτηση/ακρόαση, nod **πάνω σε accent λέξης** (όχι ρυθμικό), shake μόνο σε άρνηση με anticipation.
- **Αναπνοή συγχρονισμένη με φράση:** εισπνοή πριν από πρόταση, εκπνοή/καθίζηση στο τέλος· αυτό δένει φωνή και σώμα — κρίσιμο αφού η φωνή πλέον είναι φυσική (Kokoro Michael v11): σώμα που δεν αναπνέει με τη φράση θα προδώσει τη φωνή.
- **Staging με το αντικείμενο:** ο χαρακτήρας δεν κρύβει αυτό που εξηγεί· στέκεται πλάγια, δείχνει με το μακρινό χέρι, βλέμμα εναλλάσσεται αντικείμενο → κάμερα σε αλλαγή σκέψης.

Gate body language: σε mute, χωρίς υπότιτλους, καταλαβαίνεις αν παρουσιάζει, αμφιβάλλει, προειδοποιεί ή συμπεραίνει. Αν όχι, δεν είναι θέμα smoothing — είναι θέμα beat.

---

## 8. Πλήρες gate v12 — κανένα shot δεν περνάει χωρίς όλα

### 8.1 Gate πρόθεσης (πριν το render)
- [ ] Cue sheet: κάθε beat με πρόταση αιτίας, key pose, accent frame
- [ ] Reference υπάρχει για κάθε νέο είδος δράσης
- [ ] Character bible τηρήθηκε (στάση/περπάτημα/χειρονομίες συνεπείς με προηγούμενα shots)

### 8.2 Gate μηχανικής (μετρήσιμο)
- [ ] Foot slide stance ~0· καμία floor penetration· κανένα pop/flip
- [ ] COM εντός βάσης στήριξης ή δηλωμένη αιτία εκτός
- [ ] Gait 60/40 + double support + pelvis δύο κορυφές/stride (όπου περπατά)
- [ ] Μάτια → κεφάλι → ώμοι σειρά σε κάθε στροφή προσοχής
- [ ] Twinning: αριστερά/δεξιά διαφορά πόζας και timing ≥ 2 frames offset
- [ ] Τίποτα δεν ξεκινά/σταματά όλα μαζί· follow-through ορατό σε κάθε σταμάτημα
- [ ] Moving hold: κανένα freeze >~1 s· idle loop μη αναγνωρίσιμο σε 10 s
- [ ] Δύο όψεις ελεγμένες (front + side), όχι μόνο κάμερα shot

### 8.3 Gate ματιού (το αποφασιστικό)
- [ ] Silhouette test στα key frames
- [ ] Mute test: νόημα/συναίσθημα χωρίς ήχο
- [ ] Πραγματική ταχύτητα, όχι scrub, σε μέγεθος τηλεφώνου και full
- [ ] **Σύντομο δείγμα στον Θανάση πριν full render** — η φυσικότητα κρίνεται από το μάτι του, όχι από νούμερα QC. Νούμερα που περνούν με αφύσικο αποτέλεσμα = gate που μετράει λάθος πράγμα, διορθώνεται το gate.

### 8.4 A/B πρωτόκολλο (ένα proof, μετά rollout)
1. Ίδιο shot, ίδια κάμερα/φωτισμός/διάρκεια/φωνή· αλλάζει **μόνο** το animation.
2. A = τρέχον, B = νέο· παρουσίαση χωρίς ετικέτες «καλύτερο» πρώτα, κρίση, μετά αποκάλυψη τι άλλαξε.
3. Αν B κερδίσει: καταγράφεται τι ακριβώς άλλαξε (beat/layer/clip/αριθμοί) και γίνεται κανόνας character bible.
4. Αν B χάσει ή ισοπαλία: δεν γίνεται rollout· το παλιό καλό προστατεύεται, αλλάζει μόνο η συζητημένη περιοχή.
5. Rollout στα υπόλοιπα shots μόνο μετά από ρητή έγκριση του proof.

---

## 9. Απαγορευμένα (anti-patterns που δημιούργησαν την κρίση)

1. Sine wiggle σε αρθρώσεις «για ζωντάνια» χωρίς αιτία.
2. Όλα τα κανάλια keyαρισμένα στα ίδια frames (μηχανή, όχι άνθρωπος).
3. Mirrored πόζες/συμμετρικό idle/twinning.
4. Linear interpolation σε σώμα· ευθείες τροχιές χεριών/κεφαλιού.
5. Πόδια που γλιστρούν, pelvis χωρίς weight transfer, COM αγνοημένο.
6. Mocap raw χωρίς cleanup **ή** υπερβολικά smoothed χωρίς impacts/overlap.
7. Blink/αναπνοή σε σταθερό timer· nod ρυθμικό αντί σε accent.
8. Χειρονομίες που δεν δείχνουν τίποτα από όσα λέει η αφήγηση.
9. Νέο εργαλείο/clip πηγή χωρίς άδεια καταγεγραμμένη και χωρίς A/B proof.
10. Full render πριν κριθεί σύντομο δείγμα· rollout σε όλα πριν εγκριθεί το ένα.

---

## 10. Προτεινόμενη σειρά υλοποίησης v12 (για απόφαση, όχι εκτέλεση εδώ)

1. **Ένα shot-πείραμα:** διάλεξε το shot όπου ο χαρακτήρας φαίνεται περισσότερο· γράψε cue sheet beats από την αφήγηση· διέγραψε κάθε κίνηση χωρίς αιτία.
2. **Βάση σώματος:** mocap clip commercial-safe (CMU/100STYLE/Mixamo ανά δράση) καθαρισμένο κατά §5 **ή** pose-to-pose keyframed με reference — A/B τα δύο στο ίδιο beat, διάλεξε με μάτι, όχι με θεωρία.
3. **Layers:** WEIGHT → ACTING → EYES → LIFE κατά §4· κάθε layer mute-test.
4. **Gate §8 + δείγμα Θανάση.** Μόνο μετά: character bible ενημέρωση και rollout.

Ανοιχτά για απόφαση Θανάση/parent: ποιο shot είναι το proof, mocap vs keyframed βάση, και αν θα κατέβει ο ίδιος Mixamo clips με δικό του λογαριασμό. Καμία από αυτές τις αποφάσεις δεν πάρθηκε σε αυτή την έρευνα.

---

## Πηγές (όλες οι URL που χρησιμοποιήθηκαν)

Στούντιο/principles/acting:
- https://en.wikipedia.org/wiki/12_basic_principles_of_animation
- https://www.lafilm.edu/blog/history-and-use-12-principles-of-animation/
- https://www.adobe.com/in/creativecloud/roc/blog/video/animation-principles.html
- https://animationreference.org/resources/12-principles-of-animation-reference
- https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/lasseter_s94.htm
- https://courses.cs.washington.edu/courses/cse458/23au/resources/lasseter.pdf
- https://remy.parkland.edu/~dbock/Class/csc188/Lecture/CartoonPrinciples.html
- https://www.cgchannel.com/2011/11/qa-david-couchariere-animator-dreamworks/
- https://www.cgchannel.com/2010/12/qa-alexis-wanneroy-dreamworks-animation/
- https://blog.animschool.edu/2019/02/20/3d-animaton-interview-harrison-smith/
- https://www.animationmentor.com/blog/tutorial-choosing-dialogue-audio-for-acting-tests/
- https://vfxreactor.com/films/avengers-infinity-war-2018
- https://howtofilmschool.com/dictionary/performance-capture/
- https://www.cgw.com/publications/cgw/2009/volume-32-issue-12-dec-2009-/cg-in-another-world.aspx
- https://seemerce.com/en/learn/motion-video/motion-and-vfx/character-animation/
- https://geturna.com/en/guides/idle-animation-blender
- https://skillmd.com/skills/axeldiaza2g/character-animation (δευτερογενής σύνθεση)

Gait/βιομηχανική:
- https://orthoverse.org/simulators/gait-cycle/
- https://www.orthovellum.com/topics/gait-cycle-analysis
- https://university2u.com/allied-health/prosthetics-orthotics/normal-gait-and-gait-measurement/
- https://physiotherapistindia.com/students/notes/biomechanics-and-kinesiology/normal-gait-cycle-study-guide/

Blender/Rigify/NLA/retarget/cleanup:
- https://docs.blender.org/manual/en/3.0/addons/rigging/rigify/rig_features.html
- https://docs.blender.org/manual/en/4.2/editors/nla/introduction.html
- https://cgiacademyhub.com/blog/nla-editor-blender
- https://superhivemarket.com/products/retargetkit/docs
- https://techetips.com/how-to-animate-a-human-in-blender/
- https://converterflow.io/guides/mocap-for-blender
- https://hunyuanmotion.org/blog/fixing-foot-sliding-root-motion-ai-mocap
- https://www.quickmagic.ai/Learning/getting-started/How-to-Get-Clean-Body-Tracking-Data-Anti-Penetration-and-Noise-Reduction-Tips
- https://github.com/TerminalSkills/skills/blob/main/skills/blender-motion-capture/SKILL.md
- https://github.com/PabloTamarizCajas/Blender_Live_Animation_Retargeting
- https://github.com/MondRubberduck/MoCleanUp

Άδειες/πηγές κίνησης:
- https://mocap.cs.cmu.edu/
- https://amass.is.tue.mpg.de/license.html
- https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400
- https://starterloot.com/guides/is-mixamo-free-for-commercial-use/
- https://www.rokoko.com/resources/rokoko-mocap-free-magic-themed-animations
- https://respawnstack.com/tools/rokoko
- https://github.com/studioigor/3d-animator-skill
- https://raw.githubusercontent.com/TMHSDigital/Free-Game-Dev-Assets/main/docs/high-risk.md
- https://garage44.eu/jeroen/cartopolis/tree/LICENSE-THIRD-PARTY.md?rev=dc493c6d2ce7574ea796096411622ddd0ac3743f
