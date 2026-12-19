# -*- coding: utf-8 -*-
"""Build one next-4 Storyloom short end to end (system, not one-off):
packaging -> script -> Kokoro voice + exact duration-tensor word marks ->
storyboard events on trigger words -> dense anchor render -> sound-first
mix (bed acts + per-event hits + voice ducking) -> loudnorm 2-pass ->
QC (storyloom.qc) + density gate (storyloom.density) -> contact sheet,
thumbnails x3, transcript for REA, publish pack.

Usage (PC): .venv\\Scripts\\python.exe work\\shorts-next4\\make.py --slug gps-blue-dot
            .venv\\Scripts\\python.exe work\\shorts-next4\\make.py --slug gps-blue-dot --voice-only
"""
from __future__ import annotations
import argparse, json, math, subprocess, sys, wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # repo root (work/shorts-next4 -> repo)
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from episodes import EPISODES               # noqa: E402
import engine                               # noqa: E402

VOICE = "af_heart"; SPEED = 1.335; SR = 24000

def ep_dir(ep): return ROOT / "work" / ep["slug"]

def write_packaging(ep, lines_meta=None):
    d = ep_dir(ep); (d / "script").mkdir(parents=True, exist_ok=True); (d / "vo").mkdir(exist_ok=True)
    req = {"voice": VOICE, "speed": SPEED, "utterances": [
        {"id": f"L{i+1:02d}", "file": f"L{i+1:02d}-en.wav", "text": ln[0]}
        for i, ln in enumerate(ep["lines"])]}
    (d / "script" / "narration-request-en.json").write_text(
        json.dumps(req, ensure_ascii=False, indent=2), encoding="utf-8")
    packaging = {"title": ep["title"], "thumbnail_text": ep["thumb_text"],
                 "thumbnail_sub": ep["thumb_sub"], "thumbnail_line": ep["thumb_line"],
                 "promise": "contradiction 0-6s, answer key by ~12s, promise fulfilled <=30s",
                 "sources": ep["sources"], "claim_notes": ep["claim_notes"],
                 "language": "en", "canvas": [1080, 1920], "preview_canvas": [720, 1280]}
    (d / "packaging-en.json").write_text(json.dumps(packaging, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    board = {"episode": ep["slug"], "title": ep["title"], "theme": ep["theme"],
             "format": "vertical 1080x1920 master / 720x1280 preview, 60-90s short, voice-first",
             "anchor": "one anchor transforms, 0 hard cuts, accent #d9822b = hidden layer",
             "lines": []}
    for i, ln in enumerate(ep["lines"]):
        row = {"id": f"L{i+1:02d}", "text_en": ln[0], "trigger_word": ln[1],
               "label": ln[2], "hero": ln[3], "anchor": ln[4], "overlays": ln[5],
               "sound_cue": ln[6],
               "word_cue": {"trigger_word": ln[1],
                            "rule": "event starts on exact Kokoro duration-tensor mark"}}
        if lines_meta: row.update(lines_meta[i])
        board["lines"].append(row)
    (d / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    return d

def synth_voice(ep, speed=SPEED):
    """Kokoro synth + exact marks from the same duration tensor (sample-identical)."""
    import word_marks as wm
    d = write_packaging(ep)
    model = ROOT / "models" / "kokoro" / "kokoro-v1.0.onnx"
    voices = ROOT / "models" / "kokoro" / "voices-v1.0.bin"
    eng = wm.timed_engine(model, voices)
    manifest, marks, cursor = [], {}, 0
    for i, ln in enumerate(ep["lines"]):
        uid = f"L{i+1:02d}"; text = ln[0]
        pcm, spoken = wm.spoken_line(eng, text, VOICE, speed)
        word_list = wm.word_marks(eng, text, spoken)
        assert len(word_list) == len(text.split()), (uid, word_list, text)
        fname = f"{uid}-en.wav"
        with wave.open(str(d / "vo" / fname), "wb") as fh:
            fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(SR)
            fh.writeframes(pcm.tobytes())
        manifest.append({"id": uid, "file": fname, "text": text, "samples": len(pcm),
                         "startSample": cursor, "endSample": cursor + len(pcm)})
        marks[uid] = {"words": [[w, a, b] for w, a, b in word_list]}
        cursor += len(pcm)
        print(f"{uid}: {len(pcm)/SR:.2f}s", flush=True)
    (d / "vo" / "manifest-en.json").write_text(json.dumps(
        {"sampleRate": SR, "voice": VOICE, "speed": speed, "utterances": manifest,
         "totalSamples": cursor}, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "vo" / "word_marks-en.json").write_text(json.dumps(marks, ensure_ascii=False, indent=1),
                                                 encoding="utf-8")
    words = sum(len(ln[0].split()) for ln in ep["lines"])
    prov = {"engine": "kokoro-onnx duration tensor (tools/word_marks.py timed_engine)",
            "voice": VOICE, "speed": speed, "lang": "en", "lines": len(ep["lines"]),
            "words": words, "interpolated_words": 0, "duration_s": round(cursor / SR, 3),
            "wpm": round(words / (cursor / SR) * 60, 1)}
    (d / "vo" / "word-marks-provenance-en.json").write_text(
        json.dumps(prov, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(prov), flush=True)
    return prov

def load_lines(ep):
    d = ep_dir(ep)
    marks = json.loads((d / "vo" / "word_marks-en.json").read_text(encoding="utf-8"))
    manifest = json.loads((d / "vo" / "manifest-en.json").read_text(encoding="utf-8"))
    offsets = {u["id"]: u["startSample"] / SR for u in manifest["utterances"]}
    lines, meta = [], []
    for i, ln in enumerate(ep["lines"]):
        uid = f"L{i+1:02d}"; off = offsets[uid]
        words = [(w, off + a, off + b) for w, a, b in marks[uid]["words"]]
        trig = next(w for w in words if w[0].strip('.,:;?"').lower() == ln[1].lower())
        lines.append({"id": uid, "text": ln[0], "words": words, "start": words[0][1],
                      "end": words[-1][2], "trigger_at": trig[1], "label": ln[2],
                      "hero": ln[3], "anchor": ln[4], "overlays": ln[5], "cue": ln[6]})
        meta.append({"start_s": round(words[0][1], 3), "end_s": round(words[-1][2], 3),
                     "trigger_at_s": round(trig[1], 3)})
    duration = manifest["totalSamples"] / SR
    return lines, duration, meta

# ---------- sound design: bed acts + per-event hits + ducking ----------
def _cue(kind, sr=48000):
    import numpy as np
    rng = np.random.default_rng(abs(hash(kind)) % 9999)
    dur = 0.42; t = np.arange(int(dur * sr)) / sr
    fam = {"ticks": "tick", "dataticks": "tick", "timerticks": "tick", "clicks": "tick",
           "moduleclicks": "tick", "tiles": "tick", "cascade": "tick", "warning": "tick",
           "thock": "thock", "boom": "thock", "thud": "thock", "door": "thock",
           "creak": "creak", "peel": "creak", "stretch": "creak", "stress": "creak",
           "whoosh": "whoosh", "whooshes": "whoosh", "sweep": "whoosh", "reverse": "whoosh",
           "crossfade": "whoosh", "slide": "whoosh", "folds": "whoosh", "popups": "pop",
           "pops": "pop", "pop": "pop", "splat": "pop", "sticky": "pop",
           "chime": "chime", "ding": "chime", "resolve": "chime", "connect": "chime",
           "doorchime": "chime", "unlock": "chime", "confirm": "chime", "unison": "chime",
           "stamp": "stamp", "gavel": "stamp", "register": "stamp", "tag": "stamp",
           "buzz": "buzz", "detune": "buzz", "alert": "buzz", "lost": "buzz",
           "hum": "hum", "roomtone": "hum", "conveyor": "hum", "factory": "hum",
           "crthum": "hum", "static": "noise", "sizzle": "noise", "shutters": "noise",
           "tape": "noise", "rattle": "noise", "assembly": "noise",
           "ping": "ping", "blips": "ping", "uplink": "ping", "beeps": "ping",
           "shutter": "ping", "click": "ping", "lampclick": "ping", "poweroff": "pitchdown",
           "pitchdown": "pitchdown", "pitchup": "pitchup", "riser": "pitchup",
           "lift": "pitchup", "swell": "swell", "drop": "pitchdown", "merge": "thock",
           "glass": "glass", "shimmer": "glass", "drip": "glass", "slosh": "glass",
           "cuptap": "glass", "clink": "glass", "sip": "glass", "screwdriver": "tick",
           "typewriter": "tick", "underline": "tick", "ruler": "tick", "timelapse": "tick",
           "murmur": "noise", "steps": "thock", "darktone": "hum", "scanclank": "stamp",
           "shrink": "whoosh", "pulse": "thock"}.get(kind, "tick")
    if fam == "tick":
        out = np.zeros_like(t)
        for k in range(4):
            at = int(k * 0.07 * sr); seg = t[:int(0.06 * sr)]
            out[at:at + len(seg)] += np.sin(2 * np.pi * (880 + k * 140) * seg) * np.exp(-seg * 70) * 0.05
    elif fam == "thock":
        out = np.sin(2 * np.pi * 74 * t) * np.exp(-t * 16) * 0.11 \
            + np.sin(2 * np.pi * 330 * t) * np.exp(-t * 30) * 0.035
    elif fam == "creak":
        f = 140 + 90 * np.sin(2 * np.pi * 3 * t)
        out = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 6) * 0.045
    elif fam == "whoosh":
        noise = np.convolve(rng.standard_normal(len(t)), np.ones(48) / 48, mode="same")
        out = noise * np.sin(np.pi * t / dur) ** 2 * 0.20
    elif fam == "pop":
        out = np.zeros_like(t)
        for k in range(5):
            at = int(rng.uniform(0, 0.22) * sr); seg = t[:int(0.09 * sr)]
            out[at:at + len(seg)] += np.sin(2 * np.pi * rng.uniform(420, 900) * seg) * np.exp(-seg * 55) * 0.07
    elif fam == "chime":
        out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * a
                  for f, a in [(660, 0.05), (990, 0.035), (1320, 0.02)])
    elif fam == "stamp":
        out = np.sin(2 * np.pi * 96 * t) * np.exp(-t * 22) * 0.12 \
            + np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, mode="same") \
            * np.exp(-t * 60) * 0.10
    elif fam == "buzz":
        out = np.sign(np.sin(2 * np.pi * 148 * t)) * np.exp(-t * 9) * 0.028
    elif fam == "hum":
        out = (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t)) \
            * np.sin(np.pi * t / dur) * 0.035
    elif fam == "noise":
        out = np.convolve(rng.standard_normal(len(t)), np.ones(90) / 90, mode="same") \
            * np.sin(np.pi * t / dur) * 0.16
    elif fam == "ping":
        out = sum(np.sin(2 * np.pi * (1180 + k * 220) * (t - k * 0.09)) *
                  np.exp(-np.maximum(t - k * 0.09, 0) * 26) * 0.045 * (t >= k * 0.09)
                  for k in range(3))
    elif fam in ("pitchdown", "pitchup"):
        f0, f1 = (620, 240) if fam == "pitchdown" else (280, 760)
        f = f0 + (f1 - f0) * t / dur
        out = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 5) * 0.05
    elif fam == "swell":
        out = np.sin(2 * np.pi * 62 * t) * np.sin(np.pi * t / dur) ** 2 * 0.10
    else:  # glass
        out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 18) * a
                  for f, a in [(1560, 0.04), (2340, 0.025), (3120, 0.012)])
    return out

