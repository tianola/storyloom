"""Storyloom v11 voice tests: chosen natural voice, no DSP.

Thanasis rejected the v10 directed Chatterbox voice as unnatural
and chose the Kokoro am_michael natural sample (speed 1.00).
Naturalness is his listening judgment, not a metric; these tests
only pin the recipe: same script, paragraph groups covering every
line once, structural pauses only between groups, sanity checks
that fail on broken marks/clipping.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "work/shorts-v11"))

import voice_v11 as vv  # noqa: E402


def _script():
    return [l.strip() for l in
            (ROOT / "work/shorts-v11/script/script-en.txt")
            .read_text("utf-8").splitlines() if l.strip()]


def test_script_unchanged_from_v10():
    v10 = [l.strip() for l in
           (ROOT / "work/shorts-v10/script/script-en.txt")
           .read_text("utf-8").splitlines() if l.strip()]
    assert _script() == v10
    assert len(_script()) == 27


def test_groups_cover_every_line_once_in_order():
    flat = [ln for idxs, _p, _w in vv.GROUPS for ln in idxs]
    assert flat == list(range(1, 28))
    # paragraph continuity: far fewer joins than 27 isolated lines
    assert len(vv.GROUPS) <= 8
    for _idxs, pause, why in vv.GROUPS[:-1]:
        assert 400 <= pause <= 800
        assert why.strip()
    assert vv.GROUPS[-1][1] == 0


def test_recipe_is_the_chosen_sample():
    assert vv.VOICE == "am_michael"
    assert vv.SPEED == 1.0
    assert vv.TRIM_KEEP_MS == 80
    assert vv.PEAK_DB == -1.5


def test_sanity_fails_on_broken_marks():
    lines = _script()
    marks = [{"word": t, "line": i + 1,
              "start_s": i * 0.4, "end_s": i * 0.4 + 0.3}
             for i, t in enumerate(
                 [t for l in lines for t in l.split()])]
    pcm = (np.sin(np.linspace(0, 100, 24000)) * 10000).astype(np.int16)
    assert vv.sanity(pcm, marks, lines)["passed"]
    broken = [dict(m) for m in marks]
    broken[5]["word"] = "WRONG"
    result = vv.sanity(pcm, broken, lines)
    assert not result["passed"]
    assert any("script tokens" in f for f in result["failures"])
    clipped = np.full(24000, 32767, dtype=np.int16)
    assert not vv.sanity(clipped, marks, lines)["passed"]
