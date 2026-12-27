// Shapes for the cube cloud. Every shape is a list of small cubes on a grid, only the visible skin.
import { feature } from 'topojson-client';

export const WHITE = [0.86, 0.84, 0.8],
  GREY = [0.42, 0.42, 0.43],
  DARK = [0.13, 0.14, 0.16];
export const ORANGE = [0.8, 0.27, 0.035],
  ICE = [0.5, 0.74, 0.88];
export const HOT = [1.55, 0.35, 0.03],
  COLD = [0.35, 0.95, 1.5],
  OFF = [0, 0, 0];

export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** at(x,y,z) returns nothing outside the shape, else {c: colour, g: glow, part}. */
export function voxels(at, [x0, y0, z0, x1, y1, z1], step) {
  const nx = Math.ceil((x1 - x0) / step) + 2,
    ny = Math.ceil((y1 - y0) / step) + 2,
    nz = Math.ceil((z1 - z0) / step) + 2;
  const grid = new Array(nx * ny * nz),
    id = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 1; k < nz - 1; k++)
    for (let j = 1; j < ny - 1; j++)
      for (let i = 1; i < nx - 1; i++) grid[id(i, j, k)] = at(x0 + (i - 0.5) * step, y0 + (j - 0.5) * step, z0 + (k - 0.5) * step) || undefined;
  const out = [];
  for (let k = 1; k < nz - 1; k++)
    for (let j = 1; j < ny - 1; j++)
      for (let i = 1; i < nx - 1; i++) {
        const v = grid[id(i, j, k)];
        if (!v) continue;
        if (
          grid[id(i - 1, j, k)] &&
          grid[id(i + 1, j, k)] &&
          grid[id(i, j - 1, k)] &&
          grid[id(i, j + 1, k)] &&
          grid[id(i, j, k - 1)] &&
          grid[id(i, j, k + 1)]
        )
          continue;
        let near = 0,
          all = 0;
        for (let c = -2; c <= 2; c++)
          for (let b = -2; b <= 2; b++)
            for (let a = -2; a <= 2; a++) {
              const I = i + a,
                J = j + b,
                K = k + c;
              if (I < 0 || J < 0 || K < 0 || I >= nx || J >= ny || K >= nz) {
                all++;
                continue;
              }
              all++;
              if (grid[id(I, J, K)]) near++;
            }
        // a flat face has about half its neighbourhood filled; more than that is a corner in shadow
        const ao = Math.max(0.28, Math.min(1.08, 1.5 - (1.0 * near) / all));
        out.push({
          x: x0 + (i - 0.5) * step,
          y: y0 + (j - 0.5) * step,
          z: z0 + (k - 0.5) * step,
          s: step,
          ao,
          c: v.c || WHITE,
          g: v.g || OFF,
          part: v.part || 0,
        });
      }
  return out;
}

export function join(...lists) {
  return lists.flat();
}
export function move(list, dx, dy, dz, k = 1) {
  return list.map((v) => ({ ...v, x: v.x * k + dx, y: v.y * k + dy, z: v.z * k + dz, s: v.s * k }));
}

const box = (x, y, z, a, b) => x > a[0] && x < b[0] && y > a[1] && y < b[1] && z > a[2] && z < b[2];

/** Test for text drawn in the house font: returns hit(u, v) with u, v in units of the text height. */
export function textMask(text, font = '800 200px InterDisplay') {
  const c = document.createElement('canvas'),
    g = c.getContext('2d', { willReadFrequently: true });
  g.font = font;
  const w = Math.ceil(g.measureText(text).width) + 20,
    h = 240;
  c.width = w;
  c.height = h;
  g.font = font;
  g.textBaseline = 'alphabetic';
  g.fillStyle = '#fff';
  g.fillText(text, 10, 195);
  const d = g.getImageData(0, 0, w, h).data,
    cap = 145; // cap height of Inter at 200 px
  const hit = (u, v) => {
    const px = Math.round(10 + u * cap),
      py = Math.round(195 - v * cap);
    return px >= 0 && py >= 0 && px < w && py < h && d[(py * w + px) * 4 + 3] > 128;
  };
  hit.width = (w - 20) / cap;
  return hit;
}

/** The generic picture sign: frame, two hills, a sun. */
export function photo(step, { w = 2.3, h = 1.75 } = {}) {
  const W = w / 2,
    H = h / 2;
  return voxels(
    (x, y, z) => {
      const r = 0.16,
        ax = Math.max(0, Math.abs(x) - (W - r)),
        ay = Math.max(0, Math.abs(y) - (H - r));
      if (ax * ax + ay * ay > r * r) return;
      const frame = Math.abs(x) > W - 0.13 || Math.abs(y) > H - 0.13;
      if (frame) return z > -0.12 && z < 0.13 && { c: WHITE };
      const sun = Math.hypot(x - W * 0.42, y - H * 0.38);
      if (sun < 0.235) return z > -0.1 && z < 0.17 && { c: ORANGE, g: [1.1, 0.3, 0.03] };
      const hill1 = -0.02 + 0.52 - Math.abs(x + W * 0.32) * 0.95,
        hill2 = -0.28 + 0.42 - Math.abs(x - W * 0.45) * 0.85;
      if (y < hill1 - 0.0) return z > -0.1 && z < 0.1 && { c: WHITE };
      if (y < hill2) return z > -0.1 && z < 0.03 && { c: [0.62, 0.61, 0.6] };
      return z > -0.1 && z < -0.05 && { c: DARK };
    },
    [-W, -H, -0.2, W, H, 0.2],
    step,
  );
}

/** The mill: machine hall with a saw-tooth roof, a tall block and a chimney. The front looks to +z. */
export function mill(step) {
  const win = (x, y, x0, pitch, y0, rows, rowPitch) => {
    const a = (((x - x0) % pitch) + pitch) % pitch,
      r = Math.floor((y - y0) / rowPitch),
      b = y - y0 - r * rowPitch;
    return r >= 0 && r < rows && a > pitch * 0.28 && a < pitch * 0.74 && b > rowPitch * 0.28 && b < rowPitch * 0.8;
  };
  return voxels(
    (x, y, z) => {
      if (y < 0) return;
      const r = Math.hypot(x + 0.78, z + 0.34),
        rr = 0.17 - 0.018 * y;
      if (y < 3.35 && r < rr && (y < 3.28 || r > rr - 0.07))
        return y > 2.86 && y < 3.06 ? { c: ORANGE, g: [0.45, 0.12, 0.01] } : { c: y > 2.4 ? [0.72, 0.7, 0.68] : WHITE };
      if (box(x, y, z, [-1.32, 0, -0.62], [0.42, 2, 0.6])) {
        const t = ((x + 1.32) % 0.58) / 0.58,
          roof = 0.92 + 0.36 * (1 - t);
        if (y >= roof) return;
        if (y > 0.9 && t < 0.14 && z < 0.52) return { c: DARK, g: [0.42, 0.12, 0.01] };
        if (z > 0.52 && win(x, y, -1.32, 0.29, 0.16, 1, 0.62)) return { c: ORANGE, g: HOT };
        return { c: y < 0.08 ? GREY : WHITE };
      }
      if (box(x, y, z, [0.42, 0, -0.7], [1.24, 2.42, 0.72])) {
        if (z > 0.64 && win(x, y, 0.45, 0.26, 0.26, 5, 0.41)) return { c: ORANGE, g: HOT };
        if (x > 1.16 && win(z, y, -0.66, 0.27, 0.26, 5, 0.41)) return { c: ORANGE, g: HOT };
        return { c: y > 2.34 ? GREY : WHITE };
      }
    },
    [-1.4, 0, -0.8, 1.3, 3.4, 0.8],
    step,
  );
}

/** Finland from Natural Earth, standing up, with a mark at Hamina (60.57 N, 27.20 E). */
export function finland(world, step, height = 3.1) {
  const f = feature(world, world.objects.countries).features.find((q) => q.properties.name === 'Finland');
  const k = Math.cos((65 * Math.PI) / 180),
    polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  const proj = ([lon, lat]) => [lon * k, lat],
    big = polys
      .map((p) => p[0].map(proj))
      .sort((a, b) => b.length - a.length)
      .slice(0, 12);
  const main = big[0],
    ys = main.map((p) => p[1]),
    xs = main.map((p) => p[0]);
  const y0 = Math.min(...ys),
    s = height / (Math.max(...ys) - y0),
    cx = (Math.min(...xs) + Math.max(...xs)) / 2;
  const rings = big.map((r) => r.map(([x, y]) => [(x - cx) * s, (y - y0) * s]));
  const inside = (x, y, r) => {
    let c = false;
    for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
      const [a, b] = r[i],
        [e, d] = r[j];
      if (b > y !== d > y && x < ((e - a) * (y - b)) / (d - b) + a) c = !c;
    }
    return c;
  };
  const [hx, hy] = [(27.2 * k - cx) * s, (60.62 - y0) * s];
  const list = voxels(
    (x, y, z) => {
      const d = Math.hypot(x - hx, y - hy);
      if (d < 0.17) return z > -0.12 && z < 0.34 && { c: ORANGE, g: HOT };
      if (z > -0.12 && z < 0.1 && rings.some((r) => inside(x, y, r))) return { c: d < 0.34 ? [0.6, 0.42, 0.3] : WHITE };
    },
    [-1.6, 0, -0.15, 1.6, height, 0.36],
    step,
  );
  list.mark = [hx, hy];
  return list;
}

/** Letters standing out of a slab. */
export function slab(text, step, { w = 2.9, h = 1.9, size = 1.0, sub = '', depth = 0.3 } = {}) {
  const m = textMask(text),
    s = sub && textMask(sub),
    S = size,
    half = (m.width * S) / 2,
    SS = 0.36,
    halfs = s ? (s.width * SS) / 2 : 0;
  const base = s ? 0.14 : -S / 2;
  return voxels(
    (x, y, z) => {
      if (m((x + half) / S, (y - base) / S))
        return z > -0.1 && z < depth && { c: ORANGE, g: z > depth - step * 1.2 ? [0.34, 0.085, 0.006] : [0.12, 0.03, 0] };
      if (s && s((x + halfs) / SS, (y + 0.62) / SS)) return z > -0.1 && z < depth * 0.7 && { c: WHITE };
      if (Math.abs(x) < w / 2 && Math.abs(y) < h / 2) return z > -0.1 && z < 0 && { c: [0.34, 0.34, 0.35] };
    },
    [-w / 2 - 0.1, -h / 2 - 0.1, -0.12, w / 2 + 0.1, h / 2 + 0.1, depth + 0.02],
    step,
  );
}

