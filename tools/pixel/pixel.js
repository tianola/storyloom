// A 135x240 screen for the Checkpoint Replay reels: hard-edged shapes, dithered skies, tiles, bitmap text.
// Nothing here is smoothed; the page shows each pixel eight wide at 1080x1920.
export const W = 135,
  H = 240,
  TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const mix = (a, b, u) => a + (b - a) * u;
export const ramp = (t, a, b) => {
  const u = clamp((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};
/** Overshoots by a tenth, then settles. */
export const back = (u) => 1 + 2.2 * (clamp(u) - 1) ** 3 + 1.2 * (clamp(u) - 1) ** 2;
export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/** A repeatable number in 0..1 for a whole number. */
export const chance = (n) => {
  const s = Math.sin(n * 127.1 + 11.7) * 43758.5453;
  return s - Math.floor(s);
};
const wave1 = (x, seed) => {
  const i = Math.floor(x),
    f = x - i;
  return mix(chance(i + seed * 57), chance(i + 1 + seed * 57), f * f * (3 - 2 * f));
};
const M4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
/** The 4x4 dither threshold at a pixel, 0..1. */
export const bayer = (x, y) => (M4[(y & 3) * 4 + (x & 3)] + 0.5) / 16;

const known = new Map();
export function ink(hex) {
  let v = known.get(hex);
  if (v === undefined) {
    const n = parseInt(hex.slice(1), 16);
    v = (0xff000000 | ((n & 255) << 16) | (n & 0xff00) | (n >> 16)) >>> 0;
    known.set(hex, v);
  }
  return v;
}

export class Buf {
  constructor(w = W, h = H) {
    this.w = w;
    this.h = h;
    this.d = new Uint32Array(w * h);
  }
  clear() {
    this.d.fill(0);
    return this;
  }
  px(x, y, c) {
    x = Math.round(x);
    y = Math.round(y);
    if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.d[y * this.w + x] = ink(c);
  }
  rect(x, y, w, h, c) {
    const x0 = Math.max(0, Math.round(x)),
      y0 = Math.max(0, Math.round(y)),
      x1 = Math.min(this.w, Math.round(x) + Math.round(w)),
      y1 = Math.min(this.h, Math.round(y) + Math.round(h)),
      v = ink(c);
    for (let j = y0; j < y1; j++) if (x1 > x0) this.d.fill(v, j * this.w + x0, j * this.w + x1);
  }
  /** Pixels whose centre passes test(x, y), inside a box. */
  fill(x0, y0, x1, y1, c, test) {
    const v = ink(c);
    for (let y = Math.max(0, Math.floor(y0)); y <= Math.min(this.h - 1, Math.ceil(y1)); y++)
      for (let x = Math.max(0, Math.floor(x0)); x <= Math.min(this.w - 1, Math.ceil(x1)); x++) if (test(x, y)) this.d[y * this.w + x] = v;
  }
  oval(cx, cy, rx, ry, c) {
    if (rx > 0 && ry > 0) this.fill(cx - rx, cy - ry, cx + rx, cy + ry, c, (x, y) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1);
  }
  ring(cx, cy, r, wide, c) {
    this.fill(cx - r, cy - r, cx + r, cy + r, c, (x, y) => {
      const d = Math.hypot(x - cx, y - cy);
      return d <= r && d > r - wide;
    });
  }
  /** A thick line with round ends; its radius can change from ra to rb. */
  limb(ax, ay, bx, by, ra, rb, c) {
    const r = Math.max(ra, rb),
      dx = bx - ax,
      dy = by - ay,
      l = dx * dx + dy * dy || 1e-9;
    this.fill(Math.min(ax, bx) - r, Math.min(ay, by) - r, Math.max(ax, bx) + r, Math.max(ay, by) + r, c, (x, y) => {
      const u = clamp(((x - ax) * dx + (y - ay) * dy) / l);
      return Math.hypot(x - ax - dx * u, y - ay - dy * u) <= mix(ra, rb, u);
    });
  }
  poly(pts, c) {
    const xs = pts.map((p) => p[0]),
      ys = pts.map((p) => p[1]);
    this.fill(Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), c, (x, y) => {
      let on = false;
      for (let i = 0, j = pts.length - 1; i < pts.length; j = i++)
        if (pts[i][1] > y !== pts[j][1] > y && x < ((pts[j][0] - pts[i][0]) * (y - pts[i][1])) / (pts[j][1] - pts[i][1]) + pts[i][0]) on = !on;
      return on;
    });
  }
  /** Rows of characters, each a colour in pal; '.' is empty. */
  sprite(rows, pal, x, y, { k = 1, flip = false, one } = {}) {
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) {
        const ch = row[flip ? row.length - 1 - i : i];
        if (ch !== '.') this.rect(Math.round(x) + i * k, Math.round(y) + j * k, k, k, one || pal[ch]);
      }
    });
  }
  put(src, x = 0, y = 0, one) {
    x = Math.round(x);
    y = Math.round(y);
    const v = one && ink(one);
    for (let j = Math.max(0, -y); j < src.h && j + y < this.h; j++)
      for (let i = Math.max(0, -x); i < src.w && i + x < this.w; i++) {
        const c = src.d[j * src.w + i];
        if (c) this.d[(j + y) * this.w + i + x] = v || c;
      }
  }
  /** Puts an edge of colour c around everything drawn so far. */
  edge(c) {
    const v = ink(c),
      s = this.d.slice(),
      { w, h } = this;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = y * w + x;
        if (!s[i] && ((x && s[i - 1]) || (x < w - 1 && s[i + 1]) || (y && s[i - w]) || (y < h - 1 && s[i + w]))) this.d[i] = v;
      }
    return this;
  }
}

