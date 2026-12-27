// Who and what appears in the What Happens films: the experimenter, the Moon, the Earth, an astronaut, the telescope.
import * as THREE from 'three';
import { solid, smin, ball, capsule, box, noise, clamp } from '../lib.js';
import { INK, add, bead, beads, face, group, mould, string } from './clay.js';

const TUBE = (r, h, r2 = r) => new THREE.CylinderGeometry(r2, r, h, 40);
export const TORUS = (R, r) => new THREE.TorusGeometry(R, r, 14, 44);

/** The one who does the experiments. Feet at y = 0, about 2.2 tall. */
export function scientist(parent, at, scale = 1.1, turn = -0.3) {
  const g = group(parent, at, scale, [0, turn, 0]),
    body = group(g),
    head = group(body, [0, 1.1, 0]),
    part = (key, f, b, ink, to = body, step = 0.028) => add(to, mould('man-' + key, f, b, step), ink);
  part('coat', (x, y, z) => smin(capsule(x, y, z, [0, 0.42, 0], [0, 0.92, 0], 0.4, 0.25), box(x, y, z, 0, 0.28, 0, 0.4, 0.13, 0.32, 0.1), 0.12), [-0.65, 0.05, -0.6, 0.65, 1.3, 0.6], INK.white);
  part('feet', (x, y, z) => Math.min(ball(x, y, z, -0.18, 0.1, 0.1, 0.16, 1, 0.75, 1.5), ball(x, y, z, 0.18, 0.1, 0.1, 0.16, 1, 0.75, 1.5)), [-0.45, -0.05, -0.25, 0.45, 0.3, 0.45], INK.dark, g);
  for (const y of [0.45, 0.65, 0.85]) bead(body, 0.035, INK.blue, [0, y, 0.42 - (y - 0.45) * 0.28]);
  part('head', (x, y, z) => { let d = ball(x, y, z, 0, 0.42, 0, 0.42, 1, 1.02, 0.95); d = smin(d, ball(x, y, z, 0, 0.36, 0.41, 0.085), 0.05); return Math.min(d, ball(x, y, z, -0.42, 0.4, 0, 0.1), ball(x, y, z, 0.42, 0.4, 0, 0.1)); }, [-0.6, -0.1, -0.5, 0.6, 0.95, 0.6], INK.skin, head);
  const hair = part('hair', (x, y, z) => { let d = 9; for (const [a, b, e, q] of [[-0.34, 0.68, 0, 0.17], [-0.18, 0.84, 0.05, 0.19], [0.04, 0.9, 0.03, 0.2], [0.24, 0.82, 0, 0.18], [0.37, 0.64, -0.03, 0.15], [0, 0.62, -0.25, 0.3], [-0.42, 0.52, -0.08, 0.12], [0.43, 0.5, -0.1, 0.12]]) d = smin(d, ball(x, y, z, a, b, e, q), 0.05); return d; }, [-0.7, 0.25, -0.65, 0.7, 1.2, 0.4], INK.orange, head);
  for (const s of [-1, 1]) add(head, TORUS(0.14, 0.043), INK.dark, { size: 0.3, at: [s * 0.17, 0.5, 0.385], turn: [0, s * 0.2, 0] });
  const look = face(head, { at: [0, 0.5, 0.33], gap: 0.17, r: 0.125, skin: INK.skin, brow: INK.orange, mouth: [0, -0.31, 0.03] });
  const arms = [-1, 1].map((s) => ({ s, sleeve: string(body, INK.white, 0.115), hand: bead(body, 0.13, INK.skin, [0, 0, 0]) }));
  return {
    g, body, head, hair, arms,
    /** left/right: [elbow, hand] in the body's own space (x to the right of the picture) */
    set({ left = [[-0.6, 0.7, 0.2], [-0.66, 0.35, 0.3]], right = [[0.6, 0.7, 0.2], [0.66, 0.35, 0.3]], lean = 0, nod = 0, tilt = 0, burnt = 0, ...f }) {
      for (const [i, [e, h]] of [left, right].entries()) {
        const { s, sleeve, hand } = arms[i];
        sleeve.set([[s * 0.25, 0.95, 0.05], e, h]);
        hand.position.set(h[0] + (h[0] - e[0]) * 0.25, h[1] + (h[1] - e[1]) * 0.25, h[2] + (h[2] - e[2]) * 0.25);
      }
      body.rotation.z = lean;
      head.rotation.set(nod, 0, tilt);
      hair.material.color.set(burnt ? '#2a2226' : INK.orange);
      look.set(f);
    },
  };
}

