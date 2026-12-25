"""One command from a topic to a vertical short, on any subject.

    python tools/make_short.py --brief work/requests/<id>/brief.json   # what the console runs
    python tools/make_short.py --topic "Why GPS needs relativity"      # same, without the console
    python tools/make_short.py --episode work/short-gps                # resume; finished stages are skipped
    python tools/make_short.py --episode work/short-gps --final        # 1080x1920, after the draft is approved
    python tools/make_short.py --episode work/short-gps --dry-run

Stages:
  script    script/narration[-en].md, one line per picture. Kept when it exists; else a free LLM writes it.
  voice     narration, exact word times, the silence between lines cut to a fixed pause
  plan      storyboard[-en].json, one 3D scene per line. Kept when it exists and is valid.
  render    tools/blender/storyboard_beats.py on a vertical canvas, only the beats that changed
  assemble  cuts, burned word captions plus a soft track, voice, effects, loudness
  qc        storyloom.qc in short mode and a contact sheet

The script and the storyboard are plain files: edit one and run again. Writing goes through
tools/ask_free.py (OmniRoute, then Ollama) unless --ask-cmd names another command. The English voice is
ElevenLabs and costs credits once per script; everything else is free, and nothing is published. The
sounds come from the sound pack (storyloom/sound_pack.py), which is not in git. An LLM's claims are
listed in script/facts-to-check.md and are not verified.

The numbers are in storyloom/config.json, modes.short (`builder` for this file).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import captions as line_captions  # noqa: E402
import make_episode as ME  # noqa: E402
import plan_storyboard as PS  # noqa: E402
import qc_script  # noqa: E402
from speech_numbers import speak_english  # noqa: E402
from storyloom import captions_v3, qc, render, sound_pack, sound_v3, spoken  # noqa: E402
from storyloom.captions import captions_srt  # noqa: E402
from storyloom.config import load_config, mode as get_mode  # noqa: E402
from storyloom.voice import Word  # noqa: E402
from workflow import storyboard as SB  # noqa: E402
from workflow.config import blender_executable  # noqa: E402
from workflow.episode import (lang_suffix, manifest_path, shot_lengths_path,  # noqa: E402
                              storyboard_path, word_timing_path)
from workflow.render_profiles import PROFILES  # noqa: E402

STAGES = ["script", "voice", "plan", "render", "assemble", "qc"]
MODE = get_mode("short")
RULES = MODE.raw["builder"]
AUDIO = load_config()["sound"]


class Stop(Exception):
    """A stage cannot go on; the message says what the person has to do."""


# ---------------------------------------------------------------- files

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    partial.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(partial, path)


def script_path(episode, lang):
    return episode / "script" / f"narration{lang_suffix(lang)}.md"


def track_path(episode, lang):
    return episode / "vo" / f"short-voice{lang_suffix(lang)}.wav"


def words_path(episode, lang):
    return episode / "vo" / f"short-words{lang_suffix(lang)}.json"


def master_path(episode, lang, final):
    return episode / f"{episode.name}{lang_suffix(lang)}{'' if final else '-draft'}.mp4"


def digest(*parts):
    h = hashlib.sha256()
    for part in parts:
        if isinstance(part, Path):
            h.update(part.read_bytes() if part.is_file() else b"missing")
        else:
            h.update(json.dumps(part, sort_keys=True, ensure_ascii=False).encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def slug_of(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40].strip("-")
    # a Greek title leaves nothing to spell a folder with
    return slug or hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]


def open_episode(brief, work=None):
    """work/short-<slug>/ for a brief. The same brief finds its folder again; another brief whose title
    gives the same slug gets the next free number instead of writing over it."""
    work = Path(work or ROOT / "work")
    base = f"short-{slug_of(brief.get('title') or brief['topic'])}"
    for n in range(1, 1000):
        folder = work / (base if n == 1 else f"{base}-{n}")
        if not folder.exists():
            break
        kept = folder / "brief.json"
        if kept.is_file() and read_json(kept) == brief:
            return folder
    write_json(folder / "brief.json", brief)
    return folder


# ---------------------------------------------------------------- script

# How the narration has to sound. The good example is the reel text of 2026-12-24, the bad ones were rejected.
VOICE = {
    "en": """How it must sound: you found this out an hour ago and you are telling a friend across the table.
