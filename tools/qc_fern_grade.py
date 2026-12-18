"""Fern-grade QC report: retention + known-cut rhythm + packaging + sound cues."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from workflow import fern_grade as FG
def report(episode,lang="en"):
    ep=Path(episode); suffix="-en" if lang=="en" else ""
    lines=[l.strip() for l in (ep/f"script/narration{suffix}.md").read_text(encoding="utf-8").splitlines() if l.strip()]
    story=json.loads((ep/f"script/story{suffix}.json").read_text(encoding="utf-8")) if (ep/f"script/story{suffix}.json").exists() else {}
    chapters=json.loads((ep/f"script/chapters{suffix}.json").read_text(encoding="utf-8")).get("chapters",[]) if (ep/f"script/chapters{suffix}.json").exists() else []
    manifest=json.loads((ep/f"vo/manifest{suffix}.json").read_text(encoding="utf-8")) if (ep/f"vo/manifest{suffix}.json").exists() else {}
    seconds=manifest.get("duration_seconds") or manifest.get("total_seconds")
    if not seconds and manifest.get("utterances"):
        u=manifest["utterances"]
        if u and u[0].get("endSample") is not None:
            seconds=max(x["endSample"] for x in u)/(manifest.get("sampleRate") or 22050)
        elif u:
            seconds=max(x.get("end",0) for x in u) or None
    board=json.loads((ep/f"storyboard{suffix}.json").read_text(encoding="utf-8")) if (ep/f"storyboard{suffix}.json").exists() else {"beats":{}}
    lengths=json.loads((ep/f"shot_lengths{suffix}.json").read_text(encoding="utf-8")) if (ep/f"shot_lengths{suffix}.json").exists() else {}
    beat_seconds={}
    if isinstance(lengths,dict):
        for k,v in lengths.items():
            if isinstance(v,(int,float)): beat_seconds[k]=float(v)
            elif isinstance(v,dict) and "seconds" in v: beat_seconds[k]=float(v["seconds"])
    if not beat_seconds:
        beat_seconds={b:20.0 for b in board.get("beats",{})}
    shots,labels,per_beat=FG.storyboard_shot_seconds(board,beat_seconds)
    style=json.loads((ROOT/"workflow/style.json").read_text(encoding="utf-8"))
    rf,sm=FG.retention_findings(lines,story,chapters,seconds,style)
    yf,rm=FG.rhythm_findings(shots,labels,style)
    pack=json.loads((ep/f"script/packaging{suffix}.json").read_text(encoding="utf-8")) if (ep/f"script/packaging{suffix}.json").exists() else {}
    pf=FG.packaging_findings(pack,style) if pack else [("warn","packaging",None,"no packaging file")]
    cues=[]
    cue_path=ep/f"script/sound-cues{suffix}.json"
    if cue_path.exists(): cues=json.loads(cue_path.read_text(encoding="utf-8")).get("cues",[])
    sf=FG.sound_findings(cues,{},style) if cues else [("warn","sound",None,"no sound cue sheet")]
    findings=[{"severity":s,"rule":r,"line":l,"message":m} for s,r,l,m in rf+yf+pf+sf]
    # Keyframes phase A (declared half; pixel measurement is qc_keyframes.py):
    # word-lock audit, sentence-image coverage, sound-first cues, count-ups.
    keyframes={}
    try:
        import qc_keyframes
        krep=qc_keyframes.report(ep,None,lang,pixels=False)
        keyframes={"declared_summary":krep["declared_summary"],
                   "sentence_image":krep["sentence_image"],"shots":krep["shots"],
                   "findings":krep["findings"]}
        findings += [{"severity":f["severity"],"rule":f["code"],"line":f["subject"],
                      "message":f["message"]} for f in krep["findings"]]
    except Exception as exc:
        keyframes={"error":str(exc)}
    return {"script":sm,"keyframes":keyframes,"pacing_windows":FG.pacing_windows(lines,seconds),
            "max_gap_without_turn_seconds":FG.max_gap_without_turn(lines,seconds),
            "rhythm":rm,"per_beat_shots":per_beat,"scene_mix":FG.scene_mix(board),
            "labels":labels,"cues":len(cues),"findings":findings,
            "errors":sum(f["severity"]=="error" for f in findings),
            "warnings":sum(f["severity"]=="warn" for f in findings)}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--episode",required=True); ap.add_argument("--lang",default="en")
    a=ap.parse_args(); ep=Path(a.episode); rep=report(ep,a.lang)
    out=ep/"qc"; out.mkdir(exist_ok=True); (out/f"fern-grade-qc-{a.lang}.json").write_text(json.dumps(rep,indent=2),encoding="utf-8")
    print(json.dumps(rep,indent=2)); return 1 if rep["errors"] else 0
if __name__=="__main__": raise SystemExit(main())
