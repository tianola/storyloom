// The Buried File: a case folder. Black and white cut-outs printed in halftone, torn paper, typewriter, red wax pencil.
import { shader, rng, noise, row, layer, path, curve, TAU } from '../lib.js';

export const fonts = [['Anton', 'anton/files/anton-latin-400-normal.woff2'], ['Special Elite', 'special-elite/files/special-elite-latin-400-normal.woff2']];
const RED = '#d3231c', INK = '#15130f', PAPER = '#efeade';

/** Prints a grey drawing as halftone dots and cuts it out with a white margin. draw(g) paints greys on alpha. */
function cutout(w, h, draw, { cell = 7, margin = 11, seed = 1 } = {}) {
  const src = layer(w, h), g = src.getContext('2d');
  draw(g);
  const d = g.getImageData(0, 0, w, h).data, print = layer(w, h), q = print.getContext('2d'), a = 0.6;
  q.fillStyle = PAPER; q.fillRect(0, 0, w, h); q.fillStyle = INK;
  for (let j = -w; j < h + w; j += cell) for (let i = -h; i < w + h; i += cell) {
    const x = i * Math.cos(a) - j * Math.sin(a), y = i * Math.sin(a) + j * Math.cos(a), X = Math.round(x), Y = Math.round(y);
    if (X < 0 || Y < 0 || X >= w || Y >= h) continue;
    const k = 1 - d[(Y * w + X) * 4] / 255, r = cell * 0.75 * Math.sqrt(k);
    if (r > 0.7) { q.beginPath(); q.arc(x, y, r, 0, TAU); q.fill(); }
  }
  const out = layer(w, h), o = out.getContext('2d');
  o.globalCompositeOperation = 'source-over';
  const r = rng(seed), n = 26;
  for (let i = 0; i < n; i++) { const m = margin * (0.75 + 0.5 * r()); o.drawImage(src, m * Math.cos((i / n) * TAU), m * Math.sin((i / n) * TAU)); }
  o.globalCompositeOperation = 'source-in'; o.fillStyle = '#fbf8f0'; o.fillRect(0, 0, w, h);
  const inside = layer(w, h), s = inside.getContext('2d');
  s.drawImage(src, 0, 0); s.globalCompositeOperation = 'source-in'; s.drawImage(print, 0, 0);
  o.globalCompositeOperation = 'source-over'; o.drawImage(inside, 0, 0);
  return out;
}
const lay = (c, cv, x, y, a = 0, k = 1, lift = 16) => { c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); c.shadowColor = 'rgba(12,14,6,.62)'; c.shadowBlur = lift; c.shadowOffsetX = lift * 0.5; c.shadowOffsetY = lift * 0.75; c.drawImage(cv, -cv.width / 2, -cv.height / 2); c.restore(); };

function ship(g) {
  const grad = (x0, y0, x1, y1, ...s) => { const q = g.createLinearGradient(x0, y0, x1, y1); s.forEach((v, i) => q.addColorStop(i / (s.length - 1), `rgb(${v},${v},${v})`)); return q; };
  const line = (a, b, w, v) => { g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = w; g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); };
  // masts, yards, furled sails, rigging
  for (const [x, top] of [[230, 70], [470, 30], [700, 80]]) {
    line([x, 440], [x, top], 11, 40);
    for (const [y, w] of [[top + 60, 74], [top + 135, 104], [top + 225, 128]]) { line([x - w, y], [x + w, y], 8, 35); g.fillStyle = grad(0, y, 0, y + 26, 235, 150, 60); g.beginPath(); g.ellipse(x, y + 11, w * 0.88, 13, 0, 0, TAU); g.fill(); }
    for (let i = -3; i <= 3; i++) if (i) line([x + i * 34, 442], [x + i * 3, top + 40], 3.2, 60);
  }
  line([700, 80], [470, 30], 3, 60); line([470, 30], [230, 70], 3, 60); line([230, 70], [36, 398], 3, 60); line([230, 160], [36, 398], 3, 60); line([700, 80], [842, 420], 3, 60); line([60, 436], [-6, 392], 12, 40);
  // funnel, smoke, paddle wheel, hull
  g.fillStyle = grad(330, 0, 392, 0, 40, 130, 25); g.fillRect(330, 220, 60, 220);
  for (const [x, y, r, v] of [[366, 196, 34, 70], [412, 160, 46, 95], [476, 128, 56, 130], [560, 110, 60, 165], [650, 104, 54, 195]]) { const q = g.createRadialGradient(x - r / 3, y - r / 3, 4, x, y, r); q.addColorStop(0, `rgb(${v + 50},${v + 50},${v + 50})`); q.addColorStop(1, `rgb(${v - 10},${v - 10},${v - 10})`); g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }
  g.fillStyle = grad(0, 420, 0, 590, 150, 60, 22, 10);
  path(g, curve([[34, 410], [170, 440], [450, 446], [720, 436], [858, 404], [838, 500], [800, 590], [480, 596], [150, 590], [84, 520]], 10, true), true); g.fill();
  line([60, 452], [846, 446], 7, 225);
  for (let x = 130; x < 800; x += 46) { g.fillStyle = 'rgb(230,230,230)'; g.fillRect(x, 474, 20, 15); }
  g.fillStyle = 'rgb(70,70,70)'; g.beginPath(); g.arc(450, 520, 98, Math.PI, 0); g.fill();
  for (let i = 0; i < 16; i++) line([450, 520], [450 + 92 * Math.cos((i / 16) * TAU), 520 + 78 * Math.sin((i / 16) * TAU)], 6, 215);
  g.strokeStyle = 'rgb(240,240,240)'; g.lineWidth = 9; g.beginPath(); g.arc(450, 520, 95, Math.PI, 0); g.stroke();
}
function hand(g) {
  // a telegraph key seen from the side
  const m = (x, y, w, h, a, b) => { const q = g.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, `rgb(${a},${a},${a})`); q.addColorStop(1, `rgb(${b},${b},${b})`); g.fillStyle = q; g.beginPath(); g.roundRect(x, y, w, h, 9); g.fill(); };
  m(30, 236, 520, 58, 120, 30); m(50, 212, 480, 28, 210, 110); m(250, 120, 44, 96, 230, 90); m(330, 150, 30, 66, 200, 70);
  g.save(); g.translate(272, 146); g.rotate(-0.07); m(-190, -12, 420, 24, 245, 120); m(-222, -66, 76, 42, 60, 12); m(-196, -30, 24, 30, 150, 60); m(196, -26, 40, 52, 220, 80); g.restore();
  m(74, 176, 30, 40, 235, 130);
}

