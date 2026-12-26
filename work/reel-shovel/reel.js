// "Shovel": scenes, camera and captions, all timed on the voice (words.json). Rendered by tools/make_reel.py.
import * as S from '/tools/cubes/shapes.js';
import { Stage, seat, ramp } from '/tools/cubes/engine.js';
import { N, ACCENT, M4, clock, rotAt, fit, byY, walker, cameraPath, overlay } from '/tools/cubes/kit.js';
import { makePhone } from '/tools/cubes/phone.js';

// a phone that has lost its connection
function offline(c) {
  c.fillStyle = '#0b0d10';
  c.fillRect(0, 0, 512, 1090);
  c.lineCap = 'round';
  c.lineWidth = 30;
  c.strokeStyle = '#56606a';
  for (const r of [70, 135, 200]) {
    c.beginPath();
    c.arc(256, 520, r, -Math.PI * 0.76, -Math.PI * 0.24);
    c.stroke();
  }
  c.fillStyle = '#56606a';
  c.beginPath();
  c.arc(256, 516, 22, 0, 7);
  c.fill();
  c.strokeStyle = ACCENT;
  c.lineWidth = 34;
  c.beginPath();
  c.moveTo(118, 300);
  c.lineTo(394, 560);
  c.stroke();
  c.fillStyle = '#f1efea';
  c.font = '700 66px Inter';
  c.textAlign = 'center';
  c.fillText('No internet', 256, 700);
  c.textAlign = 'left';
}

const GEORGIA = { c: S.WHITE, part: 30 },
  ARMENIA = { c: [0.5, 0.36, 0.26], g: [0.62, 0.16, 0.014], part: 31 };

