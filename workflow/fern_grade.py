"""Fern-grade redesign system: retention, shot rhythm, packaging, type/color, sound.

Pure Python, no bpy/ffmpeg. Logic only, inspired by measured reference
documentary grammar (cold open, stakes, promise, loops, dense known cuts,
continuous music, one signature colour, 1-4 word labels). No third-party
branding, assets, music or voice is copied; thresholds live in style.json
``fern_grade`` with measured basis, defaults here mirror that block so unit
tests can run without the full contract.
"""
from __future__ import annotations
import math, re, statistics
from collections import Counter

DEFAULTS={
 "hook":{"words_first_30s":[45,90],"stakes_by_seconds":30,"promise_by_seconds":115,
         "branding_after_seconds":35,"first_sentence_max_words":22},
 "script":{"wpm":[145,185],"sentence_mean_words":[8,16],"sentence_p90_max_words":24,
           "turns_per_min_min":1.2,"questions_per_min":[0.15,1.2],
           "max_gap_without_turn_seconds":75,"numbers_per_min_min":0.8},
 "loops":{"min_loops":3,"max_open_seconds":240,"rehook_each_chapter":True},
 "rhythm":{"cuts_per_min":[8,20],"hook_cuts_first_minute_min":18,
           "median_shot_seconds":[1.6,5.0],"short_shot_share_min":0.25,
           "long_shot_share_max":0.18,"max_shot_seconds":20,
           "shot_cov_min":0.35,"labels_per_min":[0.8,3.2],"label_max_words":4},
 "packaging":{"title_chars":[18,55],"title_words":[3,9],"thumbnail_words_max":3,
              "variants":3,"promise_met_by_seconds":60},
 "type":{"label_fraction":[0.055,0.075],"title_fraction":[0.14,0.24],
         "lower_third_fraction":[0.045,0.07],"min_contrast":4.5},
 "color":{"max_colours_per_shot":3,"signature_colours":1,"dark_base_share_min":0.2},
 "sound":{"lufs":[-16,-13.5],"true_peak_max":-1.0,"lra_max":7.0,
          "max_silence_seconds":0.7,"max_silences":3,"music_under_voice_db":[7,14],
          "cue_every_seconds_max":45},
}
TURN=re.compile(r"\b(but|yet|however|except|instead|until|actually|wrong|failed|impossible|problem|turns out|so now|that means)\b",re.I)
NUMBER=re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|hundred|thousand|million|first|second|third)\b",re.I)
CAMERA_PRESETS={
 "cold_open_push":{"move":"push","seconds":[2,4],"use":"scene+stamp, land stakes"},
 "evidence_punch":{"move":"push","seconds":[1.2,2.6],"use":"document/label reveal on word"},
 "map_dive":{"move":"travel","seconds":[3,6],"use":"place to system, one continuous move"},
 "board_scan":{"move":"drift","seconds":[2.5,5],"use":"evidence board / flow nodes"},
 "montage_burst":{"move":"lock","seconds":[1.2,2.6],"use":"hook/reversal quick cuts"},
 "held_payoff":{"move":"drift","seconds":[5,12],"use":"payoff/legacy breathing room"},
 "steady_explain":{"move":"drift","seconds":[3.5,6],"use":"mechanism explanation"},
}
def _cfg(style=None):
    cfg={k:(dict(v) if isinstance(v,dict) else v) for k,v in DEFAULTS.items()}
    for k,v in ((style or {}).get("fern_grade") or {}).items():
        if isinstance(v,dict) and k in cfg: cfg[k].update(v)
    return cfg
def sentences(lines):
    out=[]
    for line in lines:
        out += [s.strip() for s in re.split(r"[.!?]+",line) if s.strip()]
    return out
