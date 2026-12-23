# -*- coding: utf-8 -*-
"""Storyloom v3 sound design engine — ξανασχεδιασμός από μηδέν.

Feedback Θανάση 19/12/2026 στο Wi-Fi v2: SFX/instrumentals/music «δεν του
αρέσουν καθόλου». Άρα εδώ δεν υπάρχει κανένα στοιχείο του παλιού
sound_grade: νέα μουσική σύνθεση (πραγματική πρόοδος/ρυθμός/στρώματα),
νέα μηχανικά SFX (κλικ ρελέ, servo, ratchet, stamp, whoosh, impact, UI),
δεμένα σε κάθε οπτικό γεγονός μέσω trigger word, με δυναμική ανά πράξη.

Αρχές:
  * 100% procedural synthesis (numpy/scipy) — κανένα sample/μουσική
    τρίτου, καμία άδεια να ελεγχθεί, ledger: «synthesised in-repo».
    Deterministic seeds: ίδιο seed → ίδιο audio (regression tests).
  * Music bed = σύνθεση, όχι drone: D minor, i–VI–III–VII
    (Dm–B♭–F–C), 96 BPM, μπάσο με ρυθμικό pattern, pad με detuned
    αρμονικές, pluck arpeggio σε chord tones με dotted-8th echo,
    soft kick + shaker. States ανά πράξη αλλάζουν στρώματα/πυκνότητα,
    transitions σε όρια μέτρου με crossfade ενός μέτρου.
  * SFX = μηχανικά, πολυστρωματικά: transient + σώμα (resonance) +
    ουρά, stereo τοποθέτηση, reverb send από generated IR.
  * Mix: sidechain ducking ανά stem (arp/hat βουτάνε περισσότερο από
    pad/bass ώστε να μην σκεπάζουν σύμφωνα), SFX δεμένα σε exact word
    marks (missing/ambiguous = error, ποτέ guessed), master loudnorm
    −14 LUFS με lookahead limiter, true peak ≤ −1 dBTP επαληθευμένο
    με 4× oversampling.
  * Gates με μέτρηση (measure/gates): LUFS, TP, clipping, σιωπές,
    cue gap, events/min, onset rate, LRA. FAIL = δεν προχωρά assemble.

API για πυρήνα:
    from sound_v3 import Event, mix, measure_all, gates, write_wav
    master, report = mix(voice_stereo_48k, events, word_timings,
                         bed_schedule=[(0,"intro"),(12,"theme"),...])
    assert gates(report) == []
"""
from __future__ import annotations

import wave
from dataclasses import dataclass

import numpy as np
from scipy.signal import lfilter

SR = 48000


@dataclass(frozen=True)
class Config:
    sr: int = SR
    lufs_target: float = -14.0        # REA median −14,23· πλατφόρμα −14
    lufs_tol: float = 0.5
    true_peak_max_db: float = -1.0    # hard ceiling
    limiter_ceiling_db: float = -1.3  # περιθώριο για AAC overshoot
    silence_max_s: float = 0.7        # καμία νεκρή σιωπή >0,7s (REA)
    silence_thresh_dbfs: float = -50.0
    cue_gap_max_s: float = 4.5        # γεγονός ~κάθε 3s (REA 18,9/min)
    events_per_min_min: float = 15.0
    onset_rate_min: float = 1.0       # REA ~1,8/s· floor συντηρητικό
    lra_min_lu: float = 2.0           # REA gate 19/12: Keyframes LRA median 2,45, v2 1,1, expert mix 1,64 -> ενισχυμένη δυναμική integration
    low200_share_min: float = 0.35    # REA: <200Hz μερίδιο ενέργειας, KF median 49,6%, v2 21,6%, expert 26,4%
    bpm: float = 96.0
    root_hz: float = 73.42            # D2


CFG = Config()

# ---------------------------------------------------------------- DSP utils

def _t(n, sr=SR):
    return np.arange(n) / sr


def _db2lin(db):
    return 10 ** (db / 20.0)


def _stereo(mono, pan=0.0):
    """Constant-power pan, pan ∈ [−1, 1]."""
    ang = (pan + 1) * np.pi / 4
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)],
                    axis=1).astype(np.float64)


def _biquad(kind, freq, sr=SR, q=0.7071, gain_db=0.0):
    """RBJ biquad coefficients (b, a)."""
    w = 2 * np.pi * freq / sr
    alpha = np.sin(w) / (2 * q)
    cw = np.cos(w)
    if kind == "lowpass":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]
        a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "highpass":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
        a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "bandpass":  # constant 0 dB peak gain
        b = [alpha, 0, -alpha]
        a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "peaking":
        A = 10 ** (gain_db / 40)
        b = [1 + alpha * A, -2 * cw, 1 - alpha * A]
        a = [1 + alpha / A, -2 * cw, 1 - alpha / A]
    elif kind == "lowshelf":
        A = 10 ** (gain_db / 40)
        s = 2 * np.sqrt(A) * alpha
        b = [A * ((A + 1) - (A - 1) * cw + s),
             2 * A * ((A - 1) - (A + 1) * cw),
             A * ((A + 1) - (A - 1) * cw - s)]
        a = [(A + 1) + (A - 1) * cw + s,
             -2 * ((A - 1) + (A + 1) * cw),
             (A + 1) + (A - 1) * cw - s]
    else:
        raise ValueError(kind)
    b = np.array(b, float) / a[0]
    a = np.array(a, float) / a[0]
    return b, a


def _filt(x, kind, freq, sr=SR, q=0.7071, gain_db=0.0, passes=1):
    b, a = _biquad(kind, freq, sr, q, gain_db)
    y = x
    for _ in range(passes):
        y = lfilter(b, a, y, axis=0)
    return y


def _sweep_bandpass(x, sr, f0, f1, q=1.1, block=512):
    """Time-varying bandpass (whoosh/servo): coefficients ανά block,
    state συνεχής μέσω zi ώστε να μην υπάρχουν clicks."""
    from scipy.signal import lfilter_zi
    out = np.zeros_like(x)
    zi = None
    for i in range(0, len(x), block):
        seg = x[i:i + block]
        frac = (i + len(seg) / 2) / max(len(x), 1)
        fc = f0 * (f1 / f0) ** frac
        b, a = _biquad("bandpass", min(fc, sr * 0.45), sr, q)
        if zi is None:
            zi = lfilter_zi(b, a) * seg[0]
        seg_y, zi = lfilter(b, a, seg, zi=zi)
        out[i:i + len(seg)] = seg_y
    return out


def _adsr(n, sr, attack=0.005, decay_tau=0.15, sustain=0.0, release=0.05):
    """Envelope: attack γραμμικό, exp decay προς sustain, release στο τέλος."""
    t = _t(n, sr)
    env = sustain + (1 - sustain) * np.exp(-t / max(decay_tau, 1e-4))
    env *= np.minimum(1.0, t / max(attack, 1e-4))
    rel_n = min(n, int(release * sr))
    if rel_n > 0:
        env[-rel_n:] *= np.linspace(1, 0, rel_n) ** 1.5
    return env


def _fade_edges(x, sr, fade_s=0.003):
    n = min(len(x), int(fade_s * sr))
    if n > 1:
        ramp = np.linspace(0, 1, n)
        if x.ndim == 2:
            ramp = ramp[:, None]
        x = x.copy()
        x[:n] *= ramp
        x[-n:] *= ramp[::-1]
    return x


def _noise(rng, n):
    return rng.standard_normal(n)


def _pinkish(rng, n, sr=SR):
    """Φιλτραρισμένος θόρυβος ~1/f (για σώματα/ουρές, όχι λευκός)."""
    x = _noise(rng, n)
    y = _filt(x, "lowpass", 6000, sr)
    y += 0.6 * _filt(x, "lowpass", 800, sr)
    return y / (np.max(np.abs(y)) or 1)


def write_wav(path, x, sr=SR):
    pcm = np.clip(x, -1, 1)
    if pcm.ndim == 1:
        pcm = pcm[:, None]
    pcm16 = (pcm * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm16.tobytes())


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = w.readframes(n)
        sw = w.getsampwidth()
    if sw == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768
    elif sw == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2**31
    else:
        raise ValueError(f"unsupported sample width {sw}")
    return data.reshape(-1, ch), sr


def resample_to(x, sr_in, sr_out=SR):
    """FFT resample (φωνή 24k → 48k) ανά κανάλι."""
    if sr_in == sr_out:
        return x
    n_out = int(round(len(x) * sr_out / sr_in))
    if x.ndim == 1:
        x = x[:, None]
    out = np.zeros((n_out, x.shape[1]))
    for c in range(x.shape[1]):
        spec = np.fft.rfft(x[:, c])
        out[:, c] = np.fft.irfft(spec, n_out) * (n_out / len(x))
    return out

