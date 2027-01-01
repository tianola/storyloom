// The Buried File in motion: halftone cut-outs moved by hand on sheets of paper, and sheets that tear, turn or drop.
// Everything is drawn in 1080x1920 units. Cut-outs move in 12 poses a second, sheets and camera on every frame.
import { shader, rng, noise, row, layer, path, curve, clamp, mix, smooth, TAU } from '../lib.js';

export const POSES = 12;
export const RED = '#d3231c', INK = '#15130f', PAPER = '#efeade', WHITE = '#fbf8f0', MANILA = '#d9cda6';
export const grey = (v) => `rgb(${v | 0},${v | 0},${v | 0})`;
const TYPE = '"Special Elite"';
let K = 1; // canvas pixels per unit
let pose = 0; // the pose being drawn, so that every cut-out shivers a little

// ---- time
/** at(line, 'word', nth) = the second that word starts, lines counted from 1. */
export const clock = (words) => (line, word, nth = 1) => {
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, ''),
    hits = words[line - 1].filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"`);
  return hits[nth - 1].s;
};
export const ramp = (t, a, b) => smooth(a, b, t);
/** 0 before a, then past 1 and back, like something put down by hand. */
export const pop = (t, a, d = 0.3) => {
  const u = clamp((t - a) / d);
  return u <= 0 ? 0 : 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2;
};
/** The value of a track at t: keys are [arrives, seconds to get there, number or list]. */
export const track = (...keys) => (t) =>
  keys.slice(1).reduce((v, [at, d, to]) => {
    const u = ramp(t, at - d, at);
    return u <= 0 ? v : Array.isArray(v) ? v.map((x, i) => mix(x, to[i], u)) : mix(v, to, u);
  }, keys[0][2]);

// ---- cut-outs
let made = 0;
/** Prints a grey drawing in halftone and cuts it out with a white margin. draw(g) paints greys in a w x h box.
 *  paper and ink colour the print: red paper is for the thing the story is about. */
export function cutout(w, h, draw, { cell = 7, margin = 9, paper = PAPER, ink = INK, res = 1.25, seed = ++made } = {}) {
  const k = K * res, pad = margin + 5, cw = Math.ceil((w + 2 * pad) * k), ch = Math.ceil((h + 2 * pad) * k),
    src = layer(cw, ch), g = src.getContext('2d', { willReadFrequently: true });
  g.scale(k, k);
  g.translate(pad, pad);
  draw(g);
  const im = g.getImageData(0, 0, cw, ch), d = im.data, rgb = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)),
    P = rgb(paper), I = rgb(ink), f = TAU / (cell * k), ca = Math.cos(0.6), sa = Math.sin(0.6), gain = Math.max(1.6, (cell * k) / 2.4);
  for (let y = 0, i = 0; y < ch; y++)
    for (let x = 0; x < cw; x++, i += 4) {
      if (!d[i + 3]) continue;
      const dark = 1.12 * (1 - d[i] / 255) - 0.06, dot = 0.5 + 0.25 * (Math.cos((x * ca + y * sa) * f) + Math.cos((y * ca - x * sa) * f)), a = clamp((dark - dot) * gain + 0.5);
      for (let c = 0; c < 3; c++) d[i + c] = P[c] + (I[c] - P[c]) * a;
    }
  const print = layer(cw, ch);
  print.getContext('2d').putImageData(im, 0, 0);
  const cv = layer(cw, ch), o = cv.getContext('2d'), r = rng(seed), n = 30;
  if (margin) {
    for (let i = 0; i < n; i++) {
      const m = margin * k * (0.72 + 0.4 * r());
      o.drawImage(src, m * Math.cos((i / n) * TAU), m * Math.sin((i / n) * TAU));
    }
    o.globalCompositeOperation = 'source-in';
    o.fillStyle = WHITE;
    o.fillRect(0, 0, cw, ch);
    o.globalCompositeOperation = 'source-over';
  }
  o.drawImage(print, 0, 0);
  return sprite(cv, k);
}
/** Any canvas as something that can be put down: it gets its own soft shadow, drawn once. */
function sprite(cv, k) {
  const q = 0.25, m = 14, shade = layer(cv.width * q + 2 * m, cv.height * q + 2 * m), s = shade.getContext('2d');
  s.filter = `blur(${2.4 * k}px)`;
  s.drawImage(cv, m, m, cv.width * q, cv.height * q);
  s.filter = 'none';
  s.globalCompositeOperation = 'source-in';
  s.fillStyle = 'rgba(12,14,6,.6)';
  s.fillRect(0, 0, shade.width, shade.height);
  return { cv, shade, k, w: cv.width / k, h: cv.height / k, m: m / q / k, id: ++made };
}
/** A flat piece drawn in colour: draw(g) in a w x h box. */
export function piece(w, h, draw, { res = 1.25 } = {}) {
  const k = K * res, cv = layer(w * k, h * k), g = cv.getContext('2d');
  g.scale(k, k);
  draw(g);
  return sprite(cv, k);
}
/** Puts a piece down with its pin (from the middle of the piece) at x, y. kx narrows it, as when a flap turns. */
export function put(c, s, x, y, { a = 0, k = 1, kx = 1, pin = [0, 0], lift = 1, still = false } = {}) {
  const j = still ? 0 : noise(pose * 1.37, s.id * 3.1), J = still ? 0 : noise(pose * 1.71, s.id * 5.3);
  c.save();
  c.translate(x + J * 0.8, y + j * 0.8);
  const lay = (cv, w, h) => { c.rotate(a + j * 0.005); c.scale(k * kx, k); c.drawImage(cv, -w / 2 - pin[0], -h / 2 - pin[1], w, h); };
  if (lift) {
    // the light stays top left on screen, however the piece is turned or mirrored
    const m = c.getTransform(), det = m.a * m.d - m.b * m.c, z = Math.sqrt(Math.abs(det)), X = 9 * lift * z, Y = 13 * lift * z;
    c.save();
    c.translate((m.d * X - m.c * Y) / det, (m.a * Y - m.b * X) / det);
    lay(s.shade, s.w + 2 * s.m, s.h + 2 * s.m);
    c.restore();
  }
  lay(s.cv, s.w, s.h);
  c.restore();
}

