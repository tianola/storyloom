// Cut-outs that any Buried File video can use: a tabby from the front and from the side, men in suits and trench coats,
// a van, a cab, spy gear. Each function prints the pieces once and returns a draw function.
import { curve, clamp, mix, noise, TAU } from '../lib.js';
import { cutout, piece, put, grey, grad, glow, shape, poly, oval, bar, line, fur, INK, RED, WHITE } from './paper.js';

const REDPRINT = { paper: '#e2574a', ink: '#2a0705' };
const mirror = (pts) => [...pts, ...pts.slice().reverse().map(([x, y]) => [-x, y])];
const at = (g, x, y, f) => { g.save(); g.translate(x, y); f(); g.restore(); };

// ---- the cat, sitting and looking at you
/** Smooth runs that meet in sharp corners, as at the tip of an ear. */
const runs = (...parts) => parts.flatMap((p) => curve(p, 12));
const HEAD = runs([[206, -286], [216, -130], [218, -70], [236, 40], [186, 132], [92, 186], [0, 198], [-92, 186], [-186, 132], [-236, 40], [-218, -70], [-216, -130], [-206, -286]], [[-206, -286], [-104, -196], [-40, -204], [40, -204], [104, -196], [206, -286]]);
const BODY = curve(mirror([[0, 372], [-150, 372], [-232, 330], [-246, 200], [-200, 20], [-150, -160], [-110, -330], [-40, -360]]), 12, true);
/** How far below the middle of the sitting cat its paper door is. */
export const CHEST = -72;
const stripes = (v, dark, k) => mix(v, dark, clamp(k));

