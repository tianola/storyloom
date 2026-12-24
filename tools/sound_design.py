"""Sound design read off the storyboard: what the picture does, the track does too.

    python tools/sound_design.py --episode work/X        # prints the events it would lay

An episode is scored from the sound pack (storyloom/sound_pack.py): `pack_cues` puts a small sound on
things that appear or switch on, five or six a minute, and `music_sections` gives each chapter a cue.
The rules and what they were measured on are in `audio.sound_pack` in workflow/style.json.

An episode whose episode.json says {"audio": {"source": "synth"}} keeps the older track, where every
sound is synthesised from noise and oscillators with fixed seeds: a hit on every cut, air on camera
moves, a room for each place (`design_track`, levels in `audio.sound_design`). A re-assemble of such
an episode reproduces its approved track exactly. The owner rejected those sounds on 2026-12-24.

Events come from data the pipeline already has:
  * manifest.json        - when each line starts (the beat clock)
  * shots.json           - which beat each line belongs to, and whether it is archive
  * storyboard.json      - each beat's shots (cuts and travelling moves), actions and cutting style
  * shot_lengths.json    - the length a beat was rendered at (shot starts <= 1 are fractions of it)
  * word_timing.json     - `word:` times
  * script/story.json    - the reversal line, where the music drops out
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from workflow import storyboard as timing  # noqa: E402  (the builder's own shot timing)
from workflow.config import style_contract  # noqa: E402
from workflow.episode import (manifest_path, resolved_cut, shot_lengths_path,  # noqa: E402
                              shots_path, storyboard_path, word_timing_path)


def rules():
    return style_contract(ROOT)["audio"]["sound_design"]


# ---------------------------------------------------------------- the beat clock

def beat_spans(manifest, shots):
    """[(name, kind, start_s, end_s)] in film order, one per beat (consecutive lines of a shot)."""
    rate = manifest["sampleRate"]
    spans = []
    for u in manifest["utterances"]:
        shot = shots[u["id"]]
        start, end = u["startSample"] / rate, u["endSample"] / rate
        if spans and spans[-1][0] == shot["name"]:
            spans[-1][3] = end
        else:
            spans.append([shot["name"], shot.get("kind", "3d"), start, end])
    return [tuple(s) for s in spans]


def beat_shots(spec, seconds, words=(), catalog=None):
    """[(start_s, travels)] for one beat, planned by the same rules the builder uses
    (workflow/storyboard.py); a scene's views come from the catalog, in the order it offers them."""
    shots = spec.get("shots")
    if not shots:
        scene = (catalog or {}).get(spec["scene"], {})
        views = scene.get("views") or ["wide", "close"]
        shots = timing.default_shots(views, scene.get("anchors", []), seconds, spec.get("cut", "travel"))
    planned = timing.shot_starts(shots, seconds, list(words))
    return sorted((s["start"], "to" in s) for s in planned)


