"""Storyloom v6 Wi-Fi only (proof; other four shorts untouched).

Diff vs make_v5.py, and only this:
- setups/storyboard = the 23 audit shots from v6_core (one subject per
  shot, measured framing); camera/cut manifest events generated from
  those shots (5 hard cuts, motivated 0.45 s arrivals otherwise);
- pre-render gate additionally runs gates_v6 (storyboard, gait,
  signal model, framing probe rows when present) and asserts the v5
  cue/bed counts explicitly (14/6) so version=v6 cannot relax them;
- frames come from the free cloud (Kaggle first): --cloud-frames DIR
  assembles downloaded PNGs; local Blender render stays available but
  is NOT the default path and was not run for the v6 proof;
- overlay zoom crops removed (framing is done in 3D now); heroes moved
  to the lower third above captions so they never stack on the subject;
- contact sheet = 23 shot tiles; side-by-side v5 vs v6;
- QC = every v5 gate unchanged + v6 gates; qc-v6.json.
Voice, sound, captions, grade, labels, heroes text: unchanged from v5.
No publication, no push/merge, masters untouched.
"""
from __future__ import annotations
import json, math, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
import v6_core as core
import gates_v6
OUT = REPO / "work/wifi-sensing-v6"
FPS, W, H, DUR = 30, 1080, 1920, 73.041
WORDS = {  # exact v3 transcript anchors
    "moving": 2.140, "body": 4.407, "bounces": 6.743, "walls": 7.293,
    "furniture": 7.893, "floors": 8.543, "people": 9.068,
    "measures": 10.219, "CSI": 15.219, "Walk": 15.763, "changes": 17.213,
    "breathing": 19.409, "alerts": 23.380, "disrupted": 25.680,
    "further": 28.611, "MIT": 30.274, "skeleton": 33.299, "wall": 34.540,
    "Carnegie": 36.176, "twenty-four": 38.126, "transmitters": 39.540,
    "receivers": 40.540, "lab": 42.898, "training": 44.750,
    "placement": 45.325, "access": 46.725, "standard": 52.020,
    "amendment": 53.778, "request": 56.157, "feedback": 57.557,
    "presence": 58.532, "wellness": 59.548, "security": 60.623,
    "occupancy-aware": 61.298, "routines": 63.744, "sensor": 69.320,
    "Check": 69.754, "enabled": 71.254, "camera": 0.915,
    "Every": 5.843, "But": 27.386, "controlled": 42.498,
    "September": 49.545, "never": 66.241, "room": 68.470,
}

SETUPS = [(sh[0], sh[1], sh[2], f"{sh[3]} ({sh[4]}): {sh[7]}")
          for sh in core.SHOTS]
TRACK_SHOTS = {"V6-03", "V6-08", "V6-12"}


def ev(id_, type_, word, cause, visible, form="", peak=False, text=None):
    e = {"id": id_, "type": type_, "word": word, "t": WORDS.get(word, 0.0),
         "cause": cause, "visible_event": visible, "form": form,
         "peak": peak}
    if text:
        e["text"] = text
    return e


