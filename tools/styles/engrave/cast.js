// The animals and things of Creature Mechanics, made once as scratched pictures and moved in parts.
import { noise, path, curve, clamp, mix, rng, TAU } from '../lib.js';
import { BOARD, DEEP, CUT, DIM, FAINT, AMBER, cut, sweep, engrave, round, oval, disc, sprite, put, once, pin } from './engrave.js';

// ---- feathers
/** A feather along +x from 0, 0. bars darken the vane, comb puts the amber fringe on the leading edge (lead = -1 or 1). */
export function feather(c, len, wide, { bars = 0, step = 7, lead = -1, comb = 0, ink = CUT, tip = 0 } = {}) {
  const half = (u, s) => wide * (s === lead ? 0.36 : 0.64) * Math.min(1, (u * 5.5) ** 0.6) * Math.sqrt(Math.max(0, 1 - u ** 7)), edge = (s) => Array.from({ length: 25 }, (_, i) => [len * (i / 24), s * half(i / 24, s)]);
  path(c, [...edge(1), ...edge(-1).reverse()], true); c.fillStyle = BOARD; c.fill();
  for (const s of [1, -1])
    for (let d = len * 0.05; d < len * 0.985; d += step) {
      const u = d / len, h = half(u, s), dark = (bars && Math.sin(u * bars * TAU + 0.6) > 0.35) || (tip && u > 1 - tip), run = Math.min(len * 0.985 - d, h * 0.8);
      if (h < 2) continue;
      const p = [];
      for (let i = 0; i <= 5; i++) { const v = i / 5, x = d + run * v ** 1.3; p.push([x, s * half(Math.min(1, x / len), s) * v * 0.97]); }
      cut(c, p, step * (dark ? 0.2 : 0.62) * (s === lead ? 1 : 0.76), dark ? DIM : ink);
    }
  path(c, [[0, 0], [len * 0.96, 0]]); c.strokeStyle = BOARD; c.lineWidth = 7; c.stroke();
  cut(c, [[0, 0], [len * 0.3, 0], [len * 0.6, 0], [len * 0.97, 0]], 4.6, ink);
  path(c, edge(-lead)); c.strokeStyle = ink; c.lineWidth = 1.8; c.stroke();
  if (comb) for (let d = len * 0.1; d < len * 0.97; d += 8) { const q = lead * half(d / len, lead); cut(c, [[d, q], [d + 7, q + lead * 9 * comb], [d + 17, q + lead * 15 * comb]], 5, AMBER); }
}
const quill = (len, wide, o) => sprite(len + 24, wide * 1.3 + 44, 12, wide * 0.65 + 22, (g) => { g.shadowColor = '#020806'; g.shadowBlur = 12; g.fillStyle = BOARD; path(g, oval(len / 2, 0, len * 0.46, wide * 0.3), true); g.fill(); g.shadowBlur = 0; feather(g, len, wide, o); });
const PLUMES = {
  owl: once(() => ({ first: quill(470, 92, { bars: 4.5, step: 6.5, comb: 1 }), long: quill(470, 92, { bars: 4.5, step: 6.5 }), mid: quill(385, 100, { bars: 3.5, step: 6.5 }), c1: quill(190, 62, { bars: 2, step: 5.5 }), c2: quill(125, 50, { step: 5.5 }), c3: quill(78, 38, { step: 5 }) })),
  pigeon: once(() => ({ first: quill(440, 78, { step: 9, ink: DIM, tip: 0.3 }), long: quill(440, 78, { step: 9, ink: DIM, tip: 0.3 }), mid: quill(310, 92, { step: 9, tip: 0.3 }), c1: quill(180, 64, { step: 8, tip: 0.5 }), c2: quill(120, 50, { step: 7.5 }), c3: quill(74, 38, { step: 7 }) })),
};
PLUMES.fish = once(() => ({ ...PLUMES.owl(), first: PLUMES.owl().long }));

