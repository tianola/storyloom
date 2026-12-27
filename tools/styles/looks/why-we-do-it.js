// Why We Do It: one brush line on flat yellow. The line leaves one person and draws the next. Red is the only second ink.
import { noise, row, say, curve, TAU } from '../lib.js';

export const fonts = [['Caveat Brush', 'caveat-brush/files/caveat-brush-latin-400-normal.woff2']];
const INK = '#17130c', PAPER = '#ffcf1f', RED = '#ea3323';

/** A brush stroke through pts: [x, y, width]. The edge is dry and slightly uneven. */
function brush(c, pts, ink = INK, close = false, n = 26) {
  const p = curve(pts.map(([x, y, w = 17]) => [x, y, w]), n, close);
  if (close) p.push(p[0]);
  c.fillStyle = c.strokeStyle = ink;
  c.lineCap = 'round';
  for (let i = 1; i < p.length; i++) {
    const [x, y, w] = p[i], [a, b] = p[i - 1];
    c.lineWidth = Math.max(2, w * (1 + 0.2 * noise(x / 24, y / 24)));
    c.beginPath(); c.moveTo(a, b); c.lineTo(x, y); c.stroke();
  }
}
const fill = (c, pts, ink) => { c.fillStyle = ink; c.beginPath(); curve(pts, 20, true).forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.fill(); };

export async function build() {
  return (c, t) => {
    c.fillStyle = PAPER;
    c.fillRect(0, 0, 1080, 1920);
    // one line: it comes in from the left, draws a yawner, and goes on to the next
    const to = [[300, 1118, 0.74, 0.1], [858, 868, 0.44, -0.12], [905, 1255, 0.3, 0.16]];
    brush(c, [[-40, 1700, 22], [60, 1660, 24], [140, 1590, 24], [205, 1500, 22], [232, 1395, 20]]);
    to.forEach(([x, y, k, a], i) => yawner(c, x + (i ? 0 : 90), y, k * 1.28, a, i, t));
    brush(c, [[548, 1392, 20], [600, 1490, 21], [700, 1520, 20], [742, 1400, 17], [716, 1260, 15], [742, 1130, 14], [800, 1060, 13]]);
    brush(c, [[925, 1052, 12], [968, 1070, 13], [1010, 1040, 13], [1042, 1080, 12], [1010, 1130, 11], [955, 1145, 10]]);
    brush(c, [[950, 1375, 9], [980, 1430, 10], [1040, 1440, 11], [1110, 1400, 11]]);
    c.textAlign = 'center';
    c.fillStyle = INK;
    c.font = '400 128px "Caveat Brush"';
    say(c, 'Why do you yawn', 540, 236);
    say(c, 'when they do?', 540, 366);
    const w = c.measureText('when they do?').width;
    brush(c, [[540 - w / 2, 398, 6], [500, 410, 15], [540 + w / 2, 390, 5]], RED);
    c.textAlign = 'left';
    c.font = '400 92px "Caveat Brush"';
    const words = row(c, ['even', 'reading', 'the', 'word'], 540, 26);
    c.fillStyle = PAPER;
    c.save(); c.shadowColor = PAPER; c.shadowBlur = 26;
    for (let i = 0; i < 3; i++) { c.beginPath(); c.roundRect(words[0][1] - 26, 1382, words.at(-1)[1] + words.at(-1)[2] - words[0][1] + 52, 104, 40); c.fill(); }
    c.restore();
    for (const [s, x, l] of words) {
      if (s === 'reading') brush(c, [[x - 12, 1432, 60], [x + l / 2, 1428, 76], [x + l + 12, 1434, 58]], RED);
      c.fillStyle = s === 'reading' ? '#fff' : INK;
      c.fillText(s, x, 1460);
    }
  };
}
/** A front-on face at (x, y): eyes squeezed shut, mouth as wide as it goes. 300 units tall each way at k = 1. */
function yawner(c, x, y, k, a, seed, t) {
  const C = Math.cos(a), S = Math.sin(a), at = (l) => l.map(([u, v, w = 17]) => [x + k * (u * C - v * S), y + k * (u * S + v * C), w * (0.45 + 0.55 * k)]);
  const open = 1 + 0.06 * Math.sin(t * 2 + seed);
  const mouth = at([[-112, 118], [-92, 26], [-22, -14], [58, -2], [112, 62], [116, 160], [70, 236 * open], [-6, 252 * open], [-78, 214 * open]]);
  fill(c, mouth, RED);
  fill(c, at([[-60, 196], [0, 158], [66, 186], [50, 236], [-6, 246], [-50, 226]]), '#ff9a85');
  c.lineJoin = 'round';
  brush(c, mouth.map(([p, q, w]) => [p, q, w * 1.05]), INK, true);
  fill(c, at([[-50, 14], [-12, -2], [44, 6], [52, 30], [0, 34], [-42, 42]]), '#fff');
  // the head, open at the neck so the line can come and go
  brush(c, at([[-150, 262, 22], [-222, 170, 20], [-246, 20, 19], [-232, -150, 22], [-150, -272, 24], [0, -318, 22], [150, -276, 18], [232, -150, 17], [250, 20, 20], [222, 180, 22], [150, 290, 21]]));
  brush(c, at([[-160, 238, 18], [-90, 318, 20], [10, 340, 21], [100, 322, 20], [160, 270, 20]]));
  // squeezed eyes: a fold and two creases
  for (const s of [-1, 1]) {
    brush(c, at([[s * 170, -92, 9], [s * 118, -56, 22], [s * 52, -84, 10]]));
    brush(c, at([[s * 176, -58, 6], [s * 206, -44, 11], [s * 214, -30, 4]]));
    brush(c, at([[s * 186, -88, 5], [s * 212, -90, 10], [s * 220, -86, 4]]));
    brush(c, at([[s * 160, -176, 8], [s * 104, -206, 24], [s * 50, -186, 9]]));
    brush(c, at([[s * 250, -30, 15], [s * 292, -58, 16], [s * 306, 6, 16], [s * 278, 66, 14], [s * 246, 56, 10]]));
  }
  brush(c, at([[-14, -92, 8], [-30, -50, 13], [0, -36, 15], [26, -50, 9]]));
  const hair = [
    [[-120, -290, -170, -372], [-62, -312, -84, -412], [0, -320, 4, -424], [62, -312, 96, -408], [120, -290, 180, -366]],
    [[-40, -314, -120, -390], [-10, -318, -60, -420], [30, -316, 20, -428], [60, -310, 100, -408], [84, -304, 170, -370]],
    [[-30, -316, -20, -400], [10, -318, 40, -410]],
  ][seed];
  for (const [p, q, d, e] of hair) brush(c, at([[p, q, 18], [(p + d) / 2 + 12, (q + e) / 2, 14], [d, e, 3]]));
}
