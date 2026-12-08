"""Frame-diff QC: a test still against a storyboard reference, reported, never re-rendered.

    python tools/qc_frame_diff.py --reference ref.png --test still.png [--round 1]
    python tools/qc_frame_diff.py --reference ref.png --test still.png --spec <episode>/video-system-spec.json --beat beat-01

The loop from the Instagram review (Reanimate, Craft Anything): rebuild, compare frame by
frame, fix only the biggest difference, repeat at most 2 to 3 rounds. This module is the
compare step and the loop bookkeeping. It reports the single biggest difference (the 3x3
region whose mean absolute difference is highest) and a verdict of "match" or "differs".
It never triggers a re-render, never edits a frame and never loosens a gate: the report is
the whole output, and the fix is a human decision after it.

Two things the first version got wrong, fixed here. First, the verdict used only the mean
difference over the whole frame, so one badly wrong region could hide inside eight good
ones: a wrong label in the middle of the frame passed because the background matched. The
verdict now also fails when any single region exceeds REGION_THRESHOLD, so a local failure
cannot hide in a global average. Second, the loop had no next step: `next_fix` says what to
do after a round — fix the biggest difference, accept the match, or escalate to a human
when the rounds run out — and `loop_summary` says whether the rounds are converging, so a
loop that is not closing is stopped instead of re-run. A round past MAX_ROUNDS is still
refused, never a fourth run.

With --spec and --beat, the report is filed against the video-system spec the still was
rendered from: the expected scene, cut and note travel with the report, so the fixer sees
what the frame was supposed to be, not just how far it is from the reference.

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
# A single region this far off is a wrong element, not noise, even when the frame's mean
# still passes: the middle of the frame is where the label and the subject live, and a
# 0.15 mean difference there is visible at a glance. The mean threshold stays 0.05.
REGION_THRESHOLD = 0.15
GRID = (3, 3)
REGION_NAMES = ("top-left", "top-centre", "top-right",
                "middle-left", "middle-centre", "middle-right",
                "bottom-left", "bottom-centre", "bottom-right")
# What the fixer most likely finds in each region: the title sits high, the subject sits
# in the middle, labels and lower thirds sit low. A hint, not a diagnosis.
REGION_HINTS = {"top-left": "title", "top-centre": "title", "top-right": "title",
                "middle-left": "side element", "middle-centre": "main subject",
                "middle-right": "side element", "bottom-left": "label or lower third",
                "bottom-centre": "label or lower third", "bottom-right": "label or lower third"}


def load_image(path):
    """A still as an RGB numpy array in 0..1."""
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0


def compare(ref, test, threshold=DEFAULT_THRESHOLD, region_threshold=REGION_THRESHOLD):
    """-> {"mean_abs_diff", "regions": [{name, score}], "biggest_difference": {...},
           "verdict", "resized"}. `ref` and `test` are RGB arrays in 0..1.

    The verdict is "differs" when the frame's mean difference exceeds `threshold` OR any
    single region exceeds `region_threshold`: a local failure must not hide in a global
    average (a wrong label in the middle of an otherwise matching frame)."""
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
    mean = float(diff.mean())
    verdict = "match" if mean <= threshold and biggest["score"] <= region_threshold else "differs"
    return {"mean_abs_diff": round(mean, 4), "regions": regions,
            "biggest_difference": biggest,
            "verdict": verdict,
            "resized": resized, "threshold": threshold, "region_threshold": region_threshold}


def compare_files(reference, test, threshold=DEFAULT_THRESHOLD, region_threshold=REGION_THRESHOLD):
    """Compare two still files; the report carries both paths."""
    report = compare(load_image(reference), load_image(test), threshold, region_threshold)
    report["reference"] = str(reference)
    report["test"] = str(test)
    return report


def diff_report(reference, test, round_no=1, threshold=DEFAULT_THRESHOLD,
                region_threshold=REGION_THRESHOLD):
    """One round of the loop, numbered. Round numbers past MAX_ROUNDS are refused: the loop
    stops at three rounds and the remaining difference is a human decision, not a fourth run."""
    if round_no < 1 or round_no > MAX_ROUNDS:
        raise ValueError(f"round must be 1..{MAX_ROUNDS}, got {round_no}")
    report = compare_files(reference, test, threshold, region_threshold)
    report["round"] = round_no
    report["max_rounds"] = MAX_ROUNDS
    report["next"] = next_fix(report)
    return report


def next_fix(report):
    """What to do after one round: fix the biggest difference, accept, or escalate.

    -> {"action": "fix" | "accept" | "escalate", "target": region | None, "round": n,
        "reason": ...}. Biggest-difference-first: the fix is always the one region that is
    furthest off, with the element that usually lives there as a hint. A match is accepted.
    A difference on the last round is escalated to a human, never re-run: the loop's job is
    to close, and a difference that survives three fixes is a decision about the spec, not
    a fourth render."""
    round_no = int(report.get("round", 1))
    biggest = report.get("biggest_difference") or {}
    name = biggest.get("name")
    if report.get("verdict") == "match":
        return {"action": "accept", "target": None, "round": round_no,
                "reason": "the still matches the reference"}
    if round_no >= int(report.get("max_rounds", MAX_ROUNDS)):
        return {"action": "escalate", "target": name, "round": round_no,
                "reason": f"round {round_no} of {report.get('max_rounds', MAX_ROUNDS)} still "
                          f"differs most in {name} ({biggest.get('score')}); a human decides "
                          "whether the spec or the render is wrong"}
    hint = REGION_HINTS.get(name, "element")
    return {"action": "fix", "target": name, "round": round_no,
            "reason": f"fix only the biggest difference first: {name} ({biggest.get('score')}), "
                      f"most likely the {hint}"}


def loop_summary(reports):
    """The loop so far: is it closing, and what is its state?

    -> {"rounds": n, "means": [...], "converging": bool, "last_biggest": region | None,
        "status": "accepted" | "fixing" | "escalated" | "open"}. Converging means each round's
    mean difference is no worse than the last and the last is better than the first: a loop
    whose mean is not falling is re-rendering the same mistake, and the summary says so
    instead of letting it run to the round limit. Empty input is "open" with no rounds."""
    reports = list(reports or [])
    means = [float(r.get("mean_abs_diff", 0.0)) for r in reports]
    last = reports[-1] if reports else None
    converging = (len(means) >= 2 and means[-1] < means[0]
                  and all(b <= a for a, b in zip(means, means[1:])))
    if last is None:
        status = "open"
    elif last.get("verdict") == "match":
        status = "accepted"
    elif int(last.get("round", 1)) >= int(last.get("max_rounds", MAX_ROUNDS)):
        status = "escalated"
    else:
        status = "fixing"
    biggest = (last or {}).get("biggest_difference") or {}
    return {"rounds": len(reports), "means": means, "converging": converging,
            "last_biggest": biggest.get("name"), "status": status}


def spec_expectation(spec_path, beat):
    """What the video-system spec says a beat should be: {"scene", "cut", "note"}.

    Raises ValueError when the spec names no such beat, so a still can never be filed
    against the wrong beat's expectations."""
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    entry = (spec.get("beats") or {}).get(beat)
    if entry is None:
        raise ValueError(f"spec {spec_path} has no beat {beat!r}")
    return {"scene": entry.get("scene"), "cut": entry.get("cut"), "note": entry.get("note")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reference", type=Path, required=True)
    ap.add_argument("--test", type=Path, required=True)
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    ap.add_argument("--region-threshold", type=float, default=REGION_THRESHOLD)
    ap.add_argument("--spec", type=Path, help="video-system-spec.json to file the report against")
    ap.add_argument("--beat", help="the beat this still is checked against (needs --spec)")
    ap.add_argument("--out", type=Path, help="write the JSON report here as well as printing it")
    args = ap.parse_args(argv)
    try:
        report = diff_report(args.reference, args.test, args.round, args.threshold,
                             args.region_threshold)
        if args.beat or args.spec:
            if not (args.beat and args.spec):
                raise ValueError("--beat and --spec go together: a still is filed against one beat of one spec")
            report["spec_beat"] = args.beat
            report["expected"] = spec_expectation(args.spec, args.beat)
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
