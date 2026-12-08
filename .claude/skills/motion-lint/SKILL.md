---
name: motion-lint
description: "Motion lint and gate: measured motion rules, a lint that catches motion that appears from nowhere and page-chrome artefacts, and gates that must pass before shipping. Use when reviewing rendered motion, a cut, or a storyboard's camera and graphic moves."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Motion lint

Motion is either measured or it is decoration. This skill is the motion half of the
video system: a lint that catches bad motion, and gates that must pass before a film
ships. It adapts the motionmaxxing approach to Storyloom's Blender pipeline without
adding motionmaxxing (or any other tool) as a dependency.

Source: motionmaxxing (@dailyfindsdev, 2026-10-30; @github_god_eng, 2026-11-10) in
`~/workspace/your_files/instagram-production-techniques.txt`. Verified 2026-12-08:
`Tejashmakwana/motionmaxxing` is Apache-2.0, built from 53 professional motion moments
decoded into about 150 designer rules, with scripted gates G0-G5 and a lint (`lint.mjs`)
that fails page chrome as G5. Its star counts in the reels (1.1k, 1.5k) are unverified
creator claims; the repo's own numbers have moved since and are not cited here. Two
caveats from the verification matter for Storyloom: the bundled GSAP runtime is under
the GreenSock Standard License, not open source, and gates G1 and G4 are judged by eye,
not by script. This skill takes the measured-rules idea and the lint/gate shape, not the
code. Nothing is installed, vendored, or copied.

Related: `video-system` (the look the motion serves), `frame-diff-qc` (how to compare
a fix against a reference), `story-film` (camera motivation and shot lengths).

## The principle: motion carries, it never appears

From @theglidestudio (2026-11-15): a tapped card grows into its detail page and shrinks
back; menus start at the button; nothing just appears, everything comes from somewhere.
In Storyloom terms:

- Every element on screen arrives from somewhere visible: it grows, slides, or fades
  in from a named origin (a person, a card, an edge), never from nowhere.
- Every element leaves the same way: it shrinks back, slides out to a named destination,
  or hands off to the next shot. A cut is a handoff, not a disappearance.
- A transition is a **motion carry**: the moving thing in shot A is the thing that
  lands in shot B, or the camera move that ends shot A is the move that opens shot B.
  A cut that lands on a static frame with no carried motion is a failed transition.
- The narrator, the speaker, and the thing being explained are never in two places at
  once. If the camera moves to a graphic, the graphic builds from the point the camera
  lands on.

If a move has no origin, no destination, and no reason, lock the camera. A locked frame
with something changing inside it beats a drifting frame every time (`story-film`).

## Measured motion rules

These are the numbers this skill enforces. They come from `story-film` quick numbers
and `workflow/style.json`; where motionmaxxing measured a different number for web
launch films, the Storyloom number wins, because this is a documentary, not a launch
film. Do not import motionmaxxing's launch-film timings (median move 10 frames,
end-card caps) as if they were documentary timings.

| Rule | Measure | Source |
| --- | --- | --- |
| No pan faster than a frame width per 7 s | camera speed | `story-film` |
| Push-in 8-15% over 4-8 s | camera move | `story-film` |
| Hold 1-2 s after a move lands | settle | `story-film` |
| Establishing wide 5-8 s, medium 3-5 s, reaction 1.5-3 s, insert 1-2.5 s | shot length | `story-film` |
| Montage cuts 1.2-2.6 s, hook/tension only | shot length | `story-film` |
| Graphic build stagger 0.08 s | build timing | `workflow/style.json` |
| Eases: ease_in cubic_in, ease_out cubic_out, settle back_out | easing | `workflow/style.json` |
| Text on screen at label tier or above (0.06 of frame height minimum) | legibility | `workflow/style.json` mobile floor |
| Archive stills: 6 s warning, never padded to fill an utterance | archive rhythm | `work/canada-ai-cyber/HANDOFF.md`, QC `check_archival_rhythm` |
| No run of flat frames with nothing changing in a held shot | empty-shot rule | QC `check_empty_shots` (edge share under 2%) |

A move that cannot state its duration, its ease, and its origin and destination in one
line is not a measured move. Write it down or cut it.

## The lint: what it catches

Run this as a review pass over a storyboard, a contact sheet, or a rendered beat.
Each catch names the shot, the timestamp, and the rule. A lint finding is a finding,
not a verdict: the reviewer decides whether it matters, the lint only makes sure it
was seen.

**Motion that appears from nowhere**

- An element (label, card, number, person) visible in a frame with no arrival in the
  frames before it: no build, no slide, no fade from a named origin.
- A camera move that starts mid-flight: the first frame of a shot is already moving
  with no established starting frame.
- A graphic whose build starts before the camera has landed on it.

**Page chrome (adapted from motionmaxxing G5)**

Motionmaxxing's lint fails corner labels, counters, timecodes, progress bars, and
left-headline/right-media deck layouts in launch films. In a documentary the
equivalents are:

- A label or counter parked in a corner of the frame (date stamps excepted when they
  are the documented `date_stamp` primitive in its top-left slot).
- A "02 / SPEAK"-style counter, a timecode, or a progress bar burned into the picture.
- A held left-aligned headline beside right-side media: a slide-deck layout, not a film
  frame. Explanations happen in one held, motivated move (`story-film`).
- A kicker or eyebrow label above a headline that repeats what the headline says.
- A brand mark, episode title, or watermark sitting in a corner for the whole beat.

**Dead motion**

