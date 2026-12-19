"""Τοπικός μετρητής master (ffmpeg + numpy) — γεμίζει όσα metrics μετριούνται
από το τελικό αρχείο χωρίς declared audit: διάρκεια, loudness/TP (loudnorm
measure), σιωπές, frame-diff ακινησία (still share / max ίδιο-καρέ), scene
cuts (histogram diff), dark/detail %, audio onsets (spectral flux), ζώνη
captions (φωτεινό κείμενο σε οριζόντιες ζώνες, δειγματοληψία frames).

ΔΕΝ μετράει: declared events/camera moves/SFX cues/hook δομή/3D manifest/
ASR/word-sync — αυτά έρχονται από storyboard audit + asr_gate + word marks
(δες README «πού μπαίνει κάθε gate»). Ό,τι δεν μετρήθηκε μένει απόν από το
manifest και ο engine το κόβει ως MISSING_MEASUREMENT, ποτέ PASS.
"""
from __future__ import annotations

import json
import re
import subprocess

import numpy as np

FPS_SAMPLE = 5            # frames/s για motion ανάλυση
W, H = 180, 320           # ανάλυση δειγματοληψίας (9:16· long: 320x180)
STILL_EPS = 0.004         # mean |Δluma| κάτω από αυτό = ίδιο καρέ
CUT_HIST = 0.45           # histogram L1 distance πάνω από αυτό = cut


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path: str) -> dict:
    out = _run(["ffprobe", "-v", "error", "-show_entries",
                "stream=codec_type,width,height", "-show_entries",
                "format=duration", "-of", "json", path])
    data = json.loads(out.stdout)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    return {"duration_s": float(data["format"]["duration"]),
            "width": video["width"], "height": video["height"]}


def loudness(path: str) -> dict:
    """ffmpeg loudnorm measure pass: integrated LUFS + true peak."""
    out = _run(["ffmpeg", "-i", path, "-vn", "-af",
                "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", out.stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm measure απέτυχε")
    d = json.loads(m.group(0))
    return {"lufs": float(d["input_i"]), "true_peak_dbtp": float(d["input_tp"])}


def silences(path: str, noise_db: float = -45.0, min_s: float = 0.7) -> int:
    out = _run(["ffmpeg", "-i", path, "-vn", "-af",
                f"silencedetect=noise={noise_db}dB:d={min_s}", "-f", "null", "-"])
    return out.stderr.count("silence_start")


def _frames(path: str, w: int, h: int) -> np.ndarray:
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf",
         f"fps={FPS_SAMPLE},scale={w}:{h}", "-f", "rawvideo",
         "-pix_fmt", "gray", "-"], capture_output=True)
    buf = np.frombuffer(proc.stdout, dtype=np.uint8)
    n = buf.size // (w * h)
    return buf[:n * w * h].reshape(n, h, w).astype(np.float32) / 255.0


def motion_metrics(path: str, duration_s: float, portrait: bool) -> dict:
    w, h = (W, H) if portrait else (H, W)
    frames = _frames(path, w, h)
    if len(frames) < 2:
        raise RuntimeError("πολύ λίγα frames για motion μέτρηση")
    diffs = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
    still = diffs < STILL_EPS
    # μεγαλύτερο συνεχόμενο still run (s)
    max_run = run = 0
    for s in still:
        run = run + 1 if s else 0
        max_run = max(max_run, run)
    # cuts: histogram distance ανάμεσα σε διαδοχικά sampled frames
    cuts = 0
    prev = np.histogram(frames[0], bins=32, range=(0, 1))[0] / frames[0].size
    for f in frames[1:]:
        hist = np.histogram(f, bins=32, range=(0, 1))[0] / f.size
        if np.abs(hist - prev).sum() / 2 > CUT_HIST:
            cuts += 1
        prev = hist
    # dark/detail ανά frame (ορισμοί συμβατοί με REA/3D gate)
    dark = (frames < 0.18).mean(axis=(1, 2)) * 100
    gx = np.abs(np.diff(frames, axis=2, prepend=frames[:, :, :1]))
    gy = np.abs(np.diff(frames, axis=1, prepend=frames[:, :1, :]))
    detail = ((gx + gy) > 0.08).mean(axis=(1, 2)) * 100
    return {
        "sampled_frames": int(len(frames)),
        "still_share_pct": round(float(still.mean() * 100), 2),
        "max_same_frame_s": round(max_run / FPS_SAMPLE, 2),
        "median_frame_diff": round(float(np.median(diffs)), 5),
        "mean_frame_diff": round(float(diffs.mean()), 5),
        "cuts_detected": int(cuts),
        "cuts_per_min": round(cuts / (duration_s / 60), 2),
        "dark_pixel_median_pct": round(float(np.median(dark)), 2),
        "detail_median_pct": round(float(np.median(detail)), 2),
        "sparse_sample_pct": round(float((detail < 2).mean() * 100), 2),
    }