export function frontCat() {
  const head = cutout(520, 540, (g) => at(g, 260, 310, () => {
    fur(g, HEAD, [-250, -300, 250, 210], (x, y) => {
      const X = Math.abs(x), muzzle = Math.exp(-((x / 95) ** 2) - ((y - 105) / 75) ** 2), eye = Math.exp(-(((X - 98) / 78) ** 2) - ((y + 8) / 62) ** 2);
      let v = 150 - 40 * (X / 230) ** 2 + 95 * muzzle + 45 * eye - (y > 150 ? 40 : 0);
      if (y < -55) v = stripes(v, 38, 1.5 * Math.cos(x / 14.5) * clamp((-y - 50) / 40) * (X < 105 ? 1 : 0)); // the M on the forehead
      if (X > 150) v = stripes(v, 42, 1.4 * Math.sin((y + X * 0.45) / 15) - 0.2);
      return y < -150 && X > 90 ? v - 45 : v;
    }, (x, y) => Math.atan2(y - 60, x) + (Math.hypot(x, y - 60) < 50 ? 0.6 : 0), { n: 13000, len: 22 });
    for (const s of [-1, 1]) {
      poly(g, [[s * 194, -252], [s * 118, -176], [s * 196, -128]], grey(52));
      for (let i = 0; i < 9; i++) line(g, [[s * (196 - i * 2), -132 + i * 1], [s * (186 - i * 8), -215 + i * 9]], 4, 190);
    }
    poly(g, curve([[-34, 62], [0, 56], [34, 62], [14, 90], [0, 98], [-14, 90]], 6, true), grey(58));
    line(g, [[0, 96], [0, 122]], 6, 30);
    for (const s of [-1, 1]) { line(g, curve([[0, 122], [s * 26, 142], [s * 62, 132]], 8), 7, 30); for (let i = 0; i < 6; i++) oval(g, s * (52 + (i % 3) * 20), 96 + Math.floor(i / 3) * 20, 3.4, 3.4, grey(70)); }
  }), { cell: 6.5 });
  const body = cutout(520, 760, (g) => at(g, 260, 375, () => {
    fur(g, BODY, [-255, -365, 255, 380], (x, y) => {
      const X = Math.abs(x), bib = Math.exp(-((x / 82) ** 2) - ((y + 170) / 170) ** 2);
      let v = 138 - 62 * (X / 240) ** 2 + 92 * bib;
      if (X > 95 || y > 60) v = stripes(v, 40, (X > 88 ? 1.35 : 0) * Math.sin((y + X * 0.7) / 21) - 0.15);
      if (X < 92 && y > 20) v = 178 - 70 * Math.abs(X - 46) / 46; // the front legs
      if (X < 92 && y > 60 && y < 240) v = stripes(v, 70, Math.sin(y / 15) - 0.45);
      return v;
    }, () => Math.PI / 2, { n: 15000, len: 26 });
    line(g, [[0, 60], [0, 352]], 9, 28);
    for (const s of [-1, 1]) {
      line(g, curve([[s * 94, 60], [s * 102, 200], [s * 98, 340]], 8), 8, 34);
      shape(g, [[s * 6, 340], [s * 20, 304], [s * 70, 302], [s * 104, 338], [s * 92, 370], [s * 16, 370]], grad(g, 0, 300, 0, 372, 236, 190));
      for (const x of [36, 64]) line(g, [[s * x, 336], [s * x, 368]], 5, 60);
      shape(g, [[s * 120, 372], [s * 118, 330], [s * 190, 318], [s * 226, 352], [s * 206, 374]], grad(g, 0, 310, 0, 374, 205, 130));
    }
  }), { cell: 7 });
  const tail = cutout(420, 300, (g) => {
    const p = curve([[20, 240], [120, 262], [250, 240], [330, 160], [340, 80], [300, 40]], 14), wide = (i) => 27 + 12 * Math.sin((i / p.length) * 2.6);
    p.forEach(([x, y], i) => oval(g, x, y, wide(i), wide(i), grey(Math.sin(i / 3.2) > 0.15 ? 48 : 138 + 30 * noise(i / 3, 2))));
  });
  const paw = cutout(150, 330, (g) => {
    fur(g, curve([[28, 330], [34, 120], [18, 60], [44, 14], [104, 14], [132, 60], [116, 120], [122, 330]], 10, true), [10, 10, 140, 330], (x, y) => (y < 90 ? 225 : stripes(165, 55, Math.sin(y / 14) - 0.1)), () => 1.57, { n: 2600 });
    for (const x of [56, 92]) line(g, [[x, 18], [x, 52]], 5, 60);
  });
  // the little paper door in the chest: a dark box behind it, and the door itself with a plain back
  const inside = piece(150, 190, (g) => { g.fillStyle = '#7d120d'; g.fillRect(0, 0, 150, 190); g.fillStyle = 'rgba(20,3,2,.72)'; g.fillRect(0, 0, 150, 26); g.fillRect(0, 0, 20, 190); });
  const door = cutout(150, 190, (g) => fur(g, [[0, 0], [150, 0], [150, 190], [0, 190]], [0, 0, 150, 190], (x) => 215 - 24 * Math.abs(x - 75) / 75, () => 1.57, { n: 2400, len: 22 }), { margin: 5 });
  const back = piece(160, 200, (g) => { g.fillStyle = WHITE; g.fillRect(0, 0, 160, 200); g.strokeStyle = '#c9c1a8'; g.lineWidth = 3; g.strokeRect(12, 12, 136, 176); });
  /** o: gaze [x, y] from -1 to 1, lid 0 open to 1 shut, tilt of the head, open 0..1 the chest door, wag, hold(c) what is in the chest, happy */
  return Object.assign((c, x, y, k, o = {}) => {
    const { gaze = [0, 0], lid = 0, tilt = 0, open = 0, wag = 0, hold, happy = 0, arm } = o;
    at(c, x, y, () => {
      c.scale(k, k);
      put(c, tail, 170, 330, { a: wag, pin: [-170, 95] });
      put(c, body, 0, 0);
      if (open > 0.01) {
        put(c, inside, 0, CHEST, { lift: 0, still: true });
        c.save(); c.beginPath(); c.rect(-75, CHEST - 95, 150, 190); c.clip(); hold?.(c); c.restore();
      }
      const turn = Math.cos(open * Math.PI * 0.86);
      put(c, turn > 0 ? door : back, -78, CHEST, { kx: turn, pin: [-78, 0], still: true, lift: open > 0.01 ? 0.7 : 0 });
      if (arm) put(c, paw, ...arm.at, { a: arm.a, pin: [0, 130] });
      at(c, 0, -400, () => {
        c.rotate(tilt);
        put(c, head, 0, -40, { lift: 0.8 });
        for (const s of [-1, 1]) eye(c, s * 98, -8, gaze, Math.max(lid, happy), happy);
        c.strokeStyle = WHITE; c.lineCap = 'round'; c.lineWidth = 4.5;
        for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(s * 88, 98 + i * 17); c.quadraticCurveTo(s * 200, 74 + i * 34, s * 322, 66 + i * 52); c.stroke(); }
      });
    });
  }, { head, body });
}
function eye(c, x, y, [gx, gy], lid, happy) {
  const s = Math.sign(x);
  at(c, x, y, () => {
    c.rotate(s * -0.14);
    if (lid > 0.85) { c.strokeStyle = INK; c.lineWidth = 11; c.lineCap = 'round'; c.beginPath(); happy ? c.arc(0, 26, 48, -2.6, -0.54) : c.arc(0, -26, 48, 0.54, 2.6); c.stroke(); return; }
    c.beginPath(); c.ellipse(0, 0, 60, 53, 0, 0, TAU); c.fillStyle = INK; c.fill();
    c.beginPath(); c.ellipse(0, 0, 50, 44 * (1 - lid), 0, 0, TAU); c.fillStyle = '#f4efdc'; c.fill();
    c.save(); c.clip();
    c.fillStyle = INK; c.beginPath(); c.ellipse(gx * 24, gy * 18, 19, 36, 0, 0, TAU); c.fill();
    c.fillStyle = WHITE; c.beginPath(); c.arc(gx * 24 + 9, gy * 18 - 15, 7, 0, TAU); c.fill();
    c.restore();
  });
}