/** A corridor between two walls of server cabinets, running away from the camera. part 9 = lights, 10 = ceiling lamps. */
export function aisle(step, { half = 0.78, near = 0.6, far = -9.2, h = 2.25, w = 0.62 } = {}) {
  const r = rng(77),
    lit = Array.from({ length: 997 }, () => r()),
    out = [];
  for (const side of [-1, 1])
    out.push(
      voxels(
        (X, y, z) => {
          const a = X * side - half; // 0 at the doors, growing into the cabinet
          if (a < 0 || y < 0 || y > h || z > near || z < far) return;
          if (a > 0.16 && z < near - 0.08 && y < h - 0.1) return;
          const n = Math.floor((near - z) / w),
            f = near - z - n * w;
          if (f < 0.05 || f > w - 0.05 || y > h - 0.08 || y < 0.09) return { c: [0.66, 0.66, 0.67] };
          if (a > step * 1.05) return z > near - 0.1 ? { c: [0.5, 0.5, 0.52] } : { c: [0.05, 0.05, 0.06] };
          const row = Math.floor((y - 0.09) / 0.135),
            v = y - 0.09 - row * 0.135;
          if (v < 0.04) return { c: [0.045, 0.05, 0.06] };
          const l = lit[(row * 31 + n * 57 + Math.floor(f / step) * 7 + (side > 0 ? 311 : 0)) % 997];
          if (f > 0.11 && f < 0.4 && v > 0.05 && v < 0.05 + step * 1.02 && l > 0.22 && Math.floor(f / step) % 2 === 0)
            return { c: ORANGE, g: HOT, part: 9 };
          return { c: [0.25, 0.26, 0.28] };
        },
        side > 0 ? [half, 0, far, half + 0.5, h, near] : [-half - 0.5, 0, far, -half, h, near],
        step,
      ),
    );
  for (let z = near - 1.0; z > far; z -= 1.5)
    out.push(
      voxels(
        (x, y, Z) => Math.abs(x) < 0.34 && Math.abs(Z - z) < 0.1 && y > h + 0.35 && y < h + 0.42 && { c: WHITE, g: [0.95, 1.12, 1.25], part: 10 },
        [-0.36, h + 0.34, z - 0.12, 0.36, h + 0.44, z + 0.12],
        step,
      ),
    );
  return out.flat();
}

/** A tunnel bored along z, open towards the camera, with room for water in its lower half. */
export function tunnel(step, { r = 1.25, len = 5.5, front = 1.2 } = {}) {
  const wall = voxels(
    (x, y, z) => {
      const a = Math.hypot(x, y - r);
      if (a > r + 0.16 || a < r) return;
      const rib = ((z % 0.62) + 0.62) % 0.62 < 0.13;
      if (a < r + 0.07 || rib || z > front - 0.16)
        return { c: z > front - 0.16 ? WHITE : rib ? [0.74, 0.72, 0.69] : [0.4, 0.4, 0.41], g: rib && y > r * 1.72 && Math.abs(x) < 0.3 ? HOT : OFF };
    },
    [-r - 0.2, -0.18, front - len, r + 0.2, 2 * r + 0.2, front],
    step,
  );
  return wall;
}

/** Flat sheet of cubes that the scene moves as water. */
export function sheet(step, [x0, x1], [z0, z1], y, part, halfWidth) {
  const out = [];
  for (let x = x0; x <= x1; x += step)
    for (let z = z0; z <= z1; z += step) if (!halfWidth || Math.abs(x) < halfWidth) out.push({ x, y, z, s: step, ao: 1, c: ICE, g: OFF, part });
  return out;
}

export function cloud(step) {
  const b = [
    [-0.95, 0.42, 0, 0.42],
    [-0.45, 0.78, 0.05, 0.56],
    [0.18, 0.98, -0.04, 0.68],
    [0.78, 0.62, 0.04, 0.52],
    [1.18, 0.36, 0, 0.36],
    [0, 0.4, 0.12, 0.52],
    [-0.55, 0.34, 0.1, 0.42],
    [0.6, 0.36, 0.12, 0.46],
  ];
  return voxels(
    (x, y, z) => y > 0 && b.some(([a, c, d, r]) => (x - a) ** 2 + (y - c) ** 2 + ((z - d) * 1.15) ** 2 < r * r) && { c: WHITE },
    [-1.6, 0, -0.8, 1.7, 1.8, 0.8],
    step,
  );
}

export function bin(step) {
  return voxels(
    (x, y, z) => {
      if (y < 0 || y > 1.75) return;
      const r = 0.68,
        d = Math.hypot(x, z);
      if (y > 1.58) return d < r + 0.1 && d > r - 0.1 && { c: WHITE };
      if (d > r || d < r - 0.09) return d < r && y < 0.09 && { c: GREY };
      const slot = Math.abs((((((Math.atan2(z, x) / Math.PI) * 7) % 1) + 1) % 1) - 0.5);
      if (slot < 0.13 && y > 0.24 && y < 1.36) return { c: DARK };
      return { c: WHITE };
    },
    [-1, 0, -1, 1, 1.8, 1],
    step,
  );
}

/** A technician in a winter hat, 1.78 tall. Parts: 1 body, 2 head, 3/4 arms, 5/6 legs. */
export function person(step) {
  const skin = [0.9, 0.6, 0.44],
    shirt = [0.8, 0.79, 0.76],
    vest = ORANGE,
    jeans = [0.2, 0.26, 0.36],
    hat = [0.24, 0.44, 0.56],
    shoe = [0.62, 0.62, 0.62];
  const body = voxels(
    (x, y, z) => {
      if (y > 1.33 && y < 1.42 && Math.hypot(x, z) < 0.075) return { c: skin, part: 1 };
      if (!(y > 0.76 && y < 1.36)) return;
      const w = 0.185 + (0.045 * (y - 0.76)) / 0.6;
      if ((x / w) ** 4 + (z / 0.135) ** 4 > 1) return;
      const strip = Math.abs(y - 0.98) < 0.035 || (Math.abs(Math.abs(x) - 0.11) < 0.028 && y > 0.98);
      return y < 0.82 ? { c: jeans, part: 1 } : { c: strip ? [0.95, 0.93, 0.88] : vest, g: strip ? [0.2, 0.2, 0.18] : [0.05, 0.012, 0], part: 1 };
    },
    [-0.3, 0.74, -0.2, 0.3, 1.44, 0.2],
    step,
  );
  const head = voxels(
    (x, y, z) => {
      const Y = y - 1.56,
        q = (Math.abs(x) / 0.175) ** 3 + (Math.abs(Y) / 0.185) ** 3 + (Math.abs(z) / 0.165) ** 3;
      if (Math.hypot(x, y - 1.8, z) < 0.062) return { c: [0.92, 0.92, 0.9], part: 2 };
      if (Y > 0.045 && (Math.abs(x) / 0.195) ** 3 + (Math.abs(Y) / 0.2) ** 3 + (Math.abs(z) / 0.185) ** 3 < 1)
        return { c: Y < 0.095 ? [0.9, 0.9, 0.88] : hat, part: 2 };
      if (q > 1) return;
      if (z > 0.115 && Math.abs(Y + 0.005) < 0.026 && Math.abs(Math.abs(x) - 0.068) < 0.021) return { c: [0.02, 0.02, 0.025], part: 2 };
      if (z > 0.115 && Math.abs(Y + 0.098 - 3.2 * x * x) < 0.014 && Math.abs(x) < 0.062) return { c: [0.45, 0.16, 0.12], part: 2 };
      return { c: skin, g: [0.035, 0.018, 0.01], part: 2 };
    },
    [-0.21, 1.36, -0.21, 0.21, 1.88, 0.21],
    step,
  );
  const cap = (x, y, z, y0, y1, r) => (x / r) ** 2 + ((y - Math.max(y0 + r, Math.min(y1 - r, y))) / r) ** 2 + (z / r) ** 2 < 1;
  const limb = (sx, y0, y1, r, part, col, end, endc) =>
    voxels((x, y, z) => cap(x - sx, y, z, y0, y1, r) && { c: y < end ? endc : col, part }, [sx - r, y0, -r, sx + r, y1, r], step);
  const shoes = (s) =>
    voxels(
      (x, y, z) => box(x, y, z, [s - 0.075, 0, -0.085], [s + 0.075, 0.085, 0.18]) && { c: shoe, part: s < 0 ? 5 : 6 },
      [s - 0.08, 0, -0.1, s + 0.08, 0.09, 0.19],
      step,
    );
  return join(
    body,
    head,
    limb(-0.272, 0.76, 1.35, 0.068, 3, shirt, 0.9, skin),
    limb(0.272, 0.76, 1.35, 0.068, 4, shirt, 0.9, skin),
    limb(-0.1, 0.04, 0.84, 0.086, 5, jeans, 0, jeans),
    limb(0.1, 0.04, 0.84, 0.086, 6, jeans, 0, jeans),
    shoes(-0.1),
    shoes(0.1),
  );
}

/** A 3.5 inch drive: metal case, a label and one lit edge. */
export function drive(step, part) {
  return voxels(
    (x, y, z) => {
      if (Math.abs(x) > 0.15 || Math.abs(y) > 0.032 || Math.abs(z) > 0.105) return;
      if (z > 0.08 || x > 0.13) return { c: ORANGE, g: HOT, part };
      return { c: y > 0.015 && Math.abs(x + 0.02) < 0.08 && Math.abs(z) < 0.055 ? [0.92, 0.9, 0.86] : [0.48, 0.49, 0.51], part };
    },
    [-0.16, -0.04, -0.11, 0.16, 0.04, 0.11],
    step,
  );
}

// radius of a lava lamp at height y, for a lamp 3 units tall: two cones, the glass, the cap
const lampRadius = (y) =>
  y < 0.5 ? 0.6 - 0.56 * y : y < 0.95 ? 0.32 + 0.4 * (y - 0.5) : y < 2.62 ? 0.47 - 0.126 * (y - 0.95) : y < 3 ? 0.27 - 0.13 * (y - 2.62) : 0;