def plan_events_from_cut(episode, cut, lang="en"):
    """The same events, read off a resolved cut list instead of shots[-en].json and the beat clock.

    Every shot change is a cut: a change of source is a whoosh (or a thud across the archive edge),
    a change of view inside one beat a hit. A shot that travels to another view (`source.to`) for
    two seconds or more is a travel. Rooms follow the runs of one source. Storyboard actions land
    on the film clock through the beat's own origin (its first shot's start less its in-point).
    Sounds the cut schedules itself — a J-cut's bell heard before its shot — come from
    `cutlist.audio_events`.
    """
    from edit import cutlist
    episode = Path(episode)
    read = lambda path: json.loads(path.read_text(encoding="utf-8"))
    manifest = read(manifest_path(episode, lang))
    board_path = storyboard_path(episode, lang)
    board = read(board_path)["beats"] if board_path.exists() else {}
    rooms_by_scene = rules()["rooms"]
    ev = {"cuts": [], "travels": [], "actions": [], "rooms": [], "reversal": None, "sfx": [], "labels": [], "archive": []}
    shots = cut["shots"]
    runs = []
    for i, s in enumerate(shots):
        src = s["source"]
        if i:
            prev = shots[i - 1]["source"]
            if src["name"] != prev["name"]:
                if src["kind"] == "archive":
                    ev["archive"].append(s["start"])
                edge = (src["kind"] == "archive") != (prev["kind"] == "archive")
                ev["cuts"].append((s["start"], "thud" if edge else "whoosh"))
            else:
                ev["cuts"].append((s["start"], "hit"))
        if src.get("to") and s["end"] - s["start"] >= 2.0:
            ev["travels"].append((s["start"], s["end"]))
        if runs and runs[-1]["name"] == src["name"]:
            runs[-1]["end"] = s["end"]
        else:
            runs.append({"name": src["name"], "kind": src["kind"], "start": s["start"], "end": s["end"],
                         "origin": s["start"] - src["in"]})
    for r in runs:
        if r["kind"] == "black":
            continue
        spec = board.get(r["name"]) if r["kind"] == "3d" else None
        room = rooms_by_scene.get(spec["scene"], rooms_by_scene["_default"]) if spec else rooms_by_scene["_archive"]
        ev["rooms"].append((r["start"], r["end"], room))
        for kind in ("actions", "labels"):
            for item in (spec or {}).get(kind) or []:
                at = item.get("at")
                if isinstance(at, (int, float)) and r["start"] <= r["origin"] + at < r["end"]:
                    ev[kind].append(r["origin"] + at)
    for e in cutlist.audio_events(cut):
        ev["sfx"].append((e["at"], e["sfx"]))
    story = episode / "script" / "story.json"
    if story.exists():
        rv = json.loads(story.read_text(encoding="utf-8")).get("reversal")
        line = next((l for l in cutlist.line_clock(manifest, episode / "vo") if l["id"] == rv), None)
        if line:
            ev["reversal"] = line["start"]
    ev["cuts"].sort()
    return ev


def plan_events(episode, lang="en"):
    """-> {"cuts": [(t, kind)], "travels": [(t0, t1)], "actions": [t], "rooms": [(t0, t1, room)],
           "reversal": t | None} in film seconds."""
    episode = Path(episode)
    cut = resolved_cut(episode, lang)
    if cut is not None:
        return plan_events_from_cut(episode, cut, lang)
    read = lambda path: json.loads(path.read_text(encoding="utf-8"))
    manifest, shots = read(manifest_path(episode, lang)), read(shots_path(episode, lang))
    board_path = storyboard_path(episode, lang)
    board = read(board_path)["beats"] if board_path.exists() else {}
    lengths_path = shot_lengths_path(episode, lang)
    lengths = read(lengths_path) if lengths_path.exists() else {}
    words_path = word_timing_path(episode, lang)
    words = read(words_path) if words_path.exists() else {}
    rooms_by_scene = rules()["rooms"]
    catalog = timing.load_catalog()
    ev = {"cuts": [], "travels": [], "actions": [], "rooms": [], "reversal": None, "labels": [], "archive": []}
    spans = beat_spans(manifest, shots)
    for i, (name, kind, t0, t1) in enumerate(spans):
        if kind == "archive":
            ev["archive"].append(t0)
        if i:
            prev_kind = spans[i - 1][1]
            ev["cuts"].append((t0, "thud" if (kind == "archive") != (prev_kind == "archive") else "whoosh"))
        spec = board.get(name)
        room = rooms_by_scene.get(spec["scene"], rooms_by_scene["_default"]) if spec else rooms_by_scene["_archive"]
        ev["rooms"].append((t0, t1, room))
        if not spec:
            continue
        rendered = float(lengths.get(name, t1 - t0))
        planned = beat_shots(spec, rendered, words.get(name, []), catalog)
        bounds = [s for s, _ in planned] + [rendered]
        for (s, travels), e in zip(planned, bounds[1:]):
            if s > 0.0 and t0 + s < t1 - 0.3:
                ev["cuts"].append((t0 + s, "hit"))
            if travels and e - s >= 2.0 and t0 + s < t1:
                ev["travels"].append((t0 + s, min(t1, t0 + e)))
        for kind in ("actions", "labels"):
            for item in spec.get(kind) or []:
                t = timing.when(item.get("at"), rendered, words.get(name, []))
                if t is not None and t0 + t < t1:
                    ev[kind].append(t0 + t)
    story = episode / "script" / "story.json"
    if story.exists():
        r = json.loads(story.read_text(encoding="utf-8")).get("reversal")
        hit = next((u for u in manifest["utterances"] if u["id"] == r), None)
        if hit:
            ev["reversal"] = hit["startSample"] / manifest["sampleRate"]
    ev["cuts"].sort()
    return ev


