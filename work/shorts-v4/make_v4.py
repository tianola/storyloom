"""Storyloom v4 Wi-Fi proof renderer (deterministic, manifest-driven).

Reads ONLY: motivation-manifest.json (pre-render hard gate: FAIL = no
render), storyboard.json, sound-plan.json, v3 transcript + voice.
No modulo/parity/ping-pong/punch/gap-filler logic anywhere: camera moves
are the 4 declared in the manifest, cuts are the 8 declared, SFX are the
16 declared cues, labels name visible things only.

Outputs work/wifi-sensing-v4/: full 1080x1920, preview 720x1280,
contact sheet, thumbnail, publish pack, qc-v4.json, mix-report.json.
No publication, no rollout to other episodes.
"""
from __future__ import annotations
import json, math, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
OUT = REPO / "work/wifi-sensing-v4"
FPS, W, H, DUR = 30, 1080, 1920, 73.041

def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        print(r.stdout[-4000:]); print(r.stderr[-4000:])
        raise SystemExit(f"command failed {r.returncode}: {cmd[0]}")
    return r

def pre_render_gate():
    from storyloom.motivation_v4 import validate_manifest
    import build_manifest
    manifest = build_manifest.build(build_manifest.load_words())
    (HERE / "motivation-manifest.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    result = validate_manifest(manifest)
    print(result.format_text())
    if not result.passed:
        raise SystemExit("PRE-RENDER GATE FAIL: motivation manifest rejected; render not started")
    # v3-style random fixture must FAIL (proof the gate bites)
    fixture = json.loads((HERE / "fixtures/v3_style_random.json").read_text(encoding="utf-8"))
    bad = validate_manifest(fixture)
    print(f"v3 random fixture: {'FAIL as required' if not bad.passed else 'UNEXPECTED PASS'} "
          f"({len(bad.failures)} gate failures)")
    if bad.passed:
        raise SystemExit("gate does not reject v3-style random manifest")
    counts = {}
    for e in manifest["events"]:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    return manifest, counts

def build_audio():
    from storyloom import sound_v3 as v3
    from storyloom.sound_v4 import mix_v4
    voice, sr = v3.read_wav(REPO / "work/wifi-sensing-v3/voice-en.wav")
    if sr != v3.SR:
        voice = v3.resample_to(voice, sr, v3.SR)
    # trim/pad to declared duration (voice unchanged, only container length)
    n = int(DUR * v3.SR)
    if len(voice) < n:
        import numpy as np
        voice = np.pad(voice, ((0, n - len(voice)),) + ((0, 0),) * (voice.ndim - 1))
    voice = voice[:n]
    mix, report = mix_v4(voice)
    OUT.mkdir(parents=True, exist_ok=True)
    v3.write_wav(OUT / "mix-en.wav", mix)
    (OUT / "mix-report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print("audio", {k: report[k] for k in ("lufs_integrated", "true_peak_dbtp", "lra_lu",
          "stereo_correlation", "low200_share", "cue_count", "cue_gap_max_s", "events_per_min")})
    if report["gates_failures"]:
        raise SystemExit(f"sound gates FAIL: {report['gates_failures']}")
    return report

