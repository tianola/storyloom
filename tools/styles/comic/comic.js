// ClippinEvrythinggg in motion: comic panels in thick ink and printing dots, which burst into rays or get slammed on top of
// each other. Everything is drawn in 1080x1920 units. Drawings move in 12 poses a second, panels and camera on every frame.
import { noise, row, layer, path, curve, clamp, mix, smooth, TAU } from '../lib.js';

export const POSES = 12;
export const INK = '#120a1e', WHITE = '#fff', CYAN = '#22d3ee', BLUE = '#0b8fd6', PINK = '#ff3d8b', YELLOW = '#ffe600', RED = '#ff2a2a', ORANGE = '#ff8a00', PURPLE = '#7b3ff2', NIGHT = '#2a1a5e';
let K = 1; // canvas pixels per unit

// ---- time
/** at(line, 'word', nth) = the second that word starts, lines counted from 1. */
export const clock = (words) => (line, word, nth = 1) => {
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, ''),
    hits = words[line - 1].filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"`);
  return hits[nth - 1].s;
};
export const ramp = (t, a, b) => smooth(a, b, t);
/** 0 before a, then past 1 and back. */
export const pop = (t, a, d = 0.24) => {
  const u = clamp((t - a) / d);
  return u <= 0 ? 0 : 1 + 2.9 * (u - 1) ** 3 + 1.9 * (u - 1) ** 2;
};
/** A shake that starts at a and dies out: [x, y]. */
export const shake = (t, a, size = 26, d = 0.4) => {
  const u = (t - a) / d;
  return u < 0 || u > 1 ? [0, 0] : [size * (1 - u) * Math.sin(u * 31), size * (1 - u) * Math.cos(u * 27)];
};

// ---- ink
/** A closed smooth shape: flat colour and an ink line that is heavier low on the right. Returns its path for tone() and clips. */
export function blob(c, pts, fill, w = 15, n = 12) {
  const p = new Path2D();
  curve(pts, n, true).forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y)));
  p.closePath();
  return inked(c, p, fill, w);
}
export const poly = (c, pts, fill, w = 15) => {
  const p = new Path2D();
  pts.forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y)));
  p.closePath();
  return inked(c, p, fill, w);
};
export const oval = (c, x, y, rx, ry, fill, w = 15, a = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, a, 0, TAU); return inked(c, p, fill, w); };
export const slab = (c, x, y, w, h, r, fill, line = 15) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return inked(c, p, fill, line); };
export function inked(c, p, fill, w) {
  c.lineJoin = c.lineCap = 'round';
  if (w) {
    c.strokeStyle = c.fillStyle = INK;
    c.lineWidth = w;
    c.save();
    c.translate(w * 0.28, w * 0.42);
    c.stroke(p);
    c.fill(p);
    c.restore();
    c.stroke(p);
  }
  if (fill) { c.fillStyle = fill; c.fill(p); }
  return p;
}
export const line = (c, pts, w, color = INK) => { path(c, pts); c.lineJoin = c.lineCap = 'round'; c.strokeStyle = color; c.lineWidth = w; c.stroke(); };
/** Printing dots inside a path. size(x, y) from 0 to 1 over the box [x0, y0, x1, y1]. */
export function tone(c, p, color, [x0, y0, x1, y1], size, step = 20) {
  c.save();
  if (p) c.clip(p);
  c.fillStyle = color;
  c.beginPath();
  for (let j = Math.floor(y0 / step / 0.5); j * step * 0.5 < y1; j++)
    for (let i = Math.floor(x0 / step); i * step < x1; i++) {
      const x = i * step + (j & 1 ? step / 2 : 0), y = j * step * 0.5, r = clamp(size(x, y)) * step * 0.52;
      if (r > 0.8) { c.moveTo(x + r, y); c.arc(x, y, r, 0, TAU); }
    }
  c.fill();
  c.restore();
}