/** A lava lamp, 3 tall. part 11 is the glass; `blobs` as the scene's `lamp` lights the wax that moves behind it. */
export function lavaLamp(step) {
  return voxels(
    (x, y, z) => {
      const r = lampRadius(y),
        d = Math.hypot(x, z);
      if (y < 0 || d > r) return;
      if (y > 0.95 && y < 2.62) return { c: [0.16, 0.1, 0.08], g: HOT, part: 11 };
      return { c: Math.abs(y - 0.95) < 0.05 || y > 2.95 ? GREY : WHITE };
    },
    [-0.62, 0, -0.62, 0.62, 3, 0.62],
    step,
  );
}
/** How brightly the wax glows at a point of the glass: six blobs that rise and sink, never two alike. */
export const blobs = (x, y, z, t, part) => {
  if (part !== 11) return 1;
  let near = 0;
  for (let i = 0; i < 6; i++) {
    const h = 1.78 + 0.78 * Math.sin(t * (0.5 + 0.13 * i) + i * 2.1),
      a = i * 2.4 + t * 0.35,
      r = 0.2 + 0.07 * Math.sin(i * 1.7 + t * 0.8);
    near += (r * r) / ((x - 0.3 * Math.cos(a)) ** 2 + ((y - h) * 0.8) ** 2 + (z - 0.3 * Math.sin(a)) ** 2 + 0.004);
  }
  const pool = Math.max(0, 1 - (y - 0.95) / 0.28);
  return 0.05 + 0.95 * Math.min(1, Math.max(0, (near + pool - 0.85) * 5));
};

/** Shelves of small lamps, 99 of them. part 12 is their wax; `flicker` as the scene's `lamp` keeps each on its own
 *  rhythm. */
const SHELF = { cols: 9, rows: 11, w: 0.33, h: 0.38 };
export function lampWall(step) {
  const { cols, rows, w, h } = SHELF,
    W = (cols * w) / 2,
    tall = h - 2.4 * step;
  return voxels(
    (x, y, z) => {
      const row = Math.floor(y / h),
        v = y - row * h,
        u = (((x + W) % w) + w) % w;
      if (Math.abs(x) > W || row > rows || (row === rows && v > step * 1.1)) return;
      if (v < step * 1.1) return z > -0.16 && z < 0.16 && { c: GREY };
      if (z < -0.12) return z > -0.16 && { c: DARK };
      const k = (v - step) / tall;
      if (k > 1 || Math.hypot(u - w / 2, z) > Math.max(0.19 * lampRadius(k * 3), step * 0.75)) return;
      return k > 0.32 && k < 0.87 ? { c: ORANGE, g: HOT, part: 12 } : { c: WHITE };
    },
    [-W - step, 0, -0.18, W + step, rows * h + step * 1.2, 0.2],
    step,
  );
}
export const flicker = (x, y, z, t, part) => {
  if (part !== 12) return 1;
  const i = Math.floor(x / SHELF.w + SHELF.cols / 2) * 7 + Math.floor(y / SHELF.h) * 13;
  return 0.3 + 0.7 * Math.sin(t * (1.1 + (i % 5) * 0.27) + i + y * 9) ** 2;
};

/** A padlock. `open` lifts the shackle. */
export function padlock(step, open = 0) {
  return voxels(
    (x, y, z) => {
      const X = Math.max(0, Math.abs(x) - 0.62),
        Y = Math.max(0, Math.abs(y - 0.72) - 0.52);
      if (X * X + Y * Y < 0.04 && Math.abs(z) < 0.32) {
        const hole = Math.hypot(x, y - 0.86) < 0.17 || (Math.abs(x) < 0.075 && y > 0.42 && y < 0.86);
        if (hole && z > 0.18) return z < 0.25 && { c: DARK };
        return { c: ORANGE, g: [0.2, 0.05, 0.004] };
      }
      const s = y - 1.75 - open,
        d = s > 0 ? Math.hypot(Math.hypot(x, s) - 0.5, z) : Math.hypot(Math.abs(x) - 0.5, z);
      return y > 1.3 && d < 0.14 && { c: WHITE };
    },
    [-0.9, 0, -0.35, 0.9, 2.5 + open, 0.35],
    step,
  );
}

/** A door key standing on its teeth, 3 tall. */
export function key(step) {
  return voxels(
    (x, y, z) => {
      if (Math.abs(z) > 0.13) return;
      const d = Math.hypot(x, y - 2.35);
      if (d < 0.66) return d > 0.3 && { c: ORANGE, g: [0.25, 0.06, 0.005] };
      if (Math.abs(x) < 0.14 && y > 0 && y < 1.8) return { c: ORANGE, g: [0.25, 0.06, 0.005] };
      const tooth = (y > 0.08 && y < 0.36 && x < 0.62) || (y > 0.52 && y < 0.74 && x < 0.46) || (y > 0.9 && y < 1.14 && x < 0.56);
      return x > 0 && tooth && { c: ORANGE, g: [0.25, 0.06, 0.005] };
    },
    [-0.7, 0, -0.15, 0.7, 3.05, 0.15],
    step,
  );
}

/** The Golden Gate Bridge from the side, both towers in the picture. */
export function bridge(step) {
  const cable = (x) => (Math.abs(x) < 0.85 ? 0.98 + 1.55 * (x / 0.85) ** 2 : 2.53 - 1.75 * ((Math.abs(x) - 0.85) / 0.85));
  return voxels(
    (x, y, z) => {
      const side = Math.abs(Math.abs(z) - 0.26);
      const tower = Math.abs(Math.abs(x) - 0.85);
      if (tower < 0.1 && y > 0 && y < 2.62) {
        if (side < 0.075) return { c: ORANGE, g: [0.16, 0.04, 0.003] };
        return Math.abs(z) < 0.26 && [0.3, 1.25, 1.75, 2.2, 2.55].some((h) => Math.abs(y - h) < 0.07) && { c: ORANGE };
      }
      if (y > 0.72 && y < 0.86 && Math.abs(z) < 0.33) return { c: y > 0.8 && Math.abs(z) < 0.2 ? GREY : ORANGE };
      if (side > 0.05) return;
      const h = cable(x);
      if (Math.abs(y - h) < 0.055) return { c: ORANGE, g: [0.2, 0.05, 0.004] };
      return y > 0.8 && y < h && Math.abs(((x + 5) % 0.17) - 0.085) < 0.02 && { c: [0.75, 0.73, 0.7] };
    },
    [-1.72, 0, -0.4, 1.72, 2.7, 0.4],
    step,
  );
}

/** A computer screen on its stand with a line of text on it, part 13. */
export function monitor(text, step, size = 0.62) {
  const m = textMask(text),
    half = (m.width * size) / 2;
  return voxels(
    (x, y, z) => {
      if (y < 0.09) return Math.abs(x) < 0.55 && Math.abs(z) < 0.32 && { c: GREY };
      if (y < 0.62) return Math.abs(x) < 0.13 && z > -0.14 && z < 0.02 && { c: GREY };
      if (Math.abs(x) > 1.42 || y > 2.5) return;
      if (Math.abs(x) > 1.3 || y > 2.38 || y < 0.76) return z > -0.12 && z < 0.12 && { c: WHITE };
      if (m((x + half) / size, (y - 1.57 + size * 0.5) / size)) return z > -0.1 && z < 0.1 && { c: ORANGE, g: HOT, part: 13 };
      return z > -0.1 && z < 0.03 && { c: DARK };
    },
    [-1.45, 0, -0.34, 1.45, 2.55, 0.34],
    step,
  );
}

/** A camera on a tripod that looks along +x, 2.2 tall. */
export function camera(step) {
  return voxels(
    (x, y, z) => {
      if (box(x, y, z, [-0.55, 1.45, -0.3], [0.3, 2.05, 0.3])) return { c: y > 1.95 ? GREY : WHITE };
      if (box(x, y, z, [-0.3, 2.05, -0.12], [0.05, 2.2, 0.12])) return { c: GREY };
      const d = Math.hypot(y - 1.74, z);
      if (x >= 0.3 && x < 0.72 && d < 0.25) return { c: x > 0.62 ? (d < 0.17 ? DARK : ORANGE) : GREY, g: x > 0.62 && d >= 0.17 ? HOT : OFF };
      if (y < 1.45) {
        const s = (1.45 - y) * 0.36;
        for (const a of [0.4, 2.5, 4.5]) if (Math.hypot(x + 0.12 - s * Math.cos(a), z - s * Math.sin(a)) < 0.055) return { c: GREY };
      }
    },
    [-0.7, 0, -0.65, 0.75, 2.25, 0.65],
    step,
  );
}

/** A digging shovel standing on its blade, 3 tall. `part` lets the scene swing it. */
export function shovel(step, part = 0) {
  return voxels(
    (x, y, z) => {
      if (y > 2.72) {
        // the D grip
        const d = Math.hypot(x, y - 2.72);
        return y < 3.02 && d < 0.3 && d > 0.17 && Math.abs(z) < 0.075 && { c: ORANGE, g: [0.2, 0.05, 0.004], part };
      }
      if (y > 2.62) return Math.abs(x) < 0.3 && Math.abs(z) < 0.075 && { c: ORANGE, g: [0.2, 0.05, 0.004], part };
      if (y > 0.98) return Math.hypot(x, z) < (y < 1.3 ? 0.11 : 0.08) && { c: y < 1.3 ? GREY : [0.72, 0.52, 0.34], part };
      const w = y > 0.45 ? 0.43 : 0.43 * Math.sqrt(Math.max(0, 1 - ((0.45 - y) / 0.45) ** 2)),
        bend = 0.12 * (x / 0.43) ** 2; // the blade is hollow towards the viewer
      if (y < 0 || Math.abs(x) > w || z < bend - 0.09 || z > bend + 0.05) return;
      return { c: y < 0.16 ? [0.95, 0.94, 0.92] : Math.abs(x) < 0.05 && y > 0.5 ? GREY : WHITE, part };
    },
    [-0.46, 0, -0.14, 0.46, 3.05, 0.22],
    step,
  );
}

/** A heap of dug earth. */
export function heap(step, r = 1.0, h = 0.42) {
  return voxels(
    (x, y, z) => {
      const d = Math.hypot(x, z * 1.25) / r,
        lump = 0.09 * Math.sin(x * 9 + z * 5) * Math.sin(z * 11 - x * 4);
      return y > 0 && y < h * (1 - d * d) + lump * (1 - d) && { c: [0.27, 0.19, 0.14] };
    },
    [-r, 0, -r, r, h + 0.12, r],
    step,
  );
}

