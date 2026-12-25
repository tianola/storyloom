"""Bilingual episodes: --lang el/en through script QC, narration, captions and planning.

The Greek run must be byte-identical in behaviour to before (same files, same gates, only the
story metrics now measure Greek with Greek word lists); the English run reads the -en files,
measures with the English lists, and checks the English voice, manifest and captions.
"""
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import captions as C  # noqa: E402
import make_episode as M  # noqa: E402
import narrate_piper as NP  # noqa: E402
import qc_script as Q  # noqa: E402
import word_marks as WM  # noqa: E402
from speech_numbers import find_digits, speak_english, spell_number, spell_out_numbers  # noqa: E402

EPISODE = ROOT / "work" / "canada-ai-cyber"

SOURCES = ("# Sources\n\n| Claim ID | Exact claim | Source URL | Publisher | Publication date | Source tier | Supporting quotation | Verification status |\n"
           "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
           "| c1 | a fact | https://example.org/a | Example | 2024-01-01 | 1 | quote | verified |\n")


def episode(lines, lang="el", claims=None, chapters=None, story=None, sources=SOURCES):
    """A minimal episode in `lang`: narration.md (or narration-en.md) plus sources and claims."""
    tmp = tempfile.TemporaryDirectory()
    ep = Path(tmp.name)
    (ep / "script").mkdir()
    (ep / "research").mkdir()
    name = "narration-en.md" if lang == "en" else "narration.md"
    (ep / "script" / name).write_text("\n".join(lines), encoding="utf-8")
    (ep / "research" / "sources.md").write_text(sources, encoding="utf-8")
    claims = claims if claims is not None else {f"u{i:03d}": ["c1"] for i in range(1, len(lines) + 1)}
    (ep / "script" / "claims.json").write_text(json.dumps(claims), encoding="utf-8")
    if chapters is not None:
        cname = "chapters-en.json" if lang == "en" else "chapters.json"
        (ep / "script" / cname).write_text(json.dumps({"chapters": chapters}), encoding="utf-8")
    if story is not None:
        sname = "story-en.json" if lang == "en" else "story.json"
        (ep / "script" / sname).write_text(json.dumps(story), encoding="utf-8")
    return tmp, ep


def errors(report):
    return {(f["rule"], f["line"]) for f in report["findings"] if f["severity"] == "error"}


def warns(report):
    return {(f["rule"], f["line"]) for f in report["findings"] if f["severity"] == "warn"}


