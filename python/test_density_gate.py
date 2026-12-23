# -*- coding: utf-8 -*-
"""Regression tests: density gate must FAIL flat/slop episodes and PASS
dense ones, for short AND long (same core, mode config only)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from storyloom.density import audit, CONTRACT

MEASURED_OK = {"max_still_s": 0.5, "events_per_min": 21.0,
               "word_sync": {"median_dist_s": 0.03, "within_0_3_pct": 100.0},
               "loudness": {"lufs_i": -14.1, "true_peak_dbtp": -1.4},
               "dark_median_pct": 66.0}
EP = {"title": "Einstein Keeps Your Blue Dot Honest", "thumb_text": "TIME DRIFTS",
      "theme": "night_city", "sources": ["https://example.org"]}

def dense_lines(n=27):
    anchors = ["phone", "satellite", "earth", "clock", "citymap", "labclock", "groundstation"]
    overlays = [["ring"], ["openpanels"], ["orbitring"], ["merge"], ["drift"],
                ["dial"], ["beam"], ["layers"], ["hand"], ["spheres"]]
    return [{"anchor": anchors[i % len(anchors)], "overlays": overlays[i % len(overlays)],
             "cue": "tick", "label": "LABEL", "hero": "38" if i % 6 == 0 else None}
            for i in range(n)]

def test_dense_short_passes():
    r = audit(EP, dense_lines(), MEASURED_OK, mode="short")
    assert r["verdict"] == "PASS", r["failed_gaps"]

def test_dense_long_passes_same_core():
    m = dict(MEASURED_OK, events_per_min=12.0)
    r = audit(EP, dense_lines(120), m, mode="long")
    assert r["verdict"] == "PASS", r["failed_gaps"]

def test_flat_episode_fails():
    flat = [{"anchor": "phone", "overlays": [], "cue": None, "label": None, "hero": None}
            for _ in range(27)]
    r = audit(EP, flat, MEASURED_OK, mode="short")
    assert r["verdict"] == "FAIL"
    for gap in ("materials", "set_dressing", "typography", "sound_hits", "human_scale"):
        assert gap in r["failed_gaps"], gap

def test_unmeasured_master_fails():
    r = audit(EP, dense_lines(), {}, mode="short")
    assert r["verdict"] == "FAIL"
    for gap in ("micro_animation", "event_density", "word_lock", "loudness", "dark_base"):
        assert gap in r["failed_gaps"], gap

def test_still_and_wordlock_and_loudness_fail():
    m = dict(MEASURED_OK, max_still_s=3.4,
             word_sync={"median_dist_s": 0.42, "within_0_3_pct": 55.0},
             loudness={"lufs_i": -11.0, "true_peak_dbtp": 0.4})
    r = audit(EP, dense_lines(), m, mode="short")
    assert r["verdict"] == "FAIL"
    for gap in ("micro_animation", "word_lock", "loudness"):
        assert gap in r["failed_gaps"], gap

def test_packaging_fails_without_sources_or_long_thumb():
    ep = dict(EP, sources=[], thumb_text="ONE TWO THREE FOUR FIVE")
    r = audit(ep, dense_lines(), MEASURED_OK, mode="short")
    assert "packaging" in r["failed_gaps"]

def test_contract_thresholds_present():
    for key in ("anatomy_line_share_min", "human_line_share_min", "events_per_min",
                "still_max_s", "word_lock_median_ms_max", "lufs_target"):
        assert key in CONTRACT
