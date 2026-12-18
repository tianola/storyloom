"""Wi-Fi sensing short: one router anchor, the room transforms around it.

Voice-first episode renderer on the remake core (config/moves/qc/sound).
Every storyboard line declares a trigger word; the visual event starts on
that word's exact Kokoro duration-tensor mark. The anchor (router, centre-
low in a dressed room cutaway) never cuts away; layers open around it.
Accent #d9822b always means the hidden layer: radio field, CSI, skeleton,
presence data. Captions build word by word, current word accent-underlined.
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

from .finish import Finisher, ScaledDraw, dust_motes, gradient_wall, plaster_texture
from .moves import progress
from .render import _font, _hex, _loudnorm_second_pass
from .sound import loudnorm_filter
from .voice import Word

ROOT = Path(__file__).resolve().parents[1]


def load_episode(ep_dir):
    """Storyboard + exact word marks + manifest offsets -> lines with times."""
    ep = Path(ep_dir)
    board = json.loads((ep / "storyboard.json").read_text(encoding="utf-8"))
    marks = json.loads((ep / "vo" / "word_marks-en.json").read_text(encoding="utf-8"))
    manifest = json.loads((ep / "vo" / "manifest-en.json").read_text(encoding="utf-8"))
    sr = manifest["sampleRate"]
    offsets = {u["id"]: u["startSample"] / sr for u in manifest["utterances"]}
    lines, words = [], []
    for row in board["lines"]:
        off = offsets[row["id"]]
        line_words = [Word(w, off + a, off + b, row["id"]) for w, a, b in marks[row["id"]]["words"]]
        trigger = row["word_cue"]["trigger_word"].lower().strip(".,")
        trig = next((w for w in line_words if w.clean == trigger), line_words[-1])
        lines.append({**row, "words": line_words, "start": line_words[0].start,
                      "end": line_words[-1].end, "trigger_at": trig.start})
        words.extend(line_words)
    duration = manifest["totalSamples"] / sr
    return board, lines, words, duration


def _lerp(a, b, p):
    return a + (b - a) * p


def _mix(c1, c2, p):
    return tuple(int(_lerp(a, b, p)) for a, b in zip(c1, c2))


class Scene:
    def __init__(self, mode, lines):
        self.mode, self.lines = mode, lines
        pal = mode.palette
        self.base = _hex(pal["base_dark"]); self.ink = _hex(pal["ink"])
        self.muted = _hex(pal["muted"]); self.accent = _hex(pal["accent_hidden_layer"])
        self.warm = _hex(pal["practical_light_only"])
        self.s = 1.0          # canvas scale vs the 720-wide authoring size
        self.cam = 0.0        # parallax camera drift, px at current canvas
        self._img = None
        self._cache = {}
        self.finisher = Finisher(mode.config.get("quality", {}))

    def line_at(self, t):
        cur = self.lines[0]
        for line in self.lines:
            if t >= line["start"] - 0.001:
                cur = line
        return cur

    def p(self, line, t, dur=0.45):
        return progress(t, line["trigger_at"], dur)

    # -- photographic finish helpers --------------------------------------
    def _cached(self, key, builder):
        if key not in self._cache:
            self._cache[key] = builder()
        return self._cache[key]

    def _composite(self, layer, xy=(0, 0)):
        # base stays RGB: ImageDraw "RGBA" blending needs an RGB target,
        # otherwise alpha is stored then dropped by convert("RGB") and
        # every translucent glow turns opaque (first stills proved it)
        if self._img is not None:
            self._img.paste(layer, xy, layer)

    def _soft_shadow(self, cx, cy, rw, rh, alpha=120):
        if self._img is not None:
            self.finisher.soft_shadow(self._img, cx, cy, rw, rh, alpha)

    def _finish(self, img, t):
        return self.finisher.finish(img, t, fps=self.mode.fps)

    def _foreground(self, w, h):
        if self._img is not None:
            self.finisher.foreground(self._img, cam=self.cam, alpha=150)

    # -- set dressing -----------------------------------------------------
    def room(self, d, w, h, t, glow=0.0):
        wall = _mix((38, 36, 34), (74, 50, 28), glow)
        bg = int(self.cam * 0.35)     # back-wall plane
        mid = int(self.cam)           # furniture plane
        d.rectangle([0, 0, w, h], fill=self.base)
        # wall: vertical light gradient + plaster texture (shared core),
        # cool window light shaft + drifting dust motes (micro-animation)
        gradient_wall(d, w, h, .165, .815, _mix(wall, (86, 74, 58), 0.35),
                      _mix(wall, (10, 9, 8), 0.45))
        plaster_texture(d, w, h, scale=self.s)
        shaft = [(int(w*.10)+bg, int(h*.30)), (int(w*.32)+bg, int(h*.30)),
                 (int(w*.62), int(h*.82)), (int(w*.30), int(h*.82))]
        d.polygon(shaft, fill=(150, 170, 205, 8))
        d.polygon([(int(w*.16)+bg, int(h*.30)), (int(w*.26)+bg, int(h*.30)),
                   (int(w*.52), int(h*.82)), (int(w*.38), int(h*.82))],
                  fill=(170, 190, 220, 6))
        dust_motes(d, w, h, t, scale=self.s, cam=bg)
        # wall panels + skirting
        for x in range(int(w*.04), int(w*.96), int(w*.115)):
            d.line([(x, int(h*.165)), (x, int(h*.815))], fill=(255, 255, 255, 16), width=2)
        d.line([(int(w*.04), int(h*.165)), (int(w*.96), int(h*.165))], fill=(140, 132, 118, 160), width=3)
        # window with blinds + moon (left)
        wx, wy, ww, wh = int(w*.07)+bg, int(h*.21), int(w*.25), int(h*.34)
        d.rounded_rectangle([wx, wy, wx+ww, wy+wh], 10, fill=(16, 22, 34), outline=(110, 104, 94), width=4)
        d.ellipse([wx+ww*.58, wy+wh*.10, wx+ww*.82, wy+wh*.30], fill=(214, 208, 188))
        for i in range(7):
            y = wy + int(wh*(.08+i*.13))
            d.line([(wx+6, y), (wx+ww-6, y+8)], fill=(90, 96, 110, 170), width=5)
        d.line([(wx+ww//2, wy), (wx+ww//2, wy+wh)], fill=(110, 104, 94), width=4)
        # picture frame (right wall)
        px, py = int(w*.70)+bg, int(h*.23)
        d.rounded_rectangle([px, py, px+int(w*.20), py+int(h*.13)], 6, fill=(34, 32, 30), outline=(120, 112, 98), width=4)
        d.line([(px+14, py+int(h*.10)), (px+int(w*.07), py+int(h*.045)), (px+int(w*.12), py+int(h*.085)),
                (px+int(w*.17), py+int(h*.03))], fill=(150, 142, 126), width=4)
        # window glass diagonal reflection, slowly shifting with camera
        d.polygon([(wx+int(ww*.08), wy+wh), (wx+int(ww*.42), wy),
                   (wx+int(ww*.58), wy), (wx+int(ww*.24), wy+wh)],
                  fill=(190, 205, 225, 16))
        # curtain edge, gentle sway
        sway = math.sin(t * .9) * w * .006
        d.polygon([(wx+ww, wy), (wx+ww+int(w*.045), wy),
                   (wx+ww+int(w*.038)+sway, wy+wh), (wx+ww+sway*.4, wy+wh)],
                  fill=(58, 50, 44, 235), outline=(92, 80, 66, 160))
        # wall clock with live second hand (micro-animation, scale cue)
        kx, ky, kr = int(w*.50)+bg, int(h*.265), int(w*.052)
        d.ellipse([kx-kr, ky-kr, kx+kr, ky+kr], fill=(24, 23, 22), outline=(140, 132, 118), width=4)
        for i in range(12):
            ang = i * math.pi / 6
            d.line([(kx+math.sin(ang)*kr*.82, ky-math.cos(ang)*kr*.82),
                    (kx+math.sin(ang)*kr*.94, ky-math.cos(ang)*kr*.94)],
                   fill=(170, 162, 148), width=3)
        sang = (t % 60) / 60 * 2 * math.pi
        d.line([(kx, ky), (kx+math.sin(sang)*kr*.78, ky-math.cos(sang)*kr*.78)],
               fill=self.accent, width=3)
        mang = ((t / 60) % 60) / 60 * 2 * math.pi
        d.line([(kx, ky), (kx+math.sin(mang)*kr*.55, ky-math.cos(mang)*kr*.55)],
               fill=self.ink, width=4)
        # floor boards + rug
        fy = int(h*.815)
        d.polygon([(int(w*.04), fy), (int(w*.96), fy), (w, h), (0, h)], fill=(30, 26, 22))
        for i in range(9):
            x = int(w*(.02+i*.12))
            d.line([(x, fy), (int(x+(x-w/2)*.35), h)], fill=(255, 255, 255, 18), width=2)
        for i in range(4):
            y = fy + int((h-fy)*(.18+i*.24))
            d.line([(0, y), (w, y)], fill=(255, 255, 255, 14), width=2)
        d.rounded_rectangle([int(w*.16), int(h*.875), int(w*.84), int(h*.965)], 26,
                            fill=(44, 38, 34), outline=(96, 84, 70), width=3)
        d.rounded_rectangle([int(w*.20), int(h*.89), int(w*.80), int(h*.95)], 20, outline=(120, 100, 76, 160), width=2)
        # rug woven pattern
        for i in range(7):
            yy = int(h * (.888 + i * .0105))
            d.line([(int(w*.19), yy), (int(w*.81), yy)], fill=(255, 240, 220, 12), width=2)
        # glossy floor: warm lamp reflection + cool window streak
        d.polygon([(int(w*.06), int(h*.83)), (int(w*.17), int(h*.83)),
                   (int(w*.24), int(h*.99)), (int(w*.02), int(h*.99))],
                  fill=(*self.warm, 20))
        d.polygon([(int(w*.34), int(h*.83)), (int(w*.58), int(h*.83)),
                   (int(w*.66), int(h*.99)), (int(w*.40), int(h*.99))],
                  fill=(160, 180, 210, 12))
        # sofa (right) with cushions
        sx, sy = int(w*.60)+mid, int(h*.635)
        self._soft_shadow(sx + int(w*.17), sy + int(h*.145), int(w*.20), int(h*.018), 110)
        d.rounded_rectangle([sx, sy, sx+int(w*.34), sy+int(h*.085)], 18, fill=(52, 50, 54), outline=(96, 94, 100), width=3)
        d.rounded_rectangle([sx-int(w*.02), sy+int(h*.055), sx+int(w*.36), sy+int(h*.135)], 16, fill=(62, 60, 66), outline=(105, 102, 110), width=3)
        for i in range(3):
            cx = sx + int(w*(.015+i*.11))
            d.rounded_rectangle([cx, sy+int(h*.012), cx+int(w*.095), sy+int(h*.075)], 12,
                                fill=(70, 66, 72), outline=(110, 106, 114), width=2)
        d.rounded_rectangle([sx+int(w*.20), sy+int(h*.02), sx+int(w*.30), sy+int(h*.075)], 10, fill=(88, 72, 56))
        # cushion shading seams + draped throw with fringe
        for i in range(3):
            cx = sx + int(w*(.015+i*.11))
            d.line([(cx+6, sy+int(h*.070)), (cx+int(w*.095)-6, sy+int(h*.070))],
                   fill=(0, 0, 0, 70), width=3)
            d.line([(cx+6, sy+int(h*.016)), (cx+int(w*.095)-6, sy+int(h*.016))],
                   fill=(255, 255, 255, 26), width=2)
        tx0 = sx + int(w*.015)
        d.polygon([(tx0, sy+int(h*.045)), (tx0+int(w*.085), sy+int(h*.045)),
                   (tx0+int(w*.075), sy+int(h*.135)), (tx0+int(w*.008), sy+int(h*.135))],
                  fill=(96, 62, 48, 240), outline=(130, 92, 70, 180))
        for i in range(5):
            fx = tx0 + int(w*(.016+i*.014))
            d.line([(fx, sy+int(h*.135)), (fx, sy+int(h*.148))], fill=(150, 112, 88), width=3)
        # smart speaker on side table: pulsing ring = another sensing node
        ex, ey = int(w*.545)+mid, int(h*.795)
        d.line([(ex, ey), (ex, int(h*.865))], fill=(80, 72, 62), width=6)
        d.ellipse([ex-int(w*.035), int(h*.858), ex+int(w*.035), int(h*.872)], fill=(64, 58, 50))
        d.rounded_rectangle([ex-int(w*.030), ey-int(h*.052), ex+int(w*.030), ey], 12,
                            fill=(44, 43, 46), outline=(118, 114, 118), width=3)
        pulse = .5 + .5 * math.sin(t * 2.4)
        d.ellipse([ex-int(w*.030), ey-int(h*.058), ex+int(w*.030), ey-int(h*.046)],
                  outline=(*self.accent, int(90 + 130 * pulse)), width=4)
        for i in range(4):
            yy = ey - int(h*(.040-i*.009))
            d.line([(ex-int(w*.020), yy), (ex+int(w*.020), yy)], fill=(255, 255, 255, 22), width=2)
        # floor lamp, practical warm light (left)
        lx = int(w*.115)+mid
        d.line([(lx, int(h*.80)), (lx, int(h*.575))], fill=(130, 122, 108), width=6)
        d.ellipse([lx-int(w*.045), int(h*.792), lx+int(w*.045), int(h*.812)], fill=(70, 64, 56))
        flick = 0.92 + 0.08*math.sin(t*7.0)
        for r, a in [(int(w*.17), 26), (int(w*.11), 40)]:
            d.ellipse([lx-r, int(h*.545)-r//2, lx+r, int(h*.545)+r//2], fill=(*self.warm, int(a*flick)))
        d.polygon([(lx-int(w*.055), int(h*.575)), (lx+int(w*.055), int(h*.575)),
                   (lx+int(w*.035), int(h*.515)), (lx-int(w*.035), int(h*.515))],
                  fill=_mix((120, 96, 66), self.warm, .55*flick), outline=(150, 130, 100))
        # plant (far right)
        gx, gy = int(w*.905)+mid, int(h*.80)
        d.polygon([(gx-26, gy), (gx+26, gy), (gx+18, gy-int(h*.055)), (gx-18, gy-int(h*.055))], fill=(74, 58, 46))
        for ang in (-.9, -.5, -.15, .2, .55, .9):
            sway = math.sin(t*1.3+ang*4)*4
            ex, ey = gx+math.sin(ang)*int(w*.075)+sway, gy-int(h*.055)-math.cos(ang)*int(h*.085)
            d.line([(gx, gy-int(h*.05)), (ex, ey)], fill=(52, 84, 58), width=7)
            d.ellipse([ex-13, ey-20, ex+13, ey+8], fill=(62, 98, 68))
        # bookshelf sliver (far left edge) + books
        bx = int(w*.045)+bg
        d.rectangle([bx, int(h*.40), bx+int(w*.055), int(h*.72)], fill=(36, 32, 28), outline=(92, 84, 72), width=3)
        cols = [(96, 70, 58), (70, 84, 96), (104, 92, 62), (78, 96, 78), (110, 80, 84)]
        for shelf in range(3):
            yy = int(h*(.47+shelf*.095))
            d.line([(bx, yy), (bx+int(w*.055), yy)], fill=(92, 84, 72), width=4)
            for i in range(4):
                d.rectangle([bx+5+i*9, yy-int(h*.045), bx+12+i*9, yy-2], fill=cols[(shelf+i) % 5])

    def credenza_router(self, d, w, h, t, split=0.0, dim=0.0, open_p=0.0):
        cx, cy = w//2 + int(self.cam * 0.8), int(h*.735)
        self._soft_shadow(cx, int(h*.862), int(w*.30), int(h*.020), 130)
        # floor reflection of the anchor (glossy boards): faint mirrored glow
        d.ellipse([cx-int(w*.24), int(h*.855), cx+int(w*.24), int(h*.925)],
                  fill=(*self.accent, 8))
        d.ellipse([cx-int(w*.15), int(h*.862), cx+int(w*.15), int(h*.905)],
                  fill=(255, 240, 220, 10))
        # credenza
        d.rounded_rectangle([int(w*.24), int(h*.775), int(w*.76), int(h*.845)], 10,
                            fill=_mix((48, 42, 36), (24, 22, 20), dim), outline=(104, 94, 80), width=3)
        for i in range(3):
            x = int(w*(.27+i*.165))
            d.rounded_rectangle([x, int(h*.79), x+int(w*.14), int(h*.83)], 6, outline=(120, 108, 90, 180), width=2)
            d.ellipse([x+int(w*.062), int(h*.806), x+int(w*.078), int(h*.818)], fill=(150, 138, 116))
        for lx in (int(w*.27), int(w*.70)):
            d.line([(lx, int(h*.845)), (lx, int(h*.875))], fill=(90, 80, 68), width=7)
        # books + mug on credenza
        d.rectangle([int(w*.27), int(h*.752), int(w*.335), int(h*.775)], fill=(96, 70, 58))
        d.rectangle([int(w*.278), int(h*.735), int(w*.33), int(h*.752)], fill=(70, 84, 96))
        d.rounded_rectangle([int(w*.665), int(h*.745), int(w*.705), int(h*.775)], 5, fill=(150, 144, 134))
        d.arc([int(w*.70), int(h*.75), int(w*.73), int(h*.772)], -70, 70, fill=(150, 144, 134), width=4)
        for i in range(5):  # wood grain
            yy = int(h*(.784+i*.013))
            d.line([(int(w*.255), yy), (int(w*.745), yy+int(3*math.sin(i*2.2)))],
                   fill=(255, 235, 210, 14), width=2)
        # mug steam curls (micro-animation)
        for i in range(3):
            ph = (t*.35 + i/3) % 1.0
            sxp = w*.685 + math.sin(ph*9+i)*w*.008
            syp = h*.742 - ph*h*.045
            r = (3+ph*7)*self.s
            d.ellipse([sxp-r, syp-r*.7, sxp+r, syp+r*.7],
                      outline=(225, 228, 232, int(70*(1-ph))), width=2)
        # drooping power cable from router to wall socket, slight sway
        sway = math.sin(t*1.1)*w*.004
        pts = [(cx+int(w*.20), cy+int(h*.018)), (cx+int(w*.27)+sway, cy+int(h*.075)),
               (cx+int(w*.31)+sway, cy+int(h*.115)), (int(w*.885), int(h*.795))]
        d.line(pts, fill=(16, 15, 14), width=6)
        d.line([(x, y-2) for x, y in pts], fill=(120, 114, 104, 120), width=2)
        d.rounded_rectangle([int(w*.872), int(h*.782), int(w*.902), int(h*.808)], 5,
                            fill=(52, 50, 48), outline=(130, 124, 112), width=3)
        offsets = [0] if split < .5 else [-int(w*.17), int(w*.17)]
        for off in offsets:
            self._router(d, cx+off, cy, w, h, t, small=split >= .5, open_p=open_p)
        return cx, cy

    def _router(self, d, cx, cy, w, h, t, small=False, open_p=0.0):
        rw, rh = (int(w*.30) if small else int(w*.42)), int(h*.052)
        x0, y0 = cx-rw//2, cy-rh//2
        d.rounded_rectangle([x0+8, y0+12, x0+rw+8, y0+rh+12], 16, fill=(0, 0, 0, 150))
        # antennas
        for s in (-1, 1):
            ax, ay = cx+s*int(rw*.40), y0+4
            tx, ty = cx+s*int(rw*.52), y0-int(h*.085)
            d.line([(ax, ay), (tx, ty)], fill=(168, 162, 150), width=9)
            d.ellipse([tx-8, ty-8, tx+8, ty+8], fill=(190, 184, 170))
        if open_p > 0.02:
            # exploded anchor: cover lifts, PCB + chips + shielding revealed.
            # The hidden layer is literally inside the object the viewer knows.
            lift = int(open_p * h * .075)
            tilt = int(open_p * rw * .05)
            # PCB
            d.rounded_rectangle([x0+int(rw*.04), y0-int(rh*.18), x0+rw-int(rw*.04), y0+int(rh*.72)],
                                10, fill=(24, 52, 40), outline=(70, 130, 96), width=3)
            for i in range(9):  # copper traces
                tx0 = x0 + int(rw*(.08+i*.095))
                d.line([(tx0, y0+int(rh*.58)), (tx0+int(rw*.05), y0+int(rh*.58)),
                        (tx0+int(rw*.05), y0+int(rh*.08))], fill=(176, 128, 74, 200), width=3)
                d.ellipse([tx0-4, y0+int(rh*.58)-4, tx0+4, y0+int(rh*.58)+4], fill=(210, 170, 100))
            # main SoC + shielding can + capacitors
            d.rounded_rectangle([cx-int(rw*.13), y0-int(rh*.10), cx+int(rw*.13), y0+int(rh*.42)],
                                6, fill=(18, 18, 20), outline=(150, 146, 138), width=3)
            d.text((cx-int(rw*.085), y0+int(rh*.02)), "SoC", font=_font(int(h*.016), bold=True),
                   fill=(190, 186, 176))
            d.rounded_rectangle([x0+int(rw*.08), y0-int(rh*.08), x0+int(rw*.30), y0+int(rh*.34)],
                                6, fill=(104, 102, 98), outline=(170, 166, 156), width=3)
            for i in range(4):
                exx = x0 + int(rw*(.74+i*.055))
                d.rounded_rectangle([exx, y0-int(rh*.12), exx+int(rw*.038), y0+int(rh*.30)],
                                    5, fill=(34, 44, 72), outline=(140, 156, 190), width=2)
                d.ellipse([exx, y0-int(rh*.16), exx+int(rw*.038), y0-int(rh*.06)],
                          fill=(168, 176, 192))
            # heat shimmer above the board
            for i in range(4):
                hx = x0 + int(rw*(.2+i*.2)) + math.sin(t*6+i*1.8)*4*self.s
                d.arc([hx-12*self.s, y0-lift-int(rh*.5), hx+12*self.s, y0-lift],
                      200, 340, fill=(255, 220, 180, int(46*open_p)), width=3)
            # lifted cover, tilted, with vent slots + rim light
            d.polygon([(x0, y0-lift), (x0+rw, y0-lift-tilt),
                       (x0+rw, y0+int(rh*.34)-lift-tilt), (x0, y0+int(rh*.34)-lift)],
                      fill=(46, 45, 43), outline=(176, 170, 158))
            d.line([(x0, y0-lift), (x0+rw, y0-lift-tilt)], fill=(225, 218, 200), width=4)
            for i in range(6):
                vx = x0 + int(rw*(.10+i*.13))
                vy = y0 - lift - tilt*(i/5) + int(rh*.16)
                d.line([(vx, vy), (vx+int(rw*.06), vy-tilt//6)], fill=(20, 19, 18), width=5)
        d.rounded_rectangle([x0, y0+int(rh*.30*open_p), x0+rw, y0+rh], 16,
                            fill=(38, 37, 36), outline=(150, 144, 132), width=4)
        if open_p <= 0.02:
            d.rounded_rectangle([x0+6, y0+6, x0+rw-6, y0+int(rh*.42)], 12, fill=(54, 52, 50))
            # glossy top reflection streak
            d.polygon([(x0+int(rw*.10), y0+rh-8), (x0+int(rw*.34), y0+6),
                       (x0+int(rw*.48), y0+6), (x0+int(rw*.24), y0+rh-8)],
                      fill=(255, 248, 235, 22))
        for i in range(6):  # vents
            x = x0+int(rw*(.08+i*.07))
            d.line([(x, y0+int(rh*.62)), (x+int(rw*.035), y0+int(rh*.62))], fill=(96, 92, 86), width=4)
        for i in range(4):  # LEDs, one accent = hidden layer live
            x = x0+int(rw*(.62+i*.085)); y = y0+int(rh*.60)
            on = (int(t*2)+i) % 4 != 0
            col = self.accent if i == 3 else (150, 190, 150)
            if on:
                d.ellipse([x-7, y-7, x+18, y+18], fill=(*col, 46))
            d.ellipse([x, y, x+11, y+11], fill=col if on else (80, 78, 74))

    def field(self, d, w, h, t, strength=1.0, cx=None, cy=None):
        cx = cx or w//2; cy = cy or int(h*.735)
        for i in range(3):
            ph = ((t*.55 + i/3) % 1.0)
            r = int(w*(.10+.42*ph)); a = int(150*(1-ph)*strength)
            if a > 4:
                d.arc([cx-r, cy-int(r*.62), cx+r, cy+int(r*.62)], 180, 360,
                      fill=(*self.accent, a//3), width=13)
                d.arc([cx-r, cy-int(r*.62), cx+r, cy+int(r*.62)], 180, 360, fill=(*self.accent, a), width=5)
                d.arc([cx-r, cy-int(r*.62), cx+r, cy+int(r*.62)], 15, 165, fill=(*self.accent, a//2), width=4)
        for i in range(14):  # particles riding the field outward
            ph = (t*.32 + i/14) % 1.0
            ang = math.pi * (1.08 + .84 * ((i * .37) % 1.0))
            rr = w * (.10 + .40 * ph)
            pxp = cx + math.cos(ang) * rr; pyp = cy + math.sin(ang) * rr * .62
            r = (2.2 + 2.6 * (1-ph)) * self.s
            d.ellipse([pxp-r, pyp-r, pxp+r, pyp+r],
                      fill=(*self.accent, int(190*(1-ph)*strength)))

    def figure(self, d, w, h, t, x, mode="stand", alpha=255, skeleton=0.0, segments=0.0):
        """Faceless silhouette; skeleton/segments draw the hidden layer inside."""
        ground = int(h*.885); fh = int(h*.36)
        self._soft_shadow(x, ground + int(h*.012), int(w*.11), int(h*.014), 125)
        bob = math.sin(t*5.2)*5 if mode == "walk" else math.sin(t*1.6)*2
        breathe = math.sin(t*1.9) * w * .004   # chest rise, always alive
        hip_y = ground-int(fh*.48)+bob; sh_y = ground-int(fh*.82)+bob
        head_r = int(w*.045)
        col = (86, 84, 92, alpha)
        if mode == "sit":
            hip_y, sh_y = int(h*.715), int(h*.60)
        # head + hair cap + warm rim light from the lamp side
        d.ellipse([x-head_r, sh_y-head_r*2, x+head_r, sh_y], fill=col, outline=(120, 116, 120, alpha), width=3)
        d.pieslice([x-head_r, sh_y-head_r*2, x+head_r, sh_y], 180, 360, fill=(38, 36, 40, alpha))
        d.arc([x-head_r, sh_y-head_r*2, x+head_r, sh_y], 95, 205,
              fill=(*self.warm, int(alpha*.75)), width=4)
        # torso: tapered clothing shape with shading + chest breathing
        tw_top = int(w*.052) + breathe; tw_bot = int(w*.040)
        d.polygon([(x-tw_top, sh_y+4), (x+tw_top, sh_y+4),
                   (x+tw_bot, hip_y+int(fh*.05)), (x-tw_bot, hip_y+int(fh*.05))], fill=col)
        d.polygon([(x+tw_top*.45, sh_y+4), (x+tw_top, sh_y+4),
                   (x+tw_bot, hip_y+int(fh*.05)), (x+tw_bot*.45, hip_y+int(fh*.05))],
                  fill=(0, 0, 0, int(alpha*.16)))
        d.line([(x-tw_top, sh_y+6), (x-tw_bot, hip_y+int(fh*.05))],
               fill=(*self.warm, int(alpha*.55)), width=4)
        d.line([(x-tw_bot, hip_y+int(fh*.045)), (x+tw_bot, hip_y+int(fh*.045))],
               fill=(0, 0, 0, int(alpha*.35)), width=5)  # belt line
        swing = math.sin(t*5.2)*int(w*.07) if mode == "walk" else int(w*.035)
        arm_y = hip_y-int(fh*.06)
        for sgn, sw in ((-1, swing//2), (1, -swing//2)):
            elbow = (x + sgn*int(w*.078), (sh_y+arm_y)//2 + int(fh*.03))
            hand = (x + sgn*int(w*.085), arm_y + sw)
            d.line([(x+sgn*int(w*.038), sh_y+12), elbow], fill=col, width=int(w*.036))
            d.line([elbow, hand], fill=col, width=int(w*.030))
            hr = int(w*.016)
            d.ellipse([hand[0]-hr, hand[1]-hr, hand[0]+hr, hand[1]+hr], fill=col)  # hand
            d.arc([hand[0]-hr, hand[1]-hr, hand[0]+hr, hand[1]+hr], 90, 210,
                  fill=(*self.warm, int(alpha*.6)), width=3)
        if mode == "sit":
            d.line([(x, hip_y), (x+int(w*.11), hip_y+6)], fill=col, width=int(w*.05))
            d.line([(x+int(w*.11), hip_y+6), (x+int(w*.11), ground)], fill=col, width=int(w*.042))
            d.line([(x-8, hip_y), (x+int(w*.09), hip_y+14)], fill=col, width=int(w*.05))
            d.line([(x+int(w*.09), hip_y+14), (x+int(w*.09), ground)], fill=col, width=int(w*.042))
        else:
            for sgn, sw in ((-1, -swing//2), (1, swing//2)):
                foot = (x + sgn*int(w*.06) + sw, ground)
                knee = (x + sgn*int(w*.045) + sw//2, (hip_y+ground)//2)
                d.line([(x+sgn*int(w*.024), hip_y), knee], fill=col, width=int(w*.046))
                d.line([knee, foot], fill=col, width=int(w*.038))
                # shoe
                d.rounded_rectangle([foot[0]-int(w*.020), ground-int(h*.012),
                                     foot[0]+int(w*.034), ground+int(h*.004)], 6,
                                    fill=(30, 29, 32, alpha),
                                    outline=(120, 116, 120, alpha), width=2)
        if skeleton > 0 or segments > 0:
            joints = [(x, sh_y-head_r), (x, sh_y+8), (x, hip_y),
                      (x-int(w*.085), arm_y+swing//2), (x+int(w*.085), arm_y-swing//2),
                      (x-int(w*.06)-swing//2, ground-6), (x+int(w*.06)+swing//2, ground-6),
                      (x-int(w*.045), (sh_y+hip_y)//2), (x+int(w*.045), (sh_y+hip_y)//2)]
            bones = [(0, 1), (1, 2), (1, 3), (1, 4), (2, 5), (2, 6), (1, 7), (1, 8)]
            n = max(skeleton, segments)
            for i, (a, b) in enumerate(bones):
                if n >= (i+1)/len(bones):
                    d.line([joints[a], joints[b]], fill=(*self.accent, 235), width=6)
            for i, j in enumerate(joints):
                if n >= i/len(joints):
                    d.ellipse([j[0]-8, j[1]-8, j[0]+8, j[1]+8], fill=self.accent, outline=self.ink, width=2)
            if segments > 0:  # segmented body map blocks
                for i in range(24):
                    if segments < (i+1)/24:
                        break
                    gx = x + int(w*.028)*((i % 3)-1); gy = sh_y + int((hip_y-sh_y+int(fh*.42))*(i//3)/8)
                    d.rounded_rectangle([gx-13, gy, gx+13, gy+22], 5, fill=(*self.accent, 120), outline=(*self.accent, 220), width=2)
        return x, sh_y

    def icon(self, d, cx, cy, r, kind, alpha=255, cross=False):
        r = int(r * self.s)
        col = (170, 164, 152, alpha)
        if kind == "camera":
            d.rounded_rectangle([cx-r, cy-int(r*.62), cx+r, cy+int(r*.62)], 10, outline=col, width=6)
            d.ellipse([cx-int(r*.38), cy-int(r*.38), cx+int(r*.38), cy+int(r*.38)], outline=col, width=6)
            d.rectangle([cx-int(r*.3), cy-int(r*.85), cx+int(r*.3), cy-int(r*.6)], outline=col, width=5)
        elif kind == "face":
            d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=col, width=6)
            for s in (-1, 1):
                d.ellipse([cx+s*int(r*.38)-6, cy-int(r*.25)-6, cx+s*int(r*.38)+6, cy-int(r*.25)+6], fill=col)
            d.arc([cx-int(r*.45), cy-int(r*.1), cx+int(r*.45), cy+int(r*.55)], 20, 160, fill=col, width=5)
        elif kind == "mic":
            d.rounded_rectangle([cx-int(r*.32), cy-r, cx+int(r*.32), cy+int(r*.35)], int(r*.3), outline=col, width=6)
            d.arc([cx-int(r*.6), cy-int(r*.35), cx+int(r*.6), cy+int(r*.75)], 0, 180, fill=col, width=6)
            d.line([(cx, cy+int(r*.75)), (cx, cy+r)], fill=col, width=6)
        elif kind == "lock":
            d.rounded_rectangle([cx-int(r*.7), cy-int(r*.15), cx+int(r*.7), cy+r], 8, outline=col, width=6)
            d.arc([cx-int(r*.45), cy-r, cx+int(r*.45), cy+int(r*.3)], 180, 360, fill=col, width=6)
            d.ellipse([cx-7, cy+int(r*.3)-7, cx+7, cy+int(r*.3)+7], fill=self.accent+(alpha,))
        if cross:
            d.line([(cx-r, cy+r), (cx+r, cy-r)], fill=(*self.accent, alpha), width=8)

    def label(self, d, w, h, text, p, index=0, anchor=None):
        if p <= 0:
            return
        size = int(h*.026); font = _font(size, bold=True)
        while d.textlength(text, font=font) > w*.72 and size > 16:
            size -= 2; font = _font(size, bold=True)
        tw = d.textlength(text, font=font); x = int(w*.07); y = int(h*.125)
        slide = int((1-p)*30*self.s)
        plate_w = tw + int(w*.115)
        # drop shadow + plate + accent tick + beat index (typography hierarchy)
        d.rounded_rectangle([x-slide+7, y+9, x-slide+plate_w+7, y+int(h*.045)+9], 10,
                            fill=(0, 0, 0, int(150*p)))
        d.rounded_rectangle([x-slide, y, x-slide+plate_w, y+int(h*.045)], 10,
                            fill=(18, 17, 16, int(238*p)), outline=(*self.accent, int(255*p)), width=3)
        d.rectangle([x-slide, y, x-slide+int(w*.012), y+int(h*.045)],
                    fill=(*self.accent, int(255*p)))
        if index:
            d.text((x-slide+int(w*.026), y+int(h*.011)), f"{index:02d}",
                   font=_font(int(h*.018), bold=True), fill=(*self.accent, int(255*p)))
        d.text((x-slide+int(w*.082), y+int(h*.008)), text, font=font,
               fill=(*self.ink, int(255*p)))
        # no long leader string across the frame (looked like a wire in
        # stills); the accent tick + index carry the hierarchy

    def captions(self, d, w, h, line, t):
        shown = [wd for wd in line["words"] if wd.start <= t][-4:]
        if not shown:
            shown = line["words"][:1]
        size = int(h*.040); font = _font(size, bold=True)
        widths = [d.textlength(wd.text+" ", font=font) for wd in shown]
        while sum(widths) > w*.92 and size > 18:
            size -= 2; font = _font(size, bold=True)
            widths = [d.textlength(wd.text+" ", font=font) for wd in shown]
        x = (w-sum(widths))/2; y = int(h*.055)
        d.rounded_rectangle([x-14, y-6, x+sum(widths)+14, y+size+28], 14, fill=(0, 0, 0, 130))
        d.rounded_rectangle([x-18, y-12, x+sum(widths)+10, y+size+22], 14,
                            fill=(10, 10, 10, 205), outline=(255, 255, 255, 34), width=2)
        for wd, wd_w in zip(shown, widths):
            now = wd is shown[-1] and wd.start <= t
            d.text((x, y), wd.text, font=font, fill=self.ink if now else self.muted)
            if now:
                d.line([(x, y+size+8), (x+wd_w-10, y+size+8)], fill=self.accent, width=6)
            x += wd_w

    # -- per-line hidden layer -------------------------------------------
    def frame(self, t, canvas, clean=False):
        from PIL import Image, ImageDraw
        w, h = canvas
        self.s = w / 720.0
        line = self.line_at(t); lid = line["id"]; p = self.p(line, t)
        lp = min(1.0, max(0.0, (t-line["start"])/max(.1, line["end"]-line["start"])))
        glow = p if lid == "L24" else 0.0
        # camera: slow drift + per-line dolly; planes move at different
        # rates (bg .35x, furniture 1x, foreground 1.9x) = parallax depth.
        self.cam = (math.sin(t * .45) * .006 + (lp - .5) * .009) * w
        img = Image.new("RGB", (w, h), self.base)
        self._img = img
        d = ScaledDraw(ImageDraw.Draw(img, "RGBA"), self.s)
        self.room(d, w, h, t, glow=glow*.8)
        # anchor internal reveal state by story beat
        if lid == "L05":
            open_p = p
        elif lid in ("L06", "L07", "L11", "L12", "L13", "L14", "L15", "L16"):
            open_p = 1.0
        elif lid == "L17":
            open_p = 1.0 - p
        elif lid == "L24":
            open_p = p * .8
        elif lid == "L25":
            open_p = .8 * (1.0 - p)
        else:
            open_p = 0.0
        fig_x = int(w*.72); fig_mode = "stand"; skel = seg = 0.0; field_s = 1.0
        if lid == "L06":
            fig_x = int(_lerp(w*.30, w*.74, lp)); fig_mode = "walk"
        elif lid in ("L07",):
            fig_x, fig_mode = int(w*.72), "sit"
        elif lid in ("L11", "L12", "L13", "L14", "L15", "L16"):
            fig_x = int(w*.50); skel = p if lid == "L11" else 1.0
            seg = p if lid == "L13" else (1.0 if lid in ("L14", "L15", "L16") else 0.0)
            if lid == "L16":
                skel = seg = 1-p*.7
        elif lid == "L17":
            fig_x = int(w*.72); skel = 1-p
        elif lid in ("L18", "L19", "L20", "L21", "L22", "L23", "L24", "L25"):
            fig_x = int(w*.78)
        if lid == "L17":
            field_s = .45+.55*(1-p)
        cx, cy = self.credenza_router(d, w, h, t, split=p if lid == "L14" else (1.0 if lid in ("L15", "L16") else 0.0),
                                      open_p=open_p)
        self.field(d, w, h, t, strength=field_s, cx=cx, cy=cy)
        self._layer(d, w, h, t, line, p, lp, cx, cy, fig_x)
        self.figure(d, w, h, t, fig_x, mode=fig_mode, skeleton=skel, segments=seg)
        if lid == "L12":  # wall between viewer and skeleton; field passes
            wx = int(_lerp(w*1.02, w*.60, p))
            d.rectangle([wx, int(h*.24), wx+int(w*.34), int(h*.865)], fill=(66, 62, 58, 242), outline=(130, 124, 112), width=4)
            for yy in range(int(h*.28), int(h*.85), int(h*.055)):
                d.line([(wx, yy), (wx+int(w*.34), yy)], fill=(255, 255, 255, 26), width=3)
            for xx in range(wx+int(w*.06), wx+int(w*.34), int(w*.085)):
                d.line([(xx, int(h*.24)), (xx, int(h*.865))], fill=(255, 255, 255, 20), width=3)
            self.field(d, w, h, t, strength=.9, cx=cx, cy=cy)
            self.icon(d, int(w*.16), int(h*.40), 44, "camera", alpha=200, cross=p > .5)
        self._foreground(w, h)
        if not clean:
            index = int(lid[1:]) if lid[1:].isdigit() else 0
            self.label(d, w, h, line["label"], p if t >= line["trigger_at"] else 0.0,
                       index=index, anchor=(cx, cy))
            self.captions(d, w, h, line, t)
            # event tick on trigger frame window
            if 0 <= t-line["trigger_at"] < .25:
                d.rectangle([0, h-7, int(w*(1-(t-line["trigger_at"])/.25)), h], fill=self.accent)
        self._img = None
        return self._finish(img, t)

    def _layer(self, d, w, h, t, line, p, lp, cx, cy, fig_x):
        lid = line["id"]; A = self.accent
        if lid == "L01":
            self.icon(d, int(w*.30), int(h*.40), 56, "camera", cross=p > .3)
            for i in range(5):  # disturbance ripples around figure
                r = 30+i*26+int(10*math.sin(t*4-i))
                d.arc([fig_x-r, int(h*.62)-r, fig_x+r, int(h*.62)+r], 200, 340, fill=(*A, max(0, 170-i*30)), width=5)
        elif lid == "L02":
            a = int(255*(1-p*.75))
            self.icon(d, int(w*.34), int(h*.40), 54, "face", alpha=a, cross=True)
            tx, ty = int(w*.58), int(h*.40)
            d.rounded_rectangle([tx, ty, tx+int(w*.30), ty+int(h*.055)], 10, outline=(170, 164, 152, a), width=5)
            d.text((tx+16, ty+12), "NAME", font=_font(int(h*.028), bold=True), fill=(170, 164, 152, a))
            d.line([(tx, ty+int(h*.055)), (tx+int(w*.30), ty)], fill=(*A, a), width=7)
        elif lid == "L03":
            pts = [(cx, cy), (int(w*.10), int(h*.30)), (int(w*.72), int(h*.60)), (int(w*.30), int(h*.86)), (fig_x, int(h*.62)), (cx, cy)]
            for i in range(len(pts)-1):
                q = min(1.0, max(0.0, p*len(pts)-i))
                if q > 0:
                    ex, ey = _lerp(pts[i][0], pts[i+1][0], q), _lerp(pts[i][1], pts[i+1][1], q)
                    d.line([pts[i], (ex, ey)], fill=(*A, 220), width=6)
                    d.ellipse([ex-9, ey-9, ex+9, ey+9], fill=A, outline=self.ink, width=2)
        elif lid == "L04":
            for i in range(9):
                x = int(w*(.24+i*.065)); bh = int(h*(.03+.05*abs(math.sin(t*3+i*1.3)))*p)
                d.rounded_rectangle([x, int(h*.60)-bh, x+int(w*.04), int(h*.60)], 5,
                                    fill=(*A, 200) if i % 3 == 0 else (120, 116, 108, 210))
            # measurement sweep + stamp pop: a second readable event inside
            # the line (hook detector needs 4 events in 12s, declared or not)
            sxp = int(_lerp(w*.22, w*.82, lp))
            d.line([(sxp, int(h*.47)), (sxp, int(h*.615))], fill=(*A, 220), width=5)
            d.ellipse([sxp-9, int(h*.47)-9, sxp+9, int(h*.47)+9], fill=A, outline=self.ink, width=2)
            if lp > .72:
                sp = min(1.0, (lp-.72)/.28)
                fnt = _font(int(h*.024), bold=True); txt = "MEASURING"
                tw = d.textlength(txt, font=fnt)
                bx, by = int(w*.36), int(h*.40)
                d.rounded_rectangle([bx-18, by-12, bx+tw+18, by+int(h*.042)], 10,
                                    fill=(18, 17, 16, int(235*sp)),
                                    outline=(*A, int(255*sp)), width=3)
                d.text((bx, by), txt, font=fnt, fill=(*self.ink, int(255*sp)))
        elif lid in ("L05", "L06", "L07"):
            gx, gy, gw, gh = int(w*.16), int(h*.34), int(w*.68), int(h*.22)
            d.rounded_rectangle([gx, gy, gx+gw, gy+int(gh*min(1.0,max(p,lp*1.7)))], 14, fill=(20, 18, 16, 215), outline=(*A, 255), width=4)
            cols, rows = 12, 6
            for r in range(rows):
                for c in range(cols):
                    if min(1.0,max(p,lp*1.7)) < (r*cols+c)/(rows*cols):
                        continue
                    wave_v = math.sin(t*4+c*.7+r*1.1+(3 if lid == "L06" and abs(c-fig_x/w*12) < 2 else 0))
                    if lid == "L07":
                        wave_v = math.sin(t*2.2)*1.4 if r == 2 else math.sin(c*.7+r)*.3
                    v = .5+.5*wave_v
                    x = gx+int(gw*(c+.12)/cols); y = gy+int(gh*(r+.15)/rows)
                    d.rounded_rectangle([x, y, x+int(gw/cols*.76), y+int(gh/rows*.7)], 4,
                                        fill=_mix((52, 48, 44), A, v)+(235,))
            if lid == "L05" and p > .6:
                d.text((gx+18, gy+gh+12), "CHANNEL STATE INFORMATION", font=_font(int(h*.021), bold=True), fill=self.ink)
        elif lid == "L08":
            px = int(w*.13); py = int(_lerp(h*.62, h*.36, max(p,lp)))
            d.rounded_rectangle([px, py, px+int(w*.26), py+int(h*.30)], 26, fill=(26, 25, 24), outline=(160, 154, 142), width=5)
            d.rounded_rectangle([px+12, py+34, px+int(w*.26)-12, py+int(h*.30)-16], 16, fill=(38, 36, 34))
            d.ellipse([px+int(w*.105), py+12, px+int(w*.155), py+24], fill=(90, 86, 80))
            if p > .45:
                d.rounded_rectangle([px+24, py+int(h*.07), px+int(w*.26)-24, py+int(h*.155)], 14, fill=A)
                d.text((px+34, py+int(h*.085)), "MOTION", font=_font(int(h*.026), bold=True), fill=(24, 18, 10))
                d.text((px+40, py+int(h*.12)), "detected", font=_font(int(h*.024), bold=True), fill=(24, 18, 10))
                for i in range(3):
                    d.arc([px+int(w*.07)-i*16, py+int(h*.20)-i*12, px+int(w*.19)+i*16, py+int(h*.26)+i*12],
                          200, 340, fill=(*A, 220-i*55), width=6)
        elif lid == "L09":
            self.icon(d, int(w*.22), int(h*.42), 52, "camera", alpha=int(255*(1-p*.6)), cross=True)
            self.icon(d, int(w*.46), int(h*.42), 48, "mic", alpha=int(255*(1-p*.6)), cross=True)
            for x in (int(w*.18), int(w*.84)):
                d.rounded_rectangle([x-34, int(h*.56), x+34, int(h*.56)+86], 12, fill=(40, 38, 36), outline=(150, 144, 132), width=4)
                d.ellipse([x-7, int(h*.56)+58, x+7, int(h*.56)+72], fill=A)
            for i in range(6):
                q = (t*.7+i/6) % 1.0
                x = _lerp(w*.18, w*.84, q); y = int(h*.585)+math.sin(q*9+t*5)*22
                d.ellipse([x-8, y-8, x+8, y+8], fill=(*A, int(230*p)))
        elif lid == "L10":
            r = int(_lerp(w*.16, w*.46, p))
            d.arc([cx-r, cy-int(r*.7), cx+r, cy+int(r*.7)], 180, 360, fill=(*A, 200), width=7)
            d.text((int(w*.38), int(h*.30)), "MOTION", font=_font(int(h*.026), bold=True), fill=self.muted)
            d.line([(int(w*.38), int(h*.335)), (int(w*.56), int(h*.335))], fill=self.muted, width=4)
            d.text((int(w*.60), int(h*.38)), "MUCH FURTHER", font=_font(int(h*.026), bold=True), fill=A)
        elif lid == "L13":
            val = int(24*progress(t, line["trigger_at"], .7))
            font = _font(int(h*.075), bold=True); txt = str(val)
            tw = d.textlength(txt, font=font)
            d.rounded_rectangle([int(w*.08), int(h*.33), int(w*.08)+tw+150, int(h*.33)+int(h*.105)], 16,
                                fill=(18, 17, 16, 230), outline=A, width=4)
            d.text((int(w*.08)+24, int(h*.345)), txt, font=font, fill=A)
            d.text((int(w*.08)+36+tw, int(h*.375)), "regions", font=_font(int(h*.026), bold=True), fill=self.ink)
        elif lid == "L14":
            for i, x in enumerate([int(w*.16), int(w*.33), int(w*.67), int(w*.84)]):
                q = min(1.0, max(0.0, p*4-i))
                if q > 0:
                    y = int(_lerp(h*.50, h*.40, q))
                    d.ellipse([x-16, y-16, x+16, y+16], fill=A, outline=self.ink, width=3)
                    d.line([(x, y+16), (cx+( -int(w*.17) if x < cx else int(w*.17)), cy-30)], fill=(*A, 150), width=4)
            d.text((int(w*.36), int(h*.30)), "3 TX  +  3 RX", font=_font(int(h*.034), bold=True), fill=self.ink)
        elif lid == "L15":
            x0, y0, x1, y1 = int(w*.10), int(h*.28), int(w*.90), int(h*.90)
            dash = 26
            for x in range(x0, x1, dash*2):
                d.line([(x, y0), (min(x+dash, x1), y0)], fill=(*A, int(255*p)), width=5)
                d.line([(x, y1), (min(x+dash, x1), y1)], fill=(*A, int(255*p)), width=5)
            for y in range(y0, y1, dash*2):
                d.line([(x0, y), (x0, min(y+dash, y1))], fill=(*A, int(255*p)), width=5)
                d.line([(x1, y), (x1, min(y+dash, y1))], fill=(*A, int(255*p)), width=5)
            for mx, my in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
                d.ellipse([mx-10, my-10, mx+10, my+10], fill=A)
        elif lid == "L16":
            for i, txt in enumerate(["TRAINING", "PLACEMENT", "RADIO ACCESS"]):
                q = min(1.0, max(0.0, p*3-i*.7))
                if q <= 0:
                    continue
                x = int(w*(.10+i*.30)); y = int(_lerp(h*.30, h*.36, q))
                d.rounded_rectangle([x, y, x+int(w*.27), y+int(h*.10)], 14, fill=(20, 19, 18, 235), outline=A, width=4)
                self.icon(d, x+int(w*.135), y+int(h*.038), 26, "lock")
                fnt = _font(int(h*.020), bold=True)
                d.text((x+(int(w*.27)-d.textlength(txt, font=fnt))/2, y+int(h*.068)), txt, font=fnt, fill=self.ink)
        elif lid in ("L18", "L19"):
            dx = int(w*.14); dy = int(_lerp(h*.78, h*.30, min(1.0,max(p,lp*1.6)))); dw, dh = int(w*.52), int(h*.40)
            d.rounded_rectangle([dx+10, dy+14, dx+dw+10, dy+dh+14], 10, fill=(0, 0, 0, 150))
            d.rounded_rectangle([dx, dy, dx+dw, dy+dh], 10, fill=(232, 228, 218), outline=(150, 144, 132), width=3)
            d.text((dx+28, dy+26), "IEEE 802.11bf", font=_font(int(h*.036), bold=True), fill=(30, 28, 26))
            d.text((dx+28, dy+int(h*.065)), "WLAN sensing amendment", font=_font(int(h*.020), bold=True), fill=(90, 84, 76))
            for i in range(7):
                y = dy+int(h*(.115+i*.034)); ww = dw-int(w*(.10+.05*((i*2) % 3)))
                d.line([(dx+28, y), (dx+ww, y)], fill=(170, 164, 152), width=7)
            hy = dy+int(h*.115)+3*int(h*.034)
            d.rectangle([dx+24, hy-9, dx+dw-int(w*.16), hy+9], fill=(*A, 110))
            if p > .55:  # seal stamp with overshoot settle
                sp = min(1.0, (p-.55)/.45); r = int(_lerp(86, 62, sp))
                sx, sy = dx+dw-70, dy+dh-76
                d.ellipse([sx-r, sy-r, sx+r, sy+r], outline=A, width=8)
                d.ellipse([sx-r+14, sy-r+14, sx+r-14, sy+r-14], outline=A, width=3)
                fnt = _font(int(h*.020), bold=True)
                d.text((sx-d.textlength("2025", font=fnt)/2, sy-14), "2025", font=fnt, fill=A)
        elif lid == "L20":
            for i in range(8):
                q = (t*.55+i/8) % 1.0
                x = _lerp(cx, w*.84, q) if i % 2 == 0 else _lerp(w*.84, cx, q)
                y = int(h*.58)-math.sin(q*math.pi)*int(h*.14)
                d.rounded_rectangle([x-16, y-11, x+16, y+11], 6, fill=(*A, int(235*p)))
            d.ellipse([int(w*.82)-14, int(h*.50)-14, int(w*.82)+14, int(h*.50)+14], fill=A, outline=self.ink, width=3)
            d.text((int(w*.70), int(h*.445)), "PRESENCE", font=_font(int(h*.024), bold=True), fill=self.ink)
        elif lid == "L21":
            states = [("WELLNESS", int(w*.14)), ("SECURITY", int(w*.42)), ("OCCUPANCY", int(w*.68))]
            for i, (txt, x) in enumerate(states):
                q = min(1.0, max(0.0, lp*3-i))
                col = A if q > .4 else (110, 104, 96)
                d.rounded_rectangle([x, int(h*.36), x+int(w*.25), int(h*.455)], 14,
                                    fill=(20, 19, 18, 230), outline=col, width=4)
                fnt = _font(int(h*.021), bold=True)
                d.text((x+(int(w*.25)-d.textlength(txt, font=fnt))/2, int(h*.385)), txt, font=fnt, fill=self.ink)
                d.ellipse([x+int(w*.105), int(h*.42), x+int(w*.145), int(h*.42)+24], fill=col)
        elif lid == "L22":
            x0, x1, y = int(w*.10), int(w*.90), int(h*.42)
            d.line([(x0, y), (x1, y)], fill=(150, 144, 132), width=5)
            for i in range(24):
                if p < (i+1)/24:
                    break
                x = _lerp(x0, x1, i/23); hh = int(h*(.03+.07*abs(math.sin(i*1.7))))
                d.rounded_rectangle([x-9, y-hh, x+9, y], 4, fill=(*A, 215))
            for txt, fx in [("00:00", .10), ("12:00", .47), ("23:59", .82)]:
                d.text((int(w*fx), y+16), txt, font=_font(int(h*.020), bold=True), fill=self.muted)
        elif lid == "L23":
            x = int(_lerp(w*.24, -w*.20, p))
            self.icon(d, x, int(h*.42), 56, "camera", alpha=int(255*(1-p*.5)), cross=True)
        elif lid == "L24":
            d.rounded_rectangle([int(w*.04), int(h*.20), int(w*.96), int(h*.90)], 22,
                                outline=(*A, int(255*p)), width=9)
            fnt = _font(int(h*.034), bold=True); txt = "THE ROOM IS THE SENSOR"
            tw = d.textlength(txt, font=fnt)
            d.rounded_rectangle([(w-tw)/2-24, int(h*.285), (w+tw)/2+24, int(h*.285)+int(h*.058)], 14,
                                fill=(16, 15, 14, int(235*p)), outline=(*A, int(255*p)), width=3)
            d.text(((w-tw)/2, int(h*.298)), txt, font=fnt, fill=(*self.ink, int(255*p)))
        elif lid == "L25":
            px, py = int(w*.10), int(_lerp(h*.66, h*.34, p))
            d.rounded_rectangle([px, py, px+int(w*.52), py+int(h*.20)], 22, fill=(24, 23, 22), outline=(160, 154, 142), width=5)
            d.text((px+28, py+24), "Gateway settings", font=_font(int(h*.028), bold=True), fill=self.ink)
            d.text((px+28, py+int(h*.075)), "Motion sensing", font=_font(int(h*.026), bold=True), fill=self.muted)
            tx, ty = px+int(w*.34), py+int(h*.115)
            d.rounded_rectangle([tx, ty, tx+int(w*.14), ty+int(h*.045)], int(h*.022), fill=A if p > .5 else (90, 86, 80))
            kx = tx+int(w*.095) if p > .5 else tx+8
            d.ellipse([kx, ty+6, kx+int(h*.045)-12, ty+int(h*.045)-6], fill=self.ink)
            d.text((px+28, py+int(h*.13)), "ON" if p > .5 else "OFF", font=_font(int(h*.026), bold=True),
                   fill=A if p > .5 else self.muted)


def _voice_wav(ep_dir, lines, out_wav):
    """Concatenate utterance wavs exactly as the manifest offsets declare."""
    ep = Path(ep_dir)
    manifest = json.loads((ep / "vo" / "manifest-en.json").read_text(encoding="utf-8"))
    frames = b""
    for u in manifest["utterances"]:
        with wave.open(str(ep / "vo" / u["file"]), "rb") as fh:
            frames += fh.readframes(fh.getnframes())
    with wave.open(str(out_wav), "wb") as fh:
        fh.setnchannels(1); fh.setsampwidth(2); fh.setframerate(manifest["sampleRate"])
        fh.writeframes(frames)
    return out_wav


def _mix_wav(path, duration, lines, sr=48000):
    """Synth bed + word-locked cues, ducked under voice by construction level."""
    import numpy as np
    n = int(duration*sr); t = np.arange(n)/sr
    rng = np.random.default_rng(7)
    # three music states (acts): root rises as the story escalates, crossfaded
    # at the act boundaries (L10 researchers / L18 standard), never one bed.
    acts = [(0.0, 55.0), (lines[9]["start"], 65.4), (lines[17]["start"], 49.0)]
    bed = np.zeros(n)
    for ai, (start, root) in enumerate(acts):
        end = acts[ai+1][0] if ai+1 < len(acts) else duration
        seg = (np.sin(2*np.pi*root*t)+.6*np.sin(2*np.pi*root*1.5*t)
               +.45*np.sin(2*np.pi*root*2*t)+.3*np.sin(2*np.pi*root*3*t))/2.35
        env = np.clip((t-start)/1.2, 0, 1) * np.clip((end+1.2-t)/1.2, 0, 1)
        bed += seg * env
    swell = .65+.35*np.sin(2*np.pi*.06*t)
    pulse = .25*np.sin(2*np.pi*2*t)**8*np.sin(2*np.pi*220*t)
    room_tone = np.convolve(rng.standard_normal(n), np.ones(240)/240, mode="same") * .010
    audio = (bed*swell*.055+pulse*.012+room_tone)
    for i, line in enumerate(lines):  # sound hit exactly on trigger word
        at = int(line["trigger_at"]*sr); ln = int(.28*sr)
        if at+ln >= n:
            continue
        ct = np.arange(ln)/sr
        freq = 660 if i % 4 == 3 else (440 if i % 2 else 330)
        cue = np.sin(2*np.pi*freq*ct)*np.exp(-ct*14)*.045
        cue += np.sin(2*np.pi*freq*2*ct)*np.exp(-ct*22)*.018
        # soft thump under the hit + filtered-noise whoosh into the event
        cue += np.sin(2*np.pi*72*ct)*np.exp(-ct*18)*.030
        wn = int(.22*sr)
        noise = np.convolve(rng.standard_normal(wn), np.ones(36)/36, mode="same")
        whoosh = noise * np.sin(np.pi*np.arange(wn)/wn)**2 * .16
        lo = max(0, at-wn)
        audio[lo:at] += whoosh[wn-(at-lo):]
        audio[at:at+ln] += cue
        if line["id"] in ("L11", "L18"):  # riser into the two big reveals
            rn = int(.9*sr); rt = np.arange(rn)/sr
            riser = np.sin(2*np.pi*(220+440*rt/.9)*rt) * (rt/.9)**2 * .020
            lo = max(0, at-rn)
            audio[lo:at] += riser[rn-(at-lo):]
        if line["id"] == "L13":  # count-up ticks locked to the number word
            for k in range(6):
                tk = at + int(k*.11*sr); tl = int(.05*sr)
                if tk+tl < n:
                    tt = np.arange(tl)/sr
                    audio[tk:tk+tl] += np.sin(2*np.pi*(880+k*90)*tt)*np.exp(-tt*60)*.022
    pcm = (np.clip(audio, -1, 1)*32767).astype("<i2")
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as fh:
        fh.setnchannels(2); fh.setsampwidth(2); fh.setframerate(sr)
        fh.writeframes(stereo.tobytes())
    return path


def _captions_srt(lines, out_srt):
    """Soft caption stream from exact word marks: one cue per line,
    <=2 lines x 42 chars (skill caption contract). Burned captions stay too."""
    def stamp(s):
        ms = int(round(s * 1000))
        return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
    cues = []
    for i, line in enumerate(lines, 1):
        text = " ".join(w.text for w in line["words"])
        wrapped, cur = [], ""
        for word in text.split():
            if len(cur) + len(word) + 1 > 42 and cur:
                wrapped.append(cur); cur = word
            else:
                cur = f"{cur} {word}".strip()
        if cur:
            wrapped.append(cur)
        cues.append(f"{i}\n{stamp(line['start'])} --> {stamp(line['end'])}\n"
                    + "\n".join(wrapped[:2]) + "\n")
    Path(out_srt).write_text("\n".join(cues), encoding="utf-8")
    return out_srt


def render_episode(ep_dir, out, mode, canvas=None):
    board, lines, words, voice_dur = load_episode(ep_dir)
    duration = voice_dur+0.7
    canvas = canvas or mode.canvas; fps = mode.fps
    scene = Scene(mode, lines)
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    voice = _voice_wav(ep_dir, lines, out.with_suffix(".voice.wav"))
    bed = _mix_wav(out.with_suffix(".bed.wav"), duration, lines)
    subs = _captions_srt(lines, out.with_suffix(".en.srt"))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{canvas[0]}x{canvas[1]}", "-r", str(fps), "-i", "-",
           "-i", str(voice), "-i", str(bed), "-i", str(subs),
           "-filter_complex",
           f"[1:a]aresample=48000,apad=whole_dur={duration}[voice];"
           f"[2:a]volume=0.9[bed];[voice][bed]amix=inputs=2:duration=first:normalize=0,"
           f"{loudnorm_filter(mode)}[aout]",
           "-map", "0:v", "-map", "[aout]", "-map", "3:s",
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "384k",
           "-ar", "48000", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=eng",
           "-metadata", "title=Your Router Can Sense You",
           "-t", str(duration), str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for i in range(int(duration*fps)):
            proc.stdin.write(scene.frame(i/fps, canvas).tobytes())
    finally:
        proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", "replace"); proc.wait()
    voice.unlink(missing_ok=True); bed.unlink(missing_ok=True)
    subs.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg episode render failed: {stderr[-2000:]}")
    _loudnorm_second_pass(out, mode)
    return {"out": str(out), "duration_s": round(duration, 3), "words": len(words),
            "lines": len(lines), "events": [{"id": l["id"], "at": round(l["trigger_at"], 3),
                                             "label": l["label"]} for l in lines]}


def thumbnail(ep_dir, out, mode, at_line="L12", text="NO CAMERA",
              sub="IT STILL SENSES MOVEMENT"):
    """Packaging thumbnail from a clean hero frame (wall + skeleton), 1080x1920.

    Clean = no burned captions/label competing with the thumbnail words.
    Hierarchy: kicker / hero words / sub-line, readable at 320px wide.
    """
    board, lines, words, _ = load_episode(ep_dir)
    line = next(l for l in lines if l["id"] == at_line)
    scene = Scene(mode, lines)
    img = scene.frame(line["trigger_at"]+0.9, (1080, 1920), clean=True)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img, "RGBA")
    # top scrim for legibility over the room
    for i in range(40):
        yy = int(560 * i / 40)
        d.rectangle([0, yy, 1080, yy + 15], fill=(5, 5, 6, int(215 * (1 - i / 40))))
    kicker = "WI-FI SENSING"
    kf = _font(44, bold=True)
    d.text(((1080 - d.textlength(kicker, font=kf)) / 2, 74), kicker,
           font=kf, fill=scene.accent)
    size = 168; font = _font(size, bold=True)
    while d.textlength(text, font=font) > 1080*.92 and size > 40:
        size -= 6; font = _font(size, bold=True)
    tw = d.textlength(text, font=font); x = (1080-tw)/2; y = 138
    d.text((x+6, y+8), text, font=font, fill=(0, 0, 0))
    d.text((x, y), text, font=font, fill=scene.ink)
    d.rectangle([(1080-tw)/2, y+size+26, (1080+tw)/2, y+size+38], fill=scene.accent)
    if sub:
        sf = _font(52, bold=True)
        while d.textlength(sub, font=sf) > 1080*.9 and sf.size > 24:
            sf = _font(sf.size-4, bold=True)
        d.text(((1080 - d.textlength(sub, font=sf)) / 2, y+size+58), sub,
               font=sf, fill=scene.ink)
    img.save(out)
    return str(out)
