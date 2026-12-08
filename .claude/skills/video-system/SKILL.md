---
name: video-system
description: "Video system: name the look, fonts, colours, timing and every move per beat before generating anything, so output looks designed instead of generic. Use when planning a storyboard, writing a storyboard brief, or feeding plan_storyboard.py --ask-api."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Video system

Raw AI output is generic because it has no system. A named **video system** is what makes
output look designed: the look, the fonts, the colours, the timing, and every move, decided
once per episode and then applied to every beat. Source: the Keyframes reel
(@getkeyframes, 2026-12-05) and the motion-prompt reels (@uday.posia, 2026-11-30) in
`~/workspace/your_files/instagram-production-techniques.txt`. Keyframes itself is a paid
product: take the technique, never the purchase. Storyloom's free-only rule stands.

## When to use this skill

- Before writing a storyboard brief or running `plan_storyboard.py --ask-api`.
- When a beat, a render, or a graphic looks "fine but generic".
- When the owner asks for a different look for an episode.

Load together with `story-film` (story, beats, camera) and `antislop` (mode `during`).
This skill decides the **look**; `story-film` decides the **story**; neither replaces the other.

## The rule

No beat is planned, prompted, or rendered until the video system exists in writing.
A beat prompt that does not name the system is a generic prompt, and a generic prompt
produces generic frames. If the system is missing, write it first, in the episode folder,
before any planning call.

## The system, in one page

Write it as `work/<episode>/video-system.md`. One page, no more. Every field is mandatory;
"same as default" is not an answer. If a field has no deliberate choice, say so and pick
the house default from `workflow/style.json` instead of leaving it blank.

| Field | What to decide | Storyloom default / source of truth |
| --- | --- | --- |
| Look | One sentence: what the world feels like (lived-in 3D documentary, not a slide deck) | `story-film` world bible, `docs/research/story-not-slides.md` |
| Palette | Named colours with hex values, 2-3 core + 1 accent max | `workflow/style.json` `graphics.palette` (ink `#14181f`, paper `#f4efe6`, accent `#d9822b`, warm, cool, data_a, data_b, danger, mat). An episode look may override **palette entries only** |
| Type | Display / number / label / caption sizes as fractions of frame height | `workflow/style.json` `graphics.type` (display 0.20, number 0.10, label 0.06, caption 0.045); label and number never below the mobile floor (0.06 / 0.10) |
| Fonts | Named font files, one per tier | `workflow/style.json` `graphics.fonts` (Inter-Regular, Inter-Bold, InterDisplay-Bold in `tools/fonts`) |
| Motion language | Eases and settle behaviour, in words and in code | `workflow/style.json` `graphics.motion` (ease_in cubic_in, ease_out cubic_out, settle back_out); build stagger 0.08 s |
| Timing | Shot-length bands per shot kind, in seconds | `story-film` quick numbers: establishing wide 5-8 s, medium 3-5 s, dialogue single = line + 0.5 s, reaction 1.5-3 s, insert 1-2.5 s, montage cuts 1.2-2.6 s only in hook/tension |
| Camera | Speed limits and the hold after a move lands | `story-film`: no pan faster than a frame width per 7 s; push-in 8-15% over 4-8 s; hold 1-2 s after a move lands |
| Safe area | Margins every drawn pixel must respect | `workflow/style.json` `graphics.safe_margin_fraction` 0.05; full-frame backgrounds are the only exception |
| Sound | What a beat sounds like (room, hits, bed) | `tools/sound_design.py`; effects about 20 LU under the voice |
| What it is not | Two named looks this episode refuses (for example: purple-blue gradient, glassmorphism everywhere) | `antislop` Part 1 patterns; write the refusals down, do not assume them |

## Every move per beat

A beat is not "a camera move". A beat entry in the brief names, in order:

1. **The place and the person doing something** (from the world bible, never a bare room).
2. **The camera**: shot size, start and end framing, the motivated reason for the move
   (follow, reveal, push-in on emotion, pull-out on consequence). A move with no reason is
   a locked camera.
3. **The graphic, if any**: which primitive from `docs/graphics.md` (`tally`, `ratio_compare`,
   `timeline`, `map_plan`, `board`, `label`, `callout`, `lower_third`, `archive_mat`), its
   spec fields, and its build timing. Graphics draw from `workflow/style.json` tokens only;
   nothing else holds a colour, a size, or a margin.
4. **The text on screen, if any**: exact wording, type tier, and position. No label
   explaining what the picture should show.