# ---------------------------------------------------------------- the sound pack

def audio_source(episode):
    """"pack", or "synth" for an episode that is pinned to the track it was approved with."""
    path = Path(episode) / "episode.json"
    document = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    source = (document.get("audio") or {}).get("source", "pack")
    if source not in ("pack", "synth"):
        raise ValueError(f"{path}: audio.source is {source!r}; it is \"pack\" or \"synth\"")
    return source


def pack_cues(ev):
    """[(second, sound, dB)] for `sound_pack.lay_effects`, few and small. The reversal and the sounds the
    cut list names are always heard. Then a picture from the archive, a label, a part that switches on
    and a long camera move are each given a sound if no other is near."""
    from storyloom import sound_pack
    rules = style_contract(ROOT)["audio"]["sound_pack"]["effects"]
    known = sound_pack.catalogue()["sfx"]
    cues = [(t, name, 0.0) for t, name in ev.get("sfx", []) if name in known]
    if ev.get("reversal") is not None:
        cues += [(ev["reversal"], name, db) for name, db in rules["reversal"]]
    taken = [t for t, _, _ in cues] + [t for t, _ in ev.get("sfx", [])]
    wanted = [("archive", t) for t in ev.get("archive", ())]
    wanted += [("label", t) for t in ev.get("labels", ())]
    wanted += [("action", t) for t in ev["actions"]]
    chosen, moves = [], []
    for kind, t in wanted:
        if all(abs(t - other) >= rules["min_gap_seconds"] for other in taken):
            taken.append(t)
            chosen.append((t, kind))
    for t0, t1 in ev["travels"]:
        t = (t0 + t1) / 2
        if (t1 - t0 >= rules["travel_min_seconds"] and all(abs(t - m) >= rules["travel_gap_seconds"] for m in moves)
                and all(abs(t - other) >= rules["min_gap_seconds"] for other in taken)):
            taken.append(t)
            moves.append(t)
            chosen.append((t, "travel"))
    turn = {kind: sound_pack.turns(rules[kind]) for kind in ("archive", "label", "action", "travel")}
    return sorted(cues + [(t, *next(turn[kind])) for t, kind in sorted(chosen)])