# ------------------------------------------------------------- measurement
# BS.1770 K-weighting @48kHz (συντελεστές ITU-R BS.1770-4)
_B1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
_A1 = [1.0, -1.69065929318241, 0.73248077421585]
_B2 = [1.0, -2.0, 1.0]
_A2 = [1.0, -1.99004745483398, 0.99007225036621]


def _k_weight(x):
    return lfilter(_B2, _A2, lfilter(_B1, _A1, x, axis=0), axis=0)


def _block_ms(x, sr, block_s, hop_s):
    y = _k_weight(np.atleast_2d(x).T if x.ndim == 1 else x)
    bs, hop = int(block_s * sr), int(hop_s * sr)
    power = np.sum(y ** 2, axis=1)
    if len(y) < bs:
        return np.array([np.mean(power)])
    csum = np.concatenate([[0], np.cumsum(power)])
    starts = np.arange(0, len(y) - bs + 1, hop)
    return (csum[starts + bs] - csum[starts]) / bs


def integrated_lufs(x, sr=SR):
    z = _block_ms(x, sr, 0.4, 0.1)
    loud = -0.691 + 10 * np.log10(np.maximum(z, 1e-12))
    keep = loud > -70.0
    if not keep.any():
        return -70.0
    rel = -0.691 + 10 * np.log10(np.mean(z[keep])) - 10.0
    keep &= loud > rel
    return float(-0.691 + 10 * np.log10(np.mean(z[keep])))


def shortterm_lufs(x, sr=SR):
    z = _block_ms(x, sr, 3.0, 0.1)
    return -0.691 + 10 * np.log10(np.maximum(z, 1e-12))


def lra(x, sr=SR):
    st = shortterm_lufs(x, sr)
    st = st[st > -70]
    if len(st) < 10:
        return 0.0
    st = st[st > integrated_lufs(x, sr) - 20]
    return float(np.percentile(st, 95) - np.percentile(st, 10)) \
        if len(st) else 0.0


def true_peak_db(x, oversample=4):
    peaks = []
    cols = [x[:, c] for c in range(x.shape[1])] if x.ndim == 2 else [x]
    chunk = 1 << 18
    for col in cols:
        for i in range(0, len(col), chunk):
            seg = col[i:i + chunk]
            up = np.fft.irfft(np.fft.rfft(seg),
                               len(seg) * oversample) * oversample
            peaks.append(np.max(np.abs(up)))
    p = max(peaks)
    return float(20 * np.log10(p)) if p > 0 else -np.inf


def onset_times(x, sr=SR, min_gap_s=0.09):
    """Spectral-flux onset detection (ίδιος detector για baseline & v3,
    ώστε το A/B να είναι δίκαιο). STFT 1024/256, flux = άθροισμα θετικών
    διαφορών log-magnitude, adaptive threshold median+0,5·MAD σε παράθυρο
    ±0,5s, peak picking με min gap."""
    mono = np.mean(x, axis=1) if x.ndim == 2 else x
    win, hop = 1024, 256
    if len(mono) < win * 2:
        return []
    frames = np.lib.stride_tricks.sliding_window_view(mono, win)[::hop]
    spec = np.abs(np.fft.rfft(frames * np.hanning(win), axis=1))
    logspec = np.log1p(spec * 20)
    flux = np.sum(np.maximum(np.diff(logspec, axis=0), 0), axis=1)
    flux = np.concatenate([[0], flux])
    # adaptive threshold
    half = int(0.5 * sr / hop)
    grid = np.arange(0, len(flux), 8)
    thr_grid = np.zeros(len(grid))
    for gi, i in enumerate(grid):
        seg = flux[max(0, i - half):i + half + 1]
        med = np.median(seg)
        thr_grid[gi] = med + 0.9 * np.median(np.abs(seg - med)) \
            + 0.12 * np.max(flux)
    thr = np.interp(np.arange(len(flux)), grid, thr_grid)
    times, last = [], -1e9
    for i in range(1, len(flux) - 1):
        if flux[i] > thr[i] and flux[i] >= flux[i - 1] \
                and flux[i] >= flux[i + 1]:
            t = i * hop / sr
            if t - last >= min_gap_s:
                times.append(round(float(t), 3))
                last = t
    return times


def silence_gaps(x, sr=SR, thresh_dbfs=CFG.silence_thresh_dbfs, min_s=0.35):
    mono = np.mean(x, axis=1) if x.ndim == 2 else x
    win = int(0.05 * sr)
    nwin = len(mono) // win
    if nwin == 0:
        return []
    rms = np.sqrt(np.mean(mono[:nwin * win].reshape(nwin, win) ** 2, axis=1))
    quiet = 20 * np.log10(np.maximum(rms, 1e-12)) < thresh_dbfs
    gaps, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        if (not q or i == nwin - 1) and start is not None:
            end = i if not q else i + 1
            dur = (end - start) * 0.05
            if dur > min_s:
                gaps.append((round(start * 0.05, 2), round(dur, 2)))
            start = None
    return gaps


def spectral_centroid(x, sr=SR):
    mono = np.mean(x, axis=1) if x.ndim == 2 else x
    win, hop = 4096, 2048
    frames = np.lib.stride_tricks.sliding_window_view(mono, win)[::hop]
    spec = np.abs(np.fft.rfft(frames * np.hanning(win), axis=1))
    freqs = np.fft.rfftfreq(win, 1 / sr)
    cent = np.sum(spec * freqs, axis=1) / np.maximum(np.sum(spec, axis=1), 1e-12)
    energy = np.sum(spec, axis=1)
    return float(np.average(cent, weights=energy))


def measure_all(x, cue_times=(), sr=SR):
    dur = len(x) / sr
    onsets = onset_times(x, sr)
    st = shortterm_lufs(x, sr)
    st = st[st > -70]
    mono = np.mean(x, axis=1) if x.ndim == 2 else x
    rms = float(np.sqrt(np.mean(mono ** 2)))
    peak = float(np.max(np.abs(x)))
    corr = None
    if x.ndim == 2 and x.shape[1] == 2:
        corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
    pts = [0.0] + sorted(cue_times) + [dur]
    return {
        "duration_s": round(dur, 3),
        "lufs_integrated": round(integrated_lufs(x, sr), 2),
        "true_peak_dbtp": round(true_peak_db(x), 2),
        "sample_peak_dbfs": round(20 * np.log10(peak), 2) if peak else None,
        "lra_lu": round(lra(x, sr), 2),
        "shortterm_p10_lufs": round(float(np.percentile(st, 10)), 2)
        if len(st) else None,
        "shortterm_p95_lufs": round(float(np.percentile(st, 95)), 2)
        if len(st) else None,
        "crest_db": round(20 * np.log10(peak / rms), 2) if rms else None,
        "clipping_samples": int(np.sum(np.abs(x) >= 0.999)),
        "silences_over_0.7s": silence_gaps(x, sr, min_s=0.7),
        "silences_over_0.35s": silence_gaps(x, sr, min_s=0.35),
        "onset_count": len(onsets),
        "onsets_per_s": round(len(onsets) / dur, 3) if dur else 0,
        "spectral_centroid_hz": round(spectral_centroid(x, sr)),
        "low200_share": low200_share(x, sr),
        "stereo_correlation": round(corr, 3) if corr is not None else None,
        "cue_count": len(list(cue_times)),
        "cue_gap_max_s": round(float(np.max(np.diff(pts))), 3),
        "events_per_min": round(len(list(cue_times)) / dur * 60, 2)
        if dur else 0,
    }


def low200_share(x, sr=SR):
    """REA extra-audio μέθοδος: διάμεσος ανά-δευτερόλεπτο μερίδιο
    φασματικής ενέργειας <200Hz (mono). KF median 49,6%, v2 21,6%."""
    mono = np.mean(x, axis=1) if x.ndim == 2 else x
    shares = []
    for i in range(0, len(mono) - sr, sr):
        seg = mono[i:i + sr] * np.hanning(sr)
        spec = np.abs(np.fft.rfft(seg)) ** 2
        freqs = np.fft.rfftfreq(sr, 1 / sr)
        total = spec.sum()
        if total > 0:
            shares.append(spec[freqs < 200].sum() / total)
    return round(float(np.median(shares)), 3) if shares else 0.0


