// What stands on the relief map: a house seen from the front, a house seen from the corner, people, flags. All cut paper.
import { sheet, poly, rect, disc, label, RED, INK, WHITE, YELLOW, BLUE } from './relief.js';
import { clamp, mix } from '../lib.js';

const SKIN = '#f3c7a1', SHADE = '#e2a982';
/** Opens like a page of a pop-up book: everything in draw() stands up from y. */
export function stand(c, x, y, k, draw) {
  if (k <= 0.02) return;
  c.save();
  c.translate(x, y);
  c.scale(0.6 + 0.4 * Math.min(1, k), k);
  c.translate(-x, -y);
  draw();
  c.restore();
}
const FLAG = { be: ['#1a1a1a', '#ffd34f', '#e4312b'], nl: ['#d2232a', '#fdfcf7', '#274b9f'] };
/** A flag in w x 0.67w from its top left corner, moving in the wind. */
export function cloth(c, land, x, y, w, t) {
  const h = w * 0.67, n = 12, at = (i) => Math.sin(t * 5 - i * 0.55) * w * 0.035 * (i / n);
  sheet(c, () => { c.beginPath(); for (let i = 0; i <= n; i++) c.lineTo(x + (i * w) / n, y + at(i)); for (let i = n; i >= 0; i--) c.lineTo(x + (i * w) / n, y + h + at(i)); c.closePath(); }, FLAG[land][0], 6);
  for (let i = 0; i < n; i++)
    for (let k = 0; k < 3; k++) {
      c.fillStyle = FLAG[land][land === 'be' ? Math.floor(i / 4) : k];
      c.beginPath();
      const X = x + (i * w) / n, W = w / n + 0.7, a = at(i), b = at(i + 1), y0 = y + (k * h) / 3, y1 = y + ((k + 1) * h) / 3 + 0.5;
      c.moveTo(X, y0 + a); c.lineTo(X + W, y0 + b); c.lineTo(X + W, y1 + b); c.lineTo(X, y1 + a);
      c.fill();
    }
}
/** A flag on a pole that stands at x, y. */
export function flag(c, land, x, y, t, { h = 240, w = 130, k = 1 } = {}) {
  stand(c, x, y, k, () => { rect(c, x - 5, y - h, 10, h, INK, 5); disc(c, x, y - h, 9, 9, INK); cloth(c, land, x + 5, y - h + 6, w, t); });
}

export const WALL = 390, HALF = 385; // the front house: wall height, half its width
const SLOT = { far: -285, left: -95, right: 95, end: 285 };
const windowAt = (c, x, y, lit) => {
  rect(c, x - 68, y - 290, 136, 168, WHITE, 7, 5);
  rect(c, x - 56, y - 278, 112, 144, lit ? '#ffe9a0' : '#7b5b17', 0, 2);
  poly(c, [[x - 56, y - 278], [x - 8, y - 278], [x - 50, y - 180], [x - 56, y - 150]], '#fff7df', 3);
  poly(c, [[x + 56, y - 278], [x + 8, y - 278], [x + 50, y - 180], [x + 56, y - 150]], '#fff7df', 3);
  rect(c, x - 4, y - 278, 8, 144, WHITE); rect(c, x - 56, y - 212, 112, 8, WHITE);
  rect(c, x - 74, y - 132, 148, 30, '#8a4f2a', 6, 4);
  for (let i = 0; i < 5; i++) { disc(c, x - 52 + i * 26, y - 140 - (i % 2) * 8, 13, 13, i % 2 ? '#f2688a' : '#fdfcf7', 3); disc(c, x - 52 + i * 26, y - 140 - (i % 2) * 8, 4.5, 4.5, '#f0ae2c'); }
};
const doorAt = (c, x, y, color, open = 0) => {
  rect(c, x - 76, y - 288, 152, 288, WHITE, 7, 5);
  rect(c, x - 62, y - 274, 124, 274, '#2b1c12', 0, 2);
  const w = 124 * (1 - 0.72 * open);
  rect(c, x - 62, y - 274, w, 274, color, 4, 2);
  c.save(); c.translate(x - 62, 0); c.scale(w / 124, 1);
  rect(c, 20, y - 250, 84, 74, '#ffe9a0', 0, 3); rect(c, 58, y - 250, 8, 74, color);
  rect(c, 20, y - 152, 84, 56, 'rgba(0,0,0,.16)', 0, 3); rect(c, 20, y - 80, 84, 56, 'rgba(0,0,0,.16)', 0, 3);
  disc(c, 106, y - 132, 8, 8, '#ffd34f', 3);
  c.restore();
  rect(c, x - 90, y - 10, 180, 18, '#c9c3b2', 5, 3);
};
/** The house from the front, standing on y. Left of `split` its paper is yellow, right of it blue. Door and window sit in the slots
 *  left (-95) and right (95); `move` shifts them: { door: [dx, dy, k], window: [...] }. */
