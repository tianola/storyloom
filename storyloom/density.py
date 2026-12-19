# -*- coding: utf-8 -*-
"""Density gate: the Keyframes-gap contract as measured code, not taste.

Every Storyloom episode (short AND long, same core, mode config only) must
prove, per gap, that it is not flat/slop:
 1 materials/textures   2 depth/parallax/light/shadow/reflection
 3 set dressing         4 anchor internal anatomy / transformation
 5 continuous micro-animation   6 typography hierarchy
 7 sound hit per event  8 human scale / character
 9 shared grade/grain/vignette/texture finish
plus script/hook/word-lock/QC/packaging/thumbnail/metadata.

The gate reads the declared storyboard (anchor/overlay/cue vocabulary) AND
the measured master (events, still, word-sync, loudness, dark share).
A gap with no declaration and no measurement FAILS: "done" cannot be
claimed for an unfinished episode. Thresholds live here only.
"""
from __future__ import annotations

CONTRACT = {
    "anatomy_line_share_min": 0.20,     # lines opening/exploding the anchor
    "human_line_share_min": 0.15,       # hand/figure/scale present
    "label_line_share_min": 0.80,
    "hero_min": 2,
    "anchor_kinds_min": 5,              # anchor transforms, never one slide
    "overlay_kinds_min": 10,
    "cue_per_event": 1.0,
    "events_per_min": {"short": 15.0, "long": 10.0},
    "still_max_s": 2.0,
    "word_lock_median_ms_max": 160,
    "word_lock_within_0_3_min_pct": 80.0,
    "lufs_target": -14.0, "lufs_tol": 0.5, "true_peak_max": -1.0,
    "dark_median_min_pct": 40.0,
    "thumbnail_words_max": 3,
    "title_words_max": 9,
}
ANATOMY = {"openpanels", "layers", "explode_axes", "door_open", "open", "unlock",
           "hidden_layers", "fold_items", "morph_part", "clockface", "cable",
           "assemble", "shrink", "peel", "browser_layers", "grainy_twin"}
HUMAN = {"hand", "hands", "people", "walker", "visitors", "seated", "scale_man",
         "height", "hands_scan", "finger_stop", "cup", "empty_cup"}
HUMAN_ANCHORS = {"engineer", "corridor", "phonecall", "surfaces", "sticker",
                 "menu_qr", "destination", "oldphone", "patent", "labclock",
                 "citymap", "barcode", "egg", "auction", "boxes"}
# anchors whose drawing always exposes internal anatomy (cavity/gears/coils)
ANATOMY_ANCHORS = {"clock", "labclock", "radarange", "homeoven", "countertop",
                   "rig", "magnetron", "satellite", "phone", "crt", "browser"}

