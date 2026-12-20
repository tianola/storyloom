"""Storyloom v7 Director: declarative scene spec + named patterns.

Patterns adopted pattern-only (no foreign code copied; see
docs/V7-LICENSE-LEDGER.md):
- Remotion pattern: a scene is data.  frame = f(spec, t); beats are
  Sequences with props; preview stills before any full render; a
  change is a diff in the spec, and the same spec renders the same
  output (deterministic).
- blender-skills (MIT) blender-director routing: analyse -> plan ->
  brief -> delegate to a specialist family -> validate -> deliver.
  Here the families are camera / lighting / animation / qa, each
  with its own checklist and gate (department isolation, the one
  transferable Scenario 3D OS pattern; its cloud/plugin parts are
  rejected: paid credits, credentials, prompts leaving the machine).
- Scenario Blender expert family pattern: headless audit gate before
  delivery (bx_audit.deliverable analogue), tested stills first.

The Director validates a scene_spec and routes each shot to named
camera/lighting patterns from the v7 video system.  It never renders
and never invents a move: an unnamed pattern is a failure.
"""
from __future__ import annotations

from . import video_system_v7 as vs

# Specialist families (routing table).  Each family owns its checks;
# a shot is routed to exactly the families its spec declares.
FAMILIES = {
    "camera": "framing bands, one subject, motivated arrival/track",
    "lighting": "one cue target lit/moving, dark realistic grade",
    "animation": "staging/anticipation/timing/follow-through subset",
    "signal": "router->body->receiver, one named path, no circles",
    "sound": "cue on word + visible event, -14 LUFS, TP < -1",
    "qa": "gates, frame audit, REA/ASR/loudness, visual regression",
}

CAMERA_PATTERNS = {
    "open": "first frame already in motion on the named subject",
    "arrival-dolly": "0.45 s motivated dolly from previous framing",
    "track-subject": "camera tracks the walking body, subject locked",
    "push-in": "continuous 6% push + 4% lens toward named subject",
    "subcam-on-word": "0.40 s reframing inside the shot on its word",
    "hard-cut": "declared world change only (lab/standard/privacy)",
}
LIGHTING_PATTERNS = {
    "key-warm": "warm key, dark room, subject is brightest",
    "lab-cool": "rim cools on lab entry, meaning turn only",
    "caveat-dim": "warmer/dimmer while expectations are lowered",
    "privacy-darken": "key/fill drop while routines become data",
    "payoff-restore": "full restore on the room-as-sensor payoff",
    "cue-light": "cue target lit, competitors hidden or dim",
}
ANIMATION_PATTERNS = {
    "staging": "one idea per shot, unmistakably clear",
    "anticipation": "4-8 frames of preparation before main action",
    "timing": "eased timing, no linear moves without cause",
    "follow-through": "hair/cloth/cable offset 2-4 frames",
    "ik-foot-plant": "stance foot world-stationary, slide <= 8 mm",
    "breath-coupled": "chest and CSI share one breathing curve",
}
QA_PATTERNS = {
    "preview-stills": "stills per beat approved before full render",
    "framing-probe": "projected subject box vs size/cy/cx bands",
    "frame-audit": "every frame: black/dark/still detection",
    "word-sync-rea": "visual events locked to exact word marks",
    "asr-wer": "faster-whisper WER <= 4 % on the master",
    "loudness": "-14 LUFS integrated, TP < -1 dBTP measured",
    "visual-regression": "lum/dark/pastel/sat/detail vs reference",
    "deliverable-audit": "all gates PASS or named failure, no gap",
}

LICENSE_LEDGER = [
    {"source": "arjun988/blender-skills", "licence": "MIT",
     "use": "pattern-only: director routing + camera/lighting/qa "
            "checklist names, rewritten for Storyloom"},
    {"source": "scenario-labs/skills (Blender expert family)",
     "licence": "MIT",
     "use": "pattern-only: expert-family isolation + headless "
            "audit/deliverable gate shape; cloud skills rejected"},
    {"source": "scenario-labs/blender-plugin",
     "licence": "GPL-3.0-or-later",
     "use": "rejected: paid credits, credentials, prompts leave "
            "the machine; patterns noted only"},
    {"source": "ahujasid/mcp-for-blender >=2.4.0",
     "licence": "GPL-3.0-or-later",
     "use": "not a dependency: unauthenticated socket + arbitrary "
            "code + telemetry/premium surface"},
    {"source": "Blender Lab MCP", "licence": "GPL-3.0-or-later",
     "use": "preferred if live MCP is ever needed; not used in v7 "
            "deterministic pipeline"},
    {"source": "Remotion", "licence": "custom (verify before use)",
     "use": "pattern-only: declarative scene_spec, Sequence/props, "
            "preview-first; Blender not replaced"},
    {"source": "Tejashmakwana/motionmaxxing",
     "licence": "Apache-2.0 (bundled GSAP not open source)",
     "use": "pattern-only: measured eases/move timing as tokens; "
            "GSAP runtime not vendored"},
    {"source": "sarpstar/cinecode", "licence": "MIT",
     "use": "pattern-only: named camera/look vocabulary, "
            "LICENSES.csv shape, -14 LUFS master discipline"},
    {"source": "Kallaway frameworks (public transcripts/skills)",
     "licence": "public creator material",
     "use": "concepts reimplemented as gates; no copy, no "
            "'addictive/dopamine' claims in narration"},
    {"source": "Keyframes pack", "licence": "commercial pack",
     "use": "not bought, not copied; measured principles only, "
            "own named system built instead"},
    {"source": "Kokoro-82M / af_heart", "licence": "Apache-2.0",
     "use": "local narration synth, exact word marks"},
    {"source": "Inter", "licence": "SIL OFL 1.1",
     "use": "captions and labels"},
    {"source": "MPFB2/MakeHuman body", "licence": "CC0 system assets",
     "use": "student rig, procedural walk + IK foot planting"},
]


