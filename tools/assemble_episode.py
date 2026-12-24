"""Assemble one episode from its rendered visuals and its narration audio.

The film is named by `--episode`, the way `qc_episode.py` has always named it: nothing in this
file knows which episode exists. What is on screen comes from the episode's own `shots.json`, and
where each layer's clips live comes from `workflow/episode.py`, so the next episode — archival
shots included — is assembled by pointing this at its directory rather than by editing this file.
An episode that owed an edit to `tools/` to get its own shots is an episode that quietly inherited
the previous film's, because the person running the build is rarely the person who wrote the map.

Usage:
    python tools/assemble_episode.py --episode work/episode-artemis-ii
    python tools/assemble_episode.py --episode work/episode-artemis-ii --shot-lengths-only
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import archive_ingest
from compose.graph import concat_list
import look_pass
import loudness
import music_bed
import audio_finish
import captions
import sound_design

from storyloom import sound_pack, sound_v3  # noqa: E402
from workflow.capabilities import REFUSED, stage_report  # noqa: E402
from workflow.config import style_contract  # noqa: E402
from workflow.episode import (  # noqa: E402
    archive_sources, cut_path, full_audio_path, full_audio_with_bed_path, graded_path,
    lang_suffix, manifest_path, master, music_bed_path, render_dir, require_coverage, resolve,
    segments_dir, shot_lengths_path, shot_parts, shots, shots_path, vo_dir,
)

# The delivery spec is the contract's, not this file's: qc_episode.py judges the master against
# the same numbers, so the mux and the gate cannot disagree about what "finished" means.
CONTRACT = style_contract(PROJECT_ROOT)
AUDIO = CONTRACT["audio"]

# How far past the last word the bed runs. The narration is the clock the visuals are cut to, so
# the bed has to overrun it — see add_music_bed.
BED_TAIL_S = 5.0

# The canvas is the contract's too, for the same reason the audio spec is: the beats are rendered
# by a different process, and if this file typed its own number the two would drift and the
# scale+pad below would quietly downscale the expensive layer. `DESIGN_WIDTH` is the one literal
# that stays here — it is the width the card geometry was drawn against, not a delivery size.
CANVAS = CONTRACT["canvas"]
DESIGN_WIDTH = 640
FPS = CANVAS["fps"]
WIDTH = CANVAS["width"]
HEIGHT = CANVAS["height"]
SCALE = WIDTH / DESIGN_WIDTH
BG_COLOR = (6, 8, 26)
GOLD = (212, 168, 67)
AMBER = (255, 179, 71)
CYAN = (95, 212, 255)
WHITE = (255, 255, 255)

# Two ways a layer's clips can be named: after the *shot* they belong to, which is what the
# renderers and the archive ingest are handed a length for, or after the single *utterance* they are
# drawn for, which is what a card is — one clip per sentence, timed in this run by that sentence's
# own samples. The exemption in `write_shot_lengths` and the filename in `visual_for` used to be two
# separate `== "cards"` tests, which is how a layer could end up cut by one rule and timed by
# another: an archival shot sliced per beat but left out of the length table renders a black frame,
# and a card aggregated into it hands the rhythm gate a beat that no camera move ever was.
PER_UTTERANCE_CLIPS = ("cards",)


def clip_stem(kind, uid, name):
    """The base name of the clip one utterance is cut from, without the extension."""
    return f"card-{uid}" if kind in PER_UTTERANCE_CLIPS else name


def narration_seconds(manifest, shot_map):
    """Seconds of narration sitting on each beat name, in the order the film speaks them.

    The one computation behind two answers: `shot_lengths.json` publishes it as whole seconds for
    the renderers, and the archive ingest needs the same number as a still's screen time. Measured
    on the manifest's own `sampleRate` for the reason `narration_rate` documents.
    """
    rate = narration_rate(manifest)
    seconds = {}
    for u in manifest["utterances"]:
        entry = shot_map.get(u["id"])
        if not entry:
            continue
        # a split line (archive establishing, then a 3D beat) sizes each part
        # by the seconds it is actually on screen, not the whole line
        for kind, name, secs in shot_parts(entry, u["samples"] / rate):
            if kind in PER_UTTERANCE_CLIPS:
                continue
            seconds[name] = seconds.get(name, 0.0) + (secs or 0.0)
    return seconds


def load_manifest(episode, lang="en"):
    with open(manifest_path(episode, lang), encoding="utf-8") as f:
        return json.load(f)


def narration_rate(manifest) -> int:
    """Samples per second of the narration this episode ships — the divisor of every cut.

    `qc_episode.py` already reads `sampleRate` off the manifest; this file carried its own 24000,
    so the assembler and the gate held two answers to one question. Narration produced at any other
    rate would then land every beat long while the gate, using the manifest, still called the
    master clean. The rate is a fact about the audio, not about the tool.
    """
    return int(manifest["sampleRate"])


def file_print(path):
    """Name, size and modification time of a file: enough to tell a cached product from a stale one."""
    p = Path(path)
    st = p.stat()
    return f"{p.resolve()}|{st.st_size}|{st.st_mtime_ns}"


def concat_audio(episode, manifest, lang="en"):
    """Concatenate all utterance WAVs into one file.

    The file is reused only when it was made from these very utterance files: an episode whose
    narration was re-synthesised keeps the ids u001..., and reusing on existence alone ships the
    old voice under the new pictures (it happened: a rewrite assembled with the previous cut's audio).
    """
    print("Concatenating audio...", flush=True)
    audio_dir = vo_dir(episode)
    audio_path = full_audio_path(episode, lang)
    stamp_path = audio_path.with_suffix(".stamp")
    stamp = "\n".join(file_print(audio_dir / u["file"]) for u in manifest["utterances"])
    if audio_path.exists() and stamp_path.exists() and stamp_path.read_text(encoding="utf-8") == stamp:
        return audio_path

    list_file = audio_dir / "concat-list.txt"
    # UTF-8 with quotes escaped (compose.concat_list): the OS default code page and a bare '...'
    # broke on a Greek folder name or an apostrophe in the path
    list_file.write_text(concat_list(audio_dir / u["file"] for u in manifest["utterances"]), encoding="utf-8")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy",
        str(audio_path),
    ], capture_output=True, check=True)
    stamp_path.write_text(stamp, encoding="utf-8")
    print(f"  Audio: {audio_path}", flush=True)
    return audio_path


def add_music_bed(voice_path, bed_path, mixed_path, drops=()):
    """Lay the generated bed under the narration and hand back the track for the mux.

    The bed is synthesised rather than sourced: anything that ships inside the master has to be
    Apache-2.0, and the free music libraries are not (see tools/music_bed.py). It is written
    `BED_TAIL_S` past the last word so no part of the narration is uncovered, and its outro closes
    at the last word rather than at the end of that file — a fade parked in the discarded tail is
    a fade nobody hears, and the episode would stop the music at full level.

    The mix is then cut back to the narration, because `loudnorm` integrates over the whole file:
    a music-only tail inside the audio `mux_final` measures drags that measurement down (~2 LU on
    a short fixture) and the delivery gain gets built for a length the master never reaches.
    """
    print("Adding the music bed...", flush=True)
    voice_duration = probe_duration(voice_path)
    music_bed.write_bed(bed_path, voice_duration + BED_TAIL_S, fade_end_s=voice_duration, drops=drops)
    uncut = Path(mixed_path).with_name(f"{Path(mixed_path).stem}-uncut.wav")
    music_bed.mix_under(voice_path, bed_path, uncut)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(uncut),
        "-t", f"{voice_duration:.3f}",
        "-c:a", "pcm_s16le",
        str(mixed_path),
    ], check=True)
    uncut.unlink()
    print(f"  Bed: {bed_path} at {voice_duration + BED_TAIL_S:.1f}s under a "
          f"{voice_duration:.1f}s narration", flush=True)
    print(f"  Mixed audio: {mixed_path}", flush=True)
    return Path(mixed_path)


def lay_sound(episode, manifest, table, voice_path, args, lang, length=None):
    """The finished voice with music and effects around it -> the track for the mux.

    From the sound pack, in stereo at 48 kHz, whatever the voice was recorded at; an episode pinned to
    its older synthesised track (`sound_design.audio_source`) goes through the bed it was approved with."""
    pack = sound_design.audio_source(episode) == "pack"
    report = {}
    if pack:
        sound_pack.require()
    if not args.no_finish:
        print("Finishing the narration (levels, level rides, transitions)...", flush=True)
        voice_path, report = audio_finish.finish_voice(episode, manifest, table, sound=not pack, lang=lang)
    if length is not None:
        voice_path = pad_audio(voice_path, length)
    mixed_path = full_audio_with_bed_path(episode, lang)
    if not pack:
        return add_music_bed(voice_path, music_bed_path(episode), mixed_path,
                             drops=report.get("_sound", {}).get("music_drops", ()))
    voice, rate = sound_v3.read_wav(voice_path)
    voice = sound_v3.resample_to(voice, rate)
    events = sound_design.plan_events(episode, lang)
    cues = sound_design.pack_cues(events)
    sections = sound_design.music_sections(episode, len(voice) / sound_pack.SR, lang)
    mixed = sound_pack.mix_film(voice, sections, cues, CONTRACT["audio"]["sound_pack"]["music"]["pause_lift_db"],
                                sound_design.music_drops(events))
    sound_v3.write_wav(mixed_path, mixed)
    log = episode / "qc" / f"sound{lang_suffix(lang)}.json"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps({"music": sections, "effects": cues}, indent=1), encoding="utf-8")
    print(f"  Sound: {len(sections)} music sections, {len(cues)} effects ({log.relative_to(episode)})", flush=True)
    return mixed_path


def _fade(colour, a):
    """Blend a card colour in from the background, for staged reveals."""
    a = max(0.0, min(1.0, a))
    return tuple(int(round(bg + (c - bg) * a)) for c, bg in zip(colour, BG_COLOR))


def _ramp(t, start, end):
    if end <= start:
        return 1.0 if t >= end else 0.0
    return max(0.0, min(1.0, (t - start) / (end - start)))


def _scan_band(axis, lo, hi, colour, peak_alpha):
    """A translucent light band across the frame, brightest in the middle of the travel.

    The house motion device for flat artwork: a still card or a sparse diagram has nothing to
    dolly or zoom, and a move that only shifts thin strokes measures as a photograph. A wide
    soft band crossing the frame changes a lot of area per second, which is what the gate's
    motion score actually responds to. manim gets the same idea as `scan_sweep`
    """
    span = hi - lo
    if span <= 1:
        return None
    pos = np.arange(WIDTH if axis == "x" else HEIGHT, dtype=np.float64)
    inside = (pos > lo) & (pos < hi)
    d = np.clip((pos - lo) / span, 0.0, 1.0)
    profile = np.where(inside, np.cos((d - 0.5) * math.pi) ** 2, 0.0)
    alpha = (profile * peak_alpha).astype(np.uint8)
    arr = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = colour
    if axis == "x":
        arr[..., 3] = alpha[None, :]
    else:
        arr[..., 3] = alpha[:, None]
    return Image.fromarray(arr, "RGBA")


def _overlay(img, band):
    if band is None:
        return img
    return Image.alpha_composite(img.convert("RGBA"), band).convert("RGB")


def _card_font(face, size):
    """The house face from workflow/style.json (Inter, shipped in tools/fonts), so a card looks the
    same on every machine. It used to ask the OS for "arial.ttf", which exists only on Windows:
    anywhere else the cards fell back to Pillow's tiny bitmap font."""
    fonts = CONTRACT.get("graphics", {}).get("fonts", {})
    path = PROJECT_ROOT / fonts.get(face, f"tools/fonts/Inter-{face.capitalize()}.ttf")
    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.load_default(size)


def card_frame(entry, t, duration_s):
    """One frame of an animated card.

    A card that is a still image is a photograph with narration over it, and the episode gate
    measures it as one (0.62-0.67 on Artemis II, against a grain floor of 0.62). Two devices
    keep it alive: content arrives in stages, and one soft band of light crosses the frame over
    the shot — the same scan sweep the manim diagrams use
    changing, and a card is mostly empty background, so a zoom or a pan would not do it.

    The band travels one band-height past the frame on each side, so it enters and leaves
    instead of parking against an edge. Both ends of that travel are the score's weak points:
    a band clamped flat against the bottom has one moving edge instead of two and measured
    1.20 against the 1.3 still bound. The last 2.5-3.0 s are a deliberate settle, well inside
    the 10 s static limit the rule is actually about.
    """
    kind = entry[1]
    title = entry[2] if len(entry) > 2 else ""
    subtitle = entry[3] if len(entry) > 3 else ""
    if kind not in ("bar-chart", "process"):
        raise ValueError(f"no animated card for kind {kind!r}; a still card fails the gate")

    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    def s(px):
        # Every number below is a proportion of the 640x360 canvas the cards were
        # designed on, not an absolute pixel count.
        return int(round(px * SCALE))

    font_title = _card_font("bold", s(28))
    font_sub = _card_font("regular", s(18))

    y_center = HEIGHT // 2
    border = s(40)
    edge = CYAN if kind == "process" else GOLD
    head = CYAN if kind == "process" else AMBER
    a_frame = _ramp(t, 0.0, 1.0)
    draw.rectangle([(border, border), (WIDTH - border, HEIGHT - border)],
                   outline=_fade(edge, a_frame), width=max(1, s(2)))
    sweep_end = duration_s - (2.5 if kind == "bar-chart" else 3.0)

    if kind == "bar-chart":
        bbox = draw.textbbox((0, 0), title, font=font_title)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) // 2, s(60)), title, fill=_fade(head, a_frame),
                  font=font_title)
        if subtitle:
            parts = subtitle.split(" | ")
            bar_y = y_center - s(10)
            bar_w = (WIDTH - s(160)) // max(len(parts), 1)
            grow_end = max(sweep_end, 3.0)
            for i, part in enumerate(parts):
                x = s(80) + i * bar_w
                full_h = s(40) + (len(parts) - i) * s(15)
                p = _ramp(t, 1.0 + i * 0.9, grow_end)
                h = int(full_h * p)
                if h > 0:
                    draw.rectangle([(x, bar_y - h), (x + bar_w - s(10), bar_y)], fill=GOLD)
                la = _ramp(p, 0.7, 1.0)
                if la > 0:
                    bbox2 = draw.textbbox((0, 0), part, font=font_sub)
                    pw = bbox2[2] - bbox2[0]
                    draw.text((x + (bar_w - s(10) - pw) // 2, bar_y + s(5)), part,
                              fill=_fade(WHITE, la), font=font_sub)
        p = _ramp(t, 0.5, sweep_end)
        if p > 0:
            half = s(90)
            cx = int(-half + p * (WIDTH + 2 * half))
            img = _overlay(img, _scan_band("x", cx - half, cx + half,
                                           (255, 255, 255), 48))

    else:  # process: a validation pass reads the card top to bottom
        bbox = draw.textbbox((0, 0), title, font=font_title)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) // 2, y_center - s(50)), title, fill=_fade(head, a_frame),
                  font=font_title)
        sa = _ramp(t, 1.2, 2.0)
        if subtitle and sa > 0:
            for i, part in enumerate(subtitle.split(" | ")):
                bbox2 = draw.textbbox((0, 0), part, font=font_sub)
                sw = bbox2[2] - bbox2[0]
                draw.text(((WIDTH - sw) // 2, y_center + s(5) + i * s(28)), part,
                          fill=_fade(WHITE, sa), font=font_sub)
        p = _ramp(t, 1.0, sweep_end)
        if p > 0:
            # The pass leaves a faint validated tint behind it and a soft light band at its
            # leading edge. The band travels one band-height past the card's bottom so the
            # settled frame is clean; stopping it at the border clamps the band flat and
            # leaves one moving edge instead of two, which measured 1.20 against the 1.3 bound.
            half = s(90)
            cy = int(-half + p * (HEIGHT + 2 * half))
            fill = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            y1 = max(border, min(HEIGHT - border, cy))
            if y1 > border:
                ImageDraw.Draw(fill).rectangle(
                    [(border, border), (WIDTH - border, y1)], fill=(95, 212, 255, 22))
            img = _overlay(_overlay(img, fill),
                           _scan_band("y", cy - half, cy + half, (255, 255, 255), 60))

    return img


def make_scene_card_clip(entry, output_path, duration_s):
    """Render an animated card straight into an mp4, one raw frame per tick."""
    frames = int(round(duration_s * FPS))
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
         str(output_path)],
        stdin=subprocess.PIPE)
    for f in range(frames):
        proc.stdin.write(card_frame(entry, f / FPS, duration_s).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed while encoding {output_path}")
    return output_path


def make_scene_card(entry, output_path, duration_s=10.0):
    """The card's settled final frame, for anything that wants a still of it."""
    card_frame(entry, duration_s, duration_s).save(str(output_path))
    return output_path


# The twelve animation principles (Disney's, via the Instagram review), as a checklist for
# card and title motion. The documentary tone stays subtle: squash is a bar settling, not a
# cartoon bounce; exaggeration is a clear beat, not a gag. Each principle names what to look
# for in the frames, not a number to hit.
ANIMATION_PRINCIPLES = [
    {"name": "squash and stretch", "note": "a bar or element settles with a slight give, never a rigid stop"},
    {"name": "anticipation", "note": "a small move precedes the main one, so the viewer is ready for it"},
    {"name": "staging", "note": "one idea is on screen at a time; the frame never competes with itself"},
    {"name": "straight ahead and pose to pose", "note": "key states are planned first, the in-between is eased"},
    {"name": "follow through and overlapping action", "note": "parts stop at slightly different times, like the sweep leaving after the content"},
    {"name": "slow in and slow out", "note": "every move eases at both ends; nothing starts or stops dead"},
    {"name": "arcs", "note": "a travelling element follows a curved path where a straight one would read as mechanical"},
    {"name": "secondary action", "note": "a small supporting move (the sweep, the tint) backs the main reveal"},
    {"name": "timing", "note": "the reveal lands on the word that names it, not before or after"},
    {"name": "exaggeration", "note": "the important change is clear enough to read at a glance, and no clearer"},
    {"name": "solid drawing", "note": "the settled frame is a clean, legible composition on its own"},
    {"name": "appeal", "note": "the card is worth looking at: one focal point, room to breathe"},
]


def _frame_pixels(entry, t, duration_s):
    """One card frame as a float array, for measuring motion instead of claiming it."""
    return np.asarray(card_frame(entry, t, duration_s), dtype=np.float64)


def _changed_share(frame):
    """Share of pixels that differ from the background colour by more than a hair."""
    bg = np.asarray(BG_COLOR, dtype=np.float64)
    return float((np.abs(frame - bg).max(axis=2) > 10).mean())


def motion_checklist(entry, duration_s):
    """Motion-carry checks for one animated card, measured on its own frames.

    Motion carries, it does not cut: an element grows from its origin and returns to it, and
    nothing just appears. Returns {"principles": [the twelve names], "checks": {name: bool},
    "passed": bool}. The checks are:
      starts_from_rest: the first frame is the bare background, no content at full strength
      grows_from_origin: content arrives in stages, more of the frame is lit mid-clip than early
      eases_not_snaps: a frame halfway through the reveal is between the start and the settled frame
      returns_and_settles: the last half second is the settled frame, the sweep has left
    """
    if duration_s <= 0:
        raise ValueError("a card needs a positive duration")
    first = _frame_pixels(entry, 0.0, duration_s)
    early = _frame_pixels(entry, min(1.0, duration_s * 0.1), duration_s)
    mid = _frame_pixels(entry, duration_s * 0.5, duration_s)
    settled = _frame_pixels(entry, duration_s, duration_s)
    late = _frame_pixels(entry, max(0.0, duration_s - 0.5), duration_s)
    checks = {
        "starts_from_rest": bool(np.abs(first - np.asarray(BG_COLOR)).max() == 0),
        "grows_from_origin": _changed_share(mid) > _changed_share(early),
        "eases_not_snaps": bool(np.abs(mid - first).mean() > 0 and np.abs(mid - settled).mean() > 0),
        "returns_and_settles": bool(np.array_equal(late, settled)),
    }
    return {"principles": [p["name"] for p in ANIMATION_PRINCIPLES], "checks": checks,
            "passed": all(checks.values())}


# ---------------------------------------------------------------- motion carry

# A cut carries motion when the motion on one side of it continues, or starts, on the other:
# the incoming shot is travelling, the beat is a transform beat (the view change is the motion),
# or an action, a label or a cast move lands within a second after the cut. A cut with none
# of those is a dead cut: two still frames with narration over them, the slideshow the film
# sounded like before the sound design existed. A travel beat has no internal cuts at all —
# one continuous move is the motion — and a beat's opening carries when the beat starts with
# a travelling shot, a transform beat, or an action, label or cast move in its first 1.5 s.
MOTION_CARRY_WINDOW_S = 1.0
MOTION_CARRY_OPENING_S = 1.5


def _beat_shots(spec, seconds, catalog, words):
    """The resolved shots of one beat: its explicit shots, else the house default for its cut."""
    from workflow import storyboard as timing
    shots = spec.get("shots")
    if shots:
        return timing.shot_starts(shots, seconds, list(words))
    scene = (catalog or {}).get(spec.get("scene"), {})
    return timing.shot_starts(
        timing.default_shots(scene.get("views") or ["wide", "close"], scene.get("anchors", []),
                             seconds, spec.get("cut", "travel")),
        seconds, list(words))


def _cast_window(cast, seconds, words, spans):
    """(start, end) seconds a cast member is on screen, the way the builder places them:
    its `span`, its `shot`'s bounds, else the first shot's bounds. An act outside that
    window is keyframed but never seen, so it must not count as motion."""
    from workflow import storyboard as timing
    if "span" in cast:
        try:
            t0 = timing.when(cast["span"][0], seconds, list(words), default=0.0)
            t1 = timing.when(cast["span"][1], seconds, list(words), default=seconds)
        except ValueError:
            return (0.0, seconds)
        return (max(0.0, t0), min(seconds, t1))
    if "shot" in cast and spans:
        return spans[min(int(cast["shot"]), len(spans) - 1)]
    if spans:
        return spans[0]
    return (0.0, seconds)


def _motion_at(spec, seconds, words, t, window, spans, speaking=None):
    """True when motion lands at or just after `t`: an action, a label or a cast act
    (a moment), or motion that is already running at `t` — a cast member walking or
    hopping across its visible window, or an on-screen speaker mid-line (its mouth moves
    for the whole line). A cast act counts only inside the cast member's on-screen window:
    the builder shows an actor only during its shot or span, so an act keyframed while the
    actor is hidden is motion nobody sees. Blinks do not count: the builder blinks every
    actor by default, so counting them would make every cast beat pass for free."""
    from workflow import storyboard as timing
    moments = []
    intervals = [tuple(iv) for iv in (speaking or [])]
    for item in list(spec.get("actions") or []) + list(spec.get("labels") or []):
        try:
            at = timing.when(item.get("at"), seconds, list(words), default=None)
        except ValueError:
            at = None
        if at is not None:
            moments.append(at)
    for cast in spec.get("cast") or []:
        lo, hi = _cast_window(cast, seconds, words, spans)
        if cast.get("walk") or cast.get("hop"):
            intervals.append((lo, hi))
        for act in cast.get("acts") or []:
            try:
                at = timing.when(act.get("at"), seconds, list(words), default=None)
            except ValueError:
                at = None
            if at is not None and lo - 1e-6 <= at <= hi + 1e-6:
                moments.append(at)
    if any(t - 1e-6 <= m <= t + window for m in moments):
        return True
    return any(lo - 1e-6 <= t <= hi + 1e-6 or t - 1e-6 <= lo <= t + window
               for lo, hi in intervals)


def _shot_moves(shot, duration):
    """True when the camera itself moves during this resolved shot, the way the builder
    moves it (`camera_plan.drift_amount`): a travel always moves; a held shot moves only
    on a deliberate push or pull of at least 2.5 s. The house drift is ambient breathing,
    not motion that carries a cut — it restarts at every shot and would make every held
    cut pass for free — and a locked or sub-2.5 s shot does not move at all."""
    if "to" in shot:
        return True
    return shot.get("move") in ("push", "pull") and duration >= 2.5


def motion_carry_findings(board, lengths, words_by_beat=None, mouths_by_beat=None):
    """Motion-carry findings for a storyboard: one entry per internal cut and per beat opening.

    -> [{"beat", "cut_at", "carried", "reason"}]. `cut_at` is None for a beat with no internal
    cut (one continuous travel) and 0.0 for a beat opening. A finding with carried False is a
    dead cut: the picture stops moving there. The gate is honest because it can fail — a steady
    beat whose cuts land on nothing, or a travel beat that opens on a held view, both fail it.
    A cast act counts as motion only while its actor is on screen (its span, its shot, else
    the first shot), the way the builder places cast: an act keyframed while the actor is
    hidden is motion nobody sees. Motion that runs rather than lands — a cast member walking
    or hopping across its visible window, an on-screen speaker mid-line (mouth_timing.json,
    `mouths_by_beat`) — carries any cut it covers. Voiceover does not count: a line only
    counts when its speaker is on screen in that beat.
    """
    from workflow import storyboard as timing
    catalog = timing.load_catalog()
    beats = (board.get("beats") or {}) if isinstance(board, dict) else {}
    words_by_beat = words_by_beat or {}
    mouths_by_beat = mouths_by_beat or {}
    findings = []
    for name, spec in beats.items():
        seconds = float(lengths.get(name) or 0)
        if seconds <= 0:
            continue
        words = words_by_beat.get(name, [])
        shots = _beat_shots(spec, seconds, catalog, words)
        cut = spec.get("cut", "travel")
        starts = [s["start"] for s in shots]
        spans = list(zip(starts, starts[1:] + [seconds]))
        on_screen = {c.get("speaker") for c in spec.get("cast") or [] if c.get("speaker")}
        speaking = [(float(l["start"]), float(l["end"]))
                    for l in mouths_by_beat.get(name, [])
                    if l.get("speaker") in on_screen and l.get("start") is not None
                    and l.get("end") is not None]
        if len(shots) <= 1 and not (shots and "to" in shots[0]):
            # One held shot for the whole beat: it is alive only if the camera moves in it
            # (a push or pull) or the beat declares motion in it (an action, a label, a cast
            # move, a speaking mouth). A held shot with nothing declared is a still with
            # narration over it — the defect this gate exists for. The house drift does not
            # count: it is ambient breathing, not motion that carries.
            alive = (_shot_moves(shots[0], seconds)
                     if shots else False) or _motion_at(spec, seconds, words, 0.0, seconds, spans, speaking)
            findings.append({"beat": name, "cut_at": None, "carried": alive,
                             "reason": ("a held shot, but an action, label or cast move lands "
                                        "in it" if alive else
                                        "a held shot with no travel, no action and no cut: "
                                        "the picture does not move for the whole beat")})
            continue
        if len(shots) == 1:
            findings.append({"beat": name, "cut_at": None, "carried": True,
                             "reason": "one continuous travelling move, no internal cut"})
        for i, shot in enumerate(shots):
            if i == 0:
                continue
            t = starts[i]
            carried, reason = False, ""
            if cut in ("transform", "montage") and shot.get("view") != shots[i - 1].get("view"):
                carried, reason = True, "transform cut: the view changes, the change is the motion"
            elif _shot_moves(shot, spans[i][1] - spans[i][0]):
                carried, reason = True, ("the incoming shot is travelling" if "to" in shot else
                                         "the incoming shot pushes or pulls")
            elif _motion_at(spec, seconds, words, t, MOTION_CARRY_WINDOW_S, spans, speaking):
                carried, reason = True, "an action, label or cast move lands within a second after the cut"
            else:
                reason = ("dead cut: the incoming shot holds still and nothing lands within "
                          f"{MOTION_CARRY_WINDOW_S:.0f} s after it")
            findings.append({"beat": name, "cut_at": round(t, 3), "carried": carried, "reason": reason})
        opening = (cut in ("transform", "montage") or (shots and _shot_moves(shots[0], spans[0][1] - spans[0][0]))
                   or _motion_at(spec, seconds, words, 0.0, MOTION_CARRY_OPENING_S, spans, speaking))
        findings.append({"beat": name, "cut_at": 0.0,
                         "carried": bool(opening),
                         "reason": ("the beat opens with motion" if opening else
                                    "dead opening: the beat starts on a held view and nothing "
                                    f"moves in its first 1.5 s")})
    return findings


def motion_carry_report(board, lengths, words_by_beat=None, mouths_by_beat=None):
    """-> {"beats", "cuts", "dead_cuts": [...], "passed"}: the motion-carry gate, as a verdict."""
    findings = motion_carry_findings(board, lengths, words_by_beat, mouths_by_beat)
    dead = [f for f in findings if not f["carried"]]
    return {"beats": len((board.get("beats") or {}) if isinstance(board, dict) else {}),
            "cuts": len([f for f in findings if f["cut_at"]]),
            "dead_cuts": dead, "passed": not dead}


def motion_carry_from_cut(cut, words_by_beat=None, board=None, mouths_by_beat=None):
    """The motion-carry gate for a cut-list (v6) episode, read off its resolved cut.

    A cut-list episode's storyboard.json is legacy data: the cut is what the assembler
    reads, so the gate reads it too. Beat shots come from `cutlist.beat_shots` (the
    renderer's own per-beat shots, on the beat's clock) and beat lengths from
    `cutlist.beat_spans`. The cut a beat is read with is inferred the way
    `workflow/storyboard.py:cut_of` infers it for a hand-cut board — several short shots
    with changing views read as a transform beat, a travel covering most of the beat reads as
    travel — because a cut carries no cut key of its own. Overlays arriving on a beat
    count as labels arriving: something appearing is motion. Actions and labels from a
    storyboard, when one is given, are read alongside the overlays. `mouths_by_beat` is
    keyed by the cut's beat names (map storyboard mouth timing onto the cut's beats by
    their shared lines first — the two name the beats differently).
    Returns the same report shape as `motion_carry_report`.
    """
    from edit import cutlist
    from workflow import storyboard as timing
    spans = cutlist.beat_spans(cut)
    shots = cutlist.beat_shots(cut)
    words_by_beat = words_by_beat or {}
    board_beats = (board.get("beats") or {}) if isinstance(board, dict) else {}
    synth = {"beats": {}}
    for name, entries in shots.items():
        span = spans.get(name) or {}
        seconds = float((span.get("end") or 0) - (span.get("origin") or 0))
        if seconds <= 0:
            continue
        starts = [e["start"] for e in entries]
        ends = starts[1:] + [seconds]
        held = max((e - s for s, e, e2 in zip(starts, ends, entries) if "to" in e2), default=0.0)
        ordered = sorted(e - s for s, e in zip(starts, ends))
        if len(ordered) >= 4 and ordered[len(ordered) // 2] <= max(timing.TRANSFORM_LENGTHS):
            cut_kind = "transform"
        elif held >= 0.6 * seconds:
            cut_kind = "travel"
        else:
            cut_kind = "travel"
        labels = []
        for s in cut["shots"]:
            if s["source"].get("kind") != "3d" or s["source"].get("name") != name:
                continue
            origin = span.get("origin") or 0.0
            for o in s.get("overlays", []):
                labels.append({"text": str(o.get("graphic", "overlay")), "anchor": "centre",
                               "at": max(0.0, float(o["start"]) - origin)})
        spec = {"scene": "document", "cut": cut_kind, "shots": entries,
                "labels": labels + list((board_beats.get(name) or {}).get("labels") or []),
                "actions": list((board_beats.get(name) or {}).get("actions") or []),
                "cast": list((board_beats.get(name) or {}).get("cast") or [])}
        synth["beats"][name] = spec
    lengths = {name: float((spans[name]["end"] - spans[name]["origin"]))
               for name in synth["beats"] if name in spans}
    return motion_carry_report(synth, lengths, words_by_beat, mouths_by_beat)


def generate_cards(episode, manifest, shot_map, lang="en"):
    """Render every card as a clip sized to the utterance it plays under."""
    print("Generating scene cards...", flush=True)
    cards_dir = render_dir(episode, "cards", CONTRACT, lang)
    cards_dir.mkdir(parents=True, exist_ok=True)
    rate = narration_rate(manifest)

    seen = set()
    for u in manifest["utterances"]:
        uid = u["id"]
        entry = shot_map.get(uid)
        if entry and entry[0] == "cards":
            clip_name = f"{clip_stem(entry[0], uid, entry[1])}.mp4"
            if clip_name not in seen:
                make_scene_card_clip(entry, cards_dir / clip_name, u["samples"] / rate)
                seen.add(clip_name)

    print(f"  Generated {len(seen)} animated scene cards", flush=True)


def ingest_archive(episode, manifest, shot_map, contract, root=PROJECT_ROOT, lang="en"):
    """Produce every archival shot's canvas-shaped clip before anything is cut from it.

    Called next to `generate_cards`, so that all four layers exist before `build_segments` starts
    slicing: that function refuses a shot with no source rather than printing a warning, which is
    decision D-043, so an ingest left to be remembered by the operator turns a whole episode build
    into a crash at the ninety-minute mark instead of a refusal at the ninth.

    **What screen time an archival clip gets, and why.** Two different questions, and the contract
    answers each somewhere else:

      *form: clip* — the ingest is given none. `archive_ingest.ingest_clip` has no duration
      parameter for a clip on purpose: `retime_to_natural` and `period_motion` decide how source
      frames map onto canvas seconds, so trimming the output by a wall-clock number would leave the
      finished quotation no longer the `in_timecode → out_timecode` span the rights row documents,
      and `rights.quotation_ceiling_rule` measures the fair-use ceiling on exactly that span. The
      source file under `assets/archive/` is the quotation, already cut to it when it was fetched.

      *form: still* — the ingest is given the narration over the shot. A still has no length of its
      own, and `still_filter` refuses to guess one because the pan's rate is capped against
      `camera.max_deg_per_second` per second of screen time. The number the cut will actually spend
      is `narration_seconds()`, the same computation that publishes `shot_lengths.json`, so the move
      is sized for the shot it plays in: a still shorter than its sentence freezes on its last frame
      — the dead still `archive_motion.stills_never_dead` names — while a longer one is sliced back
      by the segment build. The record's own `seconds` therefore does not win, and the file on disk
      is left as its author wrote it.

    Nothing here enforces `archive_rhythm.max_archival_shot_seconds`: the gate measures that on
    `shot_lengths.json` (#148), and a second enforcement point in the cutter is one more place for
    the bound to disagree with itself. Clips already on disk are not re-ingested — caching is how
    this pipeline survives a re-run — and the return value is the list of what was made now.
    """
    sources = archive_sources(episode, contract, lang)
    if not sources:
        return []
    seconds = narration_seconds(manifest, shot_map)
    missing = [name for name, entry in sources.items() if not entry["clip"].is_file()]
    if not missing:
        print(f"Ingesting the archive: {len(sources)} clips already on disk, nothing to do",
              flush=True)
        return []

    print(f"Ingesting {len(missing)} archival shot(s) of {len(sources)}...", flush=True)
    made = []
    for name in sorted(missing):
        entry = sources[name]
        record = dict(entry["record"])
        if record.get("form") == "still":
            record["seconds"] = seconds[name]
        entry["clip"].parent.mkdir(parents=True, exist_ok=True)
        archive_ingest.ingest_clip(entry["source"], entry["clip"], record=record,
                                   licence_row=entry["licence"], contract=contract, root=root,
                                   card=True)
        print(f"  {name}: {entry['source'].name} -> {entry['clip']}", flush=True)
        made.append(entry["clip"])
    return made


def visual_for(episode, uid, entry, contract, lang="en"):
    """The source clip an utterance is cut from, or a refusal naming the shot that has none.

    Each layer keeps its own directory, and the archival layer's is contract data rather than a
    literal here — a rename in `style.json` moves the render, the ingest and this reader together.
    The name inside it comes from `clip_stem`: cards are per-utterance (`card-uNNN`) because the
    clip is drawn for one sentence, every other layer per shot name because the clip is one beat
    sliced across the sentences that play over it. A card whose animation is still a still image
    falls back to the PNG so the old artwork keeps assembling; the archival layer gets no such
    fallback, because `ingest_clip` turns even a `form: still` source into a moving mp4 and one
    code path over the layer is what keeps the segment builder from needing to know which kinds
    came from a photograph.
    """
    kind, name = entry[0], entry[1]
    directory = render_dir(episode, kind, contract, lang)
    clip = directory / f"{clip_stem(kind, uid, name)}.mp4"
    if clip.is_file():
        return clip
    if kind in PER_UTTERANCE_CLIPS:
        still = directory / f"{clip_stem(kind, uid, name)}.png"
        if still.is_file():
            return still
    raise ValueError(
        f"{uid} is cut onto {kind} shot {name!r}, but {directory} holds no clip for it; "
        "render it (python tools/rollout_render.py) or reassign the shot before assembling")


def write_shot_lengths(episode, manifest, shot_map, lang="en"):
    """Publish how much narration sits on each beat, for the renderers to size to.

    A beat is one continuous camera move, so it has to run as long as every utterance that
    plays over it summed together; a 5 s beat under a 15 s sentence gets looped and the move
    restarts mid-word. The Blender script cannot import this module (its Python has no PIL),
    so the numbers travel as a file rather than as a call.

    The layers that owe an entry are `layers(contract)` minus `PER_UTTERANCE_CLIPS`, and that is
    the whole rule rather than a list of exemptions grown one `if` at a time: a layer whose clips
    come from something outside this run — a Blender beat, a manim scene, forty seconds of Apollo
    footage — has to be told how long to be, and it is the film's beat timing here that tells it,
    the same table the rhythm gate measures `max_archival_shot_seconds` against. Only a layer drawn
    inside this run at the exact length of its own sentence already knows, and an aggregated number
    for it would describe a beat that never existed. And this writes only the lengths — `shots.json`
    is the authoring the assembler reads, so publishing a copy of the read back over it would let a
    run overwrite somebody's shot list with its own reading of it.
    """
    seconds = narration_seconds(manifest, shot_map)
    path = shot_lengths_path(episode, lang)
    path.write_text(json.dumps({k: int(np.ceil(v)) for k, v in seconds.items()},
                               indent=1), encoding="utf-8")
    print(f"  Wrote {len(seconds)} shot lengths to {path}", flush=True)
    return path


def _cut_slice(visual_path, start, frames, out_path):
    """One slice of one visual clip, exactly `frames` long at the canvas size."""
    ext = visual_path.suffix.lower()
    vf = (f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
          f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2")
    if ext == ".png":
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(visual_path),
            "-frames:v", str(frames), "-vf", vf,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "ultrafast", "-crf", "23", "-r", str(FPS), str(out_path),
        ], capture_output=True, check=True)
    elif ext == ".mp4":
        # Each utterance takes the next slice of its beat instead of replaying it from
        # frame 0: two sentences over one shot are two halves of one camera move, and
        # restarting the move at every sentence boundary is the rewind the episode
        # reads as motion graphics. A short source loops only when the narration asks for
        # more screen time; cloning its last frame would turn archival motion into a still.
        src_dur = probe_duration(visual_path)
        duration_s = frames / FPS
        overrun = start + duration_s - src_dur
        if overrun > 0:
            input_args = ["-stream_loop", "-1", "-i", str(visual_path), "-ss", f"{start:.3f}"]
        else:
            input_args = ["-ss", f"{start:.3f}", "-i", str(visual_path)]
        subprocess.run([
            "ffmpeg", "-y", *input_args, "-frames:v", str(frames), "-vf", vf,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "ultrafast", "-crf", "23", "-r", str(FPS), "-an", str(out_path),
        ], capture_output=True, check=True)


def build_segments(episode, manifest, shot_map, lang="en"):
    """Build individual video segments for each utterance.

    A split entry (archive establishing for its first seconds, then a 3D
    beat) is cut as sub-slices concatenated into the one utterance segment,
    so the film clock and segment list are unchanged.
    """
    print("Building video segments...", flush=True)
    seg_dir = segments_dir(episode, lang)
    seg_dir.mkdir(parents=True, exist_ok=True)
    consumed = {}
    rate = narration_rate(manifest)
    # a cached segment is reused only if it was cut from the same file, at the same slice and length:
    # ids are reused across rewrites, so existence alone would splice the previous cut's pictures in
    stamps_path = seg_dir / "stamps.json"
    try:
        stamps = json.loads(stamps_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stamps = {}

    clock = 0                         # the film clock in samples, for manifests without start/end
    for u in manifest["utterances"]:
        uid = u["id"]
        duration_s = u["samples"] / rate
        # Frames come from the line's place on the film clock, not from its own length: cutting
        # each segment with -t rounds it to whole frames on its own, and 127 roundings drifted
        # the picture 0.14 s behind the voice by the first minute and 0.65 s by the tenth
        # (measured 2026-11-18 on ask-chatgpt against the storyboard's known cuts).
        begin = u.get("startSample", clock)
        clock = u.get("endSample", begin + u["samples"])
        frames = round(clock / rate * FPS) - round(begin / rate * FPS)
        seg_path = seg_dir / f"{uid}.mp4"
        parts = shot_parts(shot_map[uid], duration_s)
        # frame counts per part by cumulative rounding, so parts sum to the segment
        part_frames, acc = [], 0.0
        for _kind, _name, secs in parts:
            acc += secs or 0.0
            part_frames.append(round(acc / duration_s * frames) - sum(part_frames))
        slices = []
        for (kind, name, secs), pframes in zip(parts, part_frames):
            visual_path = visual_for(episode, uid, (kind, name), CONTRACT, lang)
            # The cursor advances whether or not this segment is already cached: a cached slice
            # still occupies its span of the beat, and skipping the bookkeeping would hand every
            # later utterance the first slice again.
            start = None
            if visual_path.suffix.lower() == ".mp4":
                start = consumed.get(str(visual_path), 0.0)
                consumed[str(visual_path)] = start + (secs or duration_s)
            slices.append((visual_path, start or 0.0, pframes))
        key = "|".join(f"{file_print(v)}|{st:.3f}|{fr}f" for v, st, fr in slices) + f"|{duration_s:.4f}"
        if seg_path.exists() and stamps.get(uid) == key:
            continue
        stamps.pop(uid, None)
        if len(slices) == 1:
            _cut_slice(slices[0][0], slices[0][1], slices[0][2], seg_path)
        else:
            sub_paths = []
            for i, (visual_path, start, pframes) in enumerate(slices):
                sub = seg_dir / f"{uid}.part{i + 1}.mp4"
                _cut_slice(visual_path, start, pframes, sub)
                sub_paths.append(sub)
            list_file = seg_dir / f"{uid}.parts.txt"
            list_file.write_text(concat_list(sub_paths), encoding="utf-8")
            subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
                            "-c", "copy", str(seg_path)], capture_output=True, check=True)
        stamps[uid] = key
        stamps_path.write_text(json.dumps(stamps, indent=0), encoding="utf-8")

    print(f"  Built {len(manifest['utterances'])} segments", flush=True)


