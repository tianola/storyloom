// Why We Do It in motion: one brush line across a big yellow wall. The wall is a grid of drawings, the line runs
// through all of them in order, and the camera follows its tip. Nothing is ever erased, so the wall can be shown whole.
import { clamp, mix, smooth, noise, curve, row, say } from '../lib.js';

export const INK = '#17130c', PAPER = '#ffcf1f', RED = '#ea3323', PINK = '#ff9a85', WHITE = '#fff8e6';
export const CELL = [1180, 1500];       // one drawing to the next, in 1080x1920 units
const FONT = '"Caveat Brush"';
let shake = 0;      // the line is redrawn 8 times a second, so a held drawing still breathes

/** A brush stroke through [x, y, width] points, drawn up to the fraction `to` of its length. Returns its tip. */
export function brush(c, pts, { ink = INK, to = 1, close = false, n = 14, dry = true } = {}) {
  if (to <= 0) return null;
  const p = curve(pts.map(([x, y, w = 17]) => [x, y, w]), n, close);
  if (close) p.push(p[0]);
  const far = [0];
  for (let i = 1; i < p.length; i++) far.push(far[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
  const end = far.at(-1) * Math.min(1, to), q = [];
  for (let i = 0; i < p.length; i++) {
    let [x, y, w] = p[i];
    if (far[i] > end) {
      const u = (end - far[i - 1]) / (far[i] - far[i - 1] || 1);
      [x, y, w] = p[i].map((v, k) => mix(p[i - 1][k], v, u));
    }
    q.push([x + 2.6 * noise(x / 70, y / 70, shake), y + 2.6 * noise(x / 70 + 40, y / 70, shake), Math.max(2, w * (1 + 0.2 * noise(x / 24, y / 24))), Math.min(far[i], end)]);
    if (far[i] > end) break;
  }
  c.strokeStyle = ink;
  c.lineCap = 'round';
  for (let i = 1; i < q.length; i++) {
    c.lineWidth = q[i][2];
    c.beginPath(); c.moveTo(q[i - 1][0], q[i - 1][1]); c.lineTo(q[i][0], q[i][1]); c.stroke();
  }
  if (dry) {
    // hairs that ran out of ink
    c.strokeStyle = PAPER;
    c.lineCap = 'butt';
    for (const side of [-0.24, 0.1, 0.3])
      for (let i = 1; i < q.length; i++) {
        const [x, y, w, d] = q[i], [a, b] = q[i - 1], l = Math.hypot(x - a, y - b);
        if (w < 13 || l < 0.5 || noise(d / 90, side * 60, pts.length) < 0.42) continue;
        const nx = (-(y - b) / l) * w * side, ny = ((x - a) / l) * w * side;
        c.lineWidth = w * 0.085;
        c.beginPath(); c.moveTo(a + nx, b + ny); c.lineTo(x + nx, y + ny); c.stroke();
      }
  }
  return q.at(-1);
}
export function blob(c, pts, ink) {
  c.fillStyle = ink;
  c.beginPath();
  curve(pts.map(([x, y]) => [x, y]), 12, true).forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
  c.closePath();
  c.fill();
}
export function dot(c, x, y, rx, ry = rx, ink = INK) {
  c.fillStyle = ink;
  c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 7); c.fill();
}
export function text(c, s, x, y, size, ink = INK, align = 'center') {
  c.font = `400 ${size}px ${FONT}`;
  c.textAlign = align;
  c.fillStyle = ink;
  c.fillText(s, x, y);
}
/** Digits as brush paths in a 200 x 300 box, so the line itself can write a number. */
const DIGITS = {
  0: [[110, 5], [30, 60], [10, 160], [40, 265], [105, 298], [170, 250], [192, 150], [165, 45], [105, 4]],
  1: [[40, 80], [100, 10], [104, 5], [100, 150], [98, 296]],
  2: [[20, 75], [60, 12], [130, 8], [172, 70], [140, 150], [70, 230], [16, 290], [18, 292], [100, 282], [188, 288]],
  3: [[25, 50], [80, 6], [160, 30], [160, 100], [85, 138], [84, 140], [170, 165], [180, 250], [100, 300], [15, 262]],
  9: [[175, 80], [120, 8], [45, 30], [25, 110], [80, 160], [150, 130], [176, 70], [178, 72], [172, 190], [140, 296]],
};
export const digit = (d, x, y, k, w = 34) => DIGITS[d].map(([a, b]) => [x + a * k, y + b * k, w * (0.75 + 0.25 * k)]);

const lastWord = (s) => /[.?!,]$/.test(s);
function phrases(words, c) {
  const out = [];
  c.font = `400 92px ${FONT}`;
  for (const line of words) {
    let now = [];
    for (const w of line) {
      if (now.length && (now.length === 4 || c.measureText([...now, w].map((v) => v.w).join('  ')).width > 800)) { out.push(now); now = []; }
      now.push(w);
      if (lastWord(w.w)) { out.push(now); now = []; }
    }
    if (now.length) out.push(now);
  }
  return out;
}

/**
 * scenes: { name, from, dur, cell: [column, row], line(t) -> points, under(c, t, p), over(c, t, p), extra: [{ from, dur, line(t) }] }
 *   p is how much of the line is there. A point is in the drawing's own 1080x1920 frame.
 * camera(t) -> [x, y, zoom] on the wall; labels: [[from, to, text]]; title: { rows, shown(t) -> 0..1 }
 */
export function wall({ W, H, words, scenes, camera, labels = [], title }) {
  const canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H;
  const c = canvas.getContext('2d'), shown = phrases(words, c);

  function drawing(s, t) {
    if (t < s.from) return;
    const p = clamp((t - s.from) / s.dur), go = p * p * (3 - 2 * p);
    s.under?.(c, t, p);
    const tip = brush(c, s.line(t), { to: go });
    if (tip && p < 1) wet(tip);
    for (const e of s.extra || []) {
      const u = smooth(e.from, e.from + e.dur, t), at = brush(c, e.line(t), { to: u, ink: e.ink });
      if (at && u < 1) wet(at, e.ink);
    }
    s.over?.(c, t, p);
  }
  function wet([x, y, w], ink = INK) {
    dot(c, x, y, w * 0.85, w * 0.85, ink);
    for (let i = 0; i < 4; i++) dot(c, x + 58 * noise(i * 9, shake, 3), y + 58 * noise(i * 9, shake, 8), 3 + 2 * (i % 3), undefined, ink);
  }
  function caption(t) {
    const i = shown.findIndex((g, k) => t >= g[0].s - 0.04 && (k + 1 === shown.length || t < shown[k + 1][0].s - 0.04)), g = shown[i];
    if (!g || t > g.at(-1).e + 0.45) return;
    c.font = `400 92px ${FONT}`;
    c.textAlign = 'left';
    c.lineJoin = 'round';
    const spots = row(c, g.map((w) => w.w), 540, 40), pop = 1 + 0.06 * (1 - smooth(0, 0.12, t - g[0].s));
    c.save();
    c.translate(540, 1430); c.scale(pop, pop); c.translate(-540, -1430);
    c.strokeStyle = PAPER;
    c.lineWidth = 44;
    for (const [s, x] of spots) c.strokeText(s, x, 1460);
    const now = g.findLastIndex((w) => t >= w.s - 0.04);
    spots.forEach(([s, x, l], k) => {
      if (k !== now) return;
      const u = g[k].s < 0.05 ? 1 : smooth(g[k].s - 0.05, g[k].s + 0.07, t);     // the first frame is whole
      brush(c, [[x + 6, 1433, 62], [x + l / 2, 1428, 80], [x + l - 6, 1434, 60]], { ink: RED, to: u, dry: false });
    });
    spots.forEach(([s, x], k) => { c.fillStyle = k === now ? '#fff' : INK; c.fillText(s, x, 1460); });
    c.restore();
  }
  function heading(t) {
    const u = title.shown(t);
    if (u <= 0) return;
    c.save();
    c.beginPath(); c.rect(0, 0, 1080 * u, 460); c.clip();
    c.fillStyle = INK; c.textAlign = 'center'; c.font = `400 128px ${FONT}`;
    title.rows.forEach((s, i) => say(c, s, 540, 236 + 130 * i));
    const w = c.measureText(title.rows.at(-1)).width, y = 262 + 130 * (title.rows.length - 1);
    brush(c, [[540 - w / 2, y + 8, 6], [500, y + 18, 15], [540 + w / 2, y, 5]], { ink: RED });
    c.restore();
  }
  function label(t) {
    for (const [from, to, s] of labels) {
      const u = smooth(from, from + 0.25, t) * (1 - smooth(to - 0.15, to, t));
      if (u <= 0) continue;
      c.save();
      c.beginPath(); c.rect(0, 0, 1080 * u, 260); c.clip();
      c.font = `400 58px ${FONT}`; c.textAlign = 'center'; c.lineJoin = 'round';
      c.strokeStyle = PAPER; c.lineWidth = 26; c.strokeText(s, 540, 196);
      c.fillStyle = INK; say(c, s, 540, 196);
      c.restore();
    }
  }
  return {
    canvas,
    scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })),
    frame(t) {
      shake = Math.floor(t * 8 + 1e-6) % 5;
      const k = W / 1080, [x, y, z] = camera(t);
      c.setTransform(k, 0, 0, k, 0, 0);
      c.fillStyle = PAPER;
      c.fillRect(0, 0, 1080, 1920);
      for (const s of scenes) {
        const X = 540 + (s.cell[0] * CELL[0] + 540 - x) * z, Y = 960 + (s.cell[1] * CELL[1] + 960 - y) * z;
        if (Math.abs(X - 540) > 540 + 700 * z || Math.abs(Y - 960) > 960 + 1000 * z) continue;
        c.setTransform(k * z, 0, 0, k * z, k * (X - 540 * z), k * (Y - 960 * z));
        drawing(s, t);
      }
      c.setTransform(k, 0, 0, k, 0, 0);
      heading(t); label(t); caption(t);
    },
  };
}