def gates(m, cfg=CFG):
    """Hard gates· κενή λίστα = PASS. QC κόβει, δεν προειδοποιεί."""
    e = []
    if abs(m["lufs_integrated"] - cfg.lufs_target) > cfg.lufs_tol:
        e.append(f"LUFS {m['lufs_integrated']} εκτός "
                 f"{cfg.lufs_target}±{cfg.lufs_tol}")
    if m["true_peak_dbtp"] > cfg.true_peak_max_db:
        e.append(f"true-peak {m['true_peak_dbtp']} dBTP > "
                 f"{cfg.true_peak_max_db}")
    if m["clipping_samples"] > 0:
        e.append(f"clipping {m['clipping_samples']} samples")
    if m.get("silences_over_0_7s") or m.get("silences_over_0.7s"):
        e.append(f"σιωπές >0,7s: {m.get('silences_over_0_7s')}")
    if m["cue_count"] and m["cue_gap_max_s"] > cfg.cue_gap_max_s:
        e.append(f"cue gap {m['cue_gap_max_s']}s > {cfg.cue_gap_max_s}s")
    if m["cue_count"] and m["events_per_min"] < cfg.events_per_min_min:
        e.append(f"events/min {m['events_per_min']} < "
                 f"{cfg.events_per_min_min}")
    if m["onsets_per_s"] < cfg.onset_rate_min:
        e.append(f"onsets {m['onsets_per_s']}/s < {cfg.onset_rate_min}/s "
                 f"(REA ~1,8/s)")
    if m.get("stereo_correlation") is not None \
            and m["stereo_correlation"] > 0.98:
        e.append(f"stereo correlation {m['stereo_correlation']} > 0,98 "
                 f"(πρακτικά mono master, baseline v2 ήταν 1,0)")
    if m.get("low200_share", 0) < cfg.low200_share_min:
        e.append(f"<200Hz μερίδιο {m.get('low200_share')} < "
                 f"{cfg.low200_share_min} (REA KF median 0,496, v2 0,216)")
    if m["lra_lu"] < cfg.lra_min_lu:
        e.append(f"LRA {m['lra_lu']} LU < {cfg.lra_min_lu} "
                 f"(επίπεδη δυναμική, baseline v2 ήταν 1,2)")
    return e

# ------------------------------------------------------------------- SFX
# Μηχανική παλέτα: κάθε ήχος = transient + σώμα/resonance + ουρά.
# Όλα procedural, deterministic seed ανά kind+seed.

def _resonator(x, sr, freq, q=18):
    """Σώμα: bandpass υψηλού Q πάνω σε διέγερση (ξύλο/μέταλλο/πλαστικό)."""
    return _filt(x, "bandpass", freq, sr, q=q)


def _click_body(rng, sr, dur=0.09, body_hz=2400, body_q=14, bright=0.7):
    """Κλικ ρελέ/διακόπτη: διπλό transient (επαφή + επαναφορά) + σώμα."""
    n = int(dur * sr)
    x = np.zeros(n)
    for at, amp in ((0.0, 1.0), (0.012, 0.55)):
        i = int(at * sr)
        burst = _noise(rng, min(n - i, int(0.004 * sr)))
        burst *= np.exp(-_t(len(burst), sr) / 0.0012)
        x[i:i + len(burst)] += amp * burst
    body = _resonator(_noise(rng, n) * _adsr(n, sr, 0.001, 0.02),
                      sr, body_hz, body_q)
    x += bright * body / (np.max(np.abs(body)) or 1) * 0.6
    x += 0.25 * np.sin(2 * np.pi * body_hz * 0.42 * _t(n, sr)) \
        * _adsr(n, sr, 0.001, 0.018)
    return x


def _tick(rng, sr, freq=3200, dur=0.045, amp=1.0):
    """Ratchet tick: σύντομο resonant χτύπημα με pick transient."""
    n = int(dur * sr)
    x = np.sin(2 * np.pi * freq * _t(n, sr)) * _adsr(n, sr, 0.0008, 0.012)
    x += 0.5 * np.sin(2 * np.pi * freq * 2.76 * _t(n, sr)) \
        * _adsr(n, sr, 0.0008, 0.006)
    tr = _noise(rng, int(0.003 * sr))
    x[:len(tr)] += 0.7 * tr * np.exp(-_t(len(tr), sr) / 0.0009)
    return amp * x


def _thud(rng, sr, dur=0.45, f0=110, f1=48, noise_amt=0.35):
    """Impact/σφραγίδα/τοίχος: pitch-drop sub + σώμα + θόρυβος επαφής."""
    n = int(dur * sr)
    t = _t(n, sr)
    f = f1 + (f0 - f1) * np.exp(-t / 0.045)
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * _adsr(n, sr, 0.003, 0.13)
    x += 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / sr) \
        * _adsr(n, sr, 0.003, 0.05)
    contact = _filt(_pinkish(rng, n, sr), "lowpass", 900, sr) \
        * _adsr(n, sr, 0.002, 0.03)
    x += noise_amt * contact / (np.max(np.abs(contact)) or 1)
    return x


def _whoosh(rng, sr, dur=0.5, f0=350, f1=3800, pan_from=-0.6, pan_to=0.6,
            q=1.0):
    """Whoosh: swept bandpass noise, stereo κίνηση pan_from→pan_to."""
    n = int(dur * sr)
    t = _t(n, sr)
    x = _sweep_bandpass(_noise(rng, n), sr, f0, f1, q=q)
    x *= np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4
    x /= (np.max(np.abs(x)) or 1)
    pans = np.linspace(pan_from, pan_to, n)
    ang = (pans + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], axis=1)


def _servo(rng, sr, dur=0.55, f0=280, f1=880):
    """Servo μοτέρ: FM whine με ramp + gear ticks + μηχανικός θόρυβος."""
    n = int(dur * sr)
    t = _t(n, sr)
    frac = np.clip(t / dur, 0, 1)
    ease = frac * frac * (3 - 2 * frac)
    f = f0 * (f1 / f0) ** ease
    phase = 2 * np.pi * np.cumsum(f) / sr
    mod = 1 + 0.35 * np.sin(2 * np.pi * 47 * t)  # gear mesh AM
    x = (np.sin(phase) + 0.35 * np.sin(2 * phase)
         + 0.15 * np.sin(3.01 * phase)) * mod
    x = _filt(x, "bandpass", 900, sr, q=0.6)
    env = np.minimum(1, t / 0.06) * np.minimum(1, (dur - t) / 0.09)
    x *= env
    ticks = np.zeros(n)
    rate = 14 + 26 * ease  # ticks πυκνώνουν όσο ανεβαίνει στροφές
    pos = 0.0
    while pos < dur - 0.05:
        i = int(pos * sr)
        tk = _tick(rng, sr, freq=2600, dur=0.03, amp=0.35)
        ticks[i:i + len(tk)] += tk[:n - i]
        pos += 1.0 / rate[min(i, n - 1)]
    noise = _filt(_noise(rng, n), "bandpass", 2400, sr, q=0.8) * env * 0.18
    return 0.55 * x / (np.max(np.abs(x)) or 1) + ticks + noise


def _ping(sr, dur=0.7, freq=1244.5, decay=0.22):
    """Sonar/radio ping: καθαρό sine + αρμονική, μακρά ουρά."""
    n = int(dur * sr)
    t = _t(n, sr)
    x = np.sin(2 * np.pi * freq * t) * _adsr(n, sr, 0.004, decay)
    x += 0.3 * np.sin(2 * np.pi * freq * 2 * t) * _adsr(n, sr, 0.004, decay / 2)
    x += 0.12 * np.sin(2 * np.pi * freq * 3.02 * t) \
        * _adsr(n, sr, 0.004, decay / 3)
    return x


def _pluck_note(freq, sr, dur=1.4, bright=1.0):
    """Pluck (arp): αρμονικές με decay ∝ 1/h² + pick transient.
    Cache-άρεται από τον bed generator ανά συχνότητα."""
    n = int(dur * sr)
    t = _t(n, sr)
    x = np.zeros(n)
    for h in range(1, 9):
        if freq * h > 9000:
            break
        tau = 0.55 / (h ** 1.35) * bright
        x += np.sin(2 * np.pi * freq * h * t + 0.02 * h) \
            * np.exp(-t / tau) / (h ** 1.25)
    return x / 1.6


def _chime(sr, dur=0.9, freqs=(1318.5, 1975.5)):
    """UI/alert chime: FM καμπανάκια, ήπια επίθεση."""
    n = int(dur * sr)
    t = _t(n, sr)
    x = np.zeros(n)
    for i, f in enumerate(freqs):
        off = int(i * 0.09 * sr)
        seg_t = t[:n - off]
        carrier = np.sin(2 * np.pi * f * seg_t
                         + 1.8 * np.exp(-seg_t / 0.08)
                         * np.sin(2 * np.pi * f * 2.76 * seg_t))
        x[off:] += carrier * _adsr(n - off, sr, 0.006, 0.3) / len(freqs)
    return x


def _riser(rng, sr, dur=0.9):
    """Riser: ανερχόμενος θόρυβος + sine glissando, κόβεται στο γεγονός
    (τοποθετείται ώστε να ΤΕΛΕΙΩΝΕΙ στη λέξη — βλ. mix lead_s)."""
    n = int(dur * sr)
    t = _t(n, sr)
    x = _sweep_bandpass(_noise(rng, n), sr, 300, 6500, q=0.9)
    x /= (np.max(np.abs(x)) or 1)
    f = 196 * (4.0 ** (t / dur))
    x = 0.65 * x + 0.35 * np.sin(2 * np.pi * np.cumsum(f) / sr)
    x *= (t / dur) ** 2.2
    x[-int(0.01 * sr):] *= np.linspace(1, 0.2, int(0.01 * sr))
    return x