// ---- text: Pixelify Sans read back onto its own grid, so a letter is the same pixels at every size
const GLYPH = new Map(),
  CELL = 0.0907;
// letters the font draws in a way that reads as another letter on a phone: [rows above the baseline row, rows]
const OWN = {
  1: [6, '.#.', '##.', '.#.', '.#.', '.#.', '.#.', '###'],
  e: [4, '.###.', '#...#', '#####', '#....', '.###.'],
  j: [6, '..#', '...', '..#', '..#', '..#', '..#', '..#', '..#', '##.'],
  A: [6, '.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  B: [6, '####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
  E: [6, '#####', '#....', '#....', '####.', '#....', '#....', '#####'],
  H: [6, '#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
};
export function glyphs(family) {
  const cv = new OffscreenCanvas(160, 160),
    c = cv.getContext('2d', { willReadFrequently: true }),
    S = 8 / CELL;
  c.font = `${S}px ${family}`;
  for (let n = 32; n < 127; n++) {
    const ch = String.fromCharCode(n);
    c.clearRect(0, 0, 160, 160);
    c.fillText(ch, 0, 100);
    const d = c.getImageData(0, 0, 160, 160).data,
      rows = [];
    for (let j = 8; j >= -3; j--) {
      const y = Math.round(100 - (0.033 + CELL * j) * S);
      rows.push(Array.from({ length: 12 }, (_, i) => d[(y * 160 + Math.round((0.105 + CELL * i) * S)) * 4 + 3] > 128));
    }
    GLYPH.set(ch, { rows, w: ch === ' ' ? 3 : Math.round(c.measureText(ch).width / 8) });
  }
  for (const [ch, [up, ...art]] of Object.entries(OWN))
    GLYPH.set(ch, { w: art[0].length + 1, rows: Array.from({ length: 12 }, (_, j) => [...(art[j - 8 + up] || '')].map((q) => q === '#')) });
}
export const wide = (s, k = 1) => [...s].reduce((a, ch) => a + GLYPH.get(ch).w, -1) * k;
/** Text on baseline y. at: 0 left, 0.5 centre, 1 right. */
export function text(b, s, x, y, c, { k = 1, at = 0.5, edge, thick = k > 1 ? 2 : 1 } = {}) {
  const x0 = Math.round(x - wide(s, k) * at);
  y = Math.round(y);
  const lay = (dx, dy, col) => {
    let X = x0 + dx;
    for (const ch of s) {
      const g = GLYPH.get(ch);
      g.rows.forEach((row, j) => row.forEach((on, i) => on && b.rect(X + i * k, y + dy + (j - 8) * k - k, k, k, col)));
      X += g.w * k;
    }
  };
  if (edge) for (let j = -thick; j <= thick + 1; j++) for (let i = -thick; i <= thick; i++) if (Math.abs(i) + Math.abs(j) <= thick + 1) lay(i, j, edge);
  lay(0, 0, c);
}
/** A signboard with one or more rows of small text. */
export function plate(b, rows, x, y, { back: bg = '#fff6e0', c = '#1a1233', edge = '#1a1233' } = {}) {
  const w = Math.max(...rows.map((r) => wide(r))) + 8,
    h = rows.length * 10 + 5;
  b.rect(x - w / 2 - 1, y - 1, w + 2, h + 2, edge);
  b.rect(x - w / 2, y, w, h, bg);
  rows.forEach((r, i) => text(b, r, x, y + 10 + i * 10, c));
}

// ---- backgrounds
/** Flat bands of colour from top to bottom, dithered into each other. */
export function sky(bands, { stars = 0, seed = 4, foot = 205 } = {}) {
  const b = new Buf();
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      const v = Math.min(bands.length - 1.001, (y / foot) * (bands.length - 1)),
        i = Math.floor(v);
      b.px(x, y, bands[v - i > 0.5 + bayer(x, y) * 0.5 ? i + 1 : i]);
    }
  const r = rng(seed);
  for (let i = 0; i < stars; i++) b.px(r() * W, r() * 105, i % 4 ? '#c7a7ff' : '#fff6e0');
  return b;
}
export function twinkle(b, t, n = 9, seed = 1, low = 90) {
  for (let i = 0; i < n; i++) {
    const on = Math.sin(t * (1.6 + chance(i + seed)) * 2 + i * 2.1);
    if (on < 0.35) continue;
    const x = Math.floor(chance(i * 3 + seed) * W),
      y = Math.floor(chance(i * 7 + seed) * low);
    b.px(x, y, '#fff6e0');
    if (on > 0.8) for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) b.px(x + a, y + c, '#c7a7ff');
  }
}
export function sun(b, x, y, r, hi = '#ffe9a0', lo = '#ffd05c') {
  for (let j = -r; j <= r; j++) {
    if (j >= r * 0.2 && j % 4 === 0) continue;
    const h = Math.floor(Math.sqrt(r * r - j * j));
    b.rect(x - h, y + j, h * 2, 1, j < 0 ? hi : lo);
  }
}
export function cloud(b, x, y, hi = '#ffd9c9', lo = '#f79aa0', k = 1) {
  for (const [a, d, r] of [[0, 0, 8], [10, -4, 10], [22, 0, 8], [-9, 3, 5], [31, 3, 5]])
    for (let j = -r; j <= r; j++) {
      const h = Math.floor(Math.sqrt(r * r - j * j));
      if (d + j < 6) b.rect(x + (a - h) * k, y + (d + j) * k, h * 2 * k, Math.ceil(k), d + j > 2 ? lo : hi);
    }
}
/** A ridge that scrolls. kind: 'hill' round, 'mesa' flat tops, 'peak' pointed with snow. */
export function ridge(b, kind, base, tall, len, scroll, c, edge, seed = 1, snow) {
  for (let x = 0; x < W; x++) {
    const u = (x + scroll) / len;
    let v;
    if (kind === 'hill') v = 0.75 * wave1(u, seed) + 0.25 * wave1(u * 2.7, seed + 3);
    else if (kind === 'mesa') v = clamp((wave1(u, seed) - 0.42) * 7) * (0.72 + 0.28 * Math.round(wave1(u * 0.7, seed + 5) * 3) / 3) + 0.05 * wave1(u * 6, seed + 2);
    else {
      const i = Math.floor(u),
        up = 0.55 + 0.45 * chance(i + seed * 31);
      v = Math.max(up * (1 - Math.abs(u - i - 0.5) * 2), 0.6 * (1 - Math.abs(((u + 0.5) % 1) - 0.5) * 2)) + 0.04 * wave1(u * 9, seed);
    }
    const y = Math.round(base - tall * v);
    b.rect(x, y, 1, H - y, c);
    b.rect(x, y, 1, 1, edge);
    if (snow && kind === 'peak' && v > 0.45) b.rect(x, y, 1, Math.max(1, Math.round((v - 0.45) * tall * 0.62 + 3 * wave1(x + scroll, 9))), snow);
  }
}

