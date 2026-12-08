"""Episode poster checklist, and the captioned-short cutdown trial note.

    python tools/qc_poster.py --poster poster.json [--strict]

The thumbnail technique from the Instagram review (oksitaine): a poster is judged at the size
it is actually seen, with one large face, at most three words, thick outlines, and an A/B test
before it ships. `poster_checklist` is a pure function over a poster description; the CLI
reports the result and, without --strict, never fails the run. It is a check, not a gate.

The cutdown trial is documented, not wired in: Clips Kitty is a free open-source clipping
tool, but its licence and local-only operation are UNVERIFIED here, so it is a trial step the
owner runs by hand, not a dependency. Every auto-clip it produces needs human review before
it is used, captioned or not.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MAX_WORDS = 3

CUTDOWN_TRIAL = {
    "tool": "Clips Kitty",
    "claim": "free open-source clipping tool: finds the best moments, makes them vertical, adds captions",
    "status": "trial step only, not a dependency",
    "licence": "UNVERIFIED",
    "local_only": "UNVERIFIED",
    "steps": [
        "Verify the licence and that it runs local-only, from the tool's own repo, before use.",
        "Run it by hand on one episode; do not wire it into the pipeline.",
        "Every auto-clip it produces needs human review before it is used.",
        "Captions on the cutdown are checked against the narration, not trusted from the tool.",
    ],
}


def cutdown_trial_note():
    """The Clips Kitty trial as a documented step: verify first, human review always."""
    return dict(CUTDOWN_TRIAL)


def poster_checklist(poster):
    """-> [{"check", "passed", "note"}] for one poster description.

    `poster` is a dict with: words (the title words as a list, or the title text), faces (the
    number of large faces), readable_small (True when the title still reads at thumbnail size),
    thick_outlines (True when outlines are thick enough to hold at that size), ab_test (True
    when an A/B test is planned or run), honest (True when nothing in the poster overclaims
    what the episode says). A missing key counts as failing that check.
    """
    words = poster.get("words") or []
    if isinstance(words, str):
        words = words.split()
    checks = [
        ("readable at small size", bool(poster.get("readable_small")),
         "read the title at the size the poster is actually seen; if it blurs, it fails"),
        ("one large face", poster.get("faces") == 1,
         "one large face, not a crowd and not none"),
        ("at most three words", len(words) <= MAX_WORDS,
         f"{len(words)} word(s) on the poster; at most {MAX_WORDS}"),
        ("thick outlines", bool(poster.get("thick_outlines")),
         "outlines thick enough to hold at thumbnail size"),
        ("A/B test", bool(poster.get("ab_test")),
         "test two posters against each other before shipping one"),
        ("honest, no clickbait", bool(poster.get("honest")),
         "the poster promises only what the episode says"),
    ]
    return [{"check": name, "passed": passed, "note": note} for name, passed, note in checks]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--poster", type=Path, required=True, help="JSON poster description")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any check fails")
    args = ap.parse_args(argv)
    poster = json.loads(args.poster.read_text(encoding="utf-8"))
    checks = poster_checklist(poster)
    for c in checks:
        print(f"{'PASS' if c['passed'] else 'FAIL'} {c['check']:22} {c['note']}")
    failed = [c for c in checks if not c["passed"]]
    print(f"{len(checks) - len(failed)} of {len(checks)} checks passed")
    return 1 if args.strict and failed else 0


if __name__ == "__main__":
    sys.exit(main())
