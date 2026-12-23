"""The render-spec gate: application and pixels, on a synthetic rendered episode.

The fixture is a small episode with a fresh spec, fake mp4s, builder sidecars built the
way storyboard_beats.py writes them, and synthetic mid stills — so every branch of the
gate is checked without Blender. The canada episode is the real-world case: no renders
exist for it on this machine, so the gate reports every beat unrendered (see the report).
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import video_system as V  # noqa: E402
import qc_render_spec as Q  # noqa: E402
from blender import video_system_apply as A  # noqa: E402

BOARD = {"beats": {
    "a": {"scene": "document", "cut": "transform"},
    "b": {"scene": "flow-diagram"},
}}
LENGTHS = {"a": 10, "b": 20}


def still(path, colour):
    Image.new("RGB", (64, 36), colour).save(str(path))


class RenderedEpisode:
    """A synthetic episode: fresh spec, two fake mp4s, sidecars, mid stills."""

    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.ep = self.tmp / "ep-x"
        self.renders = self.ep / "renders" / "3d"
        self.renders.mkdir(parents=True)
        (self.ep / "storyboard.json").write_text(json.dumps(BOARD), encoding="utf-8")
        (self.ep / "shot_lengths.json").write_text(json.dumps(LENGTHS), encoding="utf-8")
        assert V.main(["--episode", str(self.ep), "--lang", "el", "--out"]) == 0
        plan = A.render_plan(self.ep, lang="el")
        for name in ("a", "b"):
            (self.renders / f"{name}.mp4").write_bytes(b"\0")
            record = A.apply_record(plan, plan["beats"][name],
                                    {"mode": "render", "cut_applied": plan["beats"][name]["cut"],
                                     "camera_move_applied": plan["beats"][name]["camera_move"],
                                     "governed_travels": []})
            (self.renders / f"{name}.video-system.json").write_text(
                json.dumps(record, indent=1), encoding="utf-8")
            still(self.renders / f"{name}-mid.png", (20, 20, 20))


class Application(unittest.TestCase):
    def test_a_rendered_beat_from_the_current_spec_passes_application(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = RenderedEpisode(tmp).ep
            findings, _ = Q.check_episode(ep, lang="el")
            app = [f for f in findings if f["code"] != "no_reference"]
            self.assertEqual(app, [])

    def test_a_missing_render_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            (fx.renders / "b.mp4").unlink()
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("no_render", [f["code"] for f in findings if f["beat"] == "b"])

    def test_a_render_without_a_sidecar_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            (fx.renders / "a.video-system.json").unlink()
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("no_sidecar", [f["code"] for f in findings if f["beat"] == "a"])

    def test_a_legacy_render_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            (fx.renders / "a.video-system.json").write_text(
                json.dumps(A.legacy_record()), encoding="utf-8")
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("legacy_render", [f["code"] for f in findings if f["beat"] == "a"])

    def test_a_draft_render_gets_one_clear_finding_not_a_dozen(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            sidecar = json.loads((fx.renders / "a.video-system.json").read_text(encoding="utf-8"))
            sidecar["profile"] = "draft"
            sidecar["canvas"] = {"width": 1280, "height": 720, "fps": 30}
            (fx.renders / "a.video-system.json").write_text(json.dumps(sidecar), encoding="utf-8")
            findings, _ = Q.check_episode(fx.ep, lang="el")
            mine = [f for f in findings if f["beat"] == "a"]
            self.assertEqual([f["code"] for f in mine], ["draft_render"])
            self.assertIn("draft profile", mine[0]["message"])
            self.assertIn("full profile", mine[0]["message"])

    def test_a_sidecar_from_a_stale_spec_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            sidecar = json.loads((fx.renders / "a.video-system.json").read_text(encoding="utf-8"))
            sidecar["system_sha1"] = "0" * 40
            (fx.renders / "a.video-system.json").write_text(json.dumps(sidecar), encoding="utf-8")
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("stale_render", [f["code"] for f in findings if f["beat"] == "a"])

    def test_a_sidecar_with_the_wrong_palette_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            sidecar = json.loads((fx.renders / "b.video-system.json").read_text(encoding="utf-8"))
            sidecar["palette"]["accent"] = "#ff0000"
            (fx.renders / "b.video-system.json").write_text(json.dumps(sidecar), encoding="utf-8")
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("applied_palette", [f["code"] for f in findings if f["beat"] == "b"])

    def test_a_sidecar_with_the_wrong_cut_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            sidecar = json.loads((fx.renders / "a.video-system.json").read_text(encoding="utf-8"))
            sidecar["cut_applied"] = "travel"
            (fx.renders / "a.video-system.json").write_text(json.dumps(sidecar), encoding="utf-8")
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("applied_cut_applied", [f["code"] for f in findings if f["beat"] == "a"])

    def test_no_spec_at_all_is_a_gate_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep-y"
            ep.mkdir()
            (ep / "storyboard.json").write_text(json.dumps(BOARD), encoding="utf-8")
            (ep / "shot_lengths.json").write_text(json.dumps(LENGTHS), encoding="utf-8")
            findings, report = Q.check_episode(ep, lang="el")
            self.assertEqual([f["code"] for f in findings], ["no_spec"])
            self.assertEqual(report["errors"], 1)

    def test_a_stale_spec_refuses_before_any_beat_is_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            board = json.loads((fx.ep / "storyboard.json").read_text(encoding="utf-8"))
            board["beats"]["c"] = {"scene": "document"}
            (fx.ep / "storyboard.json").write_text(json.dumps(board), encoding="utf-8")
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertEqual([f["code"] for f in findings], ["stale_spec"])


class Pixels(unittest.TestCase):
    def test_no_reference_means_approve_is_owed(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("no_reference", [f["code"] for f in findings])

    def test_approve_then_check_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            self.assertEqual(Q.approve(fx.ep, lang="el"), 0)
            manifest = json.loads((Q.reference_dir(fx.ep, "el") / Q.MANIFEST).read_text(encoding="utf-8"))
            self.assertEqual(manifest["beats"], ["a", "b"])
            findings, report = Q.check_episode(fx.ep, lang="el")
            self.assertEqual(findings, [])
            self.assertEqual(report["errors"], 0)

    def test_a_drifted_still_fails_after_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            Q.approve(fx.ep, lang="el")
            still(fx.renders / "a-mid.png", (200, 30, 30))
            findings, _ = Q.check_episode(fx.ep, lang="el")
            drifted = [f for f in findings if f["code"] == "pixels_drifted"]
            self.assertEqual([f["beat"] for f in drifted], ["a"])
            self.assertIn("biggest", drifted[0]["message"])

    def test_a_spec_change_invalidates_the_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            Q.approve(fx.ep, lang="el")
            # the film changes and the spec is regenerated: the approval was for the
            # old spec, so the pixel check refuses it until the new stills are looked
            # at and approved again
            board = json.loads((fx.ep / "storyboard.json").read_text(encoding="utf-8"))
            board["beats"]["c"] = {"scene": "document"}
            (fx.ep / "storyboard.json").write_text(json.dumps(board), encoding="utf-8")
            lengths = json.loads((fx.ep / "shot_lengths.json").read_text(encoding="utf-8"))
            lengths["c"] = 5
            (fx.ep / "shot_lengths.json").write_text(json.dumps(lengths), encoding="utf-8")
            self.assertEqual(V.main(["--episode", str(fx.ep), "--lang", "el", "--out"]), 0)
            findings, _ = Q.check_episode(fx.ep, lang="el")
            self.assertIn("reference_stale", [f["code"] for f in findings])

    def test_approve_refuses_when_there_are_no_stills(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            for p in fx.renders.glob("*-mid.png"):
                p.unlink()
            with self.assertRaises(SystemExit):
                Q.approve(fx.ep, lang="el")

    def test_approve_refuses_under_a_stale_spec(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = RenderedEpisode(tmp)
            board = json.loads((fx.ep / "storyboard.json").read_text(encoding="utf-8"))
            board["beats"]["c"] = {"scene": "document"}
            (fx.ep / "storyboard.json").write_text(json.dumps(board), encoding="utf-8")
            with self.assertRaises(SystemExit):
                Q.approve(fx.ep, lang="el")


if __name__ == "__main__":
    unittest.main()
