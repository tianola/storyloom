// The Tech Thread in motion: everything is sewn on grey felt. A scene is drawn with a Pen, and the same drawing can be
// painted or handed over as loose threads, so one picture comes undone and its threads sew the next one.
import { shader, rng, row, layer, curve, clamp, mix, smooth, noise, TAU } from '../lib.js';

export const INK = '#20222b', BLUE = '#2457e6', LIME = '#79c51c', ORANGE = '#ff6a1a', WHITE = '#fdfdfb', GREY = '#8d93a1', PINK = '#f23d7f';
export const DARK = '#414655', ICE = '#a9d4ff', SKIN = '#e9a97c', YELLOW = '#ffc928', RED = '#e0332e', PALE = '#e4e6ea', BROWN = '#7a4a2c';
const SHADOW = [6, 10], LEVELS = 5;

const tones = new Map();
function shade(hex, k) {
  const id = hex + k.toFixed(3);
  if (!tones.has(id)) tones.set(id, `rgb(${[1, 3, 5].map((i) => clamp(Math.round(parseInt(hex.slice(i, i + 2), 16) * k + (k > 1 ? 88 * (k - 1) : 0)), 0, 255)).join(',')})`);
  return tones.get(id);
}

// ---- threads: seven numbers each, [x1, y1, x2, y2, bend x, bend y, level]
const N = 7;
/** Strokes `n` threads of one colour: dark edge, body, and a light line on the side that faces the lamp. */
function strokes(c, th, n, w, ink) {
  const trace = (pass, lv) => {
    let any = false;
    c.beginPath();
    for (let i = 0; i < n; i++) {
      const o = i * N;
      if (lv !== undefined && th[o + 6] !== lv) continue;
      any = true;
      let x = th[o], y = th[o + 1], X = th[o + 2], Y = th[o + 3];
      const bx = th[o + 4], by = th[o + 5];
      if (pass) {
        const l = Math.hypot(X - x, Y - y) || 1, s = (X - x) * 0.8 - (Y - y) * 0.6 > 0 ? 1 : -1, ox = ((Y - y) / l) * s * w * 0.17, oy = (-(X - x) / l) * s * w * 0.17;
        x += ox; X += ox; y += oy; Y += oy;
      }
      c.moveTo(x, y);
      if (bx || by) c.quadraticCurveTo((x + X) / 2 + bx, (y + Y) / 2 + by, X, Y);
      else c.lineTo(X, Y);
    }
    if (any) c.stroke();
  };
  c.lineCap = 'round';
  c.strokeStyle = shade(ink, 0.52); c.lineWidth = w * 1.2; trace(0);
  c.lineWidth = w * 0.84;
  for (let l = 0; l < LEVELS; l++) { c.strokeStyle = shade(ink, 0.88 + 0.055 * l); trace(0, l); }
  c.lineWidth = w * 0.3;
  c.strokeStyle = shade(ink, 1.3); trace(1);
}