/** The right wing, its shoulder at 0, 0. lift: 1 held up, 0 level, -1 pressed down. */
export function wing(c, lift, kind = 'owl') {
  const P = PLUMES[kind](), base = mix(0.1, -0.86, (lift + 1) / 2), bend = [0.12 * lift, 0, -0.1 - 0.16 * lift, -0.26 * lift], seg = [145, 165, 140, 62];
  let x = 0, y = 0; const key = [[0, 0]];
  seg.forEach((l, i) => { const a = base + bend[i]; x += l * Math.cos(a); y += l * Math.sin(a); key.push([x, y]); });
  const arm = curve(key, 12), on = (u) => arm[Math.round(clamp(u) * (arm.length - 1))], fan = [], turnIn = 0.34 * Math.max(0, -lift + 0.2);
  for (let i = 0; i < 10; i++) { const u = i / 9; fan.push([on(1 - u * 0.28), base - 0.14 + bend[3] * (1 - u) + (1.72 - turnIn) * u ** 0.86, (470 - 60 * Math.abs(u - 0.35) - 50 * u) / 470, i ? P.long : P.first]); }
  for (let i = 0; i < 9; i++) { const u = i / 8; fan.push([on(0.72 - u * 0.68), base + 1.62 - turnIn + 0.62 * u, (385 - 70 * u) / 385, P.mid]); }
  for (const [[X, Y], a, k, s] of fan.reverse()) put(c, s, X, Y, { a, kx: k, ky: 1 });
  for (const [n, s, lag] of [[17, P.c1, 0], [19, P.c2, 4], [22, P.c3, 10]])
    for (let i = n; i >= 0; i--) { const u = i / n, [X, Y] = on(u); put(c, s, X - lag * 0.3, Y - lag, { a: base + 2.24 - turnIn * 0.6 - 2.0 * u ** 1.5, kx: 0.86 + 0.3 * u, ky: 1 }); }
}
const tails = (kind) => once(() => sprite(420, 300, 210, 20, (g) => { for (const i of [-3, 3, -2, 2, -1, 1, 0]) pin(g, i * 18, 0, 1, Math.PI / 2 - i * 0.15, (q) => feather(q, 235, 84, kind === 'pigeon' ? { step: 9, ink: DIM, tip: 0.25 } : { bars: 3.5, step: 6.5 })); }));
const TAIL = { owl: tails('owl'), pigeon: tails('pigeon') }; TAIL.fish = TAIL.owl;
const breasts = (kind) => once(() => sprite(360, 480, 180, 230, (g) => {
  disc(g, 0, 0, 146, BOARD, 215);
  const L = round(0, -10, 175, 260, 0.35, 0.75);
  for (let j = 11; j >= 0; j--) {
    const y = -170 + j * 30, w = 148 * Math.sqrt(Math.max(0.05, 1 - ((y + 35) / 235) ** 2)), n = Math.max(2, Math.round(w / 17));
    for (let i = 0; i <= n; i++) {
      const u = ((i + (j % 2) / 2) / n) * 2 - 1; if (Math.abs(u) > 1) continue;
      pin(g, u * w, y, 1, Math.PI / 2 - u * 0.5, (q) => { q.globalAlpha = 1; feather(q, 62, 37, { step: mix(7.5, 4.2, L(u * w, y)), ink: L(u * w, y) < 0.5 ? DIM : CUT }); if (kind === 'owl' && (i + j) % 3 === 0) disc(q, 48, 0, 4.6, BOARD); if (kind === 'fish') cut(q, [[20, 0], [38, 0], [56, 0]], 9, BOARD); });
    }
  }
}));
const BREAST = { owl: breasts('owl'), pigeon: breasts('pigeon'), fish: breasts('fish') };
/** One foot with its claws at the bottom; close: 0 open, 1 shut. */
export function foot(c, close = 0, claw = CUT) {
  for (const k of [-1, 1, 0]) {
    const o = k * mix(46, 23, close), q = mix(1, 0.25, close);
    sweep(c, [[0, 0], [o * 0.9, 45], [o * 1.25 * q + o * 0.2, 88], [o * q, 120]], 19);
    sweep(c, [[o * 1.1 * q, 84], [o * 1.3 * q, 116], [o * 0.7 * q - 4, 142]], 11, claw);
  }
}

/** The striking foot, large: feathered leg, four toes and long claws. close: 0 spread, 1 shut round what is under it at 0, 250. */
const LEG = once(() => sprite(260, 760, 130, 700, (g) => {
  engrave(g, curve([[-104, -700], [104, -700], [72, -300], [40, 10], [-40, 10], [-72, -300]], 8, true), () => 0, { edge: 0 });
  for (let j = 20; j >= 0; j--) for (let i = -3; i <= 3; i++) { const y = -690 + j * 33, w = mix(92, 34, j / 20), x = ((i + (j % 2) / 2) / 3.5) * w; pin(g, x, y, 1, Math.PI / 2 - x * 0.002, (q) => feather(q, 66, 34, { step: 5.5, ink: x > w * 0.35 ? DIM : CUT })); }
}));
const TOE = once(() => sprite(360, 110, 20, 55, (g) => { engrave(g, curve([[-12, -30], [90, -34], [200, -26], [300, -20], [310, 14], [200, 26], [90, 30], [-12, 30]], 8, true), (x, y) => 0.85 - (y + 34) / 90, { a: 1.5, gap: 8 }); for (let x = 20; x < 300; x += 26) cut(g, [[x, -32], [x + 6, -12], [x + 2, 6]], 6, BOARD); }));
const CLAW = once(() => sprite(230, 190, 30, 60, (g) => { engrave(g, curve([[-16, -28], [60, -34], [134, 6], [176, 90], [104, 46], [40, 24], [-16, 22]], 8, true), (x, y) => 0.95 - (y + 30) / 260, { a: 0.5, gap: 8, ink: AMBER, edge: 4 }); }));
/** part: 'back' is the leg and two toes that go behind the catch, 'front' the two that come round it. */
export function strike(c, x, y, k, close, part) {
  pin(c, x, y, k, 0, () => {
    const toe = (out, side, kk) => pin(c, side * 14, 0, [side * kk, kk], 0, () => { c.rotate(mix(out, out + 0.16, close)); put(c, TOE(), 0, 0, { kx: 0.62, ky: 1 }); c.translate(182, 0); c.rotate(mix(0.25, 0.72, close)); put(c, TOE(), 0, 0, { kx: 0.5, ky: 0.86 }); c.translate(146, 0); c.rotate(mix(0.2, 0.62, close)); put(c, CLAW()); });
    if (part === 'front') { for (const s of [-1, 1]) toe(0.2, s, 1); return; }
    for (const s of [-1, 1]) toe(0.78, s, 0.86);
    put(c, LEG());
  });
}