// ---- the cat from the side, a puppet held by pins
export function sideCat() {
  const coat = (x, y) => stripes(148 - y * 0.32, 40, 1.3 * Math.sin((x + 0.25 * y) / 19) - 0.1);
  const body = cutout(560, 260, (g) => at(g, 280, 125, () => fur(g, curve([[-240, -20], [-190, -82], [-60, -92], [90, -84], [210, -100], [262, -40], [236, 40], [130, 74], [-20, 62], [-150, 88], [-226, 56]], 12, true), [-250, -110, 270, 100], (x, y) => coat(x, y) + (y > 45 ? 60 : 0), () => 3.0, { n: 9000 })));
  const leg = (w0, w1, l, foot) => cutout(130, l + 60, (g) => {
    fur(g, curve([[65 - w0, 26], [65, 4], [65 + w0, 26], [65 + w1, l], [65 + w1 - 2, l + 28], [65 - w1, l + 28], [65 - w1, l]], 8, true), [5, 0, 125, l + 40], (x, y) => stripes(142 - (x - 65) * 0.6, 48, Math.sin(y / 11) - 0.1), () => 1.57, { n: 2200, len: 16 });
    if (foot) { shape(g, [[65 - w1, l + 6], [65 + w1 + 8, l + 4], [65 + w1 + 34, l + 26], [65 + w1 + 20, l + 42], [65 - w1, l + 42]], grad(g, 0, l, 0, l + 44, 232, 170)); for (const x of [16, 28]) line(g, [[65 + w1 + x, l + 22], [65 + w1 + x - 2, l + 38]], 4, 60); }
  });
  const thigh = leg(56, 28, 104), shin = leg(26, 17, 92, true), arm = leg(40, 26, 100), fore = leg(25, 18, 92, true);
  const head = cutout(330, 330, (g) => at(g, 150, 180, () => {
    fur(g, runs([[72, -164], [90, -78], [108, -30], [128, 4], [130, 32], [104, 66], [50, 92], [-40, 96], [-106, 62], [-124, 0], [-112, -76], [-98, -166]], [[-98, -166], [-34, -116], [16, -116], [72, -164]]), [-130, -170, 140, 100], (x, y) => {
      const muzzle = Math.exp(-(((x - 92) / 46) ** 2) - ((y - 42) / 36) ** 2);
      return stripes(148 + 85 * muzzle, 42, y < -40 ? 1.3 * Math.cos(x / 11) : x < 10 ? 1.3 * Math.sin((y - x * 0.5) / 13) : 0);
    }, (x) => (x > 50 ? 0.4 : 2.8), { n: 6500, len: 17 });
    poly(g, [[-88, -142], [-40, -106], [-84, -92]], grey(50));
    poly(g, [[60, -140], [24, -110], [66, -92]], grey(50));
    poly(g, curve([[108, 6], [130, 8], [128, 24], [114, 26]], 6, true), grey(35));
    line(g, curve([[120, 28], [106, 48], [74, 46]], 6), 6, 30);
    oval(g, 54, -24, 40, 36, grey(12)); oval(g, 55, -24, 32, 29, grey(248)); oval(g, 65, -24, 12, 24, grey(6)); oval(g, 69, -34, 5, 5, grey(250));
  }), { cell: 6 });
  const tail = cutout(330, 420, (g) => {
    const p = curve([[290, 380], [180, 350], [110, 250], [120, 130], [80, 50]], 16);
    p.forEach(([x, y], i) => { const r = 31 - 11 * (i / p.length); oval(g, x, y, r, r, grey(Math.sin(i / 3.4) > 0.1 ? 46 : 140)); });
  });
  /** step: how far it has walked, in steps; gait 0 stands to 1 walks; nod, wag in radians; over(c) draws on top of the coat. */
  return Object.assign((c, x, y, k, { step = 0, gait = 1, nod = 0, wag = 0, over, ears } = {}) => at(c, x, y, () => {
    c.scale(k, k);
    const limb = (X, Y, up, low, p, hind, l0) => {
      const a = gait * 0.46 * Math.sin(p) + (hind ? -0.12 : 0.02), b = gait * 0.75 * Math.max(0, Math.cos(p)) * (hind ? 1 : 0.9) + (hind ? 0.2 : 0);
      at(c, X, Y, () => { c.rotate(-a); at(c, 0, l0, () => { c.rotate(b); put(c, low, 0, 0, { pin: [0, -(low.h / 2) + 28], lift: 0.5 }); }); put(c, up, 0, 0, { pin: [0, -(up.h / 2) + 32], lift: 0.5 }); });
    };
    const p = step * Math.PI;
    c.translate(0, -5 * gait * Math.abs(Math.sin(p)));
    limb(186, -200, arm, fore, p + 1.2, false, 88);
    limb(-150, -206, thigh, shin, p + 2.6 + Math.PI, true, 92);
    put(c, tail, -214, -276, { a: wag + 0.06 * Math.sin(p), pin: [126, 172], lift: 0.6 });
    put(c, body, 0, -250, { lift: 0.8 });
    limb(168, -206, arm, fore, p + 1.2 + Math.PI, false, 88);
    limb(-172, -210, thigh, shin, p + 2.6, true, 92);
    over?.(c);
    at(c, 236, -318, () => { c.rotate(nod + 0.03 * gait * Math.sin(p * 2)); put(c, head, 48, -28, { lift: 0.8 }); ears?.(c); });
  }), { head });
}

