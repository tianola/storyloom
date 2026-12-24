"""ElevenLabs calls survive a busy server, explain a refusal, and never leave a broken cache.

No network: the opener is replaced, so these run anywhere and spend no credits.
"""
import base64
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import eleven  # noqa: E402
import narrate  # noqa: E402
from host_double import healthy_host  # noqa: E402
from workflow import voices  # noqa: E402

VOICE = "eleven:EXAVITQu4vr4xnSDxMaL"
GOOD = {"audio_base64": base64.b64encode(bytes(480)).decode(), "alignment": None}


class Answer(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def http_error(code, body=b"{}"):
    return urllib.error.HTTPError("https://api.elevenlabs.io", code, "reason", {}, io.BytesIO(body))


def opener(script):
    """Answers each call with the next item: an exception is raised, a dict is returned as JSON."""
    calls = []

    def open_(req, timeout):
        calls.append(req)
        item = script[len(calls) - 1]
        if isinstance(item, BaseException):
            raise item
        return Answer(json.dumps(item).encode())
    return open_, calls


class Calls(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.dict("os.environ", {"ELEVENLABS_API_KEY": "test-key"})
        patch.start()
        self.addCleanup(patch.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.waits = []

    def engine(self, script):
        open_, calls = opener(script)
        return eleven.ElevenEngine(Path(self.tmp.name), opener=open_, sleep=self.waits.append), calls


class Transport(Calls):
    def test_a_busy_server_is_retried_until_it_answers(self):
        e, calls = self.engine([http_error(429), http_error(503), urllib.error.URLError("reset"), GOOD])
        pcm, rate = e.create("Bad air.", VOICE)
        self.assertEqual((len(calls), rate), (4, 24000))
        self.assertEqual(self.waits, list(eleven.RETRY_WAITS[:3]))

    def test_a_refusal_is_not_retried_and_says_why(self):
        body = json.dumps({"detail": {"status": "quota_exceeded", "message": "You have 12 credits left."}}).encode()
        e, calls = self.engine([http_error(401, body)])
        with self.assertRaises(RuntimeError) as caught:
            e.create("Bad air.", VOICE)
        self.assertEqual(len(calls), 1)
        self.assertIn("HTTP 401", str(caught.exception))
        self.assertIn("12 credits left", str(caught.exception))
        self.assertNotIn("test-key", str(caught.exception))

    def test_it_gives_up_after_the_last_wait(self):
        e, calls = self.engine([http_error(500)] * (len(eleven.RETRY_WAITS) + 1))
        with self.assertRaises(RuntimeError):
            e.create("Bad air.", VOICE)
        self.assertEqual(len(calls), len(eleven.RETRY_WAITS) + 1)

    def test_a_damaged_cache_entry_is_fetched_again_and_replaced(self):
        e, calls = self.engine([GOOD, GOOD])
        e.create("Bad air.", VOICE)
        (entry,) = Path(self.tmp.name).glob("*.json")
        entry.write_text('{"audio_base64": "AAAA', encoding="utf-8")   # cut off mid-write
        e.create("Bad air.", VOICE)
        self.assertEqual(len(calls), 2)
        self.assertIn("audio_base64", json.loads(entry.read_text(encoding="utf-8")))
        self.assertEqual([p.name for p in Path(self.tmp.name).iterdir()], [entry.name])  # no temporaries


V4 = "eleven:EXAVITQu4vr4xnSDxMaL@eleven_v4"
LINES = ["Bad air.", "[sigh] No.", "It was us."]


def take_answer(lines=LINES, said=0.6, pause=0.5):
    """What the API returns for one take: an MP3 with a tone per line and silence between, and the
    time of every character, the spaces that join the lines included."""
    rate, sound, chars, starts, ends, at = 44100, [], [], [], [], 0.0
    for i, line in enumerate(lines):
        if i:
            chars.append(" "), starts.append(at), ends.append(at + pause)
            sound.append(np.zeros(round(pause * rate)))
            at += pause
        t = np.arange(round(said * rate)) / rate
        sound.append(0.4 * np.sin(2 * np.pi * (300 + 200 * i) * t))
        for k, c in enumerate(line):
            chars.append(c), starts.append(at + k * said / len(line)), ends.append(at + (k + 1) * said / len(line))
        at += said
    pcm = (np.concatenate(sound) * 32767).astype("<i2").tobytes()
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
                          "-b:a", "128k", "-f", "mp3", "-"], input=pcm, capture_output=True, check=True).stdout
    return {"audio_base64": base64.b64encode(mp3).decode(),
            "alignment": {"characters": chars, "character_start_times_seconds": starts,
                          "character_end_times_seconds": ends}}


def pitch(x, rate):
    return np.argmax(np.abs(np.fft.rfft(x))) * rate / len(x)


class Models(Calls):
    """The model is part of the voice name; what an older episode asked for does not change."""

    def sent(self, voice, answer, **kw):
        e, calls = self.engine([answer])
        e.create("Bad air.", voice, **kw)
        return calls[0].full_url, json.loads(calls[0].data)

    def test_a_voice_without_a_model_is_asked_for_exactly_as_before(self):
        url, body = self.sent(VOICE, GOOD)
        self.assertTrue(url.endswith("/EXAVITQu4vr4xnSDxMaL/with-timestamps?output_format=pcm_24000"), url)
        self.assertEqual(body, {"text": "Bad air.", "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}})
        self.assertEqual([p.stem for p in Path(self.tmp.name).glob("*.json")], ["95b32fcff7356133ed62"])

    def test_v4_is_asked_for_by_name_and_decoded_to_48k(self):
        e, calls = self.engine([take_answer(["Bad air."])])
        e.sample_rate = 48000
        pcm, rate = e.create("Bad air.", V4)
        self.assertTrue(calls[0].full_url.endswith("/EXAVITQu4vr4xnSDxMaL/with-timestamps?output_format=mp3_44100_128"))
        self.assertEqual(json.loads(calls[0].data), {"text": "Bad air.", "model_id": "eleven_v4"})
        self.assertEqual(rate, 48000)
        self.assertAlmostEqual(len(pcm) / rate, 0.7, delta=0.12)
        self.assertAlmostEqual(pitch(pcm, rate), 300, delta=5)

    def test_v4_refuses_a_speed_it_would_ignore(self):
        e, calls = self.engine([])
        with self.assertRaisesRegex(ValueError, "no speed"):
            e.create("Bad air.", V4, speed=1.1)
        self.assertEqual(calls, [])

    def test_an_unknown_model_is_refused_before_it_is_bought(self):
        e, calls = self.engine([])
        with self.assertRaisesRegex(ValueError, "eleven_v9"):
            e.create("Bad air.", "eleven:EXAVITQu4vr4xnSDxMaL@eleven_v9")
        self.assertEqual(calls, [])


class Takes(Calls):
    def test_a_take_is_one_request_cut_into_its_lines(self):
        e, calls = self.engine([take_answer()])
        e.sample_rate = 48000
        parts = e.create_take(LINES, V4)
        self.assertEqual(json.loads(calls[0].data)["text"], "Bad air. [sigh] No. It was us.")
        self.assertEqual(len(parts), 3)
        for i, (pcm, times) in enumerate(parts):
            self.assertAlmostEqual(pitch(pcm, 48000), 300 + 200 * i, delta=5)
            self.assertEqual("".join(times["characters"]), LINES[i])
            self.assertLessEqual(times["character_end_times_seconds"][-1], len(pcm) / 48000 + 0.001)
            self.assertGreater(times["character_end_times_seconds"][-1] - times["character_start_times_seconds"][0], 0.5)
        # the pause the voice made between two lines is still there when they are put back together
        self.assertAlmostEqual(sum(len(p) for p, _ in parts) / 48000, 3 * 0.6 + 2 * 0.5, delta=0.2)
        e.create_take(LINES, V4)
        self.assertEqual(len(calls), 1)

    def test_late_timing_neither_clips_a_line_nor_delays_its_first_word(self):
        """Measured on real takes: the full stop holds the pause and the next word is marked up to 0.3 s
        after it is heard, so cutting between the two marks cut into the word."""
        answer = take_answer()
        times = answer["alignment"]
        starts, ends = times["character_start_times_seconds"], times["character_end_times_seconds"]
        for line in LINES[1:]:
            i = "".join(times["characters"]).index(line)
            ends[i - 2] = starts[i - 1] = starts[i] + 0.12      # the full stop, then the space
            ends[i - 1] = starts[i] = starts[i] + 0.18
            ends[i] = max(ends[i], starts[i])
        e, _ = self.engine([answer])
        e.sample_rate = 48000
        for i, (pcm, moved) in enumerate(e.create_take(LINES, V4)):
            loud = np.flatnonzero(np.abs(pcm) > 0.05) / 48000
            self.assertAlmostEqual(loud[-1] - loud[0], 0.6, delta=0.03)          # the whole line is there
            self.assertAlmostEqual(moved["character_start_times_seconds"][0], loud[0], delta=0.03)
            self.assertLess(np.abs(pcm[:480]).max(), 0.01)

    def test_a_take_without_timing_cannot_be_cut(self):
        e, _ = self.engine([dict(take_answer(), alignment=None)])
        e.sample_rate = 48000
        with self.assertRaisesRegex(RuntimeError, "no timing"):
            e.create_take(LINES, V4)

    def test_a_take_whose_timing_misses_a_line_is_refused(self):
        e, _ = self.engine([take_answer(LINES[:2])])
        e.sample_rate = 48000
        with self.assertRaisesRegex(RuntimeError, "It was us"):
            e.create_take(LINES, V4)

    def test_narration_in_takes_writes_one_file_and_one_timing_per_line(self):
        e, calls = self.engine([take_answer(LINES[:2]), take_answer(LINES[2:])])
        us = [{"id": f"u{i:03d}", "text": t.split("] ")[-1], "spoken": t, "take": n}
              for i, (t, n) in enumerate(zip(LINES, (1, 1, 2)), 1)]
        out = Path(self.tmp.name) / "vo"

        def cloud(cache, rate):
            e.sample_rate = rate
            return e
        with mock.patch.object(narrate, "eleven_engine", cloud):
            manifest = narrate.synthesize({"voice": V4, "speed": 1.0, "utterances": us}, out, narrate.NoLocalEngine())
        self.assertEqual((len(calls), manifest["sampleRate"]), (2, 48000))
        self.assertEqual([u["id"] for u in manifest["utterances"]], ["u001", "u002", "u003"])
        self.assertEqual(manifest["utterances"][1]["startSample"], manifest["utterances"][0]["endSample"])
        for u in manifest["utterances"]:
            timing = json.loads((out / f"{u['id']}.align.json").read_text(encoding="utf-8"))
            marks = eleven.word_marks(u["text"], timing["alignment"])
            self.assertEqual([w for w, _, _ in marks], u["text"].split())
            self.assertLessEqual(marks[-1][2], u["samples"] / 48000 + 0.001)

    def test_exact_word_times_need_no_onnx(self):
        """word_marks.py used to stop at the missing package before it looked at who spoke."""
        import word_marks
        e, _ = self.engine([take_answer()])
        film = Path(self.tmp.name) / "film"
        request = {"voice": V4, "speed": 1.0, "utterances": [
            {"id": f"u{i:03d}", "text": t.split("] ")[-1], "spoken": t, "take": 1} for i, t in enumerate(LINES, 1)]}
        (film / "script").mkdir(parents=True)
        (film / "script" / "narration-request-en.json").write_text(json.dumps(request), encoding="utf-8")

        def cloud(cache, rate):
            e.sample_rate = rate
            return e
        with mock.patch.object(narrate, "eleven_engine", cloud), mock.patch.dict(sys.modules, {"onnx": None}), \
                contextlib.redirect_stdout(io.StringIO()):
            narrate.write_manifest(narrate.synthesize(request, film / "vo", narrate.NoLocalEngine()),
                                   film / "vo" / "manifest-en.json")
            self.assertEqual(word_marks.main(["--episode", str(film)]), 0)
        marks = json.loads((film / "vo" / "word_marks-en.json").read_text(encoding="utf-8"))
        self.assertEqual([len(m["words"]) for m in marks.values()], [2, 1, 3])

    def test_only_a_voice_that_reads_in_takes_may_be_given_one(self):
        request = {"voice": VOICE, "speed": 1.0, "utterances": [{"id": "u001", "text": "Bad air.", "take": 1}]}
        with self.assertRaisesRegex(ValueError, "one take"):
            narrate.validate_request(request)
        with self.assertRaisesRegex(ValueError, "whole number"):
            narrate.validate_request(dict(request, voice=V4, utterances=[{"id": "u001", "text": "x", "take": 0}]))

    def test_mixed_voices_are_written_at_the_rate_they_all_have(self):
        us = [{"id": "u001", "text": "a"}, {"id": "u002", "text": "b", "voice": VOICE}]
        self.assertEqual(narrate.output_rate({"voice": V4, "utterances": us}), 24000)
        self.assertEqual(narrate.output_rate({"voice": V4, "utterances": us[:1]}), 48000)
        self.assertEqual(voices.rate_of("af_heart"), 24000)


class CloudOnlyNarration(unittest.TestCase):
    """An episode spoken entirely by ElevenLabs does not need Kokoro installed, downloaded or loaded."""

    def run_main(self, voice, host):
        loaded = []
        with tempfile.TemporaryDirectory() as tmp:
            req = Path(tmp) / "request.json"
            req.write_text(json.dumps({"voice": voice, "speed": 1.0,
                                       "utterances": [{"id": "u001", "text": "Bad air."}]}), encoding="utf-8")
            err = io.StringIO()
            with mock.patch.object(narrate, "eleven_engine",
                                   lambda d, rate: eleven.ElevenEngine(d, fetch=lambda v, b: GOOD, sample_rate=rate)), \
                    contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                code = narrate.main(["--input", str(req), "--output", str(Path(tmp) / "vo")],
                                    engine_factory=lambda *a: loaded.append(a), host=host)
            wrote = (Path(tmp) / "vo" / "manifest-en.json").is_file()
        return code, loaded, wrote, err.getvalue()

    def test_no_weights_and_no_kokoro_module_still_narrate(self):
        host = healthy_host(ROOT, missing_modules=["kokoro_onnx"])
        code, loaded, wrote, _ = self.run_main(VOICE, host)
        self.assertEqual((code, loaded, wrote), (0, [], True))

    def test_a_local_voice_still_needs_the_preflight_and_the_weights(self):
        host = healthy_host(ROOT, missing_modules=["kokoro_onnx"])
        code, loaded, wrote, _ = self.run_main("af_heart", host)
        self.assertEqual((code, loaded, wrote), (narrate.REFUSED, [], False))

    def test_a_local_voice_without_model_arguments_is_an_error_not_a_crash(self):
        code, loaded, wrote, err = self.run_main("af_heart", healthy_host(ROOT))
        self.assertEqual((code, wrote), (3, False))
        self.assertIn("--model", err)


if __name__ == "__main__":
    unittest.main()
