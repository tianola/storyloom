# Storyloom v7 — Παρεμφερείς τεχνικές: έρευνα, σύγκριση, αποφάσεις

Ημερομηνία: 2026-12-20. Μόνο έρευνα. Καμία αλλαγή κώδικα, καμία εκτέλεση ξένου κώδικα, καμία δημοσίευση.

## Πλαίσιο σύγκρισης (δεδομένο, δεν επανεξετάζεται εδώ)

Storyloom: dark realistic 3D explainer shorts, Wi-Fi sensing proof, 1080×1920, ~75s, αφήγηση ~180wpm, υπότιτλοι κάτω με word-highlight, motivated κινήσεις (κάθε κίνηση/cut/ήχος με deterministic αιτία), -14 LUFS, Blender Eevee lean. Ήδη μελετημένα: Fern, Keyframes (word-lock, transforming anchor), Kallaway Comprehension Maxxing, Dopamine Loop. Παρακάτω κάθε νέα τεχνική συγκρίνεται με αυτά: τι ήδη καλύπτεται, τι πραγματικά προσθέτει, τι συγκρούεται.

Κλίμακα απόδειξης που χρησιμοποιείται: **peer-reviewed / meta-analysis** > **δημόσιο πρωτογενές creator έγγραφο** > **creator claim / δευτερογενής σύνοψη** > **marketing/hype**. Όπου αριθμός προέρχεται από creator/marketing χωρίς μεθοδολογία, σημειώνεται ρητά **ανεπαλήθευτο**.

---

## Πίνακας σύγκρισης όλων

| # | Τεχνική | Πηγή (τύπος) | Τι προσθέτει πέρα από Fern/Keyframes/Kallaway/motivation | Απόφαση |
|---|---|---|---|---|
| 1 | Open loops / Zeigarnik–Ovsiankina | Meta-analysis 2025 (peer) | Διόρθωση μύθου: όχι μνήμη, αλλά τάση επιστροφής· όριο ταυτόχρονων loops | **ΥΙΟΘΕΤΗΣΗ περιορισμένη** |
| 2 | Curiosity gap (Loewenstein) | Psychological Bulletin 1994 (peer, θεωρία) | «Manageable gap»: ο θεατής πρέπει ήδη να ξέρει κάτι· Goldilocks ζώνη | **ΥΙΟΘΕΤΗΣΗ** |
| 3 | Pattern interrupt | Creator blogs (claim) | Τίποτα ως μετρονόμος· χρήσιμο μόνο ως motivated αλλαγή | **ΑΠΟΡΡΙΨΗ ως κανόνας / ΥΙΟΘΕΤΗΣΗ ως motivated** |
| 4 | Hook frameworks: 3s, contradiction, stakes-first | Creator + platform claims | Τριπλή ευθυγράμμιση visual/spoken/text στα 0–3s, stakes πριν μηχανισμό | **ΥΙΟΘΕΤΗΣΗ** |
| 5 | Retention editing: re-hooks, pacing, cut on action | Creator craft | Χρονοπρογραμματισμένα re-hooks κλιμακωμένα στα 75s, dead-air όριο | **ΥΙΟΘΕΤΗΣΗ κλιμακωμένη** |
| 6 | Show-don't-tell / visual storytelling | Craft pedagogy | Mute test ως gate | **ΗΔΗ ΚΑΛΥΠΤΕΤΑΙ + mute gate** |
| 7 | Dual coding (Paivio) | Peer θεωρία | Θεωρητική βάση του word-lock· όχι νέα τεχνική | **ΗΔΗ ΚΑΛΥΠΤΕΤΑΙ** |
| 8 | Cognitive load (Sweller) | Peer θεωρία | Προϋπολογισμός chunks/σκηνή, extraneous load audit | **ΥΙΟΘΕΤΗΣΗ ως gate** |
| 9 | Signaling + coherence/contiguity/redundancy (Mayer) | Peer, meta-analyses, d≈0.38–1.3 | Cueing του anchor, αφαίρεση extraneous, προειδοποίηση για captions | **ΥΙΟΘΕΤΗΣΗ (ισχυρότερη απόδειξη)** |
| 10 | MrBeast retention (leaked memo) | Δημόσιο leaked εσωτερικό έγγραφο 2024 | Re-engagement schedule, «μην σηματοδοτείς το τέλος», crazy progression | **ΥΙΟΘΕΤΗΣΗ κλιμακωμένη, όχι spectacle** |
| 11 | Kallaway άλλα: 3-step hook, Lego Bricks, absorption | Creator (δευτερογενείς συνόψεις) | Audit αποσύνθεσης, absorption rate, context→interjection→snapback | **ΥΙΟΘΕΤΗΣΗ audit / ΑΠΟΡΡΙΨΗ desire-horsemen** |
| 12 | 12 principles animation | Craft canon (Thomas & Johnston 1981, Lasseter 1987) | Staging/anticipation/timing ως checklist κίνησης | **ΥΙΟΘΕΤΗΣΗ υποσυνόλου** |
| 13 | Remotion / agent scene systems | Δημόσια docs/repos (pattern) | Declarative scene spec: frame = f(spec), Sequence/props, preview-first | **ΥΙΟΘΕΤΗΣΗ pattern / ΑΠΟΡΡΙΨΗ αντικατάστασης Blender** |
| 14 | Scenario 3D OS | Promotional posts, repo claims | Department/context isolation pattern μόνο | **ΑΠΟΡΡΙΨΗ εγκατάστασης/χρήσης τώρα** |

