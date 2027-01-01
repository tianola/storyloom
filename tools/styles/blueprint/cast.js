// Things a Ground Zero video can use again: a braced tower on legs, people, a welder's sparks, wind.
import { LINE, HOT, BLUE } from './blueprint.js';
import { noise, clamp, mix, curve } from '../lib.js';

const FACE = [(u) => [u, 1], (u) => [1, -u], (u) => [-u, -1], (u) => [-1, u]], OUT = [[0, 1], [1, 0], [0, -1], [-1, 0]];
export const LEG = 1.45, EAVE = 9.75, TOP = 11.65;
/** Height of the sloping roof at depth z. */
export const roof = (z) => mix(EAVE, TOP, clamp((1 - z) / 1.7));
/**
 * The 59-storey tower in units of half its width: legs 0 to 1.45, body up to 9.75, sloping top to 11.65.
 * P is a camera; bend([x, y, z]) moves a point first. corner: 0 = legs in the middle of each side, 1 = at the corners.
 * hot(face, tier) colours a brace, legs is the leg colour, top hides everything above it.
 */
export function tower(p, P, { bend = (q) => q, corner = 0, hot = () => 0, floors = 24, braces = 1, w = 1, legs = LINE, core = true, skin = 0.1, top = 99, back = 0.2, legW = 1 } = {}) {
  const at = (q) => P(bend(q)), W = (q, k) => clamp((k * w * at(q)[2]) / 62, 1.4, 16), L = (a, b, k, o) => p.line([at(a), at(b)], { w: W([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], k), ...o });
  const seen = OUT.map(([x, z]) => (P.eye[0] - x) * x + (P.eye[2] - z) * z > 0), order = [0, 1, 2, 3].sort((a, b) => seen[a] - seen[b]);
  if (core) for (const [x, z] of [[-0.24, -0.24], [0.24, -0.24], [0.24, 0.24], [-0.24, 0.24]]) L([x, 0, z], [x, LEG, z], 2.4, { a: 0.55 });
  for (const f of order) {
    const a = seen[f] ? 1 : back, q = (u, y) => { const [x, z] = FACE[f](u); return [x, Math.min(y, top), z]; }, high = (u) => Math.min(top, roof(FACE[f](u)[1])),
      ridge = [1, ...(f === 1 ? [0.7] : f === 3 ? [-0.7] : []), -1].map((u) => at(q(u, high(u))));
    if (seen[f] && skin) p.line([at(q(-1, LEG)), at(q(1, LEG)), ...ridge], { w: 0, fill: `rgba(232,243,255,${skin})`, close: true });
    for (const s of [-1, 1]) if (seen[f] || s > 0) L(q(s, LEG), q(s, high(s)), 5, { a });
    L(q(-1, LEG), q(1, LEG), 6, { a }); p.line(ridge, { w: W(q(0, high(0)), 5), a });
    for (let i = 1; i < floors; i++) { const y = mix(LEG, EAVE, i / floors); if (y < top) L(q(-1, y), q(1, y), 1.5, { a: a * 0.45 }); }
    if (braces) for (let i = 0; i < 6; i++) {
      const lo = mix(LEG, EAVE, i / 6), hi = mix(LEG, EAVE, (i + 1) / 6), h = hot(f, i), ink = h ? HOT : LINE;
      if (hi > top + 0.01) continue;
      for (const s of [-1, 1]) L(q(s, hi), q(0, lo), h ? 7 : 4, { a, ink, to: braces });
    }
    if (seen[f] || back > 0.1) L(q(0, LEG), q(0, Math.min(EAVE, high(0))), 3, { a: a * 0.8 });
    if (legW) leg(f);
  }
  if (top > TOP) p.line([[-1, EAVE, 1], [1, EAVE, 1], [1, TOP, -0.7], [-1, TOP, -0.7]].map(at), { w: W([0, 10.5, 0], 4), close: true, fill: P.eye[1] > 6 ? 'rgba(232,243,255,.3)' : undefined, a: P.eye[2] > 0 ? 0.9 : 0.3 });
  function leg(f) {
    const [cx, cz] = FACE[f](-corner), k = 0.15, X = cx * (1 - k), Z = cz * (1 - k), c = [[-k, k], [k, k], [k, -k], [-k, -k]].map(([a, b]) => [X + a, Z + b]);
    for (let i = 0; i < 4; i++) {
      const [A, B] = [c[i], c[(i + 1) % 4]], [nx, nz] = OUT[i];
      if ((P.eye[0] - A[0]) * nx + (P.eye[2] - A[1]) * nz <= 0) continue;
      p.line([[A[0], 0, A[1]], [B[0], 0, B[1]], [B[0], LEG, B[1]], [A[0], LEG, A[1]]].map(at), { w: W([X, 0.7, Z], 4.5 * legW), close: true, ink: legs, fill: BLUE });
    }
  }
}

