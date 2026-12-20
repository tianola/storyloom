"""Storyloom v6 cloud render worker (Linux, free cloud only).

Renders PNG frames shot by shot with Blender 4.5.15 Eevee, or runs
the fixed GPU benchmark probe. Same scene/profile on every GPU so
benchmark numbers are comparable: 1080x1920, samples 16, same 6
benchmark frames (router, CSI macro, walk, skeleton/wall, document,
payoff). Writes timings.json / benchmark.json with GPU name,
seconds/frame, frame hashes and luminance stats. Fails loudly on
software rendering (llvmpipe) or missing libEGL.

Usage:
  python render_shots.py --bundle DIR --out DIR --mode benchmark
  python render_shots.py --bundle DIR --out DIR --mode probe
  python render_shots.py --bundle DIR --out DIR --mode shots \
      --shots V6-01,V6-02 [--gpu-index 0]
  python render_shots.py --bundle DIR --out DIR --mode shots --shots all
"""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

BLENDER_VER = "4.5.15"
BLENDER_URLS = [
    # mirrors first: download.blender.org 403s datacenter IPs
    f"https://mirrors.ocf.berkeley.edu/blender/release/Blender4.5/blender-{BLENDER_VER}-linux-x64.tar.xz",
    f"https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.5/blender-{BLENDER_VER}-linux-x64.tar.xz",
    f"https://mirror.clarkson.edu/blender/release/Blender4.5/blender-{BLENDER_VER}-linux-x64.tar.xz",
    f"https://download.blender.org/release/Blender4.5/blender-{BLENDER_VER}-linux-x64.tar.xz",
]
BENCH_FRAMES = [31, 400, 493, 1051, 1597, 1984]  # t=1.0,13.3,16.4,35.0,53.2,66.1
PROBE_FRAMES = list(range(1, 31))


def sh(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, text=True, capture_output=True, **kw)


def gpu_info():
    r = sh(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
            "--format=csv,noheader"])
    return r.stdout.strip() if r.returncode == 0 else "no nvidia-smi"


def ensure_blender(work: Path) -> Path:
    exe = work / f"blender-{BLENDER_VER}-linux-x64" / "blender"
    if exe.exists():
        return exe
    tar = work / "blender.tar.xz"
    for url in BLENDER_URLS:
        print("downloading", url, flush=True)
        r = sh(["curl", "-fL", "--retry", "2", "-o", str(tar), url])
        if r.returncode == 0 and tar.exists() and tar.stat().st_size > 50_000_000:
            break
        print("mirror failed", url, r.stderr[-300:], flush=True)
    else:
        raise SystemExit("BLENDER_DOWNLOAD_FAILED all mirrors")
    r = sh(["tar", "-xJf", str(tar), "-C", str(work)])
    if r.returncode != 0:
        raise SystemExit(f"BLENDER_EXTRACT_FAILED {r.stderr[-500:]}")
    return exe


def check_egl():
    # libEGL is required by Eevee headless; ffmpeg presence proves nothing
    r = sh(["ldconfig", "-p"])
    has = "libEGL.so" in r.stdout
    print("libEGL present:", has, flush=True)
    if not has:
        r = sh(["apt-get", "update", "-qq"])
        sh(["apt-get", "install", "-y", "-qq", "libegl1", "libgl1"])
        r = sh(["ldconfig", "-p"])
        if "libEGL.so" not in r.stdout:
            raise SystemExit("LIBEGL_MISSING cannot render Eevee headless")


def render_range(blender, bundle, out, a, b, gpu_index):
    env = dict(os.environ)
    env["CUDA_VISIBLE_DEVICES"] = str(gpu_index)
    env.setdefault("EGL_PLATFORM", "surfaceless")
    t0 = time.time()
    r = subprocess.run(
        [str(blender), "-b", "--factory-startup", "-noaudio", "--python",
         str(bundle / "work/shorts-v6/blender_scene_v6.py"), "--",
         "--out", str(out), "--human-dir",
         str(bundle / "work/wifi-sensing-v6/human3d"),
         "--range", f"{a}:{b}", "--width", "1080", "--height", "1920",
         "--samples", "16"],
        text=True, capture_output=True, env=env)
    dt = time.time() - t0
    log = (r.stdout or "") + (r.stderr or "")
    if "llvmpipe" in log.lower():
        raise SystemExit("SOFTWARE_RENDERER llvmpipe detected; refusing")
    if r.returncode != 0:
        print(log[-4000:], flush=True)
        raise SystemExit(f"BLENDER_RENDER_FAILED rc={r.returncode} {a}:{b}")
    return dt, log


def frame_stats(path: Path):
    data = path.read_bytes()
    return {"file": path.name, "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()[:16]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["benchmark", "probe", "shots"],
                    default="probe")
    ap.add_argument("--shots", default="all")
    ap.add_argument("--gpu-index", type=int, default=0)
    ap.add_argument("--work", default="/tmp/storyloom-v6")
    args = ap.parse_args()
    bundle, out, work = Path(args.bundle), Path(args.out), Path(args.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(bundle / "work/shorts-v6"))
    import v6_core as core

    info = {"gpu": gpu_info(), "mode": args.mode,
            "profile": "1080x1920 samples16 eevee blender4.5.15",
            "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    print(json.dumps(info), flush=True)
    check_egl()
    blender = ensure_blender(work)
    print(sh([str(blender), "--version"]).stdout.splitlines()[:1], flush=True)

    jobs = []  # (label, frame_a, frame_b)
    if args.mode == "benchmark":
        jobs = [(f"bench_f{f}", f, f) for f in BENCH_FRAMES]
    elif args.mode == "probe":
        jobs = [("probe", PROBE_FRAMES[0], PROBE_FRAMES[-1])]
    else:
        wanted = [s[0] for s in core.SHOTS] if args.shots == "all" \
            else args.shots.split(",")
        for sh_ in core.SHOTS:
            if sh_[0] in wanted:
                a, b = core.frame_range(sh_)
                jobs.append((sh_[0], a, b))

    timings = []
    for label, a, b in jobs:
        dt, _log = render_range(blender, bundle, out, a, b, args.gpu_index)
        files = [out / f"f_{i:05d}.png" for i in range(a, b + 1)]
        missing = [f.name for f in files if not f.exists()]
        if missing:
            raise SystemExit(f"FRAME_COUNT_SHORT {label} missing {missing[:5]}")
        n = b - a + 1
        row = {"label": label, "frames": [a, b], "count": n,
               "seconds": round(dt, 2),
               "sec_per_frame": round(dt / n, 3)}
        if args.mode == "benchmark":
            row["frame"] = frame_stats(files[0])
        timings.append(row)
        print(json.dumps(row), flush=True)

    total_frames = sum(r["count"] for r in timings)
    total_s = sum(r["seconds"] for r in timings)
    # steady-state: drop the first job (scene build + shader compile)
    steady = timings[1:] or timings
    result = {**info, "jobs": timings, "total_frames": total_frames,
              "total_seconds": round(total_s, 2),
              "sec_per_frame_all": round(total_s / total_frames, 3),
              "sec_per_frame_steady": round(
                  sum(r["seconds"] for r in steady) /
                  sum(r["count"] for r in steady), 3),
              "estimated_full_2191_frames_min": round(
                  2191 * sum(r["seconds"] for r in steady) /
                  sum(r["count"] for r in steady) / 60, 1)}
    name = "benchmark.json" if args.mode == "benchmark" else "timings.json"
    (out / name).write_text(json.dumps(result, indent=1), encoding="utf-8")
    print("RESULT_JSON " + json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
