# Storyloom density system — whole-project upgrade (19/12/2026)

The 4 shorts (GPS blue dot, radar candy, first webcam coffee, QR car
factories) are proof of a system, not one-offs. Every future short AND long
episode inherits the same max-density contract automatically; QC cuts
anything below it. Quality over speed; no gap simplified away.

## Where it lives
- `storyloom/density.py` — the gate. Thresholds in one place (`CONTRACT`),
  mode-aware (short/long = config, same core). Reads declared storyboard
  vocabulary + measured master. Unmeasured = FAIL.
- `work/shorts-next4/engine.py` — dense procedural 2.5D renderer (authored
  720x1280, supersampled, downscaled): material textures (brushed metal,
  fabric weave, paper, wood, concrete, plastic, PCB, oil, candy, coffee,
  glass, leather), 3 depth layers with parallax camera, key/rim/practical
  lighting, contact shadows, floor reflection, themed set dressing
  (night city / warm lab / corridor / factory), anchor internal anatomy
  (exploded phone layers, satellite clock cavity, oven interior, magnetron
  cavities, clock gears, camera lens, QR raised modules), continuous
  micro-animations (particles, steam, LEDs, scan lines, conveyor, flicker,
  pulses), typography hierarchy (word-by-word captions, pinned labels with
  leader lines, count-up hero numbers), human scale (shaded hand, rim-lit
  figure), one shared finish (grade LUT + vignette + cycling grain).
- `work/shorts-next4/episodes.py` — episode data contract: script, trigger
  word, label, hero, anchor, overlays, sound cue per line; claims/sources/
  caveats per episode. New episode = new data entry, same engine.
- `work/shorts-next4/make.py` — pipeline: packaging -> Kokoro voice + exact
  duration-tensor word marks (tools/word_marks.py, sample-identical) ->
  storyboard events on trigger words -> render -> sound-first mix (3 bed
  acts, per-event synth hits on the trigger word, voice-envelope ducking)
  -> two-pass loudnorm -14 LUFS -> storyloom.qc + density gate -> contact
  sheet, 3 thumbnails, REA transcript, publish pack with licence ledger.
- `python/test_density_gate.py` — regression tests: dense short/long PASS,
  flat episode FAIL, unmeasured master FAIL, still/word-lock/loudness FAIL,
  packaging FAIL.

## The 9 gaps, as gates
1. Materials/textures — >=5 anchor kinds, procedural material tiles.
2. Depth/parallax/light/shadow/reflection — themed 3-layer set, practicals,
   contact shadows, floor sheen; dark-base measured.
3. Set dressing — >=10 distinct overlay/dressing elements.
4. Anchor anatomy/transformation — >=20% lines open/explode the anchor;
   anchor transforms, 0 hard cuts in shorts.
5. Micro-animations — measured max still <=2.0s on the master.
6. Typography — labels >=80% lines, >=2 hero numbers, word-by-word captions.
7. Sound hits — one declared hit per event, on the trigger word.
8. Human scale — >=15% lines hand/figure/scale.
9. Grade/grain/vignette/texture — one shared finish pass, every episode.
Plus: event density (>=15/min short, >=10/min long), word-lock median
<=160ms and >=80% within 0.3s (target <100ms/>=90%), -14 LUFS ±0.5,
TP <=-1.0 dBTP, packaging (title <=9 words, thumbnail <=3 words, sources).

## Long-form inheritance
Same `density.audit(..., mode="long")`, same engine primitives (anchors,
materials, set dressing, finish), same voice-first word-lock. Long differs
only by config thresholds (events/min, duration, canvas) per
storyloom-remake skill §3. Blender long beats obey the same declared
vocabulary (anchor/overlays/cue/label/hero per line) so the gate applies
unchanged; a long episode that is flat slides fails exactly like a short.

## Acceptance per episode
Visual: contact sheet + hook stills + thumbnail at 320px looked at.
Measured: qc-en.json (duration/wpm/words 6s+30s/events/word-sync/still/
dark/LUFS/TP) + density gaps all PASS + REA clean-room run on the draft.
Nothing is called done with a failed or unmeasured gap.

## Gaps gates (19/12/2026)

Density is now one of six final-profile gates — see `docs/GAPS-GATES.md`:
QC reality, density, narration speed (>=211 wpm), ASR WER (<=8%),
Blender 3D presence (cuts 2.5D-only), captions == script tokens.
WARN on narration/ASR blocks final. The density audit accepts a Blender
anchor manifest as measured evidence for materials/depth/set-dressing/
anatomy/human-scale (one transforming 3D anchor is the design); the
2.5D vocabulary path is unchanged for engine episodes.