// ---- heads
const heart = (a) => { const v = Math.sin(a), h = Math.cos(a); return [158 * h * (1 + 0.05 * Math.cos(4 * a)) * (v > 0.3 ? 1 - 0.2 * (v - 0.3) : 1), 150 * v * (v < 0 ? 1 - 0.3 * Math.exp(-((h / 0.25) ** 2)) : 1 + 0.16 * (1 - Math.abs(h)))]; };
/** The face that gathers sound: two bowls of scratches with a ridge between them. ink can be a colour for the whole face. */
export function facePlate(g, ink = CUT, rim = true) {
  const X = 0, Y = 0;
  path(g, Array.from({ length: 90 }, (_, i) => heart((i / 90) * TAU).map((q, k) => q * (k ? 1.15 : 1.17))), true); g.fillStyle = BOARD; g.fill();
  if (rim) for (let i = 0; i < 116; i++) { const [x, y] = heart((i / 116) * TAU); cut(g, [1, 1.05, 1.1, 1.16].map((k) => [x * k, y * k]), i % 2 ? 7 : 4, ink); }
  for (const s of [-1, 1]) for (let i = 0; i < 92; i++) {
    const a = (i / 92) * TAU, ex = s * 64, ey = -12, p = [];
    for (let k = 0; k <= 8; k++) { const r = 38 + k * 16, x = ex + r * Math.cos(a), y = ey + r * Math.sin(a) * 1.03, [bx, by] = heart(Math.atan2(y / 150, x / 158)); if ((x - X) * s < 7 || Math.hypot(x, y) > Math.hypot(bx, by) * 0.96) break; p.push([x, y - Y]); }
    if (p.length > 1) cut(g, p, i % 2 ? 6 : 3.4, ink);
  }
  for (let i = 0; i < 15; i++) for (const s of [-1, 1]) cut(g, [[0, -92 + i * 7], [s * 5, -84 + i * 7], [s * 9, -70 + i * 7]], 4, ink);
}
const HEAD = {
  owl: once(() => sprite(420, 400, 210, 200, (g) => facePlate(g))),
  fish: once(() => sprite(460, 480, 230, 260, (g) => {
    for (const s of [-1, 1]) for (let i = 5; i >= 0; i--) pin(g, s * (70 + i * 16), -95 + i * 10, 1, -Math.PI / 2 + s * (0.35 + i * 0.2), (q) => feather(q, 150 - i * 12, 34, { step: 6, bars: 1.5 }));
    engrave(g, oval(0, 0, 172, 150), round(0, 0, 200, 175, 0.2, 0.7), { a: 1.3, gap: 9 });
    for (let j = 0; j < 7; j++) for (let i = 0; i < 9; i++) { const x = (i - 4) * 36 + (j % 2) * 18, y = -110 + j * 36; if (Math.hypot(x / 160, y / 138) < 0.95) cut(g, [[x, y], [x, y + 14], [x, y + 30]], 9, BOARD); }
    for (const s of [-1, 1]) for (let i = 0; i < 60; i++) { const a = (i / 60) * TAU; cut(g, [46, 60, 76, 90].map((r) => [s * 66 + r * Math.cos(a), -8 + r * Math.sin(a)]), 5); }
  })),
  pigeon: once(() => sprite(300, 320, 150, 150, (g) => {
    engrave(g, curve([[0, -96], [72, -62], [84, 10], [104, 130], [0, 164], [-104, 130], [-84, 10], [-72, -62]], 8, true), round(-6, -20, 130, 170, 0.14, 0.85), { a: 0.05, gap: 9, bow: 0.5 });
  })),
};
/** An owl's head from the front, 0, 0 between the eyes' middle. look: where the eyes point; lid: 1 shut. */
export function head(c, { kind = 'owl', look = [0, 0], tilt = 0, lid = 0, k = 1, wide = 1 } = {}) {
  c.save(); c.rotate(tilt); c.scale(k, k);
  put(c, HEAD[kind]());
  const lx = look[0] * 7, ly = look[1] * 7;
  if (kind === 'pigeon') {
    for (const s of [-1, 1]) { disc(c, s * 60 + lx, -28, 21, BOARD); disc(c, s * 60 + lx, -28, 16, CUT); disc(c, s * 60 + lx, -28, 10, DEEP); disc(c, s * 60 + lx - 3, -32, 3, '#fff'); if (lid > 0.5) disc(c, s * 60 + lx, -28, 17, DIM); }
    disc(c, 0, 8, 22, BOARD, 32); disc(c, -9, -6, 11, CUT, 9); disc(c, 9, -6, 11, CUT, 9); cut(c, [[0, -2], [1, 14], [0, 40]], 24);
    c.restore(); return;
  }
  for (const s of [-1, 1]) {
    const x = s * 64 + lx, y = -12 + ly, r = 31 * wide;
    disc(c, s * 64, -12, 40, BOARD);
    if (kind === 'fish') { disc(c, x, y, 36, '#e8cf7a'); disc(c, x, y, 20, DEEP); } else { disc(c, x, y, r + 4, DIM, r + 1, s * 0.5); disc(c, x, y, r, DEEP, r - 3, s * 0.5); }
    disc(c, x - 10, y - 11, 7.5, '#fff'); disc(c, x + 9, y + 11, 3, DIM);
    if (lid > 0.02) { c.save(); c.beginPath(); c.ellipse(s * 64, -12, 39, 39, 0, 0, TAU); c.clip(); c.fillStyle = BOARD; c.fillRect(s * 64 - 42, -54, 84, 82 * lid); for (let i = -4; i <= 4; i++) cut(c, [[s * 64 + i * 9, -52], [s * 64 + i * 9, -52 + 36 * lid], [s * 64 + i * 8, -54 + 78 * lid]], 5); c.restore(); }
  }
  path(c, curve([[0, -6], [18, 30], [6, 78], [0, 88], [-6, 78], [-18, 30]], 8, true), true); c.fillStyle = BOARD; c.lineWidth = 9; c.strokeStyle = BOARD; c.stroke(); c.fillStyle = CUT; c.fill();
  for (let i = 0; i < 6; i++) cut(c, [[3 + i * 0.5, 16 + i * 11], [10, 21 + i * 10.5], [17 - i * 1.6, 26 + i * 10]], 3.4, BOARD);
  c.restore();
}