// ---- drawing greys for cut-outs
export const grad = (g, x0, y0, x1, y1, ...v) => {
  const q = g.createLinearGradient(x0, y0, x1, y1);
  v.forEach((s, i) => q.addColorStop(i / (v.length - 1), grey(s)));
  return q;
};
export const glow = (g, x, y, r, ...v) => {
  const q = g.createRadialGradient(x - r * 0.3, y - r * 0.35, r * 0.05, x, y, r);
  v.forEach((s, i) => q.addColorStop(i / (v.length - 1), grey(s)));
  return q;
};
export const shape = (g, pts, fill, n = 10) => { path(g, curve(pts, n, true), true); g.fillStyle = fill; g.fill(); };
export const poly = (g, pts, fill) => { path(g, pts, true); g.fillStyle = fill; g.fill(); };
export const oval = (g, x, y, rx, ry, fill, a = 0) => { g.beginPath(); g.ellipse(x, y, rx, ry, a, 0, TAU); g.fillStyle = fill; g.fill(); };
export const bar = (g, x, y, w, h, fill, r = 6) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill; g.fill(); };
export const line = (g, pts, w, v) => { path(g, pts); g.strokeStyle = typeof v === 'string' ? v : grey(v); g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.stroke(); };
/** Fills a shape with short hairs. tone(x, y) is the grey there, dir(x, y) the way the hair lies. */
export function fur(g, pts, [x0, y0, x1, y1], tone, dir, { n = 9000, len = 20, w = 3, seed = 7 } = {}) {
  const r = rng(seed);
  g.save();
  path(g, pts, true);
  g.fillStyle = grey(tone((x0 + x1) / 2, (y0 + y1) / 2));
  g.fill();
  g.clip();
  g.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const x = mix(x0, x1, r()), y = mix(y0, y1, r()), a = dir(x, y) + (r() - 0.5) * 0.7, l = len * (0.5 + r());
    g.strokeStyle = grey(clamp(tone(x, y) + (r() - 0.5) * 62, 0, 255));
    g.lineWidth = w * (0.6 + 0.8 * r());
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + l * Math.cos(a), y + l * Math.sin(a));
    g.stroke();
  }
  g.restore();
}

