"""Clean-room REA-equivalent video decomposition. Written from scratch for Storyloom.
No code from JuneYaooo/rea-video. Local only, no network calls."""
from __future__ import annotations
import json, math, re, subprocess, statistics
from pathlib import Path
import numpy as np
import cv2

def probe(path):
    out=subprocess.check_output(["ffprobe","-v","quiet","-print_format","json","-show_format","-show_streams",str(path)],text=True)
    d=json.loads(out); v=next(s for s in d["streams"] if s["codec_type"]=="video")
    fps=eval(v.get("avg_frame_rate","30/1")) if "/" in str(v.get("avg_frame_rate")) else float(v.get("avg_frame_rate",30))
    return {"duration_s":round(float(d["format"]["duration"]),3),"width":v["width"],"height":v["height"],"fps":round(fps,3),"codec":v["codec_name"]}

def loudness(path):
    p=subprocess.run(["ffmpeg","-i",str(path),"-af","loudnorm=print_format=json","-f","null","-"],capture_output=True,text=True)
    m=re.search(r'\{\s*"input_i".*?\}',p.stderr,re.S)
    if not m: return {}
    d=json.loads(m.group(0)); return {"lufs_i":float(d["input_i"]),"true_peak_dbtp":float(d["input_tp"]),"lra":float(d["input_lra"])}