---

## 1. Open loops / Zeigarnik effect

**Πηγές:** https://resources.rework.com/libraries/laws-and-effects/zeigarnik-effect · https://cognitivebiases.academy/zeigarnik-effect

**Τι λέει ακριβώς:** Η κλασική εκδοχή (Zeigarnik 1927) ισχυρίζεται ότι οι διακοπείσες/ημιτελείς εργασίες ανακαλούνται ~1.9× καλύτερα. Η meta-analysis Ghibellini & Meier (2025, 59 δημοσιεύσεις) **δεν βρήκε πλεονέκτημα μνήμης**: λόγος ανάκλησης 0.99 σε 37–38 μελέτες, μικρό d=0.15. Αυτό που αναπαράγεται είναι η **τάση επανέναρξης** (Ovsiankina effect): ~67% επιστρέφουν στην ημιτελή εργασία. Masicampo & Baumeister (2011): οι ανολοκλήρωτοι στόχοι προκαλούν παρεμβατικές σκέψεις, που εξαφανίζονται όταν διατυπωθεί συγκεκριμένο πλάνο.

**Απόδειξη/όρια:** Peer-reviewed meta-analysis — η ισχυρότερη διόρθωση εδώ. Ο δημοφιλής ισχυρισμός «open loop = θυμάται καλύτερα» είναι **hype/μύθος**. Επίσης εργαστηριακές εργασίες ≠ παρακολούθηση short· η μεταφορά είναι αναλογία, όχι άμεση απόδειξη retention.

**Σύγκριση:** Fern/Keyframes/Kallaway loops ήδη ανοίγουν ερωτήματα. Η προσθήκη δεν είναι «περισσότερα loops» αλλά **πειθαρχία**: λίγα, ονομασμένα, με προθεσμία payoff· αλλιώς γίνονται extraneous load (βλ. §8) και clickbait αίσθηση.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ περιορισμένη.**
- Υλοποίηση: στο script spec κάθε loop δηλώνεται `{id, opened_at_word, question, payoff_at_word, payoff_sentence}`. Μέγιστο **2 ταυτόχρονα ανοιχτά** (1 κύριο + 1 τοπικό), κύριο payoff στο τελευταίο 15% ή ως τελευταία πρόταση, τοπικό payoff ≤20s μετά το άνοιγμα. Κανένα loop χωρίς payoff μέσα στο ίδιο βίντεο (όχι «part 2» cliffhanger στο proof).
- Gate: linter απορρίπτει script αν ταυτόχρονα ανοιχτά >2, αν loop χωρίς payoff, ή αν τοπικό loop >20s ανοιχτό. Μετρήσιμο 100% από το spec, χωρίς ανθρώπινη κρίση.

## 2. Curiosity gap — Loewenstein information-gap theory

**Πηγές:** https://www.thewhyweproject.com/concepts/the-information-gap-theory-of-curiosity · https://modqu.com/articles/inquiry/the-information-gap-theory-of-curiosity/the-information-gap-theory-of-curiosity.pdf (Loewenstein 1994, *Psychological Bulletin* 116(1), 75–98, doi:10.1037/0033-2909.116.1.75)

**Τι λέει ακριβώς:** Η περιέργεια γεννιέται όταν η προσοχή πέφτει σε **κενό ανάμεσα σε αυτό που ξέρεις και αυτό που θέλεις να ξέρεις**· το κενό βιώνεται ως στέρηση/«φαγούρα» και η κλείσιμο-πληροφορία ανακουφίζει. Κρίσιμο: χρειάζεται **προϋπάρχουσα γνώση** για να δεις το κενό· πολύ μικρό κενό = αδιαφορία, πολύ μεγάλο = αποθάρρυνση («manageable gaps»). Η περιέργεια κορυφώνεται όταν η απάντηση φαίνεται κοντά (Kang et al. trivia paradigm: μέγιστη σε μέτρια σιγουριά).

**Απόδειξη/όρια:** Peer-reviewed θεωρητική ανασκόπηση, όχι ένα πείραμα· μεγάλο μέρος της εμπειρικής βάσης είναι trivia εργαστηρίου. Δεν δίνει αριθμό retention για shorts — όποιος το μετατρέπει σε «+X% watch time» κάνει hype (π.χ. ο ισχυρισμός «+32% από VidIQ» σε creator blog παρακάτω είναι **ανεπαλήθευτος** χωρίς μεθοδολογία).

**Σύγκριση:** Το Kallaway contrast/curiosity ήδη το χρησιμοποιεί πρακτικά. Η θεωρία προσθέτει το **κριτήριο μεγέθους κενού** που λείπει: hook που προϋποθέτει γνώση που ο θεατής δεν έχει (π.χ. «CSI phase unwrapping») ανοίγει μη-manageable κενό· hook τύπου «το router σου βλέπει μέσα από τον τοίχο — πώς;» ανοίγει manageable, γιατί router/τοίχος είναι γνωστά.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ.**
- Υλοποίηση: hook = γνωστό αντικείμενο/κατάσταση (≤1 νέα έννοια) + ένα συγκεκριμένο άγνωστο. Κάθε νέα τεχνική έννοια εισάγεται μόνο αφού αγκυρωθεί σε γνωστό anchor (συνδέεται με transforming anchor). Μία νέα έννοια ανά beat.
- Gate: script audit — στα πρώτα 3s ≤1 όρος εκτός καθημερινού λεξιλογίου· σε όλο το script, κάθε beat εισάγει ≤1 νέα ονομασμένη έννοια και την ορίζει οπτικά μέσα σε ≤2s από την πρώτη αναφορά (word-lock). Αποτυχία = rewrite, όχι render.