def validate_scene_spec(spec: dict) -> dict:
    """Validate a declarative scene_spec (Remotion pattern).

    spec: {system_version, duration_s, fps, beats: [...],
           shots: [{id, start_s, end_s, subject, kind, word,
                    transition, cause, cue_target, salient,
                    camera_pattern, lighting_pattern,
                    animation_patterns, families}]}
    """
    f: list[str] = []
    lint = vs.lint_spec(spec)
    f += lint["failures"]
    shots = spec.get("shots") or []
    if not shots:
        f.append("D0 scene_spec has no shots")
    dur = float(spec.get("duration_s") or 0)
    prev_end = 0.0
    for s in shots:
        sid = s.get("id")
        if abs(float(s.get("start_s", -1)) - prev_end) > 0.01:
            f.append(f"D1 shot {sid} starts {s.get('start_s')} != "
                     f"previous end {prev_end} (gap/overlap)")
        prev_end = float(s.get("end_s", prev_end))
        if len(str(s.get("cause") or "")) < 30:
            f.append(f"D2 shot {sid} cause missing/too short "
                     f"(every move needs a deterministic cause)")
        if s.get("camera_pattern") not in CAMERA_PATTERNS:
            f.append(f"D3 shot {sid} unnamed camera pattern "
                     f"{s.get('camera_pattern')!r}")
        if s.get("lighting_pattern") not in LIGHTING_PATTERNS:
            f.append(f"D3 shot {sid} unnamed lighting pattern "
                     f"{s.get('lighting_pattern')!r}")
        for pat in s.get("animation_patterns") or []:
            if pat not in ANIMATION_PATTERNS:
                f.append(f"D3 shot {sid} unnamed animation pattern "
                         f"{pat!r}")
        for fam in s.get("families") or []:
            if fam not in FAMILIES:
                f.append(f"D4 shot {sid} routed to unknown family "
                         f"{fam!r}")
        if not (s.get("families") or []):
            f.append(f"D4 shot {sid} routed to no specialist family")
        if len(s.get("salient") or []) > 3:
            f.append(f"D5 shot {sid} >3 salient elements")
        if not str(s.get("cue_target") or "").strip():
            f.append(f"D5 shot {sid} no single cue target")
        if s.get("transition") == "cut" and not s.get("world_change"):
            f.append(f"D6 shot {sid} hard cut without declared "
                     f"world change")
    if dur and abs(prev_end - dur) > 0.05:
        f.append(f"D1 shots end {prev_end} != duration {dur}")
    cuts = sum(1 for s in shots if s.get("transition") == "cut")
    if cuts > vs.TOKENS["camera"]["max_hard_cuts_short"]:
        f.append(f"D6 hard cuts {cuts} > "
                 f"{vs.TOKENS['camera']['max_hard_cuts_short']}")
    return {"passed": not f, "failures": f,
            "metrics": {"shots": len(shots), "hard_cuts": cuts,
                        "families": sorted(FAMILIES)}}


def route_shot(shot: dict) -> list[str]:
    """Director routing: which specialist families own this shot."""
    fams = ["camera", "lighting", "qa"]
    if shot.get("kind") == "person" or shot.get("subject") in (
            "body", "body_walk", "chest", "skeleton", "body_regions"):
        fams.append("animation")
    if shot.get("subject") not in ("document", "timeline"):
        fams.append("signal")
    return sorted(set(fams))


def fixture_undirected() -> dict:
    """Pre-v7 pattern: hardcoded shots, no patterns/causes. Must FAIL."""
    return {
        "system_version": "none", "duration_s": 30.0, "fps": 30,
        "shots": [
            {"id": "s1", "start_s": 0, "end_s": 10, "subject": "room",
             "kind": "object", "word": "", "transition": "cut",
             "cause": "pacing", "cue_target": "",
             "salient": ["a", "b", "c", "d"],
             "camera_pattern": "random-zoom",
             "lighting_pattern": "bright-pastel",
             "animation_patterns": ["squash"], "families": []},
            {"id": "s2", "start_s": 12, "end_s": 30, "subject": "room",
             "kind": "object", "word": "", "transition": "cut",
             "cause": "retention", "cue_target": "",
             "salient": [], "camera_pattern": "spin",
             "lighting_pattern": "flat",
             "animation_patterns": [], "families": ["magic"]},
        ],
    }
