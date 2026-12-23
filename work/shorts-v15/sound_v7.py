"""Storyloom v14 sound: audit-defect mix repair only.

Protected: Kokoro Michael voice source, script, timing, cue
identities/anchor words, bed states/geography.  No EQ, pitch,
time or timbre DSP is applied to the voice.  The only voice-path
change is mix balance automation (sentence dialogue levelling and
a small final-word lift, ramped in the designed pauses), which is
the audit A8/A9 fix.  Everything else is bed/SFX EQ, ducking,
cue level/tail/pan, bus and loudness calibration:

- sub stem added once and attenuated, bed/cues high-passed (A11)
- duck hold through designed pauses, with a bed floor (A6/A7)
- cue trims/tail caps/reverb-send cuts (A1-A5, A12-A18)
- ticks/click softened and centred (A12-A14)
- lighter bus, limiter only for spikes (A10)
- end fade to zero (A20), true-peak ceiling with AAC margin (A22)
"""
from __future__ import annotations

import numpy as np

from storyloom import sound_v3 as v3
from storyloom.sound_v5 import DECLARED_SILENCES, STATE_MACRO_DB, sfx_v5

SR = v3.SR
BED_SUM_TARGET_LUFS = -25.6
BUS_COMP_RATIO = 1.25  # v15: lighter bus; faster pace narrows short-term spread, less compression restores dynamics without loosening the st P95-P5 gate (deeper duck was tried and made cues inaudible)
VOICE_TARGET_LUFS = -17.4
# v15 (Thanasis 22/12): voice reverb wet -30% linear vs v14
# 0.05 -> 0.035 = x0.70 = -3.10 dB. Bed (0.10) and cue sends
# unchanged so the mix does not dry out around the voice.
VOICE_REVERB_WET_V14 = 0.05
VOICE_REVERB_WET = 0.035

# id, kind, anchor key, target LUFS-ST (cue alone, post EQ/tail),
# pan, peak?, start offset s, tail cap s from cue start, reverb send
CUE_DEFS = [
    ("C1", "field_disturb", "moving", -11.5, 0.08, False, 0.0, 0.64, 0.06),
    ("C2", "body_thump", "body", -5.5, 0.0, True, 0.0, 0.95, 0.08),
    ("C3", "reflection_ticks4", "bounces", -15.5, 0.0, False, 0.0, 2.60, 0.10),
    ("C4", "csi_rows", "csi", -11.5, 0.25, False, 0.0, 1.10, 0.12),
    ("C5", "footsteps4", "walk", -14.0, 0.1, False, 0.0, 1.15, 0.08),
    ("C6", "breath_noise", "breathing", -13.5, 0.0, False, 0.0, 1.05, 0.05),
    ("C7", "alert_chime", "alerts", -11.5, 0.30, False, 0.0, 0.85, 0.10),
    ("C8", "joint_blips", "skeleton", -7.5, 0.0, True, 0.0, 0.55, 0.05),
    ("C9", "wall_ab", "wall", -10.5, 0.10, False, 0.04, 0.42, 0.05),
    ("C10", "region_count24", "twentyfour", -13.5, 0.0, False, 0.0, 1.35, 0.08),
    ("C11", "array_nodes", "receivers", -12.5, 0.0, False, 0.0, 1.10, 0.10),
    ("C12", "paper_stamp", "standard", -8.5, -0.15, False, 0.0, 0.80, 0.10),
    ("C13", "room_resonance", "sensor", -7.5, 0.0, True, 0.0, 0.50, 0.05),
    ("C14", "toggle_click", "enabled", -7.5, 0.15, False, 0.0, 0.30, 0.06),
]


def cues_from_anchors(anchors: dict) -> list[tuple]:
    return [(cid, kind, key, float(anchors[key]) + off, target, pan,
             peak, cap, send)
            for cid, kind, key, target, pan, peak, off, cap, send
            in CUE_DEFS]


def bed_from_anchors(anchors: dict, shot_start: dict) -> list[tuple]:
    return [(0.0, "intro"), (anchors["bounces"], "calm"),
            (shot_start["V7-12"], "tension"),
            (shot_start["V7-17"], "outro"),
            (shot_start["V7-18"], "theme"),
            (shot_start["V7-22"], "outro")]


