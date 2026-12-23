"""The storyboard replan: the replanned board, the gates it must pass, and the motion-carry gate.

The replan (docs/DESIGN-BIBLE.md) restructured all 19 beats of work/canada-ai-cyber
around the video system: 4 transform beats, 15 travel beats, no steady beat, 14 labels
against a 15.6 budget, and a motion-carry gate that forbids dead cuts. These tests pin the
replan down on the episode's own data, and test the motion-carry gate on synthetic boards
built to pass and to fail it — a gate that cannot fail is not a gate.
"""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import assemble_episode as A  # noqa: E402
import qc_poster as QP  # noqa: E402
import qc_script as QS  # noqa: E402
import sound_design as SD  # noqa: E402
import video_system as VS  # noqa: E402
from workflow import storyboard as SB  # noqa: E402

EP = ROOT / "work" / "canada-ai-cyber"


def load(name):
    return json.loads((EP / name).read_text(encoding="utf-8"))


class ReplanShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board = load("storyboard.json")
        cls.beats = cls.board["beats"]
        cls.lengths = load("shot_lengths.json")
        cls.system = json.loads((ROOT / "workflow" / "video_system_canada_ai_cyber.json")
                                .read_text(encoding="utf-8"))
        cls.words = load("word_timing.json")

    def test_nineteen_beats_four_transform_fifteen_travel_no_steady(self):
        self.assertEqual(len(self.beats), 19)
        cuts = Counter({"montage": "transform"}.get(b.get("cut"), b.get("cut")) for b in self.beats.values())  # legacy alias
        self.assertEqual(cuts, {"transform": 4, "travel": 15})
        resolved = Counter(SB.cut_of(n, b, self.lengths) for n, b in self.beats.items())
        self.assertEqual(resolved, {"transform": 4, "travel": 15})

    def test_the_storyboard_and_the_video_system_agree_on_every_cut(self):
        for name, beat in self.beats.items():
            with self.subTest(beat=name):
                self.assertEqual({"montage": "transform"}.get(beat.get("cut"), beat.get("cut")), self.system["per_beat"][name]["cut"])  # legacy alias
                self.assertTrue(self.system["per_beat"][name].get("accent"))
                self.assertTrue(self.system["per_beat"][name].get("sfx"))

    def test_fourteen_labels_against_a_fifteen_point_six_budget(self):
        minutes = sum(self.lengths[n] for n in self.beats) / 60
        text = sum(len(b.get("labels", [])) + len(b.get("hud", []))
                   + (1 if b.get("counter") else 0) for b in self.beats.values())
        self.assertEqual(text, 14)
        self.assertLessEqual(text, 2.0 * minutes)

    def test_every_word_tied_label_and_action_names_a_word_the_narrator_says(self):
        for name, beat in self.beats.items():
            words = {w["word"].strip(".,;:!?\"'").lower() for w in self.words.get(name, [])}
            for item in list(beat.get("labels", [])) + list(beat.get("actions", [])):
                at = item.get("at")
                if isinstance(at, str) and at.startswith("word:"):
                    with self.subTest(beat=name, at=at):
                        self.assertIn(at[5:].lower(), words)

    def test_no_chart_beat_and_no_invented_number(self):
        charts = {"bar-chart", "compare", "line-chart", "presenter-screen"}
        self.assertEqual([n for n, b in self.beats.items() if b["scene"] in charts], [])

    def test_the_video_system_lint_passes(self):
        # The lint needs the shot lengths: without them a multi-shot beat derives as
        # "explicit" and every system cut override looks like a lie. Round 2 made the
        # accent canonical (#d9822b) and palette drift an error, so the lint is clean.
        findings = VS.lint_storyboard(self.board, self.system, self.lengths)
        self.assertEqual(findings, [])

    def test_every_explicit_shot_is_long_enough_to_be_a_shot(self):
        for name, beat in self.beats.items():
            spans = SB._shot_spans(beat, float(self.lengths[name]), self.words.get(name, []))
            for i, (a, b) in enumerate(spans):
                with self.subTest(beat=name, shot=i + 1):
                    self.assertGreaterEqual(b - a, 1.0)

    def test_travelling_shots_glide_log_and_carry_no_move(self):
        # A travel ignores `move` in the builder (camera_plan.check_move validates it,
        # view_to_shot never reads it on a travelling shot); `glide: log` is what a travel
        # actually consumes. A travelling shot carrying `move` is a silent no-op.
        travelling = 0
        for name, beat in self.beats.items():
            for shot in beat.get("shots", []):
                if "to" in shot:
                    travelling += 1
                    with self.subTest(beat=name, shot=shot):
                        self.assertEqual(shot.get("glide"), "log")
                        self.assertNotIn("move", shot)
        self.assertEqual(travelling, 19)

    def test_every_cast_act_falls_inside_its_visible_window(self):
        # The builder shows a cast actor only during its shot or span; an act outside
        # that window is keyframed but never seen. Beat-06's explorer points at
        # word:αλυσίδα (~17.6 s) inside his span [0.45, 0.7] (14.4–22.4 s).
        for name, beat in self.beats.items():
            seconds = float(self.lengths[name])
            words = self.words.get(name, [])
            shots = A._beat_shots(beat, seconds, SB.load_catalog(), words)
            starts = [s["start"] for s in shots]
            spans = list(zip(starts, starts[1:] + [seconds]))
            for cast in beat.get("cast", []):
                lo, hi = A._cast_window(cast, seconds, words, spans)
                for act in cast.get("acts", []):
                    at = SB.when(act.get("at"), seconds, list(words), default=None)
                    with self.subTest(beat=name, act=act):
                        self.assertIsNotNone(at)
                        self.assertGreaterEqual(at, lo - 1e-6)
                        self.assertLessEqual(at, hi + 1e-6)


