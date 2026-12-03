"""Sound for flight_clip_v2, synthesised from the picture's own beats.

The renderer writes events.json (output-time of every bolt, the strike, the slow-motion window,
the launch, the breakout and the roll). This script reads it, so the sound follows the picture
even though slow motion stretches time.

    python tools/flight_clip_audio_v2.py events.json OUT.wav

What you hear, in order: wind and soft pings from the falling shields; thunder on each flash; a held breath just before
the strike; the strike itself (crack, sub-boom, sizzle) with everything muffled through the slow
motion; a rising charge whine; the launch boom and a pass of air for the roll; then a warm chord
for the sun.
"""
import json
import sys
import wave

import numpy as np

SR = 48000
FPS = 30
FRAMES = 240
SECONDS = FRAMES / FPS
N = int(SR * SECONDS)
rng = np.random.default_rng(23)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def story_time(ev):
    """Same warp as the renderer: normal speed with a slow-motion beat, ending on the same frame."""
    f_hit = round(ev["hit"] * FPS) + 1
    frames = np.arange(1, FRAMES + 1)
    sp = 1 - 0.75 * smooth(f_hit - 5, f_hit - 1, frames) * (1 - smooth(f_hit + 10, f_hit + 17, frames))
    tw = np.concatenate([[0.0], np.cumsum(sp[:-1]) / FPS])
    tw *= ((FRAMES - 1) / FPS) / tw[-1]
    return np.interp(np.arange(N) / SR * FPS + 1, frames, tw)


def noise():
    return rng.standard_normal(N)


def band(x, lo, hi):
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
    if 0 <= i < N:
        n = min(len(x), N - i)
        out[i:i + n] = x[:n]
    return out


def env_exp(length, attack, tau):
    t = np.arange(int(length * SR)) / SR
    return np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-t / tau)


def window(T, a, b, ramp=0.08):
    return smooth(a - ramp, a, T) * (1 - smooth(b, b + ramp, T))


def channel(ev, T, ST):
    storm = smooth(1.5, 3.0, ST) * (1 - smooth(5.8, 6.8, ST))
    gold = smooth(6.1, 7.4, ST)
    # bed: wind, a low rumble in the cloud, hiss of rain
    wind = band(noise(), 250, 2600)
    wobble = np.clip(0.65 + 0.35 * band(noise(), 0.1, 0.9) * 40, 0.3, 1.4)
    wind *= (0.15 + 0.10 * storm + 0.04 * gold) * wobble
    rumble = band(noise(), 40, 170) * (0.5 * storm)
    rain = band(noise(), 2500, 11000) * (0.02 * storm)
    mix = wind + rumble + rain
    # the falling shields: soft metallic pings through the storm
    for _ in range(26):
        tp = rng.uniform(1.9, 6.3)
        i = int(tp * SR)
        if i < N and storm[i] > 0.4:
            f0 = rng.choice((1568.0, 1760.0, 1976.0, 2349.0, 2637.0))
            tt = np.arange(int(0.45 * SR)) / SR
            ping = (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.01 * tt)) * np.exp(-tt / 0.12)
            mix += at(ping * rng.uniform(0.02, 0.05), tp)
    # thunder on every flash
    for b in ev["bolts"]:
        t0, power, d, big = b["t"], b["power"], b["d"], b["big"]
        delay = 0.05 + d / 140.0
        crack = band(noise()[: int(0.25 * SR)], 1400, 9000) * env_exp(0.25, 0.002, 0.03 + 0.03 * power)
        mix += at(crack * 1.5 * power, t0 + delay * 0.3)
        if not big:
            tail = band(noise()[: int(2.0 * SR)], 30, 260) * env_exp(2.0, 0.06, 0.55 + 0.9 * power)
            mix += at(tail * 6.5 * power, t0 + delay)
    # the held breath before the strike, then the strike
    hit = ev["hit"]
    mix *= 1 - 0.88 * window(T, hit - 0.20, hit - 0.01, 0.05)
    crack = band(noise()[: int(0.5 * SR)], 900, 12000) * env_exp(0.5, 0.001, 0.09)
    boom_t = np.arange(int(1.6 * SR)) / SR
    boom = np.sin(2 * np.pi * (62 - 22 * boom_t) * boom_t) * np.exp(-boom_t / 0.42)
    tail = band(noise()[: int(3.4 * SR)], 30, 280) * env_exp(3.4, 0.05, 1.1)
    sizzle = band(noise(), 3000, 14000) * np.exp(-np.maximum(T - hit, 0) / 0.5) * (T >= hit)
    sizzle *= 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 95 * T))           # crackle
    mix += at(crack * 2.4, hit) + at(boom * 1.5, hit) + at(tail * 5.0, hit + 0.04) + sizzle * 0.35
    # slow motion: the whole world goes dull and heavy
    w = window(T, ev["slow"][0], ev["slow"][1], 0.12)
    mix = mix * (1 - w) + band(mix, 0, 650) * 1.25 * w
    # charging: a whine climbing from the strike to the launch, with a tremolo that speeds up
    a, b = hit + 0.5, ev["launch"]
    span = np.clip((T - a) / (b - a), 0, 1)
    freq = 170 + 760 * span ** 1.6
    phase = 2 * np.pi * np.cumsum(freq) / SR
    trem = 0.7 + 0.3 * np.sin(2 * np.pi * (6 + 14 * span) * T)
    whine = np.sin(phase) * trem * 0.045 * window(T, a, b, 0.2) * (0.4 + 0.6 * span)
    # launch and breakout: a rush of air, a sub drop, a crack as the ring goes out
    la, br = ev["launch"], ev["breakout"]
    rush = band(noise(), 400, 6000) * np.exp(-((T - (la + br) / 2) / 0.22) ** 2) * 0.5
    drop_t = np.arange(int(1.2 * SR)) / SR
    drop = np.sin(2 * np.pi * (52 - 20 * drop_t) * drop_t) * np.exp(-drop_t / 0.35)
    ring = band(noise()[: int(0.5 * SR)], 1800, 12000) * env_exp(0.5, 0.002, 0.08)
    # the roll: a pass of air
    r0, r1 = ev["roll"]
    roll = band(noise(), 500, 4200) * np.exp(-((T - (r0 + r1) / 2) / 0.24) ** 2) * 0.42
    # the sun: a breath of release, then a warm chord
    air = band(noise(), 3000, 12000) * smooth(br - 0.5, br + 0.3, T) * (1 - smooth(br + 0.5, br + 1.4, T)) * 0.07
    chord = sum(np.sin(2 * np.pi * f * T + p) for f, p in
                ((110.0, 0), (164.81, 1.0), (220.0, 2.0), (277.18, 0.5), (329.63, 1.7)))
    chord *= smooth(br, br + 1.0, T) * (1 - smooth(6.95, 7.9, ST)) * 0.017      # gone by the last frame: it loops
    mix += whine + rush + at(drop * 1.2, br - 0.02) + at(ring * 1.8, br) + roll + air + chord
    return mix


