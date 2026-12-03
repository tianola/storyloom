# HANDOFF — 2026-12-03

- Read `.memory/PROJECT.md`, the newest section of `.memory/STATE.md`, `docs/RECENT-UPDATES.md`, then `work/canada-ai-cyber/HANDOFF.md`.
- Current authorized production: Greek, fast paced, roughly eight minutes, detailed mechanical explainer inspired by Fern. Topic: Canadian government/NEXCOL intrusion involving suspected AI-enabled tools. User approved proceeding and then requested this documentation handoff.
- Episode root: `F:/AI-PROJECTS/longform-explainer/work/canada-ai-cyber`. Latest narration: 34 WAVs, 22050 Hz mono, 472.78 seconds (7:52.78). No completed video master.
- Most recent work updated the script with the official Dec. 2 report of about 125,000 affected documents and 4,600 affected individuals/organizations. Request JSON and Piper WAVs were regenerated. Captions, timings, shot lengths, brief and QC still describe the earlier revision.
- Next: speech-safe numbers and a fresh script gate, synchronize Greek narration/timings, source and document genuine archival material, revise shot assignments/storyboard, then ingest/render/assemble/QC. Full details and commands are in the episode handoff.
- Planning currently refuses an empty archive layer: `archive.json` is `{}`. Do not waive it or fabricate approval. Archival candidates were researched, not acquired or cleared.
- Shared `workflow/style.json` script bounds were changed from 600–900 to 450–540 seconds for this request; this affects every episode. The estimate still uses the old Kokoro rate. Greek Piper is currently a manual adapter, not integrated into make_episode's narration stage.
- Branch `main`, latest inspected commit `7f69b30`. Many unrelated character/flight experiments are untracked; preserve them. Do not bulk stage assets, models, environments or secrets. No commit/push performed in this session.
- Prior phase 0–9 completion/test counts are historical Nov. 15 results, not current validation. The old instruction to finish pipeline before any episode was superseded by the user's explicit episode request.
- Blender: `tools/blender-4.5.15-windows-x64/blender.exe`; generic builder `tools/blender/storyboard_beats.py`. Review history used contact sheets, not a complete real-time review of this episode.
- Obsidian mirror: `E:/Documents/Obsidian Vault/AI-SECOND-BRAIN/PROJECTS/longform-explainer/`. Current repository notes take precedence over older entries there.

## Latest continuation — 2026-12-03

- This section supersedes earlier timing/staleness notes above. Numbers in narration are now spelled out, opening filler removed, and the short AI chapter merged into the preceding chapter (four chapters total).
- Fresh script gate: 34 lines, 1122 words, 475 estimated seconds, 10 verified claim IDs; zero errors and zero warnings. This checks structure and claim links, not independent fact accuracy or listening quality.
- Narration request voice metadata corrected to Piper; all 34 WAVs regenerated successfully. Actual duration: 471.43 seconds (7:51.43), 10395136 samples at 22050 Hz.
- Captions, word timings and 19 shot lengths regenerated from that manifest. Storyboard brief remains older. Planning again stopped on zero archive screen time. No render/master produced.
- Next production task is archival sourcing and editorial shot design, followed by updated storyboard/brief and rendering. Full listening/visual review remains required.

## First archive ingest completed — 2026-12-03

- Ottawa 2014 photo now assigned to u004 in shots.json and script/shots-hint.json. Production rights row written to assets/archive-licence.json and record to archive.json, including a terminating pan/zoom and keep_distinct treatment.
- Source resolution/ledger validation succeeded. rollout_render ingest exited 0 and produced renders/archive/ottawa-2014.mp4. ffprobe: 1920×1080, video only, 10.433008 s. Full clip playback has not yet been reviewed.
- Captions, word timing, shot lengths and storyboard brief refreshed after reassignment. Structural storyboard check reports only archive mix deficiencies: 10.4 s / 471.4 s (2.2%, floor 20%) and no archive insert in second act. Empty-archive status in earlier notes is superseded.
- Current insert is longer than the six-second rhythm recommendation; shorten via deliberate cut design before final delivery. Do not inflate other holds to meet archive share. Remaining assets and shot design are still needed.

---

# Prior handoff (from origin/main, up to 2026-11-28)

- **Update 2026-11-28:** main is at the merge of PR #14 (Kaggle notebook fixes). Track B (MPFB2 people, motion, realism, free-only) is merged; the AI video-to-video test runs on Kaggle (see `docs/ai-video-to-video-options.md`, `tools/ai/`). The v6 pixel pilot steps in STATE.md (track A) are still open. Everything below that says "NOT PUSHED" or "PR open" is history. Fixed: the cloth sheen and roughness floor in `human3d._cloth_wrinkles` sat after a `return` (dead since the fabric-normal commit); CI now lints for undefined names.
- Read `.memory/PROJECT.md`, then the top section of `.memory/STATE.md` (2026-11-21).
- **Update 2026-11-26 (evening):** round 2 on `claude/semmelweis-mpfb-polish2` (draft PR): gestures, gaze, skin, eye-level narrator, people in beats 03 and 05, asylum and town houses, draped sheet. Video: `work/semmelweis-10min/renders/polish2/semmelweis-first2min-polish2-720p.mp4`. See the top of STATE.md.
- **Update 2026-11-26 (later):** polish pass on branch `claude/semmelweis-mpfb-polish` (draft PR): idle motion, blinks, lip motion, softer point pose, beat-01 night light, beat-07 closer, better hospital and dissecting-room sets. Video: `work/semmelweis-10min/renders/polish/semmelweis-first2min-polish-720p.mp4`. Details in the top section of STATE.md.
- **Update 2026-11-26:** track B moved on: the MPFB2 people are built on the PC and beats 01-08 of `work/semmelweis-10min` are rendered with them at 720p; the 2-minute test is `work/semmelweis-10min/renders/mpfb/semmelweis-first2min-mpfb-720p.mp4` (in the `nifty-saha-20ffda` worktree). Code on branch `claude/semmelweis-mpfb-render` (draft PR, not merged). See the top section of `.memory/STATE.md` for what still looks weak. Next: the user's verdict on the 2-minute test.
- **Update 2026-11-25:** PR #2 and PR #3 are merged into `main`, so v6 (7955e5a) is pushed and no PR is open. Ignore "NOT PUSHED" and "PR #2 is open" below. See the top section of `.memory/STATE.md` for the two open tracks: (A) finish the pixel pilot v6, steps 2-8 still open; (B) the 3D-people test (`human3d_*.py`, `work/semmelweis-10min/storyboard.json`), experimental, AGPL-3 character database not in the repo. Ask the user which track is primary. Renders and voices run only on the user's PC.
- Goal: topic in, long-form documentary out. Since 2026-11-21 it must be a **living-world film**:
  - the explorer narrates on screen with lip sync;
  - a human story drives it;
  - the world keeps moving;
  - the characters speak in their own voices (ElevenLabs v3).