- A drift or slow push with nothing changing in the frame (fails the empty-shot rule
  in spirit even if edge share passes).
- A move that ends before its subject arrives, or starts after its subject leaves.
- Two moves fighting: camera pans while a graphic builds while a person walks, with no
  single focal point. One focal point per screen (`antislop` liveliness levers).

**Tone breaks**

- Bounce, elastic, or overshoot eases on documentary content. The settle ease is
  `back_out` in the tokens; use it sparingly, on graphics, never on people or camera.
- Motion faster than the narration it accompanies: the picture must never outrun the
  words. Spoken pace is 150-175 words a minute; a cut every 1.2 s under a slow line is
  a mismatch, not energy.

## The 12 classic animation principles, documentary checklist

Source: @charles.unemployed (2026-11-12). The twelve, applied with a subtle
documentary tone. "Subtle" is the operative word: these are seasoning, not the meal.
A documentary that squashes and stretches its narrator is a cartoon.

| Principle | Documentary application | Check |
| --- | --- | --- |
| Squash and stretch | Almost never on people. Only on graphic builds (a tally mark landing, a card settling), and only via the `back_out` settle | No visible squash on a person or a face |
| Anticipation | A small move before the big one: the narrator glances before turning; a hand lifts before pointing | The big move is never a surprise |
| Staging | One focal point per frame; the speaker is the brightest element, shown half a second before they speak | `story-film` "who is talking?" rule |
| Straight ahead vs pose to pose | Key poses planned per beat (storyboard), in-betweens eased; no unplanned drift between keys | Every key has a reason in the beat |
| Follow-through and overlapping action | Hair, cloth, a held object settle a beat after the body stops; the camera settles after the subject does | Nothing stops dead on the same frame |
| Slow in and slow out | Every move eases in and out (cubic_in / cubic_out); nothing moves at constant speed except a deliberate tracking move | No linear moves without a stated reason |
| Arcs | Hands, heads, and camera moves follow arcs, not straight lines, where the path is visible | No robotic straight-line hand paths |
| Secondary action | Listeners react (nod, turn, blink) while the speaker speaks; background life continues (3-5 extras with tasks per wide) | No frozen background in a wide |
| Timing | Shot lengths from the table above; a move's duration matches its importance | No 1.2 s move carrying a 10 s idea |
| Exaggeration | Used only for clarity, never for comedy: a slightly larger gesture on the key word, a slightly longer hold on the reveal | Exaggeration a viewer would notice as exaggeration fails |
| Solid drawing | Forms hold volume through a move; no limb or object flattens, stretches, or intersects | Check the contact sheet, not just the keyframes |
| Appeal | The frame is worth looking at: composition, light, and a lived-in set, not just a correct move | The mute test: does the picture alone hold attention? |

## Gates that must pass before shipping

These gates are **advisory** until the owner promotes them. They do not replace, weaken,
or override any existing QC gate in `tools/qc_episode.py` or `tools/qc_script.py`.
A motion-lint PASS never excuses a QC FAIL, and a QC PASS never excuses a motion-lint
finding the reviewer judged real. If the two disagree, say so in the QC notes and let
the owner decide.

- **M0 Motion exists where claimed.** Every beat that claims a move has one; every
  beat that claims stillness has none. (By eye, on the storyboard and the render.)
- **M1 Nothing appears from nowhere.** No element, camera move, or graphic without a
  named origin and destination. (Lint pass above.)
- **M2 No page chrome.** No corner labels/counters, timecodes, progress bars, or
  deck layouts in the picture. (Lint pass above.)
- **M3 Measured motion.** Every move states duration, ease, origin, and destination;
  durations sit inside the table above. (Storyboard review.)
- **M4 One focal point.** One hero per frame; two panels only if one clearly dominates
  or the camera moves between them. (By eye, on the contact sheet.)
- **M5 No dead frames.** No held shot where nothing changes; no drift that ignores
  the shot length. (QC `check_empty_shots` and `check_slow_shots` already cover the
  measurable half; the reviewer covers the rest.)
- **M6 Tone.** No bounce/elastic eases on documentary content; no motion faster than
  the narration. (By eye and ear, watching the cut with sound.)

Report as `M0 PASS/FAIL: <evidence, shot + timestamp>`, one line per gate. A FAIL
names the shot and the fix; a PASS names what was checked. "Looked fine" is not evidence.

## Non-negotiables

- **Never loosen a QC gate.** If motion-lint and a QC gate conflict, the QC gate wins
  and the conflict is reported, not resolved by editing a threshold.
- **Subtle documentary tone.** The 12 principles are a checklist, not a licence to
  cartoonise. When in doubt, less motion.
- **This skill adds no dependency.** No motionmaxxing install, no vendored GSAP, no new
  tool. The lint is a review pass run by the agent (and, later, by a script if the
  owner asks for one); the gates are words in a report until the owner promotes them
  to code.
- **One Blender run at a time.** Lint findings are fixed in source and re-rendered as
  test stills or single beats (`frame-diff-qc`), never by re-rendering the episode to
  check a hunch.

## Checklist

- [ ] Every move in the beat states duration, ease, origin, destination, and reason.
- [ ] Lint pass run: nothing appears from nowhere, no page chrome, no dead motion.
- [ ] 12-principles checklist run, with the documentary-tone column answered.
- [ ] Gates M0-M6 reported one line each, with shot + timestamp evidence.
- [ ] No QC gate loosened; any conflict with QC reported, not silently resolved.
- [ ] Fixes re-checked on a test still / single beat, not a full re-render.