const HOLES = [[-0.7, 0.78, 0.7, 0.2], [0.1, 0.95, 0.75, 0.24], [0.92, 0.42, 0.75, 0.2], [-1.05, -0.12, 0.62, 0.22], [0.86, -0.55, 0.75, 0.24], [-0.6, -0.82, 0.75, 0.2], [0.2, -1.0, 0.65, 0.14], [-0.28, 0.6, 1.0, 0.1], [0.62, 0.86, 0.6, 0.1]].map(([a, b, d, q]) => {
  const l = Math.hypot(a, b, d) / 1.27;
  return [a / l, b / l, d / l, q];
});
const craters = (d, x, y, z, holes) => {
  for (const [a, b, e, q] of holes) {
    const l = Math.hypot(x - a, y - b, z - e);
    d = -smin(-d, l - q, 0.09);
    d -= 0.05 * Math.exp(-(((l - q * 1.12) / 0.07) ** 2));
  }
  return d;
};
/** The Moon, radius 1.27, with a face. */
export function moon(parent, at, scale = 1) {
  const g = group(parent, at, scale);
  add(g, mould('moon', (x, y, z) => craters(ball(x, y, z, 0, 0, 0, 1.27) + 0.025 * noise(x * 2.4, y * 2.4, z * 2.4), x, y, z, HOLES), [-1.5, -1.5, -1.5, 1.5, 1.5, 1.5], 0.034), INK.moon, { size: 1 });
  const f = face(g, { at: [0, 0.12, 1.1], gap: 0.38, r: 0.23, skin: INK.moon, mouth: [0, -0.5, 0.1] });
  return { g, set: f.set };
}

// rough continents as [longitude, latitude, radius in degrees]
const LAND = [[20, 18, 19], [8, 12, 13], [24, -8, 15], [25, -24, 10], [15, 48, 11], [35, 55, 15], [60, 58, 18], [90, 55, 22], [120, 58, 18], [78, 22, 11], [105, 32, 15], [45, 25, 10], [135, -25, 14], [-100, 45, 20], [-115, 60, 15], [-80, 50, 13], [-100, 25, 7], [-60, -8, 15], [-65, -25, 11], [-70, -42, 6], [-42, 72, 11]].map(([a, b, r]) => {
  const A = (a * Math.PI) / 180, B = (b * Math.PI) / 180;
  return [Math.cos(B) * Math.sin(A), Math.sin(B), Math.cos(B) * Math.cos(A), (r * Math.PI) / 180];
});
/** The Earth, radius 1.27. turn = the longitude that faces us, in radians. */
export function earth(parent, at, scale = 1, turn = 0, eyes = true) {
  const g = group(parent, at, scale),
    globe = group(g, [0, 0, 0], 1, [0.25, turn, 0]);
  const sea = bead(globe, 1.27, INK.blue, [0, 0, 0], { size: 0.8, gloss: 0.4 });
  add(globe, mould('land', (x, y, z) => {
    const l = Math.hypot(x, y, z) + 1e-6;
    let d = 9;
    for (const [a, b, c, r] of LAND) d = smin(d, Math.acos(clamp((x * a + y * b + z * c) / l, -1, 1)) - r, 0.14);
    d = (d + 0.07 * noise(x * 5, y * 5, z * 5)) * 1.27;
    return Math.max(d * 0.8, l - 1.325, 1.15 - l);
  }, [-1.4, -1.4, -1.4, 1.4, 1.4, 1.4], 0.036), INK.green, { size: 0.8 });
  const f = eyes ? face(g, { at: [0, 0.12, 1.12], gap: 0.38, r: 0.23, skin: INK.blue, mouth: [0, -0.5, 0.1] }) : null;
  return { g, globe, sea, set: f ? f.set : () => {} };
}

