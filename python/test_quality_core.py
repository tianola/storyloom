"""Quality-bar core (2026-12-19): finish/depth/gates shared by short+long.

Regression intent: a future episode cannot silently ship flat, thin-stroked,
caption-less or draft-resolution masters; QC cuts them by measurement.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from storyloom import config as config_mod  # noqa: E402
from storyloom.finish import Finisher, ScaledDraw  # noqa: E402
from storyloom.packaging import check_packaging  # noqa: E402
from storyloom.plan import plan_from_words  # noqa: E402
from storyloom.qc import gate  # noqa: E402
from storyloom.sound import check_cue_sheet, cue_sheet  # noqa: E402
from storyloom.voice import Word  # noqa: E402


def _measured(**over):
    base = {"duration_s": 72.1, "width": 1080, "height": 1920, "fps": 30.0,
            "events_per_min": 24.0, "dark_median_pct": 67.0, "still_runs": [],
            "loudness": {"lufs_i": -14.1, "true_peak_dbtp": -1.4},
            "word_sync": {"median_dist_s": 0.025, "within_0_3_pct": 100.0, "words": 237},
            "audio_channels": 2, "audio_sample_rate": 48000, "subtitle_streams": 1,
            "hook": {"events_first_6s": 2, "events_first_12s": 4, "first_event_t": 2.1},
            "color": {"saturation_mean": 0.2, "black_clip_pct": 10.0, "white_clip_pct": 0.5}}
    base.update(over)
    return base


def test_quality_block_drives_both_modes():
    cfg = config_mod.load_config()
    q = cfg["quality"]
    assert q["depth"]["parallax_planes_min"] >= 3
    assert q["sound"]["hit_per_event"] and q["sound"]["act_music_states_min"] >= 3
    assert q["gates"]["final_canvas_exact"] and q["gates"]["subtitle_stream_required"]
    assert config_mod.mode("short").canvas == (1080, 1920)
    assert config_mod.mode("long").canvas == (1920, 1080)


def test_finish_pass_is_not_a_darkening_bug():
    from PIL import Image
    img = Image.new("RGB", (216, 384), (90, 84, 76))
    out = Finisher(config_mod.load_config()["quality"]).finish(img, 1.0)
    assert out.size == img.size
    px = list(out.resize((8, 8)).getdata())
    mean = sum(sum(p) / 3 for p in px) / len(px)
    assert mean > 45  # grain/vignette must never divide the image to black


def test_scaled_draw_scales_strokes_not_coordinates():
    calls = []

    class Fake:
        def line(self, xy, fill=None, width=1):
            calls.append((xy, width))

    ScaledDraw(Fake(), 1.5).line([(0, 0), (10, 10)], width=4)
    assert calls == [([(0, 0), (10, 10)], 6)]


def test_qc_cuts_draft_canvas_and_missing_captions():
    mode = config_mod.mode("short")
    assert gate(_measured(), mode)["verdict"] == "PASS"
    draft = gate(_measured(width=720, height=1280), mode)
    assert draft["verdict"] == "FAIL"
    assert any(f["code"] == "final-canvas" for f in draft["findings"])
    nocap = gate(_measured(subtitle_streams=0), mode)
    assert nocap["verdict"] == "FAIL"
    mono = gate(_measured(audio_channels=1, audio_sample_rate=24000), mode)
    assert mono["verdict"] == "FAIL"


def test_qc_hook_and_color_warn_not_silent():
    mode = config_mod.mode("short")
    weak = gate(_measured(hook={"events_first_6s": 1, "events_first_12s": 3,
                                "first_event_t": 4.0},
                          color={"saturation_mean": 0.6, "black_clip_pct": 50.0,
                                 "white_clip_pct": 20.0}), mode)
    codes = {f["code"] for f in weak["findings"]}
    assert {"hook-events-6s", "hook-events-12s", "saturation",
            "black-clipping", "white-clipping"} <= codes


def test_packaging_promise_and_variants_required():
    mode = config_mod.mode("short")
    ok = {"title": "Your Router Can Sense You", "thumbnail_words": "NO CAMERA",
          "thumbnail_variants": 3, "promise_fulfilled_by_s": 2.5}
    assert check_packaging(ok, mode) == []
    bad = {"title": "Your Router Can Sense You", "thumbnail_words": "NO CAMERA"}
    codes = {f["code"] for f in check_packaging(bad, mode)}
    assert "packaging-promise-missing" in codes


def test_every_event_has_a_sound_hit():
    words = [Word(w, i * 0.36, i * 0.36 + 0.3, "u001")
             for i, w in enumerate("Your router has no camera yet it notices movement".split())]
    mode = config_mod.mode("short")
    plan = plan_from_words(words, mode)
    cues = cue_sheet(plan, mode)
    assert check_cue_sheet(cues, plan.events) == []
    assert all("hit-on-word" in c["layers"] for c in cues)
    assert check_cue_sheet(cues[1:], plan.events)  # dropping one is caught
