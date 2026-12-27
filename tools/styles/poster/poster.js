// The Space Oddity look in motion: a 1970s space poster printed in seven inks.
// A scene draws flat inks and plain gradients on a canvas. The print pass turns every gradient into sprayed grain of
// the two inks it runs between, and pours one scene into the next like wet ink.
import * as THREE from 'three';
import { shader, layer, clamp, smooth, rng, say, row, TAU } from '../lib.js';
import { phrasesOf } from '/tools/cubes/kit.js';

export const NIGHT = '#24123a', PLUM = '#6b1d5c', ROSE = '#b8323f', FIRE = '#f4582a', SUN = '#ffb52e', CREAM = '#ffe9c4', TEAL = '#1f8f8c';
const INKS = [NIGHT, PLUM, ROSE, FIRE, SUN, CREAM, TEAL];
export const RAINBOW = [ROSE, FIRE, SUN, CREAM, TEAL];

export const ease = (u) => { u = clamp(u); return u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2; };
/** 0 to 1 between the times a and b. */
export const ramp = (t, a, b) => clamp((t - a) / (b - a));
/** Goes to 1 with one overshoot. */
export const spring = (s, k = 9) => (s <= 0 ? 0 : 1 - Math.exp(-k * s) * Math.cos(k * 1.1 * s));

// ---- the print
const N = 32; // steps a channel in the table that says which two inks make a colour, and how much of each
function inkTable() {
  const rgb = INKS.map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16))), d = new Uint8Array(N * N * N * 4);
  for (let b = 0; b < N; b++) for (let g = 0; g < N; g++) for (let r = 0; r < N; r++) {
    const p = [r, g, b].map((v) => ((v + 0.5) * 256) / N);
    let best = 1e9, at = [0, 0, 0];
    for (let i = 0; i < rgb.length; i++) for (let j = i + 1; j < rgb.length; j++) {
      const A = rgb[i], v = rgb[j].map((x, q) => x - A[q]), len = v[0] ** 2 + v[1] ** 2 + v[2] ** 2;
      let f = clamp(((p[0] - A[0]) * v[0] + (p[1] - A[1]) * v[1] + (p[2] - A[2]) * v[2]) / len);
      const off = p.reduce((s, x, q) => s + (x - A[q] - v[q] * f) ** 2, 0) + 0.03 * len * f * (1 - f);
      if (off < best) { best = off; at = [i, j, f < 0.05 ? 0 : f > 0.95 ? 1 : f]; }
    }
    d.set([at[0] * 32, at[1] * 32, at[2] * 255, 255], (r + N * (g + N * b)) * 4);
  }
  const x = new THREE.DataTexture(d, N * N, N);
  x.magFilter = x.minFilter = THREE.NearestFilter;
  x.needsUpdate = true;
  return x;
}
const glslInks = INKS.map((h, i) => `if(i==${i}) return hex(0x${h.slice(1)});`).join(' ');
const PRINT = `
  uniform sampler2D A,B,lut; uniform float u; uniform vec2 from;
  vec3 ink(int i){ ${glslInks} return vec3(1.); }
  vec3 pick(sampler2D s, vec2 p){ return texture2D(s,vec2(p.x/1080.,1.-p.y/1920.)).rgb; }`;
const POUR = `
  vec3 k; vec2 cell=floor(p/1.6);
  if(u<=0.) k=pick(A,p);
  else if(u>=1.) k=pick(B,p);
  else {
    vec2 w=vec2(fbm(p*.0042+vec2(3.,t*.5)),fbm(p*.0042+vec2(41.,-t*.5)))-.5;
    float far=length((p-from)*vec2(1.,.8))/1150.;
    float d=far*.62+(fbm(p*.0031+w*2.6)-.18)*.62, edge=u*1.5-.24, q=d-edge;             // below 0 the new picture is there
    if(q<0.) k=pick(B,p+w*900.*exp(q*13.)*(1.-u));
    else if(q<.20) { int s=int(q/.04); k= s==0?ink(5): s==1?ink(4): s==2?ink(3): s==3?ink(2): ink(6); }
    else k=pick(A,p+w*760.*smoothstep(.55,.2,q)*smoothstep(0.,.35,u));
  }
  vec3 c=floor(clamp(k,0.,.999)*${N}.);
  vec4 e=texture2D(lut,vec2((c.r+c.g*${N}.+.5)/${N * N}.,(c.b+.5)/${N}.));
  col=ink(int(h21(cell+3.)<e.b?e.g*255./32.+.5:e.r*255./32.+.5));
  col*=.95+.08*fbm(p*.02); col+=(h21(floor(p))-.5)*.03;`;

