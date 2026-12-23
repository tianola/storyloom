"""Ask a free local LLM: prompt on stdin, answer on stdout.

    python tools/ask_free.py < prompt.txt
    python tools/plan_storyboard.py --episode work/X --ask-cmd "python tools/ask_free.py"

Uses the console's backends in the console's order (OmniRoute, then Ollama; console/server.py
reads their settings from the environment or .env.local). No paid API is ever called.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from console import server  # noqa: E402

TIMEOUT_S = 600      # a local Ollama model on the CPU takes minutes for a full storyboard


def ask(prompt, backends=None, post=None):
    """The first backend's answer. Raises ConnectionError naming what each one said."""
    post = post or (lambda url, body, key: server._post_json(url, body, key, timeout=TIMEOUT_S))
    errors = []
    for backend in backends or server.llm_backends():
        model = backend["model"] or (server._ollama_model(backend["base"]) if backend["name"] == "ollama" else None)
        if not model:
            errors.append(f"{backend['name']}: no model")
            continue
        try:
            out = post(backend["base"] + "/chat/completions",
                       {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.5},
                       backend["key"])
            text = out["choices"][0]["message"]["content"]
            if text and text.strip():
                return text
            errors.append(f"{backend['name']}: empty answer")
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            errors.append(f"{backend['name']}: {type(exc).__name__}")
    raise ConnectionError("no free LLM answered (" + "; ".join(errors) + "); start OmniRoute or Ollama")


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(ask(sys.stdin.read()))
    except ConnectionError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