def _sequence(rng, sr, parts, gap_s):
    """Συνθέτει parts [(mono, pan, gain)] με σταθερό gap· stereo έξοδος."""
    total = int((gap_s * (len(parts) - 1)) * sr) \
        + max(len(p[0]) for p in parts)
    out = np.zeros((total, 2))
    for i, (mono, pan, gain) in enumerate(parts):
        s = int(i * gap_s * sr)
        seg = _stereo(mono, pan) * gain
        out[s:s + len(seg)] += seg[:total - s]
    return out


# kind -> (διάρκεια s, lead_s: πόσο ΠΡΙΝ τη λέξη ξεκινά, reverb send)
SFX_SPECS = {
    "radio_pulse":  (0.85, 0.0, 0.35),
    "stamp":        (0.50, 0.0, 0.15),
    "path_ticks":   (0.75, 0.0, 0.20),
    "lock_click":   (0.35, 0.0, 0.10),
    "grid_rise":    (0.80, 0.0, 0.30),
    "wave_sweep":   (0.70, 0.05, 0.30),
    "breath":       (0.90, 0.0, 0.25),
    "alert_chime":  (0.95, 0.0, 0.30),
    "icon_off":     (0.45, 0.0, 0.10),
    "riser":        (0.95, 0.90, 0.25),
    "joint_ticks":  (0.85, 0.0, 0.20),
    "wall_thud":    (0.70, 0.0, 0.35),
    "count_ticks":  (0.85, 0.0, 0.15),
    "node_pops":    (0.70, 0.0, 0.20),
    "marker_snap":  (0.30, 0.0, 0.10),
    "lock_clicks":  (0.60, 0.0, 0.10),
    "settle":       (0.80, 0.0, 0.30),
    "seal_stamp":   (0.65, 0.0, 0.20),
    "plate_click":  (0.40, 0.0, 0.15),
    "packet_pings": (0.85, 0.0, 0.30),
    "room_hits":    (0.80, 0.0, 0.20),
    "timeline_ticks": (0.85, 0.0, 0.15),
    "exit_whoosh":  (0.60, 0.0, 0.20),
    "warm_hit":     (0.90, 0.0, 0.35),
    "toggle_end":   (0.60, 0.0, 0.15),
    "click":        (0.12, 0.0, 0.05),
    "servo":        (0.60, 0.0, 0.15),
    "whoosh":       (0.55, 0.10, 0.20),
    "impact":       (0.70, 0.0, 0.30),
    "ui_tick":      (0.10, 0.0, 0.05),
    "ui_confirm":   (0.55, 0.0, 0.20),
    "ping":         (0.75, 0.0, 0.35),
    "pop":          (0.18, 0.0, 0.10),
}


def sfx(kind, sr=SR, intensity=1.0, seed=7):
    """Ένα μηχανικό SFX, stereo float64, peak ≈0,8×intensity.
    Deterministic: ίδιο (kind, seed) → ίδιο audio."""
    if kind not in SFX_SPECS:
        raise ValueError(f"άγνωστο sfx kind: {kind!r} "
                         f"(έγκυρα: {sorted(SFX_SPECS)})")
    rng = np.random.default_rng(seed * 100003
                                + sum((i + 1) * ord(c)
                                      for i, c in enumerate(kind)))
    dur = SFX_SPECS[kind][0]
    n = int(dur * sr)
    t = _t(n, sr)
    if kind == "radio_pulse":
        x = _stereo(_ping(sr, dur, 987.8, 0.3), -0.15)
        ring = np.sin(2 * np.pi * 65 * t) * _adsr(n, sr, 0.01, 0.25)
        x += _stereo(0.35 * ring, 0.1)
    elif kind == "stamp":
        x = _stereo(_thud(rng, sr, 0.5, 140, 55, 0.5), 0.0)
        paper = _filt(_noise(rng, n), "highpass", 2500, sr) \
            * _adsr(n, sr, 0.002, 0.05)
        x += _stereo(0.3 * paper / (np.max(np.abs(paper)) or 1), 0.2)
    elif kind == "path_ticks":
        x = _sequence(rng, sr, [(_tick(rng, sr, 2400 + 350 * i), -0.5 + 0.25 * i, 0.8)
                                for i in range(5)], 0.11)
    elif kind == "lock_click":
        x = _sequence(rng, sr, [(_click_body(rng, sr, 0.12, 1900), -0.1, 0.9),
                                (_click_body(rng, sr, 0.12, 2600), 0.1, 1.0)], 0.13)
    elif kind == "grid_rise":
        parts = [(_ping(sr, 0.55, f, 0.16), -0.4 + 0.2 * i, 0.55)
                 for i, f in enumerate((587.3, 880.0, 1174.7, 1760.0))]
        x = _sequence(rng, sr, parts, 0.09)
    elif kind == "wave_sweep":
        x = _whoosh(rng, sr, dur, 250, 2600, -0.7, 0.7, q=0.8)
        x += _stereo(0.3 * np.sin(2 * np.pi * (180 + 240 * t / dur) * t)
                     * np.sin(np.pi * t / dur), 0)
    elif kind == "breath":
        noise = _sweep_bandpass(_noise(rng, n), sr, 500, 1100, q=0.7)
        noise /= (np.max(np.abs(noise)) or 1)
        x = _stereo(noise * np.sin(np.pi * t / dur) ** 1.6 * 0.7, 0)
        x += _stereo(0.25 * np.sin(2 * np.pi * 220 * t)
                     * (0.5 + 0.5 * np.sin(2 * np.pi * 0.55 * t))
                     * np.sin(np.pi * t / dur), 0)
    elif kind == "alert_chime":
        x = _stereo(_chime(sr, dur, (1568.0, 2093.0)), 0.15)
        x[:int(0.1 * sr)] += _stereo(_click_body(rng, sr, 0.1, 3000), -0.2)[:int(0.1 * sr)] * 0.5
    elif kind == "icon_off":
        x = _sequence(rng, sr, [(_click_body(rng, sr, 0.1, 2100), -0.25, 0.85),
                                (_click_body(rng, sr, 0.1, 1500), 0.25, 0.85)], 0.16)
        m = len(x)
        down = np.sin(2 * np.pi * np.cumsum(660 * np.exp(-t[:m] / 0.09) + 220) / sr) \
            * _adsr(m, sr, 0.005, 0.12)
        x += _stereo(0.3 * down, 0)
    elif kind == "riser":
        x = _stereo(_riser(rng, sr, dur), 0)
    elif kind == "joint_ticks":
        x = _sequence(rng, sr, [(_tick(rng, sr, 2800 + 180 * i, amp=0.75),
                                 -0.45 + 0.15 * i, 0.85) for i in range(7)], 0.095)
    elif kind == "wall_thud":
        x = _stereo(_thud(rng, sr, dur, 95, 42, 0.55), 0)
        hum = np.sin(2 * np.pi * 120 * t) * np.minimum(1, t / 0.15) \
            * np.exp(-t / 0.4)
        x += _stereo(0.18 * hum, 0.1)
    elif kind == "count_ticks":
        x = _sequence(rng, sr, [(_tick(rng, sr, 3400, amp=0.7), -0.3 + 0.1 * i, 0.8)
                                for i in range(8)], 0.085)
        last = _stereo(_ping(sr, 0.4, 1760.0, 0.14), 0.35)
        s = int(8 * 0.085 * sr)
        if s + len(last) > len(x):
            x = np.pad(x, ((0, s + len(last) - len(x)), (0, 0)))
        x[s:s + len(last)] += last * 0.6
    elif kind == "node_pops":
        def pop(f):
            nn = int(0.16 * sr)
            tt = _t(nn, sr)
            fr = 180 + (f - 180) * np.exp(-tt / 0.02)
            return np.sin(2 * np.pi * np.cumsum(fr) / sr) \
                * _adsr(nn, sr, 0.002, 0.045)
        x = _sequence(rng, sr, [(pop(520 + 160 * i), -0.5 + 0.25 * i, 0.9)
                                for i in range(5)], 0.1)
    elif kind == "marker_snap":
        snap = _click_body(rng, sr, 0.14, 3400, bright=0.9)
        x = np.pad(_stereo(snap, 0.1), ((0, n - len(snap)), (0, 0)))
        x += _stereo(0.4 * _ping(sr, dur, 2093.0, 0.1), 0.1)
    elif kind == "lock_clicks":
        x = _sequence(rng, sr, [(_click_body(rng, sr, 0.11, 1700 + 300 * i),
                                 -0.3 + 0.2 * i, 0.9) for i in range(4)], 0.12)
    elif kind == "settle":
        x = _whoosh(rng, sr, dur, 2400, 300, 0.4, -0.2, q=0.8) * 0.8
        warm = np.sin(2 * np.pi * 146.8 * t) * _adsr(n, sr, 0.08, 0.35)
        warm += 0.5 * np.sin(2 * np.pi * 220 * t) * _adsr(n, sr, 0.08, 0.3)
        x += _stereo(0.4 * warm, 0)
    elif kind == "seal_stamp":
        x = _stereo(_thud(rng, sr, dur, 160, 60, 0.45), 0)
        rise = _whoosh(rng, sr, 0.25, 400, 3000, -0.3, 0.3, q=0.9)
        x[:len(rise)] += rise * 0.35
        x += _stereo(0.35 * _chime(sr, dur, (1046.5,)), 0.15)
    elif kind == "plate_click":
        plate = _resonator(_noise(rng, n) * _adsr(n, sr, 0.001, 0.06),
                           sr, 1250, q=22)
        plate += 0.6 * _resonator(_noise(rng, n) * _adsr(n, sr, 0.001, 0.04),
                                  sr, 2870, q=26)
        x = _stereo(plate / (np.max(np.abs(plate)) or 1), 0.05)
        x[:int(0.12 * sr)] += _stereo(_click_body(rng, sr, 0.12, 2300), -0.1)[:int(0.12 * sr)]
    elif kind == "packet_pings":
        x = _sequence(rng, sr, [(_ping(sr, 0.45, 1568.0 if i % 2 == 0 else 1174.7, 0.12),
                                 -0.55 if i % 2 == 0 else 0.55, 0.6)
                                for i in range(6)], 0.11)
    elif kind == "room_hits":
        x = _sequence(rng, sr, [(_thud(rng, sr, 0.3, 130 - 12 * i, 55, 0.3),
                                 -0.4 + 0.27 * i, 0.75) for i in range(4)], 0.14)
    elif kind == "timeline_ticks":
        x = _sequence(rng, sr, [(_tick(rng, sr, 2000 + 140 * i, amp=0.65),
                                 -0.55 + 0.14 * i, 0.8) for i in range(9)], 0.075)
    elif kind == "exit_whoosh":
        x = _whoosh(rng, sr, dur, 3200, 280, 0.7, -0.7, q=0.9)
    elif kind == "warm_hit":
        x = _stereo(_thud(rng, sr, dur, 98, 49, 0.25), 0)
        chord = sum(np.sin(2 * np.pi * f * t) * _adsr(n, sr, 0.02, 0.4)
                    for f in (146.8, 220.0, 293.7, 349.2)) / 4
        x += _stereo(0.55 * chord, 0)
    elif kind == "toggle_end":
        x = _sequence(rng, sr, [(_click_body(rng, sr, 0.12, 2000), -0.15, 1.0),
                                (_click_body(rng, sr, 0.12, 2900), 0.15, 1.0)], 0.17)
        x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
        x += _stereo(0.45 * _chime(sr, dur, (1318.5, 1760.0)), 0.1)
    elif kind == "click":
        x = _stereo(_click_body(rng, sr, dur, 2500), 0)
    elif kind == "servo":
        x = _stereo(_servo(rng, sr, dur), -0.1)
    elif kind == "whoosh":
        x = _whoosh(rng, sr, dur, 300, 4200, -0.65, 0.65, q=1.0)
    elif kind == "impact":
        x = _stereo(_thud(rng, sr, dur, 150, 44, 0.5), 0)
    elif kind == "ui_tick":
        x = _stereo(_tick(rng, sr, 3600), 0.1)
    elif kind == "ui_confirm":
        x = _stereo(_chime(sr, dur, (1174.7, 1760.0)), 0.1)
    elif kind == "ping":
        x = _stereo(_ping(sr, dur, 1244.5, 0.24), 0.2)
    elif kind == "pop":
        nn = n
        fr = 190 + 420 * np.exp(-t / 0.018)
        x = _stereo(np.sin(2 * np.pi * np.cumsum(fr) / sr)
                    * _adsr(nn, sr, 0.002, 0.05), -0.1)
    else:  # pragma: no cover - SFX_SPECS guard above
        raise ValueError(kind)
    if len(x) < n:
        x = np.pad(x, ((0, n - len(x)), (0, 0)))
    x = _fade_edges(x[:n], sr, 0.002)
    peak = np.max(np.abs(x)) or 1.0
    return x / peak * 0.8 * intensity


