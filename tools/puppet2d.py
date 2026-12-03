"""Generic 2D cutout puppet engine: character model + animation clip -> frames / video.

A character is a folder (see workflow/characters/scruff/):
    character.json        reference image, crop, scale, draw order, and per-piece polygon / parent / pivot
    reference.png         the artwork (RGBA, transparent background); pieces are cut from it, never redrawn
    animations/<clip>.json  curves + channels ("<piece>.rot" degrees, "<piece>.dx" / ".dy" drawing px)

A channel is a sum of terms: {"curve": name, "gain": g}, {"sin": {"period", "amp", "phase"}, "times": curve},
{"channel": other_channel, "gain": g}. Derived curves: {"from": curve, "op": "calm" | "neg_part"}.

Commands (run from the repo root):
    python tools/puppet2d.py check  workflow/characters/scruff
    python tools/puppet2d.py render workflow/characters/scruff plate_lift --out work/scruff
    python tools/puppet2d.py render workflow/characters/scruff plate_lift --out work/scruff --frame 46
    python tools/puppet2d.py parts  workflow/characters/scruff --out work/scruff/parts
"""
import argparse
import json
import math
import os
import subprocess
from pathlib import Path

import cv2
import numpy as np


# ---------------------------------------------------------------- model
class Character:
    def __init__(self, folder):
        self.dir = Path(folder)
        self.spec = json.loads((self.dir / "character.json").read_text(encoding="utf-8"))
        self.S = int(self.spec["scale"])
        self.X0, self.Y0, w0, h0 = self.spec["crop"]
        self.W, self.H = w0 * self.S, h0 * self.S
        self.order = self.spec["draw_order"]
        self.pieces_spec = self.spec["pieces"]
        for n in self.order:
            if "polygon" not in self.pieces_spec.get(n, {}):
                raise SystemExit(f"draw_order names {n!r}, which is not a piece with a polygon")
        self.reference, self.pieces = self._cut()

    def P(self, x, y):
        return ((x - self.X0) * self.S, (y - self.Y0) * self.S)

    def _mask(self, pts):
        m = np.zeros((self.H, self.W), np.float32)
        arr = np.array([self.P(*p) for p in pts], np.float64)
        cv2.fillPoly(m, [np.round(arr * 16).astype(np.int32)], 1.0, lineType=cv2.LINE_AA, shift=4)
        return cv2.GaussianBlur(m, (0, 0), 0.8)

    def _cut(self):
        bgra = cv2.imread(str(self.dir / self.spec["reference"]), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
        # The artwork's cut-out edge carries a white, semi-transparent halo. Over white it is invisible, but when a
        # piece slides over another it paints white over the crayon. Drop bright pixels on the soft edge only.
        a = bgra[..., 3]
        lum = bgra[..., :3].mean(axis=2)
        u = np.clip((lum - 0.72) / 0.23, 0, 1)
        bgra[..., 3] = np.where(a < 0.999, a * (1.0 - u * u * (3 - 2 * u)), a)
        w0, h0 = self.W // self.S, self.H // self.S
        crop = bgra[self.Y0:self.Y0 + h0, self.X0:self.X0 + w0].copy()
        crop[..., :3] *= crop[..., 3:4]                              # premultiply before resampling
        up = np.clip(cv2.resize(crop, (self.W, self.H), interpolation=cv2.INTER_LANCZOS4), 0, 1)
        pieces = {}
        for name, spec in self.pieces_spec.items():
            if "polygon" not in spec:          # a group: a joint with no artwork
                continue
            m = self._mask(spec["polygon"])
            for hole in spec.get("erase", []):
                m = m * (1.0 - self._mask(hole))
            pieces[name] = up * m[..., None]
        return up, pieces

    # ---- transforms
    def local(self, name, rot=0.0, dx=0.0, dy=0.0):
        spec = self.pieces_spec[name]
        S = self.S
        t = np.array([[1, 0, dx * S], [0, 1, dy * S], [0, 0, 1]], np.float64)
        if "pivot" not in spec:
            return t
        px, py = self.P(*spec["pivot"])
        a = math.radians(rot)
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], np.float64)
        to = np.array([[1, 0, px], [0, 1, py], [0, 0, 1]], np.float64)
        back = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1]], np.float64)
        return t @ to @ R @ back

    def world(self, pose):
        """pose: {piece: (rot_deg, dx, dy)} -> {piece: 3x3 world matrix}."""
        out = {}

        def get(n):
            if n not in out:
                par = self.pieces_spec[n].get("parent")
                loc = self.local(n, *pose.get(n, (0.0, 0.0, 0.0)))
                out[n] = (get(par) @ loc) if par else loc
            return out[n]
        for n in self.pieces_spec:
            get(n)
        return out

    def stage(self, spec):
        """Stage = a bigger canvas the character can travel across. Returns (G, (w, h)).
        spec: {"size": [w, h], "scale": k, "origin": [ox, oy]}: drawing pixel (ox, oy) lands at output (0, 0)."""
        k = float(spec.get("scale", 1))
        ox, oy = spec["origin"]
        G = (np.array([[k, 0, 0], [0, k, 0], [0, 0, 1]], np.float64)
             @ np.array([[1, 0, self.X0 - ox], [0, 1, self.Y0 - oy], [0, 0, 1]], np.float64)
             @ np.array([[1 / self.S, 0, 0], [0, 1 / self.S, 0], [0, 0, 1]], np.float64))
        return G, (int(spec["size"][0]), int(spec["size"][1]))

    def compose(self, wd, G=None, size=None, backdrop=None):
        w, h = size or (self.W, self.H)
        out = np.zeros((h, w, 4), np.float32) if backdrop is None else backdrop.copy()
        for name in self.order:
            M = wd[name] if G is None else G @ wd[name]
            img = cv2.warpAffine(self.pieces[name], M[:2], (w, h), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            out = img + out * (1.0 - img[..., 3:4])
        return out


# ---------------------------------------------------------------- animation
def _ease(keys):
    ts = [k[0] for k in keys]
    vs = [k[1] for k in keys]

    def f(t):
        i = int(np.clip(np.searchsorted(ts, t, side="right") - 1, 0, len(ts) - 2))
        u = float(np.clip((t - ts[i]) / (ts[i + 1] - ts[i]), 0, 1))
        u = u * u * (3 - 2 * u)
        return vs[i] + (vs[i + 1] - vs[i]) * u
    return f


class Clip:
    OPS = {"calm": lambda x: 1.0 - min(abs(x), 1.0), "neg_part": lambda x: max(-x, 0.0)}

    def __init__(self, path):
        self.spec = json.loads(Path(path).read_text(encoding="utf-8"))
        self.fps = self.spec["fps"]
        self.frames = self.spec["frames"]
        self.curves = {}
        for name, d in self.spec.get("curves", {}).items():
            if isinstance(d, list):
                self.curves[name] = _ease(d)
            elif "keys" in d:
                ks = d["keys"]
                self.curves[name] = (_ease(ks) if d.get("interp", "ease") == "ease" else
                                     (lambda ts, vs: (lambda t: float(np.interp(t, ts, vs))))([k[0] for k in ks], [k[1] for k in ks]))
        for name, d in self.spec.get("curves", {}).items():
            if isinstance(d, dict) and "from" in d:
                src, op = self.curves[d["from"]], self.OPS[d["op"]]
                self.curves[name] = (lambda s, o: (lambda t: o(s(t))))(src, op)
        self.channels = self.spec["channels"]

    def value(self, channel, t, _stack=()):
        if channel in _stack:
            raise SystemExit(f"channel cycle: {' -> '.join(_stack + (channel,))}")
        total = 0.0
        for term in self.channels.get(channel, []):
            if "curve" in term:
                v = term.get("gain", 1.0) * self.curves[term["curve"]](t)
            elif "sin" in term:
                s = term["sin"]
                v = s["amp"] * math.sin(2 * math.pi * t / s["period"] + s.get("phase", 0.0))
            elif "channel" in term:
                v = term.get("gain", 1.0) * self.value(term["channel"], t, _stack + (channel,))
            else:
                raise SystemExit(f"bad term in {channel}: {term}")
            if "times" in term:
                v *= self.curves[term["times"]](t)
            total += v
        return total

    def pose(self, t):
        names = {c.split(".")[0] for c in self.channels}
        return {n: (self.value(f"{n}.rot", t), self.value(f"{n}.dx", t), self.value(f"{n}.dy", t)) for n in names}


# ---------------------------------------------------------------- output helpers
def on_white_u8(pm):
    return (np.clip(pm[..., :3] + (1.0 - pm[..., 3:4]), 0, 1) * 255 + 0.5).astype(np.uint8)


def to_bgra_u8(pm):
    a = np.clip(pm[..., 3:4], 1e-6, 1)
    return (np.concatenate([np.clip(pm[..., :3] / a, 0, 1), pm[..., 3:4]], -1) * 255 + 0.5).astype(np.uint8)


def ground_backdrop(size, g):
    """A wobbly crayon ground line (premultiplied RGBA) so travel across the frame reads."""
    w, h = size
    img = np.zeros((h, w, 4), np.float32)
    rng = np.random.default_rng(3)
    xs = np.arange(0, w + 4, 4)
    ys = g["y"] + 2.0 * np.sin(xs / 37.0) + 1.5 * np.sin(xs / 13.0 + 1.0)
    pts = np.stack([xs, ys], 1).astype(np.float32)
    layer = np.zeros((h, w), np.float32)
    cv2.polylines(layer, [np.round(pts * 16).astype(np.int32)], False, 1.0, thickness=int(g.get("thickness", 5)),
                  lineType=cv2.LINE_AA, shift=4)
    for x in rng.integers(20, w - 20, 40):                                # little ground ticks
        y0 = g["y"] + rng.integers(14, 70)
        cv2.line(layer, (int(x), int(y0)), (int(x) + int(rng.integers(8, 26)), int(y0)), 0.8, 3, cv2.LINE_AA)
    c = float(g.get("shade", 0.12))
    img[..., :3] = c * layer[..., None]
    img[..., 3] = layer
    return img


def frame_pm(ch, clip, i):
    wd = ch.world(clip.pose(i))
    st = clip.spec.get("stage")
    if not st:
        return ch.compose(wd)
    G, size = ch.stage(st)
    back = ground_backdrop(size, st["ground"]) if "ground" in st else None
    return ch.compose(wd, G, size, back)


def cmd_check(ch):
    rest = ch.compose(ch.world({}))
    diff = np.abs(np.clip(rest[..., :3] + (1 - rest[..., 3:4]), 0, 1) - np.clip(ch.reference[..., :3] + (1 - ch.reference[..., 3:4]), 0, 1))
    print(f"{ch.spec['name']}: {len(ch.pieces)} pieces, {ch.W}x{ch.H}; rest pose vs drawing: max diff {diff.max():.3f}, mean {diff.mean():.5f}")


def cmd_render(ch, clip, out, frame):
    os.makedirs(out, exist_ok=True)
    if frame is not None:
        path = os.path.join(out, f"check_{frame:03d}.png")
        cv2.imwrite(path, on_white_u8(frame_pm(ch, clip, frame)))
        print(path)
        return
    tag = f"{ch.spec['name']}_{Path(clip_name).stem}"
    fw, fa = os.path.join(out, f"frames_white_{tag}"), os.path.join(out, f"frames_alpha_{tag}")
    os.makedirs(fw, exist_ok=True)
    os.makedirs(fa, exist_ok=True)
    for i in range(clip.frames):
        pm = frame_pm(ch, clip, i)
        cv2.imwrite(os.path.join(fw, f"f_{i:04d}.png"), on_white_u8(pm))
        cv2.imwrite(os.path.join(fa, f"f_{i:04d}.png"), to_bgra_u8(pm))
    base = tag
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(clip.fps), "-i", os.path.join(fw, "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", os.path.join(out, base + ".mp4")], check=True)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(clip.fps), "-i", os.path.join(fa, "f_%04d.png"),
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", os.path.join(out, base + ".webm")])
    print(os.path.join(out, base + ".mp4"), "(webm failed)" if r.returncode else "+ .webm")


def cmd_parts(ch, out):
    os.makedirs(out, exist_ok=True)
    for name, img in ch.pieces.items():
        cv2.imwrite(os.path.join(out, f"{name}.png"), to_bgra_u8(img))
    print(f"{len(ch.pieces)} parts -> {out}")


clip_name = ""


def main():
    global clip_name
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("character")
    r = sub.add_parser("render"); r.add_argument("character"); r.add_argument("clip"); r.add_argument("--out", required=True); r.add_argument("--frame", type=int)
    p = sub.add_parser("parts"); p.add_argument("character"); p.add_argument("--out", required=True)
    a = ap.parse_args()
    ch = Character(a.character)
    if a.cmd == "check":
        cmd_check(ch)
    elif a.cmd == "parts":
        cmd_parts(ch, a.out)
    else:
        clip_name = a.clip
        clip = Clip(ch.dir / "animations" / f"{a.clip}.json")
        cmd_render(ch, clip, a.out, a.frame)


main()
