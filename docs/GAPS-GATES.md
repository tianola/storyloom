# Gaps gates — narration / ASR / 3D / captions (19/12/2026)

Whole-project closure of the four open gaps from the max-quality cycle.
Rule (Θανάσης 03:01): quality over speed; anything that does not pass
measurement or visual check is redone, never shipped "with gaps".
Thresholds live in `storyloom/config.json` → `gates` (one source).

## Final profile contract

A short is **final** only when ALL of these pass on the finished master:

| Gate | Module | PASS | WARN | FAIL |
|---|---|---|---|---|
| QC reality | `storyloom.qc` | no findings | named warns | any error |
| Density | `storyloom.density` | all gaps | — | any gap |
| Narration speed | `storyloom.narration_speed` | ≥211 wpm, ≥100 words/30s, ≥21 words/6s | 205–211 wpm (blocks final) | <205 wpm or hook/30s floor missed |
| ASR intelligibility | `storyloom.asr_gate` | WER ≤8% | 8–12% (blocks final) | >12% |
| 3D presence | `storyloom.three_d_gate` | manifest + pixels | draft only | 2.5D-only output |
| Captions | `storyloom.captions` | caption tokens == script tokens | — | any dropped word |

CLI: `python -m storyloom.cli {narration-gate,asr-gate,3d-gate} ...`
(`--profile final` is default: WARN exits 1 for narration/ASR).

## Gap 1 — Blender 3D anchors

`workflow/blender_anchors.py` (Blender 4.5.15 vendored, Eevee, RX 580):
5 procedural anchors (router/gps/radar/webcam/qr), PBR node materials,
key/fill/rim/practical rig, camera parallax + DOF, anatomy that opens
(shell → internal → hidden `#d9822b`), set dressing fg/mg/bg,
micro-animation frames 1–90 @30fps, AgX with headroom for the shared
`storyloom.finish` pass. No external assets, no licences, free-first.

Render cost measured: 32 samples + raytracing = 2.40 s/frame (router),
90–150 min per full video sequence. **Hybrid (chosen, documented):**
render the 90-frame anchor sequence once per anchor, time-warp it onto
word timings (explode bound to trigger words, micro-animation ping-pong
in holds), composite captions/labels/hero/finish per frame in
`work/shorts-v2/make_v2.py`. Same anchor visual at anchor beats.
Long renders run as Scheduled Tasks (survive SSH disconnect).

Storyboard schema: every v2 line declares `anchor3d` + `anchor_state`
(closed/exploded/hidden) bound to its trigger word.

3D gate thresholds measured from the 5 anchor stills; the flat 2.5D
fixture (`python/fixtures/gaps/bad_25d_*`) FAILs 12/14 checks.

## Gap 2 — Narration speed

Kokoro `af_heart` re-voice at calibrated per-episode speed (duration
prediction changes, pitch does not: measured +0.09 semitones, no
chipmunk). Speed response above 1.335 is steep/stepped — never compute
speed linearly; synth → measure with the gate → adjust, with per-line
overrides for lines ASR breaks. Exact word marks from the same duration
tensor, 0 interpolated.

Measured: QR 195.1→212.8 wpm, Radar 199.7→211.6 (expert v2, verbatim);
Wi-Fi/GPS/Webcam re-voiced in the v2 round to clear the same gate.

## Gap 3 — ASR gate

faster-whisper `base.en` (free/local, MIT), per utterance on caption
cue timings, WER vs ground-truth script, documented normalization
(numbers/currency/Wi-Fi/spelling). Thresholds from the 5-master
measurement (2.87–9.64%): PASS ≤8, WARN 8–12, FAIL >12. Fixtures:
good 0.0% PASS, bad 90.9% FAIL (`STORYLOOM_ASR_FIXTURES=1`).

Proper-noun respellings: `storyloom/pronunciation.py` (+ evidence in
`pronunciation-fixes.json`). TTS input only, token count preserved,
captions keep correct spelling. Keep a respelling only if the gate
recovers the word; re-run the gate after every re-voice.

PC dependency: `pip install faster-whisper` in `.venv` (model downloads
once, then offline; module feeds float32 arrays, bypassing PyAV decode).

## Gap 4 — Git repair (done, warning stands)

Pack idx 32-bit offset overflow from a repack with a 5.1 GB blob;
repaired, `fsck --full --strict` exit 0, verified bundle backup.
**Do not run `git gc` / `git repack -a -d`** in this repo without an
fsck immediately after. Normal commits are safe. Backups on F: are
deleted only by Θανάσης's decision.

## Caption bug (found by Gap 3, fixed in core)

`wrapped[:2]` silently dropped the last word of 3 cues. Fixed in
`storyloom.captions` (split into consecutive cues, never truncate),
used by `storyloom/wifi.py`, `work/shorts-next4/make.py` and v2;
caption==script token test in `python/test_gaps_gates.py`.
