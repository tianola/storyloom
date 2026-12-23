"""v9 story-architecture gates: fixtures FAIL, honest sheet PASS.

Techniques (Charles Zheng reverse-engineering, adopted as story
architecture only; no assets/branding/music/voice/text copied):
promise clock, Chekhov plant/payoff, hook frame0, function-before-
name, number anchor, midpoint deficit, closing bookend, question
ladder, honesty.  Retention effect is NOT claimed by these tests.
"""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from storyloom import story_architecture as sa  # noqa: E402


def test_honest_sheet_passes():
    r = sa.validate_architecture(sa._base_sheet())
    assert r["passed"], r["failures"]
    assert r["metrics"]["question_gap_max_s"] <= 12.0
    assert 0.40 <= r["metrics"]["midpoint_frac"] <= 0.60


def test_fixtures_fail():
    for name, fixture in [
            ("generic", sa.fixture_generic),
            ("no_plant_payoff", sa.fixture_no_plant_payoff),
            ("no_clock", sa.fixture_no_clock),
            ("name_first", sa.fixture_name_first),
            ("number_no_anchor", sa.fixture_number_no_anchor)]:
        r = sa.validate_architecture(fixture())
        assert not r["passed"], f"fixture {name} unexpectedly passed"


def test_clock_monotonic_freeze_endpoints():
    freezes = [{"start_s": 10.0, "end_s": 13.0}]
    vals = [sa.clock_value(t / 10, 0.0, 76.0, freezes) for t in range(801)]
    assert all(b >= a for a, b in zip(vals, vals[1:]))
    assert sa.clock_value(0.0, 0.0, 76.0, freezes) == 0.0
    assert sa.clock_value(76.0, 0.0, 76.0, freezes) == 1.0
    assert sa.clock_value(10.0, 0.0, 76.0, freezes) == \
        sa.clock_value(12.9, 0.0, 76.0, freezes)


def test_each_technique_mutation_fails():
    base = sa._base_sheet()
    mutations = []
    s = copy.deepcopy(base); s["story_architecture"]["hook_frame0"]["visible_at_s"] = 2.0; mutations.append(s)
    s = copy.deepcopy(base); s["story_architecture"]["midpoint_deficit"]["at_s"] = 20.0; mutations.append(s)
    s = copy.deepcopy(base); s["story_architecture"]["closing_contrast_bookend"]["cta"] = True; mutations.append(s)
    s = copy.deepcopy(base); s["story_architecture"]["question_ladder"] = s["story_architecture"]["question_ladder"][:2]; mutations.append(s)
    s = copy.deepcopy(base); s["story_architecture"]["honesty"]["fake_progress"] = True; mutations.append(s)
    s = copy.deepcopy(base); s["story_architecture"]["numbers"][0]["anchor"]["ratio_claimed"] = 5.0; mutations.append(s)
    for s in mutations:
        assert not sa.validate_architecture(s)["passed"]