// ---- backgrounds
const baked = new Map();
/** Dots that never move are printed once. */
function screen(c, key, draw) {
  if (!baked.has(key)) {
    const cv = layer(1400 * K, 2240 * K), g = cv.getContext('2d');
    g.scale(K, K);
    g.translate(160, 160);
    draw(g);
    baked.set(key, cv);
  }
  c.drawImage(baked.get(key), -160, -160, 1400, 2240);
}
/** Rays from x, y. This is what a burst panel turns into. */
export function rays(c, t, { x = 540, y = 960, a = CYAN, b = WHITE, dot = BLUE, n = 22, near = 380, spin = 0.05 } = {}) {
  c.fillStyle = a;
  c.fillRect(-1300, -1300, 3700, 4500);
  c.fillStyle = b;
  c.beginPath();
  for (let i = 0; i < n; i++) {
    const q = (i / n) * TAU + spin * t;
    c.moveTo(x, y);
    c.lineTo(x + 2400 * Math.cos(q), y + 2400 * Math.sin(q));
    c.lineTo(x + 2400 * Math.cos(q + Math.PI / n), y + 2400 * Math.sin(q + Math.PI / n));
  }
  c.fill();
  if (dot) screen(c, `rays ${x} ${y} ${dot} ${near}`, (g) => tone(g, null, dot, [-160, -160, 1240, 2080], (X, Y) => 0.62 * clamp((Math.hypot(X - x, Y - y) - near) / 750), 26));
}
/** Flat colour with dots that grow towards one side. */
export function flat(c, color, dot, side = 'down') {
  c.fillStyle = color;
  c.fillRect(-400, -400, 1900, 2800);
  const f = { down: (x, y) => (y - 500) / 1700, up: (x, y) => (1300 - y) / 1900, right: (x) => (x - 250) / 1100, left: (x) => (830 - x) / 1100 }[side];
  screen(c, `flat ${dot} ${side}`, (g) => tone(g, null, dot, [-160, -160, 1240, 2080], (x, y) => 0.8 * clamp(f(x, y)), 30));
}
/** Lines that rush past, along angle a. */
export function rush(c, t, color, { a = 0, n = 26, speed = 2600, seed = 1 } = {}) {
  c.save();
  c.translate(540, 960);
  c.rotate(a);
  c.fillStyle = color;
  c.beginPath();
  for (let i = 0; i < n; i++) {
    const y = -1150 + (2300 * (i + 0.5 + 0.4 * noise(i * 3.3, seed))) / n, l = 500 + 380 * noise(i * 1.7, seed + 4), w = 5 + 11 * Math.abs(noise(i * 2.1, seed + 8)), x = 1400 - ((t * speed * (0.8 + 0.3 * noise(i, seed)) + i * 977) % 3400);
    c.moveTo(x, y); c.lineTo(x + l, y - w); c.lineTo(x + l, y + w);
  }
  c.fill();
  c.restore();
}
/** Moves the view: [x, y] comes to the middle of the picture, enlarged by z and turned by a. */
export function look(c, [x, y, z = 1, a = 0]) {
  c.translate(540, 960);
  c.rotate(a);
  c.scale(z, z);
  c.translate(-x, -y);
}
/** Draws f with 0, 0 at x, y. */
export function put(c, x, y, { k = 1, kx = 1, a = 0 }, f) {
  if (k < 0.01) return;
  c.save();
  c.translate(x, y);
  c.rotate(a);
  c.scale(k * kx, k);
  f(c);
  c.restore();
}