/** An old woman in a headscarf and a long skirt, 1.62 tall. Parts as in `person` (kit.walker moves both), no legs. */
export function granny(step) {
  const skin = [0.88, 0.62, 0.47],
    knit = [0.33, 0.42, 0.5],
    skirt = [0.2, 0.2, 0.25],
    scarf = ORANGE;
  const body = voxels(
    (x, y, z) => {
      if (y < 0.07) return Math.abs(Math.abs(x) - 0.1) < 0.07 && z > -0.08 && z < 0.2 && { c: [0.5, 0.45, 0.4], part: 1 };
      if (y < 0.76) {
        const r = 0.3 - 0.12 * (y / 0.76);
        const d = Math.hypot(x, z * 1.15);
        if (d > r) return;
        const apron = z > 0.05 && Math.abs(x) < 0.15 && y > 0.2;
        return { c: apron ? [0.82, 0.8, 0.75] : y < 0.13 ? GREY : skirt, part: 1 };
      }
      if (y > 1.24) return;
      const w = 0.2 - 0.03 * ((y - 0.76) / 0.48);
      if ((Math.abs(x) / w) ** 3 + (Math.abs(z) / 0.15) ** 3 > 1) return;
      return { c: Math.abs(x) < 0.02 && z > 0 ? WHITE : knit, part: 1 };
    },
    [-0.32, 0, -0.32, 0.32, 1.26, 0.32],
    step,
  );
  const head = voxels(
    (x, y, z) => {
      const Y = y - 1.42,
        face = (Math.abs(x) / 0.155) ** 3 + (Math.abs(Y) / 0.17) ** 3 + (Math.abs(z) / 0.16) ** 3 < 1,
        wrap = (Math.abs(x) / 0.195) ** 3 + (Math.abs(Y) / 0.205) ** 3 + (Math.abs(z + 0.02) / 0.19) ** 3 < 1;
      // the scarf leaves a wide opening for the face and ends in a knot under the chin
      const open = z > 0.03 && (Math.abs(x) / 0.15) ** 3 + (Math.abs(Y + 0.02) / 0.145) ** 3 < 1;
      if (z > 0.08 && z < 0.2 && Math.abs(Y + 0.21) < 0.04 && Math.abs(x) < 0.08) return { c: scarf, part: 2 };
      if (wrap && !open) return { c: scarf, g: [0.06, 0.015, 0], part: 2 };
      if (!face) return;
      const front = z > 0.1;
      if (front && Y > 0.075) return { c: [0.86, 0.86, 0.85], g: [0.06, 0.06, 0.06], part: 2 }; // grey hair
      if (front && Math.abs(Y - 0.02) < 0.022 && Math.abs(Math.abs(x) - 0.062) < 0.018) return { c: [0.02, 0.02, 0.025], part: 2 };
      if (front && Math.abs(Y + 0.088 - 3.2 * x * x) < 0.013 && Math.abs(x) < 0.055) return { c: [0.5, 0.18, 0.13], part: 2 };
      const cheek = front && Math.hypot(Math.abs(x) - 0.095, Y + 0.045) < 0.024;
      return { c: cheek ? [0.92, 0.45, 0.34] : skin, g: [0.1, 0.055, 0.032], part: 2 };
    },
    [-0.21, 1.16, -0.22, 0.21, 1.64, 0.21],
    step,
  );
  const arm = (sx, part) =>
    voxels(
      (x, y, z) => Math.hypot(x - sx, z) < 0.066 && y > 0.68 && y < 1.22 && { c: y < 0.79 ? skin : knit, part },
      [sx - 0.07, 0.68, -0.07, sx + 0.07, 1.22, 0.07],
      step,
    );
  return join(body, head, arm(-0.235, 3), arm(0.235, 4));
}

/** Cut firewood stacked in a pyramid, the sawn ends to the front. rows logs in the bottom row. */
export function logs(step, { rows = 4, r = 0.3, len = 1.3 } = {}) {
  const at = [];
  for (let j = 0; j < rows; j++) for (let i = 0; i < rows - j; i++) at.push([(i - (rows - j - 1) / 2) * 2 * r, r + j * r * 1.75]);
  return voxels(
    (x, y, z) => {
      for (const [a, b] of at) {
        const d = Math.hypot(x - a, y - b);
        if (d > r * 0.96) continue;
        if (Math.abs(z) < len / 2 - 0.03 || d > r * 0.8) return { c: [0.3, 0.2, 0.14] };
        return { c: Math.abs(((d / r) % 0.36) - 0.18) < 0.06 ? [0.6, 0.4, 0.25] : [0.86, 0.66, 0.44] };
      }
    },
    [-rows * r, 0, -len / 2, rows * r, rows * r * 2, len / 2],
    step,
  );
}

/** Ground cut open: grass, a railway track on it and a cable (part 14) that runs through the earth. The cable is
 *  open for `gap` around x = cut. */
export function buried(step, { cut = 0.35, gap = 0, top = 1.75 } = {}) {
  return voxels(
    (x, y, z) => {
      if (y > top) {
        if (y > top + 0.22) return;
        const rail = Math.abs(Math.abs(z + 0.34) - 0.2) < 0.045;
        if (y > top + 0.09) return rail && { c: WHITE };
        return z < 0 && z > -0.68 && ((x % 0.32) + 0.32) % 0.32 < 0.15 && { c: [0.42, 0.3, 0.2] };
      }
      const d = Math.hypot(y - 0.72, z - 0.5);
      if (d < 0.13) return Math.abs(x - cut) > gap && { c: [0.2, 0.1, 0.05], g: HOT, part: 14 };
      if (d < 0.2 || (z > 0.42 && Math.abs(y - 0.72) < 0.2)) return; // the trench the cable lies in
      if (y > top - 0.12) return { c: [0.25, 0.36, 0.2] };
      const stone = Math.sin(x * 7.3 + y * 3.1) * Math.sin(y * 8.7 - x * 2.2);
      return { c: stone > 0.82 ? GREY : y < 0.45 ? [0.16, 0.12, 0.1] : [0.27, 0.19, 0.14] };
    },
    [-1.6, 0, -0.72, 1.6, top + 0.24, 0.66],
    step,
  );
}

/** Countries from Natural Earth on one standing map, each with its own colour and part: {Georgia: {c, part}}.
 *  `line` = [[lon, lat], ...] is a raised cable, part 14, in order from its first point. */
export function countries(world, looks, step, { width = 3.1, line = [] } = {}) {
  const found = feature(world, world.objects.countries).features.filter((f) => looks[f.properties.name]);
  const all = found.flatMap((f) => (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates).map((p) => p[0]).flat()),
    mid = (Math.min(...all.map((p) => p[1])) + Math.max(...all.map((p) => p[1]))) / 2,
    k = Math.cos((mid * Math.PI) / 180);
  const x0 = Math.min(...all.map((p) => p[0])) * k,
    x1 = Math.max(...all.map((p) => p[0])) * k,
    y0 = Math.min(...all.map((p) => p[1])),
    s = width / (x1 - x0),
    put = ([lon, lat]) => [(lon * k - (x0 + x1) / 2) * s, (lat - y0) * s];
  const lands = found.map((f) => ({
    look: looks[f.properties.name],
    rings: (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates).map((p) => p[0].map(put)),
  }));
  const inside = (x, y, r) => {
    let c = false;
    for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
      const [a, b] = r[i],
        [e, d] = r[j];
      if (b > y !== d > y && x < ((e - a) * (y - b)) / (d - b) + a) c = !c;
    }
    return c;
  };
  const owner = (x, y) => lands.find((l) => l.rings.some((r) => inside(x, y, r)));
  const path = line.map(put),
    h = Math.max(...lands.flatMap((l) => l.rings.flat().map((p) => p[1])));
  const near = (x, y) =>
    path.slice(1).some(([a, b], i) => {
      const [p, q] = path[i],
        u = Math.max(0, Math.min(1, ((x - p) * (a - p) + (y - q) * (b - q)) / ((a - p) ** 2 + (b - q) ** 2)));
      return Math.hypot(x - p - u * (a - p), y - q - u * (b - q)) < 0.055;
    });
  const list = voxels(
    (x, y, z) => {
      if (z > 0.09) return near(x, y) && { c: ORANGE, g: HOT, part: 14 };
      const l = owner(x, y);
      if (!l) return;
      const e = step * 1.3,
        edge = [[e, 0], [-e, 0], [0, e], [0, -e]].some(([a, b]) => owner(x + a, y + b) !== l);
      return edge ? { c: [0.3, 0.3, 0.31] } : { c: l.look.c, g: l.look.g, part: l.look.part };
    },
    [-width / 2 - 0.05, 0, -0.12, width / 2 + 0.05, h + 0.05, 0.2],
    step,
  );
  list.put = put;
  return list;
}

/** The end of a fibre cable that comes towards the viewer: jacket, white filling, glass strands (part 15). */
export function fibre(step, { r = 1.05, len = 2.6 } = {}) {
  const strands = [[0, 0]];
  for (let i = 0; i < 6; i++) strands.push([0.55 * Math.cos((i * Math.PI) / 3), 0.55 * Math.sin((i * Math.PI) / 3)]);
  return voxels(
    (x, y, z) => {
      const Y = y - r;
      for (const [a, b] of strands) if (Math.hypot(x - a * r, Y - b * r) < 0.15 * r) return z > -0.4 && z < 0.5 && { c: ICE, g: COLD, part: 15 };
      const d = Math.hypot(x, Y);
      if (z > 0 || d > r) return;
      if (d > r * 0.85) return { c: z > -0.12 ? GREY : ((z % 0.5) + 0.5) % 0.5 < 0.09 ? ORANGE : [0.24, 0.25, 0.27] };
      return z > -0.4 && { c: [0.62, 0.61, 0.59] };
    },
    [-r, 0, -len, r, 2 * r, 0.75],
    step,
  );
}