export function front(c, x, y, { split = 0, door = 'right', move = {}, open = 0, doorInk = '#1d6a52', left = YELLOW, right = BLUE, roofL = '#e88f2a', roofR = '#173f63', single = false } = {}) {
  const roof = [[x - HALF - 50, y - WALL + 14], [x + HALF + 50, y - WALL + 14], [x + HALF - 70, y - WALL - 235], [x - HALF + 70, y - WALL - 235]], sx = x + split;
  const clip = (a, b, f) => { c.save(); c.beginPath(); c.rect(a, y - 2000, b - a, 2400); c.clip(); f(); c.restore(); };
  const two = (f) => { clip(x - 900, sx, () => f(0)); clip(sx, x + 900, () => f(1)); };
  rect(c, x - HALF, y - WALL, 2 * HALF, WALL, INK, 22);
  rect(c, x - 262, y - WALL - 320, 84, 170, '#8a4f2a', 8);
  rect(c, x - 272, y - WALL - 332, 104, 26, '#a8643a', 5);
  two((s) => {
    rect(c, x - HALF, y - WALL, 2 * HALF, WALL, s ? right : left);
    c.fillStyle = 'rgba(255,255,255,.13)';
    for (let r = 0; r < 13; r++) for (let i = -8; i < 8; i++) if ((i * 7 + r * 5) % 4 === 0) c.fillRect(x + i * 50 + (r % 2) * 25, y - WALL + r * 30 + 4, 42, 22);
    c.fillStyle = 'rgba(18,48,58,.16)'; c.fillRect(x - HALF, y - WALL, 2 * HALF, 34);
  });
  poly(c, roof, INK, 16);
  two((s) => {
    c.save();
    poly(c, roof, s ? roofR : roofL);
    c.clip();
    c.strokeStyle = s ? 'rgba(255,255,255,.13)' : 'rgba(120,50,0,.22)'; c.lineWidth = 5;
    for (let r = 0; r < 6; r++) { const Y = y - WALL - 20 - r * 42; c.beginPath(); for (let i = -12; i < 12; i++) c.arc(x + i * 42 + (r % 2) * 21, Y, 21, Math.PI, 0, true); c.stroke(); }
    c.restore();
  });
  const at = door === 'right' ? ['right', 'left'] : ['left', 'right'], go = (slot, m = [0, 0, 1], f) => { c.save(); c.translate(x + SLOT[slot] + m[0], y + m[1]); c.scale(m[2], m[2]); f(); c.restore(); };
  for (const s of ['far', 'end']) go(s, undefined, () => windowAt(c, 0, 0, true));
  if (single) return doorAt(c, x, y, doorInk, open);
  go(at[1], move.window, () => windowAt(c, 0, 0, true));
  go(at[0], move.door, () => doorAt(c, 0, 0, doorInk, open));
}
/** The path of the border up the front of that house. */
export const climb = (x, y) => [[x, y + 8], [x, y - WALL - 238]];

/** The house from the corner, x to the right, y towards us, z up. cut (0..1) colours the right half, gap pulls the halves apart,
 *  win (0..1) lets the door's side take the whole house, door is how large the door is. */
