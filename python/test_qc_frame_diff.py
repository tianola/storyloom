"""Frame-diff QC: synthetic stills only, no renders, no re-renders triggered."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qc_frame_diff as D  # noqa: E402


def solid(path, colour, size=(120, 90)):
    Image.new("RGB", size, colour).save(path)
    return path


def with_square(path, colour, box, size=(120, 90)):
    img = Image.new("RGB", size, (128, 128, 128))
    img.paste(Image.new("RGB", (box[2] - box[0], box[3] - box[1]), colour), box[:2])
    img.save(path)
    return path


class Compare(unittest.TestCase):
    def test_identical_stills_match_with_no_difference(self):
        ref = np.full((90, 120, 3), 0.5)
        report = D.compare(ref, ref.copy())
        self.assertEqual(report["verdict"], "match")
        self.assertEqual(report["mean_abs_diff"], 0.0)
        self.assertEqual(report["biggest_difference"]["score"], 0.0)

    def test_the_single_biggest_difference_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = solid(Path(tmp) / "ref.png", (128, 128, 128))
            test = with_square(Path(tmp) / "test.png", (255, 0, 0), (80, 60, 120, 90))
            report = D.compare_files(ref, test)
        self.assertEqual(report["verdict"], "differs")
        self.assertEqual(report["biggest_difference"]["name"], "bottom-right")
        others = [r["score"] for r in report["regions"] if r["name"] != "bottom-right"]
        self.assertGreater(report["biggest_difference"]["score"], max(others))

    def test_a_small_change_below_threshold_still_matches(self):
        ref = np.full((90, 120, 3), 0.5)
        test = ref.copy()
        test[0:5, 0:5] = 0.55
        self.assertEqual(D.compare(ref, test, threshold=0.05)["verdict"], "match")

    def test_a_size_mismatch_is_resized_and_reported(self):
        ref = np.full((90, 120, 3), 0.5)
        test = np.full((45, 60, 3), 0.5)
        report = D.compare(ref, test)
        self.assertTrue(report["resized"])
        self.assertEqual(report["verdict"], "match")

    def test_the_loop_stops_after_three_rounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = solid(Path(tmp) / "ref.png", (128, 128, 128))
            test = solid(Path(tmp) / "test.png", (128, 128, 128))
            self.assertEqual(D.diff_report(ref, test, round_no=3)["round"], 3)
            with self.assertRaises(ValueError):
                D.diff_report(ref, test, round_no=4)

    def test_the_cli_reports_and_never_fails_on_a_difference(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = solid(Path(tmp) / "ref.png", (128, 128, 128))
            test = with_square(Path(tmp) / "test.png", (255, 0, 0), (80, 60, 120, 90))
            out = Path(tmp) / "report.json"
            self.assertEqual(D.main(["--reference", str(ref), "--test", str(test),
                                     "--out", str(out)]), 0)
            self.assertTrue(out.is_file())


class RegionGate(unittest.TestCase):
    def test_one_bad_region_fails_even_when_the_mean_passes(self):
        # A wrong label in the middle of an otherwise matching frame: the mean stays
        # under threshold, but the middle-centre region is far off, so it must differ.
        ref = np.full((90, 120, 3), 0.5)
        test = ref.copy()
        test[30:60, 40:80] = 0.9
        report = D.compare(ref, test)
        self.assertLess(report["mean_abs_diff"], D.DEFAULT_THRESHOLD)
        self.assertEqual(report["verdict"], "differs")
        self.assertEqual(report["biggest_difference"]["name"], "middle-centre")
        self.assertGreater(report["biggest_difference"]["score"], D.REGION_THRESHOLD)

    def test_a_region_just_under_the_region_threshold_still_matches(self):
        ref = np.full((90, 120, 3), 0.5)
        test = ref.copy()
        test[30:60, 40:80] = 0.5 + D.REGION_THRESHOLD - 0.02
        self.assertEqual(D.compare(ref, test)["verdict"], "match")


class LoopBookkeeping(unittest.TestCase):
    def report(self, verdict, mean, region="middle-centre", score=0.2, round_no=1):
        return {"verdict": verdict, "mean_abs_diff": mean, "round": round_no,
                "max_rounds": D.MAX_ROUNDS,
                "biggest_difference": {"name": region, "score": score}}

    def test_next_fix_names_the_biggest_difference_first(self):
        fix = D.next_fix(self.report("differs", 0.2))
        self.assertEqual((fix["action"], fix["target"]), ("fix", "middle-centre"))
        self.assertIn("main subject", fix["reason"])

    def test_next_fix_accepts_a_match(self):
        fix = D.next_fix(self.report("match", 0.0, score=0.0))
        self.assertEqual((fix["action"], fix["target"]), ("accept", None))

    def test_next_fix_escalates_on_the_last_round_instead_of_a_fourth(self):
        fix = D.next_fix(self.report("differs", 0.2, round_no=D.MAX_ROUNDS))
        self.assertEqual(fix["action"], "escalate")
        self.assertIn("human", fix["reason"])

    def test_loop_summary_tracks_convergence_and_status(self):
        falling = [self.report("differs", 0.4, round_no=1), self.report("differs", 0.2, round_no=2)]
        summary = D.loop_summary(falling)
        self.assertEqual((summary["status"], summary["converging"]), ("fixing", True))
        stuck = [self.report("differs", 0.2, round_no=1), self.report("differs", 0.3, round_no=2)]
        self.assertFalse(D.loop_summary(stuck)["converging"])
        done = [self.report("differs", 0.4, round_no=1), self.report("match", 0.0, score=0.0, round_no=2)]
        self.assertEqual(D.loop_summary(done)["status"], "accepted")
        out = [self.report("differs", 0.4, round_no=1), self.report("differs", 0.3, round_no=2),
               self.report("differs", 0.2, round_no=3)]
        self.assertEqual(D.loop_summary(out)["status"], "escalated")
        self.assertEqual(D.loop_summary([])["status"], "open")

    def test_a_report_carries_its_next_fix(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = solid(Path(tmp) / "ref.png", (128, 128, 128))
            test = with_square(Path(tmp) / "test.png", (255, 0, 0), (80, 60, 120, 90))
            report = D.diff_report(ref, test, round_no=1)
        self.assertEqual(report["next"]["action"], "fix")
        self.assertEqual(report["next"]["target"], "bottom-right")


class SpecFiling(unittest.TestCase):
    def test_a_report_filed_against_the_spec_carries_what_the_beat_should_be(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            ref = solid(Path(tmp) / "ref.png", (128, 128, 128))
            test = solid(Path(tmp) / "test.png", (128, 128, 128))
            spec = Path(tmp) / "spec.json"
            spec.write_text(json.dumps({"beats": {"beat-01": {"scene": "document", "cut": "transform",
                                                             "note": "hook"}}}), encoding="utf-8")
            out = Path(tmp) / "report.json"
            self.assertEqual(D.main(["--reference", str(ref), "--test", str(test),
                                     "--spec", str(spec), "--beat", "beat-01",
                                     "--out", str(out)]), 0)
            report = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(report["spec_beat"], "beat-01")
        self.assertEqual(report["expected"], {"scene": "document", "cut": "transform", "note": "hook"})

    def test_an_unknown_beat_is_refused(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            ref = solid(Path(tmp) / "ref.png", (128, 128, 128))
            test = solid(Path(tmp) / "test.png", (128, 128, 128))
            spec = Path(tmp) / "spec.json"
            spec.write_text(json.dumps({"beats": {}}), encoding="utf-8")
            self.assertEqual(D.main(["--reference", str(ref), "--test", str(test),
                                     "--spec", str(spec), "--beat", "beat-99"]), 2)
            self.assertEqual(D.main(["--reference", str(ref), "--test", str(test),
                                     "--beat", "beat-01"]), 2)


if __name__ == "__main__":
    unittest.main()
