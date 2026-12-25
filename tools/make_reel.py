"""A reel made of one cloud of cubes that changes shape on the words, no cuts.

    python tools/make_reel.py --episode work/reel-paper-mill --draft    # 540x960, 12 frames a second, seconds of work
    python tools/make_reel.py --episode work/reel-paper-mill            # 1080x1920 at the reel's own rate
    python tools/make_reel.py --episode work/reel-paper-mill --gl d3d11 # on the PC, with the graphics card

First time: `npm install` in tools/cubes, then `npx playwright install chromium` there. A machine that already
has Playwright and its browser needs only `npm install --omit=optional`.

The episode folder holds script/narration-en.md, vo/voice.mp3 (not in git), words.json (one list a line,
{"w", "s", "e"} in seconds), reel.json (length, rate, sound cues) and reel.js (shapes, camera, labels).
Sound is the voice and effects from the sound pack, no music. An interrupted render goes on from the
frames that exist; --fresh throws them away, which a change to the picture needs.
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
from storyloom import qc, render, sound_pack, sound_v3  # noqa: E402
from storyloom.config import load_config  # noqa: E402

DRAFT = {"width": 540, "fps": 12}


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
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(folder / reel["voice"]["file"]), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    voice, n = np.frombuffer(raw, np.float32).astype("float64"), round(reel["duration"] * rate)
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    fade = round(0.1 * rate)
    voice[-fade:] *= np.linspace(1, 0, fade)
    track, _ = sound_pack.mix_reel(voice, [tuple(c) for c in reel["cues"]], rule["lufs_integrated"], rule["true_peak_max_dbtp"])
    sound_v3.write_wav(out, track, rate)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=Path, required=True)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--jobs", type=int, default=3, help="browsers drawing at once")
    ap.add_argument("--gl", help="Chromium's --use-angle backend; without it the frames are drawn on the processor")
    ap.add_argument("--fresh", action="store_true", help="draw every frame again")
    args = ap.parse_args(argv)
    folder = args.episode.resolve()
    found = problems(folder) + sound_pack.check()
    if found:
        raise SystemExit("\n".join(found))
    reel = json.loads((folder / "reel.json").read_text(encoding="utf-8"))
    width, fps = (DRAFT["width"], DRAFT["fps"]) if args.draft else (1080, reel["fps"])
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