# storyboard sound_cue (Wi-Fi) + γενικά visual kinds → SFX kind.
# Ο coordinator δηλώνει event kind· εδώ είναι η μετάφραση σε ήχο.
EVENT_TO_SFX = {
    "soft_radio_pulse": "radio_pulse",
    "two_muted_stamps": "stamp",
    "path_ticks_stagger": "path_ticks",
    "packet_lock_click": "lock_click",
    "grid_rise_tone": "grid_rise",
    "footstep_wave_sweep": "wave_sweep",
    "breath_sine_soft": "breath",
    "alert_chime_soft": "alert_chime",
    "icon_off_clicks": "icon_off",
    "riser_low": "riser",
    "joint_ticks": "joint_ticks",
    "wall_thud_field_hum": "wall_thud",
    "count_up_ticks": "count_ticks",
    "node_pop_stagger": "node_pops",
    "marker_snap": "marker_snap",
    "lock_clicks": "lock_clicks",
    "field_settle": "settle",
    "paper_rise_seal_stamp": "seal_stamp",
    "plate_click": "plate_click",
    "packet_pings": "packet_pings",
    "room_state_soft_hits": "room_hits",
    "timeline_ticks": "timeline_ticks",
    "icon_exit_whoosh": "exit_whoosh",
    "low_warm_hit": "warm_hit",
    "toggle_click_end": "toggle_end",
    # γενικά οπτικά γεγονότα
    "reveal": "grid_rise", "transform": "servo", "label": "marker_snap",
    "count-up": "count_ticks", "camera": "lock_click", "cut": "whoosh",
    "impact": "impact", "whoosh": "whoosh", "riser": "riser",
    "boom": "impact", "tick": "ui_tick", "pop": "pop",
    "click": "click", "servo": "servo", "confirm": "ui_confirm",
    "pulse": "radio_pulse", "ticks": "path_ticks", "reverse": "exit_whoosh",
    "sizzle": "breath", "hum": "settle", "roomtone": "settle",
    "drip": "pop", "cuptap": "plate_click", "murmur": "room_hits",
    "scanclank": "lock_clicks", "whooshes": "whoosh", "moduleclicks": "joint_ticks",
}

# ---------------------------------------------------------------- music bed
# Σύνθεση: D minor i–VI–III–VII (Dm–B♭–F–C), 96 BPM, ένα ακόρντο/μέτρο.
# Στρώματα: pad (detuned αρμονικές), bass (ρυθμικό pattern), pluck arp
# (chord tones + dotted-8th ping-pong echo), drums (soft kick/shaker).
# States αλλάζουν στρώματα/πυκνότητα — ένα επίπεδο bed όλη την ταινία
# είναι αποτυχία δυναμικής (baseline v2 LRA μόλις 1,2 LU).

def _midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# (root_midi, pad chord midis, arp midis)
_PROGRESSION = [
    (38, [50, 53, 57, 60], [62, 65, 69, 72, 76]),   # Dm
    (34, [46, 50, 53, 57], [58, 62, 65, 69, 72]),   # B♭
    (41, [53, 57, 60, 64], [65, 69, 72, 76, 79]),   # F
    (36, [48, 52, 55, 59], [60, 64, 67, 71, 74]),   # C
]

# state -> layer gains (pad, bass, arp, drums) + arp density + bass drive
BED_STATES = {
    "intro":   {"pad": 0.50, "bass": 0.22, "arp": 0.20, "drums": 0.0, "sub": 0.8,
                "arp_density": 0.35, "bass_drive": 0.3},
    "calm":    {"pad": 0.75, "bass": 0.5, "arp": 0.45, "drums": 0.2, "sub": 0.95,
                "arp_density": 0.55, "bass_drive": 0.45},
    "theme":   {"pad": 0.85, "bass": 0.8, "arp": 0.8, "drums": 0.65, "sub": 1.05,
                "arp_density": 0.8, "bass_drive": 0.7},
    "tension": {"pad": 0.8, "bass": 1.0, "arp": 0.95, "drums": 0.9, "sub": 1.1,
                "arp_density": 1.0, "bass_drive": 1.0},
    "drop":    {"pad": 0.9, "bass": 1.0, "arp": 1.0, "drums": 1.0, "sub": 1.15,
                "arp_density": 1.0, "bass_drive": 0.9},
    "outro":   {"pad": 0.85, "bass": 0.5, "arp": 0.45, "drums": 0.15, "sub": 0.9,
                "arp_density": 0.4, "bass_drive": 0.35},
}