def music_sections(episode, total, lang="en"):
    """[(start, end, cue)] covering the film, one cue a chapter.

    `script/music[-en].json` ({"u001": "opening", "u014": "comic"}: from this line on, this cue) decides
    when it exists. Without it the film opens on `opening`, chapters alternate `investigation` and
    `buildup`, and the last lines have `epilogue`. A cue changes just before a line starts."""
    from storyloom import sound_pack
    episode, suffix = Path(episode), "-en" if lang == "en" else ""
    rules = style_contract(ROOT)["audio"]["sound_pack"]["music"]
    known = sound_pack.catalogue()["music"]
    manifest = json.loads(manifest_path(episode, lang).read_text(encoding="utf-8"))
    cut = resolved_cut(episode, lang)
    if cut is not None:
        from edit import cutlist
        starts = {line["id"]: line["start"] for line in cutlist.line_clock(manifest, episode / "vo")}
    else:
        starts = {u["id"]: u["startSample"] / manifest["sampleRate"] for u in manifest["utterances"]}
    script = lambda name: episode / "script" / f"{name}{suffix}.json"
    first = next(iter(starts))
    if script("music").is_file():
        plan = json.loads(script("music").read_text(encoding="utf-8"))
        if first not in plan:
            raise ValueError(f"{script('music').name} has no cue for the first line, {first}")
    else:
        chapters = [first]
        if script("chapters").is_file():
            chapters = [c["from"] for c in json.loads(script("chapters").read_text(encoding="utf-8"))["chapters"]]
        turn = sound_pack.turns(rules["chapters"])
        plan = {first: rules["opening"], **{u: next(turn) for u in chapters[1:]}}
        # the opening cue is written for about a minute; a first chapter longer than that goes on without it
        opened = next((u for u, t in starts.items() if t >= rules["opening_max_seconds"]), None)
        if opened and all(starts.get(u, 0.0) > starts[opened] for u in chapters[1:]):
            plan[opened] = rules["chapters"][-1]
        tail = min(rules["epilogue_max_seconds"], total * rules["epilogue_max_share"])
        ending = next((u for u, t in starts.items() if t >= total - tail), None)
        if ending and ending != first:
            plan = {u: name for u, name in plan.items() if starts.get(u, 0.0) < starts[ending]}
            plan[ending] = rules["epilogue"]
    unknown = sorted(set(plan.values()) - set(known)) + sorted(set(plan) - set(starts))
    if unknown:
        raise ValueError(f"the music plan names {unknown}; cues are {', '.join(known)} and lines are those of the manifest")
    marks = sorted((starts[u], name) for u, name in plan.items())
    marks = [m for i, m in enumerate(marks) if i == 0 or m[1] != marks[i - 1][1]]
    edges = [0.0] + [max(0.0, t - rules["lead_seconds"]) for t, _ in marks[1:]] + [total]
    return [(a, b, name) for (_, name), a, b in zip(marks, edges, edges[1:])]


# ---------------------------------------------------------------- synthesis

def band(n, rng, lo, hi, rate, tilt=0.0):
    """Noise between lo and hi Hz with soft edges; tilt < 0 leans it towards the low end."""
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / rate)
    gain = 1.0 / (1.0 + (lo / np.maximum(f, 1.0)) ** 4) / (1.0 + (f / hi) ** 4)
    if tilt:
        gain = gain * (np.maximum(f, 20.0) / 1000.0) ** tilt
    out = np.fft.irfft(spec * gain, n=n)
    return out / (np.sqrt((out ** 2).mean()) or 1.0)


def slow_wobble(n, rng, rate, hz, depth):
    """A smooth random amplitude curve around 1 (wind gusts, fan beating)."""
    knots = max(4, int(n / rate * hz) + 3)
    curve = np.interp(np.arange(n), np.linspace(0, n, knots), rng.standard_normal(knots))
    return 1.0 + depth * np.tanh(curve)


def hit(rate, seed):
    """A short cut hit: a dull low knock under a soft tick, varied per cut."""
    rng = np.random.default_rng(seed)
    n = int(0.30 * rate)
    t = np.arange(n) / rate
    f0 = rng.uniform(70.0, 95.0)
    knock = np.sin(2 * np.pi * (f0 * t - 18.0 * t * t)) * np.exp(-t * 22.0)
    tick = band(n, rng, 1800.0, 7000.0, rate) * np.exp(-t * 90.0) * 0.35
    out = knock + tick
    return out / np.abs(out).max()


def whoosh(rate, seed, length=0.7):
    """Air past the lens, peaking at 70% of its length (the cut lands on the peak)."""
    rng = np.random.default_rng(seed)
    n = int(length * rate)
    t = np.linspace(0.0, 1.0, n)
    low, high = band(n, rng, 150.0, 900.0, rate), band(n, rng, 900.0, 5000.0, rate)
    bright = np.clip(t / 0.7, 0, 1) ** 2
    env = np.where(t < 0.7, np.clip(t / 0.7, 0, 1) ** 2, np.clip((1.0 - t) / 0.3, 0, 1) ** 1.5)
    out = (low * (1 - 0.6 * bright) + high * bright) * env
    return out / np.abs(out).max()


