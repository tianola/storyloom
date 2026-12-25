// "Lava lamps": scenes, camera and captions, all timed on the voice (words.json). Rendered by tools/make_reel.py.
import * as S from '/tools/cubes/shapes.js';
import { Stage, seat, ramp } from '/tools/cubes/engine.js';
import { N, ACCENT, clock, rotAt, fit, byY, sway, walker, cameraPath, overlay } from '/tools/cubes/kit.js';
import { makePhone } from '/tools/cubes/phone.js';

// a web page with the padlock in its address bar
function site(c) {
  c.fillStyle = '#0b0d10';
  c.fillRect(0, 0, 512, 1090);
  c.fillStyle = '#23282d';
  c.beginPath();
  c.roundRect(30, 90, 452, 92, 46);
  c.fill();
  c.fillStyle = ACCENT;
  c.beginPath();
  c.roundRect(62, 128, 34, 28, 6);
  c.fill();
  c.strokeStyle = ACCENT;
  c.lineWidth = 6;
  c.beginPath();
  c.arc(79, 126, 11, Math.PI, 0);
  c.stroke();
  c.fillStyle = '#9aa3aa';
  c.fillRect(120, 129, 250, 14);
  c.fillStyle = '#31475c';
  c.beginPath();
  c.roundRect(30, 220, 452, 260, 24);
  c.fill();
  c.fillStyle = '#56606a';
  for (const [y, w] of [[530, 400], [580, 440], [630, 300], [730, 420], [780, 380], [830, 440], [880, 220]]) c.fillRect(34, y, w, 20);
}

