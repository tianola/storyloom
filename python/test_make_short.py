"""tools/make_short.py: everything that does not need Blender or the voice model."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import ask_free  # noqa: E402
import make_short as MS  # noqa: E402
import tiny_sound_pack  # noqa: E402
from storyloom import qc  # noqa: E402
from workflow import storyboard as SB  # noqa: E402

BRIEF = {"kind": "short", "title": "The cloud has an address", "topic": "Where a saved photo goes", "language": "en",
         "length_s": 8}
LINES = ["Your photos are not in a cloud.", "Your phone fires them out as radio.", "A rack of machines writes them down."]
BOARD = {"beats": {
    "b01": {"scene": "campus", "cut": "transform"},
    "b02": {"scene": "fiber-trip", "actions": [{"name": "send", "at": "word:fires"}],
            "labels": [{"text": "RADIO", "anchor": "phone", "at": "word:radio"}]},
    "b03": {"scene": "server-racks", "actions": [{"name": "open", "at": "word:rack"}]}}}


def spoken(rate=24000, seconds=1.0, lead=0.3, tail=0.4):
    """A line as the voice returns it: silence, tone, silence; one word over the tone."""
    n = lambda s: np.zeros(round(s * rate))
    tone = 0.3 * np.sin(2 * np.pi * 200 * np.arange(round(seconds * rate)) / rate)
    return np.concatenate([n(lead), tone, n(tail)]), rate, [("word", lead, lead + seconds)]


def voiced_episode(tmp_path):
    """An episode with the voice stage done: one second a line, words spread evenly."""
    episode = tmp_path / "short-x"
    (episode / "script").mkdir(parents=True)
    MS.script_path(episode, "en").write_text("\n".join(LINES) + "\n", encoding="utf-8")
    MS.storyboard_path(episode, "en").write_text(json.dumps(BOARD), encoding="utf-8")
    track, rate, lines, frames = MS.lay_track([spoken() for _ in LINES], 0.2, 0.8, 30)
    (episode / "vo").mkdir()
    MS.sound_v3.write_wav(MS.track_path(episode, "en"), track, rate)
    film, timing, at = [], {}, 0.0
    for i, (text, count) in enumerate(zip(LINES, frames), 1):
        tokens = text.split()
        step = 1.0 / len(tokens)
        rel = [(w, 0.05 + k * step, 0.05 + (k + 1) * step) for k, w in enumerate(tokens)]
        film.append([(w, at + a, at + b) for w, a, b in rel])
        timing[f"b{i:02d}"] = [{"word": w, "start": a, "end": b} for w, a, b in rel]
        at += count / 30
    MS.write_json(MS.words_path(episode, "en"), film)
    MS.write_json(MS.word_timing_path(episode, "en"), timing)
    MS.write_json(MS.shot_lengths_path(episode, "en"), {f"b{i:02d}": f / 30 for i, f in enumerate(frames, 1)})
    return episode


# ---------------------------------------------------------------- script

def good_answer():
    return {"title": "x", "lines": LINES, "facts": ["Photos travel as radio"]}


def test_a_good_script_passes_and_each_fault_is_named():
    assert MS.script_problems(good_answer(), BRIEF) == []
    faults = {"digits": LINES[:2] + ["It keeps 3 copies of every photo."],
              "words in total": LINES[:1],
              "symbol": LINES[:2] + ["A rack of machines \u2014 it writes them."],
              "line 2 has 1 words": [LINES[0], "Radio.", LINES[2]]}
    for expected, lines in faults.items():
        assert any(expected in e for e in MS.script_problems({"lines": lines}, BRIEF)), expected
    assert MS.script_problems(["not", "an", "object"], BRIEF)


def test_a_script_that_sounds_written_is_sent_back_with_the_reason():
    lines = ["Here is the promise: we follow one photo."] + LINES[1:]
    assert any("line 1: stock phrase" in e for e in MS.script_problems({"lines": lines}, BRIEF))


@pytest.mark.parametrize("language", ["en", "el"])
def test_the_prompt_says_how_the_text_must_sound(language):
    assert MS.VOICE[language] in MS.script_prompt({**BRIEF, "language": language})


def test_the_script_is_repaired_with_the_errors_and_its_claims_are_kept(tmp_path):
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return "no json here" if len(prompts) == 1 else json.dumps(good_answer())
    MS.write_script(tmp_path, BRIEF, ask)
    assert "REJECTED" in prompts[1]
    assert MS.script_path(tmp_path, "en").read_text(encoding="utf-8").splitlines() == LINES
    assert "Photos travel as radio" in (tmp_path / "script" / "facts-to-check.md").read_text(encoding="utf-8")


def test_a_script_that_never_passes_stops_without_writing_one(tmp_path):
    with pytest.raises(MS.Stop):
        MS.write_script(tmp_path, BRIEF, lambda p: json.dumps({"lines": ["Hi."]}), repairs=1)
    assert not MS.script_path(tmp_path, "en").exists()
    assert (tmp_path / "script" / "rejected.json").is_file()


def test_a_worse_repair_does_not_replace_the_better_text(tmp_path):
    better = json.dumps({"lines": ["Here is the promise: we follow one photo."] + LINES[1:]})
    answers = iter([better, json.dumps({"lines": ["Hi.", "No.", "Yes.", "Well."]}), json.dumps(good_answer())])
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return next(answers)
    MS.write_script(tmp_path, BRIEF, ask)
    assert "we follow one photo" in prompts[2]


def test_a_model_that_repeats_its_text_starts_over(tmp_path):
    stuck = json.dumps({"lines": ["Here is the promise: we follow one photo."] + LINES[1:]})
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return stuck if len(prompts) < 3 else json.dumps(good_answer())
    MS.write_script(tmp_path, BRIEF, ask)
    assert "REJECTED" in prompts[1] and "REJECTED" not in prompts[2]


def test_digits_in_an_english_script_are_spelled_by_the_code(tmp_path):
    lines = LINES[:2] + [LINES[2].rstrip(".") + " since 2009."]
    MS.write_script(tmp_path, BRIEF, lambda p: json.dumps({"lines": lines}), repairs=0)
    assert "since two thousand nine." in MS.script_path(tmp_path, "en").read_text(encoding="utf-8")


# ---------------------------------------------------------------- folders

def test_a_brief_finds_its_folder_again_and_never_takes_another_ones(tmp_path):
    first = MS.open_episode(BRIEF, tmp_path)
    assert first.name == "short-the-cloud-has-an-address"
    assert MS.open_episode(BRIEF, tmp_path) == first
    assert MS.open_episode({**BRIEF, "topic": "something else"}, tmp_path).name == first.name + "-2"
    assert MS.open_episode({"title": "Το νέφος", "topic": "x"}, tmp_path).name != "short-"


# ---------------------------------------------------------------- voice

@pytest.mark.parametrize("rate", [24000, 22050])      # Kokoro, Piper
def test_the_track_has_fixed_pauses_and_pictures_start_on_whole_frames(rate):
    track, _, lines, frames = MS.lay_track([spoken(rate), spoken(rate, 1.37), spoken(rate, 0.71)], 0.2, 0.8, 30)
    assert len(track) == sum(frames) * rate // 30
    assert lines[0][0][1] == pytest.approx(0.05, abs=0.011)       # the hook starts at once
    assert lines[0][0][1] <= MS.MODE.hook["first_word_max_s"]
    starts = np.cumsum([0] + frames)[:3] / 30
    for start, line in zip(starts, lines):
        assert line[0][1] - start == pytest.approx(0.05, abs=0.011)
    gap = lines[1][0][1] - lines[0][-1][2]
    assert 0.2 <= gap <= 0.2 + 0.05 + 0.12 + 1 / 30 + 0.011


# ---------------------------------------------------------------- plan

def test_plan_problems_name_what_a_short_cannot_have(tmp_path):
    episode, catalog = voiced_episode(tmp_path), SB.load_catalog()
    beats = MS.beats_of(episode, "en")
    timing = MS.read_json(MS.word_timing_path(episode, "en"))

    def problems(**changes):
        board = json.loads(json.dumps(BOARD))
        for name, value in changes.items():
            board["beats"][name] = value
        return "\n".join(MS.plan_problems(board, beats, catalog, timing))
    assert problems() == ""
    assert "all use 'campus'" in problems(b02={"scene": "campus"}, b03={"scene": "campus"})
    assert "not in word timing" in problems(b03={"scene": "server-racks", "actions": [{"name": "open", "at": "word:banana"}]})
    label = {"text": "A LABEL FAR TOO LONG", "anchor": "racks"}
    assert "over 18 characters" in problems(b03={"scene": "server-racks", "labels": [label]})
    assert "at most 1 label" in problems(b03={"scene": "server-racks", "labels": [{**label, "text": "A"}] * 2})
    assert "unknown scene" in problems(b03={"scene": "volcano"})
    missing = {"beats": {k: v for k, v in BOARD["beats"].items() if k != "b02"}}
    assert any("'b02' has no entry" in e for e in MS.plan_problems(missing, beats, catalog, timing))
    assert MS.plan_problems(["x"], beats, catalog, timing)


def test_the_plan_prompt_carries_the_lines_and_the_errors():
    beats = [{"name": "b01", "seconds": 2.0, "text": LINES[0]}]
    prompt = MS.plan_prompt(beats, {k: v for k, v in SB.load_catalog().items() if k == "campus"}, ["bad scene"], {"beats": {}})
    assert LINES[0] in prompt and "bad scene" in prompt and "campus" in prompt


# ---------------------------------------------------------------- render

def test_only_the_beats_that_changed_render_again(tmp_path, monkeypatch):
    episode, rendered = voiced_episode(tmp_path), []
    monkeypatch.setattr(MS, "blender_command", lambda: ["blender"])

    def fake(argv):
        name = argv[argv.index("--beat") + 1]
        rendered.append(name)
        (Path(argv[argv.index("--out") + 1]) / f"{name}.mp4").write_bytes(b"x")
    monkeypatch.setattr(MS, "run", fake)
    MS.make_render(episode, "en", "short-draft")
    assert rendered == ["b01", "b02", "b03"]
    MS.make_render(episode, "en", "short-draft")
    assert len(rendered) == 3
    board = json.loads(json.dumps(BOARD))
    board["beats"]["b02"]["labels"] = []
    MS.write_json(MS.storyboard_path(episode, "en"), board)
    MS.make_render(episode, "en", "short-draft")
    assert rendered[3:] == ["b02"]
    MS.make_render(episode, "en", "short")                # the final never reuses draft clips
    assert rendered[4:] == ["b01", "b02", "b03"]


# ---------------------------------------------------------------- assemble

@pytest.fixture
def pack(monkeypatch, tmp_path_factory):
    yield tiny_sound_pack.install(monkeypatch, tmp_path_factory)
    tiny_sound_pack.uninstall()


def test_every_event_has_a_sound_and_none_crowd(tmp_path):
    episode, rules = voiced_episode(tmp_path), MS.RULES["sound"]
    lengths, timing = (MS.read_json(p(episode, "en")) for p in (MS.shot_lengths_path, MS.word_timing_path))
    cues = MS.sound_cues(BOARD["beats"], lengths, timing)
    last = lengths["b01"] + lengths["b02"]
    assert [c for c in cues if c[0] == 0.0] == [(0.0, *s) for s in rules["first_picture"]]
    assert [c for c in cues if c[0] == pytest.approx(last)] == [(pytest.approx(last), *s) for s in rules["last_picture"]]
    change = next(c for c in cues if c[0] == pytest.approx(lengths["b01"]))
    assert list(change[1:]) == rules["scene_change"][0]
    times = sorted({t for t, _, _ in cues})
    assert len(times) > 3 and all(b - a >= rules["min_gap_seconds"] for a, b in zip(times, times[1:]))
    one = MS.sound_cues({"b01": BOARD["beats"]["b01"]}, {"b01": 2.0}, {"b01": []})
    assert [t for t, _, _ in one] == [0.0]                    # a single picture is only a first one


def test_a_short_without_the_sound_pack_stops_before_it_renders(tmp_path, monkeypatch, capsys):
    episode = voiced_episode(tmp_path)
    MS.write_json(episode / "brief.json", BRIEF)
    monkeypatch.setenv("STORYLOOM_SOUND_PACK", str(tmp_path / "nothing"))
    monkeypatch.setattr(MS, "run", lambda *a, **k: pytest.fail("started work"))
    assert MS.main(["--episode", str(episode)]) != 0
    assert "sound pack" in capsys.readouterr().err


def test_the_master_has_the_right_length_captions_and_loudness(tmp_path, pack):
    episode = voiced_episode(tmp_path)
    clips = MS.render_dir(episode, "en", "short-draft")
    clips.mkdir(parents=True)
    lengths = MS.read_json(MS.shot_lengths_path(episode, "en"))
    for name, seconds in lengths.items():             # one frame short, as a renderer may round
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        f"testsrc2=s=540x960:r=30:d={seconds - 1 / 30}", "-pix_fmt", "yuv420p",
                        str(clips / f"{name}.mp4")], check=True)
    MS.make_master(episode, "en", "short-draft", False)
    out = MS.master_path(episode, "en", False)
    meta = qc.probe(out)
    assert (meta["width"], meta["height"], meta["fps"]) == (540, 960, 30.0)
    assert meta["duration_s"] == pytest.approx(sum(lengths.values()), abs=0.07)
    assert meta["subtitle_languages"] == ["eng"]
    loud = qc.loudness(out)
    assert loud["lufs_i"] == pytest.approx(-14.0, abs=0.5) and loud["true_peak_dbtp"] <= -1.0
    assert not (clips / "joined.mp4").exists()
    MS.check_master(episode, "en", False)
    report = MS.read_json(episode / "qc" / f"{out.stem}.json")
    assert report["draft"] and "final-canvas" not in [f["code"] for f in report["findings"]]
    assert (episode / "qc" / f"{out.stem}.jpg").is_file()


# ---------------------------------------------------------------- the run

def test_a_finished_stage_is_skipped_until_its_input_changes(tmp_path, monkeypatch, capsys, pack):
    episode, ran = voiced_episode(tmp_path), []
    MS.write_json(episode / "brief.json", BRIEF)
    monkeypatch.setattr(MS, "make_voice", lambda *a: ran.append("voice"))
    argv = ["--episode", str(episode), "--until", "plan"]
    assert MS.main(argv) == 0 and MS.main(argv) == 0
    assert ran == ["voice"]
    MS.script_path(episode, "en").write_text("\n".join(LINES[:2] + ["Now three racks write them down."]) + "\n")
    assert MS.main(argv) == 0
    assert ran == ["voice", "voice"]
    capsys.readouterr()
    assert MS.main(["--episode", str(episode), "--dry-run"]) == 0
    assert "[render  ] would run" in capsys.readouterr().out
    assert not MS.render_dir(episode, "en", "short-draft").exists()


def test_a_long_brief_or_an_empty_one_is_refused(tmp_path, capsys):
    for brief, said in (({"kind": "long", "topic": "x"}, "long-form"), ({"kind": "short", "topic": " "}, "no topic")):
        path = tmp_path / "brief.json"
        path.write_text(json.dumps(brief))
        assert MS.main(["--brief", str(path)]) == 1
        assert said in capsys.readouterr().err


# ---------------------------------------------------------------- ask_free

def test_ask_free_falls_through_to_the_next_backend_and_says_why_none_answered():
    backends = [{"name": "omniroute", "base": "http://a", "key": "", "model": "m"},
                {"name": "ollama", "base": "http://b", "key": "", "model": "n"}]

    def post(url, body, key):
        if url.startswith("http://a"):
            raise ConnectionRefusedError
        return {"choices": [{"message": {"content": body["model"]}}]}
    assert ask_free.ask("hi", backends, post) == "n"
    with pytest.raises(ConnectionError, match="omniroute"):
        ask_free.ask("hi", backends[:1], post)
