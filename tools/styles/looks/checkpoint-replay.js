// Checkpoint Replay: 16-bit platform game. Everything is drawn at 135x240 and shown at eight times the size.
import { layer, rng, row } from '../lib.js';

export const fonts = [['Pixelify Sans', 'pixelify-sans/files/pixelify-sans-latin-700-normal.woff2', 700]];
const PAL = { k: '#1a1233', w: '#fff6e0', s: '#f2b48a', d: '#c9764f', h: '#5b2a1e', r: '#3f2a7d', R: '#35e0c8', b: '#ff8a3c', B: '#d9562a', y: '#fff6e0', o: '#ff4d6d' };
const HERO = [
  '......kkkkkk......', '....kkrrrrrrkk....', '...krrrrrrrrrrk...', '.RRRRRRRRRRRRRk..', 'RR.krrsssssssrk...', '...khhsswkswksk...', '...khsssswkswkk...', '...kkssssssssk....',
  '..kk.kssddssk.....', '.kwwk.kkkkkk..kkk.', '.kwwkbbbbbbbkkwwk.', '..kkbbbbbbbbbkwwk.', '...kbbbyybbbbbkk..', '...kBBByyBBBBk....', '...kBBBBBBBBBkk...', '..kBBBkkkkBBBBBk..',
  '.kBBBk....kkBBBBk.', 'kkBBk.......kkkRRk', 'kRRk..........kRRk', 'kRRRk..........kk.', '.kkk..............',
];

