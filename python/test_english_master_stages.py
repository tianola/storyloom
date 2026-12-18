"""The English-master downstream chain, end to end on synthetic episodes.

Every stage resolves its per-language files through `workflow/episode.py` helpers, and
English is the default: a bare call reads the `-en` artefacts and writes the `-en`
outputs, and `--lang el` (or `lang="el"`) reads and writes the plain Greek names. The
Greek fixtures live in the per-tool test files; this file pins the cross-cutting shape —
the same episode, planned, cut, finished, lip-synced and gated in both languages, with
nothing leaking from one language into the other.
"""
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import assemble_episode  # noqa: E402
import audio_finish as A  # noqa: E402
import captions  # noqa: E402
import lip_sync as L  # noqa: E402
import plan_shots as P  # noqa: E402
import plan_storyboard as PS  # noqa: E402
import qc_episode  # noqa: E402
import qc_render_spec as Q  # noqa: E402
import qc_script as QS  # noqa: E402
import sound_design as S  # noqa: E402
import video_system as V  # noqa: E402
from blender import video_system_apply as VA  # noqa: E402
from edit import assemble as cut_assembly  # noqa: E402
from edit import cutlist, to_cut  # noqa: E402
from workflow import gates  # noqa: E402
from workflow.config import style_contract  # noqa: E402

CONTRACT = style_contract(ROOT)
FPS = int(CONTRACT["canvas"]["fps"])
RATE = 8000


def write_wav(path, seconds, freq=220.0):
    t = np.arange(int(seconds * RATE))
    samples = (0.2 * np.sin(2 * np.pi * freq * t / RATE)).astype(np.float32)
    A.write_wav(path, RATE, samples)


def manifest_en(*seconds):
    utterances, start = [], 0
    for i, s in enumerate(seconds, start=1):
        samples = int(s * RATE)
        utterances.append({"id": f"u{i:03d}", "file": f"u{i:03d}.wav", "samples": samples,
                           "startSample": start, "endSample": start + samples, "text": "x"})
        start += samples
    return {"sampleRate": RATE, "utterances": utterances}


def episode_en(tmp, *, with_cut=False):
    """A minimal English episode: manifest-en, shots-en, storyboard-en, lengths-en."""
    ep = Path(tmp) / "ep"
    (ep / "vo").mkdir(parents=True)
    (ep / "vo" / "manifest-en.json").write_text(json.dumps(manifest_en(2.0, 2.0)), encoding="utf-8")
    (ep / "shots-en.json").write_text(json.dumps({
        "u001": {"kind": "3d", "name": "a"}, "u002": {"kind": "3d", "name": "a"}}), encoding="utf-8")
    (ep / "storyboard-en.json").write_text(json.dumps(
        {"beats": {"a": {"scene": "document"}}}), encoding="utf-8")
    (ep / "shot_lengths-en.json").write_text(json.dumps({"a": 4}), encoding="utf-8")
    if with_cut:
        cut = {"schema": "cutlist/1", "fps": FPS, "duration": 4.0, "shots": [
            {"id": "s01", "start": 0.0, "end": 2.0, "lines": ["u001"],
             "source": {"kind": "3d", "name": "a", "in": 0.0},
             "transition_in": {"type": "cut", "dur": 0.0}, "overlays": [],
             "provenance": "reconstruction"},
            {"id": "s02", "start": 2.0, "end": 4.0, "lines": ["u002"],
             "source": {"kind": "3d", "name": "a", "in": 2.0},
             "transition_in": {"type": "cut", "dur": 0.0}, "overlays": [],
             "provenance": "reconstruction"}]}
        (ep / "cut-en.resolved.json").write_text(json.dumps(cut), encoding="utf-8")
        # the authored cut as well: resolved_cut() only trusts a resolved cut that
        # has its authored cut beside it
        to_cut.convert(ep, fps=FPS, install=True, contract=CONTRACT)
    return ep