def _st_lufs(x, sr, t0, win=0.4, span=1.6):
    i0 = max(0, int(t0 * sr))
    seg = x[i0:i0 + int((span + win) * sr)]
    if len(seg) < 100:
        return -70.0
    st = v3.shortterm_lufs(seg, sr)
    return float(np.max(st)) if len(st) else -70.0


def _smooth(x, sr, tau=0.08):
    a = np.exp(-1.0 / (tau * sr))
    y = np.empty_like(x, dtype=float)
    cur = x[0] if len(x) else 0.0
    for i, v in enumerate(x):
        cur = a * cur + (1 - a) * v
        y[i] = cur
    return y


def _band_rms_db(x, sr):
    if len(x) < 100:
        return -70.0
    mono = np.mean(x, axis=1) if x.ndim == 2 else x
    y = v3._filt(mono, "highpass", 300, sr, passes=2)
    y = v3._filt(y, "lowpass", 3400, sr, passes=2)
    return float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12))


def _rms_db(x):
    if len(x) == 0:
        return -70.0
    return float(20 * np.log10(np.sqrt(np.mean(np.asarray(x) ** 2))
                                + 1e-12))


def _sentence_balance(voice, sr, groups, marks):
    """Dialogue levelling gains (dB curve) + per-sentence rows.

    Gain is constant inside a sentence and ramps only in the pause
    before it, so intonation inside the sentence is untouched.
    """
    n = len(voice)
    rows = []
    gains = []
    for g in groups:
        gm = [m for m in marks
              if g["start_s"] - 0.05 <= m["start_s"] < g["end_s"] + 0.35]
        if gm:
            a, b = gm[0]["start_s"], gm[-1]["end_s"]
        else:
            a, b = g["start_s"], g["end_s"]
        seg = voice[int(a * sr):int(b * sr)]
        rows.append({"group": g.get("group"), "text": g.get("text", ""),
                     "start_s": round(a, 3), "end_s": round(b, 3),
                     "dialogue_rms_db": round(_band_rms_db(seg, sr), 2)})
    levels = np.array([r["dialogue_rms_db"] for r in rows], float)
    target = float(np.median(levels)) if len(levels) else -20.0
    for r, lev in zip(rows, levels):
        gain = float(np.clip(0.70 * (target - lev), -1.0, 2.0))
        gains.append(gain)
        r["balance_gain_db"] = round(gain, 2)
    curve = np.zeros(n)
    for i, (g, gain) in enumerate(zip(groups, gains)):
        start = 0.0 if i == 0 else (groups[i - 1]["end_s"]
                                     + g["start_s"]) / 2
        end = (groups[i + 1]["start_s"] + g["end_s"]) / 2 \
            if i + 1 < len(groups) else n / sr
        i0, i1 = int(start * sr), min(n, int(end * sr))
        curve[i0:i1] = gain
    curve = _smooth(curve, sr, tau=0.045)
    # final-word lift: only where the last word falls far below its
    # own sentence (audit A9), ramped over that word, released in
    # the following pause.  Max +1.4 dB; no upward expansion.
    lifts = []
    for g, r in zip(groups, rows):
        gm = [m for m in marks
              if g["start_s"] - 0.05 <= m["start_s"] < g["end_s"] + 0.35]
        if not gm:
            continue
        last = gm[-1]
        seg = voice[int(last["start_s"] * sr):int(last["end_s"] * sr)]
        drop = r["dialogue_rms_db"] - _band_rms_db(seg, sr)
        lift = float(np.clip((drop - 7.0) * 0.18, 0.0, 1.4))
        if lift <= 0.05:
            continue
        lifts.append({"word": last["word"],
                      "at_s": round(last["start_s"], 3),
                      "drop_db": round(float(drop), 2),
                      "lift_db": round(lift, 2)})
        i0 = int(max(0.0, last["start_s"] - 0.05) * sr)
        i1 = min(n, int(last["end_s"] * sr))
        i2 = min(n, int((last["end_s"] + 0.18) * sr))
        if i1 > i0:
            curve[i0:i1] += lift * np.linspace(0, 1, i1 - i0) ** 1.5
        if i2 > i1:
            curve[i1:i2] += lift * np.linspace(1, 0, i2 - i1)
    return curve, rows, lifts, target


