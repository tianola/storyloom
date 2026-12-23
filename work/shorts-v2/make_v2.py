# -*- coding: utf-8 -*-
"""Storyloom shorts v2 (gaps closure 19/12/2026): hybrid Blender 3D anchor
+ word-locked captions/labels/hero/finish, all final gates mandatory.

Hybrid decision (measured, blender-3d README): full Blender sequence at
32 samples + raytracing costs 90-150 min/video; the anchor's own timeline
is 90 frames (closed -> exploded -> hidden, micro-animation). v2 renders
that 90-frame anchor sequence once per anchor (32spp+RT, Scheduled Task)
and time-warps it onto the episode's word timings: explode progress is
bound to trigger words, micro-animation ping-pongs in holds, captions /
labels / hero numbers / finish.py grade are composited per frame in the
core. Same anchor visual at anchor beats, word-lock unchanged.

Existing masters are never touched: everything lands in work/<slug>-v2/.

Usage (PC):
  .venv\\Scripts\\python.exe work\\shorts-v2\\make_v2.py --slug wifi-sensing --voice --speed 1.37
  .venv\\Scripts\\python.exe work\\shorts-v2\\make_v2.py --slug qr-car-factories --import-expert DIR
  .venv\\Scripts\\python.exe work\\shorts-v2\\make_v2.py --slug wifi-sensing --stills
  .venv\\Scripts\\python.exe work\\shorts-v2\\make_v2.py --slug wifi-sensing --render
  .venv\\Scripts\\python.exe work\\shorts-v2\\make_v2.py --slug wifi-sensing --qc --asr
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "work" / "shorts-next4"))

VOICE = "af_heart"
SR = 24000
TAIL_S = 0.7
ANCHOR3D = {"wifi-sensing": "router", "gps-blue-dot": "gps",
            "radar-candy": "radar", "first-webcam-coffee": "webcam",
            "qr-car-factories": "qr"}
# Wi-Fi storyboard predates hero numbers; these are the on-screen heroes
# the v2 renderer actually draws (labels already carry the numbers).
WIFI_HERO = {"L13": "24 regions", "L14": "3 TX + 3 RX", "L19": "802.11bf"}
WIFI_EP = {
    "slug": "wifi-sensing", "title": "Your Router Can Sense You",
    "thumb_text": "NO CAMERA", "thumb_sub": "IT STILL SENSES MOVEMENT",
    "thumb_line": 12, "theme": "dark_room",
    "description": ("Your router has no camera. It can still notice you "
                    "moving.\n\nWi-Fi signals bounce off walls, furniture "
                    "and people, and receivers measure those reflections "
                    "as channel state information (CSI). In lab systems "
                    "even breathing changes the pattern; some home "
                    "gateways already turn it into motion alerts. "
                    "Researchers at MIT turned radio reflections into a "
                    "walking skeleton through a wall, and at Carnegie "
                    "Mellon Wi-Fi signals mapped 24 body regions. That "
                    "was a controlled lab, not your living room — but in "
                    "September 2025 sensing became an official IEEE "
                    "standard. The camera was never the only way to watch "
                    "a room. Check whether motion sensing is enabled on "
                    "your gateway.\n\n#WiFi #Privacy #Technology #IEEE "
                    "#SmartHome #Shorts"),
    "sources": ["https://ieeexplore.ieee.org/document/11184214",
                "https://www.csail.mit.edu/news/artificial-intelligence-senses-people-through-walls",
                "https://arxiv.org/html/2301.00250",
                "https://www.rogers.com/support/home-security/how-to-use-wifi-based-motion-sensing",
                "https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935107"],
    "claim_notes": ("Lab systems, not home routers filming you; motion "
                    "sensing is opt-in/off by default on home gateways. "
                    "Skeleton/24-region results are controlled-lab "
                    "research (MIT RF-Pose, CMU DensePose From WiFi)."),
}


def ep_meta(slug):
    if slug == "wifi-sensing":
        return dict(WIFI_EP)
    from episodes import EPISODES
    return next(e for e in EPISODES if e["slug"] == slug)


def src_dir(slug):
    return ROOT / "work" / slug


def v2_dir(slug):
    return ROOT / "work" / f"{slug}-v2"


def load_board(slug):
    return json.loads((src_dir(slug) / "storyboard.json")
                      .read_text(encoding="utf-8"))


# v2 script synonym swaps for words base.en ASR repeatedly loses at
# 211+ wpm (measured, Gap 3): same claim, clearer word. v1 script and
# masters untouched; trigger word updated when it was the swapped word.
SCRIPT_OVERRIDES = {
    ("radar-candy", "L04"): ("Magnetrons generated the high-frequency waves "
                             "powering vital Allied radar equipment.", None),
    ("radar-candy", "L09"): ("An egg test splashed a colleague, confirming "
                             "the effect.", "splashed"),
    ("radar-candy", "L11"): ("Its title sounded simple: Method of Treating "
                             "Foodstuffs.", None),
    ("radar-candy", "L13"): ("Radaranges sold from nineteen forty-seven "
                             "stood almost six feet.", None),
    ("radar-candy", "L22"): ("It sold for four hundred ninety-five dollars "
                             "at its debut.", None),
    ("radar-candy", "L25"): ("The Library of Congress notes no source "
                             "named it.", None),
    ("radar-candy", "L27"): ("Radar scanned skies; its tube came to heat "
                             "dinner.", None),
    ("qr-car-factories", "L22"): ("Payments, tickets, and car papers moved "
                                  "inside the square.", None),
    ("qr-car-factories", "L28"): ("The factory shortcut became the "
                                  "internet's smallest entrance today.",
                                  "entrance"),
    ("first-webcam-coffee", "L20"): ("That ordinariness was exactly the "
                                     "breakthrough hiding in plain sight.",
                                     None),
    ("qr-car-factories", "L24"): ("Phones became scanners, and every "
                                  "surface became an interface.", None),
    ("radar-candy", "L15"): ("Diners, not homes, were their realistic "
                             "first customers then.", "Diners"),
    ("radar-candy", "L08"): ("It popped, proving invisible energy could "
                             "cook food.", None),
    ("qr-car-factories", "L09"): ("It also supported Japanese characters "
                                  "factories actually needed.", "Japanese"),
    ("qr-car-factories", "L10"): ("His code stored information vertically "
                                  "and horizontally at once.", None),
    ("qr-car-factories", "L11"): ("That code could hold about seven "
                                  "thousand characters total.", None),
    ("qr-car-factories", "L12"): ("Quick Response named its main trick: "
                                  "high-speed scanning itself.", None),
    ("qr-car-factories", "L18"): ("Global standardization followed, "
                                  "reaching ISO in two thousand finally.",
                                  None),
    ("qr-car-factories", "L25"): ("But every scan still trusts the person "
                                  "who printed it.", None),
    ("radar-candy", "L12"): ("But the first commercial oven was really no "
                             "kitchen machine.", None),
    ("radar-candy", "L13"): ("Those ovens sold from nineteen forty-seven "
                             "stood almost six feet.", None),
    ("radar-candy", "L14"): ("They came close to seven hundred fifty "
                             "pounds each.", None),
    ("radar-candy", "L15"): ("Diners, not homes, bought them first back "
                             "then.", "Diners"),
}


def board_lines(slug):
    """Storyboard rows normalised: id/text/trigger/label/hero/anchor/
    overlays/cue (Wi-Fi rows predate the next-4 schema)."""
    out = []
    for row in load_board(slug)["lines"]:
        override = SCRIPT_OVERRIDES.get((slug, row["id"]))
        out.append({
            "id": row["id"],
            "text": override[0] if override else row["text_en"],
            "trigger_word": (override[1] if override and override[1]
                             else row.get("trigger_word")
                             or row["word_cue"]["trigger_word"]),
            "label": row.get("label"),
            "hero": row.get("hero") or (WIFI_HERO.get(row["id"])
                             if slug == "wifi-sensing" else None),
            "anchor": row.get("anchor") or ANCHOR3D[slug],
            "overlays": row.get("overlays")
            or [row.get("move_preset", "transform")],
            "cue": row.get("sound_cue") or "pulse",
            "anchor3d": ANCHOR3D[slug],
        })
    return out


# Bed level: 0.55 house; QR/Radar 0.32 measured (bed masking cost
# ~2 WER points on those mixes, 19/12/2026).
BED_VOL = {"qr-car-factories": 0.32, "radar-candy": 0.32}


# ------------------------------------------------------------------ voice
# Per-line spoken forms that won A/B ASR tests (19/12/2026): comma
# prosody recovers the name/word; token count preserved, captions keep
# the script spelling.
SPOKEN_OVERRIDES = {
    ("qr-car-factories", "L03"):
        "In nineteen ninety-four, Dennso, Wave, announced the QR Code.",
    ("qr-car-factories", "L05"):
        "Factory barcodes held only about twenty, alphanumeric, characters then.",
    ("qr-car-factories", "L16"):
        "Dennso, Wave, made specifications, and patents, openly available worldwide.",
    ("radar-candy", "L10"):
        "Spencer filed his first microwave cooking patent, that same year.",
    ("qr-car-factories", "L04"):
        "Engineer Masahiro, Hara, wanted barcodes to carry more information.",
    ("qr-car-factories", "L13"):
        "Dennso, says, it handled two hundred times barcode information.",
    ("qr-car-factories", "L21"):
        "Smartphones, later, turned, scanning into an everyday reflex everywhere.",
    ("qr-car-factories", "L22"):
        "Payments, tickets, and car papers, moved inside, the square.",
    ("radar-candy", "L18"):
        "A home model arrived in nineteen fifty-five, still, bulky.",
    ("radar-candy", "L20"):
        "Smaller Japanese magnetrons, later, made compact ovens practical finally.",
    ("radar-candy", "L03"):
        "Percy Spencer worked on magnetrons for Ray-theon during wartime.",
    # Resume 19/12 09:01 A/B: comma prosody on QR error lines took
    # final-mix ASR 10.44% WARN -> 5.62% PASS (bed 0.32, cand2).
    ("qr-car-factories", "L02"):
        "It, was never ever originally designed for menus, payments, or tickets.",
    ("qr-car-factories", "L06"):
        "Dirt, and stains, also made them difficult to read.",
    ("qr-car-factories", "L07"):
        "Automotive parts needed faster, scanning, in much smaller spaces.",
    ("qr-car-factories", "L09"):
        "It also supported Japanese, characters, factories actually needed.",
    ("qr-car-factories", "L10"):
        "His, code stored information vertically and horizontally at once.",
    ("qr-car-factories", "L15"):
        "Then, contact-lens packages carried it onto, general commercial products.",
    ("qr-car-factories", "L26"):
        "A, menu, payment, or login can hide behind it.",
}


def synth_voice(slug, speed, line_speeds=None, respell=True):
    """Kokoro af_heart + exact duration-tensor marks. Respelling changes
    only the TTS input; marks zip back onto script words (token count
    preserved by storyloom.pronunciation)."""
    import word_marks as wm
    from storyloom.pronunciation import apply_respelling

    lines = board_lines(slug)
    d = v2_dir(slug)
    (d / "vo").mkdir(parents=True, exist_ok=True)
    (d / "script").mkdir(parents=True, exist_ok=True)
    eng = wm.timed_engine(ROOT / "models" / "kokoro" / "kokoro-v1.0.onnx",
                          ROOT / "models" / "kokoro" / "voices-v1.0.bin")
    manifest, marks, cursor, utterances = [], {}, 0, []
    for ln in lines:
        ln_speed = (line_speeds or {}).get(ln["id"], speed)
        spoken_text = SPOKEN_OVERRIDES.get((slug, ln["id"])) or (
            apply_respelling(ln["text"]) if respell else ln["text"])
        assert len(spoken_text.split()) == len(ln["text"].split())
        pcm, spoken = wm.spoken_line(eng, spoken_text, VOICE, ln_speed)
        raw = wm.word_marks(eng, spoken_text, spoken)
        assert len(raw) == len(ln["text"].split()), (ln["id"], raw, ln["text"])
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
        utterances.append({"id": ln["id"], "file": fname, "text": ln["text"],
                           "spoken": spoken_text, "speed": ln_speed})
        marks[ln["id"]] = {"words": word_list}
        cursor += len(pcm)
        print(f"{ln['id']}: {len(pcm)/SR:.2f}s speed={ln_speed}", flush=True)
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
            "voice": VOICE, "speed": speed,
            "line_speed_overrides": line_speeds or {},
            "respellings": respell, "lang": "en", "lines": len(lines),
            "words": words, "interpolated_words": 0,
            "duration_s": round(cursor / SR, 3),
            "wpm_video_incl_0.7s_tail":
                round(words / (cursor / SR + TAIL_S) * 60, 1)}
    (d / "vo" / "word-marks-provenance-en.json").write_text(
        json.dumps(prov, ensure_ascii=False, indent=2), encoding="utf-8")
    write_board(slug)
    print(json.dumps(prov), flush=True)
    return prov


def import_expert(slug, expert_dir):
    """Copy narration-expert v2 voice/timing verbatim into work/<slug>-v2.
    expert_dir holds audio/<slug>-v2/Lxx-en.wav + timing/<slug>-v2/*.json
    (or the already-flattened vo/ layout)."""
    import shutil
    src = Path(expert_dir)
    d = v2_dir(slug)
    (d / "vo").mkdir(parents=True, exist_ok=True)
    (d / "script").mkdir(parents=True, exist_ok=True)
    audio = src / "audio" / f"{slug}-v2"
    timing = src / "timing" / f"{slug}-v2"
    if not audio.is_dir():  # flattened layout
        audio, timing = src / "vo", src / "vo"
    for wav in sorted(audio.glob("L*-en.wav")):
        shutil.copy2(wav, d / "vo" / wav.name)
    for name in ("manifest-en.json", "word_marks-en.json",
                 "word-marks-provenance-en.json"):
        shutil.copy2(timing / name, d / "vo" / name)
    lines = board_lines(slug)
    man = json.loads((d / "vo" / "manifest-en.json").read_text("utf-8"))
    utterances = [{"id": u["id"], "file": u["file"], "text": u["text"]}
                  for u in man["utterances"]]
    (d / "script" / "narration-request-en.json").write_text(json.dumps(
        {"voice": VOICE, "speed": man.get("speed"), "utterances": utterances,
         "source": "narration-speed expert v2, verbatim"},
        ensure_ascii=False, indent=2), encoding="utf-8")
    assert len(lines) == len(utterances)
    write_board(slug)
    print(f"imported expert v2 voice for {slug}: {len(utterances)} lines")


def load_lines(slug):
    """v2 lines with exact word times + trigger binding (0 ambiguous is
    reported, first occurrence binds — same rule as make.py)."""
    d = v2_dir(slug)
    marks = json.loads((d / "vo" / "word_marks-en.json").read_text("utf-8"))
    manifest = json.loads((d / "vo" / "manifest-en.json").read_text("utf-8"))
    offsets = {u["id"]: u["startSample"] / SR for u in manifest["utterances"]}
    lines = []
    for row in board_lines(slug):
        off = offsets[row["id"]]
        words = [(w, off + a, off + b) for w, a, b in marks[row["id"]]["words"]]
        trig = [w for w in words
                if w[0].strip('.,:;?"').lower() == row["trigger_word"].lower()]
        assert trig, (slug, row["id"], row["trigger_word"])
        lines.append({**row, "words": words, "start": words[0][1],
                      "end": words[-1][2], "trigger_at": trig[0][1],
                      "trigger_occurrences": len(trig)})
    return lines, manifest["totalSamples"] / SR


def anchor_state(line_index, n_lines):
    """Storyboard anchor_state per beat: closed -> exploded -> hidden."""
    frac = line_index / max(1, n_lines - 1)
    if frac < 0.12:
        return "closed"
    if frac < 0.62:
        return "exploded"
    if frac < 0.78:
        return "hidden"
    return "exploded"


def write_board(slug):
    lines, voice_dur = load_lines(slug)
    ep = ep_meta(slug)
    board = {"episode": slug, "title": ep["title"], "theme": ep.get("theme"),
             "format": "vertical 1080x1920 master / 720x1280 preview, "
                       "60-90s short, voice-first, v2 hybrid Blender 3D",
             "anchor": f"one Blender 3D anchor ({ANCHOR3D[slug]}) transforms, "
                       "0 hard cuts, accent #d9822b = hidden layer",
             "anchor3d": ANCHOR3D[slug], "lines": []}
    for i, ln in enumerate(lines):
        board["lines"].append({
            "id": ln["id"], "text_en": ln["text"],
            "trigger_word": ln["trigger_word"], "label": ln["label"],
            "hero": ln["hero"], "anchor": ln["anchor"],
            "overlays": ln["overlays"], "sound_cue": ln["cue"],
            "anchor3d": ANCHOR3D[slug],
            "anchor_state": anchor_state(i, len(lines)),
            "word_cue": {"trigger_word": ln["trigger_word"],
                         "rule": "event starts on exact Kokoro "
                                 "duration-tensor mark"},
            "start_s": round(ln["start"], 3), "end_s": round(ln["end"], 3),
            "trigger_at_s": round(ln["trigger_at"], 3)})
    d = v2_dir(slug)
    (d / "storyboard.json").write_text(
        json.dumps(board, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "packaging-en.json").write_text(json.dumps(
        {"title": ep["title"], "thumbnail_text": ep["thumb_text"],
         "thumbnail_sub": ep["thumb_sub"],
         "thumbnail_line": ep["thumb_line"],
         "language": "en", "canvas": [1080, 1920],
         "preview_canvas": [720, 1280], "version": "v2"},
        ensure_ascii=False, indent=2), encoding="utf-8")
    # transcript (REA) + captions (core, lossless) + script text (ASR)
    transcript = {"segments": [{"words": [
        {"w": w, "start": round(a, 3), "end": round(b, 3)}
        for ln in lines for w, a, b in ln["words"]]}]}
    (d / "transcript.json").write_text(
        json.dumps(transcript, ensure_ascii=False, indent=1), encoding="utf-8")
    from storyloom.captions import captions_srt
    captions_srt(lines, d / "captions-en.srt")
    (d / "script" / "script-en.txt").write_text(
        "\n".join(ln["text"] for ln in lines) + "\n", encoding="utf-8")
    return lines, voice_dur


# ----------------------------------------------------------------- render
def _smooth(a, b, t):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)


def explode_progress(t, lines):
    """0 closed -> 1 exploded, bound to trigger words: opens on the 4th
    line's trigger, dips to hidden (0.25) around 68% of the lines,
    reopens for the payoff. Continuous — the anchor never cuts."""
    n = len(lines)
    open_at = lines[min(3, n - 1)]["trigger_at"]
    open_end = lines[min(5, n - 1)]["end"]
    dip_at = lines[int(n * 0.68)]["trigger_at"]
    back_at = lines[int(n * 0.82)]["trigger_at"]
    p = _smooth(open_at, open_end, t)
    p -= 0.75 * _smooth(dip_at, dip_at + 1.1, t)
    p += 0.75 * _smooth(back_at, back_at + 1.1, t)
    return max(0.0, min(1.0, p))


def blender_frame(t, lines):
    """Map episode time to the 90-frame anchor timeline: explode progress
    drives frames 6..62, micro-animation ping-pongs +-5 frames in holds
    (rings/steam/sweep/scanline/camera breathe, never a still)."""
    p = explode_progress(t, lines)
    base = 6 + p * 56
    tri = abs((t / 4.4) % 2 - 1)          # 0..1..0, period 8.8s
    micro = (tri - 0.5) * 10
    return max(1, min(90, int(round(base + micro))))


class HybridScene:
    """Blender anchor frame + captions/label/hero/overlay/finish."""

    def __init__(self, slug, lines, anchor_dir, canvas=(1080, 1920)):
        from storyloom import config as config_mod
        from storyloom.finish import Finisher
        self.slug, self.lines = slug, lines
        self.anchor_dir = Path(anchor_dir)
        self.canvas = canvas
        self.mode = config_mod.mode("short")
        self.fin = Finisher(self.mode.config.get("quality", {}))
        self._cache = {}
        pal = self.mode.palette
        from storyloom.render import _hex
        self.ink = _hex(pal["ink"]); self.muted = _hex(pal["muted"])
        self.accent = _hex(pal["accent_hidden_layer"])

    def _anchor_img(self, frame):
        if frame not in self._cache:
            from PIL import Image, ImageEnhance
            path = self.anchor_dir / f"{ANCHOR3D[self.slug]}_f{frame:03d}.png"
            img = Image.open(path).convert("RGB")
            if img.size != self.canvas:
                img = img.resize(self.canvas, Image.LANCZOS)
            # house grade headroom: Blender AgX exposure left room for
            # finish; 0.87 lands dark-base >=40% on all 5 anchors
            # (measured on expert stills, radar weakest at 41%).
            img = ImageEnhance.Brightness(img).enhance(0.87)
            # measured QC: saturation WARN at 1.04 (wifi 0.541, gps
            # 0.48 vs 0.45 ceiling) + gps black-clip 35.95% (>35):
            # desaturate and lift shadows, dark-base stays >=40%.
            img = ImageEnhance.Color(img).enhance(0.86)
            img = img.point(lambda v: min(255, int(v * 0.94 + 9)))
            if len(self._cache) > 24:
                self._cache.pop(next(iter(self._cache)))
            self._cache[frame] = img
        return self._cache[frame].copy()

    def line_at(self, t):
        cur = self.lines[0]
        for ln in self.lines:
            if t >= ln["start"] - 0.001:
                cur = ln
        return cur

    def frame(self, t, clean=False):
        from PIL import Image, ImageDraw
        from storyloom.finish import ScaledDraw
        from storyloom.moves import progress
        from storyloom.render import _font
        w, h = self.canvas
        img = self._anchor_img(blender_frame(t, self.lines))
        # continuous push-in + parallax pan (nothing ever still)
        zoom = 1.0 + 0.05 * min(1.0, t / 75.0)
        cw, ch = int(w / zoom), int(h / zoom)
        x0 = int((w - cw) / 2 + math.sin(t * 0.35) * w * 0.008)
        y0 = int((h - ch) / 2)
        img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h),
                                                          Image.LANCZOS)
        d = ScaledDraw(ImageDraw.Draw(img, "RGBA"), w / 720.0)
        line = self.line_at(t)
        p = progress(t, line["trigger_at"], 0.45)
        # top scrim for caption/label legibility over bright 3D
        for i in range(28):
            d.rectangle([0, int(h * 0.012 * i), w, int(h * 0.012 * (i + 1))],
                        fill=(5, 5, 6, int(150 * (1 - i / 28))))
        if not clean:
            self._captions(d, w, h, line, t)
            if line.get("label"):
                self._label(d, w, h, line, p)
            if line.get("hero"):
                self._hero(d, w, h, line, p)
            self._overlay_marks(d, w, h, line, t, p)
            if 0 <= t - line["trigger_at"] < 0.25:
                d.rectangle([0, h - 7,
                             int(w * (1 - (t - line["trigger_at"]) / 0.25)), h],
                            fill=self.accent)
        # progress hairline (retention, house style)
        dur = self.lines[-1]["end"] + TAIL_S
        d.rectangle([0, h - 3, int(w * min(1.0, t / dur)), h],
                    fill=(*self.accent, 160))
        return self.fin.finish(img, t, fps=self.mode.fps)

    def _captions(self, d, w, h, line, t):
        from storyloom.render import _font
        shown = [wd for wd in line["words"] if wd[1] <= t][-4:]
        if not shown:
            shown = line["words"][:1]
        size = int(h * 0.040)
        font = _font(size, bold=True)
        widths = [d.textlength(wd[0] + " ", font=font) for wd in shown]
        while sum(widths) > w * 0.92 and size > 18:
            size -= 2; font = _font(size, bold=True)
            widths = [d.textlength(wd[0] + " ", font=font) for wd in shown]
        x = (w - sum(widths)) / 2; y = int(h * 0.045)
        d.rounded_rectangle([x - 18, y - 12, x + sum(widths) + 10,
                             y + size + 22], 14, fill=(10, 10, 10, 205),
                            outline=(255, 255, 255, 34), width=2)
        for wd, wd_w in zip(shown, widths):
            now = wd is shown[-1] and wd[1] <= t
            d.text((x, y), wd[0], font=font,
                   fill=self.ink if now else self.muted)
            if now:
                d.line([(x, y + size + 8), (x + wd_w - 10, y + size + 8)],
                       fill=self.accent, width=6)
            x += wd_w

    def _label(self, d, w, h, line, p):
        from storyloom.render import _font
        if p <= 0:
            return
        text = line["label"]
        size = int(h * 0.026); font = _font(size, bold=True)
        while d.textlength(text, font=font) > w * 0.72 and size > 16:
            size -= 2; font = _font(size, bold=True)
        tw = d.textlength(text, font=font)
        x = int(w * 0.07); y = int(h * 0.115)
        slide = int((1 - p) * 30 * (w / 720.0))
        plate_w = tw + int(w * 0.115)
        d.rounded_rectangle([x - slide + 7, y + 9, x - slide + plate_w + 7,
                             y + int(h * 0.045) + 9], 10,
                            fill=(0, 0, 0, int(150 * p)))
        d.rounded_rectangle([x - slide, y, x - slide + plate_w,
                             y + int(h * 0.045)], 10,
                            fill=(18, 17, 16, int(238 * p)),
                            outline=(*self.accent, int(255 * p)), width=3)
        d.rectangle([x - slide, y, x - slide + int(w * 0.012),
                     y + int(h * 0.045)], fill=(*self.accent, int(255 * p)))
        idx = int(line["id"][1:])
        d.text((x - slide + int(w * 0.026), y + int(h * 0.011)),
               f"{idx:02d}", font=_font(int(h * 0.018), bold=True),
               fill=(*self.accent, int(255 * p)))
        d.text((x - slide + int(w * 0.082), y + int(h * 0.008)), text,
               font=font, fill=(*self.ink, int(255 * p)))

    def _hero(self, d, w, h, line, p):
        from storyloom.render import _font
        if p <= 0:
            return
        text = str(line["hero"])
        size = int(h * 0.058); font = _font(size, bold=True)
        while d.textlength(text, font=font) > w * 0.86 and size > 24:
            size -= 4; font = _font(size, bold=True)
        tw = d.textlength(text, font=font)
        x = (w - tw) / 2; y = int(h * 0.795)
        rise = int((1 - p) * h * 0.02)
        d.rounded_rectangle([x - 34, y - 20 + rise, x + tw + 34,
                             y + size + 26 + rise], 18,
                            fill=(12, 11, 10, int(225 * p)),
                            outline=(*self.accent, int(255 * p)), width=4)
        d.text((x, y + rise), text, font=font,
               fill=(*self.accent, int(255 * p)))

    def _overlay_marks(self, d, w, h, line, t, p):
        """Per-line diagram marks bound to the trigger word: expanding
        accent ring + overlay ticks (count = declared overlays). The
        3D anchor carries the scene; these carry the event."""
        if p <= 0:
            return
        cx, cy = w // 2, int(h * 0.52)
        r = int(w * (0.10 + 0.30 * p))
        alpha = int(190 * (1 - p) + 40)
        d.ellipse([cx - r, cy - int(r * 0.72), cx + r, cy + int(r * 0.72)],
                  outline=(*self.accent, alpha), width=5)
        n = max(1, len(line.get("overlays") or []))
        for i in range(n):
            q = max(0.0, min(1.0, p * (n + 1) - i))
            if q <= 0:
                continue
            x = int(w * (0.14 + 0.72 * (i + 0.5) / n))
            y = int(h * 0.735)
            d.rounded_rectangle([x - 26, y, x + 26, y + int(h * 0.012 * q)],
                                6, fill=(*self.accent, int(235 * q)))


def anchor_dir(slug):
    return ROOT / "work" / "shorts-v2" / "anchors" / ANCHOR3D[slug]


def render(slug, canvas=(1080, 1920)):
    from storyloom.render import _loudnorm_second_pass
    from storyloom.sound import loudnorm_filter
    sys.path.insert(0, str(ROOT / "work" / "shorts-next4"))
    import make as next4  # mix_wav/_cue: same sound system, word-locked

    lines, voice_dur = write_board(slug)
    duration = voice_dur + TAIL_S
    d = v2_dir(slug)
    scene = HybridScene(slug, lines, anchor_dir(slug), canvas)
    frames = b""
    manifest = json.loads((d / "vo" / "manifest-en.json").read_text("utf-8"))
    for u in manifest["utterances"]:
        with wave.open(str(d / "vo" / u["file"]), "rb") as fh:
            frames += fh.readframes(fh.getnframes())
    import numpy as np
    voice_pcm = np.frombuffer(frames, dtype="<i2")
    voice_wav = d / "voice-en.wav"
    with wave.open(str(voice_wav), "wb") as fh:
        fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(SR)
        fh.writeframes(frames)
    mix_lines = [{**ln, "cue": ln["cue"]} for ln in lines]
    bed_wav = next4.mix_wav(d / "bed-en.wav", duration, mix_lines, voice_pcm)
    subs = d / "captions-en.srt"
    out = d / f"{slug}-v2-en.mp4"
    fps = 30
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{canvas[0]}x{canvas[1]}",
           "-r", str(fps), "-i", "-", "-i", str(voice_wav),
           "-i", str(bed_wav), "-i", str(subs),
           "-filter_complex",
           # bed lower than v1 (0.9 -> 0.55) so hits never mask the
           # trigger word (ASR gate, Gap 3; voice EQ/comp measured
           # no WER gain, so voice stays unprocessed).
           f"[1:a]aresample=48000,apad=whole_dur={duration}[voice];"
           f"[2:a]volume={BED_VOL.get(slug, 0.55)}[bed];[voice][bed]amix=inputs=2:duration=first:"
           f"normalize=0,{loudnorm_filter(scene.mode)}[aout]",
           "-map", "0:v", "-map", "[aout]", "-map", "3:s",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
           "-preset", "medium", "-c:a", "aac", "-b:a", "384k",
           "-ar", "48000", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng",
           "-metadata", f"title={ep_meta(slug)['title']}",
           "-t", str(duration), str(out)]
    err_path = d / "ffmpeg-v2.log"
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
    stderr = err_path.read_text("utf-8", "replace")
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg v2 render failed: {stderr[-2000:]}")
    _loudnorm_second_pass(out, scene.mode)
    print(f"rendered {out} {duration:.2f}s", flush=True)
    return out, lines, duration


def stills(slug):
    """v2 stills at beat states for 320px visual check before full render."""
    lines, _ = write_board(slug)
    scene = HybridScene(slug, lines, anchor_dir(slug))
    d = v2_dir(slug); d.mkdir(parents=True, exist_ok=True)
    picks = [("hook", lines[0]["trigger_at"] + 0.3),
             ("open", lines[min(5, len(lines) - 1)]["trigger_at"] + 0.6),
             ("hero", next((ln["trigger_at"] + 0.6 for ln in lines
                            if ln.get("hero")), lines[2]["trigger_at"])),
             ("hidden", lines[int(len(lines) * 0.72)]["trigger_at"] + 0.6),
             ("payoff", lines[-1]["trigger_at"] + 0.6)]
    outs = []
    for name, t in picks:
        img = scene.frame(t)
        p = d / f"still-v2-{name}.png"; img.save(p)
        img.resize((320, 569)).save(d / f"still-v2-{name}-320.png")
        outs.append(str(p)); print("still", p, round(t, 2), flush=True)
    return outs


def thumbnail(slug, variant=1):
    from PIL import ImageDraw
    from storyloom.render import _font
    ep = ep_meta(slug)
    lines, _ = write_board(slug)
    scene = HybridScene(slug, lines, anchor_dir(slug))
    line = lines[min(ep["thumb_line"] - 1, len(lines) - 1)]
    img = scene.frame(line["trigger_at"] + 0.9, clean=True)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(40):
        yy = int(560 * i / 40)
        d.rectangle([0, yy, 1080, yy + 15],
                    fill=(5, 5, 6, int(215 * (1 - i / 40))))
    text = ep["thumb_text"]; sub = ep["thumb_sub"]
    if variant == 2:
        text, sub = sub.split()[0] + " " + sub.split()[-1], text
    if variant == 3:
        line = lines[1]
        img = scene.frame(line["trigger_at"] + 0.9, clean=True)
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(40):
            yy = int(560 * i / 40)
            d.rectangle([0, yy, 1080, yy + 15],
                        fill=(5, 5, 6, int(215 * (1 - i / 40))))
    size = 168; font = _font(size, bold=True)
    while d.textlength(text, font=font) > 1080 * 0.92 and size > 40:
        size -= 6; font = _font(size, bold=True)
    tw = d.textlength(text, font=font); x = (1080 - tw) / 2; y = 138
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
    out = v2_dir(slug) / f"thumbnail-v2-{variant}.png"
    img.save(out)
    return out


# --------------------------------------------------------------------- QC
def qc(slug, run_asr=False):
    """All final gates on the v2 master. FAIL anywhere = not final;
    ASR/narration WARN = not final either (19/12/2026 contract)."""
    from storyloom import config as config_mod
    from storyloom.captions import srt_tokens
    from storyloom.density import audit
    from storyloom.narration_speed import check as narration_check
    from storyloom.narration_speed import thresholds_from_config
    from storyloom.qc import analyze, gate
    from storyloom.three_d_gate import verdict as three_d_verdict
    from storyloom.voice import Word

    lines, voice_dur = write_board(slug)
    d = v2_dir(slug)
    out = d / f"{slug}-v2-en.mp4"
    mode = config_mod.mode("short")
    words = [Word(w, a, b) for ln in lines for w, a, b in ln["words"]]
    measured = analyze(out, words=words, sample_fps=mode.qc["sample_fps"])
    result = gate(measured, mode)
    ep = ep_meta(slug)
    manifest = json.loads((anchor_dir(slug)
                           / f"{ANCHOR3D[slug]}_manifest.json")
                          .read_text(encoding="utf-8"))
    dens = audit(ep, lines, measured, mode="short",
                 three_d_manifest=manifest)
    narration = narration_check(
        [(w.text, w.start, w.end) for w in words], measured["duration_s"],
        thresholds_from_config(config_mod.load_config()))
    still = anchor_dir(slug) / f"{ANCHOR3D[slug]}_f045.png"
    three_d = three_d_verdict(manifest, still, "final")
    script_tokens = [w for ln in lines for w, _, _ in ln["words"]]
    captions_ok = srt_tokens(d / "captions-en.srt") == script_tokens
    asr = None
    if run_asr:
        from storyloom import asr_gate
        cues = asr_gate.parse_srt(d / "captions-en.srt")
        asr = asr_gate.run_gate(
            out, (d / "script" / "script-en.txt").read_text(encoding="utf-8"),
            cues=cues)
        (d / "asr-v2.json").write_text(
            json.dumps(asr, ensure_ascii=False, indent=2), encoding="utf-8")
    gates = {"qc": result["verdict"], "density": dens["verdict"],
             "narration": narration["verdict"],
             "three_d": three_d["verdict"],
             "captions_tokens_equal_script": captions_ok,
             "asr": asr["verdict"] if asr else "NOT_RUN"}
    final_ok = (result["verdict"] != "FAIL" and dens["verdict"] == "PASS"
                and narration["verdict"] == "PASS"
                and three_d["verdict"] == "PASS" and captions_ok
                and (asr is None or asr["verdict"] == "PASS"))
    summary = {"slug": slug, "version": "v2", "title": ep["title"],
               "file": str(out), "duration_s": measured["duration_s"],
               "words": len(words),
               "wpm": narration["measured"]["wpm"],
               "words_first_6s": narration["measured"]["words_first_6s"],
               "words_first_30s": narration["measured"]["words_first_30s"],
               "events": len(measured["motion_events"]),
               "events_per_min": measured["events_per_min"],
               "word_sync": measured["word_sync"],
               "max_still_s": measured["max_still_s"],
               "dark_median_pct": measured["dark_median_pct"],
               "loudness": measured["loudness"], "hook": measured["hook"],
               "gates": gates, "final_ok": final_ok,
               "qc_findings": result["findings"],
               "density_failed_gaps": dens["failed_gaps"],
               "narration_findings": narration["findings"],
               "three_d_metrics": three_d["metrics"],
               "asr_wer_pct": asr["wer_pct"] if asr else None}
    (d / "qc-v2.json").write_text(json.dumps(
        {"summary": summary, "measured": measured, "density": dens,
         "narration": narration, "three_d": three_d},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    return summary


def publish_pack(slug, summary):
    ep = ep_meta(slug)
    d = v2_dir(slug)
    text = f"""# Publish pack v2 — {ep['title']}
Slug: {slug} · English master v2 (hybrid Blender 3D anchor) · preview 720x1280 · thumbnail 1080x1920 (x3 variants)
Δεν δημοσιεύτηκε. Existing v1 master untouched.

## Title
{ep['title']}

## Thumbnail
Text: {ep['thumb_text']} / sub: {ep['thumb_sub']} (complements title, readable 320px)
Files: thumbnail-v2-1.png (main), thumbnail-v2-2.png, thumbnail-v2-3.png

## Description
{ep['description']}

## Sources
""" + "\n".join(f"- {s}" for s in ep["sources"]) + f"""

## Claim notes / caveats
{ep['claim_notes']}

## Measured (v2 master, final gates)
- Duration {summary['duration_s']}s · {summary['words']} words · {summary['wpm']} wpm
- Words first 6s {summary['words_first_6s']} · first 30s {summary['words_first_30s']}
- Motion events {summary['events']} ({summary['events_per_min']}/min) · max still {summary['max_still_s']}s
- Word-sync median {summary['word_sync'].get('median_dist_s')}s · {summary['word_sync'].get('within_0_3_pct')}% within 0.3s
- Loudness {summary['loudness'].get('lufs_i')} LUFS · TP {summary['loudness'].get('true_peak_dbtp')} dBTP
- Gates: QC {summary['gates']['qc']} · density {summary['gates']['density']} · narration {summary['gates']['narration']} · 3D {summary['gates']['three_d']} · captions==script {summary['gates']['captions_tokens_equal_script']} · ASR {summary['gates']['asr']} (WER {summary['asr_wer_pct']}%)
- Final OK: {summary['final_ok']}

## Licence ledger
- Voice: Kokoro-82M (Apache-2.0), local synth, af_heart. No voice clone.
- 3D anchor: Blender 4.5.15 Eevee, 100% procedural (workflow/blender_anchors.py), no external assets.
- Music/SFX: synthesised in code (make.py mix_wav/_cue), no third-party samples.
- Fonts: Inter (OFL) from tools/fonts. No stock/AI imagery, no third-party logos/branding.
- Facts: sources above; caveats honoured in script and on-screen labels.
"""
    (d / "publish-pack-v2-en.md").write_text(text, encoding="utf-8")
    return d / "publish-pack-v2-en.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, choices=sorted(ANCHOR3D))
    ap.add_argument("--voice", action="store_true")
    ap.add_argument("--speed", type=float, default=1.335)
    ap.add_argument("--line-speed", action="append", default=[])
    ap.add_argument("--no-respell", action="store_true")
    ap.add_argument("--import-expert", metavar="DIR")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--qc", action="store_true")
    ap.add_argument("--asr", action="store_true")
    ap.add_argument("--pack", action="store_true")
    args = ap.parse_args()
    slug = args.slug
    if args.voice:
        overrides = {kv.split("=")[0]: float(kv.split("=")[1])
                     for kv in args.line_speed}
        synth_voice(slug, args.speed, overrides,
                    respell=not args.no_respell)
    if args.import_expert:
        import_expert(slug, args.import_expert)
    if args.stills:
        stills(slug)
    if args.render:
        out, lines, _ = render(slug)
        d = v2_dir(slug)
        preview = d / f"{slug}-v2-preview-720x1280.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out),
                        "-vf", "scale=720:1280", "-c:v", "libx264",
                        "-crf", "18", "-preset", "medium",
                        "-c:a", "copy", "-c:s", "copy", str(preview)],
                       check=True)
        from storyloom.render import contact_sheet
        contact_sheet(out, str(d / "contact-v2.jpg"), cols=6, rows=5)
        for v in (1, 2, 3):
            thumbnail(slug, v)
        print("preview", preview, flush=True)
    if args.qc or args.pack:
        summary = qc(slug, run_asr=args.asr)
        if args.pack:
            publish_pack(slug, summary)
        print("DONE", slug, summary["gates"], "final_ok",
              summary["final_ok"], flush=True)
        return 0 if summary["final_ok"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
