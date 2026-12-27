// The channel's characters. A pose is a set of numbers, so any pose can turn into any other.
import { Buf, clamp, mix, TAU, W, H } from './pixel.js';

const K = '#1a1233';
// angles from straight down, forward is positive; knee and elbow bend from there. u units: the hero is 21 tall
export const STAND = { x: 67, y: 150, k: 2, lean: 0, f: 1, a1: [0.25, 0.35], a2: [-0.3, 0.3], l1: [0.12, 0], l2: [-0.18, 0], sq: 1, tilt: 0, reach: 1, eye: 'open', look: 0, down: 0, mouth: 0 };
export function run(t, rate = 2.6) {
  const p = t * rate * TAU,
    leg = (q) => [0.95 * Math.sin(q), -0.25 - 1.0 * Math.max(0, Math.cos(q))],
    arm = (q) => [0.95 * Math.sin(q), 1.2];
  return { l1: leg(p), l2: leg(p + Math.PI), a1: arm(p + Math.PI), a2: arm(p), lean: 0.2, hop: Math.abs(Math.cos(p)) * 1.2 };
}
export const LEAP = { l1: [1.15, -0.5], l2: [-0.85, -0.6], a1: [1.75, 0.35], a2: [-1.3, -0.6], lean: 0.12, mouth: 1 };
export const DROP = { l1: [0.5, -0.9], l2: [-0.3, -0.7], a1: [2.1, 0.1], a2: [-2.1, -0.1], lean: -0.05, mouth: 1 };
export const CHEER = { l1: [0.25, 0], l2: [-0.25, 0], a1: [2.15, 0.2], a2: [-2.15, -0.2], eye: 'happy', mouth: 1 };
export function blend(a, b, u) {
  const o = { ...a, ...b };
  for (const k in o) {
    const p = a[k] ?? b[k],
      q = b[k] ?? a[k];
    if (typeof q === 'number') o[k] = k === 'f' ? (u < 0.5 ? p : q) : mix(p, q, u);
    else if (Array.isArray(q)) o[k] = q.map((v, i) => mix(p[i], v, u));
    else o[k] = u < 0.5 ? p : q;
  }
  return o;
}