// ---- paper and pencil
function edge(x, y, w, h, rough, seed = 0) {
  const p = [], s = 12, j = (i, q) => rough * (noise(i / 17 + q * 9, seed + q) + 0.5 * noise(i / 5 + q * 3, seed + q + 20));
  for (let i = 0; i <= w; i += s) p.push([x + i, y + j(i, 1)]);
  for (let i = 0; i <= h; i += s) p.push([x + w + j(i, 2), y + i]);
  for (let i = w; i >= 0; i -= s) p.push([x + i, y + h + j(i, 3)]);
  for (let i = h; i >= 0; i -= s) p.push([x + j(i, 4), y + i]);
  return p;
}
/** A torn piece of paper as something to put down; draw(g) writes on it, 0, 0 in its middle. */
export const scrap = (w, h, fill = WHITE, draw = () => {}, rough = 6) =>
  piece(w + 30, h + 30, (g) => { path(g, edge(15, 15, w, h, rough, w), true); g.fillStyle = fill; g.fill(); g.translate(w / 2 + 15, h / 2 + 15); g.textAlign = 'center'; draw(g); });
/** Headline letters on a strip cut with scissors. */
export function strip(text, size, paper = PAPER, ink = INK) {
  const m = layer(4, 4).getContext('2d');
  m.font = `400 ${size}px Anton`;
  const w = m.measureText(text).width + 56, h = size * 1.3;
  if (w > 1000) throw new Error(`the strip "${text}" is ${Math.round(w)} wide, 1000 fit`);
  return piece(w, h, (g) => {
    path(g, [[0, 6], [w - 7, 0], [w, h - 6], [9, h]], true);
    g.fillStyle = paper;
    g.fill();
    g.font = m.font;
    g.fillStyle = ink;
    g.fillText(text, 28, h / 2 + size * 0.41);
  });
}
/** Typed words on a small slip: the source of what is being said. */
export function tag(text, sub, paper = WHITE) {
  const m = layer(4, 4).getContext('2d'), wide = (s, px) => { m.font = `400 ${px}px ${TYPE}`; return m.measureText(s).width; },
    w = Math.max(wide(text, 42), sub ? wide(sub, 31) : 0) + 52;
  return scrap(w, sub ? 112 : 70, paper, (g) => {
    g.fillStyle = INK;
    g.font = `400 42px ${TYPE}`;
    g.fillText(text, 0, sub ? -6 : 15);
    if (sub) { g.fillStyle = '#6a6250'; g.font = `400 31px ${TYPE}`; g.fillText(sub, 0, 38); }
  }, 4);
}
/** A rubber stamp, worn. */
export function stamp(text, size) {
  const m = layer(4, 4).getContext('2d');
  m.font = `400 ${size}px Anton`;
  const w = m.measureText(text).width + 90, h = size * 1.5;
  const s = piece(w, h, (g) => {
    g.strokeStyle = g.fillStyle = RED;
    g.lineWidth = size * 0.07;
    g.beginPath(); g.roundRect(10, 10, w - 20, h - 20, 16); g.stroke();
    g.font = m.font;
    g.fillText(text, 45, h / 2 + size * 0.41);
    g.globalCompositeOperation = 'destination-out';
    const r = rng(9);
    for (let i = 0; i < w * 1.6; i++) { const x = r() * w, y = r() * h; if (noise(x / 40, y / 40) < -0.05) oval(g, x, y, 1 + 3 * r(), 1 + 2 * r(), '#000'); }
  });
  return s;
}
/** Red wax pencil along pts, u of it drawn. The line is drawn again every few poses. */
export function pencil(c, pts, w = 12, u = 1, color = RED) {
  const n = Math.round((pts.length - 1) * clamp(u)), r = rng(12 + (Math.floor(pose / 3) % 4));
  if (n < 1) return;
  c.save();
  c.lineCap = 'round';
  c.strokeStyle = color;
  for (let k = 0; k < 3; k++)
    for (let i = 1; i <= n; i++) {
      c.globalAlpha = 0.5 + 0.35 * r();
      c.lineWidth = w * (0.55 + 0.5 * r());
      const o = () => (r() - 0.5) * w * 0.5;
      c.beginPath();
      c.moveTo(pts[i - 1][0] + o(), pts[i - 1][1] + o());
      c.lineTo(pts[i][0] + o(), pts[i][1] + o());
      c.stroke();
    }
  c.restore();
}
/** A circle drawn by hand, a little more than once round. */
export const ring = (x, y, rx, ry, from = -2.3) =>
  Array.from({ length: 66 }, (_, i) => { const a = from + (i / 65) * TAU * 1.13, k = 1 + 0.07 * Math.sin(a * 1.7 + 1) - 0.05 * (i / 65); return [x + rx * k * Math.cos(a), y + ry * k * Math.sin(a)]; });