/** scenes: [{ name, from, dur, origin: [x, y] where the ink breaks through, draw(c, t) }, ...], in 1080x1920 units.
 *  over(c, t) draws the words, sharp, on top of the print. */
export function film(W, H, scenes, over) {
  const canvas = layer(W, H), out = canvas.getContext('2d'), k = W / 1080;
  const sheets = [0, 1].map(() => layer(W, H)), ctx = sheets.map((s) => s.getContext('2d'));
  const tex = sheets.map((s) => { const x = new THREE.CanvasTexture(s); x.generateMipmaps = false; x.minFilter = THREE.LinearFilter; return x; });
  const un = { A: { value: tex[0] }, B: { value: tex[1] }, lut: { value: inkTable() }, u: { value: 0 }, from: { value: new THREE.Vector2() } };
  const print = shader(W, H, POUR, un, PRINT);
  const paint = (i, s, t) => {
    const c = ctx[i];
    c.setTransform(k, 0, 0, k, 0, 0);
    c.save();
    c.lineCap = c.lineJoin = 'round';
    s.draw(c, t);
    c.restore();
    tex[i].needsUpdate = true;
  };
  return {
    canvas,
    scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })),
    frame(t) {
      let b = 0;
      while (b + 1 < scenes.length && t >= scenes[b + 1].from) b++;
      const S = scenes[b], u = b ? ramp(t, S.from, S.from + S.dur) : 1;
      if (u < 1) paint(0, scenes[b - 1], t);
      paint(1, S, t);
      un.u.value = u;
      un.from.value.set(...(S.origin || [540, 900]));
      out.setTransform(1, 0, 0, 1, 0, 0);
      out.drawImage(print(t), 0, 0);
      out.setTransform(k, 0, 0, k, 0, 0);
      out.save();
      over(out, t);
      out.restore();
    },
  };
}

// ---- drawing with inks
export const lin = (c, x0, y0, x1, y1, inks) => { const g = c.createLinearGradient(x0, y0, x1, y1); inks.forEach((h, i) => (Array.isArray(h) ? g.addColorStop(h[0], h[1]) : g.addColorStop(i / (inks.length - 1), h))); return g; };
export const rad = (c, x, y, r0, r1, inks, X = x, Y = y) => { const g = c.createRadialGradient(x, y, r0, X, Y, r1); inks.forEach((h, i) => (Array.isArray(h) ? g.addColorStop(h[0], h[1]) : g.addColorStop(i / (inks.length - 1), h))); return g; };
/** Fills the current path, with a thick night outline behind it. */
export function put(c, fill, line = 14, edge = NIGHT) {
  if (line) { c.lineWidth = line * 2; c.strokeStyle = edge; c.stroke(); }
  c.fillStyle = fill;
  c.fill();
}
export const disc = (c, x, y, r, ry = r, a = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(0, r), Math.max(0, ry), a, 0, TAU); };
export function move(c, x, y, k, a, f) { c.save(); c.translate(x, y); if (a) c.rotate(a); if (k !== 1) c.scale(k, k); f(); c.restore(); }
export const line = (c, pts, w, ink) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.lineWidth = w; c.strokeStyle = ink; c.stroke(); };

