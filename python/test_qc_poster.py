"""Poster checklist: a pure function, so every check is testable without a render."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qc_poster as P  # noqa: E402

GOOD = {"words": ["Canada", "AI", "Breach"], "faces": 1, "readable_small": True,
        "thick_outlines": True, "ab_test": True, "honest": True,
        "colours": ["mat", "ink", "accent"]}

NUMBER_POSTER = {"words": ["125.000", "έγγραφα"], "faces": 0, "focal": "number",
                 "readable_small": True, "thick_outlines": True, "ab_test": True,
                 "honest": True, "colours": ["mat", "ink", "danger"]}


class PosterChecklist(unittest.TestCase):
    def passed(self, poster):
        return {c["check"]: c["passed"] for c in P.poster_checklist(poster)}

    def test_a_good_poster_passes_every_check(self):
        self.assertTrue(all(self.passed(GOOD).values()))

    def test_four_words_fail_and_three_pass(self):
        self.assertFalse(self.passed({**GOOD, "words": ["One", "Two", "Three", "Four"]})["at most three words"])
        self.assertTrue(self.passed({**GOOD, "words": "One Two Three"})["at most three words"])

    def test_no_face_or_two_faces_fail(self):
        self.assertFalse(self.passed({**GOOD, "faces": 0})["one large focal element"])
        self.assertFalse(self.passed({**GOOD, "faces": 2})["one large focal element"])

    def test_a_number_led_poster_passes_without_a_face(self):
        # A faceless film about a number: the number is the one large focal element.
        self.assertTrue(all(self.passed(NUMBER_POSTER).values()))
        self.assertFalse(self.passed({**NUMBER_POSTER, "focal": "crowd"})["one large focal element"])
        self.assertFalse(self.passed({**NUMBER_POSTER, "faces": 1})["one large focal element"])

    def test_four_colours_fail_and_three_pass_and_undeclared_fails(self):
        self.assertFalse(self.passed({**GOOD, "colours": ["a", "b", "c", "d"]})["at most three colours"])
        self.assertTrue(self.passed({**GOOD, "colours": ["a", "b", "c"]})["at most three colours"])
        no_colours = {k: v for k, v in GOOD.items() if k != "colours"}
        self.assertFalse(self.passed(no_colours)["at most three colours"])

    def test_each_remaining_check_fails_on_its_own(self):
        for key, check in (("readable_small", "readable at small size"),
                           ("thick_outlines", "thick outlines"),
                           ("ab_test", "A/B test"), ("honest", "honest, no clickbait")):
            with self.subTest(key=key):
                self.assertFalse(self.passed({**GOOD, key: False})[check])

    def test_a_missing_key_counts_as_failing(self):
        self.assertFalse(self.passed({})["readable at small size"])

    def test_the_cli_reports_without_strict_and_fails_with_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "poster.json"
            path.write_text(json.dumps(GOOD), encoding="utf-8")
            self.assertEqual(P.main(["--poster", str(path)]), 0)
            path.write_text(json.dumps({**GOOD, "faces": 0}), encoding="utf-8")
            self.assertEqual(P.main(["--poster", str(path)]), 0)
            self.assertEqual(P.main(["--poster", str(path), "--strict"]), 1)

    def test_the_cutdown_trial_is_not_a_dependency_and_needs_human_review(self):
        note = P.cutdown_trial_note()
        self.assertEqual(note["status"], "trial step only, not a dependency")
        self.assertEqual(note["licence"], "UNVERIFIED")
        self.assertIn("human review", " ".join(note["steps"]))


if __name__ == "__main__":
    unittest.main()
