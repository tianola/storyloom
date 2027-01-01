// Borderline Earth in motion: one relief map of stacked paper whose layers rise and sink into the next place.
// Everything is drawn in 1080x1920 units. Green paper is one country, yellow paper the other, red tape the border.
import * as THREE from 'three';
import { GLSL, renderer, row, layer, path, clamp, mix, smooth } from '../lib.js';

export const RED = '#e4312b', INK = '#12303a', WHITE = '#fdfcf7', YELLOW = '#ffd34f', BLUE = '#4aa3df';
let K = 1; // canvas pixels per unit

// ---- time
/** at(line, 'word', nth) = the second that word starts, lines counted from 1. */
export const clock = (words) => (line, word, nth = 1) => {
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}'-]/gu, ''),
    hits = words[line - 1].filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"`);
  return hits[nth - 1].s;
};
export const ramp = (t, a, b) => smooth(a, b, t);
/** 0 before a, then past 1 and back, like a pop-up page opening. */
export const pop = (t, a, d = 0.32) => {
  const u = clamp((t - a) / d);
  return u <= 0 ? 0 : 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2;
};
/** The value of a track at t: keys are [arrives, seconds to get there, number or list]. */
export const track = (...keys) => (t) =>
  keys.slice(1).reduce((v, [at, d, to]) => {
    const u = ramp(t, at - d, at);
    return u <= 0 ? v : Array.isArray(v) ? v.map((x, i) => mix(x, to[i], u)) : mix(v, to, u);
  }, keys[0][2]);

// ---- paper
/** One sheet of paper: shape() makes the path, lift is how far it stands off the sheet below. */
export function sheet(c, shape, fill, lift = 8) {
  c.save();
  if (lift) {
    const m = c.getTransform(), z = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c));
    c.shadowColor = 'rgba(8,30,34,.5)';
    c.shadowBlur = lift * z;
    c.shadowOffsetX = lift * 0.55 * z;
    c.shadowOffsetY = lift * 0.75 * z;
  }
  c.fillStyle = fill;
  shape();
  c.fill();
  c.restore();
}
export const poly = (c, pts, fill, lift = 0) => sheet(c, () => path(c, pts, true), fill, lift);
export const rect = (c, x, y, w, h, fill, lift = 0, r = 3) => sheet(c, () => { c.beginPath(); c.roundRect(x, y, w, h, r); }, fill, lift);
export const disc = (c, x, y, rx, ry, fill, lift = 0, a = 0) => sheet(c, () => { c.beginPath(); c.ellipse(x, y, rx, ry, a, 0, 7); }, fill, lift);
/** The border: a strip of white tape with red dashes along pts. from and to (0..1) cut it short, run moves the dashes. */
export function tape(c, pts, { w = 34, to = 1, run = 0 } = {}) {
  const long = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), all = long.reduce((a, b) => a + b, 0), out = [pts[0]];
  if (to <= 0) return;
  for (let i = 0, left = all * to; i < long.length && left > 0; left -= long[i++]) {
    const u = Math.min(1, left / long[i]);
    out.push([mix(pts[i][0], pts[i + 1][0], u), mix(pts[i][1], pts[i + 1][1], u)]);
  }
  const m = c.getTransform(), z = Math.hypot(m.a, m.b);
  c.save();
  c.lineJoin = 'round';
  c.shadowColor = 'rgba(8,30,34,.5)';
  c.shadowBlur = 7 * z; c.shadowOffsetX = 4 * z; c.shadowOffsetY = 6 * z;
  path(c, out);
  c.strokeStyle = WHITE; c.lineWidth = w; c.stroke();
  c.shadowColor = 'transparent';
  c.strokeStyle = RED; c.lineWidth = w * 0.59; c.setLineDash([w * 1.35, w * 0.65]); c.lineDashOffset = -run; c.stroke();
  c.restore();
}
/** Words on a sheet of their own, x and y are its middle. */
export function label(c, text, x, y, { size = 52, fill = WHITE, ink = INK, k = 1, lift = 10, a = 0, sub, small = size * 0.58 } = {}) {
  if (k <= 0.02) return;
  c.save();
  c.translate(x, y);
  c.rotate(a);
  c.scale(k, k);
  c.textAlign = 'center';
  c.font = `900 ${size}px Overpass`;
  const wide = c.measureText(text).width;
  c.font = `700 ${small}px Overpass`;
  const w = Math.max(wide, sub ? c.measureText(sub).width : 0) + Math.min(size, 70) * 0.9, h = size * (sub ? 1.15 : 1.45) + (sub ? small * 1.5 : 0);
  rect(c, -w / 2, -h / 2, w, h, fill, lift, 9);
  c.fillStyle = ink;
  if (sub) c.fillText(sub, 0, h / 2 - small * 0.55);
  c.font = `900 ${size}px Overpass`;
  c.fillText(text, 0, sub ? -h / 2 + size * 0.95 : size * 0.34);
  c.restore();
}
/** The title: each row on its own sheet, [text, is it the red one]. */
export function title(c, rows, k = () => 1, y = 158, size = 98) {
  rows.forEach(([s, hot], i) => {
    const u = k(i);
    if (u <= 0.02) return;
    c.save();
    c.font = `900 ${size}px Overpass`;
    c.textAlign = 'center';
    const w = c.measureText(s).width + 64;
    if (w > 1010) throw new Error(`the title row "${s}" is ${Math.round(w)} wide, 1010 fit`);
    c.translate(540, y + i * size * 1.45 + size * 0.65);
    c.scale(u, u);
    rect(c, -w / 2, -size * 0.65, w, size * 1.3, hot ? RED : WHITE, 14, 10);
    c.fillStyle = hot ? WHITE : INK;
    c.fillText(s, 0, size * 0.35);
    c.restore();
  });
}