export async function build(W, H) {
  const folder = shader(W, H, `
    float n=fbm(p*.006), f=fbm(p*vec2(.25,.018)+3.), g=fbm(p*vec2(.02,.3));
    col=mix(hex(0x5f6a3c),hex(0x7a8450),n*1.2)*(.90+.12*f+.08*g);
    col*=1.-.25*smoothstep(.60,.76,fbm(p*.011+40.));
    float y=p.y-1590.-6.*sin(p.x*.004); col*=1.-.32*exp(-abs(y)/5.); col+=.05*exp(-abs(y-8.)/4.);
    col+=(h21(p)-.5)*.045; col*=1.-.42*smoothstep(520.,1230.,length(p-vec2(540.,900.)));`);
  const boat = cutout(880, 640, ship, { seed: 3 }), key = cutout(580, 330, hand, { seed: 5, cell: 6 });
  const sea = (seed, v) => cutout(1240, 300, (g) => {
    const top = []; for (let x = 0; x <= 1240; x += 20) top.push([x, 60 + 22 * Math.sin(x / 74 + seed) + 14 * noise(x / 30, seed)]);
    path(g, [...top, [1240, 300], [0, 300]], true); g.fillStyle = `rgb(${v},${v},${v})`; g.fill(); g.save(); g.clip();
    for (let j = 0; j < 9; j++) { g.strokeStyle = `rgb(${v + 70 - j * 6},${v + 70 - j * 6},${v + 70 - j * 6})`; g.lineWidth = 9 - j * 0.5; g.beginPath(); for (let x = 0; x <= 1240; x += 14) g[x ? 'lineTo' : 'moveTo'](x, 82 + j * 26 + 20 * Math.sin(x / 74 + seed + j * 0.5) + 10 * noise(x / 26, j + seed)); g.stroke(); }
    g.restore();
  }, { seed, cell: 8, margin: 13 });
  const seas = [sea(1, 120), sea(4, 80), sea(7, 40)];
  return (c, t) => {
    c.drawImage(folder(0), 0, 0, 1080, 1920);
    letter(c);
    lay(c, seas[0], 540, 1118, -0.012);
    lay(c, boat, 560, 905, 0.035 + 0.015 * Math.sin(t * 2), 1.06, 22);
    lay(c, seas[1], 520, 1238, 0.02);
    cable(c);
    lay(c, seas[2], 560, 1368, -0.02);
    lay(c, key, 716, 1688, -0.09, 1.08, 22);
    strip(c, 'THE CABLE THAT', 540, 205, -0.022, 112, PAPER, INK);
    strip(c, 'DIED IN 3 WEEKS', 548, 352, 0.014, 128, RED, '#fff');
    // the wax pencil
    pencil(c, curve([[212, 740], [420, 640], [700, 640], [930, 760], [960, 950], [800, 1090], [480, 1120], [210, 1040], [130, 880], [200, 720], [330, 650]], 24), 13);
    // typewritten caption
    c.font = '400 66px "Special Elite"';
    c.textAlign = 'left';
    const words = row(c, ['by', 'September', 'it', 'was', 'dead'], 540, 20), a = words[0][1] - 36, w = words.at(-1)[1] + words.at(-1)[2] + 36 - a;
    c.save(); c.shadowColor = 'rgba(12,14,6,.6)'; c.shadowBlur = 14; c.shadowOffsetY = 9; c.shadowOffsetX = 5; torn(c, a, 1386, w, 100, 8, '#fbf8f0'); c.restore();
    c.fillStyle = INK;
    for (const [s, x] of words) c.fillText(s, x, 1460);
    const [, x, l] = words.at(-1);
    c.globalCompositeOperation = 'multiply';
    pencil(c, [[x - 6, 1474], [x + l / 2, 1479], [x + l + 10, 1470]], 10);
    c.globalCompositeOperation = 'source-over';
  };
}
function letter(c) {
  c.save(); c.translate(235, 1640); c.rotate(-0.13);
  c.save(); c.shadowColor = 'rgba(12,14,6,.6)'; c.shadowBlur = 20; c.shadowOffsetY = 12; torn(c, -250, -210, 560, 560, 5, '#d9cda6'); c.restore();
  c.fillStyle = '#4a4128'; c.font = '400 38px "Special Elite"'; c.textAlign = 'left';
  ['ATLANTIC TELEGRAPH', '16 August 1858'].forEach((s, i) => c.fillText(s, -205, -130 + i * 54));
  c.strokeStyle = 'rgba(74,65,40,.45)'; c.lineWidth = 3;
  for (let i = 0; i < 7; i++) { c.beginPath(); c.moveTo(-205, -30 + i * 44); c.lineTo(240, -30 + i * 44); c.stroke(); }
  c.restore();
}
function torn(c, x, y, w, h, rough, fill) {
  const p = [], s = 12, j = (i, k) => rough * noise(i / 17 + k * 9, y / 13 + k);
  for (let i = 0; i <= w; i += s) p.push([x + i, y + j(i, 1)]);
  for (let i = 0; i <= h; i += s) p.push([x + w + j(i, 2), y + i]);
  for (let i = w; i >= 0; i -= s) p.push([x + i, y + h + j(i, 3)]);
  for (let i = h; i >= 0; i -= s) p.push([x + j(i, 4), y + i]);
  path(c, p, true); c.fillStyle = fill; c.fill();
}
function strip(c, s, x, y, a, size, paper, ink) {
  c.save(); c.translate(x, y); c.rotate(a); c.font = `400 ${size}px Anton`; c.textAlign = 'center';
  const w = c.measureText(s).width + 56;
  c.save(); c.shadowColor = 'rgba(12,14,6,.62)'; c.shadowBlur = 16; c.shadowOffsetY = 11; c.shadowOffsetX = 6; c.fillStyle = paper;
  path(c, [[-w / 2, -size * 0.62 + 4], [w / 2 - 7, -size * 0.62 - 5], [w / 2, size * 0.62], [-w / 2 + 9, size * 0.62 + 6]], true); c.fill(); c.restore();
  c.fillStyle = ink; c.fillText(s, 0, size * 0.42); c.restore();
}
function pencil(c, pts, w) {
  const r = rng(12);
  c.lineCap = 'round';
  for (let k = 0; k < 3; k++) for (let i = 1; i < pts.length; i++) {
    c.strokeStyle = RED; c.globalAlpha = 0.5 + 0.35 * r(); c.lineWidth = w * (0.55 + 0.5 * r());
    const o = () => (r() - 0.5) * w * 0.5; c.beginPath(); c.moveTo(pts[i - 1][0] + o(), pts[i - 1][1] + o()); c.lineTo(pts[i][0] + o(), pts[i][1] + o()); c.stroke();
  }
  c.globalAlpha = 1;
}
/** The cable goes over the stern and is cut. */
function cable(c) {
  const p = curve([[965, 1000], [1010, 1080], [985, 1180], [860, 1262], [690, 1290], [560, 1262]], 24);
  c.save(); c.shadowColor = 'rgba(12,14,6,.6)'; c.shadowBlur = 10; c.shadowOffsetY = 7; c.lineCap = 'butt'; c.lineJoin = 'round';
  c.strokeStyle = '#fbf8f0'; c.lineWidth = 40; path(c, p); c.stroke(); c.restore();
  c.strokeStyle = INK; c.lineWidth = 27; path(c, p); c.stroke();
  for (let i = 2; i < p.length - 2; i += 3) { const [x, y] = p[i], [a, b] = p[i + 2], d = Math.hypot(a - x, b - y), u = (a - x) / d, v = (b - y) / d; c.strokeStyle = '#a9a294'; c.lineWidth = 4; c.beginPath(); c.moveTo(x - v * 12, y + u * 12); c.lineTo(x + v * 12 + u * 14, y - u * 12 + v * 14); c.stroke(); }
}
