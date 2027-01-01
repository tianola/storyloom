// The sewn cast: phone with a face, balloon, helium atom, chip, silicon fork, person. All are drawn around (0,0) with a Pen.
import { clamp, smooth } from '../lib.js';
import { patch, round, oval, poly, text, INK, BLUE, LIME, WHITE, GREY, PINK, DARK, ICE, SKIN, YELLOW, RED, BROWN } from './thread.js';

const UP = Math.PI / 2;
export const blink = (t, n = 0) => ((t * 0.34 + n * 0.37) % 1 < 0.04 ? 0.12 : 1);
export const cross = (p, x, y, r, w = 16, ink = INK, u = 1) => {
  if (u > 0.02) p.satin([[x - r, y - r], [x - r + 2 * r * Math.min(1, u * 2), y - r + 2 * r * Math.min(1, u * 2)]], w, ink, 5);
  if (u > 0.55) p.satin([[x + r, y - r], [x + r - 2 * r * (u * 2 - 1), y - r + 2 * r * (u * 2 - 1)]], w, ink, 5);
};
/** A face: two eyes, a mouth. look -1..1 each way, smile -1..1, gasp 0..1, dead 0..1 puts crosses on the eyes. */
export function face(p, { k = 1, t = 0, n = 0, look = [0, 0], smile = 0.6, gasp = 0, dead = 0, brow = 0, ink = INK, gap = 66 } = {}) {
  p.at(0, 0, 0, k, () => {
    for (const s of [-1, 1]) {
      if (dead > 0.02) cross(p, s * gap, -20, 24, 15, ink, dead);
      else p.at(s * gap + look[0] * 16, -20 + look[1] * 14, 0, [1, blink(t, n)], () => {
        p.put(patch('eye', oval(22, 30), ink, { gap: 5, soft: false }));
        p.put(patch('glint', oval(7, 9), WHITE, { gap: 4, soft: false }), 7, -11);
      });
      if (brow) p.satin([[s * gap - 26, -78 - brow * 10 - s * brow * 10], [s * gap + 26, -78 - brow * 10 + s * brow * 10]], 12, ink, 5);
    }
    if (gasp > 0.05) p.put(patch('gasp', oval(22, 30), ink, { gap: 5, soft: false }), 0, 62, { s: gasp });
    else { const q = dead > 0.5 ? -0.5 : smile; p.satin([[-44, 58 - q * 8], [-22, 58 + q * 14], [0, 58 + q * 21], [22, 58 + q * 14], [44, 58 - q * 8]], 13, ink, 5); }
  });
}
/** A phone, 340 x 640. android is lime with a round camera. off 0..1 sews the dark screen over the lit one. Extra things go in over(p). */
export function phone(p, { android = false, off = 0, t = 0, mood = {}, over, still = false } = {}) {
  const lit = android ? '#e6f6c8' : ICE;
  for (const s of android ? [-1] : [-1, 1]) p.put(patch('key', round(16, 84, 7), GREY, { gap: 5 }), s * 172, -130);
  p.put(patch('case', round(340, 640, 64), android ? '#4f8f0e' : INK, { gap: 7, long: 76 }));
  if (off < 1) p.put(patch('screen', round(292, 592, 42), lit, { angle: UP, gap: 7, long: 96, soft: false }));
  p.put(patch('screen', round(292, 592, 42), DARK, { angle: UP, gap: 7, long: 96, soft: false }), 0, 0, { sew: off });
  p.put(android ? patch('hole', oval(15), INK, { gap: 5, soft: false }) : patch('pill', round(98, 28, 14), INK, { angle: UP, gap: 5, soft: false }), 0, -256);
  if (!still) p.at(0, -30, 0, 1, () => face(p, { t, ink: off > 0.5 ? WHITE : INK, ...mood }));
  over?.(p);
}
/** The same phone small enough to come by the dozen, 84 x 150. */
export function mini(p, { android = false, off = 0, watch = false } = {}) {
  if (watch) {
    p.put(patch('strap', round(44, 152, 12), PINK, { gap: 6 }));
    p.put(patch('dial', round(80, 88, 24), INK, { gap: 6 }));
  } else p.put(patch('minicase', round(88, 152, 18), android ? '#4f8f0e' : INK, { gap: 6 }));
  const size = watch ? [58, 64, 15] : [66, 126, 10], name = watch ? 'dialglass' : 'miniglass';
  if (off < 1) p.put(patch(name, round(...size), android ? '#e6f6c8' : ICE, { angle: UP, gap: 6, soft: false }));
  p.put(patch(name, round(...size), DARK, { angle: UP, gap: 6, soft: false }), 0, 0, { sew: off });
  const e = [[-14, -6], [14, -6]];
  if (off > 0.6) for (const [x, y] of e) cross(p, x, y, 8, 6, WHITE);
  else for (const [x, y] of e) p.put(patch('dot', oval(6, 8), INK, { gap: 4, soft: false }), x, y);
}
/** look: where its eyes go; it has something to hide. */
export function balloon(p, { ink = LIME, t = 0, look, k = 1 } = {}) {
  p.at(0, 0, 0, k, () => {
    p.put(patch('knot', poly([[0, 205], [-30, 252], [30, 252]]), ink, { gap: 6 }));
    p.put(patch('balloon', poly([[0, 218], [-110, 150], [-178, 20], [-178, -90], [-110, -200], [0, -236], [110, -200], [178, -90], [178, 20], [110, 150]], true), ink, { angle: -0.6, gap: 7, long: 70 }));
    p.put(patch('shine', poly([[-128, -60], [-118, -130], [-72, -182], [-58, -166], [-92, -116], [-104, -56]], true), WHITE, { angle: 0.9, gap: 6, soft: false }));
    if (look) face(p, { t, n: 2, look, k: 1.05, smile: -0.1, brow: 0.5 });
  });
}
export function atom(p, x, y, k = 1, r = 0) {
  p.at(x, y, r, k, () => {
    p.put(patch('atom', oval(46), LIME, { angle: 0.8, gap: 6, long: 50 }));
    p.put(text('He', 46, WHITE), 0, 2);
  });
}
export function chip(p, k = 1) {
  p.at(0, 0, 0, k, () => {
    for (const s of [-1, 1]) for (let i = -1; i <= 1; i++) { p.put(patch('leg', round(26, 16, 4), GREY, { gap: 5 }), s * 84, i * 44); p.put(patch('legv', round(16, 26, 4), GREY, { angle: UP, gap: 5 }), i * 44, s * 84); }
    p.put(patch('chip', round(156, 156, 14), BLUE, { angle: 0.78, gap: 6, long: 50 }));
    p.put(patch('die', round(84, 84, 8), WHITE, { angle: -0.78, gap: 5, long: 40, soft: false }));
  });
}
/** The piece that keeps time, drawn as a tuning fork. bend: how far the two arms are apart from rest. */
export function fork(p, bend, ink = BLUE) {
  const arm = (s) => [[0, 120], [s * 60, 96], [s * 92, 30], [s * (92 + bend * 0.25), -90], [s * (92 + bend * 0.6), -200], [s * (92 + bend), -300]];
  p.satin([[0, 110], [0, 320]], 62, ink, 7);
  for (const s of [-1, 1]) p.satin(arm(s), (u) => 52 + 22 * u, ink, 7);
  p.put(patch('foot', round(190, 48, 14), GREY, { angle: UP, gap: 6 }), 0, 330);
}
/** The IT guy, from the belt up, 560 wide. hands: two [x, y]. */
export function person(p, { t = 0, look = [0, 0], smile = 0.5, hands = [[-230, 330], [230, 330]], brow = 0, gasp = 0 } = {}) {
  p.put(patch('shirt', poly([[-60, 130], [60, 130], [190, 176], [226, 300], [200, 560], [-200, 560], [-226, 300], [-190, 176]]), BLUE, { angle: UP, gap: 7, long: 90 }));
  p.put(patch('neck', round(92, 110, 30), SKIN, { gap: 6, soft: false }), 0, 126);
  p.satin([[-62, 166], [-20, 300], [0, 372], [20, 300], [62, 166]], 13, YELLOW, 5);
  p.put(patch('pass', round(96, 124, 12), WHITE, { angle: UP, gap: 6 }), 0, 424);
  p.put(text('IT', 58, INK), 0, 426);
  for (const s of [-1, 1]) p.put(patch('ear', oval(26, 36), SKIN, { gap: 6 }), s * 132, -14);
  p.put(patch('head', poly([[0, 142], [-88, 104], [-130, 0], [-116, -110], [0, -156], [116, -110], [130, 0], [88, 104]], true), SKIN, { gap: 6.5, long: 70 }));
  p.put(patch('beard', (g) => { poly([[-132, -6], [-120, 92], [-60, 156], [0, 170], [60, 156], [120, 92], [132, -6], [92, 30], [50, 34], [0, 26], [-50, 34], [-92, 30]], true)(g); }, BROWN, { angle: UP, gap: 6, long: 40 }));
  p.put(patch('hair', poly([[-138, -30], [-150, -130], [-90, -196], [0, -214], [100, -196], [150, -120], [138, -30], [108, -96], [30, -118], [-60, -104], [-110, -90]], true), BROWN, { angle: 1, gap: 6, long: 50 }));
  p.at(0, -4, 0, 1, () => {
    face(p, { k: 0.92, t, n: 1, look, smile: smile * 0.8, brow, gasp, gap: 58, ink: INK });
  });
  p.satin([[-34, 52], [0, 44], [34, 52]], 20, BROWN, 5);
  const frame = (s) => Array.from({ length: 15 }, (_, i) => [s * 56 + 44 * Math.cos((i / 14) * 6.283), -22 + 42 * Math.sin((i / 14) * 6.283)]);
  for (const s of [-1, 1]) p.rope(frame(s), 11, INK);
  p.rope([[-14, -28], [0, -34], [14, -28]], 11, INK);
  for (const s of [-1, 1]) {
    const [x, y] = hands[s < 0 ? 0 : 1];
    p.satin([[s * 190, 220], [(s * 190 + x) / 2 + s * 44, (220 + y) / 2 + (y < 400 ? 100 : 6)], [x, y]], (u) => 86 - 26 * u, BLUE, 7);
    p.put(patch('hand', oval(44, 40), SKIN, { gap: 6 }), x, y);
  }
}
export const late = (t, a, d = 0.3) => smooth(a, a + d, t);
export const gone = (t, a, d = 0.3) => 1 - smooth(a, a + d, t);
export { clamp };
