# Storyloom — Ιστορία από την αρχή (έως 2026-12-20)

Πηγή: memory-topic-storyloom.md (REPORTS/), αναφορές ανά φάση, git log (GIT-HISTORY.md).

## Αρχή: long-form documentary pipeline
- 10-stage pipeline (script/narration → render/assemble/QC), 18 επεισόδια, ενεργό canada-ai-cyber (AI/cyber στον Καναδά). Repo: F:\AI-PROJECTS\longform-explainer. Έξοδος ΕΝΑ video ανά run, English default, Greek μόνο με ρητή εντολή. Dashboard branch (20c84e1) unmerged.
- 2026-12-15 audit + εγκεκριμένο plan (REPORTS/storyloom-audit-2026-12-15.md, storyloom-plan-2026-12-15.md). Phase 0 backup F:\AI-PROJECTS\storyloom-phase0-backup-20261215. Phase 1-5: ffmpeg PATH fix, suite 1258 passed, merge english-master, archive gate by role, canada draft master 423.5s QC PASS, Greek master άθικτο. Commits 12d3d62, 4345a91, 8b3a1c2, 22c8b04. Push μπλοκαρισμένο (wincredman/no tty).

## Fern-grade rounds 2026-12-16
- Round 1: 28 Fern videos, branch fern-grade-redesign, draft 484.8s QC PASS. Round 2 (ίδια μέρα βράδυ): set dressing 20/20, Natural Earth map, word timing 34/34 WER 3.03%, 183 shots, draft 453.4s QC 0/0, tests 1325 passed. Αναφορές REPORTS/fern-*.

## Keyframes + REA + remake 2026-12-18
- Reverse-engineering getkeyframes.com: voice-first, word-locked continuous transformation ενός anchor scene, hard cuts ~0.5/min, 96% motion events ≤0.3s από word start. Αναφορά REPORTS/keyframes-storyloom-report-2026-12-18.md.
- Phase A/B: word-lock median 97ms, cuts 18.49/min, −14 LUFS, commits d6dbd34/ed1e13e/0dd773b.
- Authentic rea-video μπλοκαρίστηκε από runtime· χτίστηκε clean-room REA (RESEARCH/rea-tool/): 12 Keyframes videos, word-sync 96.95% ≤0.3s, 211 wpm, −14.23 LUFS.
- Remake (εντολή Θανάση): branch storyloom-remake, tag pre-remake-20261218, git-bundle backup 10.96GB, 222 files/41,964 lines deleted (REMOVED.md στο repo), unified core short+long, proof short Wi-Fi 72.1s QC PASS. Canada master απέτυχε νέο QC (3 stills >2s), δεν ξαναχτίστηκε.

## Max-quality + shorts v2/v3 2026-12-19
- Τέσσερα νέα topics (GPS, Radar, Webcam, QR) + Wi-Fi final· ready files only, καμία δημοσίευση. Κανόνας: ποιότητα/ορθότητα > ταχύτητα παντού.
- Gaps cycle: Blender 3D anchors και στα πέντε. Pause εντολή 05:35, resume αργότερα.
- v2 όλα PASS 09:44 (e81d327). Feedback Θανάση: narration ~10% αργότερα, 3D liked, όχι 2D circle/SFX, υπότιτλοι κάτω, περισσότερα motivated scenes, REA vs Keyframes.
- v3 delivered 13:36 (194.7 wpm, 28 shots), rollout στα άλλα τέσσερα previews πριν την κρίση του — disclosed 14:32, τίποτα published.
- 19:07 μόνιμη αρχή: κάθε κίνηση/cut/ήχος/visual με πραγματική deterministic εξηγήσιμη αιτία, ποτέ decorative random.

## v4 απόρριψη, v5, v6 2026-12-19 βράδυ – 2026-12-20 πρωί
- v4 (causal logic, 41 gates) delivered 21:11, απορρίφθηκε 22:04: pastel low-poly + circles, χάθηκε dark realistic 3D. Επιβεβαίωση: μόνο causal logic αλλάζει, τίποτα άλλο.
- v5 proof 20/12 (27b95f8, QC 24/24): καλύτερο αλλά physics/animation/framing faults, signal αόρατο. Απαιτήσεις: cinematic 3D signal, σωστό rig/physics, free-cloud render.
- v6 (6fbf6bc): Rigify rescale, IK foot planting 1.4mm, framing 23/23, τριπλό signal (volumetric/particles/ray tubes). Cloud: Kaggle/Modal, max-GPU ακυρώθηκε 04:45 — ίδιο PC profile, lean TAA8, parallel chunks, preserve free tiers.
- v6fixed delivered 09:30 20/12: 79.38s 1080×1920, narration −8% (atempo ×0.92 — αργότερα κρίθηκε παραβίαση never-time-stretch), −14.23 LUFS, 0 black frames. Η σκηνή ζούσε μόνο στο G:\storyloom-v6fix εκτός git (+297/−105 vs F:).

## v7: τέσσερα reels σε κώδικα 2026-12-20
- 09:37–09:44 Θανάσης έστειλε 4 Instagram reels (Kallaway Comprehension Maxxing, Dopamine Loop, Keyframes video system, Blender Skills) + εντολή έρευνας παρεμφερών τεχνικών, αντικατάσταση μόνο όπου χρειάζεται, προστασία καλών κομματιών, ένα Wi-Fi proof πρώτα.
- Έρευνα: RESEARCH/code-map.md, kallaway-dopamine.md, similar-techniques.md, blender-skills-repos.md.
- Υλοποίηση: core modules story_loops/visual_alignment/video_system_v7/director + license ledger, νέο script 238 λέξεων με τίμια γεγονότα (MIT custom radio, CMU ίδιος χώρος, 802.11bf-2025), Kokoro af_heart 180.67 wpm χωρίς time-stretch, cue-light naming-word events, lean TAA8 Blender 4.5.15 (5.3.1 A/B απέτυχε: Action.fcurves). Αναφορά: REPORTS/storyloom-v7-4reels-report-2026-12-20.md (μετά το proof).
- 10:14–10:20 εντολή πλήρους αρχειοθέτησης στο PC project (αυτό το archive) + καθαρισμού F: από project renders/MP4.