const STARS = (() => { const r = rng(12); return Array.from({ length: 95 }, () => [r() * 1240 - 80, r() * 2080 - 80, 1.8 + 4.4 * r() ** 2.4, r() * 9, r()]); })();
export function stars(c, t, drift = [6, 3]) {
  for (const [x, y, r, p, z] of STARS) {
    const k = 0.65 + 0.35 * Math.sin(t * (2 + p * 0.4) + p * 5), X = ((x + drift[0] * t * (0.4 + z) + 5000) % 1240) - 80, Y = ((y + drift[1] * t * (0.4 + z) + 6240) % 2080) - 80;
    c.fillStyle = z > 0.85 ? SUN : CREAM;
    disc(c, X, Y, r * k);
    c.fill();
    if (r > 4.6) { c.beginPath(); for (let i = 0; i < 8; i++) { const a = (i * TAU) / 8, R = i % 2 ? 2 : r * 4.2 * k; c.lineTo(X + Math.cos(a) * R, Y + Math.sin(a) * R); } c.fill(); }
  }
}
/** Night above, plum glow below. */
export function sky(c, t, glow = [820, 1250, 900], inks = [PLUM, NIGHT]) {
  c.fillStyle = rad(c, glow[0], glow[1], 60, glow[2], inks);
  c.fillRect(-300, -300, 1700, 2600);
  stars(c, t);
}
/** Rays that turn slowly. */
export function rays(c, x, y, n, a, inks) {
  const w = TAU / n;
  for (let i = 0; i < n; i++) { c.fillStyle = inks[i % inks.length]; c.beginPath(); c.moveTo(x, y); c.arc(x, y, 2400, a + i * w - 0.004, a + (i + 1) * w + 0.004); c.fill(); }
}
/** Rings of flat ink, the biggest first. */
export function rings(c, x, y, r, step, inks) { inks.forEach((h, i) => { c.fillStyle = h; disc(c, x, y, r - i * step); c.fill(); }); }
/** A ball in two inks with its dark side away from the light. */
export function ball(c, x, y, r, lit, dark, edge = 0) {
  if (edge) { disc(c, x, y, r + edge); c.fillStyle = NIGHT; c.fill(); }
  disc(c, x, y, r);
  c.fillStyle = rad(c, x - r * 0.4, y - r * 0.45, r * 0.1, r * 1.75, [lit, [0.35, lit], [0.62, dark], [1, NIGHT]]);
  c.fill();
}
/** A planet with a ring that passes behind and in front of it. */
export function ringed(c, x, y, r, t, tilt = -0.35) {
  const half = (a, b) => [[2.2, 0.16, SUN], [1.88, 0.13, ROSE], [1.62, 0.1, CREAM]].forEach(([k, w, h]) => { c.beginPath(); c.ellipse(0, 0, r * k, r * k * 0.24, 0, a, b); c.lineWidth = r * w; c.strokeStyle = h; c.lineCap = 'butt'; c.stroke(); });
  move(c, x, y, 1, tilt, () => {
    half(Math.PI, TAU);
    c.save();
    disc(c, 0, 0, r);
    c.clip();
    c.fillStyle = FIRE;
    c.fillRect(-r, -r, 2 * r, 2 * r);
    [[-0.75, 0.2, SUN], [-0.35, 0.16, CREAM], [-0.05, 0.22, ROSE], [0.4, 0.2, SUN]].forEach(([y0, h, ink], i) => {
      c.fillStyle = ink;
      c.beginPath();
      for (let q = -20; q <= 20; q++) c.lineTo((q / 20) * r, y0 * r + r * 0.035 * Math.sin(q * 0.5 + i * 2 + t * 1.4));
      for (let q = 20; q >= -20; q--) c.lineTo((q / 20) * r, (y0 + h) * r + r * 0.045 * Math.sin(q * 0.4 + i + t));
      c.fill();
    });
    const g = c.createRadialGradient(-r * 0.45, -r * 0.5, r * 0.4, -r * 0.2, -r * 0.2, r * 1.35);
    g.addColorStop(0, 'rgba(36,18,58,0)');
    g.addColorStop(0.35, 'rgba(36,18,58,0)');
    g.addColorStop(1, 'rgba(36,18,58,1)');
    c.fillStyle = g;
    c.fillRect(-r, -r, 2 * r, 2 * r);
    c.restore();
    half(0, Math.PI);
  });
}
/** Letters inside letters, one ink a layer. grow 0..1 opens the layers. */
export function rainbowText(c, s, x, y, size, grow = 1, inks = [ROSE, FIRE, SUN, TEAL]) {
  c.font = `400 ${size}px Righteous`;
  c.textAlign = 'center';
  c.lineJoin = 'round';
  const w = size * 0.075;
  c.strokeStyle = NIGHT;
  c.lineWidth = 2 * w * inks.length * grow + 26;
  c.strokeText(s, x, y);
  inks.forEach((h, i) => { c.strokeStyle = h; c.lineWidth = Math.max(1, 2 * w * (inks.length - i) * grow); c.strokeText(s, x, y); });
  c.fillStyle = CREAM;
  c.fillText(s, x, y);
}

