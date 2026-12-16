import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from workflow import fern_grade as FG
LINES=["Ottawa, December second. But one number changed everything?",
 "About one hundred twenty-five thousand documents were affected.",
 "Yet nobody has said which step the tool actually performed.",
 "So the question is speed, not magic."]*8
def test_script_metrics_hook_budget():
    m=FG.script_metrics(LINES,seconds=240)
    assert m["words_first_30s"]>=20 and m["sentence_mean_words"]<=16 and m["wpm"]>0
def test_retention_flags_missing_loops():
    f,_=FG.retention_findings(LINES,{},{"chapters":[]}.get("chapters"),240)
    assert any(r=="loops" for _,r,_,_ in f)
def test_loops_valid():
    story={"loops":[{"id":"a","open":"u001","close":"u010"},{"id":"b","open":"u005","close":"u020"},{"id":"c","open":"u010","close":"u030"}]}
    assert FG.loop_findings(story,[f"u{i+1:03d}" for i in range(32)])==[]
def test_shot_plan_sums_and_hook_density():
    plan=FG.shot_plan(60,hook=True); assert abs(sum(p["seconds"] for p in plan)-60)<0.1
    assert len(plan)>=18
def test_rhythm_metrics_known_cuts():
    shots=[p["seconds"] for p in FG.shot_plan(60,hook=True)]+[p["seconds"] for p in FG.shot_plan(120)]
    m=FG.rhythm_metrics(shots,labels=6)
    assert m["cuts_per_min"]>8 and m["median_shot_seconds"]<5 and m["hook_shots_first_minute"]>=18
def test_rhythm_flags_uniform_long():
    f,m=FG.rhythm_findings([12]*20)
    assert any("uniform" in x[3] or "cuts" in x[3] for x in f)
def test_packaging_complement_rule():
    pack={"titles":["The Breach Canada Cannot Explain","How AI Sped Up a Breach","125,000 Documents, One Question"],
          "thumbnails":[{"words":["NEXCOL"],"focal":"document"},{"words":["TOO FAST"],"focal":"racks"},{"words":["WHAT STEP?"],"focal":"timeline"}],
          "promise_line":"u002"}
    assert FG.packaging_findings(pack)==[]
    bad=dict(pack); bad["thumbnails"]=[{"words":["CANADA","BREACH","AI","EXTRA"],"focal":"x"}]*3
    assert any(s=="error" for s,_,_,_ in FG.packaging_findings(bad))
def test_palette_drift_is_error_and_contrast():
    system={"palette":{"accent":{"hex":"#ff0000"},"paper":{"hex":"#f4efe6"},"ink":{"hex":"#14181f"}},
            "elements":{"label":{"size_fraction_of_height":0.06}}}
    style_pal={"accent":{"hex":"#d9822b"},"paper":{"hex":"#f4efe6"},"ink":{"hex":"#14181f"}}
    f=FG.type_color_findings(system,style_pal)
    assert any(r=="palette-drift" and s=="error" for s,r,_,_ in f)
    assert FG.contrast("#f4efe6","#14181f")>10
def test_sound_cue_sheet_and_gates():
    cues=FG.cue_sheet({"beat-01":{"seconds":20,"sfx":{"cue":"impact"}},"beat-02":{"seconds":20}})
    assert cues[1]["at_seconds"]==20 and FG.sound_findings(cues,{"lufs":-14.2,"true_peak":-1.5,"silences_over_0_7s":0})==[]
    assert FG.sound_findings(cues,{"lufs":-20})
def test_storyboard_known_shots_labels():
    board={"beats":{"beat-01":{"scene":"document","shots":[{"start":0},{"start":2},{"start":4}],"labels":[{"text":"x"}]},
                    "beat-02":{"scene":"timeline"}}}
    shots,labels,per=FG.storyboard_shot_seconds(board,{"beat-01":6,"beat-02":10})
    assert shots==[2,2,2,10] and labels==1 and per["beat-02"]==[10]
def test_camera_presets_cover_grammar():
    assert {"cold_open_push","evidence_punch","map_dive","montage_burst","held_payoff"}<=set(FG.CAMERA_PRESETS)
