"""English is the default master: one run, one language, -en files by default.

Covers the narration/init/tests workstream of the english-master contract:
workflow/episode.py path helpers, workflow/stage_contract.py per language,
tools/make_episode.py --lang on every stage and per-language state keys,
python/narrate.py's manifest name, workflow/init_episode.py --lang, and
workflow/language.json's default and files map.

Fixtures live under /tmp; the real episode work/canada-ai-cyber is read-only
input. Nothing here renders, synthesises with a real model, or runs a stage.
The video_system --check test belongs to the other workstream, not this file.
"""
import argparse
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "python"))

import make_episode as M  # noqa: E402
import narrate as N  # noqa: E402
from host_double import healthy_host  # noqa: E402
from workflow import episode as EP  # noqa: E402
from workflow import stage_contract as SC  # noqa: E402
from workflow.archive import paths as archive_paths  # noqa: E402
from workflow.config import style_contract  # noqa: E402
from workflow.init_episode import init_episode  # noqa: E402

EPISODE = ROOT / "work" / "canada-ai-cyber"
CONTRACT = style_contract(ROOT)
HOST = healthy_host(ROOT)


def lang_args(lang="en"):
    """The argparse-like namespace tools/make_episode.py commands() reads."""
    return argparse.Namespace(lang=lang, models=str(ROOT / "models" / "kokoro"),
                              ask_cmd=None, ask_api=False, replan=False)


class FakeEngine:
    """Mirrors the kokoro-onnx Kokoro surface used by python/narrate.py."""

    sample_rate = 24000
    voices = ["af_heart", "af_sky", "am_adam"]

    def __init__(self, frames_by_text=None):
        self.frames_by_text = frames_by_text or {}

    def create(self, text, voice, speed=1.0, split_pattern=None):
        frames = self.frames_by_text.get(text, 4800)
        return np.linspace(-0.5, 0.5, frames, dtype=np.float32), 24000


class LangSuffixTests(unittest.TestCase):
    def test_suffix_is_empty_for_greek_and_en_for_english(self):
        self.assertEqual(EP.lang_suffix("el"), "")
        self.assertEqual(EP.lang_suffix("en"), "-en")

    def test_an_unknown_language_is_refused(self):
        for lang in ("fr", "EN", "", "eng"):
            with self.subTest(lang=lang), self.assertRaises(ValueError):
                EP.lang_suffix(lang)


class PathHelperTests(unittest.TestCase):
    """Every per-language path helper, both languages, and the English default.

    A bare call resolves the English file: the default changed with the
    contract, the -en suffix did not.
    """
    EP = Path("/tmp/x/ep-name")

    # helper, English name, Greek name (relative to the episode directory)
    HELPERS = [
        ("manifest_path", "vo/manifest-en.json", "vo/manifest.json"),
        ("storyboard_path", "storyboard-en.json", "storyboard.json"),
        ("segments_dir", "segments-en", "segments"),
        ("shots_path", "shots-en.json", "shots.json"),
        ("shot_lengths_path", "shot_lengths-en.json", "shot_lengths.json"),
        ("word_timing_path", "word_timing-en.json", "word_timing.json"),
        ("mouth_timing_path", "mouth_timing-en.json", "mouth_timing.json"),
        ("cut_path", "cut-en.json", "cut.json"),
        ("resolved_cut_path", "cut-en.resolved.json", "cut.resolved.json"),
        ("graded_path", "video-graded-en.mp4", "video-graded.mp4"),
        ("video_system_spec_path", "video-system-spec-en.json", "video-system-spec.json"),
        ("full_audio_path", "vo/full-audio-en.wav", "vo/full-audio.wav"),
        ("full_audio_with_bed_path", "vo/full-audio-with-bed-en.wav", "vo/full-audio-with-bed.wav"),
        ("levelling_path", "vo/levelling-en.json", "vo/levelling.json"),
        ("qc_report_path", "qc/qc-report-en.json", "qc/qc-report.json"),
        ("master", "ep-name-en.mp4", "ep-name.mp4"),
        ("dist_path", "dist/ep-name-en-broadcast.mp4", "dist/ep-name-broadcast.mp4"),
    ]

    def test_every_helper_in_both_languages_and_the_english_default(self):
        for name, english, greek in self.HELPERS:
            helper = getattr(EP, name)
            with self.subTest(helper=name):
                self.assertEqual(helper(self.EP, "en"), self.EP / english)
                self.assertEqual(helper(self.EP, "el"), self.EP / greek)
                self.assertEqual(helper(self.EP), self.EP / english,
                                 "a bare call is the English file, not the Greek one")

    def test_only_the_3d_render_dir_takes_the_suffix(self):
        for lang, dirname in (("en", "3d-en"), ("el", "3d")):
            with self.subTest(lang=lang):
                self.assertEqual(EP.render_dir(self.EP, "3d", CONTRACT, lang),
                                 self.EP / "renders" / dirname)
        self.assertEqual(EP.render_dir(self.EP, "3d", CONTRACT), self.EP / "renders" / "3d-en")
        for kind in ("archive", "manim", "cards"):
            with self.subTest(kind=kind):
                self.assertEqual(EP.render_dir(self.EP, kind, CONTRACT, "en"),
                                 EP.render_dir(self.EP, kind, CONTRACT, "el"),
                                 "only 3d renders are per language; archive footage is shared")


