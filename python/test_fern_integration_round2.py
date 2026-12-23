"""Fern-grade round 2 line E: integration wiring (environment/cast/map/document/split/timing)."""
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from workflow import storyboard as SB  # noqa: E402
from workflow import episode as EP  # noqa: E402
import captions  # noqa: E402
import narrate_piper  # noqa: E402


def board(beat):
    return {"beats": {"beat-01": beat}}


def test_environment_and_role_cast_validate():
    ok = board({"scene": "geo-map", "environment": "map",
                "cast": [{"role": "official", "lead": True, "screen": [0.16, 0.92], "height": 0.36}],
                "shots": [{"view": "country", "start": 0}, {"view": "city", "start": 4.0}],
                "labels": [{"text": "Ottawa", "anchor": "ottawa", "at": "word:government"}]})
    assert SB.validate(ok, lengths={"beat-01": 9}) == []
    void = board({"scene": "statement", "environment": None})
    assert SB.validate(void, lengths={"beat-01": 9}) == []
    bad = board({"scene": "geo-map", "environment": "moon",
                 "cast": [{"role": "wizard", "screen": [0.5, 0.5]}]})
    errors = SB.validate(bad, lengths={"beat-01": 9})
    assert any("environment" in e for e in errors)
    assert any("cast role" in e for e in errors)


def test_people_row_cast_must_match_params_roles():
    roles = ["citizen", "official", "engineer"]
    ok = board({"scene": "people-row", "environment": "stage",
                "params": {"roles": roles, "lead": 2},
                "cast": [{"role": r, "lead": r == "official"} for r in roles],
                "shots": [{"view": "wide", "start": 0}, {"view": "lead", "start": 4.0}]})
    assert SB.validate(ok, lengths={"beat-01": 9}) == []
    bad = json.loads(json.dumps(ok))
    bad["beats"]["beat-01"]["params"]["roles"] = ["citizen", "engineer", "official"]
    assert any("do not match" in e for e in SB.validate(bad, lengths={"beat-01": 9}))


def test_catalog_carries_map_document_campus_people_row():
    catalog = SB.load_catalog()
    assert catalog["geo-map"]["views"] == ["city", "country", "region", "route"] or \
        set(catalog["geo-map"]["views"]) == {"city", "country", "region", "route"}
    assert "phrase" in catalog["document-viewer"]["anchors"]
    assert set(catalog["campus"]["views"]) >= {"wide", "low", "entrance", "plaza"}
    assert set(catalog["campus"]["anchors"]) >= {"building", "entrance", "plaza"}
    assert "roles" in catalog["people-row"]["params"]


def _split_episode(tmp):
    ep = Path(tmp)
    (ep / "shots-en.json").write_text(json.dumps({
        "u001": {"kind": "archive", "name": "ottawa-2014", "title": "", "subtitle": "",
                 "split": [{"kind": "archive", "name": "ottawa-2014", "seconds": 5.8},
                           {"kind": "3d", "name": "beat-02b"}]},
        "u002": {"kind": "3d", "name": "beat-03", "title": "", "subtitle": ""}}), encoding="utf-8")
    return ep


def test_split_shot_parts_and_lengths():
    import assemble_episode as A
    with tempfile.TemporaryDirectory() as tmp:
        ep = _split_episode(tmp)
        contract = json.loads((ROOT / "workflow" / "style.json").read_text(encoding="utf-8"))
        shot_map = EP.shots(ep, contract, "en")
        parts = EP.shot_parts(shot_map["u001"], 13.4)
        assert parts[0] == ("archive", "ottawa-2014", 5.8)
        assert parts[1][0:2] == ("3d", "beat-02b") and abs(parts[1][2] - 7.6) < 1e-9
        manifest = {"sampleRate": 22050, "utterances": [
            {"id": "u001", "samples": int(13.4 * 22050)},
            {"id": "u002", "samples": int(10 * 22050)}]}
        seconds = A.narration_seconds(manifest, shot_map)
        assert abs(seconds["ottawa-2014"] - 5.8) < 0.01
        assert abs(seconds["beat-02b"] - 7.6) < 0.01
        assert abs(seconds["beat-03"] - 10.0) < 0.01


def test_split_word_timing_and_qc_timeline():
    with tempfile.TemporaryDirectory() as tmp:
        ep = _split_episode(tmp)
        words = [{"uid": "u001", "word": "But", "start": 10.0, "end": 10.2},
                 {"uid": "u001", "word": "government", "start": 16.0, "end": 16.4},
                 {"uid": "u002", "word": "Then", "start": 23.4, "end": 23.6}]
        timing = captions.beat_word_timing(ep, words, "en")
        assert [w["word"] for w in timing["ottawa-2014"]] == ["But"]
        assert timing["beat-02b"] == [{"word": "government", "start": 0.2, "end": 0.6, "uid": "u001"}]
        # QC timeline judges the archive at 5.8s, not the whole line
        (ep / "vo").mkdir()
        (ep / "vo" / "manifest-en.json").write_text(json.dumps({
            "sampleRate": 22050, "utterances": [
                {"id": "u001", "startSample": 0, "samples": int(13.4 * 22050)},
                {"id": "u002", "startSample": int(13.4 * 22050), "samples": int(10 * 22050)}]}),
            encoding="utf-8")
        import qc_episode
        timeline = qc_episode.load_timeline(ep, "en")
        assert [(s.kind, s.name, round(s.duration, 1)) for s in timeline] == [
            ("archive", "ottawa-2014", 5.8), ("3d", "beat-02b", 7.6), ("3d", "beat-03", 10.0)]


def test_length_scale_config_hook():
    with tempfile.TemporaryDirectory() as tmp:
        ep = Path(tmp)
        (ep / "episode.json").write_text(json.dumps({
            "narration": {"adapter": "piper",
                          "length_scale": {"hook": 1.21, "body": 1.081, "hook_lines": 2}}}),
            encoding="utf-8")
        assert narrate_piper.length_scale_for(ep, "en", {}, 0) == 1.21
        assert narrate_piper.length_scale_for(ep, "en", {}, 1) == 1.21
        assert narrate_piper.length_scale_for(ep, "en", {}, 2) == 1.081
        assert narrate_piper.length_scale_for(ep, "en", {"length_scale": 1.3}, 5) == 1.3
    # no declaration: the historical rate, Greek untouched
    with tempfile.TemporaryDirectory() as tmp:
        assert narrate_piper.length_scale_for(Path(tmp), "el", {}, 0) == 1.21


def test_make_episode_wires_faster_whisper_for_piper():
    import make_episode
    ep = ROOT / "work" / "canada-ai-cyber-fern"
    if not (ep / "episode.json").exists():
        return
    args = SimpleNamespace(lang="en", models=str(ROOT / "models" / "kokoro"),
                           ask_cmd=None, ask_api=False, replan=False, profile="draft")
    cmds = make_episode.commands("captions", ep, args)
    assert any("--engine" in c and "faster-whisper" in c for c in cmds if isinstance(c, list))
    request = make_episode.narration_request(ep, "en")
    scales = [u.get("length_scale") for u in request["utterances"]]
    assert scales[0] == scales[1] and scales[2] != scales[0] or scales[0] is None