- Use contractions everywhere you would say them: it's, that's, they're, don't.
- Join thoughts the way speech does, with so, and, but, because, which. Mix long sentences with short ones.
- Everyday words: "bought the whole place", "some guy walking around", not "acquired the facility", "personnel".
- Say what is true. Do not knock down a claim first ("it is not a cloud, it is a building").
- No trailer voice: no strings of two-word sentences, no "but here is the thing", no "that changes everything".
Sounds like a person (another video, do not reuse the lines):
  Google bought the whole place back in two thousand nine and filled it up with servers.
  It already had this tunnel from the fifties that brings in seawater, so they use that to keep everything cool.
  It's a building by the sea, with some guy walking around swapping out hard drives.
Sounds like an AI, never write this:
  Your photos are not in a cloud. A rack of machines writes them down.
  One system. One breach. That single sentence contains a number and a mystery.
  Here is the promise: we will separate three things.
Read every line aloud before you answer. If you would not say it to that friend, rewrite it.""",
    "el": """Πώς πρέπει να ακούγεται: το έμαθες πριν από μία ώρα και το λες σε έναν φίλο στο ίδιο τραπέζι.
- Καθημερινά ελληνικά, όπως μιλιούνται: «το αγόρασε ολόκληρο», «κάποιος που γυρνάει και αλλάζει δίσκους», όχι
  «προέβη στην απόκτηση της εγκατάστασης». Καμία μετάφραση από τα αγγλικά.
- Οι σκέψεις δένουν με οπότε, και, αλλά, γιατί, που. Μακριές προτάσεις μαζί με κοντές.
- Πες αυτό που ισχύει. Μη γκρεμίζεις πρώτα κάτι άλλο («δεν είναι σύννεφο, είναι κτίριο»).
- Όχι φωνή τρέιλερ: όχι προτάσεις των δύο λέξεων στη σειρά, όχι «αυτό αλλάζει τα πάντα».
Διάβασε κάθε γραμμή δυνατά πριν απαντήσεις. Αν δεν θα την έλεγες έτσι στον φίλο σου, γράψ' την ξανά.""",
}


def script_prompt(brief, errors=None, previous=None):
    lang = {"en": "English", "el": "Greek"}[brief["language"]]
    words = target_words(brief)
    low, high = RULES["line_words"]
    count = round(words / RULES["line_words_aim"])
    parts = [f"""Write the narration of a {brief['length_s']}-second vertical video in {lang}.
Topic: {brief['topic']}""" + (f"\nOpening line the author wants (keep its idea): {brief['hook']}" if brief.get("hook") else "")
             + (f"\nAuthor's notes: {brief['notes']}" if brief.get("notes") else ""),
             f"""Return ONE JSON object:
{{"title": "...", "lines": ["...", "..."], "facts": ["each checkable claim the lines make"]}}
Rules:
- Write {count} lines of {round(.7 * words / count)} to {round(1.4 * words / count)} words, {words} words in total. Fewer is not enough to tell it.
  Each line is one picture on screen, never under {low} or over {high} words.
- Line 1, at most {RULES['hook_words_max']} words, is the strangest true thing about the topic, told as a plain fact about
  something the viewer owns, uses or did today.
- Then tell what happened or how it works in order, so each line makes the viewer want the next one. Do not
  announce anything ("here is", "by the end", "the question is"); just tell it.
- Every line has something you could film: a thing, a place, a person doing something.
- The last line is one more true detail about the thing in line 1, so the video can start over. No moral, no
  summary, no "subscribe".
- Never say I or we, and do not invent a scene that happened to you.
- State only what you are sure of. Leave out a number or a name rather than guess it.
- Write numbers as words. No emoji, hashtags, dashes, colons or stage directions.

{VOICE[brief["language"]]}"""]
    if errors:
        parts.append("YOUR PREVIOUS ANSWER WAS REJECTED:\n" + json.dumps(previous, ensure_ascii=False)[:4000]
                     + "\nERRORS:\n" + "\n".join(f"- {e}" for e in errors) + "\nCopy every line that has no error word for word. "
                     "Rewrite only the lines named above. If words are missing, add new lines between the old ones or finish "
                     "a thought that stops short. Return the corrected full JSON.")
    return "\n\n".join(parts)


def target_words(brief):
    return round(brief["length_s"] * RULES["script_wpm"] / 60)


