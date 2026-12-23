#!/usr/bin/env python3
"""Storyloom v3 — bottom captions engine (word-highlight, safe-zone).

Thanasis rule (19/12/2026): captions at the BOTTOM like everyone else —
never top/centre (Keyframes top-centre style is overridden). Phrase on
screen, current word highlighted, readable at 320px wide, clear of
YouTube Shorts / TikTok bottom + right-rail UI.

Geometry (1080x1920 short; fractions of H so long-form reuses the code):
  caption block centre y = 0.755 H   (bottom third, above platform UI)
  platform bottom UI (title/description/progress) starts ~0.845 H
  right rail (like/comment/share) starts x = 0.865 W
  caption safe rect: x 0.045..0.845 W, y 0.685..0.830 H
Font: Inter Bold 0.0375 H = 72px @1920 -> 21.3px @320 wide,
cap-height ~15px @320 (gate floor 9px). Auto-fit shrinks to 0.031 H
floor; a phrase that still does not fit is re-chunked, never shrunk
below the floor and never allowed into the UI zones.
Highlight: current word on accent #d9822b pill, near-black text;
other words white on translucent black plate. Both pairs pass WCAG
contrast >= 4.5 by construction and by gate measurement.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

from PIL import Image, ImageDraw, ImageFont

ACCENT = (217, 130, 43)          # #d9822b
INK_ON_ACCENT = (18, 12, 6)
TEXT = (255, 255, 255)
PLATE = (8, 8, 10, 205)          # translucent black plate

FONT_CANDIDATES = [
    os.environ.get("STORYLOOM_FONT_DIR", "") + "/Inter-Bold.ttf",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "tools", "fonts", "Inter-Bold.ttf"),
    os.path.expanduser("~/workspace/storyloom/tools/fonts/Inter-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

def font_path() -> str:
    for p in FONT_CANDIDATES:
        if p and os.path.exists(p):
            return p
    raise FileNotFoundError("Inter-Bold.ttf not found; set STORYLOOM_FONT_DIR")

def is_inter(path: str) -> bool:
    return "Inter" in os.path.basename(path)

# ------------------------------------------------------------------ config
@dataclass(frozen=True)
class CaptionConfig:
    centre_y_frac: float = 0.755     # bottom, above platform UI
    safe_x0: float = 0.045
    safe_x1: float = 0.845           # right rail starts 0.865
    safe_y0: float = 0.685
    safe_y1: float = 0.830           # bottom UI starts ~0.845
    font_frac: float = 0.0375        # of frame height
    font_floor_frac: float = 0.031
    max_words: int = 4
    max_chars: int = 24
    max_phrase_s: float = 1.7
    max_lines: int = 2
    line_spacing: float = 1.18

CFG = CaptionConfig()

@dataclass
class Word:
    text: str
    start: float
    end: float

@dataclass
class Phrase:
    words: list[Word]
    @property
    def start(self): return self.words[0].start
    @property
    def end(self): return self.words[-1].end
    @property
    def text(self): return " ".join(w.text for w in self.words)

def chunk_phrases(words: list[Word], cfg: CaptionConfig = CFG) -> list[Phrase]:
    """Group word timings into on-screen phrases: <=4 words, <=24 chars,
    <=1.7s, break on sentence punctuation. Never one-word-at-a-time
    karaoke (unreadable at 210+ wpm) and never a paragraph."""
    phrases, cur = [], []
    for w in words:
        trial = cur + [w]
        text = " ".join(x.text for x in trial)
        too_long = (len(trial) > cfg.max_words or len(text) > cfg.max_chars
                    or (trial[-1].end - trial[0].start) > cfg.max_phrase_s)
        if cur and too_long:
            phrases.append(Phrase(cur)); cur = [w]
        else:
            cur = trial
        if cur and cur[-1].text.rstrip().endswith((".", "!", "?", "…")):
            phrases.append(Phrase(cur)); cur = []
    if cur:
        phrases.append(Phrase(cur))
    return phrases

def active_phrase(phrases: list[Phrase], t: float) -> Phrase | None:
    for p in phrases:
        if p.start - 0.04 <= t < p.end + 0.12:   # small hold, no flicker gap
            return p
    return None

def active_word_index(phrase: Phrase, t: float) -> int:
    idx = 0
    for i, w in enumerate(phrase.words):
        if t >= w.start:
            idx = i
    return idx

# ------------------------------------------------------------------ layout
@dataclass
class CaptionLayout:
    phrase_text: str
    active_index: int
    font_px: int
    font_is_inter: bool
    plate: tuple[int, int, int, int]          # x0,y0,x1,y1 px
    word_boxes: list[tuple[int, int, int, int]] = field(default_factory=list)
    lines: int = 1
    canvas: tuple[int, int] = (1080, 1920)

    def as_dict(self):
        return {"phrase": self.phrase_text, "active_index": self.active_index,
                "font_px": self.font_px, "font_is_inter": self.font_is_inter,
                "plate": list(self.plate),
                "word_boxes": [list(b) for b in self.word_boxes],
                "lines": self.lines, "canvas": list(self.canvas),
                "centre_y_frac": round((self.plate[1] + self.plate[3]) / 2
                                       / self.canvas[1], 4)}

def _wrap(phrase: Phrase, font, max_w: int, draw) -> list[list[int]]:
    """Word indices per line, greedy; returns [] if a word alone overflows."""
    space = draw.textlength(" ", font=font)
    lines, cur, cur_w = [], [], 0.0
    for i, w in enumerate(phrase.words):
        ww = draw.textlength(w.text, font=font)
        if ww > max_w:
            return []
        add = ww if not cur else cur_w + space + ww
        if cur and add > max_w:
            lines.append(cur); cur, cur_w = [i], ww
        else:
            cur.append(i); cur_w = add
    if cur:
        lines.append(cur)
    return lines

def layout_caption(phrase: Phrase, canvas=(1080, 1920),
                   cfg: CaptionConfig = CFG, t: float | None = None):
    """Measure + place. Raises ValueError if the phrase cannot fit the
    safe rect at or above the font floor (caller must re-chunk)."""
    W, H = canvas
    safe_w = int((cfg.safe_x1 - cfg.safe_x0) * W)
    pad_x = int(0.028 * W)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    fp = font_path()
    size = int(cfg.font_frac * H)
    floor = int(cfg.font_floor_frac * H)
    while size >= floor:
        font = ImageFont.truetype(fp, size)
        lines = _wrap(phrase, font, safe_w - 2 * pad_x, probe)
        if lines and len(lines) <= cfg.max_lines:
            break
        size -= 2
    else:
        raise ValueError(
            f"phrase {phrase.text!r} does not fit caption safe zone at "
            f"font floor {floor}px — re-chunk, do not shrink")
    font = ImageFont.truetype(fp, size)
    ascent, descent = font.getmetrics()
    line_h = int((ascent + descent) * cfg.line_spacing)
    space = probe.textlength(" ", font=font)
    line_widths = []
    for line in lines:
        w = sum(probe.textlength(phrase.words[i].text, font=font)
                for i in line) + space * (len(line) - 1)
        line_widths.append(w)
    plate_w = int(max(line_widths)) + 2 * pad_x
    pad_y = int(0.012 * H)
    plate_h = line_h * len(lines) + 2 * pad_y
    cx = int((cfg.safe_x0 + cfg.safe_x1) / 2 * W)
    cy = int(cfg.centre_y_frac * H)
    x0 = max(int(cfg.safe_x0 * W), min(cx - plate_w // 2,
                                       int(cfg.safe_x1 * W) - plate_w))
    y0 = cy - plate_h // 2
    if y0 < cfg.safe_y0 * H or y0 + plate_h > cfg.safe_y1 * H:
        raise ValueError("caption plate escapes vertical safe zone")
    boxes: list = [None] * len(phrase.words)
    for li, line in enumerate(lines):
        lx = x0 + (plate_w - line_widths[li]) / 2
        ly = y0 + pad_y + li * line_h
        for i in line:
            ww = probe.textlength(phrase.words[i].text, font=font)
            boxes[i] = (int(lx), int(ly), int(lx + ww), int(ly + ascent + descent))
            lx += ww + space
    return CaptionLayout(
        phrase_text=phrase.text,
        active_index=active_word_index(phrase, t) if t is not None else 0,
        font_px=size, font_is_inter=is_inter(fp),
        plate=(x0, y0, x0 + plate_w, y0 + plate_h),
        word_boxes=boxes, lines=len(lines), canvas=canvas), font

# ------------------------------------------------------------------ render
def render_caption(img: Image.Image, phrase: Phrase, t: float,
                   cfg: CaptionConfig = CFG):
    """Draw bottom caption with current-word highlight onto a copy."""
    layout, font = layout_caption(phrase, img.size, cfg, t=t)
    out = img.convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    x0, y0, x1, y1 = layout.plate
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(0.018 * img.size[1]),
                        fill=PLATE)
    out = Image.alpha_composite(out, overlay)
    d = ImageDraw.Draw(out)
    for i, (w, box) in enumerate(zip(phrase.words, layout.word_boxes)):
        if i == layout.active_index:
            pad = int(layout.font_px * 0.16)
            d.rounded_rectangle(
                [box[0] - pad, box[1] - int(pad * 0.7),
                 box[2] + pad, box[3] + int(pad * 0.7)],
                radius=int(layout.font_px * 0.22), fill=ACCENT + (255,))
            d.text((box[0], box[1]), w.text, font=font, fill=INK_ON_ACCENT)
        else:
            d.text((box[0], box[1]), w.text, font=font, fill=TEXT)
    return out.convert("RGB"), layout

# ------------------------------------------------------------------ export
def to_ass(phrases: list[Phrase], canvas=(1080, 1920),
           cfg: CaptionConfig = CFG) -> str:
    """ASS karaoke export (\\k per word) for players/core fallback.
    Alignment 2 = bottom-centre; MarginV keeps it above platform UI."""
    W, H = canvas
    margin_v = int(H * (1 - cfg.safe_y1) + 0.01 * H)
    size = int(cfg.font_frac * H)
    head = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Alignment, MarginL, MarginR, "
        "MarginV, Outline, Shadow\n"
        f"Style: Storyloom,Inter,{size},&H00FFFFFF,&H002B82D9,"
        f"&H00000000,&HC0000000,-1,2,{int(cfg.safe_x0*W)},"
        f"{int((1-cfg.safe_x1)*W)},{margin_v},3,0\n\n[Events]\n"
        "Format: Layer, Start, End, Style, Text\n")
    def ts(s):
        return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"
    lines = []
    for p in phrases:
        kara = "".join(
            f"{{\\k{max(1, round((w.end-w.start)*100))}}}{w.text} "
            for w in p.words).strip()
        lines.append(f"Dialogue: 0,{ts(p.start)},{ts(p.end)},Storyloom,{kara}")
    return head + "\n".join(lines) + "\n"

if __name__ == "__main__":
    demo = [Word(w, i * 0.28, i * 0.28 + 0.26) for i, w in enumerate(
        "your router can see you breathing through the wall".split())]
    phrases = chunk_phrases(demo)
    print(json.dumps([p.text for p in phrases], indent=1))
    print(to_ass(phrases))
