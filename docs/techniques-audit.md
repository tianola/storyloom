# Techniques audit: what was deliberately NOT applied from the Instagram review

Source: `~/workspace/your_files/instagram-production-techniques.txt` (41 reels, Instagram
saved posts 2026-07-08 to 2026-12-08, account thanasyss, compiled 2026-12-08).
Applied from that review: five skills under `.claude/skills/` (`video-system`,
`frame-diff-qc`, `motion-lint`, `pre-ship-checklist`, `remove-complexity-audit`).
This document records what was deliberately **not** applied, and why.

## Standing rules

- **Free only.** Open-source software, CC0/CC-BY assets, open model weights, free tiers
  with no payment. Never suggest or set up anything paid.
- **Keys in env / `.env.local`, never in code.**
- **Never loosen a QC gate.** If a technique conflicts with a gate, the technique loses.
- **Every creator claim is unverified** unless this document says it was checked.
  View counts, percentages, token savings, prices, and star counts in the reels are
  things to test, not facts. Where a fact was verified by public web search on
  2026-12-08, the entry says so; everything else is marked UNVERIFIED.

## What was NOT applied

| Item (source reel) | Decision | Why |
| --- | --- | --- |
| Paid Keyframes product (@getkeyframes, 2026-12-05) | Technique taken, purchase NOT made. See "Keyframes and the clean-room equivalent" below. | Paid. Free-only rule. The named video-system technique is in `.claude/skills/video-system/SKILL.md`. |
| Godot-specific repos from the AAA list (@nick_saraev, 2026-12-04): Jolt Physics, Terrain3D, Voxel Tools, Recast Navigation | NOT applied | Godot-only (Godot plugins / Godot engine integrations). Storyloom is a Blender pipeline; these do not belong in it. The reel's other five repos were not evaluated individually here. Exception noted in the reel and kept: Effekseer is the most transferable (see below). |
| Effekseer (@nick_saraev, 2026-12-04) | NOT applied yet; transferable, not adopted | Particle-effects editor, MIT licence (verified 2026-12-08: tool and runtime MIT, sample effects CC0, from effekseer.github.io). Engine-agnostic, so unlike the Godot repos it could fit a Blender pipeline. Not adopted because no episode currently needs particle effects and no integration was designed. Revisit only with a concrete beat that needs it, with licence and attribution recorded. |
| FreeLLMAPI curl-piped-to-bash install (@darveloff, 2026-11-11) | NOT installed | Security risk: the documented install is `curl -fsSL https://freellmapi.co/install.sh \| bash` (verified 2026-12-08: this one-liner is in the project README). Never pipe a remote script to a shell without inspecting it first. The "unlimited free" / token-total claims are UNVERIFIED and inconsistent between sources (7.4B vs 10.1B tokens/month in different copies of the README). The router itself is MIT and the project states personal-experimentation scope with a paid ($19/yr, UNVERIFIED as a current price) live-catalog tier. Not needed: Storyloom's planner uses `tools/claude_client.py` with `ANTHROPIC_API_KEY` in env / `.env.local`. |
| "Loosen hard rules" tip, Fable 5.2 workflow (@sheni_icg, 2026-11-10) | REJECTED | Directly conflicts with Storyloom's standing rule never to loosen a QC gate. Recorded as a rejection in `.claude/skills/remove-complexity-audit/SKILL.md`. The rest of that reel (progressive disclosure, Claude Code Insights runs, auditing conflicting files, user stories) was applied in the same skill. |
| Unverified earnings/views claims | NOT cited, NOT used as evidence | Examples: $10,000/month game earnings (@godofprompt, 2026-11-23, Fable 5.2 RPG prompts); thumbnail CTR 2% to 4.7% (@oksitaine, 2026-11-13); token-saving percentages (about 50% savings, Opus input about 40x Haiku, @studyingwithjake / @gixeppe.bit); Reanimate 417/417 identical frames (@songnotfoundd); Craft Anything 35,000 GitHub stars in two weeks (@chase.h.ai); FreeLLMAPI token totals (above); Claude for Open Source 6 months of Claude Max/Ultra free, up to 10,000 spots (@auraguy.ai); motionmaxxing star counts (1.1k / 1.5k in the two reels). All UNVERIFIED. The techniques behind them (frame-diff loop, thumbnail readability at small size, model routing) were applied without the numbers. |
| Scenario 3D OS (@partnerinai, 2026-10-31) | NOT applied | Open-sourced 3D studio: 6 departments, 80 skills, Blender/Maya/ZBrush/Unreal/Unity/Godot/Roblox. Game-studio oriented (game-ready export, retopology, UV baking for games). Not a documentary pipeline, and adopting an 80-skill studio would be a new dependency, not a technique. UNVERIFIED: licence, repo state, and whether the Blender side works standalone were not checked. |
| Claude Code Game Studios (@sebastianhardy_, 2026-11-19) | NOT applied | 49 agents in director/lead/specialist tiers, Unreal/Godot connectors, claimed music in about 10 seconds and lip-sync faces. Game/Unreal/Godot-specific, not applicable to a Blender documentary pipeline. The transferable pattern (tiered specialist agents) is noted, not adopted: Storyloom's existing planner + subagent pattern already covers it. Music and lip-sync claims UNVERIFIED. |
| Clips Kitty (@max_onmac, 2026-11-18) | Trial ONLY after licence / local-only verification; NOT adopted | Free open-source clipping tool (finds best moments, vertical crops, captions). Not adopted yet because the licence picture is unsettled: the project site/README lists AGPL-3.0, while a December 2026 comparison claims Apache-2.0 since 5 December 2026. Both cannot be assumed; verify the licence file in the repo at the time of any trial. Also Windows-only with a local GPU and 16 GB RAM recommended (UNVERIFIED for current requirements), and built for stream VODs, not documentary episodes. Before any trial: confirm licence, confirm local-only operation (no upload), confirm it runs on the owner's machine. |
| Cinecode (@aiwithbibek, 2026-11-06) | Evaluated, NOT added as a dependency | Free skill (MIT licence verified 2026-12-08, repo `sarpstar/cinecode`): Claude Code/Cursor turns one idea into a finished film, every frame built in code in headless Chrome, script/sound/MP4. Needs Node 22+, Python, ffmpeg, Chrome. Directly relevant in principle (Storyloom already has Python/ffmpeg), but it is a parallel film pipeline, not a component of the Blender pipeline; adopting it would mean maintaining two ways to make a film. To trial: clone the skill into a scratch Claude Code session (not into this repo), build one short test film outside any episode folder, compare against a Blender beat for the same lines, and only then propose adoption. No trial run yet. |
| Klad (@githubsignals, 2026-11-13) | Evaluated, NOT added as a dependency; licence correction recorded | Painting app where human and coding agent share one canvas, strokes stay editable data, animates via keyframes, no image model. **Correction to the techniques file, verified 2026-12-08: Klad is NOT open source.** It is source-available under the PolyForm Internal Use License 1.0.0, free for personal use and for companies under 500,000 euros/year revenue; only the file format, CLI reference, docs/skill files, and `crates/client/` are MIT. It is macOS-first (builds and passes tests on Linux/Windows, per its README). To trial: build from source, confirm the revenue-cap terms cover this use, and test agent-painted storyboard art or pixel-art assets in a scratch folder. No trial run yet. Its editable-stroke idea (tweak one part without re-rolling) is noted, not adopted. |
| motionmaxxing (@dailyfindsdev, 2026-10-30; @github_god_eng, 2026-11-10) | Technique adapted, tool NOT added as a dependency | Open-source agent skill, Apache-2.0 (verified 2026-12-08, repo `Tejashmakwana/motionmaxxing`): 53 pro clips decoded into about 150 designer rules, lint catches corner labels/counters, gates G0-G5 must pass before shipping. Adapted as `.claude/skills/motion-lint/SKILL.md` (measured-motion rules, lint catches, gates, 12 animation principles, subtle documentary tone) with Storyloom's own numbers. NOT installed: the tool renders launch films from plain HTML via headless Chrome, which is a different pipeline from Blender, and its bundled GSAP runtime is under the GreenSock Standard License, not open source. Gates G1 and G4 are judged by eye even upstream. To trial the real tool: clone it into a scratch skill folder, run its mog check on a rendered motion-graphic test, and compare its gates against `motion-lint`. No trial run yet. |
| @remonbiz "rippers" reel (2026-11-21) | NOT a production technique; DO NOT USE | A reel about how people hack video games without AI; its narrative lists reverse-engineering tools including Cheat Engine, x64dbg, Frida, Ghidra, IDA Pro, and "asset rippers". This is hacking education, not a production technique. Do not use these tools on material without permission, and do not use ripped game assets in any episode. No other "rippers" match was found in the 75 reviewed posts. |