## 3. Pattern interrupt

**Πηγές:** https://www.scientificdev.net/courses/capcut-from-basics-to-professional/pacing-for-retention/ · https://www.nabrumedia.com/blog-retention · https://www.reelkraftmedia.com/blog/video-editing-techniques-increase-engagement

**Τι λέει ακριβώς:** Κάθε αλλαγή που αντιλαμβάνεται μάτι/αυτί (cut, punch-in, text pop, SFX, σιωπή) «resetάρει» την προσοχή. Οι συχνότητες που προτείνονται διαφέρουν άγρια: κάθε 2–4s, 3–7s, 15–30s, 20–40s ανά πηγή — ένδειξη ότι δεν υπάρχει μετρημένος κανόνας.

**Απόδειξη/όρια:** Creator claim, καμία peer απόδειξη, ασύμβατα νούμερα = **hype ως μετρονόμος**. Επιπλέον συγκρούεται μετ' ευθείας με τον κανόνα Θανάση: καμία διακοσμητική/τυχαία κίνηση, κάθε αλλαγή με deterministic αιτία. Zoom/SFX «επειδή πέρασαν 5s» είναι ακριβώς το απαγορευμένο.

**Σύγκριση:** Το motivation gate ήδη παράγει αλλαγές όταν αλλάζει η ιδέα (visual beat = story beat). Αυτό είναι η νόμιμη μορφή interrupt.

**Απόφαση: ΑΠΟΡΡΙΨΗ ως χρονικός κανόνας· ΥΙΟΘΕΤΗΣΗ μόνο ως motivated αλλαγή.**
- Υλοποίηση/gate: κάθε cut/κάμερα/SFX φέρει `cause` στο spec (νέα πληροφορία, αλλαγή κλίμακας, payoff, αντίθεση). Gate: 0 αλλαγές με cause=«pacing/retention»· ταυτόχρονα, κανένα πλάνο χωρίς νέα πληροφορία >6s στο σώμα (αν συμβεί, το πρόβλημα είναι script/staging, λύνεται εκεί — όχι με διακοσμητικό zoom).

## 4. Hook frameworks: 3-second hook, contradiction, stakes-first

**Πηγές:** https://www.automotiongraphics.com/blog/hook-the-first-three-seconds · https://orelon.ai/blog/short-form-video-engagement-playbook · https://www.mustafaalfredji.com/hooks/ · https://domer.io/blog/short-form-video-automation-workflow

**Τι λέει ακριβώς:** Στα 0–3s ο hook πρέπει ταυτόχρονα: να σηματοδοτεί είδος, να ονομάζει stakes, να υπόσχεται συγκεκριμένο payoff, να δείχνει κίνηση ήδη από frame 1. Μοτίβα: contradiction («όλοι λένε X· η απόδειξη λέει Y»), problem-first frame, result-first, stakes question. Δομή τεσσάρων γραμμών: Hook 0–3s → Stakes 3–8s → Payload → Loop/close.

**Απόδειξη/όρια:** Creator/platform claims. Τα ποσοστά που κυκλοφορούν («47% της αξίας στα 3s — Meta», «≥65–70% retention στα 3s = winner», «95% floor») είναι **ανεπαλήθευτα** εδώ: αποδίδονται σε πλατφόρμες/creators χωρίς δημόσια μεθοδολογία ή dataset. Χρήσιμα ως τάξη μεγέθους προσοχής, όχι ως κατώφλια αλήθειας. Το contradiction/stakes μοτίβο όμως είναι συνεπές με Loewenstein (§2) και Kallaway contrast.

**Σύγκριση:** Fern/Kallaway ήδη δίνουν hook+contrast. Η προσθήκη: **stakes πριν από μηχανισμό** και ρητός έλεγχος τριπλής ευθυγράμμισης (visual+spoken+text λένε το ίδιο πράγμα στα 0–3s) — στο Wi-Fi proof: ορατός άνθρωπος πίσω από τοίχο + router σήμα που τον «βλέπει» + μία πρόταση αντίφασης, πριν οποιαδήποτε εξήγηση CSI.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ.**
- Υλοποίηση: frame 1 ήδη σε κίνηση (όχι fade-in/logo/κενό δωμάτιο)· πρώτη πρόταση ≤9 λέξεις, contradiction ή stakes, χωρίς τεχνικό όρο· stakes ρητά μέχρι το 8ο δευτερόλεπτο («χωρίς κάμερα, μέσα από τοίχο»)· μηχανισμός μόνο μετά.
- Gate: (α) πρώτες 9 λέξεις περιέχουν αντίφαση/stake και 0 τεχνικούς όρους· (β) mute+thumbnail test: σε frame 1 και frame 90 (3s) ο θεατής μπορεί να πει θέμα+stake σε μία πρόταση (ανθρώπινος έλεγχος Θανάση, pass/fail)· (γ) κανένα branding/intro πριν το payoff.

## 5. Retention editing: re-hooks, pacing, cut on action

**Πηγές:** https://www.nabrumedia.com/blog-retention · https://skillmd.com/skills/thecraighewitt/retention-editing · https://mattraub.com/blog/video-retention-roadmap-pacing-tactics

