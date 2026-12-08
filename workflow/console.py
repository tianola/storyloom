"""Console output that survives a non-UTF-8 terminal.

The default Windows console is cp1252, and the plan table carries Greek
notes (a beat note can quote Greek words) and em dashes — characters cp1252
cannot encode. `print()` then raises UnicodeEncodeError and a dry run dies
before any render. Reconfiguring stdout/stderr to UTF-8 with replacement at
startup fixes it without touching the text: on a UTF-8 terminal it is a
no-op, on cp1252 the unrepresentable characters become `?` instead of a
crash, and the table still prints.
"""
import sys


def ensure_utf8_stdout():
    """Reconfigure stdout/stderr to UTF-8 (errors replaced), best effort.

    Returns the stdout encoding afterwards (or None when there is no stdout
    to reconfigure). Never raises: a console that cannot be reconfigured
    keeps whatever encoding it had, and the caller prints as before.
    """
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        if stream is None:
            continue
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    return getattr(sys.stdout, "encoding", None)
