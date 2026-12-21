"""Storyloom v13 sound: v12 sound design retimed to v13 anchors.

Same 14 motivated cues, 6 meaning-turn bed states, declared
silences, stereo geography TX left -> body centre -> RX right, and
the same hard gates (-14 LUFS, TP < -1, LRA, correlation) as
storyloom.sound_v5.  Only the anchor times moved: every cue is bound
to its v7 naming word from timing.json, bed turns sit on the loop
turns (mechanism, lab, caveat, standard, payoff), and the privacy
darken follows the sleep/leave/return line.  No cue-gap/density quota.
"""
from __future__ import annotations

import numpy as np

from storyloom import sound_v3 as v3
from storyloom.sound_v5 import DECLARED_SILENCES, STATE_MACRO_DB, gates_v5, sfx_v5

SR = v3.SR
# Mix-bus calibration (v13 sentence pauses widen loudness range:
# v12 calibration measured LRA 5.4, hard gate <=5.0; probe of
# bed/ratio variants chose the smallest change with margin,
# bed +1.5 dB and ratio 2.0 -> LRA 4.93, LUFS -14.10, TP -1.64).
# Cue kinds, bed states, geography and voice recipe unchanged.
BED_SUM_TARGET_LUFS = -28.5
BUS_COMP_RATIO = 2.0

# id, kind, anchor key, target LUFS-ST, pan, peak?
CUE_DEFS = [
    ("C1", "field_disturb", "moving", -12.0, 0.15, False),
    ("C2", "body_thump", "body", -6.0, 0.0, True),
    ("C3", "reflection_ticks4", "bounces", -16.0, 0.0, False),
    ("C4", "csi_rows", "csi", -14.0, 0.35, False),
    ("C5", "footsteps4", "walk", -14.0, 0.1, False),
    ("C6", "breath_noise", "breathing", -14.0, 0.0, False),  # v11: audibility vs deeper voice ducking
    ("C7", "alert_chime", "alerts", -13.0, 0.55, False),
    ("C8", "joint_blips", "skeleton", -9.0, 0.0, True),
    ("C9", "wall_ab", "wall", -12.0, 0.2, False),
    ("C10", "region_count24", "twentyfour", -14.0, 0.0, False),
    ("C11", "array_nodes", "receivers", -15.0, 0.0, False),
    ("C12", "paper_stamp", "standard", -10.5, -0.2, False),
    ("C13", "room_resonance", "sensor", -6.0, 0.0, True),
    ("C14", "toggle_click", "enabled", -9.0, 0.5, False),  # v11: audibility calibration
]


def cues_from_anchors(anchors: dict) -> list[tuple]:
    return [(cid, kind, key, float(anchors[key]), target, pan, peak)
            for cid, kind, key, target, pan, peak in CUE_DEFS]


def bed_from_anchors(anchors: dict, shot_start: dict) -> list[tuple]:
    # intro hook -> calm mechanism -> tension lab -> outro caveat ->
    # theme standard -> outro payoff (resolve lift in mix)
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


