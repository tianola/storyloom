"""Storyloom v5 Wi-Fi only: motivation manifest gate -> audio -> Blender
frames (v3 materials/set) -> grade/captions overlay -> QC/REA/ASR/visual
regression vs v3 -> contact/thumbnail/side-by-side/publish pack.
No publication, no rollout, masters and other shorts untouched.
"""
from __future__ import annotations
import json, math, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
OUT = REPO / "work/wifi-sensing-v5"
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

SETUPS = [
    ("V5-01", 0.0, 5.843, "locked hook, body reveal"),
    ("V5-02", 5.843, 12.669, "track along signal path to RX"),
    ("V5-03", 12.669, 15.763, "push-in to CSI naming"),
    ("V5-04", 15.763, 27.386, "locked walk/breath/alert/recap"),
    ("V5-05", 27.386, 36.051, "MIT track, skeleton, wall no-cut"),
    ("V5-06", 36.051, 42.173, "CMU locked 24 regions, pull-back 3+3"),
    ("V5-07", 42.173, 49.295, "caveat locked, lab withdraws"),
    ("V5-08", 49.295, 59.048, "standard document, request/feedback"),
    ("V5-09", 59.048, 65.466, "uses locked, privacy darken + timeline"),
    ("V5-10", 65.466, 73.041, "payoff pull-back, gateway toggle locked"),
]


def ev(id_, type_, word, cause, visible, form="", peak=False, text=None):
    e = {"id": id_, "type": type_, "word": word, "t": WORDS.get(word, 0.0),
         "cause": cause, "visible_event": visible, "form": form,
         "peak": peak}
    if text:
        e["text"] = text
    return e


def build_manifest():
    E = []
    # camera / cuts
    E += [
        ev("cam01", "camera", "camera",
           "Because the hook is a router with no camera, the camera stays locked and the world moves instead",
           "router left, body enters the TX-RX path", "locked WS"),
        ev("cam02", "camera", "Every",
           "Because the sentence lists reflection surfaces, the camera tracks along the signal path TX to RX",
           "beams hit wall, furniture, floor, people in named order", "track L->R"),
        ev("cam03", "camera", "CSI",
           "Because the measurement is named CSI, the camera pushes in to the CSI bars and stops on the word",
           "glass CSI bars rise and lock above the receiver", "push-in then locked"),
        ev("cam04", "camera", "Walk",
           "Because walk, breathing and alert must contrast in scale, one pull-back reframes then the camera locks",
           "body walks, then breathes, then alert UI lights in one frame", "pull-back once, locked"),
        ev("cut05", "cut", "But",
           "Because researchers pushing further is a change of world, a hard cut enters the MIT lab state",
           "same room, cooler lab light, MIT LAB label", "hard cut"),
        ev("cam05", "camera", "further",
           "Because the body walks in the lab, the camera tracks laterally with the walking body",
           "skeleton estimate builds and continues behind the wall", "lateral track"),
        ev("cut06", "cut", "Carnegie",
           "Because Carnegie Mellon is a different study, a hard cut changes the lab setup to 3 TX and 3 RX",
           "body centre, antenna columns left and right", "hard cut"),
        ev("cam06", "camera", "transmitters",
           "Because three transmitters and three receivers must be counted in frame, the camera pulls back to reveal both columns",
           "six antenna units light in named order", "pull-back reveal"),
        ev("cut08", "cut", "September",
           "Because the official standard is a new act, a hard cut moves to the document beside the router",
           "dark document plate, stamp, seal imprint", "hard cut"),
        ev("cam08", "camera", "standard",
           "Because the stamp falling is the milestone event, the camera pushes to the document and holds",
           "stamp falls on standard, seal appears", "push-in hold"),
        ev("cam10", "camera", "room",
           "Because the room itself becomes the sensor, one pull-back reveals all multipath routes at once",
           "all reflection paths active in the whole room", "pull-back payoff"),
        ev("cam11", "camera", "Check",
           "Because the viewer must check a real toggle, the final push ends locked on the gateway display",
           "toggle knob flips on enabled and holds", "push then locked"),
    ]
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
    locked = (5.843 + (27.386 - 16.60) + (39.315 - 36.051)
              + (49.295 - 41.0) + (67.795 - 56.157) + (73.041 - 71.30))
    return {"version": "v5", "episode": "wifi-sensing", "duration_s": DUR,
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
        {"episode": "wifi-sensing", "version": "v5", "setups": manifest["setups"],
         "locked_camera_share": manifest["locked_camera_share"],
         "geography": "TX router left, body centre, RX right, gateway foreground right; signal left-to-right; no circles/rings"},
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


def render_frames(force=False):
    frames = OUT / "renders/frames"
    frames.mkdir(parents=True, exist_ok=True)
    need = int(DUR * FPS)
    existing = sorted(frames.glob("f_*.png"))
    if len(existing) >= need and not force:
        print(f"frames cached {len(existing)}")
        return frames
    blender = REPO / "tools/blender-4.5.15-windows-x64/blender.exe"
    human = OUT / "human3d"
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
             str(HERE / "blender_scene_v5.py"), "--", "--out", str(frames),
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
    ("24/24", 39.05, 40.54, 0.50, 0.54, 66),
    ("3 TX + 3 RX", 40.90, 42.173, 0.50, 0.56, 60),
    ("802.11bf", 53.778, 55.482, 0.50, 0.62, 84),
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
    def zoom_at(t):
        z = 1.0
        for a, b, peak in ((4.407, 5.843, 1.45), (15.219, 15.763, 1.34),
                           (33.299, 34.540, 1.40), (52.020, 53.778, 1.38),
                           (69.320, 70.600, 1.45)):
            if a - 0.45 <= t <= b + 0.45:
                u = min(1.0, max(0.0, (t - (a - 0.45)) / 0.45))
                v = min(1.0, max(0.0, ((b + 0.45) - t) / 0.45))
                k = min(u, v)
                k = k * k * (3 - 2 * k)
                z = max(z, 1.0 + (peak - 1.0) * k)
        return z
    for i, f in enumerate(files):
        t = i / FPS
        img = grade(Image.open(f).convert("RGB"))
        z = zoom_at(t)
        if z > 1.001:
            cw, ch = int(W / z), int(H / z)
            x0 = int((W - cw) * 0.5)
            y0 = int((H - ch) * 0.42)
            img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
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
    full = OUT / "wifi-sensing-v5-en.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(silent), "-i",
         str(OUT / "mix-en.wav"), "-i",
         str(REPO / "work/wifi-sensing-v3/captions-en.srt"),
         "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "384k", "-ar", "48000", "-ac", "2",
         "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
         "-metadata", "title=Your Router Can Sense You",
         "-movflags", "+faststart", "-t", str(DUR), str(full)])
    preview = OUT / "wifi-sensing-v5-preview-720x1280.mp4"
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
    shots = [("V5-01 hook/body", 4.9), ("V5-02 multipath", 8.6),
             ("V5-03 CSI", 15.4), ("V5-04 breath/alert", 23.7),
             ("V5-05 skeleton/wall", 35.2), ("V5-06 24 + 3+3", 41.2),
             ("V5-07 caveat", 46.2), ("V5-08 standard", 53.2),
             ("V5-09 privacy", 64.6), ("V5-10 room/toggle", 72.2)]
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
    sheet.save(OUT / "contact-v5.jpg", quality=90)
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
    im.save(OUT / "thumbnail-v5.png")
    # side-by-side v3 vs v5 at matched times
    v3full = REPO / "work/wifi-sensing-v3/wifi-sensing-v3-en.mp4"
    pairs = []
    for t in (4.9, 15.4, 35.2, 53.2, 72.2):
        row = []
        for srcv, tag in ((v3full, "v3"), (full, "v5")):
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
    sbs.save(OUT / "side-by-side-v3-v5.jpg", quality=90)
    return OUT / "contact-v5.jpg", OUT / "thumbnail-v5.png", OUT / "side-by-side-v3-v5.jpg"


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
    (OUT / "qc-v5.json").write_text(json.dumps(result, indent=1, ensure_ascii=False),
                                    encoding="utf-8")
    for g in gates:
        print(("PASS " if g["pass"] else "FAIL ") + g["gate"], g["detail"][:220])
    return result