**Τι λέει ακριβώς:** Re-hook πριν από κάθε αλλαγή υποθέματος («αλλά εδώ γίνεται ενδιαφέρον» + preview), cut on action αντί για σιωπή, αφαίρεση dead air >0.3–0.5s (εκτός δραματικής παύσης), visual reset σε τακτά διαστήματα, climax στο τέλος όχι στη μέση.

**Απόδειξη/όρια:** Craft/creator, όχι peer. Οι συχνότητες διαφέρουν (§3). Το cut-on-action και dead-air είναι όμως βασική μονταζιέρα πρακτική, συμβατή με motivation.

**Σύγκριση:** Keyframes word-lock ήδη δένει cut σε λέξη/δράση. Προσθήκη: **προγραμματισμένα re-hooks στις μεταβάσεις** αντί να ελπίζουμε ότι το περιεχόμενο μόνο του κρατάει, και ρητό dead-air budget στην αφήγηση 180wpm.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ κλιμακωμένη στα 75s.**
- Υλοποίηση: re-hook (νέο ερώτημα/αντίφαση, όχι filler φράση) στα ~20s και ~45s, δεμένο σε μετάβαση beat· κάθε re-hook ανοίγει το τοπικό loop του §1. Παύσεις αφήγησης ≤0.35s εκτός μίας σκόπιμης παύσης πριν το τελικό payoff (≤0.6s).
- Gate: ανάλυση waveform/word timings — 0 παύσεις >0.35s εκτός δηλωμένης· spec περιέχει ακριβώς 2 re-hooks με χρόνο και ερώτημα· τελευταίο payoff μετά το 85% διάρκειας.

## 6. Visual storytelling / show-don't-tell

**Πηγή:** https://hookcode.co/blogs/journal/show-dont-tell-video-hooks

**Τι λέει ακριβώς:** Μετέτρεψε την ιδέα σε αντικείμενο/δράση/πριν-μετά που πιάνει το μάτι σε 1s, με ήχο κλειστό· οι λέξεις ακολουθούν. Τεστ: πρώτα 3s σε mute — μαντεύει ο ξένος το θέμα;

**Απόδειξη/όρια:** Craft pedagogy, όχι μέτρηση. Αλλά είναι η ίδια αρχή με Fern visual-first και Keyframes anchor.

**Σύγκριση:** Ήδη πυρήνας Storyloom (realistic 3D σκηνή που δείχνει τον μηχανισμό, όχι talking head). Δεν προσθέτει τεχνική· προσθέτει **τεστ αποδοχής**.

**Απόφαση: ΗΔΗ ΚΑΛΥΠΤΕΤΑΙ + υιοθέτηση mute gate.**
- Gate: προβολή χωρίς ήχο και χωρίς υπότιτλους: κάθε beat πρέπει να δείχνει αλλαγή κατάστασης (πριν→μετά) ορατή σε still pair. Beat που «εξηγείται μόνο από αφήγηση» = fail, ξανασχεδιάζεται οπτικά.

## 7. Dual coding theory (Paivio)

**Πηγές:** https://ilias.uni-giessen.de/ilias.php?baseClass=illmpresentationgui&cmd=layout&ref_id=426923&obj_id=316693&obj_type=PageObject&lang=en · https://kmf-publishers.com/sme-ra-2660103/

**Τι λέει ακριβώς:** Ξεχωριστά verbal και non-verbal (εικονικό) συστήματα· πληροφορία κωδικοποιημένη και στα δύο ανακαλείται καλύτερα. Βάση του Mayer CTML dual-channel.

**Απόδειξη/όρια:** Peer θεωρία δεκαετιών. Ισχυρισμοί τύπου «2–3× καλύτερη μνήμη» / «+89% retention» σε δευτερογενείς πηγές είναι **υπεραπλουστεύσεις/hype** χωρίς συγκεκριμένο πείραμα.

**Σύγκριση:** Το word-lock (λέξη ↔ οπτικό γεγονός ταυτόχρονα) είναι ήδη dual coding σε εφαρμογή, μάλιστα ισχυρότερο από γενική «εικόνα+αφήγηση» γιατί δένει χρονικά τα κανάλια (temporal contiguity, §9).

**Απόφαση: ΗΔΗ ΚΑΛΥΠΤΕΤΑΙ.** Καμία νέα υλοποίηση· χρησιμοποιείται μόνο ως αιτιολόγηση γιατί το word-lock δεν χαλαρώνει για χάρη pacing.

## 8. Cognitive load theory (Sweller)

**Πηγές:** https://ilias.uni-giessen.de/ilias.php?baseClass=illmpresentationgui&cmd=layout&ref_id=426923&obj_id=316693&obj_type=PageObject&lang=en · https://sands-mvcc.github.io/MVCC/videodev.html

**Τι λέει ακριβώς:** Η working memory είναι στενά περιορισμένη (~4 chunks στη σύγχρονη εκδοχή)· intrinsic load (δυσκολία θέματος) + extraneous load (κακός σχεδιασμός) + germane (δόμηση σχήματος). Σχεδιασμός: κόψε extraneous, τμηματοποίησε intrinsic, sequential reveal αντί ταυτόχρονης παρουσίασης.

**Απόδειξη/όρια:** Peer θεωρία, μεγάλη βιβλιογραφία instructional design. Όριο: μετρήθηκε σε μάθηση με τεστ, όχι σε scroll retention· αλλά για explainer που θέλει κατανόηση (Comprehension Maxxing) είναι άμεσα σχετικό.

