"""Import the modules of one work/shorts-vNN folder.

Every version folder has its own v7_core.py and gates_v7.py. In one pytest run a plain
`import v7_core` returns whichever version was imported first, so the v7 and v8 tests were
measuring v12.
"""
import importlib
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1] / "work"


def load(version, *names):
    folder = WORK / f"shorts-{version}"
    for name, module in list(sys.modules.items()):
        origin = getattr(module, "__file__", None)
        if origin and Path(origin).parent.parent == WORK and Path(origin).parent != folder:
            del sys.modules[name]
    if str(folder) in sys.path:
        sys.path.remove(str(folder))
    sys.path.insert(0, str(folder))
    return [importlib.import_module(name) for name in names]