/** The wireless sign: a dot and three arcs, 2.4 tall, parts 16 to 19 from the dot outwards. */
export function wifi(step) {
  return voxels(
    (x, y, z) => {
      if (Math.abs(z) > 0.14) return;
      const d = Math.hypot(x, y - 0.24);
      if (d < 0.24) return { c: ORANGE, g: [0.3, 0.08, 0.006], part: 16 };
      if (y - 0.24 < Math.abs(x) * 0.95) return;
      for (let i = 1; i < 4; i++) if (Math.abs(d - 0.62 * i - 0.06) < 0.13) return { c: ORANGE, g: [0.3, 0.08, 0.006], part: 16 + i };
    },
    [-1.6, 0, -0.16, 1.6, 2.4, 0.16],
    step,
  );
}

/** Ten people in two rows as signs, parts 20 to 29. */
export function ten(step) {
  return voxels(
    (x, y, z) => {
      const row = y < 1.5 ? 1 : 0,
        col = Math.floor((x + 1.5) / 0.6),
        u = x + 1.5 - col * 0.6 - 0.3,
        v = y - (row ? 0 : 1.6);
      if (col < 0 || col > 4 || Math.abs(z) > 0.13) return;
      const head = Math.hypot(u, v - 1.12) < 0.17,
        body = v > 0 && v < 0.86 && Math.abs(u) < 0.23 && Math.hypot(u, Math.max(0, v - 0.63)) < 0.23;
      return (head || body) && { c: [0.55, 0.45, 0.38], g: [0.95, 0.24, 0.02], part: 20 + row * 5 + col };
    },
    [-1.5, 0, -0.15, 1.5, 2.95, 0.15],
    step,
  );
}

/** A coil of copper wire standing on its edge, 2.2 tall. */
export function coil(step) {
  return voxels(
    (x, y, z) => {
      const d = Math.hypot(x, y - 1.1);
      if (d < 0.5 || d > 1.1 || Math.abs(z) > 0.36) return;
      const a = ((z + 0.36) % 0.18) - 0.09,
        b = ((d - 0.5) % 0.2) - 0.1;
      return Math.hypot(a, b) < 0.095 && { c: [0.86, 0.36, 0.14], g: [0.1, 0.03, 0.005] };
    },
    [-1.12, 0, -0.38, 1.12, 2.22, 0.38],
    step,
  );
}

/** A village house, 1.9 tall. part 40 = its windows. */
export function house(step) {
  return voxels(
    (x, y, z) => {
      const roof = 1.05 + 0.75 * (1 - Math.abs(x) / 0.86);
      if (Math.abs(x - 0.42) < 0.1 && Math.abs(z + 0.2) < 0.1 && y > 1 && y < 1.92) return { c: GREY };
      if (Math.abs(x) < 0.86 && y > 1 && y < roof && y > roof - 0.13 && Math.abs(z) < 0.72) return { c: [0.5, 0.2, 0.09] };
      if (Math.abs(x) > 0.72 || Math.abs(z) > 0.6 || y < 0 || y > roof - 0.1) return;
      if (z > 0.5) {
        if (Math.abs(x) < 0.14 && y < 0.72) return { c: [0.3, 0.19, 0.12] };
        const u = Math.abs(Math.abs(x) - 0.45),
          v = Math.abs(y - 0.62);
        if (u < 0.13 && v < 0.17) return u < 0.02 || v < 0.02 ? { c: WHITE } : { c: ORANGE, g: HOT, part: 40 };
        if (Math.hypot(x, y - 1.28) < 0.12) return { c: ORANGE, g: HOT, part: 40 };
      }
      return { c: y < 0.12 ? GREY : [0.74, 0.7, 0.63] };
    },
    [-0.88, 0, -0.74, 0.88, 1.94, 0.74],
    step,
  );
}

/** A fir tree, 2.4 tall. */
export function tree(step) {
  return voxels(
    (x, y, z) => {
      const d = Math.hypot(x, z);
      if (y < 0.4) return d < 0.09 && { c: [0.3, 0.2, 0.13] };
      const k = (y - 0.35) % 0.62,
        r = 0.66 * (1 - (y - k) / 2.75) * (1 - k * 0.85);
      return y < 2.4 && d < r + 0.04 * Math.sin(Math.atan2(z, x) * 7 + y * 9) && { c: k < 0.12 ? [0.1, 0.2, 0.15] : [0.17, 0.32, 0.23] };
    },
    [-0.72, 0, -0.72, 0.72, 2.42, 0.72],
    step,
  );
}

/** Loose cubes for `fly` to throw: a scene gives them the part and the place they leave from. */
export function loose(n, step, part, look) {
  return Array.from({ length: n }, (_, i) => ({ x: ((i % 10) - 5) * 0.012, y: (Math.floor(i / 10) % 10) * 0.012, z: Math.floor(i / 100) * 0.012, s: step * (0.7 + ((i * 37) % 10) / 12), ao: 1, c: WHITE, g: OFF, part, ...look }));
}
const chance = (x, y, z, q) => {
  const v = Math.sin(x * 9113.7 + y * 5077.3 + z * 7919.1 + q * 37.7) * 43758.5453;
  return v - Math.floor(v);
};
/** Where a loose cube is at time t: thrown from [X, Y, Z] every `every` s with speed `v`, a little apart from the
 *  others. Returns [dx, dy, dz, k], k = 0 before and after its flight. */
export function fly(x, y, z, t, { from: [X, Y, Z], v, every = 0.9, life = 0.75, start = 0, spread = 1.2 }) {
  const q = (n) => chance(x, y, z, n),
    u = t - start - 0.16 * q(1),
    age = u - Math.floor(u / every) * every;
  if (u < 0 || age > life) return [X - x, Y - y, Z - z, 0];
  const a = [v[0] + spread * (q(2) - 0.5), v[1] * (0.6 + 0.6 * q(3)), v[2] + spread * (q(4) - 0.5)];
  return [X + a[0] * age - x, Math.max(0.03, Y + a[1] * age - 4.5 * age * age) - y, Z + a[2] * age - z, Math.min(1, age * 14, (life - age) * 8)];
}

/** Towers on a map that lies on the ground: `map` from `countries`, on the land of part `on`. part 41 = windows. */
export function towers(map, on, step, { n = 26, seed = 4, tall = 0.62 } = {}) {
  const r = rng(seed),
    land = map.filter((q) => q.part === on && q.z > 0.02 && q.z < 0.09),
    at = [];
  for (let i = 0; i < 4000 && at.length < n; i++) {
    const q = land[Math.floor(r() * land.length)];
    if (at.every(([x, y]) => Math.hypot(x - q.x, y - q.y) > 0.2)) at.push([q.x, q.y, 0.2 + tall * r() * r(), 0.055 + 0.03 * r()]);
  }
  return at.flatMap(([X, Y, h, w]) =>
    voxels(
      (x, y, z) => {
        if (Math.abs(x) > w || Math.abs(z) > w || y < 0 || y > h) return;
        const lit = y > step && y < h - step && Math.floor(y / step) % 2 === 1;
        return lit ? { c: [0.07, 0.06, 0.06], g: [2.1, 0.62, 0.08], part: 41 } : { c: [0.7, 0.68, 0.65] };
      },
      [-w, 0, -w, w, h, w],
      step,
    ).map((q) => ({ ...q, x: q.x + X, y: q.y + 0.09, z: q.z - Y })),
  );
}
/** A standing map laid on the ground, north away from the viewer. */
export const lay = (list) => list.map((q) => ({ ...q, y: q.z, z: -q.y }));

/** Ten people with lit phones, two rows. Person i: body 100+i, arms 110+i, phone 120+i. */
export function crowd(step) {
  const coats = [[0.33, 0.42, 0.5], [0.62, 0.6, 0.57], [0.36, 0.3, 0.27], [0.24, 0.36, 0.33], [0.5, 0.34, 0.24]],
    out = [];
  for (let i = 0; i < 10; i++) {
    const X = ((i % 5) - 2) * 0.62 + (i > 4 ? 0 : 0.16),
      Z = i > 4 ? 0.55 : -0.35,
      Y = i > 4 ? 0 : 0.55,
      coat = coats[(i * 3) % 5];
    const one = voxels(
      (x, y, z) => {
        if (y < 0.5) return Math.abs(Math.abs(x) - 0.08) < 0.06 && Math.abs(z) < 0.08 && { c: [0.2, 0.22, 0.27], part: 100 + i };
        if (y < 0.98) return Math.abs(x) < 0.17 && Math.abs(z) < 0.1 && { c: coat, part: 100 + i };
        const Yh = y - 1.17;
        if ((x / 0.16) ** 4 + (Yh / 0.17) ** 4 + (z / 0.15) ** 4 > 1) return;
        const eye = z > 0.1 && Math.abs(Yh) < 0.03 && Math.abs(Math.abs(x) - 0.065) < 0.026;
        return { c: eye ? [0.02, 0.02, 0.02] : Yh > 0.06 || z < -0.06 ? [[0.12, 0.09, 0.08], [0.36, 0.22, 0.12], [0.5, 0.48, 0.45]][i % 3] : [0.88, 0.6, 0.45], part: 100 + i };
      },
      [-0.18, 0, -0.16, 0.18, 1.36, 0.16],
      step,
    );
    const arms = voxels(
      (x, y, z) => Math.abs(Math.abs(x) - 0.22) < 0.048 && Math.abs(z) < 0.05 && y > 0.52 && y < 0.96 && { c: y < 0.6 ? [0.88, 0.6, 0.45] : coat, part: 110 + i },
      [-0.28, 0.5, -0.06, 0.28, 0.98, 0.06],
      step,
    );
    const phone = voxels((x, y, z) => ({ c: [0.09, 0.1, 0.12], g: COLD, part: 120 + i }), [-0.11, 0.62, 0.28, 0.11, 0.94, 0.33], step);
    const box0 = Y ? voxels((x, y, z) => ({ c: [0.2, 0.2, 0.22] }), [-0.31, 0, -0.3, 0.31, Y - 0.01, 0.3], step * 1.4) : [];
    out.push(...move(join(one, arms, phone), X, Y, Z), ...move(box0, X, 0, Z));
  }
  return out;
}
/** The spot person i of `crowd` stands on. */
export const spot = (i) => [((i % 5) - 2) * 0.62 + (i > 4 ? 0 : 0.16), i > 4 ? 0 : 0.55, i > 4 ? 0.55 : -0.35];