def mix_v7(voice, anchors: dict, shot_start: dict, sr=SR, seed=11):
    """Voice (Kokoro natural, sentence pauses) + bed + cues -> -14 LUFS."""
    cues = cues_from_anchors(anchors)
    bed_schedule = bed_from_anchors(anchors, shot_start)
    payoff_t = shot_start["V7-22"]
    privacy_t = shot_start["V7-21"]
    if voice.ndim == 1:
        voice = np.stack([voice, voice], axis=1)
    elif voice.shape[1] == 1:
        voice = np.repeat(voice, 2, axis=1)
    dur = len(voice) / sr
    voice_n = voice * v3._db2lin(-16.0 - v3.integrated_lufs(voice, sr))
    stems = v3.bed_stems(dur, bed_schedule, sr, seed=seed)
    for k in stems:
        if len(stems[k]) < len(voice_n):
            stems[k] = np.pad(stems[k], ((0, len(voice_n) - len(stems[k])), (0, 0)))
        stems[k] = stems[k][:len(voice_n)]
    bed_sum = sum(stems.values())
    bed_gain = v3._db2lin(BED_SUM_TARGET_LUFS - v3.integrated_lufs(bed_sum, sr))
    duck_db = v3.ducking_gain_db(voice_n, sr)[:len(voice_n)]
    stem_duck = {"pad": 0.55, "bass": 0.45, "arp": 1.0, "drums": 0.85, "sub": 0.30}
    bed_mix = np.zeros_like(voice_n)
    for name, stem in stems.items():
        bed_mix += stem * bed_gain * v3._db2lin(duck_db * stem_duck[name])[:, None]
    if "sub" in stems:
        bed_mix += stems["sub"] * bed_gain * 0.55 * v3._db2lin(duck_db * stem_duck["sub"])[:, None]
    macro = np.full(len(voice_n), STATE_MACRO_DB[bed_schedule[0][1]])
    for t0, state in bed_schedule[1:]:
        j0, j1 = int(t0 * sr), min(len(voice_n), int(t0 * sr) + int(1.6 * sr))
        frac = np.linspace(0, 1, j1 - j0)
        smooth = frac * frac * (3 - 2 * frac)
        macro[j0:j1] = macro[j0] + (STATE_MACRO_DB[state] - macro[j0]) * smooth
        macro[j1:] = STATE_MACRO_DB[state]
    j0, j1 = int(payoff_t * sr), min(len(voice_n), int((payoff_t + 1.53) * sr))
    frac = np.linspace(0, 1, j1 - j0)
    macro[j0:j1] += 1.0 * (frac * frac * (3 - 2 * frac))
    macro[j1:] += 1.0
    env = np.ones(len(voice_n))
    for a, b, db in ((privacy_t, privacy_t + 0.98, -1.5),
                     (payoff_t, payoff_t + 0.94, 0.0)):
        i0, i1 = int(a * sr), int(b * sr)
        ramp = np.linspace(0, 1, i1 - i0)
        start = env[i0]
        env[i0:i1] = start + (v3._db2lin(db) - start) * (ramp * ramp * (3 - 2 * ramp))
        env[i1:] = v3._db2lin(db)
    bed_mix = bed_mix * v3._db2lin(macro)[:, None] * env[:, None]
    fx = np.zeros_like(voice_n)
    fx_send = np.zeros_like(voice_n)
    cue_rows = []
    for i, (cid, kind, word, t_word, target, pan, peak) in enumerate(cues):
        hit = sfx_v5(kind, sr, 1.0, seed=100 + i)
        if pan:
            mid = (hit[:, 0] + hit[:, 1]) / 2
            side = (hit[:, 0] - hit[:, 1]) / 2
            hit = np.stack([mid * (1 - 0.55 * pan) + side,
                            mid * (1 + 0.55 * pan) - side], axis=1)
        cur = _st_lufs(hit, sr, 0.0, span=len(hit) / sr)
        hit = hit * v3._db2lin(target - cur)
        start = int(t_word * sr)
        e = min(len(fx), start + len(hit))
        if e > start:
            fx[start:e] += hit[:e - start]
            fx_send[start:e] += hit[:e - start] * 0.22
        cue_rows.append({"id": cid, "kind": kind, "at_word": word,
                         "t_word_s": t_word, "target_st_lufs": target,
                         "pan": pan, "peak": peak})
    fx = fx * v3._db2lin(duck_db * 0.88)[:, None]
    fx_send = fx_send * v3._db2lin(duck_db * 0.88)[:, None]
    ir = v3._reverb_ir(sr)
    music = bed_mix + v3._convolve_reverb(bed_mix, ir) * 0.14 + fx \
        + v3._convolve_reverb(fx_send, ir) * 0.5
    mid = (music[:, 0] + music[:, 1]) / 2
    side = (music[:, 0] - music[:, 1]) / 2 * 2.30
    music = np.stack([mid + side, mid - side], axis=1)
    voice_st = voice_n + v3._convolve_reverb(voice_n, ir) * 0.05
    raw = voice_st + music
    mono = np.mean(raw, axis=1)
    win = int(0.10 * sr)
    cs = np.concatenate([[0.0], np.cumsum(mono ** 2)])
    idx = np.arange(len(mono))
    lo = np.maximum(0, idx - win // 2)
    hi = np.minimum(len(mono), idx + win // 2)
    env_db = 10 * np.log10(np.maximum((cs[hi] - cs[lo]) / (hi - lo), 1e-12))
    over = np.maximum(0.0, env_db + 15.0)
    gain_db = -(1.0 - 1.0 / BUS_COMP_RATIO) * over
    k = int(0.05 * sr)
    gain_db = np.convolve(np.pad(gain_db, (k, k), mode="edge"),
                          np.ones(2 * k + 1) / (2 * k + 1), mode="valid")[:len(raw)]
    raw = raw * v3._db2lin(gain_db)[:, None]
    x = raw
    for _ in range(5):
        lufs = v3.integrated_lufs(x, sr)
        x = x * v3._db2lin(-14.0 - lufs)
        x, _gr = v3._lookahead_limiter(x, sr, -1.3)
        if abs(v3.integrated_lufs(x, sr) + 14.0) < 0.08:
            break
    x, _gr = v3.true_peak_limit(x, sr, ceiling_db=-1.8)
    gain_applied = v3.integrated_lufs(x, sr) - v3.integrated_lufs(raw, sr)
    report = v3.measure_all(x, cue_times=[c[3] for c in cues], sr=sr)
    st = v3.shortterm_lufs(x, sr)
    st = st[st > -70]
    report["st_p95_p5_lu"] = round(float(np.percentile(st, 95) - np.percentile(st, 5)), 2)
    mid_e = float(np.mean(((x[:, 0] + x[:, 1]) / 2) ** 2))
    side_e = float(np.mean(((x[:, 0] - x[:, 1]) / 2) ** 2))
    report["side_mid_pct"] = round(100.0 * side_e / max(mid_e, 1e-12), 2)
    report["lr_balance_db"] = round(float(10 * np.log10(
        np.mean(x[:, 0] ** 2) / max(np.mean(x[:, 1] ** 2), 1e-12))), 2)
    mono = np.mean(x, axis=1)
    report["mono_fold_loss_lu"] = round(float(
        v3.integrated_lufs(x, sr) - v3.integrated_lufs(
            np.stack([mono, mono], axis=1), sr)), 2)
    report["below_minus40_pct"] = round(float(
        100.0 * np.mean(np.max(np.abs(x), axis=1) < 10 ** (-40 / 20))), 2)
    stem = music * v3._db2lin(gain_applied)
    for row in cue_rows:
        row["stem_st_lufs"] = round(_st_lufs(stem, sr, row["t_word_s"]), 2)
        row["final_st_lufs"] = round(_st_lufs(x, sr, row["t_word_s"]), 2)
        seg = stem[int(row["t_word_s"] * sr):int((row["t_word_s"] + 0.4) * sr)]
        row["spectral_centroid_hz"] = int(v3.spectral_centroid(seg, sr)) if len(seg) else 0
    report["cue_measurements"] = cue_rows
    bounds = [s[0] for s in bed_schedule] + [dur]
    states = []
    for (t0, state), t1 in zip(bed_schedule, bounds[1:]):
        seg = (bed_mix * v3._db2lin(gain_applied))[int((t0 + 1.8) * sr):int(t1 * sr)]
        states.append({"state": state, "from_s": t0,
                       "stem_lufs": round(float(v3.integrated_lufs(seg, sr)), 2)
                       if len(seg) > sr else None})
    report["bed_states"] = states
    report["bed_schedule"] = bed_schedule
    report["declared_silences"] = DECLARED_SILENCES
    report["gates_failures"] = gates_v5(report)
    return x, report