// ---- words
/** Letters in thick ink with a block shadow. */
export function shout(c, s, x, y, size, fill = WHITE, drop = size * 0.1) {
  c.font = `400 ${size}px Bangers`;
  c.lineJoin = 'round';
  c.lineWidth = size * 0.19;
  c.strokeStyle = INK;
  for (let i = drop; i > -2; i -= 2) c.strokeText(s, x + Math.max(0, i), y + Math.max(0, i));
  c.fillStyle = fill;
  c.fillText(s, x, y);
}
export const starPts = (rx, ry, n = 12, deep = 0.7, seed = 0) => Array.from({ length: n * 2 }, (_, i) => {
  const a = (i / n) * Math.PI, r = i % 2 ? deep : 1 + 0.13 * noise(i * 2.7, seed);
  return [rx * r * Math.cos(a), ry * r * Math.sin(a)];
});
/** A sound that is also a drawing: the word, on a jagged star if `on` is a colour. u grows from 0 to 1 and past it. */
export function bang(c, s, x, y, size, { u = 1, a = -0.08, fill = YELLOW, on = null, seed = s.length } = {}) {
  put(c, x, y, { k: u, a }, () => {
    c.textAlign = 'center';
    c.font = `400 ${size}px Bangers`;
    const w = c.measureText(s).width;
    if (on) poly(c, starPts(w * 0.5 + size * 0.85, size * 1.25, 13, 0.72, seed), on, 15);
    shout(c, s, 0, size * 0.36, size, fill);
  });
}
/** A speech balloon; the tail points to tx, ty. */
export function balloon(c, lines, x, y, size, [tx, ty], u = 1, fill = WHITE) {
  put(c, x, y, { k: u }, () => {
    c.font = `400 ${size}px Bangers`;
    c.textAlign = 'center';
    const w = Math.max(...lines.map((l) => c.measureText(l).width)) / 2 + size * 0.75, h = (lines.length * size * 1.06) / 2 + size * 0.5, a = Math.atan2(ty / h, tx / w), p = new Path2D();
    p.ellipse(0, 0, w * 1.08, h * 1.12, 0, a + 0.16, a - 0.16 + TAU);
    p.lineTo(tx, ty);
    p.closePath();
    inked(c, p, fill, 12);
    c.fillStyle = INK;
    lines.forEach((l, i) => c.fillText(l, 0, (i - (lines.length - 1) / 2) * size * 1.06 + size * 0.36));
  });
}
/** The yellow box of a narrator: where, when, or whose claim. */
export function note(c, s, x, y, size = 50, u = 1, fill = YELLOW) {
  put(c, x, y, { k: u, a: -0.02 }, () => {
    c.font = `400 ${size}px Bangers`;
    c.textAlign = 'center';
    const w = c.measureText(s).width + size * 0.9;
    if (w > 980) throw new Error(`"${s}" is ${Math.round(w)} wide, 980 fit`);
    slab(c, -w / 2, -size * 0.72, w, size * 1.44, 6, fill, 11);
    c.fillStyle = INK;
    c.fillText(s, 0, size * 0.36);
  });
}
/** A panel inside the page: white gutter, ink frame, f drawn inside. */
export function panel(c, pts, f, from = [0, 0], u = 1) {
  if (u <= 0) return;
  c.save();
  c.translate(from[0] * (1 - u), from[1] * (1 - u));
  const p = new Path2D();
  pts.forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y)));
  p.closePath();
  c.lineJoin = 'miter';
  c.strokeStyle = WHITE; c.lineWidth = 60; c.stroke(p);
  c.save(); c.clip(p); f(c); c.restore();
  c.lineJoin = 'miter';
  c.strokeStyle = INK; c.lineWidth = 17; c.stroke(p);
  c.restore();
}

// ---- one panel gives way to the next
const GIVE = {
  /** The old panel bursts from a point, and its pieces fly off as the rays of the next one. */
  burst(c, old, next, u, s) {
    const [X, Y] = s.focus ?? [540, 900], n = 11, go = clamp((u - 0.16) / 0.84), out = 1750 * go ** 1.7;
    c.drawImage(next, 0, 0, 1080, 1920);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU + 0.3, b = a + TAU / n, m = (a + b) / 2, far = 2600, p = new Path2D(), slow = 0.8 + 0.35 * noise(i * 2.3, s.seed);
      p.moveTo(X, Y); p.lineTo(X + far * Math.cos(a), Y + far * Math.sin(a)); p.lineTo(X + far * Math.cos(b), Y + far * Math.sin(b)); p.closePath();
      c.save();
      c.translate(out * slow * Math.cos(m), out * slow * Math.sin(m));
      c.save();
      c.clip(p);
      c.drawImage(old, 0, 0, 1080, 1920);
      c.globalAlpha = clamp(go * 2.4);
      c.fillStyle = s.rays?.[i % 2] ?? (i % 2 ? YELLOW : WHITE);
      c.fillRect(-100, -100, 1300, 2200);
      c.restore();
      if (go > 0) { c.strokeStyle = INK; c.lineWidth = 15; c.lineJoin = 'round'; c.stroke(p); }
      c.restore();
    }
    const r = u < 0.5 ? 620 * smooth(0, 0.42, u) : 620 * (1 - smooth(0.5, 0.95, u));
    if (r > 8) put(c, X, Y, { a: u * 0.5 }, () => { poly(c, starPts(r, r, 12, 0.62, s.seed), YELLOW, 18); poly(c, starPts(r * 0.62, r * 0.62, 12, 0.62, s.seed + 1), WHITE, 0); });
  },
  /** The next panel is slammed on top of the old one, from `side`. */
  slam(c, old, next, u, s) {
    const [dx, dy] = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] }[s.side ?? 'right'], v = clamp(u / 0.62), e = 1 - v ** 2.2, hit = u > 0.62 ? (1 - u) / 0.38 : 0, j = 24 * hit * Math.sin(u * 60);
    c.save();
    c.translate(-dx * 190 * (1 - e), -dy * 190 * (1 - e));
    c.drawImage(old, 0, 0, 1080, 1920);
    c.restore();
    c.save();
    c.translate(540 + dx * 1300 * e + j * dy, 960 + dy * 2150 * e + j * dx);
    c.rotate(0.16 * e * (s.seed % 2 ? 1 : -1));
    c.scale(1 + 0.05 * hit, 1 + 0.05 * hit);
    c.translate(-540, -960);
    c.fillStyle = INK; c.fillRect(-52, -52, 1184, 2024);
    c.fillStyle = WHITE; c.fillRect(-36, -36, 1152, 1992);
    c.drawImage(next, 0, 0, 1080, 1920);
    c.restore();
  },
};

