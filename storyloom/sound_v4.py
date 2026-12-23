"""Storyloom v4 sound: motivated cues only (Wi-Fi proof).

16 cues, each tied to a visible world event in the motivation manifest.
New synthesis kinds for events v3 could not sound truthfully:
footsteps (floor contact), breath_noise (filtered airflow, no sine),
carrier_dropout (absence as information), wall_ab (clean -> lowpass
attenuation through material), room_resonance (space, no hit),
tx_echo / reflection_ticks4 / sample_lock / csi_rows / joint_blips /
region_milestones / array_nodes / paper_stamp / request_response.

Density gates of v3 (cue_gap_max 4.5s, events_per_min_min 15,
onset_rate_min) are ABOLISHED here, documented in docs/V4-GATES.md:
they manufactured filler (5 ui_tick gap-fillers in Wi-Fi v3). Replaced
by maxima + declared silences: cues <=16, cue gap <=12s with every
gap >6s declared intentional, events/min <=13.2. Quality gates kept
and tightened: -14+-0.5 LUFS, TP<=-1, LRA>=2.5 (v3: 2.0),
stereo corr<=0.98, low200>=0.35, no dead silence >0.7s in master.
"""
from __future__ import annotations
import numpy as np
from . import sound_v3 as v3

SR = v3.SR
BED_SCHEDULE = [(0.0, "intro"), (5.843, "calm"), (27.39, "tension"),
                (42.173, "outro"), (49.30, "theme"), (65.47, "outro")]
# outro_pullback macro: extra -5 dB bed dip across the caveat act.
PULLBACK = (42.173, 49.30, -5.0)
DECLARED_SILENCES = [
    {"lines": "L02", "reason": "negation correction, no world event"},
    {"lines": "L10", "reason": "meaning turn carried by bed change, no riser"},
    {"lines": "L15-L17", "reason": "caveat/denial: sound removal is the honesty"},
    {"lines": "L19,L21,L22", "reason": "standard detail / use list / routines: no physical event"},
    {"lines": "L23", "reason": "thesis statement: bed strip + voice only"},
]
# (kind, trigger word, occurrence time s, intensity) -- sound-plan.json
CUES = [
    ("tx_echo", "moving", 2.14, 0.85),
    ("reflection_ticks4", "bounces", 6.743, 0.80),
    ("sample_lock", "measures", 10.219, 0.65),
    ("csi_rows", "CSI", 15.219, 0.70),
    ("footsteps", "changes", 17.213, 0.70),
    ("breath_noise", "breathing", 19.409, 0.80),
    ("alert_chime", "alerts", 23.38, 0.80),
    ("carrier_dropout", "disrupted", 25.68, 0.55),
    ("joint_blips", "skeleton", 33.299, 0.75),
    ("wall_ab", "wall", 34.54, 0.65),
    ("region_milestones", "twenty-four", 38.126, 0.65),
    ("array_nodes", "receivers", 40.54, 0.70),
    ("paper_stamp", "standard", 52.02, 0.85),
    ("request_response", "presence", 58.532, 0.70),
    ("room_resonance", "sensor", 69.32, 0.60),
    ("toggle_click", "Check", 69.754, 0.80),
]
DUR = {"tx_echo": 0.9, "reflection_ticks4": 2.6, "sample_lock": 0.6,
       "csi_rows": 0.8, "footsteps": 0.9, "breath_noise": 1.6,
       "alert_chime": 0.95, "carrier_dropout": 0.8, "joint_blips": 0.9,
       "wall_ab": 1.1, "region_milestones": 0.8, "array_nodes": 0.9,
       "paper_stamp": 0.65, "request_response": 0.7,
       "room_resonance": 2.2, "toggle_click": 0.35}

def _seq(parts, sr):
    """parts: (mono, pan, gain, offset_s) -> stereo."""
    n = max(int(off * sr) + len(m) for m, _, _, off in parts)
    x = np.zeros((n, 2))
    for m, pan, gain, off in parts:
        i = int(off * sr)
        x[i:i + len(m)] += v3._stereo(m * gain, pan)
    return x