class DefaultsAreEnglish(unittest.TestCase):
    def test_load_manifest_reads_manifest_en_without_a_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp)
            self.assertEqual(len(assemble_episode.load_manifest(ep)["utterances"]), 2)
            self.assertFalse((ep / "vo" / "manifest.json").exists())

    def test_episode_cut_reads_cut_en_without_a_flag_and_ignores_the_greek_cut(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp, with_cut=True)   # a real authored cut-en.json is installed
            self.assertIsNotNone(cutlist.episode_cut(ep))
            self.assertIsNone(cutlist.episode_cut(ep, lang="el"))
            self.assertIsNotNone(cutlist.episode_cut(ep, lang="en"))

    def test_a_greek_cut_is_invisible_to_the_default_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            (ep / "vo").mkdir(parents=True)
            (ep / "vo" / "manifest.json").write_text(json.dumps(manifest_en(2.0)), encoding="utf-8")
            (ep / "shots.json").write_text(json.dumps(
                {"u001": {"kind": "3d", "name": "a"}}), encoding="utf-8")
            to_cut.convert(ep, fps=FPS, install=True, contract=CONTRACT, lang="el")
            self.assertIsNone(cutlist.episode_cut(ep))
            self.assertIsNotNone(cutlist.episode_cut(ep, lang="el"))

    def test_the_gate_reads_the_en_timeline_manifest_and_cuts(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp, with_cut=True)
            shots = qc_episode.load_timeline(ep)
            self.assertEqual([(s.id, s.start, s.duration) for s in shots],
                             [("s01", 0.0, 2.0), ("s02", 2.0, 2.0)])
            self.assertEqual(qc_episode.manifest_ids(ep), ["u001", "u002"])
            self.assertEqual(qc_episode.known_cuts(ep), [2.0])

    def test_asr_wer_selects_the_manifest_for_the_lang_flag(self):
        """The model is stubbed — faster-whisper is not installed in this venv — so the
        run proves which manifest was read: the English run reports u001, the Greek
        run reports u002, and neither touches the other language's files."""
        import contextlib
        import io
        import types
        import asr_wer

        class Segment:
            def __init__(self, text):
                self.text = text

        class StubModel:
            def __init__(self, *a, **kw):
                pass

            def transcribe(self, pcm, language="en", beam_size=1):
                return [Segment("hello world")], None

        stub = types.ModuleType("faster_whisper")
        stub.WhisperModel = StubModel
        sys.modules["faster_whisper"] = stub
        self.addCleanup(sys.modules.pop, "faster_whisper", None)
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            (ep / "vo").mkdir(parents=True)
            man = manifest_en(1.0)
            man["utterances"][0]["text"] = "hello world"
            (ep / "vo" / "manifest-en.json").write_text(json.dumps(man), encoding="utf-8")
            write_wav(ep / "vo" / "u001.wav", 1.0)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(asr_wer.main([str(ep)]), 0)
            self.assertIn("u001", out.getvalue())
            self.assertIn("overall WER = 0.000", out.getvalue())
            man_el = manifest_en(1.0)
            man_el["utterances"][0]["id"] = "u002"
            man_el["utterances"][0]["file"] = "u002.wav"
            man_el["utterances"][0]["text"] = "hello world"
            (ep / "vo" / "manifest.json").write_text(json.dumps(man_el), encoding="utf-8")
            write_wav(ep / "vo" / "u002.wav", 1.0)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(asr_wer.main(["--lang", "el", str(ep)]), 0)
            self.assertIn("u002", out.getvalue())
            self.assertNotIn("u001", out.getvalue())