// ---- captions
function phrases(words, c) {
  const out = [];
  for (const said of words) {
    let now = [];
    for (const w of said) {
      const say = w.w.replace(/[.,]$/, '');
      if (now.length && (now.length === 4 || c.measureText([...now.map((x) => x.say), say].join(' ')).width > 760)) out.push(now), (now = []);
      now.push({ ...w, say });
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}
const BASE = 1462, SIZE = 92;

/** scenes: [{ name, whole, dur, how: 'burst' | 'slam', focus, side, draw(c, t, smooth t) }]. `whole` = when the panel stands. */
export function film(W, H, words, scenes) {
  K = W / 1080;
  const canvas = layer(W, H), c = canvas.getContext('2d'), A = layer(W, H), B = layer(W, H);
  scenes.forEach((s, i) => { s.dur ??= s.how === 'slam' ? 0.3 : 0.5; s.from = s.whole - s.dur; s.seed = i + 1; });
  scenes.slice(1).forEach((s, i) => { if (s.from < scenes[i].whole) throw new Error(`${s.name} starts at ${s.from.toFixed(2)}, before ${scenes[i].name} stands at ${scenes[i].whole.toFixed(2)}`); });
  c.font = `400 ${SIZE}px Bangers`;
  const rows = phrases(words, c);
  const paint = (cv, s, t) => {
    const g = cv.getContext('2d');
    g.setTransform(K, 0, 0, K, 0, 0);
    g.save();
    s.draw(g, Math.floor(t * POSES + 1e-6) / POSES, t);
    g.restore();
  };
  function caption(t) {
    const i = rows.findLastIndex((r) => t >= r[0].s - 0.04), r = rows[i];
    if (!r || t > Math.min(rows[i + 1]?.[0].s ?? 1e9, r.at(-1).e + 0.4)) return;
    c.save();
    c.font = `400 ${SIZE}px Bangers`;
    c.textAlign = 'left';
    const laid = row(c, r.map((w) => w.say), 540, 24), k = 0.86 + 0.14 * pop(t, r[0].s - 0.09, 0.16);
    c.translate(540, BASE - 30);
    c.scale(k, k);
    c.translate(-540, -(BASE - 30));
    r.forEach((q, n) => {
      const on = t >= q.s - 0.04 && (n + 1 === r.length || t < r[n + 1].s - 0.04), [, x, w] = laid[n], z = on ? 1 + 0.1 * Math.sin(Math.PI * clamp((t - q.s + 0.04) / 0.2)) : 1;
      c.save();
      c.translate(x + w / 2, BASE - 30);
      c.scale(z, z);
      shout(c, q.say, -w / 2, 30, SIZE, on ? YELLOW : WHITE, 8);
      c.restore();
    });
    c.restore();
  }
  function frame(t) {
    const i = Math.max(0, scenes.findLastIndex((s) => t >= s.from)), s = scenes[i];
    paint(B, s, t);
    c.setTransform(K, 0, 0, K, 0, 0);
    if (i && t < s.whole) {
      paint(A, scenes[i - 1], t);
      GIVE[s.how](c, A, B, clamp((t - s.from) / s.dur), s);
    } else c.drawImage(B, 0, 0, 1080, 1920);
    caption(t);
  }
  return { canvas, frame, scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })) };
}
