// "One pile": scenes, camera and captions, all timed on the voice (words.json). Rendered by tools/make_reel.py.
import * as S from '/tools/cubes/shapes.js';
import { Stage, seat, ramp } from '/tools/cubes/engine.js';
import { M4, clock, rotAt, fit, byY, walker, cameraPath, overlay } from '/tools/cubes/kit.js';

const N = 42000; // more cubes than kit.N: these scenes hold several things at once
const SEA = { c: [0.06, 0.25, 0.36], g: [0.004, 0.03, 0.045], part: 90 },
  SAND = { c: [0.74, 0.58, 0.38] };

export async function build(canvas, W, H, world, words, duration) {
  const stage = new Stage(canvas, W, H, N),
    at = clock(words),
    put = S.move,
    as = (list, part) => list.map((q) => ({ ...q, part })),
    turned = (list, a) => list.map((q) => ({ ...q, x: q.x * Math.cos(a) + q.z * Math.sin(a), z: q.z * Math.cos(a) - q.x * Math.sin(a) }));

  const man = S.person(0.03),
    pile = S.peoplePile(780),
    winner = put(man, 0, 1.56, 0, 0.42) // stands on the top;
  // people on their way up: one part each, `climb` moves them
  const CLIMB = 44,
    route = (i) => 0.35 + (i / CLIMB) * 5.7 + 0.35 * Math.sin(i * 7),
    walk = S.rng(3);
  const climbers = Array.from({ length: CLIMB }, (_, i) => S.mini(0, 0, 0, 0.34, walk, { part: 120 + i })).flat();
  const climb = (t, p) => {
    const i = p - 120,
      u = (((t * (0.14 + 0.03 * Math.sin(i * 5)) + i * 0.618) % 1) + 1) % 1,
      d = 2.35 * (1 - u) + 0.15,
      a = route(i);
    return [d * Math.cos(a), Math.max(0, 1.7 * (1 - d / 1.7)) + 0.03 + 0.03 * Math.abs(Math.sin(t * 9 + i)), d * Math.sin(a), Math.min(1, u * 10, (1 - u) * 10)];
  };

  // a low town behind the pile, and the big one of the last line
  const low = [];
  for (let i = 0; i < 13; i++) low.push(...S.block(-1.95 + i * 0.33, -1.95 - 0.3 * ((i * 7) % 3), 0.24, 0.24, 0.45 + 0.55 * ((i * 5) % 4) * 0.33, 0.045, i + 3));
  const town = [];
  const plots = [[-1.5, -0.5, 1.5], [-1.1, -0.95, 2.1], [-0.55, -1.15, 1.7], [0.55, -1.15, 2.0], [1.0, -0.8, 1.35], [1.5, -0.6, 1.9], [-1.6, 0.35, 0.8], [-1.2, 0.2, 1.05], [1.25, 0.3, 0.75], [1.65, 0.25, 1.1], [0.05, -1.5, 1.35], [-0.95, -0.1, 0.65], [0.85, -0.1, 0.9]];
  plots.forEach(([x, z, h], i) => town.push(...S.block(x, z, 0.34, 0.34, h, 0.046, i + 20)));

  // the Earth with people standing on it, and the same people as a tower
  const some = S.rng(12),
    planet = S.globe(world, 0.036, 1.2),
    standing = [],
    tower = [];
  for (let i = 0; i < 260; i++) {
    const y = 1 - (2 * (i + 0.5)) / 260,
      q = Math.sqrt(1 - y * y),
      a = i * 2.39996,
      v = [q * Math.cos(a), y, q * Math.sin(a)];
    standing.push(...S.mini(v[0] * 1.19, v[1] * 1.19, v[2] * 1.19, 0.24, some, { up: v, part: 100 + (i % 16) }));
  }
  for (let i = 0; i < 480; i++) {
    const k = i / 480,
      y = 1.0 + 2.55 * k,
      w = 0.06 + 0.42 * (1 - k) ** 2.2,
      a = i * 2.39996,
      d = w * Math.sqrt(some());
    tower.push(...S.mini(d * Math.cos(a), y, d * Math.sin(a), 0.25, some, { up: [0.5 * (some() - 0.5), 1, 0.5 * (some() - 0.5)], part: 98 }));
  }
  const moon = S.voxels((x, y, z) => Math.hypot(x, y, z) < 0.36 && { c: Math.sin(x * 19) * Math.sin(y * 17 + 2) * Math.sin(z * 15 + 1) > 0.3 ? S.GREY : S.WHITE, g: [0.1, 0.1, 0.1] }, [-0.36, -0.36, -0.36, 0.36, 0.36, 0.36], 0.035);
  const satellite = S.voxels((x, y, z) => (Math.abs(x) < 0.08 && Math.abs(y) < 0.1 && Math.abs(z) < 0.08 ? { c: S.ORANGE, g: [0.3, 0.08, 0.006], part: 94 } : Math.abs(y) < 0.07 && Math.abs(z) < 0.018 && Math.abs(x) < 0.36 && { c: [0.12, 0.25, 0.42], g: [0.02, 0.08, 0.16], part: 94 }), [-0.38, -0.12, -0.1, 0.38, 0.12, 0.1], 0.026);
  const floater = put(man.map((q) => ({ ...q, c: q.part === 2 && q.z > 0.1 ? q.c : S.WHITE })), 0, 0, 0, 0.42);

  const khalifa = S.burj(0.026, 1.72),
    line = S.voxels((x, y, z) => Math.floor((x + 5) / 0.1) % 2 && { c: S.ORANGE, g: S.HOT, part: 96 }, [-1.75, 1.73, 0.9, 1.75, 1.77, 0.94], 0.04);

  const press = S.voxels((x, y, z) => (y < 0.34 ? { c: Math.floor((x + z + 9) / 0.2) % 2 && y < 0.2 ? S.DARK : S.ORANGE, part: 87 } : Math.hypot(x, z) < 0.16 && { c: S.GREY, part: 87 }), [-0.85, 0, -0.5, 0.85, 1.9, 0.5], 0.042);
  const ruler = S.voxels((x, y, z) => ({ c: (y / 0.0725) % 1 < 0.42 && x > ((y / 0.29) % 1 < 0.12 ? -0.09 : 0.02) ? S.DARK : S.WHITE, g: [0.05, 0.05, 0.05] }), [-0.13, 0, -0.03, 0.13, 0.6, 0.03], 0.018);

  // the cliff, the truck and the people it tips into the sea
  const folk = S.rng(21),
    LOAD = 36;
  const cliff = S.voxels((x, y, z) => y > 0 && x < 0.52 + 0.1 * Math.sin(y * 7 + z * 3) && { c: y > 1.0 ? [0.26, 0.36, 0.2] : Math.sin(x * 6 + y * 9) > 0.75 ? S.GREY : [0.32, 0.25, 0.2] }, [-1.75, 0, -0.7, 0.7, 1.1, 0.62], 0.052);
  const inBed = [];
  for (let i = 0; i < 210; i++) inBed.push(...S.mini(-0.28 + 1.12 * folk(), 0.58 + 0.42 * folk(), -0.32 + 0.64 * folk(), 0.24, folk, { part: 84, up: [folk() - 0.5, 1, folk() - 0.5] }));
  const falling = Array.from({ length: LOAD }, (_, i) => S.mini(0, 0, 0, 0.24, folk, { part: 130 + i, arms: true })).flat();
  const water = (x0, x1, z0, z1, rows, step = 0.055) => {
    const l = [];
    for (let x = x0; x <= x1; x += step) for (let z = z0; z <= z1; z += step) l.push({ x, y: 1, z, s: step, ao: 1, ...SEA });
    for (let x = x0; x <= x1; x += step) for (let j = 0; j < rows; j++) l.push({ x, y: j / rows, z: z1, s: step, ao: 0.8, ...SEA });
    return l;
  };
  const TIP = [0.85 - 0.45, 1.1 + 0.46];
  const truck = put(S.join(S.tipper(0.032), inBed), -0.45, 1.1, 0);

  // a beach: y of the sand falls towards the viewer
  const dune = (x, z) => 0.62 - 0.36 * (z + 1.2) + 0.03 * Math.sin(x * 5 + z * 4);
  const beach = S.join(
    S.voxels((x, y, z) => y < dune(x, z) && SAND, [-1.75, 0, -1.2, 1.75, 0.75, 0.55], 0.05),
    put(S.palm(0.036), -1.15, 0.5, -0.75, 1.12),
    put(S.umbrella(0.03), 0.85, 0.36, -0.5, 1.1),
    put(man, -0.1, dune(0, -0.35) - 0.02, -0.35, 0.72),
    S.voxels((x, y, z) => ({ c: Math.floor((x + 5) / 0.1) % 2 ? S.WHITE : S.ORANGE }), [0.62, 0.36, -0.2, 1.05, 0.4, 0.2], 0.04),
    S.voxels((x, y, z) => Math.hypot(x, y, z) < 0.15 && { c: Math.floor((Math.atan2(z, x) / Math.PI + 1) * 3) % 2 ? S.ORANGE : S.WHITE, part: 88 }, [-0.15, -0.15, -0.15, 0.15, 0.15, 0.15], 0.03),
    water(-1.75, 1.75, -1.2, 1.25, 22),
  );
  const strand = fit((s) => S.hair(s, 1.0), N * 0.8, 0.028),
    film = [];
  for (let x = -1.7; x <= 1.7; x += 0.034) for (let z = -0.02; z <= 0.13; z += 0.034) film.push({ x, y: 0, z, s: 0.034, ao: 1, c: S.ICE, g: [0.2, 0.75, 1.2], part: 89 });

  const cows = [[-0.25, 1.0, 0.3, 0], [-0.75, -0.35, -0.35, 1], [0.95, -0.2, 2.6, 2], [0.15, -1.7, 0.3, 3], [-1.3, -2.0, -0.3, 4], [1.5, -2.1, 2.9, 5]];
  const little = S.cow(0.04),
    party = S.loose(150, 0.035, 9, { c: S.ORANGE, g: [0.7, 0.2, 0.02] }),
    victor = put(man, 0, 0.95, 0, 0.78);
  const PAN = 1.13,
    heap = put(S.peoplePile(95, { R: 0.5, H: 0.62, h: 0.25, core: 0.06 }), -1.1, PAN, 0).map((q) => ({ ...q, part: 68 })),
    herd = as(S.join(put(turned(S.cow(0.045, 1), 0.3), 1.07, PAN, 0.12, 0.42), put(turned(S.cow(0.045, 2), 2.6), 1.12, PAN, -0.2, 0.42), put(turned(S.cow(0.045, 4), 0.1), 1.08, PAN + 0.45, -0.02, 0.42)), 69);

  const list = {
    pile: S.join(pile, climbers, low, winner),
    planet: S.join(put(planet, 0, 0, 0), standing),
    space: S.join(planet, tower, put(moon, 1.15, 2.75, -0.6), satellite, floater),
    burj: S.join(pile, put(khalifa, -0.72, 0, 1.15), line, climbers),
    wonder: S.join(put(pile, 0.62, 0, -0.85, 0.62), put(man, -0.62, 0, 0.35, 1.1), put(S.glyph('?', 0.04, { size: 0.75, depth: 0.2 }), -0.62, 2.1, 0.35)),
    press: S.join(man, press),
    cubed: fit((s) => S.cubed(s), N * 0.95, 0.034),
    measure: S.join(put(man, -0.72, 0, 0), put(S.cubed(0.04), 0.42, 0, 0.35, 0.4 / 1.9), put(ruler, 0.76, 0, 0.42, 0.7), put(S.glyph('16"', 0.036, { size: 0.5, depth: 0.2 }), 0.5, 0.95, 0.1)),
    dump: S.join(cliff, truck, falling, water(-1.75, 1.9, -0.7, 1.2, 6)),
    beach,
    hair: S.join(strand, film),
    podium: S.join(S.podium(0.034), victor, put(little, -0.08, 0.95, 0, 0.85), party),
    cows: S.join(...cows.map(([x, z, a, k]) => put(turned(S.cow(0.044, k), a), x, 0, z, k ? 0.85 : 0.95))),
    scales: S.join(fit((s) => S.scales(s), N * 0.45, 0.026), heap, herd),
    small: S.join(put(pile, 0, 0, 0, 0.62), put(man, 1.0, 0, 0.55, 0.95)),
    town: S.join(town, put(khalifa, 0, 0, -0.55, 1.62), put(S.crane(0.036), -0.75, 0, 0.55, 0.85), put(S.rocket(0.036), 0.75, 0, 0.75, 0.85), put(S.peoplePile(110, { R: 0.55, H: 0.5, h: 0.24, core: 0.06 }), 0.05, 0, 0.75)),
  };
  const sizes = Object.fromEntries(Object.entries(list).map(([k, v]) => [k, v.length]));
  const s = Object.fromEntries(Object.entries(list).map(([k, v], i) => [k, seat(v, N, 31 + i)]));

  const billion = at(1, 'billion'),
    giant = at(1, 'giant'),
    high = at(2, 'high'),
    space = at(2, 'space?'),
    nope = at(2, 'nope'),
    tall = at(2, 'tall'),
    khal = at(2, 'burj'),
    squish = at(3, 'squish'),
    cube = at(3, 'cube'),
    sixteen = at(3, 'sixteen'),
    dumped = at(4, 'dumped'),
    ocean = at(4, 'ocean'),
    flood = at(4, 'flood'),
    calm = at(5, 'not'),
    width = at(5, 'width'),
    heaviest = at(6, 'heaviest'),
    drop = at(6, 'not') + 0.32,
    herdAt = at(6, 'cows'),
    weigh = at(6, 'all'),
    one = at(7, 'little'),
    building = at(7, 'building'),
    back = duration - 0.74;

  // the man on the top of the pile
  const king = (shift = 0, grow = () => 0) => {
    const f = stand(0, 1.56, 0, 0.42, cheer(() => 1));
    return (p, t) => (p > 0 && p < 7 ? M4().makeTranslation(0, 1.56 * grow(t), 0).multiply(f(p, t - shift)) : null);
  };
  const flicker = (x, y, z, t, p) => (p === 41 ? 0.75 + 0.25 * Math.sin(t * 3 + x * 23 + z * 31 + y * 11) : p === 95 ? 0.7 + 0.3 * Math.sin(y * 8 - t * 6) : 1);
  const crowd = (shift = 0, k = 0.035) => ({
    wave: (x, y, z, t, p) => {
      if (p >= 120) return climb(t - shift, p);
      return [0, S.jostle(t - shift, p, k), 0];
    },
    size: (x, y, z, t, p) => (p >= 120 ? climb(t - shift, p)[3] : 1),
    lamp: flicker,
  });
  const stand = (x, y, z, k, f) => {
    const a = M4().makeTranslation(x, y, z).multiply(M4().makeScale(k, k, k)),
      b = a.clone().invert();
    return (p, t) => (p > 0 && p < 7 ? a.clone().multiply(f(p, t) || M4()).multiply(b) : null);
  };
  // the man with both arms up (`up` 0 to 1) and swinging
  const cheer = (up, look = () => 0) => (p, t) => {
    const u = up(t);
    if (p === 2) return rotAt('y', look(t), 0, 1.5, 0);
    if (p === 3) return rotAt('z', -(2.55 + 0.25 * Math.sin(t * 11)) * u, -0.25, 1.3, 0);
    if (p === 4) return rotAt('z', (2.55 + 0.25 * Math.sin(t * 11 + 1)) * u, 0.25, 1.3, 0);
    return null;
  };
  const scratch = (p, t) => {
    if (p === 2) return rotAt('z', 0.16 * Math.sin(t * 4), 0, 1.45, 0).multiply(rotAt('y', 0.5, 0, 1.5, 0));
    if (p === 4) return rotAt('z', 2.6 + 0.16 * Math.sin(t * 16), 0.25, 1.3, 0);
    return null;
  };

  const squeeze = (t) => 1 - 0.62 * ramp(t, squish + 0.02, squish + 0.42) - 0.05 * ramp(t, squish + 0.5, cube - 0.4);
  const spill = (t, p) => {
    // thrown one after the other out of the raised bed, then a splash
    const i = p - 130,
      u = t - dumped - 0.12 - (i / LOAD) * 0.95,
      q = (n) => Math.abs((Math.sin(i * 91.7 + n * 37.1) * 4375.5) % 1);
    if (u < 0) return [TIP[0], TIP[1], 0, 0, 0];
    const y = TIP[1] + 0.35 + 0.7 * u - 3.6 * u * u;
    return [TIP[0] + 0.15 + (0.75 + 0.7 * q(1)) * u, y, (q(2) - 0.5) * (0.5 + 1.4 * u), y < 0.05 ? 0 : Math.min(1, u * 9), u * (6 + 6 * q(3))];
  };
  const tipped = (t) => -0.95 * ramp(t, dumped - 0.25, dumped + 0.4);
  const swell = (x, z, t) => 0.028 * Math.sin(x * 5 + t * 5) + 0.022 * Math.sin(z * 7 - t * 4 + x * 2);

  // what the question imagines: the sea comes up the beach, and on "not really" it is back where it was
  const level = (t) => 0.17 + 0.78 * ramp(t, flood - 0.1, flood + 0.75) * (1 - ramp(t, calm - 0.02, calm + 0.42)),
    wet = (t) => ramp(t, flood, flood + 0.4) * (1 - ramp(t, calm + 0.1, calm + 0.4));

  const lean = (t) => 0.3 * Math.exp(-Math.max(0, t - weigh + 0.35) * 2.6) * Math.cos(Math.max(0, t - weigh + 0.35) * 8) + 0.015 * Math.sin(t * 5);
  const hang = (side) => (t) => {
    const a = lean(t);
    return M4().makeTranslation(side * 1.1 * (Math.cos(a) - 1), side * 1.1 * Math.sin(a), 0);
  };

  const first = { seat: s.pile, at: [0, 0, 0.1], order: byY },
    turn = (t) => 0.16 * Math.sin((t * Math.PI * 2) / (duration / 6));
  const cowNod = (x, y, z, t, p) => (p === 81 ? [0, 0.05 * Math.sin(t * 5 + Math.round(z * 1.5) * 2 + Math.round(x)), 0] : p === 82 ? [0, 0, 0.1 * Math.sin(t * 9 + x) * (1.1 - y)] : [0, 0, 0]);

  const taller = (t) => 0.75 * ramp(t, high - 0.1, high + 0.85);
  const scenes = [
    { name: 'pile', from: -1, dur: 0.1, ...first, ...crowd(), parts: king(), rot: turn },
    { name: 'planet', from: billion - 0.42, dur: 0.6, seat: s.planet, at: [0, 1.45, 0], rot: (t) => -0.5 + 0.75 * (t - 1), swirl: 0.3, wave: (x, y, z, t, p) => (p < 100 ? [0, 0, 0] : [x, y, z].map((q) => q * Math.max(0, Math.sin(t * 8 + p * 2.4)) * 0.05)) },
    {
      name: 'pile',
      from: giant - 0.4,
      dur: 0.6,
      ...first,
      ...crowd(),
      swirl: 0.35,
      parts: king(0, taller),
      // on "how high" it tries to grow
      wave: (x, y, z, t, p) => {
        const g = taller(t),
          [a, b, c] = p >= 120 ? climb(t, p) : [0, S.jostle(t, p), 0];
        if (p > 0 && p < 7) return [0, 0, 0];
        return p === 41 || !p ? [0, p || z < -1.7 ? 0 : y * g, 0] : [a, b + (y + b) * g, c];
      },
      rot: turn,
    },
    {
      name: 'space',
      from: at(2, 'all') - 0.3,
      dur: 0.66,
      seat: s.space,
      at: [0, -0.1, 0],
      rot: (t) => 0.35 * Math.sin((t - 5.4) * 0.9),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => {
        if (p === 94) return M4().makeTranslation(1.25 * Math.cos(t * 1.6 + 2), 2.0 + 0.25 * Math.sin(t * 1.6), 0.9 * Math.sin(t * 1.6 + 2)).multiply(M4().makeRotationZ(0.4));
        if (p > 0 && p < 7) return M4().makeTranslation(-1.1, 2.15 + 0.1 * Math.sin(t * 2), 0.5).multiply(M4().makeRotationZ(0.5 + 0.4 * (t - space))).multiply(rotAt('x', p === 3 || p === 4 ? -0.7 + 0.5 * Math.sin(t * 5 + p) : p === 5 || p === 6 ? 0.4 * Math.sin(t * 3 + p * 3) : 0, 0, p < 5 ? 0.57 : 0.35, 0));
        return null;
      },
      wave: (x, y, z, t, p) => (p === 98 ? [0.05 * (y - 1) ** 2 * Math.sin(t * 3.2), 0, 0] : [0, 0, 0]), // the tower sways
    },
    {
      name: 'burj',
      from: nope + 0.25,
      dur: 0.68,
      seat: s.burj,
      at: [0, 0.1, -0.2],
      rot: (t) => -0.3 + 0.17 * (t - 7.6),
      order: byY,
      swirl: 0.25,
      ...crowd(),
      size: (x, y, z, t, p) => (p >= 120 ? climb(t, p)[3] : p === 96 ? ramp(t, tall + 0.12 + (x + 1.7) * 0.1, tall + 0.18 + (x + 1.7) * 0.1) : 1),
    },
    { name: 'wonder', from: at(3) - 0.1, dur: 0.62, seat: s.wonder, at: [0, 0, 0], k: 1.12, rot: (t) => 0.2 - 0.14 * (t - 10), order: byY, swirl: 0.25, parts: stand(-0.62, 0, 0.35, 1.1, scratch), wave: (x, y, z, t, p) => [0, S.jostle(t, p), 0] },
    {
      name: 'press',
      from: squish - 0.62,
      dur: 0.58,
      seat: s.press,
      at: [0, 0.1, 0],
      k: 1.35,
      rot: (t) => -0.25 + 0.2 * (t - 12),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => {
        const k = squeeze(t),
          wide = 1 + 0.75 * (1 - k);
        if (p === 87) return M4().makeTranslation(0, 1.88 * k + 0.35 * (1 - ramp(t, squish - 0.12, squish + 0.05)), 0);
        return p > 0 && p < 7 ? M4().makeScale(wide, k, wide).multiply(cheer(() => 0.75 * (1 - ramp(t, squish, squish + 0.25)))(p, t) || M4()) : null;
      },
    },
    {
      name: 'cubed',
      from: cube - 0.48,
      dur: 0.56,
      seat: s.cubed,
      at: [0, 0.35, 0],
      k: 1.1,
      rot: (t) => -0.55 + 0.6 * (t - cube + 0.3),
      swirl: 0.3,
      lift: (t) => 0.32 * Math.abs(Math.sin((t - cube) * 5.2)) * Math.exp(-Math.max(0, t - cube) * 1.6),
      size: (x, y, z, t, p) => (p === 97 ? 1 - 0.9 * ramp(Math.abs(((t - cube) % 0.7) - 0.45), 0.07, 0.03) : 1),
    },
    {
      name: 'measure',
      from: sixteen - 0.42,
      dur: 0.58,
      seat: s.measure,
      at: [0, 0, 0],
      k: 1.42,
      rot: (t) => 0.16 - 0.12 * (t - 15),
      order: byY,
      swirl: 0.25,
      parts: stand(-0.72, 0, 0, 1, (p, t) => (p === 2 ? rotAt('y', 0.45, 0, 1.5, 0).multiply(rotAt('x', 0.28 + 0.06 * Math.sin(t * 6), 0, 1.4, 0)) : p === 4 ? rotAt('z', 0.95 + 0.12 * Math.sin(t * 9), 0.25, 1.3, 0) : null)),
      wave: (x, y, z, t, p) => (!p && y > 1.05 ? [0, 0.03 * Math.sin(t * 6), 0] : [0, 0, 0]),
    },
    {
      name: 'dump',
      from: at(4) + 0.05,
      dur: 0.7,
      seat: s.dump,
      at: [-0.05, 0, 0],
      rot: (t) => -0.3 + 0.12 * (t - 17),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => (p === 83 || p === 84 ? rotAt('z', tipped(t), TIP[0], TIP[1] - 0.05, 0) : p >= 130 ? M4().makeTranslation(...spill(t, p)).multiply(M4().makeRotationZ(-spill(t, p)[4])) : null),
      wave: (x, y, z, t, p) => {
        if (p !== 90) return [0, 0, 0];
        const hit = ramp(t, dumped + 0.6, dumped + 0.9),
          d = Math.hypot(x - 1.15, z);
        return [0, y * (0.2 + swell(x, z, t) + 0.1 * hit * Math.sin(d * 14 - t * 16) * Math.exp(-d * 1.6)) - y, 0];
      },
      // the bed empties from the top
      size: (x, y, z, t, p) => (p === 84 ? 1 - ramp(t, dumped + 0.1 + 0.8 * (2.15 - y), dumped + 0.25 + 0.8 * (2.15 - y)) : p >= 130 ? spill(t, p)[3] : 1),
    },
    {
      name: 'beach',
      from: ocean - 0.12,
      dur: 0.68,
      seat: s.beach,
      at: [0, 0.05, 0],
      rot: (t) => 0.26 - 0.13 * (t - 20),
      order: byY,
      swirl: 0.25,
      parts: (p, t) =>
        p === 88
          ? M4().makeTranslation(-0.75, Math.max(dune(-0.75, 0.1) + 0.15, level(t) + 0.1 + 0.03 * Math.sin(t * 6)), 0.15).multiply(M4().makeRotationZ(t * 1.5))
          : p === 86
            ? rotAt('y', 0.08 * Math.sin(t * 2.5), -1, 1, -0.75)
            : stand(-0.1, dune(0, -0.35) - 0.02, -0.35, 0.72, cheer(wet, (q) => 0.4 * Math.sin(q * 5) * wet(q)))(p, t),
      wave: (x, y, z, t, p) => (p === 90 ? [0, y * (level(t) + swell(x, z, t) * (1 + 1.3 * wet(t))) - y, 0] : [0, 0, 0]),
    },
    {
      name: 'hair',
      from: at(5, 'way') - 0.62,
      dur: 0.72,
      seat: s.hair,
      at: [0, 0.98, 0],
      rot: (t) => -0.42 + 0.24 * (t - 24),
      swirl: 0.3,
      lamp: (x, y, z, t, p) => (p === 89 ? 0.7 + 0.3 * Math.sin(x * 5 - t * 7) : 1),
      wave: (x, y, z, t, p) => [0, p === 89 ? 0 : 0.02, 0],
    },
    {
      name: 'podium',
      from: at(6) - 0.05,
      dur: 0.66,
      seat: s.podium,
      at: [0, 0.2, 0],
      k: 1.15,
      rot: (t) => -0.22 + 0.13 * (t - 27),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => {
        const u = Math.max(0, t - drop);
        if (p >= 80 && p <= 82) return M4().makeTranslation(0, 3.4 * (1 - ramp(t, drop - 0.32, drop + 0.02) ** 1.5) + 0.1 * Math.abs(Math.sin(u * 13)) * Math.exp(-u * 6), 0);
        if (p > 0 && p < 7) {
          const away = M4()
            .makeTranslation(0.92 * Math.min(1, u * 2.8), (0.42 - 0.95) * ramp(u, 0.12, 0.36) + 0.4 * Math.sin(Math.PI * Math.min(1, u * 2.8)), 0.12 * Math.min(1, u * 3))
            .multiply(rotAt('z', -2 * Math.PI * ramp(u, 0, 0.38), 0, 1.5, 0));
          return away.multiply(stand(0, 0.95, 0, 0.78, cheer((q) => 1 - ramp(q, drop + 0.2, drop + 0.45)))(p, t));
        }
        return null;
      },
      wave: (x, y, z, t, p) => (p === 9 ? S.fly(x, y, z, t, { from: [0, 1.6, -0.3], v: [0, 3.4, 0], every: 0.8, life: 0.75, start: heaviest - 0.3, spread: 4 }) : [0, 0, 0]),
      size: (x, y, z, t, p) => (p === 9 ? S.fly(x, y, z, t, { from: [0, 1.6, -0.3], v: [0, 3.4, 0], every: 0.8, life: 0.75, start: heaviest - 0.3, spread: 4 })[3] : 1),
    },
    { name: 'cows', from: herdAt - 0.56, dur: 0.56, seat: s.cows, at: [0, 0.1, 0], rot: (t) => -0.2 + 0.2 * (t - 29.3), order: byY, swirl: 0.25, wave: cowNod },
    {
      name: 'scales',
      from: weigh - 0.55,
      dur: 0.6,
      seat: s.scales,
      at: [0, 0.2, 0],
      k: 0.97,
      rot: (t) => -0.2 + 0.13 * (t - 30.5),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => (p === 67 ? rotAt('z', lean(t), 0, 2.45, 0) : p === 68 ? hang(-1)(t) : p === 69 ? hang(1)(t) : null),
    },
    { name: 'small', from: one - 0.55, dur: 0.64, seat: s.small, at: [-0.1, 0, 0], k: 1.15, rot: (t) => 0.25 - 0.2 * (t - 32.5), order: byY, swirl: 0.3, parts: stand(1.0, 0, 0.55, 0.95, (p, t) => (p === 2 ? rotAt('y', -0.7, 0, 1.5, 0) : p === 3 ? rotAt('z', -1.25 + 0.1 * Math.sin(t * 9), -0.25, 1.3, 0) : null)), wave: (x, y, z, t, p) => [0, S.jostle(t, p), 0] },
    {
      name: 'town',
      from: building - 0.56,
      dur: 0.68,
      seat: s.town,
      at: [0, 0.05, 0],
      k: 1.0,
      rot: (t) => -0.3 + 0.24 * (t - 34),
      order: byY,
      swirl: 0.3,
      lamp: flicker,
      parts: (p, t) => {
        const u = Math.max(0, t - building - 0.15);
        if (p === 91) return rotAt('y', 0.6 + 1.1 * (t - building), -0.75, 0, 0.55);
        return p === 92 || p === 93 ? M4().makeTranslation(0, 1.6 * u * u, 0) : null;
      },
      wave: (x, y, z, t, p) => [0, S.jostle(t, p, 0.03), 0],
      size: (x, y, z, t, p) => (p === 93 ? 0.8 + 0.5 * Math.sin(t * 50 + x * 90) : 1),
    },
    { name: 'pile', from: back, dur: 0.7, ...first, ...crowd(duration), parts: king(duration), lamp: (x, y, z, t, p) => flicker(x, y, z, t - duration, p), rot: (t) => turn(t - duration), swirl: 0.3, arc: 0.2 },
  ];

  const FIRST = [[0, 2.5, 11.0], [0, 1.7, 0]];
  const camera = cameraPath(
    stage,
    [
      [0, 0, ...FIRST],
      [billion + 0.1, 0.6, [0, 2.2, 11.6], [0, 1.75, 0]],
      [giant, 0.6, [0, 2.6, 10.8], [0, 1.8, 0]],
      [high + 0.7, 0.8, [0, 1.6, 12.0], [0, 2.0, 0]],
      [space - 0.3, 0.6, [0, 2.6, 12.2], [0, 1.85, 0]],
      [tall, 0.8, [0, 1.9, 10.8], [0, 1.35, 0]],
      [at(2, 'khalifa') + 0.4, 0.9, [-0.2, 1.7, 9.4], [-0.1, 1.2, 0]],
      [at(3, 'even'), 0.6, [0, 1.9, 10.4], [0, 1.45, 0]],
      [squish, 0.6, [0, 1.9, 11.4], [0, 1.6, 0]],
      [cube, 0.6, [0, 2.3, 10.4], [0, 1.5, 0]],
      [sixteen, 0.6, [0, 1.9, 11.4], [0, 1.2, 0]],
      [at(3, 'wide') + 0.5, 0.9, [0.1, 1.7, 10.6], [0.1, 1.05, 0]],
      [dumped - 0.3, 0.7, [0, 2.5, 11.2], [0, 1.4, 0]],
      [ocean + 0.5, 0.7, [0, 2.7, 10.8], [0, 1.35, 0]],
      [flood + 0.7, 0.7, [0, 2.3, 10.0], [0, 1.4, 0]],
      [at(5, 'way'), 0.7, [0, 2.0, 10.4], [0, 1.65, 0]],
      [width + 1.1, 0.9, [0, 1.6, 9.2], [0, 1.5, 0]],
      [heaviest, 0.7, [0, 2.0, 11.2], [0, 1.6, 0]],
      [herdAt, 0.6, [0, 4.2, 10.6], [0, 0.9, 0]],
      [weigh, 0.6, [0, 2.0, 11.4], [0, 1.6, 0]],
      [one, 0.6, [0, 1.9, 10.6], [0, 1.4, 0]],
      [building, 0.7, [0, 2.5, 11.6], [0, 1.65, 0]],
      [duration - 0.04, 0.7, ...FIRST],
    ],
    duration,
  );

  const text = overlay(W, H, {
    title: { rows: [['What if all'], ['8 billion people', 1], ['made one pile?']], until: at(2) - 0.05, again: duration - 0.4 },
    words: words.slice(1), // the title says the first line
  });
  const labels = [
    ['Burj Khalifa, 828 m', 'the tallest building there is', 540, 236, khal - 0.1, at(3) - 0.05],
    ['One adult, about 62 kg', '', 540, 236, squish - 0.1, cube - 0.35],
    ['16 inches', 'about 40 cm on each side', 540, 236, sixteen, at(4) - 0.05],
    ['One hair, cut across', 'zoomed in', 540, 236, at(5, 'way'), at(6) - 0.05],
    ['The sea goes up this much', '', 540, 1262, width + 0.2, at(6) - 0.05],
    ['All people: 390 million tonnes', 'All cattle: 420 million tonnes', 540, 236, weigh - 0.2, one - 0.55],
  ];

  function frame(t, f, dt) {
    camera(t);
    stage.spill.position.set(0, 1.2, 2.2);
    stage.spill.intensity = 0;
    stage.place(scenes, t, dt);
    stage.draw(t, f, t / duration, 0);
    return text(t, labels);
  }
  return { frame, sizes, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })), stage };
}
