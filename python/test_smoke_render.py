"""The generic smoke renderer, end to end for both formats, plus the v3 visual gates."""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageChops  # noqa: E402

from storyloom import config as config_mod  # noqa: E402
from storyloom import render, visual_gates_v3  # noqa: E402
from storyloom.captions import srt_tokens  # noqa: E402
from storyloom.plan import plan_from_words  # noqa: E402
from storyloom.qc import _fps, probe  # noqa: E402
from storyloom.voice import Word  # noqa: E402

TEXT = "Your router knows you are here. It counts nine thousand echoes."
WORDS = [Word(w, round(i * 0.3, 2), round(i * 0.3 + 0.25, 2)) for i, w in enumerate(TEXT.split())]


def _frame(name, t, captions=True, **kw):
    mode = config_mod.mode(name)
    canvas = tuple(v // 2 for v in mode.canvas)
    return render._draw_frame(t, plan_from_words(WORDS, mode), mode, canvas, "", kw.get("count"), kw.get("at"),
                              kw.get("noun", ""), render._burned_captions(WORDS, mode) if captions else None)


def test_short_captions_sit_inside_the_configured_safe_area():
    cap = config_mod.load_config()["modes"]["short"]["caption"]
    with_text = _frame("short", 0.7)
    box = ImageChops.difference(with_text, _frame("short", 0.7, captions=False)).getbbox()
    w, h = with_text.size
    assert box, "no caption was drawn"
    assert cap["safe_y"][0] * h - 2 <= box[1] and box[3] <= cap["safe_y"][1] * h + 2
    assert cap["safe_x"][0] * w - 2 <= box[0] and box[2] <= cap["safe_x"][1] * w + 2


def test_short_count_panel_stays_above_the_captions():
    """At full push-in, where the anchor is largest."""
    cap = config_mod.load_config()["modes"]["short"]["caption"]
    plain = _frame("short", 6.0, captions=False)
    panel = _frame("short", 6.0, captions=False, count=9000, at=1.0, noun="echoes")
    changed = ImageChops.difference(plain, panel).convert("L").point(lambda v: 255 * (v > 40))
    box = changed.getbbox()     # over 40: the contrast grade shifts every pixel slightly
    assert box and box[3] <= cap["safe_y"][0] * plain.size[1]


def test_long_mode_burns_nothing_in():
    assert render._burned_captions(WORDS, config_mod.mode("long")) is None


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg is not installed")
@pytest.mark.parametrize("name", ["short", "long"])
def test_smoke_master_carries_every_word_as_a_soft_caption(name, tmp_path):
    mode = config_mod.mode(name)
    out = tmp_path / "smoke.mp4"
    render.render_smoke(out, WORDS, plan_from_words(WORDS, mode), mode, duration=1.0,
                        canvas=tuple(v // 4 for v in mode.canvas))
    meta = probe(out)
    assert meta["subtitle_streams"] == 1 and meta["subtitle_languages"] == ["eng"]
    assert srt_tokens(out.with_suffix(".srt")) == TEXT.split()


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg is not installed")
def test_ffmpeg_failure_reports_ffmpegs_own_message(tmp_path):
    mode = config_mod.mode("short")
    with pytest.raises(RuntimeError, match="missing.wav"):
        render.render_smoke(tmp_path / "x.mp4", WORDS, plan_from_words(WORDS, mode), mode, duration=1.0,
                            voice_wav=tmp_path / "missing.wav", canvas=(270, 480))


def test_unknown_frame_rate_does_not_crash_the_probe():
    assert _fps({"avg_frame_rate": "0/0", "r_frame_rate": "30/1"}) == 30.0
    assert _fps({"avg_frame_rate": "0/0"}) == 0.0
    assert round(_fps({"avg_frame_rate": "30000/1001"}), 2) == 29.97


def test_flat_hero_gate_uses_its_own_thresholds(tmp_path):
    """The caption gate's THRESHOLDS used to overwrite this gate's, so it raised KeyError."""
    still = tmp_path / "still.png"
    Image.new("RGB", (320, 568), (20, 20, 20)).save(still)
    result = visual_gates_v3.evaluate({"signal": {"hero_kind": "flat_rings"}}, still)
    assert not result.passed
    assert "depth_spread>=min" in [c[0] for c in result.failures]
    json.dumps(result.metrics)
