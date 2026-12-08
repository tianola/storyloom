"""Frame-diff QC: a test still against a storyboard reference, reported, never re-rendered.

    python tools/qc_frame_diff.py --reference ref.png --test still.png [--round 1]

The loop from the Instagram review (Reanimate, Craft Anything): rebuild, compare frame by
frame, fix only the biggest difference, repeat at most 2 to 3 rounds. This module is the
compare step only. It reports the single biggest difference (the 3x3 region whose mean
absolute difference is highest) and a verdict of "match" or "differs" against a threshold.
It never triggers a re-render, never edits a frame and never loosens a gate: the report is
the whole output, and the fix is a human decision after it.

Inputs are PNG/JPEG stills; the test still is resized to the reference size when they differ
and the report says so. No renders are made here, and the tests use synthetic images.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MAX_ROUNDS = 3
DEFAULT_THRESHOLD = 0.05
GRID = (3, 3)
REGION_NAMES = ("top-left", "top-centre", "top-right",
                "middle-left", "middle-centre", "middle-right",
                "bottom-left", "bottom-centre", "bottom-right")


def load_image(path):
    """A still as an RGB numpy array in 0..1."""
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0


def compare(ref, test, threshold=DEFAULT_THRESHOLD):
    """-> {"mean_abs_diff", "regions": [{name, score}], "biggest_difference": {...},
           "verdict", "resized"}. `ref` and `test` are RGB arrays in 0..1."""
    ref = np.asarray(ref, dtype=np.float64)
    test = np.asarray(test, dtype=np.float64)
    resized = test.shape != ref.shape
    if resized:
        h, w = ref.shape[:2]
        test = np.asarray(Image.fromarray((test * 255).astype(np.uint8)).resize((w, h)), dtype=np.float64) / 255.0
    diff = np.abs(ref - test).mean(axis=2)
    rows, cols = GRID
    h, w = diff.shape
    regions = []
    for r in range(rows):
        for c in range(cols):
            block = diff[r * h // rows:(r + 1) * h // rows, c * w // cols:(c + 1) * w // cols]
            regions.append({"name": REGION_NAMES[r * cols + c], "score": round(float(block.mean()), 4)})
    biggest = max(regions, key=lambda region: region["score"])
    return {"mean_abs_diff": round(float(diff.mean()), 4), "regions": regions,
            "biggest_difference": biggest,
            "verdict": "match" if float(diff.mean()) <= threshold else "differs",
            "resized": resized, "threshold": threshold}


def compare_files(reference, test, threshold=DEFAULT_THRESHOLD):
    """Compare two still files; the report carries both paths."""
    report = compare(load_image(reference), load_image(test), threshold)
    report["reference"] = str(reference)
    report["test"] = str(test)
    return report


def diff_report(reference, test, round_no=1, threshold=DEFAULT_THRESHOLD):
    """One round of the loop, numbered. Round numbers past MAX_ROUNDS are refused: the loop
    stops at three rounds and the remaining difference is a human decision, not a fourth run."""
    if round_no < 1 or round_no > MAX_ROUNDS:
        raise ValueError(f"round must be 1..{MAX_ROUNDS}, got {round_no}")
    report = compare_files(reference, test, threshold)
    report["round"] = round_no
    report["max_rounds"] = MAX_ROUNDS
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--test", type=Path, required=True)
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    ap.add_argument("--out", type=Path, help="write the JSON report here as well as printing it")
    args = ap.parse_args(argv)
    try:
        report = diff_report(args.reference, args.test, args.round, args.threshold)
    except (OSError, ValueError) as exc:
        print(f"qc_frame_diff: {exc}", file=sys.stderr)
        return 2
    text = json.dumps(report, indent=1)
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