export const question = (x, y, k) => curve([[-90, -120], [-60, -215], [40, -235], [105, -160], [70, -70], [5, -10], [0, 70]], 12).map(([a, b]) => [x + a * k, y + b * k]);

// ---- sheets
const SHEETS = {
  folder: [0x5f6a3c, 0x7a8450], kraft: [0xa98a5c, 0xc4a677], cream: [0xe3d9ba, 0xf1ead2], red: [0xb51a14, 0xcf2a22], dusk: [0x34392a, 0x4b5239], news: [0xb9b4a4, 0xd2cdbd],
};
const papers = new Map();
/** Lays a sheet of paper that reaches past the frame, so the camera can move. */
export function sheet(c, name) {
  if (!papers.has(name)) {
    const [a, b] = SHEETS[name], w = Math.round(1080 * K);
    papers.set(name, shader(w, Math.round((w * 16) / 9), `
      float n=fbm(p*.006), f=fbm(p*vec2(.25,.018)+3.), g=fbm(p*vec2(.02,.3));
      col=mix(hex(${a}),hex(${b}),n*1.2)*(.92+.10*f+.07*g);
      col*=1.-.16*smoothstep(.60,.76,fbm(p*.007+${40 + papers.size * 17}.));
      float fold=p.y-1590.-6.*sin(p.x*.004); col*=1.-.20*exp(-abs(fold)/5.); col+=.05*exp(-abs(fold-8.)/4.);
      col+=(h21(p)-.5)*.04;`)());
  }
  c.drawImage(papers.get(name), -270, -480, 1620, 2880);
}
/** Moves the view: [x, y] comes to the middle of the picture, enlarged by z and turned by a. */
export function look(c, [x, y, z = 1, a = 0]) {
  c.translate(540, 960);
  c.rotate(a);
  c.scale(z, z);
  c.translate(-x, -y);
}

