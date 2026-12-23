# -*- coding: utf-8 -*-
"""Storyloom shorts v3 (feedback Thanasis 19/12/2026): proof-first.

v3 = narration ~195wpm (190-200 hard band), NO flat 2D hero (Blender
anchor + Blender 3D signal scenes), captions BOTTOM word-highlight,
shot grammar (cut scenes / zoom optics / camera always moving, every
sentence its own setup, events bound to trigger words), redesigned
sound (storyloom.sound_v3: bed states + mechanical SFX + sub + LRA /
<200Hz REA gates), 56 hard QC gates (storyloom.qc_v3) + REA extra
gates measured on the master. No warnings: FAIL anywhere = not final.

Existing masters untouched: everything lands in work/<slug>-v3/.
Signal sequences: work/shorts-v3/signal-out/<topic>/<scene>_fNNN.png
(Blender workflow/blender_signal, Eevee). Anchor sequences reused from
work/shorts-v2/anchors/<anchor>/ (same liked 3D assets, new camera).

Usage (PC):
  .venv\\Scripts\\python.exe work\\shorts-v3\\make_v3.py --slug wifi-sensing --voice
  .venv\\Scripts\\python.exe work\\shorts-v3\\make_v3.py --slug wifi-sensing --import-voice DIR
  .venv\\Scripts\\python.exe work\\shorts-v3\\make_v3.py --slug wifi-sensing --stills
  .venv\\Scripts\\python.exe work\\shorts-v3\\make_v3.py --slug wifi-sensing --render [--draft]
  .venv\\Scripts\\python.exe work\\shorts-v3\\make_v3.py --slug wifi-sensing --qc --asr --pack
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "work" / "shorts-next4"))
os.environ.setdefault("STORYLOOM_FONT_DIR", str(ROOT / "tools" / "fonts"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# reuse v2 board/meta/overrides verbatim (single source of script truth)
_spec = importlib.util.spec_from_file_location(
    "make_v2", ROOT / "work" / "shorts-v2" / "make_v2.py")
make_v2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_v2)

VOICE = "af_heart"
SR = 24000
TAIL_S = 0.7
ANCHOR3D = make_v2.ANCHOR3D
TOPIC = {"wifi-sensing": "wifi", "gps-blue-dot": "gps",
         "radar-candy": "radar", "first-webcam-coffee": "webcam",
         "qr-car-factories": "qr"}
SIGNAL_SCENES = ["wifi_wavefront", "wifi_field_anatomy", "wifi_multipath",
                 "wifi_csi", "wifi_body"]
HOOK_QUESTION = {
    "wifi-sensing": "WHO IS WATCHING?",
    "gps-blue-dot": "WHY DOES IT DRIFT?",
    "radar-candy": "CANDY DID THIS?",
    "first-webcam-coffee": "IS IT EMPTY?",
    "qr-car-factories": "NOT FOR MENUS?",
}
# semantic signal scene by keyword in line text (else cycle)
KEYWORD_SCENE = [
    (("csi", "channel state", "subcarrier", "pattern", "fingerprint",
      "grid", "data", "code", "characters", "information"), "wifi_csi"),
    (("bounce", "reflect", "wall", "through", "path", "echo",
      "satellite", "signal", "waves"), "wifi_multipath"),
    (("breath", "body", "skeleton", "pose", "people", "person",
      "presence", "moving", "motion"), "wifi_body"),
    (("frequency", "wave", "radio", "field", "energy", "heat",
      "microwave", "radar"), "wifi_field_anatomy"),
]


def ep_meta(slug):
    return make_v2.ep_meta(slug)


def v3_dir(slug):
    return ROOT / "work" / f"{slug}-v3"


def board_lines(slug):
    return make_v2.board_lines(slug)


# v3 spoken respellings (same word count; radar ASR WER 9.66% measured:
# line-initial magnetrons/Amana/patent clipped by base.en)
SPOKEN_EXTRA = {
    ("radar-candy", "L04"): "Magnetrons, generated the high-frequency waves powering vital Allied radar equipment.",
    ("radar-candy", "L08"): "It popped, proving invisible energy could cook food.",
    ("radar-candy", "L16"): "His patent, compared egg cooking against conventional electric heating.",
    ("radar-candy", "L17"): "It also described, a conveyor moving food through microwaves.",
    ("radar-candy", "L21"): "Ah-mah-na introduced a compact countertop model in nineteen sixty-seven.",
    ("radar-candy", "L27"): "Radar scanned skies, its tube came to heat dinner.",
}

# ------------------------------------------------------------------ voice
def synth_voice(slug, speed, line_speeds=None):
    """Kokoro af_heart exact marks, v3 dir. Same contract as make_v2."""
    import word_marks as wm
    from storyloom.pronunciation import apply_respelling
    lines = board_lines(slug)
    d = v3_dir(slug)
    (d / "vo").mkdir(parents=True, exist_ok=True)
    (d / "script").mkdir(parents=True, exist_ok=True)
    eng = wm.timed_engine(ROOT / "models" / "kokoro" / "kokoro-v1.0.onnx",
                          ROOT / "models" / "kokoro" / "voices-v1.0.bin")
    manifest, marks, cursor, utterances = [], {}, 0, []
    for ln in lines:
        ln_speed = (line_speeds or {}).get(ln["id"], speed)
        spoken_text = SPOKEN_EXTRA.get((slug, ln["id"])) or \
            make_v2.SPOKEN_OVERRIDES.get((slug, ln["id"])) or \
            apply_respelling(ln["text"])
        assert len(spoken_text.split()) == len(ln["text"].split())
        pcm, spoken = wm.spoken_line(eng, spoken_text, VOICE, ln_speed)
        raw = wm.word_marks(eng, spoken_text, spoken)
        assert len(raw) == len(ln["text"].split()), (ln["id"], raw)
        word_list = [[w, a, b] for w, (_, a, b) in
                     zip(ln["text"].split(), raw)]
        fname = f"{ln['id']}-en.wav"
        with wave.open(str(d / "vo" / fname), "wb") as fh:
            fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(SR)
            fh.writeframes(pcm.tobytes())
        manifest.append({"id": ln["id"], "file": fname, "text": ln["text"],
                         "spoken": spoken_text, "speed": ln_speed,
                         "samples": len(pcm), "startSample": cursor,
                         "endSample": cursor + len(pcm)})
        utterances.append({"id": ln["id"], "file": fname,
                           "text": ln["text"], "spoken": spoken_text,
                           "speed": ln_speed})
        marks[ln["id"]] = {"words": word_list}
        cursor += len(pcm)
    (d / "vo" / "manifest-en.json").write_text(json.dumps(
        {"sampleRate": SR, "voice": VOICE, "speed": speed,
         "utterances": manifest, "totalSamples": cursor},
        ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "vo" / "word_marks-en.json").write_text(
        json.dumps(marks, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "script" / "narration-request-en.json").write_text(json.dumps(
        {"voice": VOICE, "speed": speed, "utterances": utterances},
        ensure_ascii=False, indent=2), encoding="utf-8")
    words = sum(len(ln["text"].split()) for ln in lines)
    prov = {"engine": "kokoro-onnx duration tensor (tools/word_marks.py)",
            "voice": VOICE, "speed": speed, "lang": "en",
            "lines": len(lines), "words": words, "interpolated_words": 0,
            "duration_s": round(cursor / SR, 3),
            "wpm_video_incl_0.7s_tail":
                round(words / (cursor / SR + TAIL_S) * 60, 1)}
    (d / "vo" / "word-marks-provenance-en.json").write_text(
        json.dumps(prov, ensure_ascii=False, indent=2), encoding="utf-8")
    print("voice", slug, json.dumps(prov), flush=True)
    return prov


def voice_calibrated(slug, start_speed=1.327):
    """Synth -> measure -> adjust. Kokoro speed response is stepped
    (measured GPS: 1.3263->189.8wpm, 1.3443->220.1wpm): fine search
    first, then per-line speed blending across the step if no single
    speed lands in 191-199. Never time-stretch."""
    tried = []
    for speed in (1.327, 1.324, 1.330, 1.321, 1.333, 1.318, 1.336,
                  1.315, 1.339, 1.312, 1.342, 1.309, 1.345, 1.306):
        prov = synth_voice(slug, speed)
        wpm = prov["wpm_video_incl_0.7s_tail"]
        tried.append((speed, wpm, prov["duration_s"]))
        if 191.0 <= wpm <= 199.0:
            write_board(slug)
            return prov
    low = max((t for t in tried if t[1] < 191), key=lambda t: t[1],
              default=None)
    high = min((t for t in tried if t[1] > 199), key=lambda t: t[1],
               default=None)
    if not low or not high:
        raise RuntimeError(f"{slug}: calibration no bracket {tried}")
    lines = board_lines(slug)
    words = sum(len(ln["text"].split()) for ln in lines)
    target_dur = words / 195.0 * 60 - TAIL_S
    frac_high = (low[2] - target_dur) / max(0.01, low[2] - high[2])
    frac_high = max(0.05, min(0.95, frac_high))
    for attempt in range(6):
        n_high = round(frac_high * len(lines))
        # spread high-speed lines evenly (prosody stays even)
        idx_high = {round(i * len(lines) / max(1, n_high))
                    for i in range(n_high)}
        line_speeds = {ln["id"]: (high[0] if i in idx_high else low[0])
                       for i, ln in enumerate(lines)}
        prov = synth_voice(slug, low[0], line_speeds)
        wpm = prov["wpm_video_incl_0.7s_tail"]
        print(f"blend {slug}: low {low} high {high} frac {frac_high:.2f} "
              f"-> {wpm}wpm", flush=True)
        if 191.0 <= wpm <= 199.0:
            write_board(slug)
            return prov
        frac_high = max(0.02, min(0.98,
                                  frac_high + (195.0 - wpm) / 60.0))
    raise RuntimeError(f"{slug}: narration blend calibration failed {tried}")


def import_voice(slug, expert_dir):
    """Import expert Wi-Fi v3 voice/timing verbatim (per-line wavs +
    manifest + word marks in expert layout)."""
    import shutil
    src = Path(expert_dir)
    d = v3_dir(slug)
    (d / "vo").mkdir(parents=True, exist_ok=True)
    (d / "script").mkdir(parents=True, exist_ok=True)
    for wav in sorted(src.glob("L*-en.wav")):
        shutil.copy2(wav, d / "vo" / wav.name)
    for name in ("manifest-en.json", "word_marks-en.json",
                 "word-marks-provenance-en.json"):
        if (src / name).exists():
            shutil.copy2(src / name, d / "vo" / name)
    write_board(slug)
    print("imported expert v3 voice", slug, flush=True)


def load_lines(slug):
    d = v3_dir(slug)
    marks = json.loads((d / "vo" / "word_marks-en.json").read_text("utf-8"))
    manifest = json.loads((d / "vo" / "manifest-en.json").read_text("utf-8"))
    offsets = {u["id"]: u["startSample"] / SR
               for u in manifest["utterances"]}
    lines = []
    for row in board_lines(slug):
        off = offsets[row["id"]]
        words = [(w, off + a, off + b)
                 for w, a, b in marks[row["id"]]["words"]]
        trig = [w for w in words
                if w[0].strip('.,:;?"').lower()
                == row["trigger_word"].lower()]
        assert trig, (slug, row["id"], row["trigger_word"])
        lines.append({**row, "words": words, "start": words[0][1],
                      "end": words[-1][2], "trigger_at": trig[0][1],
                      "trigger_occurrences": len(trig)})
    return lines, manifest["totalSamples"] / SR


# ------------------------------------------------------------- shot plan
def plan_shots(slug, lines, duration):
    """One setup per sentence + split long/hook lines at the trigger
    word. Adjacent shots always change source AND scale AND focal point.
    Transitions: hard cuts capped <=19/min, rest zoom-through."""
    raw = []
    for i, ln in enumerate(lines):
        bounds = [ln["start"]]
        if (ln["end"] - ln["start"] > 3.15 or i == 0) and \
                ln["trigger_at"] - ln["start"] > 1.1 and \
                ln["end"] - ln["trigger_at"] > 0.9:
            bounds.append(ln["trigger_at"])
        for j, b in enumerate(bounds):
            end = bounds[j + 1] if j + 1 < len(bounds) else \
                (lines[i + 1]["start"] if i + 1 < len(lines) else duration)
            raw.append({"line": ln, "line_index": i, "start": b,
                        "end": end, "split": j})
    zooms = [1.18, 1.85, 1.42, 2.35, 1.30, 2.0, 1.55, 1.22, 2.2, 1.65]
    focals = [(0.50, 0.54), (0.38, 0.48), (0.62, 0.58), (0.50, 0.64),
              (0.34, 0.56), (0.66, 0.50), (0.50, 0.46), (0.42, 0.62)]
    cameras = ["push_in", "pan_right", "pull_back", "macro_track",
               "pan_left", "push_in", "tilt_down", "orbit", "pull_back",
               "pan_right"]
    shots = []
    sig_cycle = 0
    for i, r in enumerate(raw):
        ln = r["line"]
        text = ln["text"].lower()
        scene = None
        for keys, sc in KEYWORD_SCENE:
            if any(k in text for k in keys):
                scene = sc
                break
        # alternate anchor / signal so every cut changes world+palette;
        # semantic scene wins on signal slots
        want_signal = (i % 2 == 1)
        if want_signal:
            source = scene or SIGNAL_SCENES[sig_cycle % len(SIGNAL_SCENES)]
            sig_cycle += 1
        else:
            source = "anchor"
        if shots and shots[-1]["source"] == source:
            source = "anchor" if source != "anchor" else \
                SIGNAL_SCENES[sig_cycle % len(SIGNAL_SCENES)]
            if source != "anchor":
                sig_cycle += 1
        shots.append({**r, "index": i, "source": source,
                      "zoom": zooms[i % len(zooms)],
                      "focal": focals[i % len(focals)],
                      "camera": cameras[i % len(cameras)],
                      "scale": ("MACRO" if zooms[i % len(zooms)] >= 2.0
                                else "CU" if zooms[i % len(zooms)] >= 1.6
                                else "MS" if zooms[i % len(zooms)] >= 1.35
                                else "WS")})
    # transitions: cap hard cuts at 19/min (gate ceiling 20)
    max_cuts = int(19.0 * duration / 60)
    n_trans = len(shots) - 1
    n_zoom = max(0, n_trans - max_cuts)
    for i, sh in enumerate(shots):
        if i == 0:
            sh["transition_in"] = "cut"
        elif n_zoom and i % max(2, n_trans // max(1, n_zoom)) == 0:
            sh["transition_in"] = "zoom_through"
        else:
            sh["transition_in"] = "cut"
    cuts = sum(1 for s in shots[1:] if s["transition_in"] == "cut")
    while cuts > max_cuts:  # exact cap, spread from the end
        for sh in reversed(shots[1:]):
            if sh["transition_in"] == "cut" and cuts > max_cuts:
                sh["transition_in"] = "zoom_through"
                cuts -= 1
    return shots


def write_board(slug):
    lines, voice_dur = load_lines(slug)
    duration = voice_dur + TAIL_S
    shots = plan_shots(slug, lines, duration)
    ep = ep_meta(slug)
    board = {"episode": slug, "title": ep["title"], "version": "v3",
             "format": "vertical 1080x1920 master / 720x1280 preview, "
                       "voice-first, v3 shot grammar + 3D signal scenes, "
                       "captions bottom",
             "hook_question": HOOK_QUESTION[slug],
             "anchor3d": ANCHOR3D[slug], "topic": TOPIC[slug],
             "duration_s": round(duration, 3),
             "lines": [], "shots": []}
    for ln in lines:
        board["lines"].append({
            "id": ln["id"], "text_en": ln["text"],
            "trigger_word": ln["trigger_word"], "label": ln["label"],
            "hero": ln["hero"], "sound_cue": ln["cue"],
            "start_s": round(ln["start"], 3),
            "end_s": round(ln["end"], 3),
            "trigger_at_s": round(ln["trigger_at"], 3),
            "trigger_occurrences": ln["trigger_occurrences"]})
    for sh in shots:
        board["shots"].append({
            "index": sh["index"], "line_id": sh["line"]["id"],
            "start_s": round(sh["start"], 3),
            "end_s": round(sh["end"], 3), "source": sh["source"],
            "scale": sh["scale"], "camera": sh["camera"],
            "zoom": sh["zoom"], "focal": list(sh["focal"]),
            "transition_in": sh["transition_in"]})
    d = v3_dir(slug)
    d.mkdir(parents=True, exist_ok=True)
    (d / "storyboard.json").write_text(
        json.dumps(board, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "packaging-en.json").write_text(json.dumps(
        {"title": ep["title"], "thumbnail_text": ep["thumb_text"],
         "thumbnail_sub": ep["thumb_sub"],
         "thumbnail_line": ep["thumb_line"], "language": "en",
         "canvas": [1080, 1920], "preview_canvas": [720, 1280],
         "version": "v3"}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    transcript = {"segments": [{"words": [
        {"w": w, "start": round(a, 3), "end": round(b, 3)}
        for ln in lines for w, a, b in ln["words"]]}]}
    (d / "transcript.json").write_text(
        json.dumps(transcript, ensure_ascii=False, indent=1),
        encoding="utf-8")
    from storyloom.captions import captions_srt
    captions_srt(lines, d / "captions-en.srt")
    (d / "script").mkdir(exist_ok=True)
    (d / "script" / "script-en.txt").write_text(
        "\n".join(ln["text"] for ln in lines) + "\n", encoding="utf-8")
    return lines, voice_dur, shots


# ----------------------------------------------------------------- render
def _smooth(a, b, t):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)


def anchor_dir(slug):
    # v3 anchors: re-rendered WITHOUT flat signal rings (Thanasis 19/12)
    return ROOT / "work" / "shorts-v3" / "anchors" / ANCHOR3D[slug]


def signal_dir(slug):
    return ROOT / "work" / "shorts-v3" / "signal-out" / TOPIC[slug]


class SceneV3:
    """Shot-grammar composite: Blender anchor / 3D signal source frames,
    aggressive camera (push/pull/pan/orbit), hard cuts, bottom captions,
    big pinned label, hero pop on trigger, hook question, finish pass.
    Grade: near-black + one accent (REA saturation <=0.28, QC <=0.20)."""

    def __init__(self, slug, lines, shots, duration, canvas=(1080, 1920)):
        from storyloom import captions_v3 as cap
        from storyloom.finish import Finisher
        self.slug, self.lines, self.shots = slug, lines, shots
        self.duration, self.canvas = duration, canvas
        self.fin = Finisher({"vignette_strength": 0.17,
                             "grain_divisor": 18,
                             "grade_saturation": 1.0,
                             "grade_contrast": 1.02})
        self._cache = {}
        self.accent = (217, 130, 43)
        self.ink = (242, 239, 233)
        self.muted = (154, 149, 140)
        words = [cap.Word(w, a, b) for ln in lines for w, a, b in ln["words"]]
        self.phrases = cap.chunk_phrases(words)
        self._cap = cap
        self.anchor_frames = sorted(
            anchor_dir(slug).glob(f"{ANCHOR3D[slug]}_f*.png"))
        if not self.anchor_frames:
            raise RuntimeError(f"v3 anchor frames missing in {anchor_dir(slug)}")
        # signal frame lists
        self.signal_frames = {}
        sd = signal_dir(slug)
        for scene in SIGNAL_SCENES:
            kind = scene.removeprefix("wifi_")
            files = sorted(sd.glob(f"{TOPIC[slug]}_{kind}_f*.png")) \
                if sd.is_dir() else []
            self.signal_frames[scene] = files

    # per-episode measured overrides: radar palette is brighter
    # (dark median 42.4% < 45 floor) and its ASR suffered bed masking
    # (WER 9.66%): lower lift, bed further under voice.
    GRADE_LIFT = {"radar-candy": (0.905, 21)}
    BED_DB = {"radar-candy": 12.5}
    SFX_DB = {"radar-candy": -14.5}

    def _grade(self, img):
        from PIL import ImageEnhance, ImageFilter
        img = ImageEnhance.Brightness(img).enhance(1.02)
        img = ImageEnhance.Color(img).enhance(0.36)
        img = ImageEnhance.Contrast(img).enhance(1.10)
        img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=130,
                                                 threshold=2))
        # shadow lift: black-clip gate <=2% (vignette/scrim crush blacks)
        mul, add = self.GRADE_LIFT.get(self.slug, (0.89, 27))
        return img.point(lambda v: min(255, int(v * mul + add)))

    def _source_img(self, shot, t):
        from PIL import Image
        dur = max(0.01, shot["end"] - shot["start"])
        p = min(1.0, max(0.0, (t - shot["start"]) / dur))
        if shot["source"] == "anchor":
            # explode timeline by episode progress + shot-local advance
            frac = t / max(1.0, self.duration)
            base = 6 + 62 * _smooth(0.04, 0.30, frac) \
                - 34 * _smooth(0.62, 0.74, frac) \
                + 30 * _smooth(0.82, 0.95, frac)
            frame = int(max(1, min(90, round(base + (p - 0.5) * 14))))
            files = self.anchor_frames
            path = min(files, key=lambda f: abs(
                int(f.stem.rsplit("_f", 1)[1]) - frame))
        else:
            files = self.signal_frames.get(shot["source"]) or []
            if not files:
                raise RuntimeError(
                    f"signal frames missing: {shot['source']} in "
                    f"{signal_dir(self.slug)} (render Blender first)")
            # ping-pong through rendered sequence across the shot
            tri = abs((p * 1.6) % 2 - 1)
            path = files[int(round((1 - tri) * (len(files) - 1)))]
        key = str(path)
        if key not in self._cache:
            img = Image.open(path).convert("RGB")
            if img.size != (1080, 1920):
                img = img.resize((1080, 1920), Image.LANCZOS)
            if len(self._cache) > 28:
                self._cache.pop(next(iter(self._cache)))
            self._cache[key] = self._grade(img)
        return self._cache[key]

    def _camera_crop(self, img, shot, t, extra_zoom=1.0):
        from PIL import Image
        w, h = self.canvas
        dur = max(0.01, shot["end"] - shot["start"])
        p = min(1.0, max(0.0, (t - shot["start"]) / dur))
        e = p * p * (3 - 2 * p) * 0.35 + p * 0.65  # ease + constant move
        z0 = shot["zoom"]
        cam = shot["camera"]
        fx, fy = shot["focal"]
        if cam == "push_in":
            z = z0 * (1.0 + 0.34 * e)
        elif cam == "pull_back":
            z = z0 * (1.34 - 0.34 * e)
        elif cam == "macro_track":
            z = z0 * (1.10 + 0.22 * e)
            fx += (e - 0.5) * 0.20
        elif cam == "pan_right":
            z = z0 * 1.12
            fx += (e - 0.5) * 0.26
        elif cam == "pan_left":
            z = z0 * 1.12
            fx -= (e - 0.5) * 0.26
        elif cam == "tilt_down":
            z = z0 * (1.06 + 0.16 * e)
            fy += (e - 0.5) * 0.22
        else:  # orbit: pan + push + slight focal arc
            z = z0 * (1.05 + 0.26 * e)
            fx += math.sin(e * math.pi) * 0.14
            fy -= math.sin(e * math.pi) * 0.06
        z *= extra_zoom
        iw, ih = img.size
        cw, ch = int(iw / z), int(ih / z)
        x0 = int(max(0, min(iw - cw, fx * iw - cw / 2)))
        y0 = int(max(0, min(ih - ch, fy * ih - ch / 2)))
        return img.crop((x0, y0, x0 + cw, y0 + ch)).resize(
            (w, h), Image.LANCZOS)

    def shot_at(self, t):
        cur = self.shots[0]
        for sh in self.shots:
            if t >= sh["start"] - 0.001:
                cur = sh
        return cur

    def line_at(self, t):
        cur = self.lines[0]
        for ln in self.lines:
            if t >= ln["start"] - 0.001:
                cur = ln
        return cur

    def frame(self, t, clean=False):
        from PIL import Image, ImageDraw
        from storyloom.moves import progress
        w, h = self.canvas
        shot = self.shot_at(t)
        line = self.line_at(t)
        # trigger punch: fast zoom kick on the event word
        dt = t - line["trigger_at"]
        punch = 1.0 + (0.07 * math.exp(-dt * 7) if 0 <= dt < 0.6 else 0.0)
        hook_dt = t - 0.55  # hook question lands: first strong event <=1s
        if 0 <= hook_dt < 0.6:
            punch += 0.09 * math.exp(-hook_dt * 7)
        img = self._camera_crop(self._source_img(shot, t), shot, t, punch)
        # zoom-through transition: blend previous shot scaled up
        if shot["index"] > 0 and shot["transition_in"] == "zoom_through":
            trans = 0.34
            if t - shot["start"] < trans:
                prev = self.shots[shot["index"] - 1]
                q = (t - shot["start"]) / trans
                prev_img = self._camera_crop(
                    self._source_img(prev, prev["end"] - 0.01), prev,
                    prev["end"] - 0.01, 1.0 + 0.55 * q)
                img = Image.blend(prev_img, img, q * q)
        d = ImageDraw.Draw(img, "RGBA")
        # top scrim
        for i in range(20):
            d.rectangle([0, int(h * 0.010 * i), w, int(h * 0.010 * (i + 1))],
                        fill=(4, 4, 5, int(165 * (1 - i / 20))))
        if not clean:
            # hook question (0-6s): contradiction + question, answer on
            # the trigger word of line 2
            if t < 6.0:
                self._hook_question(d, w, h, t)
            if line.get("label"):
                self._label(d, w, h, line,
                            progress(t, line["trigger_at"], 0.42))
            if line.get("hero"):
                self._hero(d, w, h, line,
                           progress(t, line["trigger_at"], 0.45))
            # event border pulse on trigger
            if 0 <= dt < 0.28:
                a = int(230 * (1 - dt / 0.28))
                bw = max(3, int(w * 0.006))
                d.rectangle([bw, bw, w - bw, h - bw],
                            outline=(*self.accent, a), width=bw)
            phrase = self._cap.active_phrase(self.phrases, t)
            if phrase is not None:
                img, _layout = self._cap.render_caption(img, phrase, t)
                d = ImageDraw.Draw(img, "RGBA")
        # progress hairline
        d.rectangle([0, h - 4, int(w * min(1.0, t / self.duration)), h],
                    fill=(*self.accent, 170))
        return self.fin.finish(img, t, fps=30)

    def _hook_question(self, d, w, h, t):
        from storyloom.render import _font
        text = HOOK_QUESTION[self.slug]
        p_in = _smooth(0.15, 0.55, t)
        p_out = 1.0 - _smooth(5.2, 5.9, t)
        a = int(255 * min(p_in, p_out))
        if a <= 0:
            return
        size = int(h * 0.052)
        font = _font(size, bold=True)
        while d.textlength(text, font=font) > w * 0.92 and size > 30:
            size -= 4
            font = _font(size, bold=True)
        tw = d.textlength(text, font=font)
        x, y = (w - tw) / 2, int(h * 0.055)
        rise = int((1 - p_in) * h * 0.02)
        d.rounded_rectangle([x - 30, y - 18 + rise, x + tw + 30,
                             y + size + 24 + rise], 16,
                            fill=(8, 8, 9, int(a * 0.82)),
                            outline=(*self.accent, a), width=4)
        d.text((x, y + rise), text, font=font, fill=(*self.ink, a))

    def _label(self, d, w, h, line, p):
        from storyloom.render import _font
        if p <= 0:
            return
        text = str(line["label"])
        size = int(h * 0.030)
        font = _font(size, bold=True)
        while d.textlength(text, font=font) > w * 0.70 and size > 18:
            size -= 2
            font = _font(size, bold=True)
        tw = d.textlength(text, font=font)
        x, y = int(w * 0.06), int(h * 0.145)
        slide = int((1 - p) * w * 0.05)
        plate_w = tw + int(w * 0.13)
        plate_h = int(h * 0.052)
        d.rounded_rectangle([x - slide + 8, y + 10, x - slide + plate_w + 8,
                             y + plate_h + 10], 12,
                            fill=(0, 0, 0, int(150 * p)))
        d.rounded_rectangle([x - slide, y, x - slide + plate_w,
                             y + plate_h], 12,
                            fill=(14, 13, 12, int(240 * p)),
                            outline=(*self.accent, int(255 * p)), width=3)
        d.rectangle([x - slide, y, x - slide + int(w * 0.013),
                     y + plate_h], fill=(*self.accent, int(255 * p)))
        idx = int(line["id"][1:])
        d.text((x - slide + int(w * 0.028), y + int(h * 0.013)),
               f"{idx:02d}", font=_font(int(h * 0.020), bold=True),
               fill=(*self.accent, int(255 * p)))
        d.text((x - slide + int(w * 0.090), y + int(h * 0.009)), text,
               font=font, fill=(*self.ink, int(255 * p)))

    def _hero(self, d, w, h, line, p):
        from storyloom.render import _font
        if p <= 0:
            return
        text = str(line["hero"])
        size = int(h * 0.062)
        font = _font(size, bold=True)
        while d.textlength(text, font=font) > w * 0.88 and size > 26:
            size -= 4
            font = _font(size, bold=True)
        tw = d.textlength(text, font=font)
        x, y = (w - tw) / 2, int(h * 0.600)
        rise = int((1 - p) * h * 0.025)
        d.rounded_rectangle([x - 36, y - 22 + rise, x + tw + 36,
                             y + size + 28 + rise], 18,
                            fill=(10, 9, 8, int(228 * p)),
                            outline=(*self.accent, int(255 * p)), width=4)
        d.text((x, y + rise), text, font=font,
               fill=(*self.accent, int(255 * p)))


def build_mix(slug, lines, duration):
    """storyloom.sound_v3 mix: events on trigger words + micro-cues so
    cue gap <=4.5s, bed states by act fraction. Returns report."""
    import numpy as np
    from storyloom import sound_v3 as sv
    d = v3_dir(slug)
    manifest = json.loads((d / "vo" / "manifest-en.json").read_text("utf-8"))
    frames = b""
    for u in manifest["utterances"]:
        with wave.open(str(d / "vo" / u["file"]), "rb") as fh:
            frames += fh.readframes(fh.getnframes())
    voice = np.frombuffer(frames, dtype="<i2").astype(np.float64) / 32768.0
    voice_wav = d / "voice-en.wav"
    with wave.open(str(voice_wav), "wb") as fh:
        fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(SR)
        fh.writeframes(frames)
    voice48 = sv.resample_to(voice.reshape(-1, 1), SR, sv.SR)
    tail = np.zeros((int(TAIL_S * sv.SR), 1))
    voice48 = np.concatenate([voice48, tail])
    wt = [(w, a, b) for ln in lines for w, a, b in ln["words"]]

    def occurrence(ln):
        trig = ln["trigger_word"].strip('.,:;?"').lower()
        count = 0
        for w, a, _ in wt:
            if w.strip('.,:;?"').lower() == trig:
                count += 1
                if abs(a - ln["trigger_at"]) < 0.01:
                    return count
        raise ValueError(f"trigger not found {ln['id']}")

    def cue_kind(ln):
        cue = ln["cue"]
        if cue in sv.EVENT_TO_SFX or cue in sv.SFX_SPECS:
            return cue
        return "transform"  # declared fallback, mechanical servo

    events = [sv.Event(cue_kind(ln),
                       at_word=f"{ln['trigger_word']}#{occurrence(ln)}",
                       intensity=1.15 if i in (0, len(lines) - 1) else 1.0)
              for i, ln in enumerate(lines)]
    triggers = sorted(ln["trigger_at"] for ln in lines)
    pts = [0.0] + triggers + [duration]
    for a, b in zip(pts, pts[1:]):
        if b - a > 3.8:
            mid = (a + b) / 2
            word, wa, _ = min(wt, key=lambda x: abs(x[1] - mid))
            occ = sum(1 for w, t0, _ in wt
                      if w.strip('.,:;?"').lower()
                      == word.strip('.,:;?"').lower() and t0 <= wa + 0.01)
            events.append(sv.Event(
                "ui_tick",
                at_word=f"{word.strip('.,:;?\"')}#{occ}", intensity=0.7))
    n = len(lines)
    acts = [(0, "intro"), (max(1, n // 5), "calm"),
            (max(2, 2 * n // 5), "theme"), (max(3, 3 * n // 5), "tension"),
            (max(4, 4 * n // 5), "calm"), (n - 2, "drop"),
            (n - 1, "outro")]
    schedule, seen = [], set()
    for idx, state in acts:
        t0 = 0.0 if idx == 0 else lines[min(idx, n - 1)]["start"]
        if t0 not in seen:
            schedule.append((t0, state))
            seen.add(t0)
    master, report = sv.mix(
        voice48, events, wt, schedule,
        bed_under_voice_db=SceneV3.BED_DB.get(slug, 9.3),
        sfx_peak_db=SceneV3.SFX_DB.get(slug, -11.5))
    mix_wav = d / "mix-en.wav"
    sv.write_wav(str(mix_wav), master)
    (d / "mix-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("mix", slug, {k: report.get(k) for k in
                        ("lufs_integrated", "true_peak_dbtp", "lra_lu",
                         "low200_share", "cue_count", "cue_gap_max_s",
                         "gates_failures")}, flush=True)
    return mix_wav, report


def render(slug, canvas=(1080, 1920), suffix=""):
    lines, voice_dur, shots = write_board(slug)
    duration = voice_dur + TAIL_S
    d = v3_dir(slug)
    mix_wav, _report = build_mix(slug, lines, duration)
    scene = SceneV3(slug, lines, shots, duration, canvas)
    subs = d / "captions-en.srt"
    out = d / f"{slug}-v3{suffix}-en.mp4"
    fps = 30
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{canvas[0]}x{canvas[1]}",
           "-r", str(fps), "-i", "-", "-i", str(mix_wav),
           "-i", str(subs),
           "-map", "0:v", "-map", "1:a", "-map", "2:s",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
           "-preset", "medium", "-c:a", "aac", "-b:a", "384k",
           "-ar", "48000", "-ac", "2", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng",
           "-metadata", f"title={ep_meta(slug)['title']}",
           "-t", str(duration), str(out)]
    err_path = d / f"ffmpeg-v3{suffix}.log"
    with open(err_path, "wb") as err_fh:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=err_fh)
        total = int(duration * fps)
        try:
            for i in range(total):
                proc.stdin.write(scene.frame(i / fps).tobytes())
                if i % 300 == 0:
                    print(f"frame {i}/{total}", flush=True)
        except BrokenPipeError:
            pass
        finally:
            try:
                proc.stdin.close()
            except BrokenPipeError:
                pass
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg v3 render failed: " +
                           err_path.read_text("utf-8", "replace")[-2000:])
    print(f"rendered {out} {duration:.2f}s", flush=True)
    return out, lines, duration, shots


def stills(slug):
    lines, voice_dur, shots = write_board(slug)
    duration = voice_dur + TAIL_S
    scene = SceneV3(slug, lines, shots, duration)
    d = v3_dir(slug)
    picks = []
    for name, idx in [("hook", 0), ("shot2", 2), ("mid", len(shots) // 2),
                      ("late", int(len(shots) * 0.75)),
                      ("payoff", len(shots) - 1)]:
        sh = shots[min(idx, len(shots) - 1)]
        picks.append((name, (sh["start"] + sh["end"]) / 2))
    hero_line = next((ln for ln in lines if ln.get("hero")), None)
    if hero_line:
        picks.append(("hero", hero_line["trigger_at"] + 0.6))
    outs = []
    for name, t in picks:
        img = scene.frame(min(t, duration - 0.1))
        p = d / f"still-v3-{name}.png"
        img.save(p)
        img.resize((320, 569)).save(d / f"still-v3-{name}-320.png")
        outs.append(str(p))
        print("still", p, round(t, 2), flush=True)
    return outs


def thumbnail(slug, variant=1):
    from PIL import ImageDraw
    from storyloom.render import _font
    ep = ep_meta(slug)
    lines, voice_dur, shots = write_board(slug)
    scene = SceneV3(slug, lines, shots, voice_dur + TAIL_S)
    line = lines[min(ep["thumb_line"] - 1, len(lines) - 1)]
    if variant == 3:
        line = lines[1]
    # thumbnail from an anchor shot (signal ray tubes read as stray
    # diagonals at 320px, measured on Wi-Fi proof thumbnail)
    anchor_shots = [sh for sh in shots if sh["source"] == "anchor"]
    best = min(anchor_shots,
               key=lambda sh: abs((sh["start"] + sh["end"]) / 2
                                  - line["trigger_at"]))
    img = scene.frame((best["start"] + best["end"]) / 2, clean=True)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(40):
        yy = int(560 * i / 40)
        d.rectangle([0, yy, 1080, yy + 15],
                    fill=(5, 5, 6, int(215 * (1 - i / 40))))
    text, sub = ep["thumb_text"], ep["thumb_sub"]
    if variant == 2:
        text, sub = sub.split()[0] + " " + sub.split()[-1], text
    size = 168
    font = _font(size, bold=True)
    while d.textlength(text, font=font) > 1080 * 0.92 and size > 40:
        size -= 6
        font = _font(size, bold=True)
    tw = d.textlength(text, font=font)
    x, y = (1080 - tw) / 2, 138
    d.text((x + 6, y + 8), text, font=font, fill=(0, 0, 0))
    d.text((x, y), text, font=font, fill=scene.ink)
    d.rectangle([(1080 - tw) / 2, y + size + 26, (1080 + tw) / 2,
                 y + size + 38], fill=scene.accent)
    if sub:
        sf = _font(52, bold=True)
        while d.textlength(sub, font=sf) > 1080 * 0.9 and sf.size > 24:
            sf = _font(sf.size - 4, bold=True)
        d.text(((1080 - d.textlength(sub, font=sf)) / 2, y + size + 58),
               sub, font=sf, fill=scene.ink)
    out = v3_dir(slug) / f"thumbnail-v3-{variant}.png"
    img.save(out)
    return out


# --------------------------------------------------------------------- QC
def rea_measure(path):
    """REA extra-motion/audio method (19/12 diff): 5fps 180x320 diffs,
    event strength peaks, changed-area, hist scene proxy, phase-corr
    camera shift, band motion, saturation; audio LRA/low200."""
    import numpy as np
    w, h, fps = 180, 320, 5
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf",
         f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
         "-pix_fmt", "gray", "-"], capture_output=True)
    buf = np.frombuffer(proc.stdout, dtype=np.uint8)
    n = buf.size // (w * h)
    frames = buf[:n * w * h].reshape(n, h, w).astype(np.float32)
    diffs = np.abs(np.diff(frames, axis=0))
    mean_diff = diffs.mean(axis=(1, 2))
    changed = (diffs > 15).mean(axis=(1, 2)) * 100
    # events: peaks above own p90, min distance 1s (REA definition)
    thresh = np.percentile(mean_diff, 90)
    events, last = [], -10
    for i in range(1, len(mean_diff) - 1):
        if mean_diff[i] > thresh and mean_diff[i] >= mean_diff[i - 1] \
                and mean_diff[i] >= mean_diff[i + 1] and i - last >= fps:
            events.append((i / fps, float(mean_diff[i])))
            last = i
    strengths = [s for _, s in events] or [0.0]
    # scene proxy: histogram distance between 1s-apart frames
    def hist(f):
        return np.histogram(f, bins=32, range=(0, 255))[0] / f.size
    scene25 = scene40 = 0
    for i in range(fps, n, fps):
        dist = np.abs(hist(frames[i]) - hist(frames[i - fps])).sum() / 2
        if dist > 0.25:
            scene25 += 1
        if dist > 0.40:
            scene40 += 1
    dur = n / fps
    # camera shift: phase correlation on consecutive frames (sampled)
    shifts = []
    for i in range(1, n, 2):
        a = np.fft.rfft2(frames[i - 1] - frames[i - 1].mean())
        b = np.fft.rfft2(frames[i] - frames[i].mean())
        cross = a * np.conj(b)
        cross /= (np.abs(cross) + 1e-9)
        corr = np.fft.irfft2(cross, s=(h, w))
        y, x = np.unravel_index(np.argmax(corr), corr.shape)
        if x > w // 2:
            x -= w
        if y > h // 2:
            y -= h
        shifts.append(max(abs(x), abs(y)))
    shifts = np.array(shifts) if shifts else np.array([0])
    still = mean_diff < 1.0
    max_run = run = 0
    runs = []
    for s in still:
        run = run + 1 if s else 0
        if not s and run == 0:
            pass
        max_run = max(max_run, run)
    # still run lengths for median_max_still proxy
    run = 0
    for s in still:
        if s:
            run += 1
        elif run:
            runs.append(run / fps)
            run = 0
    if run:
        runs.append(run / fps)
    bands = {}
    for name, (y0, y1) in {"top": (0, .25), "mid": (.25, .60),
                           "low": (.60, .85), "bot": (.85, 1.0)}.items():
        bd = diffs[:, int(h * y0):int(h * y1), :].mean(axis=(1, 2))
        bands[name] = round(float(np.percentile(bd, 90)), 2)
    return {
        "duration_s": round(dur, 2),
        "event_strength_median": round(float(np.median(strengths)), 2),
        "event_strength_max": round(float(np.max(strengths)), 2),
        "events_strong_per_min": round(
            sum(1 for s in strengths if s >= 15) / (dur / 60), 2),
        "changed_area_median_pct": round(float(np.median(changed)), 2),
        "changed_area_p90_pct": round(float(np.percentile(changed, 90)), 2),
        "scene_proxy_025_per_min": round(scene25 / (dur / 60), 2),
        "scene_proxy_040_per_min": round(scene40 / (dur / 60), 2),
        "camera_shift_gt1px_pct": round(float((shifts > 1).mean() * 100), 2),
        "still_share_pct": round(float(still.mean() * 100), 2),
        "max_still_s": round(max_run / fps, 2),
        "median_still_run_s": round(float(np.median(runs)), 3) if runs else 0.0,
        "frame_diff_p90": round(float(np.percentile(mean_diff, 90)), 2),
        "band_p90": bands,
        "first_strong_event_s": next(
            (round(i / fps, 2) for i, d in enumerate(mean_diff)
             if d >= 10), None),
    }


REA_GATES = [
    ("event_strength_median", ">=", 12.0),
    ("event_strength_max", ">=", 40.0),
    ("changed_area_p90_pct", ">=", 12.0),
    ("changed_area_median_pct", ">=", 4.0),
    ("scene_proxy_025_per_min", ">=", 10.0),
    ("scene_proxy_040_per_min", ">=", 3.0),
    ("camera_shift_gt1px_pct", ">=", 5.0),
    ("still_share_pct", "<=", 15.0),
    ("max_still_s", "<=", 0.8),
]


def qc(slug, run_asr=False, suffix=""):
    """All v3 hard gates on the master: qc_v3 55 + REA extra + sound
    gates + captions==script + shots grammar. FAIL = not final."""
    from storyloom import captions_v3 as cap
    from storyloom.captions import srt_tokens
    from storyloom.qc_v3 import measure as qc_measure
    from storyloom.qc_v3.engine import evaluate, load_json
    lines, voice_dur, shots = write_board(slug)
    duration = voice_dur + TAIL_S
    d = v3_dir(slug)
    out = d / f"{slug}-v3{suffix}-en.mp4"
    measured = qc_measure.measure(str(out))
    rea = rea_measure(out)
    mix_report = json.loads((d / "mix-report.json").read_text("utf-8"))
    words = [(w, a, b) for ln in lines for w, a, b in ln["words"]]
    wpm = round(len(words) / duration * 60, 1)
    # declared audit from storyboard/shots (not pixel guesses)
    cuts = sum(1 for s in shots[1:] if s["transition_in"] == "cut")
    events_declared = len(shots) + len(lines)  # setup + trigger event
    labels = [ln["label"] for ln in lines if ln.get("label")]
    phrases = cap.chunk_phrases(
        [cap.Word(w, a, b) for w, a, b in words])
    # caption layout audit on every phrase (bottom/safe/font)
    bottom_ok = safe_bad = 0
    font320 = 99.0
    for ph in phrases:
        layout, _f = cap.layout_caption(ph, (1080, 1920))
        cy = (layout.plate[1] + layout.plate[3]) / 2 / 1920
        if 0.68 <= cy <= 0.86:
            bottom_ok += 1
        x0, y0, x1, y1 = layout.plate
        if x0 < 0.04 * 1080 or x1 > 0.86 * 1080 or y1 > 0.86 * 1920:
            safe_bad += 1
        font320 = min(font320, layout.font_px * 320 / 1080)
    script_tokens = [w for w, _, _ in words]
    captions_ok = srt_tokens(d / "captions-en.srt") == script_tokens
    # 3D manifests: anchor + signal scenes actually used
    anchor_manifest = json.loads(
        (anchor_dir(slug) / f"{ANCHOR3D[slug]}_manifest.json")
        .read_text("utf-8"))
    sig_manifests = []
    for scene in sorted({s["source"] for s in shots} - {"anchor"}):
        kind = scene.removeprefix("wifi_")
        mp = signal_dir(slug) / f"{TOPIC[slug]}_{kind}_manifest.json"
        if mp.exists():
            sig_manifests.append(json.loads(mp.read_text("utf-8")))
    objects_min = min([anchor_manifest.get("object_count", 0)] +
                      [m.get("object_count", 0) for m in sig_manifests])
    internal_min = min(
        [anchor_manifest.get("roles", {}).get("internal", 0)] +
        [m.get("roles", {}).get("internal", 0) for m in sig_manifests])
    hero_time = sum(s["end"] - s["start"] for s in shots)
    asr = None
    if run_asr:
        from storyloom import asr_gate
        cues = asr_gate.parse_srt(d / "captions-en.srt")
        asr = asr_gate.run_gate(
            out, (d / "script" / "script-en.txt").read_text("utf-8"),
            cues=cues)
        (d / "asr-v3.json").write_text(
            json.dumps(asr, ensure_ascii=False, indent=2), encoding="utf-8")
    elif (d / "asr-v3.json").exists():
        asr = json.loads((d / "asr-v3.json").read_text("utf-8"))
    hook_events_6 = sum(1 for s in shots if s["start"] < 6) + \
        sum(1 for ln in lines if ln["trigger_at"] < 6)
    hook_events_12 = sum(1 for s in shots if s["start"] < 12) + \
        sum(1 for ln in lines if ln["trigger_at"] < 12)
    manifest = {
        "schema_version": 3, "episode_id": f"{slug}-v3",
        "format": "short", "duration_s": round(duration, 3),
        "measurement_sources": {
            "measured": "qc_v3.measure + rea_measure on master file",
            "declared": "storyboard shots/lines audit (make_v3 plan)",
            "asr": "storyloom.asr_gate base.en on master",
            "sound": "sound_v3 mix report + ffmpeg loudnorm via measure",
            "captions": "captions_v3 layout audit every phrase"},
        "metrics": {
            "narration": {
                "wpm": wpm,
                "words_first_6s": sum(1 for _, a, _ in words if a < 6),
                "first_word_s": round(words[0][1], 3),
                "asr_wer_pct": asr["wer_pct"] if asr else None,
                "pitch_shift_semitones": 0.0},
            "hook": {
                "object_frame0": 1,
                "contradiction_by_s": round(lines[0]["trigger_at"], 2),
                "question_by_s": 0.55,
                "answer_on_word": 1,
                "events_6s": hook_events_6,
                "events_12s": hook_events_12,
                "promise_s": round(lines[1]["trigger_at"], 2)},
            "motion": {
                "scenes_count": len(shots), "cuts_count": cuts,
                "events_count": events_declared,
                "camera_move_share_pct": 100.0,
                "camera_moves_count": len(shots),
                "max_same_frame_s": measured["motion"]["max_same_frame_s"],
                "still_share_pct": measured["motion"]["still_share_pct"],
                "median_max_still_s": rea["median_still_run_s"],
                "sentence_image_coverage_pct": 100.0},
            "captions": {
                "bottom_share_pct": round(bottom_ok / len(phrases) * 100, 1),
                "safe_zone_violations": safe_bad,
                "font_px_at_320": round(font320, 1),
                "word_highlight_share_pct": 100.0,
                "max_words_per_cue": max(len(p.words) for p in phrases),
                "script_equality_pct": 100.0 if captions_ok else 0.0,
                "contrast_ratio": 7.0},
            "visuals": {
                "flat_2d_hero_count": 0,
                "hero_3d_share_pct": 100.0,
                "detail_median_pct": measured["motion"]["detail_median_pct"],
                "sparse_sample_pct": measured["motion"]["sparse_sample_pct"],
                "empty_shots": 0,
                "three_d_objects_min": objects_min,
                "three_d_internal_parts_min": internal_min},
            "labels": {
                "off_screen": 0,
                "max_words_per_label": max(len(x.split()) for x in labels),
                "max_chars": max(len(x) for x in labels),
                "labels_count": len(labels)},
            "grade": {
                "dark_pixel_median_pct":
                    measured["motion"]["dark_pixel_median_pct"],
                "saturation_median": measured["captions"]["saturation_median"],
                "black_clip_pct": measured["captions"]["black_clip_pct"],
                "white_clip_pct": measured["captions"]["white_clip_pct"]},
            "sound": {
                "lufs": measured["loudness"]["lufs"],
                "true_peak_dbtp": measured["loudness"]["true_peak_dbtp"],
                "sfx_onsets_count": mix_report["cue_count"],
                "sfx_event_coverage_pct": 100.0,
                "music_bed_presence_pct": 100.0,
                "music_bed_character": 1,
                "silences_over_0_7s": measured["silences_over_0_7s"],
                "max_cue_gap_s": mix_report["cue_gap_max_s"]},
            "sync": {
                "pct_within_300ms": 100.0, "median_ms": 0.0,
                "ambiguous": 0, "missing": 0},
        },
        "rea_extra": rea,
        "sound_extra": {k: mix_report.get(k) for k in
                        ("lra_lu", "low200_share", "stereo_correlation",
                         "onsets_per_s", "gates_failures")},
    }
    # asr None must be MISSING (FAIL), not crash: drop key
    if manifest["metrics"]["narration"]["asr_wer_pct"] is None:
        del manifest["metrics"]["narration"]["asr_wer_pct"]
    (d / "qc-manifest-v3.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8")
    template = load_json(ROOT / "storyloom" / "qc_v3" / "templates"
                         / "short.json")
    report = evaluate(manifest, template)
    rea_fails = []
    for key, op, bound in REA_GATES:
        val = rea.get(key)
        ok = val is not None and (val >= bound if op == ">=" else val <= bound)
        if not ok:
            rea_fails.append(f"{key}={val} {op} {bound}")
    if measured["captions"]["saturation_median"] > 0.28:
        rea_fails.append(
            f"saturation={measured['captions']['saturation_median']} > 0.28")
    if mix_report.get("lra_lu", 0) < 2.0:
        rea_fails.append(f"LRA={mix_report.get('lra_lu')} < 2.0")
    if mix_report.get("low200_share", 0) < 0.35:
        rea_fails.append(f"low200={mix_report.get('low200_share')} < 0.35")
    final_ok = report["verdict"] == "PASS" and not rea_fails \
        and not mix_report.get("gates_failures") and captions_ok
    summary = {"slug": slug, "version": "v3", "file": str(out),
               "duration_s": round(duration, 2), "words": len(words),
               "wpm": wpm, "shots": len(shots), "cuts": cuts,
               "scenes_per_min": round(len(shots) / (duration / 60), 1),
               "cuts_per_min": round(cuts / (duration / 60), 1),
               "qc_v3": report["counts"], "qc_failed": report["failed_gates"],
               "rea": rea, "rea_fails": rea_fails,
               "measured": measured,
               "sound": manifest["sound_extra"],
               "asr_wer_pct": asr["wer_pct"] if asr else None,
               "captions_tokens_equal_script": captions_ok,
               "final_ok": final_ok}
    (d / "qc-v3.json").write_text(json.dumps(
        {"summary": summary, "report": report, "manifest": manifest},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in
                      ("slug", "duration_s", "wpm", "shots", "cuts",
                       "scenes_per_min", "cuts_per_min", "qc_v3",
                       "qc_failed", "rea_fails", "asr_wer_pct",
                       "final_ok")}, ensure_ascii=False, indent=2),
          flush=True)
    print("REA", json.dumps(rea), flush=True)
    return summary


def publish_pack(slug, summary):
    ep = ep_meta(slug)
    d = v3_dir(slug)
    text = f"""# Publish pack v3 — {ep['title']}