/** A bird coming at you. 0, 0 is the middle of its breast. */
export function flyer(c, x, y, k, { kind = 'owl', lift = 0.5, a = 0, feet = 0, close = 0, claw = CUT, ...h } = {}) {
  pin(c, x, y, k, a, () => {
    for (const s of [-1, 1]) pin(c, s * 92, -130, [s, 1], 0, () => wing(c, lift, kind));
    put(c, TAIL[kind](), 0, 130, { kx: kind === 'pigeon' ? 0.8 : 1, ky: 1 });
    put(c, BREAST[kind](), 0, 0, { kx: kind === 'pigeon' ? 0.9 : 1, ky: kind === 'pigeon' ? 0.86 : 1 });
    for (const s of [-1, 1]) pin(c, s * 60, 165 + 20 * feet, 1 + 0.35 * feet, 0, () => foot(c, close, claw));
    pin(c, 0, kind === 'pigeon' ? -205 : -235, 1, -a * 0.8, () => head(c, { kind, ...h }));
  });
}
const SIT = once(() => sprite(460, 720, 230, 90, (g) => {
  for (const i of [-1, 1, 0]) pin(g, i * 26, 380, 1, Math.PI / 2 - i * 0.1, (q) => feather(q, 210, 78, { bars: 3, step: 6.5 }));
  engrave(g, curve([[0, -40], [130, 30], [158, 200], [110, 400], [0, 470], [-110, 400], [-158, 200], [-130, 30]], 10, true), () => 0, { edge: 0 });
  const L = round(-10, 170, 190, 330, 0.3, 0.8);
  for (let j = 15; j >= 0; j--) { const y = 0 + j * 28, w = 142 * Math.sqrt(Math.max(0.05, 1 - ((y - 180) / 290) ** 2)), n = Math.max(2, Math.round(w / 17)); for (let i = 0; i <= n; i++) { const u = ((i + (j % 2) / 2) / n) * 2 - 1; if (Math.abs(u) <= 1) pin(g, u * w, y, 1, Math.PI / 2 - u * 0.25, (q) => { feather(q, 62, 37, { step: mix(7.5, 4.4, L(u * w, y)), ink: L(u * w, y) < 0.5 ? DIM : CUT }); if ((i + j) % 3 === 0) disc(q, 48, 0, 4.6, BOARD); }); } }
  for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) pin(g, s * (150 - i * 9), 150 + i * 14, [s, 1], 0, (q) => { q.rotate(1.62 + i * 0.05); feather(q, 330 - i * 14, 66, { bars: 3.5, step: 6.5, lead: -1 }); }); for (let j = 4; j >= 0; j--) for (let i = 0; i < 4; i++) pin(g, s * (164 - i * 22 - (j % 2) * 9 - 4 * Math.abs(j - 2)), 24 + j * 36, [s, 1], 0, (q) => { q.rotate(1.6 + i * 0.06); feather(q, 92, 44, { step: 5.2 }); }); }
}));
/** An owl sitting: 0, 0 is the neck, its feet at 0, 465. */
export function sitter(c, x, y, k, { a = 0, bob = 0, headK = 1, puff = 1, ...h } = {}) {
  pin(c, x, y, k, a, () => {
    put(c, SIT(), 0, 0, { kx: puff, ky: 1 });
    for (const s of [-1, 1]) pin(c, s * 50, 425, 0.62, 0, () => foot(c, 0.5));
    pin(c, 0, -70 + bob, headK, 0, () => head(c, h));
  });
}
export const branch = once(() => sprite(1400, 200, 700, 100, (g) => { engrave(g, curve([[-700, -20], [-300, -34], [120, -26], [700, -60], [700, 20], [200, 44], [-250, 30], [-700, 56]], 10, true), (x, y) => 0.9 - (y + 40) / 95, { a: -0.02, gap: 9, rough: 0.5 }); for (const [x, y] of [[-420, 4], [90, 10], [430, -18]]) for (let r = 8; r < 30; r += 8) cut(g, oval(x, y, r * 1.7, r, 0, 30), 3, BOARD); }));

