"""The rollout queue refuses a render from a missing or stale video-system spec.

The driver is the unattended part of the pipeline: a render it starts spends hours of
GPU time, so the spec check has to happen before the spawn, not after the master is
assembled. These tests drive select_episode on synthetic episodes and the driver's own
functions — no Blender, no real processes — and restore every module global they touch.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "python"))

import rollout_render as R  # noqa: E402
import video_system as V  # noqa: E402

PATHS = ("EPISODE", "BEATS", "ARCHIVE", "SEGMENTS", "QC", "STASH", "MASTER", "DIST",
         "STATE", "SHOT_LENGTHS", "SCRIPT", "BASELINE", "FINISH_BEATS")

BOARD = {"beats": {"a": {"scene": "document"}, "b": {"scene": "flow-diagram"}}}
LENGTHS = {"a": 10, "b": 20}
SHOTS = {"u1": {"kind": "3d", "name": "a"}, "u2": {"kind": "3d", "name": "b"}}


class EpisodeHarness:
    """A synthetic episode selected into the driver, with its globals restored after."""

    def __init__(self, tmp, builder="tools/blender/storyboard_beats.py"):
        self.tmp = Path(tmp)
        self.builder = builder
        self.ep = self.tmp / "work" / "ep-x"
        self.ep.mkdir(parents=True)
        (self.ep / "episode.json").write_text(json.dumps({
            "slug": "ep-x", "rollout": {"builder": builder, "baseline": "baseline.txt",
                                        "finish_beats": ["a"]}}), encoding="utf-8")
        (self.ep / "baseline.txt").write_text("0.5 a-mid.png\n", encoding="utf-8")
        (self.ep / "shots.json").write_text(json.dumps(SHOTS), encoding="utf-8")
        (self.ep / "shot_lengths.json").write_text(json.dumps(LENGTHS), encoding="utf-8")
        (self.ep / "storyboard.json").write_text(json.dumps(BOARD), encoding="utf-8")
        self._orig = {name: getattr(R, name) for name in PATHS}
        self._orig_force = R.FORCE_WITHOUT_SPEC

    def __enter__(self):
        if self.builder == "tools/blender/storyboard_beats.py":
            root = ROOT
        else:
            # a builder that is not the repo's own: write it under the temp root, so
            # the fixture never touches the repo
            path = self.tmp / self.builder
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# a builder for another layer\n", encoding="utf-8")
            root = self.tmp
        R.select_episode(str(self.ep), root=root, lang="el")
        return self

    def __exit__(self, *exc):
        for name, value in self._orig.items():
            setattr(R, name, value)
        R.FORCE_WITHOUT_SPEC = self._orig_force
        return False


class SpecRefusal(unittest.TestCase):
    def test_no_spec_at_all_is_a_refusal(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp):
            with self.assertRaises(SystemExit) as caught:
                R.require_fresh_spec()
            self.assertIn("video_system.py", str(caught.exception))

    def test_a_fresh_spec_passes(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp) as h:
            self.assertEqual(V.main(["--episode", str(h.ep), "--lang", "el", "--out"]), 0)
            R.require_fresh_spec()   # no exception

    def test_a_stale_spec_is_a_refusal(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp) as h:
            self.assertEqual(V.main(["--episode", str(h.ep), "--lang", "el", "--out"]), 0)
            board = json.loads((h.ep / "storyboard.json").read_text(encoding="utf-8"))
            board["beats"]["c"] = {"scene": "document"}
            (h.ep / "storyboard.json").write_text(json.dumps(board), encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                R.require_fresh_spec()
            self.assertIn("storyboard changed", str(caught.exception))

    def test_the_force_flag_warns_instead_of_refusing(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp):
            R.FORCE_WITHOUT_SPEC = True
            R.require_fresh_spec()   # no exception, loud warning on stdout

    def test_another_builder_owes_no_spec(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp, builder="tools/blender/vostok_beats.py"):
            R.require_fresh_spec()   # no exception: that layer takes no spec

    def test_no_episode_selected_owes_no_spec(self):
        saved = {name: getattr(R, name) for name in ("EPISODE", "SCRIPT")}
        try:
            R.EPISODE, R.SCRIPT = None, None
            self.assertIsNone(R.spec_staleness())
            R.require_fresh_spec()
        finally:
            for name, value in saved.items():
                setattr(R, name, value)


class BuilderArgs(unittest.TestCase):
    def test_the_storyboard_builder_gets_the_spec(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp):
            args = R.builder_args(["--only", "a"])
            self.assertIn("--video-system", args)
            self.assertIn(str(R.EPISODE / "video-system-spec.json"), args)
            self.assertEqual(args[args.index("--lang") + 1], "el")
            self.assertIn("--beat", args)
            self.assertNotIn("--only", args)

    def test_another_builder_gets_no_spec_args(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp, builder="tools/blender/vostok_beats.py"):
            self.assertEqual(R.builder_args(["--only", "a"]), ["--only", "a"])


class CostAccounting(unittest.TestCase):
    def test_remaining_frames_counts_only_unrendered_beats(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp):
            R.BEATS.mkdir(parents=True, exist_ok=True)
            (R.BEATS / "a.mp4").write_bytes(b"\0")
            # a is 10 s, b is 20 s at 30 fps: 300 rendered, 600 owed
            self.assertEqual(R.total_frames(), 900)
            self.assertEqual(R.remaining_frames(), 600)

    def test_previous_cost_reads_the_recorded_file(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp):
            self.assertIsNone(R.previous_cost())
            R.QC.mkdir(parents=True, exist_ok=True)
            (R.QC / f"cost-{R.CANVAS_TAG}.json").write_text(
                json.dumps({"beat": "a", "s_per_frame": 0.9, "measured": "2026-01-01"}),
                encoding="utf-8")
            self.assertEqual(R.previous_cost()["s_per_frame"], 0.9)

    def test_a_cost_without_a_shot_length_is_an_error_not_a_key_error(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp) as h:
            self.assertEqual(V.main(["--episode", str(h.ep), "--lang", "el", "--out"]), 0)
            orig_guard = R.guard
            R.guard = lambda: None
            orig_blender = R.run_blender
            R.run_blender = lambda args, log, timeout=None: (0, 60.0)
            try:
                with self.assertRaises(SystemExit) as caught:
                    R.cost("no-such-beat")
                self.assertIn("no-such-beat", str(caught.exception))
            finally:
                R.guard = orig_guard
                R.run_blender = orig_blender


class PlanStage(unittest.TestCase):
    def test_plan_fails_without_a_spec(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp):
            self.assertEqual(R.plan(), 1)

    def test_plan_prints_the_dry_run_with_a_fresh_spec(self):
        with tempfile.TemporaryDirectory() as tmp, EpisodeHarness(tmp) as h:
            self.assertEqual(V.main(["--episode", str(h.ep), "--lang", "el", "--out"]), 0)
            self.assertEqual(R.plan(), 0)


if __name__ == "__main__":
    unittest.main()
