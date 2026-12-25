// "Paper mill": scenes, camera and captions, all timed on the voice (words.json). Rendered by tools/make_reel.py.
import * as THREE from 'three';
import * as S from '/tools/cubes/shapes.js';
import { Stage, seat, ramp, spring, out, ease } from '/tools/cubes/engine.js';
import { makePhone } from '/tools/cubes/phone.js';

const N = 23000,
  TAU = Math.PI * 2;
// the length in reel.json; everything that loops has this period
let DURATION;
const M4 = () => new THREE.Matrix4(),
  rotAt = (axis, a, x, y, z) =>
    M4()
      .makeTranslation(x, y, z)
      .multiply(axis === 'x' ? M4().makeRotationX(a) : axis === 'y' ? M4().makeRotationY(a) : M4().makeRotationZ(a))
      .multiply(M4().makeTranslation(-x, -y, -z));
const byY = (A, B, i) => (B.p[i * 3 + 1] - B.lo[1]) / (B.hi[1] - B.lo[1] + 1e-6);
const byZ = (A, B, i) => 1 - (B.p[i * 3 + 2] - B.lo[2]) / (B.hi[2] - B.lo[2] + 1e-6);
const outOfTop = (A, B, i) => (A.p[i * 3 + 1] - A.lo[1]) / (A.hi[1] - A.lo[1] + 1e-6);

function fit(make, cap = N * 0.93, step = 0.03) {
  let l = make(step);
  while (l.length > cap) {
    step *= 1.045;
    l = make(step);
  }
  return l;
}

function walker(at, turn, gait, hold) {
  // parts of the technician -> matrix
  return (part, t) => {
    const g = gait(t),
      a = Math.sin(t * 7.4) * 0.52 * g,
      bob = Math.abs(Math.cos(t * 7.4)) * 0.025 * g,
      h = hold(t);
    let m = M4();
    if (part === 2) m = rotAt('x', 0.1 + 0.3 * h, 0, 1.44, 0).multiply(rotAt('y', 0.1 * Math.sin(t * 1.1), 0, 1.5, 0));
    if (part === 3) m = rotAt('x', -a * 0.8 * (1 - h) - 1.25 * h, -0.255, 1.36, 0);
    if (part === 4) m = rotAt('x', a * 0.8 * (1 - h) - 1.25 * h, 0.255, 1.36, 0);
    if (part === 5) m = rotAt('x', a, -0.095, 0.84, 0);
    if (part === 6) m = rotAt('x', -a, 0.095, 0.84, 0);
    const [x, z] = at(t);
    return M4()
      .makeTranslation(x, bob, z)
      .multiply(M4().makeRotationY(turn(t)))
      .multiply(m);
  };
}