// ---- ground
const THEMES = {
  grass: { body: '#7a3b5e', dark: '#3e1b45', lit: '#96506c', dot: '#5c2a53', top: '#2fbf71', hi: '#8df06a' },
  sand: { body: '#c4693c', dark: '#7a3230', lit: '#e08c4c', dot: '#a04e34', top: '#f2b456', hi: '#ffe08a' },
  snow: { body: '#4b6aa8', dark: '#27376f', lit: '#6f93cc', dot: '#385190', top: '#cfe9ff', hi: '#ffffff' },
  cave: { body: '#3d3a63', dark: '#1d1a38', lit: '#585488', dot: '#2c2949', top: '#3fa79a', hi: '#7be8c8' },
  brick: { body: '#6b2f4a', dark: '#2c1230', lit: '#8a4459', dot: '#4f2140', top: '#a8566a', hi: '#d98a86' },
  gold: { body: '#b0652a', dark: '#5d2c22', lit: '#d98d3a', dot: '#8d4a26', top: '#ffd05c', hi: '#fff0b0' },
};
const atlas = new Map();
function tile(theme, top, n) {
  const key = theme + top + n;
  if (atlas.has(key)) return atlas.get(key);
  const p = THEMES[theme],
    b = new Buf(16, 16),
    r = rng(n * 91 + 7);
  b.rect(0, 0, 16, 16, p.body);
  if (theme === 'brick') {
    for (const [x, y, w] of [[0, 0, 11], [12, 0, 4], [0, 8, 4], [5, 8, 11]]) {
      b.rect(x, y, w, 7, p.body);
      b.rect(x, y, w, 1, p.lit);
      b.rect(x + w, y, 1, 8, p.dark);
      b.rect(x, y + 7, w, 1, p.dark);
      if (r() > 0.5) b.rect(x + 1 + r() * 3, y + 3, 2, 1, p.dot);
    }
    b.rect(15, 0, 1, 7, p.lit);
  } else if (theme === 'sand') {
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) if ((y + Math.round(Math.sin((x / 16) * TAU) * 1)) % 7 === 0) b.px(x, y, y > 7 ? p.dot : p.dark);
    for (let i = 0; i < 3; i++) b.rect(r() * 13, r() * 14, 3, 1, p.lit);
  } else {
    b.rect(0, 15, 16, 1, p.dark);
    b.rect(15, 0, 1, 16, p.dark);
    for (let i = 0; i < 2; i++) {
      const x = 1 + Math.floor(r() * 8),
        y = 5 + Math.floor(r() * 6);
      b.rect(x, y, 5, 3, p.lit);
      b.rect(x, y + 3, 5, 1, p.dot);
    }
    b.rect(9 + r() * 4, 11 + r() * 2, 2, 2, p.dot);
  }
  if (top) {
    b.rect(0, 0, 16, 5, p.top);
    b.rect(0, 0, 16, 2, p.hi);
    for (let x = 0; x < 16; x += 2) b.rect(x, 5, 2, theme === 'snow' ? Math.round(3 * Math.sin((x / 16) * Math.PI + n)) ** 2 / 3 : [2, 0, 3, 1, 2, 0, 1, 3][(x / 2 + n * 3) % 8], p.top);
    for (let i = 0; i < 3; i++) b.px(r() * 16, 3, p.hi);
  }
  atlas.set(key, b);
  return b;
}
/** Solid ground from x0 to x1 (whole columns of 16), top at y. scroll moves the pattern; dy(x) moves a column. */
export function ground(b, theme, x0, x1, y, dy = () => 0, { deep = 7, id = 0 } = {}) {
  for (let x = x0, i = 0; x < x1; x += 16, i++) {
    const o = dy(x + 8);
    if (x > W || x < -16 || y + o > H) continue;
    for (let j = 0; j < deep; j++) b.put(tile(theme, j === 0, Math.floor(chance(i * 13 + j * 5 + id) * 4)), x, y + j * 16 + o);
    if (x === x0) b.rect(x, y + o, 1, deep * 16, THEMES[theme].dark);
    if (x + 16 >= x1) b.rect(x + 15, y + o, 1, deep * 16, THEMES[theme].dark);
  }
}
/** Things left in the ground: [kind, x, y], kind bone, gem, skull or shell. */
const RELICS = {
  bone: ['##.......##', '###########', '###########', '##.......##'],
  gem: ['..#####..', '.#hh####.', '#hh######', '.#######.', '..#####..', '...###...', '....#....'],
  skull: ['..######..', '.########.', '##########', '#..####..#', '#..####..#', '####..####', '.########.', '..#.##.#..'],
  shell: ['...####...', '..#hh###..', '.#h#..###.', '.#h#.#.##.', '.##..#.##.', '..###..##.', '...#####..'],
};
export function relics(b, list, c, h, dy = () => 0) {
  for (const [kind, x, y] of list) {
    b.sprite(RELICS[kind], { '#': '#1a1233' }, x, y + 1 + dy(x), { one: '#1a1233' });
    b.sprite(RELICS[kind], { '#': c, h }, x, y + dy(x));
  }
}
export function lava(b, y, t, [hot, mid, low] = ['#ffe14d', '#ff5a3c', '#ffb35c']) {
  for (let x = 0; x < W; x++) {
    const top = Math.round(y + Math.sin(x / 7 + t * 2.4) * 1.3 + Math.sin(x / 3.1 - t * 3) * 0.6);
    b.rect(x, top, 1, H, mid);
    b.rect(x, top, 1, 2, hot);
  }
  for (let j = Math.round(y) + 5, n = 0; j < H; j += 4, n++) for (let i = 0; i < 5; i++) b.rect(((i * 34 + n * 13 + t * (n % 2 ? 9 : -7)) % 170 + 170) % 170 - 20, j, 6, 1, low);
  for (let i = 0; i < 5; i++) {
    const life = (t * 0.7 + chance(i)) % 1; // bubbles that jump out
    const x = chance(i * 5 + Math.floor(t * 0.7 + chance(i))) * W;
    b.rect(x, y - 34 * life * (1 - life) * 2, 2, 2, hot);
  }
}

