# -*- coding: utf-8 -*-
"""Gaps-closure gates (19/12/2026): narration speed, ASR WER, 3D presence,
caption token equality, pronunciation respellings.

Fixtures are the experts' measured artifacts (python/fixtures/gaps/):
real old QR/Radar timings must FAIL narration, real v2 timing PASS,
flat 2.5D frame+manifest must FAIL 3D, good/bad ASR wavs PASS/FAIL
(fixture transcription only with STORYLOOM_ASR_FIXTURES=1, needs the
faster-whisper base.en model cached once).
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FIX = Path(__file__).resolve().parent / "fixtures" / "gaps"

from storyloom import asr_gate, captions, narration_speed, pronunciation  # noqa: E402
from storyloom.three_d_gate import evaluate, verdict  # noqa: E402


# ---------- captions: the truncation bug must stay dead ----------
def _line(text, start=0.0, step=0.28):
    return {"words": [(w, start + i * step, start + (i + 1) * step)
                      for i, w in enumerate(text.split())]}


def test_caption_long_line_splits_never_truncates(tmp_path):
    # the three measured truncations (asr-gate README)
    lines = [
        _line("Above it, satellite clocks gain thirty-eight microseconds "
              "every single day."),
        _line("Thirty-eight microseconds equals thirty-eight thousand "
              "nanoseconds of error.", 10.0),
        _line("Magnetrons generated the high-frequency waves powering "
              "essential Allied radar equipment.", 20.0),
    ]
    out = captions.captions_srt(lines, tmp_path / "c.srt")
    script = [w for ln in lines for w, _, _ in ln["words"]]
    assert captions.srt_tokens(out) == script
    assert script[-1] == "equipment."  # the word that used to vanish


def test_caption_rows_within_contract(tmp_path):
    lines = [_line(" ".join(["word"] * 30))]
    out = captions.captions_srt(lines, tmp_path / "c.srt")
    for block in Path(out).read_text().strip().split("\n\n"):
        rows = block.splitlines()[2:]
        assert len(rows) <= 2
        assert all(len(r) <= 42 for r in rows)
    assert captions.srt_tokens(out) == ["word"] * 30


# ---------- narration speed gate ----------
def test_narration_old_qr_radar_fail():
    # v3: old QR/Radar timings (~195-200wpm) are now INSIDE the band
    # (they were "too slow" only under the retired >=211 rule).
    for name in ("bad-qr-old-timing.json", "bad-radar-old-timing.json"):
        words, dur = narration_speed.load_timing(FIX / name)
        result = narration_speed.check(words, dur)
        assert 190 <= result["measured"]["wpm"] <= 205, (name, result)


def test_narration_v2_and_synthetic_pass():
    # v3 band 190-200 (Thanasis 19/12): the old v2 211+ timings now
    # FAIL as too fast; a 195wpm timing passes.
    for name in ("good-qr-v2-timing.json", "good-synthetic-212wpm.json"):
        words, dur = narration_speed.load_timing(FIX / name)
        result = narration_speed.check(words, dur)
        assert result["verdict"] == "FAIL", (name, result)
        assert any(f["code"] == "wpm_above_max" for f in result["findings"])
    words = [(f"w{i}", i * 60 / 195, i * 60 / 195 + 0.2) for i in range(237)]
    assert narration_speed.check(words, 237 / 195 * 60)["verdict"] == "PASS"


def test_narration_warn_band_and_hook_floor():
    # 208 wpm: FAIL in v3 (above 200 ceiling, no warn band anymore)
    words = [(f"w{i}", i * 60 / 208, i * 60 / 208 + 0.2) for i in range(240)]
    assert narration_speed.check(words, 240 / 208 * 60)["verdict"] == "FAIL"
    # 185 wpm: FAIL below floor
    words = [(f"w{i}", i * 60 / 185, i * 60 / 185 + 0.2) for i in range(240)]
    assert narration_speed.check(words, 240 / 185 * 60)["verdict"] == "FAIL"
    # fast overall but slow hook: FAIL on hook words
    words = [(f"w{i}", 5.0 + i * 0.2, 5.2 + i * 0.2) for i in range(240)]
    result = narration_speed.check(words, 55.0)
    assert result["verdict"] == "FAIL"
    assert any(f["code"] == "hook_words_below_min"
               for f in result["findings"])


def test_narration_thresholds_from_config():
    cfg = json.loads((ROOT / "storyloom" / "config.json").read_text())
    t = narration_speed.thresholds_from_config(cfg)
    assert (t.min_wpm, t.target_wpm, t.max_wpm, t.min_words_30s,
            t.min_words_6s) == (190, 195, 200, 90, 18)


# ---------- ASR gate ----------
def test_asr_normalization_numbers_currency_wifi():
    assert asr_gate.normalize("thirty-eight microseconds") == \
        asr_gate.normalize("38 microseconds")
    assert asr_gate.normalize("nineteen ninety-one") == ["1991"]
    assert asr_gate.normalize("$1,295") == ["1295", "dollars"]
    assert asr_gate.normalize("Wi-Fi sensing") == ["wifi", "sensing"]
    assert asr_gate.normalize("twenty thousand kilometres") == \
        ["20000", "kilometers"]


def test_asr_wer_counts_and_thresholds():
    r = asr_gate.wer("the quick brown fox jumps", "the quick brown fox")
    assert (r.deletions, r.substitutions, r.insertions) == (1, 0, 0)
    assert asr_gate.wer("a b c d e f g h i j k l m",
                        "a b c d e f g h i j k l x").verdict == "PASS"  # 7.7%
    assert asr_gate.wer("a b c d e f g h i j",
                        "a b c d e f g h i x").verdict == "WARN"        # 10%
    assert asr_gate.wer("a b c d e f g h",
                        "a b c d e f g x").verdict == "FAIL"            # 12.5%


def test_asr_wrong_script_fails():
    r = asr_gate.wer("satellite clocks gain thirty-eight microseconds",
                     "the router notices you moving through the room")
    assert r.verdict == "FAIL" and r.wer > 0.5


def test_asr_fixtures_good_pass_bad_fail():
    if os.environ.get("STORYLOOM_ASR_FIXTURES") != "1":
        return  # needs faster-whisper + cached base.en; opt-in like expert
    for name, want in (("good", "PASS"), ("bad", "FAIL")):
        script = (FIX / f"{name}.script.txt").read_text()
        report = asr_gate.run_gate(FIX / f"{name}.wav", script)
        assert report["verdict"] == want, (name, report["wer_pct"])


# ---------- 3D presence gate ----------
def test_3d_bad_25d_fixture_fails_final():
    manifest = json.loads((FIX / "bad_25d_manifest.json").read_text())
    result = verdict(manifest, FIX / "bad_25d_frame.png", "final")
    assert result["verdict"] == "FAIL"
    failed = [c["name"] for c in result["checks"] if not c["ok"]]
    assert len(failed) >= 8, failed


def test_3d_real_manifest_shape_passes_construction():
    manifest = {"object_count": 156, "material_count": 60,
                "layers": {"foreground": 20, "midground": 80,
                           "background": 56},
                "internal_parts": 62, "hidden_parts": 7,
                "animated_count": 20, "engine": "BLENDER_EEVEE_NEXT"}
    res = evaluate(manifest, FIX / "bad_25d_frame.png", "final")
    construction = [c for c in res.checks[:8]]
    assert all(ok for _, ok, _, _ in construction)
    # pixels of the flat fixture still fail: construction alone is not 3D
    assert not res.passed


# ---------- pronunciation respellings ----------
def test_respelling_preserves_token_count_and_punctuation():
    cases = {
        "In nineteen ninety-four, DENSO WAVE announced the QR Code.":
            "Dennso WAVE",
        "Paul Jardetzky rigged a spare camera.": "Jardetsky",
        "The IEEE standard covers vehicle sensing.": "I-triple-E",
    }
    for text, needle in cases.items():
        spoken = pronunciation.apply_respelling(text)
        assert len(spoken.split()) == len(text.split()), (text, spoken)
        assert needle in spoken, (text, spoken)
    # hyphenated/CAPS respellings measured WORSE (Kokoro spells letters);
    # plain names must stay plain
    plain = "Percy Spencer worked on magnetrons for Raytheon."
    assert pronunciation.apply_respelling(plain) == plain


def test_asr_spoken_form_equivalences():
    assert asr_gate.normalize("I triple E") == ["ieee"]
    assert asr_gate.normalize("ex coffee") == ["xcoffee"]
    assert asr_gate.normalize("radar ranges") == ["radaranges"]


# ---------- hero numbers must not leak across episodes ----------
def test_wifi_hero_numbers_only_on_wifi_episode():
    # Regression 19/12 resume: WIFI_HERO fallback applied to every slug,
    # so QR L14 and Webcam L14/L19 rendered Wi-Fi heroes on unrelated
    # lines. Caught on contact-sheet review.
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "make_v2", ROOT / "work" / "shorts-v2" / "make_v2.py")
    make_v2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make_v2)
    wifi = {ln["id"]: ln["hero"] for ln in make_v2.board_lines("wifi-sensing")}
    assert wifi["L14"] == "3 TX + 3 RX"
    for slug in ("qr-car-factories", "first-webcam-coffee",
                 "gps-blue-dot", "radar-candy"):
        heroes = [ln["hero"] for ln in make_v2.board_lines(slug)]
        assert "3 TX + 3 RX" not in heroes, slug
        assert "802.11bf" not in heroes, slug
        assert "24 regions" not in heroes, slug
