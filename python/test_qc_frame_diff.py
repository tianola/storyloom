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


if __name__ == "__main__":
    unittest.main()
