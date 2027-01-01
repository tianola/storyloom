// Ground Zero in motion: an engineer's blueprint whose lines come apart and bolt together into the next drawing.
// A scene draws with a pen that only records. Between two scenes every line of the old drawing travels to a line of the new one.
import { shader, noise, row, say, clamp, mix, smooth, curve } from '../lib.js';

export const LINE = '#e8f3ff', HOT = '#ff7a2f', BLUE = '#0f4cb5', DEEP = '#0b3c97';
const RGB = { [LINE]: [232, 243, 255], [HOT]: [255, 122, 47], [BLUE]: [15, 76, 181] };
const STENCIL = (size) => `800 ${size}px Stencil`, PLEX = (size) => `600 ${size}px Plex`;

/** at(3, 'church') is when line 3 says it; nth picks a repeated word. */
export const clock = (words) => (line, word, nth = 1) => {
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, ''), hits = words[line - 1].filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"`);
  return hits[nth - 1].s;
};
export const ramp = (t, a, b) => smooth(a, b, t);
export const pop = (t, a, d = 0.3) => {
  const u = clamp((t - a) / d);
  return u <= 0 ? 0 : 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2;
};
/** A perspective camera: P([x, y, z]) -> [X, Y, scale] on the 1080x1920 sheet, y up in the world. */
export function camera({ eye, look, F = 1500, cx = 540, cy = 900 }) {
  const sub = (a, b) => a.map((v, i) => v - b[i]), unit = (a) => a.map((v) => v / Math.hypot(...a)), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
    cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const f = unit(sub(look, eye)), r = unit(cross(f, [0, 1, 0])), u = cross(r, f);
  const P = (q) => { const d = sub(q, eye), k = F / Math.max(0.1, dot(d, f)); return [cx + dot(d, r) * k, cy - dot(d, u) * k, k]; };
  P.eye = eye;
  return P;
}

