// Creature Mechanics in motion: a black-green board where every light is a scratched line, and the whole picture turns
// over feather by feather into the next one. Everything is drawn in 1080x1920 units. Amber is only for the part that works.
import { shader, noise, row, layer, path, curve, clamp, mix, smooth, TAU } from '../lib.js';

export const BOARD = '#0b1f1a', DEEP = '#050d0a', CUT = '#e9f2dc', DIM = '#8fb39c', FAINT = '#4c7564', AMBER = '#ffa51f';
let K = 1; // canvas pixels per unit

// ---- time
/** at(line, 'word', nth) = the second that word starts, lines counted from 1. */
export const clock = (words) => (line, word, nth = 1) => {
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, ''), hits = words[line - 1].filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"`);
  return hits[nth - 1].s;
};
export const ramp = (t, a, b) => smooth(a, b, t);
/** 0 before a, then past 1 and back. */
export const pop = (t, a, d = 0.3) => { const u = clamp((t - a) / d); return u <= 0 ? 0 : 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2; };
/** The value of a track at t: keys are [arrives, seconds to get there, number or list]. */
export const track = (...keys) => (t) => keys.slice(1).reduce((v, [at, d, to]) => {
  const u = ramp(t, at - d, at);
  return u <= 0 ? v : Array.isArray(v) ? v.map((x, i) => mix(x, to[i], u)) : mix(v, to, u);
}, keys[0][2]);

// ---- scratches
/** One scratch: thin, thick, thin. */
export function cut(c, pts, w, ink = CUT) {
  const n = pts.length - 1, up = [], down = [];
  for (let i = 0; i <= n; i++) {
    const [x, y] = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1,
      h = Math.max(0.35, (w / 2) * Math.sin(Math.PI * clamp((i + 0.15) / (n + 0.3))) ** 0.7), X = (-(b[1] - a[1]) / d) * h, Y = ((b[0] - a[0]) / d) * h;
    up.push([x + X, y + Y]); down.push([x - X, y - Y]);
  }
  path(c, [...up, ...down.reverse()], true);
  c.fillStyle = ink; c.fill();
}
export const sweep = (c, pts, w, ink = CUT, n = 8) => cut(c, curve(pts, n), w, ink);
/** Light on a round thing, from the upper left: 0 to 1 at x, y. */
export const round = (cx, cy, rx, ry, low = 0.1, gain = 1) => (x, y) => {
  const a = (x - cx) / rx, b = (y - cy) / ry, z = Math.sqrt(Math.max(0, 1 - a * a - b * b));
  return low + gain * clamp(-0.5 * a - 0.58 * b + 0.64 * z);
};
/** Fills a shape with parallel scratches whose width is the light there. a = their direction, bow = how much they bend. */
export function engrave(c, pts, tone, { a = 0.5, gap = 9, bow = 0, ink = CUT, edge = 2.6, ground = BOARD, rough = 0.12 } = {}) {
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys),
    cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, R = Math.hypot(x1 - x0, y1 - y0) / 2 + gap, C = Math.cos(a), S = Math.sin(a);
  c.save();
  path(c, pts, true); c.fillStyle = ground; c.fill(); c.clip();
  c.fillStyle = ink; c.beginPath();
  for (let v = -R - Math.abs(bow) * R; v < R + Math.abs(bow) * R; v += gap) {
    let up = [], down = [];
    const flush = () => { if (up.length > 1) { [...up, ...down.reverse()].forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); } up = []; down = []; };
    for (let u = -R; u <= R; u += 7) {
      const q = v + bow * R * (u / R) ** 2, x = cx + u * C - q * S, y = cy + u * S + q * C, h = (gap * 0.47) * clamp(tone(x, y) * (1 + rough * noise(u / 19, v * 1.7)) - 0.05);
      if (h < 0.3) { flush(); continue; }
      up.push([x - h * S, y + h * C]); down.push([x + h * S, y - h * C]);
    }
    flush();
  }
  c.fill();
  c.restore();
  if (edge) { path(c, pts, true); c.strokeStyle = ink; c.lineWidth = edge; c.lineJoin = 'round'; c.stroke(); }
}
export const oval = (x, y, rx, ry = rx, a = 0, n = 48) => Array.from({ length: n }, (_, i) => { const q = (i / n) * TAU, X = rx * Math.cos(q), Y = ry * Math.sin(q); return [x + X * Math.cos(a) - Y * Math.sin(a), y + X * Math.sin(a) + Y * Math.cos(a)]; });
export const disc = (c, x, y, r, ink, ry = r, a = 0) => { c.beginPath(); c.ellipse(x, y, r, ry, a, 0, TAU); c.fillStyle = ink; c.fill(); };

