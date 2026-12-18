"""Keyframes phase A/B: word-lock anchors, moves presets, sentence-image, still gate."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "blender" / "models"))

import camera_plan  # noqa: E402
from workflow import motion_measure, moves, sentence_image, word_lock  # noqa: E402

WORDS = [
    {"uid": "u017", "word": "already", "start": 9.0, "end": 9.3},
    {"uid": "u017", "word": "known", "start": 9.22, "end": 9.5},
    {"uid": "u017", "word": "weaknesses.", "start": 9.68, "end": 10.1},
    {"uid": "u018", "word": "Known", "start": 14.953, "end": 15.2},
    {"uid": "u018", "word": "gaps:", "start": 15.2, "end": 15.6},
    {"uid": "u018", "word": "weaknesses", "start": 24.453, "end": 24.9},
]


class WordLock(unittest.TestCase):
    def test_parse_all_spellings(self):
        self.assertEqual(word_lock.parse("word:documents")["nth"], None)
        self.assertEqual(word_lock.parse("word:the#2")["nth"], 2)
        self.assertEqual(word_lock.parse("word:Known@u018")["uid"], "u018")
        self.assertEqual(word_lock.parse("word:the@u014#2")["nth"], 2)
        self.assertTrue(word_lock.parse("word:six@u003:end")["end"])
        self.assertIsNone(word_lock.parse("12.5s"))
        self.assertIsNone(word_lock.parse(3.0))

    def test_ambiguous_bare_word_resolves_first_and_warns(self):
        r = word_lock.resolve("word:Known", WORDS)
        self.assertTrue(r["ambiguous"])
        self.assertEqual(r["occurrences"], 2)
        self.assertAlmostEqual(r["time"], 9.22)
        findings = word_lock.findings_for("word:Known", WORDS, "beat-10 label")
        self.assertEqual(findings[0][1], "word_lock_ambiguous")

    def test_uid_and_nth_disambiguate(self):
        self.assertAlmostEqual(word_lock.resolve("word:Known@u018", WORDS)["time"], 14.953)
        self.assertAlmostEqual(word_lock.resolve("word:weaknesses@u017", WORDS)["time"], 9.68)
        self.assertAlmostEqual(word_lock.resolve("word:weaknesses#2", WORDS)["time"], 24.453)
        self.assertFalse(word_lock.resolve("word:Known@u018", WORDS)["ambiguous"])

    def test_end_anchor_and_missing(self):
        self.assertAlmostEqual(word_lock.resolve("word:gaps@u018:end", WORDS)["time"], 15.6)
        r = word_lock.resolve("word:absent", WORDS)
        self.assertTrue(r["missing"])
        self.assertIsNone(r["time"])
        self.assertEqual(word_lock.findings_for("word:absent", WORDS, "x")[0][1],
                         "word_lock_missing")

    def test_word_marks_table_shape(self):
        marks = {"u001": {"words": [["Ottawa.", 0.0, 0.2], ["December", 1.02, 1.6]]}}
        self.assertAlmostEqual(word_lock.resolve("word:December@u001", marks)["time"], 1.02)

    def test_distance_stats(self):
        stats = word_lock.distance_stats([0.05, 1.05, 5.0], [0.0, 1.0, 2.0])
        self.assertEqual(stats["events"], 3)
        self.assertAlmostEqual(stats["median_ms"], 50.0)


class Moves(unittest.TestCase):
    def test_easing_is_the_house_bezier(self):
        self.assertEqual(moves.easing_points(), (0.16, 1.0, 0.3, 1.0))
        self.assertEqual(moves.ease_out(0.0), 0.0)
        self.assertEqual(moves.ease_out(1.0), 1.0)
        # ease-out: most of the travel happens early
        self.assertGreater(moves.ease_out(0.5), 0.8)
        xs = [moves.ease_out(i / 20) for i in range(21)]
        self.assertEqual(xs, sorted(xs))

    def test_preset_numbers(self):
        for name, p in moves.presets().items():
            self.assertTrue(0.1 <= p["enter_s"] <= 0.8, name)  # anchor_pan 0.3, count_up 0.65
            self.assertAlmostEqual(p["exit_s"], p["enter_s"] / 2, places=3, msg=name)
            self.assertAlmostEqual(p["stagger_s"], 0.09, msg=name)
        self.assertTrue(0.35 <= moves.preset("reveal_pop")["enter_s"] <= 0.5)
        self.assertTrue(0.08 <= moves.preset("reveal_pop")["anticipation_s"] <= 0.12)
        self.assertTrue(0.03 <= moves.preset("reveal_pop")["overshoot"] <= 0.06)
        with self.assertRaises(ValueError):
            moves.preset("whip_pan")

    def test_progress_anticipation_overshoot_settle(self):
        keys = moves.sample_keys(0.45, "reveal_pop")
        self.assertEqual(keys[-1], (1.0, 1.0))
        self.assertLess(min(v for _, v in keys), 0.0)          # anticipation dip
        plain = moves.sample_keys(2.0, "push_in_hold")
        self.assertTrue(all(0.0 <= v <= 1.0 for _, v in plain))
        self.assertEqual(moves.stagger_offsets(3, "reveal_pop"), [0.0, 0.09, 0.18])

    def test_count_up_holds_final(self):
        self.assertEqual(moves.count_up_value(0, 0.65, 0, 125000), 0)
        self.assertEqual(moves.count_up_value(2.0, 0.65, 0, 125000), 125000)
        self.assertGreater(moves.count_up_value(0.325, 0.65, 0, 100), 80)

    def test_preset_lock_under_moves_short_push(self):
        # house rule: under 2.5 s locked; a declared preset moves on purpose
        self.assertEqual(camera_plan.drift_amount(1.4, "push"), (0.0, 1.0))
        preset = moves.preset("push_in_hold")
        az, factor = camera_plan.drift_amount(1.4, "push", preset=preset)
        self.assertLess(factor, 1.0)
        self.assertEqual(camera_plan.drift_amount(0.5, "push", preset=preset), (0.0, 1.0))


class SentenceImage(unittest.TestCase):
    def test_mapping_and_warning(self):
        lines = ["One system. About documents affected. Nothing visual here at all."]
        words = [{"uid": "u001", "word": w, "start": i * 0.4, "end": i * 0.4 + 0.3}
                 for i, w in enumerate(lines[0].split())]
        sentences = sentence_image.sentences_from_lines(lines, words)
        self.assertEqual(len(sentences), 3)
        events = [{"time": 0.0, "kind": "cut", "beat": "beat-01", "name": "wide"},
                  {"time": sentences[1]["start"], "kind": "label",
                   "beat": "beat-01", "name": "125,000"}]
        mapped = sentence_image.map_sentences(sentences, events)
        summary = sentence_image.summary(mapped)
        self.assertEqual(summary["without_event"], 1)
        self.assertEqual(summary["with_reveal"], 1)
        self.assertEqual(sentence_image.findings(mapped)[0][1],
                         "sentence_without_image")


class MotionMeasure(unittest.TestCase):
    def test_events_and_still_runs(self):
        diffs = [0.1] * 50
        diffs[10] = 9.0
        diffs[30] = 8.0
        events = motion_measure.motion_events(diffs, fps=10, threshold=2.0)
        self.assertEqual([t for t, _ in events], [1.1, 3.1])
        still = motion_measure.still_summary([0.1] * 30 + [3.0] + [0.1] * 10,
                                             fps=10, threshold=0.5)
        self.assertAlmostEqual(still["max_still_s"], 3.0)
        self.assertEqual(still["runs_over_2s"], 1)

    def test_per_shot_still_clips_and_declared_hold(self):
        diffs = [0.1] * 100
        shots = [{"beat": "b", "index": 1, "start": 0.0, "end": 5.0,
                  "declared_hold": False},
                 {"beat": "b", "index": 2, "start": 5.0, "end": 10.0,
                  "declared_hold": True}]
        verdicts = motion_measure.per_shot_still(diffs, shots, fps=10)
        self.assertTrue(verdicts[0]["warn"])
        self.assertFalse(verdicts[1]["warn"])
        self.assertAlmostEqual(verdicts[0]["max_still_s"], 5.0)


if __name__ == "__main__":
    unittest.main()
