"""Align generated key drawings (work/hf-keys/*.webp) onto the user's original drawing and cut out their background,
so they live in the same pixel space as workflow/characters/scruff/reference.png (720x960) and can be in-betweened.

    python tools/key_align.py --out work/hf-keys/aligned walk1 walk2 step_back lunge

Writes <out>/<name>.png (RGBA, reference coordinates) and <out>/diff_<name>.png (where the key differs from the original).
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CROP = (100, 150, 640, 900)      # x0, y0, x1, y1 of the input that was sent (reference coordinates)


def load_key(path):
    return np.array(Image.open(path).convert("RGB"))[..., ::-1].copy()      # BGR


def cutout(bgr):
    """Foreground = everything not connected to the border through near-white pixels."""
    lum = bgr.astype(np.float32).mean(2) / 255.0
    bg = (lum > 0.90).astype(np.uint8)
    n, lab = cv2.connectedComponents(bg, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist()) - {0}
    isbg = np.isin(lab, list(border))
    fg = (~isbg).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    a = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 0.8)
    return np.dstack([bgr, (a * 255).astype(np.uint8)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--src", default=str(ROOT / "work/hf-keys"))
    ap.add_argument("--out", default=str(ROOT / "work/hf-keys/aligned"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ref = cv2.imread(str(ROOT / "workflow/characters/scruff/reference.png"), cv2.IMREAD_UNCHANGED)
    al = ref[..., 3:4] / 255.0
    ref_white = (ref[..., :3] * al + 255 * (1 - al)).astype(np.uint8)
    x0, y0, x1, y1 = CROP
    inp = ref_white[y0:y1, x0:x1]
    g_inp = cv2.cvtColor(inp, cv2.COLOR_BGR2GRAY).astype(np.float32)
    mask = np.zeros(g_inp.shape, np.uint8)
    mask[:330, :] = 255                              # head and torso: the parts that should not have changed
    for name in a.names:
        key = load_key(Path(a.src) / f"{name}.webp")
        key = cv2.resize(key, (inp.shape[1], inp.shape[0]), interpolation=cv2.INTER_AREA)
        g_key = cv2.cvtColor(key, cv2.COLOR_BGR2GRAY).astype(np.float32)
        warp = np.eye(2, 3, dtype=np.float32)
        try:
            _, warp = cv2.findTransformECC(g_inp, g_key, warp, cv2.MOTION_AFFINE,
                                           (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), mask, 5)
        except cv2.error as e:
            print(name, "ECC failed:", e)
        key_al = cv2.warpAffine(key, warp, (inp.shape[1], inp.shape[0]), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
        rgba = cutout(key_al)
        full = np.zeros((ref.shape[0], ref.shape[1], 4), np.uint8)
        full[y0:y1, x0:x1] = rgba
        cv2.imwrite(str(out / f"{name}.png"), full)
        d = np.abs(key_al.astype(int) - inp.astype(int)).max(2)
        heat = cv2.applyColorMap(np.clip(d * 2, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
        cv2.imwrite(str(out / f"diff_{name}.png"), np.hstack([inp, key_al, heat]))
        print(name, "shift", np.round(warp[:, 2], 2), "scale", np.round([warp[0, 0], warp[1, 1]], 3),
              "upper-body mean diff", round(float(d[:330].mean()), 2))


main()