def build_manifest():
    E = []
    # camera / cuts: one event per audit shot; hard cuts only where
    # the audit declares a change of world (5), motivated arrival
    # dolly otherwise. Cause text is the storyboard cause verbatim.
    for sid, t0, t1, subject, kind, word, transition, cause in core.SHOTS:
        e = ev(f"cam_{sid}", "cut" if transition == "cut" else "camera",
               word, cause,
               f"{subject} framed as the single subject ({kind})",
               f"{transition} to {sid}")
        e["t"] = t0
        E.append(e)
    # visual events
    E += [
        ev("vis_moving", "visual", "moving",
           "Because the body steps at the edge of the field, the direct beam bends and brightens at the torso",
           "beam disturbance at the moving body", "beam bend"),
        ev("vis_body", "visual", "body",
           "Because the body is named as the disturber, it walks into the centre of the TX-RX path",
           "body reveal centre frame, beams scatter on it", "body entrance", peak=True),
        ev("vis_walls", "visual", "walls",
           "Because walls are named first, the wall reflection path grows and the wall surface lights",
           "beam TX-wall-RX with surface highlight", "path grow"),
        ev("vis_furniture", "visual", "furniture",
           "Because furniture is named second, the sofa reflection path grows and the sofa lights",
           "beam TX-sofa-RX with surface highlight", "path grow"),
        ev("vis_floors", "visual", "floors",
           "Because floors are named third, the floor reflection path grows and the floor lights",
           "beam TX-floor-RX with surface highlight", "path grow"),
        ev("vis_people", "visual", "people",
           "Because people are named last, the warm body reflection path completes the multipath fan",
           "beam TX-body-RX warm path", "path grow"),
        ev("vis_measures", "visual", "measures",
           "Because the receiver measures reflections, its LEDs respond as the paths arrive",
           "receiver LEDs brighten in sequence", "LED response"),
        ev("vis_walk", "visual", "Walk",
           "Because walking changes the pattern, the body crosses the room and CSI bars rearrange violently",
           "walking body plus CSI disturbance", "walk + bars"),
        ev("vis_breath", "visual", "breathing",
           "Because breathing is periodic and tiny, a CSI bar group pulses at the breathing rhythm while camera locks",
           "periodic CSI pulse, body still", "periodic pulse"),
        ev("vis_alert", "visual", "alerts",
           "Because gateways turn changes into alerts, the gateway display alert bar lights for the first time",
           "alert bar and dot on gateway screen", "UI light"),
        ev("vis_skeleton", "visual", "skeleton",
           "Because reflections became a walking skeleton, the skeleton estimate builds joint by joint with lag",
           "glowing joints and bones walking", "joint build", peak=True),
        ev("vis_wall", "visual", "wall",
           "Because it kept working through a wall, the partition occludes the body while the skeleton continues",
           "wall panel front, skeleton readout continues, beams attenuate", "occlusion no-cut"),
        ev("vis_24", "visual", "twenty-four",
           "Because twenty-four body regions were mapped, twenty-four markers light one by one on the body",
           "region markers counted on torso and limbs", "count-up"),
        ev("vis_33", "visual", "receivers",
           "Because three transmitters and three receivers replaced the camera, six antenna tips light in order",
           "3 TX left and 3 RX right counted", "antenna count"),
        ev("vis_lab", "visual", "lab",
           "Because that was a controlled lab not a living room, lab columns withdraw inside the same frame",
           "antenna columns sink away, home room remains", "withdraw"),
        ev("vis_training", "visual", "training",
           "Because models need training, the first condition plate lights beside the router when named",
           "condition plate one lights", "plate light"),
        ev("vis_placement", "visual", "placement",
           "Because placement is the second requirement, the second condition plate lights when named",
           "condition plate two lights", "plate light"),
        ev("vis_access", "visual", "access",
           "Because radio access is the third requirement, the third condition plate lights when named",
           "condition plate three lights", "plate light"),
        ev("vis_standard", "visual", "standard",
           "Because sensing became an official standard, the stamp falls and leaves a seal on the document",
           "stamp fall and seal imprint", "stamp", peak=True),
        ev("vis_request", "visual", "request",
           "Because devices request sensing measurements, a packet travels from TX to RX",
           "packet ball with beam trail left to right", "packet travel"),
        ev("vis_feedback", "visual", "feedback",
           "Because feedback is exchanged back, the packet direction reverses from RX to TX",
           "packet ball returns right to left", "packet return"),
        ev("vis_security", "visual", "security",
           "Because security is a named use, a beam disturbs at the door and the alert lights",
           "door beam plus alert bar", "door disturbance"),
        ev("vis_occupancy", "visual", "occupancy-aware",
           "Because occupancy-aware homes respond to presence, the practical lamp brightens",
           "lamp light rises in the room", "lamp response"),
        ev("vis_routines", "visual", "routines",
           "Because routines become data, a timeline writes itself tick by tick on the back wall as light darkens",
           "timeline ticks accumulate", "timeline write"),
        ev("vis_sensor", "visual", "sensor",
           "Because the room itself becomes the sensor, every multipath route activates together",
           "all reflection paths on in whole room", "all paths", peak=True),
        ev("vis_toggle", "visual", "enabled",
           "Because motion sensing may be enabled on the gateway, the toggle knob flips and glows",
           "toggle state change on gateway display", "toggle flip"),
    ]
    # labels / heroes (information only)
    E += [
        ev("lab_mit", "label", "MIT",
           "Because the lab name is not visible in the room, a dark chip adds MIT LAB information only",
           "MIT lab state", "dark chip", text="MIT LAB"),
        ev("lab_cmu", "label", "Carnegie",
           "Because the university name is not visible in the room, a dark chip adds CARNEGIE MELLON only",
           "CMU lab state", "dark chip", text="CARNEGIE MELLON"),
        ev("lab_sep", "label", "September",
           "Because the date is not visible on the document, a dark chip adds SEP 2025 only",
           "standard document", "dark chip", text="SEP 2025"),
        ev("hero_24", "hero", "twenty-four",
           "Because the count completes at twenty-four, a single 24/24 hold confirms the finished count",
           "24 markers lit on body", "hero hold", text="24/24"),
        ev("hero_33", "hero", "receivers",
           "Because three plus three is an equation the voice does not state, 3 TX + 3 RX adds information",
           "six antenna tips lit", "hero hold", text="3 TX + 3 RX"),
        ev("hero_bf", "hero", "amendment",
           "Because the standard number is never spoken, 802.11bf is the one hero that adds information",
           "sealed document", "hero hold", text="802.11bf"),
    ]
    # sound cues (14) + music states (6)
    from storyloom.sound_v5 import CUES, BED_SCHEDULE, DECLARED_SILENCES
    cue_causes = {
        "C1": ("field tone breaks as the moving body disturbs the beam",
               "beam bends at torso"),
        "C2": ("deep field thump as the body enters the path, peak one",
               "body reveal centre frame"),
        "C3": ("one tick per named surface reflection, timbre by surface",
               "four reflection paths hit surfaces"),
        "C4": ("grid rise stops when CSI bars lock on the naming",
               "CSI bars rise and lock"),
        "C5": ("four footsteps, one per visible step across the room",
               "body walks through the room"),
        "C6": ("soft periodic breath at the visible CSI pulse rhythm",
               "CSI group pulses, body still"),
        "C7": ("single alert chime when the gateway alert UI lights",
               "alert bar on gateway screen"),
        "C8": ("joint ticks only for joints appearing, peak two",
               "skeleton builds joint by joint"),
        "C9": ("wall thud and muffled hum as signal passes through material",
               "wall occludes body, skeleton continues"),
        "C10": ("twenty-four count ticks stopping exactly at twenty-four",
                "24 region markers light"),
        "C11": ("six node pops, three left TX and three right RX",
                "six antenna tips light"),
        "C12": ("document stamp on standard, nothing on amendment",
                "stamp falls, seal appears"),
        "C13": ("low warm hit opening to full stereo width, peak three",
                "all paths activate, room is sensor"),
        "C14": ("toggle click as the gateway toggle flips state",
                "toggle knob flips and glows"),
    }
    for cid, kind, word, t, target, pan, peak in CUES:
        cause, visible = cue_causes[cid]
        e = ev(cid, "sfx", word,
               f"Because {cause}, this sound form follows the visible event",
               visible, kind)  # peak hierarchy is in sound-plan
        e["t"] = t
        e["target_st_lufs"] = target
        E.append(e)
    music = [
        ("M1", "camera", 0.0, "hook tension because a router without a camera sensing you is a contradiction"),
        ("M2", "Every", 5.843, "mechanism rhythm because the explanation moves from question to reflection geometry"),
        ("M3", "But", 27.386, "rise because researchers pushing further raises the stakes toward MIT and CMU"),
        ("M4", "controlled", 42.173, "caveat drop because the narration lowers expectations to a controlled lab"),
        ("M5", "standard", 52.020, "standard rise because sensing became official, darkening inside the state at routines"),
        ("M6", "never", 66.241, "payoff resolve because the camera was never the only way to watch a room"),
    ]
    for mid, word, t, cause in music:
        e = ev(mid, "music", word, f"Music changes because {cause}",
               "bed state audible under voice", "bed state")
        e["t"] = t
        E.append(e)
    locked = 0.0
    for sid, t0, t1, _s, _k, _w, transition, _c in core.SHOTS:
        if sid in TRACK_SHOTS:
            continue
        locked += (t1 - t0) - (0.0 if transition == "cut" else 0.45)
    return {"version": "v6", "episode": "wifi-sensing", "duration_s": DUR,
            "setups": [{"id": a, "start_s": b, "end_s": c, "cause": d}
                       for a, b, c, d in SETUPS],
            "locked_camera_share": round(locked / DUR, 3),
            "declared_silences": DECLARED_SILENCES, "events": E}


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        print(r.stdout[-4000:])
        print(r.stderr[-4000:])
        raise SystemExit(f"command failed {r.returncode}: {cmd[0]}")
    return r