def tone(path, seconds=1.0, rate=22050):
    samples = (np.sin(2 * np.pi * 200 * np.arange(int(rate * seconds)) / rate) * 0.5 * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return len(samples)


class LanguageConfig(unittest.TestCase):
    def test_voices_are_piper_and_the_english_one_is_free(self):
        cfg = Q.load_language()
        self.assertEqual(cfg["default"], "en")
        self.assertEqual(cfg["voices"]["el"]["name"], "el_GR-rapunzelina-medium")
        self.assertEqual(cfg["voices"]["en"]["name"], "en_US-lessac-medium")
        self.assertEqual(cfg["voices"]["en"]["engine"], "piper")
        self.assertIn("huggingface.co/rhasspy/piper-voices", cfg["voices"]["en"]["install"])
        self.assertIn("free", cfg["voices"]["en"]["install"].lower())
        self.assertEqual(cfg["voices"]["el"]["sample_rate"], cfg["voices"]["en"]["sample_rate"])

    def test_the_greek_rate_is_the_measured_one(self):
        self.assertAlmostEqual(Q.load_language()["voices"]["el"]["words_per_second"], 1122 / 469.84, places=2)


class SpeechNumbers(unittest.TestCase):
    def test_english_spelling(self):
        self.assertEqual(spell_out_numbers("125,000 documents", "en"), "one hundred twenty-five thousand documents")
        self.assertEqual(spell_out_numbers("4,600 people", "en"), "four thousand six hundred people")
        self.assertEqual(spell_out_numbers("2026", "en"), "two thousand twenty-six")
        self.assertEqual(spell_out_numbers("3.5 seconds", "en"), "three point five seconds")
        self.assertEqual(spell_out_numbers("25%", "en"), "twenty-five percent")
        self.assertEqual(spell_number("21st", "en"), "twenty-first")
        self.assertEqual(spell_number("100th", "en"), "one hundredth")
        self.assertEqual(find_digits("no digits here"), [])
        self.assertEqual(find_digits("it cost 40,000 in 1993"), ["40,000", "1993"])

    def test_digits_become_the_words_a_person_says(self):
        for written, said in (("since the 1940s", "since the nineteen forties"),
                              ("in 1905, 1900 and 2021", "in nineteen oh five, nineteen hundred and twenty twenty-one"),
                              ("$3.5 million or $1", "three point five million dollars or one dollar"),
                              ("1,940 of them at 3:40", "one thousand nine hundred forty of them at 3:40")):
            self.assertEqual(speak_english(written), said)

    def test_greek_spelling_matches_the_script(self):
        self.assertEqual(spell_out_numbers("125000", "el"), "εκατόν είκοσι πέντε χιλιάδες")
        self.assertEqual(spell_out_numbers("4600", "el"), "τέσσερις χιλιάδες εξακόσια")
        self.assertEqual(spell_number("42", "el"), "σαράντα δύο")

    def test_the_gate_names_the_spelling_when_a_line_has_digits(self):
        tmp, ep = episode(["It cost 125,000 dollars."], lang="en", claims={"u001": "framing"})
        with tmp:
            report = Q.check(ep, lang="en")
        speech = [f for f in report["findings"] if f["rule"] == "speech" and f["severity"] == "error"]
        self.assertTrue(speech)
        self.assertIn("one hundred twenty-five thousand", speech[0]["message"])


class GreekMeasurement(unittest.TestCase):
    def test_the_greek_question_mark_splits_sentences_and_counts_a_question(self):
        lines = ["Τότε τι αλλάζει η τεχνητή νοημοσύνη; Ας δούμε μια επίθεση σαν αλυσίδα εργασιών."]
        self.assertEqual(len(Q.sentence_re("el").split(lines[0])), 2)
        self.assertTrue(Q.is_question("Τότε τι αλλάζει;", "el"))
        self.assertFalse(Q.is_question("Τότε τι αλλάζει;", "en"))

    def test_greek_turns_and_numbers_are_measured_not_zero(self):
        report = Q.check(EPISODE, lang="el")
        self.assertEqual(report["stats"]["language"], "el")
        self.assertGreater(report["stats"]["turns_per_minute"], 1.4)
        self.assertGreater(report["stats"]["numeric_share"], 0.0)
        self.assertEqual(report["stats"]["numeric_share"], 0.101)

    def test_greek_articles_are_not_numbers(self):
        # μια/ένα are the indefinite article as often as the number one; counting them put 35%
        # of the sentences in the numeric bucket.
        self.assertFalse(Q.number_re("el").search("Μια χώρα."))
        self.assertTrue(Q.number_re("el").search("εκατόν είκοσι πέντε χιλιάδες έγγραφα."))


class LanguageConsistency(unittest.TestCase):
    def test_greek_letters_in_an_english_line_error(self):
        tmp, ep = episode(["A breach affected the Καναδά system."], lang="en", claims={"u001": "framing"})
        with tmp:
            self.assertIn(("language", "u001"), errors(Q.check(ep, lang="en")))

    def test_an_unlisted_latin_word_in_a_greek_line_errors(self):
        tmp, ep = episode(["Μια παραβίαση στο computer του Καναδά."], claims={"u001": "framing"})
        with tmp:
            report = Q.check(ep, lang="el")
        self.assertIn(("language", "u001"), errors(report))
        self.assertIn("computer", " ".join(f["message"] for f in report["findings"]))

    def test_declared_loanwords_pass_in_greek(self):
        tmp, ep = episode(["Ένα AI χάκαρε το NEXCOL με ένα patch."], claims={"u001": "framing"})
        with tmp:
            report = Q.check(ep, lang="el")
        self.assertNotIn(("language", "u001"), errors(report))

    def test_language_is_detected_when_no_flag_is_given(self):
        tmp, ep = episode(["Hello there friend."], claims={"u001": "framing"})
        with tmp:
            self.assertEqual(Q.check(ep)["stats"]["language"], "en")
        tmp, ep = episode(["Γεια σου φίλε."], claims={"u001": "framing"})
        with tmp:
            self.assertEqual(Q.check(ep)["stats"]["language"], "el")

    def test_detection_is_by_majority_not_by_one_word(self):
        # An English script quoting one Greek name is still English; the consistency gate
        # names the Greek line instead of re-gating the whole script as Greek.
        tmp, ep = episode(["He visited the city of Αθήνα last year.", "The trip was long."],
                          claims={"u001": "framing", "u002": "framing"})
        with tmp:
            report = Q.check(ep)
        self.assertEqual(report["stats"]["language"], "en")
        self.assertIn(("language", "u001"), errors(report))

    def test_a_missing_english_script_is_a_clean_error_not_a_traceback(self):
        tmp, ep = episode(["Μια γραμμή."], claims={"u001": "framing"})
        with tmp:
            report = Q.check(ep, lang="en")
        self.assertIn(("language", None), errors(report))
        self.assertIn("narration-en.md", report["findings"][0]["message"])


class VariantGates(unittest.TestCase):
    def test_the_real_episode_passes_both_languages(self):
        for lang in ("el", "en"):
            with self.subTest(lang=lang):
                report = Q.check(EPISODE, lang=lang)
                self.assertEqual(errors(report), set(), report["findings"][:3])

    def test_a_stale_manifest_errors_and_a_missing_one_only_warns(self):
        lines = ["First line here.", "Second line here."]
        tmp, ep = episode(lines, lang="en", claims={"u001": "framing", "u002": "framing"})
        with tmp:
            self.assertIn(("voice", None), warns(Q.check(ep, lang="en")))
            self.assertNotIn(("voice", None), errors(Q.check(ep, lang="en")))
            (ep / "vo").mkdir()
            manifest = {"sampleRate": 22050, "voice": "en_US-lessac-medium", "totalSamples": 44100,
                        "utterances": [{"id": "u001", "file": "u001-en.wav", "text": "First line here.",
                                        "samples": 22050, "startSample": 0, "endSample": 22050},
                                       {"id": "u002", "file": "u002-en.wav", "text": "STALE TEXT",
                                        "samples": 22050, "startSample": 22050, "endSample": 44100}]}
            (ep / "vo" / "manifest-en.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = Q.check(ep, lang="en")
            self.assertIn(("voice", None), errors(report))
            self.assertTrue(any("predates" in f["message"] for f in report["findings"]))

    def test_estimated_captions_warn_instead_of_passing_silently(self):
        tmp, ep = episode(["First line here."], lang="en", claims={"u001": "framing"})
        with tmp:
            (ep / "vo").mkdir()
            (ep / "vo" / "captions-en.vtt").write_text(
                "WEBVTT\n\nNOTE Estimated timing from word counts, not from audio.\n\n"
                "00:00:00.000 --> 00:00:01.000\nFirst line here.\n", encoding="utf-8")
            report = Q.check(ep, lang="en")
            self.assertIn(("captions", None), warns(report))
            self.assertNotIn(("captions", None), errors(report))

    def test_captions_that_disagree_with_the_script_error(self):
        tmp, ep = episode(["First line here."], lang="en", claims={"u001": "framing"})
        with tmp:
            (ep / "vo").mkdir()
            (ep / "vo" / "captions-en.vtt").write_text(
                "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nCompletely different words.\n", encoding="utf-8")
            self.assertIn(("captions", None), errors(Q.check(ep, lang="en")))

    def test_english_turns_count_though(self):
        # u019's Greek όμως became "though"; the old English list had no word for it.
        self.assertIn("though", Q.lang_value("turn_words", "en"))


class NarratePiper(unittest.TestCase):
    def test_voice_paths_come_from_the_config(self):
        name, model, config = NP.model_paths("el")
        self.assertEqual(name, "el_GR-rapunzelina-medium")
        self.assertTrue(str(model).replace("\\", "/").endswith("models/piper/el_GR-rapunzelina-medium/el_GR-rapunzelina-medium.onnx"))
        self.assertTrue(str(config).endswith(".onnx.json"))
        name, model, _ = NP.model_paths("en")
        self.assertEqual(name, "en_US-lessac-medium")
        self.assertTrue(str(model).replace("\\", "/").endswith("models/piper/en_US-lessac-medium/en_US-lessac-medium.onnx"))
        with self.assertRaises(SystemExit):
            NP.model_paths("fr")

    def test_a_missing_model_fails_with_the_install_command(self):
        # Isolated fake repo root: on the production PC the model exists, so pointing
        # at the real ROOT would test the machine, not the missing-model message.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "workflow").mkdir()
            (root / "workflow" / "language.json").write_text(
                (NP.ROOT / "workflow" / "language.json").read_text(encoding="utf-8"),
                encoding="utf-8")
            ep = root / "ep"
            (ep / "script").mkdir(parents=True)
            real_root = NP.ROOT
            NP.ROOT = root
            try:
                with self.assertRaises(SystemExit) as cm:
                    NP.main(["--episode", str(ep), "--lang", "en"])
            finally:
                NP.ROOT = real_root
        self.assertIn("en_US-lessac-medium", str(cm.exception))
        self.assertIn("huggingface.co", str(cm.exception))

    def test_a_request_naming_the_wrong_voice_is_refused(self):
        # voice_for resolves models under the module ROOT, so the fake model lives in a fake
        # repo root with a minimal language.json pointing at it.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "workflow").mkdir()
            (root / "workflow" / "language.json").write_text(json.dumps(
                {"voices": {"en": {"name": "en_US-lessac-medium",
                                   "model_dir": "models/piper/en_US-lessac-medium",
                                   "sample_rate": 22050}}}), encoding="utf-8")
            model_dir = root / "models" / "piper" / "en_US-lessac-medium"
            model_dir.mkdir(parents=True)
            (model_dir / "en_US-lessac-medium.onnx").write_bytes(b"")
            (model_dir / "en_US-lessac-medium.onnx.json").write_text("{}", encoding="utf-8")
            ep = root / "ep"
            (ep / "script").mkdir(parents=True)
            (ep / "vo").mkdir()
            (ep / "script" / "narration-request-en.json").write_text(
                json.dumps({"voice": "el_GR-rapunzelina-medium",
                            "utterances": [{"id": "u001", "text": "Hello."}]}), encoding="utf-8")
            real_root = NP.ROOT
            NP.ROOT = root
            try:
                with self.assertRaises(SystemExit) as cm:
                    NP.main(["--episode", str(ep), "--lang", "en"])
            finally:
                NP.ROOT = real_root
        self.assertIn("el_GR-rapunzelina-medium", str(cm.exception))


class CaptionsLang(unittest.TestCase):
    def _episode_with_audio(self, tmp, lang="en"):
        ep = Path(tmp.name)
        (ep / "script").mkdir()
        (ep / "vo").mkdir()
        lines = ["First line here.", "Second line here."]
        name = "narration-en.md" if lang == "en" else "narration.md"
        (ep / "script" / name).write_text("\n".join(lines), encoding="utf-8")
        utterances, cursor = [], 0
        for i, text in enumerate(lines, 1):
            n = tone(ep / "vo" / f"u{i:03d}-en.wav" if lang == "en" else ep / "vo" / f"u{i:03d}.wav")
            utterances.append({"id": f"u{i:03d}", "file": f"u{i:03d}-en.wav" if lang == "en" else f"u{i:03d}.wav",
                               "text": text, "samples": n, "startSample": cursor, "endSample": cursor + n})
            cursor += n
        manifest = {"sampleRate": 22050, "voice": "en_US-lessac-medium", "utterances": utterances,
                    "totalSamples": cursor}
        (ep / "vo" / ("manifest-en.json" if lang == "en" else "manifest.json")).write_text(
            json.dumps(manifest), encoding="utf-8")
        (ep / "shots.json").write_text(json.dumps(
            {f"u{i:03d}": {"kind": "3d", "name": "beat-01"} for i in (1, 2)}), encoding="utf-8")
        return ep

    def test_write_all_writes_the_en_files_and_leaves_greek_alone(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = tempfile.TemporaryDirectory()
            ep = self._episode_with_audio(tmp, lang="en")
            srt = C.write_all(ep, lang="en")
            self.assertEqual(srt.name, "captions-en.srt")
            self.assertTrue((ep / "vo" / "captions-en.vtt").is_file())
            self.assertTrue((ep / "vo" / "words-en.json").is_file())
            self.assertTrue((ep / "word_timing-en.json").is_file())
            self.assertFalse((ep / "vo" / "captions.srt").exists())
            self.assertFalse((ep / "vo" / "words.json").exists())
            vtt = (ep / "vo" / "captions-en.vtt").read_text(encoding="utf-8")
            self.assertIn("First line here", vtt)
            tmp.cleanup()

    def test_the_soft_stream_tag_follows_the_language(self):
        self.assertEqual(C.caption_language_tag("el"), "ell")
        self.assertEqual(C.caption_language_tag("en"), "eng")

    def test_a_missing_manifest_is_a_clean_error(self):
        with tempfile.TemporaryDirectory() as t:
            ep = Path(t)
            (ep / "script").mkdir()
            (ep / "vo").mkdir()
            with self.assertRaises(SystemExit) as cm:
                C.word_timings(ep, lang="en")
        self.assertIn("manifest-en.json", str(cm.exception))


class WordMarksLang(unittest.TestCase):
    def test_a_missing_request_is_a_clean_error(self):
        with tempfile.TemporaryDirectory() as t:
            ep = Path(t)
            (ep / "script").mkdir()
            with self.assertRaises(SystemExit) as cm:
                WM.build(ep, Path("/nonexistent/kokoro-v1.0.onnx"), Path("/nonexistent/voices.bin"),
                         lang="en")
        self.assertIn("narration-request-en.json", str(cm.exception))

    def test_piper_voices_are_skipped_with_a_note_not_a_crash(self):
        with tempfile.TemporaryDirectory() as t:
            ep = Path(t)
            (ep / "script").mkdir()
            (ep / "vo").mkdir()
            (ep / "script" / "narration-request-en.json").write_text(
                json.dumps({"voice": "en_US-lessac-medium",
                            "utterances": [{"id": "u001", "text": "Hello."}]}), encoding="utf-8")
            log = []
            marks = WM.build(ep, Path("/nonexistent/kokoro-v1.0.onnx"), Path("/nonexistent/voices.bin"),
                             log=log.append, lang="en")
            self.assertEqual(marks, {})
            self.assertFalse((ep / "vo" / "word_marks-en.json").exists())
            self.assertTrue(any("Piper voice" in line for line in log))


class MakeEpisodeLang(unittest.TestCase):
    def test_the_english_request_names_the_english_voice_and_files(self):
        req = M.narration_request(EPISODE, "en")
        self.assertEqual(req["voice"], "en_US-lessac-medium")
        self.assertEqual(len(req["utterances"]), 34)
        self.assertEqual(req["utterances"][0]["file"], "u001-en.wav")
        self.assertEqual(req["utterances"][0]["text"],
                         (EPISODE / "script" / "narration-en.md").read_text(encoding="utf-8").splitlines()[0])

    def test_the_greek_request_is_unchanged(self):
        req = M.narration_request(EPISODE, "el")
        old = json.loads((EPISODE / "script" / "narration-request.json").read_text(encoding="utf-8"))
        self.assertEqual(req, old)

    def test_stage_commands_carry_lang(self):
        import argparse
        args = argparse.Namespace(lang="en", models=str(ROOT / "models" / "kokoro"),
                                  ask_cmd=None, ask_api=False, replan=False)
        cmds = M.commands("script", EPISODE, args)
        self.assertIn("--lang", cmds[0])
        self.assertIn("en", cmds[0])
        cmds = M.commands("captions", EPISODE, args)
        self.assertTrue(all("--lang" in c and "en" in c for c in cmds))

    def test_the_narration_code_digest_covers_the_piper_adapter(self):
        # The stage contract covers the adapter episode-aware (workflow/stage_contract.py
        # code_patterns appends the episode's declared narration script), not in the static
        # CODE table: a Kokoro episode's digest must not change when the Piper adapter does.
        # canada-ai-cyber declares Piper, so its narration code must include the adapter.
        self.assertIn("tools/narrate_piper.py", M.SC.code_patterns("narration", EPISODE, ROOT))
        self.assertIn(ROOT / "tools" / "narrate_piper.py", M.SC.code_of("narration", ROOT, EPISODE))

    def test_inputs_differ_by_language(self):
        self.assertNotEqual(M.inputs_of("script", EPISODE, "el"), M.inputs_of("script", EPISODE, "en"))
        self.assertNotEqual(M.inputs_of("narration", EPISODE, "el"), M.inputs_of("narration", EPISODE, "en"))


class EnglishDefault(unittest.TestCase):
    """The flipped default, pinned: a bare check gates English, and the report
    filename follows the language actually gated, not the flag."""

    def test_default_is_english(self):
        self.assertEqual(Q.load_language()["default"], "en")

    def test_a_bare_check_on_an_episode_with_narration_en_gates_english(self):
        tmp, ep = episode(["First line here.", "Second line here."], lang="en",
                          claims={"u001": "framing", "u002": "framing"})
        with tmp:
            report = Q.check(ep)
        self.assertEqual(report["stats"]["language"], "en")

    def test_the_report_filename_follows_the_resolved_language(self):
        tmp, ep = episode(["First line here.", "Second line here."], lang="en",
                          claims={"u001": "framing", "u002": "framing"})
        with tmp:
            Q.main(["--episode", str(ep)])
            self.assertTrue((ep / "qc" / "script-qc-en.json").is_file())
            self.assertFalse((ep / "qc" / "script-qc.json").exists())
            self.assertEqual(
                json.loads((ep / "qc" / "script-qc-en.json").read_text(encoding="utf-8"))
                ["stats"]["language"], "en")
        tmp, ep = episode(["Μια γραμμή εδώ.", "Δεύτερη γραμμή εδώ."],
                          claims={"u001": "framing", "u002": "framing"})
        with tmp:
            Q.main(["--episode", str(ep)])
            self.assertTrue((ep / "qc" / "script-qc.json").is_file())
            self.assertFalse((ep / "qc" / "script-qc-en.json").exists())
            self.assertEqual(
                json.loads((ep / "qc" / "script-qc.json").read_text(encoding="utf-8"))
                ["stats"]["language"], "el")


if __name__ == "__main__":
    unittest.main()
