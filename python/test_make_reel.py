"""tools/make_reel.py: what it refuses before it spends minutes on a render."""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import make_reel as MR  # noqa: E402
from storyloom import spoken  # noqa: E402

REEL = ROOT / "work" / "reel-paper-mill"


@pytest.fixture
def reel(tmp_path):
    folder = tmp_path / "reel-x"
    (folder / "vo").mkdir(parents=True)
    (folder / "script").mkdir()
    for name in ("reel.json", "reel.js", "words.json", "script/narration-en.md"):
        shutil.copyfile(REEL / name, folder / name)
    (folder / "vo" / "voice.mp3").write_bytes(b"x")     # the voice is not in git
    return folder


def change(folder, name, edit):
    data = json.loads((folder / name).read_text(encoding="utf-8"))
    edit(data)
    (folder / name).write_text(json.dumps(data), encoding="utf-8")


def test_the_paper_mill_reel_is_complete_and_sounds_spoken(reel):
    assert MR.problems(reel) == []
    assert spoken.problems((reel / "script" / "narration-en.md").read_text(encoding="utf-8").splitlines()) == []


@pytest.mark.parametrize("name, edit, expected", [
    ("reel.json", lambda d: d["cues"].append([5.0, "no-such-sound", 0]), "no-such-sound"),
    ("reel.json", lambda d: d["cues"].append([99.0, "stamp", 0]), "outside the reel"),
    ("reel.json", lambda d: d.update(duration=20), "the last word ends"),
    ("words.json", lambda d: d[0].reverse(), "comes after"),
    ("words.json", lambda d: d[0].pop(), "does not say"),
])
def test_each_fault_is_named(reel, name, edit, expected):
    change(reel, name, edit)
    assert any(expected in p for p in MR.problems(reel))


def test_a_missing_voice_and_an_empty_folder_are_named(reel, tmp_path):
    (reel / "vo" / "voice.mp3").unlink()
    assert any("no voice" in p for p in MR.problems(reel))
    assert "reel.json" in MR.problems(tmp_path)[0]
