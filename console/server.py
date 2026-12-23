#!/usr/bin/env python3
"""Storyloom console: a local control page for the PC.

Standard library only. Binds to 127.0.0.1. It does four things:
  - lists episodes under work/ and shows each make_episode stage from qc/make-episode.json;
  - saves a request (long-form or short-form) as work/requests/<id>/brief.json;
  - runs tools/make_episode.py (long) or tools/make_short.py (short) as a job, one at a time, with a live log;
  - chats with a free LLM (OmniRoute on localhost, then Ollama) and turns a decided idea into a request.

Nothing here calls a paid API. The chat never starts a job by itself.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
REQUESTS = WORK / "requests"
RUNS = ROOT / "console" / "runs"
STATIC = Path(__file__).resolve().parent / "static"

STAGES = ["script", "narration", "shots", "captions", "lengths", "plan", "ingest", "render", "assemble", "qc"]
SHORT_STAGES = ["script", "voice", "plan", "render", "assemble", "qc"]      # tools/make_short.py
KINDS = {"long": "Long-form", "short": "Short-form"}
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


# ---------------------------------------------------------------- config

def load_env_local(path=None):
    """KEY=VALUE lines of .env.local. Values are never printed or returned over HTTP."""
    path = path or ROOT / ".env.local"
    out = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        out[key.strip()] = value.strip().strip('"').strip("'")
    return out


def llm_backends(env=None):
    """Free backends in the order they are tried: OmniRoute, then Ollama."""
    file_env = load_env_local()
    get = lambda k, d="": (env or os.environ).get(k) or file_env.get(k) or d
    return [
        {"name": "omniroute", "base": get("OMNIROUTE_BASE_URL", "http://localhost:20128/v1").rstrip("/"),
         "key": get("OMNIROUTE_API_KEY"), "model": get("CONSOLE_MODEL", get("OMNIROUTE_MODEL", "free/best"))},
        {"name": "ollama", "base": get("OLLAMA_BASE_URL", "http://localhost:11434/v1").rstrip("/"),
         "key": "", "model": get("CONSOLE_OLLAMA_MODEL", "")},
    ]


# ---------------------------------------------------------------- episodes

def python_for_jobs():
    """The project's venv when it is there: the voice, scipy and Pillow live in it, not in the system Python."""
    for name in ("Scripts/python.exe", "bin/python"):
        if (ROOT / ".venv" / name).is_file():
            return str(ROOT / ".venv" / name)
    return sys.executable


def is_short(folder):
    """True for a folder tools/make_short.py owns (the older work/shorts-vNN have their own scripts)."""
    return folder.name.startswith("short-") and (folder / "brief.json").is_file()


def short_stages(state):
    """Latest finish of each short stage over languages and draft/final (keys are stage:lang[:profile])."""
    return [{"id": s, "finished": max((r.get("finished") or "" for k, r in state.items() if k.split(":")[0] == s),
                                      default="") or None} for s in SHORT_STAGES]


def slugify(text):
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:48].strip("-")


def _read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def scan_episodes(work=None):
    """Every work/ folder that looks like an episode, newest activity first."""
    work = Path(work or WORK)
    rows = []
    for d in sorted(p for p in work.iterdir() if p.is_dir()) if work.exists() else []:
        if d.name == "requests":
            continue
        state = _read_json(d / "qc" / "make-episode.json")
        is_episode = state is not None or (d / "script").is_dir() or (d / "storyboard.json").exists()
        kind = "short" if d.name.startswith("shorts-") or "short" in d.name else "long"
        if not is_episode and kind != "short":
            continue
        if is_short(d):
            log = d / "qc" / "make-short.json"
            rows.append({"name": d.name, "kind": "short", "stages": short_stages(_read_json(log) or {}),
                         "touched": max(f.stat().st_mtime for f in (log, d) if f.exists()), "runnable": True,
                         "builder": "short", "lang": (_read_json(d / "brief.json") or {}).get("language"),
                         "has_storyboard": any(d.glob("storyboard*.json"))})
            continue
        state = state or {}
        stages = [{"id": s, "finished": (state.get(s) or {}).get("finished")} for s in STAGES]
        try:
            touched = max(f.stat().st_mtime for f in (d / "qc" / "make-episode.json", d) if f.exists())
        except OSError:
            touched = 0
        rows.append({"name": d.name, "kind": kind, "stages": stages, "touched": touched,
                     "runnable": (d / "script").is_dir() or bool(state),
                     "has_storyboard": (d / "storyboard.json").exists()})
    rows.sort(key=lambda r: r["touched"], reverse=True)
    return rows


