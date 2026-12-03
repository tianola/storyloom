"""Hand-drawn style 2D short, produced the way a studio does it: storyboard -> scenes -> key poses ->
inbetweens -> drawings on twos with line boil -> camera -> composite.

Nothing here cuts up the user's drawing. The character (see workflow/characters/scruff/reference.png) is
REDRAWN in every drawing from shape definitions, with crayon-textured, wobbling strokes, so there are no seams or
missing artwork when a limb moves. The shapes follow the reference: hunched grey body, big head, spiky black hair,
striped shorts, big feet, the plate with two lines held out in front.

Pipeline (each step is a function):
  perform()      rule-based performance of one scene: foot placement solved so planted feet never slide, body leaning
                 with its speed, stumbles and lunges            -> a pose for every frame
  key_frames()   picks the key poses (contacts, passing, extremes) out of that performance
  inbetween()    re-builds every frame from the keys only with monotone splines (the inbetweens), then adds the
                 follow-through (hair drag, plate slosh, bob) as overlapping action
  draw_scruff()  one drawing; drawings are made on twos (12 per second), a new boil seed each
  render()       background + camera per frame, held drawing on top, ffmpeg

    python tools/studio2d.py --out work/scruff-short                 # whole short
    python tools/studio2d.py --out work/scruff-short --still 2 40    # one frame of scene 2 (0-based scene, frame)
    python tools/studio2d.py --out work/scruff-short --sheets        # storyboard + key pose sheets only
"""
import argparse
import json
import math
import os
import subprocess
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

W, H, FPS = 1920, 1080, 24
PAPER = np.array([0.975, 0.97, 0.955], np.float32)
INK = np.array([0.03, 0.03, 0.035], np.float32)
GREY = np.array([0.66, 0.66, 0.68], np.float32)
RED = np.array([0.84, 0.13, 0.10], np.float32)
GROUND_Y = 878.0       # drawing space: soles of the feet are at ~870


# ============================================================================ crayon canvas
def make_grain(seed=1):
    r = np.random.default_rng(seed)
    n = r.random((H, W)).astype(np.float32)
    c = 0.5 * cv2.GaussianBlur(n, (0, 0), 1.0) + 0.5 * cv2.GaussianBlur(n, (0, 0), sigmaX=0.7, sigmaY=3.2)
    c = (c - c.mean()) / c.std()
    return np.clip(0.62 + 0.55 * c, 0, 1).astype(np.float32)


GRAIN = make_grain()


class Canvas:
    """Transparent premultiplied RGBA; every call paints over what is already there (painter's algorithm)."""

    def __init__(self, seed):
        self.rgb = np.zeros((H, W, 3), np.float32)
        self.a = np.zeros((H, W), np.float32)
        self.rng = np.random.default_rng(seed)
        oy, ox = self.rng.integers(0, H), self.rng.integers(0, W)     # the crayon grain lands differently each drawing
        self.tex = np.roll(GRAIN, (oy, ox), (0, 1))

    def box(self, pts, pad):
        x0, y0 = np.floor(pts.min(0) - pad).astype(int)
        x1, y1 = np.ceil(pts.max(0) + pad).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        return (y0, y1, x0, x1) if x1 > x0 and y1 > y0 else None

    def paint(self, b, m, col):
        y0, y1, x0, x1 = b
        mm = m[..., None]
        self.rgb[y0:y1, x0:x1] = self.rgb[y0:y1, x0:x1] * (1 - mm) + col * mm
        self.a[y0:y1, x0:x1] = self.a[y0:y1, x0:x1] * (1 - m) + m


def resample(pts, step, closed):
    pts = np.asarray(pts, float)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    seg = np.hypot(*np.diff(pts, axis=0).T)
    L = np.concatenate([[0], np.cumsum(seg)])
    n = max(int(L[-1] / step), 4)
    s = np.linspace(0, L[-1], n, endpoint=not closed)
    return np.stack([np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])], 1), s