def mix_wav(path, duration, lines, voice_pcm, sr=48000):
    import numpy as np
    n = int(duration * sr); t = np.arange(n) / sr
    rng = np.random.default_rng(7)
    third = len(lines) // 3
    acts = [(0.0, 55.0), (lines[third]["start"], 65.4), (lines[2 * third]["start"], 49.0)]
    bed = np.zeros(n)
    for ai, (start, root) in enumerate(acts):
        end = acts[ai + 1][0] if ai + 1 < len(acts) else duration
        seg = (np.sin(2 * np.pi * root * t) + 0.6 * np.sin(2 * np.pi * root * 1.5 * t)
               + 0.45 * np.sin(2 * np.pi * root * 2 * t) + 0.3 * np.sin(2 * np.pi * root * 3 * t)) / 2.35
        env = np.clip((t - start) / 1.2, 0, 1) * np.clip((end + 1.2 - t) / 1.2, 0, 1)
        bed += seg * env
    swell = 0.65 + 0.35 * np.sin(2 * np.pi * 0.06 * t)
    pulse = 0.25 * np.sin(2 * np.pi * 2 * t) ** 8 * np.sin(2 * np.pi * 220 * t)
    room = np.convolve(rng.standard_normal(n), np.ones(240) / 240, mode="same") * 0.010
    bed = bed * swell * 0.055 + pulse * 0.012 + room
    # duck bed under voice (envelope follower, ~ -7 dB while speaking)
    voice48 = np.interp(np.arange(n) / sr, np.arange(len(voice_pcm)) / SR,
                        voice_pcm.astype(np.float64) / 32768.0)
    env = np.convolve(np.abs(voice48), np.ones(2400) / 2400, mode="same")
    duck = 1.0 - 0.58 * np.clip(env * 6.0, 0, 1)
    audio = bed * duck
    for i, ln in enumerate(lines):  # sound hit exactly on trigger word
        at = int(ln["trigger_at"] * sr)
        cue = _cue(ln["cue"], sr)
        end = min(n, at + len(cue))
        if end > at: audio[at:end] += cue[:end - at]
        # whoosh into the event
        wn = int(0.20 * sr)
        noise = np.convolve(rng.standard_normal(wn), np.ones(36) / 36, mode="same")
        whoosh = noise * np.sin(np.pi * np.arange(wn) / wn) ** 2 * 0.13
        lo = max(0, at - wn)
        if at > lo: audio[lo:at] += whoosh[wn - (at - lo):]
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as fh:
        fh.setnchannels(2); fh.setsampwidth(2); fh.setframerate(sr)
        fh.writeframes(stereo.tobytes())
    return path