def script_problems(answer, brief):
    lines = answer.get("lines") if isinstance(answer, dict) else None
    if not isinstance(lines, list) or not lines or not all(isinstance(l, str) and l.strip() for l in lines):
        return ['"lines" must be a list of non-empty strings']
    errors = []
    low, high = RULES["line_words"]
    for i, line in enumerate(lines, 1):
        n = len(line.split())
        if not low <= n <= high:
            errors.append(f"line {i} has {n} words, it needs {low}-{high}: {line!r}")
        if re.search(r"\d", line):
            errors.append(f"line {i} has digits, write the number as words: {line!r}")
        if re.search(r"[#*_\[\]{}<>\u2013\u2014]", line):
            errors.append(f"line {i} has a symbol the voice cannot read: {line!r}")
    if len(lines[0].split()) > RULES["hook_words_max"]:
        errors.append(f"the hook has {len(lines[0].split())} words, at most {RULES['hook_words_max']}")
    total, target = sum(len(l.split()) for l in lines), target_words(brief)
    if abs(total - target) > target * RULES["script_words_tolerance"]:
        errors.append(f"{total} words in total, about {target} are needed for {brief['length_s']} seconds: "
                      + (f"add {target - total} words, with more of what happens and how" if total < target else f"cut {total - target}"))
    errors += [f"line {i + 1}: {why}" if i is not None else why for i, why in spoken.problems(lines, brief["language"])]
    return errors


