# Storyloom v6 — μεγαλύτερη επεξεργαστική ισχύς (έρευνα 2026-12-20)

## Βάση σύγκρισης (μετρημένα)
- PC Θανάση (Ryzen 7 5700X, 4 procs): 2191 καρέ / 84,2 λεπτά = **2,31 s/καρέ aggregate**.
- Modal πρώτο πέρασμα (16 containers × 8 procs = 128 workers, cpu=8 physical cores/container): 1071 καρέ / 41,5 λεπτά = **2,33 s/καρέ aggregate**, εκτ. κόστος $6,11 για μισό render.
- Συμπέρασμα: το bottleneck είναι CPU depsgraph evaluation ανά καρέ, όχι GPU. Περισσότεροι workers με ίδιο CPU/worker δεν κερδίζουν τίποτα.

## Modal: περισσότερη CPU ανά container
- Επίσημα: CPU-only max **64 physical cores / 336 GiB** ανά container· 1 physical core = 2 vCPU. Starter: 250 containers, **10 concurrent GPUs**, $30 credits/μήνα.
- Τιμές: CPU $0,04716/physical-core-ώρα, RAM $0,008/GiB-ώρα, T4 $0,59/ώρα. Χρέωση max(request, usage).
- Τρέχον shape: cpu=8, 8 procs → 1 core/proc, ~$1,16/container-ώρα.
- Προτεινόμενο test shape: **cpu=16, procs=8** (2 cores/proc) ή cpu=32/procs=16, RAM 48-64 GiB, 10 containers (όριο GPU concurrency). Κόστος ~$1,73/container-ώρα στο cpu=16. Αν ο χρόνος πέσει αναλογικά, το κόστος/render μένει παρόμοιο αλλά ο χρόνος μισός· αν όχι, πληρώνουμε παραπάνω για τίποτα — γι' αυτό πρώτα μικρό A/B ίδιων καρέ.
- CPU-only containers (χωρίς GPU) είναι φθηνότερα αλλά Eevee θέλει OpenGL/EGL· σε CPU-only θα πέσει σε software rendering (llvmpipe) και θα είναι αργότερο. Δεν προτείνεται για Eevee. Για Cycles CPU θα είχε νόημα, αλλά Cycles είναι άλλη συζήτηση ποιότητας/χρόνου.
- Με $30 credits και σημερινό κόστος ~$6-12/render, το Modal βγάζει ~3-5 renders/μήνα, όχι 60-90. Για 2-3/μέρα χρειάζεται κόστος ≤$0,33-0,50/render, δηλαδή ~20x φθηνότερο — μόνο με scene CPU optimization, όχι με περισσότερη αγορασμένη CPU.

## Kaggle
- Επίσημα specs: **4 CPU cores, 29 GB RAM**, 2×T4, ~30 GPU-ώρες/εβδομάδα, session έως 12h.
- Η CPU του Kaggle είναι λιγότερη από το PC (Ryzen 8 cores/16 threads). Δωρεάν, αλλά δεν είναι μεγαλύτερη ισχύς· κέρδος μόνο ότι το PC μένει ελεύθερο. Ουρές GPU παρατηρήθηκαν (36+ λεπτά queued).

## Render farms / εναλλακτικές
- **GarageFarm**: Eevee υποστηρίζεται, CPU nodes EPYC 32/64 cores, $25 trial credits (Blender page λέει $50, 33% έκπτωση Blender), CPU από $0,024/GHz-ώρα low priority. Trial αρκεί για πραγματική μέτρηση κόστους/χρόνου της σκηνής μας χωρίς δέσμευση.
- **RebusFarm**: Eevee, ~€25 trial, CPU 1,20 cent/GHz-ώρα.
- **Fox Renderfarm**: Eevee, $25 trial, CPU από ~$1,22/node-ώρα.
- **RenderStreet**: Eevee Next σε L40s $3-4,49/server-ώρα· One unlimited CPU $59,97/μήνα αλλά CPU=Cycles, Eevee πάει GPU on-demand. $1 trial 24h για One.
- **SheepIt**: δωρεάν community, Eevee υποστηρίζεται, points system· χρόνος απρόβλεπτος, project δημόσιο στους volunteers, όριο μεγέθους. Μόνο για μη επείγοντα.
- **Hetzner**: dedicated CCX 8 vCPU/32GB ~€118/μήνα, 16 vCPU ~€235/μήνα· AX42 Ryzen 7 PRO 8 cores/64GB €99/μήνα + setup. Μόνιμο κόστος, όχι credits· για 60-90 renders/μήνα βγαίνει ~€1-2/render αν η μηχανή δουλεύει συνεχώς, αλλά θέλει διαχείριση και Eevee χωρίς GPU = software rendering πρόβλημα. Δεν προτείνεται τώρα.

## Hybrid PC + cloud
- Μοίρασμα καρέ: PC μισά (~42 λεπτά) + Modal μισά παράλληλα (~42 λεπτά wall) = σύνολο ~42 λεπτά, κόστος μισό Modal (~$3-6). Κερδίζουμε 2x χρόνο, πληρώνουμε credits.
- PC + Kaggle: δωρεάν και τα δύο, χρόνος εξαρτάται από ουρά Kaggle και τα 4 cores του· πιθανό σύνολο 50-70 λεπτά αν δοθεί GPU αμέσως.
- Split CPU-στο-PC / GPU-στο-cloud ανά καρέ: μη πρακτικό (γεωμετρία ανά καρέ μέσω δικτύου, latency).

## Scene CPU optimization (η πραγματική λύση)
- Ήδη έγιναν: hide_viewport ανά πλάνο, shared mesh, cached RNA sets, skip αόρατων transforms.
- Επόμενα: bake/cache animation (Alembic/USD point cache για rig+particles), μείωση αντικειμένων/depsgraph nodes, apply_sec μέτρηση ανά πλάνο για να χτυπηθούν τα βαριά πλάνα, persistent data έλεγχος, λιγότερα volumetrics/particles όπου δεν φαίνονται.
- Στόχος: aggregate ≤0,5 s/καρέ. Τότε PC ~18 λεπτά, Modal κόστος πέφτει αναλογικά και τα credits κρατάνε μήνα για 2-3/μέρα.

## Πρόταση διαδρομής
1. Μικρό A/B Modal cpu=8 vs cpu=16 ίδιων καρέ (κόστος < $0,50) για να αποδειχθεί αν περισσότερη CPU/worker κερδίζει χρόνο.
2. Παράλληλα scene CPU optimization με apply_sec ανά πλάνο.
3. Trial GarageFarm/RebusFarm με πραγματική σκηνή για επαληθευμένο κόστος farm.
4. Hybrid PC+cloud ως ενδιάμεση λύση ταχύτητας.
5. Καμία αγορά/δέσμευση χωρίς μέτρηση.
