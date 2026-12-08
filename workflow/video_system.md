# The Storyloom video system (a clean-room Keyframes equivalent)

Keyframes is a paid product. This is not Keyframes, and nothing here copies it. What it is:
an original, open-source implementation of the public technique behind it, the one the
`@getkeyframes` reel (2026-12-05) and the motion-prompt libraries reel (`@uday.posia`)
describe in public: wrap AI output in a named "video system" (look, fonts, colours, timing,
every move per beat), because raw output with no system reads as generic. No Keyframes code
was read, downloaded or used, no Keyframes account exists here, and no paid library, model or
template is used or needed. The technique was taken from public information only: those two
reels, the motionmaxxing repo (Apache-2.0, 53 pro clips decoded into designer rules plus a
lint), and the techniques file.

## What it covers

- `workflow/video_system.json`: the reusable default system. Look and grade (fern-minimal),
  fonts (Inter, shipped in `tools/fonts/`), palette in hex and OKLCH, timing and easing,
  motion per element (titles, cards, lower-thirds, labels, transitions, camera moves) and a
  move per cut (travel, montage, steady).
- `workflow/video_system_canada_ai_cyber.json`: a complete example system for the active
  episode, `work/canada-ai-cyber` (Greek, about eight minutes). It reuses the default and
  only overrides the move per beat, for all 19 beats.
- `tools/video_system.py`: the generator, validator and lint. `generate_spec` turns a
  storyboard into a concrete per-beat motion spec (look, font, colours, timing, moves).
  `lint_storyboard` reports a beat with no defined look, font, colour, timing or move, and
  refuses a system file missing a required section. The lint reports only: it never edits
  anything, never triggers a render and is not wired into any QC gate, so it cannot loosen
  one.
- `tools/plan_storyboard.py --ask-api`: the planner now receives the video system text at
  the head of its cached system block, so a plan is drawn inside one look instead of
  inventing a fresh style per beat.
- `tools/assemble_episode.py`: the motion-carry checklist and the twelve animation
  principles, measured on the card frames themselves (see `python/test_card_motion.py`).

Use it:

```bash
python tools/video_system.py --episode work/canada-ai-cyber --check
python tools/video_system.py --episode work/canada-ai-cyber --out work/canada-ai-cyber/video-system-spec.json
python tools/plan_storyboard.py --episode work/X --ask-api   # the system is passed as context
```

A test beat can be rendered and assembled with the generated spec on the owner's PC later.
The spec is now wired into the render path — `tools/blender/video_system_apply.py` reads the
per-beat spec and applies look, palette, fonts, timing and camera moves to the Blender scene
(`tools/blender/storyboard_beats.py --video-system <spec>`, strict by default; see
`docs/qc-gates-replan.md` for the gates that verify the render actually applied it). The
OKLCH palette values were computed from the hex values in `workflow/style.json`; the gradient
syntax is documented in `docs/graphics-oklch-svg.md`.

## What it cannot reproduce

- Keyframes' proprietary models, templates and hosted rendering. Nothing here generates
  video from a prompt the way a hosted product does; the renders still come from Blender,
  ffmpeg and the Python stack already in the repo.
- Keyframes' motion library as a library: the moves here are the ones this repo already
  builds (the card scan sweep, the grow-from-origin card, the slow linear camera drift,
  the staged reveal), named and checked, not a purchased catalogue.
- Any look Keyframes ships as a preset. The look here is the house look (fern-minimal,
  `workflow/style.json`), not a copy of someone else's.

## Rules the system obeys

- Free only: open-source code, CC0/CC-BY assets, open weights, free tiers. No paid
  dependency was added.
- The style contract wins: where a move disagrees with `workflow/style.json` (camera
  ceiling, text budget, palette count), the contract wins and only the structure is kept.
- Documentary truth first: the system styles how a true thing is shown, it never invents
  the thing shown. Numbers still come from the claims ledger, and the script gate still
  refuses an unsourced line.
- Antislop, mode `during`: every technique here names its purpose in the file that defines
  it, and the numbers are measured (motion scores, OKLCH values computed from the hex) or
  marked unverified, never invented.