export async function build(canvas, W, H, world, words, duration) {
  const stage = new Stage(canvas, W, H, N),
    phone = makePhone(stage, { offline }),
    at = clock(words);

  const woman = S.granny(0.025),
    man = S.person(0.026),
    spade = S.move(S.shovel(0.042, 8), 0, 0, 0, 0.37), // to the scale of the people
    rest = (...lists) => N * 0.96 - lists.reduce((n, l) => n + l.length, 0);
  const CUT = 0.35;
  const digger = (who) => S.join(who, spade, S.move(fit((s) => S.heap(s), rest(who, spade), 0.03), 0, 0, 0.75, 0.62));
  const list = {
    shovel: S.join(
      S.move(fit((s) => S.shovel(s), N * 0.6), 0, 0.1, 0),
      fit((s) => S.heap(s), N * 0.36),
    ),
    dig: digger(woman),
    armenia: fit((s) => S.countries(world, { Armenia: ARMENIA }, s, { width: 2.7 })),
    year: fit((s) => S.slab('2011', s, { w: 2.95, h: 1.7, size: 0.85 })),
    georgia: fit((s) => S.countries(world, { Georgia: { c: S.ORANGE, g: [0.2, 0.05, 0.004] } }, s, { width: 3.1 })),
    coil: fit((s) => S.coil(s)),
    both: fit((s) => S.countries(world, { Georgia: GEORGIA, Armenia: ARMENIA }, s, { width: 3.0, line: [[41.9, 41.95], [43.4, 42.0], [44.6, 41.85], [44.85, 41.3], [44.5, 40.2]] })),
    ten: fit((s) => S.ten(s)),
    hours: fit((s) => S.slab('12', s, { w: 2.4, h: 2.4, size: 1.12, sub: 'hours' })),
    fibre: fit((s) => S.fibre(s)),
    wood: S.join(S.move(woman, 0.68, 0, 0.35), S.move(fit((s) => S.logs(s), rest(woman)), -0.55, 0, -0.1, 0.6)),
    beside: S.join(S.move(woman, 0.85, 0, 0.5, 0.62), S.move(fit((s) => S.fibre(s), rest(woman)), -0.42, 0, 0)),
    puzzled: S.join(woman, S.move(fit((s) => S.wifi(s), rest(woman)), 0, 1.72, -0.1, 0.44)),
    wifi: fit((s) => S.wifi(s)),
    man: digger(man),
  };
  const spare = S.shovel(0.05, 8);
  list.ground = S.join(
    S.move(spare, 0, 0, 0, 0.62),
    fit((s) => S.buried(s, { cut: CUT }), rest(spare)),
  );
  const sizes = Object.fromEntries(Object.entries(list).map(([k, v]) => [k, v.length]));
  const s = Object.fromEntries(Object.entries(list).map(([k, v], i) => [k, seat(v, N, 31 + i)]));

  // the old woman: arms forward by `hold`, head turned by `look`
  const moves = (hold, look = () => 0, inward = 0.42) => (part, t) => {
    const h = hold(t);
    if (part === 2) return rotAt('y', look(t), 0, 1.4, 0).multiply(rotAt('x', 0.12 * h, 0, 1.25, 0));
    if (part === 3) return rotAt('x', -h, -0.2, 1.18, 0).multiply(rotAt('z', inward * h, -0.235, 1.18, 0));
    if (part === 4) return rotAt('x', -h, 0.2, 1.18, 0).multiply(rotAt('z', -inward * h, 0.235, 1.18, 0));
    return null;
  };
  // one stroke of the shovel takes 0.9 s
  const stroke = (t) => 0.5 + 0.5 * Math.sin((t * Math.PI * 2) / 0.9);
  const spadeAt = (z) => (t) =>
    M4()
      .makeTranslation(0, 0.04 + 0.2 * stroke(t), z)
      .multiply(M4().makeRotationX(-0.12 - 0.12 * stroke(t)));
  const digs = (body, z) => (p, t) => (p === 8 ? spadeAt(z)(t) : p > 0 && p < 7 ? body(p, t) : null);
  const womanDigs = digs(moves((t) => 0.95 + 0.25 * stroke(t)), 0.5);
  const still = walker(
    () => [0, 0],
    () => 0,
    () => 0,
    (t) => 0.7 + 0.2 * stroke(t),
  );
  const manDigs = digs(still, 0.5);
  const placed = (f, x, z, k = 1) => (p, t) => {
    if (p === 0 || p > 6) return null;
    const m = f(p, t) || M4();
    return M4().makeTranslation(x, 0, z).multiply(M4().makeScale(k, k, k)).multiply(m).multiply(M4().makeScale(1 / k, 1 / k, 1 / k)).multiply(M4().makeTranslation(-x, 0, -z));
  };

  const off = at(1, 'off'),
    strike = at(3, 'cable') + 0.22,
    fed = at(3, 'fed'),
    nine = at(4, 'nine'),
    copper = at(5, 'copper'),
    light = at(5, 'light'),
    net = at(7, 'internet'),
    dies = at(8, 'dies');
  const opening = { seat: s.shovel, at: [0.62, 0, -0.1], k: 0.93 },
    turn = (t) => 0.32 + 0.22 * Math.sin(t * 1.3),
    again = (f) => (t) => f(t - duration);

  // light that runs along the cable, and nothing past the cut after the strike
  const run = (x, t) => 0.35 + 0.65 * Math.max(0, Math.sin(x * 5 - t * 11)) ** 2;
  const cableLight = (x, y, z, t, p) => (p !== 14 ? 1 : run(x, t) * (x > CUT ? 1 - ramp(t, strike, strike + 0.12) : 1));
  const order = [3, 7, 0, 9, 5, 2, 8, 4, 6]; // who goes dark, person 1 keeps the connection
  const tenLight = (x, y, z, t, p) => {
    if (p < 20) return 1;
    const i = order.indexOf(p - 20);
    return i < 0 ? 0.8 + 0.2 * Math.sin(t * 5) : 1 - ramp(t, nine + 0.55 + i * 0.17, nine + 0.62 + i * 0.17);
  };
  const strands = (x, y, z, t, p) => (p === 15 ? 0.3 + 1.0 * Math.max(0, Math.sin(z * 4 - t * 9 + Math.round(x * 2.2) * 1.9 + Math.round(y * 2) * 1.3)) ** 2 : 1);

  const scenes = [
    { name: 'shovel', from: -1, dur: 0.1, ...opening, rot: turn },
    { name: 'dig', from: at(1, 'woman') - 0.45, dur: 0.6, seat: s.dig, at: [0, 0, 0], k: 1.55, rot: (t) => -0.62 + 0.14 * (t - 1.5), order: byY, swirl: 0.25, arc: 0.2, parts: womanDigs },
    {
      name: 'armenia',
      from: at(1, 'whole') - 0.42,
      dur: 0.6,
      seat: s.armenia,
      at: [0, 0.1, 0],
      rot: (t) => -0.3 + 0.2 * (t - 3.8),
      order: byY,
      swirl: 0.3,
      lamp: (x, y, z, t, p) => (p === 31 ? 1 - ramp(t, off + (y / 2.8) * 0.45, off + 0.1 + (y / 2.8) * 0.45) : 1),
    },
    { name: 'year', from: at(2, '2011') - 0.5, dur: 0.56, seat: s.year, at: [0, 1.62, 0], rot: (t) => 0.3 - 0.35 * (t - 6), tilt: -0.14, swirl: 0.3 },
    { name: 'georgia', from: at(2, 'Georgia') - 0.42, dur: 0.6, seat: s.georgia, at: [0, 0.75, 0], rot: (t) => -0.35 + 0.28 * (t - 7), order: byY, swirl: 0.25 },
    { name: 'dig', from: at(2, 'police') - 0.4, dur: 0.6, seat: s.dig, at: [0, 0, 0], k: 1.55, rot: (t) => 0.7 - 0.2 * (t - 9), order: byY, swirl: 0.25, arc: 0.2, parts: womanDigs },
    { name: 'coil', from: at(2, 'copper') - 0.5, dur: 0.58, seat: s.coil, at: [0, 0.35, 0], k: 1.05, rot: (t) => -0.9 + 0.6 * (t - 10), swirl: 0.3 },
    {
      name: 'ground',
      from: at(3, 'cable') - 0.62,
      dur: 0.6,
      seat: s.ground,
      at: [0, 0.1, 0],
      rot: (t) => -0.3 + 0.12 * (t - 12),
      order: byY,
      swirl: 0.25,
      lamp: cableLight,
      parts: (p, t) =>
        p === 8
          ? M4().makeTranslation(CUT, 2.05 - 1.45 * ramp(t, strike - 0.16, strike) + 0.05 * Math.sin((t - strike) * 40) * Math.exp(-Math.max(0, t - strike) * 9) * ramp(t, strike, strike + 0.02), 0.76)
          : null,
    },
    {
      name: 'both',
      from: fed - 0.55,
      dur: 0.6,
      seat: s.both,
      at: [0, 0.1, 0],
      rot: (t) => 0.32 - 0.25 * (t - 14),
      order: byY,
      swirl: 0.3,
      lamp: (x, y, z, t, p) => (p === 31 ? ramp(t, fed + 0.35, fed + 0.6) : p === 14 ? 0.25 + ramp(t, fed - 0.1 + (x + 1.5) * 0.18, fed + 0.05 + (x + 1.5) * 0.18) * (0.5 + 0.5 * Math.sin(x * 6 - y * 6 - t * 10) ** 2) : 1),
    },
    { name: 'ten', from: nine - 0.45, dur: 0.6, seat: s.ten, at: [0, 0.38, 0], k: 0.92, rot: (t) => -0.25 + 0.14 * (t - 17), order: byY, swirl: 0.3, lamp: tenLight },
    { name: 'hours', from: at(4, '12') - 0.55, dur: 0.6, seat: s.hours, at: [0, 1.62, 0], rot: (t) => 0.32 - 0.3 * (t - 19.5), tilt: -0.14, swirl: 0.3 },
    {
      name: 'coil',
      from: copper - 0.7,
      dur: 0.62,
      seat: s.coil,
      at: [0, 0.35, 0],
      k: 1.05,
      rot: (t) => 0.8 - 0.5 * (t - 21.5),
      swirl: 0.3,
      // "barely any": it wears away from the top
      size: (x, y, z, t) => 1 - ramp(t, copper + 0.1 + (2.2 - y) * 0.3, copper + 0.25 + (2.2 - y) * 0.3) * (Math.sin(x * 91 + y * 57 + z * 33) > 0.9 ? 0 : 1),
    },
    { name: 'fibre', from: light - 0.7, dur: 0.66, seat: s.fibre, at: [-0.2, 0.45, 0], k: 0.98, rot: (t) => -0.62 + 0.24 * (t - 23), swirl: 0.3, lamp: strands },
    {
      name: 'wood',
      from: at(6, 'firewood') - 0.62,
      dur: 0.64,
      seat: s.wood,
      at: [0, 0, 0],
      k: 1.22,
      rot: (t) => 0.2 - 0.14 * (t - 26),
      order: byY,
      swirl: 0.25,
      arc: 0.2,
      parts: placed(moves((t) => 0.25 + 0.12 * Math.sin(t * 5), (t) => -0.5 + 0.25 * Math.sin(t * 3)), 0.68, 0.35),
    },
    {
      name: 'beside',
      from: at(6, 'cut') - 0.55,
      dur: 0.62,
      seat: s.beside,
      at: [0.05, 0, 0],
      k: 1.15,
      rot: (t) => -0.3 + 0.12 * (t - 28),
      order: byY,
      swirl: 0.25,
      lamp: strands,
      parts: placed(moves(() => 0.2, (t) => 0.5 * Math.sin(t * 6.5)), 0.85, 0.5, 0.62), // shakes her head
    },
    {
      name: 'puzzled',
      from: at(7, 'idea') - 0.55,
      dur: 0.6,
      seat: s.puzzled,
      at: [0, 0, 0],
      k: 1.2,
      rot: (t) => 0.22 * Math.sin(t * 1.4),
      order: byY,
      swirl: 0.25,
      parts: (p, t) => (p < 7 ? moves((q) => 0.5 + 0.1 * Math.sin(q * 5), (q) => 0.3 * Math.sin(q * 2.6), -0.9)(p, t) : null),
      size: (x, y, z, t, p) => (p > 15 ? ramp(t, net - 0.35 + (p - 16) * 0.14, net - 0.25 + (p - 16) * 0.14) : 1),
    },
    {
      name: 'wifi',
      from: at(8, 'yours') - 0.55,
      dur: 0.58,
      seat: s.wifi,
      at: [0, 0.6, 0],
      rot: (t) => -0.35 + 0.35 * (t - 32),
      swirl: 0.3,
      size: (x, y, z, t, p) => 1 - ramp(t, dies + 0.1 + (19 - p) * 0.17, dies + 0.2 + (19 - p) * 0.17) * (p > 16 ? 0.72 : 0),
    },
    { name: 'man', from: at(8, "somebody's") - 0.5, dur: 0.6, seat: s.man, at: [0, 0, 0], k: 1.42, rot: (t) => 0.6 - 0.2 * (t - 33.5), order: byY, swirl: 0.25, arc: 0.2, parts: manDigs },
    { name: 'shovel', from: duration - 0.78, dur: 0.72, ...opening, rot: again(turn), swirl: 0.3 },
  ];

  const camera = cameraPath(
    stage,
    [
      [0, 0, [0, 2.05, 11.2], [0, 1.66, 0]],
      [at(1, 'woman') + 0.1, 0.6, [0, 1.9, 11.0], [0, 1.6, 0]],
      [at(1, 'country'), 0.6, [0, 1.9, 11.6], [0, 1.8, 0]],
      [at(2, '2011'), 0.6, [0, 1.8, 10.6], [0, 1.5, 0]],
      [at(2, 'police'), 0.6, [0, 1.8, 10.4], [0, 1.35, 0]],
      [at(2, 'copper'), 0.6, [0, 1.9, 10.4], [0, 1.45, 0]],
      [at(3, 'cable'), 0.6, [0, 2.3, 11.2], [0, 1.45, 0]],
      [at(3, 'railway') + 0.2, 0.7, [0.1, 2.0, 9.4], [0.12, 1.25, 0]],
      [fed, 0.6, [0, 1.8, 11.4], [0, 1.5, 0]],
      [nine, 0.6, [0, 1.8, 11.2], [0, 1.55, 0]],
      [at(4, '12'), 0.6, [0, 1.8, 10.4], [0, 1.5, 0]],
      [light, 0.7, [0, 1.9, 10.8], [0, 1.5, 0]],
      [at(6, 'said'), 1.2, [0, 1.8, 9.6], [0, 1.5, 0]],
      [at(6, 'firewood'), 0.6, [0, 1.8, 10.8], [0, 1.3, 0]],
      [at(7, 'idea'), 0.6, [0, 1.8, 11.0], [0, 1.55, 0]],
      [at(8, 'yours'), 0.6, [0, 1.8, 10.8], [0, 1.65, 0]],
      [at(8, "somebody's"), 0.6, [0, 1.8, 10.6], [0, 1.4, 0]],
      [duration - 0.04, 0.72, [0, 2.05, 11.2], [0, 1.66, 0]],
    ],
    duration,
  );

  const text = overlay(W, H, {
    title: { rows: [['A shovel might'], ['have cut off almost'], ['a whole country', 1]], until: at(2) - 0.05, again: duration - 0.4 },
    words: words.slice(1), // the title says the first line
  });
  const labels = [
    ['Georgia', 'between Russia and Turkey', 540, 236, at(2, 'Georgia') + 0.1, at(2, 'police') - 0.3],
    ['What police said', 'she was after scrap copper', 540, 236, at(2, 'police') + 0.1, at(3) + 0.05],
    ['Armenia', 'got most of its internet through Georgia', 540, 236, fed + 0.1, at(4) + 0.1],
    ['About 90% offline', 'figure from the cable’s owner', 540, 236, nine + 0.3, at(4, '12') - 0.4],
    ['Fibre-optic cable', 'glass inside', 540, 236, light, at(6, 'getting') - 0.1],
    ['What she said', '“I did not cut this cable”', 540, 236, at(6, 'firewood'), at(7, 'idea') - 0.45],
  ];

  function frame(t, f, dt) {
    camera(t);
    const here = Math.max(1 - ramp(t, at(1, 'woman') - 0.5, at(1, 'woman')), ramp(t, duration - 0.78, duration - 0.1));
    phone.visible = here > 0.001;
    phone.position.set(-0.72 - 1.9 * (1 - here), 1.12, 0.55);
    phone.rotation.set(-0.12, 0.3 + 0.06 * Math.sin((t > 20 ? t - duration : t) * 1.3), 0.03);
    phone.scale.setScalar(1.02);
    phone.show('offline');
    stage.spill.position.set(-0.5, 1.0, 1.7);
    stage.spill.intensity = here * 1.5;
    stage.place(scenes, t, dt);
    stage.draw(t, f, t / duration, 0);
    return text(t, labels);
  }
  return { frame, sizes, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })), stage };
}
