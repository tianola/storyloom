// Shared by the looks: numbers, noise, text rows, a full-frame shader and a mesher for smooth solids.
import * as THREE from 'three';

export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const mix = (a, b, u) => a + (b - a) * u;
export const smooth = (a, b, x) => {
  const u = clamp((x - a) / (b - a));
  return u * u * (3 - 2 * u);
};
export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const hash = (x, y, z) => {
  const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
  return s - Math.floor(s);
};
export function noise(x, y, z = 0) {
  const X = Math.floor(x),
    Y = Math.floor(y),
    Z = Math.floor(z),
    f = (u) => u * u * (3 - 2 * u),
    a = f(x - X),
    b = f(y - Y),
    c = f(z - Z);
  const at = (i, j, k) => hash(X + i, Y + j, Z + k);
  const flat = (k) => mix(mix(at(0, 0, k), at(1, 0, k), a), mix(at(0, 1, k), at(1, 1, k), a), b);
  return mix(flat(0), flat(1), c) * 2 - 1;
}
export const layer = (w, h) => {
  const cv = document.createElement('canvas');
  cv.width = Math.round(w);
  cv.height = Math.round(h);
  return cv;
};

/** One caption row, centred on x: [[word, x, width], ...] with the font already set on c. */
export function row(c, words, x = 540, gap = 18) {
  const ws = words.map((w) => c.measureText(w).width);
  let at = x - (ws.reduce((a, b) => a + b, 0) + gap * (words.length - 1)) / 2;
  return words.map((w, i) => {
    const hit = [w, at, ws[i]];
    at += ws[i] + gap;
    return hit;
  });
}
/** Fills text and stops if it is wider than the safe 960. */
export function say(c, s, x, y, max = 980) {
  const w = c.measureText(s).width;
  if (w > max) throw new Error(`"${s}" is ${Math.round(w)} wide, ${max} fit`);
  c.fillText(s, x, y);
  return w;
}
export function path(c, pts, close = false) {
  c.beginPath();
  pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
  if (close) c.closePath();
}
/** Points on a smooth curve through pts. */
export function curve(pts, n = 16, close = false) {
  const at = (i) => (close ? pts[(i + pts.length) % pts.length] : pts[clamp(i, 0, pts.length - 1)]),
    out = [],
    last = close ? pts.length : pts.length - 1;
  for (let i = 0; i < last; i++) {
    const [a, b, d, e] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    for (let k = 0; k < n; k++) {
      const u = k / n;
      out.push(b.map((_, q) => 0.5 * (2 * b[q] + (d[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * d[q] - e[q]) * u * u + (3 * b[q] - a[q] - 3 * d[q] + e[q]) * u ** 3)));
    }
  }
  if (!close) out.push(pts.at(-1));
  return out;
}

export const GLSL = `
  float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.1; a*=.5; } return s; }
  vec3 hex(int h){ return vec3(float((h>>16)&255),float((h>>8)&255),float(h&255))/255.; }`;

let gl;
export function renderer(W, H, opts = {}) {
  gl ??= new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  gl.setPixelRatio(1);
  gl.setSize(W, H, false);
  gl.toneMapping = opts.tone ?? THREE.NoToneMapping;
  gl.outputColorSpace = opts.space ?? THREE.SRGBColorSpace;
  return gl;
}
/** A full-frame picture from GLSL: main code sets vec3 col (or vec4 rgba) from p in 1080x1920 units, y down. */
export function shader(W, H, body, uniforms = {}, head = '') {
  const scene = new THREE.Scene(),
    cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1),
    mat = new THREE.ShaderMaterial({
      uniforms: { t: { value: 0 }, ...uniforms },
      vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 v; uniform float t; ${GLSL} ${head} void main(){ vec2 p=vec2(v.x*1080.,(1.-v.y)*1920.); vec4 rgba=vec4(0,0,0,1); vec3 col=vec3(0); ${body} gl_FragColor=rgba.a<0.?vec4(0):vec4(col,rgba.a); }`,
      transparent: true,
    });
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat));
  const cv = layer(W, H);
  return (time = 0) => {
    const r = renderer(W, H, { space: THREE.LinearSRGBColorSpace });
    mat.uniforms.t.value = time;
    r.setClearColor(0, 0);
    r.render(scene, cam);
    const c = cv.getContext('2d');
    c.clearRect(0, 0, W, H);
    c.drawImage(r.domElement, 0, 0);
    return cv;
  };
}

// ---- smooth solids: a signed distance function to a mesh, so two shapes blend by blending their functions
export const smin = (a, b, k) => {
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k * 0.25;
};
export const ball = (x, y, z, cx, cy, cz, r, sx = 1, sy = 1, sz = 1) => (Math.hypot((x - cx) / sx, (y - cy) / sy, (z - cz) / sz) - r) * Math.min(sx, sy, sz);
export const capsule = (x, y, z, a, b, ra, rb = ra) => {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]],
    u = clamp(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d[0] ** 2 + d[1] ** 2 + d[2] ** 2));
  return Math.hypot(x - a[0] - d[0] * u, y - a[1] - d[1] * u, z - a[2] - d[2] * u) - mix(ra, rb, u);
};
export const box = (x, y, z, cx, cy, cz, w, h, d, r = 0.05) => {
  const X = Math.abs(x - cx) - w + r,
    Y = Math.abs(y - cy) - h + r,
    Z = Math.abs(z - cz) - d + r;
  return Math.hypot(Math.max(X, 0), Math.max(Y, 0), Math.max(Z, 0)) + Math.min(Math.max(X, Y, Z), 0) - r;
};
/** Surface nets over the box [x0,y0,z0,x1,y1,z1] with cells of `step`. */
export function solid(f, [x0, y0, z0, x1, y1, z1], step) {
  const nx = Math.ceil((x1 - x0) / step) + 1,
    ny = Math.ceil((y1 - y0) / step) + 1,
    nz = Math.ceil((z1 - z0) / step) + 1,
    v = new Float32Array(nx * ny * nz),
    id = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) v[id(i, j, k)] = f(x0 + i * step, y0 + j * step, z0 + k * step);
  const seat = new Int32Array(v.length).fill(-1),
    pos = [],
    tri = [];
  for (let k = 0; k < nz - 1; k++)
    for (let j = 0; j < ny - 1; j++)
      for (let i = 0; i < nx - 1; i++) {
        let n = 0,
          X = 0,
          Y = 0,
          Z = 0;
        const c = [];
        for (let q = 0; q < 8; q++) c.push(v[id(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]);
        for (let a = 0; a < 8; a++)
          for (let bit = 1; bit < 8; bit <<= 1) {
            const b = a | bit;
            if (a & bit || c[a] < 0 === c[b] < 0) continue;
            const u = c[a] / (c[a] - c[b]);
            X += (a & 1) + (bit === 1 ? u : 0);
            Y += ((a >> 1) & 1) + (bit === 2 ? u : 0);
            Z += (a >> 2) + (bit === 4 ? u : 0);
            n++;
          }
        if (!n) continue;
        seat[id(i, j, k)] = pos.length / 3;
        pos.push(x0 + (i + X / n) * step, y0 + (j + Y / n) * step, z0 + (k + Z / n) * step);
      }
  const quad = (a, b, c, d, flip) => {
    if (a < 0 || b < 0 || c < 0 || d < 0) return;
    if (flip) tri.push(a, c, b, a, d, c);
    else tri.push(a, b, c, a, c, d);
  };
  for (let k = 1; k < nz - 1; k++)
    for (let j = 1; j < ny - 1; j++)
      for (let i = 1; i < nx - 1; i++) {
        const o = v[id(i, j, k)] < 0;
        if (o !== v[id(i + 1, j, k)] < 0) quad(seat[id(i, j - 1, k - 1)], seat[id(i, j, k - 1)], seat[id(i, j, k)], seat[id(i, j - 1, k)], !o);
        if (o !== v[id(i, j + 1, k)] < 0) quad(seat[id(i - 1, j, k - 1)], seat[id(i - 1, j, k)], seat[id(i, j, k)], seat[id(i, j, k - 1)], !o);
        if (o !== v[id(i, j, k + 1)] < 0) quad(seat[id(i - 1, j - 1, k)], seat[id(i, j - 1, k)], seat[id(i, j, k)], seat[id(i - 1, j, k)], !o);
      }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(tri);
  g.computeVertexNormals();
  return g;
}
