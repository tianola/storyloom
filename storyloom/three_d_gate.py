#!/usr/bin/env python3
"""3D-presence / density gate for Storyloom final profile.

Cuts 2.5D-only output: a frame may only pass the final profile when BOTH
(a) its scene manifest proves real 3D construction (object/material counts,
foreground+midground+background layers, internal + hidden anatomy parts,
animated micro-motion, Eevee render at final resolution), and
(b) its pixels prove photographic density (edge detail, tonal spread,
colour diversity, accent discipline, not sparse, not a black void).

Thresholds are measured from the 5 Blender anchor stills of 19/12/2026
(see measurements.json); pixel floors sit below the weakest real still and
far above the flat 2.5D bad fixture, which must FAIL.
Deps: Pillow + numpy (both already in the core render env).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

# --- thresholds (measured 19/12/2026; mirrored in config.json gates.three_d)
THRESHOLDS = {
    # manifest / construction
    "min_objects": 90,            # real anchors: 150-320 parts
    "min_materials": 18,          # real anchors: 40+ procedural PBR
    "min_layers": 3,              # foreground/midground/background all present
    "min_per_layer": 4,
    "min_internal_parts": 8,      # anatomy that opens, not a shell icon
    "min_hidden_parts": 3,        # #d9822b hidden layer present
    "min_animated": 4,            # micro-animation declared
    "min_width": 1080,
    "min_height": 1920,
    # pixels (analysis at <=480px wide, same convention as materials-lighting)
    "min_detail_pct": 2.2,        # edge-pixel share; flat fixture ~0.4%
    "min_tonal_spread": 0.28,     # p95-p5 luma
    "min_colour_bins": 140,       # occupied 4-bit/channel colour bins
    "max_dark_pct": 88.0,         # luma<0.18 share; void frames fail
    "max_sparse_pct": 62.0,       # near-flat 16x16 blocks share
    "accent_min_pct": 0.05,       # hidden layer visible but disciplined
    "accent_max_pct": 18.0,
}


@dataclass
class GateResult:
    passed: bool
    checks: list = field(default_factory=list)   # (name, ok, value, threshold)
    metrics: dict = field(default_factory=dict)

    @property
    def failures(self):
        return [c for c in self.checks if not c[1]]

    def summary(self):
        lines = [f"{'PASS' if self.passed else 'FAIL'} 3d-presence/density gate"]
        for name, ok, value, thr in self.checks:
            lines.append(f"  {'ok ' if ok else 'BAD'} {name}: {value} (threshold {thr})")
        return "\n".join(lines)


def frame_metrics(image_path):
    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    aw = min(480, w)
    small = img.resize((aw, max(1, round(h * aw / w))), Image.LANCZOS)
    a = np.asarray(small).astype(np.float64) / 255.0
    luma = a @ np.array([0.2126, 0.7152, 0.0722])
    gx = np.abs(np.diff(luma, axis=1, prepend=luma[:, :1]))
    gy = np.abs(np.diff(luma, axis=0, prepend=luma[:1, :]))
    detail_pct = float(((gx + gy) > 0.08).mean() * 100)
    dark_pct = float((luma < 0.18).mean() * 100)
    p5, p95 = np.percentile(luma, [5, 95])
    # colour diversity: occupied bins at 4 bits/channel
    q = (np.asarray(small) >> 4).astype(np.int32)
    codes = q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2]
    colour_bins = int(len(np.unique(codes)))
    # sparse: 16x16 blocks with near-zero variance (flat 2.5D fills)
    bh, bw = luma.shape[0] // 16, luma.shape[1] // 16
    blocks = luma[:bh * 16, :bw * 16].reshape(bh, 16, bw, 16)
    sparse_pct = float((blocks.std(axis=(1, 3)) < 0.012).mean() * 100)
    # accent #d9822b family: orange-dominant pixels
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    accent_pct = float(((r > 0.35) & (r > g * 1.25) & (g > b * 1.15)).mean() * 100)
    return {
        "width": w, "height": h,
        "detail_pct": round(detail_pct, 3),
        "dark_pct": round(dark_pct, 2),
        "median_luma": round(float(np.median(luma)), 4),
        "tonal_spread": round(float(p95 - p5), 4),
        "colour_bins": colour_bins,
        "sparse_pct": round(sparse_pct, 2),
        "accent_pct": round(accent_pct, 3),
    }


def evaluate(manifest, image_path, profile="final"):
    """manifest: dict from build_anchors.py; image_path: rendered still.
    profile='draft' downgrades construction checks to warnings (never
    silently: they are still reported, passed=False only in final)."""
    t = THRESHOLDS
    m = frame_metrics(image_path)
    layers = manifest.get("layers", {})
    checks = []

    def add(name, ok, value, thr):
        checks.append((name, bool(ok), value, thr))

    add("objects>=min", manifest.get("object_count", 0) >= t["min_objects"],
        manifest.get("object_count", 0), t["min_objects"])
    add("materials>=min", manifest.get("material_count", 0) >= t["min_materials"],
        manifest.get("material_count", 0), t["min_materials"])
    present = [k for k in ("foreground", "midground", "background")
               if layers.get(k, 0) >= t["min_per_layer"]]
    add("depth_layers>=3", len(present) >= t["min_layers"], present, t["min_layers"])
    add("internal_parts>=min", manifest.get("internal_parts", 0) >= t["min_internal_parts"],
        manifest.get("internal_parts", 0), t["min_internal_parts"])
    add("hidden_parts>=min", manifest.get("hidden_parts", 0) >= t["min_hidden_parts"],
        manifest.get("hidden_parts", 0), t["min_hidden_parts"])
    add("animated>=min", manifest.get("animated_count", 0) >= t["min_animated"],
        manifest.get("animated_count", 0), t["min_animated"])
    add("engine_is_eevee", "EEVEE" in str(manifest.get("engine", "")),
        manifest.get("engine"), "BLENDER_EEVEE_NEXT")
    add("resolution_final", m["width"] >= t["min_width"] and m["height"] >= t["min_height"],
        f"{m['width']}x{m['height']}", f"{t['min_width']}x{t['min_height']}")
    add("detail_pct>=min", m["detail_pct"] >= t["min_detail_pct"],
        m["detail_pct"], t["min_detail_pct"])
    add("tonal_spread>=min", m["tonal_spread"] >= t["min_tonal_spread"],
        m["tonal_spread"], t["min_tonal_spread"])
    add("colour_bins>=min", m["colour_bins"] >= t["min_colour_bins"],
        m["colour_bins"], t["min_colour_bins"])
    add("dark_pct<=max", m["dark_pct"] <= t["max_dark_pct"],
        m["dark_pct"], t["max_dark_pct"])
    add("sparse_pct<=max", m["sparse_pct"] <= t["max_sparse_pct"],
        m["sparse_pct"], t["max_sparse_pct"])
    add("accent_in_band", t["accent_min_pct"] <= m["accent_pct"] <= t["accent_max_pct"],
        m["accent_pct"], f"{t['accent_min_pct']}-{t['accent_max_pct']}")
    passed = all(c[1] for c in checks) if profile == "final" else True
    return GateResult(passed=passed, checks=checks, metrics=m)


def evaluate_files(manifest_path, image_path, profile="final"):
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    return evaluate(manifest, image_path, profile)


if __name__ == "__main__":
    import sys
    res = evaluate_files(sys.argv[1], sys.argv[2],
                         sys.argv[3] if len(sys.argv) > 3 else "final")
    print(res.summary())
    print(json.dumps(res.metrics, indent=1))
    raise SystemExit(0 if res.passed else 1)


def verdict(manifest, image_path, profile="final"):
    """JSON-serialisable gate verdict for QC registry / publish packs."""
    res = evaluate(manifest, image_path, profile)
    return {"verdict": "PASS" if res.passed else "FAIL",
            "profile": profile,
            "checks": [{"name": n, "ok": ok, "value": v, "threshold": t}
                       for n, ok, v, t in res.checks],
            "metrics": res.metrics}
