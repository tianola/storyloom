"""Sound is decided before the frame: cue on the event frame, -14 LUFS template."""
from __future__ import annotations


def cue_sheet(plan, mode) -> list[dict]:
    """One cue per declared event, hit exactly on the event (word) time."""
    kinds = {"reveal": "soft-hit", "transform": "layer-open", "count-up": "tick-rise",
             "label-pin": "pin", "anchor-pan": "whoosh-low", "push-in": "room-tone",
             "world-cut": "impact", "payoff": "resolve"}
    return [{"at": round(e.at, 3), "word": e.word, "preset": e.preset,
             "cue": kinds.get(e.preset, "soft-hit"),
             "layers": ["whoosh-into-event", "hit-on-word", "soft-thump"],
             "below_voice_lu": [14, 24]} for e in plan.events]


def check_cue_sheet(cues: list[dict], events) -> list[dict]:
    """Every declared event must carry a sound hit on its word time."""
    findings = []
    cue_times = {round(c["at"], 3) for c in cues}
    for e in events:
        if round(e.at, 3) not in cue_times:
            findings.append({"level": "error", "code": "cue-missing",
                             "message": f"event at {e.at:.3f}s ({e.word}) has no sound hit"})
    return findings


def loudnorm_filter(mode) -> str:
    s = mode.sound
    return (f"loudnorm=I={s['lufs_integrated']}:TP={s['true_peak_max_dbtp']}"
            f":LRA={s['lra_target'][1]}")


def check_loudness(measured: dict, mode) -> list[dict]:
    findings = []
    s = mode.sound
    lufs = measured.get("lufs_i")
    if lufs is None:
        return [{"level": "warn", "code": "loudness-unmeasured", "message": "no LUFS measurement"}]
    if abs(lufs - s["lufs_integrated"]) > s["lufs_tolerance"]:
        findings.append({"level": "error", "code": "loudness",
                         "message": f"{lufs} LUFS, template {s['lufs_integrated']} ± {s['lufs_tolerance']}"})
    tp = measured.get("true_peak_dbtp")
    if tp is not None and tp > s["true_peak_max_dbtp"]:
        findings.append({"level": "error", "code": "true-peak",
                         "message": f"true peak {tp} dBTP above {s['true_peak_max_dbtp']}"})
    return findings