class MotionCarryGate(unittest.TestCase):
    def report(self, board, lengths):
        return A.motion_carry_report({"beats": board}, lengths)

    def findings(self, board, lengths, words=None, mouths=None):
        return A.motion_carry_findings({"beats": board}, lengths, words or {}, mouths or {})

    def cut_finding(self, board, lengths, at, words=None, mouths=None):
        return next(f for f in self.findings(board, lengths, words, mouths)
                    if f["cut_at"] == at)

    def test_a_travel_beat_has_no_internal_cut_and_passes(self):
        rep = self.report({"a": {"scene": "document", "cut": "travel",
                                 "shots": [{"view": "wide", "to": "mark", "start": 0}]}},
                          {"a": 20})
        self.assertTrue(rep["passed"])
        self.assertEqual(rep["cuts"], 0)

    def test_a_transform_beat_passes_when_every_cut_changes_view(self):
        rep = self.report({"a": {"scene": "document", "cut": "transform",
                                 "shots": [{"view": "wide", "start": 0},
                                           {"view": "mark", "start": 2},
                                           {"view": "wide", "start": 4}]}},
                          {"a": 8})
        self.assertTrue(rep["passed"])
        self.assertEqual(rep["cuts"], 2)

    def test_a_transform_cut_to_the_same_view_is_dead(self):
        rep = self.report({"a": {"scene": "document", "cut": "transform",
                                 "shots": [{"view": "wide", "start": 0},
                                           {"view": "wide", "start": 2}]}},
                          {"a": 8})
        self.assertFalse(rep["passed"])
        self.assertEqual(rep["dead_cuts"][0]["cut_at"], 2.0)

    def test_a_steady_beat_fails_when_its_cuts_land_on_nothing(self):
        rep = self.report({"a": {"scene": "document", "cut": "steady",
                                 "shots": [{"view": "wide", "start": 0},
                                           {"view": "mark", "start": 5}]}},
                          {"a": 10})
        self.assertFalse(rep["passed"])

    def test_a_steady_cut_carries_when_an_action_lands_on_it(self):
        rep = self.report({"a": {"scene": "document", "cut": "steady",
                                 "shots": [{"view": "wide", "start": 0},
                                           {"view": "mark", "start": 5}],
                                 "labels": [{"text": "Doors", "anchor": "mark", "at": 0.1}],
                                 "actions": [{"name": "mark", "at": 0.55}]}},
                          {"a": 10})
        self.assertTrue(rep["passed"])

    def test_a_held_shot_with_no_travel_is_a_dead_beat(self):
        rep = self.report({"a": {"scene": "document", "cut": "travel",
                                 "shots": [{"view": "wide", "start": 0}]}},
                          {"a": 10})
        self.assertFalse(rep["passed"])

    def test_a_travel_beat_that_opens_on_a_held_view_is_a_dead_opening(self):
        rep = self.report({"a": {"scene": "document", "cut": "travel",
                                 "shots": [{"view": "wide", "start": 0},
                                           {"view": "wide", "to": "mark", "start": 5}]}},
                          {"a": 10})
        self.assertFalse(rep["passed"])
        self.assertTrue(any(f["cut_at"] == 0.0 for f in rep["dead_cuts"]))

    def test_the_replanned_episode_has_no_dead_cut(self):
        board = load("storyboard.json")
        lengths = load("shot_lengths.json")
        words = load("word_timing.json")
        rep = A.motion_carry_report(board, lengths, words)
        self.assertTrue(rep["passed"], rep["dead_cuts"])
        self.assertEqual(rep["beats"], 19)

    def test_an_act_outside_the_actors_visible_window_does_not_carry(self):
        # The actor is only on screen during shot 0 (0–5 s); his point at 5.5 s is
        # keyframed while he is hidden, so the cut at 5.0 s is dead.
        board = {"a": {"scene": "document", "cut": "steady",
                       "shots": [{"view": "wide", "start": 0},
                                 {"view": "mark", "start": 5}],
                       "cast": [{"who": "explorer", "screen": [0.5, 0.9], "height": 0.25,
                                 "shot": 0, "acts": [{"at": 5.5, "pose": "point"}]}]}}
        self.assertFalse(self.cut_finding(board, {"a": 10}, 5.0)["carried"])

    def test_an_act_inside_the_visible_window_carries(self):
        board = {"a": {"scene": "document", "cut": "steady",
                       "shots": [{"view": "wide", "start": 0},
                                 {"view": "mark", "start": 5}],
                       "cast": [{"who": "explorer", "screen": [0.5, 0.9], "height": 0.25,
                                 "shot": 1, "acts": [{"at": 5.5, "pose": "point"}]}]}}
        self.assertTrue(self.cut_finding(board, {"a": 10}, 5.0)["carried"])

    def test_a_walk_and_a_hop_carry_a_cut_they_span(self):
        # A walk moves across the actor's whole visible window; a hop keys every 0.42 s
        # across it. Both are motion already running when the cut lands.
        for key in ("walk", "hop"):
            value = [0.15, 0.0] if key == "walk" else True
            board = {"a": {"scene": "document", "cut": "steady",
                           "shots": [{"view": "wide", "start": 0},
                                     {"view": "mark", "start": 5}],
                           "cast": [{"who": "explorer", "screen": [0.5, 0.9], "height": 0.25,
                                     "span": [0.2, 0.8], key: value}]}}
            with self.subTest(move=key):
                self.assertTrue(self.cut_finding(board, {"a": 10}, 5.0)["carried"])

    def test_a_speaking_mouth_carries_but_voiceover_does_not(self):
        board = {"a": {"scene": "document", "cut": "steady",
                       "shots": [{"view": "wide", "start": 0},
                                 {"view": "mark", "start": 5}],
                       "cast": [{"who": "narrator", "screen": [0.5, 0.9], "height": 0.25,
                                 "shot": 0, "speaker": "narrator"}]}}
        speaking = {"a": [{"speaker": "narrator", "start": 4.0, "end": 9.0}]}
        self.assertTrue(self.cut_finding(board, {"a": 10}, 5.0, mouths=speaking)["carried"])
        voiceover = {"a": [{"speaker": "semmelweis", "start": 4.0, "end": 9.0}]}
        self.assertFalse(self.cut_finding(board, {"a": 10}, 5.0, mouths=voiceover)["carried"])

    def test_a_push_carries_a_held_cut_but_drift_and_lock_do_not(self):
        for move, carries in (("push", True), ("pull", True), ("drift", False),
                              ("lock", False), (None, False)):
            shot = {"view": "mark", "start": 5}
            if move is not None:
                shot["move"] = move
            board = {"a": {"scene": "document", "cut": "steady",
                           "shots": [{"view": "wide", "start": 0}, shot]}}
            with self.subTest(move=move):
                self.assertEqual(self.cut_finding(board, {"a": 10}, 5.0)["carried"], carries)

    def test_a_push_shorter_than_two_point_five_seconds_is_locked(self):
        board = {"a": {"scene": "document", "cut": "steady",
                       "shots": [{"view": "wide", "start": 0},
                                 {"view": "mark", "start": 5, "move": "push"}]}}
        self.assertFalse(self.cut_finding(board, {"a": 6}, 5.0)["carried"])