export async function build(canvas, W, H, world, words, duration) {
  const stage = new Stage(canvas, W, H, N),
    phone = makePhone(stage, { site }),
    at = clock(words);

  const man = S.person(0.026);
  const small = (dx, k, room) => S.move(fit((s) => S.lavaLamp(s), room), dx, 0, 0, k);
  const wax = (dx, k) => (x, y, z, t, part) => S.blobs((x - dx) / k, y / k, z / k, t, part);
  const list = {
    lamp: fit((s) => S.lavaLamp(s)),
    wall: fit((s) => S.lampWall(s), N * 0.98),
    hundred: fit((s) => S.slab('100', s, { w: 2.9, h: 2.3, size: 1.05, sub: 'lava lamps' })),
    bridge: fit((s) => S.bridge(s), N * 0.93, 0.022),
    padlock: fit((s) => S.padlock(s)),
    key: fit((s) => S.key(s), N * 0.93, 0.026),
    guess: fit((s) => S.slab('?', s, { w: 2.1, h: 2.5, size: 1.9 })),
    screen: fit((s) => S.monitor('1234', s)),
    filmed: S.join(S.move(fit((s) => S.camera(s), N * 0.4, 0.026), -0.72, 0, 0), small(0.82, 0.8, N * 0.52)),
    waving: S.join(S.move(man, 0.42, 0, 0), small(-0.72, 0.56, N * 0.96 - man.length)),
  };
  list.visit = S.join(
    fit((s) => S.move(S.lampWall(s), 0, 0, -1.1, 0.92), N * 0.98 - man.length),
    man,
  );
  const sizes = Object.fromEntries(Object.entries(list).map(([k, v]) => [k, v.length]));
  const s = Object.fromEntries(Object.entries(list).map(([k, v], i) => [k, seat(v, N, 31 + i)]));

  // walks in from the right, turns round, and at "random" the cubes stop holding still
  const inside = at(6, 'walk'),
    random = at(7, 'random');
  const visitor = walker(
    (t) => [1.9 * (1 - ramp(t, inside - 0.35, inside + 0.75)), 0.35],
    (t) => -1.45 * (1 - ramp(t, inside + 0.6, inside + 0.95)) + 0.2 * Math.sin(t),
    (t) => 1 - ramp(t, inside + 0.5, inside + 0.75),
    () => 0,
  );
  const body = walker(
    () => [0, 0],
    () => -0.25,
    () => 0,
    () => 0,
  );
  const wave = (part, t) => {
    if (part === 4) return body(1, t).multiply(rotAt('z', 2.55 + 0.35 * Math.sin(t * 11), 0.62, 1.27, 0));
    return part > 6 ? null : body(part, t);
  };
  const scatter = (x, y, z, t, part) => {
    if (!part || part > 6) return [0, 0, 0];
    const k = 0.075 * ramp(t, random - 0.1, random + 0.2),
      own = (q) => Math.sin(t * (7 + 3 * Math.sin(x * 91 + q)) + x * 47 + y * 73 + z * 31 + q);
    return [k * own(1), k * own(3), k * own(5)];
  };

  const opening = { seat: s.lamp, at: [0, 0.95, 0], k: 0.68 },
    turn = (t) => 0.25 * Math.sin(t * 0.9),
    again = (f) => (t) => f(t - duration);
  const wall = { seat: s.wall, order: byY, lamp: S.flicker };
  const bad = at(4, 'bad');
  const scenes = [
    { name: 'lamp', from: -1, dur: 0.1, ...opening, rot: turn, lamp: S.blobs },
    { name: 'wall', from: at(1, 'wall') - 0.6, dur: 0.7, ...wall, at: [0, 0, 0], k: 0.74, rot: (t) => -0.35 + 0.16 * (t - 2.8), swirl: 0.3, arc: 0.2 },
    { name: 'hundred', from: at(2, 'hundred') - 0.52, dur: 0.55, seat: s.hundred, at: [0, 1.65, 0], rot: (t) => 0.3 - 0.35 * (t - 5), tilt: -0.14, swirl: 0.3 },
    { name: 'wall', from: at(2, 'lobby') + 0.14, dur: 0.6, ...wall, at: [0, 0, 0], k: 0.87, rot: (t) => 0.3 - 0.18 * (t - 6), swirl: 0.25, arc: 0.2 },
    { name: 'bridge', from: at(2, 'San') - 0.6, dur: 0.66, seat: s.bridge, at: [0, 0, 0], k: 0.9, rot: (t) => -0.55 + 0.2 * (t - 8), order: byY, swirl: 0.3, arc: 0.2 },
    { name: 'padlock', from: at(3, 'padlock') - 0.62, dur: 0.64, seat: s.padlock, at: [0, 0.35, 0], rot: (t) => 0.42 - 0.4 * (t - 9.9), order: byY, swirl: 0.3 },
    { name: 'key', from: at(3, 'key') - 0.55, dur: 0.6, seat: s.key, at: [0, 0.15, 0], rot: (t) => -0.7 + 0.45 * (t - 11.5), order: byY, swirl: 0.3 },
    { name: 'guess', from: at(3, 'impossible') - 0.4, dur: 0.6, seat: s.guess, at: [0, 1.6, 0], rot: sway(0.4, 1.2), tilt: -0.1, swirl: 0.35 },
    {
      name: 'screen',
      from: at(4, 'computers') - 0.5,
      dur: 0.6,
      seat: s.screen,
      at: [0, 0.2, 0],
      rot: (t) => 0.3 - 0.16 * (t - 15.4),
      order: byY,
      swirl: 0.25,
      size: (x, y, z, t, part) => (part === 13 ? ramp(t, bad + 0.16 * (x + 1), bad + 0.05 + 0.16 * (x + 1)) : 1),
    },
    { name: 'filmed', from: at(5, 'camera') - 0.55, dur: 0.62, seat: s.filmed, at: [0, 0, 0], rot: (t) => -0.25 + 0.14 * (t - 18.5), order: byY, swirl: 0.25, lamp: wax(0.82, 0.8) },
    { name: 'lamp', from: at(5, 'blobs') - 0.5, dur: 0.6, seat: s.lamp, at: [0, 0, 0], rot: (t) => 0.3 * (t - 21), swirl: 0.25, lamp: (x, y, z, t, p) => S.blobs(x, y, z, t * 1.8, p) },
    { name: 'key', from: at(5, 'keys') - 0.6, dur: 0.64, seat: s.key, at: [0, 0.15, 0], rot: (t) => 0.75 - 0.5 * (t - 22.4), order: byY, swirl: 0.4 },
    {
      name: 'visit',
      from: inside - 0.55,
      dur: 0.6,
      seat: s.visit,
      at: [0, 0, 0],
      order: byY,
      swirl: 0.2,
      lamp: (x, y, z, t, p) => S.flicker(x / 0.92, y / 0.92, z, t, p),
      parts: (p, t) => (p < 7 ? visitor(p, t) : null),
      wave: scatter,
      rot: (t) => 0.1 * Math.sin(t * 0.9),
    },
    { name: 'padlock', from: at(8, 'website') - 0.6, dur: 0.64, seat: s.padlock, at: [0, 1.15, 0], k: 0.72, rot: (t) => -0.4 + 0.35 * (t - 28.8), swirl: 0.3 },
    {
      name: 'waving',
      from: at(8, 'you') - 0.4,
      dur: 0.6,
      seat: s.waving,
      at: [0, 0, 0],
      k: 1.3,
      order: byY,
      swirl: 0.25,
      parts: (p, t) => (p < 7 ? wave(p, t) : null),
      lamp: wax(-0.72, 0.56),
      rot: (t) => 0.12 * Math.sin(t),
    },
    { name: 'lamp', from: duration - 0.72, dur: 0.68, ...opening, rot: again(turn), lamp: (x, y, z, t, p) => S.blobs(x, y, z, t - duration, p), swirl: 0.3 },
  ];

  const camera = cameraPath(
    stage,
    [
      [0, 0, [0, 2.15, 11.6], [0, 1.62, 0]],
      [at(1, 'wall'), 0.7, [0, 1.9, 11.8], [0, 1.95, 0]],
      [at(2, 'hundred'), 0.6, [0, 1.8, 10.6], [0, 1.5, 0]],
      [at(2, 'company') + 0.2, 0.6, [0.3, 1.5, 12.2], [0, 1.75, 0]],
      [at(2, 'San'), 0.6, [0, 1.2, 11.4], [0, 1.35, 0]],
      [at(3, 'padlock'), 0.6, [0, 1.9, 10.6], [0, 1.45, 0]],
      [at(3, 'impossible'), 0.6, [0, 1.8, 10.4], [0, 1.5, 0]],
      [at(4, 'computers'), 0.6, [0, 1.9, 10.8], [0, 1.3, 0]],
      [at(5, 'camera'), 0.6, [0, 1.9, 11.0], [0, 1.2, 0]],
      [at(5, 'blobs'), 0.6, [0, 1.95, 8.6], [0, 1.6, 0]],
      [at(5, 'keys'), 0.6, [0, 1.8, 10.8], [0, 1.45, 0]],
      [inside, 0.6, [0, 1.6, 9.6], [0, 1.35, 0]],
      [random + 0.2, 0.9, [0, 1.6, 7.4], [0, 1.1, 0]],
      [at(8, 'website'), 0.6, [0, 2.1, 11.2], [0, 1.5, 0]],
      [at(8, 'you') + 0.2, 0.6, [0, 1.9, 9.8], [0, 1.3, 0]],
      [duration - 0.04, 0.68, [0, 2.15, 11.6], [0, 1.62, 0]],
    ],
    duration,
    (t) => 0.07 * ramp(t, 0, 2.2) * (1 - ramp(t, 2.2, 2.8)),
  );

  const text = overlay(W, H, {
    title: { rows: [['Your websites might'], ['be guarded by'], ['lava lamps', 1]], until: at(2) - 0.05, again: duration - 0.4 },
    words: words.slice(1), // the title says the first line
  });
  const labels = [
    ['Cloudflare', 'the wall in its lobby', 540, 236, at(2, 'company') + 0.1, at(2, 'San') - 0.2],
    ['San Francisco', '', 540, 236, at(2, 'San') + 0.1, at(3) + 0.1],
    ['Pick a random number', '', 540, 236, at(4, 'computers') + 0.1, at(5) - 0.05],
    ['Lava lamp camera', 'its pictures go into the keys', 540, 236, at(5, 'camera') + 0.1, at(5, 'blobs') - 0.2],
  ];

  function frame(t, f, dt) {
    camera(t);
    const back = at(8, 'website'),
      here = Math.max(1 - ramp(t, 2.1, 2.7), ramp(t, back - 0.5, back) * (1 - ramp(t, at(8, 'you') - 0.4, at(8, 'you'))), ramp(t, duration - 0.72, duration - 0.06));
    phone.visible = here > 0.001;
    phone.position.set(0, 0.68 - 1.9 * (1 - here), 1.15 + 1.2 * (1 - here));
    phone.rotation.set(-1.02, 0, -0.1 + 0.05 * Math.sin((t > 20 ? t - duration : t) * 0.9));
    phone.scale.setScalar(1.12);
    phone.show('site');
    stage.spill.position.set(0, 1.0, 1.7);
    stage.spill.intensity = here * 3.4;
    stage.place(scenes, t, dt);
    const room = ramp(t, inside - 0.5, inside) * (1 - ramp(t, back - 0.6, back - 0.2));
    stage.draw(t, f, t / duration, room);
    return text(t, labels);
  }
  return { frame, sizes, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })), stage };
}