**Σύγκριση:** Kallaway comprehension και Fern clarity το προσεγγίζουν εμπειρικά· λείπει **αριθμητικός προϋπολογισμός**. Το v5 fault «scene overfilled» είναι ακριβώς extraneous load παραβίαση.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ ως gate.**
- Υλοποίηση: ανά πλάνο ≤3 κινούμενα/σημαίνοντα στοιχεία ταυτόχρονα (anchor + δράστης + σήμα)· background στατικό και υποτονικό· μία νέα έννοια/beat (§2)· sequential reveal: στοιχείο εμφανίζεται όταν ονομάζεται, όχι όλα από την αρχή.
- Gate: scene spec μετρά `simultaneous_salient_elements ≤3` ανά πλάνο· still-frame audit: αν σε freeze frame δεν ξεχωρίζει αμέσως το anchor, fail. Αφήγηση: πρόταση ≤14 λέξεις, μία ιδέα/πρόταση (180wpm δεν δικαιολογεί πυκνές προτάσεις).

## 9. Signaling principle + coherence/contiguity/redundancy (Mayer)

**Πηγές:** https://dspace.library.uu.nl/bitstream/handle/1874/424007/the_signaling_or_cueing_principle_in_multimedia_learning.pdf?sequence=1&isAllowed=y · https://wiki.learningdesignalliance.org/principles/signaling/ · https://www.sfu.ca/~jcnesbit/EDUC220/ThinkPaper/MayerMoreno2002.pdf · https://www.americanacademyns.org/Assets/bb3b76e3-3081-4783-8c4d-230683f069cd/636988000079800000/chapter11-56-pdf

**Τι λέει ακριβώς:** Οι άνθρωποι μαθαίνουν βαθύτερα όταν cues (highlight, χρώμα που συνδέει λέξη↔μέρος εικόνας, βέλη, έμφαση) καθοδηγούν την προσοχή στα ουσιώδη στοιχεία και την οργάνωσή τους. Συγγενείς αρχές: **coherence** (βγάλε extraneous λέξεις/εικόνες/ήχους), **temporal/spatial contiguity** (λέξη και αντίστοιχη εικόνα ταυτόχρονα/δίπλα), **redundancy** (animation+αφήγηση+ίδιο κείμενο στην οθόνη μπορεί να βλάψει).

**Απόδειξη/όρια:** Η ισχυρότερη απόδειξη σε όλη την έρευνα: signaling meta-analyses d≈0.38 (29 πειράματα) έως g≈0.43 (k=209)· Mayer πρόγραμμα median d=0.52· coherence d≈0.9–0.97· temporal contiguity d≈1.22–1.31. Όρια: κυρίως novices (σε experts τα cues μπορεί να βλάψουν), εργαστηριακή μάθηση, και το redundancy αφορά πλήρεις λεζάντες-αντίγραφα σε εκπαιδευτικό πλαίσιο — **όχι** αυτόματα τα shorts όπου πολλοί βλέπουν muted και οι υπότιτλοι είναι απαίτηση πλατφόρμας/προσβασιμότητας. Δεν αφαιρούμε υπότιτλους βάσει Mayer· μειώνουμε το κόστος τους.

**Σύγκριση:** Το transforming anchor είναι signaling μηχανισμός, αλλά χωρίς ρητό cueing κανόνα (πώς ξεχωρίζει το anchor από το dark realistic περιβάλλον χωρίς να γίνει 2D κύκλος/line — που ο Θανάσης απέρριψε). Εδώ είναι η πραγματική προσθήκη: **κινηματογραφικό cueing** (φως, βάθος πεδίου, χρωματική αντίθεση, κίνηση μόνο του anchor) αντί γραφιστικού overlay.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ — προτεραιότητα 1.**
- Υλοποίηση: σε κάθε πλάνο ακριβώς 1 cue-στόχος· cue με φωτισμό/contrast/κίνηση/κάμερα, ποτέ 2D κύκλος ή γραμμή· λέξη-κλειδί και οπτικό γεγονός εντός ±120ms (word-lock ήδη, τώρα με ανοχή)· in-scene labels μόνο 1–3 λέξεις δίπλα στο στοιχείο (spatial contiguity, Mayer & Johnson: σύντομες φράσεις βοήθησαν, d=0.47–0.70), ποτέ πλήρης πρόταση μέσα στη σκηνή· υπότιτλοι κάτω παραμένουν, chunk ≤5 λέξεις.
- Gate: (α) spec: 1 `cue_target` ανά πλάνο, 0 extraneous κινούμενα στοιχεία· (β) μετρήσιμος συγχρονισμός word↔event ≤120ms στο 100% των ονομασμένων εννοιών· (γ) freeze-frame: το cue-στόχος είναι το φωτεινότερο/κινούμενο στοιχείο (ανθρώπινος έλεγχος σε 3 τυχαία frames/πλάνο).

## 10. MrBeast retention / production (leaked memo)

**Πηγές:** https://cybernews.com/news/mrbeast-leaked-pdf-spills-secrets-how-to-be-successful-on-youtube/ · https://www.asendify.co/blog/what-mrbeast-production-guide-says-about-retention/ · https://PimpMyViews.com/blog/mrbeast-memo-youtube-editing-tips

