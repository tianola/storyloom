// ClippinEvrythinggg: loud comic panel. Thick ink, flat colour, printing dots, words that shout.
import { TAU, rng, row, path, curve } from '../lib.js';

export const fonts = [['Bangers', 'bangers/files/bangers-latin-400-normal.woff2']];
const INK = '#120a1e', PINK = '#ff3d8b', CYAN = '#22d3ee', WHITE = '#fff', SKIN = '#ffc79c', YELLOW = '#ffe600', RED = '#ff2a2a';

export async function build() {
  return (c, t) => {
    c.lineJoin = c.lineCap = 'round';
    c.fillStyle = CYAN;
    c.fillRect(0, 0, 1080, 1920);
    // burst
    const X = 540, Y = 1060;
    c.fillStyle = WHITE;
    for (let i = 0; i < 22; i++) {
      const a = (i / 22) * TAU + 0.05 * Math.sin(t);
      path(c, [[X, Y], [X + 1700 * Math.cos(a), Y + 1700 * Math.sin(a)], [X + 1700 * Math.cos(a + 0.13), Y + 1700 * Math.sin(a + 0.13)]], true);
      c.fill();
    }
    dots(c, X, Y, 26, '#0b8fd6', (d) => 0.62 * Math.max(0, Math.min(1, (d - 380) / 700)));
    c.save();
    c.translate(0, -78);
    man(c, t);
    c.restore();
    // title, stacked and tilted
    c.save();
    c.translate(540, 260);
    c.rotate(-0.055);
    c.textAlign = 'center';
    shout(c, 'He forgot the', 0, -20, 142, WHITE);
    shout(c, 'mic was on', 0, 145, 186, YELLOW);
    c.restore();
    bubble(c);
    c.font = '400 92px Bangers';
    c.textAlign = 'left';
    for (const [w, x] of row(c, ['forty', 'thousand', 'people'], 540, 24)) shout(c, w, x, 1462, 92, w === 'thousand' ? YELLOW : WHITE, 8);
  };
}
function shout(c, s, x, y, size, fill, drop = 14) {
  c.font = `400 ${size}px Bangers`;
  c.lineWidth = size * 0.19;
  c.strokeStyle = INK;
  for (let i = drop; i >= 0; i -= 2) c.strokeText(s, x + i, y + i);
  c.fillStyle = fill;
  c.fillText(s, x, y);
}
function dots(c, X, Y, step, ink, size, clip) {
  c.save();
  if (clip) c.clip(clip);
  c.fillStyle = ink;
  for (let j = 0; j * step * 0.5 < 1960; j++)
    for (let i = 0; i * step < 1110; i++) {
      const x = i * step + (j % 2 ? step / 2 : 0), y = j * step * 0.5, r = size(Math.hypot(x - X, y - Y), x, y) * step * 0.5;
      if (r > 0.8) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
    }
  c.restore();
}
function man(c, t) {
  const ink = (w = 15) => { c.strokeStyle = INK; c.lineWidth = w; c.stroke(); };
  const shape = (pts, fill, w, n = 14) => { const p = new Path2D(); curve(pts, n, true).forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y))); p.closePath(); c.fillStyle = fill; c.fill(p); if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(p); } return p; };
  // hoodie
  const hood = shape([[40, 2060], [90, 1700], [230, 1560], [390, 1500], [540, 1520], [700, 1500], [860, 1560], [1000, 1700], [1050, 2060], [540, 2140]], PINK, 18);
  dots(c, 540, 1500, 22, '#c4125f', (d, x) => (x > 620 ? 0.75 : 0) * Math.min(1, (x - 600) / 330), hood);
  shape([[345, 1530], [440, 1480], [640, 1480], [735, 1530], [660, 1640], [540, 1680], [420, 1640]], '#c4125f', 14);
  shape([[430, 1380], [650, 1380], [645, 1570], [540, 1620], [435, 1570]], '#f0a676', 14);
  c.strokeStyle = WHITE; c.lineWidth = 14;
  for (const x of [450, 630]) { c.beginPath(); c.moveTo(x, 1660); c.lineTo(x - 6, 1880); c.stroke(); }
  // ears, head
  for (const s of [-1, 1]) shape([[540 + s * 235, 1010], [540 + s * 300, 1000], [540 + s * 305, 1090], [540 + s * 245, 1130]], SKIN, 14);
  const head = shape([[310, 900], [400, 740], [540, 705], [680, 740], [770, 900], [775, 1080], [745, 1270], [660, 1440], [540, 1490], [420, 1440], [335, 1270], [305, 1080]], SKIN, 18);
  dots(c, 0, 0, 20, '#ff8f6b', (d, x, y) => Math.max(0, Math.min(0.72, (x - 610) / 210)), head);
  // hair
  shape([[290, 960], [262, 800], [330, 690], [300, 640], [420, 650], [470, 590], [560, 640], [660, 585], [700, 655], [800, 660], [790, 750], [830, 830], [785, 970], [745, 870], [660, 835], [560, 860], [470, 815], [390, 865], [330, 870]], '#4b2412', 18, 6);
  c.strokeStyle = '#8c4a22'; c.lineWidth = 12;
  for (const [a, b, d, e] of [[400, 720, 470, 680], [530, 720, 620, 675], [690, 740, 750, 730]]) { c.beginPath(); c.moveTo(a, b); c.quadraticCurveTo((a + d) / 2, b - 40, d, e); c.stroke(); }
  // headset
  c.beginPath(); c.arc(540, 960, 292, Math.PI * 1.04, Math.PI * 1.96); c.strokeStyle = INK; c.lineWidth = 58; c.stroke(); c.strokeStyle = '#7b3ff2'; c.lineWidth = 30; c.stroke();
  for (const s of [-1, 1]) { c.beginPath(); c.roundRect(540 + s * 285 - 48, 930, 96, 210, 44); c.fillStyle = '#7b3ff2'; c.fill(); ink(17); c.beginPath(); c.roundRect(540 + s * 285 - 20, 970, 40, 130, 20); c.fillStyle = '#b793ff'; c.fill(); }
  // eyes wide open
  for (const s of [-1, 1]) {
    c.beginPath(); c.ellipse(540 + s * 105, 1035, 88, 104, 0, 0, TAU); c.fillStyle = WHITE; c.fill(); ink(15);
    c.beginPath(); c.arc(540 + s * 105 + 26, 1050, 21, 0, TAU); c.fillStyle = INK; c.fill();
    c.beginPath(); c.moveTo(540 + s * 185, 905 - 8); c.quadraticCurveTo(540 + s * 110, 850, 540 + s * 40, 895); c.strokeStyle = '#4b2412'; c.lineWidth = 30; c.stroke();
  }
  c.beginPath(); c.moveTo(540, 1110); c.quadraticCurveTo(580, 1175, 528, 1178); ink(13);
  // mouth
  const m = shape([[420, 1270], [480, 1222], [600, 1222], [665, 1270], [640, 1390], [545, 1428], [450, 1390]], '#5a0b1e', 15);
  c.save(); c.clip(m); c.fillStyle = WHITE; c.fillRect(400, 1200, 300, 62); c.fillStyle = '#ff5a76'; c.beginPath(); c.ellipse(548, 1420, 80, 56, 0, 0, TAU); c.fill(); c.restore();
  // sweat
  for (const [x, y, k] of [[215, 800, 1], [160, 960, 0.75], [880, 770, 0.9]]) { c.beginPath(); c.moveTo(x, y - 60 * k); c.bezierCurveTo(x + 46 * k, y, x + 34 * k, y + 40 * k, x, y + 40 * k); c.bezierCurveTo(x - 34 * k, y + 40 * k, x - 46 * k, y, x, y - 60 * k); c.fillStyle = WHITE; c.fill(); ink(11); }
  // microphone, very close and very live
  c.save(); c.translate(860, 1545); c.rotate(-0.55);
  c.beginPath(); c.roundRect(-36, 80, 72, 560, 20); c.fillStyle = '#30343f'; c.fill(); ink(16);
  c.beginPath(); c.roundRect(-88, -150, 176, 250, 86); c.fillStyle = '#c9d2dc'; c.fill(); ink(17);
  c.save(); c.clip(); c.strokeStyle = '#6a7686'; c.lineWidth = 8; for (let i = -12; i < 16; i++) { c.beginPath(); c.moveTo(-100, i * 26); c.lineTo(100, i * 26 - 110); c.moveTo(-100, i * 26 - 110); c.lineTo(100, i * 26); c.stroke(); } c.restore();
  c.beginPath(); c.roundRect(-92, 52, 184, 44, 14); c.fillStyle = '#30343f'; c.fill(); ink(14);
  c.beginPath(); c.arc(0, 150, 18, 0, TAU); c.fillStyle = RED; c.fill(); ink(9);
  c.restore();
}
function bubble(c) {
  c.save();
  c.translate(915, 560);
  c.rotate(0.12);
  c.beginPath();
  for (let i = 0; i < 24; i++) { const a = (i / 24) * TAU, r = i % 2 ? 96 : 138; c[i ? 'lineTo' : 'moveTo'](r * 1.05 * Math.cos(a), r * 0.86 * Math.sin(a)); }
  c.closePath();
  c.fillStyle = RED; c.fill(); c.strokeStyle = INK; c.lineWidth = 13; c.stroke();
  c.textAlign = 'center';
  c.font = '400 86px Bangers';
  c.fillStyle = WHITE;
  c.fillText('LIVE', 0, 31);
  c.restore();
}
