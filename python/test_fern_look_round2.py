"""Fern-grade round 2, line A: look / environment / cast / palette.

Pure-logic tests (no Blender): palette is one source with derived values
and a drift check that actually catches the round-1 second gold,
environment plans have four depth layers with a focal hierarchy, and
cast is declared roles in one family. Source checks pin the wiring
(look.shoot dresses every studio beat, campus has practicals, characters
exposes the cast API) so a refactor cannot silently undress the set.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "blender" / "techniques"))

import lighting as L  # noqa: E402

STYLE = json.loads((ROOT / "workflow" / "style.json").read_text(encoding="utf-8"))


class Palette(unittest.TestCase):
    def test_hex_linear_round_trip(self):
        for hex_colour in ("#d9822b", "#14181f", "#f4efe6", "#2f6f9f"):
            self.assertEqual(L.linear_to_hex(L.hex_to_linear(hex_colour)), hex_colour)

    def test_the_old_second_gold_is_named(self):
        # round-1 3D accent linear displayed as a different gold
        self.assertEqual(L.linear_to_hex((0.838, 0.52, 0.10)), "#ecbf59")
        self.assertNotEqual("#ecbf59", STYLE["graphics"]["palette"]["accent"])

    def test_style_palette_is_reconciled(self):
        self.assertEqual(L.palette_drift(STYLE), [])
        accent = STYLE["palette"]["accent"]
        self.assertEqual(accent["hex"], "#d9822b")
        self.assertEqual(L.linear_to_hex(accent["rgb_linear"]), "#d9822b")

    def test_drift_check_catches_a_second_gold_anywhere(self):
        import copy
        broken = copy.deepcopy(STYLE)
        broken["palette"]["accent"]["rgb_linear"] = [0.838, 0.52, 0.10]
        findings = L.palette_drift(broken)
        self.assertTrue(any("#ecbf59" in f["message"] for f in findings), findings)
        self.assertTrue(all(f["severity"] == "error" for f in findings))
        system = {"palette": {"accent": {"hex": "#ecbf59"}}}
        findings = L.palette_drift(STYLE, system)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["severity"], "error")
        good = {"palette": {"accent": {"hex": "#d9822b"}, "cool": {"hex": "#2f6f9f"}}}
        self.assertEqual(L.palette_drift(STYLE, good), [])

    def test_canonical_table_matches_graphics(self):
        canon = L.canonical_palette(STYLE)
        for role, hex_colour in STYLE["graphics"]["palette"].items():
            if role == "data_a":
                continue  # alias of cool
            self.assertEqual(canon[role]["hex"], hex_colour, role)
        fern = STYLE["fern_grade"]["color"]
        self.assertEqual(fern["drift_severity"], "error")
        for role, entry in fern["palette"].items():
            self.assertIn("oklch", entry, role)
            self.assertEqual(L.linear_to_hex(entry["rgb_linear"]), entry["hex"], role)

    def test_tone_steps_are_a_matte_ladder(self):
        steps = L.tone_steps(L.hex_to_linear("#d9822b"), 3)
        lums = [L.relative_luminance(s) for s in steps]
        self.assertEqual(lums, sorted(lums))
        self.assertAlmostEqual(steps[-1][0], L.hex_to_linear("#d9822b")[0], places=6)
        with self.assertRaises(ValueError):
            L.tone_steps((0.1, 0.1, 0.1), 1)

    def test_no_second_gold_typed_in_look_files(self):
        for rel in ("tools/blender/models/look.py", "tools/blender/models/sets.py",
                    "tools/blender/models/characters.py",
                    "tools/blender/techniques/lighting.py"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            # the old gold may only appear in prose explaining the drift
            for line in text.splitlines():
                if "ecbf59" in line.lower():
                    self.assertTrue(line.strip().startswith("#")
                                    or '"""' in line or "display" in line
                                    or "second gold" in line or "drift" in line,
                                    f"{rel}: {line}")


