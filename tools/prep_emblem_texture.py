"""Turn a photo of the Superman shield into the texture flight_clip_v2.py puts on its emblems.

    python tools/prep_emblem_texture.py PHOTO.png tools/blender/assets/superman_emblem.png

The photo's own pixels are kept (that is the point: the emblems look like the photo). What this does
is only housekeeping: stretch the exposure inside the shield so it reads in a dark scene, quieten the
noise, and upscale 3x so a close emblem is not mush. The outline polygon is in the photo's own pixel
coordinates and is shared with flight_clip_v2.py (PHOTO_POLY there).
"""
import sys

import cv2
import numpy as np

PHOTO_POLY = [(83, 25), (217, 25), (232, 37), (243, 55), (250, 74), (150, 212), (50, 74), (57, 55), (68, 37)]


def main(src, dst):
    img = cv2.imread(src)
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(mask, [np.array(PHOTO_POLY, np.int32)], 255)
    f = img.astype(np.float32) / 255.0
    lum = f.mean(axis=2)
    lo, hi = np.percentile(lum[mask > 0], [2, 99.5])
    f = np.clip((f - lo) / max(hi - lo, 1e-3), 0, 1) ** 1.12      # a little more contrast: the engraved gaps must read small
    f8 = (f * 255).astype(np.uint8)
    hsv = cv2.cvtColor(f8, cv2.COLOR_BGR2HSV)
    hsv[..., 0] = (hsv[..., 0].astype(np.int32) + 6) % 180     # a touch bluer: the tablets are royal blue, the photo reads teal
    f8 = cv2.bilateralFilter(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), 5, 40, 5)
    big = cv2.resize(f8, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    soft = cv2.GaussianBlur(big, (0, 0), 2.2)
    big = cv2.addWeighted(big, 1.7, soft, -0.7, 0)            # unsharp: crisper edges between rim and gap
    cv2.imwrite(dst, big)
    print("wrote", dst, big.shape[1], "x", big.shape[0], "(photo was", w, "x", h, ")")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