const T = new Buf();
export function hero(b, pose, t = 0, one) {
  const p = { ...STAND, ...pose },
    { k, f } = p;
  if (k < 0.2 || p.x < -40 || p.x > W + 40) return;
  T.clear();
  const kx = k * f * (2 - p.sq),
    ky = k * p.sq,
    X = (u) => p.x + u * kx,
    Y = (v) => p.y - (p.hop || 0) * k + v * ky,
    e = k > 3 ? 2 : 1;
  const part = (list, r, c, r2 = r) => {
    for (const [a, q] of list) T.limb(X(a[0]), Y(a[1]), X(q[0]), Y(q[1]), r * k + e, r2 * k + e, K);
    for (const [a, q] of list) T.limb(X(a[0]), Y(a[1]), X(q[0]), Y(q[1]), r * k, r2 * k, c);
  };
  const bend = (o, l, [a, q]) => {
    const m = [o[0] + Math.sin(a) * l, o[1] + Math.cos(a) * l];
    return [o, m, [m[0] + Math.sin(a + q) * l, m[1] + Math.cos(a + q) * l]];
  };
  const hip = [0, -7.2],
    sh = [Math.sin(p.lean) * 5.4, -12.2],
    head = [sh[0] + 0.6 + p.lean * 1.4, -16.4 - (p.up || 0)];
  const leg = (at, dim) => {
    const [o, m, q] = bend(at, 3, p[dim ? 'l2' : 'l1']);
    part([[o, m], [m, q]], 1.15, dim ? '#b8421f' : '#d9562a');
    part([[[q[0] - 0.5, q[1] + 0.35], [q[0] + 1.3, q[1] + 0.45]]], 1.05, dim ? '#1fae9c' : '#35e0c8');
  };
  const arm = (at, dim) => {
    const [o, m, q] = bend(at, 2.7 * p.reach, p[dim ? 'a2' : 'a1']);
    part([[o, m], [m, q]], 0.95, dim ? '#d9562a' : '#ff8a3c');
    part([[q, q]], 1.35, '#fff6e0');
  };
  arm([sh[0] - 1, sh[1] + 0.6], true);
  leg([-0.9, hip[1]], true);
  leg([0.9, hip[1]], false);
  part([[[hip[0], hip[1] - 0.2], [sh[0], sh[1] + 1]]], 2.5, '#ff8a3c');
  T.limb(X(hip[0] - 1.4), Y(hip[1] + 0.5), X(hip[0] + 1.4), Y(hip[1] + 0.5), 1.5 * k, 1.5 * k, '#d9562a');
  T.rect(X(0.2) - k * 0.6, Y(-9.4), k * 1.2, k * 1.2, '#fff6e0');
  const raised = p.a1[0] > 1.6;
  if (raised) arm([sh[0] + 1.2, sh[1] + 0.8], false);
  // head: cap, band, hair, face
  const R = 5,
    hx = X(head[0]),
    hy = Y(head[1]);
  const wag = Math.sin(t * 11) * 0.9;
  for (const s of [0, 1]) {
    T.limb(hx - R * 0.8 * kx, hy - 0.6 * ky, hx - (R + 3.2) * kx, hy + (s * 1.8 - 0.4 + wag * (s ? 1 : 0.6)) * ky, 0.8 * k + e, 0.55 * k + e, K);
  }
  for (const s of [0, 1]) T.limb(hx - R * 0.8 * kx, hy - 0.6 * ky, hx - (R + 3.2) * kx, hy + (s * 1.8 - 0.4 + wag * (s ? 1 : 0.6)) * ky, 0.8 * k, 0.55 * k, '#1fae9c');
  T.oval(hx, hy, R * k * (2 - p.sq) + e, R * ky + e, K);
  const zone = (x, y) => {
    const u = (x - hx) / kx,
      v = (y - hy) / ky + u * p.tilt;
    return [u, v, u * u + v * v <= R * R];
  };
  const box = [hx - R * k * 1.3, hy - R * k * 1.3, hx + R * k * 1.3, hy + R * k * 1.3];
  const paint = (c, test) => T.fill(...box, c, (x, y) => {
    const [u, v, on] = zone(x, y);
    return on && test(u, v);
  });
  paint('#f2b48a', () => true);
  paint('#c9764f', (u, v) => v > 3.7 || (u < -1.6 && v > 3));
  paint('#5b2a1e', (u, v) => u < -2 && v < 3 - (u + 2) * -0.5);
  if (k > 1.6) {
    paint('#f2b48a', (u, v) => Math.hypot(u + 1.7, v - 1.7) < 1.15);
    paint('#c9764f', (u, v) => Math.hypot(u + 1.6, v - 1.8) < 0.55);
  }
  paint('#3f2a7d', (u, v) => v < -0.9);
  paint('#5d44a8', (u, v) => ((u + 1.2) / 1.9) ** 2 + ((v + 3.1) / 0.9) ** 2 < 1);
  paint('#35e0c8', (u, v) => v >= -1.4 && v < 0.1);
  if (k > 3) paint('#7ff2e0', (u, v) => v >= -1.4 && v < -1);
  const lookx = p.look * 0.45,
    looky = p.down * 0.55;
  for (const [u, s] of [[1, 0.82], [3.3, 0.72]]) {
    const big = p.eye === 'wide' ? 1.3 : 1,
      open = p.eye === 'shut' ? 0 : (p.open ?? 1);
    if (p.eye === 'happy') {
      paint(K, (a, v) => Math.abs(a - u) < 1 && Math.abs(v - 1.6 - Math.abs(a - u) * 0.9) < 0.42);
      continue;
    }
    const half = 1.25 * big * open;
    if (half > 0.25) {
      paint('#fff6e0', (a, v) => Math.abs(a - u) < 0.95 * s * big && Math.abs(v - 1.6) < half * 0.9);
      paint(K, (a, v) => Math.abs(a - u - 0.35 - lookx) < 0.52 * s && Math.abs(v - 1.7 - looky) < Math.min(half, 0.85));
      if (k > 3) paint('#ffffff', (a, v) => Math.abs(a - u - 0.55 - lookx) < 0.18 && Math.abs(v - 1.3 - looky) < Math.min(half * 0.5, 0.22));
      if (open < 0.98 || k > 3) paint('#c9764f', (a, v) => Math.abs(a - u) < 1.15 && v > 0.1 && v < 1.6 - half && v > 1.6 - half - 0.35 - (1 - open) * 1.2);
    } else paint(K, (a, v) => Math.abs(a - u) < 1.05 && Math.abs(v - 2.1) < 0.24);
  }
  if (p.mouth > 0.4) paint('#7a1f2e', (u, v) => Math.hypot((u - 2) / 1.1, (v - 3.7) / 0.7) < 1);
  else if (k > 1.6) paint('#8d4a34', (u, v) => Math.abs(v - 3.75) < 0.25 && u > 1 && u < 2.9);
  if (!raised) arm([sh[0] + 1.2, sh[1] + 0.8], false);
  b.put(T, 0, 0, one);
}