def script_metrics(lines,seconds=None,style=None,line_seconds=None):
    text=" ".join(lines); words=text.split(); sents=sentences(lines)
    lens=sorted(len(s.split()) for s in sents) or [0]
    dur=seconds or (sum(line_seconds) if line_seconds else (len(words)/2.7 if words else 0))
    # words in first 30s: exact per-line durations when measured (a held hook at a slower
    # rate than the body makes the proportional estimate lie by ~6 words), else proportional
    w30=0; acc=0
    for i,line in enumerate(lines):
        lw=len(line.split())
        ls=line_seconds[i] if line_seconds and i<len(line_seconds) else (
            lw/(len(words)/dur) if words and dur else 0)
        if acc>=30: break
        w30+= lw if acc+ls<=30 else lw*(30-acc)/ls if ls else 0; acc+=ls
    return {"words":len(words),"seconds":round(dur,1),"wpm":round(len(words)/dur*60,1) if dur else 0,
      "sentence_mean_words":round(statistics.mean(lens),1),
      "sentence_median_words":statistics.median(lens),
      "sentence_p90_words":lens[min(len(lens)-1,int(len(lens)*0.9))],
      "words_first_30s":round(w30),"turns":len(TURN.findall(text)),
      "turns_per_min":round(len(TURN.findall(text))/dur*60,2) if dur else 0,
      "questions":text.count("?"),"questions_per_min":round(text.count("?")/dur*60,2) if dur else 0,
      "numbers_per_min":round(len(NUMBER.findall(text))/dur*60,2) if dur else 0,
      "first_sentence_words":len(sents[0].split()) if sents else 0}