def pre_render_gate():
    from storyloom.motivation_v5 import (validate_manifest, fixture_random,
                                         fixture_pastel, validate_measurements)
    manifest = build_manifest()
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / "motivation-manifest.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "storyboard.json").write_text(json.dumps(
        {"episode": "wifi-sensing", "version": "v6", "setups": manifest["setups"],
         "shots": [{"id": sh[0], "start_s": sh[1], "end_s": sh[2],
                    "subject": sh[3], "kind": sh[4], "word": sh[5],
                    "transition": sh[6], "cause": sh[7],
                    "frames": list(core.frame_range(sh))}
                   for sh in core.SHOTS],
         "locked_camera_share": manifest["locked_camera_share"],
         "geography": "TX router left, body centre, RX right, gateway foreground right; signal left-to-right; no circles/rings",
         "signal_exaggerations": {
             "fresnel_radius_scale": 1.5, "packet_speed_m_s": 2.5,
             "packet_burst_hz": 2.5, "csi_phase_scale": 40}},
        indent=1, ensure_ascii=False), encoding="utf-8")
    from storyloom.sound_v5 import CUES, BED_SCHEDULE, DECLARED_SILENCES
    (HERE / "sound-plan.json").write_text(json.dumps(
        {"cues": [{"id": c[0], "kind": c[1], "word": c[2], "t": c[3],
                   "target_st_lufs": c[4], "pan": c[5], "peak": c[6]}
                  for c in CUES],
         "bed_schedule": BED_SCHEDULE, "declared_silences": DECLARED_SILENCES},
        indent=1, ensure_ascii=False), encoding="utf-8")
    result = validate_manifest(manifest)
    print("manifest", result)
    if not result["passed"]:
        raise SystemExit("PRE-RENDER GATE FAIL: motivation manifest rejected")
    # v5 cue/bed counts asserted explicitly: version=v6 must not relax
    cues = [e for e in manifest["events"] if e["type"] == "sfx"]
    bed = [e for e in manifest["events"] if e["type"] == "music"]
    if len(cues) != 14 or len(bed) != 6:
        raise SystemExit(f"PRE-RENDER GATE FAIL: cues {len(cues)}/14 bed {len(bed)}/6")
    framing_rows = None
    probe_path = HERE / "framing-probe.json"
    if probe_path.exists():
        framing_rows = json.loads(probe_path.read_text("utf-8"))
    v6 = gates_v6.validate_all(framing_rows=framing_rows)
    print("gates_v6", v6)
    if not v6["passed"]:
        raise SystemExit("PRE-RENDER GATE FAIL: v6 gates rejected")
    bad_r = validate_manifest(fixture_random())
    print(f"fixture R random: {'FAIL as required' if not bad_r['passed'] else 'UNEXPECTED PASS'} "
          f"({len(bad_r['failures'])} failures) {bad_r['failures'][:6]}")
    bad_p = validate_measurements(fixture_pastel())
    print(f"fixture P pastel: {'FAIL as required' if bad_p else 'UNEXPECTED PASS'} {bad_p}")
    if bad_r["passed"] or not bad_p:
        raise SystemExit("gate does not reject v3/v4 fixtures")
    return manifest, result, bad_r, bad_p