/** Our coyote: four legs, a red scarf. air: legs find no ground. look: -1 ahead, 0 at you, 1 down. */
export function coyote(b, { x, y, k = 2, pace = 0, stretch = 1, look = -1, ear = 0, wide = 0, sit = 0 }) {
  T.clear();
  const X = (u) => x + u * k * stretch,
    Y = (v) => y + (v * k) / stretch,
    e = 1,
    B = '#d98a4a',
    D = '#a85a35',
    L = '#ffe0b0';
  const part = (a, q, r, c, r2 = r) => {
    T.limb(X(a[0]), Y(a[1]), X(q[0]), Y(q[1]), r * k + e, r2 * k + e, K);
    T.limb(X(a[0]), Y(a[1]), X(q[0]), Y(q[1]), r * k, r2 * k, c);
  };
  const leg = (u, q, c) => {
    const s = Math.sin(pace * TAU + q),
      l = Math.max(0, Math.cos(pace * TAU + q)),
      m = [u + s * 2.6, -4 - l * 0.8],
      z = [m[0] + s * 1.4 - l * 1.6, -0.6 - l * 1.6];
    part([u, -7], m, 1.2, c, 0.9);
    part(m, z, 0.85, c);
    part(z, [z[0] + 0.9, z[1] + 0.1], 0.75, L);
  };
  const hop = Math.sin(pace * TAU * 2) * 0.4;
  leg(-5, 0.6, D);
  leg(4, 3.6, D);
  const sway = Math.sin(pace * TAU) * 1.2;
  part([-6, -9 + hop], [-12, -10.5 + sway], 1.3, B, 2.3);
  part([-12, -10.5 + sway], [-14.6, -10 + sway], 1.9, L, 0.7);
  part([-4.6, -8.6 + hop], [4, -8.8 - hop], 2.9, B, 3.1);
  T.limb(X(-3.6), Y(-6.8), X(4.4), Y(-6.8), 1.1 * k, 1.2 * k, L);
  leg(-4, 0, B);
  leg(5, 3.1, B);
  part([5, -10 - hop], [8, -13.6 + (look > 0.5 ? 1 : 0)], 1.9, B, 1.9);
  const hx = 9,
    hy = -15 + (look > 0.5 ? 1.2 : 0),
    front = look === 0;
  for (const u of front ? [-2.2, 2.2] : [-1.8, 0.4]) {
    T.poly([[X(hx + u - 1.9), Y(hy - 1)], [X(hx + u + 0.2 - ear), Y(hy - 7)], [X(hx + u + 1.9), Y(hy - 1)]], K);
    T.poly([[X(hx + u - 1.2), Y(hy - 1)], [X(hx + u + 0.1 - ear), Y(hy - 5.6)], [X(hx + u + 1.2), Y(hy - 1)]], D);
  }
  part([hx, hy], [hx, hy], 3, B);
  const n = front ? [hx + 0.2, hy + 2] : look > 0.5 ? [hx + 3.8, hy + 3.2] : [hx + 5, hy + 1];
  part([hx + (front ? 0 : 1.6), hy + 0.9], n, 1.6, L, 1);
  T.oval(X(n[0] + (front ? 0 : 0.7)), Y(n[1] - 0.4), 0.95 * k, 0.8 * k, K);
  const r = 0.95 + 0.5 * wide;
  for (const u of front ? [-1.4, 1.4] : [0.2, 1.9]) {
    T.oval(X(hx + u), Y(hy - 0.9), r * k, r * 1.15 * k, '#fff6e0');
    T.oval(X(hx + u + (front ? 0 : 0.3)), Y(hy - 0.9 + (look > 0.5 ? 0.5 : 0)), 0.5 * k, 0.55 * k, K);
  }
  part([4.6, -11.6], [7.8, -10.6], 1.05, '#e8364f');
  T.poly([[X(5.4), Y(-10)], [X(8.6), Y(-10)], [X(6.8 - Math.sin(pace * TAU) * 0.6), Y(-6.4)]], '#e8364f');
  b.put(T);
}

