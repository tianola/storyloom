"""Shared photographic finishing core for every Storyloom episode.

One core, short and long: scaled strokes (native resolution must look
sharper, not thinner), soft contact shadows, an out-of-focus foreground
plane for parallax depth, and a single shared finishing pass
(grade + vignette + deterministic animated grain). Episode renderers
(wifi.py today, the smoke/anchor renderer, future templates) import this
instead of re-inventing flat 2D per episode. Numbers live in config.json
under "quality"; this module only executes them.
"""
from __future__ import annotations

import math
import random


class ScaledDraw:
    """ImageDraw wrapper: stroke widths/radii scale with canvas width.

    Scene geometry is proportional (fractions of w/h) but stroke widths and
    corner radii are authored as fixed pixels at a reference width. Without
    this a native 1080/1920 render looks thinner/flatter than the draft
    instead of sharper. Coordinates pass through; only width/radius scale.
    """

    def __init__(self, draw, scale):
        self._d = draw
        self._s = max(0.5, scale)

    def __getattr__(self, name):
        fn = getattr(self._d, name)
        if not callable(fn):
            return fn
        s = self._s

        def call(*args, **kwargs):
            if kwargs.get("width"):
                kwargs["width"] = max(1, round(kwargs["width"] * s))
            if name == "rounded_rectangle" and len(args) > 1 \
                    and isinstance(args[1], (int, float)):
                args = (args[0], max(1, round(args[1] * s))) + args[2:]
            if kwargs.get("radius"):
                kwargs["radius"] = max(1, round(kwargs["radius"] * s))
            return fn(*args, **kwargs)

        return call