def publish_pack(qc_result, fixture_r, fixture_p):
    rea, vis, audio = qc_result["rea"], qc_result["visual"], qc_result["audio"]
    pack = f"""# Storyloom Wi-Fi v5 — publish pack (PROOF ONLY, not published)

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

## What changed vs v3/v4
- v4 causality (10 setups) on v3 image: same dark room/router/materials/
  lighting/grade from workflow/blender_signal, MPFB human body, straight
  multipath beams only. No pastel, no low-poly mannequin, no signal
  circles/rings, no 2D downgrade.
- Removed: 28 modulo shots, anchor/signal parity, ping-pong, explode by
  progress, trigger punch/border x25, numbered labels, 5 ui_tick
  gap-fillers, zoom-through filler, bed fractions.
- Sound: 14 motivated cues with hierarchy peaks body/skeleton/room,
  declared silences, 6 meaning-turn bed states.
- Voice unchanged v3 (237 words, {qc_result['wpm']} wpm), captions bottom.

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
- QC pass: {qc_result['pass']} (see qc-v5.json). No publication made.

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth af_heart, unchanged v3.
- 3D: Blender 4.5.15 Eevee procedural v3 set/materials; MPFB2/MakeHuman
  body (CC0 system assets, suit/boots CC0), dark suit variant.
- Music/SFX: synthesised in code (storyloom/sound_v5.py), no samples.
- Fonts: Inter (OFL). No stock/AI imagery, no logos.
"""
    (OUT / "publish-pack-v5-en.md").write_text(pack, encoding="utf-8")


if __name__ == "__main__":
    manifest, result, fixture_r, fixture_p = pre_render_gate()
    audio_report = build_audio()
    frames = render_frames(force="--force-frames" in sys.argv)
    full, preview, phrases, words = overlay_and_encode(frames)
    contact_thumb_side(full, frames)
    qc_result = qc(full, result, audio_report, words)
    publish_pack(qc_result, fixture_r, fixture_p)
    print("V5_DONE pass=", qc_result["pass"])
    if not qc_result["pass"]:
        raise SystemExit(3)