5. **The sound cue**: cut hit, whoosh, pop, room tone, or silence, timed on a word.
6. **The exit**: what carries into the next beat (motion carry, not a hard cut to a static
   frame). See `motion-lint`.

Name the effect explicitly. The reels' repeated finding is that an AI will not add a
named effect unless asked for it by name: "glass shatter, silk page, flashlight mode,
pour scroll" (@ryannaghib) is the web-UI version of the same rule. In Storyloom terms:
name the primitive, the ease, the timing, and the move, or the planner will invent a
generic one.

## Feeding the system into plan_storyboard.py --ask-api

`tools/plan_storyboard.py --ask-api` plans through the Anthropic API
(`tools/claude_client.py`). The key is `ANTHROPIC_API_KEY` in the environment or in the
git-ignored `.env.local` at the repo root. Never put a key in code, in a prompt, or in a
committed file. The planner sends the scene catalog and the beat list; the system block is
cached, so repair rounds pay for it once.

1. Write `video-system.md` first (see the table above).
2. Run `python tools/plan_storyboard.py --episode work/<name> --brief` and read the
   generated `storyboard-brief.md`.
3. Paste the whole `video-system.md` into the brief, ahead of the beat list, as the
   governing look. Do not summarise it: the planner only follows what it can read.
4. Run `python tools/plan_storyboard.py --episode work/<name> --ask-api`.
   The planner makes up to 3 repair rounds (`--repairs`, default 3) and writes
   `storyboard.json` only when `problems()` reports zero errors. A rejected board lands
   in `storyboard-rejected.json` with its errors; fix the system or the beats, never
   loosen a gate to pass.
5. Run `python tools/plan_storyboard.py --episode work/<name> --check` afterwards.
   It also enforces the archive mix (at least 20% archive time, one insert per act)
   and archive evidence. Do not silently lower those thresholds.

If `--ask-api` is unavailable (no key, no network), the same brief is the handoff for a
human planner or for `--ask-cmd`. The system does not depend on the API; the API only
reads it.

## OKLCH gradients

Mix gradients in OKLCH, not sRGB, so the colour survives the midpoint
(`linear-gradient(in oklch, ...)`). Source: @designmotionhq, 2026-12-02. One-line fix,
applies wherever a gradient is drawn in code-built graphics. If a gradient midpoint
turns grey or muddy, this is the first thing to check.

## Worked example: canada-ai-cyber

Active episode: `work/canada-ai-cyber`, Greek, about 8 minutes, fast-paced mechanical
explainer, 19 beats. Its system, in brief: lived-in 3D world with the narrator on screen;
palette from `workflow/style.json` (ink/paper/accent), Inter type, label floor 0.06;
establishing wides 5-8 s, inserts 1-2.5 s; camera moves only on motivation, push-in
8-15% over 4-8 s; flow diagrams as `map_plan`-style schematics with `params.nodes`
(corrected in beat 01); numbers as `big_number` / `tally` graphics with the source tag,
never as bare on-screen digits. Archive inserts are short (6 s warning) and need a
deliberate cut design, because one utterance maps to one visual and utterances run
10-19 s. See `work/canada-ai-cyber/HANDOFF.md` for the current state.

## Non-negotiables

- **Free only.** No paid tool, asset, or service. Keyframes is the worked example of
  what to learn from and not buy. Keys in env / `.env.local`, never in code.
- **The system is written, not assumed.** An unwritten look is a generic look.
- **Tokens are the single source of truth.** A colour, size, or margin that lives
  anywhere except `workflow/style.json` is a bug waiting to happen.
- **Never loosen a QC gate to pass.** If the planner cannot satisfy the system and the
  gates together, the system or the beats are wrong, not the gates.
- **Facts first.** The system styles true claims; it never invents a claim, a number,
  or a testimonial to fill a beat. Every factual line cites `script/claims.json`
  (`story-film`).

## Checklist before planning

- [ ] `video-system.md` exists in the episode folder and every table field has a choice.
- [ ] Palette, type, fonts, motion, and margins match `workflow/style.json` (or name the
      palette-only override and its reason).
- [ ] Every beat names place, person, camera + reason, graphic + spec, on-screen text,
      sound cue, and exit.
- [ ] Two refused looks are named in writing.
- [ ] `storyboard-brief.md` carries the full system ahead of the beat list.
- [ ] After planning: `--check` passes, with no gate loosened.
