"""Sound design: events read off the storyboard, levels from the contract, the reversal drop."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import music_bed  # noqa: E402
import sound_design as S  # noqa: E402


def tiny_episode(tmp, board, story=None):
    ep = Path(tmp)
    (ep / "vo").mkdir()
    rate = 1000
    lines = [("u001", "a", "3d", 0, 10), ("u002", "a", "3d", 10, 20), ("u003", "arch", "archive", 20, 25),
             ("u004", "b", "3d", 25, 40)]
    manifest = {"sampleRate": rate, "utterances": [
        {"id": u, "file": f"{u}.wav", "startSample": a * rate, "endSample": b * rate} for u, _, _, a, b in lines]}
    (ep / "vo" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (ep / "shots.json").write_text(json.dumps({u: {"name": n, "kind": k} for u, n, k, _, _ in lines}), encoding="utf-8")
    (ep / "storyboard.json").write_text(json.dumps({"beats": board}), encoding="utf-8")
    (ep / "shot_lengths.json").write_text(json.dumps({"a": 20, "arch": 5, "b": 15}), encoding="utf-8")
    if story:
        (ep / "script").mkdir()
        (ep / "script" / "story.json").write_text(json.dumps(story), encoding="utf-8")
    return ep


class Events(unittest.TestCase):
    def test_the_builder_and_the_sound_share_one_shot_timing(self):
        """Both plan shots with workflow/storyboard.py; neither keeps a copy of the rules."""
        for path in (ROOT / "tools" / "blender" / "storyboard_beats.py", ROOT / "tools" / "sound_design.py"):
            src = path.read_text(encoding="utf-8")
            self.assertIn("timing.default_shots", src, path.name)
            self.assertNotRegex(src, r"(?m)^def default_shots|^TRAVEL_SECONDS|^TRANSFORM_LENGTHS", path.name)

    def test_shots_cuts_moves_actions_rooms_and_the_reversal(self):
        board = {"a": {"scene": "server-racks", "shots": [{"view": "at:x", "start": 0.0}, {"view": "at:y", "start": 1.2},
                                                           {"view": "wide", "to": "drawer", "start": 3.1}],
                       "actions": [{"name": "open", "at": 0.5}], "labels": [{"text": "RACK", "at": 0.25}, {"text": "always"}]},
                 "b": {"scene": "heat-loop", "cut": "transform"}}
        with tempfile.TemporaryDirectory() as tmp:
            ev = S.plan_events(tiny_episode(tmp, board, {"reversal": "u004"}), lang="el")
        kinds = dict((round(t, 2), k) for t, k in ev["cuts"])
        self.assertEqual(kinds[1.2], "hit")
        self.assertEqual(kinds[3.1], "hit")
        self.assertEqual(kinds[20.0], "thud")                 # into archive
        self.assertEqual(kinds[25.0], "thud")                 # and out of it
        self.assertEqual(ev["travels"], [(3.1, 20.0)])
        self.assertEqual(ev["actions"], [10.0])               # 0.5 of the 20 s render
        self.assertEqual(ev["labels"], [5.0])                 # one that is always there makes no sound
        self.assertEqual(ev["archive"], [20.0])               # coming back to 3D is not a new document
        self.assertEqual([r for _, _, r in ev["rooms"]], ["hum", "room", "flow"])
        self.assertEqual(ev["reversal"], 25.0)
        self.assertGreaterEqual(sum(k == "hit" and t > 25 for t, k in ev["cuts"]), 6)   # transform cuts in b

    def test_the_track_is_reproducible_and_bounded(self):
        board = {"a": {"scene": "fiber-trip"}, "b": {"scene": "document"}}
        with tempfile.TemporaryDirectory() as tmp:
            ev = S.plan_events(tiny_episode(tmp, board, {"reversal": "u002"}), lang="el")
        one = S.design_track(8000, 40 * 8000, ev, 0.08)
        two = S.design_track(8000, 40 * 8000, ev, 0.08)
        self.assertTrue(np.array_equal(one, two))
        self.assertLess(float(np.abs(one).max()), 0.5)
        self.assertEqual(S.music_drops(ev), [(8.6, 10.0 + S.rules()["reversal_music_drop_seconds"])])

    def test_reverb_keeps_the_dry_hit_and_adds_a_decaying_tail(self):
        rate, cfg = 8000, {"rt60_s": 0.5, "predelay_ms": 10, "wet": 0.4}
        x = np.zeros(rate * 2)
        x[1000] = 1.0
        y = S.reverb(x, rate, cfg)
        self.assertAlmostEqual(float(y[1000]), 1.0, places=6)            # the hit itself is untouched
        early = np.abs(y[1100:1600]).max()
        late = np.abs(y[4000:4500]).max()
        self.assertGreater(early, 0.0)
        self.assertLess(late, early * 0.2)                                # and the room dies away
        self.assertTrue(np.array_equal(y, S.reverb(x, rate, cfg)))

    def test_the_bed_falls_silent_over_a_drop_and_comes_back(self):
        bed = np.ones((10 * 100, 2))
        out = music_bed.apply_drops(bed, [(4.0, 6.0)], 100)
        self.assertEqual(float(out[450, 0]), 0.0)
        self.assertEqual(float(out[300, 0]), 1.0)
        self.assertEqual(float(out[999, 0]), 1.0)
        self.assertTrue(0.0 < float(out[650, 0]) < 1.0)    # easing back in


class FreeSfx(unittest.TestCase):
    def test_uisfx_comes_first_and_is_fully_free(self):
        self.assertEqual(S.free_sfx_sources()[0], "uisfx")
        self.assertTrue(S.free_tier_allows("uisfx", used=900))
        self.assertEqual(S.FREE_SFX_SOURCES["uisfx"]["licence_audio"], "CC0 1.0")

    def test_bencho_stops_at_twenty_four_free_sounds(self):
        self.assertTrue(S.free_tier_allows("bencho", used=23))
        self.assertFalse(S.free_tier_allows("bencho", used=24))

    def test_typeui_allows_two_prompts_per_category_only(self):
        self.assertTrue(S.free_tier_allows("typeui", category="buttons", used_in_category=1))
        self.assertFalse(S.free_tier_allows("typeui", category="buttons", used_in_category=2))
        self.assertFalse(S.free_tier_allows("typeui", category=None, used_in_category=0))

    def test_an_unknown_source_is_never_assumed_free(self):
        self.assertFalse(S.free_tier_allows("some-paid-library", used=0))

    def test_provenance_needs_source_name_url_licence_and_date(self):
        record = S.sfx_provenance("uisfx", "success", "https://uisfx.com", "CC0 1.0", date="2026-12-08")
        self.assertEqual(record, {"source": "uisfx", "name": "success", "url": "https://uisfx.com",
                                  "licence": "CC0 1.0", "date": "2026-12-08"})
        for kwargs in ({"source": "unknown", "name": "x", "url": "https://example.org", "licence": "CC0"},
                       {"source": "uisfx", "name": "", "url": "https://example.org", "licence": "CC0"},
                       {"source": "uisfx", "name": "x", "url": "", "licence": "CC0"},
                       {"source": "uisfx", "name": "x", "url": "https://example.org", "licence": ""}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                S.sfx_provenance(**kwargs)

    def test_provenance_is_logged_as_json_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sfx-provenance.jsonl"
            record = S.sfx_provenance("bencho", "tick", "https://bencho.dev/sounds", "MIT",
                                      date="2026-12-08")
            S.append_provenance(path, record)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8").strip()), record)


class BeatSfxCues(unittest.TestCase):
    BOARD = {"beats": {
        "a": {"scene": "document", "actions": [{"name": "mark", "at": 0.25}]},
        "b": {"scene": "statement"},
        "c": {"scene": "document", "actions": [{"name": "mark", "at": "word:door"}],
              "labels": [{"text": "Doors", "anchor": "mark", "at": 0.8}]}}}
    SYSTEM = {"per_beat": {
        "a": {"sfx": {"cue": "paper rustle on the mark", "source": "uisfx", "search": "paper",
                      "licence": "CC0 1.0", "fallback": "synth pop"}},
        "b": {"sfx": {"cue": "a low rumble", "source": "uisfx", "search": "rumble",
                      "licence": "CC0 1.0", "fallback": "room tone"}},
        "c": {"sfx": {"cue": "a knock on the word", "source": "uisfx", "search": "knock",
                      "licence": "CC0 1.0", "fallback": "synth hit"}}}}
    LENGTHS = {"a": 20, "b": 10, "c": 10}

    def test_a_cue_lands_on_the_beats_first_action(self):
        cues = S.sfx_cues_from_system(self.BOARD, self.SYSTEM, self.LENGTHS)
        self.assertEqual(cues["a"]["at_fraction"], 0.25)
        self.assertEqual(cues["a"]["at_seconds"], 5.0)

    def test_a_beat_with_no_action_or_label_cues_at_its_midpoint(self):
        cues = S.sfx_cues_from_system(self.BOARD, self.SYSTEM, self.LENGTHS)
        self.assertEqual(cues["b"]["at_fraction"], 0.5)

    def test_a_word_tied_action_resolves_through_word_timing(self):
        words = {"c": [{"word": "door", "start": 6.0}]}
        cues = S.sfx_cues_from_system(self.BOARD, self.SYSTEM, self.LENGTHS, words)
        self.assertEqual(cues["c"]["at_seconds"], 6.0)

    def test_every_cue_carries_its_provenance(self):
        cues = S.sfx_cues_from_system(self.BOARD, self.SYSTEM, self.LENGTHS)
        for cue in cues.values():
            self.assertEqual(cue["provenance"]["source"], "uisfx")
            self.assertEqual(cue["provenance"]["licence"], "CC0 1.0")
            self.assertTrue(cue["provenance"]["url"].startswith("https://"))
            self.assertTrue(cue["provenance"]["date"])

    def test_a_cue_from_an_unknown_source_or_without_a_licence_is_refused(self):
        bad_source = {"per_beat": {"a": {"sfx": {**self.SYSTEM["per_beat"]["a"]["sfx"],
                                                 "source": "some-paid-library"}}}}
        with self.assertRaises(ValueError):
            S.sfx_cues_from_system(self.BOARD, bad_source, self.LENGTHS)
        bad_licence = {"per_beat": {"a": {"sfx": {**self.SYSTEM["per_beat"]["a"]["sfx"],
                                                  "licence": ""}}}}
        with self.assertRaises(ValueError):
            S.sfx_cues_from_system(self.BOARD, bad_licence, self.LENGTHS)

    def test_a_beat_with_no_cue_in_the_system_gets_none(self):
        cues = S.sfx_cues_from_system({"beats": {"z": {"scene": "document"}}}, self.SYSTEM, {})
        self.assertEqual(cues, {})


if __name__ == "__main__":
    unittest.main()