// ---- people
function face(g, { hat, glasses, hair = 40, moustache }) {
  shape(g, [[92, 170], [104, 90], [200, 52], [296, 90], [308, 170], [302, 300], [270, 390], [200, 430], [130, 390], [98, 300]], grad(g, 90, 0, 310, 0, 120, 232, 214, 130));
  for (const s of [-1, 1]) { oval(g, 200 + s * 112, 238, 17, 38, grey(s < 0 ? 120 : 165)); oval(g, 200 + s * 46, 214, 34, 18, grey(105)); oval(g, 200 + s * 46, 216, 21, 11, grey(240)); oval(g, 200 + s * 44, 216, 9, 10, grey(12)); line(g, curve([[200 + s * 18, 188], [200 + s * 50, 174], [200 + s * 84, 190]], 6), 12, hair); }
  line(g, curve([[206, 200], [216, 262], [228, 284], [204, 296], [182, 288]], 8), 7, 95);
  shape(g, [[222, 210], [238, 280], [226, 294], [214, 262]], grey(150));
  for (const s of [-1, 1]) line(g, curve([[200 + s * 44, 290], [200 + s * 66, 322], [200 + s * 62, 352]], 6), 5, 130);
  oval(g, 200, 408, 40, 9, grey(150));
  line(g, curve([[146, 344], [180, 337], [200, 341], [220, 337], [254, 344]], 6), 12, 60);
  line(g, [[160, 360], [240, 360]], 11, 145);
  if (moustache) shape(g, [[136, 330], [170, 306], [200, 314], [230, 306], [264, 330], [230, 332], [200, 326], [170, 332]], grey(30));
  if (glasses) { for (const s of [-1, 1]) bar(g, 200 + s * 50 - 42, 190, 84, 54, grad(g, 0, 190, 0, 246, 70, 5), 18); line(g, [[180, 204], [220, 204]], 9, 10); }
  if (hat) {
    shape(g, [[106, 118], [118, 20], [168, 0], [200, 16], [232, 0], [284, 20], [294, 118]], grad(g, 100, 0, 300, 0, 40, 150, 45));
    bar(g, 104, 84, 192, 36, grey(14), 4);
    shape(g, [[34, 132], [90, 108], [200, 116], [310, 108], [366, 132], [300, 152], [200, 158], [100, 152]], grad(g, 0, 108, 0, 158, 160, 34));
  } else shape(g, [[86, 196], [80, 96], [140, 30], [230, 22], [306, 70], [318, 196], [296, 150], [276, 104], [180, 112], [122, 98], [104, 146]], grad(g, 80, 0, 320, 0, 16, 90, 20));
}
/** A head cut at the mouth, so it can talk: head(c, x, y, k, {a, jaw}). x, y is the neck. */
export function talker(o) {
  const cut = 350, half = (top) => cutout(400, 450, (g) => { g.beginPath(); g.rect(-20, top ? -20 : cut, 440, top ? cut + 20 : 120); g.clip(); face(g, o); }, { cell: 6, margin: 8 }), up = half(true), low = half(false);
  return (c, x, y, k, { a = 0, jaw = 0 } = {}) => at(c, x, y, () => {
    c.rotate(a); c.scale(k, k);
    if (jaw > 0.02) { c.fillStyle = '#0d0b08'; c.fillRect(-58, -92, 116, 26 + 44 * jaw); }
    put(c, low, 0, 44 * jaw, { pin: [0, 200], lift: 0.4 });
    put(c, up, 0, 0, { a: -0.05 * jaw, pin: [0, 200], lift: 0.7 });
  });
}
export const suit = () => cutout(760, 520, (g) => {
  shape(g, [[10, 540], [30, 260], [120, 170], [290, 120], [380, 130], [470, 120], [640, 170], [730, 260], [750, 540]], grad(g, 0, 0, 760, 0, 20, 92, 70, 14));
  poly(g, [[320, 0], [440, 0], [452, 130], [380, 220], [308, 130]], grad(g, 320, 0, 440, 0, 90, 190, 110));
  poly(g, [[300, 116], [380, 200], [460, 116], [476, 200], [400, 530], [360, 530], [284, 200]], grey(238));
  poly(g, [[352, 196], [408, 196], [398, 236], [424, 470], [380, 520], [336, 470], [362, 236]], grad(g, 336, 0, 424, 0, 20, 110, 20));
  for (const s of [-1, 1]) { poly(g, [[380 + s * 92, 112], [380 + s * 176, 180], [380 + s * 150, 260], [380 + s * 184, 286], [380 + s * 26, 530], [380 + s * 70, 300]], grad(g, 0, 110, 0, 530, 100, 26)); line(g, [[380 + s * 176, 180], [380 + s * 150, 260], [380 + s * 184, 286], [380 + s * 26, 530]], 4, 5); }
  poly(g, [[540, 330], [636, 312], [640, 340], [544, 358]], grey(232));
});
/** A man in a trench coat on a bench, from the front. news: he holds a paper. */
export const sitter = (news) => cutout(420, 640, (g) => {
  for (const s of [-1, 1]) {
    poly(g, [[210 + s * 26, 340], [210 + s * 128, 340], [210 + s * 118, 580], [210 + s * 52, 580]], grad(g, 210 + s * 26, 0, 210 + s * 128, 0, 50, 100, 24));
    shape(g, [[210 + s * 46, 632], [210 + s * 46, 584], [210 + s * 90, 572], [210 + s * 132, 592], [210 + s * 136, 632]], grad(g, 0, 570, 0, 632, 120, 8));
  }
  shape(g, [[24, 330], [40, 140], [96, 64], [168, 34], [252, 34], [324, 64], [380, 140], [396, 330], [370, 420], [230, 400], [210, 440], [190, 400], [50, 420]], grad(g, 0, 0, 420, 0, 92, 214, 180, 80));
  poly(g, [[168, 26], [252, 26], [214, 150]], grey(240)); poly(g, [[200, 60], [222, 60], [226, 140], [212, 156], [198, 140]], grey(20));
  for (const s of [-1, 1]) { poly(g, [[210 + s * 44, 22], [210 + s * 112, 58], [210 + s * 70, 170], [210 + s * 4, 172]], grad(g, 0, 20, 0, 170, 225, 120)); line(g, [[210 + s * 112, 58], [210 + s * 70, 170], [210 + s * 4, 172]], 5, 40); }
  bar(g, 60, 268, 300, 34, grad(g, 0, 268, 0, 302, 90, 40)); bar(g, 184, 260, 54, 50, grey(215)); bar(g, 194, 272, 34, 26, grey(50));
  for (const y of [204, 238, 334]) for (const x of [176, 244]) oval(g, x, y, 8, 8, grey(30));
  if (news) {
    poly(g, [[44, 176], [206, 196], [206, 400], [44, 376]], grad(g, 44, 0, 206, 0, 238, 200)); poly(g, [[206, 196], [372, 176], [372, 376], [206, 400]], grad(g, 206, 0, 372, 0, 185, 242));
    bar(g, 62, 200, 128, 24, grey(20), 2); for (let i = 0; i < 9; i++) { bar(g, 62, 240 + i * 14, i % 3 ? 126 : 104, 5, grey(95), 0); bar(g, 226, 206 + i * 18, 62, 5, grey(95), 0); } bar(g, 298, 208, 60, 80, grey(80), 0);
    for (const x of [44, 372]) oval(g, x, 300, 24, 30, grad(g, 0, 270, 0, 330, 235, 130));
  } else for (const s of [-1, 1]) { line(g, curve([[210 + s * 158, 150], [210 + s * 168, 290], [210 + s * 60, 356]], 8), 58, 150); oval(g, 210 + s * 34, 362, 36, 24, grad(g, 0, 340, 0, 386, 235, 130)); }
});

