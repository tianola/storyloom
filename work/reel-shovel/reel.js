// "Shovel": scenes, camera and captions, all timed on the voice (words.json). Rendered by tools/make_reel.py.
import * as S from '/tools/cubes/shapes.js';
import { Stage, seat, ramp } from '/tools/cubes/engine.js';
import { M4, clock, rotAt, fit, byY, cameraPath, overlay } from '/tools/cubes/kit.js';

const N = 42000; // more cubes than kit.N: these scenes hold several things at once
const ARMENIA = { c: [0.46, 0.4, 0.35], part: 31 },
  GEORGIA = { c: [0.66, 0.65, 0.63], part: 30 };
const EARTH = { c: [0.4, 0.28, 0.19] },
  SPARK = { c: S.ORANGE, g: [2.2, 0.8, 0.12] };

export async function build(canvas, W, H, world, words, duration) {
  const stage = new Stage(canvas, W, H, N),
    at = clock(words);
  const count = (...lists) => lists.reduce((n, l) => n + l.length, 0),
    room = (...lists) => N * 0.97 - count(...lists);
  const put = S.move,
    turned = (list, a) => list.map((q) => ({ ...q, x: q.x * Math.cos(a) + q.z * Math.sin(a), z: q.z * Math.cos(a) - q.x * Math.sin(a) }));

  const woman = S.granny(0.025),
    spade = put(S.shovel(0.042, 8), 0, 0, 0, 0.37), // to the scale of the people
    dirt = S.loose(130, 0.045, 9, EARTH),
    sparks = S.loose(170, 0.03, 10, SPARK),
    home = turned(S.house(0.042), 0.35),
    fir = S.tree(0.055),
    mound = put(S.heap(0.04), 0, 0, 0.78, 0.6);
  const CUT = 0.35;
  const armenia = S.countries(world, { Armenia: ARMENIA }, 0.034, { width: 2.9 }),
    both = S.countries(world, { Georgia: GEORGIA, Armenia: ARMENIA }, 0.034, { width: 3.2, line: [[41.9, 41.95], [43.4, 42.0], [44.6, 41.85], [44.85, 41.3], [44.5, 40.2]] });
  const depth = (l) => l.reduce((m, q) => Math.max(m, q.y), 0) / 2,
    ground = (l, extra) => put(S.join(S.lay(l), extra), 0, 0.15, depth(l));
  const big = S.shovel(0.05, 8),
    track = fit((s) => S.buried(s, { cut: CUT }), N * 0.6, 0.032),
    train = put(S.engine(0.034), 0, 1.97, -0.34, 0.9);
  const logs = put(S.logs(0.04), -0.75, 0, 0.35, 0.42),
    air = put(S.wifi(0.042), 0, 1.75, -0.1, 0.42),
    icons = S.signs(0.026);
  const scale = fit((s) => S.scales(s), N * 0.5, 0.026);

  const list = {
    yard: S.join(woman, spade, mound, dirt, put(home, -0.72, 0, -1.05, 0.8), put(fir, 0.68, 0, -1.25, 0.8)),
    armenia: ground(armenia, S.towers(armenia, 31, 0.03, { n: 44 })),
    crowd: fit((s) => S.crowd(s), N * 0.95, 0.036),
    clock: fit((s) => S.clockFace(s), N * 0.93, 0.026),
    hacker: S.join(fit((s) => S.hooded(s), N * 0.85, 0.03), S.loose(200, 0.05, 11, { c: S.ICE, g: [0.1, 0.5, 0.8] })),
    police: fit((s) => S.police(s), N * 0.95, 0.026),
    arrest: S.join(put(fit((s) => S.police(s), room(woman, spade), 0.03), 0, 0, -0.75, 0.85), put(woman, 0.45, 0, 0.6), put(spade, -0.45, 0, 0.75)),
    coil: S.join(fit((s) => S.coil(s), N * 0.9, 0.026), S.loose(120, 0.03, 10, SPARK)),
    ground: S.join(put(big, 0, 0, 0, 0.62), track, train, sparks),
    both: ground(both, S.join(S.towers(both, 31, 0.03, { n: 24, tall: 0.5 }), S.towers(both, 30, 0.03, { n: 7, seed: 9, tall: 0.3 }))),
    fibre: S.join(fit((s) => S.fibre(s), N * 0.9), S.loose(160, 0.035, 12, { c: S.ICE, g: [0.4, 1.2, 1.9] })),
    steal: S.join(fit((s) => S.glyph('?', s, { size: 2.6 }), N * 0.8), S.loose(70, 0.035, 10, SPARK)),
    wood: S.join(put(woman, 0.5, 0, 0.45), logs, put(home, -0.35, 0, -1.0, 0.95), put(fir, 1.02, 0, -0.9, 0.85), put(fir, -1.3, 0, -1.4, 0.7)),
    puzzled: S.join(woman, air, icons, icons.map((q) => ({ ...q, part: q.part + 3 }))),
    scales: S.join(scale, put(S.shovel(0.05, 68), -1.1, 1.13, 0, 0.3), put(S.logs(0.05, { rows: 3, len: 1 }), 1.1, 1.13, 0, 0.34).map((q) => ({ ...q, part: 69 }))),
    ended: fit((s) => S.slab('?', s, { w: 2.9, h: 2.6, size: 1.35, sub: 'no answer' }), N * 0.93, 0.024),
    night: S.join(fit((s) => S.house(s), N * 0.6, 0.026), put(S.wifi(0.045), 0, 2.05, 0, 0.42), put(fir, 1.15, 0, -0.5, 0.8), put(fir, -1.2, 0, -0.7, 0.95)),
  };
  const sizes = Object.fromEntries(Object.entries(list).map(([k, v]) => [k, v.length]));
  const s = Object.fromEntries(Object.entries(list).map(([k, v], i) => [k, seat(v, N, 31 + i)]));

  // the old woman: arms forward by `hold`, out to the sides by `wide`, head turned by `look`
  const moves = (hold, look = () => 0, wide = (t) => -0.42 * hold(t)) => (part, t) => {
    const h = hold(t),
      w = wide(t);
    if (part === 2) return rotAt('y', look(t), 0, 1.4, 0).multiply(rotAt('x', 0.1 * h, 0, 1.25, 0));
    if (part === 3) return rotAt('x', -h, -0.2, 1.18, 0).multiply(rotAt('z', -w, -0.235, 1.18, 0));
    if (part === 4) return rotAt('x', -h, 0.2, 1.18, 0).multiply(rotAt('z', w, 0.235, 1.18, 0));
    return null;
  };
  const placed = (f, x, z) => (p, t) => {
    const m = p > 0 && p < 7 && f(p, t);
    return m ? M4().makeTranslation(x, 0, z).multiply(m).multiply(M4().makeTranslation(-x, 0, -z)) : null;
  };
  // one stroke of the shovel, a whole number of them in the reel so that the end meets the start
  const BEAT = duration / 44,
    stroke = (t) => 0.5 + 0.5 * Math.sin((t * Math.PI * 2) / BEAT);
  const digging = moves((t) => 0.9 + 0.35 * stroke(t), (t) => 0.12 * Math.sin((t * Math.PI * 2) / (BEAT * 2)));
  const dig = (p, t) =>
    p === 8
      ? M4()
          .makeTranslation(0, 0.05 + 0.26 * stroke(t), 0.56)
          .multiply(M4().makeRotationX(-0.12 - 0.2 * stroke(t)))
      : p > 0 && p < 7
        ? digging(p, t)
        : null;
  const throwDirt = { from: [0.02, 0.3, 0.75], v: [0.35, 2.6, 0.25], every: BEAT, life: 0.8, start: -4 * BEAT, spread: 1.3 };

  // loose cubes: `wave` carries them, `size` shows them only in flight
  const thrown = (parts) => ({
    wave: (x, y, z, t, p) => (parts[p] ? S.fly(x, y, z, t, parts[p]) : [0, 0, 0]),
    size: (x, y, z, t, p) => (parts[p] ? S.fly(x, y, z, t, parts[p])[3] : 1),
  });

  const offline = at(1, 'offline?'),
    nine = at(2, 'nine'),
    twelve = at(2, '12'),
    lady = at(3, 'lady'),
    copper = at(4, 'copper'),
    strike = at(4, 'cable') - 0.05,
    feeds = at(4, 'feeds'),
    glass = at(5, 'glass'),
    barely = at(5, 'copper'),
    steal = at(5, 'what'),
    net = at(6, 'internet'),
    cut = at(7, 'cut'),
    confessed = at(7, 'confessed'),
    couldnt = at(7, "couldn't"),
    ended = at(7, 'ended'),
    dies = at(8, 'dies');

  const blink = (t) => Math.floor(t * 5) % 2;
  const siren = (x, y, z, t, p) => (p === 63 ? (blink(t) ? 1.7 : 0.05) : p === 64 ? (blink(t) ? 0.05 : 1.7) : 1);
  const flicker = (x, z, t) => 0.65 + 0.35 * Math.sin(t * 4 + x * 23 + z * 31);
  // the wave of darkness starts where the cable comes in, in the north
  const dark = (from) => (x, y, z, t, p) => (p !== 41 ? 1 : flicker(x, z, t) * (1 - ramp(t, from + (z + 0.2) * 0.22, from + 0.07 + (z + 0.2) * 0.22)));
  const strands = (x, y, z, t, p) => (p === 15 ? 0.25 + 1.2 * Math.max(0, Math.sin(z * 4 - t * 11 + Math.round(x * 2.2) * 1.9 + Math.round(y * 2) * 1.3)) ** 2 : 1);

  const order = [3, 7, 0, 9, 5, 2, 8, 4, 6], // who loses it, person 1 stays online
    lost = (i) => (order.includes(i) ? nine + 0.55 + order.indexOf(i) * 0.2 : 1e9);
  const people = (p, t) => {
    if (p < 100) return null;
    const i = p % 10,
      kind = p < 110 ? 'body' : p < 120 ? 'arms' : 'phone',
      [X, Y, Z] = S.spot(i),
      u = t - lost(i),
      angry = ramp(u, 0.12, 0.35),
      hop = 0.13 * angry * Math.abs(Math.sin((u - 0.12) * 9)) * (1 - 0.5 * ramp(u, 0.8, 1.6));
    const m = M4()
      .makeTranslation(X, Y + hop, Z)
      .multiply(M4().makeRotationY(0.25 * Math.sin(t * 2 + i * 2.3)));
    if (kind === 'arms') m.multiply(rotAt('x', -0.95 - 1.75 * angry + 0.3 * angry * Math.sin(u * 14), 0, 0.93, 0));
    if (kind === 'phone') m.multiply(M4().makeTranslation(0, 0.55 * angry, 0));
    return m.multiply(M4().makeTranslation(-X, -Y, -Z));
  };

  const pivot = (x, y, a) => rotAt('z', a, x, y, 0);
  // the scales lean one way on "confessed", the other on "couldn't", and settle in the middle
  const lean = (t) => 0.27 * ramp(t, confessed - 0.1, confessed + 0.25) - 0.54 * ramp(t, couldnt - 0.1, couldnt + 0.25) + 0.04 * Math.sin(t * 7);
  const hang = (side) => (t) => {
    const a = lean(t);
    return M4().makeTranslation(side * 1.1 * (Math.cos(a) - 1), side * 1.1 * Math.sin(a), 0);
  };

  const orbit = (p, t) => {
    const k = p - 70,
      a = t * 1.5 + (k * Math.PI) / 3,
      out = ramp(t, net - 0.5, net);
    return M4()
      .makeTranslation(1.0 * out * Math.cos(a), 2.0 + 0.4 * Math.sin(k * 2.4 + t * 0.7), 0.4 * out * Math.sin(a) - 0.62)
      .multiply(M4().makeRotationZ(0.2 * Math.sin(t * 3 + k)))
      .multiply(M4().makeScale(0.85, 0.85, 0.85));
  };

  // rain of code behind the hacker
  const code = (x, y, z, t, i) => {
    const q = (n) => Math.abs((Math.sin(x * 9113.7 + y * 5077.3 + z * 7919.1 + n * 37.7) * 43758.5453) % 1),
      X = (Math.floor(q(1) * 15) - 7) * 0.22,
      u = (q(2) + t * (0.35 + 0.3 * Math.abs(Math.sin(X * 17)))) % 1;
    return [X - x, 3.3 - 3.2 * u - y, -0.95 - 0.5 * q(3) - z, Math.min(1, u * 12, (1 - u) * 12)];
  };

  const yard = { seat: s.yard, at: [0, 0, 0], k: 1.42, parts: dig, ...thrown({ 9: throwDirt }) },
    look = (t) => -0.42 + 0.16 * Math.sin((t * Math.PI * 2) / (duration / 8)),
    loop = (f) => (t) => f(t - duration);
  const strikeSparks = { from: [CUT, 0.85, 0.72], v: [0, 2.7, 0.9], every: 0.5, life: 0.45, start: strike, spread: 3.4 };
  const cable = (from) => (x, y, z, t, p) => (p !== 14 ? 1 : (0.35 + 0.65 * Math.max(0, Math.sin(x * 5 - t * 12)) ** 2) * (x > CUT ? 1 - ramp(t, from, from + 0.1) : 1));
  const under = {
    seat: s.ground,
    at: [0, 0.05, 0],
    order: byY,
    swirl: 0.25,
    lamp: cable(strike),
    ...thrown({ 10: strikeSparks }),
  };

  const scenes = [
    { name: 'yard', from: -1, dur: 0.1, ...yard, rot: look },
    { name: 'armenia', from: at(1, 'whole') - 0.35, dur: 0.66, seat: s.armenia, at: [0, 0, 0], rot: (t) => -0.35 + 0.22 * (t - 4), order: byY, swirl: 0.3, lamp: dark(offline) },
    { name: 'crowd', from: nine - 0.62, dur: 0.66, seat: s.crowd, at: [0, 0.3, 0], rot: (t) => -0.22 + 0.1 * (t - 7), order: byY, swirl: 0.25, parts: people, lamp: (x, y, z, t, p) => (p >= 120 ? 1 - ramp(t, lost(p - 120), lost(p - 120) + 0.05) : 1) },
    {
      name: 'clock',
      from: at(2, 'almost') - 0.4,
      dur: 0.6,
      seat: s.clock,
      at: [0, 0.35, 0],
      rot: (t) => 0.4 - 0.3 * (t - 10),
      swirl: 0.3,
      parts: (p, t) => {
        const u = ramp(t, twelve - 0.35, twelve + 1.0);
        return p === 50 ? pivot(0, 1.35, -Math.PI * 2 * u) : p === 51 ? pivot(0, 1.35, -Math.PI * 8 * u) : null;
      },
    },
    {
      name: 'hacker',
      from: at(3, 'hackers') - 0.52,
      dur: 0.6,
      seat: s.hacker,
      at: [0, 0.1, 0],
      k: 1.12,
      rot: (t) => -0.3 + 0.22 * (t - 12),
      order: byY,
      swirl: 0.3,
      parts: (p, t) => (p === 60 || p === 61 ? M4().makeTranslation(0.05 * Math.sin(t * 13 + p), 0.05 * Math.abs(Math.sin(t * 17 + p * 2)), 0) : null),
      wave: (x, y, z, t, p) => (p === 11 ? code(x, y, z, t) : [0, 0, 0]),
      size: (x, y, z, t, p) => (p === 11 ? code(x, y, z, t)[3] : 1),
    },
    { name: 'police', from: at(3, 'police') - 0.42, dur: 0.6, seat: s.police, at: [0, 0.3, 0], k: 1.08, rot: (t) => -0.55 + 0.42 * (t - 13), order: byY, swirl: 0.25, lamp: siren, lift: (t) => 0.02 * Math.sin(t * 31) },
    {
      name: 'arrest',
      from: at(3, 'arrest') - 0.05,
      dur: 0.62,
      seat: s.arrest,
      at: [0, 0, 0],
      k: 1.28,
      rot: (t) => 0.3 - 0.2 * (t - 15),
      order: byY,
      swirl: 0.25,
      lamp: siren,
      // hands up, and the shovel falls over
      parts: (p, t) =>
        p === 8 ? rotAt('z', 1.35 * ramp(t, lady + 0.25, lady + 0.55) ** 2, -0.45, 0.04, 0.75) : placed(moves((q) => 2.75 * ramp(q, lady - 0.1, lady + 0.2) + 0.08 * Math.sin(q * 9), (q) => 0.3 * Math.sin(q * 3), () => 0.25), 0.45, 0.6)(p, t),
    },
    { name: 'yard', from: at(4, 'digging') - 0.45, dur: 0.6, ...yard, rot: (t) => 0.5 - 0.2 * (t - 17), order: byY, swirl: 0.25, arc: 0.2 },
    { name: 'coil', from: copper - 0.3, dur: 0.56, seat: s.coil, at: [0, 0.4, 0], k: 1.12, rot: (t) => -0.9 + 0.9 * (t - 18), swirl: 0.3, ...thrown({ 10: { from: [0, 1.1, 0.3], v: [0, 2.2, 0.6], every: 0.7, life: 0.6, start: copper + 0.25, spread: 4 } }) },
    {
      name: 'ground',
      from: at(4, 'say') + 0.0,
      dur: 0.62,
      ...under,
      rot: (t) => -0.28 + 0.14 * (t - 19),
      parts: (p, t) =>
        p === 8
          ? M4().makeTranslation(CUT, 2.05 - 1.45 * ramp(t, strike - 0.16, strike) + 0.06 * Math.sin((t - strike) * 40) * Math.exp(-Math.max(0, t - strike) * 9) * ramp(t, strike, strike + 0.02), 0.76)
          : p === 66
            ? M4().makeTranslation(-0.75 + 1.1 * (t - strike), 0.008 * Math.sin(t * 40), 0)
            : null,
    },
    {
      name: 'both',
      from: feeds - 0.25,
      dur: 0.6,
      seat: s.both,
      at: [-0.1, 0, 0],
      k: 0.88,
      rot: (t) => 0.25 - 0.22 * (t - 20.5),
      order: byY,
      swirl: 0.3,
      lamp: (x, y, z, t, p) =>
        p === 14
          ? 0.3 + 0.7 * Math.sin(x * 6 + z * 6 - t * 12) ** 2
          : p === 41
            ? flicker(x, z, t) * (z > 0.42 && x > -0.1 ? 1 - ramp(t, at(4, 'armenia') + 0.25 + (z - 0.4) * 0.3, at(4, 'armenia') + 0.33 + (z - 0.4) * 0.3) : 1)
            : 1,
    },
    { name: 'fibre', from: glass - 0.6, dur: 0.64, seat: s.fibre, at: [-0.15, 0.4, 0], k: 1.0, rot: (t) => -0.65 + 0.3 * (t - 22), swirl: 0.3, lamp: strands, ...thrown({ 12: { from: [0, 1.05, 0.5], v: [0, 0.9, 3.2], every: 0.6, life: 0.55, start: glass, spread: 2.2 } }) },
    {
      name: 'coil',
      from: barely - 0.5,
      dur: 0.56,
      seat: s.coil,
      at: [0, 0.4, 0],
      k: 1.12,
      rot: (t) => 0.7 - 0.7 * (t - 23.5),
      swirl: 0.3,
      // "barely any": only crumbs are left
      size: (x, y, z, t, p) => (p === 10 ? 0 : Math.sin(x * 91 + y * 57 + z * 33) > 0.93 ? 1 : 1 - ramp(t, barely + (2.2 - y) * 0.16, barely + 0.12 + (2.2 - y) * 0.16)),
    },
    { name: 'steal', from: steal - 0.4, dur: 0.6, seat: s.steal, at: [0, 0.35, 0], rot: (t) => -0.7 + 0.75 * (t - 24.8), order: byY, swirl: 0.35, lift: (t) => 0.06 * Math.sin(t * 5), ...thrown({ 10: { from: [0, 2.7, 0], v: [0, 1.9, 0], every: 0.8, life: 0.7, start: steal + 0.2, spread: 4.5 } }) },
    {
      name: 'wood',
      from: at(6, 'getting') - 0.45,
      dur: 0.64,
      seat: s.wood,
      at: [0, 0, 0],
      k: 1.4,
      rot: (t) => 0.22 - 0.16 * (t - 26.5),
      order: byY,
      swirl: 0.25,
      arc: 0.2,
      parts: placed(moves((t) => 0.5 + 0.35 * Math.sin(t * 6), (t) => 0.45 * Math.sin(t * 6.5), () => 0.35), 0.5, 0.45), // shakes her head
      lamp: (x, y, z, t, p) => (p === 40 ? 0.8 + 0.2 * Math.sin(t * 9 + x * 5) : 1),
    },
    {
      name: 'puzzled',
      from: at(6, 'idea') - 0.5,
      dur: 0.6,
      seat: s.puzzled,
      at: [0, 0, 0],
      k: 1.3,
      rot: (t) => 0.15 * Math.sin(t * 1.4),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => (p >= 70 ? orbit(p, t) : p < 7 ? moves((q) => 0.5 + 0.12 * Math.sin(q * 5), (q) => 0.55 * Math.sin(q * 3.2), () => 0.55)(p, t) : null),
      size: (x, y, z, t, p) => (p > 15 && p < 20 ? ramp(t, net - 0.3 + (p - 16) * 0.14, net - 0.2 + (p - 16) * 0.14) : p >= 70 ? ramp(t, net - 0.45, net - 0.2) : 1),
    },
    {
      name: 'ground',
      from: cut - 0.5,
      dur: 0.6,
      ...under,
      rot: (t) => 0.35 - 0.2 * (t - 31),
      lamp: (x, y, z, t, p) => (p !== 14 ? 1 : x > CUT ? 0 : (0.35 + 0.65 * Math.max(0, Math.sin(x * 5 - t * 12)) ** 2)),
      ...thrown({ 10: { ...strikeSparks, start: cut } }),
      parts: (p, t) => (p === 8 ? M4().makeTranslation(CUT, 0.6 + 2.6 * ramp(t, cut + 0.05, cut + 0.4) ** 2, 0.76) : p === 66 ? M4().makeTranslation(1.2 - 0.5 * (t - cut), 0, 0) : null),
    },
    {
      name: 'scales',
      from: at(7, 'say') - 0.45,
      dur: 0.62,
      seat: s.scales,
      at: [0, 0.2, 0],
      k: 1.05,
      rot: (t) => -0.3 + 0.13 * (t - 32),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => (p === 67 ? pivot(0, 2.45, lean(t)) : p === 68 ? hang(-1)(t) : p === 69 ? hang(1)(t) : null),
    },
    { name: 'ended', from: at(7, 'find') - 0.4, dur: 0.6, seat: s.ended, at: [0, 1.62, 0], rot: (t) => 0.4 - 0.32 * (t - 35), tilt: -0.14, swirl: 0.3 },
    {
      name: 'night',
      from: at(8, 'wifi') - 0.5,
      dur: 0.6,
      seat: s.night,
      at: [0, 0, 0],
      k: 1.05,
      rot: (t) => -0.4 + 0.24 * (t - 36.5),
      order: byY,
      swirl: 0.25,
      lamp: (x, y, z, t, p) => (p === 40 ? 1 - ramp(t, dies + 0.45, dies + 0.5) : 1),
      size: (x, y, z, t, p) => (p > 15 && p < 20 ? 1 - ramp(t, dies + (19 - p) * 0.12, dies + 0.08 + (19 - p) * 0.12) : 1),
    },
    { name: 'yard', from: at(8, 'out') - 0.5, dur: 0.62, ...yard, rot: loop(look), order: byY, swirl: 0.3, arc: 0.2 },
  ];

  const FIRST = [[0, 2.0, 9.9], [0, 1.72, 0]];
  const camera = cameraPath(
    stage,
    [
      [0, 0, ...FIRST],
      [at(1, 'country'), 0.7, [0, 6.2, 8.8], [0, 0.95, 0]],
      [nine, 0.7, [0, 2.7, 12.6], [0, 1.5, 0]],
      [at(2, 'internet'), 1.4, [0.1, 2.2, 11.8], [0, 1.4, 0]],
      [at(2, 'almost') + 0.2, 0.6, [0, 1.9, 10.8], [0, 1.6, 0]],
      [at(3, 'hackers'), 0.6, [0, 1.9, 10.6], [0, 1.5, 0]],
      [at(3, 'nope'), 0.7, [0, 1.85, 9.2], [0, 1.6, 0]],
      [at(3, 'police') + 0.1, 0.5, [0, 1.6, 11.4], [0, 1.25, 0]],
      [lady, 0.6, [0, 1.9, 10.8], [0, 1.35, 0]],
      [at(4, 'digging'), 0.6, [0, 2.0, 9.6], [0, 1.35, 0]],
      [copper, 0.6, [0, 1.9, 10.4], [0, 1.5, 0]],
      [strike - 0.1, 0.7, [0, 2.4, 11.2], [0, 1.5, 0]],
      [strike + 0.35, 0.4, [0.15, 2.0, 9.4], [0.15, 1.35, 0]],
      [feeds + 0.3, 0.6, [0, 7.6, 8.6], [0, 0.75, 0]],
      [glass, 0.6, [0, 1.9, 11.0], [0, 1.45, 0]],
      [barely, 0.6, [0, 1.9, 10.4], [0, 1.5, 0]],
      [steal, 0.6, [0, 1.9, 11.2], [0, 1.65, 0]],
      [at(6, 'firewood'), 0.6, [0, 2.0, 10.4], [0, 1.35, 0]],
      [net, 0.8, [0, 1.8, 10.8], [0, 1.65, 0]],
      [cut, 0.6, [0, 2.3, 10.4], [0, 1.4, 0]],
      [at(7, 'say'), 0.6, [0, 1.9, 11.4], [0, 1.6, 0]],
      [ended, 0.6, [0, 1.8, 10.4], [0, 1.5, 0]],
      [at(8, 'wifi'), 0.6, [0, 1.8, 10.8], [0, 1.6, 0]],
      [at(8, 'there') + 0.1, 0.7, ...FIRST],
    ],
    duration,
  );

  const text = overlay(W, H, {
    title: { rows: [['How could a shovel'], ['cut off almost'], ['a whole country?', 1]], until: at(2) - 0.05, again: duration - 0.4 },
    words: words.slice(1), // the title says the first line
  });
  const labels = [
    ['Armenia, March 2011', 'about 90% offline, says the cable’s owner', 540, 236, nine + 0.1, at(2, 'almost') - 0.1],
    ['Georgia', 'the country next door', 540, 236, at(3, 'next') - 0.1, at(4) - 0.05],
    ['What police said', 'she was after scrap copper', 540, 236, copper - 0.1, strike - 0.2],
    ['Armenia', 'got most of its internet through Georgia', 540, 236, feeds + 0.15, glass - 0.65],
    ['Fibre-optic cable', 'light through glass', 540, 236, glass - 0.1, barely - 0.3],
    ['What she said', '“I did not cut this cable”', 540, 236, at(6) + 0.3, at(6, 'idea') + 0.4],
    ['Police: she confessed', '', 540, 236, at(7, 'say') + 0.1, at(7, 'she', 2) - 0.02],
    ['Her: “Physically, I could not do it”', '', 540, 236, at(7, 'she', 2) + 0.02, at(7, 'find') - 0.2],
  ];

  function frame(t, f, dt) {
    camera(t);
    const lit = ramp(t, at(3, 'police'), at(3, 'police') + 0.2) * (1 - ramp(t, at(4), at(4) + 0.3));
    stage.spill.color.setHex(blink(t) ? 0x4aa8ff : 0xff6a20);
    stage.spill.position.set(blink(t) ? -1.2 : 1.2, 2.2, 1.6);
    stage.spill.intensity = lit * 9;
    stage.place(scenes, t, dt);
    const indoor = ramp(t, at(3) - 0.2, at(3)) * (1 - ramp(t, at(3, 'police') - 0.4, at(3, 'police')));
    stage.draw(t, f, t / duration, indoor);
    return text(t, labels);
  }
  return { frame, sizes, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })), stage };
}