// ---- a pigeon from the side, with its coat
const WALKER = once(() => sprite(760, 620, 380, 330, (g) => {
  for (let i = 3; i >= 0; i--) pin(g, -190, 60 - i * 6, 1, 2.86 + i * 0.07, (q) => feather(q, 190, 56, { step: 9, ink: DIM, tip: 0.3 }));
  engrave(g, curve([[-215, 40], [-120, -90], [30, -140], [110, -200], [170, -235], [236, -190], [222, -110], [215, 0], [130, 120], [-40, 150], [-160, 105]], 10, true), round(20, -40, 260, 240, 0.12, 0.9), { a: 0.35, gap: 10, bow: 0.3 });
  // the coat: amber, because it makes the noise
  engrave(g, curve([[-235, 62], [-140, -105], [20, -158], [118, -205], [214, -128], [226, 10], [140, 134], [-40, 170], [-180, 132]], 10, true), (x, y) => 0.24 + 0.72 * round(10, -50, 270, 250, 0, 1)(x, y) * (0.72 + 0.4 * Math.sin(x / 26 + y / 60)), { a: 0.95, gap: 11, ink: AMBER, edge: 5 });
  engrave(g, curve([[70, -180], [126, -222], [224, -140], [206, -96], [140, -130]], 8, true), () => 0.75, { a: -0.9, gap: 10, ink: AMBER, edge: 5 });
  for (const [x, y] of [[196, -70], [206, 0], [180, 66]]) { disc(g, x, y, 12, BOARD); disc(g, x, y, 8, CUT); }
  engrave(g, curve([[120, -215], [160, -292], [230, -296], [258, -232], [222, -160], [150, -160]], 8, true), round(185, -230, 90, 90, 0.15, 0.9), { a: 0.2, gap: 8 });
  g.fillStyle = CUT; path(g, [[250, -256], [318, -228], [248, -212]], true); g.fill(); disc(g, 256, -250, 12, CUT, 8);
  disc(g, 212, -250, 17, BOARD); disc(g, 212, -250, 13, CUT); disc(g, 213, -250, 8, DEEP); disc(g, 210, -253, 2.6, '#fff');
}));
const SLEEVE = once(() => sprite(360, 260, 20, 60, (g) => { engrave(g, curve([[0, -40], [120, -46], [250, 20], [318, 110], [250, 150], [130, 128], [10, 74]], 9, true), (x, y) => 0.3 + 0.6 * (0.5 + 0.5 * Math.sin(x / 17 - y / 30)), { a: 0.35, gap: 11, ink: AMBER, edge: 5 }); }));
/** step: walking phase; swish: the sleeve's angle. */
export function coatPigeon(c, x, y, k, step, swish) {
  pin(c, x, y + 8 * Math.abs(Math.sin(step)), k, 0, () => {
    for (const s of [0, 1]) { const q = step + s * Math.PI, X = 46 * Math.sin(q), up = Math.max(0, Math.cos(q)) * 34; sweep(c, [[10 + s * 30, 140], [14 + s * 30 + X * 0.4, 190 - up * 0.3], [s * 30 + X, 250 - up]], 17); for (const d of [-26, 6, 36]) sweep(c, [[s * 30 + X, 248 - up], [s * 30 + X + d * 0.6, 256 - up], [s * 30 + X + d, 262 - up]], 11); }
    put(c, WALKER());
    pin(c, 120, -90, [-1, 1], 0, () => put(c, SLEEVE(), 0, 0, { a: swish }));
  });
}