def _pad_chord(midis, dur_s, sr=SR):
    """Warm pad: 3 detuned φωνές/νότα, αρμονικές 1/h^1.6, lowpass 1,1kHz,
    αργή επίθεση/απελευθέρωση, stereo spread από detune."""
    n = int(dur_s * sr)
    t = _t(n, sr)
    out = np.zeros((n, 2))
    env = np.minimum(1, t / 0.7) ** 1.5 * np.minimum(1, (dur_s - t) / 0.7) ** 1.5
    for mi, m in enumerate(midis):
        f0 = _midi_hz(m)
        for det_cents, pan in ((-7, -0.55), (0, 0.0), (7, 0.55)):
            f = f0 * 2 ** (det_cents / 1200)
            voice = np.zeros(n)
            for h in range(1, 13):
                if f * h > 5200:
                    break
                voice += np.sin(2 * np.pi * f * h * t + 0.11 * h * (mi + 1)) \
                    / (h ** 1.6)
            # αργή κίνηση φίλτρου-ανάπνευσης μέσω AM αρμονικών: tremolo 0,07Hz
            voice *= 0.88 + 0.12 * np.sin(2 * np.pi * 0.07 * t + mi)
            out += _stereo(voice, pan)
    out = _filt(out, "lowpass", 1150, sr, q=0.5)
    out *= env[:, None]
    return out / (np.max(np.abs(out)) or 1) * 0.5


def _bass_note(freq, sr=SR, dur=0.42):
    n = int(dur * sr)
    t = _t(n, sr)
    x = np.sin(2 * np.pi * freq * t) \
        + 0.32 * np.sin(2 * np.pi * freq * 2 * t) \
        + 0.10 * np.sin(2 * np.pi * freq * 3 * t)
    x *= _adsr(n, sr, 0.006, 0.16, sustain=0.25, release=0.08)
    return _filt(x, "lowpass", 620, sr)


def _kick(sr=SR, dur=0.32):
    n = int(dur * sr)
    t = _t(n, sr)
    f = 46 + 74 * np.exp(-t / 0.028)
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * _adsr(n, sr, 0.002, 0.09)
    return x


def _hat(rng, sr=SR, dur=0.06, open_=False):
    n = int((0.22 if open_ else dur) * sr)
    x = _filt(_noise(rng, n), "highpass", 7200, sr)
    x *= _adsr(n, sr, 0.001, 0.07 if open_ else 0.016)
    return x / (np.max(np.abs(x)) or 1)


def _shaker(rng, sr=SR, dur=0.09):
    n = int(dur * sr)
    x = _filt(_noise(rng, n), "bandpass", 5600, sr, q=0.8)
    t = _t(n, sr)
    x *= np.sin(np.pi * t / dur) ** 1.2
    return x / (np.max(np.abs(x)) or 1)


def _state_at(schedule, t):
    state = schedule[0][1]
    for t0, s in schedule:
        if t >= t0:
            state = s
    return state


def _layer_gain_envelope(schedule, layer, n, sr, ramp_s=2.0):
    """Ομαλή μετάβαση layer gain ανάμεσα σε states (smoothstep ramp)."""
    gain = np.full(n, BED_STATES[schedule[0][1]][layer])
    for t0, state in schedule[1:]:
        target = BED_STATES[state][layer]
        i0 = int(t0 * sr)
        i1 = min(n, i0 + int(ramp_s * sr))
        if i0 >= n:
            break
        start_val = gain[i0]
        frac = np.linspace(0, 1, i1 - i0)
        smooth = frac * frac * (3 - 2 * frac)
        gain[i0:i1] = start_val + (target - start_val) * smooth
        gain[i1:] = target
    return gain


def bed_stems(duration_s, schedule, sr=SR, seed=11, bpm=CFG.bpm):
    """Επιστρέφει dict stems {pad,bass,arp,drums} stereo float64.
    schedule=[(start_s, state), ...] ταξινομημένο, πρώτο στο 0.
    Τα stems επιστρέφονται χωριστά ώστε το mix να κάνει ducking ανά
    στρώμα (arp/drums βουτάνε περισσότερο από pad/bass)."""
    if not schedule or schedule[0][0] > 0.001:
        raise ValueError("bed schedule πρέπει να ξεκινά στο 0")
    for _, s in schedule:
        if s not in BED_STATES:
            raise ValueError(f"άγνωστο bed state: {s!r} "
                             f"(έγκυρα: {sorted(BED_STATES)})")
    rng = np.random.default_rng(seed)
    n = int(duration_s * sr)
    beat = 60.0 / bpm
    bar = 4 * beat
    stems = {k: np.zeros((n, 2)) for k in ("pad", "bass", "arp", "drums", "sub")}
    pad_cache, bass_cache, pluck_cache, sub_cache = {}, {}, {}, {}
    kick = _kick(sr)
    hat_c, hat_o, shaker = _hat(rng, sr), _hat(rng, sr, open_=True), \
        _shaker(rng, sr)

    def place(stem, mono_or_stereo, at_s, gain=1.0, pan=0.0):
        seg = mono_or_stereo if mono_or_stereo.ndim == 2 \
            else _stereo(mono_or_stereo, pan)
        i = int(at_s * sr)
        if i >= n:
            return
        e = min(n, i + len(seg))
        stems[stem][i:e] += seg[:e - i] * gain

    n_bars = int(np.ceil(duration_s / bar))
    arp_rng = np.random.default_rng(seed + 5)
    for b in range(n_bars):
        bar_t = b * bar
        root_midi, pad_midis, arp_midis = _PROGRESSION[b % 4]
        # --- pad (overlap 0,5s στο επόμενο μέτρο για συνέχεια)
        key = b % 4
        if key not in pad_cache:
            pad_cache[key] = _pad_chord(pad_midis, bar + 0.5, sr)
        place("pad", pad_cache[key], bar_t, gain=0.62)
        # --- bass pattern (8ths): root με drive ανά state
        state = BED_STATES[_state_at(schedule, bar_t)]
        root_hz = _midi_hz(root_midi)
        pattern = [(0, 0, 1.0), (2, 0, 0.55), (3, 12, 0.5), (4, 0, 0.9),
                   (6, 7, 0.5), (7, 0, 0.65)]
        for step, semis, vel in pattern:
            if step > 0 and arp_rng.random() > 0.35 + 0.65 * state["bass_drive"]:
                continue
            f = root_hz * 2 ** (semis / 12)
            ck = round(f, 1)
            if ck not in bass_cache:
                bass_cache[ck] = _bass_note(f, sr)
            place("bass", bass_cache[ck], bar_t + step * beat / 2,
                  gain=0.85 * vel)
            # sub: καθαρή ημιτονοειδής οκτάβα κάτω (REA <200Hz σώμα)·
            # μόνο root steps, μακρύ sustain ώστε το μερίδιο να μετριέται
            if semis == 0:
                sk = round(f / 2, 1)
                if sk not in sub_cache:
                    tt = _t(int(0.9 * sr), sr)
                    sub_cache[sk] = np.sin(2 * np.pi * (f / 2) * tt) * \
                        _adsr(len(tt), sr, 0.01, 0.45, sustain=0.35,
                              release=0.25)
                place("sub", sub_cache[sk], bar_t + step * beat / 2,
                      gain=2.35 * vel)
        # --- arp (8ths, chord tones, seeded μελωδική κίνηση)
        idx = int(arp_rng.integers(0, len(arp_midis)))
        for step in range(8):
            at = bar_t + step * beat / 2
            st = BED_STATES[_state_at(schedule, at)]
            if arp_rng.random() > st["arp_density"]:
                continue
            idx = int(np.clip(idx + arp_rng.choice([-2, -1, -1, 0, 1, 1, 2]),
                              0, len(arp_midis) - 1))
            f = _midi_hz(arp_midis[idx])
            ck = round(f, 1)
            if ck not in pluck_cache:
                pluck_cache[ck] = _pluck_note(f, sr)
            accent = 1.0 if step % 4 == 0 else (0.75 if step % 2 == 0 else 0.55)
            place("arp", pluck_cache[ck], at, gain=0.34 * accent,
                  pan=-0.5 if step % 2 == 0 else 0.5)
        # --- drums
        st_name = _state_at(schedule, bar_t)
        if st_name in ("theme", "calm", "outro"):
            kicks = [(0, 0.9), (3.5, 0.55)]
        elif st_name == "tension":
            kicks = [(0, 0.95), (1.75, 0.6), (2.5, 0.8)]
        elif st_name == "drop":
            kicks = [(0, 1.0), (1, 0.85), (2, 0.95), (3, 0.85), (3.5, 0.5)]
        else:
            kicks = []
        for beat_at, vel in kicks:
            place("drums", kick, bar_t + beat_at * beat, gain=0.8 * vel)
        if st_name not in ("intro",):
            for step in range(8):
                at = bar_t + step * beat / 2
                if step % 2 == 1:
                    place("drums", hat_c, at, gain=0.16, pan=0.25)
                if st_name in ("tension", "drop") and step in (2, 6):
                    place("drums", hat_o, at, gain=0.10, pan=-0.25)
            if st_name in ("tension", "drop", "theme"):
                for step in range(16):
                    place("drums", shaker, bar_t + step * beat / 4,
                          gain=0.05 if step % 2 else 0.085,
                          pan=-0.2 if step % 2 else 0.2)
    # arp echo: dotted-8th ping-pong, 4 taps με φθίνον lowpass
    delay_s = beat * 0.75
    echo = np.zeros_like(stems["arp"])
    src = stems["arp"]
    for tap in range(1, 5):
        d = int(delay_s * tap * sr)
        g = 0.34 ** tap
        filtered = _filt(src, "lowpass", 3800 - 500 * tap, sr)
        swapped = filtered[:, ::-1] if tap % 2 else filtered
        echo[d:] += swapped[:-d] * g
    stems["arp"] = stems["arp"] + echo
    # layer gain envelopes ανά state
    for layer in stems:
        stems[layer] *= _layer_gain_envelope(schedule, layer, n, sr)[:, None]
    # ήπιο fade άκρων όλου του bed (όχι click στην αρχή/τέλος)
    fade = int(0.25 * sr)
    ramp = np.linspace(0, 1, fade)[:, None]
    for layer in stems:
        stems[layer][:fade] *= ramp
        stems[layer][-fade:] *= ramp[::-1]
    return stems