// ---- one sheet gives way to the next
const under = (c, pts, blur = 46) => { c.save(); c.shadowColor = 'rgba(8,9,4,.75)'; c.shadowBlur = blur * K; c.shadowOffsetX = 14 * K; c.shadowOffsetY = 18 * K; path(c, pts, true); c.fillStyle = WHITE; c.fill(); c.restore(); };
const through = (c, pts, cv) => { c.save(); path(c, pts, true); c.clip(); c.drawImage(cv, 0, 0, 1080, 1920); c.restore(); };
const GIVE = {
  /** The old sheet is torn down the middle and the halves are pulled away. */
  tear(c, old, next, u, seed) {
    c.drawImage(next, 0, 0, 1080, 1920);
    const cut = [], lean = 90 * noise(seed, 3);
    for (let y = -40; y <= 1960; y += 14) cut.push([540 + lean * (1 - y / 960) + 60 * noise(y / 210, seed) + 13 * noise(y / 23, seed), y]);
    const open = 0.62 * u * u + 0.05 * u, gone = 1500 * Math.max(0, u - 0.35) ** 1.6;
    for (const s of [-1, 1]) {
      const far = s < 0 ? -500 : 1580, half = [...cut, [far, 1960], [far, -40]],
        fibre = [...cut.map(([x, y], i) => [x - s * (11 + 7 * noise(i / 2.3, seed + s)), y]), [far, 1960], [far, -40]];
      c.save();
      c.translate(540 + s * gone, 1960 + gone * 0.3);
      c.rotate(s * open);
      c.translate(-540, -1960);
      under(c, fibre);
      through(c, half, old);
      c.restore();
    }
  },
  /** The old sheet is turned over from its lower right corner. */
  turn(c, old, next, u) {
    c.drawImage(next, 0, 0, 1080, 1920);
    const a = mix(0.62, 0.2, u), n = [Math.cos(a), Math.sin(a)], far = 1080 * n[0] + 1920 * n[1], d = mix(far, -760, u),
      page = [[0, 0], [1080, 0], [1080, 1920], [0, 1920]], side = ([x, y]) => x * n[0] + y * n[1] - d;
    const part = (s) => page.flatMap((p, i) => { const q = page[(i + 1) % 4], A = side(p) * s, B = side(q) * s, out = A >= 0 ? [p] : []; if (A * B < 0) out.push([mix(p[0], q[0], A / (A - B)), mix(p[1], q[1], A / (A - B))]); return out; });
    const stays = part(-1), flap = part(1).map((p) => { const k = 2 * side(p); return [p[0] - k * n[0], p[1] - k * n[1]]; });
    if (stays.length > 2) { under(c, stays, 30); through(c, stays, old); }
    if (flap.length < 3) return;
    under(c, flap);
    const g = c.createLinearGradient(d * n[0], d * n[1], (d - 420) * n[0], (d - 420) * n[1]);
    ['#a89c78', '#efe6c8', '#dccfa6', '#cdbf95'].forEach((s, i) => g.addColorStop([0, 0.16, 0.5, 1][i], s));
    path(c, flap, true); c.fillStyle = g; c.fill();
  },
  /** The next sheet is dropped on top of the old one. */
  drop(c, old, next, u, seed) {
    c.drawImage(old, 0, 0, 1080, 1920);
    const s = seed % 2 ? 1 : -1, v = 1 - (1 - u) ** 3;
    c.save();
    c.translate(540 + s * 330 * (1 - v), 960 + 2150 * (1 - v));
    c.rotate(s * 0.34 * (1 - v));
    c.translate(-540, -960);
    if (u < 1) under(c, edge(-22, -22, 1124, 1964, 7, seed));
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
      if (now.length && (now.length === 4 || c.measureText([...now.map((x) => x.say), say].join(' ')).width > 800)) out.push(now), (now = []);
      now.push({ ...w, say });
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}
const BASE = 1460;

/** scenes: [{ name, whole, dur, how: 'tear' | 'turn' | 'drop', make: () => draw(c, t, smooth t) }]. `whole` = when the sheet lies there. */
export function film(W, H, words, scenes) {
  K = W / 1080;
  const canvas = layer(W, H), c = canvas.getContext('2d'), A = layer(W, H), B = layer(W, H);
  scenes.forEach((s, i) => { s.dur ??= 0.6; s.from = s.whole - s.dur; s.seed = i + 1; });
  c.font = `400 66px ${TYPE}`;
  const rows = phrases(words, c);
  const paint = (cv, s, t) => {
    const g = cv.getContext('2d');
    s.draw ??= s.make();
    g.setTransform(K, 0, 0, K, 0, 0);
    g.save();
    s.draw(g, Math.floor(t * POSES + 1e-6) / POSES, t);
    g.restore();
  };
  function caption(t) {
    const i = rows.findLastIndex((r) => t >= r[0].s - 0.04), r = rows[i];
    if (!r || t > Math.min(rows[i + 1]?.[0].s ?? 1e9, r.at(-1).e + 0.45)) return;
    c.save();
    c.font = `400 66px ${TYPE}`;
    c.textAlign = 'left';
    const laid = row(c, r.map((w) => w.say), 540, 22), x = laid[0][1] - 38, w = laid.at(-1)[1] + laid.at(-1)[2] + 38 - x, u = pop(t, r[0].s - 0.09, 0.16);
    c.translate(540, BASE - 24);
    c.rotate(0.012 * noise(i * 3.7, 4) * 2);
    c.scale(0.92 + 0.08 * u, 0.92 + 0.08 * u);
    c.translate(-540, -(BASE - 24));
    c.save();
    c.shadowColor = 'rgba(12,14,6,.6)'; c.shadowBlur = 14 * K; c.shadowOffsetX = 5 * K; c.shadowOffsetY = 9 * K;
    path(c, edge(x, BASE - 76, w, 102, 6, i), true);
    c.fillStyle = WHITE;
    c.fill();
    c.restore();
    r.forEach((q, n) => {
      const on = t >= q.s - 0.04 && (n + 1 === r.length || t < r[n + 1].s - 0.04), [, X, l] = laid[n];
      c.fillStyle = on ? RED : t >= q.s - 0.04 ? INK : '#8d8674';
      c.fillText(q.say, X, BASE);
      if (on) pencil(c, [[X - 4, BASE + 13], [X + l / 2, BASE + 17], [X + l + 6, BASE + 10]], 8);
    });
    c.restore();
  }
  function frame(t) {
    pose = Math.floor(t * POSES + 1e-6);
    const i = Math.max(0, scenes.findLastIndex((s) => t >= s.from)), s = scenes[i];
    paint(B, s, t);
    c.setTransform(K, 0, 0, K, 0, 0);
    if (i && t < s.whole) {
      paint(A, scenes[i - 1], t);
      GIVE[s.how](c, A, B, clamp((t - s.from) / s.dur), s.seed);
    } else c.drawImage(B, 0, 0, 1080, 1920);
    caption(t);
  }
  return { canvas, frame, scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })) };
}
