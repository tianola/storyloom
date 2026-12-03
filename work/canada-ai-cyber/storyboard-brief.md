You plan the 3D pictures of a narrated explainer video.

Return ONE JSON object: {"beats": {"<beat name>": {...}, ...}}, one entry for every beat below and no other.
Each beat entry:
  "scene":   a scene name from the catalog
  "params":  optional, only parameters that scene declares
  "shots":   optional [{"view": "<view of that scene>" or "at:<anchor>", "start": seconds}]; leave out for the default (a cut every 4-5 s)
  "labels":  up to 4 [{"text": "<=32 chars", "anchor": "<anchor of that scene>", "at": fraction of the beat (0-1), or "word:<a word the narrator says>"}]
  "actions": optional [{"name": "<action of that scene>", "at": fraction or "word:<w>"}]
  "hud":     optional [{"text", "screen": [u, v], "at"}] for text fixed to the screen
  "counter": optional {"template": "${:,} billion", "from", "to", "screen": [u, v], "curve": "exp", "color": "warm"}
Rules: pick the scene whose picture the sentence is about, not a decorative one; tag only things the narrator names;
tie a label to the word it explains with "word:"; vary scenes between neighbouring beats; never invent a number
the narration does not say. Use only names that appear in the catalog.

SCENE CATALOG
- bar-chart: Columns rising left to right; the last one is the point of the sentence.
    params: values: number[] (default []) column values; empty = a doubling curve
    views: wide, last
    anchors: first, last
    actions: grow
- campus: A low headquarters building among trees, seen from the air.
    params: (this scene takes none: leave out "params")
    views: wide, low
    anchors: building
    actions: (this scene has none: leave out "actions")
- chip-teardown: A chip package that opens: quad flat pack, ball grid array, or a stacked AI package.
    params: package: enum in ['qfp', 'bga', 'ai'] (default "qfp") qfp = pin-lined chip; bga = chip on balls; ai = logic die with stacked memory; text: string (default "") marking printed on the lid; seed: int (default 4) random seed of the wire bonding
    views: wide, die, pins, balls, memory, logic
    anchors: balls, die, interposer, lid, logic, memory, package, pins
    actions: open
- cores-compare: Two processors side by side: a few big cores taking turns, many small ones at once.
    params: (this scene takes none: leave out "params")
    views: wide, few, many
    anchors: few, many
    actions: (this scene has none: leave out "actions")
- document: One sheet of paper with a short title and a line that gets marked.
    params: lines: int (default 12) text lines; mark: int (default 6) line that gets marked; title: string (default "") title above the text
    views: wide, mark
    anchors: mark, title
    actions: mark
- flow-diagram: Boxes in a row joined by traces carrying light: how one stage feeds the next.
    params: nodes: string[] (default ["Input", "Process", "Output"]) box names left to right; anchors are node1..nodeN
    views: wide, first, last
    anchors: node1, node2, node3, node4, node5, node6
    actions: run
- graphics-card: A graphics card whose cooler lifts off to show the processor underneath.
    params: text: string (default "GPU") marking on the processor
    views: wide, gpu, connector
    anchors: connector, cooler, gpu
    actions: open
- layer-stack: Named slabs dropping onto each other, bottom first; one can be the highlighted layer.
    params: layers: string[] (default ["Hardware", "Platform", "Applications"]) slab names, bottom first; anchors are layer1..layerN; highlight: string (default "Hardware") the slab that glows; base: enum in ['chip', 'none'] (default "chip") what the stack sits on
    views: wide, top
    anchors: base, layer1, layer2, layer3, layer4, layer5
    actions: stack
- line-chart: A line drawn across a dark board, optionally over a row of bars.
    params: points: number[] (default [9, 8.4, 8.7, 7.2, 7.5, 6.0, 6.3, 4.8, 5.1, 3.6, 3.9, 2.6]) line values (max 24); bars: number[] (default []) optional bars under the line; adds the `bars` anchor
    views: wide, end
    anchors: bars, line_end, line_start
    actions: draw