// ---- patches: a shape filled with rows of thread, baked three times so a still patch keeps breathing
const store = new Map();
let res = 1;
const SIZE = [1240, 1500];
/** A filled shape around (0,0). draw(g) paints its silhouette. gap = distance between rows, long = longest stitch. */
export function patch(key, draw, ink, { angle = 0, gap = 7, long = 80, soft = true, back = false } = {}) {
  const id = `${key}|${ink}|${angle}|${gap}`;
  if (store.has(id)) return store.get(id);
  const [mw, mh] = SIZE, m = layer(mw, mh), g = m.getContext('2d', { willReadFrequently: true });
  g.translate(mw / 2, mh / 2);
  g.fillStyle = g.strokeStyle = '#000'; g.lineJoin = g.lineCap = 'round';
  draw(g);
  const d = g.getImageData(0, 0, mw, mh).data, on = (x, y) => x >= 0 && y >= 0 && x < mw && y < mh && d[((y | 0) * mw + (x | 0)) * 4 + 3] > 127;
  let x0 = mw, y0 = mh, x1 = 0, y1 = 0;
  for (let y = 0; y < mh; y += 2) for (let x = 0; x < mw; x += 2) if (on(x, y)) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  if (x1 < x0) throw new Error(`the patch "${key}" is empty`);
  x0 -= mw / 2; x1 -= mw / 2; y0 -= mh / 2; y1 -= mh / 2;
  const C = Math.cos(angle), S = Math.sin(angle), far = Math.hypot(Math.max(-x0, x1), Math.max(-y0, y1)) + gap, r = rng(key.length * 97 + key.charCodeAt(0)), th = [];
  const e = gap * 0.35, add = (a, b, v) => { if (b - a > 2 * e) th.push((a + e) * C - v * S, (a + e) * S + v * C, (b - e) * C - v * S, (b - e) * S + v * C, 0, 0, Math.floor(r() * LEVELS)); };
  for (let v = -far, j = 0; v < far; v += gap, j++) {
    let from = null;
    for (let u = -far; u <= far + 2; u += 1.5) {
      const hit = on(u * C - v * S + mw / 2, u * S + v * C + mh / 2);
      if (hit && from === null) from = u;
      if (hit || from === null) continue;
      if (u - from < long * 1.5) add(from, u, v);
      else for (let a = from, b = from + long * (0.35 + 0.25 * (j % 4)); a < u; a = b, b += long) { if (u - b < long * 0.3) b = u; add(a, Math.min(b, u), v); }
      from = null;
    }
  }
  const pad = 26, k = res * 1.12, w = x1 - x0 + 2 * pad, h = y1 - y0 + 2 * pad, T = new Float32Array(th), n = T.length / N;
  const sheet = (seed) => {
    const cv = layer(w * k, h * k), q = cv.getContext('2d'), rr = rng(seed), J = T.slice();
    q.setTransform(k, 0, 0, k, (pad - x0) * k, (pad - y0) * k);
    if (seed > 1) for (let i = 0; i < n; i++) { const o = i * N; for (let z = 0; z < 4; z++) J[o + z] += (rr() - 0.5) * gap * 0.24; J[o + 6] = (J[o + 6] + Math.floor(rr() * 1.5)) % LEVELS; }
    q.drawImage(m, -mw / 2, -mh / 2);
    q.globalCompositeOperation = 'source-in'; q.fillStyle = shade(ink, 0.7); q.fillRect(-mw, -mh, 2 * mw, 2 * mh);
    q.globalCompositeOperation = 'source-over';
    strokes(q, J, n, gap, ink);
    return cv;
  };
  const dim = layer((w * k) / 2, (h * k) / 2), q = dim.getContext('2d');
  q.setTransform(k / 2, 0, 0, k / 2, (pad - x0) * (k / 2), (pad - y0) * (k / 2));
  q.filter = `blur(${5 * k * 0.5}px)`; q.drawImage(m, -mw / 2, -mh / 2);
  const p = { id, th: T, n, gap, ink, at: [x0 - pad, y0 - pad, w, h], sheets: [1, 2, 3].map(sheet), dim, soft, back, phase: store.size, w: x1 - x0, h: y1 - y0 };
  store.set(id, p);
  return p;
}
export const round = (w, h, r, x = 0, y = 0) => (g) => { g.beginPath(); g.roundRect(x - w / 2, y - h / 2, w, h, r); g.fill(); };
export const oval = (rx, ry = rx, x = 0, y = 0) => (g) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, TAU); g.fill(); };
export const poly = (pts, smoothed = false) => (g) => { g.beginPath(); (smoothed ? curve(pts, 12, true) : pts).forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); };
export const ring = (r, w) => (g) => { g.lineWidth = w; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.stroke(); };
/** Sewn words, centred on (0,0) at mid height. */
export function text(s, size, ink = INK) {
  return patch(`text ${s} ${size}`, (g) => {
    g.font = `900 ${size}px Overpass`; g.textAlign = 'center'; g.lineWidth = size * 0.03;
    const w = g.measureText(s).width;
    if (w > 1000) throw new Error(`"${s}" is ${Math.round(w)} wide at ${size}, 1000 fit`);
    g.fillText(s, 0, size * 0.35); g.strokeText(s, 0, size * 0.35);
  }, ink, { angle: 1.2, gap: clamp(size / 27, 3.3, 5.5), long: 70, back: true });
}