def thud(rate, length=0.45):
    """A soft low hit where the film changes source (3D to archive)."""
    t = np.arange(int(length * rate)) / rate
    return np.sin(2 * np.pi * (70.0 - 30.0 * t / length) * t) * np.exp(-t * 9.0)


def travel(rate, length, seed):
    """A camera move carried by air: a slow swell that peaks in the second half of the move."""
    rng = np.random.default_rng(seed)
    n = int(length * rate)
    t = np.linspace(0.0, 1.0, n)
    body = band(n, rng, 120.0, 1400.0, rate, tilt=-0.5) * slow_wobble(n, rng, rate, 1.5, 0.25)
    env = np.sin(np.pi * np.clip(t, 0, 1) ** 1.3) ** 2
    return body * env / 4.0


def pop(rate, seed):
    """Something switching on: a short pitched blip with a click on its front."""
    rng = np.random.default_rng(seed)
    n = int(0.16 * rate)
    t = np.arange(n) / rate
    f = rng.choice([523.25, 659.25, 783.99, 880.0])
    tone = np.sin(2 * np.pi * f * t * (1.0 - 0.6 * t)) * np.exp(-t * 32.0)
    click = band(n, rng, 2500.0, 9000.0, rate) * np.exp(-t * 400.0) * 0.4
    out = tone + click
    return out / np.abs(out).max()


def room(rate, length, kind, seed):
    """The sound of a place, at unit RMS."""
    rng = np.random.default_rng(seed)
    n = max(1, int(length * rate))
    t = np.arange(n) / rate
    if kind == "hum":            # a hall of fans and power supplies
        mains = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) for f, a in ((100, 0.5), (150, 0.25), (300, 0.12)))
        out = band(n, rng, 180.0, 2600.0, rate, tilt=-0.6) * slow_wobble(n, rng, rate, 0.4, 0.15) + mains
    elif kind == "flow":         # liquid in pipes
        out = band(n, rng, 90.0, 900.0, rate, tilt=-0.4) * slow_wobble(n, rng, rate, 3.0, 0.35)
        out = out + 0.25 * band(n, rng, 1500.0, 5000.0, rate) * slow_wobble(n, rng, rate, 6.0, 0.6)
    elif kind == "air":          # outdoors, wind on a mast
        out = band(n, rng, 200.0, 2400.0, rate, tilt=-0.8) * slow_wobble(n, rng, rate, 0.3, 0.5)
    elif kind == "data":         # inside the machine: a faint shimmer and sparse ticks
        out = 0.5 * band(n, rng, 2500.0, 8000.0, rate) * slow_wobble(n, rng, rate, 0.5, 0.4)
        ticks = np.zeros(n)
        for at in rng.uniform(0, n, size=int(length * 5)).astype(int):
            m = min(n - at, int(0.004 * rate))
            ticks[at:at + m] += rng.uniform(1.5, 3.0) * np.exp(-np.arange(m) / (0.0008 * rate))
        out = out + ticks * band(n, rng, 2000.0, 8000.0, rate) * 0.6
    else:                        # "room": a quiet interior
        out = band(n, rng, 40.0, 400.0, rate, tilt=-1.0)
    return out / (np.sqrt((out ** 2).mean()) or 1.0)


def riser(rate, length=1.4, seed=99):
    """Tension into the reversal: noise climbing in pitch and level, cut dead at the line."""
    rng = np.random.default_rng(seed)
    n = int(length * rate)
    t = np.linspace(0.0, 1.0, n)
    low, high = band(n, rng, 200.0, 1200.0, rate), band(n, rng, 1200.0, 7000.0, rate)
    out = (low * (1 - t) + high * t) * t ** 2.5
    return out / np.abs(out).max()


def boom(rate, length=2.2):
    """The floor dropping out: a sub hit with a long tail."""
    t = np.arange(int(length * rate)) / rate
    return np.sin(2 * np.pi * (48.0 - 14.0 * t / length) * t) * np.exp(-t * 2.2)