/** A drawing kept as a picture. draw(g) works with 0, 0 at (ox, oy) of a w x h box. */
export function sprite(w, h, ox, oy, draw, res = 1.3) {
  const k = K * res, cv = layer(w * k, h * k), g = cv.getContext('2d');
  g.scale(k, k); g.translate(ox, oy); draw(g);
  return { cv, w, h, ox, oy };
}
export const put = (c, s, x = 0, y = 0, { a = 0, k = 1, kx = k, ky = k } = {}) => { c.save(); c.translate(x, y); c.rotate(a); c.scale(kx, ky); c.drawImage(s.cv, -s.ox, -s.oy, s.w, s.h); c.restore(); };
export const once = (f) => { let v; return () => (v ??= f()); };
/** Runs draw with 0, 0 at x, y, turned by a and k times as large. */
export const pin = (c, x, y, k, a, draw) => { c.save(); c.translate(x, y); c.rotate(a); Array.isArray(k) ? c.scale(...k) : c.scale(k, k); draw(c); c.restore(); };

// ---- the board and its air
let board;
export function ground(c, t, { ink = FAINT, flow = 26, air = 1, dark = 0 } = {}) {
  c.drawImage(board, -270, -480, 1620, 2880);
  if (dark) { c.fillStyle = `rgba(3,8,6,${dark})`; c.fillRect(-300, -500, 1700, 2920); }
  for (let i = 0; i < 46 * air; i++) {
    const l = 24 + 20 * noise(i, 2), x = 20 + ((i * 197) % 1050), y = ((((i * 311 + t * flow * (1 + 0.5 * noise(i, 9))) % 2000) + 2000) % 2000) - 40;
    cut(c, Array.from({ length: 9 }, (_, k) => [x + 8 * Math.sin(k * 0.9 + i + t * 1.6), y + k * l * 0.3]), 2.4, ink);
  }
}
/** Moves the view: [x, y] comes to the middle of the picture, enlarged by z and turned by a. */
export function look(c, [x, y, z = 1, a = 0]) { c.translate(540, 960); c.rotate(a); c.scale(z, z); c.translate(-x, -y); }

// ---- marks for the part that works
/** Noise coming off something: jagged arcs that run outwards from x, y between the angles a0 and a1. */
export function rattle(c, x, y, r, a0, a1, t, { n = 3, gap = 46, w = 9, ink = AMBER, amount = 1, speed = 3.2 } = {}) {
  for (let i = 0; i < n; i++) {
    const u = (i / n + t * speed / n) % 1, q = r + u * n * gap, m = Math.max(6, Math.round((q * Math.abs(a1 - a0)) / 26)), fade = Math.sin(Math.PI * u) * amount;
    if (fade < 0.08) continue;
    for (let k = 0; k < m; k++) { const p = (j) => { const a = mix(a0, a1, j / m), z = q + (j % 2 ? 15 : -15); return [x + z * Math.cos(a), y + z * Math.sin(a)]; }, [A, B] = [p(k), p(k + 1)]; cut(c, [A, [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], B], w * fade, ink); }
  }
}
/** A quiet sound: smooth rings of small scratches round x, y. */
export function rings(c, x, y, r0, r1, t, { n = 3, a0 = 0, a1 = TAU, w = 6, ink = AMBER, speed = 1.1, flat = 1 } = {}) {
  for (let i = 0; i < n; i++) {
    const u = (i / n + t * speed / n) % 1, r = mix(r0, r1, u), m = Math.round((r * Math.abs(a1 - a0)) / 34), f = Math.sin(Math.PI * u) ** 0.6;
    for (let k = 0; k < m; k++) { const s = (j) => { const a = a0 + ((a1 - a0) * (k + j)) / m; return [x + r * Math.cos(a), y + flat * r * Math.sin(a)]; }; cut(c, [s(0.08), s(0.36), s(0.64), s(0.92)], w * f, ink); }
  }
}
/** Vollkorn with the board left dark around it. */
export function letter(c, s, x, y, size, ink = CUT, { align = 'center', halo = 0.24, a = 0, k = 1 } = {}) {
  if (k <= 0.01) return;
  c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k);
  c.font = `900 ${size}px Vollkorn`; c.textAlign = align; c.lineJoin = 'round'; c.lineWidth = size * halo; c.strokeStyle = BOARD;
  c.strokeText(s, 0, 0); c.fillStyle = ink; c.fillText(s, 0, 0);
  c.restore();
}
export const dots = (c, pts, w = 5, ink = AMBER) => { c.save(); c.setLineDash([2, w * 3]); c.lineCap = 'round'; c.lineWidth = w; c.strokeStyle = ink; path(c, pts); c.stroke(); c.restore(); };