def wobble(cv, pts, amp, closed, step=9):
    q, s = resample(pts, step, closed)
    d = np.gradient(q, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    ph = cv.rng.uniform(0, 6.28, 3)
    off = amp * (np.sin(s / 33 + ph[0]) + 0.6 * np.sin(s / 14 + ph[1]) + 0.35 * np.sin(s / 6.5 + ph[2]))
    return q + n * off[:, None]


def _mask(pts, b, fill, width=0, closed=True):
    y0, y1, x0, x1 = b
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    p = np.round((pts - [x0, y0]) * 16).astype(np.int32)
    if fill:
        cv2.fillPoly(m, [p], 1.0, cv2.LINE_AA, 4)
    else:
        cv2.polylines(m, [p], closed, 1.0, max(int(round(width)), 1), cv2.LINE_AA, 4)
    return m


def fill_poly(cv, pts, color, amp=2.0):
    q = wobble(cv, pts, amp, True)
    b = cv.box(q, 6)
    if b is None:
        return
    m = _mask(q, b, True)
    tex = cv.tex[b[0]:b[1], b[2]:b[3]]
    cv.paint(b, m, np.asarray(color, np.float32) * (0.9 + 0.13 * tex[..., None]))


def ink_fill(cv, pts, amp=1.6, dense=1.0):
    q = wobble(cv, pts, amp, True, 7)
    b = cv.box(q, 6)
    if b is None:
        return
    tex = cv.tex[b[0]:b[1], b[2]:b[3]]
    cv.paint(b, np.clip(_mask(q, b, True) * (tex * 1.0 + 0.66) * dense, 0, 1), INK)


def ink_line(cv, pts, width, closed=False, amp=2.0, color=INK, dense=1.0):
    """A rough crayon stroke: two passes, the second thinner and offset, dry-brush grain eats into it."""
    for k, (w, a) in enumerate(((width, amp), (width * 0.5, amp * 1.3))):
        q = wobble(cv, pts, a, closed)
        if k:
            q = q + cv.rng.normal(0, width * 0.25, 2)
        b = cv.box(q, w + 4)
        if b is None:
            continue
        tex = cv.tex[b[0]:b[1], b[2]:b[3]]
        cov = np.clip(_mask(q, b, False, w, closed) * (tex * 1.5 + 0.32) * dense, 0, 1)
        cv.paint(b, cov, color)


def hatch(cv, poly, angle, spacing, width, dense=0.8):
    poly = np.asarray(poly, float)
    b = cv.box(poly, 4)
    if b is None:
        return
    y0, y1, x0, x1 = b
    clip = _mask(poly, b, True)
    lines = np.zeros_like(clip)
    a = math.radians(angle)
    d = np.array([math.cos(a), math.sin(a)])
    nrm = np.array([-d[1], d[0]])
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2]) - [x0, y0]
    R = math.hypot(x1 - x0, y1 - y0)
    for o in np.arange(-R, R, spacing):
        p0 = c + nrm * o - d * R
        p1 = c + nrm * o + d * R
        cv2.line(lines, tuple(np.round(p0 * 16).astype(int)), tuple(np.round(p1 * 16).astype(int)), 1.0, max(int(width), 1), cv2.LINE_AA, 4)
    tex = cv.tex[y0:y1, x0:x1]
    cv.paint(b, np.clip(lines * clip * (tex * 1.4 + 0.2) * dense, 0, 1), INK)


def ellipse(c, ax, ay, ang=0.0, n=30):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    a = math.radians(ang)
    x, y = ax * np.cos(t), ay * np.sin(t)
    return np.stack([c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)], 1)


# ============================================================================ the character
def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def rot_about(piv, deg, dx=0.0, dy=0.0):
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], float)
    return T(dx, dy) @ T(*piv) @ R @ T(-piv[0], -piv[1])