// ---- the park
export const bench = () => cutout(960, 420, (g) => {
  for (const x of [90, 450, 810]) { bar(g, x, 40, 34, 370, grad(g, x, 0, x + 34, 0, 60, 120, 20)); }
  for (let i = 0; i < 4; i++) bar(g, 10, 30 + i * 46, 940, 34, grad(g, 0, 30 + i * 46, 0, 64 + i * 46, 206, 120));
  bar(g, 0, 236, 960, 44, grad(g, 0, 236, 0, 280, 225, 90));
});
export const tree = (seed) => cutout(520, 980, (g) => {
  poly(g, [[222, 460], [300, 460], [318, 980], [196, 980]], grad(g, 196, 0, 318, 0, 30, 120, 25));
  for (let i = 0; i < 46; i++) { const a = i * 2.4, r = 190 * Math.sqrt((46 - i) / 46), x = 260 + r * Math.cos(a), y = 280 + 1.15 * r * Math.sin(a), q = 62 + 22 * noise(i, seed); oval(g, x, y, q, q * 0.85, glow(g, x, y, q, 165 - 0.1 * y + 20 * noise(i * 2, seed), 40)); }
});

/** The same tree from above, for maps. */
export const crown = (seed) => cutout(230, 230, (g) => {
  for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 78 * Math.sqrt((26 - i) / 26), x = 115 + r * Math.cos(a), y = 115 + r * Math.sin(a), q = 30 + 8 * noise(i, seed); oval(g, x, y, q, q, glow(g, x, y, q, 185 - i, 45)); }
}, { cell: 6 });