class Finisher:
    """Per-episode cache + finishing pass. One instance per render."""

    def __init__(self, quality: dict | None = None):
        self.q = quality or {}
        self._cache = {}

    def _cached(self, key, builder):
        if key not in self._cache:
            self._cache[key] = builder()
        return self._cache[key]

    def soft_shadow(self, img, cx, cy, rw, rh, alpha=120):
        """Blurred elliptical contact shadow pasted onto an RGB base.

        Base stays RGB: ImageDraw "RGBA" blending needs an RGB target,
        otherwise alpha is stored then dropped by convert("RGB") and every
        translucent glow turns opaque (proven on the first Wi-Fi stills).
        """
        from PIL import Image, ImageDraw, ImageFilter
        key = ("shadow", int(rw), int(rh), alpha)

        def build():
            pad = max(8, int(rh * 0.9))
            spr = Image.new("RGBA", (int(rw * 2 + pad * 2), int(rh * 2 + pad * 2)),
                            (0, 0, 0, 0))
            ImageDraw.Draw(spr).ellipse([pad, pad, pad + rw * 2, pad + rh * 2],
                                        fill=(0, 0, 0, alpha))
            return spr.filter(ImageFilter.GaussianBlur(max(2, rh * 0.45)))

        spr = self._cached(key, build)
        img.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)

    def foreground(self, img, cam=0.0, alpha=200):
        """Out-of-focus foreground framing (door edges + blurred leaves).

        Gives a flat cutaway a near plane; it drifts most with the camera,
        which is what sells parallax against the back wall.
        """
        from PIL import Image, ImageDraw, ImageFilter
        w, h = img.size
        key = ("fg", w, h, alpha)

        def build():
            lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            dd.rectangle([-int(w * .10), 0, int(w * .035), h], fill=(5, 5, 6, 235))
            dd.rectangle([int(w * .972), 0, w + int(w * .10), h], fill=(5, 5, 6, 220))
            for i in range(7):
                for side in (0, 1):
                    bx = int(w * (.02 + .035 * i)) if side == 0 else int(w * (.98 - .035 * i))
                    by = h - int(h * (.015 + .028 * ((i * 3) % 4)))
                    dd.ellipse([bx - int(w * .09), by - int(h * .05),
                                bx + int(w * .09), by + int(h * .05)],
                               fill=(7, 10, 8, alpha))
            return lay.filter(ImageFilter.GaussianBlur(max(6, w // 90)))

        lay = self._cached(key, build)
        img.paste(lay, (int(cam * 1.9), 0), lay)

    def finish(self, img, t, fps=30):
        """Single shared finishing pass: vignette, animated grain, grade.

        Deterministic grain cycle (reproducible renders). Grain values are
        small and centred: ImageChops.add with scale>1 would divide the
        whole image (that bug made the first Wi-Fi stills near-black).
        """
        from PIL import Image, ImageChops, ImageEnhance
        w, h = img.size
        vig_strength = float(self.q.get("vignette_strength", 0.42))

        def vignette():
            small = Image.new("L", (w // 8, h // 8), 0)
            px = small.load()
            for yy in range(small.height):
                for xx in range(small.width):
                    dx = (xx / small.width - 0.5) * 2
                    dy = (yy / small.height - 0.5) * 2
                    dist = min(1.0, (dx * dx * 0.85 + dy * dy * 0.62) ** 0.5)
                    px[xx, yy] = int(255 * (1 - vig_strength
                                            * max(0.0, dist - 0.42) ** 1.6 / 0.58 ** 1.6))
            return small.resize((w, h), Image.BICUBIC).convert("RGB")

        img = ImageChops.multiply(img, self._cached(("vig", w, h), vignette))
        grain_div = int(self.q.get("grain_divisor", 16))

        def grain(seed):
            rng = random.Random(1000 + seed)
            gw, gh = w // 2, h // 2
            noise = Image.frombytes("L", (gw, gh), rng.randbytes(gw * gh))
            return noise.resize((w, h), Image.BILINEAR).point(
                lambda v: v // grain_div).convert("RGB")

        frame_no = int(t * fps)
        img = ImageChops.add(
            img, self._cached(("grain", w, h, frame_no % 4),
                              lambda: grain(frame_no % 4)),
            scale=1.0, offset=-8)
        img = ImageEnhance.Color(img).enhance(float(self.q.get("grade_saturation", 1.06)))
        img = ImageEnhance.Contrast(img).enhance(float(self.q.get("grade_contrast", 1.03)))
        return img


def gradient_wall(draw, w, h, top_y, bot_y, top_col, bot_col, strips=28, x0=0.04, x1=0.96):
    """Vertical light-gradient wall instead of one flat fill."""
    def mix(c1, c2, p):
        return tuple(int(a + (b - a) * p) for a, b in zip(c1, c2))
    for i in range(strips):
        yy0 = int(h * (top_y + (bot_y - top_y) * i / strips))
        yy1 = int(h * (top_y + (bot_y - top_y) * (i + 1) / strips)) + 1
        draw.rectangle([int(w * x0), yy0, int(w * x1), yy1],
                       fill=mix(top_col, bot_col, i / max(1, strips - 1)))


def plaster_texture(draw, w, h, seed=42, count=220, scale=1.0):
    """Deterministic plaster speckle; subtle, never starfield."""
    rng = random.Random(seed)
    for _ in range(count):
        sx = rng.uniform(w * .05, w * .95)
        sy = rng.uniform(h * .17, h * .81)
        a = rng.randint(3, 9)
        r = 2.0 * scale
        draw.ellipse([sx, sy, sx + r, sy + r],
                     fill=(255, 246, 230, a) if rng.random() < .5 else (0, 0, 0, a + 3))


def dust_motes(draw, w, h, t, scale=1.0, cam=0.0, count=26):
    """Drifting dust in the light shaft: continuous micro-animation."""
    for i in range(count):
        ph = (t * .018 * (1 + (i % 5) * .22) + i / count) % 1.0
        mx = w * (.14 + .34 * ph) + math.sin(t * .7 + i * 2.1) * w * .008 + cam
        my = h * (.30 + .48 * ph) + math.cos(t * .5 + i * 1.7) * h * .006
        r = (1.4 + (i % 3)) * scale
        draw.ellipse([mx - r, my - r, mx + r, my + r],
                     fill=(220, 228, 240, 30 + (i % 4) * 10))
