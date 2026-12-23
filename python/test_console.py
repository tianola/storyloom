import json
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from datetime import datetime
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from console import server as S  # noqa: E402


class ConsoleTests(unittest.TestCase):
    def test_scan_episodes_reads_stage_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "ep-a" / "qc").mkdir(parents=True)
            (work / "ep-a" / "qc" / "make-episode.json").write_text(
                json.dumps({"script": {"finished": "2026-12-01T10:00:00"}}))
            (work / "shorts-v1").mkdir()
            (work / "scratch").mkdir()
            (work / "requests").mkdir()
            rows = {r["name"]: r for r in S.scan_episodes(work)}
            self.assertEqual(set(rows), {"ep-a", "shorts-v1"})
            self.assertEqual(rows["shorts-v1"]["kind"], "short")
            self.assertEqual(rows["ep-a"]["stages"][0]["finished"], "2026-12-01T10:00:00")
            self.assertIsNone(rows["ep-a"]["stages"][1]["finished"])

    def test_save_request_validates_and_never_reuses_a_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = datetime(2026, 12, 23, 9, 0)
            with self.assertRaises(ValueError):
                S.save_request({"kind": "long", "topic": "  "}, tmp, now)
            with self.assertRaises(ValueError):
                S.save_request({"kind": "movie", "topic": "x"}, tmp, now)
            a = S.save_request({"kind": "short", "topic": "../../etc GPS dot"}, tmp, now)
            b = S.save_request({"kind": "short", "topic": "../../etc GPS dot"}, tmp, now)
            self.assertNotEqual(a["id"], b["id"])
            self.assertNotIn("/", a["id"])
            self.assertEqual(a["length_s"], 45)
            self.assertEqual(len(S.list_requests(tmp)), 2)

    def test_job_command_rejects_unknown_episode_and_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "ep-a").mkdir()
            runner = S.JobRunner(Path(tmp) / "runs")
            for bad in ("../x", "nope", None):
                with self.assertRaises(ValueError):
                    runner.command(bad, {}, tmp)
            cmd = runner.command("ep-a", {"from": "render", "only": ["qc", "rm -rf"], "force": True, "dry_run": True}, tmp)
            self.assertIn("--dry-run", cmd)
            self.assertEqual(cmd[cmd.index("--only") + 1], "qc")
            self.assertEqual(cmd[cmd.index("--from") + 1], "render")

    def test_a_short_folder_and_a_short_request_run_make_short(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "short-gps" / "qc").mkdir(parents=True)
            (work / "short-gps" / "brief.json").write_text(json.dumps({"kind": "short", "topic": "GPS", "language": "en"}))
            (work / "short-gps" / "qc" / "make-short.json").write_text(json.dumps(
                {"script:en": {"finished": "2026-12-01T10:00:00"}, "render:en:short-draft": {"finished": "2026-12-01T11:00:00"},
                 "render:en:short": {"finished": "2026-12-02T11:00:00"}}))
            row = S.scan_episodes(work)[0]
            self.assertEqual((row["kind"], row["builder"], row["lang"]), ("short", "short", "en"))
            stages = {s["id"]: s["finished"] for s in row["stages"]}
            self.assertEqual(stages["render"], "2026-12-02T11:00:00")
            self.assertIsNone(stages["qc"])

            runner = S.JobRunner(work / "runs")
            cmd = runner.command("short-gps", {"from": "render", "final": True, "force": True}, work)
            self.assertTrue(cmd[1].endswith("make_short.py"))
            self.assertIn("--final", cmd)
            self.assertNotIn("--force", cmd)          # make_short has no such flag

            requests = work / "requests"
            short = S.save_request({"kind": "short", "topic": "GPS"}, requests)
            long = S.save_request({"kind": "long", "topic": "GPS"}, requests)
            cmd = runner.request_command(short["id"], requests)
            self.assertEqual(Path(cmd[cmd.index("--brief") + 1]), requests / short["id"] / "brief.json")
            for bad in (long["id"], "../x", "nope", None):
                with self.assertRaises(ValueError):
                    runner.request_command(bad, requests)

    @unittest.skipIf(sys.platform == "win32", "uses a POSIX shell")
    def test_stop_ends_the_children_of_a_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            runner, mark = S.JobRunner(Path(tmp) / "runs"), Path(tmp) / "child-survived"
            job = runner.start(["sh", "-c", f"(sleep 1; touch {mark}) & wait"], "x")
            self.assertTrue(runner.stop(job))
            runner.find(job)["proc"].wait(5)
            time.sleep(1.3)
            self.assertFalse(mark.exists())

    def test_one_job_at_a_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            runner = S.JobRunner(Path(tmp))
            runner.start([sys.executable, "-c", "import time; time.sleep(2)"], "a")
            with self.assertRaises(RuntimeError):
                runner.start([sys.executable, "-c", "pass"], "b")
            runner.stop(runner.current["id"])
            runner.current["proc"].wait(5)

    def test_job_log_tail(self):
        with tempfile.TemporaryDirectory() as tmp:
            runner = S.JobRunner(Path(tmp))
            job = runner.start([sys.executable, "-c", "print('γεια')"], "a")
            runner.current["proc"].wait(10)
            out = runner.tail(job)
            self.assertIn("γεια", out["text"])
            self.assertEqual(out["exit"], 0)
            self.assertEqual(runner.tail(job, out["offset"])["text"], "")

    def test_chat_falls_back_and_extracts_brief(self):
        backends = [{"name": "omniroute", "base": "http://x/v1", "key": "", "model": "free/best"},
                    {"name": "ollama", "base": "http://y/v1", "key": "", "model": "llama"}]
        reply = 'Ναι.\n```brief\n{"kind": "short", "title": "GPS", "topic": "t"}\n```'

        def post(url, body, key):
            if url.startswith("http://x"):
                raise OSError("down")
            self.assertEqual(body["messages"][0]["role"], "system")
            return {"choices": [{"message": {"content": reply}}]}

        out = S.chat([{"role": "user", "content": "hi"}, {"role": "system", "content": "ignored"}], backends, post)
        self.assertEqual(out["backend"], "ollama:llama")
        self.assertEqual(out["brief"]["kind"], "short")

    def test_chat_reports_when_every_backend_is_down(self):
        def post(*a):
            raise OSError("down")
        with self.assertRaises(ConnectionError):
            S.chat([{"role": "user", "content": "hi"}],
                   [{"name": "omniroute", "base": "http://x/v1", "key": "", "model": "m"}], post)

    def test_extract_brief_ignores_bad_json(self):
        self.assertIsNone(S.extract_brief("```brief\n{nope}\n```"))
        self.assertIsNone(S.extract_brief("plain"))

    def test_bind_free_skips_a_taken_port(self):
        first = S.bind_free(18700)
        try:
            taken = first.server_address[1]
            second = S.bind_free(taken)
            try:
                self.assertGreater(second.server_address[1], taken)
            finally:
                second.server_close()
        finally:
            first.server_close()

    def test_http_serves_page_and_refuses_foreign_origin(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        try:
            self.assertIn(b"Storyloom", urllib.request.urlopen(base + "/").read())
            req = urllib.request.Request(base + "/api/requests", b"{}", {"Origin": "https://evil.example"})
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(req)
            self.assertEqual(cm.exception.code, 403)
        finally:
            httpd.shutdown()


if __name__ == "__main__":
    unittest.main()
