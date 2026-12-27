// Creature Mechanics: scratchboard. A black-green board, every light a scratched line. Amber marks the part that does the job.
import { shader, noise, row, say, curve, path, TAU } from '../lib.js';

export const fonts = [['Vollkorn', 'vollkorn/files/vollkorn-latin-900-normal.woff2', 900]];
const BOARD = '#0b1f1a', CUT = '#e9f2dc', DIM = '#8fb39c', AMBER = '#ffa51f';

/** One scratch: thin, thick, thin. */
function cut(c, pts, w, ink = CUT) {
  c.strokeStyle = ink; c.lineCap = 'round';
  const n = pts.length - 1;
  for (let i = 0; i < n; i++) { c.lineWidth = Math.max(0.7, w * Math.sin(Math.PI * Math.min(1, (i + 0.6) / n)) ** 0.7); c.beginPath(); c.moveTo(...pts[i]); c.lineTo(...pts[i + 1]); c.stroke(); }
}
/** A feather from (x, y) along angle a. bars darken the vane, comb puts the amber fringe on the leading edge. */
function feather(c, x, y, a, len, wide, { bars = 0, step = 7, lead = 1, comb = false, ink = CUT } = {}) {
  c.save(); c.translate(x, y); c.rotate(a);
  const half = (u, s) => wide * (s === lead ? 0.36 : 0.64) * Math.min(1, (u * 5.5) ** 0.6) * Math.sqrt(Math.max(0, 1 - u ** 7)), edge = (s) => Array.from({ length: 25 }, (_, i) => [len * (i / 24), s * half(i / 24, s)]);
  const shape = [...edge(1), ...edge(-1).reverse()];
  c.fillStyle = BOARD; path(c, shape, true); c.shadowColor = '#020806'; c.shadowBlur = 14; c.fill(); c.shadowBlur = 0;
  for (const s of [1, -1])
    for (let d = len * 0.05; d < len * 0.985; d += step) {
      const u = d / len, h = half(u, s), dark = bars && Math.sin(u * bars * TAU + 0.6) > 0.35, sweep = Math.min(len * 0.985 - d, h * 0.8);
      if (h < 2) continue;
      const shade = s === lead ? 1 : 0.72, n = 5, p = [];
      for (let i = 0; i <= n; i++) { const v = i / n; p.push([d + sweep * v ** 1.3, s * half(Math.min(1, (d + sweep * v ** 1.3) / len), s) * v * 0.97]); }
      cut(c, p, step * (dark ? 0.16 : 0.52) * shade, dark ? DIM : ink);
    }
  c.strokeStyle = BOARD; c.lineWidth = 7; c.beginPath(); c.moveTo(0, 0); c.lineTo(len * 0.96, 0); c.stroke();
  cut(c, [[0, 0], [len * 0.3, 0], [len * 0.6, 0], [len * 0.97, 0]], 3.6);
  c.strokeStyle = ink; c.lineWidth = 1.8; path(c, edge(-lead)); c.stroke();
  if (comb) for (let d = len * 0.1; d < len * 0.97; d += 8) { const q = lead * half(d / len, lead); cut(c, [[d, q], [d + 7, q + lead * 9], [d + 17, q + lead * 15]], 4, AMBER); }
  c.restore();
}