// ---- mouse
const MOUSE = once(() => sprite(420, 460, 210, 240, (g) => {
  engrave(g, curve([[0, -60], [92, -10], [138, 110], [110, 196], [0, 212], [-110, 196], [-138, 110], [-92, -10]], 9, true), round(-10, 70, 165, 190, 0.12, 0.95), { a: 1.35, gap: 8, bow: 0.35 });
  engrave(g, oval(0, 130, 62, 74), () => 0.9, { a: 1.5, gap: 9, edge: 0 });
}));
const SNOUT = once(() => sprite(260, 240, 130, 120, (g) => engrave(g, curve([[0, -92], [72, -62], [88, 10], [44, 74], [0, 96], [-44, 74], [-88, 10], [-72, -62]], 9, true), round(-6, -10, 112, 120, 0.2, 0.9), { a: 1.45, gap: 7.5, bow: 0.25 })));
const EAR = once(() => sprite(200, 200, 100, 150, (g) => { engrave(g, oval(0, -60, 72, 82), round(0, -60, 90, 100, 0.3, 0.8), { a: 1.2, gap: 8 }); engrave(g, oval(4, -52, 48, 58), () => 0.16, { a: 1.57, gap: 9, ink: DIM, edge: 2 }); }));
/** A mouse facing you, 0, 0 in its middle. ears: two angles; nib: 1 while it chews. */
export function mouse(c, x, y, k, { ears = [0, 0], look = [0, 0], t = 0, nib = 1, tilt = 0, fear = 0 } = {}) {
  pin(c, x, y, k, 0, () => {
    sweep(c, [[90, 180], [190, 200], [230, 140 + 12 * Math.sin(t * 2)], [200, 70], [240, 20 + 10 * Math.sin(t * 2 + 1)]], 13, DIM);
    put(c, MOUSE());
    for (const s of [-1, 1]) sweep(c, [[s * 70, 196], [s * 90, 212], [s * 122, 214]], 24);
    pin(c, 0, -70, 1, tilt, () => {
      for (const s of [-1, 1]) pin(c, s * 62, -52, [s, 1], s * 0.5 + ears[(s + 1) / 2], () => put(c, EAR()));
      put(c, SNOUT());
      for (const s of [-1, 1]) { const r = 17 + 6 * fear; disc(c, s * 40, -12, r + 5, BOARD); disc(c, s * 40, -12, r, DEEP); path(c, oval(s * 40, -12, r + 1, r + 1), true); c.strokeStyle = CUT; c.lineWidth = 2.5; c.stroke(); disc(c, s * 40 - 5 + look[0] * 5, -18 + look[1] * 5, 5.5, '#fff'); }
      disc(c, 0, 62, 15, BOARD); disc(c, 0, 60, 11, CUT, 8);
      for (const s of [-1, 1]) for (let i = 0; i < 4; i++) sweep(c, [[s * 20, 66 + i * 5], [s * 80, 54 + i * 15 + 3 * Math.sin(t * 9 + i)], [s * 138, 44 + i * 24 + 6 * Math.sin(t * 9 + i)]], 3.4);
    });
    const b = nib ? 5 * Math.sin(t * 16) : 0;
    pin(c, 0, 62 + b, 1, 0.05 * Math.sin(t * 16) * nib, () => { engrave(c, oval(0, 0, 22, 32, 0.3), round(0, 0, 26, 36, 0.3, 0.9), { a: 0.3, gap: 7 }); for (const s of [-1, 1]) for (let i = -1; i <= 1; i++) sweep(c, [[s * 56, 44], [s * 36, 20 + i * 8], [s * 16, 6 + i * 10]], 9); });
  });
}

