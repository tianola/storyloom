"""Wi-Fi sensing short episode: trigger words lock to exact marks."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from storyloom import config as config_mod  # noqa: E402
from storyloom.wifi import Scene, load_episode  # noqa: E402
from toolchain import require_file  # noqa: E402

EP = Path(__file__).resolve().parents[1] / "work" / "wifi-sensing"


def _episode():
    require_file(EP / "vo" / "word_marks-en.json", "the Wi-Fi voice timing")
    return load_episode(EP)


def test_episode_loads_with_trigger_on_real_word():
    board, lines, words, duration = _episode()
    assert len(lines) == 25 and len(words) == 237
    assert 60 <= duration <= 90
    for line in lines:
        starts = {round(w.start, 3) for w in line["words"]}
        assert round(line["trigger_at"], 3) in starts
    wpm = len(words) / duration * 60
    assert 190 <= wpm <= 230
    assert sum(1 for w in words if w.start < 6) >= 18
    assert sum(1 for w in words if w.start < 30) >= 95


def test_frame_renders_anchor_canvas():
    mode = config_mod.mode("short")
    board, lines, words, duration = _episode()
    scene = Scene(mode, lines)
    img = scene.frame(2.5, mode.canvas)
    assert img.size == (1080, 1920)
    # dark base with a non-trivial accent presence (hidden layer)
    px = list(img.resize((72, 128)).getdata())
    dark = sum(1 for r, g, b in px if r + g + b < 180) / len(px)
    assert dark > 0.4


def test_storyboard_declares_every_line():
    board = json.loads((EP / "storyboard.json").read_text(encoding="utf-8"))
    assert all(l["word_cue"]["trigger_word"] and l["label"] for l in board["lines"])


def test_clean_frame_and_soft_captions(tmp_path):
    from storyloom.wifi import _captions_srt
    mode = config_mod.mode("short")
    board, lines, words, duration = _episode()
    scene = Scene(mode, lines)
    img = scene.frame(35.0, (1080, 1920), clean=True)
    assert img.size == (1080, 1920)
    srt = _captions_srt(lines, tmp_path / "en.srt")
    text = srt.read_text(encoding="utf-8")
    assert text.count("-->") == 25
    for block in text.strip().split("\n\n"):
        for line in block.splitlines()[2:]:
            assert len(line) <= 42