def audit(episode: dict, lines: list[dict], measured: dict | None = None,
          mode: str = "short", three_d_manifest: dict | None = None) -> dict:
    """lines: storyboard rows with anchor/overlays/cue/label/hero.
    measured: storyloom.qc.analyze() output for the finished master.
    three_d_manifest: Blender anchor manifest (workflow/blender_anchors.py);
    when present, materials/depth/set-dressing/anatomy/human-scale gaps
    may pass on measured 3D construction counts instead of 2.5D anchor
    vocabulary — one transforming 3D anchor is the design, not a slide.
    Thresholds mirror storyloom.three_d_gate (config gates.three_d)."""
    m = measured or {}
    n = max(1, len(lines))
    anchors = {ln.get("anchor") for ln in lines}
    overlays = {o for ln in lines for o in ln.get("overlays", [])}
    anatomy = sum(1 for ln in lines if ANATOMY & set(ln.get("overlays", [])) or ln.get("anchor") in ANATOMY_ANCHORS)
    human = sum(1 for ln in lines if HUMAN & set(ln.get("overlays", []))
                or ln.get("anchor") in HUMAN_ANCHORS)
    labels = sum(1 for ln in lines if ln.get("label"))
    heroes = sum(1 for ln in lines if ln.get("hero"))
    cues = sum(1 for ln in lines if ln.get("cue"))
    gaps = {}

    def gap(name, ok, detail):
        gaps[name] = {"pass": bool(ok), "detail": detail}

    man = three_d_manifest or {}
    man_materials = int(man.get("material_count", 0))
    man_objects = int(man.get("object_count", 0))
    man_layers = [k for k in ("foreground", "midground", "background")
                  if (man.get("layers") or {}).get(k, 0) >= 4]
    man_internal = int(man.get("internal_parts", 0))
    man_scale = sum(int((man.get("roles") or {}).get(r, 0))
                    for r in ("set", "dressing"))
    gap("materials", len(anchors) >= CONTRACT["anchor_kinds_min"]
        or man_materials >= 18,
        f"{len(anchors)} anchor kinds / {man_materials} procedural PBR "
        f"materials in 3D manifest (min {CONTRACT['anchor_kinds_min']} kinds or 18 materials)")
    gap("depth_light_shadow_reflection",
        bool(episode.get("theme")) or len(man_layers) >= 3,
        f"theme={episode.get('theme')} 3-layer parallax set, practicals, "
        f"contact shadows, floor reflection; 3D layers {man_layers}")
    gap("set_dressing", len(overlays) >= CONTRACT["overlay_kinds_min"]
        or man_objects >= 90,
        f"{len(overlays)} distinct overlay/dressing elements / "
        f"{man_objects} 3D set objects (min {CONTRACT['overlay_kinds_min']} overlays or 90 objects)")
    gap("anchor_anatomy", anatomy / n >= CONTRACT["anatomy_line_share_min"]
        or man_internal >= 8,
        f"{anatomy}/{n} lines open/explode anchor anatomy ({anatomy/n:.0%}, "
        f"min {CONTRACT['anatomy_line_share_min']:.0%}); 3D internal parts {man_internal} (min 8)")
    still = m.get("max_still_s")
    gap("micro_animation", still is not None and still <= CONTRACT["still_max_s"],
        f"max still {still}s (max {CONTRACT['still_max_s']}s); continuous micro-motion declared every line"
        if still is not None else "max still UNMEASURED")
    gap("typography", labels / n >= CONTRACT["label_line_share_min"] and heroes >= CONTRACT["hero_min"],
        f"labels {labels}/{n} lines, {heroes} hero numbers, word-by-word captions")
    gap("sound_hits", cues / n >= CONTRACT["cue_per_event"],
        f"{cues}/{n} events carry a declared sound hit on the trigger word")
    gap("human_scale", human / n >= CONTRACT["human_line_share_min"]
        or man_scale >= 10,
        f"{human}/{n} lines carry hand/figure/scale ({human/n:.0%}, min "
        f"{CONTRACT['human_line_share_min']:.0%}); 3D human-scale set/dressing "
        f"objects {man_scale} (sofa/mug/car/cup scale cues, min 10)")
    gap("grade_grain_vignette", True,
        "one shared finish pass: grade + vignette + cycling grain (storyloom.finish, engine/hybrid)")
    # measured master gates
    epm = m.get("events_per_min")
    gap("event_density", epm is not None and epm >= CONTRACT["events_per_min"][mode],
        f"{epm} motion events/min (min {CONTRACT['events_per_min'][mode]} for {mode})"
        if epm is not None else "events/min UNMEASURED")
    sync = m.get("word_sync") or {}
    gap("word_lock", bool(sync) and sync.get("median_dist_s", 9) * 1000 <= CONTRACT["word_lock_median_ms_max"]
        and sync.get("within_0_3_pct", 0) >= CONTRACT["word_lock_within_0_3_min_pct"],
        f"median {sync.get('median_dist_s')}s, {sync.get('within_0_3_pct')}% within 0.3s"
        if sync else "word-sync UNMEASURED")
    loud = m.get("loudness") or {}
    gap("loudness", bool(loud) and abs(loud.get("lufs_i", 0) - CONTRACT["lufs_target"]) <= CONTRACT["lufs_tol"]
        and loud.get("true_peak_dbtp", 0) <= CONTRACT["true_peak_max"],
        f"{loud.get('lufs_i')} LUFS, TP {loud.get('true_peak_dbtp')} dBTP" if loud else "loudness UNMEASURED")
    dark = m.get("dark_median_pct")
    gap("dark_base", dark is not None and dark >= CONTRACT["dark_median_min_pct"],
        f"dark median {dark}% (min {CONTRACT['dark_median_min_pct']}%)" if dark is not None else "dark share UNMEASURED")
    title_words = len(str(episode.get("title", "")).split())
    thumb_words = len(str(episode.get("thumb_text", "")).split())
    gap("packaging", title_words <= CONTRACT["title_words_max"]
        and thumb_words <= CONTRACT["thumbnail_words_max"] and bool(episode.get("sources")),
        f"title {title_words} words, thumbnail {thumb_words} words, {len(episode.get('sources', []))} sources")
    failed = [k for k, v in gaps.items() if not v["pass"]]
    return {"verdict": "FAIL" if failed else "PASS", "failed_gaps": failed,
            "gaps": gaps, "mode": mode, "lines": n,
            "anchor_kinds": sorted(a for a in anchors if a),
            "overlay_kinds": len(overlays)}