def build_audio():
    from storyloom import sound_v3 as v3
    from storyloom.sound_v5 import mix_v5
    voice, sr = v3.read_wav(REPO / "work/wifi-sensing-v3/voice-en.wav")
    if sr != v3.SR:
        voice = v3.resample_to(voice, sr, v3.SR)
    n = int(DUR * v3.SR)
    if len(voice) < n:
        import numpy as np
        voice = np.pad(voice, ((0, n - len(voice)),) + ((0, 0),) * (voice.ndim - 1))
    voice = voice[:n]
    mix, report = mix_v5(voice)
    OUT.mkdir(parents=True, exist_ok=True)
    v3.write_wav(OUT / "mix-en.wav", mix)
    (OUT / "mix-report.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print("audio", {k: report[k] for k in
                    ("lufs_integrated", "true_peak_dbtp", "lra_lu",
                     "stereo_correlation", "side_mid_pct", "low200_share",
                     "cue_count", "gates_failures")})
    return report


def render_frames(force=False, cloud_frames=None):
    if cloud_frames:
        frames = Path(cloud_frames)
        need = int(DUR * FPS)
        existing = sorted(frames.glob("f_*.png"))
        print(f"cloud frames {len(existing)}/{need} in {frames}")
        if len(existing) < need:
            raise SystemExit("cloud frame count short; render missing shots "
                             "on Kaggle (see cloud/kaggle_run_v6.py)")
        return frames
    frames = OUT / "renders/frames"
    frames.mkdir(parents=True, exist_ok=True)
    need = int(DUR * FPS)
    existing = sorted(frames.glob("f_*.png"))
    if len(existing) >= need and not force:
        print(f"frames cached {len(existing)}")
        return frames
    blender = REPO / "tools/blender-4.5.15-windows-x64/blender.exe"
    human = REPO / "work/wifi-sensing-v5/human3d"
    if not (human / "student.blend").exists():
        run([str(blender), "-b", "--factory-startup", "-P",
             str(REPO / "tools/blender/human3d_mpfb.py"), "--",
             "--assets", str(REPO / "assets/makehuman"), "--out", str(human),
             "--who", "student", "--variants", "1"])
    chunks = [(1 + i * need // 4, (i + 1) * need // 4) for i in range(4)]
    procs = []
    for a, b in chunks:
        procs.append(subprocess.Popen(
            [str(blender), "-b", "--factory-startup", "-noaudio", "--python",
             str(HERE / "blender_scene_v6.py"), "--", "--out", str(frames),
             "--human-dir", str(human), "--range", f"{a}:{b}",
             "--width", str(W), "--height", str(H), "--samples", "16"],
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


LABELS = [  # text, t0, t1, x_frac, y_frac, size — information only
    ("MIT LAB", 30.274, 36.051, 0.16, 0.105, 42),
    ("CARNEGIE MELLON", 36.176, 42.173, 0.50, 0.085, 42),
    ("SEP 2025", 49.545, 53.778, 0.50, 0.095, 52),
]
HEROES = [
    ("24/24", 39.05, 40.54, 0.50, 0.66, 66),
    ("3 TX + 3 RX", 40.90, 42.173, 0.50, 0.66, 60),
    ("802.11bf", 53.778, 55.482, 0.50, 0.66, 84),
]


def grade(img):
    """v3 grade verbatim (make_v3 SceneV3._grade)."""
    from PIL import ImageEnhance, ImageFilter
    img = ImageEnhance.Brightness(img).enhance(1.09)
    img = ImageEnhance.Color(img).enhance(0.36)
    img = ImageEnhance.Contrast(img).enhance(1.26)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=300, threshold=1))
    return img.point(lambda v: min(255, int(v * 0.85 + 40)))


def overlay_and_encode(frames):
    from PIL import Image, ImageDraw, ImageFont
    from storyloom import captions_v3 as cap
    from storyloom.finish import Finisher
    fin = Finisher({"vignette_strength": 0.14, "grain_divisor": 22,
                    "grade_saturation": 1.0, "grade_contrast": 1.02})
    tr = json.loads((REPO / "work/wifi-sensing-v3/transcript.json").read_text("utf-8"))
    words = [cap.Word(w["w"], w["start"], w["end"])
             for seg in tr["segments"] for w in seg["words"]]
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
         "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    files = sorted(frames.glob("f_*.png"))[:int(DUR * FPS)]
    for i, f in enumerate(files):
        t = i / FPS
        img = grade(Image.open(f).convert("RGB"))  # no zoom crop: 3D framing
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(20):  # top scrim, v3
            d.rectangle([0, int(H * 0.010 * k), W, int(H * 0.010 * (k + 1))],
                        fill=(4, 4, 5, int(165 * (1 - k / 20))))
        if t < 1.45:  # hook question only until 'camera' is answered
            txt = "WHO IS WATCHING?"
            fo = font(84)
            tw = d.textlength(txt, font=fo)
            a = int(255 * min(1.0, t / 0.35) * (1 - max(0.0, (t - 1.05) / 0.4)))
            if a > 0:
                d.rounded_rectangle([(W - tw) / 2 - 30, 100, (W + tw) / 2 + 30, 222],
                                    radius=18, fill=(8, 8, 9, int(a * 0.82)),
                                    outline=(217, 130, 43, a), width=4)
                d.text(((W - tw) / 2, 118), txt, font=fo, fill=(242, 239, 233, a))
        for t0, t1, txt, xf, yf, size in [(a, b, c, d_, e, f_) for c, a, b, d_, e, f_ in LABELS]:
            if t0 <= t < t1:
                fo = font(size)
                tw = d.textlength(txt, font=fo)
                x, y = xf * W - tw / 2, yf * H
                d.rounded_rectangle([x - 20, y - 10, x + tw + 20, y + size + 18],
                                    radius=14, fill=(10, 9, 8, 225),
                                    outline=(217, 130, 43, 255), width=3)
                d.text((x, y), txt, font=fo, fill=(242, 239, 233))
        for txt, t0, t1, xf, yf, size in HEROES:
            if t0 <= t < t1:
                fo = font(size)
                tw = d.textlength(txt, font=fo)
                x, y = xf * W - tw / 2, yf * H
                d.rounded_rectangle([x - 34, y - 20, x + tw + 34, y + size + 26],
                                    radius=18, fill=(10, 9, 8, 228),
                                    outline=(217, 130, 43, 255), width=4)
                d.text((x, y), txt, font=fo, fill=(217, 130, 43))
        phrase = cap.active_phrase(phrases, t)
        if phrase is not None:
            img, _ = cap.render_caption(img, phrase, t)
            d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, H - 4, int(W * min(1.0, t / DUR)), H],
                    fill=(217, 130, 43, 170))
        img = fin.finish(img, t, fps=FPS)
        proc.stdin.write(img.tobytes())
        if i % 300 == 0:
            print(f"overlay {i}/{len(files)}", flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise SystemExit("ffmpeg silent encode failed")
    full = OUT / "wifi-sensing-v6-en.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(silent), "-i",
         str(OUT / "mix-en.wav"), "-i",
         str(REPO / "work/wifi-sensing-v3/captions-en.srt"),
         "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "384k", "-ar", "48000", "-ac", "2",
         "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
         "-metadata", "title=Your Router Can Sense You",
         "-movflags", "+faststart", "-t", str(DUR), str(full)])
    preview = OUT / "wifi-sensing-v6-preview-720x1280.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(full), "-vf", "scale=720:1280",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-c:a", "copy", str(preview)])
    (OUT / "captions-en.srt").write_text(
        (REPO / "work/wifi-sensing-v3/captions-en.srt").read_text("utf-8"),
        encoding="utf-8")
    return full, preview, phrases, words