def concat_segments(episode, manifest, lang="en"):
    """Concatenate all segments into one video (no audio)."""
    print("Concatenating segments...", flush=True)
    seg_dir = segments_dir(episode, lang)
    video_only = episode / "video-only.mp4"

    list_file = episode / "segment-list.txt"
    list_file.write_text(concat_list(seg_dir / f"{u['id']}.mp4" for u in manifest["utterances"]), encoding="utf-8")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy",
        str(video_only),
    ], capture_output=True, check=True)
    print(f"  Video: {video_only}", flush=True)
    return video_only


def mux_final(episode, video_path, audio_path, output=None, captions_path=None, lang="en"):
    """Combine video and audio into the final episode, at the contract's loudness and rate.

    The video is copied, never re-encoded: the grade already happened in `look_pass`, and a
    second x264 pass would only cost quality and an hour. Everything here is an audio decision.
    """
    print("Muxing final episode...", flush=True)
    output = Path(output) if output else master(episode, lang)
    measured = loudness.measure(audio_path)
    print(f"  Narration measures {measured['input_i']} LUFS, {measured['input_tp']} dBFS true peak; "
          f"target {AUDIO['integrated_lufs_target']} LUFS", flush=True)
    inputs = ["-i", str(video_path), "-i", str(audio_path)]
    maps, subs = [], []
    if captions_path:
        # a soft subtitle stream: players offer it, nothing is burned into the picture
        inputs += ["-i", str(captions_path)]
        maps = ["-map", "0:v", "-map", "1:a", "-map", "2:0"]
        subs = ["-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    subprocess.run([
        "ffmpeg", "-y", *inputs, *maps,
        "-filter:a", loudness.loudnorm_filter(measured),
        "-ac", str(AUDIO["channels_min"]),
        "-c:v", "copy", "-c:a", "aac", *subs,
        "-b:a", AUDIO["aac_bitrate"],
        "-shortest",
        "-movflags", "+faststart",
        str(output),
    ], capture_output=True, check=True)

    size_mb = output.stat().st_size / 1024 / 1024
    print(f"\n  FINAL: {output} ({size_mb:.1f} MB)", flush=True)
    return output


