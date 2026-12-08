"""The stage contract: one declaration of what each stage reads, writes and is built with.

Covers the moves out of tools/make_episode.py — the digest keying files by path, the
episode-aware narration code, the stale-output check — and the cut-aware coverage
in workflow/episode.py, which qc_montage and qc_shot_continuity share.
"""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import make_episode as M  # noqa: E402
from workflow import episode as EP  # noqa: E402
from workflow import stage_contract as SC  # noqa: E402


def _touch(path, content="x"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _episode(tmp, *, cut=False):
    ep = Path(tmp) / "ep"
    _touch(ep / "script" / "narration.md", "One line.\n")
    _touch(ep / "script" / "chapters.json", '{"chapters": []}')
    _touch(ep / "script" / "claims.json", '{}')
    _touch(ep / "research" / "sources.md", "")
    _touch(ep / "episode.json", json.dumps({"slug": "ep"}))
    _touch(ep / "vo" / "manifest.json", json.dumps({
        "sampleRate": 22050, "totalSamples": 22050,
        "utterances": [{"id": "u001", "file": "u001.wav", "samples": 11025, "startSample": 0},
                       {"id": "u002", "file": "u002.wav", "samples": 11025, "startSample": 11025}]}))
    if cut:
        # Authored shape: resolve() places each shot on the film clock and works out its lines.
        _touch(ep / "cut.json", json.dumps({"fps": 30, "tail": 0.0, "shots": [
            {"id": "s01", "start_anchor": "line:u001",
             "source": {"kind": "3d", "name": "beat-01"}},
            {"id": "s02", "start_anchor": "line:u002",
             "source": {"kind": "3d", "name": "beat-01"}}]}))
    else:
        _touch(ep / "shots.json", json.dumps({
            "u001": {"kind": "3d", "name": "beat-01"},
            "u002": {"kind": "3d", "name": "beat-01"}}))
    return ep


class Digest(unittest.TestCase):
    def test_two_files_with_the_same_name_in_different_dirs_hash_differently(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = _touch(Path(tmp) / "one" / "claims.json", "aaa")
            b = _touch(Path(tmp) / "two" / "claims.json", "aaa")
            self.assertNotEqual(SC.digest([a]), SC.digest([b]))

    def test_a_missing_input_and_an_empty_input_hash_differently(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "nope.json"
            empty = _touch(Path(tmp) / "empty.json", "")
            self.assertNotEqual(SC.digest([missing]), SC.digest([empty]))


class NarrationCode(unittest.TestCase):
    def test_the_piper_adapter_is_narration_code_for_a_greek_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp)
            adapter = ROOT / "tools" / "narrate_piper.py"  # the real adapter, read-only here
            self.assertTrue(adapter.is_file())
            (ep / "episode.json").write_text(json.dumps({
                "narration": {"adapter": "piper",
                              "interpreter": ".venv-greek-tts/Scripts/python.exe",
                              "script": "tools/narrate_piper.py"}}), encoding="utf-8")
            patterns = SC.code_patterns("narration", ep, ROOT)
            self.assertIn("tools/narrate_piper.py", patterns)
            self.assertIn(adapter, SC.code_of("narration", ROOT, ep))

    def test_a_bad_adapter_is_a_value_error_from_the_library_not_a_system_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp)
            (ep / "episode.json").write_text(json.dumps(
                {"narration": {"adapter": "eleven"}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                EP.narration_spec(ep, ROOT)
            with self.assertRaises(SystemExit):
                M.narration_spec(ep)


class StaleOutputs(unittest.TestCase):
    def test_an_output_older_than_its_input_reopens_the_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp)
            _touch(ep / "qc" / "script-qc.json", "{}")
            old = time.time() - 100
            os.utime(ep / "qc" / "script-qc.json", (old, old))
            self.assertIsNotNone(SC.outputs_older_than_inputs("script", ep, ROOT, lang="el"))
            state = {"script": {"inputs": M.digest(M.inputs_of("script", ep, "el")),
                                "finished": "now"}}
            self.assertEqual(M.status("script", ep, state, False, "el")[0], "run")
            self.assertIn("older than inputs", M.status("script", ep, state, False, "el")[1])

    def test_a_fresh_output_stays_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp)
            _touch(ep / "qc" / "script-qc.json", "{}")
            state = {"script": {"inputs": M.digest(M.inputs_of("script", ep, "el")),
                                "finished": "now"}}
            self.assertEqual(M.status("script", ep, state, False, "el")[0], "done")

    def test_a_record_without_a_digest_is_not_trusted(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp)
            _touch(ep / "qc" / "script-qc.json", "{}")
            self.assertEqual(M.status("script", ep, {"script": {"finished": "then"}}, False, "el"),
                             ("run", "no recorded digest"))


class Coverage(unittest.TestCase):
    def test_a_cut_episode_is_judged_on_its_shots_lines_not_on_shot_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp, cut=True)
            shot_map = EP.cut_shots(ep, "el")
            self.assertEqual(set(shot_map), {"s01", "s02"})  # keys are shot ids, not utterances
            EP.require_coverage(ep, shot_map, ["u001", "u002"], "el")  # must not raise

    def test_a_cut_episode_with_an_uncovered_utterance_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp, cut=True)
            with self.assertRaises(ValueError) as caught:
                EP.require_coverage(ep, EP.cut_shots(ep, "el"), ["u001", "u002", "u003"], "el")
            self.assertIn("u003", str(caught.exception))

    def test_a_cut_shot_playing_over_no_line_is_an_orphan(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp, cut=True)
            # The published resolved cut is read as-is, so an orphan is declared there, not
            # derived: s02 covers no line at all.
            _touch(ep / "cut.resolved.json", json.dumps({"shots": [
                {"id": "s01", "start": 0.0, "end": 0.5,
                 "source": {"kind": "3d", "name": "beat-01"}, "lines": ["u001"]},
                {"id": "s02", "start": 0.5, "end": 1.0,
                 "source": {"kind": "3d", "name": "beat-01"}, "lines": []}]}))
            with self.assertRaises(ValueError) as caught:
                EP.require_coverage(ep, EP.cut_shots(ep, "el"), ["u001", "u002"], "el")
            self.assertIn("s02", str(caught.exception))

    def test_a_legacy_episode_is_judged_exactly_as_before(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = _episode(tmp)
            EP.require_coverage(ep, EP.shots(ep, json.loads((ROOT / "workflow" / "style.json").read_text(encoding="utf-8")), "el"),
                                ["u001", "u002"], "el")
            with self.assertRaises(ValueError):
                EP.require_coverage(ep, {"u001": ("3d", "beat-01")}, ["u001", "u002"], "el")


class ContractCompleteness(unittest.TestCase):
    def test_every_stage_is_declared_in_every_table(self):
        for stage in SC.STAGES:
            with self.subTest(stage=stage):
                self.assertIn(stage, SC.CODE)
                entry = SC.contract(stage)
                self.assertTrue(entry["gates"], stage)
                self.assertTrue(entry["reads"])
                self.assertTrue(entry["writes"])

    def test_the_orchestrator_and_the_contract_agree(self):
        self.assertEqual(M.STAGES, SC.STAGES)
        self.assertEqual(M.CODE, SC.CODE)


if __name__ == "__main__":
    unittest.main()