def list_requests(requests_dir=None):
    requests_dir = Path(requests_dir or REQUESTS)
    out = []
    for d in sorted(requests_dir.glob("*/brief.json"), reverse=True) if requests_dir.exists() else []:
        brief = _read_json(d)
        if isinstance(brief, dict):
            out.append({"id": d.parent.name, **brief})
    return out


def save_request(data, requests_dir=None, now=None):
    """Writes brief.json. Rejects an empty topic; the folder name is derived, never taken from the client."""
    requests_dir = Path(requests_dir or REQUESTS)
    kind = data.get("kind")
    topic = (data.get("topic") or "").strip()
    if kind not in KINDS:
        raise ValueError("kind must be long or short")
    if not topic:
        raise ValueError("topic is empty")
    now = now or datetime.now()
    base = f"{now:%Y-%m-%d}-{kind}-{slugify(data.get('title') or topic) or 'request'}"
    folder, n = requests_dir / base, 2
    while folder.exists():
        folder = requests_dir / f"{base}-{n}"
        n += 1
    folder.mkdir(parents=True)
    brief = {
        "kind": kind,
        "title": (data.get("title") or topic)[:120],
        "topic": topic[:2000],
        "hook": (data.get("hook") or "")[:500],
        "language": data.get("language") if data.get("language") in ("el", "en") else "el",
        "length_s": int(data["length_s"]) if str(data.get("length_s") or "").isdigit() else (45 if kind == "short" else 480),
        "notes": (data.get("notes") or "")[:4000],
        "created": now.isoformat(timespec="seconds"),
        "status": "idea",
    }
    (folder / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"id": folder.name, **brief}


# ---------------------------------------------------------------- jobs

class JobRunner:
    """One job at a time: the repo rule is never two Blender or make_episode runs at once."""

    def __init__(self, runs_dir=RUNS):
        self.runs = Path(runs_dir)
        self.lock = threading.Lock()
        self.current = None
        self.history = []

    def command(self, episode, opts, work=None):
        work = Path(work or WORK)
        if not SLUG_RE.match(episode or "") or not (work / episode).is_dir():
            raise ValueError("unknown episode")
        if is_short(work / episode):
            cmd = [python_for_jobs(), str(ROOT / "tools" / "make_short.py"), "--episode", str(work / episode)]
            if opts.get("lang") in ("el", "en"):
                cmd += ["--lang", opts["lang"]]
            if opts.get("from") in SHORT_STAGES:
                cmd += ["--from", opts["from"]]
            for flag in ("final", "dry_run"):
                if opts.get(flag):
                    cmd.append("--" + flag.replace("_", "-"))
            return cmd
        cmd = [python_for_jobs(), str(ROOT / "tools" / "make_episode.py"), "--episode", str(work / episode)]
        if opts.get("lang") in ("el", "en"):
            cmd += ["--lang", opts["lang"]]
        if opts.get("dry_run"):
            cmd.append("--dry-run")
        if opts.get("from") in STAGES:
            cmd += ["--from", opts["from"]]
        only = [s for s in (opts.get("only") or []) if s in STAGES]
        if only:
            cmd += ["--only", ",".join(only)]
        if opts.get("force"):
            cmd.append("--force")
        return cmd

    def request_command(self, request, requests_dir=None):
        """A saved short request -> the draft of it. A long request still needs its script written first."""
        path = Path(requests_dir or REQUESTS) / str(request) / "brief.json"
        brief = _read_json(path) if SLUG_RE.match(request or "") else None
        if not isinstance(brief, dict):
            raise ValueError("unknown request")
        if brief.get("kind") != "short":
            raise ValueError("Μόνο τα short τρέχουν κατευθείαν από αίτημα")
        return [python_for_jobs(), str(ROOT / "tools" / "make_short.py"), "--brief", str(path)]

    def start(self, cmd, label):
        with self.lock:
            if self.current and self.current["proc"].poll() is None:
                raise RuntimeError("busy")
            self.runs.mkdir(parents=True, exist_ok=True)
            job_id = datetime.now().strftime("%Y%m%d-%H%M%S")
            log_path = self.runs / f"{job_id}.log"
            log = open(log_path, "wb")
            proc = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                    start_new_session=os.name != "nt",
                                    env={**os.environ, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"})
            self.current = {"id": job_id, "label": label, "cmd": cmd, "proc": proc, "log": log, "path": log_path,
                            "started": time.time()}
            self.history.insert(0, self.current)
            return job_id

    def describe(self, job):
        code = job["proc"].poll()
        return {"id": job["id"], "label": job["label"], "running": code is None, "exit": code,
                "started": job["started"]}

    def find(self, job_id):
        return next((j for j in self.history if j["id"] == job_id), None)

    def tail(self, job_id, offset=0):
        job = self.find(job_id)
        if not job:
            return None
        data = job["path"].read_bytes() if job["path"].exists() else b""
        return {"text": data[offset:].decode("utf-8", errors="replace"), "offset": len(data), **self.describe(job)}

    def stop(self, job_id):
        job = self.find(job_id)
        if job and job["proc"].poll() is None:
            # the job's own children too: a Blender left running would write into the next job's files
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(job["proc"].pid)], capture_output=True)
            else:
                os.killpg(job["proc"].pid, signal.SIGTERM)
            return True
        return False


