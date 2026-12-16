"""Fern-grade round 2 line B: geographic map + document viewer primitives.

Pure-Python checks pin the Natural Earth data (real coastlines, not a schematic),
its public-domain licence record, the projection, and the document text logic.
A Blender subprocess then builds both scenes from the catalog examples, runs
every action, and compares views/anchors/actions with workflow/scenes.json.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load_module(name):
    path = ROOT / "tools" / "blender" / "models" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


geo = load_module("geo_map")
doc = load_module("document_viewer")
CATALOG = json.loads((ROOT / "workflow" / "scenes.json").read_text(encoding="utf-8"))["scenes"]


class GeoData(unittest.TestCase):
    def test_licence_is_recorded_public_domain(self):
        self.assertIn("Public domain", geo.DATA_LICENCE)
        self.assertIn("Natural Earth", geo.DATA_SOURCE)
        self.assertEqual(geo.DATA_CREDIT, "Made with Natural Earth")

    def test_canada_is_real_geometry_not_a_schematic(self):
        rings = geo.parse_rings(geo.CANADA)
        points = [p for ring in rings for p in ring]
        self.assertGreaterEqual(len(rings), 40)          # mainland + arctic islands
        self.assertGreaterEqual(len(points), 1500)
        lons = [p[0] for p in points]
        lats = [p[1] for p in points]
        self.assertLess(min(lons), -140)                  # Yukon/Alaska border
        self.assertGreater(max(lons), -53)                # Newfoundland
        self.assertLess(min(lats), 42.5)                  # southern Ontario point
        self.assertGreater(max(lats), 82)                 # Ellesmere Island

    def test_borders_lakes_rivers_present(self):
        self.assertIn("Ontario", geo.PROVINCES)
        self.assertIn("Québec", geo.PROVINCES)
        self.assertGreaterEqual(len(geo.parse_rings(geo.LAKES)), 15)
        self.assertGreaterEqual(len(geo.parse_rings(geo.RIVERS)), 8)
        self.assertGreaterEqual(len(geo.parse_rings(geo.USA)), 10)

    def test_cities_and_projection(self):
        self.assertEqual(geo.CITIES["Ottawa"], (-75.702, 45.419))
        ottawa = geo.project(*geo.CITIES["Ottawa"])
        toronto = geo.project(*geo.CITIES["Toronto"])
        montreal = geo.project(*geo.CITIES["Montreal"])
        self.assertGreater(ottawa[1], toronto[1])         # Ottawa north of Toronto
        self.assertGreater(montreal[0], ottawa[0])        # Montreal east of Ottawa
        self.assertGreater(ottawa[0], toronto[0])

    def test_route_arcs_between_cities(self):
        pts = geo.route_points(geo.CITIES["Toronto"], geo.CITIES["Ottawa"])
        self.assertEqual(len(pts), 25)
        self.assertGreater(max(p[2] for p in pts), pts[0][2])
        end = geo.project(*geo.CITIES["Ottawa"])
        self.assertAlmostEqual(pts[-1][0], end[0], places=6)
        self.assertAlmostEqual(pts[-1][1], end[1], places=6)


class DocumentText(unittest.TestCase):
    def test_default_sheet_is_synthetic_from_verified_claims(self):
        text = "\n".join(doc.DEFAULT_BODY)
        for claim in ("125,000", "4,600", "NEXCOL", "AI-enabled"):
            self.assertIn(claim, text)
        self.assertEqual(doc.DEFAULT_STAMP, "RECONSTRUCTION")

    def test_highlight_phrase_found_exactly(self):
        found = doc.find_highlight(doc.DEFAULT_BODY, doc.DEFAULT_HIGHLIGHT)
        self.assertIsNotNone(found)
        line, start, end = found
        self.assertEqual(doc.DEFAULT_BODY[line][start:end], doc.DEFAULT_HIGHLIGHT)
        self.assertIsNone(doc.find_highlight(doc.DEFAULT_BODY, "not in the sheet"))

    def test_redactions_never_cover_the_highlight(self):
        hl = doc.find_highlight(doc.DEFAULT_BODY, doc.DEFAULT_HIGHLIGHT)[0]
        for count in (0, 1, 2, 4, 9):
            spans = doc.redaction_spans(doc.DEFAULT_BODY, count, hl)
            self.assertLessEqual(len(spans), 4)
            self.assertNotIn(hl, [s[0] for s in spans])


class CatalogEntries(unittest.TestCase):
    def test_geo_map_entry(self):
        entry = CATALOG["geo-map"]
        self.assertEqual(sorted(entry["views"]), ["city", "country", "region", "route"])
        self.assertEqual(sorted(entry["anchors"]),
                         ["canada", "montreal", "ontario", "ottawa", "toronto"])
        self.assertEqual(sorted(entry["actions"]), ["highlight", "pulse", "route"])
        self.assertEqual(entry["params"]["route"]["values"], ["corridor", "none"])
        self.assertEqual(entry["params"]["highlight"]["values"], ["canada", "ontario"])

    def test_document_viewer_entry_matches_module_defaults(self):
        entry = CATALOG["document-viewer"]
        self.assertEqual(sorted(entry["views"]), ["page", "phrase", "punch", "source", "wide"])
        self.assertEqual(sorted(entry["anchors"]), ["phrase", "source", "stamp", "title"])
        self.assertEqual(sorted(entry["actions"]), ["highlight", "punch", "redact"])
        self.assertEqual(entry["params"]["body"]["default"], doc.DEFAULT_BODY)
        self.assertEqual(entry["params"]["highlight"]["default"], doc.DEFAULT_HIGHLIGHT)
        self.assertEqual(entry["params"]["source"]["default"], doc.DEFAULT_SOURCE)


BUILD_SCRIPT = """
import json, sys
from pathlib import Path
root = Path(sys.argv[sys.argv.index("--") + 1])
sys.path.insert(0, str(root / "tools" / "blender"))
sys.path.insert(0, str(root / "tools" / "blender" / "models"))
import look, scenes
catalog = json.loads((root / "workflow" / "scenes.json").read_text(encoding="utf-8"))["scenes"]
out = {}
for name in ("geo-map", "document-viewer"):
    found = {"views": [], "anchors": set(), "actions": set(), "objects": 0}
    for params in catalog[name]["examples"]:
        look.open_set(8)
        s = scenes.SCENES[name](dict(params), 8)
        for fn, at, span in s.actions.values():
            fn(at * 8, at * 8 + span)
        found["views"] += [v for v in s.views if v not in found["views"]]
        found["anchors"] |= set(s.pins)
        found["actions"] |= set(s.actions)
        import bpy
        found["objects"] = max(found["objects"], len(bpy.data.objects))
    out[name] = {"views": sorted(found["views"]), "anchors": sorted(found["anchors"]),
                 "actions": sorted(found["actions"]), "objects": found["objects"]}
print("ROUND2_JSON " + json.dumps(out))
"""


class BlenderBuild(unittest.TestCase):
    def test_both_scenes_build_and_match_catalog(self):
        from toolchain import require_blender
        from workflow.config import blender_executable
        require_blender()
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "build_round2.py"
            script.write_text(BUILD_SCRIPT, encoding="utf-8")
            run = subprocess.run(
                [str(blender_executable(ROOT)), "--background", "--factory-startup",
                 "-P", str(script), "--", str(ROOT)],
                capture_output=True, text=True, cwd=ROOT, timeout=600)
        line = [ln for ln in run.stdout.splitlines() if ln.startswith("ROUND2_JSON ")]
        self.assertTrue(line, run.stdout[-1500:] + run.stderr[-1500:])
        found = json.loads(line[0][len("ROUND2_JSON "):])
        for name, real in found.items():
            for key in ("views", "anchors", "actions"):
                self.assertEqual(sorted(CATALOG[name][key]), real[key], f"{name}: {key}")
            self.assertGreater(real["objects"], 20, f"{name}: suspiciously empty set")


if __name__ == "__main__":
    unittest.main()