def render_frames(force=False):
    frames = OUT / "renders/frames"
    frames.mkdir(parents=True, exist_ok=True)
    existing = sorted(frames.glob("f_*.png"))
    need = int(DUR * FPS)
    if len(existing) >= need and not force:
        print(f"frames cached {len(existing)}"); return frames
    blender = REPO / "tools/blender-4.5.15-windows-x64/blender.exe"
    # 4 parallel chunks, same deterministic frames (range arg in scene)
    chunks = [(1 + i * need // 4, (i + 1) * need // 4) for i in range(4)]
    procs = []
    for a, b in chunks:
        procs.append(subprocess.Popen(
            [str(blender), "-b", "--python", str(HERE / "blender_scene.py"), "--",
             str(frames), str(FPS), str(W), str(H), "anim", f"range:{a}:{b}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        print(f"blender chunk {a}-{b}", flush=True)
    codes = [p.wait() for p in procs]
    if any(codes):
        raise SystemExit(f"blender chunk failed {codes}")
    existing = sorted(frames.glob("f_*.png"))
    print(f"frames rendered {len(existing)}/{need}")
    if len(existing) < need:
        raise SystemExit("blender frame count short")
    return frames

# Labels name visible things only; (t0, t1, text, x_frac, y_frac, size)
LABELS = [
    (15.219, 18.109, "CSI", 0.50, 0.16, 54),
    (19.409, 20.755, "LAB", 0.86, 0.20, 40),
    (23.38, 25.68, "MOTION", 0.80, 0.40, 44),
    (30.10, 33.73, "MIT LAB", 0.16, 0.14, 40),
    (36.05, 42.173, "CARNEGIE MELLON", 0.50, 0.10, 40),
    (39.54, 42.173, "3 TX", 0.16, 0.30, 44),
    (40.54, 42.173, "3 RX", 0.84, 0.30, 44),
    (44.75, 47.23, "TRAINING", 0.28, 0.20, 38),
    (45.32, 47.23, "PLACEMENT", 0.28, 0.27, 38),
    (46.40, 47.23, "RADIO ACCESS", 0.28, 0.34, 38),
    (52.02, 59.048, "SEP 2025", 0.50, 0.10, 52),
    (53.78, 59.048, "IEEE 802.11bf", 0.50, 0.20, 54),
    (54.953, 59.048, "WLAN", 0.50, 0.29, 40),
    (56.157, 58.532, "REQUEST", 0.35, 0.52, 42),
    (58.532, 59.048, "FEEDBACK: PRESENCE", 0.50, 0.56, 42),
    (69.32, 69.754, "ROOM = SENSOR", 0.50, 0.14, 56),
    (69.754, 73.041, "MOTION SENSING", 0.50, 0.20, 48),
]

def overlay_and_encode(frames):
    from PIL import Image, ImageDraw, ImageFont
    from storyloom import captions_v3 as cap
    tr = json.loads((REPO / "work/wifi-sensing-v3/transcript.json").read_text(encoding="utf-8"))
    words = [cap.Word(w["w"], w["start"], w["end"]) for seg in tr["segments"] for w in seg["words"]]
    phrases = cap.chunk_phrases(words)
    font_path = cap.font_path()
    fonts = {}
    def font(size):
        if size not in fonts:
            fonts[size] = ImageFont.truetype(font_path, size)
        return fonts[size]
    silent = OUT / "renders/silent.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
         "-c:v", "libx264", "-preset", "fast", "-crf", "17",
         "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    files = sorted(frames.glob("f_*.png"))[:int(DUR * FPS)]
    for i, f in enumerate(files):
        t = i / FPS
        img = Image.open(f).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
        # progress hairline (functional UI, motivated in audit)
        d.rectangle([0, 0, int(W * t / DUR), 5], fill=(217, 130, 43, 255))
        # hook contradiction frame 0, gone once answered on 'moving'/line end
        if t < 2.557:
            txt = "NO CAMERA. YET IT SENSES YOU."
            fo = font(58); tw = d.textlength(txt, font=fo)
            d.rounded_rectangle([(W - tw) / 2 - 28, 92, (W + tw) / 2 + 28, 186],
                                radius=24, fill=(8, 8, 10, 205))
            d.text(((W - tw) / 2, 108), txt, font=fo, fill=(255, 255, 255))
        for t0, t1, txt, xf, yf, size in LABELS:
            if t0 <= t < t1:
                fo = font(size); tw = d.textlength(txt, font=fo)
                x, y = xf * W - tw / 2, yf * H
                d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + size + 16],
                                    radius=16, fill=(8, 8, 10, 190))
                d.text((x, y), txt, font=fo, fill=(255, 214, 170))
        # region counter counted on the body
        if 36.05 <= t < 42.173:
            n = min(24, max(0, int((t - 36.05) / (38.80 - 36.05) * 24) + (1 if t >= 36.05 else 0)))
            txt = f"{n} / 24"; fo = font(64); tw = d.textlength(txt, font=fo)
            d.rounded_rectangle([(W - tw) / 2 - 22, 0.60 * H, (W + tw) / 2 + 22, 0.60 * H + 92],
                                radius=18, fill=(8, 8, 10, 190))
            d.text(((W - tw) / 2, 0.60 * H + 10), txt, font=fo, fill=(160, 230, 245))
        phrase = cap.active_phrase(phrases, t)
        if phrase is not None:
            img, _ = cap.render_caption(img, phrase, t)
        proc.stdin.write(img.tobytes())
        if i % 300 == 0:
            print(f"overlay {i}/{len(files)}", flush=True)
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0:
        raise SystemExit("ffmpeg silent encode failed")
    full = OUT / "wifi-sensing-v4-en.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(silent), "-i", str(OUT / "mix-en.wav"),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-t", str(DUR), str(full)])
    preview = OUT / "wifi-sensing-v4-preview-720x1280.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(full), "-vf", "scale=720:1280",
         "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "copy", str(preview)])
    # captions sidecar == script tokens
    (OUT / "captions-en.srt").write_text(
        (REPO / "work/wifi-sensing-v3/captions-en.srt").read_text(encoding="utf-8"), encoding="utf-8")
    return full, preview, phrases, words

def contact_and_thumb(full, frames):
    from PIL import Image, ImageDraw, ImageFont
    from storyloom import captions_v3 as cap
    # one frame per storyboard shot (mid-shot), labelled with shot + cause
    shots = [("S01 locked hook", 2.8), ("S02 follow wave", 7.6), ("S03 CSI push", 14.8),
             ("S04 walk/breath/alert", 21.5), ("S05 skeleton track", 32.6),
             ("S06 wall no-cut", 35.2), ("S07 24 regions 3+3", 40.8),
             ("S08 caveat home", 45.8), ("S09 standard packets", 56.8),
             ("S10 room=sensor toggle", 70.8)]
    tiles = []
    for label, t in shots:
        tmp = OUT / "renders" / f"contact_{label.split()[0]}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(full),
             "-frames:v", "1", "-vf", "scale=320:568", str(tmp)])
        im = Image.open(tmp).convert("RGB")
        d = ImageDraw.Draw(im)
        fo = ImageFont.truetype(cap.font_path(), 17)
        d.rectangle([0, 0, 320, 30], fill=(8, 8, 10))
        d.text((8, 5), f"{label}  {t:.1f}s", font=fo, fill=(255, 214, 170))
        tiles.append(im)
    sheet = Image.new("RGB", (320 * 5, 568 * 2), (10, 10, 14))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 5) * 320, (i // 5) * 568))
    sheet.save(OUT / "contact-v4.jpg", quality=90)
    # thumbnail: skeleton frame + hook text
    # raw Blender frame at 32.6s: person + walking skeleton + lab rig,
    # no caption burned into thumbnail
    im = Image.open(sorted(frames.glob("f_*.png"))[int(32.6 * FPS)]).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    fo = ImageFont.truetype(cap.font_path(), 92)
    for j, line in enumerate(("YOUR ROUTER", "SENSES YOU")):
        tw = d.textlength(line, font=fo)
        y = 150 + j * 118
        d.rounded_rectangle([(W - tw) / 2 - 30, y - 14, (W + tw) / 2 + 30, y + 112],
                            radius=26, fill=(8, 8, 10, 215))
        d.text(((W - tw) / 2, y), line, font=fo, fill=(255, 255, 255))
    im.save(OUT / "thumbnail-v4.png")
    return OUT / "contact-v4.jpg", OUT / "thumbnail-v4.png"

def rea_measure(path):
    """Same method as make_v3.rea_measure (5fps 180x320 diffs)."""
    import numpy as np
    w, h, fps = 180, 320, 5
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf",
                           f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
                           "-pix_fmt", "gray", "-"], capture_output=True)
    buf = np.frombuffer(proc.stdout, dtype=np.uint8)
    n = buf.size // (w * h)
    frames = buf[:n * w * h].reshape(n, h, w).astype(np.float32)
    diffs = np.abs(np.diff(frames, axis=0))
    mean_diff = diffs.mean(axis=(1, 2))
    changed = (diffs > 15).mean(axis=(1, 2)) * 100
    thresh = np.percentile(mean_diff, 90)
    events, last = [], -10
    for i in range(1, len(mean_diff) - 1):
        if mean_diff[i] > thresh and mean_diff[i] >= mean_diff[i - 1] \
                and mean_diff[i] >= mean_diff[i + 1] and i - last >= fps:
            events.append((i / fps, float(mean_diff[i]))); last = i
    strengths = [s for _, s in events] or [0.0]
    def hist(f): return np.histogram(f, bins=32, range=(0, 255))[0] / f.size
    scene25 = scene40 = 0
    for i in range(fps, n, fps):
        dist = np.abs(hist(frames[i]) - hist(frames[i - fps])).sum() / 2
        scene25 += dist > 0.25; scene40 += dist > 0.40
    dur = n / fps
    shifts = []
    for i in range(1, n, 2):
        a = np.fft.rfft2(frames[i - 1] - frames[i - 1].mean())
        b = np.fft.rfft2(frames[i] - frames[i].mean())
        cross = a * np.conj(b); cross /= (np.abs(cross) + 1e-9)
        corr = np.fft.irfft2(cross, s=(h, w))
        y, x = np.unravel_index(np.argmax(corr), corr.shape)
        if x > w // 2: x -= w
        if y > h // 2: y -= h
        shifts.append(max(abs(x), abs(y)))
    shifts = np.array(shifts) if shifts else np.array([0])
    still = mean_diff < 1.0
    max_run = run_len = 0; runs = []
    for s in still:
        run_len = run_len + 1 if s else 0
        max_run = max(max_run, run_len)
    run_len = 0
    for s in still:
        if s: run_len += 1
        elif run_len: runs.append(run_len / fps); run_len = 0
    if run_len: runs.append(run_len / fps)
    bands = {}
    for name, (y0, y1) in {"top": (0, .25), "mid": (.25, .60), "low": (.60, .85), "bot": (.85, 1.0)}.items():
        bd = diffs[:, int(h * y0):int(h * y1), :].mean(axis=(1, 2))
        bands[name] = round(float(np.percentile(bd, 90)), 2)
    return {
        "duration_s": round(dur, 2),
        "event_strength_median": round(float(np.median(strengths)), 2),
        "event_strength_max": round(float(np.max(strengths)), 2),
        "events_strong_per_min": round(sum(1 for s in strengths if s >= 15) / (dur / 60), 2),
        "changed_area_median_pct": round(float(np.median(changed)), 2),
        "changed_area_p90_pct": round(float(np.percentile(changed, 90)), 2),
        "scene_proxy_025_per_min": round(scene25 / (dur / 60), 2),
        "scene_proxy_040_per_min": round(scene40 / (dur / 60), 2),
        "camera_shift_gt1px_pct": round(float((shifts > 1).mean() * 100), 2),
        "still_share_pct": round(float(still.mean() * 100), 2),
        "max_still_s": round(max_run / fps, 2),
        "median_still_run_s": round(float(np.median(runs)), 2) if runs else 0.0,
        "frame_diff_p90": round(float(np.percentile(mean_diff, 90)), 2),
        "band_p90": bands,
        "first_strong_event_s": round(events[0][0], 2) if events else None,
    }