// ---- one picture turns over into the next
/** A tile: the tip of a feather, or a fish scale, hanging from its top. */
const TILES = {
  feather: { w: 132, h: 250, dx: 108, dy: 104, shape: (w, h) => curve([[0, -h / 2], [w * 0.42, -h * 0.3], [w * 0.5, h * 0.12], [w * 0.3, h * 0.4], [0, h / 2], [-w * 0.3, h * 0.4], [-w * 0.5, h * 0.12], [-w * 0.42, -h * 0.3]], 5, true) },
  scale: { w: 150, h: 170, dx: 122, dy: 84, shape: (w, h) => curve([[0, -h / 2], [w * 0.44, -h * 0.36], [w * 0.5, h * 0.05], [w * 0.3, h * 0.38], [0, h / 2], [-w * 0.3, h * 0.38], [-w * 0.5, h * 0.05], [-w * 0.44, -h * 0.36]], 5, true) },
};
const backs = {};
/** The barbs seen while a tile is edge on. */
function back(kind) {
  const T = TILES[kind], pts = T.shape(T.w, T.h);
  return (backs[kind] ??= sprite(T.w + 8, T.h + 8, T.w / 2 + 4, T.h / 2 + 4, (g) => {
    path(g, pts, true); g.fillStyle = BOARD; g.fill(); g.save(); g.clip();
    if (kind === 'feather') for (const s of [-1, 1]) for (let y = -T.h / 2; y < T.h / 2; y += 8) cut(g, [[0, y], [s * T.w * 0.25, y + 15], [s * T.w * 0.5, y + 40]], 5.4);
    else for (let r = 16; r < T.h; r += 15) cut(g, oval(0, -T.h / 2, r, r, 0, 60).slice(0, 31), 6);
    g.restore();
    if (kind === 'feather') cut(g, [[0, -T.h / 2], [0, 0], [0, T.h / 2]], 6);
    path(g, pts, true); g.strokeStyle = CUT; g.lineWidth = 3; g.stroke();
  }, 1));
}
function turn(c, old, next, u, { kind = 'feather', from = [540, 900] }) {
  const T = TILES[kind], pts = T.shape(T.w, T.h), B = back(kind);
  c.drawImage(old, 0, 0, 1080, 1920);
  const tiles = [];
  for (let j = -1; j * T.dy < 1920 + T.h; j++) for (let i = -1; i * T.dx < 1080 + T.w; i++) tiles.push([i * T.dx + (j % 2 ? T.dx / 2 : 0), j * T.dy]);
  const far = Math.max(...tiles.map(([x, y]) => Math.hypot(x - from[0], y - from[1]))), share = 0.46;
  for (const [x, y] of tiles.reverse()) {
    const v = clamp((u - (Math.hypot(x - from[0], y - from[1]) / far) * (1 - share)) / share);
    if (v <= 0) continue;
    const a = v * Math.PI, q = Math.cos(a), side = q > 0 ? old : next, n = Math.max(0.03, Math.abs(q));
    c.save(); c.translate(x, y);
    if (v < 1) { path(c, pts, true); c.fillStyle = BOARD; c.fill(); }
    c.scale(v < 1 ? n : 1, 1);
    c.save(); path(c, pts, true); c.clip(); c.drawImage(side, -x, -y, 1080, 1920); c.restore();
    if (v < 1) { c.globalAlpha = Math.sin(a) ** 0.8; c.drawImage(B.cv, -B.ox, -B.oy, B.w, B.h); }
    c.restore();
  }
}

