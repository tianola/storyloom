# Recent work and updates — 2026-12-03

## Current production

- Canada/NEXCOL AI cyber episode authorized by user: Greek, fast pace, detailed mechanism, about eight minutes, event-first hook. Complete continuation instructions: `work/canada-ai-cyber/HANDOFF.md`.
- Created research ledger, 34-line script/claims, five chapters, episode metadata, shot mapping and 19-beat storyboard. Added local Greek Piper adapter and downloaded voice into ignored models storage.
- Latest official research changed the story: Dec. 2 update gives approximately 125,000 affected documents and 4,600 notified people/organizations. Updated relevant script lines, claims and opening storyboard. Regenerated the request and all WAVs: 472.78 s. Review wording and pronunciation before final production.
- Earlier pipeline run reached plan and failed for zero archive screen time. No archive file, video master or final review produced. Current QC/captions/lengths/brief are stale. Candidate media and rights caveats are recorded in the episode handoff.
- The episode's own duration target is 450–540 seconds (`episode.json:duration_target_seconds`); the house target in `workflow/style.json:script` is still 600–900 and was not changed. No automatic Greek routing was added to make_episode. The minimal voice license-manifest entry needs reconciliation with the expected manifest schema.

## Other local work preserved

Inventory inspected from current files; existence is not a quality review or completion claim.

| Work | Evidence/location |
| --- | --- |
| GPU explainer pilot | `work/explainer-pilot/inside-gpu.mp4`, Nov. 15 |
| Jensen regression fixture | `work/jensen-huang/jensen-huang.mp4`; old content/QC defects in .memory/STATE.md remain historical unresolved items |
| Flight animation iterations | `work/flight-clip/mario-flight-v10-loop-9x16.mp4` and small copy, Nov. 25; `tools/blender/flight_clip*.py`, `tools/flight_clip_audio*.py` |
| Scruff 2D and 3D experiments | `work/character-2d/scruff_2d.mp4`, `work/character-scruff/`, `work/scruff/scruff_drunk_walk.mp4`, `work/scruff-short/scruff_stagger.mp4`, Nov. 23 |
| Pose and tracing experiments | `work/hf-keys/`, `work/klad/`, `tools/hf_key_pose.py`, `tools/key_align.py`, `tools/klad_trace.py` |
| Sceven animation | `work/sceven-canvas/build_sceven_clip.py`, `work/sceven-stomp/build_sceven_stomp.py`, Nov. 24 |
| Local supporting assets | `assets/`, `tools/blender/assets/`, `workflow/characters/`, `tools/ai-models/`; inspect individually before staging |

## Repository and handoff

- Branch main, latest inspected commit 7f69b30 (plan_shots stage and planner notes). No commit or push made during this session.
- Existing tracked changes include .gitignore ignoring .env.local, Jensen look-pass metadata and shared style.json. Other untracked experiments predate this episode; preserve them. Never print or stage local credentials.
- Updated .memory/HANDOFF.md, STATE.md, PROJECT.md, production guide and completion-plan entry points. Historical notes remain with explicit dates.
- Next AI should start with .memory/HANDOFF.md and the episode handoff. Do not treat old green tests or stale QC reports as proof of the new episode's completion.

## Latest continuation — 2026-12-03

- This section supersedes earlier timing/staleness notes above. Numbers in narration are now spelled out, opening filler removed, and the short AI chapter merged into the preceding chapter (four chapters total).
- Fresh script gate: 34 lines, 1122 words, 475 estimated seconds, 10 verified claim IDs; zero errors and zero warnings. This checks structure and claim links, not independent fact accuracy or listening quality.
- Narration request voice metadata corrected to Piper; all 34 WAVs regenerated successfully. Actual duration: 471.43 seconds (7:51.43), 10395136 samples at 22050 Hz.
- Captions, word timings and 19 shot lengths regenerated from that manifest. Storyboard brief remains older. Planning again stopped on zero archive screen time. No render/master produced.
- Next production task is archival sourcing and editorial shot design, followed by updated storyboard/brief and rendering. Full listening/visual review remains required.

## Hook visual probe — 2026-12-03

- Blender 4.5.15 generated four half-resolution stills successfully under `work/canada-ai-cyber/qc/hook-stills/`: beat-01-013.png, -030.png, -048.png, -070.png. These are probes, not delivery renders.
- Visually inspected all four. Greek labels render legibly at fractions .13 and .48; .30 and .70 show the document without labels because label lifetimes stop at the current camera cut. No FRAMING findings printed. Blender emitted NodeSocket.default_value warnings but exited 0.
- Editorial limitation: the document scene is generic with black horizontal lines; it must not be presented as a genuine leaked document. A stronger hook should show the scale of affected documents and explicit source attribution. Reconcile label timing with speech; present render is not approved as final quality.
- No ongoing render process; both still commands exited. Archive sourcing remains the next production dependency.

## First acquired archive asset — 2026-12-03

- Downloaded and visually inspected `assets/archive/parliament-ottawa-2014.jpg` (3094×2321, 3,743,415 bytes), Tony Webster, July 26, 2014, CC BY 2.0. Wikimedia API evidence saved in `research/parliament-source-metadata.json`; attribution, digest and editorial restrictions in `research/acquired-media.json`.
- It depicts Parliament Hill, visitors and the Centennial Flame. Use only as dated location context; never suggest incident footage, an attack fire or involvement of visitors. Credit creator, link license and disclose modifications.
- Not assigned to timeline yet; archive.json remains empty and plan still cannot pass. Next: acquire further relevant evidence/context, design short insert timings, then populate the production rights ledger and archive records together with shots.

## First archive ingest completed — 2026-12-03

- Ottawa 2014 photo now assigned to u004 in shots.json and script/shots-hint.json. Production rights row written to assets/archive-licence.json and record to archive.json, including a terminating pan/zoom and keep_distinct treatment.
- Source resolution/ledger validation succeeded. rollout_render ingest exited 0 and produced renders/archive/ottawa-2014.mp4. ffprobe: 1920×1080, video only, 10.433008 s. Full clip playback has not yet been reviewed.
- Captions, word timing, shot lengths and storyboard brief refreshed after reassignment. Structural storyboard check reports only archive mix deficiencies: 10.4 s / 471.4 s (2.2%) and no archive insert in second act. There is no 20% archive floor any more — the contract's `min_share.archive` is 0.0 by owner decision 2026-11-17, and `archive.evidence` (depicts) is the gate that replaced the quota. Empty-archive status in earlier notes is superseded.
- Current insert is longer than the six-second rhythm recommendation; shorten via deliberate cut design before final delivery. Do not inflate other holds to meet archive share. Remaining assets and shot design are still needed.