export function corner(c, X, Y, k, { cut = 1, gap = 0, win = 0, door = 1, strip = true } = {}) {
  const A = 178, D = 178, h = 205, top = 365;
  c.save();
  c.translate(X, Y);
  c.scale(k, k);
  const half = (s) => {
    const P = (x, y, z) => [(x + s * gap - y) * 0.87, (x + s * gap + y) * 0.44 - z], face = (pts, fill, lift = 0) => poly(c, pts.map((p) => P(...p)), fill, lift);
    const blue = s > 0 ? cut : win, ink = (a, b) => { const q = (n) => [1, 3, 5].map((i) => parseInt(n.slice(i, i + 2), 16)), [m, n] = [q(a), q(b)]; return `rgb(${m.map((v, i) => Math.round(mix(v, n[i], blue)))})`; };
    const [x0, x1] = s < 0 ? [-A, 0] : [0, A], wall = ink(YELLOW, BLUE), side = ink('#e0b233', '#2f7fb8'), roof = ink('#e88f2a', '#173f63');
    c.save(); c.filter = `blur(${9 * k}px)`; c.globalAlpha = 0.42; poly(c, [P(x0, D, 0), P(x1, D, 0), P(x1 + 150, D - 10, 0), P(x1 + 150, -D - 20, 0), P(x1, -D, 0)], '#08281e'); c.restore();
    face([[x0, D, 0], [x1, D, 0], [x1, D, h], [x0, D, h]], wall, 10);
    face([[x1, D, 0], [x1, -D, 0], [x1, -D, h], [x1, 0, top], [x1, D, h]], s < 0 ? '#fff1c9' : side, s < 0 ? 0 : 4);
    if (s < 0 && gap > 4) { // the room behind the cut: a bed, a lamp, a picture
      face([[x1, D, 0], [x1, -D, 0], [x1, -D, 14], [x1, D, 14]], '#8a4f2a');
      face([[x1, 120, 14], [x1, -60, 14], [x1, -60, 62], [x1, 120, 62]], '#f2688a', 3);
      face([[x1, 120, 62], [x1, 70, 62], [x1, 70, 84], [x1, 120, 84]], WHITE, 3);
      face([[x1, 130, 14], [x1, 120, 14], [x1, 120, 104], [x1, 130, 104]], '#8a4f2a');
      face([[x1, -98, 14], [x1, -106, 14], [x1, -106, 100], [x1, -98, 100]], INK); face([[x1, -76, 100], [x1, -128, 100], [x1, -116, 142], [x1, -88, 142]], '#f0ae2c', 3);
      face([[x1, 50, 130], [x1, -20, 130], [x1, -20, 190], [x1, 50, 190]], WHITE, 3); face([[x1, 42, 138], [x1, -12, 138], [x1, -12, 182], [x1, 42, 182]], '#6cc0bf');
    }
    face([[x0 - (s < 0 ? 26 : 0), D + 30, h - 34], [x1 + (s > 0 ? 26 : 0), D + 30, h - 34], [x1 + (s > 0 ? 26 : 0), 0, top + 10], [x0 - (s < 0 ? 26 : 0), 0, top + 10]], roof, 12);
    if (s < 0) {
      face([[-140, D, 78], [-62, D, 78], [-62, D, 150], [-140, D, 150]], WHITE, 3);
      face([[-133, D, 85], [-104, D, 85], [-104, D, 143], [-133, D, 143]], '#7a5a12'); face([[-98, D, 85], [-69, D, 85], [-69, D, 143], [-98, D, 143]], '#7a5a12');
    } else {
      const d = (x, z) => [93 + (x - 93) * door, D, z * door];
      face([d(54, 0), d(132, 0), d(132, 142), d(54, 142)], WHITE, 3 + 12 * (door - 1)); face([d(63, 0), d(123, 0), d(123, 133), d(63, 133)], door > 1.02 ? RED : '#1d6a52'); face([d(108, 58), d(116, 58), d(116, 68), d(108, 68)], YELLOW);
      face([[A, 70, 80], [A, -30, 80], [A, -30, 160], [A, 70, 160]], WHITE, 3); face([[A, 62, 88], [A, -22, 88], [A, -22, 152], [A, 62, 152]], '#ffe58a');
    }
    if (strip && s > 0 && gap < 4) {
      const roofAt = (u) => [D + 30 - (D + 30) * u, h - 34 + (top + 44 - h) * u];
      face([[-17, D + 30, h - 34], [17, D + 30, h - 34], [17, 0, top + 12], [-17, 0, top + 12]], WHITE);
      for (let i = 0; i < 5; i++) { const a = i / 5 + 0.03, b = a + 0.13; face([[-10, ...roofAt(a)], [10, ...roofAt(a)], [10, ...roofAt(b)], [-10, ...roofAt(b)]], RED); }
      face([[-17, D, 0], [17, D, 0], [17, D, h - 26], [-17, D, h - 26]], WHITE);
      for (let i = 0; i < 3; i++) face([[-10, D, 8 + i * 58], [10, D, 8 + i * 58], [10, D, 46 + i * 58], [-10, D, 46 + i * 58]], RED);
    }
  };
  half(-1);
  half(1);
  c.restore();
}

