// What if you laser the Moon? The What Happens look: plasticine on a table. Times come from words.json.
import * as THREE from 'three';
import { mix, noise, rng, clamp, capsule, smin, ball, box } from '/tools/styles/lib.js';
import { INK, add, bead, beads, clock, film, group, jit, letters, mould, pop, ramp, string } from '/tools/styles/clay/clay.js';
import { TORUS, astronaut, box3, earth, lander, mirrors, moon, moonGround, scientist, telescope } from '/tools/styles/clay/cast.js';

const TAU = Math.PI * 2;
const lerp3 = (a, b, u) => a.map((v, i) => mix(v, b[i], u));
/** A slow push from one view to another. */
const view = (a, b, from, to) => (t) => { const u = ramp(t, from, to); return [lerp3(a[0], b[0], u), lerp3(a[1], b[1], u)]; };
const EYE = [0, 2.85, 17.6], AIM = [0, 2.88, 0];
const near = (dx = 0, dy = 0, dz = -1.2) => [[EYE[0] + dx, EYE[1] + dy, EYE[2] + dz], [AIM[0] + dx * 0.7, AIM[1] + dy * 0.8, 0]];

function stars(g, n = 17, seed = 3, low = 1.9) {
  const r = rng(seed), b = beads(g, n, INK.cream);
  const at = [...Array(n)].map(() => [-2.9 + 5.8 * r(), low + (6.9 - low) * r(), -2.74, 0.05 + 0.07 * r()]);
  const set = (dy = 0) => { at.forEach(([x, y, z, s], i) => b.set(i, x, low + ((((y - low + dy) % 5) + 5) % 5), z, [s, s, s * 0.5])); b.done(); };
  set();
  return set;
}
/** Red and yellow crumbs around a hit. */
function sparks(g, n = 9) {
  const all = [...Array(n)].map((_, i) => string(g, i % 2 ? INK.yellow : INK.red, 0.042));
  return (at, u, t) => all.forEach((s, i) => {
    if (u <= 0) return s.set([[0, -9, 0], [0, -9, 0]]);
    const a = (i / n) * TAU + jit(t, i, 0.3), d = (0.3 + 0.1 * (i % 2) + jit(t, i + 20, 0.1)) * u;
    s.set([[at[0] + 0.5 * d * Math.cos(a), at[1] + 0.5 * d * Math.sin(a), at[2] + 0.05], [at[0] + 1.15 * d * Math.cos(a), at[1] + 1.15 * d * Math.sin(a), at[2] + 0.12]]);
  });
}
/** Puffs that swell, rise and shrink away. list: [x, y, z, start] */
function smoke(g, list, color = '#d8d2cc') {
  const b = beads(g, list.length, color);
  return (t, size = 0.2, rise = 0.9, life = 0.9) => {
    list.forEach(([x, y, z, s], i) => { const u = clamp((t - s) / life), r = t < s ? 0 : size * Math.sin(Math.PI * Math.min(1, u * 0.9 + 0.1)); b.set(i, x + 0.12 * noise(i * 3, u * 3), y + rise * u, z, u >= 1 ? 0 : r); });
    b.done();
  };
}
/** A cartoon hand, palm up at the origin, fingers along +y. `nails` makes a mesh for each finger tip. */
const FINGERS = [[-0.42, 0.62, -0.5, 1.35], [-0.14, 0.72, -0.17, 1.66], [0.14, 0.72, 0.16, 1.62], [0.42, 0.6, 0.48, 1.32]];
const handSolid = () => mould('hand', (x, y, z) => {
  let d = box(x, y, z, 0, 0.3, 0, 0.55, 0.52, 0.2, 0.2);
  for (const [a, b, c, e] of FINGERS) d = smin(d, capsule(x, y, z, [a, b, 0], [c, e, 0], 0.155, 0.135), 0.07);
  d = smin(d, capsule(x, y, z, [-0.45, 0.1, 0.05], [-0.95, 0.62, 0.12], 0.18, 0.145), 0.12);
  return smin(d, capsule(x, y, z, [0, -0.1, 0], [0, -1.5, 0], 0.34, 0.38), 0.15);
}, [-1.3, -1.95, -0.6, 1.0, 1.95, 0.6], 0.034);

