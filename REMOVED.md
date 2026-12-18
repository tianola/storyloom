# REMOVED — Storyloom remake 2026-12-18

Εντολή Θανάση: redesign/recode/remake βάση Fern+Keyframes+REA, χωρίς
σκουπίδια παλιού κώδικα/λογικής· σβήνουμε ό,τι ξέραμε, κρατάμε ό,τι μάθαμε.

**Ανάκτηση:** κάθε διαγραφή ανακτάται από το tag `pre-remake-20261218`
(commit `0dd773b37f327013e112d78c71ddaf2444973deb`, HEAD του
`fern-grade-redesign` πριν το remake):
`git checkout pre-remake-20261218 -- <path>`.
Πλήρες backup εκτός repo:
`F:\AI-PROJECTS\longform-explainer-backup-pre-remake-20261218\`
(`repo-all.bundle` 10.961.312.727 bytes, `git bundle verify` OK, περιλαμβάνει
tag και stash refs· `status.txt`, `diff.patch`, `critical/` 32 αρχεία με
sha256 στο `BACKUP-MANIFEST.json`).

Δεν διαγράφηκαν: masters, ελληνικό master, episode data/claims, stashes,
αρχεία εκτός repo, untracked μεγάλα assets, dirty αρχεία που προϋπήρχαν.

Σύνολο: **222 αρχεία. 41.964 γραμμές** (μετρημένα στο tag).

## 1. TypeScript idle σύστημα — 70 αρχεία, 12.166 γραμμές

`src/`, `tests/`, `public/`, `package.json`, `package-lock.json`,
`tsconfig.json`, `topics/`, `tools/*.ts`, `tools/js/gsap.min.js`,
`tools/numbers.md`, `data/ui-verification/`, `.claude/launch.json`, node job
στο CI. Λόγος: δεύτερο pipeline (SVG/writer/ollama) idle από 2026-11-15 κατά
το ίδιο το παλιό README· ο πυρήνας είναι Python/Blender + `storyloom/`.

## 2. Πειράματα και one-offs — 41 αρχεία. 9.036 γραμμές

`tools/ai/` (Wan/VACE/SCAIL TPU), flight clips v1/v2 + audio, `tools/manim/`
+ test, studio2d/puppet2d/klad/scruff character + `workflow/characters/`,
hf_key_pose, v2v_probe, gpu_bench, gpu_identity,
verification_beat, key_align, frame_critic (paid vision critic),
`data/narration-smoke/`, create_package, download_blender,
ENHANCED-3D-TOOLKIT-REPORT, prep_emblem_texture, make_drunk_walk_clip.
Λόγος: κανένα δεν καλείται από το pipeline· ό,τι μάθαμε από αυτά ζει στο
design bible. Manim capability αφαιρέθηκε και από `workflow/capabilities.json`.

## 3. Διπλό 2D graphics σύστημα — 24 αρχεία, 3.227 γραμμές

`tools/graphics/` + 9 `python/test_graphics_*.py`. Λόγος: δεύτερο visual
σύστημα δίπλα σε Blender και `storyloom.render`. Το `card_lines` (credit
wrapping) μεταφέρθηκε αυτούσιο στο `tools/archive_ingest.py`.
`tools/edit/assemble.py:draw_graphic` πλέον αποτυγχάνει καθαρά: graphic/
archive-mat shots προ-ρεντάρονται (`storyloom.render`/Blender) και
δηλώνονται ως rendered source. Το Canada δεν χρησιμοποιεί graphic sources
(ελεγμένο σε storyboard/spec JSON).

## 4. Montage λογική — 2 αρχεία, 278 γραμμές + μετονομασία

`tools/qc_montage.py` + test. Το beat cut `montage` μετονομάστηκε σε
`transform` σε κώδικα, style, video system και Canada specs (αναγεννήθηκαν):
γρήγορες αλλαγές view στο hook μένουν, ως anchor-transform events, όχι ως
montage γέμισμα. Παλιά episode data με `"cut": "montage"` διαβάζονται ως
transform (legacy alias σε `workflow/storyboard.py`, `tools/video_system.py`,
`tools/assemble_episode.py`). `montage_burst` → `hook_burst`,
`cut_rhythm_no_montage` → `cut_rhythm_no_quick`,
`montage_beats_min` → `transform_beats_min`.

## 5. Παλιά docs/memory/plans/skills — 85 αρχεία, 17.257 γραμμές

`.memory/`, `.superpowers/`, `docs/superpowers/`, `docs/plans/`,
`docs/research/`, όλα τα παλιά `docs/*.md` εκτός `human3d-credits.md`
(licence), `antislop.md` + 5 antislop skills, 6 παλιά `.claude/skills/`
(story-film, video-system, frame-diff-qc, motion-lint, pre-ship-checklist,
remove-complexity-audit). Αντικατάσταση: `docs/DESIGN-BIBLE.md`,
`docs/ARCHITECTURE.md`, νέο README/CLAUDE.md, ένα skill
`.claude/skills/storyloom-remake/`.

## Κρατήθηκαν συνειδητά (audit, όχι αδράνεια)

- `tools/compose/` — ffmpeg argv builders που καλεί πραγματικά το
  `tools/edit/assemble.py` (επαναφέρθηκε μετά από έλεγχο bare imports).
- `tools/edit/legacy.py`, `to_cut.py` — adapters παλιών επεισοδίων σε cut
  list· χωρίς αυτά τα παλιά επεισόδια δεν διαβάζονται.
- `tools/manifest_report.py`, `tools/sourcing/` — rights/purchase ledger.
- `tools/asr_wer.py`, `qc_shot_continuity.py`, `qc_poster.py`,
  `qc_frame_diff.py`, `qc_render_spec.py` — μετρήσεις που ο πυρήνας δεν
  καλύπτει ακόμη (WER, continuity, poster, frame-diff, render spec).
- `tools/blender/techniques/transforms_probe.py` — probe του test_blender_transforms.
- `tools/pixel/` — cast sprites που χρησιμοποιεί το storyboard/Blender.
- `workflow/` stage contract, gates, style, storyboard, capabilities,
  skills/patterns registries — το συμβόλαιο που κρατάει το long-form
  pipeline συνεπές· οι αριθμοί του ελέγχονται απέναντι στον πυρήνα.
- Blender beats, assemble, rollout, archive ingest, narration (Kokoro
  default· ElevenLabs paid μόνο με έγκριση), fonts, assets manifests.