/** Records lines, fills and lettering in the order they are drawn. */
export class Pen {
  items = [];
  m = [1, 0, 0, 1, 0, 0];
  alpha = 1;
  /** Everything drawn in body() is scaled by k and turned by a around (x, y), then moved by (dx, dy). */
  place({ x = 0, y = 0, k = 1, a = 0, dx = 0, dy = 0, alpha = 1 }, body) {
    const old = this.m, was = this.alpha, c = Math.cos(a) * k, s = Math.sin(a) * k, n = [c, s, -s, c, x + dx - c * x + s * y, y + dy - s * x - c * y];
    this.m = [old[0] * n[0] + old[2] * n[1], old[1] * n[0] + old[3] * n[1], old[0] * n[2] + old[2] * n[3], old[1] * n[2] + old[3] * n[3], old[0] * n[4] + old[2] * n[5] + old[4], old[1] * n[4] + old[3] * n[5] + old[5]];
    this.alpha *= alpha;
    if (this.alpha > 0.004 && k > 0.004) body(this);
    this.m = old;
    this.alpha = was;
  }
  at([x, y]) { const m = this.m; return [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]]; }
  get size() { return Math.hypot(this.m[0], this.m[1]); }
  /** to: how much of its length is there. fill: a colour under the line. dash: [on, off]. */
  line(pts, { w = 5, ink = LINE, a = 1, to = 1, close = false, fill, dash, past = 0 } = {}) {
    let p = pts.map((q) => this.at(q));
    if (close) p.push(p[0]);
    if (fill) this.items.push({ kind: 'fill', p, fill, a: this.alpha * (close || to >= 1 ? 1 : to) });
    if (to <= 0 || w <= 0) return;
    if (to < 1) {
      const far = [0];
      for (let i = 1; i < p.length; i++) far.push(far[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
      const end = far.at(-1) * to, n = far.findIndex((d) => d >= end);
      if (n > 0) { const u = (end - far[n - 1]) / (far[n] - far[n - 1] || 1); p = [...p.slice(0, n), [mix(p[n - 1][0], p[n][0], u), mix(p[n - 1][1], p[n][1], u)]]; }
    }
    if (past && p.length === 2) { const [A, B] = p, d = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, x = ((B[0] - A[0]) / d) * past, y = ((B[1] - A[1]) / d) * past; p = [[A[0] - x, A[1] - y], [B[0] + x, B[1] + y]]; }
    this.items.push({ kind: 'line', p, w: w * this.size, ink, a: a * this.alpha, dash });
  }
  curve(pts, o = {}) { this.line(curve(pts, o.n ?? 7, o.close), o); }
  ring(x, y, rx, ry = rx, o = {}) {
    const n = o.n ?? 18, from = o.from ?? 0, full = o.span ?? 2 * Math.PI, c = Math.cos(o.turn ?? 0), s = Math.sin(o.turn ?? 0);
    this.line([...Array(n + (o.span ? 1 : 0))].map((_, i) => { const q = from + (full * i) / n, X = rx * Math.cos(q), Y = ry * Math.sin(q); return [x + X * c - Y * s, y + X * s + Y * c]; }), { close: !o.span, ...o });
  }
  box(x, y, w, h, o = {}) { this.line([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], { close: true, ...o }); }
  arrow(a, b, o = {}) {
    const d = Math.atan2(b[1] - a[1], b[0] - a[0]), l = o.head ?? 26;
    this.line([a, b], o);
    if ((o.to ?? 1) > 0.9) this.line([[b[0] - l * Math.cos(d - 0.55), b[1] - l * Math.sin(d - 0.55)], b, [b[0] - l * Math.cos(d + 0.55), b[1] - l * Math.sin(d + 0.55)]], { ...o, to: 1, dash: undefined });
  }
  text(s, x, y, { size = 40, ink = LINE, align = 'left', a = 1, face = 'plex', turn = 0, back } = {}) {
    const [X, Y] = this.at([x, y]);
    if (a * this.alpha > 0.01) this.items.push({ kind: 'text', s, x: X, y: Y, size: size * this.size, ink, align, a: a * this.alpha, face, turn: turn + Math.atan2(this.m[1], this.m[0]), back });
  }
  /** A dimension line between two points with its number. */
  size_of(a, b, s, { ink = LINE, off = 0, to = 1, size = 40, side = 1 } = {}) {
    const d = Math.atan2(b[1] - a[1], b[0] - a[0]), n = [-Math.sin(d) * off, Math.cos(d) * off], A = [a[0] + n[0], a[1] + n[1]], B = [b[0] + n[0], b[1] + n[1]], M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
    for (const [p, q] of [[a, A], [b, B]]) if (off) this.line([p, [q[0] + n[0] * 0.15, q[1] + n[1] * 0.15]], { w: 2.5, ink, a: 0.8, to });
    this.arrow(M, [mix(M[0], A[0], to), mix(M[1], A[1], to)], { w: 3.5, ink, head: 20 });
    this.arrow(M, [mix(M[0], B[0], to), mix(M[1], B[1], to)], { w: 3.5, ink, head: 20 });
    const wide = Math.abs(Math.cos(d)) > 0.7;
    this.text(s, M[0] + (wide ? 0 : 22 * side), M[1] + (wide ? -18 : 12), { ink, size, align: wide ? 'center' : side > 0 ? 'left' : 'right', a: to });
  }
}

let shake = 0;
/** A drafted stroke: it wavers a little and is redrawn eight times a second, so a held drawing stays alive. */
function stroke(c, p, w, style, a, dash) {
  c.globalAlpha = a; c.strokeStyle = style; c.lineWidth = Math.max(1.3, w);
  c.setLineDash(dash || []);
  c.beginPath();
  for (let i = 0; i < p.length; i++) {
    const [x, y] = p[i];
    if (!i) { c.moveTo(x + 1.3 * noise(x / 60, y / 60, shake), y + 1.3 * noise(y / 60, x / 60, shake + 9)); continue; }
    const [X, Y] = p[i - 1], n = Math.max(1, Math.min(14, Math.round(Math.hypot(x - X, y - Y) / 70)));
    for (let k = 1; k <= n; k++) { const q = mix(X, x, k / n), r = mix(Y, y, k / n); c.lineTo(q + 1.3 * noise(q / 60, r / 60, shake), r + 1.3 * noise(r / 60, q / 60, shake + 9)); }
  }
  c.stroke();
  c.globalAlpha = 1;
}
const under = (c, it, a = 1) => { c.globalAlpha = it.a * a; c.fillStyle = it.fill; c.beginPath(); it.p.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.fill(); c.globalAlpha = 1; };
function letters(c, it, a = 1) {
  c.save();
  c.globalAlpha = it.a * a; c.translate(it.x, it.y); c.rotate(it.turn);
  c.font = it.face === 'plex' ? PLEX(it.size) : STENCIL(it.size); c.textAlign = it.align; c.lineJoin = 'round';
  if (it.back) { c.strokeStyle = it.back; c.lineWidth = it.size * 0.3; c.strokeText(it.s, 0, 0); }
  c.fillStyle = it.ink; c.fillText(it.s, 0, 0);
  c.restore();
}
function still(c, items) {
  for (const it of items) it.kind === 'line' ? stroke(c, it.p, it.w, it.ink, it.a, it.dash) : it.kind === 'fill' ? under(c, it) : letters(c, it);
}
/** A drawing as loose lines, in reading order, so that a line finds its next place nearby. */
function loose(items) {
  const out = [];
  for (const it of items) {
    if (it.kind !== 'line') continue;
    // a curve travels as short straight pieces, not as every one of its points
    for (let i = 1, a = it.p[0], far = 0; i < it.p.length; i++) {
      const b = it.p[i], n = it.p[i + 1], o = it.p[i - 1], bend = n ? Math.abs(Math.sin((Math.atan2(n[1] - b[1], n[0] - b[0]) - Math.atan2(b[1] - o[1], b[0] - o[0])) / 2)) : 0;
      far += Math.hypot(b[0] - it.p[i - 1][0], b[1] - it.p[i - 1][1]);
      if (far < 48 && n && bend < 0.3) continue;
      if (Math.max(a[1], b[1]) > -200 && Math.min(a[1], b[1]) < 2120 && Math.max(a[0], b[0]) > -200 && Math.min(a[0], b[0]) < 1280) out.push({ a, b, w: it.w, ink: it.ink, al: it.a });
      a = b;
      far = 0;
    }
  }
  return out.map((s) => ({ ...s, key: Math.floor((s.a[1] + s.b[1]) / 300) * 4000 + s.a[0] + s.b[0] })).sort((p, q) => p.key - q.key);
}
function change(c, A, B, u) {
  for (const it of A) if (it.kind === 'fill') under(c, it, clamp(1 - u * 3.2));
  for (const it of B) if (it.kind === 'fill') under(c, it, clamp((u - 0.7) / 0.3));
  const p = loose(A), q = loose(B), n = Math.max(p.length, q.length);
  for (let i = 0; i < n; i++) {
    const s = p[Math.floor((i * p.length) / n)], e = q[Math.floor((i * q.length) / n)];
    if (!s || !e) continue;
    const late = 0.34 * (0.5 + 0.5 * noise(i * 0.731, 7)), v = smooth(0, 1, clamp((u - late) / (1 - 0.34))), lift = Math.sin(v * Math.PI);
    const l0 = Math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]), l1 = Math.hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]), d0 = Math.atan2(s.b[1] - s.a[1], s.b[0] - s.a[0]), d1 = Math.atan2(e.b[1] - e.a[1], e.b[0] - e.a[0]);
    let d = (d1 - d0) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
    const turn = d0 + d * v + 0.5 * lift * noise(i * 1.7, 3), len = mix(l0, l1, v) * (1 - 0.25 * lift) / 2,
      x = mix(s.a[0] + s.b[0], e.a[0] + e.b[0], v) / 2 + 90 * lift * noise(i * 0.9, 21), y = mix(s.a[1] + s.b[1], e.a[1] + e.b[1], v) / 2 + 90 * lift * noise(i * 0.9, 55);
    const X = Math.cos(turn) * len, Y = Math.sin(turn) * len, [r, g, b] = RGB[s.ink].map((z, k) => mix(z, RGB[e.ink][k], v));
    const style = `rgb(${r | 0},${g | 0},${b | 0})`;
    stroke(c, [[x - X, y - Y], [x + X, y + Y]], mix(s.w, e.w, v), style, mix(s.al, e.al, v));
    if (i % 5 === 0 && len > 14 && lift > 0.05) { c.globalAlpha = lift; c.fillStyle = style; for (const k of [-1, 1]) { c.beginPath(); c.arc(x + k * X, y + k * Y, 6.5, 0, 7); c.fill(); } c.globalAlpha = 1; }
  }
  for (const it of A) if (it.kind === 'text') letters(c, it, clamp(1 - u * 3.2));
  for (const it of B) if (it.kind === 'text') letters(c, it, clamp((u - 0.72) / 0.28));
}

