"""A reel made of one cloud of cubes that changes shape on the words, no cuts.

    python tools/make_reel.py --new work/reel-<slug>                    # a folder to start from
    python tools/make_reel.py --episode work/reel-<slug> --voice 3      # three takes of the script, needs the ElevenLabs key
    python tools/make_reel.py --episode work/reel-<slug> --take 2       # keep the second: vo/voice.wav and words.json
    python tools/make_reel.py --episode work/reel-paper-mill --draft    # 540x960, 12 frames a second, seconds of work
    python tools/make_reel.py --episode work/reel-paper-mill            # 1080x1920 at the reel's own rate
    python tools/make_reel.py --episode work/reel-paper-mill --gl d3d11 # on the PC, with the graphics card

First time: `npm install` in tools/cubes, then `npx playwright install chromium` there. A machine that already
has Playwright and its browser needs only `npm install --omit=optional`.

The episode folder holds script/narration-en.md, vo/voice.mp3 (not in git), words.json (one list a line,
{"w", "s", "e"} in seconds), reel.json (length, rate, sound cues) and reel.js (shapes, camera, labels).
Sound is the voice and effects from the sound pack, no music. An interrupted render goes on from the
frames that exist; --fresh throws them away, which a change to the picture needs.
How a reel is written and what the user has rejected: .claude/skills/storyloom-reels/SKILL.md.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from storyloom import qc, render, sound_pack, sound_v3, spoken  # noqa: E402
from storyloom.config import load_config  # noqa: E402

DRAFT = {"width": 540, "fps": 12}
STARTER = ROOT / "tools" / "cubes" / "starter"
TAIL = 0.8      # s after the last word, for the change back to the first picture


def script_lines(folder):
    return [line.strip() for line in (folder / "script" / "narration-en.md").read_text(encoding="utf-8").splitlines() if line.strip()]


def record(folder, takes, engine_for=None):
    """The whole script read `takes` times in one go, each with its exact word times, in vo/take-<n>.*

    Every take has its own cache folder: running it again buys nothing, a new number buys a new reading."""
    sys.path.insert(0, str(ROOT / "python"))
    import eleven

    lines = script_lines(folder)
    wrong = spoken.problems(lines)
    if wrong:
        raise SystemExit("not recorded, the script does not sound spoken:\n" + "\n".join(
            f"  line {i + 1}: {what}" if i is not None else f"  {what}" for i, what in wrong))
    voice = json.loads((folder / "reel.json").read_text(encoding="utf-8"))["voice"]["name"]
    text = " ".join(lines)
    print(f"{takes} takes, {len(text)} characters each")
    for n in range(1, takes + 1):
        engine = (engine_for or (lambda cache: eleven.ElevenEngine(cache, sample_rate=sound_v3.SR)))(folder / "vo" / f"take-{n}-cache")
        pcm, rate = engine.create(text, voice)
        marks, words = eleven.word_marks(text, engine.last_alignment), []
        for line in lines:
            k = len(line.split())
            words.append([{"w": w, "s": s, "e": e} for w, s, e in marks[:k]])
            marks = marks[k:]
        sound_v3.write_wav(folder / "vo" / f"take-{n}.wav", pcm, rate)
        (folder / "vo" / f"take-{n}.json").write_text(json.dumps(words), encoding="utf-8")
        end = words[-1][-1]["e"]
        print(f"take {n}: {end:.1f} s, {sum(map(len, words)) / end * 60:.0f} words a minute  {folder.name}/vo/take-{n}.wav")


def into_lines(heard, lines, track):
    """Word times that came with a recording made elsewhere, [{"text", "start", "end"}], in the script's own words
    and lines. The word after a pause moves to where the sound comes back, as record() does."""
    sys.path.insert(0, str(ROOT / "python"))
    import eleven

    text = " ".join(lines).split()
    if [w["text"] for w in heard] != text:
        odd = next((f"{a['text']!r} for {b!r}" for a, b in zip(heard, text) if a["text"] != b), f"{len(heard)} words for {len(text)}")
        raise SystemExit(f"the recording and script/narration-en.md differ: {odd}")
    chars, starts, ends = [], [], []
    for w in heard:
        chars += [*w["text"], " "]
        starts += [w["start"]] + [w["end"]] * len(w["text"])
        ends += [w["end"]] * (len(w["text"]) + 1)
    timing = eleven.settle(track, {"characters": chars, "character_start_times_seconds": starts, "character_end_times_seconds": ends}, sound_v3.SR)
    marks = iter(eleven.word_marks(" ".join(lines), timing))
    return [[dict(zip("wse", next(marks))) for _ in line.split()] for line in lines]


def decoded(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sound_v3.SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype("float64")


def keep(folder, n):
    """Take n becomes the reel's voice, and the reel as long as it needs to be. A take is vo/take-n.wav or .mp3
    with its words in take-n.json."""
    take = next((p for p in (folder / "vo" / f"take-{n}{ext}" for ext in (".wav", ".mp3")) if p.is_file()), None)
    if not take:
        raise SystemExit(f"there is no {folder.name}/vo/take-{n}.wav or .mp3")
    reel, lines = json.loads((folder / "reel.json").read_text(encoding="utf-8")), json.loads(take.with_suffix(".json").read_text(encoding="utf-8"))
    if "text" in lines[0]:
        lines = into_lines(lines, script_lines(folder), decoded(take))
    voice = folder / "vo" / f"voice{take.suffix}"
    shutil.copyfile(take, voice)
    (folder / "words.json").write_text("[\n" + ",\n".join(" " + json.dumps(line) for line in lines) + "\n]\n", encoding="utf-8")
    reel["voice"]["file"], reel["duration"] = f"vo/{voice.name}", round(lines[-1][-1]["e"] + TAIL, 1)
    (folder / "reel.json").write_text(json.dumps(reel, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{folder.name}: take {n}, {reel['duration']} s")
    for line in lines:
        print("  ".join(f"{w['s']:.2f} {w['w']}" for w in line))


def problems(folder):
    """What would only show after the render: missing files, words out of order, cues past the end."""
    missing = [n for n in ("reel.json", "reel.js", "words.json") if not (folder / n).is_file()]
    if missing:
        return [f"{folder.name} has no {', '.join(missing)}"]
    reel, lines = (json.loads((folder / n).read_text(encoding="utf-8")) for n in ("reel.json", "words.json"))
    found = [] if (folder / reel["voice"]["file"]).is_file() else [f"no voice at {folder.name}/{reel['voice']['file']}"]
    words = [w for line in lines for w in line]
    found += [f"{a['w']!r} at {a['s']} comes after {b['w']!r} at {b['s']}" for a, b in zip(words, words[1:]) if a["s"] > b["s"]]
    if words[-1]["e"] > reel["duration"]:
        found.append(f"the last word ends at {words[-1]['e']}, the reel at {reel['duration']}")
    said = (folder / "script" / "narration-en.md").read_text(encoding="utf-8").split()
    if said != [w["w"] for w in words]:
        found.append("words.json does not say what script/narration-en.md says")
    names = sound_pack.catalogue()["sfx"]
    for at, name, _ in reel["cues"]:
        if name not in names:
            found.append(f"no sound {name!r} in the sound pack")
        if not 0 <= at < reel["duration"]:
            found.append(f"the cue {name} at {at} is outside the reel")
    return found


def frames(folder, out, width, fps, duration, jobs, gl):
    """Each process draws its own stretch of the reel into the same folder."""
    edges = [round(duration * fps * k / jobs) / fps for k in range(jobs + 1)]
    running = [subprocess.Popen(["node", str(ROOT / "tools/cubes/render.mjs"), "--reel", str(folder), "--out", str(out), "--w", str(width),
                                 "--fps", str(fps), "--from", str(a), "--to", str(b), *(["--gl", gl] if gl else [])]) for a, b in zip(edges, edges[1:])]
    failed = [p.wait() for p in running]
    want, have = round(duration * fps), len(list(out.glob("f*.jpg")))
    if any(failed) or have != want:
        raise SystemExit(f"{have} of {want} frames are there; run the same command again to go on")


def sound(folder, reel, out):
    rate, rule = sound_v3.SR, load_config()["sound"]
    voice, n = decoded(folder / reel["voice"]["file"]), round(reel["duration"] * rate)
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    fade = round(0.1 * rate)
    voice[-fade:] *= np.linspace(1, 0, fade)
    track, _ = sound_pack.mix_reel(voice, [tuple(c) for c in reel["cues"]], rule["lufs_integrated"], rule["true_peak_max_dbtp"])
    sound_v3.write_wav(out, track, rate)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--episode", type=Path)
    which.add_argument("--new", type=Path, metavar="FOLDER", help="make a reel folder from tools/cubes/starter")
    ap.add_argument("--voice", type=int, metavar="TAKES", help="record the script this many times")
    ap.add_argument("--take", type=int, metavar="N", help="use take N")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--jobs", type=int, default=3, help="browsers drawing at once")
    ap.add_argument("--gl", help="Chromium's --use-angle backend; without it the frames are drawn on the processor")
    ap.add_argument("--fresh", action="store_true", help="draw every frame again")
    args = ap.parse_args(argv)
    if args.new:
        shutil.copytree(STARTER, args.new)
        return print(f"{args.new}: write script/narration-en.md and research/sources.md first")
    folder = args.episode.resolve()
    if args.voice or args.take:
        if args.voice:
            record(folder, args.voice)
        return keep(folder, args.take) if args.take else None
    found = problems(folder) + sound_pack.check()
    if found:
        raise SystemExit("\n".join(found))
    reel = json.loads((folder / "reel.json").read_text(encoding="utf-8"))
    draft = {**DRAFT, **reel.get("draft", {})}
    width, fps = (draft["width"], draft["fps"]) if args.draft else (1080, reel["fps"])
    build = folder / "renders" / f"{width}-{fps}"
    if args.fresh and build.exists():
        shutil.rmtree(build)
    build.mkdir(parents=True, exist_ok=True)
    frames(folder, build, width, fps, reel["duration"], args.jobs, args.gl)
    sound(folder, reel, build / "sound.wav")
    master = folder / f"{folder.name}{'-draft' if args.draft else ''}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(build / "f%05d.jpg"), "-i", str(build / "sound.wav"),
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-movflags", "+faststart", "-t", str(reel["duration"]), str(master)], check=True)
    render.contact_sheet(master, build / "contact.jpg", cols=6, rows=4)
    heard, rule = qc.loudness(master), load_config()["sound"]
    print(f"{master}\n{heard}\ncontact sheet: {build / 'contact.jpg'}")
    if abs(heard["lufs_i"] - rule["lufs_integrated"]) > rule["lufs_tolerance"] or heard["true_peak_dbtp"] > rule["true_peak_max_dbtp"]:
        raise SystemExit("the master is outside the loudness rule")


if __name__ == "__main__":
    main()