- meeting-table: A diner booth with people around a table and an idea sketched on a napkin.
    params: count: int (default 3) people at the table
    views: wide, table
    anchors: table
    actions: idea
- neural-network: A feed-forward network; signals sweep through it layer by layer.
    params: layers: int[] (default [4, 6, 6, 6, 3]) neurons per layer
    views: wide, input, output
    anchors: hidden, input, output
    actions: (this scene has none: leave out "actions")
- org-radial: One figure at the centre, everyone else in rings around it, each linked straight in.
    params: rings: int[] (default [16, 26, 18]) people per ring
    views: wide, centre
    anchors: centre, links, ring
    actions: spread
- pages: Front pages drifting past in the dark: attention, with nothing legible to quote.
    params: count: int (default 7) front pages drifting past
    views: wide, close
    anchors: front
    actions: (this scene has none: leave out "actions")
- people-row: One to six figures standing on a plinth: founders, a team, rivals.
    params: count: int (default 3) figures, 1-6; anchors are person1..personN; lead: int (default 2) index of the highlighted figure
    views: wide, lead
    anchors: person1, person2, person3, person4, person5, person6
    actions: (this scene has none: leave out "actions")
- presenter-screen: A figure on a stage in front of a screen with a rising chart behind them.
    params: values: number[] (default [1, 1.3, 1.1, 2, 3.4, 6.2, 13, 27.5]) chart behind the presenter
    views: wide, presenter, screen
    anchors: peak, presenter
    actions: grow
- scale-compare: One block beside many: how much more, counted out in cubes.
    params: many: int (default 100) cubes in the large group
    views: wide, many
    anchors: many, one
    actions: fill
- server-racks: A row of server racks; one drawer slides out to show what is inside.
    params: count: int (default 3) racks in the row; pull: int (default 1) index of the rack whose drawer slides out
    views: wide, drawer
    anchors: drawer, racks
    actions: open
- statement: A field of posts moving like a slow wave: the backdrop for a line that carries no object.
    params: mood: enum in ['cool', 'warm'] (default "cool") colour of the field
    views: wide, low
    anchors: centre
    actions: (this scene has none: leave out "actions")
- timeline: Years along a rail; each marker lights as the story reaches it.
    params: events: string[] (default ["1993", "1999", "2006", "2012", "2024"]) marker names; anchors are event1..eventN
    views: wide, start, end
    anchors: event1, event2, event3, event4, event5, event6, event7, event8
    actions: run
- wafer: A silicon wafer on its chuck; one die lifts out of the grid.
    params: (this scene takes none: leave out "params")
    views: wide, die
    anchors: die, wafer
    actions: lift