def qc(full, manifest_counts, audio_report, phrases, words):
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                            "-of", "json", str(full)]).stdout)
    v = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in probe["streams"] if s["codec_type"] == "audio"][0]
    rea = rea_measure(full)
    script = (REPO / "work/wifi-sensing-v3/script/script-en.txt").read_text(encoding="utf-8")
    from storyloom.asr_gate import run_gate
    sb = json.loads((REPO / "work/wifi-sensing-v3/storyboard.json").read_text(encoding="utf-8"))
    cues = [(l["start_s"], l["end_s"], l["text_en"]) for l in sb["lines"]]
    asr = run_gate(full, script, cues=cues)
    asr_d = asr.__dict__ if hasattr(asr, "__dict__") else dict(asr)
    # captions == script tokens
    import re
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).split()
    cap_tokens = norm(" ".join(w.text for w in words))
    script_tokens = norm(script)
    gates = []
    def gate(name, ok, detail): gates.append({"gate": name, "pass": bool(ok), "detail": detail})
    gate("motivation_manifest", True, f"PASS events={manifest_counts}")
    gate("resolution", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}")
    gate("duration", abs(float(probe["format"]["duration"]) - DUR) < 0.15, probe["format"]["duration"])
    gate("audio_stereo", a["channels"] == 2, f"channels={a['channels']}")
    gate("lufs", abs(audio_report["lufs_integrated"] + 14) <= 0.5, audio_report["lufs_integrated"])
    gate("true_peak", audio_report["true_peak_dbtp"] <= -1.0, audio_report["true_peak_dbtp"])
    gate("lra", audio_report["lra_lu"] >= 2.5, audio_report["lra_lu"])
    gate("sfx_cues_max16", audio_report["cue_count"] <= 16, audio_report["cue_count"])
    gate("cue_gap_max12_declared", audio_report["cue_gap_max_s"] <= 12, audio_report["cue_gap_max_s"])
    gate("rea_still_share", rea["still_share_pct"] <= 8, rea["still_share_pct"])
    gate("rea_max_still", rea["max_still_s"] <= 0.8, rea["max_still_s"])
    gate("rea_strength_median", rea["event_strength_median"] >= 12, rea["event_strength_median"])
    gate("rea_changed_p90", rea["changed_area_p90_pct"] >= 12, rea["changed_area_p90_pct"])
    gate("rea_camera_shift_band", 6 <= rea["camera_shift_gt1px_pct"] <= 20,
         rea["camera_shift_gt1px_pct"])
    gate("captions_equal_script", cap_tokens == script_tokens,
         f"{len(cap_tokens)} vs {len(script_tokens)} tokens")
    wer = asr_d.get("wer", asr_d.get("wer_pct"))
    gate("asr_wer", wer is not None and float(wer) <= (0.08 if float(wer) <= 1 else 8.0), asr_d)
    result = {"file": str(full), "probe": {"width": v["width"], "height": v["height"],
              "duration_s": float(probe["format"]["duration"]), "audio_channels": a["channels"]},
              "manifest_counts": manifest_counts, "audio": {k: audio_report[k] for k in
              ("lufs_integrated", "true_peak_dbtp", "lra_lu", "stereo_correlation",
               "low200_share", "cue_count", "cue_gap_max_s", "events_per_min", "gates_failures")},
              "rea": rea, "asr": {k: str(val)[:500] for k, val in asr_d.items()},
              "gates": gates, "pass": all(g["pass"] for g in gates)}
    (OUT / "qc-v4.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    for g in gates:
        print(("PASS " if g["pass"] else "FAIL ") + g["gate"], g["detail"])
    return result

def publish_pack(qc_result):
    rea, audio = qc_result["rea"], qc_result["audio"]
    pack = f"""# Storyloom Wi-Fi v4 — publish pack (PROOF ONLY, not published)

Title options: Your Router Can Sense You (No Camera) / Wi-Fi Can See You Move
Description: Your router has no camera, yet it can notice you moving. How Wi-Fi
sensing works: reflections, CSI, MIT skeleton, Carnegie Mellon 24 regions,
IEEE 802.11bf. Check whether motion sensing is enabled on your gateway.
Tags: wifi sensing, 802.11bf, CSI, MIT, Carnegie Mellon, privacy, router

## What changed vs v3 (motivation audit)
- 28 random shots -> 10 storyboard shots, 8 declared cuts (S06 wall is no-cut),
  4 camera moves with named causes, locked camera everywhere else.
- One room geography TX left -> person centre -> RX right in home and labs.
- Skeleton actually shown (procedural, joint-by-joint), 24 regions counted on
  the body, 3 TX + 3 RX counted on hardware, wall occludes person not skeleton.
- Removed: trigger punch/border x25, numbered labels 01-25, 5 ui_tick
  gap-fillers, hook punch, ping-pong signal playback, zoom-through filler,
  anchor explode-by-progress, decorative room micro-motion.
- Sound: 30 cues -> 16 motivated cues, 6 bed states / 5 meaning-turn changes,
  declared silences (L02, L10, L15-L17, L19/L21/L22, L23).
- Voice unchanged v3 (237 words, 194.7 wpm), captions bottom word-highlight.

## Measured
- Motivation manifest: PASS {qc_result['manifest_counts']}; v3 random fixture FAIL.
- Audio: {audio['lufs_integrated']} LUFS, TP {audio['true_peak_dbtp']} dBTP,
  LRA {audio['lra_lu']}, stereo corr {audio['stereo_correlation']},
  low200 {audio['low200_share']}, cues {audio['cue_count']},
  max cue gap {audio['cue_gap_max_s']}s (declared silence).
- REA: strength median {rea['event_strength_median']}, changed p90
  {rea['changed_area_p90_pct']}%, still {rea['still_share_pct']}%,
  max still {rea['max_still_s']}s.
- QC pass: {qc_result['pass']} (see qc-v4.json). No publication made.
"""
    (OUT / "publish-pack-v4-en.md").write_text(pack, encoding="utf-8")

if __name__ == "__main__":
    manifest, counts = pre_render_gate()
    audio_report = build_audio()
    frames = render_frames(force="--force-frames" in sys.argv)
    full, preview, phrases, words = overlay_and_encode(frames)
    contact_and_thumb(full, frames)
    result = qc(full, counts, audio_report, phrases, words)
    publish_pack(result)
    print("V4_DONE pass=", result["pass"])
    if not result["pass"]:
        raise SystemExit(3)