def probe_duration(path):
    """Get duration of a media file in seconds."""
    result = subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ], capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def verify(episode, manifest, output=None, lang="en"):
    """Verify the final episode."""
    print("\n=== Verification ===", flush=True)
    output = Path(output) if output else master(episode, lang)
    audio_dur = probe_duration(full_audio_path(episode, lang))
    episode_dur = probe_duration(output)
    expected_dur = manifest["totalSamples"] / narration_rate(manifest)

    print(f"  Expected duration: {expected_dur:.1f}s", flush=True)
    print(f"  Audio duration:    {audio_dur:.1f}s", flush=True)
    print(f"  Episode duration:  {episode_dur:.1f}s", flush=True)

    if abs(episode_dur - expected_dur) < 2.0:
        print("  Duration: OK", flush=True)
    else:
        print(f"  Duration: MISMATCH (delta={episode_dur - expected_dur:.1f}s)", flush=True)

    print(f"  Output: {output}", flush=True)


def edit_mode(episode, lang="en"):
    """"cut" when the episode is cut from a cut list (cut[-en].json), "legacy" when from shots[-en].json.

    The legacy path is the code that has always cut the older films, left as it was: an episode
    without a cut list assembles byte for byte as before, and `tools/edit/legacy.py` is the bridge
    that lets the newer tools read those films as cut lists anyway.
    """
    return "cut" if cut_path(episode, lang).is_file() else "legacy"


