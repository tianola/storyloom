# Canada AI cyber episode — handoff, 2026-12-03

## Requested result

Greek documentary, about eight minutes, fast pace, concrete mechanical explanations and a strong event-first hook. Produce a finished video using the generic storyboard builder. Do not claim this is the first AI cyberattack: that superlative has not been established. The latest user request was to save all state for the next AI.

## Current files and evidence

| File | Current state |
| --- | --- |
| `script/narration.md` | 34 lines; revised after the Dec. 2 government update. Numbers currently contain digits and need speech-safe wording before the next gate/synthesis. |
| `script/claims.json` | Mapping updated for c9; review scope of each claim, especially generic mechanism/defense assertions. |
| `research/sources.md` | c1–c10. c9 is the official update; c10 is secondary AP corroboration. AP publication-date metadata differs between search results/page details; confirm before publishing. |
| `script/narration-request.json` | Regenerated from the revised script; valid JSON successfully consumed by Piper. Voice metadata still says af_heart although the actual adapter uses Piper. |
| `vo/manifest.json`, `vo/u001.wav`–`u034.wav` | Latest synthesis completed: 472.78 seconds, 22050 Hz mono, el_GR-rapunzelina-medium. No full listening review yet. |
| `storyboard.json` | 19 beats. Flow diagrams corrected to params.nodes. Beat 01 now shows 125,000 documents/4,600 affected parties. Later labels and assignments need editorial reconciliation with the new narration. |
| `shots.json` | Existing 34-line mapping, all 3D; kept by plan_shots unless explicitly forced. |
| `archive.json` | Empty. No archive media ingested. |
| `episode.json` | Greek, target 450–540 s, generic storyboard builder, 1080p, finish_beats 01–19. |
| Captions, `word_timing.json`, `shot_lengths.json`, `storyboard-brief.md` | Stale: generated before the final 472.78 s narration. |
| `qc/script-qc.json` | Stale: 1124 words, 8 claims, one chapter warning. It does not validate the current script. |
| `assets/license-manifest.json` | Minimal Piper attribution only; does not use the stock manifest's expected schema. Resolve before final QC; preserve voice provenance separately. |

## Where execution stopped

`python tools/make_episode.py --episode work/canada-ai-cyber --from shots` completed shots/captions/lengths on the preceding 470.03 s narration, then failed at plan because archive screen time was zero. Nineteen storyboard beats passed structural validation before the latest beat-01 change. No current render/master/QC completion evidence exists.

The contract profile is warn, but plan_storyboard --check promotes archive mix findings to errors. It requires at least 20% archive time and one insert per act. Other archive rhythm guidance uses a 20% cap and six-second shot warning. Resolve these constraints editorially; do not silently lower thresholds. Current shots map one utterance to one visual; utterances run roughly 10–19 seconds. Short archival inserts need a deliberate cut/timing design rather than padding a still to the utterance length.

## Research update and candidates

- Official update: https://www.canada.ca/en/global-affairs/news/2026/12/update-on-the-global-affairs-canada-cyber-security-breach.html — page details Dec. 2; approximately 125,000 documents affected, 4,600 individuals or organizations identified and notified. Preserve “affected”; do not equate every document with a confirmed stolen document.
- Initial statement: https://www.canada.ca/en/treasury-board-secretariat/news/2026/11/statement-from-the-office-of-the-chief-information-officer-of-the-government-of-canada-on-cyber-threat-activity.html — suspected AI-enabled activity over weeks. No technical account proving specific autonomous steps.
- NEXCOL public portal: https://www.nexcol-nceel.canada.ca/en/Home-Accueil — useful source of interface context. No screenshot acquired.
- CBC report: https://www.youtube.com/watch?v=DSG5w8Gjbb4 — candidate only, no license acquired.
- Parliament footage: https://commons.wikimedia.org/wiki/File:Parliament_Hill_views.webm — Peolikou, April 4, 2015, CC BY-SA 4.0, 1080p, 85 seconds. Not downloaded; share-alike implications unresolved. Label its actual date if used, never imply incident footage.
- Wikimedia server-room category: https://commons.wikimedia.org/wiki/Category:Videos_of_server_rooms — candidate technical footage; inspect each item's license and avoid depicting unrelated servers as Canadian evidence.
- Government pages are not automatically under the Open Government Licence. General terms distinguish noncommercial reproduction and commercial permission; verify the specific work. No rights claim was manufactured and no waiver approved.

## Resume sequence

1. Read the script and claims, improve the hook's first words (it currently starts “Πρώτα το πιο ανησυχητικό”), spell numbers for speech, and run `python tools/qc_script.py --episode work/canada-ai-cyber`. The earlier clean report is stale. Review the short chapter warning too.
2. Regenerate narration-request from narration.md with `tools.make_episode.narration_request` (tools must be on sys.path); write JSON directly, without literal backslash-n at the end. Then run `.venv-greek-tts/Scripts/python.exe tools/narrate_piper.py --episode work/canada-ai-cyber`. Adapter reads request JSON, not the MD. Piper 1.8.0 is installed only in that environment; length_scale is 1.21.
3. Use current manifest timing, source archival material with documented rights, write `assets/archive-licence.json` and `archive.json`, and revise shots/storyboard together. Read workflow/archive.py for the exact ledger schema; license-manifest is a different schema.
4. Refresh captions, lengths and brief; then resume the pipeline from shots. Running its narration stage currently invokes Kokoro and will not produce the Greek voice.
5. Inspect rendered framing, Greek glyphs, readability, pacing and audio. Assemble and run final QC. The duration target alone does not establish a good fast-paced episode.
6. Watch the final cut and listen to all narration. Refresh documentation with actual output paths and findings. Keep the goal open until the deliverable exists and is reviewed.

## Cache and environment notes

- Piper model: `models/piper/el_GR-rapunzelina-medium/` with ONNX, config and ATTRIBUTION.txt. Voice provenance records MIT model/CC0 dataset; retain attribution.
- `assemble_episode.concat_audio` reuses an existing full-audio.wav without freshness checking. Segment/archive caches also reuse existing files. When inputs change, invalidate only verified episode-local generated caches; preserve source media.
- Do not assume a process remains running from a log. The latest Piper process exited successfully; no render was started here.
- Shared script duration bounds now 450–540 s; words_per_second still calibrated to Kokoro. This global change deserves an explicit decision before other episodes use it.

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
- Captions, word timing, shot lengths and storyboard brief refreshed after reassignment. Structural storyboard check reports only archive mix deficiencies: 10.4 s / 471.4 s (2.2%, floor 20%) and no archive insert in second act. Empty-archive status in earlier notes is superseded.
- Current insert is longer than the six-second rhythm recommendation; shorten via deliberate cut design before final delivery. Do not inflate other holds to meet archive share. Remaining assets and shot design are still needed.