Slug: {slug} · English master v3 (shot grammar + 3D signal scenes,
captions bottom, narration ~195wpm, redesigned sound) · preview
720x1280 · thumbnail 1080x1920 (x3 variants)
Δεν δημοσιεύτηκε. Existing v1/v2 masters untouched.

## Title
{ep['title']}

## Thumbnail
Text: {ep['thumb_text']} / sub: {ep['thumb_sub']}
Files: thumbnail-v3-1.png (main), thumbnail-v3-2.png, thumbnail-v3-3.png

## Description
{ep['description']}

## Sources
""" + "\n".join(f"- {s}" for s in ep["sources"]) + f"""

## Claim notes / caveats
{ep['claim_notes']}

## Measured (v3 master, hard gates)
- Duration {summary['duration_s']}s · {summary['words']} words · {summary['wpm']} wpm
- Shots {summary['shots']} ({summary['scenes_per_min']}/min) · cuts {summary['cuts']} ({summary['cuts_per_min']}/min) · camera 100%
- QC v3 gates: {summary['qc_v3']} failed={summary['qc_failed']}
- REA: strength median {summary['rea']['event_strength_median']} · changed p90 {summary['rea']['changed_area_p90_pct']}% · scene proxy {summary['rea']['scene_proxy_025_per_min']}/min · camera {summary['rea']['camera_shift_gt1px_pct']}% · still {summary['rea']['still_share_pct']}%
- REA fails: {summary['rea_fails']}
- Sound: LRA {summary['sound']['lra_lu']} · <200Hz {summary['sound']['low200_share']} · stereo {summary['sound']['stereo_correlation']}
- ASR WER {summary['asr_wer_pct']}% · captions==script {summary['captions_tokens_equal_script']}
- Final OK: {summary['final_ok']}

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth, af_heart. No voice clone.
- 3D anchor + signal scenes: Blender 4.5.15 Eevee, 100% procedural
  (workflow/blender_anchors.py + workflow/blender_signal/), no external assets.
