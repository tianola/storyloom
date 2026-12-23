"""Anchor-transformation renderer (short-form + smoke beats).

One anchor stays in frame and its hidden layer opens on the word. This is
the short-form backend and the long-form smoke proof; full long-form beats
still render in Blender, obeying the same plan/QC core. Visual identity is
ours: dark base, one accent (#d9822b) meaning the hidden layer. Captions
follow modes.<mode>.caption in config.json: short burns them in at the
bottom, long carries them as a soft stream only.
"""
from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

from . import captions_v3
from .captions import captions_srt
from .finish import Finisher, ScaledDraw, dust_motes, gradient_wall, plaster_texture
from .moves import progress
from .voice import sentences

ROOT = Path(__file__).resolve().parents[1]
_FINISHERS = {}
MAX_PUSH = 0.12


def _finisher(mode):
    key = id(mode.config)
    if key not in _FINISHERS:
        _FINISHERS[key] = Finisher(mode.config.get("quality", {}))
    return _FINISHERS[key]


def _font(size: int, bold: bool = False):
    from PIL import ImageFont

    names = ["InterDisplay-Bold.ttf", "Inter-Bold.ttf"] if bold else ["Inter-Medium.ttf", "Inter-Regular.ttf"]
    for name in names:
        path = ROOT / "tools" / "fonts" / name
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _hex(value: str):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _burned_captions(words, mode):
    """(phrases, layout config) for burned-in captions, or None for a soft-stream mode."""
    cap = mode.config["modes"][mode.name]["caption"]
    if cap["position"] == "soft-stream":
        return None
    cfg = captions_v3.CaptionConfig(
        centre_y_frac=cap["centre_share"], safe_x0=cap["safe_x"][0], safe_x1=cap["safe_x"][1],
        safe_y0=cap["safe_y"][0], safe_y1=cap["safe_y"][1], max_words=cap["max_words_visible"])
    return captions_v3.chunk_phrases(words, cfg), cfg


