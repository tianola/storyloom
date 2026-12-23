"""The video-system render plan: what a spec drives, without Blender.

The plan is the contract between the spec and the builder: per beat, the look, fonts,
palette, sizes, camera move and cut the render will apply. These tests run on synthetic
episodes (a storyboard, shot lengths and a generated spec in a temp dir), so the wiring
is checked for free — and the canada episode is the real-world case, with its transform
hook, in test_video_system.py.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import video_system as V  # noqa: E402
from blender import video_system_apply as A  # noqa: E402

BOARD = {"beats": {
    "a": {"scene": "document", "cut": "transform"},
    "b": {"scene": "flow-diagram"},
}}
LENGTHS = {"a": 10, "b": 20}


class PlanHarness:
    """A synthetic episode with a fresh spec, in a temp dir."""

    def __init__(self, tmp, board=BOARD, lengths=LENGTHS, system=None):
        self.tmp = Path(tmp)
        self.ep = self.tmp / "ep-x"
        self.ep.mkdir(parents=True, exist_ok=True)
        (self.ep / "storyboard.json").write_text(json.dumps(board), encoding="utf-8")
        (self.ep / "shot_lengths.json").write_text(json.dumps(lengths), encoding="utf-8")
        self.system = system or V.load_system()
        self.spec_path = self.ep / "video-system-spec.json"
        spec = V.generate_spec(board, self.system, lengths)
        spec["episode"] = self.ep.name
        spec["system_file"] = "workflow/video_system.json"
        self.spec_path.write_text(json.dumps(spec, indent=1), encoding="utf-8")

    def plan(self, **kw):
        return A.render_plan(self.ep, lang="el", **kw)


class RenderPlan(unittest.TestCase):
    def test_every_beat_gets_a_plan_with_look_fonts_palette_and_camera(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = PlanHarness(tmp).plan()
            self.assertEqual(sorted(plan["beats"]), ["a", "b"])
            first = plan["beats"]["a"]
            self.assertEqual(first["cut"], "transform")
            self.assertEqual(first["camera_move_system"], "quick-cuts")
            self.assertIsNone(first["camera_move"])   # a cut, not a camera move
            self.assertEqual(first["camera_max_deg_per_second"], 4.0)
            self.assertEqual(first["palette"]["accent"], "#d9822b")
            self.assertEqual(first["fonts"]["bold"].split("/")[-1], "Inter-Bold.ttf")
            self.assertEqual(first["label_size"], 0.06)
            self.assertEqual(first["frames"], 300)
            self.assertEqual(first["grade_mapped"], ("AgX", "AgX - Medium High Contrast"))

    def test_a_travel_beat_drifts_and_a_steady_beat_holds(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = PlanHarness(tmp).plan()
            self.assertEqual(plan["beats"]["b"]["cut"], "travel")
            self.assertEqual(plan["beats"]["b"]["camera_move"], "drift")

    def test_the_plan_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            self.assertEqual(json.dumps(h.plan(), sort_keys=True),
                             json.dumps(h.plan(), sort_keys=True))

    def test_a_missing_spec_refuses_with_the_command_that_makes_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep-y"
            ep.mkdir()
            (ep / "storyboard.json").write_text(json.dumps(BOARD), encoding="utf-8")
            (ep / "shot_lengths.json").write_text(json.dumps(LENGTHS), encoding="utf-8")
            with self.assertRaises(A.SpecError) as caught:
                A.render_plan(ep, lang="el")
            self.assertIn("video_system.py", str(caught.exception))
            self.assertIn("--out", str(caught.exception))

    def test_a_changed_storyboard_makes_the_spec_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            board = json.loads((h.ep / "storyboard.json").read_text(encoding="utf-8"))
            board["beats"]["c"] = {"scene": "document"}
            (h.ep / "storyboard.json").write_text(json.dumps(board), encoding="utf-8")
            with self.assertRaises(A.SpecError) as caught:
                h.plan()
            self.assertIn("beat 'c'", str(caught.exception))

    def test_a_changed_system_file_makes_the_spec_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            system = json.loads(json.dumps(h.system))
            system["palette"]["accent"]["hex"] = "#ff0000"
            with self.assertRaises(A.SpecError):
                h.plan(system=system)

    def test_an_unknown_grade_is_refused_not_rendered_as_another(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            system = json.loads(json.dumps(h.system))
            system["look"]["grade"] = "Filmic Extra Punchy"
            spec = V.generate_spec(BOARD, system, LENGTHS)
            spec["episode"] = h.ep.name
            spec["system_file"] = "workflow/video_system.json"
            h.spec_path.write_text(json.dumps(spec, indent=1), encoding="utf-8")
            with self.assertRaises(A.SpecError) as caught:
                h.plan(system=system)
            self.assertIn("Filmic Extra Punchy", str(caught.exception))

    def test_a_font_that_is_not_on_disk_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            system = json.loads(json.dumps(h.system))
            system["fonts"]["bold"] = "tools/fonts/No-Such-Font.ttf"
            spec = V.generate_spec(BOARD, system, LENGTHS)
            spec["episode"] = h.ep.name
            spec["system_file"] = "workflow/video_system.json"
            h.spec_path.write_text(json.dumps(spec, indent=1), encoding="utf-8")
            with self.assertRaises(A.SpecError) as caught:
                h.plan(system=system)
            self.assertIn("No-Such-Font", str(caught.exception))

    def test_a_spec_for_another_canvas_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            plan = A.check_spec(h.ep, contract_canvas={"width": 1920, "height": 1080, "fps": 30},
                                lang="el")
            self.assertEqual(plan["canvas"]["width"], 1920)
            with self.assertRaises(A.SpecError):
                A.check_spec(h.ep, contract_canvas={"width": 1280, "height": 720, "fps": 30},
                             lang="el")

    def test_the_print_names_look_font_palette_motion_and_camera_per_beat(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = A.print_plan(PlanHarness(tmp).plan())
            for needle in ("fern-minimal", "Inter-Bold.ttf", "#d9822b", "quick-cuts",
                           "slow-linear-drift", "transform", "travel", "AgX - Medium High Contrast",
                           "0.06 of frame height"):
                self.assertIn(needle, text)

    def test_the_print_says_where_the_title_applies(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = A.print_plan(PlanHarness(tmp).plan())
            self.assertIn("card/assembler layer", text)

    def test_explicit_shots_are_recorded_not_overridden(self):
        board = {"beats": {"a": {"scene": "document", "shots": [{"view": "wide"}]},
                           "b": {"scene": "flow-diagram"}}}
        with tempfile.TemporaryDirectory() as tmp:
            plan = PlanHarness(tmp, board=board).plan()
            self.assertTrue(plan["beats"]["a"]["has_explicit_shots"])
            self.assertFalse(plan["beats"]["b"]["has_explicit_shots"])

    def test_the_english_plan_reads_the_en_board_and_spec_and_says_so(self):
        """No lang is the English run: storyboard-en.json and video-system-spec-en.json
        are read, and the plan and its sidecar record carry "lang": "en"."""
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep-en"
            ep.mkdir(parents=True)
            (ep / "storyboard-en.json").write_text(json.dumps(BOARD), encoding="utf-8")
            (ep / "shot_lengths-en.json").write_text(json.dumps(LENGTHS), encoding="utf-8")
            spec = V.generate_spec(BOARD, V.load_system(), LENGTHS)
            spec["episode"] = ep.name
            spec["system_file"] = "workflow/video_system.json"
            (ep / "video-system-spec-en.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
            plan = A.render_plan(ep)
            self.assertEqual(plan["lang"], "en")
            self.assertEqual(sorted(plan["beats"]), ["a", "b"])
            record = A.apply_record(plan, plan["beats"]["a"],
                                    {"mode": "render", "cut_applied": "transform",
                                     "camera_move_applied": None, "governed_travels": []})
            self.assertEqual(record["lang"], "en")


class Colours(unittest.TestCase):
    def test_hex_to_linear_is_a_round_trip_at_the_ends(self):
        self.assertEqual(A.vs.hex_to_linear_rgb("#ffffff"), (1.0, 1.0, 1.0))
        self.assertEqual(A.vs.hex_to_linear_rgb("#000000"), (0.0, 0.0, 0.0))
        r, g, b = A.vs.hex_to_linear_rgb("#d9822b")
        self.assertTrue(0.5 < r < 0.8 and 0.1 < g < 0.3 and b < 0.05)

    def test_the_people_key_stays_a_light_not_a_gel(self):
        with tempfile.TemporaryDirectory() as tmp:
            beat = PlanHarness(tmp).plan()["beats"]["a"]
            key, rim, fill = A.light_colours(beat)
            # the old tuned key was (1.0, 0.80, 0.62): the spec's warm lifted toward
            # white lands in that register, with the spec's hue
            self.assertTrue(0.8 < key[0] <= 1.0 and 0.6 < key[1] < 0.9 and 0.4 < key[2] < 0.8)
            self.assertGreater(key[0], fill[0])   # the key is warmer than the fill
            self.assertGreater(fill[2], fill[0])  # the fill is cooler than the key

    def test_the_move_map_covers_every_system_camera_move(self):
        for move in V.CAMERA_MOVES:
            self.assertIn(move, A.MOVE_TO_PLAN)


class Sidecar(unittest.TestCase):
    def test_apply_record_carries_what_the_gate_compares(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = PlanHarness(tmp)
            plan = h.plan()
            record = A.apply_record(plan, plan["beats"]["a"],
                                    {"mode": "render", "cut_applied": "transform",
                                     "camera_move_applied": None, "governed_travels": []})
            self.assertFalse(record["legacy"])
            self.assertEqual(record["cut_applied"], "transform")
            self.assertEqual(record["palette"]["accent"], "#d9822b")
            self.assertEqual(record["system_sha1"], plan["system_sha1"])
            self.assertEqual(record["frames"], 300)

    def test_a_legacy_record_says_so(self):
        record = A.legacy_record()
        self.assertTrue(record["legacy"])
        self.assertEqual(record["lang"], "en")


if __name__ == "__main__":
    unittest.main()
