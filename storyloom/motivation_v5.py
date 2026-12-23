"""Storyloom v5 motivation gate: cause before motion, perception after.

A manifest event without a written cause (word + visible event + form)
fails before render. Two fixtures must fail by name: R (v3 random:
gap-fillers, bed fractions, trigger stacks, invisible-object cues) and
P (v4 pastel: motivated on paper, inaudible/flat in the mix).
"""
from __future__ import annotations

GENERIC_CAUSES = {"emphasis", "transition", "energy", "impact", "dynamic"}
FORBIDDEN = ("ui_tick", "gap-filler", "gap_filler", "trigger punch",
             "border flash", "ping-pong", "modulo", "parity cycle",
             "zoom-through filler", "hook punch")
ALLOWED_LABELS = {"MIT LAB", "CARNEGIE MELLON", "SEP 2025"}
ALLOWED_HEROES = {"3 TX + 3 RX", "802.11bf", "24/24"}


def validate_manifest(manifest, measurements=None):
    failures = []
    events = manifest.get("events", [])
    if not events:
        failures.append("A1 empty manifest")
    for e in events:
        cause = (e.get("cause") or "").strip()
        if len(cause) < 40 or cause.lower() in GENERIC_CAUSES:
            failures.append(f"A1 {e.get('id')} cause missing/generic")
        if not e.get("word"):
            failures.append(f"A1 {e.get('id')} no word anchor")
        if e.get("type") in ("sfx", "visual", "camera", "cut") \
                and not e.get("visible_event"):
            failures.append(f"A3 {e.get('id')} no visible event")
        blob = " ".join(str(e.get(k, "")) for k in
                        ("kind", "cause", "form", "visible_event")).lower()
        for bad in FORBIDDEN:
            if bad in blob and "removed" not in blob and "no " not in blob:
                failures.append(f"A2 {e.get('id')} forbidden pattern {bad}")
        if e.get("type") == "label" and e.get("text") not in ALLOWED_LABELS:
            failures.append(f"C-e {e.get('id')} label {e.get('text')!r} not allowed")
        if e.get("type") == "hero" and e.get("text") not in ALLOWED_HEROES:
            failures.append(f"C-e {e.get('id')} hero {e.get('text')!r} not allowed")
    cues = [e for e in events if e.get("type") == "sfx"]
    if manifest.get("version") == "v5" and len(cues) != 14:
        failures.append(f"A1 cue count {len(cues)} != 14")
    bed = [e for e in events if e.get("type") == "music"]
    if manifest.get("version") == "v5" and len(bed) != 6:
        failures.append(f"A5 music states {len(bed)} != 6 (5 changes)")
    cuts = [e for e in events if e.get("type") == "cut"]
    if len(cuts) > 6:
        failures.append(f"V7 cuts {len(cuts)} > 6")
    peaks = [e for e in events if e.get("peak")]
    if len(peaks) > 4:
        failures.append(f"A6 peaks {len(peaks)} > 4")
    if manifest.get("locked_camera_share", 0) < 0.25:
        failures.append("V-locked camera share < 25%")
    if not manifest.get("declared_silences"):
        failures.append("A4 no declared silences")
    # simultaneous events per word (caption highlight excluded by design)
    by_word = {}
    for e in events:
        if e.get("type") in ("sfx", "label", "hero", "camera", "cut", "visual"):
            by_word.setdefault((e.get("word"), round(e.get("t", 0), 2)), []).append(e)
    for key, group in by_word.items():
        types = [g["type"] for g in group]
        if len(types) != len(set(types)) or len(group) > 3:
            failures.append(f"A6/V5 stack {types} at {key}")
    if measurements:
        failures.extend(validate_measurements(measurements))
    return {"passed": not failures, "failures": failures,
            "counts": {t: sum(1 for e in events if e.get("type") == t)
                       for t in sorted({e.get("type") for e in events})}}


def validate_measurements(m):
    """Perceptibility (anti-pastel) + visual-energy fence."""
    f = []
    if m.get("lra_lu", 0) < 2.8:
        f.append(f"P4 LRA {m.get('lra_lu')} < 2.8")
    if m.get("stereo_correlation", 0) > 0.97:
        f.append(f"P5 stereo corr {m.get('stereo_correlation')} > 0.97 near-mono")
    if m.get("rea_strength_median", 0) < 16:
        f.append(f"V3 REA strength median {m.get('rea_strength_median')} < 16")
    if m.get("rea_changed_p90_pct", 0) < 16:
        f.append(f"V4 REA changed p90 {m.get('rea_changed_p90_pct')}% < 16%")
    if not (3 <= m.get("rea_still_share_pct", -1) <= 15):
        f.append(f"V2 still share {m.get('rea_still_share_pct')}% outside 3..15")
    if m.get("rea_max_still_s", 99) > 1.2:
        f.append(f"V1 max still {m.get('rea_max_still_s')}s > 1.2s")
    for c in m.get("cue_measurements", []):
        if c.get("stem_st_lufs", -99) < -18:
            f.append(f"P1 {c.get('id')} stem ST {c.get('stem_st_lufs')} < -18 inaudible")
    return f


def fixture_random():
    """v3 pattern: must FAIL A2/A3/A5/A6/V2/C-e by name."""
    events = []
    for i in range(25):
        events.append({"id": f"punch{i}", "type": "visual", "word": f"w{i}",
                       "t": i * 2.9, "kind": "trigger punch + border flash",
                       "cause": "emphasis", "visible_event": ""})
        events.append({"id": f"label{i}", "type": "label", "word": f"w{i}",
                       "t": i * 2.9, "text": f"{i:02d} REPEAT",
                       "cause": "emphasis"})
    for i, t in enumerate((12.67, 21.21, 31.05, 56.16, 61.30)):
        events.append({"id": f"tick{i}", "type": "sfx", "word": "That", "t": t,
                       "kind": "ui_tick gap-filler", "cause": "emphasis",
                       "visible_event": ""})
    for i in range(7):
        events.append({"id": f"bed{i}", "type": "music", "word": "fraction",
                       "t": i * 10.0, "cause": "emphasis"})
    return {"version": "v3-fixture", "events": events,
            "locked_camera_share": 0.0, "declared_silences": []}


def fixture_pastel():
    """v4 pattern measurements: motivated, but flat/inaudible. Must FAIL P/V."""
    return {"lra_lu": 2.95, "stereo_correlation": 0.974,
            "rea_strength_median": 13.77, "rea_changed_p90_pct": 13.85,
            "rea_still_share_pct": 7.42, "rea_max_still_s": 0.6,
            "cue_measurements": [{"id": f"C{i}", "stem_st_lufs": -20.0}
                                 for i in range(1, 15)]}