// ---- the pen
const mul = (m, n) => [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]];
const turn = (x, y, r, sx, sy) => [Math.cos(r) * sx, Math.sin(r) * sx, -Math.sin(r) * sy, Math.cos(r) * sy, x, y];
/** Evenly spaced points on a curve: [x, y, tangent x, tangent y]. */
function paced(pts, step, count) {
  const p = curve(pts, 14), far = [0];
  for (let i = 1; i < p.length; i++) far.push(far[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
  const all = far.at(-1), n = count ?? Math.max(1, Math.round(all / step)), out = [];
  for (let k = 0, i = 1; k <= n; k++) {
    const d = (all * k) / n;
    while (i < p.length - 1 && far[i] < d) i++;
    const l = far[i] - far[i - 1] || 1, u = clamp((d - far[i - 1]) / l);
    out.push([mix(p[i - 1][0], p[i][0], u), mix(p[i - 1][1], p[i][1], u), (p[i][0] - p[i - 1][0]) / l, (p[i][1] - p[i - 1][1]) / l]);
  }
  return out;
}
class Pen {
  /** loose: collect threads instead of painting them. */
  constructor(c, base, t, loose = false) { this.c = c; this.base = base; this.m = [1, 0, 0, 1, 0, 0]; this.t = t; this.loose = loose && []; }
  /** Everything fn draws is moved, turned and scaled. */
  at(x, y, r, s, fn) {
    const was = this.m;
    this.m = mul(was, turn(x, y, r, ...(Array.isArray(s) ? s : [s, s])));
    fn(this);
    this.m = was;
  }
  set(m) { this.c.setTransform(...mul(this.base, m)); }
  give(th, n, w, ink) {
    const [a, b, c, d, e, f] = this.m, out = new Float32Array(n * N), k = Math.sqrt(Math.abs(a * d - b * c));
    for (let i = 0; i < n; i++) {
      const o = i * N;
      for (const z of [0, 2]) { const x = th[o + z], y = th[o + z + 1]; out[o + z] = a * x + c * y + e; out[o + z + 1] = b * x + d * y + f; }
      out[o + 6] = th[o + 6];
    }
    this.loose.push({ th: out, n, w: w * k, ink });
  }
  /** A patch. sew 0..1 is how much of it is there, row by row; back sews it from the other end. */
  put(p, x = 0, y = 0, { r = 0, s = 1, sew = 1, back = p.back } = {}) {
    if (sew <= 0) return;
    this.at(x, y, r, s, () => {
      const c = this.c, n = Math.ceil(p.n * Math.min(1, sew)), th = back ? p.th.subarray((p.n - n) * N) : p.th;
      if (this.loose) return this.give(th, n, p.gap, p.ink);
      const [X, Y, w, h] = p.at;
      if (p.soft) {
        const m = this.m.slice(); m[4] += SHADOW[0]; m[5] += SHADOW[1];
        this.set(m); c.globalAlpha = 0.5 * smooth(0.5, 1, sew); c.drawImage(p.dim, X, Y, w, h); c.globalAlpha = 1;
      }
      this.set(this.m);
      if (sew >= 1) c.drawImage(p.sheets[(Math.floor(this.t * 6 + 1e-6) + p.phase) % 3], X, Y, w, h);
      else strokes(c, th, n, p.gap, p.ink);
    });
  }
  line(th, w, ink, path, wide) {
    const n = th.length / N;
    if (this.loose) return this.give(th, n, w, ink);
    const c = this.c, trace = () => { c.beginPath(); path.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke(); };
    c.lineCap = 'butt'; c.lineJoin = 'round';
    const m = this.m.slice(); m[4] += SHADOW[0] * 0.8; m[5] += SHADOW[1] * 0.8;
    this.set(m);
    for (const [k, a] of [[1.25, 0.12], [1, 0.16]]) { c.strokeStyle = `rgba(30,32,42,${a})`; c.lineWidth = wide * k; trace(); }
    this.set(this.m);
    strokes(c, th, n, w, ink);
  }
  /** Satin stitch: threads laid across a path. w is a width or a function of 0..1 along it. */
  satin(pts, w, ink, gap = 6) {
    const p = paced(pts, gap * 0.92), th = new Float32Array(p.length * N), W = typeof w === 'function' ? w : () => w, boil = Math.floor(this.t * 6 + 1e-6) % 3;
    p.forEach(([x, y, u, v], i) => {
      const h = (W(i / (p.length - 1 || 1)) / 2) * (1 + 0.05 * noise(i * 1.7, boil * 5)), a = v * h + u * 1.5, b = -u * h + v * 1.5;
      th.set([x - a, y - b, x + a, y + b, 0, 0, (i * 7 + boil) % LEVELS], i * N);
    });
    this.line(th, gap, ink, p, W(0.5) * 0.9);
  }
  /** Cord: short slanted stubs along a path. */
  rope(pts, w, ink = ORANGE) {
    const p = paced(pts, w * 0.42), th = new Float32Array(p.length * N);
    p.forEach(([x, y, u, v], i) => th.set([x - v * w * 0.4 - u * w * 0.3, y + u * w * 0.4 - v * w * 0.3, x + v * w * 0.4 + u * w * 0.3, y - u * w * 0.4 + v * w * 0.3, 0, 0, (i * 3) % LEVELS], i * N));
    this.line(th, w * 0.42, ink, p, w);
  }
  /** Running stitch: dashes that march along a path. */
  dash(pts, w, ink, { on = 22, off = 16, shift = 0 } = {}) {
    const p = paced(pts, 2), th = [], all = p.length * 2;
    for (let d = ((shift % (on + off)) + on + off) % (on + off) - on - off; d < all; d += on + off) {
      const a = p[clamp(Math.round(d / 2), 0, p.length - 1)], b = p[clamp(Math.round((d + on) / 2), 0, p.length - 1)];
      if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 4) th.push(a[0], a[1], b[0], b[1], 0, 0, 2);
    }
    if (th.length) { const T = new Float32Array(th); if (this.loose) this.give(T, T.length / N, w, ink); else { this.set(this.m); strokes(this.c, T, T.length / N, w, ink); } }
  }
}

function needle(c, x, y, a, s = 1) {
  c.save();
  c.translate(x, y); c.rotate(a); c.scale(s, s);
  const body = () => { c.beginPath(); c.moveTo(-11, 22); c.quadraticCurveTo(0, 42, 11, 22); c.lineTo(8, -60); c.lineTo(0, -330); c.lineTo(-8, -60); c.closePath(); c.fill(); };
  c.save(); c.shadowColor = 'rgba(30,32,42,.55)'; c.shadowBlur = 12; c.shadowOffsetX = 9; c.shadowOffsetY = 15;
  const st = c.createLinearGradient(-12, 0, 12, 0);
  st.addColorStop(0, '#7d8594'); st.addColorStop(0.4, '#fff'); st.addColorStop(1, '#565d6c');
  c.fillStyle = st; body(); c.restore();
  c.fillStyle = '#4b5160'; c.beginPath(); c.ellipse(0, 0, 4.5, 20, 0, 0, TAU); c.fill();
  c.restore();
}

/** The threads of picture A on their way to picture B, u 0..1. */
function restitch(c, base, A, B, u, dir) {
  const flat = (groups) => groups.flatMap((g, k) => Array.from({ length: g.n }, (_, i) => { const o = i * N; return [g, o, k, (g.th[o] * dir[0] + g.th[o + 1] * dir[1]) / 1700]; })).sort((a, b) => a[3] - b[3]);
  const a = flat(A), b = flat(B), n = Math.max(a.length, b.length), out = new Map();
  let lo = Infinity, hi = -Infinity;
  for (const z of a) { lo = Math.min(lo, z[3]); hi = Math.max(hi, z[3]); }
  for (let i = 0; i < n; i++) {
    const [g, o, k] = a[Math.floor((i * a.length) / n)], [G, O, K] = b[Math.floor((i * b.length) / n)];
    const start = 0.46 * (i / n) + 0.1 * (((i * 0.618) % 1) - 0.5) * smooth(0, 0.08, i / n), q = clamp((u - Math.max(0, start)) / 0.48), e = q * q * (3 - 2 * q), air = Math.sin(Math.PI * q);
    const late = q >= 0.5, id = late ? 1000 + K : k, to = late ? G : g;
    if (!out.has(id)) out.set(id, { ink: to.ink, w: to.w, th: [] });
    const P = [];
    for (let z = 0; z < 4; z++) P.push(mix(g.th[o + z], G.th[O + z], e));
    if (air > 0.01) {
      const sx = noise(P[0] / 260, P[1] / 260, 3) * 150 * air, sy = noise(P[0] / 260, P[1] / 260, 9) * 150 * air - 40 * air, curl = (i % 2 ? 1 : -1) * 34 * air;
      P[0] += sx; P[2] += sx; P[1] += sy; P[3] += sy;
      P.push(curl * noise(i, 1), curl);
    } else P.push(0, 0);
    out.get(id).th.push(...P, to.th[(late ? O : o) + 6]);
  }
  c.setTransform(...base);
  for (const id of [...out.keys()].sort((x, y) => x - y)) { const g = out.get(id); strokes(c, g.th, g.th.length / N, g.w, g.ink); }
}

const lastWord = (s) => /[.?!,]$/.test(s);
function phrases(words, c) {
  const out = [];
  c.font = '900 66px Overpass';
  for (const line of words) {
    let now = [];
    for (const w of line) {
      if (now.length && (now.length === 4 || c.measureText([...now, w].map((v) => v.w).join('  ')).width > 820)) { out.push(now); now = []; }
      now.push(w);
      if (lastWord(w.w)) { out.push(now); now = []; }
    }
    if (now.length) out.push(now);
  }
  return out;
}

/**
 * scenes: { name, from, dur, draw(pen, t), thread(t) -> points, cam(t) -> [x, y, zoom], sweep: [x, y] }
 *   thread is the one orange thread: it runs through the whole film and the needle hangs on its last point.
 *   sweep is the direction in which the scene before comes undone.
 */
export function film({ W, H, words, scenes }) {
  res = W / 1080;
  const canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H;
  const c = canvas.getContext('2d'), base = [res, 0, 0, res, 0, 0], shown = phrases(words, c), BIG = 1.36;
  const felt = layer(W * BIG, H * BIG);
  felt.getContext('2d').drawImage(shader(W * BIG, H * BIG, `
    p*=1.36; float n=fbm(p*.012), a=vn(p*vec2(.9,.12)+fbm(p*.03)*9.), b=vn(p*vec2(.11,.95)+fbm(p*.04+7.)*9.), f=vn(p*.55);
    col=mix(hex(0xc3c8d1),hex(0xd6dae1),n*1.3); col*=.80+.13*a+.13*b+.06*f;`)(0), 0, 0);
  const fall = layer(W, H), v = fall.getContext('2d'), glow = v.createRadialGradient(W * 0.45, H * 0.43, W * 0.5, W * 0.45, H * 0.43, W * 1.2);
  glow.addColorStop(0, 'rgba(30,34,50,0)'); glow.addColorStop(1, 'rgba(30,34,50,.34)'); v.fillStyle = glow; v.fillRect(0, 0, W, H);

  const view = (s, t) => s.cam?.(t) || [540 + 10 * Math.sin(t * 0.7), 900 + 8 * Math.sin(t * 0.5), 1 + 0.02 * Math.sin(t * 0.9 + 1)];
  const lens = ([x, y, z]) => [z, 0, 0, z, 540 - x * z, 900 - y * z];
  const cord = (s, t) => paced(s.thread(t), 0, 64);
  function art(s, t, loose) {
    const pen = new Pen(c, base, t, loose);
    pen.m = lens(view(s, t));
    s.draw(pen, t);
    return pen.loose;
  }
  function caption(t) {
    const i = shown.findIndex((g, k) => t >= g[0].s - 0.04 && (k + 1 === shown.length || t < shown[k + 1][0].s - 0.04)), g = shown[i];
    if (!g || t > g.at(-1).e + 0.45) return;
    c.setTransform(...base);
    c.font = '900 66px Overpass';
    const spots = row(c, g.map((w) => w.w), 540, 22), wide = Math.ceil((spots.at(-1)[1] + spots.at(-1)[2] - spots[0][1] + 84) / 60) * 60;
    const pen = new Pen(c, base, t), pop = g[0].s < 0.1 ? 1 : 0.9 + 0.1 * smooth(0, 0.11, t - g[0].s + 0.04), now = g.findLastIndex((w) => t >= w.s - 0.04);
    pen.at(540, 1440, 0, pop, () => {
      pen.put(patch(`bar ${wide}`, round(wide, 120, 28), INK, { gap: 6.5, long: 84 }));
      const a = wide / 2 - 12, b = 47;
      for (const y of [-b, b]) pen.dash([[-a + 16, y], [a - 16, y]], 5, ORANGE, { shift: y > 0 ? 0 : 19 });
      for (const x of [-a, a]) pen.dash([[x, -b + 18], [x, b - 18]], 5, ORANGE);
      spots.forEach(([s, x, l], k) => pen.put(text(s, 66, k === now ? LIME : WHITE), x + l / 2 - 540, 3, { s: k === now ? 1 + 0.07 * (1 - smooth(0, 0.14, t - g[k].s)) : 1 }));
    });
  }
  return {
    canvas,
    scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })),
    frame(t) {
      const i = Math.max(0, scenes.findLastIndex((s) => t >= s.from)), s = scenes[i], was = scenes[i - 1], u = was ? clamp((t - s.from) / s.dur) : 1, e = smooth(0, 1, u);
      const to = view(s, t), from = was && u < 1 ? view(was, t) : to, [X, Y, Z] = to.map((z, k) => mix(from[k], z, e));
      // the cloth slides under the picture when it changes, and is back where it began at the last one
      const far = i - 1 + e, rest = scenes.length - 1 || 1, slip = (k) => 150 * Math.sin((far * TAU * Math.round(rest * 0.3)) / rest + k);
      c.setTransform(1, 0, 0, 1, 0, 0);
      const z = 1.02 + (Z - 1) * 0.5, fw = W * BIG * z, fh = H * BIG * z;
      const fx = clamp((W - fw) / 2 - (X - 540) * res * 0.6 + slip(0) * res, W - fw, 0), fy = clamp((H - fh) / 2 - (Y - 900) * res * 0.6 + slip(1.3) * res * 1.4, H - fh, 0);
      c.drawImage(felt, fx, fy, fw, fh);
      if (u < 1) restitch(c, base, art(was, t, true), art(s, t, true), u, s.sweep || [0.4, 1]);
      else art(s, t);
      // the one thread and its needle
      const one = cord(s, t), old = u < 1 ? cord(was, t) : one, busy = Math.sin(Math.PI * u) * (u < 1);
      const line = one.map(([x, y], k) => [mix(old[k][0], x, e) + busy * 46 * Math.sin(k * 0.32 + t * 9), mix(old[k][1], y, e) + busy * 46 * Math.cos(k * 0.27 + t * 8)]);
      // on the way it bends like cord, without corners
      if (u < 1) for (let n = 0; n < 14; n++) for (let k = 1, a = line[0]; k < line.length - 1; k++) { const b = line[k], d = line[k + 1], w = Math.min(1, 4 * busy) * 0.5; line[k] = [0, 1].map((z) => mix(b[z], (a[z] + d[z]) / 2, w)); a = b; }
      const pen = new Pen(c, base, t);
      pen.rope(line.filter((_, k) => k % 3 === 0), 21);
      const [p, q] = [line.at(-1), line.at(-7)], bob = Math.abs(Math.sin(t * (u < 1 ? 26 : 2.2))) * (u < 1 ? 46 : 7), a = Math.atan2(p[1] - q[1], p[0] - q[0]) + Math.PI / 2;
      c.setTransform(...base);
      needle(c, p[0] + Math.sin(a) * bob * 0.4, p[1] - Math.cos(a) * bob * 0.4, a, 0.92);
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.drawImage(fall, 0, 0);
      caption(t);
    },
  };
}
