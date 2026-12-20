"""Storyloom v7 core gates: loops, alignment, tokens, director.

Every gate must PASS a well-formed v7 input and FAIL the pre-v7 /
generic / off-system fixture.  A gate that cannot reject the old
pattern is decoration, not a gate.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from storyloom import director, story_loops, video_system_v7 as vs
from storyloom import visual_alignment as va


def good_sheet():
    return {
        "duration_s": 78.0,
        "script": ("Your router has no camera yet it notices movement. "
                   "So what does it hear back inside your home? "
                   "Not your face just your body disturbing radio waves. "
                   "That measurement is channel state information or CSI. "
                   "Walk and the pattern changes instantly. "
                   "At MIT reflections became a walking skeleton. "
                   "But not with your router a custom radio did that. "
                   "Real Wi-Fi mapped twenty-four body regions instead. "
                   "Same room controlled lab not your living room. "
                   "Sensing became an official standard in September. "
                   "So who gets to read that fingerprint now?"),
        "stakes": {"viewer": "you, in your home",
                   "risk": "private routines become readable data",
                   "urgency": "sensing was standardised in 2025",
                   "at_s": 5.0},
        "big_question": {"text": "What does the router hear back?",
                         "at_s": 6.0, "predictable": True},
        "loops": [
            {"id": "master", "kind": "master",
             "question": "what does it hear back",
             "open_s": 5.0, "close_s": 76.0,
             "payoff_sentence": "who gets to read that fingerprint"},
            {"id": "mechanism", "kind": "local",
             "question": "what is heard back",
             "open_s": 6.0, "close_s": 24.0,
             "payoff_sentence": "CSI pattern changes with movement"},
            {"id": "mit", "kind": "local",
             "question": "did a router see through the wall",
             "open_s": 28.0, "close_s": 44.0,
             "payoff_sentence": "custom radio, not your router"},
            {"id": "cmu", "kind": "local",
             "question": "did real Wi-Fi do it at home",
             "open_s": 46.0, "close_s": 56.0,
             "payoff_sentence": "same room, controlled lab"},
            {"id": "standard", "kind": "local",
             "question": "is this coming home",
             "open_s": 62.0, "close_s": 72.0,
             "payoff_sentence": "measurements standardised, not a camera"},
        ],
        "head_fakes": [
            {"id": "mit", "kind": "cause",
             "prediction": "a home router did it",
             "delivered": "custom radio, far weaker than Wi-Fi",
             "clue": "measurement and pattern, never a photo",
             "clue_s": 18.0, "reveal_s": 40.0,
             "false_statement_setup": False},
        ],
        "rehooks": [{"at_s": 24.5, "question": "how far did labs push"},
                    {"at_s": 44.5, "question": "did real Wi-Fi do it"},
                    {"at_s": 56.5, "question": "so is home safe"},
                    {"at_s": 72.5, "question": "who reads it"}],
        "hawk": {"broad_context_end_s": 9.0,
                 "first_narrow_proof_s": 18.0},
        "terms": [{"term": "CSI", "first_mention_s": 17.0,
                   "defined_s": 17.5}],
        "beats": [
            {"id": "b1", "start_s": 0, "end_s": 20,
             "new_concepts": ["csi"], "closes": "what is heard",
             "opens": "how far can it go"},
            {"id": "b2", "start_s": 20, "end_s": 78,
             "new_concepts": [], "closes": "router or lab",
             "opens": "who reads the fingerprint"},
        ],
        "shots": [
            {"id": "s1", "start_s": 0, "end_s": 5,
             "cue_target": "router", "salient": ["router", "field"],
             "extraneous_moving": 0},
            {"id": "s2", "start_s": 5, "end_s": 78,
             "cue_target": "body", "salient": ["body", "signal"],
             "extraneous_moving": 0,
             "internal_events": ["word-locked reframing"]},
        ],
        "promises": [{"claim": "router notices movement, no camera",
                      "paid_s": 18.0,
                      "source": "https://arxiv.org/abs/2301.00250"}],
        "ending": {"master_answered": True, "outro_s": 0.0,
                   "final_is_thought_question": True},
    }


def test_story_loops_pass_good_sheet():
    r = story_loops.validate_beat_sheet(good_sheet())
    assert r["passed"], r["failures"]


def test_story_loops_reject_generic():
    r = story_loops.validate_beat_sheet(story_loops.fixture_generic())
    assert not r["passed"]
    assert len(r["failures"]) >= 8, r["failures"]


def test_story_loops_reject_lying_head_fake():
    sheet = good_sheet()
    sheet["head_fakes"][0]["false_statement_setup"] = True
    r = story_loops.validate_beat_sheet(sheet)
    assert not r["passed"]
    assert any("false statement" in x for x in r["failures"])


def test_story_loops_reject_loop_overload():
    sheet = good_sheet()
    sheet["loops"].append(
        {"id": "x", "kind": "local", "question": "q",
         "open_s": 32.0, "close_s": 40.0, "payoff_sentence": "p"})
    r = story_loops.validate_beat_sheet(sheet)
    assert not r["passed"]
    assert any("loops open at once" in x for x in r["failures"])


def test_alignment_pass_and_reject_unaligned():
    script = "Router notices movement through walls."
    marks = [{"word": w, "start_s": i * 0.4, "end_s": i * 0.4 + 0.35}
             for i, w in enumerate(script.split())]
    manifest = [
        {"word_index": i, "word": w, "visual": f"{w} shown",
         "shot": "s1", "visual_start_s": i * 0.4,
         "contradiction": False, "visible_number": False}
        for i, w in enumerate(script.split())
        if va.norm_token(w) not in va.FUNCTION_WORDS]
    r = va.validate_alignment(script, marks, manifest,
                              beats=[{"id": "b1",
                                      "visible_state_change": "field bends"}])
    assert r["passed"], r["failures"]
    assert r["metrics"]["coverage"] == 1.0
    s2, m2, man2 = va.fixture_unaligned()
    r2 = va.validate_alignment(s2, m2, man2)
    assert not r2["passed"]
    assert any("coverage" in x for x in r2["failures"])
    assert any("contradicting" in x for x in r2["failures"])


def test_video_system_lint():
    good = {"system_version": vs.SYSTEM_VERSION,
            "colours": ["#0d0d0d", "#d9822b", "#ffb02e"],
            "font_family": "Inter", "caption_size_px": 80,
            "moves": ["arrival-dolly", "hard-cut"],
            "lufs": -14.0, "true_peak_dbtp": -1.4,
            "taa_samples": 8, "profile": "lean",
            "narration_wpm": 150,  # v10 voice performance band 145-160 "hard_cuts": 5,
            "soft_subtitle_stream": False, "time_stretch": None}
    assert vs.lint_spec(good)["passed"]
    bad = vs.lint_spec(vs.fixture_off_system())
    assert not bad["passed"] and len(bad["failures"]) >= 8
    src = vs.lint_source_literals("fill #ffd6e8 and #d9822b")
    assert not src["passed"]


def test_director_spec():
    spec = {
        "system_version": vs.SYSTEM_VERSION, "duration_s": 10.0,
        "fps": 30, "taa_samples": 8, "profile": "lean",
        "shots": [
            {"id": "V7-01", "start_s": 0, "end_s": 5,
             "subject": "router", "kind": "object", "word": "router",
             "transition": "open",
             "cause": "the router is named first, so it fills frame",
             "cue_target": "router", "salient": ["router", "field"],
             "camera_pattern": "open",
             "lighting_pattern": "key-warm",
             "animation_patterns": ["staging"],
             "families": director.route_shot(
                 {"kind": "object", "subject": "router"})},
            {"id": "V7-02", "start_s": 5, "end_s": 10,
             "subject": "body", "kind": "person", "word": "body",
             "transition": "cut", "world_change": True,
             "cause": "the lab is a different world, hard cut there",
             "cue_target": "body", "salient": ["body", "signal"],
             "camera_pattern": "hard-cut",
             "lighting_pattern": "lab-cool",
             "animation_patterns": ["ik-foot-plant"],
             "families": director.route_shot(
                 {"kind": "person", "subject": "body"})},
        ],
    }
    r = director.validate_scene_spec(spec)
    assert r["passed"], r["failures"]
    bad = director.validate_scene_spec(director.fixture_undirected())
    assert not bad["passed"] and len(bad["failures"]) >= 6
    assert director.LICENSE_LEDGER
    assert all("licence" in row and "use" in row
               for row in director.LICENSE_LEDGER)
