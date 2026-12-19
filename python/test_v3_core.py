# -*- coding: utf-8 -*-
"""Storyloom v3 core gates (19/12/2026): narration band, qc_v3 hard
gates (missing=FAIL, v2 pattern FAIL), shots grammar, bottom captions,
no-flat-hero, sound gates. Expert fixtures integrated."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from storyloom import captions_v3 as cap  # noqa: E402
from storyloom import narration_speed, narration_v3, sound_v3  # noqa: E402
from storyloom.qc_v3.engine import evaluate, load_json  # noqa: E402

TPL = ROOT / "storyloom" / "qc_v3" / "templates" / "short.json"


def _good_manifest():
    return {
        "schema_version": 3, "episode_id": "fixture-v3", "format": "short",
        "duration_s": 73.0,
        "metrics": {
            "narration": {"wpm": 195, "words_first_6s": 20,
                          "first_word_s": 0.04, "asr_wer_pct": 2.5,
                          "pitch_shift_semitones": 0.0},
            "hook": {"object_frame0": 1, "contradiction_by_s": 2.1,
                     "question_by_s": 0.55, "answer_on_word": 1,
                     "events_6s": 5, "events_12s": 9, "promise_s": 4.4},
            "motion": {"scenes_count": 31, "cuts_count": 23,
                       "events_count": 56, "camera_move_share_pct": 100,
                       "camera_moves_count": 31, "max_same_frame_s": 0.4,
                       "still_share_pct": 8.0, "median_max_still_s": 0.2,
                       "sentence_image_coverage_pct": 100},
            "captions": {"bottom_share_pct": 100, "safe_zone_violations": 0,
                         "font_px_at_320": 21.3,
                         "word_highlight_share_pct": 100,
                         "max_words_per_cue": 4,
                         "script_equality_pct": 100, "contrast_ratio": 7.0},
            "visuals": {"flat_2d_hero_count": 0, "hero_3d_share_pct": 100,
                        "detail_median_pct": 13.0, "sparse_sample_pct": 0.5,
                        "empty_shots": 0, "three_d_objects_min": 113,
                        "three_d_internal_parts_min": 12},
            "labels": {"off_screen": 0, "max_words_per_label": 3,
                       "max_chars": 24, "labels_count": 25},
            "grade": {"dark_pixel_median_pct": 65, "saturation_median": 0.16,
                      "black_clip_pct": 0.4, "white_clip_pct": 0.2},
            "sound": {"lufs": -14.05, "true_peak_dbtp": -1.35,
                      "sfx_onsets_count": 30, "sfx_event_coverage_pct": 100,
                      "music_bed_presence_pct": 100,
                      "music_bed_character": 1, "silences_over_0_7s": 0,
                      "max_cue_gap_s": 3.8},
            "sync": {"pct_within_300ms": 100, "median_ms": 0,
                     "ambiguous": 0, "missing": 0},
        },
    }


def test_qc_v3_good_passes_all():
    report = evaluate(_good_manifest(), load_json(TPL))
    assert report["verdict"] == "PASS", report["failed_gates"]
    assert report["counts"]["total"] >= 55


def test_qc_v3_missing_measurement_fails():
    m = _good_manifest()
    del m["metrics"]["narration"]["asr_wer_pct"]
    report = evaluate(m, load_json(TPL))
    assert report["verdict"] == "FAIL"
    assert "narration.asr_wer" in report["failed_gates"]


def test_qc_v3_v2_pattern_fails():
    m = _good_manifest()
    m["metrics"]["narration"]["wpm"] = 216.3
    m["metrics"]["motion"].update({"scenes_count": 3, "cuts_count": 0,
                                   "camera_move_share_pct": 5})
    m["metrics"]["captions"]["bottom_share_pct"] = 0
    m["metrics"]["visuals"]["flat_2d_hero_count"] = 1
    report = evaluate(m, load_json(TPL))
    assert report["verdict"] == "FAIL"
    for gate in ("narration.wpm", "motion.cuts_per_min",
                 "captions.bottom_share", "visuals.flat_2d_hero"):
        assert gate in report["failed_gates"], gate


def test_narration_band_both_sides():
    for wpm, verdict in ((185, "FAIL"), (195, "PASS"), (216, "FAIL")):
        words = [(f"w{i}", i * 60 / wpm, i * 60 / wpm + 0.2)
                 for i in range(237)]
        assert narration_speed.check(
            words, 237 / wpm * 60)["verdict"] == verdict, wpm


def test_captions_bottom_safe_zone():
    words = [cap.Word(w, i * 0.3, i * 0.3 + 0.28) for i, w in
             enumerate("your router can see you moving".split())]
    phrases = cap.chunk_phrases(words)
    assert phrases and all(len(p.words) <= 4 for p in phrases)
    layout, _ = cap.layout_caption(phrases[0], (1080, 1920))
    cy = (layout.plate[1] + layout.plate[3]) / 2 / 1920
    assert 0.68 <= cy <= 0.83
    assert layout.plate[2] <= 0.86 * 1080


def test_sound_gates_cut_flat_mono():
    flat = {"lufs_integrated": -14.0, "true_peak_dbtp": -1.4,
            "clipping_samples": 0, "silences_over_0_7s": [],
            "cue_count": 30, "cue_gap_max_s": 3.0, "events_per_min": 25,
            "onsets_per_s": 2.8, "stereo_correlation": 1.0,
            "lra_lu": 1.18, "low200_share": 0.216}
    fails = sound_v3.gates(flat)
    assert any("LRA" in f for f in fails)
    assert any("200Hz" in f for f in fails)
    assert any("stereo" in f for f in fails)


def test_config_v3_numbers():
    cfg = json.loads((ROOT / "storyloom" / "config.json").read_text())
    assert cfg["modes"]["short"]["wpm"] == [190, 200]
    assert cfg["modes"]["short"]["caption"]["position"] == "bottom-center"
    assert cfg["gates"]["narration_speed"]["max_wpm"] == 200
    assert cfg["gates"]["v3"]["flat_2d_hero_max"] == 0