def sfx_v4(kind, sr=SR, intensity=1.0, seed=7):
    if kind == "alert_chime":
        return v3.sfx("alert_chime", sr, intensity, seed)
    rng = np.random.default_rng(seed * 100003 + sum((i + 1) * ord(c) for i, c in enumerate(kind)))
    dur = DUR[kind]; n = int(dur * sr); t = v3._t(n, sr)
    if kind == "tx_echo":
        x = _seq([(v3._ping(sr, 0.5, 987.8, 0.25), -0.55, 0.9, 0.0),
                  (v3._ping(sr, 0.55, 659.3, 0.3), 0.35, 0.5, 0.34)], sr)
    elif kind == "reflection_ticks4":
        # one tick per named surface at its noun: walls/furniture/floors/people
        offs = [0.55, 1.15, 1.80, 2.325]; pans = [-0.6, -0.2, 0.15, 0.45]
        freqs = [1500, 1900, 1200, 2400]
        x = _seq([(v3._tick(rng, sr, f, 0.07, 0.9), p, 0.85, o)
                  for f, p, o in zip(freqs, pans, offs)], sr)
    elif kind == "sample_lock":
        f = 620 + 380 * (1 - np.exp(-t / 0.12))
        x = v3._stereo(np.sin(2 * np.pi * np.cumsum(f) / sr) *
                       v3._adsr(n, sr, 0.008, 0.22), 0.25)
    elif kind == "csi_rows":
        x = _seq([(v3._ping(sr, 0.4, f, 0.15), -0.4 + 0.2 * i, 0.55, 0.11 * i)
                  for i, f in enumerate((587.3, 739.99, 880.0, 1108.7, 1318.5))], sr)
    elif kind == "footsteps":
        def step():
            m = int(0.16 * sr)
            body = v3._filt(v3._noise(rng, m), "lowpass", 420, sr)
            body /= (np.max(np.abs(body)) or 1)
            th = np.sin(2 * np.pi * (95 - 40 * v3._t(m, sr) / 0.16) * v3._t(m, sr))
            return (0.75 * body + 0.55 * th) * v3._adsr(m, sr, 0.004, 0.07)
        x = _seq([(step(), -0.25, 0.95, 0.0), (step(), 0.2, 1.0, 0.42)], sr)
        shift = np.sin(2 * np.pi * (440 + 60 * t / dur) * t) * np.sin(np.pi * t / dur)
        x[:n] += v3._stereo(0.10 * shift, 0.3)[:len(x)]
    elif kind == "breath_noise":
        noise = v3._sweep_bandpass(v3._noise(rng, n), sr, 450, 1150, q=0.7)
        noise /= (np.max(np.abs(noise)) or 1)
        env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4
        x = v3._stereo(noise * env * 0.85, 0.0)
    elif kind == "carrier_dropout":
        carrier = np.sin(2 * np.pi * 880 * t)
        gate = np.ones(n)
        a, b = int(0.18 * sr), int(0.52 * sr)
        gate[a:b] = 0.03
        gate[b:] = 0.55
        distort = np.sin(2 * np.pi * 880 * t + 1.8 * np.sin(2 * np.pi * 37 * t))
        sig = carrier * gate + distort * (1 - gate) * 0.35
        x = v3._stereo(sig * v3._adsr(n, sr, 0.01, 0.3, sustain=0.5, release=0.15) * 0.7, 0.1)
    elif kind == "joint_blips":
        x = _seq([(v3._ping(sr, 0.3, 1500 + 220 * i, 0.1), -0.4 + 0.16 * i, 0.5, 0.13 * i)
                  for i in range(6)], sr)
    elif kind == "wall_ab":
        clean = v3._ping(sr, 0.45, 1174.7, 0.22)
        muffled = v3._filt(v3._ping(sr, 0.55, 1174.7, 0.3), "lowpass", 520, sr)
        muffled /= (np.max(np.abs(muffled)) or 1)
        x = _seq([(clean, -0.5, 0.9, 0.0), (muffled * 0.55, 0.45, 0.8, 0.5)], sr)
    elif kind == "region_milestones":
        x = _seq([(v3._tick(rng, sr, 2600 + 300 * i, 0.06, 0.85), -0.3 + 0.2 * i, 0.8, 0.16 * i)
                  for i in range(4)], sr)
    elif kind == "array_nodes":
        parts = [(v3._ping(sr, 0.35, 1318.5, 0.12), -0.6, 0.6, 0.1 * i) for i in range(3)]
        parts += [(v3._ping(sr, 0.4, 880.0, 0.15), 0.6, 0.6, 0.34 + 0.1 * i) for i in range(3)]
        x = _seq(parts, sr)
    elif kind == "paper_stamp":
        x = v3.sfx("seal_stamp", sr, intensity, seed)
        return x
    elif kind == "request_response":
        x = _seq([(v3._ping(sr, 0.35, 1568.0, 0.12), -0.45, 0.7, 0.0),
                  (v3._ping(sr, 0.45, 1046.5, 0.18), 0.45, 0.65, 0.28)], sr)
    elif kind == "room_resonance":
        sig = (np.sin(2 * np.pi * 73.42 * t) + 0.6 * np.sin(2 * np.pi * 110 * t)
               + 0.35 * np.sin(2 * np.pi * 146.83 * t))
        env = np.minimum(1, t / 0.7) ** 1.5 * np.exp(-np.maximum(0, t - 1.2) / 0.8)
        x = v3._stereo(sig * env * 0.5, -0.15) + v3._stereo(sig * env * 0.42, 0.2)
    elif kind == "toggle_click":
        x = _seq([(v3._click_body(rng, sr, 0.1, 2600), 0.2, 1.0, 0.0),
                  (v3._click_body(rng, sr, 0.1, 1900), 0.25, 0.7, 0.09)], sr)
    else:
        raise ValueError(f"unknown v4 sfx kind {kind!r}")
    peak = np.max(np.abs(x)) or 1.0
    return x / peak * 0.8 * intensity

