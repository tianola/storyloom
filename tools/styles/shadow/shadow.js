// Scene Off Script in motion: leather puppets behind a lit cloth, a stage with a curtain, captions and an audience.
// Everything is drawn in 1080x1920 units. The cloth is y 0 to FLOOR; the stage front, captions and audience are below it.
import { shader, noise, row, layer, path, curve, clamp, mix, smooth, TAU } from '../lib.js';

export const INK = '#160a06', GLOW = '#ffe2a0', RED = '#e2321f', GREEN = '#2f9e63', BLUE = '#2a86c7', AMBER = '#ffab2e';
export const FLOOR = 1290;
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

// ---- leather
export const solid = (c, pts, n = 10, ink = INK) => { c.fillStyle = ink; path(c, n ? curve(pts, n, true) : pts, true); c.fill(); };
/** A hole in the leather with dyed skin behind it: light comes through in colour. */
export const pierce = (c, ink, draw) => { c.save(); c.beginPath(); draw(c); c.fillStyle = ink; c.shadowColor = ink; c.shadowBlur = 13 * K; c.fill(); c.restore(); };
export const dot = (c, x, y, r, ink = GLOW) => pierce(c, ink, () => c.arc(x, y, r, 0, TAU));
export const gem = (c, x, y, w, h, ink = RED) => pierce(c, ink, () => { c.moveTo(x, y - h); c.lineTo(x + w, y); c.lineTo(x, y + h); c.lineTo(x - w, y); c.closePath(); });
export const leaf = (c, x, y, l, w, a, ink) => pierce(c, ink, () => { const X = Math.cos(a), Y = Math.sin(a), q = (u, v) => [x + u * X - v * Y, y + u * Y + v * X]; c.moveTo(...q(-l, 0)); c.quadraticCurveTo(...q(0, -w * 2), ...q(l, 0)); c.quadraticCurveTo(...q(0, w * 2), ...q(-l, 0)); });
export const slab = (c, x, y, w, h, r = 8, ink = INK) => { c.fillStyle = ink; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
export const pane = (c, x, y, w, h, ink = GLOW, r = 5) => pierce(c, ink, () => c.roundRect(x, y, w, h, r));
export const stick = (c, pts, w = 9, ink = INK) => { c.strokeStyle = ink; c.lineCap = c.lineJoin = 'round'; c.lineWidth = w; path(c, pts); c.stroke(); };
/** A limb: thick at a, thinner at b. */
export function limb(c, a, b, ra, rb) {
  const q = Math.atan2(b[1] - a[1], b[0] - a[0]);
  c.fillStyle = INK;
  c.beginPath();
  c.arc(a[0], a[1], ra, q + Math.PI / 2, q - Math.PI / 2);
  c.arc(b[0], b[1], rb, q - Math.PI / 2, q + Math.PI / 2);
  c.closePath();
  c.fill();
}
/** The joint of a puppet: a knot of thread the light shines through. */
export const pin = (c, x, y, r = 5) => dot(c, x, y, r, GLOW);
/** Letters cut out of the leather. Stops when they are wider than max. */
export function cut(c, text, x, y, size, ink = GLOW, max = 960) {
  c.save();
  c.font = `400 ${size}px Limelight`;
  c.textAlign = 'center';
  const w = c.measureText(text).width;
  if (w > max) throw new Error(`"${text}" is ${Math.round(w)} wide, ${max} fit`);
  c.fillStyle = c.shadowColor = ink;
  c.shadowBlur = 12 * K;
  c.fillText(text, x, y);
  c.restore();
}
const wide = (text, size) => { const c = layer(4, 4).getContext('2d'); c.font = `400 ${size}px Limelight`; return c.measureText(text).width; };
/** A plate of leather with words cut out, its middle at 0, 0. tail = where a speech bubble points, rod = it is held up on a stick. */
export function plate(c, lines, size, { tail, rod, inks = [GLOW, AMBER] } = {}) {
  const w = Math.max(...lines.map((l) => wide(l, size))) + size * 1.1, h = lines.length * size * 1.16 + size * 0.75;
  if (rod) stick(c, [[0, 0], [rod, 1500]], 11);
  if (tail) { c.fillStyle = INK; path(c, [[tail[0] * 0.35 - 34, h * 0.3 * Math.sign(tail[1])], tail, [tail[0] * 0.35 + 34, h * 0.3 * Math.sign(tail[1])]], true); c.fill(); }
  slab(c, -w / 2, -h / 2, w, h, size * 0.5);
  for (let x = -w / 2 + 26; x <= w / 2 - 25; x += (w - 52) / Math.round((w - 52) / 30)) for (const s of [-1, 1]) dot(c, x, s * (h / 2 - 15), 3.6, RED);
  lines.forEach((l, i) => cut(c, l, 0, -h / 2 + size * 0.38 + size * (0.88 + i * 1.16), size, inks[i % inks.length]));
}
/** Draws f at x, y, turned by a and enlarged by k (or kx, ky). */
export function at(c, x, y, { a = 0, k = 1, kx = k, ky = k } = {}, f) {
  c.save(); c.translate(x, y); c.rotate(a); c.scale(kx, ky); f(c); c.restore();
}

// ---- sea
/** Height of the swell at x. */
export const swell = (x, t, amp = 16) => amp * (Math.sin(x / 150 + t * 2.1) + 0.5 * Math.sin(x / 71 - t * 2.9));
/** One row of water down to the stage, a painted board with curled ends. Without dye it is ink with cut scales; with dye it is thin coloured skin. */
export function water(c, y, t, { amp = 16, dye, alpha = 0.75, seed = 0, x0 = -110, x1 = 1190, run = 60 } = {}) {
  c.save();
  c.beginPath();
  c.moveTo(x0 + 40, FLOOR + 30);
  c.bezierCurveTo(x0 - 70, FLOOR - 20, x0 - 60, y - 30, x0, y + swell(x0 + seed * 260, t, amp));
  for (let x = x0; x <= x1; x += 12) c.lineTo(x, y + swell(x + seed * 260, t, amp) - 11 * Math.abs(Math.sin((x + t * run + seed * 40) / 34)));
  c.bezierCurveTo(x1 + 60, y - 30, x1 + 70, FLOOR - 20, x1 - 40, FLOOR + 30);
  c.closePath();
  c.fillStyle = dye || INK;
  c.globalAlpha = dye ? alpha : 1;
  c.fill();
  c.restore();
  if (dye) return;
  for (let r = 0, Y = y + 46; Y < FLOOR - 8; r++, Y += 42)
    for (let x = Math.ceil(x0 / 84) * 84; x < x1; x += 84) {
      const X = x + (r % 2) * 42 - ((t * run * 0.7) % 84), q = Y + swell(X + seed * 260, t, amp) * (1 - r * 0.2);
      if (q > FLOOR - 6 || X < x0 + 30 || X > x1 - 30) continue;
      pierce(c, r % 2 ? GLOW : BLUE, () => { c.arc(X, q, 24, Math.PI * 1.12, Math.PI * 1.88); c.arc(X, q + 9, 25, Math.PI * 1.84, Math.PI * 1.16, true); c.closePath(); });
    }
}

// ---- cloth, curtain, stage, audience
const LIGHTS = { amber: [0xfff0bd, 0xffb545, 0xc4501a, 0x3d1009], sea: [0xfff3cf, 0x8fd0c4, 0x2b7c94, 0x0c2b42], red: [0xffe9b0, 0xff8a3a, 0xb3201a, 0x3a0708], night: [0xfbeecb, 0xa9b3d8, 0x4a4f9a, 0x15143c], green: [0xfff3c4, 0xc9d36a, 0x5c8a3c, 0x14300f] };
const cloths = new Map();
function cloth(name) {
  if (!cloths.has(name)) {
    const [a, b, d, e] = LIGHTS[name], w = Math.round(1080 * K), keep = layer(w, (w * 16) / 9);
    keep.getContext('2d').drawImage(shader(w, Math.round((w * 16) / 9), `
      vec2 q=p-vec2(540.,820.); float r=length(q*vec2(1.,.84));
      col=mix(hex(${a}),hex(${b}),smoothstep(60.,540.,r)); col=mix(col,hex(${d}),smoothstep(400.,900.,r)); col=mix(col,hex(${e}),smoothstep(720.,1300.,r));
      float wv=.5+.5*sin(p.x*1.35)*sin(p.y*1.35); col*=.93+.09*wv; col*=.94+.12*fbm(p*vec2(.012,.004));
      col*=1.-.10*exp(-abs(p.x-250.-9.*sin(p.y*.004))/9.)-.08*exp(-abs(p.x-835.-7.*sin(p.y*.005))/8.);`)(0), 0, 0);
    cloths.set(name, keep);
  }
  return cloths.get(name);
}
function stage(c) {
  c.fillStyle = INK;
  c.fillRect(0, FLOOR, 1080, 640);
  for (let x = 40; x < 1080; x += 100) gem(c, x, 1338, 24, 22, x % 200 === 40 ? RED : AMBER);
  for (let x = 90; x < 1080; x += 100) dot(c, x, 1338, 6);
}
/** up(i, row) lifts a head, 0 to 1: the audience laughs, ducks or claps. */
function crowd(c, t, mood) {
  const g = c.createLinearGradient(0, 1500, 0, 1900);
  g.addColorStop(0, INK); g.addColorStop(0.35, '#7a2a10'); g.addColorStop(1, '#3a0f08');
  c.fillStyle = g;
  c.fillRect(0, 1512, 1080, 420);
  for (const [y, k, ink, off] of [[1690, 0.8, '#2c0c07', 40], [1800, 1.05, INK, -30]])
    for (let i = 0; i < 9; i++) {
      const own = noise(i * 2.3, y), jump = mood(t - 0.05 * (own + 1)), x = off + i * 150 * k + 14 * noise(i, y) + 3 * Math.sin(t * 1.3 + i * 2),
        b = y + 16 * noise(i * 3, y) + 3 * Math.sin(t * 2 + i) - jump * (26 + 14 * own) * Math.abs(Math.sin(t * 9 + i * 1.7)), r = (52 + 9 * noise(i, 7)) * k;
      c.fillStyle = ink;
      c.beginPath(); c.ellipse(x, b, r * 0.86, r, 0.06 * Math.sin(t * 1.1 + i), 0, TAU); c.fill();
      if (i % 4 === 1) { c.beginPath(); c.arc(x, b - r * 1.05, r * 0.42, 0, TAU); c.fill(); }
      c.beginPath(); c.roundRect(x - r * 1.5, b + r * 0.85, r * 3, 300, r); c.fill();
      c.fillRect(x - r * 0.35, b, r * 0.7, r * 1.4);
    }
}
/** The pelmet: down = 1 covers y 0 to 400 and carries the title, 0 leaves only its hem. Side drapes hang all the time. */
function curtain(c, t, down, title) {
  const drape = (x0, x1, n) => { const g = c.createLinearGradient(x0, 0, x1, 0); for (let i = 0; i <= n; i++) g.addColorStop(i / n, i % 2 ? '#5c0d12' : '#3a070c'); return g; };
  c.save();
  c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 24 * K;
  for (const s of [0, 1]) {
    c.fillStyle = drape(s * 1080 - 60, s * 1080 + 60, 6);
    c.beginPath();
    c.moveTo(s * 1080, 0);
    for (let y = 0; y <= FLOOR; y += 30) { const w = 34 + 26 * Math.exp(-(((y - 930) / 90) ** 2)) * -0.6 + 14 * ramp(y, 950, 1290) + 3 * Math.sin(y / 90 + t * 1.2 + s); c.lineTo(s ? 1080 - w : w, y); }
    c.lineTo(s * 1080, FLOOR);
    c.closePath();
    c.fill();
  }
  const hem = mix(92, 400, down), sway = 3 * Math.sin(t * 1.6);
  c.shadowOffsetY = 12 * K;
  c.fillStyle = drape(0, 1080, 10);
  c.beginPath(); c.moveTo(0, 0); c.lineTo(1080, 0); c.lineTo(1080, hem);
  for (let i = 5; i >= 0; i--) c.quadraticCurveTo(i * 180 + 90 + sway, hem + 100, i * 180, hem);
  c.closePath(); c.fill();
  c.restore();
  c.strokeStyle = AMBER;
  c.lineWidth = 9;
  c.beginPath(); c.moveTo(0, hem);
  for (let i = 0; i < 6; i++) c.quadraticCurveTo(i * 180 + 90 + sway, hem + 100, i * 180 + 180, hem);
  c.stroke();
  c.lineWidth = 4;
  c.beginPath();
  for (let i = 0; i < 54; i++) { const x = i * 20 + 10, u = (x % 180) / 180, y = hem + 200 * u * (1 - u); c.moveTo(x, y + 4); c.lineTo(x + 3 * Math.sin(t * 2 + i), y + 26); }
  c.stroke();
  if (down > 0.02) title.forEach(([s, size], i) => cut(c, s, 540, hem - 178 + i * 118, size, i ? AMBER : GLOW, 1000));
}

// ---- one scene gives way to the next. v runs from 0 (whole) to 1 (gone); s = -1 leaving, 1 arriving
const GIVE = {
  /** The puppets go towards the lamp: the shadow grows, softens and fills the cloth. */
  lamp: (v, s, [x, y]) => ({ m: (c) => { const z = 1 + 7 * v * v; c.translate(x, y); c.scale(z, z); c.translate(-x, -y); }, blur: 26 * v, dark: 0.7 * ramp(v, 0.7, 1) }),
  /** They are walked off on their rods, and the next come from the other side. */
  slide: (v, s, _, d) => ({ m: (c) => { const u = v * v * (1.6 - 0.6 * v); c.translate(-s * d * 1180 * u, 0); c.translate(540, FLOOR); c.rotate(0.09 * d * Math.sin(v * Math.PI)); c.translate(-540, -FLOOR); }, blur: 0, dark: 0 }),
  /** They drop behind the stage, and the next pop up. */
  drop: (v, s) => ({ m: (c) => c.translate(0, s < 0 ? 1350 * v * v : 1350 * (1.35 * v * v - 0.35 * v)), blur: 0, dark: 0 }),
  /** The lamp is swung: shadows lean over, stretch and thin out. */
  swing: (v, s, _, d) => ({ m: (c) => { c.translate(540, FLOOR); c.transform(1, 0, s * d * 1.5 * v, 1 + 0.9 * v, 0, 0); c.translate(-540, -FLOOR); }, blur: 20 * v, fade: 1 - ramp(v, 0.55, 1), dark: 0 }),
};

// ---- captions
const BASE = 1462, SIZE = 74;
function phrases(words, c) {
  const out = [];
  for (const said of words) {
    let now = [];
    for (const w of said) {
      const say = w.w.replace(/[.,]$/, '').replace(/'/g, '’');
      if (now.length && (now.length === 4 || c.measureText([...now.map((x) => x.say), say].join(' ')).width > 820)) out.push(now), (now = []);
      now.push({ ...w, say });
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}

/** scenes: [{ name, whole, dur, how, dir, focus: [x, y], light, far(c, t), near(c, t) }]. `whole` = when the scene stands there.
 *  show: { title: [[text, size], ...], down: t => 0..1, mood: t => 0..1 }. */
export function film(W, H, words, scenes, show) {
  K = W / 1080;
  const canvas = layer(W, H), c = canvas.getContext('2d'), tall = Math.round(FLOOR * K), N = layer(W, tall), F = layer(W / 2, tall / 2), S = layer(W / 4, tall / 4);
  scenes.forEach((s) => { s.dur ??= 0.6; s.from = s.whole - s.dur; s.how ??= 'lamp'; s.dir ??= 1; s.focus ??= [540, 800]; s.light ??= 'amber'; });
  c.font = `400 ${SIZE}px Limelight`;
  const rows = phrases(words, c);
  const clean = (cv, k) => { const g = cv.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(k, 0, 0, k, 0, 0); return g; };
  /** Puts one scene's shadows on the cloth; v = how far it is from standing still. */
  function cast(s, t, v, way, how, dir) {
    const go = v > 0 ? GIVE[how](v, way, s.focus, dir) : null;
    if (s.far) {
      const g = clean(F, K / 2);
      s.far(g, t);
      c.save();
      c.globalAlpha = 0.5 * (1 - v);
      c.filter = `blur(${5 * K}px)`;
      c.drawImage(F, 0, 0, 1080, FLOOR);
      c.restore();
    }
    const g = clean(N, K);
    if (go) go.m(g);
    s.near(g, t);
    const fade = go?.fade ?? 1;
    // the lamp is not a point, so every shadow has a soft second edge
    const q = clean(S, 1);
    q.drawImage(N, 0, 0, S.width, S.height);
    c.save();
    c.globalAlpha = 0.3 * fade;
    c.filter = `blur(${15 * K}px)`;
    c.drawImage(S, -18, -6, 1116, FLOOR + 20);
    c.restore();
    c.save();
    c.globalAlpha = fade;
    if (go?.blur) c.filter = `blur(${go.blur * K}px)`;
    c.drawImage(N, 0, 0, 1080, FLOOR);
    c.restore();
    if (go?.dark) { c.fillStyle = INK; c.globalAlpha = go.dark; c.fillRect(0, 0, 1080, FLOOR); c.globalAlpha = 1; }
  }
  function caption(t) {
    const i = rows.findLastIndex((r) => t >= r[0].s - 0.04), r = rows[i];
    if (!r || t > Math.min(rows[i + 1]?.[0].s ?? 1e9, r.at(-1).e + 0.45)) return;
    c.font = `400 ${SIZE}px Limelight`;
    c.textAlign = 'left';
    row(c, r.map((w) => w.say), 540, 24).forEach(([w, x, l], n) => {
      const said = t >= r[n].s - 0.04, on = said && (n + 1 === r.length || t < r[n + 1].s - 0.04);
      c.save();
      c.fillStyle = on ? AMBER : said ? GLOW : '#8a6a48';
      if (on) { c.shadowColor = AMBER; c.shadowBlur = 16 * K; }
      c.fillText(w, x, BASE);
      if (on) for (let q = 6; q < l; q += 17) { c.beginPath(); c.arc(x + q, BASE + 26, 4.5, 0, TAU); c.fill(); }
      c.restore();
    });
  }
  function frame(t) {
    const i = Math.max(0, scenes.findLastIndex((s) => t >= s.from)), s = scenes[i], old = i && t < s.whole ? scenes[i - 1] : null, u = old ? clamp((t - s.from) / s.dur) : 1;
    c.setTransform(K, 0, 0, K, 0, 0);
    c.save();
    c.beginPath(); c.rect(0, 0, 1080, FLOOR); c.clip();
    c.drawImage(cloth(old ? old.light : s.light), 0, 0, 1080, 1920);
    if (old) { c.globalAlpha = ramp(u, 0.25, 0.75); c.drawImage(cloth(s.light), 0, 0, 1080, 1920); c.globalAlpha = 1; }
    // the flame of the lamp
    const g = c.createRadialGradient(540, 820, 20, 540, 820, 620);
    g.addColorStop(0, 'rgba(255,248,214,1)'); g.addColorStop(1, 'rgba(255,220,140,0)');
    c.globalAlpha = 0.16 + 0.12 * noise(t * 5, 3); c.fillStyle = g; c.fillRect(0, 0, 1080, FLOOR); c.globalAlpha = 1;
    if (!old) cast(s, t, 0);
    else if (s.how === 'lamp' || s.how === 'swing') u < 0.5 ? cast(old, t, u * 2, -1, s.how, s.dir) : cast(s, t, 2 - u * 2, 1, s.how, s.dir);
    else { cast(old, t, clamp(u * 1.25), -1, s.how, s.dir); cast(s, t, clamp(1.25 - u * 1.25), 1, s.how, s.dir); }
    c.restore();
    curtain(c, t, show.down(t), show.title);
    stage(c);
    crowd(c, t, show.mood);
    caption(t);
  }
  return { canvas, frame, scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })) };
}