def write_script(episode, brief, ask, repairs=5):
    best = answer = errors = None       # answer is what the next try repairs, best what is kept if none passes
    for _ in range(repairs + 1):
        try:
            new = PS.extract_json(ask(script_prompt(brief, errors, answer)))
        except ValueError as exc:
            if answer is None:
                errors = [f"the answer is not JSON ({exc})"]
                best = best or (None, errors)
            continue
        if brief["language"] == "en" and isinstance(new, dict) and isinstance(new.get("lines"), list):
            new["lines"] = [speak_english(line) if isinstance(line, str) else line for line in new["lines"]]
        found = script_problems(new, brief)
        if best is None or best[0] is None or len(found) < len(best[1]):
            best = (new, found)
        if not found:
            break
        if new == answer:
            answer = errors = None      # it returned the same text again, so start over
        elif answer is None or len(found) <= len(errors):
            answer, errors = new, found
    answer, errors = best
    if errors:
        write_json(episode / "script" / "rejected.json", {"errors": errors, "answer": answer})
        raise Stop("the LLM gave no usable script (script/rejected.json has its best answer):\n  "
                   + "\n  ".join(errors[:8]) + f"\nWrite {script_path(episode, brief['language'])} by hand, "
                   "one line per picture, and run again")
    path = script_path(episode, brief["language"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(l.strip() for l in answer["lines"]) + "\n", encoding="utf-8")
    facts = [str(f) for f in answer.get("facts") or []]
    (episode / "script" / "facts-to-check.md").write_text(
        "# Claims an LLM wrote, not verified\n\n" + "".join(f"- [ ] {f}\n" for f in facts), encoding="utf-8")
    print(f"            {len(answer['lines'])} lines, {len(facts)} claims to check in script/facts-to-check.md")


# ---------------------------------------------------------------- voice

def lay_track(utterances, pause, tail, fps):
    """Join the lines with one fixed pause: [(samples, rate, [(word, start, end)])] ->
    (track, rate, [(word, start, end)] per line in film seconds, [frames per line]).

    A beat runs from the first sound of its line to the first sound of the next, on whole frames, so
    the picture changes with the sentence and the clips add up to the track."""
    lead, release = 0.05, 0.12        # around the voiced part, so no consonant is clipped
    rate = utterances[0][1]
    chunks, lines, starts, at = [], [], [], 0
    for i, (samples, line_rate, words) in enumerate(utterances):
        if line_rate != rate:
            raise Stop(f"line {i + 1} is at {line_rate} Hz, the first at {rate} Hz")
        first, last = line_captions.voiced_span(samples, rate)
        first, last = min(first, words[0][1]), max(last, words[-1][2])
        a = max(0, round((first - lead) * rate))
        b = min(len(samples), round((last + release) * rate))
        starts.append(at)
        shift = at / rate - a / rate
        lines.append([(w, max(0.0, s + shift), e + shift) for w, s, e in words])
        quiet = tail if i == len(utterances) - 1 else pause
        # round each line up to whole frames: the next line starts on a frame, where its picture does
        frames = int(np.ceil(((b - a) / rate + quiet) * fps))
        chunk = np.zeros(round(frames * rate / fps))
        chunk[:b - a] = samples[a:b]
        chunks.append(chunk)
        at += len(chunk)
    track = np.concatenate(chunks)
    edges = [round(s / rate * fps) for s in starts] + [round(len(track) / rate * fps)]
    return track, rate, lines, [b - a for a, b in zip(edges, edges[1:])]


def make_voice(episode, lang, models):
    voice = RULES["voice"][lang]
    if voice["adapter"] == "piper":
        doc = episode / "episode.json"
        body = read_json(doc) if doc.is_file() else {"slug": episode.name, "format": "short"}
        body.setdefault("narration", {k: voice[k] for k in ("adapter", "interpreter", "script", "voice")})
        write_json(doc, body)
        if not (ROOT / body["narration"]["interpreter"]).is_file():
            raise Stop(f"the Greek voice is not installed here ({body['narration']['interpreter']}); "
                       "it lives on the PC. Run there, or use an English brief")
        request = ME.narration_request(episode, lang)
    else:
        if voice["adapter"] == "kokoro" and not (Path(models) / "kokoro-v1.0.onnx").is_file():
            raise Stop(f"no Kokoro model in {models}; pass --models")
        request = ME.narration_request(episode, lang, narrator=voice["voice"])
        request["speed"] = voice.get("speed", 1.0)
    if voice["adapter"] == "eleven":
        print(f"            {voice['name']} (ElevenLabs), {sum(len(u['text']) for u in request['utterances'])} characters; "
              "lines already recorded cost nothing")
    write_json(episode / "script" / f"narration-request{lang_suffix(lang)}.json", request)
    args = SimpleNamespace(lang=lang, models=models)
    run(ME.commands("narration", episode, args)[0])
    run(ME.commands("captions", episode, args)[0])       # word_marks.py only: the timeline below is ours

    utterances = []
    for u in read_json(manifest_path(episode, lang))["utterances"]:
        rate, samples = line_captions.read_wav(episode / "vo" / u["file"])
        words = line_captions.exact_marks(episode, u, lang)
        if words is None:
            print(f"            {u['id']}: no exact word times, spread over the voiced part")
            words = line_captions.place_words(u["text"], *line_captions.voiced_span(samples, rate))
        utterances.append((samples, rate, words))
    track, rate, lines, frames = lay_track(utterances, RULES["pause_seconds"], RULES["tail_seconds"], MODE.fps)
    sound_v3.write_wav(track_path(episode, lang), track, rate)
    names = [f"b{i:02d}" for i in range(1, len(lines) + 1)]
    write_json(words_path(episode, lang), lines)
    write_json(shot_lengths_path(episode, lang), {n: f / MODE.fps for n, f in zip(names, frames)})
    begin, timing = 0, {}
    for name, words, count in zip(names, lines, frames):
        timing[name] = [{"word": w, "start": round(max(0.0, s - begin / MODE.fps), 3),
                         "end": round(e - begin / MODE.fps, 3)} for w, s, e in words]
        begin += count
    write_json(word_timing_path(episode, lang), timing)
    spoken = sum(len(l) for l in lines)
    print(f"            {len(track) / rate:.1f} s, {spoken} words, {spoken / (len(track) / rate / 60):.0f} words a minute")


# ---------------------------------------------------------------- plan

def beats_of(episode, lang):
    lengths = read_json(shot_lengths_path(episode, lang))
    timing = read_json(word_timing_path(episode, lang))
    return [{"name": n, "seconds": round(s, 2), "text": " ".join(w["word"] for w in timing[n])}
            for n, s in lengths.items()]


def plan_prompt(beats, catalog, errors=None, previous=None):
    parts = [f"""You choose the 3D pictures of a vertical short video. One beat is one spoken line and one picture.
Return ONE JSON object: {{"beats": {{"<beat name>": {{...}}, ...}}}}, one entry for every beat below and no other.
Each beat entry:
  "scene":   a scene name from the catalog, the one that shows what the line says
  "params":  optional, only parameters that scene declares
  "cut":     "travel" (one continuous camera move, the default) or "transform" (quick cuts between views and
             close-ups). The first beat is "transform", and so is any beat with a surprise that lasts over 3 seconds
  "shots":   optional [{{"view": "<view of that scene>", "to": "<another view of it>"}}], one continuous move. Name it
             when the line is about one part of the scene and end the move on that part; it replaces "cut"
  "labels":  optional, at most 1 [{{"text": "<= {RULES['label_chars_max']} chars", "anchor": "<anchor of that scene>", "at": "word:<a word of that line>"}}]
  "actions": optional [{{"name": "<action of that scene>", "at": "word:<a word of that line>"}}]
Rules:
- The picture shows the line's subject literally where a scene allows it. Read the scene descriptions.
- Use an action whenever the scene has one that fits: something should happen on the key word.
- The same scene at most {RULES['same_scene_run_max']} beats in a row. Return to the opening scene near the end.
- Labels on at most half of the beats, only for what the viewer could not name. The captions already show every word.
- Use only names from the catalog.""",
             "SCENE CATALOG\n" + PS.catalog_digest(catalog),
             "BEATS (name, seconds, line)\n" + "\n".join(f"- {b['name']} ({b['seconds']} s): {b['text']}" for b in beats)]
    if errors:
        parts.append("YOUR PREVIOUS ANSWER WAS REJECTED:\n" + (json.dumps(previous)[:6000] if previous else "(not JSON)")
                     + "\nERRORS:\n" + "\n".join(f"- {e}" for e in errors[:40]) + "\nReturn the corrected full JSON.")
    return "\n\n".join(parts)


def plan_problems(board, beats, catalog, timing=None):
    """The catalog validator plus what a short needs: a picture per line, variety, little text, real words."""
    board = board if isinstance(board, dict) else {}
    lengths = {b["name"]: b["seconds"] for b in beats}
    errors = SB.validate(board, catalog, lengths)
    planned = board.get("beats")
    if not isinstance(planned, dict):
        return errors
    errors += [f"beat '{n}' has no entry" for n in lengths if n not in planned]
    run_of, labelled = [], 0
    for name in (n for n in lengths if n in planned):
        beat = planned[name]
        labels = beat.get("labels") or []
        labelled += bool(labels)
        if len(labels) > 1:
            errors.append(f"beat '{name}': at most 1 label")
        errors += [f"beat '{name}': label {l['text']!r} is over {RULES['label_chars_max']} characters"
                   for l in labels if len(l.get("text", "")) > RULES["label_chars_max"]]
        run_of = run_of + [name] if run_of and planned[run_of[-1]].get("scene") == beat.get("scene") else [name]
        if len(run_of) == RULES["same_scene_run_max"] + 1:
            errors.append(f"beats {', '.join(run_of)} all use '{beat.get('scene')}': change the scene")
        if timing is not None:
            for item in labels + (beat.get("actions") or []):
                if str(item.get("at", "")).startswith("word:"):
                    SB.when(item["at"], lengths[name], timing.get(name, []),
                            warn=lambda m, name=name: errors.append(f"beat '{name}': {m.strip()}"))
    if labelled > max(1, len(lengths) / 2):
        errors.append(f"{labelled} of {len(lengths)} beats have a label, at most half")
    return errors


def make_plan(episode, lang, ask, replan=False):
    beats, catalog = beats_of(episode, lang), SB.load_catalog()
    timing = read_json(word_timing_path(episode, lang))
    path = storyboard_path(episode, lang)

    def check(board, beats, catalog):
        return plan_problems(board, beats, catalog, timing)
    if path.is_file() and not replan:
        errors = check(read_json(path), beats, catalog)
        if errors:
            raise Stop(f"{path.name} does not fit this script:\n  " + "\n  ".join(errors[:12])
                       + "\nFix it, or pass --replan for a new one")
        return
    board, errors = PS.plan(beats, catalog, ask, prompt=plan_prompt, check=check)
    if errors:
        write_json(episode / "storyboard-rejected.json", {"errors": errors, "board": board})
        raise Stop("the LLM gave no valid storyboard (storyboard-rejected.json):\n  " + "\n  ".join(errors[:12]))
    write_json(path, board)


# ---------------------------------------------------------------- render

def blender_command():
    """How to start the beat builder: the PC's Blender, or a Python that has bpy (the cloud checks)."""
    script = str(ROOT / "tools" / "blender" / "storyboard_beats.py")
    if os.environ.get("STORYLOOM_BPY_PYTHON"):
        return [os.environ["STORYLOOM_BPY_PYTHON"], script, "--"]
    exe = blender_executable(ROOT)
    if not exe.is_file():
        raise Stop(f"no Blender at {exe}; set BLENDER_EXE")
    return [str(exe), "--background", "--factory-startup", "--python-exit-code", "1", "--python", script, "--"]


def render_dir(episode, lang, profile):
    return episode / "renders" / f"{profile}{lang_suffix(lang)}"


def render_keys(episode, lang, profile, taa=None):
    """{beat: digest of everything its picture depends on}."""
    board = read_json(storyboard_path(episode, lang))["beats"]
    lengths, timing = read_json(shot_lengths_path(episode, lang)), read_json(word_timing_path(episode, lang))
    return {n: digest(board[n], lengths[n], timing[n], PROFILES[profile]["resolution"], taa) for n in lengths}


def make_render(episode, lang, profile, taa=None):
    out = render_dir(episode, lang, profile)
    out.mkdir(parents=True, exist_ok=True)
    keys = render_keys(episode, lang, profile, taa)
    for name, key in keys.items():
        done = out / f"{name}.key"
        if (out / f"{name}.mp4").is_file() and done.is_file() and done.read_text() == key:
            print(f"            {name}: unchanged")
            continue
        run(blender_command() + ["--episode", str(episode), "--lang", lang, "--beat", name, "--out", str(out),
                                 "--profile", profile, "--no-video-system", "--force"]
            + (["--taa", str(taa)] if taa else []))
        done.write_text(key)       # after the render: a run that dies leaves no key, and the beat renders again


# ---------------------------------------------------------------- assemble

def sound_cues(board, lengths, timing):
    """[(second, sound, dB)]: a sound on each thing that happens, from the reel's own set. The first
    picture and the last have their own; between them scene changes, labels and actions take turns."""
    rules = RULES["sound"]
    turn = {kind: sound_pack.turns(rules[kind]) for kind in ("scene_change", "label", "action")}
    happens, at, previous = [], 0.0, None
    for name, seconds in lengths.items():
        beat = board[name]
        if previous is not None and beat["scene"] != previous:
            happens.append((at, 0, "scene_change"))
        for order, kind, items in ((1, "action", beat.get("actions")), (2, "label", beat.get("labels"))):
            for item in items or []:
                if item.get("at") is not None:
                    happens.append((at + SB.when(item["at"], seconds, timing[name], default=0.0), order, kind))
        previous, last, at = beat["scene"], at, at + seconds
    cues = [(0.0, *sound) for sound in rules["first_picture"]]
    taken = [0.0] + ([last] if last > 0 else [])
    if last > 0:
        cues += [(last, *sound) for sound in rules["last_picture"]]
    # a scene change keeps its sound when a label or an action falls next to it
    for t, _, kind in sorted(happens, key=lambda h: (h[1], h[0])):
        if all(abs(t - other) >= rules["min_gap_seconds"] for other in taken):
            taken.append(t)
            cues.append((t, kind, None))
    return [(t, *next(turn[name])) if db is None else (t, name, db) for t, name, db in sorted(cues, key=lambda c: c[0])]


def burn_captions(source, words, out):
    """Draw the word captions on every frame. Same settings and code as the published shorts."""
    meta = qc.probe(source)
    size = (meta["width"], meta["height"])
    phrases, cfg = render._burned_captions(words, MODE)
    for phrase in phrases:
        try:
            captions_v3.layout_caption(phrase, size, cfg)
        except ValueError as exc:
            raise Stop(f"caption does not fit: {exc}") from None
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(source), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    writer = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{size[0]}x{size[1]}", "-r", str(MODE.fps), "-i", "-", "-c:v", "libx264", "-crf", "17",
                               "-preset", "medium", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    from PIL import Image
    i, frame_bytes = 0, size[0] * size[1] * 3
    while True:
        raw = reader.stdout.read(frame_bytes)
        if len(raw) < frame_bytes:
            break
        t = i / MODE.fps
        phrase = captions_v3.active_phrase(phrases, t)
        if phrase:
            raw = captions_v3.render_caption(Image.frombytes("RGB", size, raw), phrase, t, cfg)[0].tobytes()
        writer.stdin.write(raw)
        i += 1
    writer.stdin.close()
    if writer.wait() or reader.wait():
        raise Stop("ffmpeg failed while burning the captions")


def film_words(episode, lang):
    return [Word(w, s, e) for line in read_json(words_path(episode, lang)) for w, s, e in line]


def make_master(episode, lang, profile, final):
    lengths, timing = read_json(shot_lengths_path(episode, lang)), read_json(word_timing_path(episode, lang))
    board = read_json(storyboard_path(episode, lang))["beats"]
    width, height = PROFILES[profile]["resolution"]
    out = master_path(episode, lang, final)
    tmp = render_dir(episode, lang, profile)
    clips = [tmp / f"{n}.mp4" for n in lengths]
    chains = [f"[{i}:v]fps={MODE.fps},scale={width}:{height},setsar=1,tpad=stop_mode=clone:stop_duration=1,"
              f"trim=end_frame={round(s * MODE.fps)},setpts=PTS-STARTPTS[v{i}]" for i, s in enumerate(lengths.values())]
    joined, captioned = tmp / "joined.mp4", tmp / "captioned.mp4"
    run(["ffmpeg", "-y", "-v", "error", *[x for c in clips for x in ("-i", str(c))], "-filter_complex",
         ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1[v]",
         "-map", "[v]", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(joined)])
    words = film_words(episode, lang)
    burn_captions(joined, words, captioned)

    voice, rate = sound_v3.read_wav(track_path(episode, lang))
    voice = sound_v3.resample_to(voice, rate)
    mixed, report = sound_pack.mix_reel(voice, sound_cues(board, lengths, timing), AUDIO["lufs_integrated"],
                                        AUDIO["true_peak_max_dbtp"])
    wav, srt = tmp / "mix.wav", episode / "vo" / f"short-captions{lang_suffix(lang)}.srt"
    sound_v3.write_wav(wav, mixed)
    write_json(episode / "qc" / "short-sound.json", report)
    captions_srt([{"words": line} for line in read_json(words_path(episode, lang))], srt)
    tag = {"en": "eng", "el": "ell"}[lang]
    partial = out.with_name(out.stem + ".part.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(captioned), "-i", str(wav), "-i", str(srt), "-map", "0:v", "-map", "1:a",
         "-map", "2:s", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-c:s", "mov_text",
         "-metadata:s:s:0", f"language={tag}", "-movflags", "+faststart", str(partial)])
    os.replace(partial, out)
    joined.unlink()
    captioned.unlink()