def captions_srt(lines, out):
    def stamp(s):
        ms = int(round(s * 1000))
        return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
    cues = []
    for i, ln in enumerate(lines, 1):
        wrapped, cur = [], ""
        for word in ln["text"].split():
            if len(cur) + len(word) + 1 > 42 and cur:
                wrapped.append(cur); cur = word
            else:
                cur = f"{cur} {word}".strip()
        if cur: wrapped.append(cur)
        cues.append(f"{i}\n{stamp(ln['start'])} --> {stamp(ln['end'])}\n" + "\n".join(wrapped[:2]) + "\n")
    Path(out).write_text("\n".join(cues), encoding="utf-8")
    return out

def render(ep, canvas=(1080, 1920), ss=1.5):
    from storyloom import config as config_mod
    from storyloom.render import _loudnorm_second_pass
    from storyloom.sound import loudnorm_filter
    mode = config_mod.mode("short")
    d = ep_dir(ep)
    lines, voice_dur, meta = load_lines(ep)
    write_packaging(ep, meta)
    duration = voice_dur + 0.7
    scene = engine.Scene(ep, lines, ss=ss)
    # voice concat exactly as manifest declares
    frames = b""
    manifest = json.loads((d / "vo" / "manifest-en.json").read_text(encoding="utf-8"))
    for u in manifest["utterances"]:
        with wave.open(str(d / "vo" / u["file"]), "rb") as fh:
            frames += fh.readframes(fh.getnframes())
    import numpy as np
    voice_pcm = np.frombuffer(frames, dtype="<i2")
    voice_wav = d / "voice-en.wav"
    with wave.open(str(voice_wav), "wb") as fh:
        fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(SR); fh.writeframes(frames)
    bed_wav = mix_wav(d / "bed-en.wav", duration, lines, voice_pcm)
    subs = captions_srt(lines, d / "captions-en.srt")
    out = d / f"{ep['slug']}-en.mp4"
    fps = 30
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{canvas[0]}x{canvas[1]}", "-r", str(fps), "-i", "-",
           "-i", str(voice_wav), "-i", str(bed_wav), "-i", str(subs),
           "-filter_complex",
           f"[1:a]aresample=48000,apad=whole_dur={duration}[voice];"
           f"[2:a]volume=0.9[bed];[voice][bed]amix=inputs=2:duration=first:normalize=0,"
           f"{loudnorm_filter(mode)}[aout]",
           "-map", "0:v", "-map", "[aout]", "-map", "3:s",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
           "-c:a", "aac", "-b:a", "384k", "-ar", "48000", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng", "-metadata", f"title={ep['title']}",
           "-t", str(duration), str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    total = int(duration * fps)
    try:
        for i in range(total):
            frame = scene.frame(i / fps)
            if frame.size != canvas:
                from PIL import Image as _Im
                frame = frame.resize(canvas, _Im.LANCZOS)
            proc.stdin.write(frame.tobytes())
            if i % 300 == 0: print(f"frame {i}/{total}", flush=True)
    finally:
        proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", "replace"); proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg render failed: {stderr[-2000:]}")
    _loudnorm_second_pass(out, mode)
    # thumbnails x3 (one element changes per variant)
    engine.thumbnail(scene, ep, d / "thumbnail-1.png")
    ep2 = dict(ep, thumb_text=ep["thumb_sub"].split()[0] + " " + ep["thumb_sub"].split()[-1]
               if len(ep["thumb_sub"].split()) > 1 else ep["thumb_sub"],
               thumb_sub=ep["thumb_text"])
    engine.thumbnail(scene, ep2, d / "thumbnail-2.png")
    ep3 = dict(ep, thumb_line=1)
    engine.thumbnail(scene, ep3, d / "thumbnail-3.png")
    # contact sheet 1fps-ish storyboard
    from storyloom.render import contact_sheet
    contact_sheet(out, str(d / "contact.jpg"), cols=6, rows=5)
    # transcript for REA word-sync
    transcript = {"segments": [{"words": [
        {"w": w, "start": round(a, 3), "end": round(b, 3)}
        for ln in lines for w, a, b in ln["words"]]}]}
    (d / "transcript.json").write_text(json.dumps(transcript, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    print(f"rendered {out} {duration:.2f}s", flush=True)
    return out, lines, duration

def qc(ep, out, lines):
    from storyloom import config as config_mod
    from storyloom.qc import analyze, gate
    from storyloom.voice import Word
    try:
        from storyloom.density import audit
    except ImportError:
        sys.path.insert(0, str(HERE)); from density import audit
    mode = config_mod.mode("short")
    words = [Word(w, a, b) for ln in lines for w, a, b in ln["words"]]
    measured = analyze(out, words=words, sample_fps=mode.qc["sample_fps"])
    result = gate(measured, mode)
    board_lines = [{"anchor": ln["anchor"], "overlays": ln["overlays"], "cue": ln["cue"],
                    "label": ln["label"], "hero": ln["hero"]} for ln in lines]
    dens = audit(ep, board_lines, measured, mode="short")
    words_n = len(words)
    dur = measured["duration_s"]
    summary = {"slug": ep["slug"], "title": ep["title"], "file": str(out),
               "duration_s": dur, "words": words_n,
               "wpm": round(words_n / dur * 60, 1),
               "words_first_6s": sum(1 for w in words if w.start < 6),
               "words_first_30s": sum(1 for w in words if w.start < 30),
               "events": len(measured["motion_events"]),
               "events_per_min": measured["events_per_min"],
               "word_sync": measured["word_sync"], "max_still_s": measured["max_still_s"],
               "dark_median_pct": measured["dark_median_pct"],
               "loudness": measured["loudness"], "hook": measured["hook"],
               "qc_verdict": result["verdict"], "qc_findings": result["findings"],
               "density_verdict": dens["verdict"], "density_failed_gaps": dens["failed_gaps"],
               "density_gaps": dens["gaps"]}
    d = ep_dir(ep)
    (d / "qc-en.json").write_text(json.dumps(
        {"summary": summary, "measured": measured}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    return summary

def publish_pack(ep, summary):
    d = ep_dir(ep)
    text = f"""# Publish pack — {ep['title']}
Slug: {ep['slug']} · English master · preview 720x1280 · thumbnail 1080x1920 (x3 variants)

## Title
{ep['title']}

## Thumbnail
Text: {ep['thumb_text']} / sub: {ep['thumb_sub']} (complements title, readable 320px)
Files: thumbnail-1.png (main), thumbnail-2.png, thumbnail-3.png

## Description
{ep['description']}

## Sources
""" + "\n".join(f"- {s}" for s in ep["sources"]) + f"""

## Claim notes / caveats
{ep['claim_notes']}

## Measured (draft master)
- Duration {summary['duration_s']}s · {summary['words']} words · {summary['wpm']} wpm
- Words first 6s {summary['words_first_6s']} · first 30s {summary['words_first_30s']}
- Motion events {summary['events']} ({summary['events_per_min']}/min) · max still {summary['max_still_s']}s
- Word-sync median {summary['word_sync'].get('median_dist_s')}s · {summary['word_sync'].get('within_0_3_pct')}% within 0.3s
- Loudness {summary['loudness'].get('lufs_i')} LUFS · TP {summary['loudness'].get('true_peak_dbtp')} dBTP
- QC {summary['qc_verdict']} · density gate {summary['density_verdict']} {summary['density_failed_gaps']}

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth, af_heart. No voice clone.
- Music/SFX: synthesised in code (make.py mix_wav/_cue), no third-party samples.
- Fonts: Inter (OFL) from tools/fonts. Graphics: procedural code (engine.py), no stock/AI imagery, no third-party logos/branding. QR drawn schematic, not scannable.
- Facts: sources above; caveats honoured in script and on-screen labels.
"""
    (d / "publish-pack-en.md").write_text(text, encoding="utf-8")
    return d / "publish-pack-en.md"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--voice-only", action="store_true")
    ap.add_argument("--speed", type=float, default=SPEED)
    ap.add_argument("--skip-voice", action="store_true")
    args = ap.parse_args()
    ep = next(e for e in EPISODES if e["slug"] == args.slug)
    if not args.skip_voice:
        synth_voice(ep, speed=args.speed)
    if args.voice_only:
        return
    out, lines, _ = render(ep)  # 1080x1920 master (final-canvas gate)
    preview = ep_dir(ep) / f"{ep['slug']}-preview-720x1280.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out),
                    "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "18",
                    "-preset", "medium", "-c:a", "copy", "-c:s", "copy", str(preview)],
                   check=True)
    print("preview", preview, flush=True)
    summary = qc(ep, out, lines)
    publish_pack(ep, summary)
    print("DONE", ep["slug"], summary["qc_verdict"], summary["density_verdict"], flush=True)

if __name__ == "__main__":
    main()