**Τι λέει ακριβώς:** Το 36σέλιδο εσωτερικό «How to Succeed in MrBeast Production» (διέρρευσε Σεπ 2024, αναγνωρίστηκε ως πραγματικό σύμφωνα με δευτερογενείς πηγές· η Cybernews σημειώνει ότι δεν μπορούσε να επιβεβαιώσει αυθεντικότητα — **μερική αβεβαιότητα προέλευσης**): μετρικές CTR/AVD/AVP· «το πρώτο λεπτό είναι το σημαντικότερο» (παράδειγμα: 60M clicks, −21M στο πρώτο λεπτό, και αυτό θεωρήθηκε καλό)· λεπτά 1–3 «hype→execution» με **crazy progression** (συμπίεση χρόνου: πολλές μέρες επιβίωσης στα πρώτα 3 λεπτά)· **re-engagement ~3′ και ~6′**· 3–6′ το πιο συναρπαστικό αλλά απλό περιεχόμενο· «μην σηματοδοτείς ποτέ το τέλος» εκτός για hype payoff· title/thumbnail = συμβόλαιο που το βίντεο οφείλει να τιμήσει αμέσως· critical components και bottleneck ownership στην παραγωγή.

**Απόδειξη/όρια:** Πρωτογενές creator έγγραφο με πραγματικά retention δεδομένα κλίμακας, αλλά για 10–15′ spectacle βίντεο με τεράστιο budget· καμία peer επικύρωση, καμία εγγύηση μεταφοράς σε 75s explainer. Ισχυρισμοί τρίτων («+32% watch time με open loops») **ανεπαλήθευτοι**.

**Σύγκριση:** Fern/Kallaway ήδη καλύπτουν hook+loops. Νέα, μεταφέρσιμα: (α) **χρονοπρογραμματισμένο re-engagement** ως σχεδιαστική υποχρέωση, όχι έμπνευση· (β) **crazy progression** = δείξε γρήγορα πρόοδο/κλίμακα του φαινομένου πριν εξηγήσεις (Wi-Fi: άνθρωπος περπατά → σκελετός/θέση ενημερώνεται σε πραγματικό χρόνο, πριν τον μηχανισμό)· (γ) **μη σηματοδότηση τέλους** = κανένα outro/«ευχαριστώ που παρακολουθήσατε», payoff ως τελευταία πρόταση, προαιρετικά loop-back στην πρώτη εικόνα· (δ) παραγωγικά: critical components λίστα ανά βίντεο (τι αν αποτύχει σκοτώνει το βίντεο: σήμα ορατό, rig σωστό, sync) με owner/QC — ταιριάζει στα gates.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ κλιμακωμένη· ΑΠΟΡΡΙΨΗ spectacle/budget λογικής και κυριολεκτικών 3′/6′.**
- Υλοποίηση στα 75s: 0–8s συμβόλαιο+stakes (§4), 8–20s crazy progression (αποτέλεσμα σε δράση), re-engagements ~20s και ~45s (§5), απλούστερη-ισχυρότερη απόδειξη στο 45–65s, payoff 65–75s χωρίς end-signal, CTA (αν υπάρξει) πριν το τελικό payoff.
- Gate: timeline spec με τα 5 σημεία δηλωμένα· 0 δευτερόλεπτα outro μετά το payoff· τίτλος/thumbnail υπόσχεση εμφανίζεται οπτικά εντός 8s.

## 11. Kallaway — άλλα frameworks πέρα από Comprehension/Dopamine

**Πηγές:** https://skillmd.com/skills/jordangaston/shortform-content · https://avail.video/r/rpt_01m6qk7fcq6tnh4c4nphxd · https://github.com/anthonysurfermx/creator-knowledge-engine/blob/HEAD/skills/kallaway-storytelling/SKILL.md · https://raw.githubusercontent.com/duncan-buildroom/profit-room-skills/main/skills/hooks/SKILL.md

**Τι λέει ακριβώς (δευτερογενείς συνόψεις, όχι πρωτογενές Kallaway κείμενο — προσοχή):** 3-step hook: Context Lean → Scroll-Stop Interjection («but/however») → Contrarian Snapback. Hook = visual+text+spoken (+audio) ευθυγραμμισμένα, τρεις δουλειές: Stun → Set context → Create contrast. Lego Bricks: κάθε βίντεο αποσυντίθεται σε Topic/Angle/Hook/Story/Visual format κ.λπ. και συγκρίνεται brick-by-brick με τα καλύτερα του niche. **Absorption rate**: μπορεί ο θεατής να απορροφήσει 100% και να είναι σίγουρος τι σημαίνει; Κόψε fluff, αλλά ξαναβάλε λέξεις αν πέφτει η απορρόφηση. Desire-based hooks (Money/Time/Health/Status, «one standard deviation» proxy).

**Απόδειξη/όρια:** Creator framework μέσω τρίτων συνόψεων/skill files — **χαμηλή επαληθευσιμότητα**, κίνδυνος παραμόρφωσης. Benchmarks τύπου «≥70% στα 3s» ανεπαλήθευτα. Το desire-horsemen είναι marketing για personal brand, ακατάλληλο για science explainer (θα σπρώξει σε clickbait υγείας/χρήματος).

**Σύγκριση:** Comprehension Maxxing ήδη καλύπτει context/absorption πρακτικά. Προσθήκες: (α) το **interjection/snapback** ως συντακτικό μοτίβο πρώτης πρότασης· (β) **Lego Bricks audit** ως διαδικασία σύγκρισης ανά συστατικό με Fern/Keyframes αναφορά, αντί ολιστικής εντύπωσης· (γ) absorption ως ρητό κριτήριο έναντι τυφλού «κόψε λέξεις».