def _draw_frame(t, plan, mode, canvas, label, count_target, count_at, count_noun="", captions=None):
    from PIL import Image, ImageDraw

    w, h = canvas
    palette = mode.palette
    base, ink, muted, accent = (_hex(palette[k]) for k in
                                ("base_dark", "ink", "muted", "accent_hidden_layer"))
    img = Image.new("RGB", (w, h), base)
    fin = _finisher(mode)
    draw = ScaledDraw(ImageDraw.Draw(img, "RGBA"), w / 720.0)
    # depth, shared core: gradient wall + plaster + dust + parallax floor.
    # Camera drift moves planes at different rates, same as episode scenes.
    cam = math.sin(t * .45) * w * .006
    gradient_wall(draw, w, h, .04, .78, (52, 48, 42), (16, 15, 14),
                  x0=0.02, x1=0.98)
    plaster_texture(draw, w, h, scale=w / 720.0)
    dust_motes(draw, w, h, t, scale=w / 720.0, cam=int(cam * .35))
    horizon = int(h * 0.78)
    for x in range(0, w, max(40, w // 18)):
        xx = x + int(cam * 1.4)
        draw.line([(xx, horizon), (xx + (x - w // 2) // 3, h)], fill=(255, 255, 255, 14), width=1)
    draw.line([(0, horizon), (w, horizon)], fill=(255, 255, 255, 36), width=2)
    # glossy floor reflection streak under the anchor
    draw.polygon([(int(w*.30), horizon), (int(w*.70), horizon),
                  (int(w*.78), h), (int(w*.22), h)], fill=(255, 240, 220, 10))
    # push in to 1.12, then back out at the same speed: a push that stops at
    # the cap leaves the frame still, one without a cap covers the caption
    travel = 2 * MAX_PUSH
    pushed = mode.moves["push_in_per_second"] * t % travel
    scale = 1.0 + min(pushed, travel - pushed)
    aw, ah = int(w * (0.74 if h > w else 0.62) * scale), int(h * (0.40 if h > w else 0.52) * scale)
    ax, ay = (w - aw) // 2 + int(cam), int(h * (0.11 if h > w else 0.16))
    fin.soft_shadow(img, ax + aw // 2, ay + ah + int(h * .02), int(aw * .52),
                    int(h * .018), 130)
    # anchor: document/server cabinet, three depth layers, rim light
    draw.rounded_rectangle([ax + 14, ay + 18, ax + aw + 14, ay + ah + 18], radius=18,
                           fill=(0, 0, 0, 160))
    draw.rounded_rectangle([ax, ay, ax + aw, ay + ah], radius=18,
                           fill=(32, 31, 29), outline=(120, 115, 105), width=3)
    rows = 5
    events = plan.events
    opened = sum(1 for e in events if e.at <= t)
    for i in range(rows):
        ry = ay + int(ah * (0.08 + i * 0.17))
        rh = int(ah * 0.12)
        draw.rounded_rectangle([ax + int(aw * 0.07), ry, ax + int(aw * 0.93), ry + rh],
                               radius=8, fill=(44, 43, 40), outline=(90, 86, 80), width=2)
        # page lines inside each drawer
        for j in range(3):
            ly = ry + int(rh * (0.25 + j * 0.25))
            draw.line([(ax + int(aw * 0.12), ly), (ax + int(aw * (0.55 + 0.1 * ((i + j) % 3))), ly)],
                      fill=(150, 145, 135, 160), width=max(2, h // 360))
        draw.ellipse([ax + int(aw * 0.86), ry + rh // 3, ax + int(aw * 0.86) + 10, ry + rh // 3 + 10],
                     fill=accent if i < opened % (rows + 1) else (90, 86, 80))
    # hidden layer: accent panel slides out on the count-up event, word-locked
    if count_at is not None:
        p = progress(t, count_at, sum(mode.moves["enter_seconds"]) / 2,
                     tuple(mode.moves["enter_easing_bezier"]))
        if p > 0:
            pw = int(aw * 0.86 * p)
            py = ay + ah + int(h * 0.025)
            draw.rounded_rectangle([ax + int(aw * 0.07), py, ax + int(aw * 0.07) + pw,
                                    py + int(h * 0.075)], radius=12, fill=accent)
            if p > 0.55 and count_target:
                cp = progress(t, count_at, sum(mode.moves["count_up_seconds"]) / 2)
                value = int(count_target * cp)
                text = f"{value:,} {count_noun}".rstrip()
                size = max(22, int(h * 0.034))
                font = _font(size, bold=True)
                while draw.textlength(text, font=font) > pw - int(aw * 0.08) and size > 14:
                    size -= 2
                    font = _font(size, bold=True)
                draw.text((ax + int(aw * 0.12), py + int(h * 0.018)), text,
                          font=font, fill=(20, 16, 10))
    fin.foreground(img, cam=cam, alpha=130)
    # label pin: place/time stamp, pinned top-left of anchor
    if label:
        font = _font(max(18, int(h * 0.024)), bold=True)
        tw = draw.textlength(label, font=font)
        lx, ly = ax, ay - int(h * 0.055)
        draw.rounded_rectangle([lx, ly, lx + tw + 28, ly + int(h * 0.042)], radius=8,
                               fill=(20, 19, 18), outline=accent, width=2)
        draw.text((lx + 14, ly + int(h * 0.008)), label, font=font, fill=ink)
        draw.line([(lx + 20, ly + int(h * 0.042)), (ax + int(aw * 0.2), ay)], fill=accent, width=3)
    # event pulse: a thin accent tick at the bottom on each declared event
    for e in events:
        if 0 <= t - e.at < 0.25:
            draw.rectangle([0, h - 6, int(w * (1 - (t - e.at) / 0.25)), h], fill=accent)
    img = fin.finish(img, t, fps=mode.fps)
    if captions:
        phrases, cfg = captions
        phrase = captions_v3.active_phrase(phrases, t)
        if phrase:
            img, _ = captions_v3.render_caption(img, phrase, t, cfg)
    return img


def _bed_wav(path, duration, sample_rate=48000):
    import numpy as np

    t = np.arange(int(duration * sample_rate)) / sample_rate
    swell = 0.7 + 0.3 * np.sin(2 * math.pi * 0.05 * t)
    tone = (np.sin(2 * math.pi * 55 * t) + 0.6 * np.sin(2 * math.pi * 82.5 * t)
            + 0.4 * np.sin(2 * math.pi * 110 * t)) / 2
    audio = (tone * swell * 0.05 * 32767).astype("<i2")
    stereo = np.repeat(audio[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(sample_rate)
        fh.writeframes(stereo.tobytes())


def render_smoke(out, words, plan, mode, duration=None, voice_wav=None, voice_offset=0.0,
                 label="", count_target=None, count_at=None, count_noun="",
                 canvas=None, language="eng"):
    """Render one beat. Voice slice (real narration) + synth bed, loudnorm
    template applied in the encode, words as a soft caption stream; measure
    the result with storyloom.qc."""
    from .sound import loudnorm_filter

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas = canvas or mode.canvas
    fps = mode.fps
    duration = duration or (words[-1].end + 0.6 if words else 10.0)
    frames = int(duration * fps)
    bed = out.with_suffix(".bed.wav")
    _bed_wav(bed, duration)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{canvas[0]}x{canvas[1]}", "-r", str(fps), "-i", "-"]
    if voice_wav:
        cmd += ["-ss", str(voice_offset), "-t", str(duration), "-i", str(voice_wav)]
    cmd += ["-i", str(bed)]
    srt = out.with_suffix(".srt")
    subtitles = []
    if words:
        captions_srt([{"words": s.words} for s in sentences(words)], srt)
        cmd += ["-i", str(srt)]
        subtitles = ["-map", f"{3 if voice_wav else 2}:s", "-c:s", "mov_text",
                     "-metadata:s:s:0", f"language={language}"]
    if voice_wav:
        audio = (f"[1:a]aresample=48000,apad=whole_dur={duration}[voice];"
                 f"[2:a]volume=0.8[bed];[voice][bed]amix=inputs=2:duration=first:normalize=0,"
                 f"{loudnorm_filter(mode)}[aout]")
    else:
        audio = f"[1:a]{loudnorm_filter(mode)}[aout]"
    cmd += ["-filter_complex", audio, "-map", "0:v", "-map", "[aout]", *subtitles,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(duration), str(out)]
    captions = _burned_captions(words, mode)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for i in range(frames):
            frame = _draw_frame(i / fps, plan, mode, canvas, label, count_target, count_at,
                                count_noun, captions)
            proc.stdin.write(frame.tobytes())
    except BrokenPipeError:
        pass    # ffmpeg exited early; its own message is raised below
    finally:
        try:
            proc.stdin.close()
        except BrokenPipeError:
            pass
    stderr = proc.stderr.read().decode("utf-8", "replace")
    proc.wait()
    bed.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg smoke render failed: {stderr[-2000:]}")
    _loudnorm_second_pass(out, mode)
    return out


def _loudnorm_second_pass(out: Path, mode) -> None:
    """Single-pass loudnorm on a short clip lands ~1 LU off and AAC pushes
    true peak over the ceiling (measured: -14.9 LUFS, -0.99 dBTP). Measure,
    then re-encode audio only, linear, with TP headroom for the encoder."""
    import json as _json
    import re as _re

    proc = subprocess.run(["ffmpeg", "-i", str(out), "-af", "loudnorm=print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True)
    match = _re.search(r'\{\s*"input_i".*?\}', proc.stderr, _re.S)
    if not match:
        return
    m = _json.loads(match.group(0))
    s = mode.sound
    filt = (f"loudnorm=I={s['lufs_integrated']}:TP={s['true_peak_max_dbtp'] - 0.5}"
            f":LRA={s['lra_target'][1]}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true")
    tmp = out.with_suffix(".norm.mp4")
    # map ALL streams: video + soft captions copy through, only audio is
    # re-encoded (dropping the subtitle stream here failed final QC once)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-map", "0",
                    "-c", "copy", "-af", filt, "-c:a", "aac", "-b:a", "384k",
                    "-ar", "48000", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(out)


def contact_sheet(video, out, cols=5, rows=3):
    """Visual gate artifact: evenly spaced frames, looked at by a human/agent."""
    from PIL import Image

    from .qc import probe

    duration = probe(video)["duration_s"]
    thumbs = []
    for i in range(cols * rows):
        t = duration * (i + 0.5) / (cols * rows)
        png = Path(out).with_suffix(f".f{i}.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=320:-2", str(png)], check=True)
        thumbs.append(Image.open(png).convert("RGB"))
        png.unlink(missing_ok=True)
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (cols * tw, rows * th), (10, 10, 10))
    for i, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out, quality=88)
    return out