def shot_table(ep, lang, beats=("beat-01", "beat-02")):
    """A shots table for `lang`: two 3D beats and one archival shot."""
    suffix = "-en" if lang == "en" else ""
    table = {f"u{i:03d}": {"kind": "3d", "name": beat} for i, beat in enumerate(beats, 1)}
    table["u003"] = {"kind": "archive", "name": "clip-a"}
    (ep / f"shots{suffix}.json").write_text(json.dumps(table), encoding="utf-8")
    return table


class ShotTableTests(unittest.TestCase):
    def test_shot_table_is_the_cut_when_one_exists_else_the_shots(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            shot_table(ep, "en")
            shot_table(ep, "el")
            self.assertEqual(EP.shot_table(ep, "en"), "shots-en.json")
            self.assertEqual(EP.shot_table(ep, "el"), "shots.json")
            self.assertEqual(EP.shot_table(ep), "shots-en.json")
            (ep / "cut-en.json").write_text(json.dumps({"shots": []}), encoding="utf-8")
            self.assertEqual(EP.shot_table(ep, "en"), "cut-en.json")
            self.assertEqual(EP.shot_table(ep, "el"), "shots.json")
            (ep / "cut.json").write_text(json.dumps({"shots": []}), encoding="utf-8")
            self.assertEqual(EP.shot_table(ep, "el"), "cut.json")

    def test_beat_renders_are_the_3d_en_beats(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            shot_table(ep, "en")
            shot_table(ep, "el")
            self.assertEqual(EP.beat_renders(ep, "en"),
                             ["renders/3d-en/beat-01.mp4", "renders/3d-en/beat-02.mp4"])
            self.assertEqual(EP.beat_renders(ep, "el"),
                             ["renders/3d/beat-01.mp4", "renders/3d/beat-02.mp4"])
            self.assertEqual(EP.beat_renders(ep), EP.beat_renders(ep, "en"))

    def test_beat_renders_read_the_cut_list_when_the_episode_has_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "cut-en.json").write_text(json.dumps({"shots": [
                {"id": "s01", "source": {"kind": "3d", "name": "beat-01"}, "lines": ["u001"]},
                {"id": "s02", "source": {"kind": "archive", "name": "clip-a"}, "lines": ["u002"]},
            ]}), encoding="utf-8")
            self.assertEqual(EP.beat_renders(ep, "en"), ["renders/3d-en/beat-01.mp4"])
            self.assertEqual(EP.beat_renders(ep, "el"), [])

    def test_shots_and_cut_shots_read_the_requested_language_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            shot_table(ep, "en", beats=("beat-01",))
            shot_table(ep, "el", beats=("beat-09",))
            got = EP.shots(ep, CONTRACT, "en")
            self.assertEqual(got["u001"], ("3d", "beat-01"))
            self.assertEqual(EP.shots(ep, CONTRACT, "el")["u001"], ("3d", "beat-09"))
            (ep / "cut-en.json").write_text(json.dumps({"shots": [
                {"id": "s01", "source": {"kind": "3d", "name": "beat-01"}, "lines": ["u001"]}]}),
                encoding="utf-8")
            self.assertEqual(EP.cut_shots(ep, "en"), {"s01": ("3d", "beat-01")})

    def test_resolved_cut_is_per_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            (ep / "cut-en.json").write_text(json.dumps({"shots": []}), encoding="utf-8")
            (ep / "cut-en.resolved.json").write_text(
                json.dumps({"shots": [{"id": "s01"}]}), encoding="utf-8")
            self.assertEqual(EP.resolved_cut(ep, "en"), {"shots": [{"id": "s01"}]})
            self.assertIsNone(EP.resolved_cut(ep, "el"))
            self.assertEqual(EP.resolved_cut(ep), EP.resolved_cut(ep, "en"))


ARCHIVE_RECORD = {
    "asset": "assets/archive/apollo_boot_1969.mp4",
    "licence": "arch-001",
    "form": "clip",
    "native_fps": 16.0,
    "motion_mode": "retime_to_natural",
    "aspect": "pillarbox_visible_edge",
    "treatment": "keep_distinct",
    "carries": "filmed_event",
}
ARCHIVE_ROW = {
    "id": "arch-001",
    "provider": "NASA",
    "license": "PD-US-NO-RESTRICTION",
    "url": "https://archive.org/details/nasa-apollo-boot",
    "file": "assets/archive/apollo_boot_1969.mp4",
    "source_archive": "NASA Image Library",
    "rights_basis": "us_federal_public_domain",
    "credit_line": "NASA, Apollo 11 EVA (1969)",
    "retrieval_url": "https://archive.org/download/nasa-apollo-boot/apollo_boot_1969.mp4",
    "retrieved_date": "2026-11-13",
    "purpose_of_use": "the only filmed record of the gait the narration describes",
    "third_party_rights": "none",
    "in_timecode": "00:01:12:09",
    "out_timecode": "00:01:18:21",
    "timebase": 24,
    "source_frame_rate": 24.0,
    "licence_version": "NASA images and media usage guidelines, as retrieved",
    "obligations": ["credit the source archive verbatim"],
    "qc_watermark": False,
    "derivative_transformations": ["pillarbox to preserve the frame edge"],
    "uploaded_as_is": False,
    "source_year": 1969,
}


class ArchiveSourcesTests(unittest.TestCase):
    def test_archive_sources_follow_the_requested_languages_shot_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            declared = archive_paths(CONTRACT)
            (ep / declared["records_filename"]).write_text(
                json.dumps({"clip-a": ARCHIVE_RECORD}), encoding="utf-8")
            ledger_path = ep / declared["ledger_filename"]
            ledger_path.parent.mkdir(parents=True, exist_ok=True)
            ledger_path.write_text(json.dumps([ARCHIVE_ROW]), encoding="utf-8")
            media = ep / declared["source_dir"]
            media.mkdir(parents=True, exist_ok=True)
            (media / "apollo_boot_1969.mp4").write_bytes(b"stub archival source")
            # the English table carries the archive shot; the Greek table does not
            (ep / "shots-en.json").write_text(json.dumps({
                "u001": {"kind": "archive", "name": "clip-a"},
                "u002": {"kind": "3d", "name": "beat-01"}}), encoding="utf-8")
            (ep / "shots.json").write_text(json.dumps({
                "u001": {"kind": "3d", "name": "beat-01"}}), encoding="utf-8")
            found = EP.archive_sources(ep, CONTRACT, "en")
            self.assertEqual(set(found), {"clip-a"})
            self.assertEqual(found["clip-a"]["clip"],
                             EP.render_dir(ep, "archive", CONTRACT) / "clip-a.mp4")
            self.assertEqual(EP.archive_sources(ep, CONTRACT, "el"), {})
            self.assertEqual(EP.archive_sources(ep, CONTRACT), found)


def contract_episode(tmp):
    """A minimal episode carrying both languages' files, for the stage contract."""
    ep = Path(tmp) / "ep"
    (ep / "script").mkdir(parents=True)
    (ep / "research").mkdir()
    (ep / "vo").mkdir()
    (ep / "qc").mkdir()
    for lang in ("el", "en"):
        suffix = "-en" if lang == "en" else ""
        (ep / "script" / f"narration{suffix}.md").write_text("First line here.\n", encoding="utf-8")
        (ep / "script" / f"chapters{suffix}.json").write_text(
            json.dumps({"chapters": []}), encoding="utf-8")
        (ep / "vo" / f"manifest{suffix}.json").write_text(json.dumps(
            {"sampleRate": 22050, "voice": "x", "utterances": [], "totalSamples": 0}), encoding="utf-8")
        (ep / f"shots{suffix}.json").write_text(json.dumps(
            {"u001": {"kind": "3d", "name": "beat-01"}}), encoding="utf-8")
        (ep / f"shot_lengths{suffix}.json").write_text(
            json.dumps({"u001": 1.0}), encoding="utf-8")
        (ep / f"storyboard{suffix}.json").write_text(
            json.dumps({"beats": []}), encoding="utf-8")
        (ep / f"word_timing{suffix}.json").write_text(json.dumps({}), encoding="utf-8")
    (ep / "script" / "claims.json").write_text("{}", encoding="utf-8")
    (ep / "research" / "sources.md").write_text("# Sources\n", encoding="utf-8")
    (ep / "script" / "shots-hint.json").write_text("{}", encoding="utf-8")
    (ep / "archive.json").write_text("{}", encoding="utf-8")
    (ep / "episode.json").write_text(
        json.dumps({"slug": "ep", "title": "Ep"}), encoding="utf-8")
    return ep


class StageContractTests(unittest.TestCase):
    """inputs_of/outputs_of per language for all ten stages.

    The English side names the -en files, the Greek side the plain ones, and
    no English input names a Greek file (or the reverse).
    """

    def _expected(self, ep, lang):
        s = "-en" if lang == "en" else ""
        spec = ep / f"video-system-spec{s}.json"
        system = [spec, ROOT / "workflow" / "video_system.json"]
        beat = [f"renders/3d{s}/beat-01.mp4"]
        return {
            "script": {
                "in": [ep / f"script/narration{s}.md", ep / f"script/chapters{s}.json",
                       ep / "script/claims.json", ep / "research/sources.md",
                       ROOT / "workflow" / "style.json", ROOT / "workflow" / "language.json"],
                "out": [f"qc/script-qc{s}.json"]},
            "narration": {
                "in": [ep / f"script/narration{s}.md", ep / "episode.json",
                       ROOT / "workflow" / "language.json"],
                "out": [f"vo/manifest{s}.json"]},
            "shots": {
                "in": [ep / f"vo/manifest{s}.json", ep / "archive.json",
                       ep / "script/shots-hint.json"],
                "out": [f"shots{s}.json"]},
            "captions": {
                "in": [ep / f"vo/manifest{s}.json", ep / f"shots{s}.json"],
                "out": [f"vo/captions{s}.srt", f"word_timing{s}.json"]},
            "lengths": {
                "in": [ep / f"vo/manifest{s}.json", ep / f"shots{s}.json"],
                "out": [f"shot_lengths{s}.json"]},
            "plan": {
                "in": [ep / f"shot_lengths{s}.json", ep / f"shots{s}.json",
                       ep / f"vo/manifest{s}.json", ROOT / "workflow" / "scenes.json"] + system,
                "out": [f"storyboard{s}.json"]},
            "ingest": {
                "in": [ep / "archive.json", ep / f"shots{s}.json"],
                "out": []},
            "render": {
                "in": [ep / f"storyboard{s}.json", ep / f"shot_lengths{s}.json",
                       ep / f"word_timing{s}.json"] + system,
                "out": beat},
            "assemble": {
                "in": [ep / f"vo/manifest{s}.json", ep / f"shots{s}.json",
                       ep / f"shot_lengths{s}.json", ep / f"storyboard{s}.json",
                       ep / beat[0]],
                "out": [f"ep{s}.mp4"]},
            "qc": {
                # Keyframes phase A: qc also judges word-lock/still/sentence
                # -image, so those artefacts are qc inputs
                "in": [ep / f"ep{s}.mp4", ep / f"storyboard{s}.json",
                       ep / f"word_timing{s}.json", ep / f"vo/words{s}.json",
                       ep / f"script/narration{s}.md",
                       ep / f"script/sound-cues{s}.json",
                       ROOT / "workflow" / "style.json"],
                "out": [f"qc/qc-report{s}.json"]},
        }

    def test_inputs_and_outputs_for_all_ten_stages_in_both_languages(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = contract_episode(tmp)
            for lang in ("en", "el"):
                for stage in SC.STAGES:
                    with self.subTest(lang=lang, stage=stage):
                        expected = self._expected(ep, lang)[stage]
                        self.assertEqual(SC.inputs_of(stage, ep, ROOT, lang), expected["in"])
                        self.assertEqual(SC.outputs_of(stage, ep, lang), expected["out"])

    def test_the_bare_calls_are_the_english_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = contract_episode(tmp)
            for stage in SC.STAGES:
                with self.subTest(stage=stage):
                    self.assertEqual(SC.inputs_of(stage, ep, ROOT), SC.inputs_of(stage, ep, ROOT, "en"))
                    self.assertEqual(SC.outputs_of(stage, ep), SC.outputs_of(stage, ep, "en"))

    def test_video_system_files_are_per_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = contract_episode(tmp)
            self.assertEqual(SC.video_system_files(ep, ROOT, "en")[0],
                             ep / "video-system-spec-en.json")
            self.assertEqual(SC.video_system_files(ep, ROOT, "el")[0],
                             ep / "video-system-spec.json")
            self.assertEqual(SC.video_system_files(ep, ROOT),
                             SC.video_system_files(ep, ROOT, "en"))

    def test_captions_outputs_gain_mouth_timing_for_a_cast_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = contract_episode(tmp)
            (ep / "script" / "cast.json").write_text(json.dumps({}), encoding="utf-8")
            self.assertEqual(SC.outputs_of("captions", ep, "en"),
                             ["vo/captions-en.srt", "word_timing-en.json", "mouth_timing-en.json"])
            self.assertEqual(SC.outputs_of("captions", ep, "el"),
                             ["vo/captions.srt", "word_timing.json", "mouth_timing.json"])

    def test_shots_outputs_follow_the_cut_list_when_the_episode_has_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = contract_episode(tmp)
            (ep / "cut-en.json").write_text(json.dumps({"shots": []}), encoding="utf-8")
            self.assertEqual(SC.outputs_of("shots", ep, "en"), ["cut-en.json"])
            self.assertEqual(SC.outputs_of("shots", ep, "el"), ["shots.json"])

    def test_render_outputs_are_the_3d_en_beats_once_a_shots_en_fixture_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            shot_table(ep, "en")
            self.assertEqual(SC.outputs_of("render", ep, "en"),
                             ["renders/3d-en/beat-01.mp4", "renders/3d-en/beat-02.mp4"])
            self.assertEqual(SC.outputs_of("render", ep, "el"), [])

class MakeEpisodeCommandsTests(unittest.TestCase):
    """commands() carries --lang for every stage, in both languages."""

    def test_every_stage_command_carries_lang(self):
        for lang in ("en", "el"):
            for stage in M.STAGES:
                with self.subTest(lang=lang, stage=stage):
                    argvs = [c for c in M.commands(stage, EPISODE, lang_args(lang))
                             if isinstance(c, list)]
                    self.assertTrue(argvs, f"{stage} returned no command")
                    for argv in argvs:
                        self.assertIn("--lang", argv)
                        self.assertEqual(argv[argv.index("--lang") + 1], lang)

    def test_the_qc_command_names_the_master_and_report_for_the_language(self):
        argv = M.commands("qc", EPISODE, lang_args("en"))[0]
        self.assertEqual(argv[argv.index("--master") + 1], str(EPISODE / "canada-ai-cyber-en.mp4"))
        self.assertEqual(argv[argv.index("--json") + 1], str(EPISODE / "qc" / "qc-report-en.json"))
        argv = M.commands("qc", EPISODE, lang_args("el"))[0]
        self.assertEqual(argv[argv.index("--master") + 1], str(EPISODE / "canada-ai-cyber.mp4"))
        self.assertEqual(argv[argv.index("--json") + 1], str(EPISODE / "qc" / "qc-report.json"))

    def test_the_real_episode_narrates_through_its_piper_adapter_with_lang(self):
        # canada-ai-cyber declares the Piper adapter, so its narration command is
        # the adapter script, not python/narrate.py — either way it carries --lang.
        argv = M.commands("narration", EPISODE, lang_args("en"))[0]
        self.assertTrue(str(argv[1]).endswith("narrate_piper.py"))
        self.assertEqual(argv[argv.index("--lang") + 1], "en")

    def test_a_kokoro_episode_narrates_with_the_lang_request_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            argv = M.commands("narration", ep, lang_args("en"))[0]
            self.assertTrue(str(argv[1]).endswith("narrate.py"))
            self.assertEqual(argv[argv.index("--input") + 1],
                             str(ep / "script" / "narration-request-en.json"))
            self.assertEqual(argv[argv.index("--output") + 1], str(ep / "vo"))
            self.assertEqual(argv[argv.index("--lang") + 1], "en")
            argv = M.commands("narration", ep, lang_args("el"))[0]
            self.assertEqual(argv[argv.index("--input") + 1],
                             str(ep / "script" / "narration-request.json"))
            self.assertEqual(argv[argv.index("--lang") + 1], "el")

    def test_plan_without_a_storyboard_briefs_with_lang_and_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            cmds = M.commands("plan", ep, lang_args("en"))
            argv = next(c for c in cmds if isinstance(c, list))
            self.assertIn("--brief", argv)
            self.assertEqual(argv[argv.index("--lang") + 1], "en")
            self.assertTrue(any(isinstance(c, str) and c.startswith("BLOCK:") for c in cmds))


def script_fixture(tmp):
    """An episode with both languages' script-stage files; outputs written last,
    so they are newer than the inputs they were built from."""
    ep = Path(tmp) / "ep"
    (ep / "script").mkdir(parents=True)
    (ep / "research").mkdir()
    (ep / "qc").mkdir()
    for lang in ("el", "en"):
        suffix = "-en" if lang == "en" else ""
        (ep / "script" / f"narration{suffix}.md").write_text("First line here.\n", encoding="utf-8")
        (ep / "script" / f"chapters{suffix}.json").write_text("{}", encoding="utf-8")
    (ep / "script" / "claims.json").write_text("{}", encoding="utf-8")
    (ep / "research" / "sources.md").write_text("# Sources\n", encoding="utf-8")
    for lang in ("el", "en"):
        suffix = "-en" if lang == "en" else ""
        (ep / "qc" / f"script-qc{suffix}.json").write_text("{}", encoding="utf-8")
    return ep


class PerLanguageStateTests(unittest.TestCase):
    """One record per language: an en run never marks the el stage done."""

    def test_record_keys_are_per_language(self):
        self.assertEqual(M.record_key("script", "en"), "script:en")
        self.assertEqual(M.record_key("script", "el"), "script:el")
        self.assertNotEqual(M.record_key("script", "en"), M.record_key("script", "el"))

    def test_a_bare_record_counts_as_greek_only(self):
        state = {"script": {"inputs": "abc", "finished": "then"}}
        self.assertEqual(M.record_for("script", state, "el"), state["script"])
        self.assertIsNone(M.record_for("script", state, "en"))

    def test_a_keyed_record_does_not_satisfy_the_other_language(self):
        state = {"script:en": {"inputs": "abc", "finished": "then"}}
        self.assertEqual(M.record_for("script", state, "en"), state["script:en"])
        self.assertIsNone(M.record_for("script", state, "el"))
        state = {"script:el": {"inputs": "abc", "finished": "then"}}
        self.assertEqual(M.record_for("script", state, "el"), state["script:el"])
        self.assertIsNone(M.record_for("script", state, "en"))

    def test_status_is_done_only_for_the_language_that_ran(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = script_fixture(tmp)
            rec_en = {"inputs": M.digest(M.inputs_of("script", ep, "en")), "finished": "now"}
            rec_el = {"inputs": M.digest(M.inputs_of("script", ep, "el")), "finished": "now"}
            self.assertEqual(M.status("script", ep, {"script:en": rec_en}, False, "en")[0], "done")
            self.assertEqual(M.status("script", ep, {"script:en": rec_en}, False, "el"),
                             ("run", "never run"))
            self.assertEqual(M.status("script", ep, {"script:el": rec_el}, False, "el")[0], "done")
            self.assertEqual(M.status("script", ep, {"script:el": rec_el}, False, "en"),
                             ("run", "never run"))
            self.assertEqual(M.status("script", ep, {"script:en": rec_en, "script:el": rec_el},
                                      False, "en")[0], "done")
            self.assertEqual(M.status("script", ep, {"script:en": rec_en, "script:el": rec_el},
                                      False, "el")[0], "done")

    def test_a_bare_pre_keying_record_still_counts_as_the_greek_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = script_fixture(tmp)
            rec_el = {"inputs": M.digest(M.inputs_of("script", ep, "el")), "finished": "then"}
            self.assertEqual(M.status("script", ep, {"script": rec_el}, False, "el")[0], "done")
            self.assertEqual(M.status("script", ep, {"script": rec_el}, False, "en"),
                             ("run", "never run"))

    def test_writing_an_english_record_leaves_the_greek_record_alone(self):
        state = {"script:el": {"inputs": "old-el", "finished": "then"},
                 "script": {"inputs": "old-el", "finished": "then"}}
        state[M.record_key("script", "en")] = {"inputs": "new-en", "finished": "now"}
        self.assertEqual(state["script:el"]["inputs"], "old-el")
        self.assertEqual(state["script"]["inputs"], "old-el")
        self.assertEqual(state["script:en"]["inputs"], "new-en")


class NarrateManifestTests(unittest.TestCase):
    """python/narrate.py writes one manifest, under the requested language's name.

    The synthesis runs against the fake engine from test_narrate.py — no Kokoro
    model is loaded; only the filename resolution is under test.
    """

    def test_manifest_path_is_english_by_default(self):
        out = Path("/tmp/out")
        self.assertEqual(N.manifest_path(out), out / "manifest-en.json")
        self.assertEqual(N.manifest_path(out, "en"), out / "manifest-en.json")
        self.assertEqual(N.manifest_path(out, "el"), out / "manifest.json")
        with self.assertRaises(ValueError):
            N.manifest_path(out, "fr")

    def _run(self, tmp, extra_args):
        root = Path(tmp)
        model = root / "kokoro-v1.0.onnx"
        model.write_bytes(b"not-a-real-model")
        voices = root / "voices-v1.0.bin"
        voices.write_bytes(b"not-real-voices")
        req = root / "request.json"
        req.write_text(json.dumps({"voice": "af_heart", "speed": 1.0,
                                   "utterances": [{"id": "u001", "text": "Hello there."}]}),
                       encoding="utf-8")
        out = root / "out"
        err, captured = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(captured):
            code = N.main(["--input", str(req), "--output", str(out),
                           "--model", str(model), "--voices", str(voices)] + extra_args,
                          engine_factory=lambda *_: FakeEngine(), host=HOST)
        return code, captured.getvalue(), out

    def test_the_cli_writes_manifest_en_by_default_and_nothing_greek(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, stdout, out = self._run(tmp, [])
            self.assertEqual(code, 0)
            self.assertEqual(stdout.strip(), str(out / "manifest-en.json"))
            manifest = json.loads((out / "manifest-en.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["utterances"][0]["samples"], 4800)
            self.assertFalse((out / "manifest.json").exists())

    def test_lang_el_writes_the_plain_manifest_and_nothing_english(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, stdout, out = self._run(tmp, ["--lang", "el"])
            self.assertEqual(code, 0)
            self.assertEqual(stdout.strip(), str(out / "manifest.json"))
            self.assertTrue((out / "manifest.json").is_file())
            self.assertFalse((out / "manifest-en.json").exists())

    def test_help_says_english_is_the_default(self):
        err, captured = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(captured):
            with self.assertRaises(SystemExit) as caught:
                N.main(["--help"])
        self.assertEqual(caught.exception.code, 0)
        self.assertIn("English is the default", captured.getvalue())

    def test_synthesize_honours_the_requested_wav_filename(self):
        # The orchestrator names the wav per language (u001-en.wav); the manifest
        # must name the file that was actually written, and the Greek wav must
        # not be overwritten by the English run.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "vo"
            value = {"voice": "af_heart", "speed": 1.0,
                     "utterances": [{"id": "u001", "file": "u001-en.wav", "text": "Hello."}]}
            manifest = N.synthesize(value, out, FakeEngine())
            self.assertEqual(manifest["utterances"][0]["file"], "u001-en.wav")
            self.assertTrue((out / "u001-en.wav").is_file())
            self.assertFalse((out / "u001.wav").exists())

    def test_an_unsafe_wav_filename_in_the_request_is_refused(self):
        with self.assertRaises(ValueError):
            N.validate_request({"voice": "af_heart", "speed": 1.0,
                                "utterances": [{"id": "u001", "file": "../evil.wav",
                                                "text": "Hello."}]})


class InitEpisodeLangTests(unittest.TestCase):
    """init_episode scaffolds one language only; the default is English.

    No require_skills() setUpClass: this VM has no ~/.qoder skills, and the
    no-skills path is the one that runs here (see test_init_episode.py's
    InitWithoutQoderTests). The preflight still runs, against the healthy host.
    """

    def test_default_init_scaffolds_english_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = init_episode(Path(tmp), "episode-test", "Test", host=HOST)
            self.assertTrue((ep / "script" / "narration-en.md").is_file())
            self.assertFalse((ep / "script" / "narration.md").exists())
            self.assertEqual(json.loads((ep / "episode.json").read_text(encoding="utf-8"))["language"],
                             "English")
            # the language-independent seeds are unchanged
            self.assertTrue((ep / "research" / "sources.md").is_file())
            self.assertTrue((ep / "story" / "beat-sheet.md").is_file())

    def test_lang_el_scaffolds_greek_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = init_episode(Path(tmp), "episode-test", "Test", host=HOST, lang="el")
            self.assertTrue((ep / "script" / "narration.md").is_file())
            self.assertFalse((ep / "script" / "narration-en.md").exists())
            self.assertEqual(json.loads((ep / "episode.json").read_text(encoding="utf-8"))["language"],
                             "Greek")

    def test_no_run_creates_both_scripts(self):
        for lang in ("en", "el"):
            with tempfile.TemporaryDirectory() as tmp, self.subTest(lang=lang):
                ep = init_episode(Path(tmp), "episode-test", "Test", host=HOST, lang=lang)
                scripts = {p.name for p in (ep / "script").iterdir()}
                self.assertEqual(scripts, {"narration-en.md"} if lang == "en" else {"narration.md"})

    def test_an_unknown_lang_is_refused_before_anything_is_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                init_episode(Path(tmp), "episode-test", "Test", host=HOST, lang="fr")
            self.assertFalse((Path(tmp) / "episode-test").exists())

    def test_cli_help_names_english_as_the_default(self):
        proc = subprocess.run([sys.executable, "-m", "workflow.init_episode", "--help"],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("--lang", proc.stdout)
        self.assertIn("English is the default", proc.stdout)


class LanguageConfigTests(unittest.TestCase):
    def test_default_is_english(self):
        cfg = json.loads((ROOT / "workflow" / "language.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["default"], "en")
        self.assertEqual(sorted(cfg["languages"]), ["el", "en"])

    def test_files_map_holds_every_pair_from_the_contract_table(self):
        files = json.loads((ROOT / "workflow" / "language.json").read_text(encoding="utf-8"))["files"]
        pairs = {
            "manifest": ("vo/manifest.json", "vo/manifest-en.json"),
            "narration": ("script/narration.md", "script/narration-en.md"),
            "narration_request": ("script/narration-request.json", "script/narration-request-en.json"),
            "chapters": ("script/chapters.json", "script/chapters-en.json"),
            "story": ("script/story.json", "script/story-en.json"),
            "captions_srt": ("vo/captions.srt", "vo/captions-en.srt"),
            "captions_vtt": ("vo/captions.vtt", "vo/captions-en.vtt"),
            "words": ("vo/words.json", "vo/words-en.json"),
            "word_marks": ("vo/word_marks.json", "vo/word_marks-en.json"),
            "word_timing": ("word_timing.json", "word_timing-en.json"),
            "mouth_timing": ("mouth_timing.json", "mouth_timing-en.json"),
            "script_qc": ("qc/script-qc.json", "qc/script-qc-en.json"),
            "storyboard": ("storyboard.json", "storyboard-en.json"),
            "shots": ("shots.json", "shots-en.json"),
            "shot_lengths": ("shot_lengths.json", "shot_lengths-en.json"),
            "cut": ("cut.json", "cut-en.json"),
            "cut_resolved": ("cut.resolved.json", "cut-en.resolved.json"),
            "spec": ("video-system-spec.json", "video-system-spec-en.json"),
            "full_audio": ("vo/full-audio.wav", "vo/full-audio-en.wav"),
            "levelling": ("vo/levelling.json", "vo/levelling-en.json"),
            "graded": ("video-graded.mp4", "video-graded-en.mp4"),
            "master": ("{episode}.mp4", "{episode}-en.mp4"),
            "dist": ("dist/{episode}-broadcast.mp4", "dist/{episode}-en-broadcast.mp4"),
            "qc_report": ("qc/qc-report.json", "qc/qc-report-en.json"),
        }
        for key, (greek, english) in pairs.items():
            with self.subTest(key=key):
                self.assertEqual(files[key], greek)
                self.assertEqual(files[key + "_en"], english)


class AdapterDefaultsTests(unittest.TestCase):
    """Verify-only: narrate_piper.py and word_marks.py were already flipped to
    English in the foundation commit. These tests pin their --lang defaults
    without reworking either tool."""

    def test_narrate_piper_help_defaults_to_english(self):
        proc = subprocess.run([sys.executable, "tools/narrate_piper.py", "--help"],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("--lang {el,en}", proc.stdout)
        self.assertIn("default en", proc.stdout)

    def test_word_marks_help_defaults_to_english(self):
        proc = subprocess.run([sys.executable, "tools/word_marks.py", "--help"],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("--lang {el,en}", proc.stdout)
        self.assertIn("default en", proc.stdout)


if __name__ == "__main__":
    unittest.main()