class ProjectWide(unittest.TestCase):
    """The gates are project-wide: they run on every episode's board without crashing,
    and the verdicts they return on the episodes as they stand today are pinned here.
    A replan of another episode changes its verdict; that is the gate working, and this
    test is where it shows."""

    EPISODES = ("ask-chatgpt", "euv-machine", "jensen-huang", "semmelweis-pilot",
                "the-light-machine")

    def episode_report(self, name):
        ep = ROOT / "work" / name
        board = json.loads((ep / "storyboard.json").read_text(encoding="utf-8"))
        lengths = json.loads((ep / "shot_lengths.json").read_text(encoding="utf-8"))
        words = {}
        if (ep / "word_timing.json").exists():
            words = json.loads((ep / "word_timing.json").read_text(encoding="utf-8"))
        mouths = {}
        if (ep / "mouth_timing.json").exists():
            mouths = json.loads((ep / "mouth_timing.json").read_text(encoding="utf-8"))
        return A.motion_carry_report(board, lengths, words, mouths)

    def test_the_gate_runs_on_every_episode_board(self):
        for name in self.EPISODES:
            with self.subTest(episode=name):
                rep = self.episode_report(name)
                self.assertIn("passed", rep)
                self.assertEqual(rep["beats"], len(json.loads(
                    (ROOT / "work" / name / "storyboard.json").read_text(encoding="utf-8"))["beats"]))

    def test_the_recut_episodes_pass(self):
        for name in ("jensen-huang", "the-light-machine", "semmelweis-pilot"):
            with self.subTest(episode=name):
                self.assertTrue(self.episode_report(name)["passed"])

    def test_the_rejected_cut_and_the_unreplanned_episodes_fail(self):
        # ask-chatgpt is the cut the owner rejected; euv-machine predates the gate and
        # is full of held views. The Semmelweis pilot was re-cut for v6 and now passes. Their dead cuts are real findings, not
        # gate noise: every one is a held shot with nothing landing after it.
        for name in ("ask-chatgpt", "euv-machine"):
            with self.subTest(episode=name):
                rep = self.episode_report(name)
                self.assertFalse(rep["passed"])
                self.assertTrue(rep["dead_cuts"])
                self.assertTrue(all("held" in f["reason"] or "nothing lands" in f["reason"]
                                    for f in rep["dead_cuts"]))

    def test_the_gate_reads_a_cut_list_episode_off_its_cut(self):
        from edit import cutlist
        ep = ROOT / "work" / "semmelweis-pilot"
        cut = cutlist.episode_cut(ep, lang="el")
        self.assertIsNotNone(cut)
        spans = cutlist.beat_spans(cut)
        shots = json.loads((ep / "shots.json").read_text(encoding="utf-8"))
        board = json.loads((ep / "storyboard.json").read_text(encoding="utf-8"))
        words = json.loads((ep / "word_timing.json").read_text(encoding="utf-8"))
        mouths = json.loads((ep / "mouth_timing.json").read_text(encoding="utf-8"))
        # The cut names beats v6-*; the storyboard, words and mouths name them beat-*.
        # They share lines, so map by lines (the majority line's storyboard beat wins).
        inv = {u: v["name"] for u, v in shots.items()}

        def rekey(data):
            out = {}
            for cut_name, span in spans.items():
                names = [inv[u] for u in span.get("lines", []) if u in inv]
                if names and Counter(names).most_common(1)[0][0] in data:
                    out[cut_name] = data[Counter(names).most_common(1)[0][0]]
            return out

        rep = A.motion_carry_from_cut(cut, rekey(words), {"beats": rekey(board["beats"])},
                                      rekey(mouths))
        self.assertEqual(rep["beats"], 21)
        self.assertFalse(rep["passed"])
        self.assertTrue(rep["dead_cuts"])

    def test_beat_texts_prefers_the_cut_when_an_episode_has_one(self):
        pilot = ROOT / "work" / "semmelweis-pilot"
        script = QS.read_script(pilot, "el")
        beats = QS.beat_texts(script, pilot, "el")
        self.assertEqual(len(beats), 21)
        self.assertTrue(all(name.startswith("v6-") for name, _, _ in beats))
        beats = QS.beat_texts(QS.read_script(EP), EP)
        self.assertEqual(len(beats), 19)
        self.assertTrue(all(name.startswith("beat-") for name, _, _ in beats))


