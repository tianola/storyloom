"""storyloom/sound_pack.py and how both builders use it: levels, timing, and no silent stand-in."""
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import assemble_episode as AE  # noqa: E402
import sound_design as SD  # noqa: E402
import tiny_sound_pack  # noqa: E402
from storyloom import sound_pack as SP, sound_v3  # noqa: E402

SR = SP.SR


@pytest.fixture
def pack(monkeypatch, tmp_path_factory):
    yield tiny_sound_pack.install(monkeypatch, tmp_path_factory)
    tiny_sound_pack.uninstall()


def narration(seconds, level=0.1, pauses=()):
    """A steady voice with silence in `pauses`."""
    t = np.arange(round(seconds * SR)) / SR
    x = level * np.sin(2 * np.pi * 150 * t)
    for a, b in pauses:
        x[round(a * SR):round(b * SR)] = 0
    return x


def level(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)


# ---------------------------------------------------------------- the files

def test_the_catalogue_names_only_sounds_the_rules_can_use():
    known = json.loads(SP.CATALOGUE.read_text(encoding="utf-8"))
    rules = SD.style_contract(ROOT)["audio"]["sound_pack"]
    used = {name for kind in ("archive", "label", "action", "travel", "reversal") for name, _ in rules["effects"][kind]}
    short = json.loads((ROOT / "storyloom" / "config.json").read_text(encoding="utf-8"))["modes"]["short"]["builder"]["sound"]
    used |= {name for kind, sounds in short.items() if isinstance(sounds, list) for name, _ in sounds}
    assert used <= set(known["sfx"])
    music = rules["music"]
    assert {music["opening"], music["epilogue"], *music["chapters"]} <= set(known["music"])


def test_a_missing_or_changed_file_is_named_and_stops_the_run(pack, tmp_path, monkeypatch):
    assert SP.check() == []
    SP.require()
    copy = tmp_path / "pack"
    shutil.copytree(pack, copy)
    monkeypatch.setenv("STORYLOOM_SOUND_PACK", str(copy))
    (copy / "sfx" / "pop_1.flac").unlink()
    (copy / "music" / "comic.flac").write_bytes(b"something else")
    assert SP.check() == ["not the approved file: music/comic.flac", "missing: sfx/pop_1.flac"]
    with pytest.raises(SP.Missing, match="2 files"):
        SP.require()


def test_a_tag_added_on_the_way_does_not_make_it_another_sound(pack, tmp_path):
    path = pack / "sfx" / "pop_1.flac"
    tagged, cut = tmp_path / "tagged.flac", tmp_path / "cut.flac"
    tagged.write_bytes(b"ID3\x04\x00\x00\x00\x00\x01\x02" + bytes(130) + path.read_bytes())
    cut.write_bytes(path.read_bytes()[:-200])
    assert SP.digest(tagged) == SP.digest(path) != SP.digest(cut)


# ---------------------------------------------------------------- levels and timing

def test_music_keeps_its_distance_under_the_voice_and_rises_in_the_pauses(pack):
    voice = narration(40, pauses=[(18, 21)])
    sections = [(0.0, 20.0, "opening"), (20.0, 40.0, "comic")]
    music = SP.score(voice[:, None], sections, lift_db=4.0)
    for (a, b), name in (((2, 17), "opening"), ((23, 38), "comic")):
        under = level(voice[a * SR:b * SR]) - level(music[a * SR:b * SR, 0])
        assert under == pytest.approx(SP.catalogue()["music"][name]["under_voice_db"], abs=0.5)
    speaking, pause = music[15 * SR:17 * SR, 0], music[round(18.8 * SR):round(19.6 * SR), 0]
    assert level(pause) - level(speaking) == pytest.approx(4.0, abs=0.5)


def test_the_music_is_silent_around_the_reversal(pack):
    music = SP.score(narration(20)[:, None], [(0.0, 20.0, "buildup")], silences=[(8.0, 11.0)])
    assert not music[8 * SR:11 * SR].any()
    assert level(music[6 * SR:7 * SR]) == pytest.approx(level(music[14 * SR:15 * SR]), abs=0.5)