/** An astronaut, feet at y = 0, about 1.9 tall. */
export function astronaut(parent, at, scale = 1, turn = 0) {
  const g = group(parent, at, scale, [0, turn, 0]),
    part = (key, f, b, ink) => add(g, mould('astro-' + key, f, b, 0.028), ink);
  part('suit', (x, y, z) => {
    let d = smin(capsule(x, y, z, [0, 0.62, 0], [0, 0.95, 0], 0.33, 0.3), ball(x, y, z, 0, 1.42, 0, 0.4), 0.06);
    for (const s of [-1, 1]) d = smin(d, smin(capsule(x, y, z, [s * 0.17, 0.5, 0], [s * 0.2, 0.18, 0], 0.17), ball(x, y, z, s * 0.21, 0.12, 0.08, 0.15, 1, 0.8, 1.45), 0.05), 0.05);
    return smin(d, box(x, y, z, 0, 0.95, -0.36, 0.27, 0.36, 0.13, 0.08), 0.03);
  }, [-0.6, -0.08, -0.65, 0.6, 1.95, 0.55], INK.white);
  add(g, mould('astro-visor', (x, y, z) => ball(x, y, z, 0, 1.42, 0.2, 0.29, 1.05, 0.85, 0.85), [-0.4, 1.1, -0.1, 0.4, 1.75, 0.55], 0.024), INK.gold, { size: 0.4, gloss: 0.9 });
  bead(g, 0.045, INK.white, [-0.12, 1.53, 0.42]);
  add(g, box3(0.3, 0.17, 0.08), INK.grey, { size: 0.3, at: [0, 0.9, 0.32] });
  bead(g, 0.03, INK.red, [-0.07, 0.92, 0.38]), bead(g, 0.03, INK.yellow, [0.05, 0.92, 0.38]);
  const arms = [-1, 1].map((s) => ({ s, sleeve: string(g, INK.white, 0.12), hand: bead(g, 0.13, INK.red, [0, 0, 0]) }));
  return {
    g,
    set({ left = [[-0.55, 0.8, 0.15], [-0.6, 0.5, 0.25]], right = [[0.55, 0.8, 0.15], [0.6, 0.5, 0.25]], lean = 0 }) {
      for (const [i, [e, h]] of [left, right].entries()) {
        const { s, sleeve, hand } = arms[i];
        sleeve.set([[s * 0.27, 1.02, 0], e, h]);
        hand.position.set(...h.map((v, q) => v + (v - e[q]) * 0.25));
      }
      g.rotation.z = lean;
    },
  };
}
export const box3 = (w, h, d, r = 0.04) => mould(`box${w}/${h}/${d}`, (x, y, z) => box(x, y, z, 0, 0, 0, w / 2, h / 2, d / 2, r), [-w / 2 - 0.09, -h / 2 - 0.09, -d / 2 - 0.09, w / 2 + 0.09, h / 2 + 0.09, d / 2 + 0.09], Math.max(0.02, Math.max(w, h, d) / 60));

/** The blue telescope that fires. The lens looks along +y of `tube`. */
export function telescope(parent, at, scale = 1, lean = -0.635, stand = true) {
  const g = group(parent, at, scale),
    tube = group(g, [0.04, 0.96, 0.12], 1, [0, 0, lean]);
  add(tube, mould('scope', (x, y, z) => { const q = Math.hypot(x, z); return Math.min(Math.max(q - 0.33, Math.abs(y) - 0.68) - 0.05, Math.max(Math.abs(q - 0.37) - 0.03, Math.abs(y - 0.68) - 0.08) - 0.04); }, [-0.6, -0.95, -0.6, 0.6, 0.95, 0.6], 0.03), INK.blue, { size: 0.8 });
  add(tube, TUBE(0.3, 0.06), INK.cream, { size: 0.5, at: [0, 0.72, 0] });
  for (const y of [-0.32, 0.3]) add(tube, TORUS(0.39, 0.055), INK.yellow, { size: 0.5, at: [0, y, 0], turn: [Math.PI / 2, 0, 0] });
  if (stand) add(g, mould('mount', (x, y, z) => smin(capsule(x, y, z, [0, 0, 0], [0, 0.78, 0], 0.17, 0.13), box(x, y, z, 0, 0.02, 0, 0.52, 0.1, 0.42, 0.09), 0.16), [-0.7, -0.15, -0.6, 0.7, 1, 0.6], 0.03), INK.dark, { size: 0.7, at: [0, 0.09, 0] });
  return { g, tube };
}

