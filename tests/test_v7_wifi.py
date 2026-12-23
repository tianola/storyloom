"""Storyloom v7 Wi-Fi proof tests: timing, gates, script honesty."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "work/shorts-v7"))

import gates_v7  # noqa: E402
import v7_core as core  # noqa: E402
from storyloom import story_loops, visual_alignment as va  # noqa: E402

HERE = ROOT / "work/shorts-v7"


def test_timing_one_clock():
    timing = json.loads((HERE / "timing.json").read_text("utf-8"))
    assert timing["fps"] == 30
    assert 172 <= timing["wpm"] <= 188  # ~180, no time-stretch
    assert abs(core.DUR - timing["duration_s"]) < 1e-9
    assert len(core.SHOTS) == 23
    assert core.SHOTS[0][1] == 0.0
    assert abs(core.SHOTS[-1][2] - core.DUR) < 0.01
    for a, b in zip(core.SHOTS, core.SHOTS[1:]):
        assert abs(a[2] - b[1]) < 0.01
    assert len(core.hard_cuts()) == 5


def test_gates_v7_with_framing_probe():
    rows = json.loads((HERE / "framing-probe.json").read_text("utf-8"))
    result = gates_v7.validate_all(framing_rows=rows)
    assert result["passed"], result["failures"]


def test_beat_sheet_and_alignment_pass():
    sheet = json.loads((HERE / "beat-sheet.json").read_text("utf-8"))
    r = story_loops.validate_beat_sheet(sheet)
    assert r["passed"], r["failures"]
    assert r["metrics"]["peak_open_loops"] <= 2
    manifest = json.loads(
        (HERE / "alignment-manifest.json").read_text("utf-8"))
    marks = json.loads(
        (HERE / "word_marks-en.json")
        .read_text("utf-8"))["marks"]
    script = (HERE / "script/script-en.txt").read_text("utf-8")
    r2 = va.validate_alignment(script, marks, manifest)
    assert r2["passed"], r2["failures"]
    assert r2["metrics"]["coverage"] >= 0.90
    assert r2["metrics"]["contradictions"] == 0


def test_script_honesty():
    script = (HERE / "script/script-en.txt").read_text("utf-8")
    low = script.lower()
    # MIT custom radio, CMU same room, standard = measurements
    assert "custom radio" in low and "thousand times weaker" in low
    assert "same room, controlled lab" in low
    assert "not secretly filming" in low
    assert "802.11bf" in script
    # no clickbait/dopamine claims, payoff question last, no outro
    for bad in ("dopamine", "addictive", "subscribe",
                "thanks for watching", "you won't believe"):
        assert bad not in low
    last = [l for l in script.splitlines() if l.strip()][-1]
    assert "who controls the switch" in last


def test_gait_and_signal_model():
    assert gates_v7.validate_gait() == []
    assert gates_v7.validate_signal_model() == []
    assert abs(core.HEIGHT_M - 1.777) < 0.01
    assert core.foot_plant_slide_m(core.ROOT_SPEED) <= 0.008