BEATS (name, seconds on screen, narration)
- beat-01 (29 s): Μια παραβίαση σε κυβερνητικό σύστημα του Καναδά επηρέασε περίπου εκατόν είκοσι πέντε χιλιάδες έγγραφα. Οι αρχές λένε ότι η δραστηριότητα στα κρατικά δίκτυα φαίνεται να περιλάμβανε εργαλεία τεχνητής νοημοσύνης. Περίπου τέσσερις χιλιάδες εξακόσια άτομα και οργανισμοί ειδοποιήθηκαν. Αλλά αυτό δεν σημαίνει ότι ένα AI «χάκαρε» μόνο του μια χώρα. Το πραγματικό ερώτημα είναι τι έκανε το εργαλείο μέσα στην επίθεση — και πόσο γρήγορα βοήθησε τους εισβολείς.
- beat-02 (12 s): Για να δούμε τι συνέβη, πρέπει να ξεχωρίσουμε τρία πράγματα: τι επιβεβαίωσε ο Καναδάς, τι μπορεί να κάνει η τεχνητή νοημοσύνη σε μια κυβερνοεπίθεση, και τι παραμένει άγνωστο.
- beat-03 (30 s): Η δραστηριότητα, έγραφε, είχε εξελιχθεί μέσα σε αρκετές εβδομάδες. Η πρώτη ανακοίνωση δεν κατονόμασε δράστη ούτε επιβεβαίωσε ότι αφαιρέθηκαν δεδομένα. Στη συνέχεια, αξιωματούχοι επιβεβαίωσαν ότι παραβιάστηκε το NEXCOL, η πύλη του υπουργείου Εξωτερικών για αιτήσεις αδειών εξαγωγής. Στις δύο Δεκεμβρίου, η κυβέρνηση ανακοίνωσε ότι επηρεάστηκαν περίπου εκατόν είκοσι πέντε χιλιάδες έγγραφα και ότι ειδοποιήθηκαν περίπου τέσσερις χιλιάδες εξακόσια άτομα και οργανισμοί.
- beat-04 (25 s): Η λέξη «επηρεάστηκαν» έχει σημασία: η ενημέρωση δεν εξηγεί δημόσια ποια ακριβώς έγγραφα εκτέθηκαν ή τι περιείχαν. Άρα ξέρουμε πια ότι δεν ήταν μόνο ύποπτη δραστηριότητα σε δίκτυο· ξέρουμε και την κλίμακα της επίπτωσης στο NEXCOL. Η κυβέρνηση προειδοποίησε ότι ορισμένοι δημόσιοι ιστότοποι και υπηρεσίες ίσως έβγαιναν προσωρινά εκτός λειτουργίας, όσο οι τεχνικές ομάδες εγκαθιστούσαν ενημερώσεις ασφαλείας.
- beat-05 (26 s): Αυτή η κίνηση μοιάζει με κλείσιμο δρόμου για επισκευή γέφυρας. Οι πολίτες χάνουν προσωρινά πρόσβαση, αλλά η απομόνωση ενός συστήματος μπορεί να εμποδίσει κάποιον να συνεχίσει να κινείται μέσα στο δίκτυο. Η λέξη «AI» εμφανίστηκε στην επίσημη περιγραφή, αλλά με προσεκτική διατύπωση: η δραστηριότητα φαινόταν να προέρχεται από κακόβουλους δράστες που χρησιμοποιούσαν εργαλεία με δυνατότητες τεχνητής νοημοσύνης.
- beat-06 (32 s): Δεν είπε ότι ένα μοντέλο πήρε μόνο του την απόφαση να επιτεθεί. Δεν είπε ότι η τεχνητή νοημοσύνη έσπασε κρυπτογράφηση ή ανακάλυψε κάποιο άγνωστο κενό ασφαλείας. Αυτές είναι πολύ μεγαλύτερες αξιώσεις και δεν προκύπτουν από την ανακοίνωση. Τότε τι αλλάζει η τεχνητή νοημοσύνη; Ας δούμε μια επίθεση σαν αλυσίδα εργασιών. Πρώτα ο επιτιθέμενος ψάχνει ποιον να στοχεύσει. Μετά χαρτογραφεί τα συστήματα, εντοπίζει αδύναμα σημεία, δοκιμάζει διαδρομές πρόσβασης και προσπαθεί να διατηρήσει τον έλεγχο.
- beat-07 (29 s): Πολλά από αυτά τα βήματα είναι επαναληπτικά. Ένας άνθρωπος μπορεί να ψάχνει δημόσιες πληροφορίες, να διαβάζει τεχνικά εγχειρίδια, να συγκρίνει εκδόσεις λογισμικού και να γράφει προσαρμοσμένα μηνύματα για διαφορετικούς οργανισμούς. Ένα μοντέλο μπορεί να βοηθήσει στη σύνοψη εγγράφων, στη μετάφραση, στη δημιουργία κώδικα ή στην οργάνωση ευρημάτων. Ένας πράκτορας λογισμικού μπορεί επίσης να εκτελεί διαδοχικά εντολές και να επιστρέφει αποτελέσματα για τον επόμενο κύκλο.
- beat-08 (26 s): Αυτό δεν εξαφανίζει την ανάγκη για ανθρώπινη κρίση. Τα εργαλεία κάνουν λάθη, παρερμηνεύουν εξόδους, προτείνουν άσχετες ενέργειες και χρειάζονται πρόσβαση σε πραγματικά συστήματα για να έχουν αποτέλεσμα. Η επικίνδυνη αλλαγή είναι ο ρυθμός και η κλίμακα. Αν η ίδια ομάδα μπορεί να αυτοματοποιήσει μέρος της αναζήτησης και να επαναλάβει τα ίδια βήματα σε πολλούς στόχους, οι αμυνόμενοι έχουν λιγότερο χρόνο για να εντοπίσουν και να κλείσουν ένα κενό.
- beat-09 (27 s): Το Καναδικό Κέντρο Κυβερνοασφάλειας προειδοποιεί ακριβώς για αυτή τη δυνατότητα: εργαλεία που συνδέουν και επαναλαμβάνουν πολλά στάδια μιας επίθεσης σε διαφορετικούς στόχους, επιταχύνοντας την εκμετάλλευση ήδη γνωστών αδυναμιών. Η φράση «γνωστά κενά» είναι κρίσιμη. Πολλές επιθέσεις δεν χρειάζονται κάποια μαγική νέα τεχνική. Αρκεί ένα σύστημα να μην έχει ενημερωθεί, ένας κωδικός να έχει διαρρεύσει ή μια υπηρεσία να είναι εκτεθειμένη στο διαδίκτυο.
- beat-10 (16 s): Ένα εργαλείο μπορεί να ψάχνει δημόσιες διευθύνσεις, να συγκρίνει υπηρεσίες με γνωστά προβλήματα και να επαναλαμβάνει δοκιμές. Τα αποτελέσματα όμως μπορεί να είναι λάθος: μια έκδοση λογισμικού δεν αποδεικνύει από μόνη της ότι το συγκεκριμένο σύστημα είναι ευάλωτο.
- beat-11 (26 s): Σκέψου το σαν μια πόρτα που έχει ήδη χαλασμένη κλειδαριά. Η τεχνητή νοημοσύνη δεν χρειάζεται να εφεύρει καινούργιο κλειδί. Μπορεί να βοηθήσει τον εισβολέα να ελέγξει πολλές πόρτες γρηγορότερα και να κρατήσει σημειώσεις για το ποιες άνοιξαν. Για την άμυνα, η ίδια ταχύτητα μπορεί να λειτουργήσει αντίστροφα. Συστήματα ασφαλείας μπορούν να ταξινομούν ειδοποιήσεις, να εντοπίζουν ασυνήθιστη συμπεριφορά και να βοηθούν αναλυτές να εξετάσουν μεγάλο όγκο καταγραφών.
- beat-12 (28 s): Μια καταγραφή δικτύου δείχνει ποιος λογαριασμός συνδέθηκε, από πού και σε ποια υπηρεσία. Εργαλεία μηχανικής μάθησης μπορούν να ξεχωρίσουν μοτίβα που αποκλίνουν από τη συνηθισμένη κίνηση και να τα φέρουν πρώτα στην οθόνη του αναλυτή. Όμως αυτοματοποίηση χωρίς έλεγχο μπορεί να προκαλέσει ψευδείς συναγερμούς ή να κρύψει σημαντικά ευρήματα μέσα σε θόρυβο. Οι ομάδες ασφαλείας χρειάζονται διαδικασίες που να επιβεβαιώνουν τι συνέβη, όχι απλώς έναν αλγόριθμο που δίνει βαθμό κινδύνου.
- beat-13 (18 s): Εδώ βρίσκεται το δύσκολο σημείο της καναδικής υπόθεσης. Η κυβέρνηση επιβεβαίωσε την παραβίαση και έδωσε τον αριθμό των επηρεασμένων εγγράφων. Δεν δημοσίευσε όμως τεχνική έκθεση με χρονολόγιο, δείγματα κώδικα ή απόδειξη για το ποιο ακριβώς βήμα αυτοματοποιήθηκε.
- beat-14 (29 s): Άρα δεν γνωρίζουμε αν η τεχνητή νοημοσύνη χρησιμοποιήθηκε για να γράψει μηνύματα, να εξετάσει δεδομένα, να βρει διαδρομές πρόσβασης ή απλώς να επιταχύνει άλλη εργασία. Χωρίς αυτά τα στοιχεία, δεν μπορούμε να μετρήσουμε πόσο καθοριστική ήταν. Αυτό που μπορούμε να μετρήσουμε είναι η έκθεση. Όταν οι κυβερνητικές ομάδες αποσύρουν προσωρινά υπηρεσίες και εγκαθιστούν διορθώσεις, προσπαθούν να μειώσουν το περιθώριο κινήσεων του εισβολέα και να επαναφέρουν τα συστήματα με ασφαλέστερη βάση.
- beat-15 (29 s): Η απόκριση αρχίζει με απομόνωση των συστημάτων που μπορεί να έχουν επηρεαστεί και διατήρηση των αρχείων καταγραφής. Οι ομάδες ψάχνουν αν ο ίδιος τρόπος πρόσβασης εμφανίζεται αλλού, αλλά προσέχουν να μη σβήσουν τα ίχνη πριν μάθουν πώς μπήκε ο δράστης. Έπειτα αλλάζουν κωδικούς και κλειδιά πρόσβασης, διορθώνουν τις ευπάθειες, ελέγχουν τα αντίγραφα ασφαλείας και επαναφέρουν τις υπηρεσίες σταδιακά. Ένα patch δεν αρκεί αν έχει μείνει ενεργός δεύτερος λογαριασμός ή άλλος δρόμος επιστροφής.
- beat-16 (17 s): Για έναν οργανισμό, η άμυνα αρχίζει πριν εμφανιστεί ένα νέο μοντέλο. Χρειάζεται απογραφή των συστημάτων που είναι προσβάσιμα από το διαδίκτυο, γρήγορη εγκατάσταση κρίσιμων ενημερώσεων, ισχυρή επαλήθευση ταυτότητας και περιορισμός των δικαιωμάτων κάθε λογαριασμού.
- beat-17 (24 s): Χρειάζεται επίσης να χωρίζει το δίκτυο σε τμήματα. Αν ένας λογαριασμός ή ένας υπολογιστής παραβιαστεί, ο εισβολέας δεν πρέπει να μπορεί να περάσει κατευθείαν σε κάθε άλλη υπηρεσία. Και όταν εμφανιστεί ύποπτη δραστηριότητα, οι ομάδες πρέπει να μπορούν να απομονώσουν γρήγορα τον επηρεασμένο υπολογιστή, να διατηρήσουν τα αρχεία καταγραφής και να ξέρουν ποιος έχει την ευθύνη για κάθε απόφαση.
- beat-18 (31 s): Η AI δεν άλλαξε τον βασικό στόχο μιας κυβερνοεπίθεσης: να βρει μια αδυναμία πριν τη διορθώσει ο οργανισμός. Αλλά μπορεί να μειώσει τον χρόνο που χρειάζεται ένας δράστης για να ψάξει, να δοκιμάσει και να επαναλάβει. Στον Καναδά, οι αρχές συνδέουν εργαλεία AI με μια πραγματική παραβίαση κρατικού συστήματος, που επηρέασε εκατόν είκοσι πέντε χιλιάδες έγγραφα. Το δημόσιο υλικό δεν αρκεί ακόμη για να πούμε ποιο μέρος της επίθεσης έκανε η AI ή πόσο αυτόνομα λειτούργησε.
- beat-19 (15 s): Και αυτή είναι η ουσία: το ερώτημα δεν είναι αν μια τεχνητή νοημοσύνη μπορεί μόνη της να «χακάρει μια χώρα». Είναι αν οι επιτιθέμενοι μπορούν να χρησιμοποιούν AI για να δοκιμάζουν περισσότερες πόρτες, πιο γρήγορα, απ’ όσες προλαβαίνουν να ασφαλίσουν οι αμυνόμενοι.

Write the answer to F:\AI-PROJECTS\longform-explainer\work\canada-ai-cyber\storyboard.json, then run: python tools/plan_storyboard.py --episode work\canada-ai-cyber --check
