"""Hard-gate tests: valid Wi-Fi proof PASS, v3-style random FAIL, and one
mutation per gate so every named failure is proven reachable."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "work" / "shorts-v4"))

from storyloom.motivation_v4 import validate_manifest  # noqa: E402
import proof_manifest_example as builder  # noqa: E402


def load(name):
    return json.loads((ROOT / "work" / "shorts-v4" / "fixtures" / name).read_text(encoding="utf-8"))


class ValidFixtureTest(unittest.TestCase):
    def test_wifi_proof_passes_all_gates(self):
        result = validate_manifest(load("wifi_proof_valid.json"))
        self.assertTrue(result.passed, result.format_text())

    def test_fixture_covers_every_event_type(self):
        types = {e["type"] for e in load("wifi_proof_valid.json")["events"]}
        self.assertEqual(types, {"shot", "cut", "camera", "zoom",
                                 "visual", "sfx", "music"})

    def test_builder_reproduces_fixture_deterministically(self):
        self.assertEqual(builder.build_manifest(),
                         load("wifi_proof_valid.json"))
        self.assertEqual(builder.build_manifest(), builder.build_manifest())

    def test_validation_is_deterministic(self):
        manifest = load("v3_style_random.json")
        self.assertEqual(validate_manifest(manifest).to_dict(),
                         validate_manifest(copy.deepcopy(manifest)).to_dict())


class RandomFixtureTest(unittest.TestCase):
    def test_v3_style_random_fails_with_named_gates(self):
        result = validate_manifest(load("v3_style_random.json"))
        self.assertFalse(result.passed)
        expected = {
            "M4-CAMERA-REASON",            # camera "for energy"
            "M4-CUT-CHANGE",               # cut changes nothing declared
            "M4-SFX-SOURCE",               # whoosh from "air"
            "M4-MUSIC-TURN",               # music without meaning turn
            "M4-MUSIC-NO-CHANGE",
            "M4-CONTINUITY-TELEPORT",      # body sofa -> kitchen
            "M4-TRIGGER-NOT-IN-TRANSCRIPT",  # "explosion" never spoken
            "M4-CAUSE-INCOMPLETE", "M4-MEANING-INCOMPLETE",
            "M4-PHYSICS-INCOMPLETE", "M4-MISSING-FIELD",
            "M4-MOTIVATION-VAGUE", "M4-MOTIVATION-UNANCHORED",
            "M4-MOTIVATION-BOILERPLATE", "M4-CAUSE-MEANING-IDENTICAL",
            "M4-VISUAL-NO-CHANGE",
        }
        self.assertTrue(expected <= set(result.gate_codes()),
                        f"missing {expected - set(result.gate_codes())}\n"
                        + result.format_text())
        # Every failure names its event: no anonymous FAIL.
        self.assertTrue(all(f.event_id for f in result.failures))


class MutationGateTest(unittest.TestCase):
    """Each test breaks exactly one motivation claim in the valid proof."""

    def setUp(self):
        self.manifest = load("wifi_proof_valid.json")
        self.events = self.manifest["events"]

    def assert_gate(self, gate):
        result = validate_manifest(self.manifest)
        self.assertFalse(result.passed)
        self.assertIn(gate, result.gate_codes(),
                      f"{gate} not in {result.gate_codes()}\n"
                      + result.format_text())

    # trigger word / transcript
    def test_trigger_word_not_spoken_there(self):
        self.events[0]["trigger_word"] = "television"
        self.assert_gate("M4-TRIGGER-NOT-IN-TRANSCRIPT")

    def test_trigger_index_outside_transcript(self):
        self.events[0]["trigger_word_index"] = 999
        self.assert_gate("M4-TRIGGER-NOT-IN-TRANSCRIPT")

    def test_trigger_timestamp_off_the_word(self):
        self.events[0]["timestamp_s"] += 1.0
        self.assert_gate("M4-TRIGGER-SYNC")

    def test_trigger_normalisation_case_and_punctuation_passes(self):
        self.events[0]["trigger_word"] = "Router,"
        self.assertTrue(validate_manifest(self.manifest).passed)

    # cause / meaning / physics completeness
    def test_cause_too_short(self):
        self.events[0]["cause"]["description"] = "router shot"
        self.assert_gate("M4-CAUSE-INCOMPLETE")

    def test_cause_kind_not_a_real_cause(self):
        self.events[0]["cause"]["kind"] = "emphasis"
        self.assert_gate("M4-CAUSE-INCOMPLETE")

    def test_meaning_missing(self):
        del self.events[0]["meaning"]
        self.assert_gate("M4-MEANING-INCOMPLETE")

    def test_vague_motivation_rejected(self):
        self.events[0]["cause"]["description"] += " and it looks cool"
        self.assert_gate("M4-MOTIVATION-VAGUE")

    def test_unanchored_cause_rejected(self):
        self.events[0]["cause"]["description"] = (
            "The opening line needs a wider view of everything shown here")
        self.assert_gate("M4-MOTIVATION-UNANCHORED")

    def test_boilerplate_cause_rejected(self):
        self.events[1]["cause"]["description"] = \
            self.events[0]["cause"]["description"]
        self.assert_gate("M4-MOTIVATION-BOILERPLATE")

    def test_cause_equals_meaning_rejected(self):
        self.events[0]["meaning"]["description"] = \
            self.events[0]["cause"]["description"]
        self.assert_gate("M4-CAUSE-MEANING-IDENTICAL")

    def test_physics_incomplete(self):
        self.events[2]["physics"]["description"] = "waves move"
        self.assert_gate("M4-PHYSICS-INCOMPLETE")

    def test_physics_incompatible_with_camera(self):
        self.events[1]["physics"]["model"] = "electromagnetic"
        self.assert_gate("M4-PHYSICS-INCOMPATIBLE")

    # camera / zoom
    def test_camera_reason_energy_rejected(self):
        self.events[1]["motivation"]["reason"] = "energy"
        self.assert_gate("M4-CAMERA-REASON")

    def test_camera_follow_target_not_moving(self):
        self.events[1]["motivation"]["reason"] = "follow"
        self.events[1]["cause"]["kind"] = "physical_action"
        self.assert_gate("M4-CAMERA-TARGET")

    def test_camera_target_absent(self):
        self.events[1]["motivation"]["target_object"] = "skeleton"
        self.assert_gate("M4-CAMERA-TARGET")

    def test_camera_that_does_not_move(self):
        self.events[1]["continuity"]["to"]["framing"] = copy.deepcopy(
            self.events[1]["continuity"]["from"]["framing"])
        self.assert_gate("M4-CAMERA-NO-MOVE")

    def test_zoom_cannot_follow(self):
        self.events[6]["motivation"]["reason"] = "follow"
        self.assert_gate("M4-CAMERA-REASON")

    def test_zoom_without_focal_change(self):
        framing = self.events[6]["continuity"]["to"]["framing"]
        framing["focal_mm"] = 50
        framing["shot_scale"] = "close"
        self.assert_gate("M4-ZOOM-NO-CHANGE")

    def test_zoom_that_is_a_dolly(self):
        self.events[6]["continuity"]["to"]["framing"]["camera_zone"] = "elsewhere"
        self.assert_gate("M4-ZOOM-IS-DOLLY")

    def test_zoom_cannot_move_world_objects(self):
        self.events[6]["continuity"]["to"]["objects"]["wavefront"]["zone"] = "ceiling"
        self.assert_gate("M4-CONTINUITY-WORLD-MUTATION")

    # cut
    def test_cut_without_declared_change(self):
        del self.events[10]["motivation"]["change"]
        self.assert_gate("M4-CUT-CHANGE")

    def test_cut_declared_change_not_real_in_delta(self):
        self.events[10]["motivation"]["change"] = "time"
        self.events[10]["cause"]["kind"] = "time_passage"
        self.assert_gate("M4-CUT-DELTA-MISMATCH")

    def test_cut_cause_must_match_change(self):
        self.events[10]["cause"]["kind"] = "meaning_turn"
        self.assert_gate("M4-CUT-CHANGE")

    # sfx / music
    def test_sfx_whoosh_has_no_physical_source(self):
        self.events[3]["motivation"]["physical_source"] = {
            "object_id": "air", "action": "whoosh"}
        self.assert_gate("M4-SFX-SOURCE")

    def test_sfx_source_absent_from_scene(self):
        self.events[3]["motivation"]["physical_source"] = {
            "object_id": "skeleton", "action": "footsteps"}
        self.assert_gate("M4-SFX-SOURCE-ABSENT")

    def test_sfx_cause_must_be_physical_action(self):
        self.events[3]["cause"]["kind"] = "narration_claim"
        self.assert_gate("M4-SFX-SOURCE")

    def test_music_turn_must_actually_turn(self):
        self.events[9]["motivation"]["meaning_turn"]["to_state"] = "uncertainty"
        self.assert_gate("M4-MUSIC-TURN")

    def test_music_without_real_change(self):
        self.events[9]["motivation"]["change"]["to"] = "sparse_pulse"
        self.assert_gate("M4-MUSIC-NO-CHANGE")

    def test_music_cause_must_be_meaning_turn(self):
        self.events[9]["cause"]["kind"] = "narration_claim"
        self.assert_gate("M4-MUSIC-TURN")

    def test_audio_cannot_mutate_world(self):
        self.events[9]["continuity"]["to"]["scale"] = 2.0
        self.assert_gate("M4-CONTINUITY-WORLD-MUTATION")

    # continuity
    def test_unexplained_appear_is_teleport(self):
        self.events[2]["continuity"]["explained_changes"] = []
        self.assert_gate("M4-CONTINUITY-TELEPORT")

    def test_chain_break_between_events(self):
        self.events[2]["continuity"]["from"]["space"] = "kitchen"
        self.assert_gate("M4-CONTINUITY-CHAIN")

    def test_state_must_list_every_object(self):
        del self.events[0]["continuity"]["to"]["objects"]["skeleton"]
        self.assert_gate("M4-STATE-INCOMPLETE")

    def test_explained_mechanism_must_fit_change(self):
        self.events[2]["continuity"]["explained_changes"][0]["mechanism"] = \
            "physical_motion"
        self.assert_gate("M4-EXPLAINED-CHANGE-INVALID")

    def test_explained_change_must_occur(self):
        self.events[2]["continuity"]["explained_changes"].append(
            {"object": "router", "change": "appear", "mechanism": "emission"})
        self.assert_gate("M4-EXPLAINED-CHANGE-INVALID")

    def test_cut_space_change_mechanism_only_on_cuts(self):
        self.events[2]["continuity"]["explained_changes"][0]["mechanism"] = \
            "cut_space_change"
        self.assert_gate("M4-EXPLAINED-CHANGE-INVALID")

    # shot / visual
    def test_shot_purpose_must_match_meaning(self):
        self.events[0]["motivation"]["purpose"] = "contrast"
        self.assert_gate("M4-SHOT-PURPOSE")

    def test_shot_subject_absent(self):
        self.events[0]["motivation"]["subject_object"] = "skeleton"
        self.assert_gate("M4-SUBJECT-ABSENT")

    def test_visual_without_delta(self):
        self.events[8]["continuity"]["to"] = copy.deepcopy(
            self.events[8]["continuity"]["from"])
        self.assert_gate("M4-VISUAL-NO-CHANGE")

    def test_visual_transformation_enum(self):
        self.events[8]["motivation"]["transformation"] = "sparkle"
        self.assert_gate("M4-VISUAL-TRANSFORMATION")

    # structure
    def test_unknown_field_rejected_but_x_extension_allowed(self):
        self.events[0]["motivation_reason"] = "reveal"
        self.assert_gate("M4-UNKNOWN-FIELD")
        manifest = load("wifi_proof_valid.json")
        manifest["x_note"] = "proof"
        manifest["events"][0]["x_note"] = "proof"
        self.assertTrue(validate_manifest(manifest).passed)

    def test_duplicate_event_id(self):
        self.events[1]["id"] = self.events[0]["id"]
        self.assert_gate("M4-DUPLICATE-ID")

    def test_timestamps_must_be_ordered(self):
        self.events[5]["timestamp_s"] = 0.0
        self.assert_gate("M4-TIMESTAMP-ORDER")

    def test_timestamp_outside_duration(self):
        self.events[-1]["timestamp_s"] = 999.0
        self.assert_gate("M4-TIMESTAMP-RANGE")

    def test_invalid_event_type(self):
        self.events[0]["type"] = "transition"
        self.assert_gate("M4-INVALID-ENUM")


class MalformedInputTest(unittest.TestCase):
    def test_never_raises_on_garbage(self):
        for garbage in (None, [], "manifest", 42, {},
                        {"events": "nope"}, {"events": [42, None]},
                        {"schema_version": "3.0", "events": []}):
            result = validate_manifest(garbage)
            self.assertFalse(result.passed, garbage)
            self.assertTrue(result.failures)

    def test_wrong_schema_version_named(self):
        manifest = load("wifi_proof_valid.json")
        manifest["schema_version"] = "3.0"
        self.assertIn("M4-SCHEMA-VERSION",
                      validate_manifest(manifest).gate_codes())

    def test_empty_transcript_named(self):
        manifest = load("wifi_proof_valid.json")
        manifest["transcript"] = []
        self.assertIn("M4-TRANSCRIPT",
                      validate_manifest(manifest).gate_codes())

    def test_duplicate_object_registry_named(self):
        manifest = load("wifi_proof_valid.json")
        manifest["objects"].append({"id": "router", "label": "again"})
        self.assertIn("M4-OBJECT-REGISTRY",
                      validate_manifest(manifest).gate_codes())


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "storyloom.motivation_v4.cli", *args],
            cwd=ROOT, capture_output=True, text=True)

    def test_cli_pass_exit_0(self):
        proc = self.run_cli("work/shorts-v4/fixtures/wifi_proof_valid.json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("PASS", proc.stdout)

    def test_cli_fail_exit_1_with_named_gates(self):
        proc = self.run_cli("work/shorts-v4/fixtures/v3_style_random.json")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("M4-CAMERA-REASON", proc.stdout)
        self.assertIn("M4-CONTINUITY-TELEPORT", proc.stdout)

    def test_cli_json_report(self):
        proc = self.run_cli("work/shorts-v4/fixtures/v3_style_random.json", "--json")
        report = json.loads(proc.stdout)
        self.assertFalse(report["passed"])
        self.assertIn("M4-SFX-SOURCE", report["gates_failed"])

    def test_cli_unreadable_exit_2(self):
        proc = self.run_cli("work/shorts-v4/fixtures/does-not-exist.json")
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()

class FullWifiManifestTest(unittest.TestCase):
    def test_full_manifest_passes_and_counts(self):
        sys.path.insert(0, str(ROOT / "work" / "shorts-v4"))
        import build_manifest
        transcript = build_manifest.REPO / "work/wifi-sensing-v3/transcript.json"
        if not transcript.is_file():
            self.skipTest(f"{transcript} is not committed; it lives on the production PC")
        manifest = build_manifest.build(build_manifest.load_words())
        result = validate_manifest(manifest)
        self.assertTrue(result.passed, result.format_text())
        from collections import Counter
        counts = Counter(e["type"] for e in manifest["events"])
        self.assertEqual(counts["camera"], 4)   # locked everywhere else
        self.assertEqual(counts["cut"], 8)      # S06 wall is explicitly no-cut
        self.assertEqual(counts["sfx"], 16)
        self.assertEqual(counts["music"], 6)    # 6 bed states, 5 changes
        self.assertEqual(len(manifest["transcript"]), 237)

    def test_sound_density_gates_abolished_replaced_by_maxima(self):
        from storyloom.sound_v4 import gates_v4, CUES
        self.assertEqual(len(CUES), 16)
        m = {"lufs_integrated": -14.0, "true_peak_dbtp": -1.3, "clipping_samples": 0,
             "silences_over_0.7s": [], "cue_count": 16, "cue_gap_max_s": 11.48,
             "events_per_min": 13.14, "duration_s": 73.041,
             "stereo_correlation": 0.94, "low200_share": 0.45, "lra_lu": 2.8}
        # v3 gates failed this exact profile (gap>4.5, events/min<15): v4 passes
        self.assertEqual(gates_v4(m, [c[2] for c in CUES]), [])
        m2 = dict(m, cue_count=30, events_per_min=24.6)
        self.assertTrue(gates_v4(m2, [c[2] for c in CUES]))
