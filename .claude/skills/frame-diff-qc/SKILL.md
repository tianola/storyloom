---
name: frame-diff-qc
description: "Frame-diff QC loop: compare a short test still or beat against the storyboard reference, fix only the biggest difference, max 2-3 rounds. QC check only, never a full re-render, never loosen a gate. Use when a render looks wrong and you need to find what, exactly, is wrong."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Frame-diff QC

A render that "looks off" is not a finding. A render whose frames differ from the
reference in one named, measurable way is. This skill turns "looks wrong" into a loop:
compare, name the biggest difference, fix only that, repeat at most 2-3 times, then stop.

Sources: Reanimate (@songnotfoundd, 2026-11-25) and Craft Anything (@chase.h.ai,
2026-11-17) in `~/workspace/your_files/instagram-production-techniques.txt`. Both are
the same loop: rebuild the target, compare frame by frame (or pixel by pixel), fix the
biggest difference, repeat. Their headline claims (Reanimate 417/417 identical frames on
a Vercel toolbar test; Craft Anything 35,000 GitHub stars in two weeks) are **unverified
creator claims**: do not cite them as facts, and do not expect identical frames from a
Blender render. The loop is the technique; the numbers are not.

## When to use this skill

- A rendered beat or still differs from its storyboard reference and nobody can say how.
- A fix was applied and you need to prove it changed the right thing.
- A before/after pair exists (Storyloom already keeps these in `renders/<pass>/review/`).

Do not use it to judge whether a film is good. It answers "what changed", never
"is this worth watching". Story, pacing, and accuracy are judged by `story-film` review
passes and by watching the cut, not by a pixel diff.

## The loop

### 0. Freeze the reference

The reference is the storyboard still or the previous approved render for that beat,
at the same resolution, same frame, same camera. A diff against a moving target is
noise. Record: beat id, frame time, reference path, candidate path.

Storyloom already produces the inputs: `storyboard_beats.py --still` renders a still
for a beat, and `--check` builds a beat without rendering it. Framing reports land in
`renders/3d/<beat>.framing.json` and surface as `framing` warnings in QC.

### 1. Compare

Compare the candidate against the reference, frame by frame or still by still. Use
whatever comparison the situation supports, in this order of preference:

1. **Look at both, side by side, at full size.** The human eye is the first diff.
   Note what you see before measuring anything.
2. **Pixel/frame diff** where tooling exists (ffmpeg `psnr` / `ssim` filters, or a
   simple frame subtraction). Report the number and the region, not just the number:
   "PSNR 28 dB, worst region lower-left quadrant" is a finding; "PSNR 28 dB" is not.
3. **Structural checks that already exist**: `qc_episode.check_empty_shots`
   (edge share under 2%), `check_framing_reports`, `check_cut_detection`
   (picture/voice sync over 0.1 s per third is an error). A diff that contradicts an
   existing QC finding is suspect; trust the gate, re-check the diff.

Write the differences down as a ranked list, biggest first. "Biggest" means most
visible to a first-time viewer at normal playback size, not the largest pixel count.
A wrong face beats a wrong background; a cut-off label beats a dim corner.

### 2. Fix only the biggest difference

One round, one fix. The fix targets the top item on the list and nothing else. Do not
tidy neighbouring issues in the same round: bundled fixes make the next diff
unreadable, because you can no longer tell which change did what.

The fix itself follows the normal rules: edit the storyboard, the scene, or the spec
in source. Never patch rendered output, never hand-edit a frame to pass a diff, and
never edit a QC gate or threshold to make the diff pass.

### 3. Re-render the test only, and re-diff

Re-render **the test still or the single beat under test**, never the full episode and
never the full beat list. Then diff again against the same frozen reference.

- If the top difference is gone and nothing new appeared in the top three, the round
  worked. Go to step 1 with the new list.
- If a new difference appeared that is bigger than the one you fixed, revert the fix
  and reconsider: the fix was wrong, not the reference.
- If the list is now only differences a viewer would not notice at playback size,
  stop. Perfection is not the target; "indistinguishable at normal viewing" is.

### 4. Stop after 2-3 rounds

Hard cap: **2-3 rounds per beat**. The source reels say 2-5 rounds; Storyloom caps at
3, because a Blender beat costs minutes per render and each round re-renders the test.

When the cap is reached, one of these is true, and you must say which:

- **Good enough**: remaining differences are below viewer notice. Ship it, note the
  residual differences in the QC notes, move on.
- **Wrong reference**: the reference itself is stale (beats, timing, or narration
  changed since it was rendered). Re-freeze the reference from the current storyboard
  and start a fresh loop; the spent rounds do not count against the new loop.
- **Wrong approach**: the beat cannot be fixed by small deltas (wrong scene, wrong
  camera, wrong graphic). Stop diffing. Escalate to the owner with the ranked list:
  the diff has done its job by proving the beat needs rework, not repair.

Never run a fourth round "just to be sure". The cap exists because diminishing returns
are real and render time is finite.

## Rules

- **QC check only.** This skill produces findings and a ranked list. It does not
  approve a render, and it does not replace `make_episode --only qc` or the episode
  QC gates in `tools/qc_episode.py`.
- **Never re-render full beats to run a diff.** Test stills and single beats only.
  A full-episode render is a production run, not a diagnostic.
- **Never loosen a gate.** If the diff and a gate disagree, the gate wins until the
  owner says otherwise. `check_empty_shots`, `check_framing_reports`,
  `check_cut_detection`, and the script gates are not negotiable in a QC loop.
- **One Blender run at a time.** Never run two Blender / `make_episode` runs at
  once. A session interruption kills detached Blender too; after one, re-render only
  the missing beat, and check `qc/rollout-render.json` for the render pid before
  restarting.
- **Keep the evidence.** Before/after stills go in `renders/<pass>/review/`
  (the existing convention), with beat id and round number in the filename.
  A diff nobody can re-open later is not evidence.

## Worked example

Beat renders dark; the storyboard still is fine.

1. Freeze: `renders/3d/beat-01` still vs the storyboard `--still` for beat-01, same frame.
2. Diff: ranked list is (1) narrator's face 3 stops darker than reference, lower
   third of frame; (2) window glow missing; (3) floor slightly warmer.
3. Fix only (1): adjust the person key light for that beat (`light_people`).
4. Re-render the beat-01 still only, re-diff. (1) is gone; (2) is now top. Fix (2).
5. Re-render, re-diff. Remaining: (3), invisible at playback size. Stop after 2 rounds,
   note (3) in the QC notes, move on.

If round 2 had made the face darker instead of lighter, the fix would be reverted,
not iterated on.

## Checklist

- [ ] Reference frozen (beat, frame time, both paths recorded).
- [ ] Differences ranked, biggest first, in viewer-visible terms.
- [ ] One fix per round, targeting only the top difference.
- [ ] Re-render limited to the test still / single beat.
- [ ] Round count at or under 3, with the stop reason stated.
- [ ] No gate loosened, no rendered frame hand-edited, no full re-render run.
- [ ] Before/after stills saved under `renders/<pass>/review/`.
