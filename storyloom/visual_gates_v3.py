# -*- coding: utf-8 -*-
"""Storyloom v3 visual gates (integration of visuals-captions expert):
no-flat-2D-hero (manifest vocabulary + pixel ring-score) and bottom
caption legibility/safe-zone. Hard gates in final profile."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from workflow.blender_signal import signal_spec as spec  # noqa: E402

THRESHOLDS = {
    "min_depth_spread": 0.8,
    "min_shells": 3,
    "min_shell_planes": 3,
    "min_ray_paths": 4,
    "min_field_ribbons": 2,
    "min_csi_bars": 200,
    "min_signal_objects": 12,
    # pixel layer (analysis width 320, hero region = upper 68% of frame,
    # captions excluded so text edges never pollute the score)
    "max_ring_score": 0.16,
    "analysis_width": 320,
    "hero_region_frac": 0.68,
}

@dataclass
class GateResult:
    passed: bool
    checks: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    @property
    def failures(self):
        return [c for c in self.checks if not c[1]]
    def summary(self):
        lines = [f"{'PASS' if self.passed else 'FAIL'} no-flat-2d-hero gate"]
        for name, ok, value, thr in self.checks:
            lines.append(f"  {'ok ' if ok else 'BAD'} {name}: {value} "
                         f"(threshold {thr})")
        return "\n".join(lines)

def ring_score(image_path) -> dict:
    """Share of strong edge pixels lying on the top-3 radii around the
    best single centre. Flat concentric rings score high; 3D structure
    (ellipses in depth, tubes, bars, furniture) scores low."""
    img = Image.open(image_path).convert("RGB")
    aw = THRESHOLDS["analysis_width"]
    small = img.resize((aw, max(1, round(img.size[1] * aw / img.size[0]))),
                       Image.LANCZOS)
    a = np.asarray(small).astype(np.float64) / 255.0
    hero_h = int(small.size[1] * THRESHOLDS["hero_region_frac"])
    a = a[:hero_h]
    luma = a @ np.array([0.2126, 0.7152, 0.0722])
    gx = np.abs(np.diff(luma, axis=1, prepend=luma[:, :1]))
    gy = np.abs(np.diff(luma, axis=0, prepend=luma[:1, :]))
    edge = (gx + gy) > 0.14
    ys, xs = np.nonzero(edge)
    if len(xs) < 200:
        return {"ring_score": 0.0, "edge_px": int(len(xs)),
                "best_centre": None, "top_radii": []}
    # candidate centres: centroid of edges + grid over hero region
    cands = [(xs.mean(), ys.mean())]
    for fx in (0.3, 0.5, 0.7):
        for fy in (0.25, 0.45, 0.65):
            cands.append((fx * aw, fy * hero_h))
    best = (0.0, None, [])
    for cx, cy in cands:
        r = np.hypot(xs - cx, ys - cy)
        bins = np.bincount(np.round(r).astype(int),
                           minlength=int(r.max()) + 2)
        # smooth +-1px: a drawn ring has thickness/antialiasing
        smooth = bins + np.roll(bins, 1) + np.roll(bins, -1)
        order = np.argsort(smooth)[::-1]
        top = []
        for idx in order:            # peaks must be >=8px apart: 3 rings,
            if all(abs(int(idx) - t) >= 8 for t in top):  # not 1 thick ring
                top.append(int(idx))
            if len(top) == 3:
                break
        score = float(smooth[top].sum() / max(len(xs), 1))
        # smooth triple-counts a 1px ring; normalise by mean overlap 2.2
        score = min(1.0, score / 2.2)
        if score > best[0]:
            best = (score, (round(float(cx), 1), round(float(cy), 1)),
                    sorted(int(t) for t in top))
    return {"ring_score": round(best[0], 4), "edge_px": int(len(xs)),
            "best_centre": best[1], "top_radii": best[2]}

def evaluate(manifest: dict | None, image_path, profile="final") -> GateResult:
    t = THRESHOLDS
    checks = []
    def add(name, ok, value, thr):
        checks.append((name, bool(ok), value, thr))

    sig = (manifest or {}).get("signal") or {}
    hero = sig.get("hero_kind")
    add("hero_kind_declared", hero is not None, hero, "signal.hero_kind")
    add("hero_not_flat", hero not in spec.FLAT_HERO_KINDS, hero,
        f"not in {sorted(spec.FLAT_HERO_KINDS)}")
    add("hero_is_3d_signal", hero in spec.SIGNAL_HERO_KINDS, hero,
        f"in {sorted(spec.SIGNAL_HERO_KINDS)}")
    add("depth_spread>=min", sig.get("depth_spread", 0) >= t["min_depth_spread"],
        sig.get("depth_spread"), t["min_depth_spread"])
    add("signal_objects>=min",
        sig.get("signal_objects", 0) >= t["min_signal_objects"],
        sig.get("signal_objects"), t["min_signal_objects"])
    if hero in ("wavefront_shells", "body_perturbation"):
        add("shells>=min", sig.get("shell_count", 0) >= t["min_shells"],
            sig.get("shell_count"), t["min_shells"])
        add("shell_planes>=3 (no single camera ring)",
            sig.get("shell_planes", 0) >= t["min_shell_planes"],
            sig.get("shell_planes"), t["min_shell_planes"])
    if hero == "multipath_rays":
        add("ray_paths>=min", sig.get("ray_paths", 0) >= t["min_ray_paths"],
            sig.get("ray_paths"), t["min_ray_paths"])
    if hero == "eb_field_ribbons":
        add("field_ribbons>=2 (E and B)",
            sig.get("field_ribbons", 0) >= t["min_field_ribbons"],
            sig.get("field_ribbons"), t["min_field_ribbons"])
    if hero == "csi_field":
        add("csi_bars>=min", sig.get("csi_bars", 0) >= t["min_csi_bars"],
            sig.get("csi_bars"), t["min_csi_bars"])

    metrics = ring_score(image_path)
    add("ring_score<=max (pixels)", metrics["ring_score"] <= t["max_ring_score"],
        metrics["ring_score"], t["max_ring_score"])

    passed = all(c[1] for c in checks) if profile == "final" else True
    return GateResult(passed=passed, checks=checks, metrics=metrics)

def evaluate_files(manifest_path, image_path, profile="final"):
    manifest = (json.loads(Path(manifest_path).read_text(encoding="utf-8"))
                if manifest_path else None)
    return evaluate(manifest, image_path, profile)

if __name__ == "__main__":
    res = evaluate_files(sys.argv[1] if len(sys.argv) > 2 else None,
                         sys.argv[-1],
                         "final")
    print(res.summary())
    print(json.dumps(res.metrics, indent=1))
    raise SystemExit(0 if res.passed else 1)


# ---------------- caption gate ----------------


import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from storyloom import captions_v3 as cap  # noqa: E402

THRESHOLDS = {
    "centre_y_min": 0.68, "centre_y_max": 0.82,
    "safe_x0": 0.04, "safe_x1": 0.85, "safe_y1": 0.835,
    "min_font_px_320": 17.0,
    "min_cap_height_320": 9.0,
    "min_contrast": 4.5,
    "accent_px_min_frac": 0.01,     # highlight pill visible in plate
    "accent_px_max_frac": 0.65,
}

@dataclass
class CaptionGateResult:
    passed: bool
    checks: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    @property
    def failures(self):
        return [c for c in self.checks if not c[1]]
    def summary(self):
        lines = [f"{'PASS' if self.passed else 'FAIL'} caption gate"]
        for name, ok, value, thr in self.checks:
            lines.append(f"  {'ok ' if ok else 'BAD'} {name}: {value} "
                         f"(threshold {thr})")
        return "\n".join(lines)

def _rel_luminance(rgb) -> float:
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b) -> float:
    la, lb = _rel_luminance(a), _rel_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def ocr_readback(img: Image.Image, plate) -> dict:
    """Independent OCR of the caption crop at 320px-wide scale."""
    exe = shutil.which("tesseract")
    if not exe:
        return {"engine": "unavailable", "text": None}
    scale = 320 / img.size[0]
    small = img.resize((320, round(img.size[1] * scale)), Image.LANCZOS)
    box = tuple(int(v * scale) for v in plate)
    crop = small.crop(box)
    crop = crop.resize((crop.size[0] * 3, crop.size[1] * 3), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as fh:
        crop.save(fh.name)
        out = subprocess.run([exe, fh.name, "stdout", "--psm", "6"],
                             capture_output=True, text=True, timeout=60)
    return {"engine": "tesseract", "text": out.stdout.strip()}

def evaluate_caption(img: Image.Image, layout: cap.CaptionLayout,
             profile="final", require_ocr=False) -> CaptionGateResult:
    t = THRESHOLDS
    W, H = img.size
    x0, y0, x1, y1 = layout.plate
    checks = []
    def add(name, ok, value, thr):
        checks.append((name, bool(ok), value, thr))

    centre_y = (y0 + y1) / 2 / H
    add("caption_at_bottom", t["centre_y_min"] <= centre_y <= t["centre_y_max"],
        round(centre_y, 4), f"{t['centre_y_min']}..{t['centre_y_max']} H")
    add("safe_zone_x", x0 >= t["safe_x0"] * W and x1 <= t["safe_x1"] * W,
        (round(x0 / W, 3), round(x1 / W, 3)),
        f"{t['safe_x0']}..{t['safe_x1']} W")
    add("safe_zone_y_above_platform_ui", y1 <= t["safe_y1"] * H,
        round(y1 / H, 4), f"<= {t['safe_y1']} H")
    font_320 = layout.font_px * 320 / W
    add("font_px@320>=min", font_320 >= t["min_font_px_320"],
        round(font_320, 1), t["min_font_px_320"])
    cap_h_320 = layout.font_px * 0.716 * 320 / W   # Inter cap-height ratio
    add("cap_height@320>=min", cap_h_320 >= t["min_cap_height_320"],
        round(cap_h_320, 1), t["min_cap_height_320"])
    add("font_is_inter", layout.font_is_inter, layout.font_is_inter, True)
    add("lines<=2", layout.lines <= 2, layout.lines, 2)

    # measured pixels inside plate
    plate_img = np.asarray(img.crop(layout.plate).convert("RGB")).astype(int)
    r, g, b = plate_img[..., 0], plate_img[..., 1], plate_img[..., 2]
    accent_mask = (r > 150) & (g > 80) & (g < 190) & (b < 110) & (r > g + 40)
    accent_frac = float(accent_mask.mean())
    add("highlight_pill_present",
        t["accent_px_min_frac"] <= accent_frac <= t["accent_px_max_frac"],
        round(accent_frac, 4),
        f"{t['accent_px_min_frac']}..{t['accent_px_max_frac']}")
    dark = plate_img[(r < 60) & (g < 60) & (b < 60)]
    plate_rgb = tuple(np.median(dark, axis=0)) if len(dark) else (8, 8, 10)
    c_text = contrast(cap.TEXT, plate_rgb)
    c_accent = contrast(cap.INK_ON_ACCENT, cap.ACCENT)
    add("contrast_text_on_plate>=4.5", c_text >= t["min_contrast"],
        round(c_text, 2), t["min_contrast"])
    add("contrast_ink_on_accent>=4.5", c_accent >= t["min_contrast"],
        round(c_accent, 2), t["min_contrast"])

    ocr = ocr_readback(img, layout.plate)
    if ocr["engine"] == "tesseract":
        want = "".join(ch for ch in layout.phrase_text.lower() if ch.isalnum())
        got = "".join(ch for ch in (ocr["text"] or "").lower() if ch.isalnum())
        add("ocr_readback@320", want in got or got in want and bool(got),
            ocr["text"], layout.phrase_text)
    else:
        add("ocr_readback@320", not require_ocr,
            "tesseract unavailable (declared, not faked)",
            "required" if require_ocr else "optional")

    metrics = {"centre_y_frac": round(centre_y, 4),
               "font_px_320": round(font_320, 1),
               "cap_height_320": round(cap_h_320, 1),
               "contrast_text": round(c_text, 2),
               "contrast_accent": round(c_accent, 2),
               "accent_frac": round(accent_frac, 4), "ocr": ocr}
    passed = all(c[1] for c in checks) if profile == "final" else True
    return CaptionGateResult(passed=passed, checks=checks, metrics=metrics)

if __name__ == "__main__":
    print(json.dumps(THRESHOLDS, indent=1))