def audio_onsets(path,dur):
    # decode mono 16k via ffmpeg pipe, RMS 0.1s, onset = jump >6dB
    p=subprocess.run(["ffmpeg","-v","quiet","-i",str(path),"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True)
    a=np.frombuffer(p.stdout,dtype=np.int16).astype(np.float64)/32768
    n=int(1600); frames=len(a)//n
    if frames<2: return [],[]
    rms=np.sqrt((a[:frames*n].reshape(frames,n)**2).mean(axis=1)+1e-12)
    db=20*np.log10(rms+1e-9)
    onsets=[round(float(i*0.1),2) for i in range(1,frames) if db[i]-db[i-1]>6 and db[i]>-45]
    silences=[]; start=None
    for i,v in enumerate(db):
        if v<-45 and start is None: start=i
        if v>=-45 and start is not None:
            if (i-start)*0.1>=0.4: silences.append([round(start*0.1,2),round(i*0.1,2)])
            start=None
    return onsets,silences

def peaks(t,vals,thr,min_dist_s=1.0):
    out=[]; last=-1e9
    for i in range(1,len(vals)-1):
        if vals[i]>=vals[i-1] and vals[i]>=vals[i+1] and vals[i]>thr and t[i]-last>=min_dist_s:
            out.append(i); last=t[i]
    return out

def easing_width(t,vals,idx):
    half=vals[idx]/2; l=idx
    while l>0 and vals[l]>half: l-=1
    r=idx
    while r<len(vals)-1 and vals[r]>half: r+=1
    return round(float(t[r]-t[l]),3)

def palette(frames,k=5):
    px=np.concatenate([f.reshape(-1,3) for f in frames]).astype(np.float32)
    if len(px)>60000: px=px[np.linspace(0,len(px)-1,60000).astype(int)]
    crit=(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,20,1.0)
    _,labels,centers=cv2.kmeans(px,k,None,crit,3,cv2.KMEANS_PP_CENTERS)
    counts=np.bincount(labels.flatten(),minlength=k)/len(px)
    order=np.argsort(-counts)
    return [{"hex":"#%02X%02X%02X"%tuple(int(x) for x in centers[i][::-1]),"share":round(float(counts[i]),4)} for i in order]

def analyze(path,transcript=None,ocr=None,sample_fps=10):
    path=Path(path); meta=probe(path); dur=meta["duration_s"]
    # fast path: ffmpeg decodes+scales at sample_fps, raw BGR pipe
    W,H=(180,320) if meta["height"]>meta["width"] else (320,180)
    proc=subprocess.Popen(["ffmpeg","-v","quiet","-i",str(path),"-vf",f"fps={sample_fps},scale={W}:{H}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    prev=None; prev_hist=None; t=[]; diff=[]; histd=[]; dark=[]; detail=[]; pal_frames=[]; thumbs=[]; idx=0
    while True:
        buf=proc.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        small=np.frombuffer(buf,dtype=np.uint8).reshape(H,W,3)
        gray=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY); hsv=cv2.cvtColor(small,cv2.COLOR_BGR2HSV)
        hist=cv2.calcHist([hsv],[0,1],None,[30,32],[0,180,0,256]); cv2.normalize(hist,hist)
        tt=idx/sample_fps
        if prev is not None:
            t.append(round(tt,3)); diff.append(float(np.mean(cv2.absdiff(gray,prev))))
            histd.append(float(cv2.compareHist(prev_hist,hist,cv2.HISTCMP_BHATTACHARYYA)))
        dark.append(float(np.mean(gray<40))); detail.append(float(np.mean(np.abs(cv2.Laplacian(gray,cv2.CV_64F))>24)))
        if idx%30==0 and len(pal_frames)<40: pal_frames.append(small[::2,::2])
        if idx%10==0 and len(thumbs)<200: thumbs.append((tt,cv2.resize(small,(108,192)) if H>W else cv2.resize(small,(192,108))))
        prev=gray; prev_hist=hist; idx+=1
    proc.wait()
    t=np.array(t); diff=np.array(diff); histd=np.array(histd)
    cuts=[round(float(t[i]),2) for i in range(len(t)) if histd[i]>0.35 and diff[i]>12]
    # dedupe cuts within 0.5s
    dc=[]
    for c in cuts:
        if not dc or c-dc[-1]>=0.5: dc.append(c)
    cuts=dc
    thr=float(np.percentile(diff,90)) if len(diff) else 0
    ev_idx=peaks(t,diff,thr,1.0)
    events=[{"t":round(float(t[i]),2),"strength":round(float(diff[i]),2),"easing_width_s":easing_width(t,diff,i)} for i in ev_idx]
    still_runs=[]; s=None
    for i,v in enumerate(diff):
        if v<1 and s is None: s=i
        if v>=1 and s is not None:
            if t[i-1]-t[s]>=0.3: still_runs.append([round(float(t[s]),2),round(float(t[i-1]),2)])
            s=None
    words=[]
    if transcript and Path(transcript).exists():
        d=json.loads(Path(transcript).read_text())
        for seg in d.get("segments",[]):
            for w in seg.get("words",[]): words.append({"w":w["w"],"start":w["start"],"end":w["end"]})
    sync={}
    if words and events:
        starts=np.array([w["start"] for w in words])
        dists=[min(abs(e["t"]-starts)) for e in events]
        sync={"median_dist_s":round(float(np.median(dists)),3),"within_0_3_pct":round(100*float(np.mean(np.array(dists)<=0.3)),1),
              "words":len(words),"wpm_speech":round(len(words)/max(1,(words[-1]["end"]-words[0]["start"]))*60,1),
              "words_first_30s":sum(1 for w in words if w["start"]<30),
              "gaps_over_0_4s":sum(1 for a,b in zip(words,words[1:]) if b["start"]-a["end"]>0.4)}
    ocr_texts=[]
    if ocr and Path(ocr).exists():
        d=json.loads(Path(ocr).read_text())
        for fr in d:
            for x in fr.get("texts",[]): ocr_texts.append({"t":fr["t"],"text":x["text"],"conf":x.get("conf")})
    onsets,silences=audio_onsets(path,dur)
    bounds=[0.0]+cuts+[dur]
    shots=[{"start":round(bounds[i],2),"end":round(bounds[i+1],2),"dur":round(bounds[i+1]-bounds[i],2)} for i in range(len(bounds)-1)]
    hook={"events_first_6s":sum(1 for e in events if e["t"]<6),"events_first_12s":sum(1 for e in events if e["t"]<12),
          "words_first_6s":sum(1 for w in words if w["start"]<6),"first_event_t":events[0]["t"] if events else None,
          "first_cut_t":cuts[0] if cuts else None}
    res={"file":path.name,**meta,"hard_cuts":cuts,"cuts_per_min":round(len(cuts)/dur*60,2),"shots":shots,
      "motion_events":events,"events_per_min":round(len(events)/dur*60,2),
      "diff_median":round(float(np.median(diff)),2) if len(diff) else 0,"diff_p90":round(thr,2),
      "still_share_pct":round(100*float(np.mean(diff<1)),2) if len(diff) else 0,
      "max_still_s":round(max([b-a for a,b in still_runs],default=0),2),"still_runs":still_runs,
      "dark_median_pct":round(100*float(np.median(dark)),1),"detail_median_pct":round(100*float(np.median(detail)),2),
      "palette":palette(pal_frames) if pal_frames else [],"loudness":loudness(path),
      "audio_onsets":onsets,"onsets_per_s":round(len(onsets)/dur,2),"silences_over_0_4s":silences,
      "word_sync":sync,"hook":hook,"ocr_count":len(ocr_texts),"ocr_sample":ocr_texts[:80],
      "easing_median_s":round(float(np.median([e["easing_width_s"] for e in events])),3) if events else None}
    res["recipes"]=recipes(res)
    res["_thumbs"]=thumbs
    return res

def recipes(r):
    out=[]
    if r["cuts_per_min"]<=2: out.append("anchor-transform: μία άγκυρα, συνεχής μεταμόρφωση αντί κοπών")
    if r["events_per_min"]>=15: out.append("dense-events: οπτικό γεγονός κάθε ~3s ή πυκνότερα")
    if r["word_sync"].get("within_0_3_pct",0)>=90: out.append("word-lock: κίνηση δεμένη σε έναρξη λέξης")
    if r["max_still_s"]<=1: out.append("no-dead-air: still κάτω από 1s")
    if r["palette"] and r["palette"][0]["share"]>0.4: out.append("dark-stage: κυρίαρχο σκοτεινό φόντο, ένα accent")
    if r["hook"]["events_first_6s"]>=1: out.append("hook-motion: κίνηση μέσα στα πρώτα 6s")
    return out

def write_outputs(res,outdir):
    outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    thumbs=res.pop("_thumbs",[])
    (outdir/"breakdown.json").write_text(json.dumps(res,ensure_ascii=False,indent=1))
    if thumbs:
        cols=10; rows=math.ceil(len(thumbs)/cols); h,w=thumbs[0][1].shape[:2]
        sheet=np.zeros((rows*h,cols*w,3),dtype=np.uint8)
        for i,(tt,im) in enumerate(thumbs):
            y,x=divmod(i,cols); sheet[y*h:(y+1)*h,x*w:(x+1)*w]=im
            cv2.putText(sheet,f"{tt:.0f}s",(x*w+3,y*h+14),cv2.FONT_HERSHEY_SIMPLEX,0.4,(255,255,255),1)
        cv2.imwrite(str(outdir/"storyboard.jpg"),sheet)
    md=[f"# {res['file']}","",f"- Διάρκεια {res['duration_s']}s, {res['width']}x{res['height']}, {res['fps']}fps",
        f"- Hard cuts {len(res['hard_cuts'])} ({res['cuts_per_min']}/min), motion events {len(res['motion_events'])} ({res['events_per_min']}/min)",
        f"- Word sync {res['word_sync']}",f"- Hook {res['hook']}",f"- Loudness {res['loudness']}, onsets {len(res['audio_onsets'])}",
        f"- Palette {res['palette']}",f"- Still {res['still_share_pct']}%, max {res['max_still_s']}s, easing median {res['easing_median_s']}s",
        "","## Recipes"]+[f"- {x}" for x in res["recipes"]]+["","## Shots"]+[f"- {s['start']}–{s['end']}s ({s['dur']}s)" for s in res["shots"]]
    (outdir/"VIDEO.md").write_text("\n".join(md))
    (outdir/"report.html").write_text("<html><meta charset=utf-8><body><pre>"+"\n".join(md)+"</pre><img src=storyboard.jpg style=max-width:100%></body></html>")
    return res