def contact_thumb_side(full, frames):
    from PIL import Image, ImageDraw, ImageFont
    from storyloom import captions_v3 as cap
    shots = [(f"{sh[0]} {sh[3]}", min(sh[2] - 0.3, sh[1] + 0.8))
             for sh in core.SHOTS]
    tiles = []
    for label, t in shots:
        tmp = OUT / "renders" / f"contact_{label.split()[0]}.png"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(full),
             "-frames:v", "1", "-vf", "scale=240:427", str(tmp)])
        im = Image.open(tmp).convert("RGB")
        d = ImageDraw.Draw(im)
        fo = ImageFont.truetype(cap.font_path(), 17)
        d.rectangle([0, 0, 240, 30], fill=(8, 8, 10))
        d.text((8, 5), f"{label}  {t:.1f}s", font=fo, fill=(255, 214, 170))
        tiles.append(im)
    sheet = Image.new("RGB", (240 * 6, 427 * 4), (10, 10, 14))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 6) * 240, (i // 6) * 427))
    sheet.save(OUT / "contact-v6.jpg", quality=90)
    # thumbnail: skeleton/wall frame, no caption burned in
    src = sorted(frames.glob("f_*.png"))[int(35.0 * FPS)]
    im = grade(Image.open(src).convert("RGB"))
    d = ImageDraw.Draw(im, "RGBA")
    fo = ImageFont.truetype(cap.font_path(), 96)
    for j, line in enumerate(("NO CAMERA", "IT SENSES YOU")):
        tw = d.textlength(line, font=fo)
        y = 140 + j * 122
        d.rounded_rectangle([(W - tw) / 2 - 30, y - 14, (W + tw) / 2 + 30, y + 116],
                            radius=22, fill=(8, 8, 10, 218),
                            outline=(217, 130, 43, 255), width=4)
        d.text(((W - tw) / 2, y), line, font=fo, fill=(255, 255, 255))
    im.save(OUT / "thumbnail-v6.png")
    # side-by-side v5 vs v6 at matched times
    v3full = REPO / "work/wifi-sensing-v5/wifi-sensing-v5-en.mp4"
    pairs = []
    for t in (4.9, 15.4, 35.2, 53.2, 72.2):
        row = []
        for srcv, tag in ((v3full, "v5"), (full, "v6")):
            tmp = OUT / "renders" / f"sbs_{tag}_{t}.png"
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(srcv),
                 "-frames:v", "1", "-vf", "scale=270:480", str(tmp)])
            im = Image.open(tmp).convert("RGB")
            d = ImageDraw.Draw(im)
            fo = ImageFont.truetype(cap.font_path(), 18)
            d.rectangle([0, 0, 270, 28], fill=(8, 8, 10))
            d.text((8, 4), f"{tag} {t:.1f}s", font=fo, fill=(255, 214, 170))
            row.append(im)
        pairs.append(row)
    sbs = Image.new("RGB", (270 * 2, 480 * len(pairs)), (10, 10, 14))
    for i, (a, b) in enumerate(pairs):
        sbs.paste(a, (0, i * 480))
        sbs.paste(b, (270, i * 480))
    sbs.save(OUT / "side-by-side-v5-v6.jpg", quality=90)
    return OUT / "contact-v6.jpg", OUT / "thumbnail-v6.png", OUT / "side-by-side-v5-v6.jpg"


