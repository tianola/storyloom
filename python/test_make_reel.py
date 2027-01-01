"""tools/make_reel.py: what it refuses before it spends minutes on a render."""
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import make_reel as MR  # noqa: E402
from storyloom import spoken  # noqa: E402

REEL = ROOT / "work" / "reel-paper-mill"
SKILL = ROOT / ".claude" / "skills" / "storyloom-reels" / "SKILL.md"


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


@pytest.mark.parametrize("name", ["reel-paper-mill", "reel-lava-lamps", "reel-balloon-phone"])
def test_our_reels_are_complete_and_sound_spoken(name, tmp_path):
    reel = tmp_path / name
    shutil.copytree(ROOT / "work" / name, reel, ignore=shutil.ignore_patterns("vo", "renders", "*.mp4"))
    file = reel / json.loads((reel / "reel.json").read_text(encoding="utf-8"))["voice"]["file"]
    file.parent.mkdir()
    file.write_bytes(b"x")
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


LINES = ["It's a wall of lamps, and there's a camera on it.", "So it's watching you."]


class Voice:
    """Reads a word every 0.3 s, with half a second of silence before the second line."""

    def __init__(self, cache):
        cache.mkdir(parents=True)

    def create(self, text, voice):
        chars, starts, at = list(text), [], 0.0
        for i, c in enumerate(chars):
            if i and chars[i - 1] == " ":
                at += 0.3 + (0.5 if text[i:] == LINES[1] else 0)
            starts.append(at)
        self.last_alignment = {"characters": chars, "character_start_times_seconds": starts,
                               "character_end_times_seconds": [s + 0.2 for s in starts]}
        return np.zeros(round((at + 0.3) * MR.sound_v3.SR), np.float32), MR.sound_v3.SR


@pytest.fixture
def fresh(tmp_path):
    folder = tmp_path / "reel-new"
    MR.main(["--new", str(folder)])
    (folder / "script" / "narration-en.md").write_text("\n".join(LINES) + "\n", encoding="utf-8")
    return folder


def test_a_new_reel_records_takes_and_keeps_one(fresh):
    assert "words.json" in MR.problems(fresh)[0]
    MR.record(fresh, 2, Voice)
    assert not (fresh / "words.json").exists()      # nothing is chosen yet
    MR.main(["--episode", str(fresh), "--take", "2"])
    words, reel = (json.loads((fresh / n).read_text(encoding="utf-8")) for n in ("words.json", "reel.json"))
    assert [" ".join(w["w"] for w in line) for line in words] == LINES
    assert reel["duration"] == pytest.approx(words[-1][-1]["e"] + MR.TAIL, abs=0.06)
    assert MR.problems(fresh) == []


def test_a_script_that_sounds_written_is_not_paid_for(fresh):
    (fresh / "script" / "narration-en.md").write_text("Here is the promise: we will separate three things.\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="line 1"):
        MR.record(fresh, 1, lambda cache: pytest.fail("the voice was asked for"))


def heard():
    text = " ".join(LINES).split()
    return [{"text": w, "type": "word", "start": 0.3 * i, "end": 0.3 * i + 0.2} for i, w in enumerate(text)]


def test_word_times_from_elsewhere_follow_the_sound_after_a_pause():
    rate, words = MR.sound_v3.SR, heard()
    first = len(LINES[0].split())
    track = np.full(round(6 * rate), 0.1)
    back = words[first]["start"] - 0.15                     # the voice is back before the mark
    track[round((words[first - 1]["start"] + 0.01) * rate):round(back * rate)] = 0
    lines = MR.into_lines(words, LINES, track)
    assert [len(line) for line in lines] == [len(line.split()) for line in LINES]
    assert lines[1][0]["s"] == pytest.approx(back, abs=0.01)
    assert lines[1][1]["s"] == pytest.approx(words[first + 1]["start"])


def test_a_recording_of_another_script_is_refused():
    with pytest.raises(SystemExit, match="'lights,' for 'lamps,'"):
        MR.into_lines([dict(w, text=w["text"].replace("lamps,", "lights,")) for w in heard()], LINES, np.zeros(10))


def test_the_skill_names_only_what_exists():
    """It is read by an AI that has nothing else: a renamed file, sound or option would send it nowhere."""
    text = SKILL.read_text(encoding="utf-8")
    for path in set(re.findall(r"`((?:tools|storyloom|work|docs|workflow|python)/[\w./-]+)`", text)):
        assert (ROOT / path).exists(), path
    names = MR.sound_pack.catalogue()["sfx"]
    for name in set(re.findall(r"`(reel_\w+|metal|crumple|stamp)`", text)):
        assert name in names, name
    options = set(re.findall(r"make_reel\.py[^`\n]*?(--[a-z]+)", text)) | {"--fresh", "--take", "--gl", "--draft"}
    source = Path(MR.__file__).read_text(encoding="utf-8")
    assert all(f'"{o}"' in source for o in options)