**Απόφαση: ΥΙΟΘΕΤΗΣΗ audit+μοτίβου· ΑΠΟΡΡΙΨΗ desire-horsemen και benchmarks ως αλήθειες.**
- Υλοποίηση: hook πρόταση σε μορφή [γνωστό context] + [but/αλλά] + [αντίφαση]· πριν render, πίνακας bricks (topic/angle/hook/story/visual/audio/captions) με pass/fail και αναφορά-παράδειγμα ανά brick· absorption test: ένας μη ειδικός επαναλαμβάνει την ιδέα με δικά του λόγια μετά από μία προβολή.
- Gate: bricks πίνακας συμπληρωμένος 7/7 πριν render· absorption: σωστή επανάληψη μηχανισμού σε ≤2 προτάσεις από δοκιμαστή που δεν ξέρει το θέμα (pass/fail, καταγράφεται).

## 12. Animation principles (12 principles)

**Πηγές:** https://en.wikipedia.org/wiki/12_basic_principles_of_animation · https://vinc.ai/blog/disney-12-principles-of-animation · https://omebly.com/blog/12-principles-of-animation/

**Τι λέει ακριβώς:** Thomas & Johnston, *The Illusion of Life* (1981), από πρακτική Disney 1930s· Lasseter SIGGRAPH 1987 για 3D. Για explainer κρίσιμα: **staging** (μία ιδέα κάθε φορά, αδιαμφισβήτητα καθαρή), **anticipation** (μικρή προετοιμασία πριν τη μεγάλη δράση, κατευθύνει το μάτι), **timing**, **slow in/out** (easing), **follow-through/overlapping** (τίποτα δεν σταματά ταυτόχρονα), **secondary action**, **arcs**. Λιγότερο σχετικά: squash & stretch, exaggeration, appeal (cartoon).

**Απόδειξη/όρια:** Craft canon, όχι πειραματική απόδειξη retention. Αλλά άμεσα σχετικό με τα v5/v6 faults: περίεργο περπάτημα, άθλια φυσική, framing που χάνει το θέμα = παραβιάσεις staging/timing/follow-through.

**Σύγκριση:** Motivation gate λέει «γιατί κινείται»· τα principles λένε «πώς κινείται πιστευτά». Συμπληρωματικά, όχι ανταγωνιστικά. Staging = Mayer signaling/coherence σε γλώσσα animation (§8–9 σύγκλιση τριών παραδόσεων στο ίδιο: ένα πράγμα κάθε φορά).

**Απόφαση: ΥΙΟΘΕΤΗΣΗ υποσυνόλου (staging, anticipation, timing, slow in/out, follow-through, arcs)· ΑΠΟΡΡΙΨΗ squash/exaggeration/appeal ως cartoon, ασύμβατα με dark realistic.**
- Υλοποίηση: κάθε κύρια δράση έχει anticipation 4–8 frames (π.χ. σήμα «φορτίζει» πριν εκπεμφθεί, άνθρωπος μετατοπίζει βάρος πριν βήμα)· easing σε όλες τις κάμερες/αντικείμενα, 0 linear κινήσεις εκτός δηλωμένης μηχανικής· follow-through σε μαλλιά/ρούχα/καλώδια με offset 2–4 frames· ένα staging-στόχος ανά πλάνο (= cue_target §9).
- Gate: QC checklist ανά πλάνο pass/fail στα 6· αυτόματος έλεγχος: 0 keyframe καμπύλες linear χωρίς αιτιολόγηση στο spec· foot-planting/IK έλεγχος ήδη υπάρχων παραμένει.

## 13. Remotion / agent scene systems (pattern, όχι αγορά)

**Πηγές:** https://piazr.github.io/the-agentic-designer/chapters/09.html · https://github.com/ever-just/agentskills/blob/HEAD/skills/remotion/SKILL.md · https://twelve-pages.com/guides/creative-media/remotion-and-coding-agents-programmatic-video

**Τι λέει ακριβώς:** Video as code: Composition (διαστάσεις/fps/διάρκεια), Sequence/Series (χρονική τοποθέτηση σκηνών), props ως δεδομένα, `frame = f(currentFrame, props)` deterministic, spring/interpolate primitives, preview σε Studio πριν render, κάθε σκηνή ξεχωριστό component, versionable/diffable, batch render από spec. Agent skills επίσημα από το project.

**Απόδειξη/όρια:** Δημόσιο, ώριμο open-source pattern (άδεια: δωρεάν για άτομα/εταιρείες κάτω από όριο εσόδων σύμφωνα με σύνοψη — **επαλήθευση άδειας απαιτείται πριν οποιαδήποτε χρήση, δεν έγινε εδώ**). Είναι 2D/DOM/React· το @remotion/three δεν αντικαθιστά Blender Eevee realistic 3D, rig, volumetric σήμα.

**Σύγκριση:** Το Storyloom ήδη είναι code-driven (Blender Python). Η αξία δεν είναι το εργαλείο αλλά η **πειθαρχία spec**: σκηνή = δηλωτικά props + χρονικό Sequence + deterministic συνάρτηση frame, με preview-first και snapshot QC ανά σκηνή. Αυτό κάνει τα gates των §1–12 μηχανικά ελέγξιμα αντί χειροκίνητων.