def rea_measure(path):
    """Same method as make_v4.rea_measure (5fps 180x320 diffs)."""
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
            events.append((i / fps, float(mean_diff[i])))
            last = i
    strengths = [s for _, s in events] or [0.0]
    still = mean_diff < 1.0
    max_run = run_len = 0
    for s in still:
        run_len = run_len + 1 if s else 0
        max_run = max(max_run, run_len)
    dur = n / fps
    return {
        "duration_s": round(dur, 2),
        "event_strength_median": round(float(np.median(strengths)), 2),
        "changed_area_p90_pct": round(float(np.percentile(changed, 90)), 2),
        "changed_area_median_pct": round(float(np.median(changed)), 2),
        "still_share_pct": round(float(still.mean() * 100), 2),
        "max_still_s": round(max_run / fps, 2),
        "frame_diff_p90": round(float(np.percentile(mean_diff, 90)), 2),
        "first_strong_event_s": round(events[0][0], 2) if events else None,
    }


def visual_regression(path):
    """Spec section 6: 1fps, exclude caption bottom 18% + label top 8%."""
    import numpy as np
    w, h = 270, 480
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf",
                           f"fps=1,scale={w}:{h}", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-"], capture_output=True)
    buf = np.frombuffer(proc.stdout, dtype=np.uint8)
    n = buf.size // (w * h * 3)
    frames = buf[:n * w * h * 3].reshape(n, h, w, 3).astype(np.float32) / 255.0
    frames = frames[:, int(h * 0.08):int(h * 0.82)]
    lum = frames @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    mx = frames.max(axis=3)
    mn = frames.min(axis=3)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    pastel = (mx > 0.65) & (sat < 0.35)
    # laplacian variance per frame (detail/texture)
    gray = lum * 255.0
    lap = -4 * gray[:, 1:-1, 1:-1] + gray[:, :-2, 1:-1] + gray[:, 2:, 1:-1] \
        + gray[:, 1:-1, :-2] + gray[:, 1:-1, 2:]
    return {
        "mean_lum_median": round(float(np.median(lum.mean(axis=(1, 2)))), 3),
        "median_lum_median": round(float(np.median(np.median(lum, axis=(1, 2)))), 3),
        "dark_pct_median": round(float(np.median((lum < 0.15).mean(axis=(1, 2)) * 100)), 1),
        "bright_pct_median": round(float(np.median((lum > 0.60).mean(axis=(1, 2)) * 100)), 2),
        "pastel_pct_median": round(float(np.median(pastel.mean(axis=(1, 2)) * 100)), 2),
        "mean_sat_median": round(float(np.median(sat.mean(axis=(1, 2)))), 3),
        "p1_lum": round(float(np.percentile(lum, 1)), 3),
        "laplacian_var_median": round(float(np.median(lap.var(axis=(1, 2)))), 1),
        "setup_mean_lum_max": round(float(lum.mean(axis=(1, 2)).max()), 3),
    }


