"""The house sounds: six music cues and 46 effects, laid over a film.

The owner approved them by ear on 2026-12-24, after rejecting the sounds this repository synthesises
(sound_v3 to v5, tools/sound_design.py, tools/music_bed.py). They are played from the owner's sample
libraries. This repository is public and such libraries are not licensed for passing sounds on as loose
files, so git holds the list (workflow/sound_pack.json, with a checksum for each file) and the audio lives
in assets/sound-pack/ on the PC, or wherever STORYLOOM_SOUND_PACK points.

    python -m storyloom.sound_pack        # is the pack here and whole?

Levels: `sfx` files sit at the level they were approved at against a voice whose 100 ms frames have a
median of VOICE_DB while it speaks. Whatever level a narration has, effects and music move with it.
"""
import hashlib
import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d

from storyloom import sound_v3

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "workflow" / "sound_pack.json"
SR = 48000
VOICE_DB = -20.0
FRAME = SR // 10
SPEAKING_RANGE_DB = 22.0      # a frame this far under the loudest one is a pause


class Missing(RuntimeError):
    """The audio is not on this machine; the message says where it goes."""


def folder():
    return Path(os.environ.get("STORYLOOM_SOUND_PACK") or ROOT / "assets" / "sound-pack")


@lru_cache(maxsize=None)
def catalogue():
    return json.loads(CATALOGUE.read_text(encoding="utf-8"))


def path_of(kind, name):
    if name not in catalogue()[kind]:
        raise KeyError(f"no {kind} called {name!r} in {CATALOGUE.name}")
    return folder() / kind / f"{name}.flac"


def digest(path):
    """Checksum of the sound in a FLAC file: its stream header and its frames. Tags are left out, because
    project storage adds a provenance tag to every media file that goes through it."""
    data = Path(path).read_bytes()
    at = 0
    if data[:3] == b"ID3":
        a, b, c, d = data[6:10]
        at = 10 + (a << 21 | b << 14 | c << 7 | d)
    if data[at:at + 4] != b"fLaC":
        return "not a FLAC file"
    at += 4
    kept, last = b"", False
    while not last and at + 4 <= len(data):
        kind, size = data[at], int.from_bytes(data[at + 1:at + 4], "big")
        last = bool(kind & 0x80)
        if kind & 0x7F == 0:
            kept = data[at + 4:at + 4 + size]
        at += 4 + size
    return hashlib.sha256(kept + data[at:]).hexdigest()[:16]


def check():
    """What is wrong with the pack on this machine, one line per file; [] when it is whole."""
    problems = []
    for kind, entries in catalogue().items():
        for name, entry in entries.items():
            path = path_of(kind, name)
            if not path.is_file():
                problems.append(f"missing: {kind}/{name}.flac")
            elif digest(path) != entry["sha256"]:
                problems.append(f"not the approved file: {kind}/{name}.flac")
    return problems


def require():
    """Stop before a long mix when the pack is not here. A film never falls back to the rejected sounds."""
    problems = check()
    if problems:
        raise Missing(f"the sound pack in {folder()} is not complete ({len(problems)} files, first: {problems[0]}). "
                      "Copy the sound-pack folder there, or point STORYLOOM_SOUND_PACK at it")


@lru_cache(maxsize=64)
def load(kind, name):
    """Stereo float64 samples at 48 kHz, shape (n, 2). Shared between callers: copy before changing it."""
    path = path_of(kind, name)
    if not path.is_file():
        raise Missing(f"{path} is not on this machine")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    samples = np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)
    samples.flags.writeable = False
    return samples


# ---------------------------------------------------------------- levels

def lin(db):
    return 10.0 ** (np.asarray(db) / 20.0)


def frames_db(x):
    """RMS of each 100 ms frame in dB."""
    mono = x.mean(axis=1) if x.ndim == 2 else x
    n = len(mono) // FRAME
    return 20 * np.log10(np.sqrt((mono[:n * FRAME].reshape(n, FRAME) ** 2).mean(axis=1)) + 1e-7)