export function beetle(b, x, y, t, k = 1) {
  T.clear();
  const o = (u, v, rx, ry, c, e = 1) => {
    T.oval(x + u * k, y + v * k, rx * k + e, ry * k + e, K);
    T.oval(x + u * k, y + v * k, rx * k, ry * k, c);
  };
  for (const [i, u] of [-16, -2, 12].entries())
    for (const q of [0, 1]) {
      const s = Math.sin(t * 13 + i * 2 + q * 3) * 4,
        lift = Math.max(0, Math.cos(t * 13 + i * 2 + q * 3)) * 3;
      const a = [x + (u + 2 * q) * k, y - 7 * k],
        m = [x + (u + s * 0.6 + (q ? 6 : -4)) * k, y - (9 + lift) * k],
        z = [x + (u + s + (q ? 9 : -6)) * k, y - lift * k];
      for (const [r, c] of [[2.2, K], [1.1, q ? '#3b2a66' : '#6a4aa8']]) {
        T.limb(...a, ...m, r * k, r * k, c);
        T.limb(...m, ...z, r * k, r * k * 0.8, c);
      }
    }
  for (const s of [0, 1]) for (const [r, c] of [[1.7, K], [0.8, '#8df06a']]) T.limb(x - 24 * k, y - 20 * k, x - (36 + s * 3) * k, y - (32 - s * 7 + Math.sin(t * 9 + s) * 3) * k, r * k, r * k, c);
  o(-23, -14, 9, 8.5, '#6a4aa8');
  o(2, -18, 23, 15, '#2fbf71');
  T.fill(x - 24 * k, y - 34 * k, x + 28 * k, y, '#8df06a', (i, j) => ((i - x - 2 * k) / (23 * k)) ** 2 + ((j - y + 18 * k) / (15 * k)) ** 2 <= 1 && ((i - x - 6 * k) / (23 * k)) ** 2 + ((j - y + 13 * k) / (15 * k)) ** 2 > 1);
  for (const [u, v, r] of [[-8, -23, 3], [6, -26, 3.4], [16, -18, 3], [-3, -13, 2.6], [9, -11, 2.8]]) T.oval(x + u * k, y + v * k, r * k, r * k, '#1a7a4a');
  T.limb(x - 20 * k, y - 20 * k, x + 24 * k, y - 21 * k, 0.6 * k, 0.6 * k, '#14532f');
  for (const u of [-28, -21]) {
    T.oval(x + u * k, y - 16 * k, 3.4 * k, 3.8 * k, '#fff6e0');
    T.oval(x + (u - 1) * k, y - 15.4 * k, 1.5 * k, 1.8 * k, K);
  }
  T.limb(x - 28 * k, y - 9.5 * k, x - 21 * k, y - 9 * k, 0.8 * k, 0.8 * k, K);
  b.put(T);
}

/** A white glove, palm up, the size of a car next to the hero. */
export function palm(b, x, y, k = 1) {
  T.clear();
  const l = (a, r, c, e = 0) => T.limb(x + a[0] * k, y + a[1] * k, x + a[2] * k, y + a[3] * k, r * k + e, r * k + e, c);
  const all = [[-14, 6, 14, 6, 8], [-20, 2, -26, -5, 4.4], [14, 1, 31, -1, 4], [14, 6, 33, 5, 4], [13, 11, 30, 11, 3.8]];
  l([-3, 10, -12, 150], 10, K, 2);
  for (const a of all) l(a, a[4], K, 2);
  l([-3, 14, -12, 150], 10, '#ff8a3c');
  l([-5, 16, 0, 18], 12, '#d9562a');
  for (const a of all) l(a, a[4], '#fff6e0');
  for (const a of all.slice(2)) l([a[0] + 4, a[1] + a[4] - 0.6, a[2], a[3] + a[4] - 0.6], 0.7, '#c9b8dc');
  b.put(T);
}
