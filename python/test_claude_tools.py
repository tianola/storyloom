"""The Claude-backed tools: the API wrapper and the API planner.

No network and no credits: the SDK client and the model's answers are replaced.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import claude_client as CC  # noqa: E402
import plan_storyboard as P  # noqa: E402


class FakeStream:
    def __init__(self, message):
        self.message = message

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        return self.message


class FakeAPI:
    """Records the request and answers with one message."""

    def __init__(self, text='{"ok": true}', stop="end_turn"):
        self.calls = []
        message = SimpleNamespace(stop_reason=stop, stop_details=SimpleNamespace(category="x", explanation="y"),
                                  content=[SimpleNamespace(type="thinking", thinking=""),
                                           SimpleNamespace(type="text", text=text)])
        outer = self

        class Messages:
            def stream(self, **kw):
                outer.calls.append(kw)
                return FakeStream(message)
        self.beta = SimpleNamespace(messages=Messages())


class Client(unittest.TestCase):
    def setUp(self):
        try:
            import anthropic  # noqa: F401
        except ImportError:
            self.skipTest("the anthropic package is not installed")

    def test_the_stable_part_is_a_cached_system_block_and_the_fallback_is_on(self):
        api = FakeAPI("hello")
        self.assertEqual(CC.ask_text("RULES", "beats", api=api), "hello")
        kw = api.calls[0]
        self.assertEqual(kw["model"], CC.MODEL)
        self.assertEqual(kw["system"][0]["cache_control"], {"type": "ephemeral"})
        self.assertEqual(kw["fallbacks"], "default")
        self.assertIn(CC.FALLBACK_BETA, kw["betas"])
        self.assertNotIn("thinking", kw)            # adaptive is the default; effort sets depth
        self.assertEqual(kw["output_config"]["effort"], "high")

    def test_structured_answers_carry_the_schema_and_the_images(self):
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "a.png"
            png.write_bytes(b"\x89PNG fake")
            api = FakeAPI('{"verdict": "pass"}')
            self.assertEqual(CC.ask_json("S", "U", {"type": "object"}, images=[png], api=api), {"verdict": "pass"})
            kw = api.calls[0]
            self.assertEqual(kw["output_config"]["format"]["type"], "json_schema")
            content = kw["messages"][0]["content"]
            self.assertEqual([c["type"] for c in content], ["image", "text"])
            self.assertEqual(content[0]["source"]["media_type"], "image/png")

    def test_a_refusal_or_a_cut_off_answer_is_an_error_not_a_blank(self):
        for stop in ("refusal", "max_tokens"):
            with self.subTest(stop), self.assertRaises(CC.ClaudeError):
                CC.ask_text("S", "U", api=FakeAPI("partial", stop=stop))


class ApiPlanner(unittest.TestCase):
    def test_rules_and_catalog_are_the_cached_part_and_beats_follow(self):
        seen = []
        ask = P.api_ask(lambda system, user: seen.append((system, user)) or '{"beats": {}}')
        prompt = "RULES\n\nSCENE CATALOG\nx\n\nBEATS (name, seconds on screen, narration)\n- a (5 s): hi"
        self.assertEqual(ask(prompt), '{"beats": {}}')
        system, user = seen[0]
        self.assertIn("SCENE CATALOG", system)
        self.assertNotIn("BEATS (", system)
        self.assertTrue(user.startswith("BEATS ("))

    def test_the_video_system_leads_the_cached_system_block(self):
        seen = []
        ask = P.api_ask(lambda system, user: seen.append((system, user)) or '{"beats": {}}')
        ask("RULES\n\nSCENE CATALOG\nx\n\nBEATS (name, seconds on screen, narration)\n- a (5 s): hi")
        system, _ = seen[0]
        self.assertIn("VIDEO SYSTEM", system)
        self.assertLess(system.index("VIDEO SYSTEM"), system.index("SCENE CATALOG"))

    def test_the_real_prompt_splits_before_the_beats(self):
        beats = [{"name": "a", "seconds": 5.0, "text": "x"}]
        prompt = P.build_prompt(beats, {}, ["one error"], {"beats": {}})
        self.assertIn(P.STABLE_END, prompt)
        self.assertLess(prompt.index("SCENE CATALOG"), prompt.index(P.STABLE_END))
        self.assertLess(prompt.index(P.STABLE_END), prompt.index("REJECTED"))   # errors are not cached

    def test_an_api_failure_stops_the_stage_with_the_reason(self):
        def broken(system, user):
            raise CC.ClaudeError("the Anthropic API key was refused")
        with self.assertRaises(SystemExit) as caught:
            P.api_ask(broken)("x\n\nBEATS (y")
        self.assertIn("key was refused", str(caught.exception))


class ModelRouting(unittest.TestCase):
    def setUp(self):
        self.saved = os.environ.pop(CC.ROUTING_ENV, None)

    def tearDown(self):
        if self.saved is None:
            os.environ.pop(CC.ROUTING_ENV, None)
        else:
            os.environ[CC.ROUTING_ENV] = self.saved

    def test_routing_is_off_by_default_and_changes_nothing(self):
        self.assertEqual(CC.model_for("plan"), CC.MODEL)
        self.assertEqual(CC.model_for("execute"), CC.MODEL)
        self.assertEqual(CC.model_for("search"), CC.MODEL)
        self.assertEqual(CC.model_for("qc"), CC.MODEL)

    def test_routing_opt_in_routes_by_role_but_never_qc_to_the_cheapest(self):
        os.environ[CC.ROUTING_ENV] = "1"
        self.assertEqual(CC.model_for("plan"), "claude-opus-5-5")
        self.assertEqual(CC.model_for("execute"), "claude-sonnet-5-5")
        self.assertEqual(CC.model_for("search"), "claude-haiku-5-5")
        self.assertEqual(CC.model_for("qc"), CC.MODEL)

    def test_an_unknown_role_falls_back_to_the_default_model(self):
        os.environ[CC.ROUTING_ENV] = "1"
        self.assertEqual(CC.model_for("something-else"), CC.MODEL)

    def test_the_model_actually_sent_follows_the_call_role(self):
        # The routing used to be dead: model_for() answered correctly while _call always sent
        # MODEL. This test pins the wire, not the lookup. The SDK is stubbed in sys.modules so
        # the test runs on a machine without the anthropic package installed.
        import sys
        from types import ModuleType
        stub = ModuleType("anthropic")
        for name in ("AuthenticationError", "RateLimitError", "APIStatusError",
                     "APIConnectionError"):
            setattr(stub, name, type(name, (Exception,), {}))
        saved = sys.modules.get("anthropic")
        sys.modules["anthropic"] = stub
        self.addCleanup(lambda: sys.modules.__setitem__("anthropic", saved)
                        if saved is not None else sys.modules.pop("anthropic", None))
        os.environ[CC.ROUTING_ENV] = "1"
        planner = FakeAPI("hello")
        CC.ask_text("S", "U", api=planner)
        self.assertEqual(planner.calls[0]["model"], "claude-opus-5-5")
        critic = FakeAPI('{"verdict": "pass"}')
        CC.ask_json("S", "U", {"type": "object"}, api=critic)
        self.assertEqual(critic.calls[0]["model"], CC.MODEL)
        worker = FakeAPI("hello")
        CC.ask_text("S", "U", api=worker, role="execute")
        self.assertEqual(worker.calls[0]["model"], "claude-sonnet-5-5")

    def test_the_routing_config_is_marked_unverified(self):
        config = CC.load_model_routing()
        self.assertIn("UNVERIFIED", config["status"])
        self.assertIn("verification_step", config)


if __name__ == "__main__":
    unittest.main()
