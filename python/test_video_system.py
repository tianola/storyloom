"""The video system: generator, validator and lint, on synthetic storyboards (no renders)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import video_system as V  # noqa: E402

SYSTEM = V.load_system()


def board():
    return {"beats": {
        "beat-01": {"scene": "document", "cut": "transform"},
        "beat-02": {"scene": "flow-diagram"},
        "beat-03": {"scene": "layer-stack", "cut": "steady"},
    }}


class LoadAndValidate(unittest.TestCase):
    def test_the_default_system_is_complete(self):
        self.assertEqual(V.validate_system(SYSTEM), [])
        self.assertEqual(SYSTEM["name"], "storyloom-video-system")

    def test_a_system_missing_a_section_is_refused_by_name(self):
        broken = {k: v for k, v in SYSTEM.items() if k != "timing"}
        self.assertIn("video system: missing section 'timing'", V.validate_system(broken))

    def test_a_system_missing_an_element_move_is_refused(self):
        broken = json.loads(json.dumps(SYSTEM))
        broken["elements"]["title"]["move"] = ""
        self.assertIn("video system: element 'title' names no move", V.validate_system(broken))

    def test_the_canada_system_covers_all_nineteen_beats(self):
        canada = V.load_system(ROOT / "workflow" / "video_system_canada_ai_cyber.json")
        self.assertEqual(V.validate_system(canada), [])
        ep = json.loads((ROOT / "work" / "canada-ai-cyber" / "storyboard.json").read_text(encoding="utf-8"))
        self.assertEqual(set(canada["per_beat"]), set(ep["beats"]))


class Generate(unittest.TestCase):
    def test_every_beat_gets_a_look_font_colour_timing_and_move(self):
        spec = V.generate_spec(board(), SYSTEM, {"beat-01": 12.0, "beat-02": 9.0, "beat-03": 15.0})
        self.assertEqual(V.lint_spec(spec), [])
        first = spec["beats"]["beat-01"]
        self.assertEqual(first["cut"], "transform")
        self.assertEqual(first["moves"]["camera"], "quick-cuts")
        self.assertEqual(first["seconds"], 12.0)

    def test_a_beat_with_no_cut_takes_the_travel_default(self):
        spec = V.generate_spec(board(), SYSTEM)
        self.assertEqual(spec["beats"]["beat-02"]["cut"], "travel")
        self.assertEqual(spec["beats"]["beat-02"]["moves"]["camera"], "slow-linear-drift")

    def test_a_per_beat_override_wins_over_the_cut(self):
        canada = V.load_system(ROOT / "workflow" / "video_system_canada_ai_cyber.json")
        spec = V.generate_spec(board(), canada)
        self.assertEqual(spec["beats"]["beat-01"]["cut"], "transform")
        self.assertIn("hook", spec["beats"]["beat-01"]["note"])

    def test_the_palette_carries_oklch_beside_hex(self):
        spec = V.generate_spec(board(), SYSTEM)
        colours = spec["beats"]["beat-01"]["colours_oklch"]
        self.assertTrue(colours["accent"].startswith("oklch("))
        self.assertEqual(spec["beats"]["beat-01"]["colours"]["accent"], "#d9822b")


class Lint(unittest.TestCase):
    def test_a_beat_with_no_scene_and_no_moves_is_named(self):
        spec = {"system": "x", "beats": {"beat-99": {"look": None, "fonts": {}, "colours": {},
                                                     "timing": {}, "moves": {}, "scene": None}}}
        fields = {(f["beat"], f["field"]) for f in V.lint_spec(spec)}
        for field in ("look", "fonts.display", "fonts.bold", "fonts.regular", "colours",
                      "timing", "seconds", "scene"):
            self.assertIn(("beat-99", field), fields)

    def test_the_lint_reports_only_and_rewrites_nothing(self):
        spec = V.generate_spec(board(), SYSTEM)
        before = json.dumps(spec, sort_keys=True)
        V.lint_spec(spec)
        self.assertEqual(json.dumps(spec, sort_keys=True), before)

    def test_the_prompt_text_names_the_system_look_fonts_and_moves(self):
        text = V.system_prompt_text(SYSTEM)
        for needle in ("VIDEO SYSTEM", "Inter", "#d9822b", "transform", "slow-linear-drift"):
            self.assertIn(needle, text)

    def test_check_and_generate_on_a_synthetic_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "storyboard.json").write_text(json.dumps(board()), encoding="utf-8")
            (ep / "shot_lengths.json").write_text(
                json.dumps({"beat-01": 12.0, "beat-02": 9.0, "beat-03": 15.0}), encoding="utf-8")
            self.assertEqual(V.main(["--episode", str(ep), "--lang", "el", "--check"]), 0)
            out = ep / "spec.json"
            self.assertEqual(V.main(["--episode", str(ep), "--lang", "el", "--out", str(out)]), 0)
            self.assertEqual(len(json.loads(out.read_text(encoding="utf-8"))["beats"]), 3)

    def test_check_validates_the_english_board_by_default(self):
        """The storyboard-en.json checker gap: a default run validates storyboard-en.json,
        not storyboard.json — a broken Greek board must not fail the English check."""
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "storyboard-en.json").write_text(json.dumps(board()), encoding="utf-8")
            (ep / "shot_lengths-en.json").write_text(
                json.dumps({"beat-01": 12.0, "beat-02": 9.0, "beat-03": 15.0}), encoding="utf-8")
            (ep / "storyboard.json").write_text('{"beats": {"beat-01": {"scene": "nope"}}}',
                                                encoding="utf-8")
            self.assertEqual(V.main(["--episode", str(ep), "--check"]), 0)
            self.assertEqual(V.main(["--episode", str(ep), "--out"]), 0)
            self.assertTrue((ep / "video-system-spec-en.json").is_file())


class ResolveSystem(unittest.TestCase):
    def test_an_episode_system_file_wins_over_the_default(self):
        system, path = V.resolve_system(ROOT / "work" / "canada-ai-cyber")
        self.assertEqual(system["name"], "canada-ai-cyber-video-system")
        self.assertEqual(path.name, "video_system_canada_ai_cyber.json")

    def test_an_episode_without_its_own_file_gets_the_default(self):
        system, path = V.resolve_system(ROOT / "work" / "jensen-huang")
        self.assertEqual(system["name"], "storyloom-video-system")
        self.assertEqual(path, V.DEFAULT_SYSTEM)

    def test_an_explicit_system_wins_over_both(self):
        system, _ = V.resolve_system(ROOT / "work" / "canada-ai-cyber",
                                     ROOT / "workflow" / "video_system.json")
        self.assertEqual(system["name"], "storyloom-video-system")


class EffectiveCut(unittest.TestCase):
    def test_a_per_beat_override_wins_over_the_storyboard(self):
        canada = V.load_system(ROOT / "workflow" / "video_system_canada_ai_cyber.json")
        self.assertEqual(V.effective_cut("beat-01", {"scene": "document"}, canada), "transform")
        # beat-04 was "steady" in the pre-replan system file; the replan changed it to a
        # single slow push-in, and the storyboard now says "travel" with one shot to match.
        self.assertEqual(V.effective_cut("beat-04", {"scene": "document"}, canada), "travel")

    def test_a_storyboard_cut_wins_when_there_is_no_override(self):
        self.assertEqual(V.effective_cut("x", {"cut": "steady"}, SYSTEM), "steady")

    def test_no_cut_anywhere_is_travel(self):
        self.assertEqual(V.effective_cut("x", {"scene": "document"}, SYSTEM), "travel")


class SpecProvenance(unittest.TestCase):
    def test_a_spec_carries_the_digests_it_was_generated_from(self):
        spec = V.generate_spec(board(), SYSTEM, {"beat-01": 12.0, "beat-02": 9.0, "beat-03": 15.0})
        self.assertEqual(spec["system_sha1"], V.digest_of(SYSTEM))
        self.assertEqual(spec["storyboard_sha1"], V.digest_of(board()))
        self.assertEqual(spec["canvas"], {"width": 1920, "height": 1080, "fps": 30})

    def test_freshness_names_a_changed_storyboard(self):
        spec = V.generate_spec(board(), SYSTEM)
        changed = {"beats": dict(board()["beats"], **{"beat-04": {"scene": "document"}})}
        reasons = V.spec_freshness(spec, changed, SYSTEM)
        self.assertTrue(any("beat-04" in r for r in reasons), reasons)

    def test_freshness_names_a_changed_system(self):
        spec = V.generate_spec(board(), SYSTEM)
        changed = json.loads(json.dumps(SYSTEM))
        changed["palette"]["accent"]["hex"] = "#ff0000"
        self.assertTrue(V.spec_freshness(spec, board(), changed))

    def test_freshness_is_quiet_when_nothing_changed(self):
        spec = V.generate_spec(board(), SYSTEM)
        self.assertEqual(V.spec_freshness(spec, board(), SYSTEM), [])

    def test_freshness_treats_windows_and_posix_system_paths_as_the_same_file(self):
        spec = V.generate_spec(board(), SYSTEM)
        spec["system_file"] = "workflow/video_system.json"
        self.assertEqual(
            V.spec_freshness(spec, board(), SYSTEM,
                             system_file=r"workflow\video_system.json"), [])
        spec["system_file"] = r"workflow\video_system.json"
        self.assertEqual(
            V.spec_freshness(spec, board(), SYSTEM,
                             system_file="workflow/video_system.json"), [])

    def test_a_bare_out_writes_the_episode_default_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "storyboard.json").write_text(json.dumps(board()), encoding="utf-8")
            (ep / "shot_lengths.json").write_text(
                json.dumps({"beat-01": 12.0, "beat-02": 9.0, "beat-03": 15.0}), encoding="utf-8")
            self.assertEqual(V.main(["--episode", str(ep), "--lang", "el", "--out"]), 0)
            self.assertTrue((ep / "video-system-spec.json").is_file())


class StrictValidation(unittest.TestCase):
    def test_a_beat_with_no_length_is_named(self):
        spec = V.generate_spec(board(), SYSTEM, {"beat-01": 12.0})
        fields = {(f["beat"], f["field"]) for f in V.lint_spec(spec)}
        self.assertIn(("beat-02", "seconds"), fields)
        self.assertIn(("beat-03", "seconds"), fields)

    def test_an_unknown_move_name_is_an_error(self):
        broken = json.loads(json.dumps(SYSTEM))
        broken["moves_by_cut"]["travel"]["camera"] = "slow-linear-drif"
        self.assertTrue(any("slow-linear-drif" in e for e in V.validate_system(broken)))

    def test_a_bad_hex_is_an_error(self):
        broken = json.loads(json.dumps(SYSTEM))
        broken["palette"]["accent"]["hex"] = "d9822b"
        self.assertTrue(any("accent" in e and "hex" in e for e in V.validate_system(broken)))

    def test_a_non_numeric_timing_value_is_an_error(self):
        broken = json.loads(json.dumps(SYSTEM))
        broken["timing"]["title_in_seconds"] = "fast"
        self.assertTrue(any("title_in_seconds" in e for e in V.validate_system(broken)))

    def test_a_missing_canvas_is_an_error(self):
        broken = json.loads(json.dumps(SYSTEM))
        del broken["look"]["canvas"]
        self.assertTrue(any("canvas" in e for e in V.validate_system(broken)))

    def test_an_unknown_ease_is_an_error(self):
        broken = json.loads(json.dumps(SYSTEM))
        broken["timing"]["settle"] = "bounce"
        self.assertTrue(any("settle" in e for e in V.validate_system(broken)))

    def test_a_cut_override_that_fights_explicit_shots_is_an_error(self):
        canada = V.load_system(ROOT / "workflow" / "video_system_canada_ai_cyber.json")
        board = {"beats": {"beat-01": {"scene": "document",
                                       "shots": [{"view": "wide", "to": "close"}]}}}
        lengths = {"beat-01": 29}
        findings = V.lint_storyboard(board, canada, lengths)
        self.assertTrue(any("transform" in f["message"] and "explicit shots" in f["message"]
                            for f in findings), findings)

    def test_palette_drift_against_the_style_contract_is_an_error(self):
        # round 2: canonical accent is #d9822b everywhere; the shipped system
        # agrees, and a second gold (the old #ecbf59 spelling) refuses the spec
        self.assertEqual([f for f in V.lint_storyboard(board(), SYSTEM)
                          if f["field"].startswith("palette.")], [])
        drifted = json.loads(json.dumps(SYSTEM))
        drifted["palette"]["accent"]["hex"] = "#ecbf59"
        findings = V.lint_storyboard(board(), drifted)
        drift = [f for f in findings if f["field"] == "palette.accent"]
        self.assertEqual(len(drift), 1)
        self.assertEqual(drift[0]["severity"], "error")
        self.assertIn("#d9822b", drift[0]["message"])


if __name__ == "__main__":
    unittest.main()
