# -*- coding: utf-8 -*-
"""Storyloom next-4 shorts renderer: one transforming anchor per episode,
voice-first word-locked events, dense procedural 2.5D scene.

Density contract (Keyframes gaps, applied to every episode):
materials/textures (brushed metal, fabric weave, paper, wood, glass, oil,
PCB, plastic), three depth layers with parallax camera drift, key+rim+
practical lighting, contact shadows, floor reflections, set dressing per
theme, anchor internal anatomy (exploded/opening parts), continuous
micro-animations (particles, steam, LEDs, scan lines, conveyor, flicker),
typography hierarchy (caption > label > hero number), human scale (hand /
figure), one shared grade + grain + vignette finish.
Accent #d9822b always means the hidden/critical layer.
Authored in 720x1280 space, rendered supersampled, downscaled to preview.
"""
from __future__ import annotations
import math, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root when under work/shorts-next4
INK = (242, 239, 233); MUTED = (164, 158, 148); ACCENT = (217, 130, 43)
WARM = (224, 164, 88); DARK = (13, 13, 13)
_FONT_CACHE = {}

def font(size, bold=False):
    from PIL import ImageFont
    size = max(8, int(size))
    key = (size, bold)
    if key not in _FONT_CACHE:
        names = ["InterDisplay-Bold.ttf", "Inter-Bold.ttf"] if bold else \
                ["Inter-Medium.ttf", "Inter-Regular.ttf"]
        f = None
        for base in (ROOT / "tools" / "fonts", Path(__file__).parent / "fonts"):
            for n in names:
                p = base / n
                if p.is_file():
                    f = ImageFont.truetype(str(p), size); break
            if f: break
        _FONT_CACHE[key] = f or ImageFont.load_default()
    return _FONT_CACHE[key]

def mix(c1, c2, p):
    return tuple(int(a + (b - a) * p) for a, b in zip(c1, c2))

def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3

class C:
    """Scaled drawing context: author coords 720x1280, alpha state, camera."""
    def __init__(self, img, ss, alpha=1.0, ox=0.0, oy=0.0, scale=1.0):
        from PIL import ImageDraw
        self.img = img; self.d = ImageDraw.Draw(img, "RGBA")
        self.ss = ss; self.alpha = alpha; self.ox = ox; self.oy = oy; self.scale = scale
    def sub(self, alpha=None, ox=0.0, oy=0.0, scale=1.0):
        return C(self.img, self.ss, self.alpha if alpha is None else alpha,
                 self.ox + ox, self.oy + oy, self.scale * scale)
    def X(self, x): return (360 + (x - 360) * self.scale + self.ox) * self.ss
    def Y(self, y): return (640 + (y - 640) * self.scale + self.oy) * self.ss
    def S(self, v): return v * self.scale * self.ss
    def col(self, c, a=255):
        if len(c) == 4: c, a = c[:3], c[3]
        return (*c, int(a * self.alpha))
    def box(self, x0, y0, x1, y1):
        ax, bx = sorted((self.X(x0), self.X(x1))); ay, by = sorted((self.Y(y0), self.Y(y1)))
        return [ax, ay, bx, by]
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=1):
        self.d.rectangle(self.box(x0, y0, x1, y1), fill=self.col(fill) if fill else None,
                         outline=self.col(outline) if outline else None, width=max(1, int(self.S(w))))
    def rrect(self, x0, y0, x1, y1, r=12, fill=None, outline=None, w=1):
        bx = self.box(x0, y0, x1, y1)
        rad = int(max(0, min(self.S(r), (bx[2]-bx[0])/2, (bx[3]-bx[1])/2)))
        bx = [int(v) for v in bx]
        self.d.rounded_rectangle(bx, radius=rad,
                                 fill=self.col(fill) if fill else None,
                                 outline=self.col(outline) if outline else None,
                                 width=max(1, int(self.S(w))))
    def ell(self, x0, y0, x1, y1, fill=None, outline=None, w=1):
        self.d.ellipse(self.box(x0, y0, x1, y1), fill=self.col(fill) if fill else None,
                       outline=self.col(outline) if outline else None, width=max(1, int(self.S(w))))
    def circle(self, cx, cy, r, fill=None, outline=None, w=1):
        self.ell(cx - r, cy - r, cx + r, cy + r, fill, outline, w)
    def line(self, pts, fill=INK, w=2):
        self.d.line([(self.X(x), self.Y(y)) for x, y in pts], fill=self.col(fill),
                    width=max(1, int(self.S(w))), joint="curve")
    def poly(self, pts, fill=None, outline=None, w=1):
        pp = [(self.X(x), self.Y(y)) for x, y in pts]
        if fill: self.d.polygon(pp, fill=self.col(fill))
        if outline: self.d.line(pp + [pp[0]], fill=self.col(outline), width=max(1, int(self.S(w))), joint="curve")
    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=2):
        self.d.arc(self.box(x0, y0, x1, y1), a0, a1, fill=self.col(fill), width=max(1, int(self.S(w))))
    def pieslice(self, x0, y0, x1, y1, a0, a1, fill):
        self.d.pieslice(self.box(x0, y0, x1, y1), a0, a1, fill=self.col(fill))
    def text(self, x, y, s, size=28, fill=INK, bold=False, anchor="la", spacing=0):
        f = font(size * self.scale * self.ss, bold)
        if spacing:
            cx = x
            total = sum(self.d.textlength(ch, font=f) / self.ss / self.scale + spacing for ch in s)
            if anchor.startswith("m"): cx = x - total / 2
            for ch in s:
                self.d.text((self.X(cx), self.Y(y)), ch, font=f, fill=self.col(fill))
                cx += self.d.textlength(ch, font=f) / self.ss / self.scale + spacing
            return total
        self.d.text((self.X(x), self.Y(y)), s, font=f, fill=self.col(fill), anchor=anchor)
        return self.d.textlength(s, font=f) / self.ss / self.scale
    def textw(self, s, size=28, bold=False):
        return self.d.textlength(s, font=font(size * self.scale * self.ss, bold)) / self.ss / self.scale
    def paste(self, sprite, x, y, alpha=1.0):
        """Paste RGBA sprite (authored px) at author coords, honouring alpha."""
        from PIL import Image
        w = max(1, int(sprite.width * self.scale * self.ss))
        h = max(1, int(sprite.height * self.scale * self.ss))
        sp = sprite.resize((w, h), Image.BILINEAR)
        a = self.alpha * alpha
        if a < 0.999:
            al = sp.getchannel("A").point(lambda v: int(v * a))
            sp.putalpha(al)
        if self.img.mode == "RGBA":
            self.img.alpha_composite(sp, (int(self.X(x)), int(self.Y(y))))
        else:  # RGB canvas: ImageDraw RGBA blends, paste with mask blends
            self.img.paste(sp, (int(self.X(x)), int(self.Y(y))), sp)