## Keyframes and the clean-room equivalent

**Paid Keyframes was NOT bought or used.** No Keyframes account, licence, download,
or output is in this repo, and none was consulted beyond the public technique in the
@getkeyframes reel (2026-12-05): wrap the AI in a named "video system" (look, fonts,
colours, timing, every move per beat), because raw AI output is generic.

A clean-room open-source equivalent is being built by another agent as a working
Storyloom component: a video-system schema plus generator/validator plus lint, with a
canada-ai-cyber example, in `workflow/`. That implementation is **original work
inspired only by the public technique** (the named video system, and public
motion-prompt material) from the @getkeyframes reel. It is not a copy of Keyframes'
proprietary code, models, or templates: no Keyframes code, model, template, or output
was available to copy, and none was used.

For what the equivalent covers versus what it cannot reproduce, its documentation
file is `workflow/video_system.md` (the path the component itself cites in
`tools/video_system.py` and in `workflow/video_system.json`). At the time this audit
was written (2026-12-08) that doc file did not yet exist in the repo, so the coverage
details below are read from the component files that do exist, and the
cannot-reproduce list stays **to-be-confirmed from `workflow/video_system.md`**
once it lands.

What exists in the repo now (built by another agent, not by this audit):

- `workflow/video_system.json`: the system file (look `fern-minimal`, palette in hex
  and OKLCH, fonts Inter in `tools/fonts`, timing, motion per element and per cut).
  Its own `why` field states it is an original Storyloom implementation of the public
  technique, not a copy of any paid product, using no paid library, model, or template.
