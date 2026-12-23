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
python/      narration adapters (Kokoro default· ElevenLabs paid, μόνο με έγκριση) + tests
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
```

## Develop

```
python -m pytest -q python tests
ruff check python tools workflow storyloom --select F821,F811,E9 --exclude work
```

Ένα master ανά run, αγγλικά default, draft-first, full render μόνο μετά από
stills και έγκριση. Blender 4.5.15 LTS pinned. Χωρίς paid εργαλείο χωρίς
ρητή έγκριση του Θανάση.
