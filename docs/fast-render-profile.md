# Fast render profile (draft)

The full render is slow: beat-01 of canada-ai-cyber (870 frames, 1920x1080)
took 1561.8 s (1.795 s/frame) on the PC (Ryzen 7 5700X, RX 580, Blender
4.5.15), so a whole episode is ~7 hours. The draft profile is the fast
preview: 1280x720, lite grade, 12 TAA samples, no ray tracing. It is opt-in
(`rollout_render.py --profile draft`); the full profile stays the default,
and only the full profile can pass the render-spec gate.

## Where the time goes (measured, not guessed)

Blender's own per-frame log for the full profile, steady-state frames of
beat-01 (frame 30: scene render 1.49 s, compositor stamp 0.06 s, whole frame
2.55 s; frame 400 of the full render: scene 0.95 s, compositor stamp 0.04 s,
whole frame 1.82 s):

- The scene render is the biggest stamped cost (~1.0-1.5 s/frame in the
  opening frames, ~0.95 s later in the beat).
- The compositor *stamp* is tiny (~0.05 s/frame). An earlier note in this
  repo claimed the compositor was 0.84 s of a 1.57 s frame (53%) — that does
  not match the log stamps and is corrected here: the grade's cost does not
  show up in the compositor stamp. It shows up in the ~1.0 s/frame between
  the compositor stamp and the frame total (GPU compositor drain, video
  encode of the graded frames, per-frame overhead), and it is real: turning
  the grade off saves 19% of wall time, the lite grade saves 38% (probes
  below). The replanned storyboard (beat-01 went from one long travel to 15
  explicit shots) costs ~nothing per frame: shots change camera keys, not
  per-frame work.
- The first 60 frames of the beat are heavier than the beat average (the
  full 60-frame probe runs 2.58 s/frame wall against the beat's 1.795 s/frame
  average), so probe numbers compare probes against each other, not against
  the whole-beat average.

## Probe results (PC, 60 frames, first 60 frames of beat-01, 2026-12-08)

Wall clock, same machine, same day, each probe a fresh Blender process:

| probe | what it changes | wall (60 fr) | s/frame | vs full |
|---|---|---|---|---|
| full | contract render (baseline) | 154.5 s | 2.575 | 1.00x |
| grade-off | `--grade off` | 125.1 s | 2.085 | 1.24x |
| grade-lite | `--grade lite` | 95.4 s | 1.590 | 1.62x |
| 720p | `SEMMELWEIS_720=1` | 72.7 s | 1.212 | 2.13x |
| taa12 | `--taa 12` | 112.8 s | 1.880 | 1.37x |
| no-rt | `--no-raytracing` | 93.2 s | 1.553 | 1.66x |
| draft | `--profile draft` (all four) | 14.1 s | 0.235 | 10.96x |

Per-frame totals from Blender's `Time:` lines (steady-state mean, frames
2-60): full 2.44 s, grade-off 1.94 s, grade-lite 1.45 s, 720p 1.11 s,
taa12 1.77 s, no-rt 1.46 s, draft 0.16 s. The levers are roughly
multiplicative on the scene render, which is why the combination is much
faster than any single lever. All seven probe mp4s verified with ffprobe
(60 frames each; draft at 1280x720, the rest at 1920x1080 except the 720p
probe).

## Full draft beat-01 (measured)

`python tools/rollout_render.py --episode work/canada-ai-cyber --profile draft
cost beat-01` on the PC, 2026-12-08 21:46 EET, cost file
`work/canada-ai-cyber/qc/cost-1280x720-draft.json`:

- 870 frames in **269.3 s → 0.310 s/frame** (full profile: 1561.8 s,
  1.795 s/frame) — **5.80x faster**. Whole episode at the draft rate:
  **72.6 min** (full: 421.0 min). The full-beat speedup (5.8x) is smaller
  than the 60-frame probe's 11x because the opening frames are the heaviest
  and the later frames of the beat are cheaper at any profile; the 5.8x is
  the number to plan with.
- The draft mp4 is `~/workspace/beat-01-fast.mp4` (3,618,798 bytes,
  1280x720, 29 s). Frame comparison against the full render
  (`~/workspace/beat-01-rework.mp4`, frames in
  `~/workspace/beat01-fast-compare/`), mean absolute grayscale difference:
  2 s: 11.1, 10 s: 11.0, 20 s: 14.1 (the rework-vs-old-render diffs were
  28-56, so the draft stays far closer to the full render than the full
  render is to the old look). Visually, at 20 s the draft is the same shot —
  same card, same gold highlight band, same camera push-in — just slightly
  brighter and flatter (no vignette darkening at the edges, no bloom glow)
  and slightly softer from the 720p upscale. The quality loss is exactly
  what the profile documents, nothing else.

## What the draft gives up

From `workflow/render_profiles.py`, per lever:

- 1280x720 is 2.25x fewer pixels than 1920x1080: a softer image; labels and
  HUD text drawn from the same fractions of frame height but with fewer
  pixels behind them. Fine on a laptop screen, not a master.
- Lite grade keeps the AgX view transform, the look and the colour balance /
  S-curve, but drops the bloom and the vignette: the frame is flatter,
  glowing things do not glow and the eye is not pulled to the middle.
- 12 TAA samples instead of 24: more shimmer and aliasing on moving edges,
  most visible on thin lines and text.
- No screen-space ray tracing and no fast GI: reflections and refraction
  read flatter, glass and glossy surfaces lose depth; the document/card
  scenes this episode is made of barely use either, which is why the lever
  is in the draft at all.

A draft render is a preview, not the contract look: its sidecar is flagged
`draft_render` by the render-spec gate, and only the full profile can pass
the gate. Re-render with the full profile for the master.