# ---------------------------------------------------------------- qc

def check_master(episode, lang, final):
    out = master_path(episode, lang, final)
    result = qc.gate(qc.analyze(out, film_words(episode, lang)), MODE)
    if not final:
        # a draft is small on purpose
        result["findings"] = [f for f in result["findings"] if f["code"] != "final-canvas"]
        levels = {f["level"] for f in result["findings"]}
        result["verdict"] = "FAIL" if "error" in levels else "WARN" if levels else "PASS"
    result["draft"] = not final
    write_json(episode / "qc" / f"{out.stem}.json", result)
    render.contact_sheet(out, episode / "qc" / f"{out.stem}.jpg")
    for f in result["findings"]:
        print(f"            {f['level']}: {f['message']}")
    print(f"            {result['verdict']}: {out}")
    return result["verdict"]


# ---------------------------------------------------------------- run

def run(argv):
    code = subprocess.run([str(a) for a in argv], cwd=ROOT).returncode
    if code:
        raise Stop(f"{Path(str(argv[1] if str(argv[0]) == sys.executable else argv[0])).name} failed (exit {code})")


def stage_inputs(stage, episode, lang, profile, taa=None):
    """Digest of what a stage was built from. A finished stage runs again when it changes."""
    suffix = lang_suffix(lang)
    script, board = script_path(episode, lang), storyboard_path(episode, lang)
    clock = [shot_lengths_path(episode, lang), word_timing_path(episode, lang)]
    return {"script": lambda: digest(lang),
            "voice": lambda: digest(script, episode / "script" / "pronounce.json", RULES["voice"][lang],
                                    RULES["pause_seconds"], RULES["tail_seconds"]),
            "plan": lambda: digest(board, *clock),
            "render": lambda: digest(profile, taa, board, *clock),
            "assemble": lambda: digest(profile, taa, board, *clock, track_path(episode, lang), MODE.raw["caption"],
                                       RULES["sound"], sound_pack.CATALOGUE),
            "qc": lambda: digest(episode / f"{episode.name}{suffix}{'' if profile == 'short' else '-draft'}.mp4", MODE.raw)}[stage]()