def pad_audio(path, seconds):
    """Silence after the last word, so the picture's tail (black, a held end frame) is not cut off."""
    have = probe_duration(path)
    if seconds <= have + 1e-3:
        return Path(path)
    padded = Path(path).with_name(Path(path).stem + "-padded.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-af", f"apad=whole_dur={seconds:.6f}",
                    "-c:a", "pcm_s16le", str(padded)], check=True)
    return padded


def assemble_cut(episode, manifest, args, root, lang="en"):
    """The v6 path: cut list -> resolved cut -> pieces -> grade -> mux.

    The cut-list reader (`tools/edit/assemble.py`) resolves `cut[-en].json` and publishes
    `cut[-en].resolved.json` and `shot_lengths[-en].json` for the requested language, and
    writes the cut's shot timings into `storyboard[-en].json`; everything this function
    owns — the voice, the finish, the bed, the captions, the grade, the master — follows
    `lang` too.
    """
    from edit import assemble as cut_assembly
    resolved = cut_assembly.resolve_episode(episode, manifest, CONTRACT, lang)
    cut_assembly.publish(episode, resolved, lang)
    lengths = cut_assembly.write_lengths(episode, resolved, lang)
    print(f"  Resolved {len(resolved['shots'])} shots over {resolved['duration']:.2f}s; "
          f"{len(lengths)} rendered sources sized", flush=True)
    if args.shot_lengths_only:
        return 0
    audio_path = lay_sound(episode, manifest, resolved, concat_audio(episode, manifest, lang), args, lang,
                           length=resolved["duration"])
    captions_path = captions.write_all(episode, manifest, lang)
    if args.remux:
        video_path = graded_path(episode, lang)
    else:
        print("Cutting from the cut list...", flush=True)
        sources = cut_assembly.prepare_sources(episode, resolved, CONTRACT, root=root)
        video_path = cut_assembly.build_pieces(episode, resolved, CONTRACT, sources)
        video_path = look_pass.apply(video_path, graded_path(episode, lang))
    output = Path(args.out) if args.out else master(episode, lang)
    mux_final(episode, video_path, audio_path, output=output, captions_path=captions_path, lang=lang)
    if args.burn_captions:
        burned = output.with_name(output.stem + "-burned.mp4")
        captions.attach(output, captions_path, burned, burn=True, lang=lang)
    verify(episode, manifest, output, lang)
    print("\nDone!", flush=True)
    return 0