/** A wall clock, 2.7 across. parts 50 hour hand, 51 minute hand, both turn round (0, 1.35). */
export function clockFace(step) {
  return voxels(
    (x, y, z) => {
      const Y = y - 1.35,
        d = Math.hypot(x, Y);
      if (d > 1.35) return;
      if (d > 1.2) return z > -0.14 && z < 0.16 && { c: WHITE };
      if (z > 0.1 && Math.abs(x) < 0.05 && Y > -0.12 && Y < 0.95) return z < 0.16 && { c: WHITE, part: 51 };
      if (z > 0.03 && z < 0.09 && Math.abs(x) < 0.08 && Y > -0.1 && Y < 0.62) return { c: ORANGE, g: [0.5, 0.13, 0.01], part: 50 };
      if (z > 0.03) return;
      const a = ((Math.atan2(x, Y) / Math.PI) * 6 + 12) % 1,
        tick = d > 0.98 && d < 1.13 && Math.min(a, 1 - a) * d < 0.09;
      return z > -0.12 && z < (tick ? 0.03 : -0.03) && { c: tick ? ORANGE : [0.16, 0.17, 0.19] };
    },
    [-1.36, 0, -0.16, 1.36, 2.7, 0.18],
    step,
  );
}

/** Somebody in a hood behind a laptop. part 60/61 hands, 62 eyes and screen light. */
export function hooded(step) {
  return voxels(
    (x, y, z) => {
      if (y < 0.62) return y > 0.5 ? Math.abs(x) < 1.35 && Math.abs(z - 0.45) < 0.62 && { c: [0.36, 0.27, 0.2] } : Math.abs(Math.abs(x) - 1.2) < 0.08 && Math.abs(Math.abs(z - 0.45) - 0.5) < 0.08 && { c: GREY };
      // the laptop, its back to the viewer
      if (z > 0.62 && z < 0.7 + 0.12 * (y - 0.62)) {
        if (Math.abs(x) < 0.52 && y < 1.2) return Math.hypot(x, y - 0.92) < 0.09 ? { c: ORANGE, g: HOT } : { c: [0.5, 0.51, 0.53] };
      }
      if (Math.abs(x) < 0.52 && y < 0.67 && z > 0.2 && z < 0.66) return { c: [0.2, 0.22, 0.24], g: [0.05, 0.14, 0.22], part: 62 };
      if (y < 0.8 && Math.abs(Math.abs(x) - 0.24) < 0.1 && z > 0.12 && z < 0.4 && y > 0.68) return { c: [0.86, 0.6, 0.46], part: x < 0 ? 60 : 61 };
      const cloth = [0.17, 0.19, 0.23];
      if (y < 1.5) {
        const w = 0.62 - 0.42 * Math.max(0, y - 1.1);
        return (x / w) ** 2 + ((z + 0.15) / 0.32) ** 2 < 1 && { c: cloth, g: z > 0.05 && y > 0.9 ? [0.01, 0.04, 0.06] : OFF };
      }
      const Y = y - 1.85,
        hood = (x / 0.45) ** 2 + (Y / 0.52) ** 2 + ((z + 0.12) / 0.44) ** 2,
        hole = (x / 0.3) ** 2 + ((Y + 0.05) / 0.36) ** 2 < 1 && z > 0;
      if (hood > 1) return;
      if (!hole) return { c: [0.23, 0.26, 0.31] };
      if (z > 0.12) return;
      return Math.abs(Y - 0.02) < 0.05 && Math.abs(Math.abs(x) - 0.12) < 0.06 ? { c: ICE, g: COLD, part: 62 } : { c: [0.02, 0.025, 0.03] };
    },
    [-1.4, 0, -0.6, 1.4, 2.4, 1.1],
    step,
  );
}

/** A police car from the side, 3 long. parts 63 and 64 = the two halves of the light bar, 65 = headlights. */
export function police(step) {
  const m = textMask('POLICE'),
    size = 0.25,
    half = (m.width * size) / 2;
  return voxels(
    (x, y, z) => {
      for (const X of [-0.92, 0.92]) {
        const d = Math.hypot(x - X, y - 0.28);
        if (d < 0.28 && Math.abs(z) > 0.42 && Math.abs(z) < 0.66) return { c: d < 0.13 ? WHITE : [0.05, 0.05, 0.06] };
        if (d < 0.35 && y < 0.62 && Math.abs(z) > 0.4) return;
      }
      if (y < 0.18 || Math.abs(z) > 0.62) return;
      if (y < 0.78) {
        if (Math.abs(x) > 1.5) return;
        if (Math.abs(x) > 1.42 && Math.abs(Math.abs(z) - 0.42) < 0.12 && y > 0.48 && y < 0.64) return { c: WHITE, g: x > 0 ? [1.4, 1.2, 0.8] : HOT, part: 65 };
        if (z > 0.55 && m((x + half) / size, (y - 0.42) / size)) return { c: [0.04, 0.05, 0.07] };
        return { c: y > 0.7 || y < 0.3 ? [0.12, 0.2, 0.32] : WHITE };
      }
      if (y > 1.32) return y < 1.46 && Math.abs(z) < 0.42 && Math.abs(x + 0.1) < 0.2 ? (x < -0.1 ? { c: ICE, g: COLD, part: 63 } : { c: ORANGE, g: HOT, part: 64 }) : undefined;
      const a = -0.95 + (y - 0.78) * 0.55,
        b = 0.72 - (y - 0.78) * 0.75;
      if (x < a || x > b || Math.abs(z) > 0.56) return;
      if (y > 1.24) return { c: WHITE };
      return Math.abs(x + 0.12) < 0.05 || x < a + 0.08 || x > b - 0.08 ? { c: WHITE } : { c: [0.06, 0.08, 0.11] };
    },
    [-1.52, 0, -0.68, 1.52, 1.48, 0.68],
    step,
  );
}

/** A diesel engine, 1.9 long, for the track of `buried`: all of it part 66. */
export function engine(step) {
  return voxels(
    (x, y, z) => {
      if (Math.abs(z) > 0.24) return;
      if (y < 0.14) return Math.abs(((x + 5) % 0.36) - 0.18) < 0.11 && { c: DARK, part: 66 };
      const top = x > 0.45 ? 0.74 : 0.6;
      if (Math.abs(x) > 0.95 || y > top) return;
      if (x > 0.52 && x < 0.86 && y > 0.46 && y < 0.64 && z > 0.18) return { c: WHITE, g: [1.2, 0.9, 0.5], part: 66 };
      if (x > 0.9 && y < 0.34 && Math.abs(z) < 0.08) return { c: WHITE, g: [1.6, 1.3, 0.8], part: 66 };
      return { c: y > 0.3 && y < 0.38 ? WHITE : [0.62, 0.22, 0.05], part: 66 };
    },
    [-0.96, 0, -0.25, 0.96, 0.76, 0.25],
    step,
  );
}

/** Weighing scales, 2.7 tall. part 67 the beam, turns round (0, 2.45); 68 and 69 the pans that hang at x = -1.1, 1.1. */
export function scales(step) {
  return voxels(
    (x, y, z) => {
      if (y < 0.12) return Math.hypot(x, z) < 0.55 && { c: GREY };
      if (Math.hypot(x, z) < 0.075 && y < 2.4) return { c: WHITE };
      if (Math.abs(y - 2.45) < 0.07 && Math.abs(x) < 1.14 && Math.abs(z) < 0.07) return { c: ORANGE, g: [0.2, 0.05, 0.004], part: 67 };
      if (Math.hypot(x, y - 2.62, z) < 0.14) return { c: ORANGE, g: [0.2, 0.05, 0.004] };
      const X = Math.abs(x) - 1.1,
        part = x < 0 ? 68 : 69,
        d = Math.hypot(X, z);
      if (y > 1.05 && y < 1.15 && d < 0.46) return { c: WHITE, part };
      if (y >= 1.15 && y < 2.38) return Math.abs(Math.abs(X) - 0.42 * (1 - (y - 1.15) / 1.23)) < 0.03 && Math.abs(z) < 0.035 && { c: GREY, part };
    },
    [-1.58, 0, -0.56, 1.58, 2.78, 0.56],
    step,
  );
}

/** Three signs from a phone, each 0.5 across: heart, play, letter. parts 70, 71, 72, all drawn round the origin. */
export function signs(step) {
  const b = [-0.3, -0.3, -0.07, 0.3, 0.3, 0.07];
  return join(
    voxels((x, y, z) => (x / 0.25) ** 2 + ((y + 0.04) / 0.25 - 0.75 * Math.sqrt(Math.abs(x / 0.25))) ** 2 < 0.9 && { c: ORANGE, g: [0.5, 0.13, 0.01], part: 70 }, b, step),
    voxels((x, y, z) => (Math.abs(x) < 0.27 && Math.abs(y) < 0.2 && (x > -0.09 && x < 0.11 - Math.abs(y) * 1.1 + 0.02 && Math.abs(y) < 0.12 ? { c: WHITE, g: [0.4, 0.4, 0.4], part: 71 } : { c: [0.62, 0.2, 0.04], part: 71 })), b, step),
    voxels((x, y, z) => (Math.abs(x) < 0.27 && Math.abs(y) < 0.18 && (Math.abs(y - (Math.abs(x) * 0.75 - 0.04)) < 0.025 ? { c: [0.2, 0.3, 0.4], part: 72 } : { c: ICE, part: 72 })), b, step),
  );
}

/** One big character without a slab behind it. */
export function glyph(text, step, { size = 2.7, depth = 0.5, look = { c: ORANGE, g: [0.24, 0.06, 0.005] } } = {}) {
  const m = textMask(text),
    half = (m.width * size) / 2;
  return voxels((x, y, z) => m((x + half) / size, y / size) && look, [-half, -0.1, -depth / 2, half, size * 1.08, depth / 2], step);
}

const COATS = [[0.33, 0.42, 0.5], [0.72, 0.7, 0.66], [0.8, 0.27, 0.035], [0.24, 0.36, 0.33], [0.62, 0.4, 0.24], [0.5, 0.52, 0.55], [0.8, 0.27, 0.035], [0.2, 0.26, 0.36]],
  SKINS = [[0.9, 0.62, 0.46], [0.62, 0.38, 0.25], [0.36, 0.21, 0.14], [0.8, 0.52, 0.36]];