def tr(M, pts):
    pts = np.asarray(pts, float)
    return pts @ M[:2, :2].T + M[:2, 2]


CHAR_DIR = Path(__file__).resolve().parents[1] / "workflow" / "characters" / "scruff"
LEG_LEN = 120.0
BONES = ["lleg", "lfoot", "rleg", "rfoot", "torso", "shorts", "arm", "plate", "head", "tufts"]   # painter's order, back to front


def bone_mats(p):
    """World matrix (drawing space) of every bone for pose p."""
    root = rot_about((0, 0), 0, p["root_x"], 0)
    m = {}
    m["shorts"] = root @ rot_about((270, 770), p["pelvis"], 0, p["root_y"])
    m["torso"] = m["shorts"] @ rot_about((270, 605), p["torso"])
    m["head"] = m["torso"] @ rot_about((330, 455), p["head"])
    m["tufts"] = m["head"] @ rot_about((500, 365), p["hair"])
    m["arm"] = m["torso"] @ rot_about((318, 485), p["arm"])
    m["plate"] = m["arm"] @ rot_about((440, 500), p["plate"])
    for side, hip, ank in (("l", (178, 750), (185, 812)), ("r", (295, 750), (300, 808))):
        dx = p[f"{side}fx"] - p["root_x"]                       # where the foot must be, relative to the body
        a = -math.degrees(math.asin(max(-0.95, min(0.95, dx / LEG_LEN))))
        down = LEG_LEN * (1 - math.cos(math.radians(a)))        # a swung leg rises; push it back to the ground
        m[side + "leg"] = root @ rot_about(hip, a, 0, down - p[f"{side}lift"] * (1 - p[f"{side}w"]))   # a drawn key carries the lift
        m[side + "foot"] = m[side + "leg"] @ rot_about(ank, -0.5 * a + p[f"{side}rot"])
    return m