/** Grey ground with craters, over the table. */
export function moonGround(parent) {
  const holes = [[-1.5, 1.4, 0.55], [1.7, 0.4, 0.5], [0.2, 2.3, 0.42], [-0.7, -1.3, 0.45], [2.0, 2.4, 0.4], [-2.2, -0.4, 0.4], [1.0, -1.7, 0.35], [-2.0, 3.1, 0.5], [0.9, 3.4, 0.35]];
  return add(parent, mould('ground', (x, y, z) => {
    let top = 0.12 + 0.06 * noise(x * 1.1, z * 1.1);
    for (const [a, b, r] of holes) { const l = Math.hypot(x - a, z - b); top += -0.2 * Math.exp(-((l / r) ** 4)) + 0.09 * Math.exp(-(((l - r * 1.15) / 0.13) ** 2)); }
    return Math.max(y - top, -0.3 - y, Math.abs(x) - 4.2, z - 4.5, -2.7 - z) * 0.8;
  }, [-4.3, -0.4, -2.8, 4.3, 0.5, 4.6], 0.07), INK.grey, { size: 1.4 });
}

/** The Apollo 11 landing craft, about 2.4 tall. */
export function lander(parent, at, scale = 1) {
  const g = group(parent, at, scale);
  add(g, new THREE.CylinderGeometry(0.72, 0.72, 0.6, 8), INK.gold, { size: 0.5, at: [0, 0.85, 0], gloss: 0.6 });
  add(g, mould('ascent', (x, y, z) => Math.min(smin(ball(x, y, z, 0, 1.6, 0, 0.52, 1.05, 0.95, 1), box(x, y, z, 0, 1.5, 0.3, 0.36, 0.3, 0.25, 0.08), 0.1), box(x, y, z, 0.42, 1.95, 0, 0.16, 0.16, 0.16, 0.05)), [-0.8, 1, -0.7, 0.8, 2.3, 0.75], 0.034), '#cfd0d6', { size: 0.6 });
  for (const s of [-1, 1]) bead(g, 0.11, INK.dark, [s * 0.2, 1.68, 0.53], { scale: [0.12, 0.12, 0.06] });
  add(g, box3(0.3, 0.4, 0.08), INK.dark, { size: 0.4, at: [0, 1.36, 0.54] });
  for (const [x, z] of [[-1, 0.55], [1, 0.55], [-0.75, -0.7], [0.75, -0.7]]) {
    string(g, INK.gold, 0.055).set([[x * 0.6, 1.0, z * 0.6], [x * 1.05, 0.1, z * 1.05]]);
    bead(g, 1, INK.gold, [x * 1.07, 0.06, z * 1.07], { scale: [0.19, 0.06, 0.19] });
  }
  string(g, INK.grey, 0.03).set([[-0.3, 1.95, 0], [-0.45, 2.45, 0]]);
  bead(g, 1, INK.white, [-0.47, 2.48, 0.05], { scale: [0.2, 0.2, 0.06] });
  return g;
}

/** The mirror panel: a hundred glass corners in a tray. Faces +z, leaning back. */
export function mirrors(parent, at, scale = 1, lean = -0.45) {
  const g = group(parent, at, scale),
    tray = group(g, [0, 0.95, 0], 1, [lean, 0, 0]);
  add(tray, box3(1.9, 1.9, 0.2), '#8f93a3', { size: 0.6 });
  const rims = beads(tray, 100, INK.dark), glass = beads(tray, 100, '#bfeaf5', { gloss: 1 });
  for (let i = 0; i < 100; i++) {
    const x = ((i % 10) - 4.5) * 0.18, y = (Math.floor(i / 10) - 4.5) * 0.18;
    rims.set(i, x, y, 0.1, [0.082, 0.082, 0.035]);
    glass.set(i, x, y, 0.125, [0.06, 0.06, 0.04]);
  }
  rims.done(), glass.done();
  for (const s of [-1, 1]) string(g, INK.dark, 0.06).set([[s * 0.7, 0.75, -0.1], [s * 0.8, 0.02, -0.55]]), string(g, INK.dark, 0.06).set([[s * 0.75, 0.3, 0.32], [s * 0.8, 0.03, 0.4]]);
  return { g, tray };
}