- **Current position (2026-11-22 late): Semmelweis pilot v6 is COMMITTED as `7955e5a` on branch `claude/semmelweis-v6`, NOT PUSHED.** Push and PR wait for the user's approval. The security review is incomplete (plugin key rejected, HTTP 401). Full suite with BLENDER_EXE: 932 passed, 2 skipped.
  - Approved: the directing proposal (`work/semmelweis-pilot/directing/visual-pass.md`), the 2 new lines, and the architecture.
  - Done and tested:
    - `tools/edit/` (cutlist, legacy, assemble), `tools/compose/`, `tools/graphics/`;
    - the cut-aware sound, QC, captions, lip sync and planning;
    - the new voice;
    - `work/semmelweis-pilot/cut.json`.
  - Built and committed: the Blender sets (`tools/blender/models/clinic.py`; the world.py views and actions), the pixel poses (sprite tests pass), and the scene catalog entries. Not yet rendered or checked in Blender by eye.
  - The next steps 1–9 are in `.memory/STATE.md` under "pilot v6 → Still to do".
  - An episode with `cut.json` is cut by `tools/edit/` and publishes `cut.resolved.json`; one without it uses the old `shots.json` path, unchanged.
  - Storyboard times written by the cut are `"<n>s"` strings, because a bare number ≤ 1 means a fraction of the beat.
- Previous position: Semmelweis pilot v5 (`work/semmelweis-pilot/semmelweis-pilot.mp4`, about 152 s).
  - It has the rewritten "guess loop" narration and real archive stills, and it passes episode QC (`qc/pilot-gate-status.md`).
  - The narration rules are in `docs/research/narration-voice.md` and in the story-film skill. Every new script follows them.
  - Repo: github.com/tianola/storyloom (private). PR #2 is open and the user hasn't decided whether to merge it.
  - Waiting on the user's review of v5.
  - Next:
    1. the full 12-15 min script, written in the same voice;
    2. wire the Kenney/Quaternius packs.
- Pipeline notes:
  - the archive ingest skips clips already on disk, so move `renders/archive/*.mp4` aside after changing `archive_ingest.py`;
  - the render skips beat mp4s already on disk.
- Assets: `tools/fetch_assets.py` re-fetches `workflow/assets.json` into `assets/polyhaven/` (git-ignored). Single-beat render: `blender -b -P tools/blender/storyboard_beats.py -- --episode <ep> --beat beat-0N`.
- Run: `PYTHONIOENCODING=utf-8 BLENDER_EXE=F:/AI-PROJECTS/longform-explainer/tools/blender-4.5.15-windows-x64/blender.exe .venv/Scripts/python.exe -X utf8 tools/make_episode.py --episode work/semmelweis-pilot --only <stages>`. Voice change: `--only narration,captions,lengths`, then rescale the shot starts in `storyboard.json` to the new `shot_lengths.json`.
- Tests: `python -m unittest discover -s python -p "test_*.py"` (791 passed at v5; v6 adds about 130 tests, all passing except 2 in `test_people_sprites`; the Blender tests need BLENDER_EXE).
- v6 key files: `tools/edit/{cutlist,legacy,assemble}.py`, `tools/compose/`, `tools/graphics/` (`docs/graphics.md`), `tools/blender/models/clinic.py`, `work/semmelweis-pilot/cut.json`.
- Key files:
  - voice: `python/eleven.py`;
  - lip sync and people: `tools/lip_sync.py`, `tools/pixel/people.py`;
  - world: `tools/blender/models/world.py`, `world_plan.py`, `characters.py`;
  - storyboard: `tools/blender/storyboard_beats.py`.
- ElevenLabs key: env var or the git-ignored `.env.local`. Never print or commit it. Check credits first: `GET /v1/user/subscription`.
- Rules:
  - Never run two Blender or make_episode runs at once.
  - Don't loosen QC gates.
  - No placeholder archive media.
  - Ask before downloads.
  - `Remove-Item` on renders is blocked; use `Move-Item`.
  - Report to the user in Greek.
  - Commit only when asked.
  - The user is at the PC: give paths, don't send files.
- Obsidian: `E:/Documents/Obsidian Vault/AI-SECOND-BRAIN/PROJECTS/longform-explainer/` (STATUS, HANDOFF, DECISIONS); append short dated sections.