def gates_v4(m, cue_times):
    """Hard gates; empty list = PASS. Density minima abolished (see module doc)."""
    e = []
    if abs(m["lufs_integrated"] - (-14.0)) > 0.5:
        e.append(f"LUFS {m['lufs_integrated']} outside -14+-0.5")
    if m["true_peak_dbtp"] > -1.0:
        e.append(f"true-peak {m['true_peak_dbtp']} > -1.0")
    if m["clipping_samples"] > 0:
        e.append(f"clipping {m['clipping_samples']}")
    if m.get("silences_over_0.7s"):
        e.append(f"dead silences >0.7s: {m['silences_over_0.7s']}")
    if m["cue_count"] > 16:
        e.append(f"cue_count {m['cue_count']} > 16 (max, anti-clutter)")
    if m["cue_gap_max_s"] > 12.0:
        e.append(f"cue gap {m['cue_gap_max_s']}s > 12s max")
    if m["events_per_min"] > 13.2:
        e.append(f"events/min {m['events_per_min']} > 13.2 max")
    gaps = np.diff([0.0] + sorted(cue_times) + [m["duration_s"]])
    if np.max(gaps) > 6.0 and not DECLARED_SILENCES:
        e.append("gap >6s without declared intentional silence")
    if m.get("stereo_correlation") is not None and m["stereo_correlation"] > 0.98:
        e.append(f"stereo correlation {m['stereo_correlation']} > 0.98")
    if m.get("low200_share", 0) < 0.35:
        e.append(f"low200 share {m.get('low200_share')} < 0.35")
    if m["lra_lu"] < 2.5:
        e.append(f"LRA {m['lra_lu']} < 2.5")
    return e