function phrases(words, c) {
  const out = [];
  c.font = STENCIL(88);
  for (const line of words) {
    let now = [];
    for (const w of line) {
      const q = { ...w, say: w.w.replace(/[.,]$/, '').toUpperCase() };
      if (now.length && (now.length === 4 || c.measureText([...now, q].map((v) => v.say).join('  ')).width > 800)) out.push(now), (now = []);
      now.push(q);
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}

/** scenes: [{ name, whole, dur, draw(pen, t) }], whole = when the drawing has come together.
 *  labels: [[from, to, text]]; title: { rows, size, shown(t) -> 0..1 } */
export function film(W, H, words, scenes, { labels = [], title }) {
  const canvas = document.createElement('canvas'), c = canvas.getContext('2d'), K = W / 1080;
  canvas.width = W; canvas.height = H;
  const sheet = shader(Math.round(W * 1.1), Math.round(H * 1.1), `
    float n=fbm(p*.004+3.), f=fbm(p*vec2(.03,.002));
    col=mix(hex(0x0a3fa0),hex(0x1557c7),n*1.1); col*=.93+.12*f;
    vec2 g=abs(fract(p/40.)-.5)*40., G=abs(fract(p/200.)-.5)*200.;
    col+=vec3(.10,.13,.16)*(step(19.4,max(g.x,g.y))*.5+step(98.9,max(G.x,G.y))*.6);
    for(int i=1;i<3;i++){ float y=float(i)*640.+8.; col+=.055*exp(-abs(p.y-y)/5.)-.035*exp(-abs(p.y-y-9.)/9.); }
    col+=.045*exp(-abs(p.x-540.)/5.); col+=(h21(p)-.5)*.03; col*=1.-.30*smoothstep(500.,1250.,length(p-vec2(540.,960.)));`)(0);
  const paper = document.createElement('canvas');
  paper.width = sheet.width; paper.height = sheet.height; paper.getContext('2d').drawImage(sheet, 0, 0);
  for (const s of scenes) { s.dur ??= 0.62; s.from = s.whole - s.dur; }
  scenes.slice(1).forEach((s, i) => { if (s.from < scenes[i].whole - 0.02) throw new Error(`${s.name} starts at ${s.from.toFixed(2)}, before ${scenes[i].name} is whole at ${scenes[i].whole.toFixed(2)}`); });
  const rows = phrases(words, c), draw = (s, t) => { const p = new Pen(); s.draw(p, t); return p.items; };

  function caption(t) {
    const i = rows.findLastIndex((r) => t >= r[0].s - 0.04), r = rows[i];
    if (!r || t > Math.min(rows[i + 1]?.[0].s ?? 1e9, r.at(-1).e + 0.45)) return;
    c.save();
    c.font = STENCIL(88); c.textAlign = 'left'; c.lineJoin = 'round';
    const u = 0.94 + 0.06 * pop(t, r[0].s - 0.1, 0.16);
    c.translate(540, 1430); c.scale(u, u); c.translate(-540, -1430);
    const laid = row(c, r.map((w) => w.say), 540, 24), on = r.findLastIndex((w) => t >= w.s - 0.04);
    c.strokeStyle = DEEP; c.lineWidth = 30;
    for (const [s, x] of laid) c.strokeText(s, x, 1460);
    laid.forEach(([s, x, l], k) => {
      if (k === on) { c.fillStyle = HOT; c.fillRect(x - 12, 1380, l + 24, 96); }
      c.fillStyle = k === on ? '#08296b' : LINE;
      c.globalAlpha = k > on ? 0.62 : 1;
      c.fillText(s, x, 1460);
      c.globalAlpha = 1;
    });
    c.restore();
  }
  function heading(t) {
    const u = title.shown(t);
    if (u <= 0) return;
    c.save();
    c.beginPath(); c.rect(0, 0, 1080 * u, 470); c.clip();
    c.font = STENCIL(title.size); c.textAlign = 'center'; c.lineJoin = 'round';
    title.rows.forEach((s, i) => { const y = 226 + title.size * 0.97 * i; c.strokeStyle = DEEP; c.lineWidth = 30; c.strokeText(s, 540, y); c.fillStyle = LINE; say(c, s, 540, y); });
    const w = c.measureText(title.rows.at(-1)).width, y = 226 + title.size * 0.97 * (title.rows.length - 1) + 30;
    for (const d of [0, 10]) stroke(c, [[540 - w / 2 + d * 3, y + d], [540 + w / 2 - d * 2, y - 4 + d * 1.3]], 7, HOT, 1);
    c.restore();
  }
  function label(t) {
    for (const [from, to, s] of labels) {
      const u = ramp(t, from, from + 0.3) * (1 - ramp(t, to - 0.15, to));
      if (u <= 0) continue;
      c.save();
      c.font = PLEX(44); c.textAlign = 'left'; c.fillStyle = LINE; c.strokeStyle = BLUE; c.lineWidth = 18; c.lineJoin = 'round';
      c.beginPath(); c.rect(0, 0, 70 + 960 * u, 300); c.clip();
      c.strokeText(s, 70, 190); say(c, s, 70, 190, 900);
      stroke(c, [[70, 212], [70 + c.measureText(s).width, 211]], 4, LINE, 1);
      c.restore();
    }
  }
  return {
    canvas,
    scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })),
    frame(t) {
      shake = Math.floor(t * 8 + 1e-6) % 7;
      c.setTransform(K, 0, 0, K, 0, 0);
      c.lineCap = 'round'; c.lineJoin = 'round';
      c.drawImage(paper, -54 + 40 * Math.sin(t * 0.21), -96 + 60 * Math.cos(t * 0.17), 1188, 2112);
      const i = Math.max(0, scenes.findLastIndex((s) => t >= s.from)), s = scenes[i];
      if (i && t < s.whole) change(c, draw(scenes[i - 1], t), draw(s, t), (t - s.from) / s.dur);
      else still(c, draw(s, t));
      c.setLineDash([]);
      heading(t); label(t); caption(t);
    },
  };
}
