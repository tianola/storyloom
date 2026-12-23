"""Storyloom v10 voice-performance tests.

Direction covers the exact v9 script with a justified emotion and a
caused pause per beat; monotone and pause-free fixtures FAIL the
voice gates by name; the directed pause plan sums to a human
sentence rhythm, not v9's 57 ms mean gap.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "work/shorts-v10"))

import voice_direction as vd  # noqa: E402
import voice_gates as vg  # noqa: E402


def _script():
    return [l.strip() for l in
            (ROOT / "work/shorts-v10/script/script-en.txt")
            .read_text("utf-8").splitlines() if l.strip()]


def test_direction_covers_script_exactly():
    lines = _script()
    assert len(lines) == 27
    assert vd.validate(lines) == []
    assert [d["line"] for d in vd.DIRECTION] == list(range(1, 28))


def test_every_emotion_is_justified_and_not_theatrical():
    for d in vd.DIRECTION:
        assert d["reason"].strip(), d
        assert d["intensity"] <= 0.85, d
        assert d["emphasis"], d


def test_pause_plan_is_human_not_v9():
    pauses = [d["pause_after_ms"] for d in vd.DIRECTION[:-1]]
    assert min(pauses) >= 240
    assert 380 <= sum(pauses) / len(pauses) <= 520
    assert max(pauses) <= 900
    # reveal/payoff stops are the longest, by cause
    by_line = vd.BY_LINE
    assert by_line[11]["pause_after_ms"] >= 600   # before skeleton
    assert by_line[26]["pause_after_ms"] >= 700   # before final question


def test_fear_and_sadness_are_slower_than_joy():
    by = vd.BY_LINE
    assert by[13]["kokoro_speed"] < by[7]["kokoro_speed"]    # terror<joy
    assert by[24]["kokoro_speed"] < by[23]["kokoro_speed"]   # sadness<joy
    assert by[24]["pitch_st"] < by[23]["pitch_st"]
    assert by[13]["exaggeration"] > by[4]["exaggeration"]


def test_flat_fixture_fails_by_name():
    result = vg.validate(*vg.fixture_flat())
    assert not result["passed"]
    names = " ".join(result["failures"])
    for gate in ("wpm_overall", "sentence_pauses_real",
                 "pitch_colour", "pace_varies_by_beat"):
        assert gate in names


def test_no_pause_fixture_fails_by_name():
    result = vg.validate(*vg.fixture_no_pauses())
    assert not result["passed"]
    assert any("sentence_pauses" in f for f in result["failures"])


def test_ab_lines_cover_emotion_arc():
    emotions = {vd.BY_LINE[n]["emotion"] for n in vd.AB_LINES}
    assert {"curiosity", "surprise", "terror", "joy",
            "sadness", "fear"} <= emotions