export async function build() {
  const cv = layer(135, 240),
    g = cv.getContext('2d'),
    dot = (x, y, w, h, ink) => { g.fillStyle = ink; g.fillRect(Math.round(x), Math.round(y), w, h); };
  const hero = (x, y, ink) => HERO.forEach((l, j) => [...l].forEach((ch, i) => ch !== '.' && dot(x + i, y + j, 1, 1, ink || PAL[ch])));
  const text = (s, x, y, size, ink) => {
    // letters without soft edges, so they stay part of the picture
    const l = layer(135, 40), q = l.getContext('2d');
    q.font = `700 ${size}px "Pixelify Sans"`;
    q.textAlign = 'center';
    q.fillText(s, 67, 28);
    const d = q.getImageData(0, 0, 135, 40).data;
    for (let j = 0; j < 40; j++) for (let i = 0; i < 135; i++) if (d[(j * 135 + i) * 4 + 3] > 110) dot(i + x - 67, j + y - 28, 1, 1, ink);
  };
  const bold = (s, x, y, size, ink, edge = PAL.k) => {
    for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1], [-1, 1], [1, 2], [0, 2], [-1, 2]]) text(s, x + a, y + b, size, edge);
    text(s, x, y, size, ink);
  };
  const cloud = (x, y, k, ink, low) => {
    for (const [a, b, r] of [[0, 0, 8], [10, -4, 10], [22, 0, 8], [-9, 3, 5], [31, 3, 5]])
      for (let j = -r; j <= r; j++) {
        const half = Math.floor(Math.sqrt(r * r - j * j));
        if (b + j < 6) dot(x + (a - half) * k, y + (b + j) * k, half * 2 * k, k, b + j > 2 ? low : ink);
      }
  };
  const block = (x, y, top) => {
    dot(x, y, 16, 16, '#7a3b5e');
    dot(x, y + 15, 16, 1, '#3e1b45');
    dot(x + 15, y, 1, 16, '#3e1b45');
    dot(x + 2, y + 6, 6, 4, '#96506c');
    dot(x + 10, y + 10, 3, 2, '#5c2a53');
    if (!top) return;
    dot(x, y, 16, 5, '#2fbf71');
    dot(x, y, 16, 2, '#8df06a');
    for (let i = 0; i < 16; i += 4) dot(x + i, y + 5, 2, 2, '#2fbf71');
  };
  return (c, t) => {
    const bands = ['#2b1b63', '#43217c', '#6a2a8f', '#97379a', '#c94b97', '#f06a86', '#ff9470', '#ffc067'];
    for (let y = 0; y < 240; y++) for (let x = 0; x < 135; x++) {
      const v = (y / 205) * 7, i = Math.min(7, Math.floor(v)), m = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]][y & 3][x & 3] / 16;
      dot(x, y, 1, 1, bands[Math.min(7, i + (v - i > 0.55 + m * 0.45 ? 1 : 0))]);
    }
    const r = rng(4);
    for (let i = 0; i < 34; i++) dot(r() * 135, r() * 80, 1, 1, i % 4 ? '#c7a7ff' : '#fff6e0');
    for (let j = -21; j <= 21; j++) { const h = Math.floor(Math.sqrt(441 - j * j)); if (j < 4 || j % 4) dot(96 - h, 128 + j, h * 2, 1, j < 0 ? '#ffe9a0' : '#ffd05c'); }
    cloud(8, 98, 1, '#ffd9c9', '#f79aa0');
    cloud(98, 86, 1, '#e58bb8', '#b85aa6');
    const hill = (base, a, w, ink, edge) => { for (let x = 0; x < 135; x++) { const y = Math.round(base - a * Math.abs(Math.sin(x / w + base)) - a * 0.3 * Math.abs(Math.sin(x / (w * 0.37)))); dot(x, y, 1, 240 - y, ink); dot(x, y, 1, 1, edge); } };
    hill(178, 30, 24, '#7a2f8a', '#a848a3');
    hill(200, 24, 17, '#4a1f6e', '#6f2f8c');
    for (let y = 214; y < 240; y++) for (let x = 0; x < 135; x++) dot(x, y, 1, 1, (x + y * 3 + Math.floor(t * 8)) % 13 < 5 && y % 3 === 0 ? '#ffb35c' : y < 216 ? '#ffe14d' : '#ff5a3c');
    for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) block(i * 16 - 14, 164 + j * 16, !j);
    for (let i = 0; i < 2; i++) for (let j = 0; j < 7; j++) block(112 + i * 16, 146 + j * 16, !j);
    // the run-up, one ghost every few frames, then the frame that counts
    hero(6, 143, '#a77bd8');
    hero(22, 143, '#d49be8');
    hero(36, 143, '#ffc7e6');
    dot(50, 164, 24, 1, PAL.w);
    for (const x of [50, 73]) dot(x, 161, 1, 7, PAL.w);
    hero(56, 130);
    for (const [x, y] of [[58, 156], [63, 159], [70, 157], [75, 160]]) dot(x, y, 2, 2, PAL.w);
    dot(80, 116, 32, 13, PAL.k); dot(81, 117, 30, 11, PAL.w); dot(78, 129, 5, 2, PAL.k); dot(82, 127, 4, 2, PAL.w);
    text('JUMP', 96, 126, 11, '#b3204d');
    // coin and hearts
    for (let i = 0; i < 3; i++) for (const [a, b, w] of [[1, 0, 2], [4, 0, 2], [0, 1, 7], [0, 2, 7], [1, 3, 5], [2, 4, 3], [3, 5, 1]]) dot(6 + i * 9 + a, 8 + b, w, 1, i < 2 ? PAL.o : '#5a3a86');
    bold('Why can you', 67, 34, 19, PAL.w);
    bold('jump on air?', 67, 53, 19, '#ffe14d');
    const said = [['six', 20], ['more', 53], ['frames', 101]];
    for (const [w, x] of said) bold(w, x, 184, 14, w === 'frames' ? '#ffe14d' : PAL.w);
    c.imageSmoothingEnabled = false;
    c.drawImage(cv, 0, 0, 1080, 1920);
    c.fillStyle = 'rgba(20,8,50,.10)';
    for (let y = 0; y < 1920; y += 8) c.fillRect(0, y + 6, 1080, 2);
  };
}