# ---------- cached sprites: glow, shadow, textures, grain, vignette ----------
_SPR = {}
def glow_sprite(color=(255, 190, 110), r=140, peak=90):
    key = ("glow", color, r, peak)
    if key not in _SPR:
        from PIL import Image
        import numpy as np
        yy, xx = np.mgrid[-r:r, -r:r]
        dist = np.sqrt(xx ** 2 + yy ** 2) / r
        a = np.clip(1 - dist, 0, 1) ** 2.2 * peak
        arr = np.zeros((2 * r, 2 * r, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = color
        arr[..., 3] = a.astype(np.uint8)
        _SPR[key] = Image.fromarray(arr, "RGBA")
    return _SPR[key]

def shadow_sprite(rw=180, rh=34, alpha=150):
    key = ("shadow", rw, rh, alpha)
    if key not in _SPR:
        from PIL import Image, ImageDraw, ImageFilter
        pad = 40
        spr = Image.new("RGBA", (rw * 2 + pad * 2, rh * 2 + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(spr).ellipse([pad, pad, pad + rw * 2, pad + rh * 2], fill=(0, 0, 0, alpha))
        _SPR[key] = spr.filter(ImageFilter.GaussianBlur(14))
    return _SPR[key]

def texture(kind, w=360, h=360, seed=7):
    """Procedural material tile (RGBA, opaque): metal/fabric/paper/wood/
    concrete/plastic/pcb/oil/candy/coffee/glass-dark."""
    key = ("tex", kind, w, h, seed)
    if key in _SPR: return _SPR[key]
    from PIL import Image
    import numpy as np
    rng = np.random.default_rng(seed + hash(kind) % 997)
    base = {"metal": (92, 94, 98), "fabric": (74, 62, 52), "paper": (216, 205, 182),
            "wood": (104, 74, 48), "concrete": (70, 70, 72), "plastic": (52, 52, 56),
            "pcb": (24, 74, 52), "oil": (30, 28, 24), "candy": (196, 120, 52),
            "coffee": (52, 30, 16), "glass": (26, 34, 42), "leather": (66, 48, 38)}[kind]
    arr = np.zeros((h, w, 4), np.float64)
    for i in range(3): arr[..., i] = base[i]
    noise = rng.standard_normal((h, w))
    if kind == "metal":  # brushed horizontal streaks + scratches
        streak = np.cumsum(rng.standard_normal((h, 1)) * 2.2, axis=0)
        arr[..., :3] += streak + noise[..., None] * 4
        for _ in range(26):
            y = rng.integers(0, h); x0 = rng.integers(0, w - 60); ln = rng.integers(20, 90)
            arr[y, x0:x0 + ln, :3] += rng.choice([-26, 30])
    elif kind == "fabric":  # weave
        yy, xx = np.mgrid[0:h, 0:w]
        arr[..., :3] += (((xx // 3 + yy // 3) % 2) * 10 - 5)[..., None] + noise[..., None] * 6
    elif kind == "paper":
        arr[..., :3] += noise[..., None] * 5
        for _ in range(40):
            y, x = rng.integers(0, h), rng.integers(0, w)
            arr[y, x:x + rng.integers(4, 18), :3] -= 14
    elif kind == "wood":
        yy, xx = np.mgrid[0:h, 0:w]
        grain = np.sin((yy + 14 * np.sin(xx / 47.0) + rng.standard_normal((h, w)) * 2) / 3.1) * 13
        arr[..., :3] += grain[..., None] + noise[..., None] * 4
    elif kind == "concrete":
        blotch = np.kron(rng.standard_normal((h // 24 + 1, w // 24 + 1)), np.ones((24, 24)))[:h, :w]
        arr[..., :3] += blotch[..., None] * 9 + noise[..., None] * 7
    elif kind == "plastic":
        arr[..., :3] += noise[..., None] * 3
    elif kind == "pcb":
        arr[..., :3] += noise[..., None] * 4
        for _ in range(46):  # traces with vias
            y, x = rng.integers(0, h), rng.integers(0, w)
            ln = rng.integers(30, 150)
            if rng.random() < 0.5: arr[y:y + 2, x:min(w, x + ln), :3] += (40, 70, 30)
            else: arr[y:min(h, y + ln), x:x + 2, :3] += (40, 70, 30)
            arr[max(0, y - 3):y + 3, max(0, x - 3):x + 3, :3] = (176, 148, 84)
    elif kind == "oil":
        yy, xx = np.mgrid[0:h, 0:w]
        sheen = np.sin((xx + yy) / 26.0) * 12 + np.sin(xx / 9.0) * 6
        arr[..., :3] += sheen[..., None] + noise[..., None] * 3
        arr[..., 2] += np.clip(np.sin((xx - yy) / 40.0), 0, 1) * 22  # iridescent hint
    elif kind == "candy":
        yy, xx = np.mgrid[0:h, 0:w]
        arr[..., :3] += (np.sin(xx / 15.0) * 16)[..., None] + noise[..., None] * 5
    elif kind == "coffee":
        yy, xx = np.mgrid[0:h, 0:w]
        arr[..., :3] += (np.sin(np.sqrt((xx - w / 2) ** 2 + (yy - h / 2) ** 2) / 7.0) * 8)[..., None]
    elif kind == "glass":
        yy, xx = np.mgrid[0:h, 0:w]
        arr[..., :3] += (np.clip(1 - np.abs(xx - yy * 0.6) / 130.0, 0, 1) * 34)[..., None]
    elif kind == "leather":
        cells = np.kron(rng.standard_normal((h // 9 + 1, w // 9 + 1)), np.ones((9, 9)))[:h, :w]
        arr[..., :3] += cells[..., None] * 8 + noise[..., None] * 5
    arr[..., 3] = 255
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    _SPR[key] = img
    return img

def textured(c: C, kind, x0, y0, x1, y1, r=14, tint=None, seed=7):
    """Fill rounded rect with material texture, bevel light top / shade bottom."""
    from PIL import Image, ImageDraw
    w, h = max(8, int(x1 - x0)), max(8, int(y1 - y0))
    tex = texture(kind, 360, 360, seed).resize((w, h), Image.BILINEAR)
    if tint:
        overlay = Image.new("RGBA", (w, h), (*tint, 70))
        tex.alpha_composite(overlay)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    tex.putalpha(mask)
    c.paste(tex, x0, y0)
    c.line([(x0 + r, y0 + 1.5), (x1 - r, y0 + 1.5)], fill=(255, 255, 255, 70), w=2)
    c.line([(x0 + r, y1 - 1.5), (x1 - r, y1 - 1.5)], fill=(0, 0, 0, 90), w=2)
    c.rrect(x0, y0, x1, y1, r, outline=(0, 0, 0, 120), w=1.5)

def gradient_rect(c: C, x0, y0, x1, y1, top, bottom, r=0, alpha=255):
    from PIL import Image, ImageDraw
    import numpy as np
    w, h = max(4, int(x1 - x0)), max(4, int(y1 - y0))
    key = ("grad", w, h, top, bottom, r, alpha)
    if key in _SPR:
        c.paste(_SPR[key], x0, y0); return
    grad = np.zeros((h, w, 4), np.uint8)
    for i in range(3):
        grad[..., i] = np.linspace(top[i], bottom[i], h).astype(np.uint8)[:, None]
    grad[..., 3] = alpha
    img = Image.fromarray(grad, "RGBA")
    if r:
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=min(r, w // 2, h // 2), fill=255)
        img.putalpha(mask.point(lambda v: int(v * alpha / 255)))
    _SPR[key] = img
    c.paste(img, x0, y0)

def glass_panel(c: C, x0, y0, x1, y1, r=16, tint=(140, 175, 205), a=46):
    c.rrect(x0, y0, x1, y1, r, fill=(*tint, a), outline=(255, 255, 255, 90), w=1.5)
    w = x1 - x0
    c.poly([(x0 + w * 0.08, y1), (x0 + w * 0.42, y0), (x0 + w * 0.62, y0), (x0 + w * 0.28, y1)],
           fill=(255, 255, 255, 13))
    c.poly([(x0 + w * 0.66, y1), (x0 + w * 0.86, y0), (x0 + w * 0.94, y0), (x0 + w * 0.74, y1)],
           fill=(255, 255, 255, 8))

def rivets(c: C, x0, y0, x1, y1, n=4, col=(150, 152, 156)):
    for i in range(n):
        x = x0 + (x1 - x0) * (i / max(1, n - 1)) if n > 1 else (x0 + x1) / 2
        for y in (y0, y1):
            c.circle(x, y, 4.5, fill=col, outline=(30, 30, 32, 160), w=1)
            c.circle(x - 1.4, y - 1.4, 1.6, fill=(235, 238, 240, 200))

def screws(c: C, pts, r=6):
    for x, y in pts:
        c.circle(x, y, r, fill=(158, 160, 164), outline=(28, 28, 30, 170), w=1.2)
        c.line([(x - r * 0.62, y), (x + r * 0.62, y)], fill=(52, 52, 56), w=2)
        c.circle(x - r * 0.3, y - r * 0.3, r * 0.22, fill=(240, 242, 244, 210))

def arrow(c: C, x0, y0, x1, y1, col=ACCENT, w=7, head=20):
    c.line([(x0, y0), (x1, y1)], fill=col, w=w)
    ang = math.atan2(y1 - y0, x1 - x0)
    for da in (2.65, -2.65):
        c.line([(x1, y1), (x1 + head * math.cos(ang + da), y1 + head * math.sin(ang + da))],
               fill=col, w=w)

def ring_pulse(c: C, cx, cy, t, col=ACCENT, rmax=150, period=1.6, w=4):
    for k in range(3):
        ph = ((t / period) + k / 3) % 1.0
        r = 18 + ph * rmax
        c.ell(cx - r, cy - r * 0.62, cx + r, cy + r * 0.62,
              outline=(*col, int(190 * (1 - ph))), w=w)

def steam(c: C, x, y, t, n=3, hgt=110, col=(225, 230, 235)):
    for i in range(n):
        ph = (t * 0.55 + i / n) % 1.0
        pts = []
        for j in range(9):
            yy = y - ph * hgt * 0.35 - j * hgt / 9
            xx = x + (i - (n - 1) / 2) * 26 + math.sin(j * 1.15 + t * 2.4 + i * 2.1) * (5 + j * 1.6)
            pts.append((xx, yy))
        c.line(pts, fill=(*col, int(95 * (1 - ph) * (0.4 + 0.6 * ph))), w=5)

def particles(c: C, t, seed=3, n=42, col=(255, 225, 180), area=(30, 240, 690, 1060)):
    rng = random.Random(seed)
    for i in range(n):
        bx = rng.uniform(area[0], area[2]); by = rng.uniform(area[1], area[3])
        depth = rng.uniform(0.35, 1.0); sp = rng.uniform(4, 15)
        x = bx + math.sin(t * 0.24 * depth + i * 1.7) * 16 * depth
        y = by - ((t * sp * depth + i * 37) % 180) + 90
        r = 1.1 + depth * 2.2
        a = int(26 + depth * 62 * (0.6 + 0.4 * math.sin(t * 1.7 + i)))
        c.circle(x, y, r, fill=(*col, a))

def hand(c: C, x, y, s=1.0, flip=1, skin=(196, 148, 116), alpha=1.0):
    """Stylised shaded hand, fingers up, for human scale. s~1 => ~150px tall."""
    cc = c.sub(alpha=alpha)
    shade = mix(skin, (90, 55, 38), 0.38); light = mix(skin, (255, 226, 196), 0.35)
    # wrist + palm with gradient-ish layers
    cc.rrect(x - 34 * s, y + 58 * s, x + 34 * s, y + 150 * s, 20 * s, fill=shade)
    cc.rrect(x - 40 * s, y - 6 * s, x + 40 * s, y + 92 * s, 30 * s, fill=skin)
    cc.rrect(x - 40 * s, y - 6 * s, x - 6 * s, y + 92 * s, 30 * s, fill=(*light, 90))
    fingers = [(-30, 74, 15), (-10, 92, 16), (11, 86, 16), (31, 62, 14)]
    for fx, fh, fw in fingers:
        fx = x + fx * s * flip
        cc.rrect(fx - fw * s / 2, y - fh * s, fx + fw * s / 2, y + 18 * s, fw * s / 2, fill=skin)
        cc.rrect(fx - fw * s / 2, y - fh * s, fx - fw * s / 6, y + 18 * s, fw * s / 3, fill=(*light, 80))
        cc.ell(fx - fw * s * 0.30, y - fh * s + 3 * s, fx + fw * s * 0.30, y - fh * s + 17 * s,
               fill=(232, 205, 190))
        cc.line([(fx - fw * s * 0.34, y - fh * s * 0.42), (fx + fw * s * 0.34, y - fh * s * 0.42)],
                fill=(*shade, 130), w=1.6 * s)
    # thumb
    tx = x + 46 * s * flip
    cc.poly([(x + 30 * s * flip, y + 66 * s), (tx + 12 * s * flip, y + 6 * s),
             (tx + 26 * s * flip, y + 16 * s), (x + 40 * s * flip, y + 84 * s)], fill=skin)
    cc.ell(tx + 2 * s * flip, y + 4 * s, tx + 20 * s * flip, y + 22 * s, fill=(232, 205, 190))
    # palm lines
    cc.arc(x - 30 * s, y + 18 * s, x + 26 * s, y + 76 * s, 300, 80, fill=(*shade, 120), w=1.8 * s)
    cc.line([(x - 26 * s, y + 44 * s), (x + 8 * s, y + 56 * s)], fill=(*shade, 110), w=1.6 * s)

def person(c: C, x, y, hgt=340, col=(58, 60, 68), rim=WARM, alpha=1.0, walk=0.0, coat=None):
    """Faceless figure with rim light, coat folds, walking leg swing."""
    cc = c.sub(alpha=alpha)
    coat = coat or col
    head_r = hgt * 0.075
    swing = math.sin(walk) * hgt * 0.055 if walk else 0
    # legs
    for sgn, sw in ((-1, swing), (1, -swing)):
        hip = (x + sgn * hgt * 0.045, y - hgt * 0.46)
        foot = (x + sgn * hgt * 0.075 + sw, y)
        knee = ((hip[0] + foot[0]) / 2 + sgn * 4, y - hgt * 0.24)
        cc.line([hip, knee, foot], fill=mix(col, (0, 0, 0), 0.25), w=hgt * 0.052)
        cc.line([foot, (foot[0] + hgt * 0.07, y)], fill=(24, 23, 24), w=hgt * 0.030)
    # torso coat (tapered) + folds + belt
    sh_y = y - hgt * 0.86; hip_y = y - hgt * 0.44
    cc.poly([(x - hgt * 0.115, sh_y), (x + hgt * 0.115, sh_y),
             (x + hgt * 0.145, hip_y), (x - hgt * 0.145, hip_y)], fill=coat)
    cc.poly([(x - hgt * 0.115, sh_y), (x - hgt * 0.02, sh_y),
             (x - hgt * 0.03, hip_y), (x - hgt * 0.145, hip_y)], fill=(*mix(coat, (255, 255, 255), 0.13), 120))
    for fx in (-0.07, 0.0, 0.07):
        cc.line([(x + fx * hgt, sh_y + hgt * 0.10), (x + fx * hgt * 1.25, hip_y - 4)],
                fill=(*mix(coat, (0, 0, 0), 0.35), 150), w=2.2)
    cc.rect(x - hgt * 0.145, hip_y - hgt * 0.035, x + hgt * 0.145, hip_y - hgt * 0.012,
            fill=mix(coat, (0, 0, 0), 0.4))
    # arms
    for sgn, sw in ((-1, -swing * 0.7), (1, swing * 0.7)):
        sh = (x + sgn * hgt * 0.115, sh_y + hgt * 0.03)
        el = (x + sgn * hgt * 0.165, y - hgt * 0.62)
        hd = (x + sgn * hgt * 0.145 + sw, y - hgt * 0.44)
        cc.line([sh, el, hd], fill=mix(coat, (0, 0, 0), 0.12), w=hgt * 0.046)
        cc.circle(hd[0], hd[1], hgt * 0.026, fill=(196, 148, 116))
    # head + hair + rim
    cy = sh_y - head_r * 0.92
    cc.circle(x, cy, head_r, fill=(202, 158, 126))
    cc.pieslice(x - head_r, cy - head_r, x + head_r, cy + head_r, 180, 355, fill=(44, 36, 30))
    cc.arc(x - head_r, cy - head_r, x + head_r, cy + head_r, 300, 55, fill=(*rim, 220), w=3)
    cc.line([(x + hgt * 0.115, sh_y), (x + hgt * 0.145, hip_y)], fill=(*rim, 170), w=3)

def label_chip(c: C, x, y, text, col=ACCENT):
    size = 25
    while c.textw(text, size, True) > 560 and size > 15: size -= 1
    tw = c.textw(text, size, True)
    c.rrect(x, y, x + tw + 34, y + 46, 10, fill=(14, 13, 12, 225), outline=col, w=2)
    c.circle(x + 17, y + 23, 5, fill=col)
    c.text(x + 30, y + 8, text, size, INK, True)
    return tw + 34

def hero_number(c: C, cx, y, text, p=1.0, col=INK, size=92):
    """Big count-up hero number with accent rule; numeric part counts up."""
    import re
    m = re.search(r"[\d,]+(?:\.\d+)?", text)
    shown = text
    if m and p < 1 and not ("," not in m.group(0) and m.group(0).isdigit()
                            and 1900 <= int(m.group(0)) <= 2099):
        raw = m.group(0).replace(",", "")
        try:
            val = float(raw) * ease(p)
            num = f"{val:,.0f}" if "." not in raw else f"{val:.1f}"
            shown = text[:m.start()] + num + text[m.end():]
        except ValueError:
            pass
    s = size
    while c.textw(shown, s, True) > 640 and s > 30: s -= 4
    tw = c.textw(shown, s, True)
    c.text(cx + 3, y + 4, shown, s, (0, 0, 0, 170), True, anchor="ma")
    c.text(cx, y, shown, s, col, True, anchor="ma")
    c.rect(cx - tw / 2, y + s + 14, cx - tw / 2 + tw * ease(p), y + s + 20, fill=ACCENT)

# ---------- themed set dressing: 3 depth layers + parallax + practicals ----------
def _bg_base(c, top, bottom):
    gradient_rect(c, -60, -60, 780, 1340, top, bottom)

def _floor(c, y=1052, col=(38, 34, 30), line_col=(255, 255, 255, 26)):
    gradient_rect(c, -60, y, 780, 1340, mix(col, (255, 255, 255), 0.06), mix(col, (0, 0, 0), 0.55))
    c.line([(-60, y), (780, y)], fill=(255, 255, 255, 44), w=2)
    for i in range(-6, 7):  # perspective boards/tiles
        x = 360 + i * 92
        c.line([(x, y), (360 + i * 190, 1340)], fill=line_col, w=2)
    for j in range(4):
        yy = y + 34 * (j + 1) ** 1.55
        c.line([(-60, yy), (780, yy)], fill=(0, 0, 0, 60), w=2)

def _windows(c, x0, y0, cols, rows, cw, ch, t, seed, lit=(255, 196, 110)):
    rng = random.Random(seed)
    for i in range(cols):
        for j in range(rows):
            on = rng.random() < 0.42
            flick = 0.82 + 0.18 * math.sin(t * rng.uniform(0.4, 1.6) + rng.uniform(0, 9))
            col = (*mix(lit, (120, 80, 40), 1 - flick), 205) if on else (30, 38, 52, 190)
            c.rect(x0 + i * cw + 3, y0 + j * ch + 3, x0 + (i + 1) * cw - 3, y0 + (j + 1) * ch - 3, fill=col)

def bg_night_city(c, t, cam):
    _bg_base(c, (10, 14, 24), (22, 20, 22))
    rng = random.Random(11)
    for i in range(90):  # stars, far parallax
        x = rng.uniform(0, 720) + cam * 0.15; y = rng.uniform(150, 560)
        c.circle(x, y, rng.uniform(0.8, 2.0), fill=(220, 232, 255, int(70 + 60 * math.sin(t + i))))
    c.circle(612 + cam * 0.2, 300, 34, fill=(226, 232, 238, 235))  # moon + glow
    c.paste(glow_sprite((190, 210, 240), 120, 52), 612 - 120 + cam * 0.2, 180)
    c.circle(598 + cam * 0.2, 290, 7, fill=(196, 204, 212, 160))
    c.circle(626 + cam * 0.2, 314, 5, fill=(196, 204, 212, 140))
    for layer, (base_y, col, par, seed) in enumerate([
            (1010, (16, 20, 30), 0.35, 21), (1060, (22, 24, 32), 0.6, 22)]):
        rng = random.Random(seed); x = -70 + cam * par
        while x < 760:
            bw = rng.uniform(64, 128); bh = rng.uniform(240, 520)
            c.rect(x, base_y - bh, x + bw, base_y, fill=col)
            c.rect(x, base_y - bh, x + bw, base_y - bh + 5, fill=mix(col, (255, 255, 255), 0.16))
            _windows(c, x + 6, base_y - bh + 16, max(2, int(bw // 24)), max(3, int(bh // 42)),
                     24, 42, t, seed * 100 + int(x))
            if rng.random() < 0.5:  # rooftop antenna + blinking beacon
                ax = x + bw / 2
                c.line([(ax, base_y - bh), (ax, base_y - bh - 42)], fill=(70, 78, 92), w=3)
                if math.sin(t * 2.4 + x) > 0.2:
                    c.circle(ax, base_y - bh - 46, 4, fill=(232, 84, 70, 235))
            x += bw + rng.uniform(4, 20)
    _floor(c, 1052, (30, 30, 34))
    # wet road sheen + lane dashes receding
    for i in range(6):
        yy = 1075 + i * 42; ww = 10 + i * 9
        c.rrect(360 - ww / 2 + cam * 0.8, yy, 360 + ww / 2 + cam * 0.8, yy + 16 + i * 3, 4,
                fill=(232, 222, 190, 66))
    for sx in (86, 634):  # street lamps, practical light
        x = sx + cam * 0.9
        c.line([(x, 1052), (x, 760)], fill=(52, 54, 58), w=7)
        c.line([(x, 760), (x + (44 if sx < 360 else -44), 742)], fill=(52, 54, 58), w=6)
        lx = x + (48 if sx < 360 else -48)
        c.paste(glow_sprite((255, 196, 110), 130, 96), lx - 130, 742 - 130)
        c.circle(lx, 742, 10, fill=(255, 224, 160))
        c.ell(lx - 34, 1046, lx + 34, 1064, fill=(255, 196, 110, 40))  # pool of light
    particles(c, t, seed=5, n=30, col=(190, 210, 240))

def bg_lab_warm(c, t, cam):
    _bg_base(c, (26, 21, 17), (18, 15, 13))
    # window with blinds + light shafts (left, far)
    wx = 36 + cam * 0.3
    c.rrect(wx, 268, wx + 196, 640, 8, fill=(58, 52, 44), outline=(96, 84, 66), w=4)
    for i in range(11):
        yy = 288 + i * 32
        c.rect(wx + 10, yy, wx + 186, yy + 15, fill=mix((196, 168, 118), (90, 72, 48), i / 11))
    c.poly([(wx + 196, 320), (560 + cam * 0.3, 560), (560 + cam * 0.3, 760), (wx + 196, 560)],
           fill=(255, 205, 130, 20))
    # shelves with bottles/boxes (right, mid)
    sx = 512 + cam * 0.55
    for si, sy in enumerate((330, 470, 610)):
        c.rect(sx - 8, sy + 92, sx + 196, sy + 104, fill=(74, 56, 38))
        c.rect(sx - 8, sy + 92, sx + 196, sy + 97, fill=(128, 98, 64))
        rng = random.Random(40 + si)
        x = sx
        while x < sx + 168:
            bw = rng.uniform(20, 38); bh = rng.uniform(44, 88)
            col = rng.choice([(96, 110, 96), (128, 96, 62), (86, 92, 112), (140, 120, 84), (104, 78, 70)])
            c.rrect(x, sy + 92 - bh, x + bw, sy + 92, 4, fill=col)
            c.rect(x + 3, sy + 92 - bh + 10, x + bw - 3, sy + 92 - bh + 26, fill=(226, 216, 192, 190))
            c.rect(x + bw * 0.3, sy + 84 - bh, x + bw * 0.7, sy + 92 - bh, fill=mix(col, (0, 0, 0), 0.3))
            x += bw + rng.uniform(4, 12)
    # pegboard with tools (centre-far)
    px = 268 + cam * 0.4
    c.rrect(px, 300, px + 190, 560, 8, fill=(52, 42, 32), outline=(92, 74, 52), w=3)
    for i in range(7):
        for j in range(9):
            c.circle(px + 18 + i * 26, 322 + j * 27, 2.2, fill=(20, 16, 12, 200))
    for i, (tx, ln) in enumerate([(300, 120), (344, 92), (388, 132), (424, 84)]):
        tx += cam * 0.4
        c.line([(tx, 340), (tx, 340 + ln)], fill=(150, 152, 156), w=6)
        c.circle(tx, 336, 9, outline=(150, 152, 156), w=5)
        c.rrect(tx - 7, 340 + ln, tx + 7, 340 + ln + 34, 6, fill=(150, 64, 44))
    # hanging lamp practical
    lx = 360 + cam * 0.7
    c.line([(lx, 150), (lx, 252)], fill=(40, 38, 36), w=4)
    c.poly([(lx - 58, 300), (lx + 58, 300), (lx + 26, 250), (lx - 26, 250)], fill=(44, 46, 50))
    c.paste(glow_sprite((255, 198, 112), 170, 105), lx - 170, 300 - 140)
    c.ell(lx - 30, 292, lx + 30, 308, fill=(255, 226, 164))
    _floor(c, 1052, (44, 36, 28))
    # bench edge + scattered papers/cable (foreground dressing)
    textured(c, "wood", -40, 1036, 760, 1096, r=6, seed=9)
    for i, (pxx, rot) in enumerate([(70, -6), (560, 8), (640, -3)]):
        c.rrect(pxx + cam, 1096 + i * 8, pxx + 118 + cam, 1160 + i * 8, 3, fill=(214, 204, 182, 215))
        for j in range(4):
            c.line([(pxx + 12 + cam, 1112 + i * 8 + j * 11), (pxx + 96 + cam, 1112 + i * 8 + j * 11)],
                   fill=(120, 112, 96, 170), w=2)
    pts = [(40 + cam, 1180 + 26 * math.sin(i / 2.2 + t * 0.4)) for i in range(16)]
    c.line([(40 + i * 44 + cam, 1180 + 24 * math.sin(i / 2.2)) for i in range(16)],
           fill=(26, 25, 26), w=7)
    particles(c, t, seed=6, n=46)

def bg_corridor(c, t, cam):
    _bg_base(c, (20, 22, 26), (16, 15, 15))
    # receding corridor: ceiling/floor perspective + doors both sides
    vx, vy = 360 + cam * 0.3, 620
    c.poly([(-60, 210), (780, 210), (vx + 130, vy - 190), (vx - 130, vy - 190)], fill=(34, 36, 42))
    for i in range(5):  # ceiling light panels receding, flicker one
        p = i / 5; yy = 240 + p * 190; ww = 210 * (1 - p * 0.72)
        flick = 0.55 if (i == 2 and math.sin(t * 23) > 0.86) else 1.0
        c.rrect(vx - ww / 2, yy, vx + ww / 2, yy + 16 * (1 - p * 0.5), 5,
                fill=(*mix((170, 182, 192), (70, 76, 84), 1 - flick), 190))
        if i < 3: c.paste(glow_sprite((205, 220, 235), 120, 40), vx - 120, yy - 90)
    for side in (-1, 1):
        for i in range(4):
            p = i / 4
            x_edge = vx + side * (150 + p * 330)
            dw = 56 + p * 120; top = vy - 170 + p * 60; bot = vy + 190 + p * 300
            x0 = x_edge if side > 0 else x_edge - dw
            c.poly([(x0, top), (x0 + dw, top - p * 26), (x0 + dw, bot), (x0, bot - p * 40)],
                   fill=mix((66, 58, 48), (30, 28, 26), 1 - p), outline=(18, 17, 16, 160), w=2)
            # door window with light + handle + number plate
            c.rrect(x0 + dw * 0.18, top + 40, x0 + dw * 0.82, top + 40 + (bot - top) * 0.24, 5,
                    fill=(255, 206, 128, int(90 + 110 * p)) if i % 2 == 0 else (36, 44, 56, 220))
            c.circle(x0 + dw * (0.86 if side < 0 else 0.14), (top + bot) / 2, 5 + p * 4,
                     fill=(170, 172, 176))
            c.rrect(x0 + dw * 0.34, top + 14, x0 + dw * 0.66, top + 34, 3, fill=(214, 208, 192, 220))
    # notice board + posters (abstract, no fake text)
    bx = 66 + cam * 0.6
    c.rrect(bx, 470, bx + 150, 660, 8, fill=(88, 68, 46), outline=(130, 102, 64), w=4)
    rng = random.Random(31)
    for i in range(8):
        px = bx + 12 + (i % 3) * 46; py = 486 + (i // 3) * 58
        c.rrect(px, py, px + 38, py + 48, 2, fill=rng.choice([(222, 214, 194), (196, 208, 220), (226, 200, 170)]))
        c.circle(px + 19, py + 6, 3.4, fill=(198, 70, 56))
        for j in range(3):
            c.line([(px + 6, py + 16 + j * 9), (px + 32, py + 16 + j * 9)], fill=(130, 124, 110, 180), w=2)
    _floor(c, 1052, (40, 42, 46))
    # pipes along ceiling corner
    for k in range(3):
        c.line([(-40, 252 + k * 18), (vx - 120, vy - 176 + k * 12)], fill=(96, 100, 106), w=7 - k)
        c.line([(760, 252 + k * 18), (vx + 120, vy - 176 + k * 12)], fill=(96, 100, 106), w=7 - k)
    particles(c, t, seed=8, n=34, col=(205, 220, 235))

def bg_factory(c, t, cam):
    _bg_base(c, (24, 26, 28), (17, 16, 15))
    # high industrial windows, cool daylight shafts
    for i in range(4):
        x = 30 + i * 176 + cam * 0.3
        c.rrect(x, 262, x + 150, 500, 6, fill=(96, 118, 132, 190), outline=(52, 56, 60), w=5)
        for j in range(3):
            c.line([(x + 38 + j * 38, 262), (x + 38 + j * 38, 500)], fill=(52, 56, 60), w=4)
        for j in range(3):
            c.line([(x, 322 + j * 60), (x + 150, 322 + j * 60)], fill=(52, 56, 60), w=4)
        c.poly([(x, 500), (x + 150, 500), (x + 250, 900), (x + 60, 900)], fill=(190, 215, 230, 14))
    # robotic arm silhouette (mid, animated)
    bx, by = 596 + cam * 0.6, 1010
    a1 = -0.9 + 0.16 * math.sin(t * 0.7); a2 = 0.7 + 0.22 * math.sin(t * 0.7 + 1.2)
    j1 = (bx + 190 * math.cos(a1), by - 120 + 190 * math.sin(a1))
    j2 = (j1[0] + 150 * math.cos(a1 + a2), j1[1] + 150 * math.sin(a1 + a2))
    c.rrect(bx - 52, by - 120, bx + 52, by, 12, fill=(52, 54, 58), outline=(24, 24, 26), w=3)
    c.line([(bx, by - 110), j1], fill=(196, 132, 52), w=34)
    c.line([j1, j2], fill=(176, 116, 46), w=26)
    for jx, jy, r in [(bx, by - 110, 30), (j1[0], j1[1], 24), (j2[0], j2[1], 17)]:
        c.circle(jx, jy, r, fill=(62, 64, 68), outline=(26, 26, 28), w=3)
        c.circle(jx, jy, r * 0.38, fill=(150, 152, 156))
    for sgn in (-1, 1):  # gripper
        c.line([j2, (j2[0] + sgn * 22, j2[1] + 42)], fill=(120, 122, 126), w=8)
    if math.sin(t * 3.2) > 0:
        c.circle(bx, by - 138, 6, fill=(240, 170, 60))
    # crates + barrels left
    for i, (cx, cy, s) in enumerate([(96, 980, 118), (96, 866, 104), (208, 992, 92)]):
        x = cx + cam * 0.75
        textured(c, "wood", x - s / 2, cy - s / 2, x + s / 2, cy + s / 2, r=6, seed=12 + i)
        c.line([(x - s / 2, cy - s / 2), (x + s / 2, cy + s / 2)], fill=(70, 48, 28, 170), w=7)
        c.line([(x + s / 2, cy - s / 2), (x - s / 2, cy + s / 2)], fill=(70, 48, 28, 170), w=7)
    for i, bx2 in enumerate((300, 356)):
        x = bx2 + cam * 0.75
        gradient_rect(c, x - 26, 920, x + 26, 1046, (86, 96, 104), (44, 50, 56), r=10)
        for yy in (952, 992, 1028):
            c.line([(x - 26, yy), (x + 26, yy)], fill=(28, 32, 36, 170), w=4)
        c.ell(x - 26, 912, x + 26, 932, fill=(120, 132, 142))
    # hanging lamps
    for lx in (150, 360, 570):
        x = lx + cam * 0.65
        c.line([(x, 180), (x, 268)], fill=(38, 38, 40), w=4)
        c.poly([(x - 52, 312), (x + 52, 312), (x + 24, 266), (x - 24, 266)], fill=(46, 48, 52))
        c.paste(glow_sprite((255, 210, 140), 140, 74), x - 140, 312 - 118)
        c.ell(x - 26, 304, x + 26, 318, fill=(255, 230, 176))
    _floor(c, 1052, (42, 42, 44))
    # safety stripes foreground
    for i in range(10):
        x = -30 + i * 82 + (cam % 82)
        c.poly([(x, 1216), (x + 42, 1216), (x + 20, 1280), (x - 22, 1280)],
               fill=(206, 164, 52, 120) if i % 2 == 0 else (30, 30, 32, 120))
    particles(c, t, seed=9, n=38, col=(215, 225, 230))

BACKGROUNDS = {"night_city": bg_night_city, "lab_warm": bg_lab_warm,
               "corridor": bg_corridor, "factory": bg_factory}

# ---------- anchor building blocks (materials, anatomy, micro-motion) ----------
def qr_modules(c, x, y, size, seed=42, lift=0.0, dark=(22, 22, 24), paper=(238, 236, 230)):
    """Schematic QR (not scannable): raised tiles, finder squares, sheen."""
    c.rrect(x - 14, y - 14, x + size + 14, y + size + 14, 16, fill=paper,
            outline=(160, 156, 146), w=2)
    n = 21; cell = size / n
    rng = random.Random(seed)
    grid = [[rng.random() < 0.46 for _ in range(n)] for _ in range(n)]
    def finder(fx, fy):
        for i in range(7):
            for j in range(7):
                grid[fy + j][fx + i] = (i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4))
    finder(0, 0); finder(n - 7, 0); finder(0, n - 7)
    for j in range(n):
        for i in range(n):
            if not grid[j][i]: continue
            raise_ = lift * ((i * 7 + j * 13) % 5) * 2.2
            mx, my = x + i * cell, y + j * cell - raise_
            if raise_ > 1:
                c.rect(mx + 2, my + raise_ + 2, mx + cell - 1, my + cell + raise_ - 1,
                       fill=(0, 0, 0, 70))
            c.rrect(mx + 0.8, my + 0.8, mx + cell - 0.8, my + cell - 0.8, 2.5, fill=dark)
            c.line([(mx + 2, my + 2), (mx + cell - 3, my + 2)], fill=(255, 255, 255, 52), w=1.4)
    c.poly([(x, y + size), (x + size * 0.4, y), (x + size * 0.58, y), (x + size * 0.18, y + size)],
           fill=(255, 255, 255, 22))

def barcode(c, x, y, w, h, seed=5, fill_frac=1.0, col=(30, 30, 32)):
    rng = random.Random(seed); cx = x
    c.rrect(x - 16, y - 14, x + w + 16, y + h + 34, 10, fill=(238, 236, 228),
            outline=(164, 160, 150), w=2)
    while cx < x + w * fill_frac:
        bw = rng.choice([3, 5, 8, 12, 17])
        if rng.random() < 0.72:
            c.rect(cx, y, cx + bw, y + h, fill=col)
            c.line([(cx + 1, y), (cx + 1, y + h)], fill=(255, 255, 255, 46), w=1.4)
        cx += bw + rng.choice([3, 5, 8])
    for i in range(12):
        c.text(x + 8 + i * (w - 16) / 11, y + h + 6, str((seed + i * 7) % 10), 19,
               (70, 68, 64), False, anchor="ma")

def phone_draw(c, t, x=205, y=430, w=310, h=560, screen="map", dot=(0.5, 0.46),
               ghost=None, layers=0.0):
    """Glass phone: metal frame, reflections, map streets, pulsing blue dot.
    layers>0 explodes screen / PCB / battery / antenna apart."""
    cx = x + w / 2
    c.paste(shadow_sprite(190, 40, 165), cx - 230, y + h - 6)
    if layers > 0.02:  # exploded anatomy behind
        for i, (lab, col) in enumerate([("ANTENNA", (120, 140, 160)), ("PCB", (30, 96, 64)),
                                        ("BATTERY", (70, 72, 80))]):
            off = layers * (54 + i * 58)
            lx0, ly0 = x - off, y + 26 + i * 14
            if lab == "PCB":
                textured(c, "pcb", lx0, ly0, lx0 + w * 0.82, ly0 + h * 0.86, r=26, seed=17)
                for j in range(5):
                    c.rrect(lx0 + 26 + j * 40, ly0 + 60 + (j % 3) * 90, lx0 + 56 + j * 40,
                            ly0 + 92 + (j % 3) * 90, 5, fill=(26, 26, 30), outline=(150, 152, 156), w=1.5)
                c.circle(lx0 + w * 0.62, ly0 + 120, 30, fill=(44, 46, 52), outline=ACCENT, w=3)
                c.text(lx0 + w * 0.62, ly0 + 108, "GPS", 24, INK, True, anchor="ma")
            elif lab == "BATTERY":
                textured(c, "plastic", lx0, ly0, lx0 + w * 0.82, ly0 + h * 0.86, r=26, seed=18)
                c.rrect(lx0 + 30, ly0 + 90, lx0 + w * 0.82 - 30, ly0 + 300, 12,
                        fill=(96, 100, 108), outline=(40, 42, 46), w=2)
                c.text(lx0 + w * 0.41, ly0 + 180, "Li-ion", 30, (30, 32, 36), True, anchor="ma")
            else:
                c.rrect(lx0, ly0, lx0 + w * 0.82, ly0 + h * 0.86, 26, fill=(30, 34, 42, 200),
                        outline=col, w=3)
                for j in range(4):
                    c.arc(lx0 + 40 + j * 8, ly0 + 40 + j * 8, lx0 + 170 - j * 8, ly0 + 170 - j * 8,
                          200, 340, fill=(*ACCENT, 220 - j * 40), w=4)
            c.text(lx0 + 16, ly0 + h * 0.86 - 40, lab, 21, INK, True)
    # frame + glass
    gradient_rect(c, x, y, x + w, y + h, (96, 100, 108), (40, 42, 48), r=44)
    c.rrect(x, y, x + w, y + h, 44, outline=(190, 196, 204, 190), w=3)
    sx, sy, sw, sh = x + 13, y + 13, w - 26, h - 26
    if screen == "map":
        gradient_rect(c, sx, sy, sx + sw, sy + sh, (34, 44, 40), (24, 32, 30), r=34)
        rng = random.Random(23)
        for i in range(9):  # city blocks
            for j in range(13):
                bx, by = sx + 12 + i * (sw - 24) / 9, sy + 14 + j * (sh - 28) / 13
                bw, bh = (sw - 24) / 9 - 7, (sh - 28) / 13 - 7
                c.rrect(bx, by, bx + bw, by + bh, 4,
                        fill=rng.choice([(44, 56, 50), (50, 58, 52), (40, 52, 54), (56, 58, 50)]))
        for i in range(5):  # roads
            yy = sy + sh * (0.14 + i * 0.19)
            c.line([(sx, yy), (sx + sw, yy - 26)], fill=(196, 188, 158, 210), w=7)
            c.line([(sx, yy), (sx + sw, yy - 26)], fill=(250, 246, 226, 200), w=2)
        for i in range(4):
            xx = sx + sw * (0.16 + i * 0.24)
            c.line([(xx, sy), (xx - 30, sy + sh)], fill=(188, 180, 152, 200), w=6)
        # river
        pts = [(sx + sw * (0.78 + 0.10 * math.sin(j / 2.4)), sy + j * sh / 12) for j in range(13)]
        c.line(pts, fill=(52, 96, 128, 220), w=17)
        c.line(pts, fill=(96, 150, 188, 160), w=5)
        # route line to dot
        dx, dy = sx + sw * dot[0], sy + sh * dot[1]
        c.line([(sx + 34, sy + sh - 60), (sx + sw * 0.34, sy + sh * 0.72),
                (dx - 44, dy + 66), (dx, dy)], fill=(*ACCENT, 235), w=6)
        if ghost:
            gx, gy = sx + sw * ghost[0], sy + sh * ghost[1]
            c.line([(dx, dy), (gx, gy)], fill=(232, 110, 90, 200), w=3)
            c.circle(gx, gy, 15, fill=(232, 110, 90, 130), outline=(255, 190, 170), w=3)
            c.text(gx, gy - 52, "?", 40, (255, 190, 170), True, anchor="ma")
        ring_pulse(c, dx, dy, t, col=(96, 168, 240), rmax=64, period=1.5, w=4)
        c.circle(dx, dy, 25, fill=(255, 255, 255, 235))
        c.circle(dx, dy, 18, fill=(52, 132, 246))
        c.circle(dx - 6, dy - 7, 6, fill=(190, 222, 255, 230))
        # map UI chrome
        c.rrect(sx + 16, sy + 16, sx + sw - 16, sy + 62, 22, fill=(18, 20, 22, 215))
        c.circle(sx + 42, sy + 39, 9, outline=MUTED, w=3)
        c.line([(sx + 48, sy + 45), (sx + 58, sy + 55)], fill=MUTED, w=3)
        c.text(sx + 70, sy + 26, "Search here", 24, MUTED)
        c.circle(sx + sw - 44, sy + sh - 52, 27, fill=(24, 26, 30, 230), outline=(150, 156, 164), w=2)
        c.poly([(sx + sw - 44, sy + sh - 66), (sx + sw - 32, sy + sh - 42),
                (sx + sw - 44, sy + sh - 50), (sx + sw - 56, sy + sh - 42)], fill=(120, 190, 250))
    elif screen == "scan":
        gradient_rect(c, sx, sy, sx + sw, sy + sh, (26, 28, 32), (18, 19, 22), r=34)
        qr_modules(c, sx + 42, sy + 120, sw - 84, seed=77)
        yy = sy + 110 + (0.5 + 0.5 * math.sin(t * 2.6)) * (sw - 60)
        c.line([(sx + 26, yy), (sx + sw - 26, yy)], fill=(*ACCENT, 240), w=5)
        c.paste(glow_sprite((255, 170, 80), 90, 60), cx - 90, yy - 90)
        for fx, fy, dxn, dyn in [(sx + 24, sy + 96, 1, 1), (sx + sw - 24, sy + 96, -1, 1),
                                 (sx + 24, sy + 96 + sw - 36, 1, -1), (sx + sw - 24, sy + 96 + sw - 36, -1, -1)]:
            c.line([(fx, fy), (fx + dxn * 44, fy)], fill=INK, w=6)
            c.line([(fx, fy), (fx, fy + dyn * 44)], fill=INK, w=6)
        c.text(cx, sy + sh - 96, "Point at a code", 27, INK, True, anchor="ma")
    elif screen == "destination":
        gradient_rect(c, sx, sy, sx + sw, sy + sh, (30, 32, 38), (20, 21, 26), r=34)
        c.rrect(sx + 22, sy + 90, sx + sw - 22, sy + 330, 18, fill=(240, 238, 232))
        c.circle(sx + 62, sy + 140, 22, fill=ACCENT)
        c.text(sx + 62, sy + 124, "!", 34, (24, 18, 10), True, anchor="ma")
        c.text(sx + 98, sy + 118, "Open link?", 31, (28, 28, 30), True)
        c.rrect(sx + 42, sy + 186, sx + sw - 42, sy + 246, 10, fill=(226, 222, 210))
        c.text(cx, sy + 198, "example-menu.site", 26, (44, 62, 96), True, anchor="ma")
        c.text(cx, sy + 256, "Check this destination", 23, (96, 92, 84), False, anchor="ma")
        c.rrect(sx + 42, sy + 360, sx + sw - 42, sy + 428, 14, fill=ACCENT)
        c.text(cx, sy + 376, "Open", 30, (26, 18, 8), True, anchor="ma")
        c.rrect(sx + 42, sy + 444, sx + sw - 42, sy + 512, 14, fill=(52, 54, 60))
        c.text(cx, sy + 460, "Cancel", 30, INK, True, anchor="ma")
    # notch, buttons, glass reflection, fingerprint smudges
    c.rrect(cx - 52, y + 13, cx + 52, y + 40, 13, fill=(10, 10, 12))
    c.circle(cx + 30, y + 26, 6, fill=(36, 52, 78))
    c.circle(cx + 30, y + 26, 2.6, fill=(120, 170, 230))
    for by, bh in [(150, 64), (232, 44), (292, 44)]:
        c.rrect(x + w - 3, y + by, x + w + 5, y + by + bh, 4, fill=(120, 126, 134))
    glass_panel(c, sx, sy, sx + sw, sy + sh, r=34, a=0)
    rng = random.Random(4)
    for i in range(7):
        fx, fy = sx + rng.uniform(30, sw - 30), sy + rng.uniform(90, sh - 60)
        c.ell(fx - 13, fy - 19, fx + 13, fy + 19, outline=(255, 255, 255, 26), w=2)
    return cx, y

def satellite_draw(c, t, cx=360, cy=640, s=1.0, open_p=0.0, clock=False):
    """Detailed satellite: gold foil body, solar wings, dish, anatomy."""
    bob = math.sin(t * 0.9) * 7
    cy += bob
    c.paste(glow_sprite((255, 200, 120), 190, 46), cx - 190, cy - 190)
    # solar wings (behind body), cell grid + frame + hinge
    for sgn in (-1, 1):
        wx0 = cx + sgn * 92 * s; wx1 = cx + sgn * 318 * s
        wy0, wy1 = cy - 92 * s, cy + 92 * s
        lo, hi = min(wx0, wx1), max(wx0, wx1)
        gradient_rect(c, lo, wy0, hi, wy1, (34, 58, 104), (18, 32, 64), r=10)
        for i in range(6):
            xx = lo + (hi - lo) * i / 6
            c.line([(xx, wy0 + 4), (xx, wy1 - 4)], fill=(110, 150, 205, 170), w=2)
        for j in range(5):
            yy = wy0 + (wy1 - wy0) * j / 5
            c.line([(lo + 4, yy), (hi - 4, yy)], fill=(110, 150, 205, 150), w=2)
        rng = random.Random(60 + sgn)
        for i in range(14):  # cell glints
            gx, gy = rng.uniform(lo + 8, hi - 8), rng.uniform(wy0 + 8, wy1 - 8)
            c.rect(gx, gy, gx + 16, gy + 9, fill=(170, 205, 245, int(40 + 60 * abs(math.sin(t + i)))))
        c.rrect(lo, wy0, hi, wy1, 10, outline=(150, 164, 184), w=3)
        c.line([(cx + sgn * 62 * s, cy), (wx0, cy)], fill=(140, 144, 150), w=11 * s)
        c.circle(wx0, cy, 13 * s, fill=(96, 100, 106), outline=(40, 42, 46), w=2)
    # body: gold MLI foil texture + panels
    bw, bh = 196 * s, 252 * s
    textured(c, "oil", cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, r=22,
             tint=(196, 138, 44), seed=21)
    for i in range(4):
        yy = cy - bh / 2 + bh * (i + 1) / 4
        c.line([(cx - bw / 2 + 8, yy), (cx + bw / 2 - 8, yy)], fill=(90, 62, 24, 170), w=3)
    c.line([(cx, cy - bh / 2 + 8), (cx, cy + bh / 2 - 8)], fill=(90, 62, 24, 150), w=3)
    screws(c, [(cx - bw / 2 + 18, cy - bh / 2 + 18), (cx + bw / 2 - 18, cy - bh / 2 + 18),
               (cx - bw / 2 + 18, cy + bh / 2 - 18), (cx + bw / 2 - 18, cy + bh / 2 - 18)], r=6 * s)
    # dish + feed arm on top
    c.ell(cx - 74 * s, cy - bh / 2 - 66 * s, cx + 74 * s, cy - bh / 2 + 6 * s,
          fill=(206, 210, 214), outline=(110, 114, 120), w=3)
    c.ell(cx - 56 * s, cy - bh / 2 - 54 * s, cx + 56 * s, cy - bh / 2 - 2 * s, fill=(168, 174, 182))
    c.line([(cx, cy - bh / 2 - 30 * s), (cx, cy - bh / 2 - 78 * s)], fill=(120, 124, 130), w=6 * s)
    c.circle(cx, cy - bh / 2 - 84 * s, 11 * s, fill=ACCENT if math.sin(t * 4) > 0 else (150, 96, 44))
    # antenna helix below + signal cone
    for i in range(4):
        yy = cy + bh / 2 + 16 * s + i * 20 * s
        c.ell(cx - (16 + i * 9) * s, yy, cx + (16 + i * 9) * s, yy + 15 * s,
              outline=(*ACCENT, 220 - i * 42), w=3.4)
    if open_p > 0.02:  # front panel swings open: atomic clock anatomy
        px = cx - bw / 2 - open_p * 118 * s
        textured(c, "metal", px, cy - bh / 2 + 12, px + bw * 0.92, cy + bh / 2 - 12, r=18, seed=22)
        c.text(px + bw * 0.46, cy - 16, "GPS", 34 * s, (44, 46, 50), True, anchor="ma")
        # interior cavity
        c.rrect(cx - bw / 2 + 14, cy - bh / 2 + 16, cx + bw / 2 - 14, cy + bh / 2 - 16, 16,
                fill=(24, 22, 20), outline=ACCENT, w=3)
        clock_draw(c, t, cx, cy - 26 * s, 74 * s)
        for i in range(3):  # coils / batteries / cables
            yy = cy + 66 * s + i * 30 * s
            c.rrect(cx - 72 * s, yy, cx + 72 * s, yy + 20 * s, 8,
                    fill=[(150, 96, 44), (64, 68, 76), (96, 60, 40)][i], outline=(20, 18, 16), w=2)
            for j in range(7):
                xx = cx - 62 * s + j * 20 * s
                c.line([(xx, yy + 2), (xx, yy + 18 * s)], fill=(0, 0, 0, 90), w=2.4)
        pts = [(cx - 70 * s + i * 18 * s, cy + 52 * s + 12 * math.sin(i * 1.4 + t * 2)) for i in range(9)]
        c.line(pts, fill=(198, 84, 60), w=4)
        c.text(cx, cy + bh / 2 - 44 * s, "ATOMIC CLOCK", 21 * s, ACCENT, True, anchor="ma")
    elif clock:
        clock_draw(c, t, cx, cy, 66 * s)
    else:
        c.rrect(cx - 58 * s, cy - 40 * s, cx + 58 * s, cy + 40 * s, 12,
                fill=(30, 30, 34, 215), outline=(190, 150, 90), w=2.5)
        c.text(cx, cy - 26 * s, "GPS", 38 * s, INK, True, anchor="ma")
        for i in range(4):
            on = math.sin(t * 3 + i * 1.6) > -0.2
            c.circle(cx - 36 * s + i * 24 * s, cy + 20 * s, 6 * s,
                     fill=(110, 220, 140) if on else (60, 80, 66))
    # rim light right edge
    c.line([(cx + bw / 2 - 3, cy - bh / 2 + 20), (cx + bw / 2 - 3, cy + bh / 2 - 20)],
           fill=(255, 214, 150, 190), w=4)

def clock_draw(c, t, cx, cy, r=110, accent_hands=True):
    c.circle(cx + 7, cy + 10, r, fill=(0, 0, 0, 110))
    gradient_rect(c, cx - r, cy - r, cx + r, cy + r, (226, 220, 204), (176, 168, 148), r=int(r))
    c.circle(cx, cy, r, outline=(96, 90, 78), w=5)
    c.circle(cx, cy, r * 0.86, outline=(140, 132, 112, 160), w=2)
    for i in range(60):
        a = i / 60 * math.tau
        r0 = r * (0.76 if i % 5 == 0 else 0.82)
        c.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                (cx + r * 0.88 * math.cos(a), cy + r * 0.88 * math.sin(a))],
               fill=(66, 62, 54), w=3.4 if i % 5 == 0 else 1.6)
    for i, lab in enumerate(["12", "3", "6", "9"]):
        a = -math.pi / 2 + i * math.pi / 2
        c.text(cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a) - r * 0.11,
               lab, r * 0.24, (52, 50, 46), True, anchor="ma")
    # visible gears (anatomy) lower half
    for gx, gy, gr, sp in [(cx - r * 0.34, cy + r * 0.36, r * 0.20, 1.4),
                           (cx + r * 0.30, cy + r * 0.42, r * 0.15, -2.0)]:
        rot = t * sp
        for i in range(9):
            a = rot + i / 9 * math.tau
            c.line([(gx + gr * 0.72 * math.cos(a), gy + gr * 0.72 * math.sin(a)),
                    (gx + gr * math.cos(a), gy + gr * math.sin(a))], fill=(150, 116, 62), w=5)
        c.circle(gx, gy, gr * 0.74, fill=(178, 140, 78), outline=(110, 84, 44), w=2.5)
        c.circle(gx, gy, gr * 0.22, fill=(90, 68, 36))
    ha = -math.pi / 2 + (t * 0.11) % math.tau
    ma = -math.pi / 2 + (t * 0.9) % math.tau
    sa = -math.pi / 2 + (t * 6.28) % math.tau
    c.line([(cx, cy), (cx + r * 0.46 * math.cos(ha), cy + r * 0.46 * math.sin(ha))], fill=(40, 38, 36), w=8)
    c.line([(cx, cy), (cx + r * 0.68 * math.cos(ma), cy + r * 0.68 * math.sin(ma))], fill=(40, 38, 36), w=5.5)
    c.line([(cx - r * 0.16 * math.cos(sa), cy - r * 0.16 * math.sin(sa)),
            (cx + r * 0.78 * math.cos(sa), cy + r * 0.78 * math.sin(sa))],
           fill=ACCENT if accent_hands else (180, 60, 48), w=3)
    c.circle(cx, cy, r * 0.07, fill=(52, 50, 46), outline=(200, 190, 166), w=2)
    c.poly([(cx - r * 0.7, cy + r * 0.75), (cx - r * 0.1, cy - r * 0.85),
            (cx + r * 0.18, cy - r * 0.85), (cx - r * 0.42, cy + r * 0.75)],
           fill=(255, 255, 255, 30))

def earth_draw(c, t, cx=360, cy=680, r=215):
    c.paste(glow_sprite((110, 170, 240), 260, 62), cx - 260, cy - 260)
    gradient_rect(c, cx - r, cy - r, cx + r, cy + r, (52, 104, 158), (18, 42, 78), r=int(r))
    rng = random.Random(71)
    for i in range(16):  # continents drifting (rotation)
        bx = cx + ((rng.uniform(-r, r) + t * 9) % (2 * r)) - r
        by = cy + rng.uniform(-r * 0.78, r * 0.78)
        if (bx - cx) ** 2 + (by - cy) ** 2 > (r * 0.92) ** 2: continue
        for k in range(5):
            c.ell(bx + rng.uniform(-38, 38), by + rng.uniform(-22, 22),
                  bx + rng.uniform(18, 74), by + rng.uniform(12, 44),
                  fill=rng.choice([(74, 116, 78), (96, 124, 76), (128, 118, 82)]))
    for i in range(22):  # cloud swirls
        bx = cx + ((rng.uniform(-r, r) + t * 15) % (2 * r)) - r
        by = cy + rng.uniform(-r * 0.85, r * 0.85)
        if (bx - cx) ** 2 + (by - cy) ** 2 > (r * 0.95) ** 2: continue
        c.ell(bx - 34, by - 8, bx + 34, by + 8, fill=(240, 246, 250, 105))
    # terminator night side + city lights
    c.pieslice(cx - r, cy - r, cx + r, cy + r, -62, 118, fill=(6, 10, 22, 138))
    rng2 = random.Random(72)
    for i in range(70):
        a = rng2.uniform(-1.0, 1.9); rr = rng2.uniform(r * 0.35, r * 0.96)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if x > cx - r * 0.1:
            c.circle(x, y, rng2.uniform(1.0, 2.4), fill=(255, 205, 120, 190))
    c.circle(cx, cy, r, outline=(150, 200, 245, 220), w=4)
    c.arc(cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9, 130, 300, fill=(170, 215, 255, 150), w=7)

def oven_draw(c, t, x=120, y=470, w=480, h=520, door_open=0.0, interior=True,
              style="radarange", steam_on=False):
    """Microwave oven: metal body, door mesh window, interior cavity with
    turntable/plate/waveguide, control panel, vents, feet, reflections."""
    cx = x + w / 2
    c.paste(shadow_sprite(int(w * 0.52), 42, 175), cx - w * 0.52 - 40, y + h - 8)
    body = (128, 130, 134) if style == "radarange" else (196, 198, 200)
    textured(c, "metal", x, y, x + w, y + h, r=26, tint=mix(body, (255, 255, 255), 0.25), seed=31)
    # top vents
    for i in range(9):
        c.line([(x + 34 + i * 26, y + 26), (x + 34 + i * 26, y + 58)], fill=(52, 54, 58, 200), w=7)
    # door (opens by sliding/skewing left with perspective)
    dw = w * 0.70; dx = x + 26 - door_open * dw * 0.72
    dy, dh = y + 84, h - 150
    if interior:  # cavity revealed behind door
        c.rrect(x + 26, dy, x + 26 + dw, dy + dh, 18, fill=(30, 27, 24), outline=(70, 66, 60), w=3)
        c.paste(glow_sprite((255, 196, 110), 150, 88), x + 26 + dw / 2 - 150, dy + dh / 2 - 150)
        for i in range(3):  # interior shelves / walls
            yy = dy + dh * (0.30 + i * 0.26)
            c.line([(x + 40, yy), (x + 16 + dw, yy)], fill=(120, 112, 98, 190), w=5)
        # waveguide cover + stirrer fan
        c.rrect(x + dw - 66, dy + 26, x + dw - 6, dy + 104, 8, fill=(216, 208, 190), outline=(140, 132, 112), w=2)
        fan_c = (x + 90, dy + 66)
        for i in range(5):
            a = t * 7 + i / 5 * math.tau
            c.line([fan_c, (fan_c[0] + 34 * math.cos(a), fan_c[1] + 34 * math.sin(a))],
                   fill=(170, 176, 182), w=9)
        c.circle(fan_c[0], fan_c[1], 10, fill=(96, 100, 106))
        # turntable + plate + food, rotating marker
        tx, ty = x + 26 + dw / 2, dy + dh - 66
        c.ell(tx - 118, ty - 24, tx + 118, ty + 24, fill=(150, 154, 158), outline=(80, 84, 88), w=3)
        ma = t * 1.5
        c.circle(tx + 96 * math.cos(ma), ty + 18 * math.sin(ma), 7, fill=ACCENT)
        c.ell(tx - 84, ty - 58, tx + 84, ty - 6, fill=(238, 236, 230), outline=(170, 166, 156), w=3)
        c.ell(tx - 58, ty - 76, tx + 58, ty - 34, fill=(206, 140, 70))
        c.ell(tx - 40, ty - 84, tx + 6, ty - 52, fill=(232, 176, 96))
        if steam_on: steam(c, tx, ty - 84, t, n=3, hgt=120)
        # cavity light
        c.circle(x + dw - 24, dy + 30, 9, fill=(255, 232, 170))
    # door frame + mesh window
    dw2 = dw * (1 - door_open * 0.30)
    gradient_rect(c, dx, dy, dx + dw2, dy + dh, mix(body, (255, 255, 255), 0.18),
                  mix(body, (0, 0, 0), 0.28), r=18)
    c.rrect(dx, dy, dx + dw2, dy + dh, 18, outline=(40, 42, 46, 200), w=3)
    wx0, wy0, wx1, wy1 = dx + 24, dy + 26, dx + dw2 - 24, dy + dh - 26
    gradient_rect(c, wx0, wy0, wx1, wy1, (52, 44, 34), (26, 22, 18), r=12)
    if door_open < 0.4:  # warm interior glow through mesh
        c.paste(glow_sprite((255, 190, 105), 140, int(96 * (1 - door_open))), (wx0 + wx1) / 2 - 140,
                (wy0 + wy1) / 2 - 140)
        c.ell((wx0 + wx1) / 2 - 78, wy1 - 92, (wx0 + wx1) / 2 + 78, wy1 - 34,
              fill=(238, 236, 230, 190))
        c.ell((wx0 + wx1) / 2 - 54, wy1 - 108, (wx0 + wx1) / 2 + 54, wy1 - 64,
              fill=(210, 146, 74, 205))
    for i in range(int((wx1 - wx0) // 13)):  # door mesh
        xx = wx0 + 6 + i * 13
        c.line([(xx, wy0 + 4), (xx, wy1 - 4)], fill=(0, 0, 0, 96), w=2.4)
    for j in range(int((wy1 - wy0) // 13)):
        yy = wy0 + 6 + j * 13
        c.line([(wx0 + 4, yy), (wx1 - 4, yy)], fill=(0, 0, 0, 82), w=2.4)
    glass_panel(c, wx0, wy0, wx1, wy1, r=12, a=0)
    # handle
    hx = dx + dw2 - 8
    c.rrect(hx, dy + 40, hx + 20, dy + dh - 40, 10, fill=(70, 72, 76), outline=(30, 30, 34), w=2)
    c.line([(hx + 5, dy + 60), (hx + 5, dy + dh - 60)], fill=(210, 214, 218, 180), w=3)
    # control panel: display, dial/buttons, labels
    px0 = x + w * 0.76
    c.rrect(px0, dy, x + w - 24, dy + dh, 16, fill=(34, 34, 38), outline=(90, 92, 96), w=2.5)
    c.rrect(px0 + 16, dy + 22, x + w - 40, dy + 84, 9, fill=(16, 30, 24), outline=(60, 90, 74), w=2)
    mins = 0; secs = max(0, 45 - int(t) % 46)
    c.text((px0 + x + w - 24) / 2, dy + 32, f"{mins}:{secs:02d}", 40, (140, 240, 180), True, anchor="ma")
    if style == "radarange":
        dcx, dcy = (px0 + x + w - 24) / 2, dy + 196
        c.circle(dcx, dcy, 52, fill=(92, 94, 98), outline=(40, 42, 46), w=3)
        for i in range(12):
            a = i / 12 * math.tau
            c.line([(dcx + 40 * math.cos(a), dcy + 40 * math.sin(a)),
                    (dcx + 50 * math.cos(a), dcy + 50 * math.sin(a))], fill=(220, 222, 224), w=3)
        a = -2.2 + (t * 0.14) % 3.6
        c.line([(dcx, dcy), (dcx + 42 * math.cos(a), dcy + 42 * math.sin(a))], fill=ACCENT, w=6)
        c.circle(dcx, dcy, 13, fill=(52, 54, 58))
        c.text(dcx, dy + 262, "POWER", 20, MUTED, True, anchor="ma")
    else:
        for r_ in range(4):
            for col_ in range(3):
                bx = px0 + 18 + col_ * ((w * 0.24 - 44) / 3)
                by = dy + 112 + r_ * 62
                c.rrect(bx, by, bx + 34, by + 46, 8, fill=(58, 60, 66), outline=(110, 112, 118), w=1.6)
                c.text(bx + 17, by + 9, str((r_ * 3 + col_ + 1) % 10), 24, INK, True, anchor="ma")
    c.rrect(px0 + 16, dy + dh - 74, x + w - 40, dy + dh - 22, 10, fill=ACCENT)
    c.text((px0 + x + w - 24) / 2, dy + dh - 62, "START", 26, (28, 18, 8), True, anchor="ma")
    # brand plate (generic, no real logo) + feet + side vents
    c.rrect(x + 30, y + 18, x + 190, y + 56, 8, fill=(36, 36, 40), outline=(150, 152, 156), w=2)
    c.text(x + 110, y + 25, "RADARANGE" if style == "radarange" else "MICROWAVE", 21, INK, True, anchor="ma")
    for fx in (x + 44, x + w - 84):
        c.rrect(fx, y + h - 6, fx + 44, y + h + 16, 6, fill=(36, 36, 40))
    screws(c, [(x + 22, y + 22), (x + w - 22, y + 22)], r=6)

def magnetron_draw(c, t, cx=360, cy=660, s=1.0, open_p=0.0):
    """Magnetron anatomy: finned cylinder, cathode, magnets, antenna cap."""
    c.paste(glow_sprite((255, 180, 90), 180, 70), cx - 180, cy - 180)
    # cooling fins
    for i in range(9):
        yy = cy - 150 * s + i * 36 * s
        wdt = (196 - abs(i - 4) * 9) * s
        gradient_rect(c, cx - wdt / 2, yy, cx + wdt / 2, yy + 22 * s,
                      (168, 150, 128), (96, 82, 64), r=8)
        c.line([(cx - wdt / 2 + 6, yy + 3), (cx + wdt / 2 - 6, yy + 3)],
               fill=(255, 240, 214, 150), w=2.4)
    # central cavity revealed when open
    if open_p > 0.02:
        c.rrect(cx - 84 * s, cy - 128 * s, cx + 84 * s, cy + 128 * s, 20,
                fill=(30, 24, 20, int(245 * open_p)), outline=ACCENT, w=3)
        for i in range(8):  # resonant cavities around cathode
            a = i / 8 * math.tau + t * 0.25
            gx, gy = cx + 56 * s * math.cos(a), cy + 86 * s * math.sin(a)
            c.circle(gx, gy, 17 * s, fill=(196, 138, 66), outline=(110, 74, 34), w=2.5)
            c.circle(gx, gy, 7 * s, fill=(52, 36, 20))
        c.rrect(cx - 13 * s, cy - 104 * s, cx + 13 * s, cy + 104 * s, 12, fill=(232, 196, 140))
        c.paste(glow_sprite((255, 170, 70), 90, int(130 * open_p)), cx - 90, cy - 90)
        c.text(cx, cy + 140 * s, "CATHODE", 21 * s, ACCENT, True, anchor="ma")
    # ring magnets top/bottom
    for sgn in (-1, 1):
        yy = cy + sgn * 176 * s
        c.ell(cx - 118 * s, yy - 30 * s, cx + 118 * s, yy + 30 * s,
              fill=(74, 76, 84), outline=(34, 36, 42), w=3)
        c.ell(cx - 62 * s, yy - 17 * s, cx + 62 * s, yy + 17 * s, fill=(34, 36, 42))
        c.arc(cx - 118 * s, yy - 30 * s, cx + 118 * s, yy + 30 * s, 180, 330,
              fill=(215, 220, 228, 180), w=3.4)
    # antenna cap + waves
    c.rrect(cx - 26 * s, cy - 262 * s, cx + 26 * s, cy - 196 * s, 12, fill=(176, 128, 72),
            outline=(100, 70, 36), w=2.5)
    c.circle(cx, cy - 276 * s, 17 * s, fill=(214, 164, 92), outline=(110, 78, 40), w=2.5)
    ring_pulse(c, cx, cy - 276 * s, t, col=ACCENT, rmax=150 * s, period=1.3, w=4)
    # terminals + wires
    for sgn in (-1, 1):
        tx = cx + sgn * 76 * s
        c.rrect(tx - 12 * s, cy + 206 * s, tx + 12 * s, cy + 248 * s, 5, fill=(150, 152, 156))
        pts = [(tx, cy + 248 * s), (tx + sgn * 40 * s, cy + 292 * s),
               (tx + sgn * 96 * s, cy + 286 * s + 8 * math.sin(t * 2 + sgn))]
        c.line(pts, fill=(198, 84, 60) if sgn < 0 else (52, 52, 58), w=7 * s)

def candy_draw(c, t, cx, cy, s=1.0, melt=0.0):
    """Wrapped candy melting: gloss, twist ends, drips, puddle."""
    c.ell(cx - 120 * s, cy + 52 * s, cx + 120 * s, cy + 96 * s,
          fill=(176, 104, 44, int(90 + 140 * melt)))
    for sgn in (-1, 1):  # wrapper twists
        pts = [(cx + sgn * 74 * s, cy - 8 * s), (cx + sgn * 148 * s, cy - 52 * s),
               (cx + sgn * 132 * s, cy + 6 * s), (cx + sgn * 150 * s, cy + 54 * s),
               (cx + sgn * 72 * s, cy + 26 * s)]
        c.poly(pts, fill=(214, 150, 76), outline=(140, 92, 40), w=2.5)
        for i in range(3):
            c.line([(cx + sgn * (84 + i * 18) * s, cy - 26 * s + i * 8 * s),
                    (cx + sgn * (92 + i * 18) * s, cy + 34 * s - i * 6 * s)],
                   fill=(150, 98, 44, 170), w=3)
    squash = 1 - melt * 0.34
    textured(c, "candy", cx - 88 * s, cy - 58 * s * squash, cx + 88 * s, cy + 62 * s, r=int(52 * s), seed=41)
    c.ell(cx - 88 * s, cy - 58 * s * squash, cx + 88 * s, cy + 62 * s, outline=(140, 84, 34), w=3)
    for i in range(4):  # swirl stripes
        xx = cx - 60 * s + i * 40 * s
        c.arc(xx - 22 * s, cy - 50 * s * squash, xx + 22 * s, cy + 54 * s, 96, 264,
              fill=(246, 214, 160, 190), w=7 * s)
    c.ell(cx - 58 * s, cy - 46 * s * squash, cx - 6 * s, cy - 14 * s, fill=(255, 240, 214, 150))
    if melt > 0.05:
        for i, dx in enumerate((-52, -8, 40)):
            ln = melt * (44 + 26 * math.sin(t * 1.8 + i * 2.2) ** 2) * s
            c.rrect(cx + dx * s - 8 * s, cy + 48 * s, cx + dx * s + 8 * s, cy + 48 * s + ln,
                    8 * s, fill=(198, 122, 52, 235))
            c.circle(cx + dx * s, cy + 52 * s + ln, 10 * s, fill=(214, 140, 62, 240))
    steam(c, cx, cy - 66 * s, t, n=2, hgt=86)

def document_draw(c, t, x=150, y=430, w=420, h=540, title="PATENT", stamp=None,
                  underline_p=0.0, blank_name=False):
    c.paste(shadow_sprite(230, 40, 150), x + w / 2 - 270, y + h - 4)
    textured(c, "paper", x, y, x + w, y + h, r=10, seed=51)
    c.rrect(x, y, x + w, y + h, 10, outline=(150, 140, 118), w=2.5)
    # punched holes + margin line
    for i in range(4):
        c.circle(x + 26, y + 70 + i * (h - 140) / 3, 9, fill=(120, 112, 94), outline=(90, 84, 68), w=2)
    c.line([(x + 52, y + 18), (x + 52, y + h - 18)], fill=(198, 120, 104, 150), w=2.4)
    c.text(x + w / 2, y + 34, title, 34, (52, 48, 42), True, anchor="ma", spacing=3)
    c.line([(x + 70, y + 92), (x + w - 70, y + 92)], fill=(90, 84, 70), w=3)
    rng = random.Random(52)
    yy = y + 126
    for row in range(11):
        xx = x + 72
        while xx < x + w - 90:
            ww = rng.uniform(34, 84)
            c.rrect(xx, yy, min(xx + ww, x + w - 66), yy + 13, 6, fill=(96, 90, 78, 205))
            xx += ww + 16
        yy += 34
    if blank_name:
        c.rrect(x + 72, yy + 6, x + w - 66, yy + 52, 8, fill=(246, 242, 230), outline=ACCENT, w=3)
        c.text(x + 88, yy + 15, "candy: ", 27, (70, 64, 54), True)
        c.line([(x + 196, yy + 42), (x + w - 92, yy + 42)], fill=ACCENT, w=3.4)
        c.text(x + w - 92, yy + 8, "?", 34, ACCENT, True, anchor="ma")
    if underline_p > 0:
        uw = (w - 140) * ease(underline_p)
        c.line([(x + 70, y + 108), (x + 70 + uw, y + 108)], fill=ACCENT, w=6)
    if stamp:
        sx, sy = x + w - 196, y + h - 150
        c.rrect(sx, sy, sx + 164, sy + 92, 10, outline=(178, 62, 48, 235), w=5)
        c.text(sx + 82, sy + 12, stamp, 40, (178, 62, 48), True, anchor="ma")
        c.text(sx + 82, sy + 56, "FILED", 21, (178, 62, 48), True, anchor="ma", spacing=4)
    # coffee ring stain + folded corner
    c.ell(x + w - 128, y + 116, x + w - 44, y + 192, outline=(150, 104, 60, 110), w=6)
    c.poly([(x + w - 52, y + h), (x + w, y + h - 52), (x + w, y + h)], fill=(196, 186, 162))
    c.line([(x + w - 52, y + h), (x + w, y + h - 52)], fill=(150, 140, 118), w=2.4)

def pot_draw(c, t, cx=360, cy=700, s=1.0, level=0.72, lamp=False, empty=False):
    """Filter coffee machine: glass pot, coffee level, steam, droplets."""
    c.paste(shadow_sprite(int(200 * s), 38, 165), cx - 240 * s, cy + 196 * s)
    # machine body behind
    textured(c, "plastic", cx - 168 * s, cy - 268 * s, cx + 168 * s, cy + 216 * s,
             r=int(30 * s), seed=61)
    c.rrect(cx - 168 * s, cy - 268 * s, cx + 168 * s, cy - 176 * s, 26 * s,
            fill=(40, 40, 46), outline=(110, 112, 118), w=2.5)
    c.rrect(cx - 120 * s, cy - 252 * s, cx + 40 * s, cy - 196 * s, 10 * s, fill=(20, 34, 28))
    c.text(cx - 40 * s, cy - 242 * s, "7:04", 36 * s, (140, 240, 180), True, anchor="ma")
    c.circle(cx + 104 * s, cy - 224 * s, 17 * s, fill=ACCENT if math.sin(t * 2.6) > -0.4 else (120, 84, 48))
    c.text(cx + 104 * s, cy - 196 * s, "BREW", 17 * s, MUTED, True, anchor="ma")
    # filter basket
    c.poly([(cx - 104 * s, cy - 176 * s), (cx + 104 * s, cy - 176 * s),
            (cx + 66 * s, cy - 92 * s), (cx - 66 * s, cy - 92 * s)], fill=(52, 50, 54),
           outline=(120, 122, 126), w=2.5)
    for i in range(6):
        xx = cx - 80 * s + i * 32 * s
        c.line([(xx, cy - 168 * s), (xx * 0.99 + cx * 0.01, cy - 104 * s)], fill=(24, 24, 28, 170), w=4)
    # drip stream into pot
    if not empty:
        for i in range(3):
            ph = (t * 1.7 + i / 3) % 1
            c.circle(cx, cy - 88 * s + ph * 96 * s, 4.4 * s, fill=(150, 96, 52, int(235 * (1 - ph))))
        c.line([(cx, cy - 90 * s), (cx, cy + 4 * s)], fill=(150, 96, 52, 130), w=3.4)
    # glass pot (trapezoid) + handle + lid
    px0, px1, py0, py1 = cx - 138 * s, cx + 138 * s, cy - 6 * s, cy + 212 * s
    c.poly([(px0 + 26 * s, py0), (px1 - 26 * s, py0), (px1, py1 - 26 * s),
            (px1 - 26 * s, py1), (px0 + 26 * s, py1), (px0, py1 - 26 * s)],
           fill=(170, 200, 218, 52), outline=(225, 238, 246, 220), w=4)
    lv = 0.0 if empty else level
    if lv > 0.01:
        ly = py1 - lv * (py1 - py0 - 26 * s)
        inset = 14 * s + (1 - lv) * 16 * s
        textured(c, "coffee", px0 + inset, ly, px1 - inset, py1 - 8 * s, r=int(20 * s), seed=62)
        c.ell(px0 + inset, ly - 13 * s, px1 - inset, ly + 13 * s, fill=(104, 62, 34))
        c.ell(px0 + inset + 16 * s, ly - 9 * s, px0 + inset + 92 * s, ly + 5 * s,
              fill=(196, 138, 88, 170))
        for i in range(9):  # bubbles
            bx = px0 + 36 * s + (i * 53 % int(210 * s)) + 5 * math.sin(t * 2 + i)
            by = ly + 18 * s + (i * 37 % int(max(20, (py1 - ly - 40 * s))))
            c.circle(bx, by, (2.6 + i % 3) * s, outline=(220, 170, 116, 150), w=1.8)
        # accent level marker (hidden layer = the information)
        c.line([(px1 - inset - 4, ly), (px1 + 34 * s, ly)], fill=ACCENT, w=4)
        c.circle(px1 + 40 * s, ly, 7 * s, fill=ACCENT)
    # measurement marks
    for i in range(5):
        yy = py1 - 26 * s - i * 40 * s
        c.line([(px0 + 20 * s, yy), (px0 + 52 * s, yy)], fill=(240, 246, 250, 190), w=3)
        c.text(px0 + 58 * s, yy - 12 * s, str(2 + i * 2), 19 * s, (240, 246, 250, 200), True)
    # handle + spout + lid
    c.arc(px1 - 16 * s, py0 + 34 * s, px1 + 104 * s, py0 + 176 * s, -72, 88,
          fill=(34, 34, 38), w=17 * s)
    c.arc(px1 - 16 * s, py0 + 34 * s, px1 + 104 * s, py0 + 176 * s, -72, 88,
          fill=(120, 124, 130, 160), w=4)
    c.poly([(px0 + 26 * s, py0), (px0 - 34 * s, py0 - 26 * s), (px0 + 44 * s, py0 - 30 * s)],
           fill=(200, 226, 240, 120), outline=(235, 244, 250, 210), w=3)
    c.rrect(px0 + 30 * s, py0 - 30 * s, px1 - 30 * s, py0 + 2 * s, 12 * s, fill=(38, 38, 42),
            outline=(120, 124, 130), w=2.5)
    c.circle(cx, py0 - 40 * s, 15 * s, fill=(52, 52, 58), outline=(140, 144, 150), w=2.5)
    # condensation droplets + glass sheen
    rng = random.Random(63)
    for i in range(16):
        dx, dy = rng.uniform(px0 + 24 * s, px1 - 24 * s), rng.uniform(py0 + 30 * s, py1 - 30 * s)
        c.circle(dx, dy, rng.uniform(2, 4.6) * s, fill=(235, 246, 252, 120))
    c.poly([(px0 + 30 * s, py1), (px0 + 92 * s, py0), (px0 + 126 * s, py0), (px0 + 66 * s, py1)],
           fill=(255, 255, 255, 34))
    if not empty: steam(c, cx - 40 * s, py0 - 52 * s, t, n=3, hgt=120 * s)
    if lamp:  # Anglepoise lamp, warm practical
        lx, ly2 = cx + 238 * s, cy - 330 * s
        c.paste(glow_sprite((255, 198, 112), 190, 120), cx - 60 * s, cy - 300 * s)
        c.line([(lx + 90 * s, cy + 216 * s), (lx, ly2 + 130 * s), (cx + 120 * s, ly2)],
               fill=(44, 46, 52), w=13 * s)
        for jx, jy in [(lx + 90 * s, cy + 216 * s), (lx, ly2 + 130 * s)]:
            c.circle(jx, jy, 15 * s, fill=(70, 72, 78), outline=(30, 30, 34), w=2.5)
        c.poly([(cx + 64 * s, ly2 - 6 * s), (cx + 176 * s, ly2 - 6 * s),
                (cx + 146 * s, ly2 - 78 * s), (cx + 94 * s, ly2 - 78 * s)], fill=(52, 54, 60),
               outline=(24, 24, 28), w=2.5)
        c.ell(cx + 76 * s, ly2 - 18 * s, cx + 164 * s, ly2 + 6 * s, fill=(255, 230, 172))
        c.poly([(cx + 76 * s, ly2), (cx + 164 * s, ly2), (cx + 210 * s, cy + 180 * s),
                (cx - 60 * s, cy + 180 * s)], fill=(255, 205, 130, 30))

def crt_draw(c, t, x=130, y=470, w=460, h=430, mode="pot", level=0.7):
    """CRT monitor: bezel, scanlines, grainy pot feed / XCoffee window."""
    cx = x + w / 2
    c.paste(shadow_sprite(240, 40, 160), cx - 280, y + h + 34)
    textured(c, "plastic", x, y, x + w, y + h, r=34, tint=(150, 146, 134), seed=71)
    sx, sy, sw, sh = x + 34, y + 30, w - 68, h - 104
    gradient_rect(c, sx, sy, sx + sw, sy + sh, (36, 44, 42), (16, 22, 20), r=26)
    if mode == "pot":
        # grainy low-res pot: blocky pixels
        rng = random.Random(int(t * 3))  # refresh ~3/s visual grain
        cell = 13
        for i in range(int(sw // cell)):
            for j in range(int(sh // cell)):
                px, py = sx + i * cell, sy + j * cell
                u, v = i * cell / sw, j * cell / sh
                in_pot = 0.30 < u < 0.70 and 0.30 < v < 0.92
                in_coffee = in_pot and v > 0.92 - level * 0.56
                base = (104, 64, 36) if in_coffee else (168, 178, 172) if in_pot else (44, 56, 52)
                n = rng.randint(-16, 16)
                c.rect(px, py, px + cell - 1.6, py + cell - 1.6,
                       fill=tuple(max(0, min(255, b + n)) for b in base))
        c.text(sx + 16, sy + 12, "TROJAN ROOM", 22, (170, 240, 190), True)
        if int(t * 2) % 2 == 0:
            c.circle(sx + sw - 30, sy + 24, 8, fill=(232, 84, 70))
            c.text(sx + sw - 86, sy + 12, "LIVE", 22, (255, 170, 150), True)
    elif mode == "xwindow":
        gradient_rect(c, sx, sy, sx + sw, sy + sh, (52, 66, 84), (34, 44, 60), r=26)
        for i in range(4):  # desktop icons
            ix, iy = sx + 26, sy + 26 + i * 74
            c.rrect(ix, iy, ix + 44, iy + 40, 7, fill=(226, 230, 236, 220))
            c.line([(ix + 8, iy + 52), (ix + 36, iy + 52)], fill=(210, 218, 228, 200), w=5)
        wx, wy, ww, wh = sx + 118, sy + 44, sw - 152, sh - 110
        c.rrect(wx + 8, wy + 10, wx + ww + 8, wy + wh + 10, 12, fill=(0, 0, 0, 110))
        c.rrect(wx, wy, wx + ww, wy + wh, 12, fill=(232, 234, 238), outline=(90, 96, 106), w=2.5)
        c.rrect(wx, wy, wx + ww, wy + 42, 12, fill=(52, 62, 78))
        c.text(wx + 16, wy + 8, "XCoffee", 26, INK, True)
        for i, col in enumerate([(232, 110, 90), (240, 196, 90), (130, 210, 140)]):
            c.circle(wx + ww - 26 - i * 34, wy + 21, 10, fill=col)
        pot_draw(c, t, wx + ww / 2, wy + wh * 0.52, s=0.42, level=level)
        # cursor
        mx, my = wx + ww * (0.62 + 0.16 * math.sin(t * 1.3)), wy + wh * (0.72 + 0.10 * math.cos(t * 1.7))
        c.poly([(mx, my), (mx + 26, my + 30), (mx + 12, my + 32), (mx + 18, my + 48), (mx + 8, my + 52),
                (mx + 2, my + 36)], fill=(250, 250, 250), outline=(30, 30, 34), w=2)
    # scanlines + screen curvature sheen + vignette corners
    for j in range(int(sh // 7)):
        yy = sy + j * 7
        c.line([(sx + 6, yy), (sx + sw - 6, yy)], fill=(0, 0, 0, 54), w=2.2)
    c.poly([(sx + 30, sy + sh), (sx + sw * 0.42, sy), (sx + sw * 0.62, sy), (sx + sw * 0.24, sy + sh)],
           fill=(255, 255, 255, 13))
    c.rrect(sx, sy, sx + sw, sy + sh, 26, outline=(18, 18, 20, 200), w=4)
    # bezel controls + brand + stand + cables
    for i in range(4):
        c.circle(x + w - 150 + i * 36, y + h - 40, 11, fill=(70, 68, 62), outline=(36, 34, 30), w=2)
    c.circle(x + 52, y + h - 40, 8, fill=(120, 230, 150) if math.sin(t * 2) > -0.6 else (60, 90, 66))
    c.text(x + 76, y + h - 54, "CAMBRIDGE LAB", 20, (90, 86, 76), True)
    c.poly([(cx - 90, y + h), (cx + 90, y + h), (cx + 130, y + h + 44), (cx - 130, y + h + 44)],
           fill=(64, 62, 56), outline=(34, 32, 28), w=2.5)
    pts = [(x + w - 40, y + h - 20), (x + w + 26, y + h + 40), (x + w - 30, y + h + 96)]
    c.line(pts, fill=(28, 28, 30), w=8)

def conveyor_draw(c, t, y=880, x0=-30, x1=750):
    gradient_rect(c, x0, y, x1, y + 74, (96, 100, 106), (52, 54, 60), r=10)
    for i in range(13):
        xx = x0 + 34 + i * 62
        c.circle(xx, y + 38, 24, fill=(70, 73, 78), outline=(34, 36, 40), w=3)
        a = t * 3.4 + i
        c.line([(xx, y + 38), (xx + 18 * math.cos(a), y + 38 + 18 * math.sin(a))],
               fill=(170, 174, 180), w=4)
        c.circle(xx, y + 38, 6, fill=(150, 154, 160))
    belt_off = (t * 130) % 62
    for i in range(14):
        xx = x0 + i * 62 + belt_off
        c.line([(xx, y + 4), (xx, y + 70)], fill=(0, 0, 0, 70), w=4)
    c.line([(x0, y + 3), (x1, y + 3)], fill=(215, 220, 226, 170), w=3)
    for lx in (70, 650):
        c.rrect(lx, y + 74, lx + 26, y + 190, 6, fill=(58, 60, 64), outline=(30, 30, 34), w=2)
        c.rrect(lx - 16, y + 184, lx + 42, y + 200, 6, fill=(44, 46, 50))

def carpart_draw(c, t, cx=360, cy=680, s=1.0, oil=0.0, qr=True):
    """Metal automotive part: gear + bracket, oil sheen, QR label."""
    c.paste(shadow_sprite(int(210 * s), 40, 170), cx - 250 * s, cy + 190 * s)
    # gear behind
    gx, gy, gr = cx - 118 * s, cy - 60 * s, 128 * s
    rot = t * 0.35
    for i in range(14):
        a = rot + i / 14 * math.tau
        c.line([(gx + gr * 0.82 * math.cos(a), gy + gr * 0.82 * math.sin(a)),
                (gx + gr * math.cos(a), gy + gr * math.sin(a))], fill=(104, 108, 114), w=26 * s)
    textured(c, "metal", gx - gr * 0.84, gy - gr * 0.84, gx + gr * 0.84, gy + gr * 0.84,
             r=int(gr * 0.84), seed=81)
    c.circle(gx, gy, gr * 0.84, outline=(52, 54, 58), w=4)
    for i in range(6):
        a = -rot * 0.7 + i / 6 * math.tau
        c.circle(gx + gr * 0.52 * math.cos(a), gy + gr * 0.52 * math.sin(a), gr * 0.13,
                 fill=(30, 31, 34), outline=(150, 154, 160), w=2.5)
    c.circle(gx, gy, gr * 0.26, fill=(36, 37, 40), outline=(170, 174, 180), w=4)
    c.circle(gx, gy, gr * 0.11, fill=(140, 144, 150))
    # bracket plate front
    bx0, by0, bx1, by1 = cx - 60 * s, cy - 150 * s, cx + 240 * s, cy + 196 * s
    textured(c, "metal", bx0, by0, bx1, by1, r=int(26 * s), seed=82)
    c.rrect(bx0, by0, bx1, by1, 26 * s, outline=(48, 50, 54), w=3.5)
    for hx, hy in [(bx0 + 34 * s, by0 + 34 * s), (bx1 - 34 * s, by0 + 34 * s),
                   (bx0 + 34 * s, by1 - 34 * s), (bx1 - 34 * s, by1 - 34 * s)]:
        c.circle(hx, hy, 17 * s, fill=(28, 29, 32), outline=(168, 172, 178), w=3)
        c.arc(hx - 17 * s, hy - 17 * s, hx + 17 * s, hy + 17 * s, 160, 320,
              fill=(230, 234, 238, 200), w=3)
    if qr:
        qr_modules(c, bx0 + 52 * s, by0 + 58 * s, 196 * s, seed=99)
        c.text(bx0 + 150 * s, by0 + 272 * s, "PART 4821", 24 * s, (52, 54, 58), True, anchor="ma")
    if oil > 0.02:
        rng = random.Random(83)
        for i in range(12):
            ox, oy = rng.uniform(bx0 + 20, bx1 - 60), rng.uniform(by0 + 20, by1 - 60)
            c.ell(ox, oy, ox + rng.uniform(34, 96) * s, oy + rng.uniform(16, 44) * s,
                  fill=(24, 22, 18, int(150 * oil)))
            c.ell(ox + 8, oy + 4, ox + 40 * s, oy + 14 * s, fill=(150, 170, 200, int(70 * oil)))
        for i in range(4):
            dx = bx0 + (60 + i * 62) * s
            ln = oil * (40 + 30 * math.sin(t * 1.6 + i * 2) ** 2) * s
            c.rrect(dx - 7 * s, by1 - 6, dx + 7 * s, by1 + ln, 7 * s, fill=(26, 24, 20, 230))
    c.line([(bx1 - 4, by0 + 30 * s), (bx1 - 4, by1 - 30 * s)], fill=(235, 240, 245, 170), w=4)

# ---------- anchor dispatch + overlays ----------
def _spheres(c, t, cx=360, cy=720, crack=False):
    for i, (r, col) in enumerate([(250, (96, 168, 240)), (196, (140, 190, 245)),
                                  (142, (217, 130, 43))]):
        bob = math.sin(t * 1.3 + i * 2.1) * 6
        c.ell(cx - r, cy - r * 0.78 + bob, cx + r, cy + r * 0.78 + bob,
              outline=(*col, 190 - i * 34), w=4)
        c.arc(cx - r, cy - r * 0.78 + bob, cx + r, cy + r * 0.78 + bob, 190, 320,
              fill=(255, 255, 255, 130), w=3)
        for k in range(3):
            a = t * (0.5 + i * 0.22) + k * 2.1 + i
            c.circle(cx + r * math.cos(a), cy + r * 0.78 * math.sin(a) + bob, 6, fill=col)
    if crack:
        rng = random.Random(91)
        for i in range(7):
            x, y = cx + rng.uniform(-190, 190), cy + rng.uniform(-150, 150)
            pts = [(x, y)]
            for j in range(4):
                x += rng.uniform(-46, 46); y += rng.uniform(18, 52); pts.append((x, y))
            c.line(pts, fill=(255, 220, 190, 220), w=3)

def _citymap(c, t, ghost=None, drift=0.0, wander=0.0):
    # 3D-ish city board: extruded buildings, roads, river, blue dot
    x0, y0, x1, y1 = 66, 470, 654, 1010
    c.poly([(x0, y1), (x0 + 44, y0 + 70), (x1 - 44, y0 + 70), (x1, y1)], fill=(30, 38, 36),
           outline=(110, 124, 116), w=3)
    rng = random.Random(95)
    for i in range(7):
        for j in range(5):
            bx = x0 + 66 + i * 76; by = y0 + 120 + j * 82
            bw, bh, dep = 52, 40 + (i * 29 + j * 17) % 66, 13
            col = rng.choice([(62, 70, 74), (72, 74, 78), (58, 66, 72), (80, 78, 72)])
            c.poly([(bx, by - bh), (bx + dep, by - bh - dep), (bx + bw + dep, by - bh - dep),
                    (bx + bw, by - bh)], fill=mix(col, (255, 255, 255), 0.22))
            c.rect(bx, by - bh, bx + bw, by, fill=col)
            c.poly([(bx + bw, by - bh), (bx + bw + dep, by - bh - dep), (bx + bw + dep, by - dep),
                    (bx + bw, by)], fill=mix(col, (0, 0, 0), 0.30))
            _windows(c, bx + 5, by - bh + 8, 3, max(2, bh // 22), 15, 20, t, 900 + i * 10 + j)
    for i in range(4):
        yy = y0 + 190 + i * 104
        c.line([(x0 + 30, yy), (x1 - 30, yy - 34)], fill=(196, 188, 158, 200), w=9)
        c.line([(x0 + 30, yy), (x1 - 30, yy - 34)], fill=(250, 246, 226, 190), w=2.4)
    pts = [(x1 - 96 + 26 * math.sin(j / 2.2), y0 + 80 + j * 58) for j in range(9)]
    c.line(pts, fill=(52, 96, 128, 220), w=22)
    c.line(pts, fill=(110, 165, 205, 150), w=6)
    dx = 330 + drift * 150 + wander * 210 + math.sin(t * 1.4) * (3 + wander * 14)
    dy = 760 - drift * 60 - wander * 90
    c.line([(150, 950), (268, 856), (dx - 40, dy + 54), (dx, dy)], fill=(*ACCENT, 235), w=7)
    if ghost or drift > 0.05 or wander > 0.05:
        gx, gy = dx + 150, dy - 96
        c.line([(dx, dy), (gx, gy)], fill=(232, 110, 90, 210), w=3.4)
        ring_pulse(c, gx, gy, t, col=(232, 110, 90), rmax=52, period=1.4, w=3.4)
        c.circle(gx, gy, 16, fill=(232, 110, 90, 150), outline=(255, 190, 170), w=3)
    ring_pulse(c, dx, dy, t, col=(96, 168, 240), rmax=70, period=1.5, w=4)
    c.circle(dx, dy, 27, fill=(255, 255, 255, 240))
    c.circle(dx, dy, 19, fill=(52, 132, 246))
    c.circle(dx - 6, dy - 7, 6, fill=(190, 222, 255, 235))
    hand(c, 128, 900, s=0.72, flip=1, alpha=0.96)

def draw_anchor(c, t, kind, ov, p, ep):
    """One anchor, transforming. ov = overlay id set for this line."""
    A = ACCENT
    if kind == "phone":
        layers = p if "layers" in ov else 0.0
        ghost = (0.74, 0.30) if "crack" in ov else None
        phone_draw(c, t, layers=layers, ghost=ghost)
        if "ring" in ov: ring_pulse(c, 360, 688, t, col=A, rmax=210, period=1.7, w=5)
        if "question" in ov:
            c.text(560, 470, "?", 120, (255, 190, 170), True, anchor="ma")
            for i in range(3):
                x = 150 + i * 210
                c.line([(x, 330), (360, 520)], fill=(*A, 200), w=4)
                c.circle(x, 322, 10, fill=A)
                satellite_draw(c.sub(scale=0.30, ox=x - 360, oy=-430), t, 360, 640, s=0.9)
        if "pulses4" in ov or "signals" in ov:
            for i in range(4):
                x = 120 + i * 160
                ph = (t * 0.9 + i * 0.25) % 1
                yy = 330 + ph * 190
                c.circle(x, yy, 9, fill=A)
                c.line([(x, yy - 44), (x, yy - 12)], fill=(*A, 190), w=4)
                satellite_draw(c.sub(scale=0.26, ox=x - 360, oy=-470), t, 360, 640, s=0.9)
        if "spheres" in ov: _spheres(c, t, crack="crack" in ov)
        if "lock" in ov:
            for dx, dy in [(-70, -70), (70, -70), (-70, 70), (70, 70)]:
                c.line([(360 + dx, 688 + dy), (360 + dx * 0.62, 688 + dy),
                        (360 + dx * 0.62, 688 + dy * 0.62)], fill=A, w=6)
    elif kind == "satellite":
        satellite_draw(c, t, open_p=p if "openpanels" in ov else 0.0,
                       clock="clockface" in ov)
        if "trail" in ov:
            pts = [(360 + 190 * math.sin(j / 3.2), 880 - j * 34) for j in range(11)]
            c.line(pts, fill=(*A, 230), w=6)
            ph = (t * 1.15) % 1
            j = ph * 10
            c.circle(360 + 190 * math.sin(j / 3.2), 880 - j * 34, 13, fill=(255, 224, 170))
            c.paste(glow_sprite((255, 200, 120), 80, 110), 360 + 190 * math.sin(j / 3.2) - 80,
                    880 - j * 34 - 80)
            phone_draw(c.sub(scale=0.42, oy=330), t, 205, 430, 310, 560)
        if "unison" in ov:
            for i in range(5):
                x = 110 + i * 125; y = 930 + 26 * math.sin(t * 2 + i)
                clock_draw(c, t, x, y, 42)
            ring_pulse(c, 360, 640, t, col=A, rmax=300, period=1.6, w=4)
        if "count" in ov:
            for i in range(6):
                a = t * 0.8 + i / 6 * math.tau
                c.circle(360 + 252 * math.cos(a), 640 + 252 * math.sin(a), 6, fill=A)
    elif kind == "earth":
        earth_draw(c, t)
        satellite_draw(c.sub(scale=0.52, ox=190 * math.cos(t * 0.55), oy=-330 + 40 * math.sin(t * 0.55)),
                       t, 360, 640, s=0.9)
        if "orbitring" in ov:
            for k, rr in enumerate((300, 338) if "twoorbits" in ov else (306,)):
                c.ell(360 - rr, 680 - rr * 0.42, 360 + rr, 680 + rr * 0.42,
                      outline=(*A, 220 - k * 70), w=4)
                for i in range(3):
                    a = t * (0.65 + k * 0.3) + i * 2.1 + k
                    c.circle(360 + rr * math.cos(a), 680 + rr * 0.42 * math.sin(a), 8, fill=A)
        if "sync" in ov:
            clock_draw(c, t, 150, 920, 66)
            c.line([(216, 880), (430, 520)], fill=(*A, 220), w=4)
            ring_pulse(c, 150, 920, t, col=A, rmax=96, period=1.4, w=4)
            c.text(150, 1000, "GROUND TIME", 21, INK, True, anchor="ma")
    elif kind == "clock":
        c.paste(shadow_sprite(220, 42, 165), 100, 880)
        clock_draw(c, t, 360, 680, 205)
        if "scalebar" in ov:
            c.rrect(150, 940, 570, 986, 12, fill=(22, 21, 20, 230), outline=A, w=2.5)
            for i in range(31):
                xx = 168 + i * 12.6
                c.line([(xx, 952), (xx, 974 if i % 5 == 0 else 964)], fill=INK, w=2.4)
            c.text(360, 996, "30 NANOSECONDS", 23, A, True, anchor="ma")
        if "arrow_slow" in ov:
            arrow(c, 560, 560, 452, 640, col=(96, 168, 240), w=11, head=30)
            c.text(566, 500, "MOTION", 27, (150, 200, 250), True, anchor="ma")
            for i in range(8):
                yy = 470 + i * 56
                xx = (t * 260 + i * 130) % 760 - 20
                c.line([(xx, yy), (xx + 74, yy)], fill=(190, 215, 245, 130), w=3.4)
        if "arrow_fast" in ov:
            arrow(c, 160, 800, 272, 716, col=A, w=11, head=30)
            c.text(154, 826, "GRAVITY", 27, A, True, anchor="ma")
            for i in range(5):
                yy = 500 + i * 92
                pts = [(60 + j * 60, yy + 26 * math.sin(j / 1.8 + t)) for j in range(11)]
                c.line(pts, fill=(*A, 110), w=3)
        if "merge" in ov:
            arrow(c, 140, 560, 300, 640, col=(96, 168, 240), w=10, head=28)
            arrow(c, 580, 800, 420, 716, col=A, w=10, head=28)
            ring_pulse(c, 360, 680, t, col=A, rmax=250, period=1.5, w=5)
            particles(c, t, seed=17, n=36, col=(255, 200, 130), area=(160, 480, 560, 880))
        if "microdots" in ov or "flood" in ov:
            rng = random.Random(101)
            n = int(340 * p) if "microdots" in ov else 420
            for i in range(n):
                a = rng.uniform(0, math.tau); rr = rng.uniform(226, 330)
                x, y = 360 + rr * math.cos(a), 680 + rr * 0.86 * math.sin(a)
                c.circle(x, y, rng.uniform(2, 4.6), fill=(*A, rng.randint(120, 240)))
            if "flood" in ov:
                c.rrect(238, 930, 482, 992, 12, fill=(22, 21, 20, 235), outline=(232, 110, 90), w=3)
                c.text(360, 944, "NEEDS 30 ns", 29, (255, 190, 170), True, anchor="ma")
    elif kind == "citymap":
        _citymap(c, t, ghost="ghost" in ov, drift=p if "drift" in ov else 0.0,
                 wander=p if "wander" in ov else 0.0)
        if "spheres" in ov: _spheres(c, t, cy=760)
        if "stretch" in ov:
            pts = [(90 + j * 54, 560 - 60 * math.sin(j / 2.6) - p * j * 6) for j in range(11)]
            c.line(pts, fill=(*A, 240), w=7)
            c.paste(glow_sprite((255, 200, 120), 90, 100), 560, 380)
            c.circle(632, 470, 14, fill=(255, 230, 180))
            arrow(c, 110, 640, 610, 640, col=INK, w=4, head=20)
            c.text(360, 656, "TIME BECOMES DISTANCE", 24, INK, True, anchor="ma")
        if "ghost" in ov:
            c.rrect(396, 500, 646, 556, 12, fill=(20, 19, 18, 235), outline=(232, 110, 90), w=2.5)
            c.text(521, 512, "~10 km/day estimate", 25, (255, 200, 180), True, anchor="ma")
    elif kind == "labclock":
        textured(c, "wood", 70, 900, 650, 952, r=10, seed=103)
        clock_draw(c, t, 330, 660, 190)
        hand(c, 560, 760, s=1.05, flip=-1)
        for i in range(4):  # tools on bench
            x = 110 + i * 92
            c.line([(x, 928), (x + 54, 912)], fill=(170, 174, 180), w=7)
            c.rrect(x + 48, 900, x + 76, 926, 8, fill=(170, 70, 50))
        c.rrect(120, 420, 330, 478, 12, fill=(20, 19, 18, 235), outline=A, w=2.5)
        c.text(225, 434, "SET SLOW", 28, A, True, anchor="ma")
        arrow(c, 470, 520, 420, 600, col=A, w=9, head=26)
    elif kind == "groundstation":
        # dish on pedestal, beam to satellite, control hut
        c.paste(shadow_sprite(230, 42, 165), 90, 980)
        textured(c, "concrete", 250, 820, 470, 1010, r=16, seed=107)
        c.poly([(300, 830), (420, 830), (392, 690), (328, 690)], fill=(96, 100, 106),
               outline=(48, 50, 54), w=3)
        dish_c = (360, 620)
        c.ell(dish_c[0] - 210, dish_c[1] - 120, dish_c[0] + 210, dish_c[1] + 90,
              fill=(206, 210, 214), outline=(104, 108, 114), w=4)
        c.ell(dish_c[0] - 172, dish_c[1] - 96, dish_c[0] + 172, dish_c[1] + 62, fill=(166, 172, 180))
        for i in range(7):
            xx = dish_c[0] - 168 + i * 56
            c.line([(xx, dish_c[1] - 92 + abs(i - 3) * 16), (xx, dish_c[1] + 54 - abs(i - 3) * 12)],
                   fill=(120, 126, 134, 170), w=3)
        c.line([dish_c, (dish_c[0] + 66, dish_c[1] - 128)], fill=(90, 94, 100), w=8)
        c.circle(dish_c[0] + 72, dish_c[1] - 136, 16, fill=A if math.sin(t * 4) > 0 else (150, 96, 44))
        satellite_draw(c.sub(scale=0.40, ox=210, oy=-390), t, 360, 640, s=0.9)
        if "beam" in ov:
            for i in range(4):
                ph = (t * 1.1 + i / 4) % 1
                x = dish_c[0] + 72 + ph * 150; y = dish_c[1] - 136 - ph * 190
                c.circle(x, y, 8, fill=A)
                c.line([(x - 26, y + 30), (x - 8, y + 10)], fill=(*A, 190), w=4)
            c.poly([(dish_c[0] + 40, dish_c[1] - 110), (dish_c[0] + 104, dish_c[1] - 160),
                    (610, 300), (520, 250)], fill=(*A, 34))
        # hut with lit window + grass tufts
        textured(c, "wood", 76, 880, 252, 1010, r=10, seed=108)
        c.poly([(62, 884), (164, 812), (266, 884)], fill=(66, 52, 40), outline=(36, 28, 20), w=3)
        c.rrect(116, 916, 196, 986, 7, fill=(255, 206, 128, 225), outline=(70, 56, 38), w=3)
        c.line([(156, 916), (156, 986)], fill=(70, 56, 38), w=3)
        rng = random.Random(109)
        for i in range(46):
            x = rng.uniform(50, 680); y = rng.uniform(1006, 1052)
            c.line([(x, y), (x + rng.uniform(-7, 7), y - rng.uniform(14, 30))],
                   fill=(86, 122, 78, 210), w=3)
    # ---- radar / microwave ----
    elif kind == "pocket":
        # shirt pocket fabric macro + candy + hand + magnetron glow behind
        magnetron_draw(c.sub(alpha=0.55, scale=0.5, ox=216, oy=-230), t, 360, 660, s=0.95)
        gradient_rect(c, 96, 520, 624, 1010, (86, 112, 152), (44, 62, 92), r=30)
        for i in range(44):
            xx = 108 + i * 12
            c.line([(xx, 532), (xx - 8, 998)], fill=(255, 255, 255, 26), w=2)
            c.line([(xx + 6, 532), (xx - 2, 998)], fill=(0, 0, 0, 34), w=2)
        for i in range(30):
            yy = 540 + i * 16
            c.line([(108, yy), (612, yy + 6)], fill=(0, 0, 0, 22), w=2)
        c.rrect(96, 520, 624, 1010, 30, outline=(30, 42, 62), w=4)
        c.line([(360, 520), (360, 1010)], fill=(30, 42, 62, 170), w=4)
        for i in range(16):
            yy = 544 + i * 30
            c.line([(338, yy), (354, yy)], fill=(240, 228, 196, 220), w=4)
            c.line([(366, yy), (382, yy)], fill=(240, 228, 196, 220), w=4)
        # pocket shape + stitching
        c.poly([(150, 620), (570, 620), (536, 960), (184, 960)], fill=(30, 46, 72, 190),
               outline=(226, 214, 188, 230), w=4)
        for i in range(15):
            x = 162 + i * 28
            c.line([(x, 642), (x + 15, 642)], fill=(240, 228, 196, 235), w=4)
        for i in range(11):
            y = 668 + i * 27
            c.line([(168 + i * 2.6, y), (168 + i * 2.6, y + 14)], fill=(240, 228, 196, 220), w=4)
            c.line([(552 - i * 2.6, y), (552 - i * 2.6, y + 14)], fill=(240, 228, 196, 220), w=4)
        # buttons + collar hint
        for i in range(3):
            c.circle(360, 556 + i * 4, 13, fill=(226, 220, 204), outline=(120, 114, 100), w=2.5)
            break
        candy_draw(c, t, 360, 700, s=1.28, melt=0.25 + 0.75 * p if "melt" in ov else 0.35)
        if "waves" in ov:
            ring_pulse(c, 360, 700, t, col=A, rmax=270, period=1.15, w=7)
            for i in range(3):
                ph = (t * 1.3 + i / 3) % 1
                c.arc(470 - ph * 60, 380 - ph * 30, 660 - ph * 60, 570 - ph * 30,
                      120, 300, fill=(*A, int(235 * (1 - ph))), w=7)
        if "hand" in ov: hand(c, 576, 620, s=1.0, flip=-1)
        if "oven_ghost" in ov:
            oven_draw(c.sub(alpha=0.58 * p, scale=0.62 + 0.30 * p, oy=150 - 60 * p), t, 120, 470, 480, 520,
                      style="countertop")
            ring_pulse(c, 360, 700, t, col=A, rmax=290, period=1.2, w=7)
        if "documents" in ov:
            document_draw(c.sub(alpha=0.85, scale=0.62, ox=-150, oy=210), t, 150, 430, 420, 540,
                          title="RECORDS")
    elif kind == "engineer":
        person(c, 250, 1010, hgt=560, coat=(88, 84, 78), walk=0)
        c.rrect(196, 596, 304, 640, 10, fill=(238, 236, 230), outline=(150, 146, 136), w=2)
        c.text(250, 604, "SPENCER", 21, (52, 50, 46), True, anchor="ma")
        magnetron_draw(c, t, 500, 680, s=0.92, open_p=0.35)
        textured(c, "wood", 60, 990, 660, 1042, r=10, seed=113)
        for i in range(4):
            x = 96 + i * 76
            c.rrect(x, 946, x + 52, 992, 7, fill=[(150, 70, 50), (70, 96, 120), (120, 120, 124), (90, 120, 80)][i])
    elif kind == "magnetron":
        s = 1.0 - (0.34 * p if "shrink" in ov else 0.0)
        magnetron_draw(c, t, 360, 680, s=s, open_p=p if "waves" in ov else 0.45)
        if "dish" in ov:
            c.ell(470, 360, 680, 470, fill=(206, 210, 214), outline=(104, 108, 114), w=4)
            c.ell(498, 378, 652, 452, fill=(166, 172, 180))
            c.line([(575, 452), (575, 560)], fill=(96, 100, 106), w=12)
            for i in range(3):
                ph = (t * 1.2 + i / 3) % 1
                c.arc(360 + ph * 130, 430 - ph * 40, 470 + ph * 130, 540 - ph * 40,
                      -60, 60, fill=(*A, int(220 * (1 - ph))), w=5)
        if "hand" in ov: hand(c, 150, 880, s=0.95, flip=1)
    elif kind == "production":
        conveyor_draw(c, t, y=900)
        for i in range(4):
            x = 130 + i * 160 + ((t * 130) % 160)
            if x > 700: x -= 640
            magnetron_draw(c.sub(scale=0.42, ox=x - 360, oy=190), t, 360, 680, s=0.95)
        for i in range(3):  # factory windows / crates behind handled by bg; add workers
            person(c, 150 + i * 220, 900, hgt=330, coat=(76, 82, 92), walk=t * 4 + i * 2)
    elif kind == "popcorn":
        magnetron_draw(c.sub(scale=0.66, ox=190, oy=-170), t, 360, 680, s=0.95)
        textured(c, "metal", 70, 880, 650, 936, r=12, seed=117)
        rng = random.Random(118)
        popped = p if "popped" in ov else 0.12
        for i in range(26):
            bx = 130 + (i * 67) % 420; by = 862 - (i * 37) % 60
            if rng.random() < popped:
                jump = abs(math.sin(t * 2.6 + i * 1.9)) * 120 * popped
                x, y = bx + math.sin(t * 1.8 + i) * 22, by - jump
                for k in range(5):
                    a = k / 5 * math.tau + i
                    c.circle(x + 17 * math.cos(a), y + 14 * math.sin(a), 17,
                             fill=(250, 244, 226), outline=(206, 186, 150), w=2)
                c.circle(x, y, 15, fill=(246, 226, 182), outline=(206, 186, 150), w=2)
                c.circle(x - 5, y - 6, 5, fill=(255, 252, 240, 220))
            else:
                tremble = math.sin(t * 26 + i * 3) * 2.2
                c.ell(bx - 13 + tremble, by - 19, bx + 13 + tremble, by + 19,
                      fill=(232, 178, 92), outline=(170, 120, 54), w=2.5)
                c.line([(bx, by - 16), (bx, by + 16)], fill=(196, 142, 66, 190), w=3)
        if "waves" in ov: ring_pulse(c, 330, 820, t, col=A, rmax=240, period=1.25, w=5)
        steam(c, 330, 760, t, n=4, hgt=130)
    elif kind == "egg":
        textured(c, "metal", 80, 900, 640, 956, r=12, seed=121)
        if "hob" in ov:
            c.rrect(400, 760, 640, 902, 16, fill=(44, 44, 48), outline=(120, 122, 126), w=3)
            for i in range(3):
                c.ell(428 + i * 8, 800 + i * 8, 612 - i * 8, 872 - i * 8,
                      outline=(232, 110, 70, 235 - i * 55), w=6)
            c.text(520, 716, "ELECTRIC", 24, MUTED, True, anchor="ma")
            magnetron_draw(c.sub(scale=0.5, ox=-190, oy=-160), t, 360, 680, s=0.95)
            c.text(170, 716, "MICROWAVE", 24, A, True, anchor="ma")
        # egg: shell halves + splat
        splat = p if "splat" in ov else 0.25
        cx, cy = 300, 800
        c.ell(cx - 150 * splat - 60, cy + 44, cx + 150 * splat + 60, cy + 104,
              fill=(246, 226, 182, 235))
        c.ell(cx - 74, cy + 30, cx + 74, cy + 96, fill=(250, 240, 214))
        c.circle(cx, cy + 58, 44, fill=(240, 168, 52), outline=(206, 132, 36), w=3)
        c.circle(cx - 15, cy + 42, 13, fill=(255, 214, 130, 220))
        for sgn in (-1, 1):
            c.poly([(cx + sgn * 30, cy + 46), (cx + sgn * 108, cy - 26 - 40 * splat),
                    (cx + sgn * 132, cy + 40), (cx + sgn * 62, cy + 66)],
                   fill=(250, 246, 238), outline=(206, 196, 178), w=3)
        rng = random.Random(122)
        for i in range(int(30 * splat)):
            a = rng.uniform(-2.8, -0.3); rr = rng.uniform(90, 250)
            x, y = cx + rr * math.cos(a), cy + 40 + rr * math.sin(a) * 0.72
            c.circle(x, y, rng.uniform(3, 9), fill=(246, 226, 182, 225))
        person(c, 596, 1010, hgt=430, coat=(226, 224, 218), walk=0)
        steam(c, cx, cy - 30, t, n=3, hgt=110)
    elif kind == "patent":
        document_draw(c, t, title="PATENT", stamp="1945" if "stamp" in ov else None,
                      underline_p=p if "underline" in ov else 0.0,
                      blank_name="blank_name" in ov)
        if "underline" in ov:
            c.rrect(120, 352, 600, 420, 14, fill=(20, 19, 18, 238), outline=A, w=2.5)
            c.text(360, 364, "Method of Treating Foodstuffs", 29, INK, True, anchor="ma")
        hand(c, 620, 920, s=0.85, flip=-1)
    elif kind in ("radarange", "homeoven", "countertop"):
        style = "radarange" if kind == "radarange" else "countertop"
        wdt = 520 if kind == "radarange" else 470
        oven_draw(c, t, x=360 - wdt / 2, y=452, w=wdt, h=540,
                  door_open=p if "door_open" in ov else 0.0, style=style,
                  steam_on="steam" in ov or "ding" in ov)
        if "scale_man" in ov or "height" in ov:
            person(c, 96, 1010, hgt=520, coat=(70, 74, 84))
            c.line([(168, 452), (168, 992)], fill=A, w=4)
            for i in range(7):
                yy = 452 + i * 90
                c.line([(150, yy), (186, yy)], fill=A, w=4)
                c.text(140, yy - 13, str(6 - i), 21, A, True, anchor="ma")
        if "weight" in ov:
            c.rrect(170, 992, 550, 1046, 12, fill=(30, 29, 28), outline=A, w=3)
            for i in range(9):
                xx = 196 + i * 41
                c.line([(xx, 1004), (xx, 1032)], fill=INK, w=3)
            c.line([(360, 992), (360 + 90 * math.sin(t * 1.6), 1034)], fill=A, w=5)
        if "pricetag" in ov:
            tx, ty = 470, 560 + 8 * math.sin(t * 1.8)
            c.line([(tx + 30, ty), (tx + 86, ty - 54)], fill=(200, 190, 166), w=3)
            c.poly([(tx, ty), (tx + 150, ty + 18), (tx + 138, ty + 104), (tx - 8, ty + 82)],
                   fill=(240, 232, 206), outline=(160, 146, 112), w=3)
            c.circle(tx + 24, ty + 24, 9, fill=(250, 248, 240), outline=(160, 146, 112), w=2.5)
            price = "$1,295" if kind == "homeoven" else "$495"
            c.text(tx + 74, ty + 38, price, 36, (52, 48, 40), True, anchor="ma")
        if "kitchen" in ov:
            textured(c, "wood", 40, 992, 680, 1052, r=8, seed=127)
            c.rrect(76, 896, 150, 992, 10, fill=(120, 140, 150))  # kettle-ish
            c.arc(76, 880, 150, 950, 180, 330, fill=(70, 74, 80), w=8)
            c.circle(620, 952, 40, fill=(238, 236, 230), outline=(170, 166, 156), w=3)
            steam(c, 620, 906, t, n=2, hgt=80)
        if "many_ovens" in ov:
            for i in range(5):
                oven_draw(c.sub(alpha=0.5, scale=0.34, ox=-250 + i * 125, oy=330), t,
                          120, 470, 480, 520, style="countertop")
        if "dish" in ov:
            c.ell(40, 330, 250, 440, fill=(206, 210, 214), outline=(104, 108, 114), w=4)
            c.ell(66, 348, 224, 424, fill=(166, 172, 180))
            for i in range(3):
                ph = (t * 1.1 + i / 3) % 1
                c.arc(250 + ph * 90, 350, 360 + ph * 90, 460, -60, 60,
                      fill=(*A, int(220 * (1 - ph))), w=5)
        if "ding" in ov:
            ring_pulse(c, 560, 520, t, col=(140, 240, 180), rmax=90, period=1.2, w=4)
            c.text(560, 404, "DING", 34, (170, 250, 200), True, anchor="ma")
    elif kind == "conveyor":
        conveyor_draw(c, t, y=860)
        for i in range(3):
            x = 150 + i * 220 + ((t * 130) % 220)
            if x > 720: x -= 660
            # plate with food entering oven box
            c.ell(x - 72, 806, x + 72, 850, fill=(238, 236, 230), outline=(170, 166, 156), w=3)
            c.ell(x - 44, 782, x + 44, 824, fill=(206, 140, 70))
            steam(c, x, 776, t + i, n=2, hgt=76)
        oven_draw(c.sub(scale=0.72, oy=-60), t, 120, 470, 480, 520, door_open=0.55,
                  style="radarange")
        if "parts" in ov or "qr_labels" in ov:
            for i in range(3):
                x = 140 + i * 220 + ((t * 130) % 220)
                if x > 720: x -= 660
                carpart_draw(c.sub(scale=0.5, ox=x - 360, oy=210), t, 360, 680, s=0.9)
    elif kind == "trio":
        document_draw(c.sub(scale=0.66, ox=-176, oy=60), t, 150, 430, 420, 540, title="PATENT",
                      stamp="1945")
        for i in range(9):
            bx = 330 + (i * 43) % 150; by = 880 - (i * 31) % 70
            for k in range(5):
                a = k / 5 * math.tau + i
                c.circle(bx + 16 * math.cos(a), by + 13 * math.sin(a), 16,
                         fill=(250, 244, 226), outline=(206, 186, 150), w=2)
            c.circle(bx, by, 14, fill=(246, 226, 182))
        oven_draw(c.sub(scale=0.62, ox=196, oy=110), t, 120, 470, 480, 520, style="radarange")
        if "checks" in ov:
            for i, x in enumerate((150, 360, 570)):
                yy = 420 + 8 * math.sin(t * 2.4 + i * 2)
                c.circle(x, yy, 30, fill=(88, 178, 110), outline=(230, 250, 236), w=3)
                c.line([(x - 14, yy), (x - 4, yy + 12), (x + 16, yy - 13)], fill=(255, 255, 255), w=6)
    # ---- coffee / webcam ----
    elif kind == "pot":
        level = 0.72
        if "level_drop" in ov: level = 0.72 - 0.62 * p
        if "level_wave" in ov: level = 0.45 + 0.34 * math.sin(t * 1.5)
        if "empty_glass" in ov: level = 0.0
        pot_draw(c, t, cy=724, s=1.14, level=max(0.0, level), lamp="lamp" in ov, empty="empty_glass" in ov)
        if "grainy_twin" in ov:
            crt_draw(c.sub(scale=0.52, ox=196, oy=250), t, 130, 470, 460, 430, mode="pot",
                     level=level)
        if "cup" in ov:
            hand(c, 140, 900, s=0.9, flip=1)
            c.rrect(150, 842, 246, 922, 14, fill=(238, 236, 230), outline=(170, 166, 156), w=3)
            c.arc(226, 856, 286, 912, -80, 80, fill=(238, 236, 230), w=11)
            c.ell(158, 838, 238, 860, fill=(104, 62, 34))
            steam(c, 198, 830, t, n=2, hgt=76)
        if "visitors" in ov:
            person(c, 110, 1020, hgt=400, coat=(92, 84, 74), walk=t * 3)
            person(c, 618, 1020, hgt=420, coat=(70, 82, 96), walk=t * 3 + 2)
        if "papers" in ov:
            for i, x in enumerate((84, 540)):
                textured(c, "paper", x, 640 + i * 40, x + 104, 790 + i * 40, r=5, seed=131 + i)
                c.rrect(x + 10, 654 + i * 40, x + 94, 706 + i * 40, 5, fill=(120, 130, 140))
                for j in range(3):
                    c.line([(x + 12, 720 + i * 40 + j * 18), (x + 92, 720 + i * 40 + j * 18)],
                           fill=(110, 104, 92, 200), w=4)
        if "network" in ov:
            for i in range(9):
                a = i / 9 * math.tau
                x, y = 360 + 292 * math.cos(a), 680 + 300 * math.sin(a)
                c.line([(360, 680), (x, y)], fill=(*A, 150), w=3)
                c.rrect(x - 42, y - 30, x + 42, y + 30, 9, fill=(30, 34, 42, 235),
                        outline=(140, 160, 185), w=2.5)
                c.circle(x, y, 9, fill=A if math.sin(t * 3 + i) > 0 else (140, 96, 54))
            ring_pulse(c, 360, 680, t, col=A, rmax=310, period=1.9, w=4)
        if "magazine" in ov:
            textured(c, "paper", 66, 560, 196, 760, r=6, seed=137)
            c.rrect(80, 576, 182, 664, 6, fill=(178, 62, 48))
            c.text(131, 596, "NEWS", 30, INK, True, anchor="ma")
            for j in range(4):
                c.line([(84, 686 + j * 18), (178, 686 + j * 18)], fill=(110, 104, 92, 210), w=5)
        if "camera_on" in ov:
            c.rrect(540, 470, 656, 548, 14, fill=(36, 38, 44), outline=(130, 136, 146), w=3)
            c.circle(598, 509, 27, fill=(20, 28, 40), outline=(150, 180, 220), w=4)
            c.circle(598, 509, 11, fill=(70, 130, 200))
            c.circle(590, 500, 4, fill=(230, 244, 255))
            if int(t * 2) % 2 == 0: c.circle(640, 486, 7, fill=(232, 84, 70))
        if "steam_only" in ov:
            c.text(360, 392, "still just coffee", 30, MUTED, False, anchor="ma")
    elif kind == "corridor":
        pot_draw(c.sub(scale=0.62, oy=120), t, level=0.55)
        if "people" in ov:
            for i in range(6):
                x = 84 + i * 108
                person(c, x, 1030, hgt=300 + (i % 3) * 36,
                       coat=[(88, 84, 78), (70, 82, 96), (96, 76, 70)][i % 3],
                       walk=t * 3.4 + i * 1.7)
            c.rrect(238, 360, 482, 424, 14, fill=(20, 19, 18, 235), outline=A, w=2.5)
            c.text(360, 374, "15 RESEARCHERS", 29, INK, True, anchor="ma")
        if "walker" in ov:
            person(c, 170 + 130 * p, 1020, hgt=460, coat=(88, 84, 78), walk=t * 5.2)
            c.rrect(214 + 130 * p, 800, 282 + 130 * p, 862, 11, fill=(238, 236, 230),
                    outline=(170, 166, 156), w=3)
            c.text(248 + 130 * p, 812, "∅", 34, (178, 62, 48), True, anchor="ma")
        if "doors" in ov:
            c.rrect(252, 356, 468, 420, 14, fill=(20, 19, 18, 235), outline=A, w=2.5)
            c.text(360, 370, "TROJAN ROOM", 30, INK, True, anchor="ma")
    elif kind == "rig":
        pot_draw(c.sub(scale=0.78, ox=-120, oy=90), t, level=0.66)
        # camera on retort stand: lens elements, sensor, cables, screws
        cx, cy = 500, 560
        c.line([(cx + 60, 1010), (cx + 60, cy + 60)], fill=(130, 134, 140), w=13)
        c.rrect(cx - 30, 992, cx + 150, 1026, 10, fill=(52, 54, 58), outline=(26, 26, 30), w=2.5)
        c.line([(cx + 60, cy + 120), (cx, cy + 40)], fill=(110, 114, 120), w=11)
        c.circle(cx + 60, cy + 120, 17, fill=(70, 72, 78), outline=(30, 30, 34), w=2.5)
        textured(c, "plastic", cx - 108, cy - 78, cx + 108, cy + 78, r=22, seed=139)
        c.rrect(cx - 108, cy - 78, cx + 108, cy + 78, 22, outline=(140, 146, 154), w=3)
        for i, r in enumerate((62, 48, 34)):
            c.circle(cx - 30, cy, r, fill=[(24, 34, 52), (34, 62, 96), (70, 130, 200)][i],
                     outline=(170, 200, 235), w=3)
        c.circle(cx - 48, cy - 20, 10, fill=(235, 246, 255, 235))
        c.circle(cx - 18, cy + 14, 6, fill=(190, 222, 255, 200))
        if "power_off" in ov:
            c.rect(cx - 108, cy - 78, cx + 108, cy + 78, fill=(0, 0, 0, int(150 * p)))
            c.text(cx, cy - 128, "OFF", 44, (255, 170, 150), True, anchor="ma")
        else:
            if int(t * 2) % 2 == 0: c.circle(cx + 78, cy - 52, 8, fill=(232, 84, 70))
            ring_pulse(c, cx - 30, cy, t, col=A, rmax=130, period=1.6, w=4)
        screws(c, [(cx - 88, cy - 58), (cx + 88, cy - 58), (cx - 88, cy + 58), (cx + 88, cy + 58)], r=6)
        pts = [(cx + 90, cy + 60), (cx + 150, cy + 220), (cx + 60, cy + 360), (cx + 130, 1010)]
        c.line(pts, fill=(28, 28, 32), w=8)
        if "hands" in ov:
            hand(c, 392, 700, s=0.92, flip=1); hand(c, 626, 660, s=0.92, flip=-1)
        if "names" in ov:
            c.rrect(96, 356, 624, 424, 14, fill=(20, 19, 18, 238), outline=A, w=2.5)
            c.text(360, 372, "Stafford-Fraser  ·  Jardetzky", 28, INK, True, anchor="ma")
    elif kind == "crt":
        mode = "xwindow" if "xwindow" in ov else "pot"
        crt_draw(c, t, mode=mode, level=0.66)
        if "cable" in ov:
            pts = [(120, 760), (60, 900), (150, 1010), (300, 1030)]
            c.line(pts, fill=(28, 28, 32), w=9)
            textured(c, "pcb", 66, 560, 196, 700, r=12, seed=141)
            c.text(131, 706, "FRAME GRABBER", 19, INK, True, anchor="ma")
        if "refresh3" in ov:
            for i in range(3):
                x = 240 + i * 120
                on = int(t * 3) % 3 == i
                c.circle(x, 1010, 26, fill=A if on else (70, 64, 56), outline=INK, w=3)
                c.text(x, 996, str(i + 1), 27, (26, 18, 8) if on else MUTED, True, anchor="ma")
        if "counter" in ov:
            val = int(1_000_000 * ease(p))
            c.rrect(150, 330, 570, 428, 18, fill=(16, 15, 14, 242), outline=A, w=3)
            c.text(360, 348, f"{val:,}", 64, INK, True, anchor="ma")
            c.text(360, 424, "VIEWS", 20, A, True, anchor="ma", spacing=5)
        if "seated" in ov:
            person(c, 120, 1030, hgt=380, coat=(88, 84, 78))
            c.rrect(560, 900, 640, 972, 12, fill=(238, 236, 230), outline=(170, 166, 156), w=3)
            steam(c, 600, 892, t, n=2, hgt=72)
    elif kind == "browser":
        # glass browser window over pot/building
        if "building" in ov:
            for i in range(3):
                bx = 110 + i * 190
                c.rect(bx, 640 - i * 60, bx + 150, 1010, fill=(40, 44, 52))
                _windows(c, bx + 10, 660 - i * 60, 5, 8, 26, 40, t, 300 + i)
            c.poly([(96, 644), (186, 566), (276, 644)], fill=(58, 48, 40))
        pot_draw(c.sub(scale=0.72, oy=130), t, level=0.6)
        x, y, w, h = 96, 380, 528, 430
        glass_panel(c, x, y, x + w, y + h, r=22, a=64)
        c.rrect(x, y, x + w, y + 58, 22, fill=(36, 40, 48, 238))
        for i, col in enumerate([(232, 110, 90), (240, 196, 90), (130, 210, 140)]):
            c.circle(x + 36 + i * 42, y + 29, 12, fill=col)
        c.rrect(x + 160, y + 12, x + w - 26, y + 46, 17, fill=(226, 230, 236))
        c.text(x + 182, y + 17, "coffee-pot.cam.ac.uk", 23, (52, 58, 68), True)
        c.rrect(x + 30, y + 84, x + w - 30, y + h - 30, 16, fill=(18, 24, 22, 205))
        pot_draw(c.sub(scale=0.5, oy=196), t, level=0.6)
        if "uplink" in ov:
            for i in range(4):
                ph = (t * 1.05 + i / 4) % 1
                c.arc(360 - 60 - ph * 130, 470 - ph * 130, 360 + 60 + ph * 130, 590 - ph * 130,
                      200, 340, fill=(*A, int(230 * (1 - ph))), w=5)
    elif kind == "world":
        earth_draw(c, t, cy=640, r=196)
        for i, (x, y) in enumerate([(120, 470), (600, 470), (120, 880), (600, 880)]):
            dark = "dark_screen" in ov and i == 3
            c.rrect(x - 78, y - 58, x + 78, y + 58, 14, fill=(16, 18, 22, 240),
                    outline=(140, 160, 185), w=3)
            if dark:
                c.rrect(x - 62, y - 42, x + 62, y + 42, 9, fill=(10, 12, 18))
                c.text(x, y - 16, "dark", 25, (150, 170, 200), True, anchor="ma")
            else:
                pot_draw(c.sub(scale=0.30, ox=x - 360, oy=y - 700), t, level=0.6)
            c.line([(x, y), (360, 640)], fill=(*A, 130), w=3)
            c.circle(x, y - 72, 6, fill=A if math.sin(t * 3 + i * 1.7) > 0 else (140, 96, 54))
        c.text(120, 382, "CAMBRIDGE", 21, INK, True, anchor="ma")
        c.text(600, 792, "AUSTRALIA", 21, INK, True, anchor="ma")
    elif kind == "tv":
        # old TV shrinking left, desktop pot right
        c.rrect(66, 560, 360, 840, 26, fill=(52, 50, 48), outline=(120, 116, 108), w=3)
        c.rrect(92, 588, 334, 786, 20, fill=(30, 34, 38))
        rng = random.Random(int(t * 12))
        for i in range(260):
            x, y = rng.uniform(100, 326), rng.uniform(596, 778)
            v = rng.randint(60, 220)
            c.rect(x, y, x + 5, y + 4, fill=(v, v, v, 190))
        c.line([(150, 560), (96, 452)], fill=(150, 154, 160), w=6)
        c.line([(276, 560), (340, 448)], fill=(150, 154, 160), w=6)
        c.text(213, 852, "TELEVISION", 24, MUTED, True, anchor="ma")
        crt_draw(c.sub(scale=0.72, ox=170, oy=40), t, 130, 470, 460, 430, mode="pot", level=0.62)
        arrow(c, 330, 500, 470, 500, col=A, w=9, head=26)
    elif kind == "boxes":
        for i, (x, y, s) in enumerate([(150, 900, 190), (360, 930, 220), (570, 900, 180),
                                       (250, 730, 170), (480, 740, 160)]):
            textured(c, "wood", x - s / 2, y - s / 2, x + s / 2, y + s / 2, r=10,
                     tint=(190, 160, 118), seed=143 + i)
            c.line([(x - s / 2, y - s * 0.18), (x + s / 2, y - s * 0.18)], fill=(140, 112, 76, 200), w=9)
            c.line([(x, y - s / 2), (x, y + s / 2)], fill=(140, 112, 76, 170), w=7)
            c.rrect(x - 44, y - 26, x + 44, y + 26, 6, fill=(238, 234, 222))
            c.text(x, y - 15, "LAB", 24, (90, 80, 64), True, anchor="ma")
        pot_draw(c.sub(scale=0.66, oy=-40), t, level=0.4)
        person(c, 108, 1030, hgt=420, coat=(88, 84, 78), walk=t * 4)
    elif kind == "auction":
        c.poly([(250, 1010), (470, 1010), (430, 830), (290, 830)], fill=(74, 58, 44),
               outline=(40, 30, 22), w=3)
        textured(c, "wood", 230, 806, 490, 848, r=10, seed=149)
        pot_draw(c.sub(scale=0.82, oy=-120), t, level=0.3)
        if "gavel" in ov:
            gx, gy = 560, 640 + 26 * abs(math.sin(t * 2.2))
            c.line([(gx, gy), (gx + 86, gy + 86)], fill=(120, 84, 50), w=17)
            c.rrect(gx - 52, gy - 34, gx + 40, gy + 30, 14, fill=(96, 64, 38), outline=(56, 38, 22), w=3)
            c.ell(500, 786, 660, 830, fill=(96, 64, 38), outline=(56, 38, 22), w=3)
            ring_pulse(c, 580, 800, t, col=A, rmax=90, period=1.1, w=4)
        c.rrect(196, 920, 524, 992, 14, fill=(20, 19, 18, 238), outline=A, w=3)
        c.text(360, 936, "SOLD  £3,350", 38, INK, True, anchor="ma")
    elif kind == "phonecall":
        phone_draw(c, t, screen="map", dot=(0.5, 0.42))
        # video-call tiles over map
        for i, (x, y) in enumerate([(252, 520), (468, 520), (252, 740), (468, 740)]):
            c.rrect(x - 82, y - 74, x + 82, y + 74, 18, fill=(34, 40, 52, 238),
                    outline=(150, 170, 195), w=2.5)
            if i == 3:
                pot_draw(c.sub(scale=0.34, ox=x - 360, oy=y - 700), t, level=0.55)
            else:
                person(c, x, y + 66, hgt=150, coat=[(88, 84, 78), (70, 82, 96), (96, 76, 70)][i])
        c.circle(360, 950, 34, fill=(88, 178, 110), outline=(230, 250, 236), w=3)
        c.arc(338, 932, 382, 968, 20, 160, fill=(255, 255, 255), w=8)
    # ---- QR ----
    elif kind == "menu_qr":
        textured(c, "wood", 60, 930, 660, 1030, r=12, seed=151)
        document_draw(c.sub(scale=0.78, ox=-90, oy=30), t, 150, 430, 420, 540, title="MENU")
        qr_modules(c, 330, 640, 210, seed=55)
        c.rrect(300, 880, 570, 936, 12, fill=(20, 19, 18, 238), outline=A, w=2.5)
        c.text(435, 892, "SCAN FOR MENU", 26, INK, True, anchor="ma")
        if "morph_part" in ov:
            carpart_draw(c.sub(alpha=p, scale=0.8, ox=120, oy=90), t, 360, 680, s=0.95)
            ring_pulse(c, 435, 745, t, col=A, rmax=190, period=1.5, w=5)
        hand(c, 130, 900, s=0.9, flip=1)
        c.rrect(96, 800, 176, 900, 12, fill=(238, 236, 230), outline=(170, 166, 156), w=3)
        steam(c, 136, 792, t, n=2, hgt=72)
    elif kind == "carpart":
        carpart_draw(c, t, oil=0.85 if "oil" in ov else 0.25)
        if "away_items" in ov:
            for i, lab in enumerate(["MENU", "PAY", "TICKET"]):
                x = 120 + i * 240; y = 430 - p * 90; a = 1 - p * 0.75
                cc = c.sub(alpha=a)
                cc.rrect(x - 82, y - 52, x + 82, y + 52, 14, fill=(238, 236, 230),
                         outline=(160, 156, 146), w=3)
                cc.text(x, y - 18, lab, 30, (52, 50, 46), True, anchor="ma")
                cc.line([(x - 58, y + 24), (x + 58, y + 24)], fill=(150, 146, 136), w=5)
        if "scan_ok" in ov:
            yy = 520 + (0.5 + 0.5 * math.sin(t * 2.8)) * 330
            c.line([(120, yy), (640, yy)], fill=(*A, 245), w=6)
            c.paste(glow_sprite((255, 180, 90), 110, 80), 250, yy - 110)
            c.circle(612, 452, 34, fill=(88, 178, 110), outline=(230, 250, 236), w=3)
            c.line([(596, 452), (607, 464), (630, 438)], fill=(255, 255, 255), w=7)
        if "browser_layers" in ov:
            for i, lab in enumerate(["WEBSITE", "COUPON"]):
                x, y = 150 + i * 250, 400 - i * 30
                glass_panel(c, x - 110, y - 64, x + 110, y + 64, r=18, a=90)
                c.text(x, y - 20, lab, 29, INK, True, anchor="ma")
                c.line([(x, y + 64), (420, 620)], fill=(*A, 200), w=4)
    elif kind == "qr":
        lift = p if "explode_axes" in ov else 0.25
        qr_modules(c, 160, 500, 400, seed=42, lift=lift)
        if "assemble" in ov:
            rng = random.Random(157)
            for i in range(int(40 * (1 - p))):
                x, y = rng.uniform(90, 630), rng.uniform(420, 980)
                c.rrect(x, y, x + 26, y + 26, 5, fill=(30, 30, 34, 220), outline=(200, 200, 205), w=1.6)
        if "kanji" in ov:
            for i, ch in enumerate(["漢", "字", "情", "報"]):
                x = 190 + i * 112; y = 950 + 8 * math.sin(t * 2.2 + i)
                c.rrect(x - 46, y - 46, x + 46, y + 46, 12, fill=(238, 236, 230),
                        outline=A, w=3)
                c.text(x, y - 34, ch, 58, (34, 34, 38), True, anchor="ma")
        if "explode_axes" in ov:
            arrow(c, 160, 960, 560, 960, col=A, w=8, head=24)
            arrow(c, 610, 900, 610, 500, col=A, w=8, head=24)
            c.text(360, 976, "HORIZONTAL", 24, A, True, anchor="ma")
            c.text(640, 680, "V", 26, A, True, anchor="ma")
        if "count_chars" in ov:
            rng = random.Random(159)
            chars = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"
            for i in range(int(90 * p)):
                x, y = rng.uniform(80, 640), rng.uniform(420, 1000)
                c.text(x, y, rng.choice(chars), rng.randint(18, 34),
                       (*A, rng.randint(110, 235)), True, anchor="ma")
        if "scanline" in ov:
            yy = 500 + (0.5 + 0.5 * math.sin(t * 3.4)) * 400
            c.line([(130, yy), (590, yy)], fill=(*A, 250), w=7)
            c.paste(glow_sprite((255, 180, 90), 130, 90), 230, yy - 130)
            for fx, fy, dxn, dyn in [(128, 468, 1, 1), (592, 468, -1, 1), (128, 932, 1, -1), (592, 932, -1, -1)]:
                c.line([(fx, fy), (fx + dxn * 52, fy)], fill=INK, w=7)
                c.line([(fx, fy), (fx, fy + dyn * 52)], fill=INK, w=7)
        if "vs_barcode" in ov:
            barcode(c.sub(scale=0.62, ox=-190, oy=330), 160, 560, 400, 170, seed=5)
            c.text(170, 1010, "BARCODE", 23, MUTED, True, anchor="ma")
            c.text(520, 1010, "QR  200x", 27, A, True, anchor="ma")
        if "fold_items" in ov:
            for i, lab in enumerate(["PAY", "TICKET", "CERT"]):
                x = 140 + i * 220; y = 400 + p * 90
                cc = c.sub(alpha=1 - p * 0.55)
                cc.rrect(x - 86, y - 54, x + 86, y + 54, 14, fill=(238, 236, 230),
                         outline=(160, 156, 146), w=3)
                cc.text(x, y - 19, lab, 30, (52, 50, 46), True, anchor="ma")
                cc.line([(x, y + 54), (360, 620)], fill=(*A, 200), w=4)
        if "world_morph" in ov:
            for i in range(6):
                x = 80 + i * 112
                person(c, x, 1030, hgt=270 + (i % 3) * 30,
                       coat=[(88, 84, 78), (70, 82, 96), (96, 76, 70)][i % 3], walk=t * 3.6 + i)
        if "hidden_layers" in ov:
            for i, lab in enumerate(["MENU", "PAYMENT", "LOGIN"]):
                y = 430 + i * 66
                glass_panel(c, 150, y - 28, 570, y + 28, r=14, a=110)
                c.text(360, y - 17, lab, 27, INK, True, anchor="ma")
            c.text(360, 960, "WHO PRINTED THIS?", 29, (255, 190, 170), True, anchor="ma")
    elif kind == "barcode":
        barcode(c, 120, 580, 480, 240, seed=5,
                fill_frac=p if "fill20" in ov else 1.0)
        if "fill20" in ov:
            c.rrect(220, 890, 500, 958, 14, fill=(20, 19, 18, 238), outline=A, w=3)
            c.text(360, 904, f"{int(20 * ease(p))} CHARACTERS", 32, INK, True, anchor="ma")
        if "oil" in ov:
            rng = random.Random(163)
            for i in range(14):
                ox, oy = rng.uniform(110, 560), rng.uniform(560, 800)
                c.ell(ox, oy, ox + rng.uniform(40, 120), oy + rng.uniform(18, 52),
                      fill=(26, 24, 20, int(185 * p)))
            if "scan_fail" in ov:
                yy = 580 + (0.5 + 0.5 * math.sin(t * 5.2)) * 240
                c.line([(100, yy), (620, yy)], fill=(232, 110, 90, 245), w=6)
                c.circle(612, 500, 36, fill=(198, 70, 56), outline=(255, 220, 210), w=3)
                c.line([(596, 484), (628, 516)], fill=(255, 255, 255), w=8)
                c.line([(628, 484), (596, 516)], fill=(255, 255, 255), w=8)
        if "stretch" in ov:
            hand(c, 120, 760, s=1.0, flip=1); hand(c, 606, 760, s=1.0, flip=-1)
            for i in range(16):
                x = 170 + i * 26; y = 500 - 30 * math.sin(i / 2.4 + t * 2)
                c.text(x, y, "ABCDEFGHJKLMNPQR"[i], 27, (*A, 225), True, anchor="ma")
        person(c, 110, 1030, hgt=360, coat=(76, 82, 92))
    elif kind == "lenspack":
        for i in range(3):
            x = 150 + i * 210
            c.rrect(x - 84, 560, x + 84, 900, 20, fill=(238, 242, 246),
                    outline=(150, 164, 178), w=3)
            gradient_rect(c, x - 84, 560, x + 84, 680, (96, 150, 190), (64, 110, 152), r=20)
            c.text(x, 588, "LENS", 30, INK, True, anchor="ma")
            c.circle(x, 760, 52, fill=(206, 228, 242), outline=(120, 160, 190), w=3)
            c.circle(x, 760, 30, fill=(150, 196, 228, 180))
            c.circle(x - 14, 744, 10, fill=(255, 255, 255, 220))
            qr_modules(c, x - 40, 822, 80, seed=167 + i)
        textured(c, "wood", 50, 900, 670, 952, r=10, seed=168)
        c.text(360, 970, "FIRST GENERAL PRODUCTS", 25, INK, True, anchor="ma")
    elif kind == "document":
        document_draw(c, t, title="QR SPEC", stamp="ISO 2000" if "iso_stamp" in ov else None)
        if "unlock" in ov:
            cx, cy = 360, 640
            c.rrect(cx - 62, cy - 10, cx + 62, cy + 96, 18, fill=A, outline=(120, 72, 24), w=3)
            c.arc(cx - 42, cy - 86, cx + 42, cy + 6, 180, 360 - 90 * p, fill=(170, 174, 180), w=15)
            c.circle(cx, cy + 34, 15, fill=(52, 36, 18))
            c.rrect(cx - 7, cy + 40, cx + 7, cy + 72, 6, fill=(52, 36, 18))
        if "map" in ov:
            earth_draw(c.sub(scale=0.52, oy=300), t, cy=680, r=215)
    elif kind == "labels":
        rng = random.Random(171)
        for i in range(12):
            x = 110 + (i % 4) * 168; y = 520 + (i // 4) * 190
            pop = ease(min(1, max(0, p * 1.6 - i * 0.05)))
            cc = c.sub(alpha=pop, scale=0.7 + 0.3 * pop, ox=x - 360, oy=y - 700)
            qr_modules(cc, 300, 640, 120, seed=180 + i)
            cc.text(360, 786, ["PART", "FOOD", "PHARMA", "TICKET"][i % 4], 21, INK, True, anchor="ma")
    elif kind == "oldphone":
        # chunky 2002 phone with camera
        x, y, w, h = 230, 420, 260, 560
        c.paste(shadow_sprite(170, 38, 165), 190, 972)
        textured(c, "plastic", x, y, x + w, y + h, r=42, tint=(120, 150, 180), seed=173)
        c.rrect(x, y, x + w, y + h, 42, outline=(70, 84, 100), w=3.5)
        c.rrect(x + 28, y + 44, x + w - 28, y + 264, 16, fill=(24, 34, 30), outline=(90, 110, 100), w=3)
        qr_modules(c, x + 62, y + 66, w - 124, seed=88)
        yy = y + 60 + (0.5 + 0.5 * math.sin(t * 2.8)) * 210
        c.line([(x + 40, yy), (x + w - 40, yy)], fill=(*A, 245), w=5)
        c.circle(x + w / 2, y + 34, 9, fill=(40, 60, 90), outline=(170, 200, 230), w=2.5)
        for r_ in range(4):
            for col_ in range(3):
                bx = x + 36 + col_ * 66; by = y + 300 + r_ * 58
                c.rrect(bx, by, bx + 52, by + 42, 12, fill=(226, 230, 236), outline=(130, 140, 152), w=2)
                c.text(bx + 26, by + 7, str((r_ * 3 + col_ + 1) % 10), 25, (52, 58, 68), True, anchor="ma")
        hand(c, 150, 900, s=1.0, flip=1); hand(c, 576, 900, s=1.0, flip=-1)
        c.rrect(238, 330, 482, 392, 14, fill=(20, 19, 18, 238), outline=A, w=2.5)
        c.text(360, 344, "2002", 34, INK, True, anchor="ma")
    elif kind == "surfaces":
        for i, (x, lab) in enumerate([(130, "TABLE"), (360, "STATION"), (590, "SHOP")]):
            textured(c, "wood" if i == 0 else "concrete", x - 104, 560, x + 104, 920, r=16,
                     seed=177 + i)
            qr_modules(c, x - 62, 620, 124, seed=190 + i)
            c.text(x, 776, lab, 25, INK, True, anchor="ma")
            if "interfaces" in ov:
                glass_panel(c, x - 88, 806, x + 88, 896, r=14, a=90)
                c.text(x, 820, "TAP / SCAN", 22, INK, True, anchor="ma")
                ring_pulse(c, x, 682, t + i * 0.4, col=A, rmax=104, period=1.5, w=4)
            if "hands_scan" in ov:
                hand(c, x + 74, 900, s=0.72, flip=-1)
                c.rrect(x + 6, 796, x + 92, 936, 16, fill=(26, 28, 34), outline=(150, 160, 172), w=3)
                c.rrect(x + 16, 810, x + 82, 906, 10, fill=(52, 72, 84))
                yy = 820 + (0.5 + 0.5 * math.sin(t * 3 + i * 2)) * 76
                c.line([(x + 20, yy), (x + 78, yy)], fill=(*A, 245), w=4)
    elif kind == "sticker":
        carpart_draw(c.sub(scale=0.9, oy=60), t, 360, 680, s=0.95)
        # peeling sticker over the real code
        peel = 0.35 + 0.65 * p
        x, y, s = 250, 540, 250
        c.rrect(x + 10, y + 14, x + s + 10, y + s + 14, 18, fill=(0, 0, 0, 110))
        qr_modules(c, x, y, s, seed=201)
        c.poly([(x + s, y), (x + s - 90 * peel, y), (x + s, y + 90 * peel)],
               fill=(226, 222, 210), outline=(160, 154, 140), w=2.5)
        c.poly([(x + s, y), (x + s - 90 * peel, y + 18 * peel), (x + s - 18 * peel, y + 90 * peel)],
               fill=(196, 190, 172, 220))
        c.text(360, 850, "A STICKER OVER A CODE", 28, (255, 190, 170), True, anchor="ma")
        hand(c, 590, 560, s=0.92, flip=-1)
    elif kind == "destination":
        phone_draw(c, t, screen="destination")
        if "finger_stop" in ov:
            hand(c, 560, 900, s=1.02, flip=-1)
            ring_pulse(c, 360, 800, t, col=(232, 110, 90), rmax=120, period=1.3, w=5)
            c.rrect(150, 330, 570, 402, 16, fill=(20, 19, 18, 242), outline=(232, 110, 90), w=3)
            c.text(360, 346, "CHECK THE DESTINATION", 31, INK, True, anchor="ma")
    elif kind == "qrdoor":
        # QR as doorway opening onto factory
        x, y, s = 170, 450, 380
        c.rrect(x - 26, y - 26, x + s + 26, y + s + 190, 22, fill=(30, 29, 28),
                outline=A, w=4)
        conveyor_draw(c.sub(scale=0.62, oy=210), t, y=860)
        carpart_draw(c.sub(scale=0.55, oy=120), t, 360, 680, s=0.9)
        door_w = s * (1 - 0.72 * p)
        qr_modules(c, x, y, door_w, seed=42, lift=0.4)
        c.paste(glow_sprite((255, 200, 120), 170, int(110 * p)), 190, 560)
        c.circle(x + door_w - 26, y + s / 2, 13, fill=A, outline=(90, 54, 18), w=3)
        c.text(360, 960, "THE SMALLEST DOORWAY", 29, INK, True, anchor="ma")
    else:
        qr_modules(c, 210, 520, 300, seed=42)

# ---------- scene composition, captions, finish ----------
_FINISH = {}
def _finish_assets(w, h):
    key = (w, h)
    if key in _FINISH: return _FINISH[key]
    from PIL import Image
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w]
    dx = (xx - w / 2) / (w * 0.72); dy = (yy - h / 2) / (h * 0.62)
    vig = np.clip(dx ** 2 + dy ** 2, 0, 1) ** 1.6
    varr = np.zeros((h, w, 4), np.uint8)
    varr[..., 3] = (vig * 128).astype(np.uint8)
    vignette = Image.fromarray(varr, "RGBA")
    rng = np.random.default_rng(7)
    grains = []
    for i in range(8):
        g = rng.standard_normal((h // 2, w // 2)) * 13
        garr = np.zeros((h // 2, w // 2, 4), np.uint8)
        gv = np.clip(128 + g, 0, 255).astype(np.uint8)
        garr[..., 0] = gv; garr[..., 1] = gv; garr[..., 2] = gv
        garr[..., 3] = 26
        grains.append(Image.fromarray(garr, "RGBA").resize((w, h), Image.BILINEAR))
    # grade LUT: lifted teal shadows, warm highlights, gentle S-curve
    lut = []
    for ch in range(3):
        table = []
        for v in range(256):
            x = v / 255
            y = x + 0.10 * math.sin((x - 0.5) * math.pi) * (0.5 - abs(x - 0.5)) * 2
            if ch == 0: y += (x - 0.5) * 0.045 + 0.012
            if ch == 1: y += 0.006
            if ch == 2: y += (0.5 - x) * 0.05
            table.append(max(0, min(255, int(y * 255))))
        lut.extend(table)
    fg = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    from PIL import ImageDraw, ImageFilter
    fd = ImageDraw.Draw(fg)
    fd.ellipse([-190, 1060, 150, 1400], fill=(5, 5, 6, 215))
    fd.ellipse([570, 1090, 920, 1420], fill=(5, 5, 6, 205))
    fd.rounded_rectangle([-60, 1190, 240, 1330], radius=40, fill=(5, 5, 6, 190))
    fd.rounded_rectangle([540, 1210, 800, 1340], radius=40, fill=(5, 5, 6, 185))
    fg = fg.filter(ImageFilter.GaussianBlur(16))
    _FINISH[key] = (vignette, grains, lut, fg)
    return _FINISH[key]

class Scene:
    def __init__(self, ep, lines, ss=1.25):
        self.ep, self.lines, self.ss = ep, lines, ss
        self.words = [w for ln in lines for w in ln["words"]]
        self.duration = lines[-1]["end"] + 0.7

    def line_at(self, t):
        idx = 0
        for i, ln in enumerate(self.lines):
            if t >= ln["start"] - 0.001: idx = i
        return idx

    def frame(self, t, clean=False):
        from PIL import Image
        ss = self.ss
        W, H = int(720 * ss), int(1280 * ss)
        img = Image.new("RGB", (W, H), DARK)
        cam = math.sin(t * 0.13) * 15 + math.sin(t * 0.041) * 8
        if t < 12:  # hook camera: faster parallax travel, easing out by 12s
            cam += math.sin(t * 0.85) * 26 * (1 - t / 12)
        zoom = 1.0 + 0.028 * (0.5 + 0.5 * math.sin(t * 0.21))
        c = C(img, ss, scale=zoom, ox=cam * 0.35, oy=math.sin(t * 0.09) * 7)
        BACKGROUNDS[self.ep["theme"]](c, t, cam)
        idx = self.line_at(t)
        ln = self.lines[idx]
        p = ease((t - ln["trigger_at"]) / 0.45) if t >= ln["trigger_at"] else 0.0
        # floor reflection sheen under anchor
        c.ell(150, 1006, 570, 1086, fill=(255, 210, 150, 26))
        c.ell(210, 1022, 510, 1072, fill=(255, 225, 185, 30))
        # anchor transition: previous morphs out, current in (no hard cut)
        if idx > 0 and p < 1.0:
            prev = self.lines[idx - 1]
            if prev["anchor"] != ln["anchor"]:
                draw_anchor(c.sub(alpha=1 - p, scale=0.965, oy=14 * p), t, prev["anchor"],
                            set(prev["overlays"]), 1.0, self.ep)
                draw_anchor(c.sub(alpha=max(p, 0.001), scale=(0.955 + 0.045 * p) * (0.93 + 0.07 * min(1.0, t / 12.0) if t < 12 else 1.0), oy=18 * (1 - p)),
                            t, ln["anchor"], set(ln["overlays"]), p, self.ep)
            else:  # same anchor: it stays, only its layers transform
                draw_anchor(c, t, ln["anchor"], set(ln["overlays"]), p, self.ep)
        else:
            # hook density: continuous push-in through the first 12s so the
            # opening beats register as motion, not a held slide
            hook_scale = 0.93 + 0.07 * min(1.0, t / 12.0) if t < 12 else 1.0
            draw_anchor(c.sub(scale=hook_scale), t, ln["anchor"], set(ln["overlays"]),
                        max(p, 0.001) if t >= ln["trigger_at"] else 0.0, self.ep)
        if not clean:
            self._typography(c, t, ln, p, idx)
        # foreground silhouettes (nearest parallax layer, blurred)
        vignette, grains, lut, fg = _finish_assets(W, H)
        fg_big = fg.resize((W, H), Image.BILINEAR)
        img.paste(fg_big, (int(cam * 1.5 * ss), 0), fg_big)
        # shared finish: grade + vignette + grain (one pass, every episode)
        img = img.point(lut)
        img.paste(vignette, (0, 0), vignette)
        grain = grains[int(t * 30) % 8]
        img.paste(grain, (0, 0), grain)
        return img

    def _typography(self, c, t, ln, p, idx):
        # kicker + progress
        kicker = self.ep["slug"].replace("-", " ").upper()
        c.text(360, 30, kicker, 20, (*MUTED, 215), True, anchor="ma", spacing=5)
        total = self.duration
        c.rect(0, 0, 720, 5, fill=(255, 255, 255, 36))
        c.rect(0, 0, 720 * min(1, t / total), 5, fill=ACCENT)
        # caption: current sentence, word by word, current underlined
        spoken = [w for w in ln["words"] if w[1] <= t]
        if not spoken and idx > 0:
            spoken = self.lines[idx - 1]["words"][-4:]
            cur_text = None
        else:
            cur_text = spoken[-1][0] if spoken else None
        phrase = spoken[-5:]
        if len(phrase) < 3 and idx > 0:
            phrase = (self.lines[idx - 1]["words"][-(3 - len(phrase)):] + phrase) if phrase else phrase
        if phrase:
            size = 46
            texts = [w[0] for w in phrase]
            while size > 26 and sum(c.textw(x + " ", size, True) for x in texts) > 648:
                size -= 2
            widths = [c.textw(x + " ", size, True) for x in texts]
            x = (720 - sum(widths)) / 2; y = 72
            # caption scrim
            c.rrect(x - 22, y - 12, x + sum(widths) + 8, y + size + 30, 18, fill=(8, 8, 9, 168))
            for (wtext, ws, we), ww in zip(phrase, widths):
                is_now = cur_text is not None and wtext == cur_text and ws == phrase[-1][1]
                c.text(x + 2, y + 3, wtext, size, (0, 0, 0, 190), True)
                c.text(x, y, wtext, size, INK if is_now else MUTED, True)
                if is_now:
                    uw = c.textw(wtext, size, True)
                    c.rrect(x, y + size + 10, x + uw, y + size + 17, 3, fill=ACCENT)
                x += ww
        # label chip pinned, leader line to anchor
        if ln.get("label") and p > 0.02:
            cc = c.sub(alpha=p, oy=-12 * (1 - p))
            wdt = label_chip(cc, 44, 196, ln["label"])
            cc.line([(44 + 20, 242), (150, 330)], fill=(*ACCENT, 210), w=3.4)
            cc.circle(150, 334, 6, fill=ACCENT)
        # hero number, count-up on trigger word
        if ln.get("hero") and p > 0.02:
            hero_number(c.sub(alpha=p), 360, 266, ln["hero"], p=p, size=76)
        # event pulse tick at bottom on trigger + expanding anchor ring:
        # the visual hit itself, word-locked, detector-visible
        dt = t - ln["trigger_at"]
        if 0 <= dt < 0.3:
            c.rect(0, 1270, 720 * (1 - dt / 0.3), 1280, fill=ACCENT)
        if 0 <= dt < 0.5:
            if t < 12:  # hook trigger flash: detector-visible visual hit
                c.rect(-40, -40, 760, 1320, fill=(*ACCENT, int(52 * (1 - dt / 0.5))))
            ph = dt / 0.5
            r = 90 + ph * 240
            c.ell(360 - r, 700 - r * 0.78, 360 + r, 700 + r * 0.78,
                  outline=(*ACCENT, int(210 * (1 - ph))), w=7)
            c.ell(360 - r * 0.72, 700 - r * 0.56, 360 + r * 0.72, 700 + r * 0.56,
                  outline=(255, 225, 185, int(150 * (1 - ph))), w=4)

def thumbnail(scene, ep, out):
    """1080x1920 packaging thumbnail from clean hero frame."""
    from PIL import Image, ImageDraw
    ln = scene.lines[ep["thumb_line"] - 1]
    old_ss = scene.ss; scene.ss = 1.5
    img = scene.frame(min(ln["trigger_at"] + 0.95, ln["end"] - 0.12), clean=True)
    scene.ss = old_ss
    c = C(img, 1.5)
    for i in range(44):
        yy = i * 13
        c.rect(-20, yy / 1.5, 740, (yy + 14) / 1.5, fill=(5, 5, 6, int(222 * (1 - i / 44))))
    kicker = ep["title"].upper()
    ks = 30
    while c.textw(kicker, ks, True) > 640 and ks > 16: ks -= 2
    c.text(360, 52, kicker, ks, ACCENT, True, anchor="ma", spacing=2)
    size = 118
    while c.textw(ep["thumb_text"], size, True) > 656 and size > 40: size -= 5
    tw = c.textw(ep["thumb_text"], size, True)
    c.text(363, 104, ep["thumb_text"], size, (0, 0, 0, 200), True, anchor="ma")
    c.text(360, 100, ep["thumb_text"], size, INK, True, anchor="ma")
    c.rect(360 - tw / 2, 100 + size + 18, 360 + tw / 2, 100 + size + 30, fill=ACCENT)
    ss2 = 36
    while c.textw(ep["thumb_sub"], ss2, True) > 640 and ss2 > 18: ss2 -= 2
    c.text(360, 100 + size + 48, ep["thumb_sub"], ss2, INK, True, anchor="ma", spacing=2)
    img.save(out)
    return out