export function build(W, H, words, duration) {
  const at = clock(words);

  // ---- 1 and 16: the shot. t0 = the second its first frame stands for
  const shot = (t0, live) => (g) => {
    stars(g);
    const M = moon(g, [0.82, 3.7, -0.5]), scope = telescope(g, [-1.46, 0, 0.28]), man = scientist(g, [0.98, 0, 1.0]);
    M.g.rotation.z = -0.1;
    const title = [letters(g, 'What if you', 0.42, [0, 6.02, 0.2], INK.cream), letters(g, 'laser the Moon?', 0.37, [0.02, 5.42, 0.3], '#ffe873')];
    const lens = [-1.0, 1.72, 0.45], hit = [-0.08, 3.05, 0.42], beam = string(g, INK.red, 0.08), back = string(g, INK.yellow, 0.1), spark = sparks(g), boom = sparks(g, 11);
    const puff = smoke(g, [0, 1, 2, 3, 4, 5].map((i) => [0.7 + 0.12 * i, 2.4, 1.3, at(1, 'back') + 0.12 + 0.13 * i]), '#4a4048');
    const wake = at(1, 'laser') - 0.1, fire = at(1, 'shoot') + 0.05, target = [0.95, 2.62, 1.0];
    return (time) => {
      const t = live ? time : Math.min(0, time - duration), p = Math.floor(t * 12);
      const awake = ramp(t, wake, wake + 0.12), mad = ramp(t, at(1, 'would') - 0.1, at(1, 'would') + 0.1), shotBack = ramp(t, fire, fire + 0.22), burnt = t > fire + 0.2;
      const lit = t < wake + 0.75;
      beam.set(lit ? [lens, lerp3(lens, hit, 0.5).map((v, i) => v + jit(t, i, 0.03)), hit] : [[0, -9, 0], [0, -9, 0]], 0.014, p);
      spark(hit, lit ? 1 : 0, t);
      M.set({ open: awake ? mix(1, 0.62, mad) : 0, look: awake ? [mix(-0.9, 0.15, mad), -0.9] : [0, 0], angry: mix(awake * -0.6, 1, mad), gape: Math.max(0.35 * awake * (1 - mad), shotBack * (t < fire + 0.6 ? 0.8 : 0.1)), smile: awake ? -0.6 : 0.5 });
      M.g.rotation.z = -0.1 + 0.02 * noise(p, 3) + 0.09 * awake * (1 - mad) * noise(p * 2.3, 1);
      const mouth = [0.8, 3.15, 0.75], on = t > fire && t < fire + 0.6;
      back.set(on ? [mouth, lerp3(mouth, target, 0.9 * shotBack), lerp3(mouth, target, shotBack)] : [[0, -9, 0], [0, -9, 0]], 0.02, p);
      boom([target[0], target[1] - 0.05, 1.5], on && shotBack > 0.9 ? 1.6 : 0, t);
      scope.g.position.x = -1.46 - (lit ? 0.03 * (p % 2) : 0);
      const duck = ramp(t, fire + 0.1, fire + 0.25);
      man.set({
        left: [[-0.62, mix(0.86, 1.05, duck), 0.22], [-0.76, mix(1.12, 1.6, duck) + jit(t, 1, 0.06), 0.3]], right: [[0.62, 1.12, 0.06], [0.7, 1.5 + jit(t, 2, 0.06), 0.12]],
        lean: jit(t, 4, 0.03), tilt: jit(t, 5, 0.04), burnt, look: [-0.5, burnt ? 0.2 : 0.75], gape: burnt ? 0.25 : 0.45, lift: burnt ? 0.5 : 0.15, angry: -0.7,
      });
      man.g.scale.y = 1.1 * (1 - 0.13 * duck * (1 - ramp(t, fire + 0.4, fire + 0.55)));
      if (live) puff(t);
      for (const [r, l] of title.entries()) l.all.forEach((m, i) => (m.rotation.z = jit(t / 3, i + r * 20, 0.05)));
    };
  };

  // ---- 2: the cheap pointer
  const pointer = (g) => {
    stars(g, 14, 8);
    const M = moon(g, [1.0, 5.0, -0.9], 0.95), hand = group(g, [0.35, 1.85, 1.0], 1.25, [0, 0, 0.5]), pen = group(hand, [0, 0.25, 0.3]);
    // a fist around the pen: palm behind it, four fingers across it, the thumb on the button
    add(hand, mould('fist', (x, y, z) => smin(box(x, y, z, 0.12, 0, -0.05, 0.5, 0.52, 0.24, 0.2), capsule(x, y, z, [0.2, -0.3, -0.05], [0.75, -1.5, -0.1], 0.32, 0.36), 0.2), [-0.7, -2, -0.6, 1.3, 0.8, 0.5], 0.034), INK.skin, { size: 0.8 });
    add(hand, new THREE.CylinderGeometry(0.5, 0.56, 0.9, 30), INK.white, { size: 0.7, at: [0.82, -1.62, -0.1], turn: [0, 0, 0.43] });
    for (let i = 0; i < 4; i++) string(hand, INK.skin, 0.145).set([[0.52, 0.36 - 0.25 * i, 0.05], [0.3, 0.37 - 0.25 * i, 0.42], [-0.05, 0.38 - 0.25 * i, 0.55], [-0.3, 0.36 - 0.25 * i, 0.34]]);
    add(pen, new THREE.CapsuleGeometry(0.17, 1.6, 8, 24), INK.blue, { size: 0.6 });
    add(pen, TORUS(0.17, 0.05), INK.yellow, { size: 0.3, at: [0, 0.8, 0], turn: [Math.PI / 2, 0, 0] });
    const button = bead(pen, 0.1, INK.red, [0, 0.5, 0.17]);
    string(hand, INK.skin, 0.15).set([[-0.35, 0.1, 0.0], [-0.42, 0.5, 0.25], [-0.12, 0.78, 0.55]]);
    const ray = string(g, INK.red, 0.055), flop = at(2, 'pointer');
    return (t) => {
      hand.rotation.z = 0.5 + jit(t, 3, 0.03);
      button.position.z = 0.17 - 0.05 * ramp(t, flop - 0.3, flop - 0.15);
      pen.updateWorldMatrix(true, false);
      const tip = new THREE.Vector3(0, 1.0, 0).applyMatrix4(pen.matrixWorld).toArray(), u = ramp(t, flop - 0.35, flop), d = ramp(t, flop, flop + 0.35);
      const end = lerp3([tip[0] - 0.75 * u, tip[1] + 1.15 * u, 0.9], [-1.85, 0.5, 1.2], d), midp = lerp3(lerp3(tip, end, 0.5), [tip[0] - 0.55, tip[1] + 0.55, 1.05], d);
      ray.set([tip, midp, lerp3(midp, end, 0.55).map((v, i) => v + (i === 0 ? -0.18 * d : jit(t, i, 0.05))), end], 0.012, Math.floor(t * 12));
      M.set({ open: 0.55, look: [-0.7, -0.8], angry: 0.1, smile: ramp(t, flop + 0.1, flop + 0.3) * 0.9 });
      M.g.rotation.z = 0.05 * Math.sin(t * 9) * ramp(t, flop + 0.1, flop + 0.3);
    };
  };

  // ---- 3: eight miles wide, and nobody sees it
  const dot = (g) => {
    stars(g, 24, 5, 3);
    moonGround(g);
    const spot = add(g, mould('spot', (x, y, z) => Math.max(Math.hypot(x / 2.25, z / 1.75) - 1, Math.abs(y) - 0.05) * 0.8 + 0.03 * noise(x * 2, z * 2), [-2.6, -0.2, -2.1, 2.6, 0.2, 2.1], 0.05), INK.red, { size: 1, at: [0, 0.3, 1.1] });
    const A = astronaut(g, [0, 0.33, 0.9], 1.25), E = earth(g, [-1.2, 5.5, -1.4], 0.5, 1.2, false);
    const miles = letters(g, '8 MILES', 0.62, [0, 3.95, 0.2], INK.yellow), line = string(g, INK.cream, 0.07), tips = [-1, 1].map((s) => [string(g, INK.cream, 0.07), string(g, INK.cream, 0.07), s]);
    const a = at(2, 'eight') - 0.05, dim = at(2, 'dim') - 0.25;
    const c0 = new THREE.Color(INK.red), c1 = new THREE.Color('#b59a9b'), glass = group(g, [0, 0, 0]);
    add(glass, TORUS(0.3, 0.06), INK.dark, { size: 0.3 }), string(glass, INK.dark, 0.06).set([[0, -0.34, 0], [0, -0.75, 0]]), add(glass, new THREE.CylinderGeometry(0.28, 0.28, 0.04, 30), '#cfeff5', { size: 0.4, turn: [Math.PI / 2, 0, 0], gloss: 1 });
    return (t) => {
      const u = ramp(t, a, a + 0.5), w = 1.95 * u;
      line.set([[-w, 3.55, 0.3], [0, 3.55 + 0.03, 0.3], [w, 3.55, 0.3]], 0.01, 3);
      for (const [p, q, s] of tips) p.set([[s * w, 3.55, 0.3], [s * (w - 0.25), 3.75, 0.3]]), q.set([[s * w, 3.55, 0.3], [s * (w - 0.25), 3.35, 0.3]]);
      miles.all.forEach((m, i) => { m.scale.setScalar(Math.max(0.001, pop(t, a + 0.05 + 0.05 * i))); m.rotation.z = jit(t / 2, i, 0.06); });
      const f = ramp(t, dim, dim + 0.35);
      spot.material.color.copy(c0).lerp(c1, 0.25 + 0.7 * f);
      const s = Math.sin(t * 5) * 0.35;
      A.g.rotation.y = s;
      A.set({ left: [[-0.6, 0.85, 0.2], [-0.62, mix(0.5, 0.75, f), 0.35]], right: [[0.6, 0.9, 0.3], [0.45, mix(0.6, 1.25, f), 0.62]], lean: 0.05 * Math.sin(t * 6) });
      glass.visible = f > 0;
      glass.position.set(0.32 + s * 0.5, 2.15, 1.95), glass.scale.setScalar(1.15 * Math.max(0.001, pop(t, dim)));
      E.globe.rotation.y = 1.2 + t * 0.15;
    };
  };

  // ---- 4: the giant telescope
  const dome = (g) => {
    stars(g, 20, 12, 3.6);
    const B = group(g, [-0.45, 0, -0.3], 1.22);
    add(B, new THREE.CylinderGeometry(1.42, 1.5, 1.25, 44), INK.cream, { size: 1, at: [0, 0.62, 0] });
    add(B, TORUS(1.44, 0.1), INK.red, { size: 0.6, at: [0, 1.25, 0], turn: [Math.PI / 2, 0, 0] });
    add(B, box3(0.5, 0.8, 0.12), INK.blue, { size: 0.5, at: [-0.2, 0.45, 1.47] }), bead(B, 0.04, INK.yellow, [-0.04, 0.45, 1.55]);
    for (const x of [-0.85, 0.5]) add(B, box3(0.32, 0.32, 0.1), INK.dark, { size: 0.4, at: [x, 0.72, Math.sqrt(1.47 ** 2 - x * x) - 0.02], turn: [0, Math.asin(x / 1.47), 0] });
    const top = group(B, [0, 1.3, 0]);
    add(top, mould('dome', (x, y, z) => Math.max(Math.abs(Math.hypot(x, y, z) - 1.36) - 0.07, -y, -Math.max(Math.abs(x) - 0.36, -z + -0.1, 0.2 - y)), [-1.6, -0.1, -1.6, 1.6, 1.6, 1.6], 0.04), INK.white, { size: 1 });
    const S = telescope(top, [0, 0, 0], 1.05, 0, false), man = scientist(g, [1.45, 0, 1.75], 0.92, -0.45);
    const big = at(3, 'telescope');
    return (t) => {
      const u = pop(t, big - 0.1, 0.5);
      top.rotation.y = mix(-1.3, 0.42, ramp(t, big - 0.75, big + 0.1)) + jit(t, 1, 0.01);
      S.g.position.set(0, mix(-0.5, 0.05, u), mix(-0.4, 0.55, u)), S.g.rotation.x = 0.72, S.g.scale.setScalar(1.25);
      const wave = Math.sin(t * 13);
      man.set({ left: [[-0.62, 1.05, 0.1], [-0.82, 1.5 + 0.12 * wave, 0.15]], right: [[0.62, 1.05, 0.1], [0.78, 1.5 - 0.12 * wave, 0.15]], look: [-0.7, 0.8], gape: 0.5, lift: 0.3, lean: 0.05 * wave });
      man.g.position.y = 0.12 * Math.abs(Math.sin(t * 9)) * u;
    };
  };

  // ---- 5: two and a half seconds, there and back
  const trip = (g) => {
    stars(g, 26, 21, 1.6);
    const E = earth(g, [-1.05, 1.75, 0.2], 0.98, 1.75), M = moon(g, [1.25, 4.55, -0.2], 0.72), num = letters(g, '2.5', 0.95, [-1.0, 4.7, 0.2], INK.yellow), sec = letters(g, 'seconds', 0.36, [-1.0, 4.15, 0.25], INK.cream);
    const worm = string(g, INK.red, 0.085), spark = sparks(g), q = letters(g, '?', 1.5, [-0.95, 4.1, 0.4], INK.red);
    const a = [-0.35, 2.75, 0.75], b = [0.72, 3.9, 0.5], go = at(3, 'two') + 0.1, home = at(3, 'comes') + 0.25, turn = (go + home) / 2, ask = at(4, 'bouncing');
    const along = (u) => { const p = lerp3(a, b, clamp(u)); p[0] += 0.22 * Math.sin(u * Math.PI); return p; };
    return (t) => {
      const loop = t > ask - 0.1 ? go + (((t - ask + 0.1) * 2.4) % (home - go)) : t, up = clamp((loop - go) / (turn - go)), down = clamp((loop - turn) / (home - turn)), head = loop < turn ? up : 1 - down, tail = loop < turn ? Math.max(0, up - 0.45) : Math.min(1, 1 - down + 0.45);
      worm.set(loop > go && loop < home + 0.02 ? [along(tail), along((head + tail) / 2).map((v, i) => v + jit(t, i, 0.05)), along(head)] : [[0, -9, 0], [0, -9, 0]], 0.012, Math.floor(t * 12));
      spark([b[0] + 0.05, b[1] + 0.05, b[2] + 0.1], loop > turn - 0.12 && loop < turn + 0.15 ? 1 : 0, t);
      const off = 1 - ramp(t, ask - 0.3, ask - 0.08);
      num.all.forEach((m, i) => m.scale.setScalar(Math.max(0.001, off * pop(t, at(3, 'two') + 0.16 * i - 0.05)))), sec.all.forEach((m, i) => m.scale.setScalar(Math.max(0.001, off * pop(t, at(3, 'seconds') - 0.1 + 0.03 * i))));
      const got = ramp(t, home - 0.05, home + 0.1), huh = ramp(t, ask - 0.15, ask);
      E.set({ look: [mix(0.6, 0.7, head), 0.7], smile: got * 0.9, gape: huh * 0.4, lift: 0.1 + 0.25 * huh, angry: -0.4 * huh });
      E.g.rotation.z = 0.05 * Math.sin(t * 4), E.globe.rotation.y = 1.75;
      const bump = loop > turn && loop < turn + 0.25 ? 1 : 0;
      M.set({ open: 1 - 0.8 * bump, look: [-0.7, -0.6], angry: bump * 0.6 - huh * 0.5, gape: 0.4 * bump, smile: -0.3 });
      M.g.position.x = 1.25 + 0.08 * bump, M.g.rotation.z = -0.06 * bump;
      q.g.scale.setScalar(Math.max(0.001, pop(t, ask - 0.05))), q.g.rotation.z = 0.14 * Math.sin(t * 8);
    };
  };

  // ---- 6: the mirrors Apollo 11 left
  const panel = (g) => {
    stars(g, 26, 31, 2.6);
    moonGround(g);
    lander(g, [1.25, 0.05, -1.3], 1.25);
    const P = mirrors(g, [-0.55, 0.15, 1.35], 1.2), A = astronaut(g, [1.35, 0.15, 1.5], 1.12, -0.5), E = earth(g, [-1.55, 5.6, -1.5], 0.42, 1.2, false);
    const pole = string(g, INK.white, 0.045), flag = add(g, mould('flag', (x, y, z) => box(x, y, z + 0.05 * Math.sin(x * 6), 0, 0, 0, 0.45, 0.28, 0.035, 0.02), [-0.6, -0.4, -0.2, 0.6, 0.4, 0.2], 0.03), INK.cream, { size: 0.5, at: [-1.62, 3.0, -0.6] });
    pole.set([[-2.1, 0.1, -0.6], [-2.1, 3.35, -0.6]]);
    for (let i = 0; i < 3; i++) string(flag, INK.red, 0.045).set([[-0.4, 0.18 - 0.18 * i, 0.06], [0, 0.18 - 0.18 * i, 0.09], [0.4, 0.18 - 0.18 * i, 0.06]]);
    add(flag, box3(0.36, 0.26, 0.08), INK.blue, { size: 0.3, at: [-0.25, 0.13, 0.05] });
    const beam = string(g, INK.red, 0.075), bounce = string(g, INK.yellow, 0.075), spark = sparks(g), year = letters(g, '1969', 0.95, [0.1, 4.75, 0.1], INK.yellow);
    const hit = at(4, 'mirrors') + 0.25, y = at(4, '1969'), spot = [-0.55, 1.35, 1.55];
    return (t) => {
      const u = ramp(t, hit - 0.2, hit), v = ramp(t, hit + 0.02, hit + 0.25), on = t > hit - 0.2 && t < y - 0.05, from = [-2.6, 6.6, 2.2], to = [-1.5, 7.2, 2.6];
      beam.set(on ? [from, lerp3(from, spot, 0.6 * u), lerp3(from, spot, u)] : [[0, -9, 0], [0, -9, 0]], 0.012, Math.floor(t * 12));
      bounce.set(on && v > 0 ? [spot, lerp3(spot, to, 0.5 * v), lerp3(spot, to, v)] : [[0, -9, 0], [0, -9, 0]], 0.012, Math.floor(t * 12) + 9);
      spark(spot, on && v > 0 ? 1 : 0, t);
      P.g.rotation.y = 0.12 + 0.05 * Math.sin(t * 2);
      year.all.forEach((m, i) => { const k = clamp((t - y - 0.13 * i) / 0.22); m.visible = k > 0; m.position.y = 2.6 * (1 - k) ** 2; m.scale.y = k >= 1 && t < y + 0.13 * i + 0.34 ? 0.8 : 1; m.rotation.z = jit(t / 2, i, 0.05); });
      const wave = ramp(t, y - 0.2, y) * Math.sin(t * 12);
      A.set({ left: [[-0.55, 0.95, 0.3], [-0.85, 0.95, 0.35]], right: [[0.6, 1.1, 0.1], [0.72 + 0.15 * wave, 1.6, 0.15]], lean: 0.05 * Math.sin(t * 5) });
      A.g.position.y = 0.15 + 0.14 * Math.abs(Math.sin(t * 4.5)) * ramp(t, y - 0.2, y);
      E.globe.rotation.y = 1.2 + t * 0.15;
    };
  };

  // ---- 7: 300 quadrillion bits of light
  const N = 700, r7 = rng(77), bits = [...Array(N)].map(() => [r7(), r7(), r7(), r7()]);
  const burst = (g) => {
    stars(g, 16, 41, 2.4);
    const M = moon(g, [1.15, 3.75, -1.2], 0.72), S = telescope(g, [-1.25, 0, 0.6], 1.25, -0.5), man = scientist(g, [1.0, 0, 1.3], 1.0, -0.35), a = beads(g, N, INK.red), b = beads(g, N, INK.yellow);
    const big = letters(g, '300', 0.82, [0, 5.4, 1.4], INK.yellow), word = letters(g, 'quadrillion', 0.43, [0, 4.84, 1.4], INK.cream);
    const fire = at(5, 'fire'), lens = [-0.72, 1.95, 0.75];
    return (t) => {
      bits.forEach(([u, v, w, s], i) => {
        const life = 0.75 + 0.5 * v, k = (t - fire - s * 0.35) / life, q = k < 0 ? -1 : k % 1, B = i % 3 ? a : b, sp = 0.15 + 1.3 * Math.max(0, q);
        if (q < 0) return B.set(i, 0, -9, 0, 0);
        const ang = u * TAU, d = Math.sqrt(w) * sp;
        B.set(i, lens[0] + 1.9 * q + d * Math.cos(ang) * 0.9, lens[1] + 2.6 * q + d * Math.sin(ang) * 0.5, lens[2] + 0.4 * Math.sin(ang) * d, (0.045 + 0.05 * v) * Math.min(1, q * 9));
      });
      a.done(), b.done();
      big.all.forEach((m, i) => { m.scale.setScalar(Math.max(0.001, pop(t, at(5, '300') + 0.1 * i))); m.rotation.z = jit(t, i, 0.05); });
      word.all.forEach((m, i) => { m.scale.setScalar(Math.max(0.001, pop(t, at(5, 'quadrillion') + 0.035 * i))); m.rotation.z = jit(t, i + 7, 0.06); });
      const on = ramp(t, fire, fire + 0.1), kick = on * (Math.floor(t * 12) % 2);
      S.g.position.set(-1.25 - 0.05 * kick, -0.03 * kick, 0.6);
      M.set({ open: 1 - 0.7 * on, look: [-0.6, -0.8], angry: -0.7 * on, gape: 0.5 * on });
      man.set({ left: [[-0.62, 0.9, 0.25], [-0.72, 1.15 + 0.35 * on, 0.35]], right: [[0.6, 0.95, 0.25], [0.55, 1.35 + 0.1 * on, 0.35]], lean: jit(t, 3, 0.05) * on, look: [-0.4, 0.8], gape: 0.2 + 0.5 * on, lift: 0.3 * on });
    };
  };

  // ---- 8: lucky to catch one
  const net = (g) => {
    stars(g, 5, 51, 2.8);
    const man = scientist(g, [0.35, 0, 0.9], 1.45, -0.12), n = 60, rain = beads(g, n, INK.red), one = bead(g, 0.15, INK.yellow, [0, 0, 0], { gloss: 0.8 }), pole = string(g, '#a8683a', 0.06), hoop = group(g);
    add(hoop, TORUS(0.62, 0.06), INK.blue, { size: 0.4, turn: [Math.PI / 2, 0, 0] });
    const mesh = [...Array(9)].map((_, i) => [string(hoop, INK.cream, 0.022), (i / 9) * TAU]), rings = [0.35, 0.7].map((y) => add(hoop, TORUS(0.62 * Math.cos(y * 1.25), 0.02), INK.cream, { size: 0.3, at: [0, -y, 0], turn: [Math.PI / 2, 0, 0] }));
    mesh.forEach(([s, a]) => s.set([0, 0.35, 0.7, 1.0].map((y) => [0.62 * Math.cos(y * 1.25) * Math.cos(a), -y, 0.62 * Math.cos(y * 1.25) * Math.sin(a)])));
    const r = rng(5), fall = [...Array(n)].map(() => [-2.7 + 5.4 * r(), r(), -1.8 + 3 * r(), 0.7 + 0.5 * r()]), caught = at(5, 'one') + 0.08, shrug = at(6, 'why');
    return (t) => {
      fall.forEach(([x, u, z, s], i) => { const y = 7.2 - (((t * 0.75 * s + u) % 1) * 7.6), gap = Math.hypot(x + 1.05, (z - 0.8) * 0.5) < 0.95 || Math.hypot(x - 0.35, z - 0.9) < 1.1; rain.set(i, x, y, z, gap ? 0 : 0.1); });
      rain.done();
      const chase = t < caught ? Math.sin(t * 9) * 0.35 : 0, hx = -1.05 + chase, hy = 3.75 + (t < caught ? jit(t, 2, 0.12) : -0.12 * Math.exp(-(t - caught) * 5) * Math.cos((t - caught) * 20)), s = ramp(t, shrug - 0.1, shrug + 0.15);
      hoop.position.set(hx, hy, 0.9), hoop.rotation.z = 0.12 + chase * 0.3;
      const u = clamp((t - caught + 0.45) / 0.45);
      one.visible = u > 0, one.position.set(hx, mix(7.3, hy - 0.72, u * u), 0.95);
      const hand = [0.35 + 1.45 * -0.72, 1.45 * 1.25, 1.35];
      pole.set([[hand[0] + 0.15, hand[1] - 0.6, 1.4], hand, [hx + 0.45, hy - 0.02, 1.1]]);
      man.set({ left: [[-0.58, 0.95, 0.3], [-0.68, 1.2, 0.35]], right: [[0.62, mix(1.0, 0.8, s), 0.2], [mix(0.75, 0.95, s), mix(1.45, 1.05, s), 0.3]], look: [mix(-0.7, 0.1, s), mix(0.9, 0.1, s)], gape: t < caught ? 0.5 : 0, smile: t < caught ? 0 : mix(1, -0.7, s), tilt: mix(0.05, 0.16, s), angry: -0.6 * s, lift: 0.3, lean: chase * -0.1 });
    };
  };

  // ---- 9: the Moon sneaks away
  const sneak = (g) => {
    stars(g, 22, 61, 2.2);
    const E = earth(g, [-1.35, 1.9, -0.2], 0.95, 1.75), M = moon(g, [0.9, 2.6, 0.5], 0.82), legs = [0, 1].map(() => [string(g, INK.moon, 0.1), bead(g, 1, INK.red, [0, 0, 0], { scale: [0.24, 0.13, 0.3] })]), arms = [0, 1].map(() => [string(g, INK.moon, 0.085), bead(g, 0.13, INK.white, [0, 0, 0])]), tape = string(g, INK.red, 0.06);
    const s0 = at(6, "moon's") - 0.3, z = [0, 1, 2].map((i) => letters(g, 'z', 0.4 + 0.13 * i, [-1.35 + 0.35 * i, 3.6 + 0.55 * i, 0.4], INK.cream)), away = at(6, 'away');
    return (t) => {
      const st = Math.floor((t - s0) * 3.4), f = ((t - s0) * 3.4) % 1, x = 0.4 + 0.13 * (st + ramp(f, 0.35, 0.95)), hop = 0.16 * Math.sin(Math.PI * ramp(f, 0.3, 1));
      M.g.position.set(x, 2.75 + hop, 0.5), M.g.rotation.z = -0.1 + 0.08 * Math.sin(st * Math.PI + f * Math.PI);
      M.set({ look: [-1, 0.05], open: 0.8, angry: -0.3, smile: 0.7, lift: 0.1 });
      legs.forEach(([l, foot], i) => { const up = (st + i) % 2 ? hop * 2.2 : 0, fx = x + (i ? 0.3 : -0.3) + (up ? 0.12 : 0); foot.position.set(fx + 0.08, 0.14 + up, 0.75); l.set([[x + (i ? 0.3 : -0.3), 1.9 + hop, 0.55], [fx + 0.16, 1.05 + hop + up * 0.6, 0.85], [fx, 0.22 + up, 0.7]]); });
      arms.forEach(([l, h], i) => { const e = i ? [x + 1.2, 2.55 + hop, 0.9] : [x - 1.15, 2.45 + hop, 0.95], w = i ? [x + 1.15, 2.95 + hop + jit(t, 1, 0.05), 1.15] : [x - 0.95, 2.9 + hop, 1.25]; l.set([[x + (i ? 0.95 : -0.95), 2.45 + hop, 0.6], e, w]); h.position.set(...w); });
      tape.set([[-0.45, 2.75, 0.7], [mix(-0.45, x - 0.8, 0.5), 3.15 - 0.1 * (x - 0.5), 0.75], [x - 0.75, 3.2 + hop, 0.75]], 0.01, 2);
      const wake = ramp(t, away + 0.1, away + 0.25);
      E.set({ open: wake * 0.7, look: [1, 0.3], smile: -0.2, angry: -0.3 * wake, gape: 0.3 * wake });
      E.g.rotation.z = 0.12 * (1 - wake) + 0.02 * Math.sin(t * 5);
      z.forEach((l, i) => { l.g.visible = !wake; l.g.rotation.z = 0.2 * Math.sin(t * 6 + i); l.g.scale.setScalar(0.85 + 0.2 * Math.sin(t * 6 + i * 1.5)); });
    };
  };

  // ---- 10: as fast as fingernails
  const nails = (g) => {
    stars(g, 12, 71, 3);
    const h = group(g, [0.25, 1.55, 0.6], 1.55, [0, 0, 0.05]);
    add(h, handSolid(), INK.skin, { size: 0.9 });
    add(h, box3(1.0, 0.5, 0.6, 0.16), INK.blue, { size: 0.7, at: [0, -1.0, 0] });
    const tips = [...FINGERS.map(([a, b, c, e]) => [c, e, Math.atan2(a - c, e - b), 0.125, 0]), [-0.95, 0.62, 0.77, 0.13, 0.12]].map(([x, y, turn, w, z]) => {
      const n = group(h, [x, y - 0.03, z + 0.12], 1, [0, 0, turn]);
      return [add(n, mould('nail', (a, b, c) => Math.max(box(a, b, c, 0, 0.5, 0, 0.75, 0.5, 0.3, 0.28)), [-0.9, -0.1, -0.4, 0.9, 1.1, 0.4], 0.06), INK.pink, { size: 1 }), w];
    });
    const grow = at(6, 'grow'), start = at(6, 'fingernails') - 0.1, ruler = group(g, [1.72, 3.2, 0.9], 1, [0, 0, -0.04]);
    add(ruler, box3(0.55, 3.6, 0.12), INK.yellow, { size: 0.6 });
    for (let i = 0; i < 13; i++) add(ruler, box3(i % 4 ? 0.17 : 0.3, 0.045, 0.06, 0.02), INK.dark, { size: 0.3, at: [i % 4 ? -0.17 : -0.1, -1.62 + 0.27 * i, 0.08] });
    const cm = letters(g, '1.5 inches', 0.44, [-0.45, 5.95, 0.7], INK.yellow), yr = letters(g, 'a year', 0.4, [-0.45, 5.42, 0.7], INK.cream);
    return (t) => {
      const u = 0.25 + 0.75 * ramp(t, start, grow + 0.35);
      tips.forEach(([n, w], i) => n.scale.set(w, 0.16 + 0.5 * u + 0.04 * jit(t, i), 0.12));
      h.rotation.z = 0.05 + 0.03 * Math.sin(t * 5);
      [cm, yr].forEach((l, k) => l.all.forEach((m, i) => { m.scale.setScalar(Math.max(0.001, pop(t, start + 0.1 + 0.25 * k + 0.03 * i))); m.rotation.z = jit(t / 2, i, 0.05); }));
    };
  };

  // ---- 11: a bigger laser
  const cannon = (g) => {
    stars(g, 18, 81, 3.4);
    const M = moon(g, [1.25, 5.35, -0.6], 0.72), S = telescope(g, [-0.75, 0.2, -0.3], 2.45, -0.5), man = scientist(g, [1.55, 0, 1.7], 0.72, -0.4), spots = beads(g, 12, INK.yellow), sweat = beads(g, 5, '#8fdcf2'), glow = bead(S.tube, 0.27, INK.red, [0, 0.72, 0], { gloss: 0.6 }), lever = string(g, INK.dark, 0.06), knob = bead(g, 0.14, INK.red, [0, 0, 0]);
    const on = at(7, 'push'), yeah = at(7, 'yeah');
    return (t) => {
      const c = ramp(t, on - 0.2, yeah), p = Math.floor(t * 12);
      glow.scale.set(0.27, 0.05 + 0.17 * c + 0.04 * (p % 2) * c, 0.27);
      S.g.rotation.z = jit(t, 1, 0.025) * c, S.g.scale.setScalar(2.45 * (1 + 0.012 * (p % 2) * c));
      for (let i = 0; i < 12; i++) { const k = (t * 1.4 + i / 12) % 1, a = i * 2.4, R = 1.7 * (1 - k); spots.set(i, 0.35 + R * Math.cos(a), 3.95 + R * Math.sin(a) * 0.8, 0.9, 0.09 * c * Math.sin(k * Math.PI)); }
      spots.done();
      M.set({ look: [-0.8, -0.8], angry: -1, gape: 0.35 + 0.2 * c, lift: 0.25, open: 1 }), M.g.rotation.z = jit(t, 6, 0.09) * (0.3 + c);
      for (let i = 0; i < 5; i++) { const k = (t * 1.6 + i / 5) % 1; sweat.set(i, 1.25 + (i % 2 ? 0.95 : -0.95) + 0.1 * i * (i % 2 ? 1 : -1), 6.0 - 1.1 * k, 0.4, [0.06 * c, 0.1 * c, 0.06 * c]); }
      sweat.done();
      const d = ramp(t, on - 0.1, on + 0.15), k = [mix(0.85, 0.6, d), mix(1.35, 0.95, d), 2.0];
      lever.set([[0.8, 0.05, 1.9], k]), knob.position.set(...k);
      man.set({ left: [[-0.62, 0.85, 0.4], [-0.95, mix(1.5, 1.05, d), 0.45]], right: [[0.6, 1.1, 0.1], [0.72, 1.55 + jit(t, 2, 0.08), 0.15]], look: [-0.4, 0.8], smile: 1, lean: 0.12 * d, angry: 0.5, nod: t > yeah ? 0.15 * Math.sin((t - yeah) * 16) : 0 });
    };
  };

  // ---- 12: five billion people, one each
  const crowd = (g) => {
    stars(g, 20, 91, 3.6);
    const E = earth(g, [0, -1.75, -0.2], 2.75, 1.4, false), M = moon(g, [0, 4.55, -0.6], 0.72), r = rng(9), folk = [];
    for (let i = 0; folk.length < 150 && i < 4000; i++) { const a = -1.15 + 2.3 * r(), b = 0.12 + 1.15 * r(); const d = [Math.sin(a) * Math.cos(b * 0.75), Math.cos(a) * Math.cos(b * 0.75) , Math.sin(b * 0.75) * 0.95]; if (folk.every((f) => Math.hypot(f[0] - d[0], f[1] - d[1], f[2] - d[2]) > 0.1)) folk.push([...d, r(), r()]); }
    const COL = [INK.red, INK.yellow, INK.pink, INK.orange, INK.white], bodies = COL.map((c) => beads(g, 40, c, {}, new THREE.CapsuleGeometry(1, 1.4, 5, 12))), heads = beads(g, 160, INK.skin), eyes = beads(g, 320, INK.dark), rays = folk.map((_, i) => (i % 3 ? null : string(g, i % 2 ? INK.red : '#ff6a4d', 0.028)));
    const num = letters(g, '5 billion', 0.68, [0, 5.62, 0.6], INK.yellow), go = at(7, 'strongest'), R = 2.75 * 1.29;
    return (t) => {
      folk.forEach(([x, y, z, s, q], i) => {
        const k = pop(t, at(7, 'five') - 0.35 + 0.55 * s, 0.3), hop = 0.07 * Math.abs(Math.sin(t * 9 + q * 9)), b = [x * (R + hop), -1.75 + y * (R + hop), -0.2 + z * (R + hop)], S = 0.115 * k;
        bodies[i % 5].set(Math.floor(i / 5), b[0], b[1] + 0.17 * k, b[2], [S, S, S]);
        heads.set(i, b[0], b[1] + 0.45 * k, b[2] + 0.02, 0.135 * k);
        for (const e of [0, 1]) eyes.set(i * 2 + e, b[0] + (e ? 0.05 : -0.05), b[1] + 0.48 * k, b[2] + 0.145, 0.024 * k);
        if (rays[i]) { const u = ramp(t, go + 0.3 * s, go + 0.3 * s + 0.2), A = [b[0] + 0.12, b[1] + 0.35, b[2] + 0.1], T = [x * 0.75, 3.85 + 0.2 * Math.abs(x), 0.2]; rays[i].set(u > 0 ? [A, lerp3(A, T, u)] : [[0, -9, 0], [0, -9, 0]]); }
      });
      bodies.forEach((b) => b.done()), heads.done(), eyes.done();
      num.all.forEach((m, i) => { m.scale.setScalar(Math.max(0.001, pop(t, at(7, 'five') + 0.05 * i))); m.rotation.z = jit(t / 2, i, 0.06); });
      const hot = ramp(t, go + 0.2, go + 0.5);
      M.set({ look: [0, -0.9], angry: -1, gape: 0.3 + 0.6 * hot, lift: 0.3 * hot }), M.g.position.set(jit(t, 1, 0.07) * hot, 4.55 + jit(t, 2, 0.05) * hot, -0.6);
      E.globe.rotation.y = 1.4;
    };
  };

  // ---- 13: like a rocket
  const rocket = (g) => {
    const sky = stars(g, 30, 101, 1.4), M = moon(g, [0, 3.6, 0.2], 1.12), n = 70, fire = [INK.red, INK.orange, INK.yellow].map((c) => beads(g, n, c)), smog = beads(g, 40, INK.cream), r = rng(17), f = [...Array(n)].map(() => [r(), r(), r()]), E = earth(g, [0.2, -1.2, -1.2], 1.25, 1.75, false);
    const go = at(7, 'takes');
    return (t) => {
      const u = ramp(t, go - 0.15, go + 0.2), rise = Math.max(0, t - at(7, 'rocket') + 0.05), y = 3.7 + 0.25 * u + jit(t, 1, 0.09) * u + 3.4 * rise ** 2;
      sky(-Math.max(0, t - go) * 7);
      M.g.position.set(jit(t, 2, 0.09) * u, y, 0.2), M.g.scale.set(1.12 - 0.05 * u, 1.12 + 0.07 * u, 1.12);
      M.set({ look: [0, 0.6], angry: -1, gape: 0.6 + 0.4 * u, lift: 0.5 });
      fire.forEach((b, k) => { f.forEach(([a, c, d], i) => { const q = (t * (2 + d) + c) % 1, w = [0.85, 0.65, 0.42][k] * (1 - q * 0.6), ang = a * TAU; b.set(i, M.g.position.x + w * Math.cos(ang) * Math.sqrt(d), y - 1.0 - q * [2.3, 1.9, 1.3][k], 0.2 + w * Math.sin(ang) * 0.7 + 0.1 * k, u * (0.24 - 0.17 * q)); }); b.done(); });
      for (let i = 0; i < 40; i++) { const [a, c, d] = f[i], q = (t * 1.3 + c) % 1; smog.set(i, (a - 0.5) * (1.2 + 4 * q), 0.55 + 0.5 * d - 0.2 * q, 0.2 + 1.2 * (d - 0.5), u * (0.12 + 0.36 * Math.sin(q * Math.PI))); }
      smog.done();
      E.g.position.y = -1.2 - 1.5 * rise;
    };
  };

  // ---- 14: the oceans boil
  const boil = (g) => {
    const E = earth(g, [0, 2.75, 0], 1.42, 1.75), n = 90, bub = beads(g, n, '#6f9bf0', { gloss: 0.9 }), steam = beads(g, 34, INK.white), r = rng(23), q = [...Array(n)].map(() => [r(), r(), r()]), sweat = beads(g, 6, '#8fdcf2'), rays = [...Array(7)].map(() => string(g, INK.yellow, 0.085)), M = moon(g, [1.75, 6.25, -1.2], 0.55);
    const hotSea = new THREE.Color('#2b59c9'), red = new THREE.Color('#d8483e'), go = at(8, 'boil'), beam = at(8, 'light');
    return (t) => {
      const h = ramp(t, go - 0.15, go + 0.6), b = ramp(t, beam + 0.1, beam + 0.45);
      E.sea.material.color.copy(hotSea).lerp(red, 0.55 * h);
      E.set({ look: [jit(t, 1, 0.3), 0.5], angry: -1, gape: 0.4 + 0.6 * h, lift: 0.45 }), E.g.rotation.z = jit(t, 2, 0.07) * h, E.g.scale.setScalar(1.42 * (1 + 0.025 * h * Math.sin(t * 22)));
      q.forEach(([a, c, d], i) => { const life = (t * 1.7 + d) % 1, A = a * TAU, B = Math.asin(2 * c - 1), R = 1.27 * 1.42, z = Math.cos(B) * Math.cos(A), x = Math.cos(B) * Math.sin(A); const eye = Math.abs(x) < 0.55 && Math.abs(Math.sin(B)) < 0.45 && z > 0; bub.set(i, R * x, 2.75 + R * Math.sin(B), R * z, eye ? 0 : h * 0.25 * Math.sin(Math.PI * life) * (0.5 + 0.7 * d)); });
      bub.done();
      for (let i = 0; i < 34; i++) { const [a, c, d] = q[i], k = (t * 0.9 + c) % 1; steam.set(i, (a - 0.5) * 3.1 * (1 + 0.5 * k), 3.9 + 2.6 * k, -0.4 + 0.9 * d, h * 0.42 * Math.sin(Math.PI * k) * (0.5 + 0.6 * d)); }
      steam.done();
      rays.forEach((s, i) => { const A = [1.2 + 0.1 * i, 5.9 - 0.03 * i, -0.5], T = [-1.5 + 0.48 * i, 4.35 - 0.05 * (i - 3) ** 2, 0.7]; s.set(b > 0 ? [A, lerp3(A, T, b)] : [[0, -9, 0], [0, -9, 0]], 0.012, i + Math.floor(t * 12)); });
      for (let i = 0; i < 6; i++) { const k = (t * 1.5 + i / 6) % 1, s = i % 2 ? 1 : -1; sweat.set(i, s * (1.75 + 0.35 * k), 3.5 - 1.3 * k + 0.2 * i, 0.9, [0.07 * h, 0.12 * h, 0.07 * h]); }
      sweat.done();
      M.set({ look: [-0.7, -0.7], angry: 0.9, smile: 0.8, open: 0.75 });
    };
  };

  // ---- 15: still?
  const again = (g) => {
    stars(g);
    const M = moon(g, [0.95, 4.75, -0.6], 0.9), scope = telescope(g, [-1.5, 0, 0.1]), man = scientist(g, [0.55, 0, 1.2], 1.4, -0.08), desk = group(g, [-1.0, 0.1, 2.0]), spark = smoke(g, [0, 1, 2, 3].map((i) => [0.3 + 0.17 * i, 3.05, 1.0, at(8, 'so') + 0.25 * i]), '#4a4048');
    add(desk, new THREE.CylinderGeometry(0.42, 0.5, 0.75, 34), INK.yellow, { size: 0.6, at: [0, 0.35, 0] });
    const button = add(desk, new THREE.SphereGeometry(0.34, 30, 14, 0, TAU, 0, Math.PI / 2), INK.red, { size: 0.5, at: [0, 0.72, 0], gloss: 0.6 });
    const ask = at(8, 'you'), press = at(8, 'shoot');
    return (t) => {
      const d = ramp(t, press - 0.05, press + 0.15), look = ramp(t, ask, ask + 0.12);
      button.scale.y = 1 - 0.55 * d;
      man.set({ burnt: 1, left: [[-0.7, 0.95, 0.4], [-1.0, mix(1.25, 0.82, d) + jit(t, 1, 0.03), 0.62]], right: [[0.6, 0.72, 0.25], [0.62, 0.5, 0.4]], look: [mix(-0.8, 0, look), mix(-0.5, 0, look)], smile: ramp(t, press - 0.2, press), angry: mix(-0.6, 0.6, d), lift: 0.35, tilt: 0.1 * look, lean: 0.05 * d });
      M.set({ open: 0.55, angry: 1, look: [-0.35, -0.9], smile: -0.8 }), M.g.rotation.z = jit(t, 4, 0.03);
      spark(t);
      scope.g.rotation.z = 0;
    };
  };

  const V = (name, whole, make, more = {}) => ({ name, whole, make, cam: view(near(0, 0, 0), near(0, 0.05, -1.1), whole - 0.4, whole + 2.4), ...more });
  const NIGHT = { wall: INK.night }, GROUND = { wall: INK.night, table: '#8f8d95' };
  const scenes = [
    V('shot', -1, shot(0, true), { cam: view(near(0, 0, 0), near(0.12, 0.05, -0.9), 0, 3) }),
    V('pointer', at(2, 'cheap') + 0.12, pointer, { lump: [INK.orange, INK.white] }),
    V('dot', at(2, 'eight') + 0.02, dot, { ...GROUND, lump: [INK.pink, INK.skin], cam: view([[0, 4.3, 17.2], [0, 2.7, 0]], [[0, 4.3, 16.2], [0, 2.7, 0]], 5, 8) }),
    V('dome', at(3, 'giant') - 0.05, dome, { lump: [INK.grey, INK.red] }),
    V('trip', at(3, 'two') + 0.12, trip, { ...NIGHT, lump: [INK.white, INK.blue] }),
    V('mirrors', at(4, 'panel') + 0.2, panel, { ...GROUND, lump: [INK.blue, INK.green], cam: view([[0, 4.2, 17.2], [0, 2.75, 0]], [[-0.1, 4.0, 15.9], [-0.05, 2.75, 0]], 14.6, 18) }),
    V('burst', at(5, 'comes') + 0.1, burst, { lump: [INK.grey, INK.gold] }),
    V('net', at(5, 'lucky') + 0.05, net, { lump: [INK.red, INK.yellow] }),
    V('sneak', at(6, "moon's") + 0.02, sneak, { ...NIGHT, lump: [INK.orange, INK.white] }),
    V('nails', at(6, 'fingernails'), nails, { lump: [INK.moon, INK.blue], cam: view(near(0, 0.15, 0), near(0, 0.3, -1.0), 28.3, 30) }),
    V('cannon', at(7, 'bigger') + 0.2, cannon, { lump: [INK.skin, INK.pink] }),
    V('crowd', at(7, 'five') + 0.12, crowd, { ...NIGHT, lump: [INK.blue, INK.yellow] }),
    V('rocket', at(7, 'takes') + 0.05, rocket, { ...NIGHT, dur: 0.6, lump: [INK.blue, INK.red] }),
    V('boil', at(8, 'light') + 0.2, boil, { wall: '#e8804f', lump: [INK.moon, INK.orange] }),
    V('again', at(8, 'so') + 0.45, again, { lump: [INK.blue, INK.red] }),
    V('shot-again', duration - 0.09, shot(duration, false), { cam: () => near(0, 0, 0), lump: [INK.orange, INK.white] }),
  ];
  const tags = [
    [at(3, 'later') - 0.1, at(4, "what's") - 0.1, 'NASA: Earth to Moon and back, on average'],
    [at(4, 'apollo'), at(4, '1969') + 1.0, 'Still used today. Source: NASA'],
    [at(5, 'bits'), at(5, 'lucky') - 0.15, 'One shot of the APOLLO laser, New Mexico', 1318],
    [at(7, 'strongest'), at(7, 'takes') - 0.35, 'The math: Randall Munroe, xkcd What If #13', 1318],
  ];
  return film(W, H, words, duration, scenes, tags);
}