def pacing_windows(lines,seconds=None,window=60):
    """Rolling-ish fixed windows: turns/questions/numbers per minute bucket."""
    dur=seconds or sum(len(l.split()) for l in lines)/2.7
    if not dur: return []
    per=dur/max(1,len(lines)); buckets={}
    for i,line in enumerate(lines):
        b=int(i*per//window); d=buckets.setdefault(b,{"window":b,"turns":0,"questions":0,"numbers":0,"words":0})
        d["turns"]+=len(TURN.findall(line)); d["questions"]+=line.count("?")
        d["numbers"]+=len(NUMBER.findall(line)); d["words"]+=len(line.split())
    return [buckets[k] for k in sorted(buckets)]
def max_gap_without_turn(lines,seconds=None):
    dur=seconds or sum(len(l.split()) for l in lines)/2.7
    if not lines: return 0
    per=dur/len(lines); gap=best=0
    for line in lines:
        gap=0 if TURN.search(line) or "?" in line else gap+per; best=max(best,gap)
    return round(best,1)
def loop_findings(story,line_ids,line_seconds=None,style=None):
    cfg=_cfg(style); out=[]; loops=(story or {}).get("loops") or []
    idx={x:i for i,x in enumerate(line_ids)}
    if len(loops)<cfg["loops"]["min_loops"]:
        out.append(("warn","loops",None,f"{len(loops)} open loops declared; fern-grade wants >={cfg['loops']['min_loops']} (one per chapter)"))
    per=line_seconds or 12
    for lp in loops:
        o,c=lp.get("open"),lp.get("close")
        if o not in idx or c not in idx:
            out.append(("error","loops",o,f"loop {lp.get('id','?')} must name existing open/close lines")); continue
        if idx[c]<=idx[o]: out.append(("error","loops",o,f"loop {lp.get('id','?')} closes before it opens"))
        elif (idx[c]-idx[o])*per>cfg["loops"]["max_open_seconds"] and not lp.get("rehook"):
            out.append(("warn","loops",o,f"loop {lp.get('id','?')} open >{cfg['loops']['max_open_seconds']}s without a rehook line"))
    return out
def retention_findings(lines,story=None,chapters=None,seconds=None,style=None):
    cfg=_cfg(style); m=script_metrics(lines,seconds,style); out=[]
    lo,hi=cfg["hook"]["words_first_30s"]
    if not lo<=m["words_first_30s"]<=hi: out.append(("warn","hook",None,f"{m['words_first_30s']} words in first 30s; target {lo}-{hi}"))
    if m["first_sentence_words"]>cfg["hook"]["first_sentence_max_words"]:
        out.append(("warn","hook",None,f"first sentence {m['first_sentence_words']} words; cold open should land in one breath"))
    lo,hi=cfg["script"]["wpm"]
    if m["wpm"] and not lo<=m["wpm"]<=hi: out.append(("warn","pacing",None,f"narration {m['wpm']} wpm outside {lo}-{hi}"))
    lo,hi=cfg["script"]["sentence_mean_words"]
    if not lo<=m["sentence_mean_words"]<=hi: out.append(("warn","pacing",None,f"mean sentence {m['sentence_mean_words']} words outside {lo}-{hi}"))
    if m["sentence_p90_words"]>cfg["script"]["sentence_p90_max_words"]:
        out.append(("warn","pacing",None,f"sentence p90 {m['sentence_p90_words']} words > {cfg['script']['sentence_p90_max_words']}"))
    if m["turns_per_min"]<cfg["script"]["turns_per_min_min"]:
        out.append(("warn","pacing",None,f"turns {m['turns_per_min']}/min below {cfg['script']['turns_per_min_min']}"))
    gap=max_gap_without_turn(lines,seconds)
    if gap>cfg["script"]["max_gap_without_turn_seconds"]:
        out.append(("warn","pacing",None,f"{gap}s without a turn/question (max {cfg['script']['max_gap_without_turn_seconds']}s)"))
    # chapter rehooks: story.rehooks lines or a turn/question in first 2 lines of chapter
    if chapters and cfg["loops"]["rehook_each_chapter"]:
        ids=[f"u{i+1:03d}" for i in range(len(lines))]
        rehooks=set((story or {}).get("rehooks") or [])
        for ch in chapters[1:]:
            start=ids.index(ch["from"]) if ch.get("from") in ids else None
            if start is None: continue
            head=" ".join(lines[start:start+2])
            if ch["from"] not in rehooks and not TURN.search(head) and "?" not in head:
                out.append(("warn","rehook",ch["from"],f"chapter '{ch.get('title','')}' opens without a rehook (turn/question/rehooks entry)"))
    out += loop_findings(story,[f"u{i+1:03d}" for i in range(len(lines))],
                         (seconds/len(lines) if seconds and lines else None),style)
    return out,m
def shot_plan(beat_seconds,profile="steady_explain",hook=False):
    """Known-cut plan: deterministic unequal shot lengths summing to beat."""
    if beat_seconds<=0: return []
    if hook: pattern=[1.4,2.2,1.2,2.6,1.6,1.9,2.4,1.3]
    elif profile=="montage_burst": pattern=[1.4,2.2,1.2,2.6,1.6,1.9]
    elif profile=="held_payoff": pattern=[6.0,4.5,7.0,5.0]
    elif profile=="map_dive": pattern=[4.0,3.0,5.0,3.5]
    else: pattern=[3.2,4.6,2.6,5.2,3.8,2.9]
    out=[]; t=0.0; i=0
    while t<beat_seconds-0.01:
        d=min(pattern[i%len(pattern)],beat_seconds-t)
        if beat_seconds-(t+d)<1.0 and beat_seconds-(t+d)>0: d=beat_seconds-t
        out.append({"start":round(t,2),"seconds":round(d,2),"preset":profile if not hook else "montage_burst"})
        t+=d; i+=1
    return out
def rhythm_metrics(shot_seconds,labels=0):
    shots=[float(x) for x in shot_seconds if float(x)>0]; total=sum(shots)
    if not shots: return {"shots":0}
    mean=statistics.mean(shots); sd=statistics.pstdev(shots) if len(shots)>1 else 0
    first_min=0; acc=0
    for s in shots:
        if acc>=60: break
        first_min+=1; acc+=s
    return {"shots":len(shots),"seconds":round(total,1),"cuts_per_min":round(len(shots)/total*60,2),
      "median_shot_seconds":round(statistics.median(shots),2),"mean_shot_seconds":round(mean,2),
      "shot_cov":round(sd/mean,2) if mean else 0,
      "short_share":round(sum(s<2.5 for s in shots)/len(shots),3),
      "long_share":round(sum(s>10 for s in shots)/len(shots),3),
      "longest_shot_seconds":round(max(shots),1),"hook_shots_first_minute":first_min,
      "labels_per_min":round(labels/total*60,2) if total else 0}
def rhythm_findings(shot_seconds,labels=0,style=None):
    cfg=_cfg(style)["rhythm"]; m=rhythm_metrics(shot_seconds,labels); out=[]
    if not m.get("shots"): return [("error","rhythm",None,"no known shots to judge")],m
    lo,hi=cfg["cuts_per_min"]
    if not lo<=m["cuts_per_min"]<=hi: out.append(("warn","rhythm",None,f"known cuts {m['cuts_per_min']}/min outside {lo}-{hi}"))
    if m["hook_shots_first_minute"]<cfg["hook_cuts_first_minute_min"]:
        out.append(("warn","rhythm",None,f"hook has {m['hook_shots_first_minute']} shots in first minute; target >={cfg['hook_cuts_first_minute_min']}"))
    lo,hi=cfg["median_shot_seconds"]
    if not lo<=m["median_shot_seconds"]<=hi: out.append(("warn","rhythm",None,f"median shot {m['median_shot_seconds']}s outside {lo}-{hi}s"))
    if m["short_share"]<cfg["short_shot_share_min"]: out.append(("warn","rhythm",None,f"short-shot share {m['short_share']} below {cfg['short_shot_share_min']}"))
    if m["shot_cov"]<cfg["shot_cov_min"]: out.append(("warn","rhythm",None,f"shot-length CoV {m['shot_cov']} below {cfg['shot_cov_min']} (uniform pacing)"))
    if m["longest_shot_seconds"]>cfg["max_shot_seconds"]: out.append(("warn","rhythm",None,f"longest shot {m['longest_shot_seconds']}s > {cfg['max_shot_seconds']}s"))
    lo,hi=cfg["labels_per_min"]
    if labels and not lo<=m["labels_per_min"]<=hi: out.append(("warn","labels",None,f"labels {m['labels_per_min']}/min outside {lo}-{hi}"))
    return out,m
def storyboard_shot_seconds(board,beat_seconds):
    """Known cuts from storyboard explicit shots; beats without shots = 1 held shot (honest)."""
    out=[]; labels=0; per_beat={}
    for beat,secs in beat_seconds.items():
        spec=(board.get("beats") or {}).get(beat) or {}
        labels+=len(spec.get("labels") or [])+ (1 if spec.get("hud") else 0)+(1 if spec.get("counter") else 0)
        starts=sorted(float(s.get("start",0)) for s in spec.get("shots") or [])
        if starts:
            starts=[s for s in starts if s<secs]
            if not starts or starts[0]>0: starts=[0.0]+starts
            durs=[b-a for a,b in zip(starts,starts[1:]+[secs])]
        else: durs=[secs]
        per_beat[beat]=[round(d,2) for d in durs]; out+=durs
    return out,labels,per_beat
def packaging_findings(pack,style=None):
    cfg=_cfg(style)["packaging"]; out=[]
    titles=(pack or {}).get("titles") or []
    if len(titles)<cfg["variants"]: out.append(("warn","packaging",None,f"{len(titles)} title variants; want {cfg['variants']} for Test & Compare"))
    for t in titles:
        if not cfg["title_chars"][0]<=len(t)<=cfg["title_chars"][1]:
            out.append(("warn","packaging",None,f"title {len(t)} chars outside {cfg['title_chars']}: {t!r}"))
        if not cfg["title_words"][0]<=len(t.split())<=cfg["title_words"][1]:
            out.append(("warn","packaging",None,f"title {len(t.split())} words outside {cfg['title_words']}: {t!r}"))
    thumbs=(pack or {}).get("thumbnails") or []
    if len(thumbs)<cfg["variants"]: out.append(("warn","packaging",None,f"{len(thumbs)} thumbnail variants; want {cfg['variants']}"))
    title_words=set(re.findall(r"[a-z0-9]+"," ".join(titles).lower()))
    for th in thumbs:
        words=th.get("words") or []
        if len(words)>cfg["thumbnail_words_max"]: out.append(("error","packaging",None,f"thumbnail words {words} exceed {cfg['thumbnail_words_max']}"))
        overlap=[w for w in words if w.lower() in title_words and len(w)>3]
        if overlap: out.append(("warn","packaging",None,f"thumbnail repeats title words {overlap}; complement, do not repeat"))
        if not th.get("focal"): out.append(("error","packaging",None,"thumbnail variant has no focal element"))
    if not (pack or {}).get("promise_line"): out.append(("error","packaging",None,"packaging has no promise_line (line that pays the title/thumbnail promise)"))
    return out
def _lum(hexv):
    h=hexv.lstrip("#"); rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    rgb=[c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4 for c in rgb]
    return 0.2126*rgb[0]+0.7152*rgb[1]+0.0722*rgb[2]
def contrast(a,b):
    la,lb=_lum(a),_lum(b); hi,lo=max(la,lb),min(la,lb); return round((hi+0.05)/(lo+0.05),2)
def type_color_findings(system,style_palette=None,style=None):
    cfg=_cfg(style); out=[]; pal=(system or {}).get("palette") or {}
    # single source: every hex must exist in style palette hexes if provided
    if style_palette:
        allowed={str(v.get("hex","")).lower() for v in style_palette.values() if isinstance(v,dict)}
        for name,v in pal.items():
            hx=str((v or {}).get("hex","")).lower()
            if hx and allowed and hx not in allowed:
                out.append(("error","palette-drift",None,f"palette '{name}' {hx} is not in style.json (single source); drift is an error"))
    els=(system or {}).get("elements") or {}
    for name,key in [("label","label_fraction"),("title","title_fraction"),("lower_third","lower_third_fraction")]:
        size=(els.get(name) or {}).get("size_fraction_of_height")
        if size is not None and not cfg["type"][key][0]<=size<=cfg["type"][key][1]:
            out.append(("warn","typography",None,f"{name} size {size} outside {cfg['type'][key]}"))
    if pal.get("paper") and pal.get("ink"):
        c=contrast(pal["paper"]["hex"],pal["ink"]["hex"])
        if c<cfg["type"]["min_contrast"]: out.append(("error","typography",None,f"paper/ink contrast {c} below {cfg['type']['min_contrast']}"))
    return out
def cue_sheet(beats,beat_starts=None):
    """Deterministic sound cue sheet from per-beat declarations."""
    cues=[]; t=0.0
    for beat,spec in beats.items():
        start=(beat_starts or {}).get(beat,t); dur=float(spec.get("seconds",20))
        sfx=spec.get("sfx") or {}
        cues.append({"beat":beat,"at_seconds":round(start,2),"kind":sfx.get("kind","hit"),
                     "cue":sfx.get("cue","cut hit"),"level_db_under_voice":sfx.get("level_db_under_voice",8),
                     "source":sfx.get("source","synth"),"licence":sfx.get("licence","owned synth"),
                     "fallback":sfx.get("fallback","synth hit"),
                     "music":spec.get("music","bed_continue")})
        t=start+dur
    return cues
def sound_findings(cues,metrics=None,style=None):
    cfg=_cfg(style)["sound"]; out=[]
    times=sorted(c["at_seconds"] for c in cues)
    gaps=[b-a for a,b in zip(times,times[1:])]
    if gaps and max(gaps)>cfg["cue_every_seconds_max"]:
        out.append(("warn","sound",None,f"max cue gap {max(gaps):.0f}s > {cfg['cue_every_seconds_max']}s"))
    for c in cues:
        if not c.get("licence"): out.append(("error","sound",None,f"cue {c.get('beat')} has no licence/provenance"))
        lv=c.get("level_db_under_voice")
        if lv is not None and not 3<=lv<=24: out.append(("warn","sound",None,f"cue {c.get('beat')} level {lv}dB under voice outside 3-24"))
    m=metrics or {}
    if "lufs" in m and not cfg["lufs"][0]<=m["lufs"]<=cfg["lufs"][1]:
        out.append(("error","sound",None,f"loudness {m['lufs']} LUFS outside {cfg['lufs']}"))
    if m.get("true_peak",-99)>cfg["true_peak_max"]: out.append(("error","sound",None,f"true peak {m['true_peak']} > {cfg['true_peak_max']}"))
    if m.get("silences_over_0_7s",0)>cfg["max_silences"]:
        out.append(("warn","sound",None,f"{m['silences_over_0_7s']} silences >0.7s; music should be continuous"))
    return out
def scene_mix(board):
    beats=list((board.get("beats") or {}).values())
    scenes=[(b.get("scene") or "?") for b in beats]
    c=Counter(scenes); total=len(scenes) or 1
    roles=Counter(cast.get("role") for b in beats for cast in b.get("cast") or [] if cast.get("role"))
    envs=Counter(b.get("environment") for b in beats if b.get("environment"))
    return {"beats":len(scenes),"scenes":dict(c),"distinct":len(c),
            "top_share":round(max(c.values())/total,2) if c else 0,
            "cast_beats":sum(1 for b in beats if b.get("cast")),
            "cast_roles":dict(roles),
            "environment_beats":sum(1 for b in beats if b.get("environment")),
            "environments":dict(envs)}

def sentence_stats(lines):
    """Sentence-length distribution of narration lines (mean is the gated figure)."""
    lens=sorted(len(s.split()) for s in sentences(lines)) or [0]
    return {"sentences":len(lens),"mean_words":round(statistics.mean(lens),2),
            "median_words":statistics.median(lens),
            "p90_words":lens[min(len(lens)-1,int(len(lens)*0.9))],
            "max_words":lens[-1],"short_share":round(sum(x<=5 for x in lens)/len(lens),3)}
def pacing_plan(words,seconds,target_wpm=164.0,current_length_scale=None):
    """What synthesis rate lands `words` in the target wpm, from a measured current take.

    Pure arithmetic on measured numbers: speed_factor multiplies the current speaking rate
    (Kokoro `speed`), duration_factor multiplies the current duration (Piper `length_scale`
    scales by the same factor). No threshold lives here; the target is the caller's, read
    from style.json/skill, and the result is checked by re-measuring the new take.
    """
    if not words or not seconds: return {}
    current=words/seconds*60
    plan={"words":words,"seconds":round(seconds,1),"current_wpm":round(current,1),
          "target_wpm":target_wpm,"target_seconds":round(words/target_wpm*60,1),
          "speed_factor":round(target_wpm/current,4),
          "duration_factor":round(current/target_wpm,4)}
    if current_length_scale:
        plan["current_length_scale"]=current_length_scale
        plan["target_length_scale"]=round(current_length_scale*current/target_wpm,4)
    return plan
def timing_error(estimate_starts,exact_starts):
    """|estimate-exact| distribution for word starts: the gain exact marks must prove."""
    errs=sorted(abs(float(a)-float(b)) for a,b in zip(estimate_starts,exact_starts))
    if not errs: return {"words":0}
    return {"words":len(errs),"median_s":round(statistics.median(errs),3),
            "p90_s":round(errs[min(len(errs)-1,int(len(errs)*0.9))],3),
            "max_s":round(errs[-1],3),"mean_s":round(statistics.mean(errs),3)}
def long_shot_splits(per_beat_shots,max_seconds=12.0):
    """Proposed extra cut starts (beat-relative) for every shot longer than max_seconds.

    Deterministic unequal splits from the steady pattern, so a held travel glide becomes
    known cuts on new views instead of one 20s+ shot; the coordinator assigns the views.
    Returns {beat:[{"shot_start":s,"shot_seconds":d,"add_cuts_at":[...]}]}.
    """
    pattern=[3.2,4.6,2.6,5.2,3.8,2.9]; out={}
    for beat,durs in (per_beat_shots or {}).items():
        start=0.0
        for dur in durs:
            if dur>max_seconds:
                cuts=[]; t=start; i=0
                while start+dur-t>max_seconds:
                    t+=pattern[i%len(pattern)]; i+=1
                    if start+dur-t>=1.0: cuts.append(round(t,2))
                out.setdefault(beat,[]).append({"shot_start":round(start,2),
                    "shot_seconds":round(dur,2),"add_cuts_at":cuts})
            start+=dur
    return out