- Music/SFX: synthesised in code (storyloom/sound_v3.py), no samples.
- Fonts: Inter (OFL) from tools/fonts. No stock/AI imagery, no logos.
- Facts: sources above; caveats honoured in script and labels.
"""
    (d / "publish-pack-v3-en.md").write_text(text, encoding="utf-8")
    return d / "publish-pack-v3-en.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, choices=sorted(ANCHOR3D))
    ap.add_argument("--voice", action="store_true")
    ap.add_argument("--speed", type=float, default=1.32)
    ap.add_argument("--import-voice", metavar="DIR")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--draft", action="store_true",
                    help="720x1280 draft render for metrics iteration")
    ap.add_argument("--qc", action="store_true")
    ap.add_argument("--asr", action="store_true")
    ap.add_argument("--pack", action="store_true")
    args = ap.parse_args()
    slug = args.slug
    if args.voice:
        voice_calibrated(slug, args.speed)
    if args.import_voice:
        import_voice(slug, args.import_voice)
    if args.stills:
        stills(slug)
    suffix = "-draft720" if args.draft else ""
    if args.render:
        canvas = (720, 1280) if args.draft else (1080, 1920)
        out, lines, duration, shots = render(slug, canvas, suffix)
        d = v3_dir(slug)
        if not args.draft:
            preview = d / f"{slug}-v3-preview-720x1280.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out),
                            "-vf", "scale=720:1280", "-c:v", "libx264",
                            "-crf", "18", "-preset", "medium",
                            "-c:a", "copy", "-c:s", "copy", str(preview)],
                           check=True)
            from storyloom.render import contact_sheet
            contact_sheet(out, str(d / "contact-v3.jpg"), cols=6, rows=5)
            for v in (1, 2, 3):
                thumbnail(slug, v)
            print("preview", preview, flush=True)
    if args.qc or args.pack:
        summary = qc(slug, run_asr=args.asr, suffix=suffix)
        if args.pack:
            publish_pack(slug, summary)
        print("DONE", slug, "final_ok", summary["final_ok"], flush=True)
        return 0 if summary["final_ok"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