- `workflow/video_system_canada_ai_cyber.json`: the canada-ai-cyber episode example.
- `tools/video_system.py`: `generate_spec` turns a storyboard into a concrete
  per-beat motion spec (look, font, colours, timing, moves per beat, resolved from
  the beat's cut and any per-beat override); `lint` reports beats missing a defined
  look, font, colour, timing, or move, and refuses a system file missing a required
  section. Per its docstring it never edits anything and is not wired into any QC
  gate, so it cannot loosen one.
- `python/test_video_system.py`: its tests.

What it cannot reproduce of the paid Keyframes product (its proprietary models,
templates, hosted rendering, and any other closed part) is to-be-confirmed from
`workflow/video_system.md`, since no component file seen states that list. If that
doc appears, read it instead of this paragraph.

What the equivalent must not become: a re-implementation of Keyframes' closed assets
from memory or from scraped output, a paid dependency in disguise, or a reason to
loosen a QC gate. The `video-system` skill and the component live under the same
rules as everything else here: free only, keys in env, gates intact.

## Also not applied (briefly, for completeness)

- **Model routing as a skill** (Opus plans, Sonnet executes, Haiku for subagents):
  noted as a cost practice in the techniques file, not written as a skill. Savings
  claims UNVERIFIED. The repo's planner already uses `STORYLOOM_CLAUDE_MODEL`
  (default `claude-opus-5-5` in `tools/claude_client.py`); changing model routing is
  an owner decision, not a technique to adopt silently.
- **Free SFX libraries** (@hugomxnning): Bencho (only 24 of 140+ sounds free),
  uisfx (900+ free), TypeUI (only 2 prompts per category free). Not applied: check
  the licence per sound before use; "free" tiers with small free slices are not
  free libraries.
- **Live clipping** (@aiverse.pranav), **TikTok Live bot** (@zerojsx_),
  **Krypt Marketo** (@yuhgoai), **Topcoat** (@peter_griffin_ai), **PhoneBox**
  (@frames.explains), **Patch play-test loop** (@yetilearnsai), **vibe-coding app
  stacks** (@ayoships): not episode production. PhoneBox (MIT, UNVERIFIED) is the
  only one with a plausible Storyloom use (a second screen for render monitoring)
  and was not trialled. Patch is Windows-only for now, Mac on a waitlist
  (UNVERIFIED); a passed play-test means it runs, not that it is fun.
- **Anthropic "Claude for Open Source"** (@auraguy.ai): claimed 6 months of Claude
  Max/Ultra free for qualifying maintainers. UNVERIFIED; verify eligibility on
  Anthropic's official page before acting. Not a technique, and no application was made.
- **Dashboard cleanup reel** (@griffinwooldridge1, 2026-11-17): applies to the
  Storyloom dashboard just built, not to episode creation. Noted, not applied here.
- **Storytelling frameworks** (Illusion of Novelty, Dopamine Addiction Loop,
  thumbnail CTR): checklists per beat, not replacements for documentary truth.
  Facts first; the frameworks were not written into `story-film`, which already
  carries the Fern/Veritasium beat structure. Thumbnail readability at actual small
  size applies to episode posters and is noted for the poster step, not adopted as
  a gate.
- **OKLCH gradients** (@designmotionhq) and **name the effect explicitly**
  (@ryannaghib): applied inside `video-system`, not as separate items.
- **Unlimited SVG Works** (@gitfinds.dev): local GPU photo-to-SVG, 2048px. Not
  applied; no episode needs it yet, and the tool itself was not verified
  (licence, repo, and local-only operation UNVERIFIED).

## Verification log (2026-12-08)

- motionmaxxing: Apache-2.0, 53 clips / about 150 rules, gates G0-G5, lint G5,
  GSAP under GreenSock Standard License, G1/G4 judged by eye. Verified via
  `github.com/Tejashmakwana/motionmaxxing` and independent reviews.
- Cinecode: MIT, Node 22+ / Python / ffmpeg / Chrome, headless-Chrome frames.
  Verified via `github.com/sarpstar/cinecode`.
- Klad: source-available, PolyForm Internal Use 1.0.0, 500,000 euro revenue cap;
  format/docs/skills MIT only; macOS-first. Verified via
  `github.com/klad-app/klad`. Corrects the techniques file's "open-source" label.
- FreeLLMAPI: curl-piped-to-bash install confirmed in README; MIT router;
  personal-experimentation scope; paid live-catalog tier; token totals differ
  between README copies (7.4B vs 10.1B). Verified via
  `github.com/tashfeenahmed/freellmapi` / `github.com/Pendia/FreeLLMAPI`.
- Effekseer: MIT tool/runtime, CC0 sample effects. Verified via effekseer.github.io.
- Clips Kitty: licence unsettled (AGPL-3.0 in repo/site vs Apache-2.0 since
  5 Dec 2026 claimed by a comparison). Verified as conflicting; do not assume either.
- Everything else in the table above is as stated in the techniques file, marked
  UNVERIFIED where the file itself marks it so, and no further check was run.
