import argparse,csv,json,statistics
from pathlib import Path
from .core import analyze,write_outputs

def main():
    ap=argparse.ArgumentParser(prog="storyloom-rea",description="Clean-room REA-equivalent video decomposition (local, no network)")
    sub=ap.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("analyze"); a.add_argument("video"); a.add_argument("--out",required=True); a.add_argument("--transcript"); a.add_argument("--ocr")
    b=sub.add_parser("batch"); b.add_argument("--videos",required=True); b.add_argument("--meta-dir",help="dir with <slug>/transcript.json,ocr.json"); b.add_argument("--out",required=True); b.add_argument("--selection")
    args=ap.parse_args()
    if args.cmd=="analyze":
        r=write_outputs(analyze(args.video,args.transcript,args.ocr),args.out); print(json.dumps({k:r[k] for k in ("file","duration_s","cuts_per_min","events_per_min","word_sync")},ensure_ascii=False)); return
    videos=sorted(Path(args.videos).glob("*.mp4")); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    sel={}
    if args.selection: sel={x["slug"]:x for x in json.loads(Path(args.selection).read_text())}
    rows=[]
    for v in videos:
        slug=v.stem; tr=Path(args.meta_dir)/slug/"transcript.json" if args.meta_dir else None
        oc=Path(args.meta_dir)/slug/"ocr.json" if args.meta_dir else None
        print("analyze",slug,flush=True)
        r=write_outputs(analyze(v,tr if tr and tr.exists() else None,oc if oc and oc.exists() else None),out/slug)
        row={"slug":slug,"title":sel.get(slug,{}).get("title",slug),"views":sel.get(slug,{}).get("views_connector_2026-12-18"),
             "duration_s":r["duration_s"],"fps":r["fps"],"cuts":len(r["hard_cuts"]),"cuts_per_min":r["cuts_per_min"],
             "events":len(r["motion_events"]),"events_per_min":r["events_per_min"],"still_pct":r["still_share_pct"],"max_still_s":r["max_still_s"],
             "easing_median_s":r["easing_median_s"],"dark_pct":r["dark_median_pct"],"detail_pct":r["detail_median_pct"],
             "lufs":r["loudness"].get("lufs_i"),"true_peak":r["loudness"].get("true_peak_dbtp"),"onsets":len(r["audio_onsets"]),
             "ocr":r["ocr_count"],**{f"ws_{k}":v for k,v in r["word_sync"].items()},**{f"hook_{k}":v for k,v in r["hook"].items()}}
        rows.append(row)
    (out/"dataset.json").write_text(json.dumps(rows,ensure_ascii=False,indent=1))
    with open(out/"dataset.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    def med(k):
        vals=[r[k] for r in rows if isinstance(r.get(k),(int,float))]; return round(statistics.median(vals),3) if vals else None
    summary={k:med(k) for k in rows[0] if k not in ("slug","title")}
    summary["videos"]=len(rows); summary["total_views"]=sum(r["views"] or 0 for r in rows)
    (out/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=1))
    print(json.dumps(summary,ensure_ascii=False,indent=1))
if __name__=="__main__": main()