class OneEpisodeBothLanguages(unittest.TestCase):
    def test_plan_shots_then_the_spec_check_agree_in_each_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            (ep / "vo").mkdir(parents=True)
            (ep / "script").mkdir()
            for lang, suffix in (("en", "-en"), ("el", "")):
                (ep / "script" / f"narration{suffix}.md").write_text(
                    "line one about nothing\nline two about nothing\n", encoding="utf-8")
                (ep / "vo" / f"manifest{suffix}.json").write_text(
                    json.dumps(manifest_en(2.0, 2.0)), encoding="utf-8")
                self.assertEqual(P.main(["--episode", str(ep), "--lang", lang]), 0)
                board = {"beats": {"beat-01": {"scene": "document"},
                                   "beat-02": {"scene": "flow-diagram"}}}
                (ep / f"storyboard{suffix}.json").write_text(json.dumps(board), encoding="utf-8")
                (ep / f"shot_lengths{suffix}.json").write_text(
                    json.dumps({"beat-01": 2.0, "beat-02": 2.0}), encoding="utf-8")
                self.assertEqual(V.main(["--episode", str(ep), "--lang", lang, "--out"]), 0)
                errors, _ = PS.spec_check(ep, lang=lang)
                self.assertEqual(errors, [])
                beats = PS.beats_of(ep, lang=lang)
                # both 2 s lines sit in one 14 s beat, so the shot table has one beat
                self.assertEqual([b["name"] for b in beats], ["beat-01"])
            self.assertTrue((ep / "shots-en.json").is_file())
            self.assertTrue((ep / "shots.json").is_file())
            self.assertTrue((ep / "video-system-spec-en.json").is_file())
            self.assertTrue((ep / "video-system-spec.json").is_file())

    def test_finish_voice_writes_the_levelling_for_the_language_it_finished(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp)
            for uid in ("u001", "u002"):
                write_wav(ep / "vo" / f"{uid}.wav", 2.0)
            manifest = json.loads((ep / "vo" / "manifest-en.json").read_text(encoding="utf-8"))
            shots = json.loads((ep / "shots-en.json").read_text(encoding="utf-8"))
            path, report = A.finish_voice(ep, manifest, shots)
            self.assertTrue(path.is_file())
            self.assertTrue((ep / "vo" / "levelling-en.json").is_file())
            self.assertFalse((ep / "vo" / "levelling.json").exists())
            self.assertIn("_sound", report)   # the full design ran: storyboard-en.json exists

    def test_lip_sync_writes_mouth_timing_en_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp)
            for uid in ("u001", "u002"):
                with wave.open(str(ep / "vo" / f"{uid}.wav"), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(RATE)
                    w.writeframes(b"\x00\x00" * int(2.0 * RATE))
            marks = {"u001": {"wav": "x", "text": "Hello.", "words": [["Hello.", 0.0, 0.4]],
                              "phones": [["h", 0.0, 0.1], ["a", 0.1, 0.2]]},
                     "u002": {"wav": "x", "text": "World.", "words": [["World.", 0.0, 0.4]],
                              "phones": [["w", 0.0, 0.1], ["a", 0.1, 0.2]]}}
            (ep / "vo" / "word_marks-en.json").write_text(json.dumps(marks), encoding="utf-8")
            out = L.build(ep, log=lambda *_: None)
            self.assertEqual(sorted(out), ["a"])
            self.assertTrue((ep / "mouth_timing-en.json").is_file())
            self.assertFalse((ep / "mouth_timing.json").exists())

    def test_sound_design_reads_the_en_storyboard_and_shots(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp)
            ev = S.plan_events(ep)
            self.assertEqual(ev["cuts"], [])
            self.assertEqual([r for _, _, r in ev["rooms"]], ["room"])

    def test_to_cut_and_the_render_spec_gate_agree_on_the_en_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp)
            out, _ = to_cut.convert(ep, fps=FPS, contract=CONTRACT)
            self.assertEqual(out.name, "cut-en.from-shots.json")
            # the render-spec gate on the same -en artefacts: fresh spec, one fake
            # render with its sidecar, one mid still — application passes.
            renders = ep / "renders" / "3d-en"
            renders.mkdir(parents=True)
            self.assertEqual(V.main(["--episode", str(ep), "--out"]), 0)
            plan = VA.render_plan(ep)
            self.assertEqual(plan["lang"], "en")
            (renders / "a.mp4").write_bytes(b"\0")
            record = VA.apply_record(plan, plan["beats"]["a"],
                                     {"mode": "render", "cut_applied": plan["beats"]["a"]["cut"],
                                      "camera_move_applied": plan["beats"]["a"]["camera_move"],
                                      "governed_travels": []})
            (renders / "a.video-system.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
            Image.new("RGB", (64, 36), (20, 20, 20)).save(str(renders / "a-mid.png"))
            findings, report = Q.check_episode(ep)
            self.assertEqual([f for f in findings if f["code"] != "no_reference"], [])
            self.assertEqual(report["lang"], "en")


class GatesStillMeanTheSameThing(unittest.TestCase):
    def test_the_registry_names_the_per_language_files(self):
        for gate_id, name in (("narration-manifest", "manifest[-en].json"),
                              ("caption-coverage", "word_timing[-en].json"),
                              ("lengths-match", "shot_lengths[-en].json"),
                              ("storyboard-valid", "storyboard[-en].json"),
                              ("beat-renders-present", "renders/3d[-en]/"),
                              ("master_stale", "manifest[-en].json"),
                              ("shot_map_missing", "shots[-en].json")):
            self.assertIn(name, gates.GATES[gate_id]["checks"], gate_id)

    def test_no_gate_changed_id_severity_or_status_for_the_language(self):
        self.assertEqual(gates.validate(), [])
        self.assertEqual(gates.gate("master_stale")["severity"], "error")
        self.assertEqual(gates.gate("master_stale")["status"], "added")
        self.assertEqual(gates.gate("beat-renders-present")["severity"], "error")
        self.assertEqual(gates.gate("framing-reports")["severity"], "warn")


class CutAssemblyIsPerLanguage(unittest.TestCase):
    """tools/edit/assemble.py resolves, publishes and lengths the cut of the language asked for.

    This was the last gap the downstream workstream flagged: assemble_cut threaded `lang`
    everywhere except the cut-list reader, so a cut-list episode assembled its Greek cut
    whatever `--lang` said. These tests pin the reader itself, in both languages.
    """

    def test_the_english_cut_resolves_publishes_and_lengths_in_en_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = episode_en(tmp, with_cut=True)
            manifest = manifest_en(2.0, 2.0)
            resolved = cut_assembly.resolve_episode(ep, manifest, CONTRACT, "en")
            self.assertEqual(len(resolved["shots"]), 2)
            path = cut_assembly.publish(ep, resolved, "en")
            self.assertEqual(path, ep / "cut-en.resolved.json")
            self.assertFalse((ep / "cut.resolved.json").exists())
            lengths = cut_assembly.write_lengths(ep, resolved, "en")
            self.assertEqual(lengths, {"a": 4})
            self.assertTrue((ep / "shot_lengths-en.json").is_file())
            self.assertFalse((ep / "shot_lengths.json").exists())
            board = json.loads((ep / "storyboard-en.json").read_text(encoding="utf-8"))
            self.assertIn("shots", board["beats"]["a"])
            self.assertFalse((ep / "storyboard.json").exists())

    def test_the_greek_cut_resolves_publishes_and_lengths_in_plain_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            (ep / "vo").mkdir(parents=True)
            (ep / "vo" / "manifest.json").write_text(
                json.dumps(manifest_en(2.0, 2.0)), encoding="utf-8")
            (ep / "shots.json").write_text(json.dumps({
                "u001": {"kind": "3d", "name": "a"},
                "u002": {"kind": "3d", "name": "a"}}), encoding="utf-8")
            (ep / "storyboard.json").write_text(json.dumps(
                {"beats": {"a": {"scene": "document"}}}), encoding="utf-8")
            (ep / "shot_lengths.json").write_text(json.dumps({"a": 4}), encoding="utf-8")
            to_cut.convert(ep, fps=FPS, install=True, contract=CONTRACT, lang="el")
            manifest = manifest_en(2.0, 2.0)
            resolved = cut_assembly.resolve_episode(ep, manifest, CONTRACT, "el")
            self.assertEqual(cut_assembly.publish(ep, resolved, "el"), ep / "cut.resolved.json")
            self.assertFalse((ep / "cut-en.resolved.json").exists())
            lengths = cut_assembly.write_lengths(ep, resolved, "el")
            self.assertEqual(lengths, {"a": 4})
            self.assertTrue((ep / "shot_lengths.json").is_file())
            self.assertFalse((ep / "shot_lengths-en.json").exists())
            board = json.loads((ep / "storyboard.json").read_text(encoding="utf-8"))
            self.assertIn("shots", board["beats"]["a"])


class BeatTextsAndWordTimingReadTheLanguageAskedFor(unittest.TestCase):
    """qc_script.beat_texts and captions.beat_word_timing follow `lang`, and fall back to the
    shared Greek shot table when the language has no table of its own yet."""

    def test_beat_texts_prefers_the_en_cut_over_the_en_shots_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            script = {"u001": "Hello world.", "u002": "More words here."}
            (ep / "shots-en.json").write_text(json.dumps({
                "u001": {"kind": "3d", "name": "a"},
                "u002": {"kind": "3d", "name": "a"}}), encoding="utf-8")
            cut = {"fps": FPS, "duration": 4.0, "shots": [
                {"id": "s01", "start": 0.0, "end": 2.0, "lines": ["u001"],
                 "source": {"kind": "3d", "name": "b", "in": 0.0}},
                {"id": "s02", "start": 2.0, "end": 4.0, "lines": ["u002"],
                 "source": {"kind": "3d", "name": "b", "in": 2.0}}]}
            (ep / "cut-en.json").write_text(json.dumps({"fps": FPS}), encoding="utf-8")
            (ep / "cut-en.resolved.json").write_text(json.dumps(cut), encoding="utf-8")
            beats = QS.beat_texts(script, ep, "en")
            self.assertEqual([name for name, _, _ in beats], ["b"])

    def test_beat_texts_falls_back_to_the_greek_table_when_there_is_no_en_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            script = {"u001": "Hello world.", "u002": "More words here."}
            (ep / "shots.json").write_text(json.dumps({
                "u001": {"kind": "3d", "name": "a"},
                "u002": {"kind": "3d", "name": "a"}}), encoding="utf-8")
            beats = QS.beat_texts(script, ep, "en")
            self.assertEqual(beats, [("a", "u001", "Hello world. More words here.")])

    def test_beat_word_timing_reads_the_en_table_and_falls_back_to_the_greek_one(self):
        words = [{"uid": "u001", "word": "Hello", "start": 0.5},
                 {"uid": "u002", "word": "world", "start": 2.5}]
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "shots-en.json").write_text(json.dumps({
                "u001": {"kind": "3d", "name": "a"},
                "u002": {"kind": "3d", "name": "a"}}), encoding="utf-8")
            self.assertEqual(captions.beat_word_timing(ep, words, "en"),
                             {"a": [{"word": "Hello", "start": 0.0, "end": 0.0, "uid": "u001"},
                                    {"word": "world", "start": 2.0, "end": 2.0,
                                     "uid": "u002"}]})
            (ep / "shots-en.json").unlink()
            (ep / "shots.json").write_text(json.dumps({
                "u001": {"kind": "3d", "name": "a"},
                "u002": {"kind": "3d", "name": "a"}}), encoding="utf-8")
            self.assertEqual(captions.beat_word_timing(ep, words, "en"),
                             {"a": [{"word": "Hello", "start": 0.0, "end": 0.0, "uid": "u001"},
                                    {"word": "world", "start": 2.0, "end": 2.0,
                                     "uid": "u002"}]})


class PixelReferencesArePerLanguage(unittest.TestCase):
    """qc_render_spec keeps one approval per language, so an English approval never
    overwrites the Greek one (and vice versa)."""

    def test_the_reference_dir_and_manifest_follow_the_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            (ep / "qc").mkdir(parents=True)
            self.assertEqual(Q.reference_dir(ep, "el"), ep / "qc" / "render-spec-reference")
            self.assertEqual(Q.reference_dir(ep, "en"), ep / "qc" / "render-spec-reference-en")
            for lang, beats in (("el", ["a"]), ("en", ["a", "b"])):
                refdir = Q.reference_dir(ep, lang)
                refdir.mkdir()
                (refdir / Q.MANIFEST).write_text(
                    json.dumps({"lang": lang, "beats": beats}), encoding="utf-8")
            self.assertEqual(Q.load_manifest(ep, "el")["beats"], ["a"])
            self.assertEqual(Q.load_manifest(ep, "en")["beats"], ["a", "b"])
            self.assertEqual(Q.load_manifest(ep, "el")["lang"], "el")
            self.assertEqual(Q.load_manifest(ep, "en")["lang"], "en")


if __name__ == "__main__":
    unittest.main()