/** Sparks thrown from (x, y). */
export function sparks(p, x, y, t, { k = 1, n = 16, on = 1, down = 1 } = {}) {
  if (on <= 0.02) return;
  for (let i = 0; i < n; i++) {
    const life = 0.42 + 0.2 * noise(i, 5), q = ((t + i * 0.137) % life) / life, turn = Math.floor((t + i * 0.137) / life), d = -Math.PI * (0.5 + 0.55 * noise(i * 3.1, turn * 1.7)), v = (260 + 130 * noise(i, turn)) * k * on,
      at = (s) => [x + Math.cos(d) * v * s, y + Math.sin(d) * v * s + 330 * down * k * s * s];
    p.line([at(q), at(Math.min(1, q + 0.14))], { w: 6 * k * (1 - q) + 1.5, ink: HOT, a: 1 - q * 0.7 });
  }
  const r = (34 + 14 * noise(t * 30, 2)) * k * on;
  for (let i = 0; i < 8; i++) { const a = i * 0.785 + t * 9; p.line([[x + r * 0.35 * Math.cos(a), y + r * 0.35 * Math.sin(a)], [x + r * (1 + 0.5 * (i % 2)) * Math.cos(a), y + r * (1 + 0.5 * (i % 2)) * Math.sin(a)]], { w: 6 * k, ink: i % 2 ? LINE : HOT }); }
}
/** Wind: long wavy strokes that run along d, through (x, y), n of them `gap` apart. */
export function wind(p, x, y, d, t, { n = 5, gap = 90, len = 260, run = 360, ink = LINE, w = 6, speed = 1.3, a = 1 } = {}) {
  const c = Math.cos(d), s = Math.sin(d), at = (u, v) => [x + u * c - v * s, y + u * s + v * c];
  for (let i = 0; i < n; i++) {
    const q = (t * speed + i * 0.37) % 1, v = (i - (n - 1) / 2) * gap, from = -run + q * run * 0.75, al = a * Math.sin(Math.PI * clamp(q * 1.05)) ;
    if (al < 0.03) continue;
    p.arrow(at(from, v + 8 * Math.sin(t * 5 + i)), at(from + len, v), { w, ink, a: al });
  }
}