// ---- cars
export const van = () => cutout(900, 470, (g) => {
  shape(g, [[14, 400], [14, 250], [60, 214], [132, 60], [170, 30], [860, 30], [884, 60], [884, 400]], grad(g, 0, 30, 0, 400, 205, 150, 60), 5);
  poly(g, [[88, 210], [150, 76], [262, 76], [262, 210]], grad(g, 88, 76, 262, 210, 25, 120, 30));
  line(g, [[282, 40], [282, 390]], 5, 25); line(g, [[14, 268], [884, 268]], 9, 235);
  bar(g, 292, 226, 40, 12, grey(20)); oval(g, 32, 300, 20, 26, grey(245)); bar(g, 0, 372, 900, 34, grad(g, 0, 372, 0, 406, 210, 60));
  for (const x of [190, 720]) { oval(g, x, 396, 92, 88, grey(10)); }
  for (const x of [380, 420, 460]) line(g, [[x, 110], [x + 24, 110]], 6, 40);
  g.fillStyle = grey(25); g.font = '400 58px Anton'; g.fillText('FRESH FISH', 372, 212);
});
export const wheel = () => cutout(150, 150, (g) => {
  oval(g, 75, 75, 74, 74, grey(18)); oval(g, 75, 75, 50, 50, glow(g, 75, 75, 50, 240, 110)); oval(g, 75, 75, 15, 15, grey(40));
  for (let i = 0; i < 6; i++) oval(g, 75 + 33 * Math.cos((i / 6) * TAU), 75 + 33 * Math.sin((i / 6) * TAU), 7, 7, grey(45));
}, { margin: 6 });
/** A cab that drives to the left. */
export const cab = () => cutout(980, 430, (g) => {
  shape(g, [[12, 340], [14, 226], [60, 200], [250, 178], [340, 60], [400, 40], [660, 40], [740, 70], [830, 180], [950, 200], [970, 240], [966, 340]], grad(g, 0, 40, 0, 340, 246, 214, 120), 7);
  poly(g, [[284, 178], [360, 78], [500, 74], [500, 178]], grad(g, 284, 74, 500, 178, 30, 130, 25)); poly(g, [[524, 74], [660, 74], [712, 96], [772, 178], [524, 178]], grad(g, 524, 74, 772, 178, 30, 110, 20));
  for (let i = 0; i < 34; i++) for (const j of [0, 1]) if ((i + j) % 2) g.fillStyle = grey(12), g.fillRect(56 + i * 26, 214 + j * 24, 26, 24);
  line(g, [[512, 60], [512, 336]], 5, 40); line(g, [[276, 190], [276, 330]], 5, 60); bar(g, 530, 276, 44, 12, grey(40));
  oval(g, 34, 262, 24, 28, grey(250)); oval(g, 34, 262, 14, 17, grey(150)); bar(g, 0, 318, 980, 34, grad(g, 0, 318, 0, 352, 235, 70), 14);
  bar(g, 454, 2, 150, 46, grey(12)); g.fillStyle = grey(250); g.font = '400 40px Anton'; g.fillText('TAXI', 490, 41);
  for (const x of [196, 770]) oval(g, x, 340, 92, 86, grey(8));
});