@pytest.mark.parametrize("seconds", [6, 45, 300])
def test_a_cue_lasts_as_long_as_its_chapter(pack, seconds):
    for name in SP.catalogue()["music"]:
        x = SP.cue_audio(name, seconds)
        assert len(x) == seconds * SR
        heard = SP.frames_db(x[: (seconds - 1) * SR])
        assert heard.min() > np.median(heard) - 8, name        # no hole where it goes back round


def test_the_hit_of_a_sound_lands_on_its_second(pack):
    track = SP.lay_effects(np.zeros((6 * SR, 2)), [(4.0, "riser_short", 0.0)])
    first = np.flatnonzero(np.abs(track[:, 0]) > 0.001)[0] / SR
    assert SP.catalogue()["sfx"]["riser_short"]["at"] > 0.5 and first == pytest.approx(4.0, abs=0.01)
    SP.lay_effects(np.zeros((SR, 2)), [(0.1, "riser_short", 0.0), (0.95, "pop_1", 0.0)])     # over both ends


def test_effects_follow_the_level_of_the_voice(pack):
    loud, quiet = (SP.lay_effects(np.zeros((SR, 2)), [(0.2, "pop_1", 0.0)], db) for db in (-20.0, -30.0))
    assert np.allclose(loud, quiet * SP.lin(10.0))


def test_a_film_mix_leaves_the_voice_as_it_was(pack):
    voice = narration(10)
    mixed = SP.mix_film(voice[:, None], [], [])
    assert mixed.shape == (len(voice), 2) and np.allclose(mixed[:, 0], voice)


def test_a_reel_is_delivered_at_the_house_loudness(pack):
    voice = narration(12, level=0.03, pauses=[(5, 5.5)])
    mixed, report = SP.mix_reel(voice[:, None], [(0.0, "reel_drop", -14), (5.0, "reel_morph_1", 1)], -14.0, -1.0)
    assert sound_v3.integrated_lufs(mixed) == pytest.approx(-14.0, abs=0.2)
    assert sound_v3.true_peak_db(mixed) <= -1.0
    assert [c["sound"] for c in report["cues"]] == ["reel_drop", "reel_morph_1"]


# ---------------------------------------------------------------- where a long film gets them

def events(**kw):
    return {"cuts": [], "travels": [], "actions": [], "rooms": [], "reversal": None, "sfx": [], "labels": [],
            "archive": [], **kw}


def test_a_cut_has_no_sound_of_its_own(pack):
    assert SD.pack_cues(events(cuts=[(t, "thud") for t in range(0, 60, 3)])) == []


def test_effects_are_few_and_the_reversal_is_always_one_of_them(pack):
    busy = events(labels=[float(t) for t in range(0, 120, 2)], actions=[t + 0.5 for t in range(0, 120, 2)],
                  travels=[(t, t + 6.0) for t in range(0, 120, 10)], reversal=61.3)
    cues = SD.pack_cues(busy)
    times = sorted({t for t, _, _ in cues})
    assert all(b - a >= 8.0 for a, b in zip(times, times[1:]))
    assert 61.3 in times and 4 * 2 <= len(times) <= 120 / 8
    rules = SD.style_contract(ROOT)["audio"]["sound_pack"]["effects"]
    assert {n for t, n, _ in cues if t == 61.3} == {n for n, _ in rules["reversal"]}


def test_a_long_move_is_heard_only_where_nothing_else_is(pack):
    cues = SD.pack_cues(events(travels=[(10.0, 16.0), (40.0, 46.0), (60.0, 62.0), (200.0, 206.0)], actions=[204.0]))
    assert [(t, n) for t, n, _ in cues] == [(13.0, "whoosh_soft"), (204.0, "pop_1")]


def episode(tmp_path, lines=12, seconds=10.0, **files):
    ep = tmp_path / "film"
    for d in ("script", "vo", "qc"):
        (ep / d).mkdir(parents=True)
    rate = 24000
    n = round(seconds * rate)
    us = [{"id": f"u{i:03d}", "file": f"u{i:03d}.wav", "text": "x", "samples": n, "startSample": i * n,
           "endSample": (i + 1) * n} for i in range(lines)]
    (ep / "vo" / "manifest-en.json").write_text(json.dumps(
        {"sampleRate": rate, "utterances": us, "totalSamples": n * lines}), encoding="utf-8")
    for name, value in files.items():
        (ep / "script" / f"{name}-en.json").write_text(json.dumps(value), encoding="utf-8")
    return ep