const HAIR = [[0.05, 0.04, 0.035], [0.05, 0.04, 0.035], [0.17, 0.09, 0.05], [0.33, 0.19, 0.08], [0.55, 0.53, 0.5]];
/** One tiny person of twelve cubes, `h` tall, feet at (X, Y, Z). `up` is where the head points, `face` the way they
 *  look (0 = +x, half pi = +z), `r` the random source. */
export function mini(X, Y, Z, h, r, { part = 0, up = [0, 1, 0], arms = r() < 0.3, coat = COATS[Math.floor(r() * COATS.length)], light = 1, face = r() * 6.283 } = {}) {
  const skin = SKINS[Math.floor(r() * SKINS.length)],
    s = h / 5,
    v = new Array(3);
  // two directions across the body, at right angles to `up`
  const n = Math.hypot(...up),
    U = up.map((q) => q / n),
    A = Math.abs(U[1]) > 0.7 ? [-Math.sin(face), 0, Math.cos(face)] : [U[1], -U[0], 0];
  const d = A[0] * U[0] + A[1] * U[1] + A[2] * U[2];
  for (let i = 0; i < 3; i++) v[i] = A[i] - d * U[i];
  const m = Math.hypot(...v),
    e = v.map((q) => q / m),
    F = [U[1] * e[2] - U[2] * e[1], U[2] * e[0] - U[0] * e[2], U[0] * e[1] - U[1] * e[0]],
    eye = [0.02, 0.02, 0.025],
    legs = [0.13, 0.14, 0.18];
  return [
    [-0.5, 0.45, 0.95, legs],
    [0.5, 0.45, 0.95, legs],
    [-0.5, 1.3, 0.95, legs],
    [0.5, 1.3, 0.95, legs],
    [0, 2.2, 1.6, coat],
    [0, 3.1, 1.6, coat],
    [-1.15, arms ? 4.0 : 2.5, 0.75, arms ? skin : coat],
    [1.15, arms ? 4.0 : 2.5, 0.75, arms ? skin : coat],
    [0, 4.5, 1.5, skin],
    [0, 4.85, 1.52, HAIR[Math.floor(r() * HAIR.length)], -0.4],
    [-0.36, 4.5, 0.32, eye, 0.7],
    [0.36, 4.5, 0.32, eye, 0.7],
  ].map(([x, y, k, c, f = 0]) => ({
    x: X + s * (x * e[0] + y * U[0] + f * F[0]),
    y: Y + s * (x * e[1] + y * U[1] + f * F[1]),
    z: Z + s * (x * e[2] + y * U[2] + f * F[2]),
    s: k * s,
    ao: light,
    c,
    g: c === skin ? [skin[0] * 0.08, skin[1] * 0.08, skin[2] * 0.08] : OFF,
    part,
  }));
}

/** A hill of tiny people, R wide on each side and H tall. parts 100 to 115 are groups that `jostle` moves. */
export function peoplePile(n, { R = 1.7, H = 1.7, h = 0.36, seed = 8, core = 0.075 } = {}) {
  const r = rng(seed),
    out = voxels((x, y, z) => y > 0 && Math.hypot(x, z) < (R - 0.1) * (1 - y / (H - 0.06)) && { c: [0.1, 0.09, 0.09] }, [-R, 0, -R, R, H, R], core);
  for (let i = 0; i < n; i++) {
    const d = Math.sqrt((i + 0.5) / n),
      a = i * 2.39996 + 0.5 * (r() - 0.5) * (1 - d * 0.7),
      lump = 0.05 * Math.sin(a * 5 + d * 9),
      lean = 0.3 * d,
      tip = 0.3 * (r() - 0.5);
    out.push(
      ...mini(R * d * Math.cos(a), Math.max(0, H * (1 - d) * 0.98 - 0.06 + lump * (1 - d)), R * d * Math.sin(a), h * (0.85 + 0.35 * r()), r, {
        part: 100 + Math.floor(r() * 16),
        up: [lean * Math.cos(a) + tip, 1, lean * Math.sin(a) + 0.3 * (r() - 0.5)],
        light: 0.8 + 0.25 * r(),
        face: Math.atan2(0.5 + Math.sin(a), Math.cos(a)) + 0.7 * (r() - 0.5), // outwards, and a little to the viewer
      }),
    );
  }
  return out;
}
/** wave for `peoplePile`: the groups hop, `k` high. */
export const jostle = (t, part, k = 0.035) => (part >= 100 && part < 116 ? k * Math.max(0, Math.sin(t * 6 + part * 2.4)) : 0);

/** The Earth, `R` in radius round the origin: land and sea from Natural Earth. */
export function globe(world, step, R = 1.25) {
  const c = document.createElement('canvas'),
    w = 1024,
    h = 512;
  c.width = w;
  c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.fillStyle = '#fff';
  for (const f of feature(world, world.objects.countries).features)
    for (const p of f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates) {
      g.beginPath();
      p[0].forEach(([lon, lat], i) => g[i ? 'lineTo' : 'moveTo'](((lon + 180) / 360) * w, ((90 - lat) / 180) * h));
      g.fill();
    }
  const d = g.getImageData(0, 0, w, h).data;
  return voxels(
    (x, y, z) => {
      const q = Math.hypot(x, y, z);
      if (q > R || q < R - 2.5 * step) return;
      const u = Math.min(w - 1, Math.floor((Math.atan2(x, z) / (2 * Math.PI) + 0.5) * w)),
        v = Math.min(h - 1, Math.floor((Math.acos(y / q) / Math.PI) * h)),
        land = d[(v * w + u) * 4 + 3] > 128;
      return land ? { c: Math.abs(y / q) > 0.93 ? WHITE : [0.34, 0.45, 0.28] } : { c: [0.07, 0.2, 0.31], g: [0.0, 0.02, 0.04] };
    },
    [-R, -R, -R, R, R, R],
    step,
  );
}

/** The Burj Khalifa, H tall: three wings that end one after the other on the way up. part 95 = lit floors. */
export function burj(step, H = 1.7) {
  return voxels(
    (x, y, z) => {
      const k = y / H;
      if (y < 0 || k > 1) return;
      const d = Math.hypot(x, z),
        a = Math.atan2(x, z);
      if (k > 0.8) return d < Math.max(step * 0.75, 0.045 * (1 - k) * 5 * H * 0.5) && { c: WHITE, g: [0.25, 0.24, 0.22] };
      for (let i = 0; i < 3; i++) {
        const q = a - (i * 2 * Math.PI) / 3,
          along = d * Math.cos(q),
          off = Math.abs(d * Math.sin(q)),
          reach = 0.2 * H * (1 - Math.floor((k + i * 0.045) * 7.4) / 7.4) * 0.95;
        if ((along > 0 && along < reach && off < 0.05 * H) || d < 0.055 * H)
          return Math.floor(y / step) % 3 === 1 ? { c: [0.3, 0.2, 0.12], g: [1.0, 0.33, 0.05], part: 95 } : { c: WHITE };
      }
    },
    [-0.24 * H, 0, -0.24 * H, 0.24 * H, H, 0.24 * H],
    step,
  );
}

/** A block of flats with lit windows, its foot at (X, Z). part 41 = windows, as in `towers`. */
export function block(X, Z, w, d, h, step, seed = 1) {
  const r = rng(seed),
    lit = Array.from({ length: 211 }, () => r() > 0.42),
    shade = 0.26 + 0.34 * r();
  return voxels(
    (x, y, z) => {
      if (Math.abs(x) > w / 2 || Math.abs(z) > d / 2 || y < 0 || y > h) return;
      const i = Math.floor((x + w / 2) / step),
        k = Math.floor((z + d / 2) / step),
        j = Math.floor(y / step);
      const face = z > d / 2 - step * 1.1 ? i : k + 7;
      if (j % 2 === 1 && face % 2 === 1 && y < h - step && lit[(face * 13 + j * 29) % 211]) return { c: [0.1, 0.07, 0.05], g: [1.7, 0.6, 0.12], part: 41 };
      return { c: [shade, shade * 1.02, shade * 1.06] };
    },
    [-w / 2, 0, -d / 2, w / 2, h, d / 2],
    step,
  ).map((q) => ({ ...q, x: q.x + X, z: q.z + Z }));
}

/** A tower crane, 2.6 tall. part 91 is the jib, it turns round (0, z = 0). */
export function crane(step) {
  return voxels(
    (x, y, z) => {
      if (Math.abs(x) < 0.07 && Math.abs(z) < 0.07 && y < 2.25) return { c: Math.floor(y / 0.12) % 2 ? ORANGE : [0.5, 0.17, 0.03] };
      if (y > 2.25 && y < 2.36 && Math.abs(z) < 0.055 && x > -0.5 && x < 1.35) return { c: ORANGE, g: [0.2, 0.05, 0.004], part: 91 };
      if (y > 2.02 && y < 2.36 && Math.abs(z) < 0.1 && x > -0.5 && x < -0.28) return { c: GREY, part: 91 };
      if (y > 2.36 && y < 2.62 && Math.hypot(x, z) < 0.05) return { c: ORANGE, part: 91 };
      if (Math.abs(x - 1.1) < 0.025 && Math.abs(z) < 0.025 && y > 1.5 && y < 2.25) return { c: GREY, part: 91 };
      if (Math.abs(x - 1.1) < 0.13 && Math.abs(z) < 0.1 && y > 1.32 && y < 1.5) return { c: WHITE, part: 91 };
    },
    [-0.52, 0, -0.12, 1.36, 2.64, 0.12],
    step,
  );
}

/** A rocket, 1.3 tall, all of it part 92; its fire is part 93. */
export function rocket(step) {
  return voxels(
    (x, y, z) => {
      const d = Math.hypot(x, z);
      if (y < 0.25) return d < 0.02 + 0.32 * y && { c: ORANGE, g: [2.6, 1.0, 0.15], part: 93 };
      const r = y > 0.95 ? 0.15 * Math.sqrt(Math.max(0, 1 - (y - 0.95) / 0.35)) : 0.15;
      if (d < r) return Math.hypot(x, y - 0.85) < 0.07 && z > 0 ? { c: ICE, g: COLD, part: 92 } : { c: y > 1.05 || Math.abs(y - 0.5) < 0.04 ? ORANGE : WHITE, part: 92 };
      return y < 0.55 && d < 0.15 + 0.5 * (0.55 - y) && (Math.abs(x) < 0.03 || Math.abs(z) < 0.03) && { c: ORANGE, part: 92 };
    },
    [-0.32, 0, -0.32, 0.32, 1.3, 0.32],
    step,
  );
}