**Απόφαση: ΥΙΟΘΕΤΗΣΗ pattern στο υπάρχον Blender pipeline· ΑΠΟΡΡΙΨΗ αντικατάστασης/αγοράς.**
- Υλοποίηση: ένα `scene_spec` (JSON/YAML) ανά βίντεο: beats με start_word/end_word, cue_target, loops, re-hooks, cause κάθε cut/κίνησης, salient elements, anticipation frames. Renderer διαβάζει μόνο spec· αλλαγή = diff στο spec. Preview stills ανά beat πριν πλήρες render (ήδη πρακτική, τώρα υποχρεωτικό gate).
- Gate: render ξεκινά μόνο αν spec περνά όλους τους linters (§1,2,4,5,8,9,12)· ίδιο spec → ίδιο output (deterministic seed)· preview stills εγκεκριμένα πριν cloud render, ώστε να μην καίγονται free GPU ώρες σε απορριπτέα εκδοχή.

## 14. Scenario 3D OS (αν δημόσιο)

**Πηγές:** https://artrealmai.com/article/scenario-3d-os-open-source-agent-skills-blender-unreal-unity-godot-roblox · https://piazr.github.io/applied-ai/applied-ai-pov-2026-11-04-3d-825299 · https://www.linkedin.com/posts/scenario-com_we-open-sourced-a-full-3d-studio-this-is-activity-7528473849013764097-fj0y

**Τι λέει ακριβώς:** Σύμφωνα με promotional/δευτερογενείς πηγές: ~80 agent skills σε 6 «departments» (Animation, Art, Modeling, Look Dev, Worlds, Pipeline) + expert tools που οδηγούν Blender/Maya/Unreal/Unity/Godot/Roblox τοπικά· generation skills καλούν Scenario MCP (απαιτεί λογαριασμό/πληρωμή)· skills repo MIT σύμφωνα με τους ισχυρισμούς.

**Απόδειξη/όρια:** **Hype-βαρύ, ανεπαλήθευτο.** Οι πηγές είναι launch posts, LinkedIn/Instagram promo και AI-γραμμένες συνόψεις· κανένας ανεξάρτητος έλεγχος ποιότητας, καμία απόδειξη ότι παράγει dark realistic explainer στο επίπεδο Fern. Δεν εκτελέστηκε/εγκαταστάθηκε τίποτα (απαγόρευση εργασίας + κανόνας Θανάση: καμία αντικατάσταση χωρίς A/B proof). Το μόνο μεταφέρσιμο είναι αρχιτεκτονικό pattern: **department/context isolation** — κάθε στάδιο φορτώνει μόνο τα εργαλεία/κανόνες του, ώστε ο agent να μην μπερδεύει rigging με scripting με QC.

**Σύγκριση:** Το Storyloom ήδη έχει στάδια (script→scene→render→QC)· η απομόνωση context ανά στάδιο είναι βελτίωση οργάνωσης, όχι νέα δυνατότητα. Generation μέσω εξωτερικού API συγκρούεται με free-first και με deterministic/motivated απαίτηση.

**Απόφαση: ΑΠΟΡΡΙΨΗ εγκατάστασης/χρήσης/αγοράς τώρα· ΥΙΟΘΕΤΗΣΗ μόνο του isolation pattern ως οργάνωση.**
- Υλοποίηση pattern: ξεχωριστά briefs/checklists ανά στάδιο (script gates ≠ scene gates ≠ render gates), κάθε στάδιο παραδίδει spec/artifact στο επόμενο (§13).
- Gate για μελλοντική επανεξέταση: μόνο με A/B proof στο ίδιο Wi-Fi beat, δωρεάν, χωρίς λογαριασμό/πληρωμή, και μετρήσιμη υπεροχή έναντι υπάρχοντος pipeline. Χωρίς αυτό, παραμένει απορριπτέο.

---

## Συνολική ιεράρχηση για v7

1. **Mayer signaling/coherence/contiguity (§9) + cognitive load budget (§8)** — μόνη peer-reviewed, meta-analytic βάση· λύνει άμεσα «overfilled scene / σήμα αόρατο».
2. **Manageable curiosity gap (§2) + stakes/contradiction hook (§4) + Kallaway snapback/absorption (§11)** — script επίπεδο, φθηνό, πριν render.
3. **Loop πειθαρχία (§1) + κλιμακωμένα re-engagements MrBeast (§10, §5)** — δομή 75s με προθεσμίες payoff.
4. **Animation υποσύνολο (§12)** — ποιότητα κίνησης, staging σύγκλιση με §9.
5. **Declarative scene_spec pattern (§13) + department isolation (§14 pattern)** — κάνει όλα τα παραπάνω μηχανικά gates, προστατεύει free GPU ώρες.
6. **Απορρίπτονται:** pattern interrupt μετρονόμος, desire-horsemen, cartoon principles, Remotion ως αντικαταστάτης, Scenario 3D OS ως εργαλείο, κάθε ποσοστό retention χωρίς μεθοδολογία.

### Ρητά hype / ανεπαλήθευτα που δεν πρέπει να γίνουν κανόνες
- Zeigarnik «θυμάσαι 2× τα ημιτελή» — διαψεύστηκε από meta-analysis 2025.
- «+32% watch time με open loops», «47% αξίας στα 3s», «70%/95% retention floors», «dual coding 2–3×/+89%» — creator/marketing αριθμοί χωρίς δημόσια μεθοδολογία.
- Συχνότητες pattern interrupt (2s έως 40s ανά πηγή) — αμοιβαία ασύμβατες.
- Scenario 3D OS «ολόκληρο studio» — promotional ισχυρισμός, μη ελεγμένος.
- MrBeast memo αυθεντικότητα — ευρέως αναφερόμενη ως πραγματική, μερική αβεβαιότητα προέλευσης· μεταφορά από 13′ spectacle σε 75s explainer είναι υπόθεση, όχι απόδειξη.