def test_without_a_plan_the_film_opens_turns_and_closes(pack, tmp_path):
    ep = episode(tmp_path, lines=30, chapters={"chapters": [{"from": "u000"}, {"from": "u012"}, {"from": "u018"}]})
    plan = SD.music_sections(ep, 300.0)
    assert [name for _, _, name in plan] == ["opening", "buildup", "investigation", "buildup", "epilogue"]
    assert plan[0][0] == 0.0 and plan[-1][1] == 300.0
    assert all(a[1] == b[0] for a, b in zip(plan, plan[1:]))
    lead = SD.style_contract(ROOT)["audio"]["sound_pack"]["music"]["lead_seconds"]
    assert plan[2][0] == pytest.approx(120.0 - lead)
    assert [n for _, _, n in SD.music_sections(episode(tmp_path / "short", lines=2), 20.0)] == ["opening"]


def test_the_writer_can_name_the_music(pack, tmp_path):
    ep = episode(tmp_path / "a", music={"u000": "comic", "u006": "lonely"}, chapters={"chapters": [{"from": "u003"}]})
    assert [n for _, _, n in SD.music_sections(ep, 120.0)] == ["comic", "lonely"]
    ep = episode(tmp_path / "b", music={"u000": "opening", "u004": "opening", "u008": "epilogue"})
    assert [n for _, _, n in SD.music_sections(ep, 120.0)] == ["opening", "epilogue"]
    ep = episode(tmp_path / "c", music={"u000": "opening", "u004": "jazz"})
    with pytest.raises(ValueError, match="jazz"):
        SD.music_sections(ep, 120.0)
    ep = episode(tmp_path / "d", music={"u004": "comic"})
    with pytest.raises(ValueError, match="first line"):
        SD.music_sections(ep, 120.0)


def test_a_film_track_is_stereo_with_a_list_of_what_plays(pack, tmp_path, monkeypatch):
    ep = episode(tmp_path, lines=6)
    voice = tmp_path / "voice.wav"
    sound_v3.write_wav(voice, narration(60)[::2][:, None], 24000)
    monkeypatch.setattr(SD, "plan_events", lambda *a: events(labels=[12.0]))
    out = AE.lay_sound(ep, {}, {}, voice, SimpleNamespace(no_finish=True), "en")
    mixed, rate = sound_v3.read_wav(out)
    assert rate == SR and mixed.shape == (60 * SR, 2)
    assert level(mixed) > level(narration(60))
    log = json.loads((ep / "qc" / "sound-en.json").read_text(encoding="utf-8"))
    assert log["effects"][0][0] == 12.0 and log["music"][0][2] == "opening"


def test_a_film_does_not_fall_back_to_the_rejected_sounds(pack, tmp_path, monkeypatch):
    monkeypatch.setenv("STORYLOOM_SOUND_PACK", str(tmp_path / "nothing"))
    monkeypatch.setattr(AE, "add_music_bed", lambda *a, **k: pytest.fail("used the synthesised bed"))
    with pytest.raises(SP.Missing):
        AE.lay_sound(episode(tmp_path), {}, {}, tmp_path / "voice.wav", SimpleNamespace(no_finish=True), "en")


def test_an_older_episode_keeps_the_track_it_was_approved_with(tmp_path, monkeypatch):
    ep = episode(tmp_path)
    (ep / "episode.json").write_text(json.dumps({"audio": {"source": "synth"}}), encoding="utf-8")
    monkeypatch.setattr(AE, "add_music_bed", lambda voice, bed, mixed, drops=(): ("synth", voice))
    assert AE.lay_sound(ep, {}, {}, "voice.wav", SimpleNamespace(no_finish=True), "en") == ("synth", "voice.wav")
    (ep / "episode.json").write_text(json.dumps({"audio": {"source": "radio"}}), encoding="utf-8")
    with pytest.raises(ValueError, match="radio"):
        SD.audio_source(ep)
