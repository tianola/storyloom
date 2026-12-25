# Storyloom — Αρχιτεκτονική (remake)

```
έρευνα/claims → script → φωνή → exact word timing → PLAN → render → assemble → QC μέτρηση
                                                    │         │
                                          storyloom/ (πυρήνας) │
                                          ├─ config.json  modes short/long, αριθμοί
                                          ├─ voice.py     λέξεις = ρολόι, hook budget
                                          ├─ plan.py      μία πρόταση μία εικόνα, άγκυρα
                                          ├─ moves.py     presets αριθμητικά, easing
                                          ├─ sound.py     cue sheet, −14 LUFS template
                                          ├─ packaging.py τίτλος/thumbnail/promise
                                          ├─ qc.py        REA μέτρηση master + gate
                                          ├─ render.py    anchor renderer (short/smoke)
                                          └─ cli.py       modes|plan|qc|smoke
render backends (υπάρχοντα, δουλεύουν):
  long-form  tools/blender/ + tools/rollout_render.py + tools/assemble_episode.py
             orchestrated από tools/make_episode.py, contract workflow/stage_contract.py,
             house style workflow/style.json (accent cross-check με τον πυρήνα)
  short-form tools/make_short.py: ίδια 3D σκηνικά με το long-form σε κάθετο καμβά (profiles short, short-draft),
             captions_v3, storyloom.qc· storyloom.render (Pillow/ffmpeg) μένει για smoke
  reel       tools/make_reel.py + tools/cubes/ (WebGL σε Chromium): ένα σύννεφο κύβων που αλλάζει σχήμα πάνω
             στη λέξη, χωρίς κοπές. Κάθε reel έχει δικό του reel.js, δες work/reel-paper-mill
             και το skill storyloom-reels. Κοινά κομμάτια: tools/cubes/kit.js, αρχή: tools/cubes/starter/
  ήχος       storyloom/sound_pack.py: εγκεκριμένη μουσική και εφέ και για τα δύο, κατάλογος
             workflow/sound_pack.json· το long βάζει μουσική ανά κεφάλαιο, το short μόνο εφέ
```

## Γιατί έτσι

Ο πυρήνας είναι ο εγκέφαλος σχεδιασμού και QC· τα backends είναι χέρια.
Ένα mode αλλάζει αριθμούς στο `config.json`, όχι κώδικα. Το accent του
πυρήνα ελέγχεται απέναντι στο `workflow/style.json` σε κάθε CLI run· drift
είναι error, όχι warning. Κάθε διαγραφή παλιού συστήματος είναι στο
`REMOVED.md` με ανάκτηση από το tag `pre-remake-20261218`.

## Render paths

```powershell
# Short-form draft (60-90s): φωνή πρώτα, μετά plan+render+QC σε ένα beat/ολόκληρο
python -m storyloom.cli plan  --mode short --word-timing work/<ep>/word_timing-en.json --beat beat-01
python -m storyloom.cli smoke --mode short --word-timing work/<ep>/word_timing-en.json --beat beat-01 `
  --voice-wav work/<ep>/vo/full-audio-en.wav --label "OTTAWA · DEC 2" `
  --count-target 125000 --count-word thousand --out work/<ep>/short-draft.mp4
python -m storyloom.cli qc    --mode short --video work/<ep>/short-draft.mp4 `
  --word-timing work/<ep>/word_timing-en.json --beat beat-01

# Long-form Canada: sample beat πρώτα, μετά rebuild draft, QC στο master
python tools/make_episode.py --episode work/canada-ai-cyber-fern --dry-run
python -m storyloom.cli qc --mode long --video work/canada-ai-cyber-fern/canada-ai-cyber-fern-en.mp4 `
  --word-timing work/canada-ai-cyber-fern/word_timing-en.json
```

Μακρές δουλειές στο PC τρέχουν ως Scheduled Task· detached SSH σκοτώνεται.
Draft-first πάντα· full 1920×1080 μόνο μετά από stills και έγκριση Θανάση.
Χωρίς push/merge και χωρίς paid εργαλείο χωρίς ρητή έγκριση.
