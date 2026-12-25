# Storyloom

Ένας voice-first κινητήρας για documentary βίντεο, short-form (60–90s
vertical) και long-form, από τον ίδιο πυρήνα. Πρώτα φωνή και exact word
timing, μετά εικόνα δεμένη στη λέξη: μία πρόταση μία εικόνα, μία άγκυρα που
μεταμορφώνεται αντί για montage, γεγονός κάθε ~3s σε short, κανένα αδήλωτο
still πάνω από 2s, σκοτεινή βάση με ένα accent `#d9822b` για το αόρατο
στρώμα, ήχος template −14 LUFS, και μέτρηση word-lock/still/loudness στο
τελικό master πριν πιστευτεί οτιδήποτε.

Βάση: μελέτη Fern 2026-12-16, έρευνα Keyframes και REA clean-room
2026-12-18. Κρατάμε τεχνικές, ποτέ assets/branding/φωνή/μουσική τρίτων.
Το remake του 2026-12-18 έσβησε τα παλιά διπλά συστήματα· τι έφυγε και πώς
ανακτάται (tag `pre-remake-20261218`) είναι στο `REMOVED.md`.

## Διάβασε πρώτα

- `docs/DESIGN-BIBLE.md` — οι κανόνες παραγωγής και οι αριθμοί τους.
- `docs/ARCHITECTURE.md` — πυρήνας, backends, render paths.
- `storyloom/config.json` — modes short/long και όλα τα thresholds.

## Πυρήνας

```
storyloom/   config.json · voice · plan · moves · sound · packaging · qc · render · cli
workflow/    stage contract, house style (style.json), gates, storyboard, episode paths
tools/       make_episode orchestrator, Blender beats, assemble, QC tools, sourcing
python/      narration adapters (αγγλικά: ElevenLabs, Jon στα long και Mark στα reels· Kokoro τοπικά· ελληνικά: Piper) + tests
work/<ep>/   ένα φάκελος ανά επεισόδιο· media git-ignored· masters δεν διαγράφονται
```

## Χρήση

```powershell
python -m storyloom.cli modes
python -m storyloom.cli plan  --mode short --word-timing work/<ep>/word_timing-en.json --beat beat-01
python -m storyloom.cli smoke --mode short --word-timing work/<ep>/word_timing-en.json --beat beat-01 `
  --voice-wav work/<ep>/vo/full-audio-en.wav --out work/<ep>/short-draft.mp4
python -m storyloom.cli qc    --mode long  --video work/<ep>/<master>.mp4 `
  --word-timing work/<ep>/word_timing-en.json
python tools/make_episode.py --episode work/canada-ai-cyber-fern --dry-run

# short σε οποιοδήποτε θέμα: σενάριο από δωρεάν LLM, φωνή, 3D σκηνές, captions, ήχος, QC
python tools/make_short.py --topic "Why GPS needs relativity"        # draft 540x960
python tools/make_short.py --episode work/short-<slug> --final       # 1080x1920, αφού εγκριθεί το draft

# reel με κύβους που αλλάζουν σχήμα (στυλ AI FOR SAVAGES)· πρώτη φορά: npm install στο tools/cubes
# τι κάνουμε, τι όχι και όλα τα βήματα: .claude/skills/storyloom-reels/SKILL.md
python tools/make_reel.py --new work/reel-<slug>
python tools/make_reel.py --episode work/reel-paper-mill --draft
```

## Φωνές και ήχοι

Ο Θανάσης ενέκρινε στις 2026-12-24 δύο φωνές, 6 μουσικές και 46 εφέ, και απέρριψε όσα συνθέτει ο κώδικας.

- **Φωνές**: `voice` στο `workflow/style.json` (long) και `modes.short.builder.voice` στο
  `storyloom/config.json` (short). Το κλειδί είναι το `ELEVENLABS_API_KEY` στο `.env.local`. Οι
  προτάσεις διαβάζονται μαζί, ως 1.000 χαρακτήρες τη φορά, και κρατιούνται στο `vo/eleven-cache/`:
  αλλαγή σε μία πρόταση ξαναπληρώνει μόνο το δικό της κομμάτι.
- **Ήχοι**: `workflow/sound_pack.json` είναι ο κατάλογος. Τα αρχεία παίχτηκαν με τις βιβλιοθήκες του Θανάση
  και το repo είναι δημόσιο, άρα δεν μπαίνουν στο git: ζουν στο `assets/sound-pack/` στο PC.
  `python -m storyloom.sound_pack` λέει αν λείπει κάτι. Χωρίς αυτά το assemble σταματά.
- **Μουσική ανά κεφάλαιο**: γράψε `script/music-en.json`, π.χ. `{"u001": "opening", "u014": "comic"}`.
  Χωρίς αυτό: `opening` στην αρχή, `investigation` και `buildup` εναλλάξ, `epilogue` στο τέλος.
- **Παλιό επεισόδιο με τον παλιό ήχο**: `{"audio": {"source": "synth"}}` στο `episode.json`.

## Develop

```
python -m pytest -q python tests
ruff check python tools workflow storyloom --select F821,F811,E9 --exclude work
```

Ένα master ανά run, αγγλικά default, draft-first, full render μόνο μετά από
stills και έγκριση. Blender 4.5.15 LTS pinned. Χωρίς paid εργαλείο χωρίς
ρητή έγκριση του Θανάση (έχει εγκρίνει το ElevenLabs για φωνές).
