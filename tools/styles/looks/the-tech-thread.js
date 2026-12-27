// The Tech Thread: everything is embroidered. Satin stitch on grey felt, wires are real thread, the needle is always in frame.
import { shader, rng, row, layer, path, curve, TAU } from '../lib.js';

export const fonts = [['Overpass', 'overpass/files/overpass-latin-900-normal.woff2', 900]];
const INK = '#20222b', BLUE = '#2457e6', LIME = '#79c51c', ORANGE = '#ff6a1a', WHITE = '#fdfdfb', GREY = '#8d93a1', PINK = '#f23d7f';
const shade = (h, k) => `rgb(${[1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(h.slice(i, i + 2), 16) * k + (k > 1 ? 22 * (k - 1) * 4 : 0))))).join(',')})`;

/** Fills whatever draw() paints with rows of thread at `angle`. long = longest stitch, gap = distance between threads. */
function stitch(c, draw, ink, { angle = 0, gap = 6, long = 90, pad = true, under = false, seed = 1 } = {}) {
  const m = layer(1080, 1920), g = m.getContext('2d', { willReadFrequently: true });
  g.fillStyle = g.strokeStyle = '#000'; g.lineJoin = g.lineCap = 'round';
  draw(g);
  if (pad) { c.save(); c.shadowColor = 'rgba(30,32,42,.55)'; c.shadowBlur = 11; c.shadowOffsetX = 5; c.shadowOffsetY = 8; c.drawImage(m, 0, 0); c.restore(); }
  const d = g.getImageData(0, 0, 1080, 1920).data, on = (x, y) => x >= 0 && y >= 0 && x < 1080 && y < 1920 && d[((y | 0) * 1080 + (x | 0)) * 4 + 3] > 127;
  if (under) { const u = layer(1080, 1920), q = u.getContext('2d'); q.drawImage(m, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = shade(ink, 0.8); q.fillRect(0, 0, 1080, 1920); c.drawImage(u, 0, 0); }
  const C = Math.cos(angle), S = Math.sin(angle), r = rng(seed);
  c.lineCap = 'round';
  const thread = (a, b, v) => {
    const e = under ? 1.5 : -1.5;
    const at = (u) => [540 + u * C - v * S, 960 + u * S + v * C], k = 0.9 + 0.2 * r(), p = at(a + e), q = at(b - e);
    const line = (w, st, o = 0) => { c.strokeStyle = st; c.lineWidth = w; c.beginPath(); c.moveTo(p[0] - S * o, p[1] + C * o); c.lineTo(q[0] - S * o, q[1] + C * o); c.stroke(); };
    line(gap * 1.18, shade(ink, 0.55 * k)); line(gap * 0.82, shade(ink, k)); line(gap * 0.3, shade(ink, 1.28 * k), -gap * 0.16);
  };
  for (let v = -1200, j = 0; v < 1200; v += gap, j++) {
    let from = null;
    for (let u = -1200; u <= 1200; u += 2) {
      const x = 540 + u * C - v * S, y = 960 + u * S + v * C, hit = on(x, y);
      if (hit && from === null) from = u;
      if ((!hit || u >= 1200) && from !== null) {
        const n = Math.ceil((u - from) / long); let a = from;
        if (n < 2) thread(from, u, v);
        else { let b = from + long * (0.25 + 0.25 * (j % 4)); while (a < u) { b = Math.min(b, u); if (b - a > 3) thread(a + 1, b - 1, v); a = b; b += long; } }
        from = null;
      }
    }
  }
}
/** Rope stitch along a line. */
function rope(c, pts, w, ink, n = 20) {
  const p = curve(pts, n), at = []; let left = 0;
  for (let i = 1; i < p.length; i++) { const [a, b] = p[i - 1], [x, y] = p[i], l = Math.hypot(x - a, y - b); while (left < l) { at.push([a + ((x - a) * left) / l, b + ((y - b) * left) / l, (x - a) / l, (y - b) / l]); left += w * 0.42; } left -= l; }
  c.save(); c.lineCap = c.lineJoin = 'round'; c.shadowColor = 'rgba(30,32,42,.55)'; c.shadowBlur = 9; c.shadowOffsetX = 4; c.shadowOffsetY = 7; c.strokeStyle = shade(ink, 0.5); c.lineWidth = w; path(c, p); c.stroke(); c.restore();
  c.lineCap = 'round';
  for (const [x, y, u, v] of at) for (const [lw, k, o] of [[0.42, 0.62, 0], [0.32, 1, 0], [0.11, 1.35, -0.07]]) { c.strokeStyle = shade(ink, k); c.lineWidth = w * lw; c.beginPath(); c.moveTo(x - v * w * 0.42 - u * w * 0.3 + o * w * u, y + u * w * 0.42 - v * w * 0.3 + o * w * v); c.lineTo(x + v * w * 0.42 + u * w * 0.3 + o * w * u, y - u * w * 0.42 + v * w * 0.3 + o * w * v); c.stroke(); }
}
const round = (x, y, w, h, r) => (g) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
const words = (s, x, y, size, align = 'center') => (g) => { g.font = `900 ${size}px Overpass`; g.textAlign = align; g.lineWidth = size * 0.03; g.fillText(s, x, y); g.strokeText(s, x, y); };

export async function build(W, H) {
  const felt = shader(W, H, `
    float n=fbm(p*.012), a=vn(p*vec2(.9,.12)+fbm(p*.03)*9.), b=vn(p*vec2(.11,.95)+fbm(p*.04+7.)*9.), f=vn(p*.55);
    col=mix(hex(0xc3c8d1),hex(0xd6dae1),n*1.3); col*=.80+.13*a+.13*b+.06*f; col*=1.-.24*smoothstep(560.,1250.,length(p-vec2(480.,820.)));`);
  const art = layer(1080, 1920), g = art.getContext('2d');
  stitch(g, words('WHY DOES IT', 540, 232, 124), INK, { angle: 1.2, gap: 4.4, long: 70, under: true });
  stitch(g, words('STOP AT 80%?', 540, 368, 134), BLUE, { angle: 1.2, gap: 4.4, long: 70, under: true, seed: 2 });
  // phone: case, screen, camera, battery filled to 80
  stitch(g, round(262, 474, 470, 842, 78), INK, { angle: 0, gap: 7, long: 74, seed: 3 });
  stitch(g, round(292, 506, 410, 778, 52), WHITE, { angle: Math.PI / 2, gap: 7, long: 96, pad: false, seed: 4 });
  stitch(g, round(430, 528, 134, 34, 17), INK, { angle: Math.PI / 2, gap: 5, pad: false });
  const cell = (inset, top = 0) => round(372 + inset, 640 + inset + top, 250 - 2 * inset, 540 - 2 * inset - top, 40 - inset * 0.7);
  stitch(g, round(446, 604, 102, 40, 12), INK, { angle: Math.PI / 2, gap: 6 });
  stitch(g, cell(0), INK, { angle: 0.5, gap: 6, long: 60, seed: 5 });
  stitch(g, cell(20), '#e4e6ea', { angle: 0, gap: 6, long: 80, pad: false, seed: 6 });
  stitch(g, (q) => { cell(20)(q); q.globalCompositeOperation = 'destination-in'; q.fillRect(0, 760, 1080, 900); }, LIME, { angle: -0.6, gap: 6, long: 66, pad: false, seed: 7 });
  stitch(g, (q) => { q.lineWidth = 13; q.beginPath(); q.moveTo(392, 758); q.lineTo(602, 758); q.stroke(); }, ORANGE, { angle: Math.PI / 2, gap: 5, pad: false });
  stitch(g, (q) => { path(q, [[522, 806], [430, 976], [490, 976], [462, 1112], [566, 920], [502, 920], [548, 806]], true); q.fill(); }, WHITE, { angle: 0.1, gap: 5, long: 80, seed: 8 });
  // plug and cable: the cable leaves the phone as one thread and ends in the needle
  stitch(g, round(450, 1300, 94, 40, 8), GREY, { angle: Math.PI / 2, gap: 5 });
  stitch(g, round(432, 1334, 130, 30, 10), ORANGE, { angle: Math.PI / 2, gap: 5, seed: 9 });
  const cable = [[497, 1520], [500, 1640], [420, 1740], [250, 1770], [170, 1690], [240, 1610], [390, 1650], [560, 1760], [740, 1780], [880, 1680], [920, 1480], [880, 1300], [812, 1120], [850, 940], [890, 800]];
  // small parts sewn around it: a chip and its traces
  for (let i = 0; i < 4; i++) { rope(g, [[60 + i * 30, 1150], [60 + i * 30, 1000 - i * 10], [80 + i * 26, 940]], 11, [PINK, BLUE, PINK, BLUE][i], 14); }
  stitch(g, round(44, 780, 150, 150, 14), BLUE, { angle: 0.78, gap: 6, long: 50, seed: 10 });
  stitch(g, round(78, 814, 82, 82, 8), WHITE, { angle: -0.78, gap: 5, long: 40, pad: false, seed: 11 });
  for (let i = 0; i < 4; i++) stitch(g, round(56 + i * 34, 756, 16, 26, 3), INK, { gap: 4, pad: false });
  rope(g, [[497, 1364], [497, 1520]], 24, ORANGE);
  rope(g, cable, 24, ORANGE);
  // caption, sewn on a patch
  stitch(g, round(86, 1382, 908, 116, 26), INK, { angle: 0, gap: 6, long: 84, seed: 12 });
  g.font = '900 62px Overpass'; g.textAlign = 'left';
  for (const [s, x] of row(g, ['the', 'last', '20', 'hurts', 'most'], 540, 24)) { stitch(g, words(s, x, 1463, 62, 'left'), s === '20' ? LIME : WHITE, { angle: 1.2, gap: 3.4, long: 60, pad: false, under: true }); g.font = '900 62px Overpass'; }
  g.setLineDash([20, 10]); g.lineWidth = 5; g.strokeStyle = ORANGE; g.beginPath(); g.roundRect(97, 1393, 886, 94, 18); g.stroke(); g.setLineDash([]);
  // needle
  g.save(); g.translate(890, 800); g.rotate(0.32); g.shadowColor = 'rgba(30,32,42,.6)'; g.shadowBlur = 14; g.shadowOffsetX = 12; g.shadowOffsetY = 20;
  const st = g.createLinearGradient(-13, 0, 13, 0); st.addColorStop(0, '#7d8594'); st.addColorStop(0.4, '#ffffff'); st.addColorStop(1, '#565d6c'); g.fillStyle = st;
  g.beginPath(); g.moveTo(-12, 20); g.quadraticCurveTo(0, 44, 12, 20); g.lineTo(9, -60); g.lineTo(0, -372); g.lineTo(-9, -60); g.closePath(); g.fill();
  g.shadowColor = 'transparent'; g.fillStyle = '#4b5160'; g.beginPath(); g.ellipse(0, -2, 4.5, 23, 0, 0, TAU); g.fill(); g.restore();
  rope(g, [[868, 850], [880, 815], [892, 800]], 14, ORANGE, 8);
  return (c) => { c.drawImage(felt(0), 0, 0, 1080, 1920); c.drawImage(art, 0, 0); };
}