def bed(duration_s, schedule, sr=SR, seed=11, bpm=CFG.bpm):
    """Άθροισμα stems (για demo/ακρόαση χωρίς φωνή)."""
    stems = bed_stems(duration_s, schedule, sr, seed, bpm)
    return sum(stems.values())


# ------------------------------------------------------------------- reverb

def _reverb_ir(sr=SR, dur=1.9, decay=0.32, seed=23):
    """Generated stereo IR: exp-decay θόρυβος, lowpass που σκοτεινιάζει,
    decorrelated κανάλια, predelay 24ms."""
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    t = _t(n, sr)
    ir = np.zeros((n, 2))
    for c in range(2):
        x = _noise(rng, n) * np.exp(-t / decay)
        x = _filt(x, "lowpass", 4600, sr)
        x = _filt(x, "highpass", 180, sr)
        ir[:, c] = x
    pre = int(0.024 * sr)
    ir = np.pad(ir, ((pre, 0), (0, 0)))[:n]
    ir /= (np.sqrt(np.sum(ir ** 2)) or 1)
    return ir * 2.2


def _convolve_reverb(x, ir):
    n = len(x) + len(ir) - 1
    size = 1 << int(np.ceil(np.log2(n)))
    out = np.zeros((len(x), 2))
    for c in range(2):
        spec = np.fft.rfft(x[:, c], size) * np.fft.rfft(ir[:, c], size)
        out[:, c] = np.fft.irfft(spec, size)[:len(x)]
    return out


# ---------------------------------------------------------------------- mix

@dataclass
class Event:
    kind: str                      # storyboard sound_cue ή γενικό kind
    at_word: str = None            # π.χ. "moving" ή "signal#2"
    at_seconds: float = None       # μόνο δηλωμένο (τίτλος κ.λπ.)
    intensity: float = 1.0
    gain_db: float = 0.0           # επιπλέον trim ανά γεγονός


def resolve_events(events, word_timings):
    """word_timings: [(word, start, end)] exact marks.
    Missing/ambiguous at_word = ValueError, ποτέ guessed timing."""
    out = []
    norm = [(w.strip('.,:;?"').lower(), a, b) for w, a, b in word_timings]
    for ev in events:
        if ev.kind not in EVENT_TO_SFX and ev.kind not in SFX_SPECS:
            raise ValueError(f"άγνωστο event kind {ev.kind!r}")
        if ev.at_word:
            word, _, occ = ev.at_word.partition("#")
            word = word.strip('.,:;?"').lower()
            hits = [w for w in norm if w[0] == word]
            if not hits:
                raise ValueError(f"at_word {ev.at_word!r}: missing από "
                                 f"timings (δεν μαντεύουμε)")
            if occ:
                idx = int(occ) - 1
                if idx >= len(hits):
                    raise ValueError(f"at_word {ev.at_word!r}: μόνο "
                                     f"{len(hits)} εμφανίσεις")
                out.append((ev, float(hits[idx][1])))
            elif len(hits) > 1:
                raise ValueError(f"at_word {ev.at_word!r}: ambiguous "
                                 f"x{len(hits)}, χρησιμοποίησε #n")
            else:
                out.append((ev, float(hits[0][1])))
        elif ev.at_seconds is not None:
            out.append((ev, float(ev.at_seconds)))
        else:
            raise ValueError(f"event {ev.kind}: ούτε at_word ούτε at_seconds")
    return sorted(out, key=lambda p: p[1])


def _voice_envelope_db(voice, sr):
    """RMS envelope φωνής σε dB, blocks 5ms, attack/release smoothing."""
    mono = np.mean(voice, axis=1)
    win = int(0.005 * sr)
    n = len(mono) // win
    rms = np.sqrt(np.mean(mono[:n * win].reshape(n, win) ** 2, axis=1))
    env_db = 20 * np.log10(np.maximum(rms, 1e-7))
    # attack 30ms / release 260ms πάνω στο dB envelope
    a_att = np.exp(-0.005 / 0.030)
    a_rel = np.exp(-0.005 / 0.260)
    out = np.zeros(n)
    cur = env_db[0] if n else -80
    for i, v in enumerate(env_db):
        a = a_att if v > cur else a_rel
        cur = a * cur + (1 - a) * v
        out[i] = cur
    return np.interp(np.arange(len(voice)), np.arange(n) * win, out)


def ducking_gain_db(voice, sr=SR, max_gr_db=5.0, lift_db=3.5,
                    threshold_db=-27.0):
    """Sidechain: κάτω από φωνή βουτάει έως max_gr_db, στις παύσεις
    σηκώνεται lift_db. threshold σχετικό με τυπική φωνή −16 LUFS."""
    env_db = _voice_envelope_db(voice, sr)
    over = env_db - threshold_db
    gr = -np.minimum(max_gr_db, np.maximum(0, over) * 0.38)
    lift = lift_db * np.clip((-34 - env_db) / 12, 0, 1)
    return gr + lift