/** The giant planet of the poster, drawn by itself: giant(c, t, x, y, r). */
export function makeGiant(W, H) {
  const o = { value: new THREE.Vector3(430, 1500, 790) };
  const draw = shader(W, H, `
    float g=h21(floor(p/1.6)+3.); vec2 c=p-o.xy; float R=o.z, d=length(c); rgba=vec4(0.);
    if(d<R){
      rgba.a=1.; vec2 q=c/R; float z=sqrt(1.-dot(q,q)), a=-.24; mat2 M=mat2(cos(a),-sin(a),sin(a),cos(a));
      vec2 b=M*q; float lat=asin(clamp(b.y,-1.,1.)), lon=atan(b.x,z)+t*.10;
      vec2 e=vec2(lon*2.1,lat*9.); vec2 sp=vec2(atan(b.x,z)-.30,(lat+.40)*1.9); float eye=length(sp)/.23;
      vec2 w=vec2(fbm(e*vec2(1.3,.8)+vec2(t*.06,3.)),fbm(e*vec2(1.1,.9)+9.))-.5; float swirl=fbm(e*vec2(1.8,1.)+w*3.2);
      float band=lat*8.2+w.y*1.9+.55*sin(lon*9.+swirl*7.)*smoothstep(.1,.5,abs(fract(lat*1.6)-.5));
      if(eye<1.45) band=eye*4.2+atan(sp.y,sp.x)*.32+swirl*.5+t*.9;
      float v2=fract(band*.31+.12);
      vec3 k= v2<.20?hex(0xffe9c4): v2<.42?hex(0xffb52e): v2<.62?hex(0xf4582a): v2<.74?hex(0xffe9c4): v2<.90?hex(0xb8323f):hex(0x1f8f8c);
      if(eye<1.) k= fract(band*.42)<.5?hex(0xf4582a):hex(0xb8323f);
      if(eye>1.&&eye<1.22) k=hex(0xffe9c4);
      float lit=dot(vec3(q,z),normalize(vec3(.52,-.74,.42)));
      col=mix(k,hex(0x24123a),clamp(smoothstep(.62,-.20,lit)*1.05,0.,1.)); if(d>R-7.&&lit>.1) col=hex(0xffe9c4);
    } else { float h=.75*exp(-(d-R)/42.)*smoothstep(-.1,.7,dot(normalize(c),vec2(.55,-.8))); if(h>.02){ rgba.a=1.; col=mix(hex(0x24123a),hex(0xf4582a),h); } }`,
  { o }, 'uniform vec3 o;');
  return (c, t, x, y, r) => { o.value.set(x, y, r); c.drawImage(draw(t), 0, 0, 1080, 1920); };
}

// ---- the words
/** title: { rows: [[text, ink], ...], until, again }, words: the lines, labels: [[text, from, to], ...] at the top. */
export function lettering({ title, words, labels, many }) {
  const phrases = words.flatMap((l) => phrasesOf(l, many));
  phrases.forEach((p, i) => { p.from = p[0].s - 0.04; p.to = i + 1 < phrases.length ? Math.min(phrases[i + 1][0].s - 0.04, p.at(-1).e + 0.5) : p.at(-1).e + 0.1; });
  phrases[0].from = -1; // the first frame has its caption
  const plain = (w) => w.w.replace(/[,.]+$/, '').replace(/'/g, '’');
  return (c, t) => {
    c.lineJoin = 'round';
    const a = Math.max(1 - ramp(t, title.until - 0.2, title.until), ramp(t, title.again, title.again + 0.3));
    if (a > 0) {
      c.globalAlpha = a;
      c.textAlign = 'center';
      c.font = '400 116px Righteous';
      title.rows.forEach(([s, ink], i) => {
        const y = 190 + i * 118;
        c.fillStyle = c.strokeStyle = NIGHT;
        c.lineWidth = 22;
        c.strokeText(s, 543, y + 4);
        say(c, s, 546, y + 8);
        c.fillStyle = ink;
        say(c, s, 540, y);
      });
      c.globalAlpha = 1;
    }
    for (const [s, from, to] of labels) {
      const u = Math.min(ramp(t, from, from + 0.25), 1 - ramp(t, to - 0.2, to));
      if (u <= 0) continue;
      c.globalAlpha = u;
      c.font = '400 42px Righteous';
      c.textAlign = 'center';
      const w = c.measureText(s).width;
      if (w > 860) throw new Error(`the label "${s}" is ${Math.round(w)} wide, 860 fit`);
      c.fillStyle = NIGHT;
      c.beginPath();
      c.roundRect(540 - w / 2 - 30, 196, w + 60, 68, 34);
      c.fill();
      c.fillStyle = CREAM;
      c.fillText(s, 540, 243);
      c.globalAlpha = 1;
    }
    const p = phrases.find((q) => t >= q.from && t < q.to);
    if (!p) return;
    let size = 80;
    c.font = `400 ${size}px Righteous`;
    while (row(c, p.map(plain), 540, 20).reduce((s, r) => s + r[2] + 20, -20) > 900) c.font = `400 ${(size -= 2)}px Righteous`;
    c.textAlign = 'left';
    c.globalAlpha = smooth(p.from, p.from + 0.07, t);
    row(c, p.map(plain), 540, 20).forEach(([s, x, w], i) => {
      const on = t >= p[i].s - 0.04 && (i + 1 === p.length || t < p[i + 1].s - 0.04), hop = on ? 9 * Math.sin(Math.PI * ramp(t, p[i].s - 0.04, p[i].s + 0.16)) : 0;
      c.lineWidth = 24;
      c.strokeStyle = NIGHT;
      c.strokeText(s, x, 1456 - hop);
      c.fillStyle = on ? SUN : CREAM;
      c.fillText(s, x, 1456 - hop);
    });
  };
}