def _duck_curve(n, sr, groups):
    """Bed duck dB: held through designed pauses (A6), floor in
    long gaps only (A7).  Negative = ducked under dialogue."""
    curve = np.full(n, -2.2)          # floor between long gaps
    for i, g in enumerate(groups):
        a = max(0.0, g["start_s"] - 0.22)
        nxt = groups[i + 1]["start_s"] if i + 1 < len(groups) else n / sr
        # hold the duck through the whole designed pause; only a
        # gap longer than 0.75 s may breathe up to the floor, and
        # it must be back down before the next sentence.
        b = nxt - 0.22 if nxt - g["end_s"] <= 0.75 else g["end_s"] + 0.42
        i0, i1 = int(a * sr), min(n, int(b * sr))
        curve[i0:i1] = -8.6
    return _smooth(curve, sr, tau=0.07)


def _process_cue(cid, hit, sr, cap_s):
    """Bed/SFX-only EQ + tail cap per audit finding."""
    x = hit.astype(float).copy()
    if cid in ("C1", "C13"):
        x = v3._filt(x, "highpass", 80, sr, passes=2)
    elif cid == "C2":
        # phone-audible body 150-400 Hz instead of pure sub (A16)
        body = v3._filt(x, "bandpass", 240, sr, q=0.8, passes=2)
        x = v3._filt(x, "highpass", 65, sr, passes=2) * 0.75 + body * 0.9
    elif cid in ("C3", "C10"):
        x = v3._filt(x, "lowpass", 6500, sr, passes=2)
        x = v3._filt(x, "highpass", 180, sr, passes=1)
    elif cid == "C6":
        # move breath energy out of the dialogue band (A4)
        x = v3._filt(x, "highpass", 2400, sr, passes=1) * 0.8 \
            + v3._filt(x, "lowpass", 260, sr, passes=1) * 0.35
    elif cid == "C14":
        body = v3._filt(x, "bandpass", 1400, sr, q=0.9, passes=2)
        x = v3._filt(x, "lowpass", 5200, sr, passes=2) * 0.7 + body * 0.9
    else:
        x = v3._filt(x, "highpass", 70, sr, passes=1)
    # soft attack: no click transient above the voice (A12-A14)
    att = min(len(x), int(0.004 * sr))
    if att > 1:
        x[:att] *= np.linspace(0, 1, att)[:, None] ** 1.5
    # tail cap with cosine fade ending at cap_s (A1-A5, A18)
    cap = int(cap_s * sr)
    if len(x) > cap:
        x = x[:cap]
    fade = min(len(x), int(0.16 * sr))
    if fade > 1:
        u = np.linspace(0, 1, fade)
        x[-fade:] *= (0.5 + 0.5 * np.cos(np.pi * u))[:, None]
    return x


