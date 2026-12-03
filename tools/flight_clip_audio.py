"""Sound for the 8 s flight clip, synthesised so every thunder lands on its flash.

The schedule below mirrors BOLTS / storm() / gold() in tools/blender/flight_clip.py (that file
imports bpy, so it cannot be imported here): keep the two in step if a bolt is moved.

    python tools/flight_clip_audio.py OUT.wav
"""
import sys
import wave

import numpy as np

SR = 48000
SECONDS = 8.0
N = int(SR * SECONDS)
rng = np.random.default_rng(11)

# (time, power, distance, big)
BOLTS = [(2.12, 0.35, 24, False), (3.00, 0.45, 30, False), (3.68, 0.65, 15, False),
         (4.40, 1.00, 17.5, True), (5.12, 0.50, 24, False), (5.24, 0.55, 20, False),
         (5.86, 0.80, 19, False)]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


T = np.arange(N) / SR
STORM = smooth(1.5, 3.0, T) * (1 - smooth(5.8, 6.8, T))
GOLD = smooth(6.1, 7.4, T)


def noise():
    return rng.standard_normal(N)


def band(x, lo, hi):
    """Brick-wall band filter through the FFT with soft edges: plenty for noise."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = np.ones_like(f)
    if lo:
        gain *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi:
        gain *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(spec * gain, len(x))


def at(x, t0):
    out = np.zeros(N)
    i = int(t0 * SR)
    if i < N:
        n = min(len(x), N - i)
        out[i:i + n] = x[:n]
    return out


def env_exp(length, attack, tau):
    t = np.arange(int(length * SR)) / SR
    return np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-t / tau)


def channel():
    # wind: always there, louder and lower in the storm, thinner once he is out of it
    wind = band(noise(), 250, 2600)
    wobble = 0.65 + 0.35 * band(noise(), 0.1, 0.9) * 40
    wind *= (0.16 + 0.10 * STORM + 0.05 * GOLD) * np.clip(wobble, 0.3, 1.4)
    rumble = band(noise(), 40, 170) * (0.55 * STORM)
    mix = wind + rumble
    for t0, power, d, big in BOLTS:
        delay = 0.05 + d / 140.0
        crack = band(noise()[: int(0.25 * SR)], 1400, 9000) * env_exp(0.25, 0.002, 0.03 + 0.03 * power)
        mix += at(crack * 1.6 * power, t0 + delay * 0.3)
        tail_len = 3.2 if big else 2.0
        tail = band(noise()[: int(tail_len * SR)], 30, 260) * env_exp(tail_len, 0.06, 0.55 + 0.9 * power)
        mix += at(tail * 7.0 * power, t0 + delay)
        if big:
            tt = np.arange(int(0.9 * SR)) / SR
            mix += at(np.sin(2 * np.pi * (58 - 14 * tt) * tt) * np.exp(-tt / 0.28) * 1.1, t0 + delay)
    # the barrel roll: a pass of air
    sweep = band(noise(), 500, 4200)
    sweep *= np.exp(-((T - 7.0) / 0.28) ** 2) * 0.42
    # breaking out: a breath of release, then a warm chord for the sun
    air = band(noise(), 3000, 12000) * smooth(5.9, 6.7, T) * (1 - smooth(6.9, 7.8, T)) * 0.07
    chord = sum(np.sin(2 * np.pi * f * T + p) for f, p in
                ((110.0, 0), (164.81, 1.0), (220.0, 2.0), (277.18, 0.5), (329.63, 1.7)))
    chord *= smooth(6.2, 7.4, T) * 0.017
    return mix + sweep + air + chord


def main(path):
    left, right = channel(), channel()
    out = np.stack([left, right], axis=1)
    out *= 1.0 / np.abs(out).max() * 0.80
    out *= np.minimum(T / 0.08, 1.0)[:, None] * np.minimum((SECONDS - T) / 0.35, 1.0)[:, None]
    pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", path, f"{SECONDS:.1f}s peak {np.abs(out).max():.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