export async function build(canvas, W, H, world, words, duration) {
  DURATION = duration;
  const stage = new Stage(canvas, W, H, N),
    phone = makePhone(stage);
  const list = {
    photo: fit((s) => S.photo(s)),
    mill: fit((s) => S.mill(s), N * 0.98, 0.036),
    map: fit((s) => S.finland(world, s)),
    year: fit((s) => S.slab('2009', s, { w: 2.95, h: 1.7, size: 0.8 })),
    racks: fit((s) => S.aisle(s), N * 0.97, 0.045),
    cloud: fit((s) => S.cloud(s)),
    bin: fit((s) => S.bin(s), N * 0.8),
    days: fit((s) => S.slab('30', s, { w: 2.4, h: 2.4, size: 1.12, sub: 'days' })),
  };
  const water = S.sheet(0.092, [-1.2, 1.2], [-3.9, 1.1], 0.62, 7, 1.06).concat(S.sheet(0.092, [-1.2, 1.2], [-3.9, 1.1], 0.54, 7, 1.0));
  list.tunnel = S.join(
    fit((s) => S.tunnel(s), N * 0.97 - water.length, 0.05),
    water,
  );
  const shore = S.sheet(0.1, [-2.6, 2.6], [0.95, 3.4], 0.05, 7);
  list.coast = S.join(
    fit((s) => S.mill(s), N * 0.97 - shore.length, 0.04),
    shore,
  );
  const man = S.person(0.026),
    hdd = S.drive(0.022, 8);
  list.tech = S.join(
    fit((s) => S.aisle(s, { half: 0.92 }), N * 0.97 - man.length - hdd.length, 0.05),
    man,
    hdd,
  );
  const small = S.move(S.photo(0.075), 0, 0, 0, 0.25).map((v) => ({ ...v, part: 8 }));
  list.binned = S.join(
    fit((s) => S.bin(s), N * 0.93 - small.length * 1),
    small,
  );
  list.him = S.join(
    fit((s) => S.aisle(s, { half: 0.92 }), N * 0.97 - man.length - small.length, 0.05),
    man,
    small,
  );
  const sizes = Object.fromEntries(Object.entries(list).map(([k, v]) => [k, v.length]));
  const s = Object.fromEntries(Object.entries(list).map(([k, v], i) => [k, seat(v, N, 31 + i)]));

  const blink = (t, i) => 0.55 + 0.45 * Math.sin(t * (3 + (i % 7)) + i * 1.7) ** 2;
  const lights =
    (on, cool = 1e9) =>
    (x, y, z, t, part, i, a) => {
      // cabinet lights come on front to back; later they turn from hot to cold
      if (part === 10) return ramp(t, on - 0.1 + (0.6 - z) * 0.05, on + (0.6 - z) * 0.05);
      if (part !== 9) return 1;
      const d = (0.6 - z) * 0.055,
        k = ramp(t, on + d, on + 0.14 + d) * blink(t, i),
        c = ramp(t, cool + d * 0.6, cool + 0.2 + d * 0.6);
      return k * (1 - c + (c * S.COLD[a]) / S.HOT[a]);
    };
  const sway =
    (a, w = 0.5, p = 0) =>
    (t) =>
      a * Math.sin((t * w * TAU) / 4 + p);
  const flow = (rise, from) => (x, y, z, t, part) =>
    part === 7 ? [0, (0.1 * Math.sin(z * 3.1 + t * 7) + 0.06 * Math.sin(x * 4 + z * 1.7 + t * 5.2)) * rise(t) - (1 - rise(t)) * from, 0] : [0, 0, 0];
  const gait = (a, b) => (t) => ramp(t, a, a + 0.25) * (1 - ramp(t, b, b + 0.25));

  const manAt = (t) => [-0.1 + 0.1 * ramp(t, 19, 19.7), -2.0 + 2.9 * ramp(t, 17.6, 19.4)];
  const grab = (t) => ramp(t, 19.15, 19.6);
  const manParts = walker(manAt, (t) => 1.25 * ramp(t, 18.95, 19.3) * (1 - ramp(t, 19.75, 20.05)), gait(17.4, 18.95), grab);
  const him = walker(
    () => [0, 0.55],
    (t) => 0.28 * Math.sin(t * 0.8),
    () => 0,
    () => 1,
  );

  // cubes leaving the orange picture on the phone for the shape above it
  const upload = (from, to, y1, spread) => (i, t, R) => {
    if (i % 37) return null;
    const p = (R[i * 4] + t * 1.15) % 1,
      e = p * p * (3 - 2 * p),
      w = 0.1 + spread * e,
      a = R[i * 4 + 1] * TAU + e * 3.2,
      r = w * Math.sqrt(R[i * 4 + 2]);
    return [
      r * Math.cos(a),
      1.02 + (y1 - 1.02) * e,
      0.86 * (1 - e) + r * 0.5 * Math.sin(a),
      (0.03 + 0.03 * R[i * 4 + 3]) * Math.min(1, p * 9, (1 - p) * 7) * ramp(t, from, from + 0.3) * (1 - ramp(t, to - 0.15, to)),
    ];
  };
  const scenes = [
    {
      name: 'photo',
      from: -1,
      dur: 0.1,
      seat: s.photo,
      spare: upload(0.02, 1.66, 1.62, 0.75),
      at: [0, 2.14, 0],
      k: 0.9,
      rot: (t) => -0.3 + 0.2 * t,
      tilt: -0.1,
      lift: (t) => 0.05 * Math.sin(t * 1.7),
      wave: (x, y, z, t) => [0, 0, 0.05 * Math.sin(x * 3 + y * 2 - t * 6)],
    },
    { name: 'mill', from: 1.66, dur: 0.74, seat: s.mill, at: [0.05, 0, 0], rot: (t) => -0.5 + 0.16 * (t - 2), order: byY, swirl: 0.35, arc: 0.21 },
    { name: 'map', from: 2.8, dur: 0.62, seat: s.map, at: [0, 0.12, 0], rot: (t) => -0.42 + 0.3 * (t - 2.8), order: byY, swirl: 0.25, k: 0.84 },
    {
      name: 'mill',
      from: 3.86,
      dur: 0.62,
      seat: s.mill,
      at: [0.05, 0, 0],
      rot: (t) => 0.58 - 0.22 * (t - 4),
      order: byY,
      swirl: 0.25,
      lift: (t) => 0.42 * spring(t - 4.6, 7) * (1 - ramp(t, 4.95, 5.2)),
    },
    { name: 'year', from: 5.02, dur: 0.6, seat: s.year, at: [0, 1.62, 0], rot: (t) => 0.26 - 0.32 * (t - 5), tilt: -0.16, swirl: 0.3 },
    { name: 'racks', from: 6.16, dur: 0.86, seat: s.racks, at: [0, 0, 0], rot: (t) => 0, order: byZ, swirl: 0.17, arc: 0.56, lamp: lights(7.0) },
    {
      name: 'tunnel',
      from: 8.3,
      dur: 0.64,
      seat: s.tunnel,
      at: [0, 0.18, 0],
      order: byZ,
      swirl: 0.2,
      wave: flow((t) => ramp(t, 10.15, 10.75), 0.5),
      size: (x, y, z, t, part) => (part === 7 ? ramp(t, 10.12 - z * 0.1, 10.42 - z * 0.1) : 1),
    },
    { name: 'racks', from: 11.22, dur: 0.7, seat: s.racks, at: [0, 0, 0], order: byZ, swirl: 0.23, arc: 0.28, lamp: lights(11.3, 12.42) },
    {
      name: 'cloud',
      from: 13.74,
      dur: 0.8,
      seat: s.cloud,
      spare: upload(14.4, 15.2, 1.95, 0.8),
      at: [-0.03, 1.75, 0],
      rot: sway(0.28, 0.8),
      lift: (t) => 0.06 * Math.sin(t * 2.1),
      swirl: 0.4,
      k: 0.9,
      wave: (x, y, z, t) => {
        const w = 0.03 * Math.sin(x * 4 + t * 3.1) + 0.03 * Math.sin(y * 5 - t * 2.4);
        return [w * 0.4, w, w * 0.5];
      },
    },
    {
      name: 'coast',
      from: 15.2,
      dur: 0.74,
      seat: s.coast,
      at: [0, 0, -0.55],
      rot: (t) => -0.4 + 0.14 * (t - 15.5),
      order: byY,
      swirl: 0.2,
      arc: 0.14,
      wave: (x, y, z, t, part) =>
        part === 7 ? [0, 0.06 + 0.1 * Math.sin(z * 2.6 + t * 3.4) + 0.06 * Math.sin(x * 2.2 - t * 2.1 + z), 0] : [0, 0, 0],
    },
    {
      name: 'tech',
      from: 17.78,
      dur: 0.62,
      seat: s.tech,
      at: [0, 0, 0],
      order: byZ,
      swirl: 0.17,
      lamp: lights(17.9),
      size: (x, y, z, t, part) => (part === 8 ? 1 + 0.35 * ramp(t, 19.55, 20.05) : 1),
      parts: (p, t) => (p === 8 ? driveAt(t) : p === 9 ? null : manParts(p, t)),
    },
    {
      name: 'photo',
      from: 20.44,
      dur: 0.58,
      seat: s.photo,
      at: [0, 1.75, 0],
      rot: (t) => 0.34 - 0.22 * (t - 20.6),
      tilt: -0.05,
      swirl: 0.3,
      lamp: (x, y, z, t) => 1 - 0.95 * ramp(t, 21.44, 21.7),
      wave: (x, y, z, t) => {
        const c = ramp(t, 21.42, 22.3);
        return [-x * 0.3 * c + 0.1 * c * Math.sin(y * 9), -y * 0.22 * c + 0.12 * c * Math.sin(x * 7), 0.3 * c * Math.sin(x * 6 + y * 5)];
      },
    },
    {
      name: 'bin',
      from: 22.34,
      dur: 0.62,
      seat: s.binned,
      at: [0, 0, 0],
      rot: (t) => 0.25 - 0.2 * (t - 22.4),
      order: byY,
      swirl: 0.25,
      k: 1.12,
      parts: (p, t) => (p === 8 ? drop(t) : null),
    },
    { name: 'days', from: 23.52, dur: 0.5, seat: s.days, at: [0, 1.62, 0], rot: (t) => -0.3 + 0.34 * (t - 23.5), tilt: -0.14, swirl: 0.3 },
    {
      name: 'him',
      from: 24.56,
      dur: 0.64,
      seat: s.him,
      at: [0, 0, 0],
      order: byZ,
      swirl: 0.2,
      lamp: lights(24.7),
      parts: (p, t) => (p === 8 ? held(t) : p === 9 ? null : him(p, t)),
    },
    {
      name: 'photo',
      from: 26.62,
      dur: 0.74,
      seat: s.photo,
      at: [0, 2.14, 0],
      k: 0.9,
      rot: (t) => -0.3 + 0.2 * (t - DURATION),
      tilt: -0.1,
      lift: (t) => 0.05 * Math.sin((t - DURATION) * 1.7),
      swirl: 0.3,
      wave: (x, y, z, t) => [0, 0, 0.05 * Math.sin(x * 3 + y * 2 - (t - DURATION) * 6)],
    },
  ];
  function driveAt(t) {
    // out of the cabinet, into the hands
    const g = grab(t),
      [x, z] = manAt(t),
      u = ramp(t, 19.55, 20.05);
    const a = new THREE.Vector3(1.02 - 0.3 * ramp(t, 19.3, 19.6), 1.13, 0.92),
      b = new THREE.Vector3(x + 0.02, 1.17, z + 0.6);
    a.lerp(b, u);
    return M4()
      .makeTranslation(a.x, a.y, a.z)
      .multiply(M4().makeRotationY(1.57 * (1 - u) + 0.3 * u))
      .multiply(M4().makeRotationX(-0.9 * u))
      .multiply(M4().makeScale(1 + 0.35 * u, 1 + 0.35 * u, 1 + 0.35 * u));
  }
  function drop(t) {
    const u = Math.max(0, t - 22.86),
      y = 3.1 - 9.5 * u * u;
    return M4()
      .makeTranslation(0.02, Math.max(0.45, y), 0)
      .multiply(M4().makeRotationZ(0.5 + u * 3))
      .multiply(M4().makeRotationY(0.6 + u * 2));
  }
  function held(t) {
    const a = 0.28 * Math.sin(t * 0.8);
    return M4()
      .makeTranslation(0.6 * Math.sin(a), 1.1 + 0.01 * Math.sin(t * 2), 0.55 + 0.6 * Math.cos(a))
      .multiply(M4().makeRotationY(a))
      .multiply(M4().makeRotationX(-0.42));
  }

  // camera: [time it arrives, seconds to get there, position, look-at]
  const cams = [
    [0, 0, [0, 2.15, 11.6], [0, 1.62, 0]],
    [2.3, 0.7, [0.2, 1.55, 12.6], [0, 1.95, 0]],
    [3.4, 0.6, [0, 2.0, 11.6], [0, 1.8, 0]],
    [4.5, 0.7, [-0.3, 0.95, 13.2], [0, 1.62, 0]],
    [5.6, 0.6, [0, 1.75, 10.8], [0, 1.45, 0]],
    [7.0, 0.8, [0, 1.5, 5.9], [0, 1.22, -1]],
    [8.9, 0.7, [0, 1.62, 8.6], [0, 1.3, -1]],
    [11.9, 0.8, [0.22, 1.4, 5.6], [0, 1.16, -1]],
    [14.2, 0.8, [0, 1.95, 11.4], [0, 1.25, 0]],
    [15.95, 0.5, [0.3, 1.9, 13.2], [0, 1.3, 0]],
    [18.4, 0.7, [0, 1.52, 5.9], [0, 0.92, 0]],
    [21.0, 0.6, [0, 1.85, 11.0], [0, 1.45, 0]],
    [22.95, 0.5, [0, 3.0, 10.6], [0, 1.15, 0]],
    [24.05, 0.5, [0, 1.75, 10.6], [0, 1.35, 0]],
    [25.2, 0.7, [0, 1.6, 5.7], [0, 0.98, 0]],
    [27.36, 0.72, [0, 2.15, 11.6], [0, 1.62, 0]],
  ];
  const V = (a) => new THREE.Vector3(...a);
  function camera(t) {
    const p = V(cams[0][2]),
      l = V(cams[0][3]);
    for (const [at, d, P, L] of cams.slice(1)) {
      const u = ease(Math.max(0, Math.min(1, (t - at + d) / d)));
      p.lerp(V(P), u);
      l.lerp(V(L), u);
    }
    // slow push while a picture holds, plus the last push towards the technician
    p.sub(l)
      .multiplyScalar(
        1 -
          0.07 * ramp(t, 0, 1.7) * (1 - ramp(t, 1.7, 2.3)) -
          0.16 * ramp(t, 25.6, 26.6) * (1 - ramp(t, 26.62, 27.3)) -
          0.12 * ramp(t, 7.0, 8.4) * (1 - ramp(t, 8.4, 8.9)) -
          0.2 * ramp(t, 9.0, 11.0) * (1 - ramp(t, 11.2, 11.8)),
      )
      .add(l);
    p.x += 0.07 * Math.sin(((t * TAU) / DURATION) * 3);
    p.y += 0.04 * Math.sin(((t * TAU) / DURATION) * 4);
    stage.cam.position.copy(p);
    stage.cam.lookAt(l);
  }
  function solid(t) {
    // the phone lies at the front, and is away while the story is in Finland
    const here = Math.max(1 - ramp(t, 1.75, 2.35), ramp(t, 13.62, 14.12) * (1 - ramp(t, 15.15, 15.7)), ramp(t, 26.62, 27.3));
    phone.visible = here > 0.001;
    phone.position.set(0, 0.68 - 1.9 * (1 - here), 1.15 + 1.2 * (1 - here));
    phone.rotation.set(-1.02, 0, -0.1 + 0.05 * Math.sin((t > 20 ? t - DURATION : t) * 0.9));
    phone.scale.setScalar(1.12);
    if (t > 13 && t < 16) phone.show('backup', ramp(t, 13.7, 14.4));
    else phone.show('gallery');
    stage.spill.position.set(0, 1.0, 1.7);
    stage.spill.intensity = here * 3.4;
  }

  // ---- words on the picture
  const ov = document.createElement('canvas');
  ov.width = W;
  ov.height = H;
  const c = ov.getContext('2d'),
    k = W / 1080;
  const phrases = [],
    plain = (w) => w.w.replace(/[,.]+$/, '');
  const cut = [
    [2, 3, 3, 4, 2],
    [3, 2, 3, 3, 1, 4, 3, 1],
    [4, 3, 2, 3],
    [3, 3, 3, 2, 2, 2],
    [3, 2, 2],
    [3, 2, 3],
    [4, 3, 2],
  ]; // words a phrase
  words.slice(1).forEach((line, n) => {
    let i = 0;
    for (const k of cut[n]) {
      phrases.push(line.slice(i, i + k));
      i += k;
    }
    if (i !== line.length) throw new Error(`line ${n + 2}: ${i} of ${line.length} words are in a phrase`);
  });
  phrases.forEach((p, i) => {
    p.from = p[0].s - 0.04;
    p.to = i + 1 < phrases.length ? Math.min(phrases[i + 1][0].s - 0.04, p.at(-1).e + 0.45) : p.at(-1).e + 0.1;
  });
  function text(t) {
    c.save();
    c.scale(k, k);
    c.textBaseline = 'alphabetic';
    c.lineJoin = 'round';
    const a0 = Math.max(1 - ramp(t, 3.55, 3.8), ramp(t, 27.0, 27.35));
    if (a0 > 0) {
      const rows = [['Your photos might'], ['be in an old'], ['paper mill', 1]];
      c.globalAlpha = a0;
      c.font = '800 104px InterDisplay';
      c.letterSpacing = '-3px';
      c.textAlign = 'center';
      rows.forEach(([s, hot], i) => {
        const y = 236 + i * 112;
        if (hot) {
          const w = c.measureText(s).width;
          c.fillStyle = '#d9822b';
          c.beginPath();
          c.roundRect(540 - w / 2 - 26, y - 92, w + 52, 120, 20);
          c.fill();
        }
        c.shadowColor = 'rgba(0,0,0,.55)';
        c.shadowBlur = hot ? 0 : 22;
        c.fillStyle = hot ? '#140b03' : '#fff';
        c.fillText(s, 540, y);
        c.shadowBlur = 0;
      });
      c.letterSpacing = '0px';
    }
    const p = phrases.find((q) => t >= q.from && t < q.to);
    if (p) {
      c.font = '700 66px Inter';
      c.letterSpacing = '-1px';
      c.textAlign = 'left';
      const sp = 19,
        ws = p.map((w) => c.measureText(plain(w)).width),
        tot = ws.reduce((a, b) => a + b, 0) + sp * (p.length - 1);
      let x = 540 - tot / 2;
      const y = 1450 + 10 * (1 - out((t - p.from) / 0.16));
      c.globalAlpha = ramp(t, p.from, p.from + 0.07);
      p.forEach((w, i) => {
        const on = t >= w.s - 0.04 && (i + 1 === p.length || t < p[i + 1].s - 0.04),
          said = t >= w.s - 0.04;
        if (on) {
          const u = out((t - w.s + 0.04) / 0.12);
          c.fillStyle = '#d9822b';
          c.beginPath();
          c.roundRect(x - 13, y - 62 + 4 * (1 - u), ws[i] + 26, 82, 15);
          c.fill();
        }
        c.shadowColor = 'rgba(0,0,0,.8)';
        c.shadowBlur = on ? 0 : 16;
        c.fillStyle = on ? '#140b03' : said ? '#fff' : 'rgba(255,255,255,.42)';
        c.fillText(plain(w), x, y);
        c.shadowBlur = 0;
        x += ws[i] + sp;
      });
      c.letterSpacing = '0px';
    }
    // labels name the place and the source of a claim
    const tag = (s, sub, x, y, from, to) => {
      const a = ramp(t, from, from + 0.16) * (1 - ramp(t, to - 0.16, to));
      if (a <= 0) return;
      c.globalAlpha = a;
      c.font = '700 40px Inter';
      const w1 = c.measureText(s).width;
      c.font = '500 31px Inter';
      const w = Math.max(w1, sub ? c.measureText(sub).width : 0) + 56,
        h = sub ? 118 : 74,
        Y = y + 14 * (1 - a);
      c.fillStyle = 'rgba(9,13,17,.80)';
      c.strokeStyle = 'rgba(255,255,255,.16)';
      c.lineWidth = 2;
      c.beginPath();
      c.roundRect(x - w / 2, Y, w, h, 20);
      c.fill();
      c.stroke();
      c.textAlign = 'center';
      c.fillStyle = '#f3f0ea';
      c.font = '700 40px Inter';
      c.fillText(s, x, Y + 51);
      if (sub) {
        c.fillStyle = '#a9b3ba';
        c.font = '500 31px Inter';
        c.fillText(sub, x, Y + 95);
      }
    };
    const [mx, my] = pin();
    tag('Hamina', 'Finland', mx * 1080 - 215, my * 1920 - 60, 3.25, 3.98);
    tag('Summa paper mill', 'bought by Google in 2009', 540, 236, 4.25, 5.15);
    tag('Seawater tunnel', 'built in the 1950s', 540, 250, 9.1, 11.2);
    c.restore();
  }
  function pin() {
    const m = list.map.mark,
      S0 = scenes[2],
      a = S0.rot(3.6),
      v = new THREE.Vector3(m[0] * Math.cos(a) * S0.k, S0.at[1] + m[1] * S0.k, -m[0] * Math.sin(a) * S0.k).project(stage.cam);
    return [(v.x + 1) / 2, (1 - v.y) / 2];
  }

  function frame(t, f, dt) {
    camera(t);
    stage.cam.updateMatrixWorld();
    solid(t);
    stage.place(scenes, t, dt);
    const inn = (a, b) => ramp(t, a, a + 0.5) * (1 - ramp(t, b, b + 0.4));
    const inside = Math.max(inn(6.2, 13.7), inn(17.8, 20.4), inn(24.6, 26.65));
    stage.draw(t, f, t / DURATION, inside, inside * (1 - 0.75 * ramp(t, 8.3, 8.8) * (1 - ramp(t, 11.2, 11.7))));
    c.clearRect(0, 0, W, H);
    c.globalAlpha = 1;
    text(t);
    return ov;
  }
  return { frame, sizes, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })), stage };
}