def caption_band(path: str, duration_s: float) -> dict:
    """Εκτίμηση ζώνης burned captions: σε sampled RGB frames ψάχνουμε
    σχεδόν-λευκά pixels κειμένου ανά οριζόντια ζώνη 5% ύψους· η ζώνη με
    τη μεγαλύτερη διάμεση πυκνότητα = caption band. Δηλωμένη εκτίμηση,
    επαληθεύεται οπτικά σε contact sheet (README)."""
    w, h = 270, 480
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf",
         f"fps=1,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True)
    buf = np.frombuffer(proc.stdout, dtype=np.uint8)
    n = buf.size // (w * h * 3)
    frames = buf[:n * w * h * 3].reshape(n, h, w, 3).astype(np.int16)
    bright = (frames.min(axis=3) > 200)          # near-white text
    bands = bright.reshape(n, 20, h // 20, w).mean(axis=(2, 3))  # n x 20
    median_band = np.median(bands, axis=0)
    top = int(np.argmax(median_band))
    # grade από τα ίδια frames: saturation (mean-of-frame, διάμεσος frames),
    # clipping luma<0,02 / >0,98 — ορισμοί δηλωμένοι, ίδιοι με wifi-v2 proof
    f = frames.astype(np.float32) / 255.0
    mx, mn = f.max(axis=3), f.min(axis=3)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    luma = f @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    return {"caption_band_top_pct": top * 5,
            "caption_band_bottom_pct": top * 5 + 5,
            "caption_band_density_pct": round(float(median_band[top] * 100), 2),
            "band_density_pct": [round(float(x * 100), 2) for x in median_band],
            "saturation_median": round(float(np.median(sat.mean(axis=(1, 2)))), 3),
            "black_clip_pct": round(float(np.median((luma < 0.02).mean(axis=(1, 2)) * 100)), 2),
            "white_clip_pct": round(float(np.median((luma > 0.98).mean(axis=(1, 2)) * 100)), 2)}


def audio_onsets(path: str, duration_s: float) -> dict:
    """Spectral-flux onsets στο τελικό mix (φωνή+SFX+μουσική μαζί).
    REA αναφορά ~101/min· ΔΕΝ είναι SFX-only μέτρηση (δες gates)."""
    sr = 16000
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar",
         str(sr), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(proc.stdout, dtype=np.float32)
    hop, win = 256, 1024
    if len(x) < win * 2:
        raise RuntimeError("πολύ λίγος ήχος για onsets")
    window = np.hanning(win).astype(np.float32)
    specs = []
    for start in range(0, len(x) - win, hop):
        specs.append(np.abs(np.fft.rfft(x[start:start + win] * window)))
    specs = np.array(specs)
    flux = np.maximum(np.diff(specs, axis=0), 0).sum(axis=1)
    thresh = np.median(flux) + 1.5 * np.std(flux)
    peaks = int(((flux[1:-1] > thresh) & (flux[1:-1] >= flux[:-2]) &
                 (flux[1:-1] >= flux[2:])).sum())
    return {"mix_onsets": peaks,
            "mix_onsets_per_min": round(peaks / (duration_s / 60), 1)}


def measure(path: str) -> dict:
    info = probe(path)
    dur = info["duration_s"]
    portrait = info["height"] > info["width"]
    result = {"file": path, **info,
              "loudness": loudness(path),
              "silences_over_0_7s": silences(path),
              "motion": motion_metrics(path, dur, portrait),
              "audio": audio_onsets(path, dur)}
    if portrait:
        result["captions"] = caption_band(path, dur)
    return result


if __name__ == "__main__":
    import sys
    print(json.dumps(measure(sys.argv[1]), ensure_ascii=False, indent=2))