// ---- the land
const MW = 405, MH = 720, BOX = [-270, -480, 1620, 2880]; // a shape is painted at a quarter of the size and reaches past the frame
/** Shapes that the layers should form. paint(g) draws greys in 1080x1920 units: black is deep water, white a summit,
 *  and nothing drawn leaves the hills. soft = how wide the steps around a shape are. yellow(g) marks the other country. */
export function form(paint, { soft = [6, 26, 60], yellow } = {}) {
  const draw = (f, blur) => {
    const cv = layer(MW, MH), g = cv.getContext('2d', { willReadFrequently: true });
    const src = layer(MW, MH), s = src.getContext('2d');
    s.scale(MW / BOX[2], MH / BOX[3]);
    s.translate(-BOX[0], -BOX[1]);
    f(s);
    g.filter = blur ? `blur(${blur / 4}px)` : 'none';
    g.drawImage(src, 0, 0);
    return g.getImageData(0, 0, MW, MH).data;
  };
  const sum = new Float32Array(MW * MH * 4), coats = soft.map((b) => draw(paint, b)), tint = yellow && draw(yellow, 3);
  for (let i = 0; i < MW * MH; i++) {
    let h = 0, a = 0;
    for (const d of coats) { h += (d[i * 4] / 255) * (d[i * 4 + 3] / 255); a += d[i * 4 + 3] / 255; }
    sum[i * 4] = h / coats.length;
    sum[i * 4 + 1] = a / coats.length;
    sum[i * 4 + 2] = tint ? tint[i * 4 + 3] / 255 : 0;
  }
  const half = new Uint16Array(sum.length);
  for (let i = 0; i < sum.length; i++) half[i] = THREE.DataUtils.toHalfFloat(sum[i]);
  const t = new THREE.DataTexture(half, MW, MH, THREE.RGBAFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
}
/** How far the border wanders from its straight part, which is between y0 and y1. The same sum is in the shader. */
const wander = (y, [y0, y1], amp) => amp * (Math.sin(y * 0.0052 + 1) + 0.4 * Math.sin(y * 0.013)) * smooth(0, 320, Math.max(y - y1, y0 - y));
/** The points of an upright border at x, straight behind a house and wandering above and below it. */
export const upright = (x, straight, amp = 110, y0 = -500, y1 = 2400) => Array.from({ length: 73 }, (_, i) => { const y = mix(y0, y1, i / 72); return [x + wander(y, straight, amp), y]; });

const HEAD = `
  uniform vec3 view; uniform sampler2D mapA, mapB; uniform vec4 seedA, seedB, flatA, flatB; uniform vec4 lineA, lineB; uniform float ampA, ampB, tintA, tintB; uniform vec3 wave; uniform float timeA, timeB;
  float ground(vec2 p, vec4 seed, vec4 fl, float t){
    vec2 q=p/seed.z+seed.xy; q+=.35*(vec2(vn(q*1.3+4.+t*.05),vn(q*1.3+17.-t*.04))-.5);
    float r=vn(q+vec2(8.3,2.1))*.62+vn(q*2.1+vec2(1.7,9.))*.27+vn(q*4.3)*.11; r=(r-.5)*1.45+.5+.012*sin(t*.9+p.y*.004);
    if(fl.w>0.) r=mix(r,fl.w,smoothstep(fl.z,fl.z*.45,length((p-fl.xy)*vec2(1.,1.15))));
    return r; }
  vec2 land(vec2 p, sampler2D map, vec4 seed, vec4 fl, vec4 line, float amp, float all, float t){
    vec4 m=texture2D(map,(p-vec2(-270.,-480.))/vec2(1620.,2880.));
    float h=ground(p,seed,fl,t); h=m.r+h*(1.-m.g)+(h-.5)*.30*m.g*seed.w;
    float s=m.b;
    if(line.w>0.){ float o=smoothstep(0.,320.,max(p.y-line.z,line.y-p.y)); float x=line.x+amp*(sin(p.y*.0052+1.)+.4*sin(p.y*.013))*o; s=clamp(.5+(x-p.x)/8.,0.,1.); }
    return vec2(h,max(s,all)); }`;
const FIELD = `
  p=(p-vec2(540.,960.))/view.z+view.xy; vec2 a=land(p,mapA,seedA,flatA,lineA,ampA,tintA,timeA);
  if(wave.z>0.){ vec2 b=land(p,mapB,seedB,flatB,lineB,ampB,tintB,timeB); float d=length(p-wave.xy)*view.z/1500.; float u=smoothstep(0.,.42,wave.z*1.44-d); a=mix(a,b,u); a.x+=.20*sin(3.1416*u); }
  rgba=vec4(1.); col=vec3(clamp(a.x,0.,.999),a.y,0.);`;
const PAPER = `
  vec2 px=vec2(1./1080.,-1./1920.); vec2 f0=texture2D(field,v).rg; float f=f0.x*9.; float w=max(fwidth(f),.0015); float i=floor(f); float a=clamp(fract(f)/w,0.,1.);
  vec3 g[9]; g[0]=hex(0x1c6f8c);g[1]=hex(0x2f93a8);g[2]=hex(0x6cc0bf);g[3]=hex(0xf2dfa6);g[4]=hex(0xa9cf6b);g[5]=hex(0x72b356);g[6]=hex(0x3f9150);g[7]=hex(0x2b7049);g[8]=hex(0xfdfcf7);
  vec3 y[9]; y[0]=g[0];y[1]=g[1];y[2]=g[2];y[3]=hex(0xfbeebb);y[4]=hex(0xffdf7a);y[5]=hex(0xfbc945);y[6]=hex(0xf0ae2c);y[7]=hex(0xd98d1f);y[8]=hex(0xfffaf0);
  int n=int(i), m=int(max(i-1.,0.)); float s=clamp((f0.y-.5)/max(fwidth(f0.y),.004)+.5,0.,1.);
  col=mix(mix(g[m],g[n],a),mix(y[m],y[n],a),s);
  float sh=0.; for(int k=1;k<=18;k++){ float q=float(k)*2.5; float o=floor(texture2D(field,v+vec2(-.62,-.78)*q*px).r*9.); if(o>i) sh=max(sh,1.-q/(17.*(o-i)+6.)); }
  float up=floor(texture2D(field,v+vec2(-2.4,-3.)*px).r*9.); if(up<i) col=mix(col,vec3(1.),.5);
  col*=1.-.55*clamp(sh,0.,1.);
  vec2 r=(p-vec2(540.,960.))/view.z+view.xy; col*=.95+.07*fbm(r*.35)+.05*(vn(r*vec2(.05,1.2))-.5);`;

function press(W, H) {
  const quad = (uniforms, body, head) => {
    const scene = new THREE.Scene();
    scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms, depthTest: false,
      vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 v; uniform float t; ${GLSL} ${head} void main(){ vec2 p=vec2(v.x*1080.,(1.-v.y)*1920.); vec4 rgba=vec4(1.); vec3 col=vec3(0.); ${body} gl_FragColor=vec4(col,1.); }` })));
    return scene;
  };
  const none = new THREE.DataTexture(new Uint8Array(4), 1, 1), v4 = () => ({ value: new THREE.Vector4() }), one = () => ({ value: 0 }), view = { value: new THREE.Vector3() }, t = one();
  none.needsUpdate = true;
  const u = { t, view, wave: { value: new THREE.Vector3() }, mapA: { value: none }, mapB: { value: none }, seedA: v4(), seedB: v4(), flatA: v4(), flatB: v4(), lineA: v4(), lineB: v4(), ampA: one(), ampB: one(), tintA: one(), tintB: one(), timeA: one(), timeB: one() };
  const target = new THREE.WebGLRenderTarget(W / 2, H / 2, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false }), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const field = quad(u, FIELD, HEAD), paper = quad({ t, view, field: { value: target.texture } }, PAPER, 'uniform vec3 view; uniform sampler2D field;');
  const set = (k, s, time) => {
    const x = s.border?.(time);
    u['map' + k].value = (s.map = typeof s.map === 'function' ? s.map() : s.map) || none;
    u['seed' + k].value.set(...s.seed, s.rough ?? 1);
    u['flat' + k].value.set(...(s.flat || [0, 0, 1, 0]));
    u['line' + k].value.set(x ?? 0, ...(s.straight || [0, 0]), x == null ? 0 : 1);
    u['amp' + k].value = s.amp ?? 110;
    u['tint' + k].value = s.yellow ?? 0;
    u['time' + k].value = time - (s.wrap ?? 0);
  };
  return (time, [x, y, z], now, next, go, heart) => {
    const r = renderer(W, H, { space: THREE.LinearSRGBColorSpace });
    t.value = time;
    view.value.set(x, y, z);
    set('A', now, time);
    if (next) set('B', next, time);
    u.wave.value.set(...heart, next ? go : 0);
    r.setRenderTarget(target); r.render(field, cam);
    r.setRenderTarget(null); r.render(paper, cam);
    return r.domElement;
  };
}

// ---- captions
function phrases(words, c) {
  const out = [];
  for (const said of words) {
    let now = [];
    for (const w of said) {
      const say = w.w.replace(/[.,]$/, '');
      if (now.length && (now.length === 4 || c.measureText([...now.map((x) => x.say), say].join(' ')).width > 800)) out.push(now), (now = []);
      now.push({ ...w, say });
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}
const BASE = 1454;

/** scenes: [{ name, whole, dur, seed: [x, y, size of the hills], flat: [x, y, radius, height], map, border: t => x, straight: [y0, y1],
 *  wrap: the length of the film, for a last scene whose land must meet the first,
 *  heart: [x, y] where the change starts, view: t => [x, y, zoom], draw(c, t, { in, out }) }]. `whole` = when the land is there. */
export function film(W, H, words, scenes) {
  K = W / 1080;
  const canvas = layer(W, H), c = canvas.getContext('2d'), land = press(W, H);
  scenes.forEach((s) => { s.dur ??= 0.7; s.from = s.whole - s.dur; });
  c.font = '700 62px Overpass';
  const rows = phrases(words, c);
  function caption(t) {
    const i = rows.findLastIndex((r) => t >= r[0].s - 0.04), r = rows[i];
    if (!r || t > Math.min(rows[i + 1]?.[0].s ?? 1e9, r.at(-1).e + 0.45)) return;
    c.save();
    c.font = '700 62px Overpass';
    c.textAlign = 'left';
    const laid = row(c, r.map((w) => w.say), 540, 20), x = laid[0][1] - 34, w = laid.at(-1)[1] + laid.at(-1)[2] + 34 - x, k = 0.93 + 0.07 * pop(t, r[0].s - 0.09, 0.16);
    c.translate(540, BASE - 20); c.scale(k, k); c.translate(-540, 20 - BASE);
    rect(c, x, BASE - 70, w, 98, WHITE, 12, 10);
    r.forEach((q, n) => {
      const on = t >= q.s - 0.04 && (n + 1 === r.length || t < r[n + 1].s - 0.04), [, X, l] = laid[n];
      c.fillStyle = on ? RED : t >= q.s - 0.04 ? INK : '#7d9197';
      c.fillText(q.say, X, BASE);
      if (on) c.fillRect(X, BASE + 11, l, 7);
    });
    c.restore();
  }
  function frame(t) {
    const i = Math.max(0, scenes.findLastIndex((s) => t >= s.from)), s = scenes[i], old = i && t < s.whole ? scenes[i - 1] : null, go = old ? clamp((t - s.from) / s.dur) : 1;
    const look = (q) => q.view?.(t) || [540, 960, 1], u = go * go * (3 - 2 * go), view = old ? look(old).map((v, k) => mix(v, look(s)[k], u)) : look(s);
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.drawImage(land(t, view, old || s, old && s, go, s.heart || [540, 960]), 0, 0, W, H);
    for (const q of old ? [old, s] : [s]) {
      c.setTransform(K, 0, 0, K, 0, 0);
      c.save();
      c.save();
      c.translate(540, 960); c.scale(view[2], view[2]); c.translate(-view[0], -view[1]);
      // the old things fold down in the first half of the change, the new ones stand up in the second
      const life = { in: q === s && old ? pop(go, 0.42, 0.58) : 1, out: q === old ? 1 - ramp(go, 0, 0.5) : 1 };
      life.k = life.in * life.out;
      if (life.k > 0.01) q.draw(c, t, life);
      c.restore();
      if (life.k > 0.01) q.over?.(c, t, life);
      c.restore();
    }
    c.setTransform(K, 0, 0, K, 0, 0);
    caption(t);
  }
  return { canvas, frame, scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })) };
}