# ---------------------------------------------------------------- chat

SYSTEM_PROMPT = """You are the assistant inside the Storyloom console, a local tool that turns a topic into a video.
Two kinds of video: LONG (animated documentary, about 8 minutes, a living 3D world, Greek or English narration)
and SHORT (vertical short for Reels/Shorts/TikTok, 30-60 seconds, a hook in the first 2 seconds).
Reply in the language the person writes in (usually Greek). Be concrete and brief.
Help the person decide a topic, a hook, a length and what makes people keep watching. Everything must stay free:
never suggest a paid service. When the person has settled on an idea, end your reply with one fenced block:
```brief
{"kind": "long or short", "title": "...", "topic": "one or two sentences", "hook": "first line the viewer hears", "language": "el or en", "length_s": 45, "notes": "..."}
```
Write that block only when the idea is settled, not before."""

BRIEF_RE = re.compile(r"```brief\s*(\{.*?\})\s*```", re.S)


def extract_brief(text):
    m = BRIEF_RE.search(text or "")
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def _post_json(url, body, key="", timeout=120):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _ollama_model(base):
    """First installed Ollama model, or None."""
    try:
        with urllib.request.urlopen(base.removesuffix("/v1") + "/api/tags", timeout=3) as resp:
            models = json.loads(resp.read().decode("utf-8")).get("models") or []
        return models[0]["name"] if models else None
    except (OSError, ValueError, KeyError):
        return None


def chat(messages, backends=None, post=_post_json):
    """Tries each free backend in order. Returns reply text, backend name and any brief the reply carries."""
    backends = backends or llm_backends()
    history = [{"role": m["role"], "content": str(m["content"])[:8000]}
               for m in messages[-20:] if m.get("role") in ("user", "assistant")]
    errors = []
    for b in backends:
        model = b["model"] or (_ollama_model(b["base"]) if b["name"] == "ollama" else None)
        if not model:
            errors.append(f"{b['name']}: no model")
            continue
        try:
            out = post(b["base"] + "/chat/completions",
                       {"model": model, "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + history,
                        "temperature": 0.7}, b["key"])
            text = out["choices"][0]["message"]["content"] or ""
            return {"reply": text, "backend": f"{b['name']}:{model}", "brief": extract_brief(text)}
        except (OSError, ValueError, KeyError, IndexError) as exc:
            errors.append(f"{b['name']}: {type(exc).__name__}")
    raise ConnectionError("; ".join(errors) or "no backend")