// ---- captions
const BASE = 1460, SIZE = 76;
function phrases(words, c) {
  const out = [];
  for (const said of words) {
    let now = [];
    for (const w of said) {
      const say = w.w.replace(/[.,]$/, '').replace(/'/g, '’');
      if (now.length && (now.length === 4 || c.measureText([...now.map((x) => x.say), say].join(' ')).width > 850)) out.push(now), (now = []);
      now.push({ ...w, say });
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}

/** scenes: [{ name, whole, dur, kind: 'feather' | 'scale', from: [x, y], make: () => draw(c, t) }]. `whole` = when the picture is there. */
export function film(W, H, words, scenes) {
  K = W / 1080;
  const canvas = layer(W, H), c = canvas.getContext('2d'), A = layer(W, H), B = layer(W, H);
  const b = shader(Math.round(W * 1.5), Math.round(H * 1.5), 'vec2 q=p*1.5-vec2(270.,480.); col=mix(hex(0x0b1f1a),hex(0x14332a),smoothstep(980.,150.,length((q-vec2(540.,900.))*vec2(1.,.8)))); col*=.9+.2*fbm(q*vec2(.004,.05)); col+=(h21(q)-.5)*.02;')();
  board = layer(b.width, b.height); board.getContext('2d').drawImage(b, 0, 0);
  scenes.forEach((s) => { s.dur ??= 0.6; s.from ??= [540, 900]; s.start = s.whole - s.dur; });
  c.font = `900 ${SIZE}px Vollkorn`;
  const rows = phrases(words, c);
  const paint = (cv, s, t) => { const g = cv.getContext('2d'); s.draw ??= s.make(); g.setTransform(K, 0, 0, K, 0, 0); g.save(); s.draw(g, t); g.restore(); };
  function caption(t) {
    const i = rows.findLastIndex((r) => t >= r[0].s - 0.04), r = rows[i];
    if (!r || t > Math.min(rows[i + 1]?.[0].s ?? 1e9, r.at(-1).e + 0.45)) return;
    const u = 0.93 + 0.07 * pop(t, r[0].s - 0.09, 0.16);
    c.save(); c.translate(540, BASE); c.scale(u, u); c.translate(-540, -BASE);
    c.font = `900 ${SIZE}px Vollkorn`; c.textAlign = 'left'; c.lineJoin = 'round';
    const laid = row(c, r.map((w) => w.say), 540, 20);
    c.lineWidth = 34; c.strokeStyle = BOARD;
    for (const [s, x] of laid) c.strokeText(s, x, BASE);
    r.forEach((q, n) => {
      const on = t >= q.s - 0.04 && (n + 1 === r.length || t < r[n + 1].s - 0.04), [, x, l] = laid[n];
      c.fillStyle = on ? AMBER : t >= q.s - 0.04 ? CUT : DIM;
      c.fillText(q.say, x, BASE);
      if (on) for (let d = 0; d < l; d += 11) cut(c, [[x + d, BASE + 17], [x + d + 2, BASE + 27], [x + d + 7, BASE + 36]], 6, AMBER);
    });
    c.restore();
  }
  function frame(t) {
    const i = Math.max(0, scenes.findLastIndex((s) => t >= s.start)), s = scenes[i];
    paint(B, s, t);
    c.setTransform(K, 0, 0, K, 0, 0);
    if (i && t < s.whole) { paint(A, scenes[i - 1], t); turn(c, A, B, clamp((t - s.start) / s.dur), s); } else c.drawImage(B, 0, 0, 1080, 1920);
    caption(t);
  }
  return { canvas, frame, scenes: scenes.map(({ name, start, dur }) => ({ name, from: start, dur })) };
}