def outputs_of(stage, episode, lang, profile):
    final = profile == "short"
    return {"script": [script_path(episode, lang)],
            "voice": [track_path(episode, lang), words_path(episode, lang), shot_lengths_path(episode, lang),
                      word_timing_path(episode, lang)],
            "plan": [storyboard_path(episode, lang)],
            "render": [render_dir(episode, lang, profile) / f"{n}.mp4" for n in
                       (read_json(shot_lengths_path(episode, lang)) if shot_lengths_path(episode, lang).is_file() else {"b01": 0})],
            "assemble": [master_path(episode, lang, final)],
            "qc": [episode / "qc" / f"{master_path(episode, lang, final).stem}.json"]}[stage]


def read_brief(args):
    if args.brief:
        brief = read_json(args.brief)
    elif args.topic:
        brief = {"topic": args.topic, "title": args.topic}
    else:
        path = args.episode / "brief.json"
        brief = read_json(path) if path.is_file() else {"topic": args.episode.name}
    if brief.get("kind", "short") != "short":
        raise Stop("this brief is long-form; use tools/make_episode.py")
    brief["topic"] = str(brief.get("topic") or "").strip()
    if not brief["topic"]:
        raise Stop("the brief has no topic")
    brief["language"] = args.lang or brief.get("language") or "en"
    brief["length_s"] = int(args.seconds or brief.get("length_s") or 45)
    return brief


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--brief", type=Path, help="a request the console saved")
    source.add_argument("--topic")
    source.add_argument("--episode", type=Path, help="an existing work/short-* folder")
    ap.add_argument("--lang", choices=["el", "en"], help="default: the brief's language, else en")
    ap.add_argument("--seconds", type=int, help="target length (default: the brief's, else 45)")
    ap.add_argument("--final", action="store_true", help="1080x1920 render; without it a 540x960 draft")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--from", dest="first", choices=STAGES, help="run again from this stage")
    ap.add_argument("--until", choices=STAGES, help="stop after this stage")
    ap.add_argument("--replan", action="store_true", help="replace the storyboard")
    ap.add_argument("--ask-cmd", help="LLM command (prompt on stdin, answer on stdout) instead of the free local one")
    ap.add_argument("--models", default=str(ROOT / "models" / "kokoro"))
    ap.add_argument("--taa", type=int, help="render samples, for a quick probe")
    args = ap.parse_args(argv)
    try:
        return build(args)
    except (Stop, ConnectionError, sound_pack.Missing) as exc:
        print(f"\nstopped: {exc}", file=sys.stderr)
        return 1


