"""A stand-in for the sound pack, which is not in git: every name of workflow/sound_pack.json, with
noise in place of the audio and a catalogue that carries its checksums."""
import json
import subprocess
from pathlib import Path

import numpy as np

from storyloom import sound_pack

REAL = Path(sound_pack.ROOT) / "workflow" / "sound_pack.json"
_built = {}


def _flac(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(sound_pack.SR), "-ac", "2", "-i", "pipe:0",
                    "-compression_level", "0", str(path)], input=pcm, check=True)
    return sound_pack.digest(path)


def build(folder):
    """Write the files and their catalogue once a run -> the folder."""
    if _built.get("folder"):
        return _built["folder"]
    data = json.loads(REAL.read_text(encoding="utf-8"))
    noise = np.random.default_rng(1)
    for name, cue in data["music"].items():
        n = round((cue["bars"] * 240 / cue["bpm"] + 2) * sound_pack.SR)
        x = np.repeat(noise.uniform(-0.1, 0.1, (n, 1)), 2, axis=1)
        cue["sha256"] = _flac(folder / "music" / f"{name}.flac", x)
    for name, sfx in data["sfx"].items():
        n = round((sfx["at"] + 0.2) * sound_pack.SR)
        x, hit = np.zeros((n, 2)), round(sfx["at"] * sound_pack.SR)
        x[hit:] = noise.uniform(-0.1, 0.1, (n - hit, 1))
        sfx["sha256"] = _flac(folder / "sfx" / f"{name}.flac", x)
    (folder / "catalogue.json").write_text(json.dumps(data), encoding="utf-8")
    _built["folder"] = folder
    return folder


def install(monkeypatch, tmp_path_factory):
    """Point sound_pack at the stand-in for one test."""
    folder = build(_built.get("folder") or tmp_path_factory.mktemp("sound-pack"))
    monkeypatch.setenv("STORYLOOM_SOUND_PACK", str(folder))
    monkeypatch.setattr(sound_pack, "CATALOGUE", folder / "catalogue.json")
    sound_pack.catalogue.cache_clear()
    sound_pack.load.cache_clear()
    return folder


def uninstall():
    sound_pack.catalogue.cache_clear()
    sound_pack.load.cache_clear()