def bell(rate, strikes=3, gap=0.42, length=2.6):
    """A small hand bell rung a few times: inharmonic partials, each with its own decay."""
    n = int(length * rate)
    t = np.arange(n) / rate
    out = np.zeros(n)
    f0 = 1320.0
    for k in range(strikes):
        start = int(k * gap * rate)
        tt = t[: n - start]
        tone = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt / d)
                   for r, a, d in ((1.0, 1.0, 0.9), (2.76, 0.45, 0.35), (5.40, 0.25, 0.18), (8.93, 0.12, 0.08)))
        out[start:] += tone * (0.85 ** k)
    return out / (np.abs(out).max() or 1.0)


SFX = {"bell": bell}


def _cue_at(spec, seconds, words):
    """The fraction of a beat its SFX cue lands on: the beat's first action, else its first
    label, else the midpoint. A cue belongs to the thing the picture does, not to a clock;
    a `word:` time resolves only when word timing is given, otherwise the fraction stands."""
    for item in list(spec.get("actions") or []) + list(spec.get("labels") or []):
        at = item.get("at")
        if at is None:
            continue
        if isinstance(at, (int, float)) and 0.0 <= float(at) <= 1.0:
            return float(at)
        if isinstance(at, str) and seconds:
            try:
                resolved = timing.when(at, seconds, list(words), default=None)
            except ValueError:
                continue
            if resolved is None:
                continue          # a word with no timing: fall through to the next anchor
            return resolved / seconds
    return 0.5


def sfx_cues_from_system(board, system, lengths=None, words_by_beat=None):
    """The free SFX cue sheet for a storyboard, read off the video system: -> {beat: cue}.

    Each per-beat entry in the system file (workflow/video_system_canada_ai_cyber.json)
    names one cue: what it is, the free source to take it from, the search term that finds
    it, its licence, and the synthesised fallback when no file is taken. A cue lands on the
    beat's first action or label, else at its midpoint. Every cue carries its provenance
    record; a cue from an unknown source, or without a licence, is refused instead of
    planned. No sound is downloaded here: the cue is the sourcing instruction, and the file
    arrives the way the repo already ingests assets, with its line in the provenance log
    (the record's URL is the source's catalogue until the exact file is taken and logged).
    """
    beats = (board.get("beats") or {}) if isinstance(board, dict) else {}
    per_beat = (system or {}).get("per_beat") or {}
    lengths = lengths or {}
    words_by_beat = words_by_beat or {}
    cues = {}
    for name, spec in beats.items():
        entry = per_beat.get(name) or {}
        sfx = entry.get("sfx")
        if not sfx:
            continue
        source = sfx.get("source")
        if source not in FREE_SFX_SOURCES:
            raise ValueError(f"beat {name}: SFX cue from unknown source {source!r}; "
                             f"try one of {free_sfx_sources()}")
        seconds = float(lengths.get(name) or 0)
        at = _cue_at(spec, seconds, words_by_beat.get(name, []))
        record = sfx_provenance(source, sfx.get("cue", ""), FREE_SFX_SOURCES[source]["url"],
                                sfx.get("licence", ""))
        cues[name] = {"cue": sfx.get("cue"), "search": sfx.get("search"),
                      "fallback": sfx.get("fallback"), "at_fraction": round(at, 3),
                      "at_seconds": round(at * seconds, 3) if seconds else None,
                      "provenance": record}
    return cues


# ---------------------------------------------------------------- free sourced SFX