def build(args):
    if args.episode:
        args.episode = args.episode if args.episode.is_absolute() else ROOT / args.episode
        if not args.episode.is_dir():
            raise Stop(f"{args.episode} does not exist")
    brief = read_brief(args)
    if args.dry_run and not args.episode:
        print(f"would open work/short-{slug_of(brief.get('title') or brief['topic'])} and run: {', '.join(STAGES)}")
        return 0
    episode = args.episode or open_episode(brief)
    lang, profile = brief["language"], "short" if args.final else "short-draft"
    if args.ask_cmd:
        ask = PS.command_ask(args.ask_cmd)
    else:
        from ask_free import ask
    work = {"script": lambda: write_script(episode, brief, ask),
            "voice": lambda: make_voice(episode, lang, args.models),
            "plan": lambda: make_plan(episode, lang, ask, args.replan),
            "render": lambda: make_render(episode, lang, profile, args.taa),
            "assemble": lambda: make_master(episode, lang, profile, args.final),
            "qc": lambda: check_master(episode, lang, args.final)}
    state_path = episode / "qc" / "make-short.json"
    state = read_json(state_path) if state_path.is_file() else {}
    print(f"{episode.name} ({lang}, {profile})")
    if not args.dry_run and (not args.until or STAGES.index(args.until) >= STAGES.index("assemble")):
        sound_pack.require()       # known now, not after the render
    verdict, redo = None, False
    for stage in STAGES[:STAGES.index(args.until) + 1 if args.until else None]:
        redo = redo or stage == args.first or (stage == "plan" and args.replan)
        record = state.get(f"{stage}:{lang}:{profile}" if stage in STAGES[3:] else f"{stage}:{lang}")
        ready = all(p.is_file() for p in outputs_of(stage, episode, lang, profile))
        # a script someone wrote is theirs, and --from never replaces it
        done = ready if stage == "script" else (not redo and ready and record is not None
                                                and record["inputs"] == stage_inputs(stage, episode, lang, profile, args.taa))
        if done:
            print(f"[{stage:8}] done")
            verdict = (record or {}).get("verdict", verdict)
            continue
        print(f"[{stage:8}] {'would run' if args.dry_run else 'running'}", flush=True)
        redo = redo or args.dry_run
        if args.dry_run:
            continue
        result = work[stage]()
        record = {"finished": datetime.now().isoformat(timespec="seconds"),
                  "inputs": stage_inputs(stage, episode, lang, profile, args.taa)}
        if stage == "qc":
            record["verdict"] = verdict = result
        state[f"{stage}:{lang}:{profile}" if stage in STAGES[3:] else f"{stage}:{lang}"] = record
        write_json(state_path, state)
    if args.dry_run or args.until and args.until != "qc":
        return 0
    if not args.final:
        print(f"draft: {master_path(episode, lang, False)}\n"
              f"full quality: python tools/make_short.py --episode {os.path.relpath(episode, ROOT)} --final")
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