// ---- fish
const FISH = once(() => sprite(620, 340, 340, 170, (g) => {
  const body = curve([[250, 0], [170, -76], [20, -112], [-140, -66], [-250, -18], [-250, 18], [-140, 62], [20, 104], [170, 66]], 10, true), L = round(20, -20, 300, 130, 0.25, 0.95);
  for (const q of [[[-60, -96], [20, -165], [90, -150], [90, -92]], [[-40, 90], [10, 150], [70, 138], [60, 90]]]) engrave(g, curve(q, 8, true), () => 0.7, { a: 1.1, gap: 9 });
  engrave(g, body, () => 0, { edge: 0 });
  g.save(); path(g, body, true); g.clip();
  for (let i = 18; i >= 0; i--) for (let j = -5; j <= 5; j++) { const x = -262 + i * 24, y = j * 26 + (i % 2) * 13, l = L(x, y); if (x > 118) continue; for (let r = 7; r < 24; r += 6) cut(g, oval(x, y, r, r, -Math.PI / 2, 24).slice(0, 13), 5.6 * l + 0.4); }
  engrave(g, curve([[130, -120], [300, -60], [300, 60], [130, 120], [158, 40], [162, -40]], 8, true), L, { a: 0.9, gap: 8, edge: 3 });
  g.restore(); path(g, body, true); g.strokeStyle = CUT; g.lineWidth = 3.5; g.stroke();
  disc(g, 196, -24, 25, BOARD); disc(g, 196, -24, 21, CUT); disc(g, 199, -24, 12, DEEP); disc(g, 194, -29, 4, '#fff');
  sweep(g, [[246, 14], [224, 22], [206, 20]], 7, BOARD);
}));
const FIN = once(() => sprite(240, 300, 220, 150, (g) => engrave(g, curve([[10, 0], [-60, -30], [-190, -130], [-170, 0], [-190, 130], [-60, 30]], 8, true), (x) => 0.9 - Math.abs(x) / 380, { a: 0.05, gap: 9 })));
/** A fish swimming right, 0, 0 in its middle. */
export const fish = (c, x, y, k, t, a = 0) => pin(c, x, y, k, a + 0.03 * Math.sin(t * 3), () => { put(c, FIN(), -236, 0, { kx: 0.78 + 0.22 * Math.sin(t * 5), ky: 1 }); put(c, FISH()); pin(c, 60, 34, 1, 0.5 + 0.35 * Math.sin(t * 4), () => sweep(c, [[0, 0], [-44, 22], [-82, 20]], 26)); });

// ---- people
/** Somebody's head from behind, the crown at 0, 0. */
export const headBack = once(() => sprite(1000, 620, 500, 40, (g) => {
  engrave(g, curve([[-470, 560], [-400, 430], [-190, 360], [-96, 330], [96, 330], [190, 360], [400, 430], [470, 560]], 10, true), (x, y) => 0.5 - x / 1100, { a: 0.12, gap: 11, ink: DIM });
  for (const s of [-1, 1]) { engrave(g, oval(s * 158, 190, 34, 56, s * 0.15), round(s * 158, 190, 44, 66, 0.3, 0.8), { a: 1.2, gap: 8 }); sweep(g, [[s * 150, 160], [s * 172, 180], [s * 156, 222]], 6, BOARD); }
  const hair = curve([[0, 0], [118, 36], [160, 150], [138, 280], [70, 350], [0, 362], [-70, 350], [-138, 280], [-160, 150], [-118, 36]], 9, true), L = round(-10, 160, 190, 220, 0.14, 0.9);
  engrave(g, hair, () => 0, { edge: 0 });
  const r = rng(4); g.save(); path(g, hair, true); g.clip();
  for (let i = 0; i < 420; i++) { const a = r() * TAU, d = 20 + 190 * r(), x = d * Math.cos(a) * 0.95, y = 110 + d * Math.sin(a) * 1.15, q = Math.atan2(y - 90, x - 10) + 0.35, l = 30 + 26 * r(); cut(g, [[x, y], [x + l * 0.5 * Math.cos(q), y + l * 0.5 * Math.sin(q)], [x + l * Math.cos(q + 0.2), y + l * Math.sin(q + 0.2)]], 7 * L(x, y)); }
  g.restore(); path(g, hair, true); g.strokeStyle = CUT; g.lineWidth = 3; g.stroke();
}));
/** Somebody asleep, seen from the side; breath lifts the blanket. 0, 0 is the middle of the mattress' top. */
const PILLOW = once(() => sprite(460, 220, 230, 130, (g) => engrave(g, curve([[-200, 50], [-210, -40], [-60, -70], [130, -56], [200, -10], [190, 60], [0, 70]], 9, true), round(-10, -10, 240, 130, 0.3, 0.8), { a: 0.1, gap: 10 })));
const SLEEPER = once(() => sprite(420, 320, 210, 190, (g) => { // the face looks up, the crown is on the left
  const face = curve([[-120, 40], [-136, -30], [-96, -96], [-40, -112], [-6, -106], [6, -112], [26, -152], [48, -146], [50, -108], [66, -112], [74, -98], [86, -104], [94, -88], [108, -92], [126, -58], [116, -20], [150, 40], [60, 84], [-60, 84]], 6, true);
  engrave(g, face, round(-10, -40, 170, 130, 0.35, 0.8), { a: 1.2, gap: 8 });
  engrave(g, curve([[-40, -116], [-110, -112], [-160, -40], [-150, 40], [-90, 90], [-20, 84], [-34, 30], [-50, -20], [-62, -70]], 8, true), (x, y) => 0.25 + 0.3 * Math.sin(x / 8 - y / 15), { a: 0.9, gap: 9, bow: 0.3 });
  sweep(g, [[-24, -84], [-10, -74], [6, -84]], 9, BOARD); for (const x of [-20, -9, 2]) sweep(g, [[x, -78], [x - 1, -68], [x - 4, -62]], 4, BOARD);
  sweep(g, [[80, -98], [74, -84], [64, -80]], 7, BOARD);
  engrave(g, oval(-6, 0, 21, 29), () => 0.95, { a: 1, gap: 8 }); sweep(g, [[-10, -14], [6, -2], [-4, 14]], 5, BOARD);
}));
export function bed(c, x, y, k, t) {
  pin(c, x, y, k, 0, () => {
    const b = 9 * Math.sin(t * 1.9), top = curve([[-150, 30], [-60, -96 - b], [120, -118 - b], [300, -74 - b * 0.5], [470, -98], [520, -20], [520, 130], [-150, 130]], 10, true);
    engrave(c, curve([[-540, 96], [540, 96], [540, 190], [-540, 190]], 2, true), (X, Y) => 0.5 - (Y - 96) / 260, { a: 0, gap: 11, ink: DIM });
    engrave(c, curve([[-580, -190], [-540, -210], [-520, -190], [-520, 260], [-580, 260]], 4, true), () => 0.6, { a: 1.57, gap: 10 });
    put(c, PILLOW(), -330, 40); pin(c, -262, -66 - b * 0.15, 1.12, -0.06, () => put(c, SLEEPER()));
    engrave(c, top, (X, Y) => 0.25 + 0.6 * clamp(0.9 - (Y + 110 + b) / 230) + 0.16 * Math.sin(X / 42 + Y / 60), { a: 0.9, gap: 11, bow: 0.15 });
    sweep(c, [[-150, 32], [-110, -40 - b], [-40, -100 - b]], 26);
  });
}