def speaking(voice):
    """(mask of the frames where someone speaks, their median level in dB)."""
    level = frames_db(voice)
    if not len(level) or level.max() < -90:
        raise ValueError("the narration is silent")
    mask = level > level.max() - SPEAKING_RANGE_DB
    return mask, float(np.median(level[mask]))


def limit(x, ceiling, look=0.004, release=0.08):
    """Peaks held under `ceiling` (linear): the gain is down before the peak arrives and eases back."""
    need = np.minimum(1.0, ceiling / np.maximum(np.abs(x).max(axis=1), 1e-9))
    low = np.flatnonzero(need < 1.0)
    if not len(low):
        return x
    k = int(look * SR)
    held = minimum_filter1d(need, 2 * k + 1)
    keep, gain, now = np.exp(-1.0 / (release * SR)), held.copy(), 1.0
    for i in range(max(0, low[0] - k), min(len(gain), low[-1] + k + int(release * 8 * SR))):
        now = min(held[i], 1.0 - (1.0 - now) * keep)
        gain[i] = now
    return x * np.minimum(uniform_filter1d(gain, 2 * k + 1), 1.0)[:, None]


# ---------------------------------------------------------------- effects

def put(track, sound, at, gain=1.0):
    """Add `sound` to `track` from `at` seconds; what falls outside the track is dropped."""
    start = round(at * SR)
    sound, start = sound[max(0, -start):], max(0, start)
    n = min(len(sound), len(track) - start)
    if n > 0:
        track[start:start + n] += sound[:n] * gain


def lay_effects(track, cues, voice_db=VOICE_DB):
    """cues: [(seconds, name, dB against its approved level)]. The part of a sound that has to meet the
    picture (`at`: the top of a swell, the hit after a riser) lands on that second."""
    for t, name, db in cues:
        put(track, load("sfx", name), t - catalogue()["sfx"][name]["at"], lin(db + voice_db - VOICE_DB))
    return track


def turns(names):
    """Takes the names in turn, so the same sound never plays twice in a row."""
    used = 0
    while True:
        yield names[used % len(names)]
        used += 1


# ---------------------------------------------------------------- music

def bar_seconds(entry):
    return 240.0 / entry["bpm"]


def cue_audio(name, seconds, fade=0.5):
    """`seconds` of a cue. A stretch that fits starts where the whole band already plays (`enter_bar`), a
    longer one at the beginning; past the last bar of `loop_bars` it goes back to the first of them, on the beat."""
    entry, x = catalogue()["music"][name], load("music", name)
    bar, need = bar_seconds(entry), round(seconds * SR)
    first, last = (round(b * bar * SR) for b in entry["loop_bars"])
    enter = round(entry["enter_bar"] * bar * SR)
    at = enter if need <= last - enter else 0
    blend = round(bar / 4 * SR)                   # one beat
    out, done = np.zeros((need, 2)), 0
    while done < need:
        end = last if need - done > len(x) - at else len(x)
        piece = x[at:min(len(x), end + (blend if end == last else 0))].copy()
        if done:
            up = np.linspace(0.0, 1.0, blend)[:, None]
            piece[:blend] *= np.sqrt(up)
        if end == last:
            tail = min(blend, len(piece))
            piece[-tail:] *= np.sqrt(np.linspace(1.0, 0.0, tail))[:, None]
        n = min(len(piece), need - done)
        out[done:done + n] += piece[:n]
        done += end - at
        at = first
    k = min(need, round(fade * SR))
    out[-k:] *= (np.cos(np.linspace(0.0, np.pi, k)) * 0.5 + 0.5)[:, None]
    return out