/** A person from the front, feet at x, y, 400 high at k = 1. hands are [x, y] from the shoulders' middle; hold.left and hold.right draw
 *  what is in them. mood: 'smile' | 'flat' | 'oh' | 'sad'. look is -1 (left) to 1. */
export function person(c, x, y, k, { dress = '#7b4fa3', apron, skirt = true, legs = '#54606a', hair = 'bun', hairInk = '#e9e6df', hat, glasses = false, beard, mood = 'smile', look = 0, blink = 0, lean = 0, hands = [[-95, 120], [95, 120]], hold = {}, cheeks = true } = {}) {
  c.save();
  c.translate(x, y);
  c.scale(k, k);
  disc(c, 12, 2, 92, 17, 'rgba(8,40,30,.35)');
  for (const s of [-1, 1]) { rect(c, s * 30 - 13, -70, 26, 62, legs, 3); disc(c, s * 34, -7, 27, 13, '#3a2a22', 4); }
  c.rotate(lean);
  const arm = (i) => {
    const s = i ? 1 : -1, [hx, hy] = hands[i], sx = s * 56, sy = -238, ex = (sx + hx) / 2 + s * 24, ey = (sy + hy - 250) / 2 + 18;
    c.save(); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = dress; c.lineWidth = 36; c.shadowColor = 'rgba(8,30,34,.4)'; c.shadowBlur = 8; c.shadowOffsetY = 5;
    c.beginPath(); c.moveTo(sx, sy); c.quadraticCurveTo(ex, ey, hx, hy - 250); c.stroke(); c.restore();
    disc(c, hx, hy - 250, 19, 19, SKIN, 3);
  };
  sheet(c, () => { c.beginPath(); c.moveTo(-52, -264); c.quadraticCurveTo(0, -284, 52, -264); c.bezierCurveTo(78, -240, 70, -170, skirt ? 104 : 68, -56); c.quadraticCurveTo(0, -38, skirt ? -104 : -68, -56); c.bezierCurveTo(-70, -170, -78, -240, -52, -264); }, dress, 10);
  if (apron) { sheet(c, () => { c.beginPath(); c.moveTo(-36, -190); c.lineTo(36, -190); c.quadraticCurveTo(62, -120, 58, -66); c.quadraticCurveTo(0, -54, -58, -66); c.quadraticCurveTo(-62, -120, -36, -190); }, apron, 5); }
  rect(c, -17, -292, 34, 36, SHADE, 0, 8);
  const H = -336, lx = look * 11;
  if (hair === 'bun') { disc(c, 0, H - 72, 30, 27, hairInk, 6); disc(c, 0, H - 9, 67, 65, hairInk, 8); }
  if (hair === 'long') sheet(c, () => { c.beginPath(); c.roundRect(-66, H - 62, 132, 126, [64, 64, 26, 26]); }, hairInk, 8);
  disc(c, -57, H + 6, 11, 15, SHADE); disc(c, 57, H + 6, 11, 15, SHADE);
  disc(c, 0, H, 57, 60, SKIN, 5);
  if (hair === 'bun') { c.save(); c.beginPath(); c.ellipse(0, H, 57, 60, 0, 0, 7); c.clip(); disc(c, -38, H - 58, 50, 38, hairInk, 4, 0.45); disc(c, 38, H - 58, 50, 38, hairInk, 4, -0.45); c.restore(); }
  if (hair === 'short' || hair === 'long') sheet(c, () => { c.beginPath(); c.ellipse(0, H - 12, 60, 52, 0, Math.PI, 0); c.quadraticCurveTo(30, H - 34, 0, H - 30); c.quadraticCurveTo(-30, H - 34, -60, H - 12); }, hairInk, 4);
  if (beard) sheet(c, () => { c.beginPath(); c.moveTo(-56, H + 4); c.quadraticCurveTo(-40, H + 26, 0, H + 20); c.quadraticCurveTo(40, H + 26, 56, H + 4); c.quadraticCurveTo(52, H + 76, 0, H + 84); c.quadraticCurveTo(-52, H + 76, -56, H + 4); }, beard, 4);
  if (cheeks) { disc(c, -34 + lx * 0.5, H + 18, 11, 8, 'rgba(228,90,80,.35)'); disc(c, 34 + lx * 0.5, H + 18, 11, 8, 'rgba(228,90,80,.35)'); }
  for (const s of [-1, 1]) {
    const ex = s * 23 + lx * 0.7;
    if (glasses) { disc(c, ex, H - 1, 20, 19, INK); disc(c, ex, H - 1, 15, 14, WHITE); }
    if (blink) rect(c, ex - 8, H - 2, 16, 4, INK); else disc(c, ex + lx * 0.45, H - 1, mood === 'oh' ? 7.5 : 6.5, mood === 'oh' ? 8.5 : 7.5, INK);
    const lift = mood === 'oh' ? -9 : 0;
    poly(c, [[ex - 15, H - 27 + lift + (mood === 'sad' ? s * -5 : 0)], [ex + 15, H - 27 + lift + (mood === 'sad' ? s * 5 : 0)], [ex + 14, H - 21 + lift + (mood === 'sad' ? s * 5 : 0)], [ex - 14, H - 21 + lift + (mood === 'sad' ? s * -5 : 0)]], hair === 'bun' ? '#b9b3a6' : hairInk);
  }
  if (glasses) rect(c, -5 + lx * 0.7, H - 4, 10, 5, INK);
  disc(c, lx, H + 14, 9, 8, SHADE);
  c.strokeStyle = '#8d2f2b'; c.lineWidth = 6; c.lineCap = 'round';
  const M = H + 35;
  if (mood === 'oh') disc(c, lx * 0.8, M + 2, 9, 12, '#8d2f2b');
  else { c.beginPath(); c.moveTo(lx * 0.8 - 17, M + (mood === 'sad' ? 5 : 0)); c.quadraticCurveTo(lx * 0.8, M + { smile: 15, flat: 0, sad: -9 }[mood], lx * 0.8 + 17, M + (mood === 'sad' ? 5 : 0)); c.stroke(); }
  hat?.(c, H);
  for (const i of [0, 1]) { const at = hands[i], f = i ? hold.right : hold.left; if (f) { c.save(); c.translate(at[0], at[1] - 250); f(c); c.restore(); } arm(i); }
  c.restore();
}
/** The woman of the story. */
export const granny = (c, x, y, k, o) => person(c, x, y, k, { dress: '#8d4fa8', apron: '#fdf3df', glasses: true, ...o });
/** A paper flag on a stick, for a hand. side -1 leans and flies to the left, 1 to the right, so that it stays off the face. */
export const waved = (land, t, side = -1, w = 92) => (c) => { c.save(); c.rotate(side * (0.22 + 0.16 * Math.sin(t * 7))); rect(c, -4, -128, 8, 146, '#8a4f2a', 4); cloth(c, land, side > 0 ? 4 : -4 - w, -126, w, t * 1.4); c.restore(); };
export const crown = (c, H) => poly(c, [[-50, H - 44], [-56, H - 104], [-27, H - 76], [0, H - 116], [27, H - 76], [56, H - 104], [50, H - 44]], '#f0ae2c', 6);
export const feather = (c, H) => { sheet(c, () => { c.beginPath(); c.ellipse(0, H - 46, 82, 17, 0, 0, 7); }, '#7d1f35', 6); sheet(c, () => { c.beginPath(); c.roundRect(-50, H - 98, 100, 54, [34, 34, 4, 4]); }, '#9c2b45', 4); sheet(c, () => { c.beginPath(); c.moveTo(30, H - 64); c.quadraticCurveTo(54, H - 150, 104, H - 140); c.quadraticCurveTo(86, H - 88, 30, H - 64); }, WHITE, 5); };
export const helmet = (c, H) => { sheet(c, () => { c.beginPath(); c.arc(0, H - 32, 61, Math.PI, 0); }, '#f0ae2c', 6); rect(c, -74, H - 40, 148, 15, '#d98d1f', 5, 7); };
/** A number plate for a house. */
export function plate(c, land, n, street, x, y, k, t) {
  if (k <= 0.02) return;
  c.save(); c.translate(x, y); c.scale(k, k);
  rect(c, -105, -74, 210, 148, WHITE, 12, 12); cloth(c, land, -88, -56, 62, t);
  c.fillStyle = INK; c.textAlign = 'center'; c.font = '900 92px Overpass'; c.fillText(n, 42, 18); c.font = '700 36px Overpass'; c.fillText(street, 0, 58);
  c.restore();
}