def main(argv=None, host=None, root=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    root = PROJECT_ROOT if root is None else Path(root)

    # The edit stage is a hundred ffmpeg calls long, so it asks the registry first: a moved binary
    # or a stale contract costs seconds to find out about here and thirty minutes to find out about
    # halfway through the segment build. It runs before the argument parse on purpose — a refusal
    # is the same answer whichever film was asked for.
    refusal = stage_report(PROJECT_ROOT, "edit", host=host)
    if refusal:
        print(f"assemble_episode: {refusal}", file=sys.stderr)
        return REFUSED

    parser = argparse.ArgumentParser(
        description="Assemble one episode from its rendered visuals and its narration audio.")
    parser.add_argument("--episode", required=True,
                        help="episode directory or slug under work/ (required: this tool has no "
                             "current episode of its own)")
    parser.add_argument("--remux", action="store_true",
                        help="redo only the sound and captions over the video already graded")
    parser.add_argument("--out", help="write the master here instead of the episode's own path")
    parser.add_argument("--no-finish", action="store_true",
                        help="skip sentence levelling, level rides and transition sounds")
    parser.add_argument("--burn-captions", action="store_true",
                        help="also burn the captions into the picture (re-encodes the video)")
    parser.add_argument("--shot-lengths-only", action="store_true",
                        help="publish the per-beat narration lengths and stop, without building")
    parser.add_argument("--lang", choices=["el", "en"], default="en",
                        help="language variant to assemble (default en: manifest-en.json, "
                             "shots-en.json, <episode>-en.mp4)")
    args = parser.parse_args(argv)

    episode = resolve(root, args.episode)
    manifest = load_manifest(episode, args.lang)
    if edit_mode(episode, args.lang) == "cut":
        print(f"=== {episode.name}: episode assembly from cut.json ===\n", flush=True)
        return assemble_cut(episode, manifest, args, root, args.lang)
    shot_map = shots(episode, CONTRACT, args.lang)

    # Coverage is checked before the first ffmpeg call: assembling a film whose shot table and
    # narration describe different timelines produces a master that looks finished.
    require_coverage(episode, shot_map, [u["id"] for u in manifest["utterances"]], args.lang)

    print(f"=== {episode.name}: episode assembly ===\n", flush=True)
    print(f"Loaded manifest: {len(manifest['utterances'])} utterances, "
          f"{manifest['totalSamples']} samples "
          f"({manifest['totalSamples'] / narration_rate(manifest):.1f}s) "
          f"over {len(shot_map)} shots\n", flush=True)

    write_shot_lengths(episode, manifest, shot_map, args.lang)
    if args.shot_lengths_only:
        return 0

    audio_path = lay_sound(episode, manifest, json.loads(shots_path(episode, args.lang).read_text(encoding="utf-8")),
                           concat_audio(episode, manifest, args.lang), args, args.lang)
    captions_path = captions.write_all(episode, manifest, args.lang)
    if args.remux:
        video_path = graded_path(episode, args.lang)
        if not video_path.is_file():
            print(f"assemble_episode: --remux needs the graded video {video_path}", file=sys.stderr)
            return 1
    else:
        generate_cards(episode, manifest, shot_map, args.lang)
        ingest_archive(episode, manifest, shot_map, CONTRACT, root=root, lang=args.lang)
        build_segments(episode, manifest, shot_map, args.lang)
        video_path = concat_segments(episode, manifest, args.lang)
        video_path = look_pass.apply(video_path, graded_path(episode, args.lang))
    output = Path(args.out) if args.out else master(episode, args.lang)
    mux_final(episode, video_path, audio_path, output=output, captions_path=captions_path,
              lang=args.lang)
    if args.burn_captions:
        burned = output.with_name(output.stem + "-burned.mp4")
        captions.attach(output, captions_path, burned, burn=True, lang=args.lang)
        print(f"  Burned captions: {burned}", flush=True)
    verify(episode, manifest, output, args.lang)

    print("\nDone!", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