// ---- small things
export function burst(b, x, y, since, { n = 10, speed = 46, life = 0.55, fall = 90, c = ['#fff6e0', '#ffe14d'], seed = 1, size = 2, up = 0 } = {}) {
  if (since < 0 || since > life) return;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU + chance(i + seed) * 0.8,
      v = speed * (0.5 + 0.7 * chance(i * 3 + seed)),
      s = since > life * 0.6 ? Math.max(1, size - 1) : size;
    b.rect(x + Math.cos(a) * v * since, y + Math.sin(a) * v * since - up * since + fall * since * since, s, s, c[i % c.length]);
  }
}
export function puff(b, x, y, since, c = '#fff6e0', r = 5) {
  if (since < 0 || since > 0.42) return;
  const u = since / 0.42;
  for (const s of [-1, 1]) for (let i = 0; i < 2; i++) b.oval(x + s * (3 + (10 + i * 5) * u), y - 1 - i * 3 * u, r * (1 - u) * (i ? 0.7 : 1) + 0.4, r * (1 - u) * (i ? 0.7 : 1) + 0.4, c);
}
export function coin(b, x, y, t, r = 5) {
  const w = Math.abs(Math.cos(t * 5)) * (r - 1) + 0.8;
  b.oval(x, y, w + 1.2, r + 1.2, '#7a3230');
  b.oval(x, y, w, r, '#ffd05c');
  if (w > 2) b.rect(x - w * 0.35, y - r * 0.5, Math.max(1, w * 0.4), r, '#fff6b8');
}
export function heart(b, x, y, c, k = 1) {
  for (const [i, j, w] of [[1, 0, 2], [4, 0, 2], [0, 1, 7], [0, 2, 7], [1, 3, 5], [2, 4, 3], [3, 5, 1]]) b.rect(x + i * k, y + j * k, w * k, k, c);
}
export function spikes(b, x0, x1, y, dy = () => 0, c = '#e8e4f4', low = '#8d86b5') {
  for (let x = x0; x < x1; x += 8) {
    const o = dy(x);
    for (let j = 0; j < 9; j++) {
      const h = Math.floor(j / 2.4);
      b.rect(x + 3 - h, y - 9 + j + o, h * 2 + 1, 1, c);
      b.rect(x + 4, y - 9 + j + o, h, 1, low);
    }
  }
}
export function saw(b, x, y, r, t) {
  const a = t * 9;
  b.fill(x - r - 3, y - r - 3, x + r + 3, y + r + 3, '#1a1233', (i, j) => {
    const q = Math.atan2(j - y, i - x) + a;
    return Math.hypot(i - x, j - y) <= r + 1 + 2.5 * (((q / TAU) * 10 + 50) % 1);
  });
  b.fill(x - r - 3, y - r - 3, x + r + 3, y + r + 3, '#d9d4ec', (i, j) => {
    const q = Math.atan2(j - y, i - x) + a;
    return Math.hypot(i - x, j - y) <= r - 1 + 3 * (((q / TAU) * 10 + 50) % 1);
  });
  b.oval(x, y, r * 0.62, r * 0.62, '#9c94c4');
  b.oval(x + Math.cos(a) * r * 0.3, y - Math.sin(a) * r * 0.3, 1.4, 1.4, '#fff6e0');
  b.oval(x, y, 2.4, 2.4, '#1a1233');
}
/** The jump button: down goes from 0 to 1. */
export function button(b, x, y, down, r = 12, face = '#ff4d6d') {
  const d = Math.round(3 * down);
  b.oval(x, y + 4, r + 2, r * 0.82 + 2, '#1a1233');
  b.oval(x, y + 3, r, r * 0.82, '#a3214a');
  b.oval(x, y + d - 1, r + 1, r * 0.82 + 1, '#1a1233');
  b.oval(x, y + d - 1, r, r * 0.82, down > 0.5 ? '#ff8aa0' : face);
  b.oval(x - r * 0.35, y + d - 1 - r * 0.38, r * 0.3, r * 0.16, '#ffd0d8');
  const q = r / 16,
    Y = y + d - 1;
  b.poly([[x, Y - 8 * q], [x + 8 * q, Y + 1], [x - 8 * q, Y + 1]], '#fff6e0');
  b.rect(x - 3 * q, Y, 6 * q, 7 * q, '#fff6e0');
}
export function bubble(b, x, y, w, h, tail = -1) {
  b.rect(x - w / 2 - 1, y - h / 2 + 1, w + 2, h - 2, '#1a1233');
  b.rect(x - w / 2 + 1, y - h / 2 - 1, w - 2, h + 2, '#1a1233');
  b.rect(x - w / 2, y - h / 2 + 1, w, h - 2, '#fff6e0');
  b.rect(x - w / 2 + 1, y - h / 2, w - 2, h, '#fff6e0');
  for (const [i, r] of [[0, 2.6], [1, 1.6]]) {
    b.oval(x + tail * (w * 0.28 + 5 * i), y + h / 2 + 4 + i * 6, r + 1, r + 1, '#1a1233');
    b.oval(x + tail * (w * 0.28 + 5 * i), y + h / 2 + 4 + i * 6, r, r, '#fff6e0');
  }
}

