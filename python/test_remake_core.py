"""Storyloom remake core: one voice-first engine, short + long, measured QC."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from storyloom import config as config_mod  # noqa: E402
from storyloom.moves import PRESETS, ease_out, preset_timing, progress  # noqa: E402
from storyloom.packaging import check_packaging  # noqa: E402
from storyloom.plan import plan_from_words  # noqa: E402
from storyloom.qc import gate  # noqa: E402
from storyloom.sound import check_loudness, cue_sheet, loudnorm_filter  # noqa: E402
from storyloom.voice import Word, hook_budget, sentences, words_from_timing, wpm  # noqa: E402


def _words(text, start=0.0, per=0.36):
    out, t = [], start
    for token in text.split():
        out.append(Word(token, round(t, 3), round(t + per * 0.9, 3), "u001"))
        t += per
    return out


CANADA_HOOK = ("Ottawa. December second. One government system. About one hundred "
               "twenty-five thousand documents affected, and officials say artificial "
               "intelligence tools appeared to be involved.")


def test_config_valid_and_accent_canonical():
    assert config_mod.validate_config() == []
    cfg = config_mod.load_config()
    assert cfg["palette"]["accent_hidden_layer"] == "#d9822b"
    assert cfg["sound"]["lufs_integrated"] == -14.0
    assert cfg["sound"]["true_peak_max_dbtp"] == -1.0


def test_modes_share_one_core_but_differ_where_measured():
    short, long = config_mod.mode("short"), config_mod.mode("long")
    assert short.canvas == (1080, 1920) and long.canvas == (1920, 1080)
    assert short.raw["wpm"][0] > long.raw["wpm"][1]  # 190-230 vs 155-175
    assert short.rhythm["event_every_seconds"] == 3.0  # REA: event every ~3s
    assert short.rhythm["still_max_undeclared_seconds"] == 2.0
    assert long.rhythm["still_max_undeclared_seconds"] == 2.0
    assert short.moves is not None and short.moves == long.moves  # same moves library


def test_voice_first_word_timing_shapes():
    data = {"beat-01": [{"word": "Ottawa.", "start": 0.0, "end": 0.2, "uid": "u001"},
                        {"word": "December", "start": 1.02, "end": 1.6, "uid": "u001"}]}
    words = words_from_timing(data, beat="beat-01")
    assert [w.text for w in words] == ["Ottawa.", "December"]
    assert len(sentences(_words(CANADA_HOOK))) == 4
    assert 150 < wpm(_words(CANADA_HOOK, per=0.36)) < 180


def test_hook_budget_short_vs_long():
    words = _words(CANADA_HOOK, per=0.28)  # fast short-form delivery
    short_findings = hook_budget(words, config_mod.mode("short"))
    assert not any(f["code"] == "hook-first-word-late" for f in short_findings)
    late = _words(CANADA_HOOK, start=2.0)
    assert any(f["code"] == "hook-first-word-late"
               for f in hook_budget(late, config_mod.mode("short")))
    assert not any(f["code"] == "hook-first-word-late"
                   for f in hook_budget(late, config_mod.mode("long")))


def test_one_sentence_one_image_and_count_up_on_number_word():
    words = _words(CANADA_HOOK)
    plan = plan_from_words(words, config_mod.mode("long"))
    assert plan.coverage == 1.0
    count_events = [e for e in plan.events if e.preset == "count-up"]
    assert count_events and count_events[0].word.lower().strip(".,") in {
        "one", "hundred", "twenty-five", "thousand"}
    # every event is declared on a real word start (word-lock by construction)
    starts = {round(w.start, 3) for w in words}
    assert all(round(e.at, 3) in starts for e in plan.events)


def test_rhythm_gap_filled_with_micro_event_not_cut():
    # one long sentence, sparse words: gap must be filled on words, no world-cut
    words = _words(" ".join(["evidence"] * 40) + ".", per=0.5)
    plan = plan_from_words(words, config_mod.mode("short"))
    assert plan.events_per_min >= 15
    assert not any(e.preset == "world-cut" for e in plan.events)
    assert any(e.preset in ("push-in", "anchor-pan") for e in plan.events)


def test_moves_presets_numeric():
    moves = config_mod.mode("short").moves
    for name in PRESETS:
        timing = preset_timing(name, moves)
        assert 0.1 <= timing["enter_seconds"] <= 0.8
        assert timing["exit_seconds"] == round(timing["enter_seconds"] * 0.5, 3)
    assert ease_out(0) == 0 and abs(ease_out(1) - 1) < 1e-6
    assert ease_out(0.5) > 0.8  # fast-out bezier(0.16,1,0.3,1)
    assert progress(5.0, 5.0, 0.45) == 0
    assert progress(5.45, 5.0, 0.45) > 0.99


def test_sound_template_and_cues_on_events():
    mode = config_mod.mode("long")
    assert loudnorm_filter(mode) == "loudnorm=I=-14.0:TP=-1.0:LRA=4.0"
    plan = plan_from_words(_words(CANADA_HOOK), mode)
    cues = cue_sheet(plan, mode)
    assert [c["at"] for c in cues] == [round(e.at, 3) for e in plan.events]
    assert check_loudness({"lufs_i": -14.2, "true_peak_dbtp": -1.4}, mode) == []
    bad = check_loudness({"lufs_i": -11.0, "true_peak_dbtp": 0.5}, mode)
    assert {f["code"] for f in bad} == {"loudness", "true-peak"}


def test_packaging_rules():
    mode = config_mod.mode("long")
    ok = {"title": "The Breach Canada Cannot Explain", "thumbnail_words": "125,000 FILES",
          "promise_fulfilled_by_s": 25}
    assert check_packaging(ok, mode) == []
    bad = {"title": "THE BREACH CANADA CANNOT EXPLAIN AT ALL TODAY NOW",
           "thumbnail_words": "The Breach Canada Cannot Explain", "promise_fulfilled_by_s": 90}
    codes = {f["code"] for f in check_packaging(bad, mode)}
    assert "packaging-thumbnail-words" in codes and "packaging-promise-late" in codes


def _measured(**over):
    base = {"duration_s": 90.0, "events_per_min": 20.0, "dark_median_pct": 67.0,
            "still_runs": [[10.0, 10.6]], "loudness": {"lufs_i": -14.2, "true_peak_dbtp": -1.4},
            "word_sync": {"median_dist_s": 0.08, "within_0_3_pct": 96.0, "words": 300}}
    base.update(over)
    return base


def test_qc_gate_pass_warn_fail_and_declared_hold():
    mode = config_mod.mode("short")
    assert gate(_measured(), mode)["verdict"] == "PASS"  # REA medians pass
    assert gate(_measured(word_sync={"median_dist_s": 0.13, "within_0_3_pct": 85.0,
                                     "words": 300}), mode)["verdict"] == "WARN"
    still = _measured(still_runs=[[10.0, 13.5]])
    assert gate(still, mode)["verdict"] == "FAIL"  # undeclared still > 2s
    held = gate(still, mode, declared_holds=[(10.0, 13.5, "held payoff")])
    assert held["verdict"] == "PASS"
    loud = _measured(loudness={"lufs_i": -14.0, "true_peak_dbtp": 0.8})
    assert gate(loud, mode)["verdict"] == "FAIL"  # Keyframes TP>0 is not copied