# Ready-made interface sounds, free only, from the Instagram review (hugomxnning). The house
# track is synthesised and owned outright; these libraries are the step to take before
# synthesising a sound nobody has made yet. uisfx comes first: its audio is CC0, so every sound
# is free. Bencho and TypeUI are freemium: only their free tier counts, and anything beyond it
# is refused here rather than paid for. No sound is downloaded by this module or its tests; the
# step is sourcing and logging, and the files arrive the way the repo already ingests assets.
FREE_SFX_SOURCES = {
    "uisfx": {
        "url": "https://uisfx.com", "repo": "https://github.com/romainsimon/uisfx",
        "sounds": "900+ free", "licence_audio": "CC0 1.0", "licence_code": "MIT",
        "free_limit": None,
        "note": "936 sounds in the package listing; audio CC0, player code MIT; files under "
                ".generated are not covered by the CC0 dedication, so check the licence file "
                "of the sound taken.",
    },
    "bencho": {
        "url": "https://bencho.dev/sounds", "repo": "https://github.com/cabralorenzo/bencho",
        "sounds": "140+ total, 24 free", "licence_audio": "MIT (free selection in the repo)",
        "licence_code": "MIT", "free_limit": 24,
        "note": "Free sounds are synthesised Web Audio recipes in the repo, not audio files; "
                "WAV downloads are Pro-only. The repo docs now say 30 free sounds; the limit "
                "here stays at 24, the lower number, until the free selection is rechecked.",
    },
    "typeui": {
        "url": "https://www.typeui.sh/ui-sounds", "repo": None,
        "sounds": "120 total, 2 prompts per category free", "licence_audio": "check per sound",
        "licence_code": None, "free_limit_per_category": 2,
        "note": "The free samples are the first two prompts in each category; copying further "
                "prompts needs a paid plan. A prompt is not an audio file: the sound still has "
                "to be made or sourced, and its licence checked, before it ships.",
    },
}


def free_sfx_sources():
    """Free SFX sources in the order to try them: uisfx first, then the free tiers only."""
    return list(FREE_SFX_SOURCES)


def free_tier_allows(source, used=0, category=None, used_in_category=0):
    """True when taking one more sound from `source` stays inside its free tier.

    `used` counts the free sounds already taken from that source; for TypeUI the count is per
    category. Unknown sources and paid tiers are refused, never assumed free.
    """
    info = FREE_SFX_SOURCES.get(source)
    if info is None:
        return False
    limit = info.get("free_limit")
    if limit is not None:
        return used < limit
    per_category = info.get("free_limit_per_category")
    if per_category is not None:
        return category is not None and used_in_category < per_category
    return True


def sfx_provenance(source, name, url, licence, date=None):
    """The provenance record for one sourced sound. Every sound ships with its source, its
    licence, the URL it came from and the date it was taken; a record with any of those missing,
    or from an unknown source, is refused instead of logged."""
    from datetime import date as _date
    if source not in FREE_SFX_SOURCES:
        raise ValueError(f"unknown SFX source {source!r}; try one of {free_sfx_sources()}")
    if not str(name or "").strip():
        raise ValueError("a sourced sound needs a name")
    if not str(url or "").strip():
        raise ValueError(f"sourced sound {name!r} needs the URL it came from")
    if not str(licence or "").strip():
        raise ValueError(f"sourced sound {name!r} needs its licence checked and recorded")
    return {"source": source, "name": str(name), "url": str(url), "licence": str(licence),
            "date": date or _date.today().isoformat()}