def ai_status(backends=None):
    """Which free backends answer right now (a fast GET, no tokens spent)."""
    out = []
    for b in backends or llm_backends():
        url = b["base"] + "/models"
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {b['key']}"} if b["key"] else {})
        try:
            with urllib.request.urlopen(req, timeout=3):
                out.append({"name": b["name"], "up": True})
        except urllib.error.HTTPError:
            out.append({"name": b["name"], "up": True, "note": "needs a key" if not b["key"] else ""})
        except OSError:
            out.append({"name": b["name"], "up": False})
    return out


# ---------------------------------------------------------------- http

JOBS = JobRunner()


class Handler(BaseHTTPRequestHandler):
    server_version = "StoryloomConsole"

    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        raw = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(min(n, 1_000_000)) or b"{}")
        except ValueError:
            return {}

    def _local_origin(self):
        """Blocks a web page on another origin from driving the console through the browser."""
        origin = self.headers.get("Origin")
        return origin is None or origin.split("//", 1)[-1].split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path == "/api/state":
            return self._send(200, {"episodes": scan_episodes(), "requests": list_requests(),
                                    "job": JOBS.describe(JOBS.current) if JOBS.current else None,
                                    "jobs": [JOBS.describe(j) for j in JOBS.history[:10]], "stages": STAGES,
                                    "short_stages": SHORT_STAGES})
        if path == "/api/ai":
            return self._send(200, {"backends": ai_status()})
        m = re.match(r"^/api/jobs/([0-9-]+)$", path)
        if m:
            offset = int(dict(p.split("=") for p in query.split("&") if "=" in p).get("offset", 0))
            data = JOBS.tail(m.group(1), offset)
            return self._send(200 if data else 404, data or {"error": "unknown job"})
        files = {"/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                 "/styles.css": ("styles.css", "text/css; charset=utf-8")}
        if path in files:
            name, ctype = files[path]
            return self._send(200, (STATIC / name).read_bytes(), ctype)
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self._local_origin():
            return self._send(403, {"error": "foreign origin"})
        data, path = self._body(), self.path
        try:
            if path == "/api/requests":
                return self._send(200, save_request(data))
            if path == "/api/jobs" and data.get("request"):
                return self._send(200, {"id": JOBS.start(JOBS.request_command(data["request"]), data["request"])})
            if path == "/api/jobs":
                cmd = JOBS.command(data.get("episode"), data)
                label = f"{data['episode']}" + (" (dry run)" if data.get("dry_run") else "")
                return self._send(200, {"id": JOBS.start(cmd, label)})
            if path == "/api/chat":
                return self._send(200, chat(data.get("messages") or []))
            m = re.match(r"^/api/jobs/([0-9-]+)/stop$", path)
            if m:
                return self._send(200, {"stopped": JOBS.stop(m.group(1))})
        except ValueError as exc:
            return self._send(400, {"error": str(exc)})
        except RuntimeError:
            return self._send(409, {"error": "Τρέχει ήδη άλλη δουλειά"})
        except ConnectionError as exc:
            return self._send(502, {"error": f"Κανένα δωρεάν AI backend δεν απάντησε ({exc})"})
        self._send(404, {"error": "not found"})


class ConsoleServer(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR lets a second process bind a port that is already
    # in use, so the console would share it silently with another app.
    allow_reuse_address = False


def bind_free(start, tries=100, host="127.0.0.1"):
    """Serves on the first free port from `start`. Raises OSError when none of `tries` ports is free."""
    for port in range(start, start + tries):
        try:
            return ConsoleServer((host, port), Handler)
        except OSError:
            continue
    raise OSError(f"no free port in {start}-{start + tries - 1}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765, help="first port to try; the next free one is used")
    ap.add_argument("--open", action="store_true", help="open the browser on the port that was bound")
    args = ap.parse_args()
    httpd = bind_free(args.port)
    port = httpd.server_address[1]
    url = f"http://127.0.0.1:{port}/"
    if port != args.port:
        print(f"Port {args.port} is taken, using {port}.")
    print(f"Storyloom console: {url}")
    if args.open:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