def _lookahead_limiter(x, sr, ceiling_db):
    """Lookahead 5ms limiter: gain reduction από μελλοντική κορυφή,
    release 80ms. Επιστρέφει (y, max_gr_db)."""
    ceil = _db2lin(ceiling_db)
    peak_env = np.max(np.abs(x), axis=1)
    look = int(0.005 * sr)
    from scipy.ndimage import maximum_filter1d
    future = maximum_filter1d(peak_env, size=look, mode="nearest",
                              origin=-(look // 2))
    target_gain = np.minimum(1.0, ceil / np.maximum(future, 1e-9))
    # release smoothing: one-pole προς τα πάνω, attack άμεσο μέσω min()
    a_rel = np.exp(-1 / (0.080 * sr))
    smoothed = lfilter([1 - a_rel], [1, -a_rel], target_gain)
    # διόρθωση αρχής φίλτρου (ξεκινά από 0)
    smoothed = smoothed / np.maximum(
        1 - a_rel ** np.arange(1, len(x) + 1), 1e-9)
    gain = np.minimum(target_gain, smoothed)
    y = x * gain[:, None]
    # safety soft-clip πάνω από ceiling (σπάνια, μόνο inter-sample)
    over = np.abs(y) > ceil
    if over.any():
        y = np.where(over, np.sign(y) * (ceil + (np.abs(y) - ceil) * 0.1), y)
    max_gr = float(-20 * np.log10(np.min(gain))) if len(gain) else 0.0
    return y, max_gr


def true_peak_limit(x, sr=SR, ceiling_db=-1.6, oversample=4):
    """True-peak limiter: περιορισμός στο 4× oversampled σήμα ώστε τα
    inter-sample peaks (οξεία transients SFX) να μην ξεπερνούν το
    ceiling μετά από AAC. Το ceiling μπαίνει 0,6dB κάτω από τον στόχο
    TP γιατί το FFT downsample ξαναδημιουργεί ~0,35dB ringing peaks
    (μετρημένο σε palette: ceiling −1,6 → TP −1,26). Επιστρέφει (y, gr)."""
    y, total_gr = x, 0.0
    for _ in range(2):  # 2ο πέρασμα: το ringing του 1ου ξαναπεριορίζεται
        n = len(y)
        up = np.zeros((n * oversample, y.shape[1]))
        for c in range(y.shape[1]):
            up[:, c] = np.fft.irfft(np.fft.rfft(y[:, c]),
                                     n * oversample) * oversample
        up, gr = _lookahead_limiter(up, sr * oversample, ceiling_db)
        total_gr = max(total_gr, gr)
        out = np.zeros_like(y)
        for c in range(y.shape[1]):
            out[:, c] = np.fft.irfft(np.fft.rfft(up[:, c]), n) / oversample
        y = out
        if true_peak_db(y) <= ceiling_db + 0.35:
            break
    return y, total_gr


def mix(voice, events, word_timings, bed_schedule, sr=SR, cfg=CFG,
        bed_under_voice_db=9.3, sfx_peak_db=-11.5, seed=11):
    """Φωνή + ducked bed stems + SFX στα trigger words → master −14 LUFS.

    voice: stereo (ή mono) float64 στα sr. bed_under_voice_db: πόσο κάτω
    από τη φωνή κάθεται το bed (integrated, πριν ducking).
    sfx_peak_db: peak κάθε SFX πριν master (σχετικό με φωνή ~−16 LUFS).
    Επιστρέφει (master, report). Gates: gates(report) == [] για PASS.
    """
    if voice.ndim == 1:
        voice = np.stack([voice, voice], axis=1)
    elif voice.shape[1] == 1:
        voice = np.repeat(voice, 2, axis=1)
    dur = len(voice) / sr
    resolved = resolve_events(events, word_timings)
    # φωνή σε σταθερή αναφορά −16 LUFS ώστε bed/sfx σχέσεις να είναι
    # ανεξάρτητες από το input level· master loudnorm στο τέλος.
    voice_lufs = integrated_lufs(voice, sr)
    voice_n = voice * _db2lin(-16.0 - voice_lufs)
    # ήπιο de-ess/presence? Όχι: η φωνή δεν πειράζεται πέρα από gain.
    stems = bed_stems(dur, bed_schedule, sr, seed=seed)
    for _k in stems:  # ευθυγράμμιση μήκους με φωνή (resample ±1 sample)
        if len(stems[_k]) < len(voice_n):
            stems[_k] = np.pad(stems[_k],
                               ((0, len(voice_n) - len(stems[_k])), (0, 0)))
        stems[_k] = stems[_k][:len(voice_n)]
    bed_sum = sum(stems.values())
    bed_lufs = integrated_lufs(bed_sum, sr)
    bed_gain = _db2lin((-16.0 - bed_under_voice_db) - bed_lufs)
    # ducking ανά stem: arp/drums περισσότερο, pad/bass λιγότερο
    duck_db = ducking_gain_db(voice_n, sr)[:len(voice_n)]
    stem_duck = {"pad": 0.55, "bass": 0.45, "arp": 1.0, "drums": 0.85, "sub": 0.30}
    bed_mix = np.zeros_like(voice_n)
    for name, stem in stems.items():
        g = _db2lin(duck_db * stem_duck[name])
        bed_mix += stem * bed_gain * g[:, None]
    # sub boost εκτός bed normalization (αλλιώς το LUFS norm το ακυρώνει
    # και το <200Hz μερίδιο μένει 0,339 μετρημένα, gate 0,35)
    if "sub" in stems:
        g = _db2lin(duck_db * stem_duck["sub"])
        bed_mix += stems["sub"] * bed_gain * 0.55 * g[:, None]  # μετρημένο: 1,7 -> low200 0,653/mono, 0 -> 0,339
    # SFX στα γεγονότα + reverb send
    fx = np.zeros_like(voice_n)
    fx_send = np.zeros_like(voice_n)
    cues = []
    for i, (ev, t_word) in enumerate(resolved):
        kind = EVENT_TO_SFX.get(ev.kind, ev.kind)
        _, lead_s, rev_send = SFX_SPECS[kind]
        hit = sfx(kind, sr, ev.intensity, seed=100 + i)
        hit *= _db2lin(sfx_peak_db + ev.gain_db) / 0.8
        start = int((t_word - lead_s) * sr)
        s0, h0 = max(0, start), max(0, -start)
        e = min(len(fx), s0 + (len(hit) - h0))
        if e > s0:
            fx[s0:e] += hit[h0:h0 + (e - s0)]
            fx_send[s0:e] += hit[h0:h0 + (e - s0)] * rev_send
        cues.append({"kind": ev.kind, "sfx": kind, "at_word": ev.at_word,
                     "t_word_s": round(t_word, 3),
                     "t_start_s": round(max(0.0, t_word - lead_s), 3),
                     "lead_s": lead_s, "intensity": ev.intensity})
    ir = _reverb_ir(sr)
    fx_wet = _convolve_reverb(fx_send, ir) * 0.55
    bed_wet = _convolve_reverb(bed_mix, ir) * 0.12
    voice_wet = _convolve_reverb(voice_n, ir) * 0.06
    music = bed_mix + bed_wet + fx + fx_wet
    # mid-side widening μόνο στη μουσική/SFX· φωνή μένει κέντρο
    mid = (music[:, 0] + music[:, 1]) / 2
    side = (music[:, 0] - music[:, 1]) / 2 * 1.45
    music = np.stack([mid + side, mid - side], axis=1)
    # macro δυναμική ανά πράξη: η μουσική αναπνέει με την αφήγηση
    # (intro χαμηλά → tension/drop ψηλά), αλλιώς το bed γεμίζει τις
    # παύσεις και ισοπεδώνει το LRA κάτω και από της φωνής μόνης.
    state_db = {"intro": -8.0, "calm": -4.5, "theme": 0.0,
                "tension": 3.0, "drop": 5.0, "outro": -5.0}  # v3 integration: ευρύτερη macro δυναμική για LRA>=2,0 (REA)
    macro = np.full(len(voice_n), state_db[bed_schedule[0][1]])
    for t0, state in bed_schedule[1:]:
        i0, i1 = int(t0 * sr), min(len(voice_n), int(t0 * sr) + int(2.0 * sr))
        if i0 >= len(voice_n):
            break
        frac = np.linspace(0, 1, i1 - i0)
        smooth = frac * frac * (3 - 2 * frac)
        macro[i0:i1] = macro[i0] + (state_db[state] - macro[i0]) * smooth
        macro[i1:] = state_db[state]
    music = music * _db2lin(macro)[:, None]
    # act gain ride στη φωνή (intro ήσυχα -> drop έμφαση): η φωνή μόνη
    # LRA 1,47, χωρίς ride το mix δεν φτάνει REA LRA>=2,0 μετρημένα.
    voice_db = {"intro": -0.9, "calm": -0.45, "theme": 0.0,
                "tension": 0.4, "drop": 0.8, "outro": -0.55}  # μετρημένο: ride x2 έδωσε LRA 4,07 (υπερβολή), αυτό ~2,5
    ride = np.full(len(voice_n), voice_db[bed_schedule[0][1]])
    for t0, state in bed_schedule[1:]:
        i0, i1 = int(t0 * sr), min(len(voice_n), int(t0 * sr) + int(2.0 * sr))
        if i0 >= len(voice_n):
            break
        frac = np.linspace(0, 1, i1 - i0)
        smooth = frac * frac * (3 - 2 * frac)
        ride[i0:i1] = ride[i0] + (voice_db[state] - ride[i0]) * smooth
        ride[i1:] = voice_db[state]
    raw = (voice_n + voice_wet) * _db2lin(ride)[:, None] + music
    # master: iterative loudnorm −14 με limiter ceiling −1,3
    x, max_gr = raw, 0.0
    for _ in range(5):
        lufs = integrated_lufs(x, sr)
        x = x * _db2lin(cfg.lufs_target - lufs)
        x, gr = _lookahead_limiter(x, sr, cfg.limiter_ceiling_db)
        max_gr = max(max_gr, gr)
        if abs(integrated_lufs(x, sr) - cfg.lufs_target) < 0.08:
            break
    # QR AAC overshoot measured -0.99 dBTP: ceiling 1.1 under gate
    x, gr = true_peak_limit(x, sr, ceiling_db=cfg.true_peak_max_db - 1.1)
    max_gr = max(max_gr, gr)
    report = measure_all(x, [c["t_word_s"] for c in cues], sr)
    report.update({
        "voice_input_lufs": round(voice_lufs, 2),
        "bed_states": [s for _, s in bed_schedule],
        "bed_under_voice_db": bed_under_voice_db,
        "duck_gr_db_median": round(float(np.median(-duck_db)), 2),
        "duck_gr_db_p90": round(float(np.percentile(-duck_db, 90)), 2),
        "limiter_max_gr_db": round(max_gr, 2),
        "cues": cues,
    })
    report["gates_failures"] = gates(report, cfg)
    return x, report