// ---- spy gear, on red paper so the eye finds it
export const mic = () => cutout(190, 330, (g) => {
  bar(g, 72, 190, 46, 130, grad(g, 72, 0, 118, 0, 30, 170, 20)); bar(g, 40, 168, 110, 34, grad(g, 40, 0, 150, 0, 40, 210, 30));
  bar(g, 22, 8, 146, 170, grad(g, 22, 0, 168, 0, 70, 245, 60), 70);
  for (let i = 0; i < 7; i++) line(g, [[36, 38 + i * 19], [154, 38 + i * 19]], 7, 20);
  bar(g, 84, 10, 22, 164, grey(225), 8);
}, REDPRINT);
export const box = () => cutout(230, 160, (g) => {
  bar(g, 6, 20, 218, 134, grad(g, 0, 20, 0, 154, 245, 120), 14); for (const [x, y] of [[26, 40], [204, 40], [26, 134], [204, 134]]) oval(g, x, y, 8, 8, grey(20));
  for (let i = 0; i < 8; i++) line(g, curve([[62 + i * 9, 62], [70 + i * 9, 86], [62 + i * 9, 112]], 5), 5, 20); oval(g, 172, 74, 20, 20, glow(g, 172, 74, 20, 255, 60)); bar(g, 150, 108, 46, 16, grey(20)); line(g, [[190, 24], [190, 2]], 9, 30);
}, REDPRINT);
export function recorder() {
  const case_ = cutout(860, 760, (g) => {
    bar(g, 6, 6, 848, 748, grad(g, 0, 0, 860, 760, 170, 60, 34), 34); bar(g, 40, 40, 780, 440, grad(g, 0, 40, 0, 480, 218, 150), 18);
    line(g, curve([[110, 400], [330, 456], [430, 440], [530, 456], [750, 400]], 10), 7, 30); bar(g, 356, 396, 148, 70, grad(g, 0, 396, 0, 466, 90, 20));
    bar(g, 60, 520, 300, 190, grey(240), 12); for (let i = 0; i < 11; i++) { const a = -2.5 + i * 0.186; line(g, [[210 + 120 * Math.cos(a), 690 + 120 * Math.sin(a)], [210 + 140 * Math.cos(a), 690 + 140 * Math.sin(a)]], i > 7 ? 9 : 5, 25); }
    for (const x of [450, 580, 710]) { oval(g, x + 25, 580, 44, 44, glow(g, x + 25, 580, 44, 235, 40)); line(g, [[x + 25, 580], [x + 45, 550]], 8, 10); bar(g, x - 12, 654, 76, 44, grad(g, 0, 654, 0, 698, 230, 100)); }
  });
  const reel = cutout(330, 330, (g) => {
    oval(g, 165, 165, 163, 163, glow(g, 165, 165, 163, 245, 130)); oval(g, 165, 165, 112, 112, grey(28));
    for (let i = 0; i < 3; i++) { const a = (i / 3) * TAU; poly(g, [0.42, -0.42].flatMap((d) => [[165 + 40 * Math.cos(a + d * 1.6), 165 + 40 * Math.sin(a + d * 1.6)], [165 + 150 * Math.cos(a + d), 165 + 150 * Math.sin(a + d)]].slice()).sort((p, q) => Math.atan2(p[1] - 165 - 95 * Math.sin(a), p[0] - 165 - 95 * Math.cos(a)) - Math.atan2(q[1] - 165 - 95 * Math.sin(a), q[0] - 165 - 95 * Math.cos(a))), grey(214)); }
    oval(g, 165, 165, 46, 46, grey(235)); oval(g, 165, 165, 14, 14, grey(20));
  }, { margin: 6 });
  /** level 0..1 moves the needle. */
  return (c, x, y, k, t, level) => at(c, x, y, () => {
    c.scale(k, k); put(c, case_, 0, 0, { lift: 1.4 });
    for (const X of [-210, 210]) put(c, reel, X, -150, { a: t * 3.2, k: X < 0 ? 1 : 0.94, lift: 0.7 });
    const a = -2.5 + 1.9 * level; c.strokeStyle = RED; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); c.moveTo(-220, 306); c.lineTo(-220 + 124 * Math.cos(a), 306 + 124 * Math.sin(a)); c.stroke();
  });
}
export const mug = (text) => cutout(230, 230, (g) => {
  g.lineWidth = 26; g.strokeStyle = grey(120); g.beginPath(); g.arc(178, 116, 46, -1.5, 1.5); g.stroke();
  bar(g, 6, 20, 172, 206, grad(g, 6, 0, 178, 0, 110, 250, 215, 90), 18); oval(g, 92, 24, 84, 17, grey(35));
  g.fillStyle = grey(15); g.font = '400 58px Anton'; g.textAlign = 'center'; g.fillText(text, 92, 146);
}, { cell: 5.5 });