// ---- words of the narration
const HANGS = /^(a|an|the|of|in|on|at|to|for|by|with|and|or|but|so|that|your|you're|its|is|are|which|it's|if|he|you|who)$/i;
/** Caption phrases that fit one row at twice the letter size; a comma or full stop ends one. */
export function phrases(lines, k = 2, room = 127) {
  const all = [];
  for (const line of lines) {
    let now = [];
    const say = (l) => l.map((w) => w.w.replace(/[,.]+$/, '')).join(' ');
    for (const w of line) {
      if (now.length && wide(say([...now, w]), k) > room) {
        const next = [];
        while (now.length > 1 && HANGS.test(now.at(-1).w) && wide(say([now.at(-1), ...next, w]), k) <= room) next.unshift(now.pop());
        all.push(now);
        now = next;
      }
      now.push(w);
      if (/[.,?!]$/.test(w.w)) {
        all.push(now);
        now = [];
      }
    }
    if (now.length) all.push(now);
  }
  return all.map((p, i) => ({ words: p, from: p[0].s - 0.04, to: Math.min(all[i + 1] ? all[i + 1][0].s - 0.04 : 1e9, p.at(-1).e + 0.4) }));
}
export function caption(b, list, t, y = 183, hot = '#ffe14d') {
  const p = list.find((q) => t >= q.from && t < q.to);
  if (!p) return;
  const ws = p.words.map((w) => w.w.replace(/[,.]+$/, '')),
    gap = 8;
  let x = Math.round(W / 2 - (ws.reduce((a, w) => a + wide(w, 2), 0) + gap * (ws.length - 1)) / 2);
  const hop = t - p.from < 0.05 ? 2 : 0;
  ws.forEach((w, i) => {
    const on = t >= p.words[i].s - 0.04 && (i + 1 === ws.length || t < p.words[i + 1].s - 0.04);
    text(b, w, x, y + hop - (on ? 1 : 0), on ? hot : '#fff6e0', { k: 2, at: 0, edge: '#1a1233' });
    x += wide(w, 2) + gap;
  });
}