class Skin:
    """The user's drawing, untouched, as ONE image deformed by a skeleton (soft skinning weights, like Spine /
    Live2D / Meta's Animated Drawings). No pieces are cut out and nothing is redrawn.

    Rendering is a continuous inverse warp, not triangles, so there are no seams: the skeleton gives a smooth
    forward field F(source pixel) -> posed position; for every output pixel the source pixel p with F(p) = q is
    found by fixed-point iteration, and the original artwork is sampled there with a bicubic filter."""
    UP = 2

    def __init__(self):
        spec = json.loads((CHAR_DIR / "character.json").read_text(encoding="utf-8"))
        bgra = cv2.imread(str(CHAR_DIR / spec["reference"]), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
        rgba = bgra[..., [2, 1, 0, 3]].copy()
        rgba[..., :3] *= rgba[..., 3:4]                                  # premultiplied
        h, w = rgba.shape[:2]
        self.h, self.w = h, w
        U = self.UP
        self.up = np.clip(cv2.resize(rgba, (w * U, h * U), interpolation=cv2.INTER_LANCZOS4), 0, 1)
        self.rgba = rgba
        self._load_keys(rgba)
        lab = np.full((h, w), -1, np.int32)      # region = the last piece (painter's order) whose polygon covers a pixel
        for bi, name in enumerate(BONES):
            m = np.zeros((h, w), np.uint8)
            cv2.fillPoly(m, [np.array(spec["pieces"][name]["polygon"], np.int32)], 1)
            lab[m > 0] = bi
        idx = ndimage.distance_transform_edt(lab < 0, return_distances=False, return_indices=True)
        lab = lab[idx[0], idx[1]]
        wm = np.stack([cv2.GaussianBlur((lab == b).astype(np.float32), (0, 0), 9.0) for b in range(len(BONES))])
        self.wm = wm / (wm.sum(0, keepdims=True) + 1e-9)
        yy, xx = np.mgrid[0:h, 0:w]
        self.P0 = np.stack([xx, yy], -1).astype(np.float32)
        ys, xs = np.nonzero(rgba[..., 3] > 0.05)
        sel = np.arange(0, len(ys), 37)
        self.sample = np.stack([xs[sel], ys[sel]], 1).astype(np.float32)   # a thin sample of the artwork, to find its box

    KEYS = (("l", "walk1"), ("r", "step_back"))            # generated key drawings, aligned to the original (tools/key_align.py)

    def _load_keys(self, rest):
        """Key drawings of the legs + the optical flow from the original to each, for in-betweening."""
        h, w = rest.shape[:2]
        gray = lambda im: (np.clip(im[..., :3] + (1 - im[..., 3:4]), 0, 1).mean(2) * 255).astype(np.uint8)   # noqa: E731
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.keys = {}
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        ymask = np.clip((yy - 745) / 20.0, 0, 1)
        xs = np.clip((xx - 252) / 12.0 + 0.5, 0, 1)
        self.region = {"l": ymask * (1 - xs), "r": ymask * xs}
        for side, name in self.KEYS:
            f = CHAR_DIR.parents[2] / "work" / "hf-keys" / "aligned" / f"{name}.png"
            if not f.exists():
                continue
            b = cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
            k = b[..., [2, 1, 0, 3]].copy()
            k[..., :3] *= k[..., 3:4]
            flow = dis.calc(gray(rest), gray(k), None)               # rest(x) ~ key(x + flow)
            self.keys[side] = (k, flow.astype(np.float32), xx, yy)

    def source(self, lw, rw):
        """The drawing to deform this frame: the original, with the legs in-betweened towards the drawn keys."""
        out, used = self.rgba, False
        for side, wt in (("l", lw), ("r", rw)):
            if wt < 0.02 or side not in self.keys:
                continue
            k, F, xx, yy = self.keys[side]
            wt = sm((wt - 0.2) / 0.6)                       # spend as little time as possible in the ghosty middle
            if wt < 0.02:
                continue
            r1 = cv2.remap(self.rgba, xx - wt * F[..., 0], yy - wt * F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            k1 = cv2.remap(k, xx + (1 - wt) * F[..., 0], yy + (1 - wt) * F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            img = (1 - wt) * r1 + wt * k1
            m = self.region[side][..., None]
            out = (out if used else out.copy()) * (1 - m) + img * m
            used = True
        if not used:
            return self.up
        U = self.UP
        return np.clip(cv2.resize(out, (self.w * U, self.h * U), interpolation=cv2.INTER_CUBIC), 0, 1)

    def field(self, mats):
        F = np.zeros((self.h, self.w, 2), np.float32)
        for bi, name in enumerate(BONES):
            M = mats[name]
            F += self.wm[bi][..., None] * (self.P0 @ M[:2, :2].T.astype(np.float32) + M[:2, 2].astype(np.float32))
        return F

    def render(self, p, G):
        mats = bone_mats(p)
        F = self.field(mats)
        k = G[0, 0]
        # where the posed drawing lands on screen
        sx, sy = np.round(self.sample[:, 0]).astype(int), np.round(self.sample[:, 1]).astype(int)
        scr = F[sy, sx] @ G[:2, :2].T + G[:2, 2]
        x0, y0 = np.floor(scr.min(0) - 40).astype(int)
        x1, y1 = np.ceil(scr.max(0) + 40).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        out = np.zeros((H, W, 4), np.float32)
        if x1 <= x0 or y1 <= y0:
            return out
        qx, qy = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
        qd = np.stack([(qx - G[0, 2]) / k, (qy - G[1, 2]) / k], -1).astype(np.float32)   # screen -> drawing space
        P = qd.copy()
        for _ in range(16):                                              # solve F(P) = qd
            Fp = cv2.remap(F, P[..., 0], P[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            P += 0.9 * (qd - Fp)
        Fp = cv2.remap(F, P[..., 0], P[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ok = (np.hypot(qd[..., 0] - Fp[..., 0], qd[..., 1] - Fp[..., 1]) < 0.9)
        U = self.UP
        src = self.source(p.get("lw", 0.0), p.get("rw", 0.0))
        img = cv2.remap(src, P[..., 0] * U + (U - 1) / 2, P[..., 1] * U + (U - 1) / 2, cv2.INTER_CUBIC,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        img = np.clip(img, 0, 1) * ok[..., None]
        out[y0:y1, x0:x1] = img
        return out


_SKIN = None


def draw_scruff(cv, p, G, hair=0.0):
    """One drawing of Scruff: the original artwork, posed. (cv: Canvas to put it on.)"""
    global _SKIN
    if _SKIN is None:
        _SKIN = Skin()
    out = _SKIN.render(p, G)
    cv.rgb[:] = out[..., :3]
    cv.a[:] = out[..., 3]


# ============================================================================ performance, keys, inbetweens
def sm(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def gauss(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


LEG = 120.0
PARAMS = ["root_x", "lfx", "rfx", "llift", "rlift", "lrot", "rrot", "pelvis", "torso", "head", "lw", "rw"]


def perform(sc):
    """Rule-based performance of one scene. Returns one pose dict per frame (continuous, unkeyed)."""
    steps, K, n = sc["steps"], sc.get("K", 1.4), sc["n"]

    def rootx(t):
        return sum(adv * K * sm((t - (t0 + 1)) / (d - 2)) for t0, d, adv, _, _ in steps)

    def foot(side, t):
        pos = 0.0
        for t0, d, adv, sd, rel in steps:
            if sd != side:
                continue
            p1 = rootx(t0 + d) + rel
            if t < t0:
                return pos, 0.0, None, 0
            if t < t0 + d:
                u = sm((t - t0) / d)
                return pos + (p1 - pos) * u, min(22.0, 0.18 * abs(p1 - pos) + 6.0) * math.sin(math.pi * u), u, adv
            pos = p1
        return pos, 0.0, None, 0

    out = []
    for i in range(n):
        t = float(i)
        rx = rootx(t)
        v = (rootx(t + 1) - rootx(t - 1)) / 2.0
        lean = sc.get("base_lean", 3) + 0.9 * v + sc.get("sway", 1.0) * (4 * math.sin(2 * math.pi * t / 31 + 0.4) + 2.5 * math.sin(2 * math.pi * t / 17 + 1.1))
        lean += sum(a * gauss(t, c, w) for c, w, a in sc.get("bumps", []))
        lean = max(-18, min(24, lean))
        hic = sum(gauss(t, h, 1.4) for h in sc.get("hiccups", []))
        head = -0.7 * (lean - 3) + sc.get("sway", 1.0) * (7 * math.sin(2 * math.pi * t / 23 + 1.3) + 4 * math.sin(2 * math.pi * t / 11)) + 9 * hic
        pose = {"root_x": rx, "pelvis": 0.45 * lean, "torso": 0.55 * lean - 5 * hic, "head": head}
        for side in "LR":
            fx, lift, u, adv = foot(side, t)
            a = -math.degrees(math.atan2(fx - rx, LEG))
            toe = -10 * math.sin(math.pi * u) if u is not None else 0.0
            pose[f"{side.lower()}fx"] = fx
            pose[f"{side.lower()}lift"] = lift
            pose[f"{side.lower()}rot"] = toe
            if u is None:
                kw = 0.0
            elif side == "L":
                kw = math.sin(math.pi * u)                       # left leg: the key with the leg trailing back, at mid-swing
            else:
                kw = (1 - sm(u)) if adv > 0 else 0.0              # right leg: the long stride, at the start of the swing
            pose[f"{side.lower()}w"] = kw
        out.append(pose)
    return out


def key_frames(sc, poses):
    n = sc["n"]
    ks = {0, n - 1}
    for t0, d, *_ in sc["steps"]:
        ks |= {t0, t0 + d // 2, min(t0 + d, n - 1)}
    for name in ("torso", "head"):
        v = np.array([p[name] for p in poses])
        for i in range(2, n - 2):
            if (v[i] - v[i - 1]) * (v[i + 1] - v[i]) < 0 and abs(v[i + 1] - v[i - 1]) > 0.4:
                ks.add(i)
    for h in sc.get("hiccups", []):
        ks |= {h - 2, h, h + 3}
    ks = sorted(k for k in ks if 0 <= k < n)
    # thin out keys that are closer than 3 frames (keep the structural ones first by order)
    out = [ks[0]]
    for k in ks[1:]:
        if k - out[-1] >= 3 or k == n - 1:
            out.append(k)
    return out


def inbetween(sc, poses, keys):
    """Rebuild every frame from the keys only (monotone splines = the inbetweens), then add overlapping action."""
    n = sc["n"]
    t = np.arange(n)
    series = {}
    for name in PARAMS:
        ys = [poses[k][name] for k in keys]
        series[name] = PchipInterpolator(keys, ys)(t)
    lag, hair = 0.0, []
    head_lp, headv = series["head"][0], []
    for i in range(n):
        head_lp += (series["head"][i] - head_lp) * 0.22
        hair.append(-1.1 * (series["head"][i] - head_lp) - 0.5 * ((series["root_x"][min(i + 1, n - 1)] - series["root_x"][max(i - 1, 0)]) / 2))
    out = []
    for i in range(n):
        s = {k: float(series[k][i]) for k in PARAMS}
        lean = s["pelvis"] + s["torso"]
        busy = 0.5 + min(abs(series["root_x"][min(i + 1, n - 1)] - series["root_x"][max(i - 1, 0)]) * 0.05, 1.0)
        s["lw"], s["rw"] = min(max(s["lw"], 0.0), 1.0), min(max(s["rw"], 0.0), 1.0)
        s["root_y"] = 3 * math.sin(2 * math.pi * i / 17)
        s["arm"] = -0.5 * (lean - 3) + 9 * math.sin(2 * math.pi * i / 19 + 0.2)
        s["plate"] = 10 * busy * math.sin(2 * math.pi * i / 14 + 0.5) + sc.get("plate_extra", lambda i: 0)(i)
        s["hair"] = float(np.clip(hair[i], -14, 14)) + 3 * math.sin(2 * math.pi * i / 17)
        out.append(s)
    return out


# ============================================================================ story: scenes
SCENES = [
    {"name": "1 establishing", "note": "Wide, locked off. He just stands over his plate: breathing, head heavy, weight shifting. Last beat: he decides to move.",
     "n": 72, "steps": [(54, 16, 40, "R", 22)], "base_lean": 2, "sway": 0.8, "cam": "static"},
    {"name": "2 the stagger", "note": "Tracking shot, side on. Uneven steps, leaning with his speed, slowing, swaying back, one step the wrong way.",
     "n": 120, "steps": [(4, 18, 70, "R", 30), (22, 17, 60, "L", 30), (39, 19, 80, "R", 32), (58, 16, 40, "L", 20), (74, 15, 25, "R", 15), (89, 18, -35, "L", -20)],
     "bumps": [(92, 6, -8)], "cam": "track", "k": 1.0},
    {"name": "3 the save", "note": "Closer. Falling forward, he lunges to catch himself, recovers, stands proud and hiccups.",
     "n": 96, "steps": [(6, 13, 90, "R", 52), (19, 12, 70, "L", 40), (31, 14, 60, "R", 30), (45, 18, 55, "L", 25), (65, 20, 30, "R", 14)],
     "bumps": [(2, 5, 13)], "hiccups": [82, 90], "cam": "track", "k": 1.3},
]


def camera(sc, poses):
    """Per frame (cam_x in drawing px, scale k). The camera follows with a lag, like a pan operator."""
    n = sc["n"]
    k = sc.get("k", 1.0)
    cams, c = [], 365.0 + poses[0]["root_x"]
    for i in range(n):
        target = 365.0 + poses[i]["root_x"] * (0.0 if sc["cam"] == "static" else 1.0)
        c += (target - c) * 0.12
        cams.append((c, k))
    return cams


def G_for(cam_x, k, screen_cx, ground_sy):
    return np.array([[k, 0, screen_cx - k * cam_x], [0, k, ground_sy - k * GROUND_Y], [0, 0, 1]], float)


# ============================================================================ background
def background(G, frame_seed=0):
    """Paper, a wobbly ground line with ticks, lamp posts, a fence far away (half-speed parallax)."""
    img = np.empty((H, W, 3), np.float32)
    img[:] = PAPER
    k = G[0, 0]
    cv = Canvas(11)                                    # same seed every frame: the set does not boil
    gy = G[1, 1] * GROUND_Y + G[1, 2]
    wx = lambda x: G[0, 0] * x + G[0, 2]               # noqa: E731
    # far fence (parallax 0.5)
    far_off = (G[0, 2] - 960) * 0.5
    for i in range(-2, 14):
        x = i * 150 * k + far_off % (150 * k) - 150 * k
        ink_line(cv, np.array([[x, gy - 230 * k], [x + 4, gy - 40 * k]]), 3.5 * k, False, 1.2, dense=0.28)
    ink_line(cv, np.array([[0, gy - 190 * k], [W, gy - 195 * k]]), 3.5 * k, False, 3, dense=0.28)
    # lamp posts every 1100 drawing px
    for n in range(-6, 14):
        x = wx(n * 1100 + 900)
        if -80 < x < W + 80:
            top = gy - 760 * k
            ink_line(cv, np.array([[x, gy], [x + 3, top + 40 * k]]), 6 * k, False, 2.0, dense=0.7)
            ink_line(cv, np.array([[x + 3, top + 40 * k], [x + 12, top + 6 * k], [x + 70 * k, top - 6 * k]]), 6 * k, False, 2.0, dense=0.7)
            lamp = np.array([[x + 55 * k, top - 4 * k], [x + 105 * k, top - 4 * k], [x + 95 * k, top + 30 * k], [x + 65 * k, top + 30 * k]])
            fill_poly(cv, lamp, (0.93, 0.9, 0.62), 1.5)
            ink_line(cv, lamp, 5 * k, True, 1.5, dense=0.7)
    # ground
    xs = np.arange(-20, W + 20, 8.0)
    ys = gy + 2.5 * np.sin(xs / 37.0 + G[0, 2] * 0.0) + 1.8 * np.sin(xs / 13.0 + 1.0)
    ink_line(cv, np.stack([xs, ys], 1), 5 * k, False, 0.0, dense=0.75)
    rng = np.random.default_rng(5)
    for j in range(80):                                # ground ticks live in world space so they scroll with the camera
        wxp = rng.integers(0, 8000)
        x = ((wxp * k + G[0, 2]) % (8000 * k)) - 100
        y = gy + rng.integers(16, 90) * k
        if -30 < x < W + 30 and y < H:
            ink_line(cv, np.array([[x, y], [x + rng.integers(10, 34) * k, y + 1]]), 4 * k, False, 0.8, dense=0.8)
    a = cv.a[..., None]
    return img * (1 - a) + cv.rgb


# ============================================================================ render
def drawings_for(sc, poses, G_fn, seed0):
    """Draw once per two frames (animation 'on twos'). Returns per-frame canvases (held drawings are shared)."""
    held, out = None, []
    for i, p in enumerate(poses):
        if i % 2 == 0:
            cv = Canvas(seed0 + i)
            draw_scruff(cv, p, G_fn(i), p["hair"])
            held = cv
        out.append(held)
    return out


def build_scene(sc):
    poses = perform(sc)
    keys = key_frames(sc, poses)
    final = inbetween(sc, poses, keys)
    cams = camera(sc, final)
    return final, keys, cams


def scene_G(sc, cams):
    cx = 700 if sc["cam"] == "track" else 760
    gs = 930 if sc.get("k", 1.0) <= 1.0 else 990
    return lambda i: G_for(cams[i][0], cams[i][1], cx, gs)


def comp(bg, cv):
    return cv.rgb + bg * (1 - cv.a[..., None])


def sheets(out):
    os.makedirs(out, exist_ok=True)
    pan = []
    for si, sc in enumerate(SCENES):
        final, keys, cams = build_scene(sc)
        Gf = scene_G(sc, cams)
        mid = sc["n"] // 2
        cv = Canvas(100 + si)
        draw_scruff(cv, final[mid], Gf(mid), final[mid]["hair"])
        im = comp(background(Gf(mid)), cv)
        im = (np.clip(im, 0, 1) * 255).astype(np.uint8)
        th = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)
        cv2.rectangle(th, (0, 0), (639, 359), (0, 0, 0), 2)
        cv2.putText(th, f"SC {sc['name']}  {sc['n'] / FPS:.1f}s", (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 160), 2)
        pan.append(th)
        with open(os.path.join(out, "storyboard.txt"), "a" if si else "w", encoding="utf-8") as f:
            f.write(f"SCENE {sc['name']}  ({sc['n']} frames, {sc['n'] / FPS:.1f}s, keys at {keys})\n  {sc['note']}\n\n")
    cv2.imwrite(os.path.join(out, "storyboard.png"), cv2.cvtColor(np.hstack(pan), cv2.COLOR_RGB2BGR))
    # key pose sheet for the stagger scene
    sc = SCENES[1]
    final, keys, cams = build_scene(sc)
    Gf = scene_G(sc, cams)
    tiles = []
    for k in keys[:12]:
        cv = Canvas(200 + k)
        draw_scruff(cv, final[k], Gf(k), final[k]["hair"])
        im = (np.clip(comp(background(Gf(k)), cv), 0, 1) * 255).astype(np.uint8)
        t = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)
        cv2.putText(t, f"key {k}", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 160), 2)
        tiles.append(t)
    while len(tiles) % 4:
        tiles.append(np.full_like(tiles[0], 255))
    rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
    cv2.imwrite(os.path.join(out, "keys_scene2.png"), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
    print("sheets ->", out)


def render(out):
    fdir = os.path.join(out, "frames")
    os.makedirs(fdir, exist_ok=True)
    idx = 0
    for si, sc in enumerate(SCENES):
        final, keys, cams = build_scene(sc)
        Gf = scene_G(sc, cams)
        held = drawings_for(sc, final, Gf, 1000 * (si + 1))
        for i in range(sc["n"]):
            im = comp(background(Gf(i)), held[i])
            cv2.imwrite(os.path.join(fdir, f"f_{idx:05d}.png"), cv2.cvtColor((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
            idx += 1
        print(f"scene {sc['name']}: {sc['n']} frames, {len(keys)} keys", flush=True)
    mp4 = os.path.join(out, "scruff_stagger.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "f_%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", mp4], check=True)
    print(mp4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", nargs=2, type=int, metavar=("SCENE", "FRAME"))
    ap.add_argument("--sheets", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.still:
        si, fr = a.still
        sc = SCENES[si]
        final, keys, cams = build_scene(sc)
        Gf = scene_G(sc, cams)
        cv = Canvas(7 + fr)
        draw_scruff(cv, final[fr], Gf(fr), final[fr]["hair"])
        im = comp(background(Gf(fr)), cv)
        path = os.path.join(a.out, f"still_s{si}_f{fr:03d}.png")
        cv2.imwrite(path, cv2.cvtColor((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
        print(path)
    elif a.sheets:
        sheets(a.out)
    else:
        render(a.out)


main()