def pause_lift(mask, total, lift_db, min_pause=0.6, ramp=0.3):
    """dB per sample: 0 while someone speaks, `lift_db` in the pauses longer than `min_pause`."""
    lift = np.zeros(len(mask) + 1)
    i = 0
    while i < len(mask):
        j = i
        while j < len(mask) and not mask[j]:
            j += 1
        if (j - i) * FRAME / SR >= min_pause:
            lift[i:j] = 1.0
        i = max(j, i + 1)
    k = max(1, round(ramp * SR))
    curve = np.repeat(lift, FRAME)[:total]
    curve = np.pad(curve, (0, total - len(curve)), mode="edge")
    return lift_db * minimum_filter1d(uniform_filter1d(curve, k), k)


def score(voice, sections, lift_db=0.0, silences=()):
    """The music of a film. sections: [(start, end, cue)], each held at its own distance under the voice
    (`under_voice_db`, measured on the frames where someone speaks). silences: [(start, end)] with none."""
    total = len(voice)
    mask, voice_db = speaking(voice)
    music = np.zeros((total, 2))
    for start, end, name in sections:
        end = min(end, total / SR)
        if end - start < 0.2:
            continue
        x = cue_audio(name, end - start + 0.5)
        x[:480] *= np.linspace(0.0, 1.0, 480)[:, None]
        part = np.zeros((total, 2))
        put(part, x, start)
        level = frames_db(part)
        inside = np.arange(len(level)) * FRAME / SR
        inside = (inside >= start) & (inside < end - 0.1)
        heard = level[inside & mask] if (inside & mask).any() else level[inside]
        music += part * lin(voice_db - catalogue()["music"][name]["under_voice_db"] - np.median(heard))
    if lift_db:
        music *= lin(pause_lift(mask, total, lift_db))[:, None]
    gain = np.ones(total)
    for start, end in silences:
        a, b = (min(total, max(0, round(t * SR))) for t in (start, end))
        out, back = round(0.12 * SR), round(1.2 * SR)
        gain[a:b] = 0.0
        lo = max(0, a - out)
        gain[lo:a] = np.minimum(gain[lo:a], np.linspace(1.0, 0.0, a - lo))
        hi = min(total, b + back)
        gain[b:hi] = np.minimum(gain[b:hi], np.linspace(0.0, 1.0, back)[:hi - b])
    return music * gain[:, None]


# ---------------------------------------------------------------- mixes

def stereo(voice):
    return np.repeat(voice.reshape(-1, 1), 2, axis=1) if voice.ndim == 1 or voice.shape[1] == 1 else voice


def mix_film(voice, sections, cues, lift_db=0.0, silences=()):
    """Voice at the level it came in, music and effects around it; the delivery filter sets the loudness."""
    voice = stereo(voice)
    _, voice_db = speaking(voice)
    out = voice + score(voice, sections, lift_db, silences)
    lay_effects(out, cues, voice_db)
    return limit(out, 0.89)


def mix_reel(voice, cues, lufs, true_peak):
    """Voice and effects, no music: (master, what was measured)."""
    voice = stereo(voice)
    voice = limit(voice * lin(VOICE_DB - speaking(voice)[1]), lin(-7.0), look=0.002, release=0.06)
    x = lay_effects(voice.copy(), cues)
    gain = lufs - sound_v3.integrated_lufs(x)
    for _ in range(4):
        # the encoder adds peaks of its own, so the limiter stops well under what is allowed
        y, _ = sound_v3.true_peak_limit(x * lin(gain), ceiling_db=true_peak - 1.1)
        off = lufs - sound_v3.integrated_lufs(y)
        gain += off
        if abs(off) < 0.05:
            break
    report = sound_v3.measure_all(y, [t for t, _, _ in cues])
    report["cues"] = [{"at": round(t, 3), "sound": name, "db": db} for t, name, db in cues]
    return y, report


if __name__ == "__main__":
    found = check()
    print("\n".join(found) or f"sound pack complete in {folder()}")
    sys.exit(1 if found else 0)
