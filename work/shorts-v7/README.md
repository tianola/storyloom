# Storyloom v7 Wi-Fi proof — 4 reels integrated

Scope (Thanasis, 2026-12-20): implement all four Instagram-reel
technique sets whole in code, Wi-Fi proof only, other four shorts
untouched, nothing published. Protected parts stay: dark realistic
3D, router→body→receiver geography, motivated moves, −14 LUFS,
bottom word-highlight captions, ~180 wpm narration, hook, lean TAA8.

## What each reel became in code

1. **Kallaway Comprehension Maxxing** — `storyloom/story_loops.py`
   (hawk-eye broad→narrow, comprehension budget, Mayer
   signaling/coherence) + `storyloom/visual_alignment.py`
   (word→visual manifest: ≥90% content-word coverage, event lag
   −200/+300 ms, contradictions = 0, numbers visible, mute test).
2. **Dopamine Addiction Loop** — `story_loops.py` loop chain:
   stakes + predictable big question ≤7 s, honest head fakes
   (prediction/delivered/clue, clue ≥5 s early, no false setup),
   re-hook ≤2 s after closures, ≤2 loops open, master closes in
   the last 20%, payoff last, no outro. Zeigarnik memory claim
   rejected (2025 meta-analysis); Loewenstein gap + Ovsiankina
   resumption are the stated basis.
3. **Keyframes video system** — `storyloom/video_system_v7.py`:
   named versioned tokens (`storyloom-look v7.0.0`) for
   look/fonts/colours/timing/moves/camera/sound/render + lint that
   rejects off-system colours, fonts, moves, LUFS/TP, TAA, wpm,
   cuts, soft subtitles and time-stretch.
4. **Blender Skills / Director** — `storyloom/director.py`:
   declarative `scene_spec` (Remotion pattern), director routing to
   camera/lighting/animation/signal/sound/qa families, named
   camera/lighting/animation/QA patterns, license ledger
   (`docs/V7-LICENSE-LEDGER.md`). Pattern-only; no foreign code,
   no cloud generation, no MCP dependency.

Similar techniques researched and decided in the v7 report:
Mayer/Sweller budgets, Loewenstein manageable gap, open-loop
discipline, MrBeast re-engagements scaled to ~80 s, animation
principles subset (staging/anticipation/timing/follow-through),
Remotion spec pattern, Scenario isolation pattern only.
Rejected: pattern-interrupt metronome, desire horsemen, cartoon
principles, hype retention percentages, Scenario cloud/plugin.

## Wi-Fi script (honest facts)

MIT RF-Pose: through-wall pose with a custom radio a thousand
times weaker than Wi-Fi, not a home router. Carnegie Mellon
DensePose From WiFi: real Wi-Fi, 24 body regions, same room, no
wall test. IEEE 802.11bf-2025: standardises sensing measurements
and feedback, not a skeleton camera. Each sentence closes a
question and opens the next; final line is the payoff question
(who reads the fingerprint, who controls the switch), no outro.

## Reproduce

```bat
.venv\Scripts\python.exe work\shorts-v7\voice_v7.py
.venv\Scripts\python.exe work\shorts-v7\make_v7.py --pre-render-only
rem framing probe (Blender 4.5.15, STORYLOOM_PROFILE=lean):
tools\blender-4.5.15-windows-x64\blender.exe -b --factory-startup -noaudio --python work\shorts-v7\blender_scene_v7.py -- --human-dir work\wifi-sensing-v5\human3d --probe-framing
rem render 4 chunks (scheduled task StoryloomV7Render):
G:\storyloom-v7\render.bat
.venv\Scripts\python.exe work\shorts-v7\make_v7.py
```

Outputs in `work/wifi-sensing-v7/`: FULL 1080×1920, preview
720×1280, contact, side-by-side vs v6fixed, ASS, mix, QC JSON.
Frames render to `G:\storyloom-v7\frames` (F: is nearly full).
