"""Render profiles: the full render stays the contract render, the draft is
strictly cheaper on every lever, the cost file is named for the canvas it
measured, and the console survives a non-UTF-8 terminal.

The speed claims themselves are measured on the PC, not here: this file pins
the definitions those measurements are made against, so a profile cannot
drift into claiming a speed it does not buy.
"""
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from workflow import render_profiles as P  # noqa: E402
from workflow import console  # noqa: E402

CONTRACT = {"width": 1920, "height": 1080, "fps": 30}


class FullProfile(unittest.TestCase):
    def test_the_full_profile_is_the_render_as_before(self):
        full = P.resolve_profile("full")
        self.assertEqual(full["resolution"], None)  # the contract canvas
        self.assertEqual(full["taa_samples"], 24)
        self.assertEqual(full["grade"], "full")
        self.assertTrue(full["raytracing"])
        self.assertTrue(full["fast_gi"])
        self.assertEqual(P.effective_canvas(full, CONTRACT),
                         {"width": 1920, "height": 1080, "fps": 30})
        # the cost file keeps the plain tag, so every file written before
        # profiles still reads
        self.assertEqual(P.cost_tag(full, CONTRACT), "1920x1080")

    def test_the_draft_is_cheaper_on_every_lever(self):
        draft = P.resolve_profile("draft")
        full = P.resolve_profile("full")
        self.assertEqual(draft["resolution"], (1280, 720))  # 2.25x fewer pixels
        self.assertLess(draft["taa_samples"], full["taa_samples"])
        self.assertEqual(draft["grade"], "lite")
        self.assertFalse(draft["raytracing"])
        self.assertFalse(draft["fast_gi"])
        self.assertTrue(draft["trade_offs"])  # every lever says what it costs
        self.assertEqual(P.effective_canvas(draft, CONTRACT),
                         {"width": 1280, "height": 720, "fps": 30})
        self.assertEqual(P.cost_tag(draft, CONTRACT), "1280x720-draft")

    def test_the_short_profiles_are_vertical_and_the_final_is_the_shorts_canvas(self):
        import json
        canvas = json.loads((ROOT / "storyloom" / "config.json").read_text(encoding="utf-8"))["modes"]["short"]["canvas"]
        self.assertEqual(list(P.resolve_profile("short")["resolution"]), canvas)
        draft = P.resolve_profile("short-draft")
        self.assertEqual(draft["resolution"], (540, 960))
        self.assertLess(draft["taa_samples"], P.resolve_profile("short")["taa_samples"])

    def test_an_unknown_profile_or_override_is_refused(self):
        with self.assertRaises(ValueError):
            P.resolve_profile("turbo")
        with self.assertRaises(ValueError):
            P.resolve_profile("full", {"grade": "ultra"})
        with self.assertRaises(ValueError):
            P.resolve_profile("full", {"taa_samples": 0})
        with self.assertRaises(ValueError):
            P.resolve_profile("full", {"resolution": "720p"})
        with self.assertRaises(ValueError):
            P.resolve_profile("full", {"raytracing": "yes"})

    def test_overrides_change_only_what_they_name(self):
        probe = P.resolve_profile("full", {"grade": "off"})
        self.assertEqual(probe["grade"], "off")
        self.assertEqual(probe["taa_samples"], 24)
        self.assertTrue(probe["raytracing"])
        self.assertEqual(probe["name"], "full")


class ConsoleUtf8(unittest.TestCase):
    def test_a_cp1252_console_survives_greek_notes(self):
        # The default Windows console is cp1252, and the plan table carries
        # Greek notes: printing them there raised UnicodeEncodeError.
        raw = io.BytesIO()
        wrapped = io.TextIOWrapper(raw, encoding="cp1252")
        saved = sys.stdout
        sys.stdout = wrapped
        try:
            self.assertEqual(console.ensure_utf8_stdout(), "utf-8")
            sys.stdout.write("beat-06 note: Δέντρο — reversal\n")
            sys.stdout.flush()
            self.assertIn("Δέντρο".encode("utf-8"), raw.getvalue())
        finally:
            sys.stdout = saved
            wrapped.detach()

    def test_ensure_utf8_stdout_never_raises_without_a_stdout(self):
        saved = sys.stdout
        sys.stdout = None
        try:
            console.ensure_utf8_stdout()
        finally:
            sys.stdout = saved


if __name__ == "__main__":
    unittest.main()