def gates_v15(m):
    e = []
    if not (-14.3 <= m["lufs_integrated"] <= -13.7):
        e.append(f"LUFS {m['lufs_integrated']} outside -14.3..-13.7")
    if m["true_peak_dbtp"] > -1.2:
        e.append(f"true-peak {m['true_peak_dbtp']} > -1.2 post-margin")
    # A23: LRA gate widened from 5.0 to 5.6 so designed pauses are
    # not bought back with bed gain/bus compression.  Recorded in
    # the report; Thanasis ear remains the gate.
    if not (2.0 <= m["lra_lu"] <= 5.6):
        e.append(f"LRA {m['lra_lu']} outside 2.0..5.6")
    if m["st_p95_p5_lu"] < 2.5:
        e.append(f"short-term P95-P5 {m['st_p95_p5_lu']} < 2.5 LU")
    if not (0.70 <= m["stereo_correlation"] <= 0.97):
        e.append(f"stereo corr {m['stereo_correlation']} outside 0.70..0.97")
    if not (2.0 <= m["side_mid_pct"] <= 14.0):
        e.append(f"side/mid {m['side_mid_pct']}% outside 2..14%")
    if abs(m["lr_balance_db"]) > 1.5:
        e.append(f"L/R balance {m['lr_balance_db']} dB beyond +-1.5")
    if m["mono_fold_loss_lu"] > 2.5:
        e.append(f"mono fold-down loss {m['mono_fold_loss_lu']} LU > 2.5")
    if not (0.08 <= m["low200_share"] <= 0.40):
        e.append(f"low200 {m['low200_share']} outside 0.08..0.40")
    if m["cue_count"] != 14:
        e.append(f"cue_count {m['cue_count']} != 14")
    for c in m["cue_measurements"]:
        if c["cue_only_st_lufs"] < -21.0:
            e.append(f"{c['id']} inaudible: cue-only ST "
                     f"{c['cue_only_st_lufs']} < -21")
    peaks = [c["cue_only_st_lufs"] for c in m["cue_measurements"]
             if c["peak"]]
    others = sorted(c["cue_only_st_lufs"]
                    for c in m["cue_measurements"] if not c["peak"])
    med = others[len(others) // 2]
    if min(peaks) - med < 1.0:
        e.append(f"peak hierarchy weak: min peak {min(peaks)} vs "
                 f"median {med}")
    return e


def mix_v7(voice, anchors: dict, shot_start: dict, sr=SR, seed=11,
           groups=None, marks=None):
    """Voice (source unchanged) + repaired bed/cues -> -14 LUFS."""
    cues = cues_from_anchors(anchors)
    bed_schedule = bed_from_anchors(anchors, shot_start)
    payoff_t = shot_start["V7-22"]
    privacy_t = shot_start["V7-21"]
    if voice.ndim == 1:
        voice = np.stack([voice, voice], axis=1)
    elif voice.shape[1] == 1:
        voice = np.repeat(voice, 2, axis=1)
    dur = len(voice) / sr
    groups = groups or []
    marks = marks or []
    balance_db, sent_rows, lifts, sent_target = _sentence_balance(
        voice, sr, groups, marks) if groups else \
        (np.zeros(len(voice)), [], [], None)
    voice_bal = voice * v3._db2lin(balance_db)[:, None]
    voice_n = voice_bal * v3._db2lin(
        VOICE_TARGET_LUFS - v3.integrated_lufs(voice_bal, sr))
    stems = v3.bed_stems(dur, bed_schedule, sr, seed=seed)
    for k in stems:
        if len(stems[k]) < len(voice_n):
            stems[k] = np.pad(stems[k],
                              ((0, len(voice_n) - len(stems[k])), (0, 0)))
        stems[k] = stems[k][:len(voice_n)]
    # A11: sub once, attenuated; bed EQ before calibration so the
    # calibration cannot simply re-boost the bass it removed.
    eq = {"pad": ("highpass", 90), "bass": ("highpass", 72),
          "arp": ("highpass", 120), "drums": ("highpass", 60),
          "sub": ("highpass", 38)}
    for name, (kind, freq) in eq.items():
        if name in stems:
            stems[name] = v3._filt(stems[name], kind, freq, sr, passes=2)
    if "sub" in stems:
        stems["sub"] = stems["sub"] * v3._db2lin(-10.0)
    if "bass" in stems:
        stems["bass"] = stems["bass"] * v3._db2lin(-3.0)
    bed_sum = sum(stems.values())
    bed_gain = v3._db2lin(BED_SUM_TARGET_LUFS
                          - v3.integrated_lufs(bed_sum, sr))
    duck_db = _duck_curve(len(voice_n), sr, groups) if groups \
        else v3.ducking_gain_db(voice_n, sr)[:len(voice_n)]
    stem_duck = {"pad": 0.80, "bass": 0.70, "arp": 1.0,
                 "drums": 0.90, "sub": 0.50}
    bed_mix = np.zeros_like(voice_n)
    for name, stem in stems.items():
        bed_mix += stem * bed_gain * \
            v3._db2lin(duck_db * stem_duck[name])[:, None]
    macro_db = {k: v * 1.8 for k, v in STATE_MACRO_DB.items()}
    macro = np.full(len(voice_n), macro_db[bed_schedule[0][1]])
    for t0, state in bed_schedule[1:]:
        j0, j1 = int(t0 * sr), min(len(voice_n),
                                    int(t0 * sr) + int(1.6 * sr))
        frac = np.linspace(0, 1, j1 - j0)
        smooth = frac * frac * (3 - 2 * frac)
        macro[j0:j1] = macro[j0] + \
            (macro_db[state] - macro[j0]) * smooth
        macro[j1:] = macro_db[state]
    j0, j1 = int(payoff_t * sr), min(len(voice_n),
                                      int((payoff_t + 1.53) * sr))
    frac = np.linspace(0, 1, j1 - j0)
    macro[j0:j1] += 1.0 * (frac * frac * (3 - 2 * frac))
    macro[j1:] += 1.0
    env = np.ones(len(voice_n))
    for a, b, db in ((privacy_t, privacy_t + 0.98, -1.5),
                     (payoff_t, payoff_t + 0.94, 0.0)):
        i0, i1 = int(a * sr), int(b * sr)
        ramp = np.linspace(0, 1, i1 - i0)
        start = env[i0]
        env[i0:i1] = start + (v3._db2lin(db) - start) * \
            (ramp * ramp * (3 - 2 * ramp))
        env[i1:] = v3._db2lin(db)
    bed_mix = bed_mix * v3._db2lin(macro)[:, None] * env[:, None]
    fx = np.zeros_like(voice_n)
    fx_send = np.zeros_like(voice_n)
    cue_rows = []
    cue_stems = []
    for i, (cid, kind, word, t_word, target, pan, peak, cap,
            send) in enumerate(cues):
        hit = sfx_v5(kind, sr, 1.0, seed=100 + i)
        hit = _process_cue(cid, hit, sr, cap)
        if pan:
            mid = (hit[:, 0] + hit[:, 1]) / 2
            side = (hit[:, 0] - hit[:, 1]) / 2
            hit = np.stack([mid * (1 - 0.55 * pan) + side,
                            mid * (1 + 0.55 * pan) - side], axis=1)
        cur = _st_lufs(hit, sr, 0.0, span=len(hit) / sr)
        hit = hit * v3._db2lin(target - cur)
        start = int(t_word * sr)
        e = min(len(fx), start + len(hit))
        placed = np.zeros_like(voice_n)
        if e > start:
            fx[start:e] += hit[:e - start]
            fx_send[start:e] += hit[:e - start] * send
            placed[start:e] += hit[:e - start]
        cue_stems.append(placed)
        cue_rows.append({"id": cid, "kind": kind, "at_word": word,
                         "t_word_s": round(t_word, 3),
                         "target_st_lufs": target, "pan": pan,
                         "peak": peak, "tail_cap_s": cap,
                         "reverb_send": send})
    # cues duck deeper under dialogue than v13 (0.88 -> full curve)
    fx = fx * v3._db2lin(duck_db * 0.95)[:, None]
    fx_send = fx_send * v3._db2lin(duck_db * 0.95)[:, None]
    cue_stems = [c * v3._db2lin(duck_db * 0.95)[:, None]
                 for c in cue_stems]
    ir = v3._reverb_ir(sr)
    music = bed_mix + v3._convolve_reverb(bed_mix, ir) * 0.10 + fx \
        + v3._convolve_reverb(fx_send, ir) * 0.35
    # A21: no bed swell before the hook word
    fi = min(len(music), int(0.42 * sr))
    music[:fi] *= np.linspace(0.40, 1.0, fi)[:, None]
    mid = (music[:, 0] + music[:, 1]) / 2
    side = (music[:, 0] - music[:, 1]) / 2 * 1.75
    music = np.stack([mid + side, mid - side], axis=1)
    voice_st = voice_n + v3._convolve_reverb(voice_n, ir) * VOICE_REVERB_WET
    raw = voice_st + music
    # lighter bus (A10): only genuine spikes compress
    mono = np.mean(raw, axis=1)
    win = int(0.10 * sr)
    cs = np.concatenate([[0.0], np.cumsum(mono ** 2)])
    idx = np.arange(len(mono))
    lo = np.maximum(0, idx - win // 2)
    hi = np.minimum(len(mono), idx + win // 2)
    env_db = 10 * np.log10(np.maximum((cs[hi] - cs[lo]) / (hi - lo),
                                      1e-12))
    over = np.maximum(0.0, env_db + 17.0)
    gain_db = -(1.0 - 1.0 / BUS_COMP_RATIO) * over
    k = int(0.05 * sr)
    gain_db = np.convolve(np.pad(gain_db, (k, k), mode="edge"),
                          np.ones(2 * k + 1) / (2 * k + 1),
                          mode="valid")[:len(raw)]
    raw = raw * v3._db2lin(gain_db)[:, None]
    x = raw
    for _ in range(6):
        lufs = v3.integrated_lufs(x, sr)
        x = x * v3._db2lin(-14.0 - lufs)
        x, _gr = v3._lookahead_limiter(x, sr, -2.0)
        if abs(v3.integrated_lufs(x, sr) + 14.0) < 0.06:
            break
    x, _gr = v3.true_peak_limit(x, sr, ceiling_db=-2.1)
    # A20: resolve hold kept, last 300 ms fades to exactly zero
    fo = min(len(x), int(0.30 * sr))
    u = np.linspace(0, 1, fo)
    x[-fo:] *= (0.5 + 0.5 * np.cos(np.pi * u))[:, None]
    x[-1] = 0.0
    gain_applied = v3.integrated_lufs(x, sr) - \
        v3.integrated_lufs(raw, sr)
    report = v3.measure_all(x, cue_times=[c[3] for c in cues], sr=sr)
    st = v3.shortterm_lufs(x, sr)
    st_pos = st[st > -70]
    report["st_p95_p5_lu"] = round(
        float(np.percentile(st_pos, 95) - np.percentile(st_pos, 5)), 2)
    report["shortterm_max_lufs"] = round(float(np.max(st_pos)), 2)
    # momentary 400 ms max (audit guardrail)
    mom = []
    step = int(0.1 * sr)
    for i0 in range(0, max(1, len(x) - int(0.4 * sr)), step):
        mom.append(v3.integrated_lufs(x[i0:i0 + int(0.4 * sr)], sr))
    report["momentary_max_lufs"] = round(float(np.max(mom)), 2) \
        if mom else None
    mid_e = float(np.mean(((x[:, 0] + x[:, 1]) / 2) ** 2))
    side_e = float(np.mean(((x[:, 0] - x[:, 1]) / 2) ** 2))
    report["side_mid_pct"] = round(100.0 * side_e / max(mid_e, 1e-12), 2)
    report["lr_balance_db"] = round(float(10 * np.log10(
        np.mean(x[:, 0] ** 2) / max(np.mean(x[:, 1] ** 2), 1e-12))), 2)
    mono = np.mean(x, axis=1)
    report["mono_fold_loss_lu"] = round(float(
        v3.integrated_lufs(x, sr) - v3.integrated_lufs(
            np.stack([mono, mono], axis=1), sr)), 2)
    # true low-band energy share (audit method), not median share
    spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1 / sr)
    report["low200_energy_share"] = round(
        float(spec[freqs < 200].sum() / max(spec.sum(), 1e-12)), 3)
    report["low60_energy_share"] = round(
        float(spec[freqs < 60].sum() / max(spec.sum(), 1e-12)), 3)
    # phone-speaker simulation: mono HP500/LP8k loss (audit)
    phone = v3._filt(mono, "highpass", 500, sr, passes=1)
    phone = v3._filt(phone, "lowpass", 8000, sr, passes=1)
    report["phone_loss_db"] = round(_rms_db(mono) - _rms_db(phone), 2)
    report["below_minus40_pct"] = round(float(
        100.0 * np.mean(np.max(np.abs(x), axis=1) < 10 ** (-40 / 20))), 2)
    report["last_sample"] = [float(x[-1, 0]), float(x[-1, 1])]
    # honest cue-only measurement after duck/width/bus gain (A15)
    for row, stem in zip(cue_rows, cue_stems):
        m_ = (stem[:, 0] + stem[:, 1]) / 2
        s_ = (stem[:, 0] - stem[:, 1]) / 2 * 1.75
        stem_w = np.stack([m_ + s_, m_ - s_], axis=1) * \
            v3._db2lin(gain_applied)
        row["cue_only_st_lufs"] = round(
            _st_lufs(stem_w, sr, row["t_word_s"], span=1.2), 2)
        row["stem_st_lufs"] = row["cue_only_st_lufs"]
        row["final_st_lufs"] = round(
            _st_lufs(x, sr, row["t_word_s"]), 2)
        seg = stem_w[int(row["t_word_s"] * sr):
                     int((row["t_word_s"] + 0.4) * sr)]
        row["spectral_centroid_hz"] = \
            int(v3.spectral_centroid(seg, sr)) if len(seg) and np.max(np.abs(seg)) > 1e-9 else 0
        row["peak_jump"] = round(float(np.max(np.abs(np.diff(
            x[int(row["t_word_s"] * sr):
              int((row["t_word_s"] + 0.6) * sr)], axis=0))))
            if len(x) else 0.0, 3)
    report["cue_measurements"] = cue_rows
    # sentence/pause proof table (A6-A9)
    pause_rows = []
    sent_peaks = []
    for i, g in enumerate(groups):
        seg = x[int(g["start_s"] * sr):int(g["end_s"] * sr)]
        if len(seg):
            sent_peaks.append(float(np.max(np.abs(seg))))
        if i + 1 >= len(groups):
            continue
        a, b = g["end_s"], groups[i + 1]["start_s"]
        if b - a < 0.08:
            continue
        pause = x[int(a * sr):int(b * sr)]
        pause_rows.append({
            "after": g.get("text", ""), "from_s": round(a, 3),
            "to_s": round(b, 3),
            "sentence_rms_db": round(_rms_db(seg), 2),
            "pause_rms_db": round(_rms_db(pause), 2),
            "pause_below_sentence_db": round(
                _rms_db(seg) - _rms_db(pause), 2)})
    report["pause_table"] = pause_rows
    if pause_rows:
        diffs = [r["pause_below_sentence_db"] for r in pause_rows]
        report["pause_below_median_db"] = round(
            float(np.median(diffs)), 2)
        report["pause_below_min_db"] = round(float(np.min(diffs)), 2)
    report["sentence_balance"] = sent_rows
    report["sentence_balance_target_db"] = \
        round(sent_target, 2) if sent_target is not None else None
    report["final_word_lifts"] = lifts
    if sent_rows:
        post = [r["dialogue_rms_db"] + r["balance_gain_db"]
                for r in sent_rows]
        report["dialogue_spread_post_db"] = round(
            float(np.percentile(post, 90) - np.percentile(post, 10)), 2)
    report["sentence_ceiling_hits"] = int(
        sum(1 for p in sent_peaks if p > 10 ** (-2.2 / 20)))
    bounds = [s[0] for s in bed_schedule] + [dur]
    states = []
    for (t0, state), t1 in zip(bed_schedule, bounds[1:]):
        seg = (bed_mix * v3._db2lin(gain_applied))[
            int((t0 + 1.8) * sr):int(t1 * sr)]
        states.append({"state": state, "from_s": t0,
                       "stem_lufs": round(
                           float(v3.integrated_lufs(seg, sr)), 2)
                       if len(seg) > sr else None})
    report["bed_states"] = states
    report["bed_schedule"] = bed_schedule
    report["declared_silences"] = DECLARED_SILENCES
    report["voice_reverb_wet"] = VOICE_REVERB_WET
    report["voice_reverb_wet_v14"] = VOICE_REVERB_WET_V14
    report["voice_reverb_ratio"] = round(VOICE_REVERB_WET / VOICE_REVERB_WET_V14, 3)
    report["voice_reverb_delta_db"] = round(float(20 * np.log10(VOICE_REVERB_WET / VOICE_REVERB_WET_V14)), 2)
    report["gates_failures"] = gates_v15(report)
    return x, report