export async function build(W, H) {
  const board = shader(W, H, `col=mix(hex(0x0b1f1a),hex(0x14332a),smoothstep(980.,150.,length((p-vec2(540.,900.))*vec2(1.,.8)))); col*=.9+.2*fbm(p*vec2(.004,.05)); col+=(h21(p)-.5)*.02;`);
  return (c, t) => {
    c.drawImage(board(0), 0, 0, 1080, 1920);
    // the air it cuts through, broken into small quiet curls
    for (let i = 0; i < 52; i++) { const x = 30 + ((i * 197) % 1040), y = 470 + ((i * 311) % 1330), l = 24 + 20 * noise(i, 2); cut(c, Array.from({ length: 9 }, (_, k) => [x + 8 * Math.sin(k * 0.9 + i), y + k * l * 0.3]), 2.2, '#4c7564'); }
    const flap = 0.05 * Math.sin(t * 5);
    for (const s of [-1, 1]) { c.save(); c.translate(540, 0); c.scale(s, 1); wing(c, flap); c.restore(); }
    tail(c); body(c); face(c, t);
    lens(c);
    c.textAlign = 'center'; c.font = '900 116px Vollkorn'; c.letterSpacing = '-1px';
    for (const [s, y, ink] of [['Why can’t you', 226, CUT], ['hear an owl?', 346, AMBER]]) { c.lineWidth = 26; c.lineJoin = 'round'; c.strokeStyle = BOARD; c.strokeText(s, 540, y); c.fillStyle = ink; say(c, s, 540, y); }
    c.font = '900 76px Vollkorn'; c.textAlign = 'left';
    for (const [s, x, l] of row(c, ['its', 'feathers', 'have', 'a', 'comb'], 540, 20)) {
      c.lineWidth = 30; c.strokeStyle = BOARD; c.strokeText(s, x, 1460); c.fillStyle = s === 'comb' ? AMBER : CUT; c.fillText(s, x, 1460);
      if (s === 'comb') for (let i = 0; i < l; i += 11) cut(c, [[x + i, 1476], [x + i + 2, 1486], [x + i + 7, 1494]], 5, AMBER);
    }
  };
}
/** The right wing, held up and forward. Drawn from the longest feathers to the smallest. */
function wing(c, flap) {
  c.save(); c.translate(110, 900); c.rotate(flap); c.translate(-110, -900);
  const arm = curve([[92, 905], [200, 800], [330, 700], [432, 610], [470, 566]], 12), on = (u) => arm[Math.round(u * (arm.length - 1))];
  const fan = [];
  for (let i = 0; i < 10; i++) { const u = i / 9; fan.push([on(1 - u * 0.28), -0.98 + 1.72 * u ** 0.86, 470 - 60 * Math.abs(u - 0.35) - 50 * u, 92, i]); }
  for (let i = 0; i < 9; i++) { const u = i / 8; fan.push([on(0.72 - u * 0.68), 0.84 + 0.62 * u, 385 - 70 * u, 100, 10 + i]); }
  for (const [[x, y], a, l, w, i] of fan.slice().reverse()) feather(c, x, y, a, l, w, { bars: 4.5, step: 6.5, lead: -1, comb: i === 0 });
  for (const [n, l, w, back] of [[17, 190, 62, 0], [19, 118, 50, 4], [22, 70, 38, 10]])
    for (let i = n; i >= 0; i--) { const u = i / n, [x, y] = on(u); feather(c, x - back * 0.3, y - back, 1.45 - 2.15 * u ** 1.5, l * (0.86 + 0.3 * u), w, { bars: l > 150 ? 2 : 0, step: 5.5, lead: -1 }); }
  c.restore();
}
function tail(c) { for (const i of [-3, 3, -2, 2, -1, 1, 0]) feather(c, 540 + i * 18, 1165, Math.PI / 2 - i * 0.15, 235, 84, { bars: 3.5, step: 6.5 }); }
function body(c) {
  c.fillStyle = BOARD; c.beginPath(); c.ellipse(540, 1035, 146, 215, 0, 0, TAU); c.fill();
  for (let j = 11; j >= 0; j--) { const y = 865 + j * 30, w = 148 * Math.sqrt(Math.max(0.05, 1 - ((y - 1000) / 235) ** 2)), n = Math.max(2, Math.round(w / 17)); for (let i = 0; i <= n; i++) { const u = (i + (j % 2) / 2) / n * 2 - 1; if (Math.abs(u) <= 1) feather(c, 540 + u * w, y, Math.PI / 2 - u * 0.5, 62, 37, { step: 4.6 }); } }
  for (const s of [-1, 1]) for (let k = -1; k <= 1; k++) { const x = 540 + s * 62 + k * 23; cut(c, curve([[540 + s * 58, 1205], [x, 1250], [x + k * 9, 1292], [x + k * 2, 1326]], 6), 15); cut(c, curve([[x + k * 9, 1290], [x + k * 9, 1318], [x - s * 4, 1342]], 5), 9, AMBER); }
}
function face(c, t) {
  const X = 540, Y = 800, R = (a) => { const v = Math.sin(a), h = Math.cos(a); return [158 * h * (1 + 0.05 * Math.cos(4 * a)), 150 * v * (v < 0 ? 1 - 0.25 * Math.exp(-((h / 0.23) ** 2)) : 1 + 0.10 * (1 - Math.abs(h)))]; };
  c.fillStyle = BOARD; path(c, Array.from({ length: 90 }, (_, i) => { const [x, y] = R((i / 90) * TAU); return [X + x * 1.17, Y + y * 1.15]; }), true); c.fill();
  for (let i = 0; i < 116; i++) { const a = (i / 116) * TAU, [x, y] = R(a); cut(c, [1.0, 1.05, 1.1, 1.16].map((k) => [X + x * k, Y + y * k]), i % 2 ? 6 : 3.4); }
  // two bowls that gather sound: scratches run out from each eye
  for (const s of [-1, 1]) for (let i = 0; i < 92; i++) {
    const a = (i / 92) * TAU, ex = X + s * 66, ey = Y - 12, p = [];
    for (let k = 0; k <= 7; k++) { const r = 47 + k * 16, x = ex + r * Math.cos(a), y = ey + r * Math.sin(a) * 1.03, [bx, by] = R(Math.atan2((y - Y) / 150, (x - X) / 158)); if ((x - X) * s < 5 || Math.hypot(x - X, y - Y) > Math.hypot(bx, by) * 0.96) break; p.push([x, y]); }
    if (p.length > 1) cut(c, p, i % 2 ? 4.2 : 2.4);
  }
  for (const s of [-1, 1]) {
    const ex = X + s * 66, ey = Y - 12;
    c.fillStyle = BOARD; c.beginPath(); c.arc(ex, ey, 47, 0, TAU); c.fill(); c.fillStyle = AMBER; c.beginPath(); c.arc(ex, ey, 38, 0, TAU); c.fill();
    for (let i = 0; i < 30; i++) { const a = (i / 30) * TAU; c.strokeStyle = '#a85f00'; c.lineWidth = 2; c.beginPath(); c.moveTo(ex + 25 * Math.cos(a), ey + 25 * Math.sin(a)); c.lineTo(ex + 36 * Math.cos(a), ey + 36 * Math.sin(a)); c.stroke(); }
    c.fillStyle = '#050d0a'; c.beginPath(); c.arc(ex, ey, 25, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(ex - 9, ey - 10, 7, 0, TAU); c.fill();
  }
  c.fillStyle = CUT; path(c, curve([[X, Y - 4], [X + 19, Y + 34], [X + 5, Y + 82], [X, Y + 90], [X - 5, Y + 82], [X - 19, Y + 34]], 8, true), true); c.fill();
  for (let i = 0; i < 6; i++) { c.strokeStyle = BOARD; c.lineWidth = 2.6; c.beginPath(); c.moveTo(X + 3 + i * 0.5, Y + 16 + i * 11); c.lineTo(X + 17 - i * 1.6, Y + 26 + i * 10); c.stroke(); }
}
/** The working part, enlarged: the comb on the first feather. */
function lens(c) {
  const X = 805, Y = 1690, R = 178;
  c.strokeStyle = AMBER; c.lineWidth = 4; c.setLineDash([3, 13]); c.lineCap = 'round'; c.beginPath(); c.moveTo(1046, 470); c.quadraticCurveTo(1075, 1180, X + 105, Y - 146); c.stroke(); c.setLineDash([]);
  c.save(); c.beginPath(); c.arc(X, Y, R, 0, TAU); c.fillStyle = '#071511'; c.fill(); c.clip();
  c.translate(X, Y); c.rotate(-0.35);
  for (let i = -12; i < 14; i++) cut(c, curve([[i * 22 - 60, 210], [i * 22 - 20, 90], [i * 22, 34]], 6), 12);
  cut(c, [[-240, 30], [-100, 26], [100, 26], [240, 30]], 20);
  for (let i = -11; i < 13; i++) cut(c, curve([[i * 21, 14], [i * 21 + 5, -50], [i * 21 + 34, -112 - 10 * noise(i, 3)]], 7), 11, AMBER);
  c.restore();
  c.strokeStyle = CUT; c.lineWidth = 7; c.beginPath(); c.arc(X, Y, R, 0, TAU); c.stroke();
  for (let i = 0; i < 80; i++) { const a = (i / 80) * TAU; cut(c, [[X + (R + 9) * Math.cos(a), Y + (R + 9) * Math.sin(a)], [X + (R + 17) * Math.cos(a), Y + (R + 17) * Math.sin(a)], [X + (R + 25) * Math.cos(a), Y + (R + 25) * Math.sin(a)]], 4); }
}
