# Storyloom v13 Wi-Fi proof (ripple script / hook)

Base: v12-character-signal `ec030a2`, branch `v13-script-hook`.
ONLY script/voice/timing/captions change, plus the minimal
labels/HUD/anchors/gates that depend on the script. v12
animation, analytic signal field, visuals, realistic scales,
explainer zoom-in, sound design, bottom subtitles and the other
four shorts are protected intact. No publication, no merge, no
rollout without Thanasis's verdict on this Wi-Fi proof.

Thanasis verdict that drove v13: words confused, pauses/emphasis
missing, hook weak, Reels techniques not visible. Audit:
`archive/audit-script.md`; technical map: `archive/tech-map.md`.

## Script and voice

- Script: `script/script-en.txt`, exactly the approved final
  draft: 27 lines, 223 words. Hook question (line 1), ripple
  plant (line 2), ripple payoff (line 26), final control
  questions (line 27). One stable referent: ripple -> pattern.
- Voice: Kokoro `am_michael`, speed 1.00, no DSP, trim 80 ms,
  peak -1.5 dB (the sample Thanasis chose). Respellings are
  pronunciation only (CSI/MIT/IEEE/802.11bf letter/digit forms);
  marks and captions keep the exact script tokens.
- Sentence units, not paragraphs: a measured probe showed Kokoro
  gives only 50-100 ms between sentences inside a paragraph
  (ellipsis adds only ~50-140 ms). Each of the 49 sentences is
  synthesised as one unit and the pause after it is designed by
  joint (`voice_v13.PAUSES`): list fragments 140-180 ms, plain
  sentences 200-280, question hangs 280-380, reveals/turns
  420-560. Measured sentence gaps 155-726 ms.
- Voice result: 105.493 s, 126.9 wpm, sanity pass, ASR
  (base.en, per-utterance) WER 0.0: 0 substitutions, 0 deletions,
  0 insertions over 223 tokens. Intelligibility only;
  hook/naturalness are Thanasis's ear, never a metric claim.

## Script-dependent wiring (the only code changes)

- `beats_v13.ANCHOR_WORDS`: same anchor keys Blender/sound/gates
  consume, rebound to the new tokens; `p1_plant/p1_payoff` ->
  `ripple_plant/ripple_payoff`. Shot offsets unchanged except
  V7-22 (`sensor -8.20`) so the payoff opens on line 25.
- HUD: `RIPPLE JOURNEY %` (was P1), same stages/freeze/100% on
  `sensor`. 3D label: `RIPPLE` (was P1), same place, shots
  V7-01/V7-22 only.
- `v7_core.ACTING_KEYS`: the 25 hardcoded v12 times rebased to
  neighbouring anchors at the same relative offset; poses and
  intentions unchanged, all 54 keys now anchor-relative and
  monotonic under the new timing. Three hardcoded face beats in
  the Blender scene rebased the same way.
- Beat sheet / architecture / motivation / line visuals / QC
  strings updated to the ripple script (plant/payoff, loops,
  head fakes, re-hooks, number anchors without the old
  one-per-rib claim, presence-report function before the
  802.11bf name). Gate thresholds and waiver patterns unchanged.

## Pipeline

`voice_v13.py` (OUT `work/wifi-sensing-v13`, fixing the v11 OUT
trap) -> `make_v13.py --pre-render-only` (timing.json + gates)
-> Blender `--probe-framing` -> `make_v13.py --audio-only`
-> `render_v13.bat` (lean TAA8, 4 chunks, scheduled task,
`G:\storyloom-v13\frames`, 3190 frames) -> `make_v13.py
--frames G:\storyloom-v13\frames` (encode FULL 1080x1920 /
preview / contact / v12-vs-v13 side-by-side + QC: frame audit,
REA, ASR, captions == script, -14 LUFS, signal measurements).

Output: `work/wifi-sensing-v13/` (106.343 s video = voice
105.493 + 0.85 tail). Gate: Thanasis watching the FULL.