class EnvironmentPlan(unittest.TestCase):
    def test_every_kind_has_four_layers_and_no_problems(self):
        for kind in L.ENVIRONMENT_KINDS:
            plan = L.environment_plan(kind, target=(0, 0, 1.6), reach=12.0,
                                      azimuth_deg=-96)
            self.assertEqual(L.composition_problems(plan), [], kind)
            cov = L.plan_coverage(plan)
            self.assertEqual(sorted(cov["layers_present"]),
                             ["background", "foreground", "midground", "practicals"])
            self.assertLessEqual(cov["accent_share"], 0.05, kind)
            self.assertGreaterEqual(cov["practicals"], 3, kind)

    def test_plan_is_deterministic_and_seed_sensitive(self):
        a = L.environment_plan("office", reach=10, seed=7)
        b = L.environment_plan("office", reach=10, seed=7)
        c = L.environment_plan("office", reach=10, seed=8)
        self.assertEqual(a, b)
        self.assertNotEqual(a["layers"]["background"], c["layers"]["background"])

    def test_foreground_never_occludes_centre(self):
        for azimuth in (-140, -96, -40, 30, 170):
            plan = L.environment_plan("studio", target=(1, 2, 1.5), reach=9,
                                      azimuth_deg=azimuth)
            self.assertEqual(L.composition_problems(plan), [], azimuth)

    def test_aerial_reach_does_not_grow_a_wall(self):
        plan = L.environment_plan("campus", target=(0, 0, 1.4), reach=23,
                                  azimuth_deg=-98)
        tallest = max(i["size"][2] for i in plan["layers"]["background"])
        self.assertLess(tallest, 0.55 * 23)

    def test_unknown_kind_raises(self):
        with self.assertRaises(ValueError):
            L.environment_plan("void")


class CastPlan(unittest.TestCase):
    def test_roles_lead_and_stagger(self):
        plan = L.cast_plan(["official", "engineer", "citizen", "student"], lead=2)
        self.assertEqual([m["role"] for m in plan],
                         ["official", "engineer", "citizen", "student"])
        leads = [m for m in plan if m["lead"]]
        self.assertEqual(len(leads), 1)
        self.assertTrue(leads[0]["accent_trim"])
        self.assertEqual(sum(m["accent_trim"] for m in plan), 1)
        # lead stands toward camera (negative y at facing 0), others stagger
        self.assertLess(leads[0]["loc"][1], min(m["loc"][1] for m in plan if not m["lead"]))
        scales = {round(m["scale"], 3) for m in plan}
        self.assertGreater(len(scales), 2)  # not clones

    def test_unknown_or_empty_cast_raises(self):
        with self.assertRaises(ValueError):
            L.cast_plan([])
        with self.assertRaises(ValueError):
            L.cast_plan(["wizard"])
        with self.assertRaises(ValueError):
            L.cast_plan(["official"], lead=3)

    def test_style_declares_the_same_roles(self):
        self.assertEqual(tuple(STYLE["fern_grade"]["cast"]["roles"]), L.CAST_ROLES)


class Wiring(unittest.TestCase):
    def _text(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_shoot_dresses_every_studio_beat_by_default(self):
        text = self._text("tools/blender/models/look.py")
        self.assertIn('environment="studio"', text)
        self.assertIn("dress_set(target, reach, azimuth", text)
        self.assertIn("def tone_material", text)

    def test_sets_build_environment_cast_and_campus_practicals(self):
        text = self._text("tools/blender/models/sets.py")
        for needle in ("def dress_environment", "def people_row",
                       "ROLE_JACKETS", "windows-lit", "doorway",
                       "lamp-heads", "cast-plinth"):
            self.assertIn(needle, text)

    def test_characters_expose_declared_cast_api(self):
        text = self._text("tools/blender/models/characters.py")
        for needle in ("CAST = {", "def cast_member", "def cast_row",
                       "def declare_cast"):
            self.assertIn(needle, text)

    def test_look_thresholds_live_in_style(self):
        look = STYLE["fern_grade"]["look"]
        self.assertEqual(look["environment_layers_min"], 4)
        self.assertEqual(look["tone_steps"], 3)
        self.assertLessEqual(look["accent_share_max"], 0.05)


if __name__ == "__main__":
    unittest.main()
