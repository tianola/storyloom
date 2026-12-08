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
        "beat-01": {"scene": "document", "cut": "montage"},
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
        spec = V.generate_spec(board(), SYSTEM, {"beat-01": 12.0})
        self.assertEqual(V.lint_spec(spec), [])
        first = spec["beats"]["beat-01"]
        self.assertEqual(first["cut"], "montage")
        self.assertEqual(first["moves"]["camera"], "quick-cuts")
        self.assertEqual(first["seconds"], 12.0)

    def test_a_beat_with_no_cut_takes_the_travel_default(self):
        spec = V.generate_spec(board(), SYSTEM)
        self.assertEqual(spec["beats"]["beat-02"]["cut"], "travel")
        self.assertEqual(spec["beats"]["beat-02"]["moves"]["camera"], "slow-linear-drift")

    def test_a_per_beat_override_wins_over_the_cut(self):
        canada = V.load_system(ROOT / "workflow" / "video_system_canada_ai_cyber.json")
        spec = V.generate_spec(board(), canada)
        self.assertEqual(spec["beats"]["beat-01"]["cut"], "montage")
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
        for field in ("look", "fonts", "colours", "timing", "scene"):
            self.assertIn(("beat-99", field), fields)

    def test_the_lint_reports_only_and_rewrites_nothing(self):
        spec = V.generate_spec(board(), SYSTEM)
        before = json.dumps(spec, sort_keys=True)
        V.lint_spec(spec)
        self.assertEqual(json.dumps(spec, sort_keys=True), before)

    def test_the_prompt_text_names_the_system_look_fonts_and_moves(self):
        text = V.system_prompt_text(SYSTEM)
        for needle in ("VIDEO SYSTEM", "Inter", "#d9822b", "montage", "slow-linear-drift"):
            self.assertIn(needle, text)

    def test_check_and_generate_on_a_synthetic_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "storyboard.json").write_text(json.dumps(board()), encoding="utf-8")
            (ep / "shot_lengths.json").write_text(json.dumps({"beat-01": 12.0}), encoding="utf-8")
            self.assertEqual(V.main(["--episode", str(ep), "--check"]), 0)
            out = ep / "spec.json"
            self.assertEqual(V.main(["--episode", str(ep), "--out", str(out)]), 0)
            self.assertEqual(len(json.loads(out.read_text(encoding="utf-8"))["beats"]), 3)


if __name__ == "__main__":
    unittest.main()