def pill_sfx(ev):
    """The one emblem that comes close: a pass of air from the right ear to the left, a glassy glint on the
    flash, a sound of its own that sinks in pitch while it falls in slow motion (the rest of the world stays
    at speed), and a snap back to speed. Returns (left, right)."""
    p = ev.get("pill")
    L, R = np.zeros(N), np.zeros(N)
    if not p:
        return L, R
    T = np.arange(N) / SR
    t0, tg, (sa, sb) = p["enter"], p["glint"], p["slow"]
    # the pass: air rushing by, brightest at the nearest point, panned right -> left
    mid = t0 + 0.65 * (tg - t0)
    hi = band(noise(), 2200, 9000) * np.exp(-((T - mid) / 0.16) ** 2)
    lo = band(noise(), 350, 2200) * np.exp(-((T - (mid + 0.05)) / 0.22) ** 2)
    air = (hi * 0.55 + lo * 0.6) * 1.9
    pan = smooth(t0 + 0.05, tg - 0.05, T)                       # 0 = right ear, 1 = left ear
    L += air * (0.15 + 0.85 * pan)
    R += air * (1.0 - 0.85 * pan)
    # the glint: a bright glass chime with a little shimmer, and a grain of sparkle on top
    tt = np.arange(int(1.6 * SR)) / SR
    chime = sum(a * np.sin(2 * np.pi * f * tt * (1 + 0.0015 * np.sin(2 * np.pi * 5.5 * tt))) * np.exp(-tt / d)
                for f, a, d in ((2093.0, 1.0, 0.55), (3135.96, 0.7, 0.45), (4186.0, 0.5, 0.35), (6271.9, 0.25, 0.22)))
    chime *= np.minimum(tt / 0.002, 1.0)
    spark = band(noise()[: int(0.3 * SR)], 5000, 13000) * env_exp(0.3, 0.001, 0.05)
    gl = at(chime * 0.20, tg) + at(spark * 0.35, tg)
    L += gl * 0.8
    R += gl
    # its own slow motion: a soft glass pad that sinks in pitch, with a low pulse as it starts
    m = 1.0 - 0.30 * window(T, sa, sb, 0.14)
    pad = sum(a * np.sin(2 * np.pi * np.cumsum(f * m) / SR + ph)
              for f, a, ph in ((880.0, 1.0, 0.0), (1318.5, 0.6, 1.3), (1760.0, 0.4, 2.1)))
    pad *= window(T, sa - 0.05, sb + 0.20, 0.15) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.0 * T)) * 0.055
    dt = np.arange(int(0.6 * SR)) / SR
    thump = np.sin(2 * np.pi * (95 - 55 * dt) * dt) * np.exp(-dt / 0.16)
    # the snap back to speed: air rushing up through the band, then a short rising ping
    whip = band(noise(), 400, 3800) * smooth(sb - 0.28, sb + 0.04, T) * (1 - smooth(sb + 0.04, sb + 0.30, T)) * 0.40
    up = np.arange(int(0.5 * SR)) / SR
    ping = np.sin(2 * np.pi * (1500 + 1600 * np.minimum(up / 0.12, 1.0)) * up) * np.exp(-up / 0.14)
    both = pad + at(thump * 0.45, sa - 0.02) + whip + at(ping * 0.08, sb + 0.04)
    L += both
    R += both
    return L, R


def main(events_path, out_path, loop_frames=0):
    ev = json.load(open(events_path))
    T = np.arange(N) / SR
    ST = story_time(ev)
    left, right = channel(ev, T, ST), channel(ev, T, ST)
    pl, pr = pill_sfx(ev)
    out = np.stack([left + pl, right + pr], axis=1)
    out *= 1.0 / np.abs(out).max() * 0.80
    if loop_frames:
        # loop: drop the first K frames, and cross-fade the last K frames into them (equal power),
        # exactly as the picture does, so the end flows into the start
        k = int(round(loop_frames / FPS * SR))
        n_end = N - k
        w = np.linspace(1 / k, 1.0, k)[:, None]
        tail, head = out[n_end:N], out[:k]
        blend = tail * np.cos(w * np.pi / 2) + head * np.sin(w * np.pi / 2)
        out = np.concatenate([out[k:n_end], blend], axis=0)
    else:
        out *= np.minimum(T / 0.08, 1.0)[:, None] * np.minimum((SECONDS - T) / 0.35, 1.0)[:, None]
    pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", out_path, f"{len(out) / SR:.2f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
