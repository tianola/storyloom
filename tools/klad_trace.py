"""Trace the user's crayon drawing into a klad bundle (strokes + fills) so it can be keyed, posed and in-betweened
with the klad CLI like a studio drawing.

  ink   = every dark crayon mark becomes chalk strokes along its skeleton, with the width of the original mark
  flats = grey (and pale plate) areas as polygon fills under the ink
  red   = the two red lines on the plate

    python tools/klad_trace.py --src workflow/characters/scruff/reference.png --out work/klad/scruff.jsonl

The jsonl is applied with `klad apply scruff.klad --file scruff.jsonl`. Marks get a "part" (head, tufts, torso, ...)
from the character model's regions, so in-betweens pair part by part.
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def zhang_suen(img):
    """Thin a boolean image to a 1 px skeleton (Zhang-Suen, vectorised)."""
    a = img.astype(np.uint8)
    while True:
        changed = False
        for step in (0, 1):
            P = np.pad(a, 1)
            p2, p3, p4, p5 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:]
            p6, p7, p8, p9 = P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]
            nb = p2.astype(int) + p3 + p4 + p5 + p6 + p7 + p8 + p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            tr = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(int) for i in range(8))
            if step == 0:
                c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rm = (a == 1) & (nb >= 2) & (nb <= 6) & (tr == 1) & c
            if rm.any():
                a[rm] = 0
                changed = True
        if not changed:
            return a.astype(bool)


def skeleton_paths(sk):
    """Walk a 1 px skeleton into polylines (lists of (x, y)); junction pixels start/stop chains."""
    h, w = sk.shape
    P = np.pad(sk, 1).astype(np.uint8)
    nb = sum(np.roll(np.roll(P, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))[1:-1, 1:-1] * sk
    ys, xs = np.nonzero(sk)
    pts = set(zip(xs.tolist(), ys.tolist()))
    nodes = {(x, y) for x, y in pts if nb[y, x] != 2}
    seen_edge = set()
    paths = []

    def neighbours(p):
        x, y = p
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dx or dy) and (x + dx, y + dy) in pts:
                    yield (x + dx, y + dy)

    for n in nodes:
        for m in neighbours(n):
            if (n, m) in seen_edge:
                continue
            path = [n, m]
            seen_edge.add((n, m))
            prev, cur = n, m
            while cur not in nodes:
                nxt = [q for q in neighbours(cur) if q != prev and q not in path[-3:]]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
                path.append(cur)
            seen_edge.add((cur, prev))
            paths.append(path)
    # closed loops without any node
    used = {p for pa in paths for p in pa}
    for p in pts - used:
        if p in used:
            continue
        path, prev, cur = [p], None, p
        while True:
            nxt = [q for q in neighbours(cur) if q != prev and q not in path[-3:] and q not in used]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            path.append(cur)
            used.add(cur)
        if len(path) > 6:
            paths.append(path)
    return paths


def svg_path(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT / "workflow/characters/scruff/reference.png"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-len", type=int, default=6)
    ap.add_argument("--dark", type=float, default=0.46)
    ap.add_argument("--brush", default="marker")
    ap.add_argument("--grow", type=float, default=1.25)
    a = ap.parse_args()
    spec = json.loads((ROOT / "workflow/characters/scruff/character.json").read_text(encoding="utf-8"))
    bgra = cv2.imread(a.src, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
    rgb = bgra[..., [2, 1, 0]]
    alpha = bgra[..., 3]
    lum = rgb.mean(2)
    h, w = alpha.shape

    # which part owns a pixel (the model's regions, painter's order)
    order = spec["draw_order"]
    lab = np.full((h, w), -1, np.int32)
    for i, name in enumerate(order):
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [np.array(spec["pieces"][name]["polygon"], np.int32)], 1)
        lab[m > 0] = i
    part_of = lambda x, y: order[max(int(lab[min(max(int(y), 0), h - 1), min(max(int(x), 0), w - 1)]), 0)]   # noqa: E731

    ops = []
    # ---- flats: opaque, not dark, not red
    red = (rgb[..., 0] > 0.55) & (rgb[..., 1] < 0.4) & (rgb[..., 2] < 0.4) & (alpha > 0.5)
    dark = (lum < a.dark) & (alpha > 0.4)
    body = (alpha > 0.5) & ~dark
    body = cv2.morphologyEx(body.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    for name, mask, col in (("grey", body & ~red, None), ("red", red, "#d62a22")):
        pass
    # grey/pale flats: one polygon per connected component and part, colour sampled from the drawing
    flats = (body.astype(bool) & ~red)
    contours, hier = cv2.findContours(flats.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    for ci, c in enumerate(contours):
        if hier[0][ci][3] != -1 or cv2.contourArea(c) < 30:
            continue
        c = cv2.approxPolyDP(c, 1.0, True)[:, 0, :]
        if len(c) < 3:
            continue
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [c.reshape(-1, 1, 2)], 1)
        sel = (m > 0) & flats
        col = rgb[sel].mean(0)
        hexc = "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in col[::-1][::-1])
        cx, cy = c.mean(0)
        ops.append({"op": "fill", "layer": "flats", "polygon": c.tolist(), "color": hexc, "part": part_of(cx, cy)})
    contours, hier = cv2.findContours(red.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        if cv2.contourArea(c) < 20:
            continue
        c = cv2.approxPolyDP(c, 1.0, True)[:, 0, :]
        cx, cy = c.mean(0)
        ops.append({"op": "fill", "layer": "red", "polygon": c.tolist(), "color": "#d62a22", "part": part_of(cx, cy)})

    # ---- ink: skeleton strokes with the mark's own width
    ink = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)
    dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 3)
    sk = zhang_suen(ink)
    paths = skeleton_paths(sk)
    n = 0
    for path in paths:
        if len(path) < a.min_len:
            continue
        pts = np.array(path, np.float32)
        wid = np.array([dt[int(y), int(x)] for x, y in path]) * 2.0 + 1.0
        appr = cv2.approxPolyDP(pts.reshape(-1, 1, 2), 1.4, False)[:, 0, :]
        if len(appr) < 2:
            continue
        size = float(np.percentile(wid, 85))
        # pressure per simplified point from the width at that point
        idx = [int(np.argmin(np.hypot(pts[:, 0] - x, pts[:, 1] - y))) for x, y in appr]
        press = np.clip(wid[idx] / max(size, 1.0), 0.15, 1.0)
        mx, my = appr.mean(0)
        ops.append({"op": "stroke", "layer": "ink", "brush": a.brush, "size": round(size * a.grow, 1), "color": "#0b0b0d",
                    "path": svg_path(appr), "pressure": [round(float(p), 2) for p in press], "part": part_of(mx, my)})
        n += 1
    Path(a.out).write_text("\n".join(json.dumps(o) for o in ops), encoding="utf-8")
    print(f"{len(ops)} ops ({n} ink strokes, {len(ops) - n} fills) -> {a.out}")


main()