def append_provenance(path, record):
    """Append one provenance record as a JSON line. The log is the audit trail: a sound with
    no line in it has no licence on record and does not ship."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def _lay(track, sound, at, rate, gain):
    start = int(at * rate)
    a, b = max(0, start), min(len(track), start + len(sound))
    if b > a:
        track[a:b] += gain * sound[a - start:b - start]


def room_impulse(rate, rt60, predelay_ms, seed=77):
    """A small room's response: a short gap, then noise decaying 60 dB over `rt60`, darker as it
    dies (the high end is absorbed first)."""
    rng = np.random.default_rng(seed)
    n = int(rt60 * rate)
    t = np.arange(n) / rate
    tail = rng.standard_normal(n) * 10 ** (-3 * t / rt60)
    tail = np.convolve(tail, np.ones(4) / 4, mode="same") * (t / rt60) + tail * (1 - t / rt60)
    ir = np.concatenate([np.zeros(int(predelay_ms / 1000 * rate)), tail])
    return ir / np.sqrt((ir ** 2).sum())


def reverb(x, rate, cfg):
    """`x` with a share `wet` of it sent through a synthetic room, by block FFT convolution."""
    ir = room_impulse(rate, cfg["rt60_s"], cfg["predelay_ms"])
    block = 1 << 17
    size = 1 << int(np.ceil(np.log2(block + len(ir) - 1)))
    spec_ir = np.fft.rfft(ir, size)
    wet = np.zeros(len(x) + len(ir))
    for a in range(0, len(x), block):
        seg = x[a:a + block]
        if not seg.any():
            continue
        out = np.fft.irfft(np.fft.rfft(seg, size) * spec_ir, size)[:len(seg) + len(ir) - 1]
        wet[a:a + len(out)] += out
    return x + cfg["wet"] * wet[:len(x)]


def design_track(rate, total, ev, voice_rms):
    """One mono track with every event laid at its level (dB under the voice's RMS). Rooms stay
    dry (they are already the sound of a place); everything else gets a short room reverb."""
    lv = rules()["levels_db_under_voice"]
    g = lambda key: voice_rms * 10 ** (-lv[key] / 20)
    rooms = np.zeros(total)
    track = np.zeros(total)
    fade = int(0.35 * rate)
    for i, (t0, t1, kind) in enumerate(ev["rooms"]):
        n = int((t1 - t0) * rate) + 2 * fade
        bed = room(rate, n / rate, kind, seed=1000 + i)
        env = np.ones(len(bed))
        env[:fade] = np.linspace(0, 1, fade)
        env[-fade:] = np.linspace(1, 0, fade)
        trim = rules()["room_trim_db"].get(kind, 0.0)
        _lay(rooms, bed * env, t0 - fade / rate, rate, g("room") * 10 ** (trim / 20))
    for i, (t0, t1) in enumerate(ev["travels"]):
        _lay(track, travel(rate, t1 - t0, seed=2000 + i), t0, rate, g("travel"))
    last = -9.0
    for i, (t, kind) in enumerate(ev["cuts"]):
        if kind == "hit" and t - last < 0.25:
            continue
        last = t
        if kind == "whoosh":
            _lay(track, whoosh(rate, seed=3000 + i), t - 0.49, rate, g("whoosh"))
        elif kind == "thud":
            _lay(track, thud(rate), t, rate, g("thud"))
        else:
            _lay(track, hit(rate, seed=4000 + i), t - 0.004, rate, g("hit"))
    for i, t in enumerate(ev["actions"]):
        _lay(track, pop(rate, seed=5000 + i), t, rate, g("action"))
    for t, name in ev.get("sfx", []):
        _lay(track, SFX[name](rate), t, rate, g("sfx") if "sfx" in lv else g("action"))
    r = ev.get("reversal")
    if r is not None:
        s = riser(rate)
        _lay(track, s, r - len(s) / rate, rate, g("riser"))
        _lay(track, boom(rate), r, rate, g("boom"))
    space = rules().get("reverb")
    return rooms + (reverb(track, rate, space) if space else track)


def music_drops(ev):
    """[(start_s, end_s)] where the music bed falls silent: from just before the reversal line
    to a few seconds into it, so the line that breaks the guess is heard on its own."""
    r = ev.get("reversal")
    if r is None:
        return []
    d = rules()["reversal_music_drop_seconds"]
    return [(max(0.0, r - 1.4), r + d)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--lang", choices=["el", "en"], default="en",
                    help="language variant to design for (default en: manifest-en.json, "
                         "shots-en.json, storyboard-en.json)")
    args = ap.parse_args(argv)
    ev = plan_events(args.episode, args.lang)
    print(f"{len(ev['cuts'])} cuts ({sum(k == 'hit' for _, k in ev['cuts'])} inside beats), "
          f"{len(ev['travels'])} travelling moves, {len(ev['actions'])} actions, {len(ev['rooms'])} rooms, "
          f"reversal at {ev['reversal']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
