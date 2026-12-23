# Storyloom v7 progress — 4 Instagram reels integration (Wi-Fi proof only)

Εντολή Θανάση 2026-12-20 09:43 EET: και τα 4 reels ολόκληρα στον κώδικα, ανάλυση τεχνικών, έρευνα online/repos/tools, κατέβασμα όσων χρειάζονται, αντικατάσταση μόνο των σημείων που χρειάζεται, τίποτα άλλο, ενοποίηση+υλοποίηση ακριβώς όσων λένε, να δούμε αποτέλεσμα.

Κανόνες: ποτέ εύκολη απόφαση, full professional, κάθε λέξη μία-μία, ποιότητα>ταχύτητα, κανένα παραδοτέο με γνωστό gap, προστάτευσε καλά κομμάτια (dark realistic 3D, router→σώμα→receiver γεωγραφία, motivated κινήσεις, ήχος -14 LUFS, υπότιτλοι κάτω word-highlight, αφήγηση -8%, hook, lean TAA8), καμία δημοσίευση/push/merge/Modal spend, άλλα 4 shorts άθικτα, masters/stashes άθικτα.

## Acceptance criteria (hard)
1. Dopamine loops: stakes+big question+head fake (αληθινό από μηχανισμό)+payoff/re-hook αλυσίδα στο script/storyboard, gate.
2. Hawk Eye: broad→narrow δομή πλάνων, gate.
3. Visual alignment ανά λέξη: word→visual manifest, ονομαζόμενο πράγμα ορατό όταν ονομάζεται, gate κάλυψης/χρονισμού + REA word-sync.
4. Comprehension budget ανά beat, gate.
5. Video system: ονομασμένα versioned tokens look/fonts/colours/timing/moves/camera/sound + lint που απορρίπτει off-system.
6. Blender Skills/Director: μόνο αποδεδειγμένα χρήσιμα patterns, A/B ίδια καρέ πριν αντικατάσταση, license ledger.
7. Wi-Fi proof FULL 1080x1920 PC lean επαληθευμένο version/samples, frame-by-frame audit, REA/ASR/captions=script/loudness/visual regression vs v6fixed, contact+side-by-side.
8. Tests regression + commit storyloom-remake, report τεχνική→υλοποίηση→gate→απόδειξη.