class StoryAndSound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = QS.read_script(EP)
        cls.story = load("script/story.json")
        cls.board = load("storyboard.json")
        cls.system = json.loads((ROOT / "workflow" / "video_system_canada_ai_cyber.json")
                                .read_text(encoding="utf-8"))
        cls.lengths = load("shot_lengths.json")
        cls.words = load("word_timing.json")

    def test_the_story_names_real_lines_in_film_order(self):
        ids = list(self.script)
        for key in ("question", "payoff", "guess", "reversal"):
            self.assertIn(self.story[key], self.script, key)
        self.assertLess(ids.index(self.story["guess"]), ids.index(self.story["reversal"]))
        self.assertLess(ids.index(self.story["question"]), ids.index(self.story["payoff"]))
        # the question opens inside the first 30 s (2.36 words a second)
        at = sum(len(self.script[u].split()) for u in ids[:ids.index(self.story["question"])]) / 2.36
        self.assertLessEqual(at, 30.0)

    def test_the_archive_record_names_a_specific_place(self):
        archive = load("archive.json")
        self.assertEqual(archive["ottawa-2014"]["depicts"], ["Parliament Hill, Ottawa"])
        self.assertEqual(archive["ottawa-2014"]["role"], "place-establishing")

    def test_every_beat_has_a_free_sfx_cue_with_provenance(self):
        cues = SD.sfx_cues_from_system(self.board, self.system, self.lengths, self.words)
        self.assertEqual(len(cues), 19)
        for name, cue in cues.items():
            with self.subTest(beat=name):
                self.assertEqual(cue["provenance"]["source"], "uisfx")
                self.assertEqual(cue["provenance"]["licence"], "CC0 1.0")
                self.assertTrue(cue["fallback"])
                self.assertLessEqual(cue["at_fraction"], 1.0)

    def test_the_poster_passes_strict(self):
        poster = load("poster.json")
        self.assertTrue(all(c["passed"] for c in QP.poster_checklist(poster)))

    def test_per_beat_novelty_coverage(self):
        beats = QS.beat_texts(self.script, EP)
        self.assertEqual(len(beats), 19)
        found = []
        count, with_novelty, with_stakes = QS.beat_novelty_warnings(
            self.script, beats, self.story, lambda *a: found.append(a))
        self.assertGreaterEqual(with_novelty, 14)
        self.assertGreaterEqual(with_stakes, 15)
        # the flat beats are named, and the warnings stay warnings
        self.assertTrue(all(severity == "warn" for severity, *_ in found))


if __name__ == "__main__":
    unittest.main()