/** A cow that looks along +x, 1.55 long and 1.3 tall. parts 80 body, 81 head, 82 tail. */
export function cow(step, seed = 0) {
  const black = [0.055, 0.05, 0.05],
    pink = [0.88, 0.5, 0.42],
    patch = (x, y, z) => Math.sin(x * 5.1 + seed * 2 + z * 1.7) * Math.sin(y * 5.7 + x * 2.3 + seed) + 0.3 * Math.sin(z * 8 + seed * 3) > 0.22;
  return voxels(
    (x, y, z) => {
      if (y < 0.5) {
        const leg = Math.abs(Math.abs(x) - 0.42) < 0.075 && Math.abs(Math.abs(z) - 0.17) < 0.075;
        if (leg) return { c: y < 0.09 ? black : WHITE, part: 80 };
        return y > 0.38 && Math.hypot(x + 0.25, z) < 0.13 && { c: pink, part: 80 };
      }
      const X = x - 0.76,
        Y = y - 1.06;
      if (x > 0.52 && y > 0.78) {
        if (Math.abs(X) < 0.2 && Math.abs(Y) < 0.2 && Math.abs(z) < 0.17) {
          if (X > 0.1 && Y < -0.04) return { c: Math.abs(Math.abs(z) - 0.08) < 0.03 && X > 0.17 ? black : pink, part: 81 };
          if (Math.abs(z) > 0.13 && Math.hypot(X - 0.05, Y - 0.06) < 0.045) return { c: black, part: 81 };
          if (X > 0.16 && Math.abs(Math.abs(z) - 0.1) < 0.035 && Math.abs(Y - 0.07) < 0.04) return { c: black, part: 81 };
          return { c: Math.abs(z) < 0.06 || X > 0.05 ? WHITE : black, part: 81 };
        }
        if (Math.abs(X + 0.1) < 0.05 && Math.abs(Math.abs(z) - 0.25) < 0.08 && Math.abs(Y - 0.08) < 0.045) return { c: black, part: 81 };
        if (Math.abs(X + 0.06) < 0.035 && Math.abs(Math.abs(z) - 0.12) < 0.035 && Y > 0.19 && Y < 0.3) return { c: [0.8, 0.72, 0.55], part: 81 };
        if (Math.abs(X + 0.12) < 0.07 && Y < -0.18 && Y > -0.3 && Math.abs(z) < 0.07) return { c: ORANGE, g: [0.4, 0.1, 0.01], part: 81 };
      }
      if (x < -0.6) return x > -0.68 && Math.abs(z) < 0.035 && y > 0.48 && y < 1.05 && { c: y < 0.62 ? black : WHITE, part: 82 };
      return (Math.abs(x) / 0.62) ** 6 + (Math.abs(y - 0.8) / 0.32) ** 4 + (Math.abs(z) / 0.29) ** 4 < 1 && { c: patch(x, y, z) ? black : WHITE, part: 80 };
    },
    [-0.7, 0, -0.35, 1.0, 1.4, 0.35],
    step,
  );
}

/** A tipper truck that faces -x, 2.1 long. part 83 = the bed, it turns round (0.85, 0.46). */
export function tipper(step) {
  return voxels(
    (x, y, z) => {
      for (const X of [-0.78, 0.2, 0.62]) {
        const d = Math.hypot(x - X, y - 0.2);
        if (d < 0.2 && Math.abs(z) > 0.24 && Math.abs(z) < 0.42) return { c: d < 0.08 ? WHITE : [0.05, 0.05, 0.06] };
      }
      if (y > 0.28 && y < 0.42) return x > -1.05 && x < 0.9 && Math.abs(z) < 0.3 && { c: GREY };
      if (x < -0.5) {
        if (x < -1.1 + 0.25 * Math.max(0, y - 0.75) || y < 0.42 || y > 1.15 || Math.abs(z) > 0.38) return;
        if (y > 0.74 && y < 1.05 && (x < -0.95 || (Math.abs(z) > 0.32 && x < -0.65))) return { c: [0.1, 0.16, 0.2], g: [0.02, 0.06, 0.09] };
        return { c: x < -1.04 && y < 0.6 && Math.abs(Math.abs(z) - 0.25) < 0.07 ? WHITE : ORANGE, g: x < -1.04 && y < 0.6 ? [1.2, 1, 0.7] : OFF };
      }
      if (x < -0.42 || x > 0.92 || y < 0.46 || y > 0.95 || Math.abs(z) > 0.44) return;
      if (x > -0.34 && Math.abs(z) < 0.36 && y > 0.54) return;
      return { c: Math.floor((x + 5) / 0.22) % 2 ? [0.6, 0.6, 0.6] : WHITE, part: 83 };
    },
    [-1.15, 0, -0.46, 0.94, 1.2, 0.46],
    step,
  );
}

/** A palm, 2.1 tall. part 86 = its leaves. */
export function palm(step) {
  return voxels(
    (x, y, z) => {
      const bend = 0.16 * (y / 1.6) ** 2;
      if (y < 1.62 && Math.hypot(x - bend, z) < 0.075 - 0.015 * y) return { c: Math.floor(y / 0.12) % 2 ? [0.42, 0.29, 0.18] : [0.3, 0.2, 0.13] };
      const X = x - 0.16,
        d = Math.hypot(X, z),
        a = Math.atan2(z, X),
        rib = Math.abs(((((a / (2 * Math.PI)) * 7) % 1) + 1.5) % 1 - 0.5) * d;
      if (d < 0.75 && rib < 0.075 * (1.2 - d) && Math.abs(y - (1.66 + 0.5 * d - 1.15 * d * d)) < 0.045) return { c: d % 0.12 < 0.06 ? [0.2, 0.42, 0.2] : [0.14, 0.32, 0.16], part: 86 };
      if (Math.hypot(X - 0.07, y - 1.55, z - 0.08) < 0.07) return { c: [0.3, 0.18, 0.1] };
    },
    [-0.62, 0, -0.78, 0.94, 1.9, 0.78],
    step,
  );
}

/** A beach umbrella, 1.35 tall. */
export function umbrella(step) {
  return voxels(
    (x, y, z) => {
      const d = Math.hypot(x, z);
      if (y < 1.2 && d < 0.03) return { c: WHITE };
      const a = Math.floor(((Math.atan2(z, x) + Math.PI) / (2 * Math.PI)) * 8);
      return d < 0.68 && Math.abs(y - (1.3 - 0.62 * d * d)) < 0.04 && { c: a % 2 ? ORANGE : WHITE, g: a % 2 ? [0.08, 0.02, 0] : OFF };
    },
    [-0.7, 0, -0.7, 0.7, 1.36, 0.7],
    step,
  );
}

/** The cut end of one hair, r in radius, lying along z with the cut to the viewer: pith, colour grains, scales. */
export function hair(step, r = 1, len = 2.2) {
  return voxels(
    (x, y, z) => {
      const d = Math.hypot(x, y - r);
      if (z > 0 || z < -len) return;
      const ring = ((-z / 0.34) % 1) * 0.05;
      if (d > r * 0.95 - ring) return;
      if (z < -step * 1.2 && d < r * 0.8) return;
      if (z > -step * 1.2) {
        if (d < r * 0.16) return { c: [0.06, 0.035, 0.02] };
        if (d > r * 0.84) return { c: [0.62, 0.4, 0.22], g: [0.06, 0.03, 0.01] };
        const grain = Math.sin(x * 31 + y * 17) * Math.sin(y * 29 - x * 13);
        return { c: [0.36 + 0.05 * grain, 0.2 + 0.03 * grain, 0.11 + 0.02 * grain] };
      }
      return { c: (-z / 0.34) % 1 > 0.85 ? [0.2, 0.11, 0.06] : [0.42, 0.25, 0.14] };
    },
    [-r, 0, -len, r, 2 * r, 0.02],
    step,
  );
}

/** A winners' podium with its three numbers, 2.7 wide and 0.95 tall. */
export function podium(step) {
  const n = ['2', '1', '3'].map((q) => textMask(q));
  return voxels(
    (x, y, z) => {
      const i = Math.floor((x + 1.35) / 0.9),
        h = [0.62, 0.95, 0.42][i];
      if (!h || y > h || Math.abs(z) > 0.42) return;
      const u = x + 0.9 - i * 0.9,
        size = 0.27,
        m = n[i];
      if (z > 0.34 && m((u + (m.width * size) / 2) / size, (y - h / 2 + size / 2) / size)) return { c: ORANGE, g: HOT };
      return z < 0.36 && { c: y > h - 0.06 ? WHITE : [0.36, 0.36, 0.38] };
    },
    [-1.35, 0, -0.42, 1.35, 0.96, 0.42],
    step,
  );
}

/** The person of `person` pressed into a cube, `a` on each side, still with a face. part 97 = the eyes. */
export function cubed(step, a = 1.9) {
  const h = a / 2;
  return voxels(
    (x, y, z) => {
      const k = y / a,
        u = x / a,
        front = z > h - step * 1.6;
      if (k > 0.86) return { c: [0.24, 0.44, 0.56] };
      if (k > 0.8) return { c: [0.9, 0.9, 0.88] };
      if (k > 0.45) {
        if (front && Math.abs(k - 0.67) < 0.055 && Math.abs(Math.abs(u) - 0.2) < 0.045) return { c: [0.02, 0.02, 0.025], part: 97 };
        if (front && Math.abs(k - 0.535 + 0.6 * u * u) < 0.017 && Math.abs(u) < 0.16) return { c: [0.45, 0.16, 0.12] }; // not happy about it
        if (front && Math.abs(k - 0.59) < 0.03 && Math.abs(Math.abs(u) - 0.33) < 0.05) return { c: [0.95, 0.42, 0.3] };
        return { c: [0.9, 0.6, 0.44], g: [0.035, 0.018, 0.01] };
      }
      if (k > 0.2) return { c: Math.abs(k - 0.32) < 0.03 ? [0.95, 0.93, 0.88] : ORANGE };
      return k > 0.06 ? { c: [0.2, 0.26, 0.36] } : { c: [0.62, 0.62, 0.62] };
    },
    [-h, 0, -h, h, a, h],
    step,
  );
}