## Πρόοδος
- [x] Διαβάστηκαν: memory/topics/storyloom.md, skill storyloom-v6-production, instagram-production-techniques.txt, v6 progress/audit/proposal (κεφάλια), v6fixed FULL επαληθεύτηκε τοπικά (1080x1920, 30fps, 79.38s, 112,991,656 bytes)
- [x] 3 experts παράλληλα: (1) Kallaway+dopamine έρευνα, (2) Blender Skills/repos έρευνα+κατέβασμα, (3) code map PC
- [ ] Έρευνα ολοκληρωμένη + χαρτογράφηση τεχνική→κάλυψη/κενό/σημείο/gate
- [ ] Υλοποίηση core/pipeline/gates/skill/docs
- [ ] Wi-Fi script/voice/render/encode
- [ ] Audit/REA/ASR/gates + contact/side-by-side
- [ ] Tests + commit + report + παράδοση
- [x] Επέκταση εύρους 09:44 ενσωματώθηκε: 4ος expert παρεμφερών τεχνικών (open loops/Zeigarnik, curiosity gap, pattern interrupt, hooks, retention editing, dual coding, cognitive load, Mayer signaling, MrBeast δημόσιες πηγές, Kallaway frameworks, animation principles, Remotion patterns, Scenario 3D OS) με πίνακα σύγκρισης + απόφαση υιοθέτηση/απόρριψη ανά τεχνική
- [x] Έρευνα Kallaway+Dopamine ολοκληρώθηκε: research/kallaway-dopamine.md (357 γραμμές, 44 URLs). Εύρημα: Dopamine Loop είναι Kallaway framework αναπακεταρισμένο· Zeigarnik αποδυναμωμένο (2025 meta ratio 0.99), Ovsiankina αντέχει· gates προτεινόμενα με αιτιολόγηση· Wi-Fi αλυσίδα τίμια (MIT custom radio όχι router, CMU ίδιος χώρος, 802.11bf-2025)
- [x] Έρευνα παρεμφερών τεχνικών ολοκληρώθηκε: research/similar-techniques.md (14 τεχνικές, πίνακας σύγκρισης). Υιοθετούνται: Mayer signaling/coherence/contiguity+Sweller budget, Loewenstein gap+hook 0-3s, open-loop πειθαρχία+MrBeast re-engagements κλιμακωμένα, 12 principles υποσύνολο, Remotion scene_spec pattern. Απορρίπτονται pattern-interrupt μετρονόμος, cartoon principles, hype ποσοστά.
- [x] Code map ολοκληρώθηκε: research/code-map.md. ΚΡΙΣΙΜΟ: v6fixed ζει μόνο G:\storyloom-v6fix εκτός git (σκηνή +297/-105 vs F: HEAD 6fbf6bc)· encode μη αναπαραγώγιμο (make_ass.py λείπει, atempo -8% πουθενά στον κώδικα)· tokens διάσπαρτα στα shorts· visual alignment ανά shot όχι ανά λέξη· dopamine μόνο warnings long-form· hawk-eye ανύπαρκτο. Πρώτο βήμα v7: εισαγωγή G: delta στο repo με diff review.
- [x] Έρευνα Blender Skills/repos ολοκληρώθηκε: research/blender-skills-repos.md, 7 repos κατεβασμένα shallow στο ~/workspace/storyloom-v7/repos/ (blender-skills MIT 95 skills pattern-only, mcp-for-blender GPL πλέον, Blender Lab MCP επίσημο προτιμώμενο, motionmaxxing Apache pattern, cinecode MIT pattern, scenario-skills MIT επιλεκτικά, scenario plugin απόρριψη core)
- [x] Implementation expert ξεκίνησε: εισαγωγή G: delta, core v7 modules+gates+tests, νέο Wi-Fi script/φωνή ~180wpm χωρίς stretch, render lean, audit/REA/ASR, commit, report
- [x] Core v7 modules: storyloom/story_loops.py, visual_alignment.py, video_system_v7.py (storyloom-look v7.0.0 + lint), director.py (scene_spec + routing/patterns + license ledger)· tests/test_v7_core.py + test_v7_wifi.py, fixtures generic/unaligned/off-system/undirected FAIL· 24/24 tests PASS στο PC (μαζί v6/motivation regression)
- [x] G: delta εισήχθη σε work/shorts-v7/ (DIFF-REVIEW.md)· encode ανακατασκευάστηκε ως make_v7.make_ass + ffmpeg ASS burn, atempo καταργήθηκε
- [x] Wi-Fi v7 script 238 λέξεις, τίμια γεγονότα (MIT custom radio 1000x ασθενέστερο, CMU ίδιος χώρος, 802.11bf μετρήσεις)· φωνή Kokoro af_heart speed 1.225, μετρημένα 180,67 wpm από exact word marks, διάρκεια 79,933s με tail
- [x] Pre-render gates PASS: story_loops, visual_alignment, director, tokens_lint, motivation, gates_v7 με framing probe 23/23 εντός bands (κάμερες 01/07/17/21 διορθώθηκαν, G: reframing δεν είχε probe gate)
- [x] Ήχος PASS: -14,05 LUFS, TP -1,62 dBTP, 14 cues/6 bed states ξαναδεμένα σε anchors
- [x] Blender A/B: 4.5.15 lean TAA8 επαληθεύτηκε σε logs (PROFILE_JSON)· 5.3.1 FAIL scene build (human3d Action.fcurves), τεκμηριωμένα μένουμε 4.5.15
- [ ] Render 4 chunks lean (scheduled task StoryloomV7Render, frames G:\storyloom-v7\frames) — σε εξέλιξη