def qc(full, manifest_result, audio_report, words):
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_format",
                            "-show_streams", "-of", "json", str(full)]).stdout)
    v = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in probe["streams"] if s["codec_type"] == "audio"][0]
    rea = rea_measure(full)
    vis = visual_regression(full)
    vis_v3 = visual_regression(REPO / "work/wifi-sensing-v3/wifi-sensing-v3-en.mp4")
    script = (REPO / "work/wifi-sensing-v3/script/script-en.txt").read_text("utf-8")
    from storyloom.asr_gate import run_gate
    sb = json.loads((REPO / "work/wifi-sensing-v3/storyboard.json").read_text("utf-8"))
    cues = [(l["start_s"], l["end_s"], l["text_en"]) for l in sb["lines"]]
    asr = run_gate(full, script, cues=cues)
    asr_d = asr.__dict__ if hasattr(asr, "__dict__") else dict(asr)
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).split()
    cap_tokens = norm(" ".join(w.text for w in words))
    script_tokens = norm(script)
    gates = []
    def gate(name, ok, detail):
        gates.append({"gate": name, "pass": bool(ok), "detail": str(detail)[:600]})
    gate("motivation_manifest", manifest_result["passed"], manifest_result["counts"])
    gate("resolution", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}")
    gate("duration", abs(float(probe["format"]["duration"]) - DUR) < 0.15,
         probe["format"]["duration"])
    gate("audio_stereo", a["channels"] == 2, a["channels"])
    gate("lufs", -14.3 <= audio_report["lufs_integrated"] <= -13.7,
         audio_report["lufs_integrated"])
    gate("true_peak", audio_report["true_peak_dbtp"] <= -1.0,
         audio_report["true_peak_dbtp"])
    gate("lra_hard", 2.8 <= audio_report["lra_lu"] <= 5.0, audio_report["lra_lu"])
    gate("stereo_corr", 0.70 <= audio_report["stereo_correlation"] <= 0.97,
         audio_report["stereo_correlation"])
    gate("side_mid", audio_report["side_mid_pct"] >= 5, audio_report["side_mid_pct"])
    gate("sound_gates", not audio_report["gates_failures"],
         audio_report["gates_failures"])
    gate("rea_strength", rea["event_strength_median"] >= 16,
         rea["event_strength_median"])
    gate("rea_changed_p90", rea["changed_area_p90_pct"] >= 16,
         rea["changed_area_p90_pct"])
    gate("rea_still_share", 3 <= rea["still_share_pct"] <= 15, rea["still_share_pct"])
    gate("rea_max_still", rea["max_still_s"] <= 1.2, rea["max_still_s"])
    gate("vis_mean_lum", 0.14 <= vis["mean_lum_median"] <= 0.24, vis["mean_lum_median"])
    gate("vis_median_lum", vis["median_lum_median"] <= 0.20, vis["median_lum_median"])
    gate("vis_dark", vis["dark_pct_median"] >= 40, vis["dark_pct_median"])
    gate("vis_bright", vis["bright_pct_median"] <= 4, vis["bright_pct_median"])
    gate("vis_pastel", vis["pastel_pct_median"] <= 3, vis["pastel_pct_median"])
    gate("vis_sat", vis["mean_sat_median"] <= 0.16, vis["mean_sat_median"])
    gate("vis_detail_vs_v3",
         vis["laplacian_var_median"] >= 0.8 * vis_v3["laplacian_var_median"],
         f"{vis['laplacian_var_median']} vs v3 {vis_v3['laplacian_var_median']}")
    gate("captions_equal_script", cap_tokens == script_tokens,
         f"{len(cap_tokens)} vs {len(script_tokens)} tokens")
    wer = asr_d.get("wer", asr_d.get("wer_pct"))
    gate("asr_wer_le4pct", wer is not None and float(wer) <= (0.04 if float(wer) <= 1 else 4.0),
         asr_d)
    wpm = len(script_tokens) / (DUR / 60)
    gate("narration_wpm", 185 <= wpm <= 200, round(wpm, 1))
    framing_rows = None
    if (HERE / "framing-probe.json").exists():
        framing_rows = json.loads((HERE / "framing-probe.json").read_text("utf-8"))
    signal_rows = None
    if (OUT / "signal-measurements.json").exists():
        signal_rows = json.loads((OUT / "signal-measurements.json").read_text("utf-8"))
    v6 = gates_v6.validate_all(framing_rows=framing_rows,
                               signal_rows=signal_rows)
    gate("v6_gates", v6["passed"], v6["failures"])
    gate("v6_signal_measured", signal_rows is not None,
         "signal-measurements.json from rendered frames (object-index masks)")
    result = {"file": str(full),
              "probe": {"width": v["width"], "height": v["height"],
                        "duration_s": float(probe["format"]["duration"]),
                        "audio_channels": a["channels"]},
              "manifest_counts": manifest_result["counts"],
              "audio": {k: audio_report[k] for k in
                        ("lufs_integrated", "true_peak_dbtp", "lra_lu",
                         "stereo_correlation", "side_mid_pct", "lr_balance_db",
                         "mono_fold_loss_lu", "low200_share", "cue_count",
                         "st_p95_p5_lu", "below_minus40_pct", "gates_failures")},
              "cue_measurements": audio_report["cue_measurements"],
              "bed_states": audio_report["bed_states"],
              "rea": rea, "visual": vis, "visual_v3_reference": vis_v3,
              "asr": {k: str(val)[:800] for k, val in asr_d.items()},
              "wpm": round(wpm, 1), "gates": gates,
              "pass": all(g["pass"] for g in gates)}
    (OUT / "qc-v6.json").write_text(json.dumps(result, indent=1, ensure_ascii=False),
                                    encoding="utf-8")
    for g in gates:
        print(("PASS " if g["pass"] else "FAIL ") + g["gate"], g["detail"][:220])
    return result