// ---- things
/** A satellite dish whose bowl is the owl's face. 0, 0 is the middle of the bowl, aim turns it. */
const BOWL = once(() => sprite(900, 900, 450, 450, (g) => { engrave(g, oval(0, 0, 420, 420), (x, y) => 0.22 + 0.5 * round(0, 0, 420, 420, 0, 1)(-x, -y), { a: 0.6, gap: 13, edge: 7 }); for (const r of [150, 260, 350]) for (let i = 0; i < 64; i++) { const a = (i / 64) * TAU; cut(g, [0, 1 / 3, 2 / 3, 1].map((v) => [r * Math.cos(a + v * 0.08), r * Math.sin(a + v * 0.08)]), 5, BOARD); } g.scale(1.85, 1.85); facePlate(g); }));
export function dish(c, x, y, k, aim, eyes) {
  pin(c, x, y, k, 0, () => {
    for (const s of [-1, 1]) sweep(c, [[0, 300], [s * 90, 600], [s * 190, 900]], 34); for (let i = 0; i < 5; i++) { const Y = 420 + i * 96, w = (Y - 300) * 0.3; sweep(c, [[-w, Y], [0, Y - 30], [w, Y]], 14); }
    pin(c, 0, 0, [0.96, 1], aim, () => {
      put(c, BOWL());
      c.scale(1.85, 1.85); eyes(c);
      for (const s of [-1, 1]) sweep(c, [[s * 214, 40], [s * 110, 96], [0, 74]], 11); // the arms that hold the receiver, here its beak
      path(c, curve([[0, -6], [18, 30], [6, 78], [0, 88], [-6, 78], [-18, 30]], 8, true), true); c.strokeStyle = BOARD; c.lineWidth = 9; c.stroke(); c.fillStyle = AMBER; c.fill();
    });
  });
}
/** The round window of a barn: boards on all sides, a dark hole in the middle. */
export const barn = once(() => sprite(1400, 2200, 700, 1100, (g) => {
  for (let i = -6; i < 6; i++) engrave(g, [[i * 118 + 4, -1100], [i * 118 + 114, -1100], [i * 118 + 114, 1100], [i * 118 + 4, 1100]], (x, y) => 0.34 + 0.24 * noise(x / 16, y / 240 + i * 7) + 0.1 * noise(x / 5, y / 90), { a: 1.57, gap: 9, ink: DIM, edge: 2 });
  for (let i = 0; i < 30; i++) { const a = (i / 30) * TAU, b = ((i + 0.9) / 30) * TAU, p = (r, q) => [r * Math.cos(q), r * Math.sin(q)]; engrave(g, [p(352, a), p(352, (a + b) / 2), p(352, b), p(436, b), p(436, (a + b) / 2), p(436, a)], (x, y) => 0.62 - (x + y) / 1900 + 0.2 * noise(i, 3), { a: a + 0.9, gap: 9 }); }
  disc(g, 0, 0, 350, DEEP);
}));
/** Rain: long scratches falling, slant to the left. */
export function rain(c, t, n = 90, ink = DIM, w = 5) { for (let i = 0; i < n; i++) { const sp = 1500 + 500 * noise(i, 5), y = ((i * 337 + t * sp) % 2200) - 160, x = ((i * 173) % 1300) - 60 - (y / 1920) * 190, l = 60 + 30 * noise(i, 8); cut(c, [[x, y], [x - l * 0.05, y + l * 0.5], [x - l * 0.1, y + l]], w, ink); } }