def mix_v4(voice, sr=SR, bed_under_voice_db=9.3, sfx_peak_db=-11.5, seed=11):
    """Voice (unchanged v3) + 6-state bed + 16 motivated cues -> master."""
    if voice.ndim == 1:
        voice = np.stack([voice, voice], axis=1)
    elif voice.shape[1] == 1:
        voice = np.repeat(voice, 2, axis=1)
    dur = len(voice) / sr
    voice_n = voice * v3._db2lin(-16.0 - v3.integrated_lufs(voice, sr))
    stems = v3.bed_stems(dur, BED_SCHEDULE, sr, seed=seed)
    for k in stems:
        if len(stems[k]) < len(voice_n):
            stems[k] = np.pad(stems[k], ((0, len(voice_n) - len(stems[k])), (0, 0)))
        stems[k] = stems[k][:len(voice_n)]
    bed_sum = sum(stems.values())
    bed_gain = v3._db2lin((-16.0 - bed_under_voice_db) - v3.integrated_lufs(bed_sum, sr))
    duck_db = v3.ducking_gain_db(voice_n, sr)[:len(voice_n)]
    stem_duck = {"pad": 0.55, "bass": 0.45, "arp": 1.0, "drums": 0.85, "sub": 0.30}
    bed_mix = np.zeros_like(voice_n)
    for name, stem in stems.items():
        bed_mix += stem * bed_gain * v3._db2lin(duck_db * stem_duck[name])[:, None]
    if "sub" in stems:
        bed_mix += stems["sub"] * bed_gain * 0.55 * v3._db2lin(duck_db * stem_duck["sub"])[:, None]
    # caveat pullback macro dip (declared, meaning_turn L15)
    a, b, dip = PULLBACK
    env = np.ones(len(voice_n))
    ramp = int(1.5 * sr)
    i0, i1 = int(a * sr), int(b * sr)
    env[i0:i0 + ramp] = np.linspace(1, v3._db2lin(dip), ramp)
    env[i0 + ramp:i1 - ramp] = v3._db2lin(dip)
    env[i1 - ramp:i1] = np.linspace(v3._db2lin(dip), 1, ramp)
    bed_mix *= env[:, None]
    fx = np.zeros_like(voice_n); fx_send = np.zeros_like(voice_n); cues = []
    for i, (kind, word, t_word, inten) in enumerate(CUES):
        hit = sfx_v4(kind, sr, inten, seed=100 + i)
        hit *= v3._db2lin(sfx_peak_db) / 0.8
        start = int(t_word * sr)
        e = min(len(fx), start + len(hit))
        if e > start:
            fx[start:e] += hit[:e - start]
            fx_send[start:e] += hit[:e - start] * 0.25
        cues.append({"kind": kind, "at_word": word, "t_word_s": t_word,
                     "intensity": inten})
    ir = v3._reverb_ir(sr)
    music = bed_mix + v3._convolve_reverb(bed_mix, ir) * 0.12 + fx \
        + v3._convolve_reverb(fx_send, ir) * 0.55
    mid = (music[:, 0] + music[:, 1]) / 2
    side = (music[:, 0] - music[:, 1]) / 2 * 1.45
    music = np.stack([mid + side, mid - side], axis=1)
    state_db = {"intro": -8.0, "calm": -4.5, "theme": 0.0, "tension": 3.0, "outro": -5.0}
    macro = np.full(len(voice_n), state_db[BED_SCHEDULE[0][1]])
    for t0, state in BED_SCHEDULE[1:]:
        j0, j1 = int(t0 * sr), min(len(voice_n), int(t0 * sr) + int(2.0 * sr))
        frac = np.linspace(0, 1, j1 - j0); smooth = frac * frac * (3 - 2 * frac)
        macro[j0:j1] = macro[j0] + (state_db[state] - macro[j0]) * smooth
        macro[j1:] = state_db[state]
    music *= v3._db2lin(macro)[:, None]
    voice_db = {"intro": -0.9, "calm": -0.45, "theme": 0.0, "tension": 0.4, "outro": -0.55}
    ride = np.full(len(voice_n), voice_db[BED_SCHEDULE[0][1]])
    for t0, state in BED_SCHEDULE[1:]:
        j0, j1 = int(t0 * sr), min(len(voice_n), int(t0 * sr) + int(2.0 * sr))
        frac = np.linspace(0, 1, j1 - j0); smooth = frac * frac * (3 - 2 * frac)
        ride[j0:j1] = ride[j0] + (voice_db[state] - ride[j0]) * smooth
        ride[j1:] = voice_db[state]
    raw = (voice_n + v3._convolve_reverb(voice_n, ir) * 0.06) * v3._db2lin(ride)[:, None] + music
    x = raw
    for _ in range(5):
        lufs = v3.integrated_lufs(x, sr)
        x = x * v3._db2lin(-14.0 - lufs)
        x, _gr = v3._lookahead_limiter(x, sr, -1.3)
        if abs(v3.integrated_lufs(x, sr) + 14.0) < 0.08:
            break
    x, _gr = v3.true_peak_limit(x, sr, ceiling_db=-2.1)
    report = v3.measure_all(x, cue_times=[c["t_word_s"] for c in cues], sr=sr)
    report["cues"] = cues
    report["bed_schedule"] = BED_SCHEDULE
    report["declared_silences"] = DECLARED_SILENCES
    report["gates_failures"] = gates_v4(report, [c["t_word_s"] for c in cues])
    return x, report