/** A person from the chest up. Head radius is 100 * k. hat: 'hard' | 'mask' | 'hair' | 'bun' | 'bald'. */
export function person(p, x, y, k, { hat = 'hair', glasses = false, look = [0, 0], mouth = 0, smile = 0, brow = 0, blink = 1, a = 0, tie = false, body = true, ink = LINE, wide = 1 } = {}) {
  p.place({ x, y, k, a }, () => {
    const o = (w, e) => ({ w, ink, ...e }), X = (v) => x + v, Y = (v) => y + v;
    if (body) {
      p.curve([[X(-215 * wide), Y(420)], [X(-205 * wide), Y(250)], [X(-130), Y(175)], [X(-42), Y(140)], [X(42), Y(140)], [X(130), Y(175)], [X(205 * wide), Y(250)], [X(215 * wide), Y(420)]], o(9, { fill: BLUE }));
      p.line([[X(-50), Y(142)], [X(0), Y(205)], [X(50), Y(142)]], o(6));
      if (tie) p.line([[X(-16), Y(206)], [X(16), Y(206)], [X(10), Y(232)], [X(30), Y(360)], [X(0), Y(392)], [X(-30), Y(360)], [X(-10), Y(232)]], o(6, { close: true }));
    }
    p.line([[X(-38), Y(70)], [X(-40), Y(146)], [X(40), Y(146)], [X(38), Y(70)]], o(7, { fill: BLUE }));
    p.ring(X(-97), Y(8), 18, 26, o(6, { fill: BLUE, n: 9 })); p.ring(X(97), Y(8), 18, 26, o(6, { fill: BLUE, n: 9 }));
    p.line(curve([[X(-94), Y(-30)], [X(-90), Y(45)], [X(-52), Y(104 + 10 * mouth)], [X(0), Y(120 + 16 * mouth)], [X(52), Y(104 + 10 * mouth)], [X(90), Y(45)], [X(94), Y(-30)], [X(60), Y(-100)], [X(0), Y(-118)], [X(-60), Y(-100)]], 4, true), o(9, { close: true, fill: BLUE }));
    if (hat === 'mask') {
      p.line([[X(-96), Y(-84)], [X(96), Y(-84)], [X(104), Y(40)], [X(66), Y(150)], [X(-66), Y(150)], [X(-104), Y(40)]], o(10, { close: true, fill: BLUE }));
      p.box(X(-62 + 10 * look[0]), Y(-36), 124, 58, o(8, { fill: '#08296b' }));
      p.line([[X(-40 + 10 * look[0]), Y(10)], [X(-8 + 10 * look[0]), Y(-24)]], o(5)); p.line([[X(-16 + 10 * look[0]), Y(10)], [X(8 + 10 * look[0]), Y(-16)]], o(5));
      p.curve([[X(-100), Y(-76)], [X(-70), Y(-124)], [X(0), Y(-140)], [X(70), Y(-124)], [X(100), Y(-76)]], o(9, { fill: BLUE }));
      return;
    }
    for (const s of [-1, 1]) {
      const ex = X(s * 38 + 9 * look[0]), ey = Y(-4 + 8 * look[1]);
      if (glasses) p.ring(ex, ey, 31, 28, o(6, { n: 14 }));
      if (blink > 0.3) p.ring(ex + 9 * look[0], ey + 7 * look[1], 7, 10 * blink, o(8, { n: 7 })); else p.line([[ex - 12, ey], [ex + 12, ey]], o(6));
      p.line([[X(s * 62 + 5 * look[0]), Y(-46 + 6 * brow)], [X(s * 18 + 5 * look[0]), Y(-46 - 14 * brow)]], o(8));
    }
    if (glasses) p.line([[X(-8 + 9 * look[0]), Y(-6 + 8 * look[1])], [X(8 + 9 * look[0]), Y(-6 + 8 * look[1])]], o(6));
    p.line([[X(4 + 14 * look[0]), Y(8)], [X(14 + 16 * look[0]), Y(38)], [X(-2 + 12 * look[0]), Y(40)]], o(5));
    if (mouth > 0.06) p.ring(X(6 * look[0]), Y(76), 20 - 4 * mouth, 20 * mouth, o(7, { n: 12, fill: '#08296b' }));
    else p.curve([[X(-28 + 6 * look[0]), Y(74 - 9 * smile)], [X(6 * look[0]), Y(74 + 7 * smile)], [X(28 + 6 * look[0]), Y(74 - 9 * smile)]], o(7, { n: 4 }));
    if (hat === 'hard') {
      p.curve([[X(-100), Y(-58)], [X(-92), Y(-120)], [X(-40), Y(-162)], [X(40), Y(-162)], [X(92), Y(-120)], [X(100), Y(-58)]], o(9, { fill: BLUE }));
      p.line([[X(-122), Y(-56)], [X(122), Y(-56)]], o(11)); p.line([[X(-16), Y(-162)], [X(-16), Y(-62)]], o(5)); p.line([[X(16), Y(-162)], [X(16), Y(-62)]], o(5));
    } else if (hat === 'hair' || hat === 'bun') {
      if (hat === 'bun') p.ring(X(0), Y(-150), 38, 32, o(8, { fill: BLUE, n: 12 }));
      p.curve([[X(-98), Y(-6)], [X(-106), Y(-80)], [X(-50), Y(-132)], [X(30), Y(-136)], [X(98), Y(-92)], [X(98), Y(-6)], [X(80), Y(-62)], [X(20), Y(-84)], [X(-40), Y(-66)], [X(-78), Y(-54)]], o(8, { close: true, fill: BLUE }));
      for (const i of [-1, 0, 1]) p.line([[X(-40 + 44 * i + 20), Y(-82)], [X(-26 + 44 * i + 20), Y(-122)]], o(5));
    }
  });
}
/** A whole small figure, 300 * k tall, feet at (x, y). step swings the legs, arm lifts the front arm. */
export function mini(p, x, y, k, { step = 0, arm = 0, sit = 0, hat = false, a = 0, face = 1, ink = LINE, box = false } = {}) {
  p.place({ x, y, k, a }, () => {
    const o = (w = 11) => ({ w, ink }), h = sit ? 62 : 0, hip = [x, y - 130 + h], neck = [x + 6 * face, y - 228 + h], swing = 34 * Math.sin(step);
    if (sit) p.line([[x + 84 * face, y], [x + 76 * face, hip[1] + 4], hip], o());
    else { p.line([[x + swing, y], [x + swing * 0.45 + 8 * face, y - 64], hip], o()); p.line([[x - swing, y], [x - swing * 0.4 + 8 * face, y - 64], hip], o()); }
    p.line([hip, neck], o(13));
    const hand = [x + face * (64 + 22 * arm), y - 158 + h - 64 * arm];
    p.line([[neck[0], neck[1] + 12], [x + face * 30, y - 170 + h - 20 * arm], hand], o());
    p.ring(neck[0] + 3 * face, neck[1] - 38, 33, 36, { ...o(10), n: 14, fill: BLUE });
    if (hat) { p.curve([[neck[0] - 36, neck[1] - 46], [neck[0] - 20, neck[1] - 82], [neck[0] + 24, neck[1] - 82], [neck[0] + 38, neck[1] - 46]], { ...o(9), fill: BLUE, n: 4 }); p.line([[neck[0] - 40, neck[1] - 46], [neck[0] + 46 + 6 * face, neck[1] - 46]], o(9)); }
    if (box) { p.box(hand[0] - 40, hand[1] + 8, 80, 52, { ...o(9), fill: BLUE }); p.line([[hand[0] - 14, hand[1] + 8], [hand[0] - 14, hand[1] - 6], [hand[0] + 14, hand[1] - 6], [hand[0] + 14, hand[1] + 8]], o(7)); }
  });
}
/** Block figures in outline, 100 x 170 each at k = 1, as line art that can be built and rebuilt. */
const SHAPE = {
  0: [[[0, 0], [100, 0], [100, 170], [0, 170]], [[36, 36], [64, 36], [64, 134], [36, 134]]],
  1: [[[14, 0], [66, 0], [66, 134], [92, 134], [92, 170], [4, 170], [4, 134], [30, 134], [30, 36], [14, 36]]],
  2: [[[0, 0], [100, 0], [100, 102], [36, 102], [36, 134], [100, 134], [100, 170], [0, 170], [0, 68], [64, 68], [64, 36], [0, 36]]],
  3: [[[0, 0], [100, 0], [100, 170], [0, 170], [0, 134], [64, 134], [64, 102], [16, 102], [16, 68], [64, 68], [64, 36], [0, 36]]],
  4: [[[0, 0], [36, 0], [36, 72], [64, 72], [64, 0], [100, 0], [100, 170], [64, 170], [64, 106], [0, 106]]],
  5: [[[0, 0], [96, 0], [96, 36], [36, 36], [36, 62], [100, 62], [100, 170], [0, 170], [0, 134], [64, 134], [64, 98], [0, 98]]],
  6: [[[0, 0], [98, 0], [98, 36], [36, 36], [36, 66], [100, 66], [100, 170], [0, 170]], [[36, 102], [64, 102], [64, 134], [36, 134]]],
  7: [[[0, 0], [100, 0], [100, 40], [66, 170], [28, 170], [62, 36], [0, 36]]],
  8: [[[0, 0], [100, 0], [100, 170], [0, 170]], [[36, 34], [64, 34], [64, 66], [36, 66]], [[36, 102], [64, 102], [64, 136], [36, 136]]],
  9: [[[0, 0], [100, 0], [100, 170], [2, 170], [2, 134], [64, 134], [64, 104], [0, 104]], [[36, 34], [64, 34], [64, 68], [36, 68]]],
};
export function digits(p, s, x, y, k, { ink = LINE, w = 9, gap = 24, hatch = true } = {}) {
  const wide = s.length * 100 * k + (s.length - 1) * gap * k;
  [...s].forEach((d, i) => {
    const X = x - wide / 2 + i * (100 + gap) * k, rings = SHAPE[d].map((r) => r.map(([a, b]) => [X + a * k, y + b * k]));
    rings.forEach((r, n) => p.line(r, { close: true, w, ink, fill: n ? BLUE : ink === HOT ? 'rgba(255,122,47,.34)' : 'rgba(232,243,255,.2)' }));
    if (hatch) for (let q = -1; q < 2; q += 2) p.line([[X + (q < 0 ? 6 : 20) * k, y + 176 * k], [X + (q < 0 ? 80 : 96) * k, y + 176 * k]], { w: w * 0.5, ink, a: 0.7 });
  });
}