def publish_pack(qc_result, fixture_r, fixture_p):
    rea, vis, audio = qc_result["rea"], qc_result["visual"], qc_result["audio"]
    pack = f"""# Storyloom Wi-Fi v6 — publish pack (PROOF ONLY, not published)

Title: Your Router Can Sense You
Thumbnail text: NO CAMERA / IT SENSES YOU
Description: Your router has no camera, yet it can notice you moving. How Wi-Fi
sensing works: reflections, CSI, MIT skeleton through a wall, Carnegie Mellon
24 regions, IEEE 802.11bf. Check whether motion sensing is enabled on your gateway.
Tags: wifi sensing, 802.11bf, CSI, MIT, Carnegie Mellon, privacy, router

Sources:
- https://ieeexplore.ieee.org/document/11184214
- https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls
- https://arxiv.org/html/2301.00250
- https://www.rogers.com/support/home-security/how-to-use-wifi-based-motion-sensing
- https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935107

Claim notes: lab systems, not home routers filming you; motion sensing is
opt-in on home gateways. Skeleton/24-region results are controlled-lab
research (MIT RF-Pose, CMU DensePose From WiFi).

## What changed vs v5 (only animation/framing/signal)
- 23 audit shots, one subject per shot, measured framing (cy 42-54%,
  scale ratio >= 1.5x); 5 hard cuts, motivated arrivals otherwise.
- Character at true 1.78 m (v5 rig scale made a 2.23 m giant), IK foot
  planting (measured stance slide 1.4 mm), pelvis bob/sway/yaw,
  counter-swing arms, breathing coupled to CSI.
- Signal: volumetric Fresnel field + travelling wave packets +
  attenuated ray tubes, one named path at a time; CSI bars computed
  from the same ray set. No circles/rings/lines.
- Voice/sound/captions/grade unchanged from v5 ({qc_result['wpm']} wpm).

## Measured
- Motivation manifest: PASS {qc_result['manifest_counts']};
  fixture R random FAIL ({len(fixture_r['failures'])} failures);
  fixture P pastel FAIL ({fixture_p}).
- Audio: {audio['lufs_integrated']} LUFS, TP {audio['true_peak_dbtp']} dBTP,
  LRA {audio['lra_lu']}, stereo corr {audio['stereo_correlation']},
  side/mid {audio['side_mid_pct']}%, low200 {audio['low200_share']},
  cues {audio['cue_count']}.
- REA: strength median {rea['event_strength_median']}, changed p90
  {rea['changed_area_p90_pct']}%, still {rea['still_share_pct']}%,
  max still {rea['max_still_s']}s.
- Visual vs v3: mean lum {vis['mean_lum_median']} (v3
  {qc_result['visual_v3_reference']['mean_lum_median']}), dark
  {vis['dark_pct_median']}%, pastel {vis['pastel_pct_median']}%, detail
  {vis['laplacian_var_median']} vs v3
  {qc_result['visual_v3_reference']['laplacian_var_median']}.
- ASR: {qc_result['asr']}
- QC pass: {qc_result['pass']} (see qc-v6.json). No publication made.

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth af_heart, unchanged v3.
- 3D: Blender 4.5.15 Eevee procedural v3 set/materials; MPFB2/MakeHuman
  body (CC0 system assets, suit/boots CC0), dark suit variant.
  Walk: procedural FK clip in repo (tools/blender/human3d_mpfb.py) +
  procedural Rigify IK foot planting (v6_core.foot_target). No Mixamo,
  no AMASS/SMPL, no mocap redistribution.
- Music/SFX: synthesised in code (storyloom/sound_v5.py), no samples.
- Fonts: Inter (OFL). No stock/AI imagery, no logos.
"""
    (OUT / "publish-pack-v6-en.md").write_text(pack, encoding="utf-8")


if __name__ == "__main__":
    manifest, result, fixture_r, fixture_p = pre_render_gate()
    if "--pre-render-only" in sys.argv:
        print("V6_PRE_RENDER_ONLY pass=True")
        raise SystemExit(0)
    audio_report = build_audio()
    cloud = None
    if "--cloud-frames" in sys.argv:
        cloud = sys.argv[sys.argv.index("--cloud-frames") + 1]
    frames = render_frames(force="--force-frames" in sys.argv,
                           cloud_frames=cloud)
    full, preview, phrases, words = overlay_and_encode(frames)
    contact_thumb_side(full, frames)
    qc_result = qc(full, result, audio_report, words)
    publish_pack(qc_result, fixture_r, fixture_p)
    print("V6_DONE pass=", qc_result["pass"])
    if not qc_result["pass"]:
        raise SystemExit(3)
