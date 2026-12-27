// The Body Signals character: a glass person with a skeleton, organs and a face, on a rig that can walk, sit and point.
// The look (colours, glass, font) comes from looks/body-signals.js. A video imports this and only decides the acting.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { solid, smin, ball, capsule, noise, clamp, GLSL } from './lib.js';

export const HOT = '#ff8a3d', ICE = '#dff6ff';
const V = (a) => new THREE.Vector3(...a), S = Math.abs;

/** Shared by everything that appears and leaves together. a: brightness. cut: the scan line, only what is below it shows. */
export const control = (a = 1, cut = 99) => ({ a: { value: a }, cut: { value: cut } });

const VERTEX = `
  #include <common>
  #include <skinning_pars_vertex>
  varying vec3 n,e,w,q;
  void main(){
    vec3 transformed=position, objectNormal=normal;
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <skinning_vertex>
    #ifdef USE_INSTANCING
      transformed=(instanceMatrix*vec4(transformed,1.)).xyz; objectNormal=mat3(instanceMatrix)*objectNormal;
    #endif
    vec4 W=modelMatrix*vec4(transformed,1.), m=viewMatrix*W;
    q=position; w=W.xyz; n=normalMatrix*objectNormal; e=-m.xyz; gl_Position=projectionMatrix*m;
  }`;
const HEAD = 'varying vec3 n,e,w,q; uniform vec3 k; uniform float a,cut;';

/** Glass: clear where you look straight through, bright where it turns away. The scan line glows where it cuts. */
export const glass = (color, power, gain, base = 0, ctl = control()) =>
  new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { k: { value: new THREE.Color(color) }, p: { value: power }, g: { value: gain }, b: { value: base }, a: ctl.a, cut: ctl.cut },
    vertexShader: VERTEX,
    fragmentShader: `${HEAD} uniform float p,g,b; void main(){ if(w.y>cut) discard; float f=1.-abs(dot(normalize(n),normalize(e))), l=exp(-(cut-w.y)*9.);
      gl_FragColor=vec4((k*(b+g*pow(f,p))+vec3(.75,.95,1.)*l*.5*(b+f))*a,1.); }`,
  });

/** Solid, lit, warm: only for what the story is about. crack: 0 to 1, light through the wall. */
export const organ = (color, alpha, ctl = control(), crack = { value: 0 }) =>
  new THREE.ShaderMaterial({
    transparent: true, side: THREE.FrontSide,
    uniforms: { k: { value: new THREE.Color(color) }, o: { value: alpha }, a: ctl.a, cut: ctl.cut, crack },
    vertexShader: VERTEX,
    fragmentShader: `${HEAD} uniform float o,crack; ${GLSL}
      void main(){ if(w.y>cut) discard; vec3 N=normalize(n),E=normalize(e); float f=1.-abs(dot(N,E)), s=pow(max(0.,dot(N,normalize(vec3(-.45,.6,.65)))),26.);
        float r=abs(fbm(q.xy*5.+q.z*3.)-.48), c=crack*smoothstep(.055*crack+.004,0.,r);
        gl_FragColor=vec4(k*(.62+.5*pow(f,1.6)+.25*N.y)+vec3(1.,.9,.7)*s*.8+vec3(1.,.95,.75)*c*1.3,max(mix(o,1.,pow(f,2.)),c)*min(a,1.)); }`,
  });

/** What is inside a vessel: cut off at level.value (world height), and the cut shows as its surface. */
export const liquid = (color, level, ctl = control(), clock = { value: 0 }) =>
  new THREE.ShaderMaterial({
    transparent: true, side: THREE.DoubleSide,
    uniforms: { k: { value: new THREE.Color(color) }, lv: level, a: ctl.a, cut: ctl.cut, t: clock },
    vertexShader: VERTEX,
    fragmentShader: `${HEAD} uniform float lv,t; void main(){ float top=lv+.012*sin(w.x*11.+t*5.)+.01*sin(w.z*9.-t*4.); if(w.y>top||w.y>cut) discard;
      vec3 N=normalize(n),E=normalize(e); float f=1.-abs(dot(N,E)), s=pow(max(0.,dot(N,normalize(vec3(-.45,.6,.65)))),30.);
      vec3 c=gl_FrontFacing?k*(.66+.4*pow(f,1.5)+.22*N.y)+vec3(1.,.9,.7)*s*.7+vec3(.35,.2,.05)*exp(-(top-w.y)*22.):k*1.05+vec3(.22,.2,.12);
      gl_FragColor=vec4(c,.94*min(a,1.)); }`,
  });

export const tube = (pts, r, n = 40, around = 10) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(V)), n, r, around);
/** Many pieces, one draw. */
export const merged = (list) => mergeGeometries(list.map((g) => {
  const c = g.index ? g.clone() : g;
  c.deleteAttribute('uv');
  return c;
}));
const moved = (g, x, y, z) => g.clone().translate(x, y, z);

// ---- the rig at rest: arms out at 40 degrees, so the skin of an arm never belongs to the ribs
const OUT = [Math.sin(0.7), -Math.cos(0.7)], UP = 1.3, FORE = 1.2, THIGH = 1.62, SHIN = 1.55;
export const J = { chest: [0, -0.45, -0.05], head: [0, 2.0, -0.02], shoulder: [0.93, 1.25, -0.05], hip: [0.42, -1.32, 0] };
J.elbow = [J.shoulder[0] + OUT[0] * UP, J.shoulder[1] + OUT[1] * UP, -0.05];
J.wrist = [J.elbow[0] + OUT[0] * FORE, J.elbow[1] + OUT[1] * FORE, -0.05];
J.knee = [0.46, J.hip[1] - THIGH, 0];
J.ankle = [0.46, J.knee[1] - SHIN, 0];

function skin() {
  const g = solid((X, y, z) => {
    const x = S(X);
    let d = ball(x, y, z, 0, 2.62, 0.05, 0.5, 0.86, 1.14, 1);
    d = smin(d, ball(x, y, z, 0, 2.28, 0.14, 0.3, 1, 1, 1), 0.25);
    d = smin(d, capsule(x, y, z, [0, 1.5, -0.05], [0, 2.2, -0.02], 0.27, 0.24), 0.2);
    d = smin(d, capsule(x, y, z, [0.1, 1.5, -0.05], [0.86, 1.3, -0.05], 0.2, 0.27), 0.35);
    d = smin(d, ball(x, y, z, 0.24, 0.85, 0, 0.72, 0.92, 1.05, 0.66), 0.4);
    d = smin(d, ball(x, y, z, 0, -0.15, 0, 0.72, 1, 1.2, 0.62), 0.5);
    d = smin(d, ball(x, y, z, 0.28, -1.0, 0, 0.66, 1, 0.95, 0.72), 0.45);
    d = smin(d, capsule(x, y, z, [0.42, -1.2, 0], J.knee, 0.48, 0.29), 0.2);
    d = smin(d, capsule(x, y, z, J.knee, J.ankle, 0.29, 0.17), 0.14);
    d = smin(d, capsule(x, y, z, [0.46, J.ankle[1] - 0.16, 0], [0.52, J.ankle[1] - 0.2, 0.52], 0.15, 0.12), 0.14);
    let a = capsule(x, y, z, J.shoulder, J.elbow, 0.27, 0.19);
    a = smin(a, capsule(x, y, z, J.elbow, J.wrist, 0.19, 0.12), 0.1);
    return smin(d, a, 0.16);
  }, [-2.85, -4.95, -0.95, 2.85, 3.4, 0.95], 0.05);
  return weighted(g);
}

/** Shorts, over the same hips and thighs. */
const shorts = () => weighted(solid((X, y, z) => {
  const x = S(X);
  let d = smin(ball(x, y, z, 0.28, -1.0, 0, 0.7, 1, 0.98, 0.74), capsule(x, y, z, [0.42, -1.2, 0], [0.46, -2.9, 0], 0.51, 0.36), 0.25);
  d = smin(d, ball(x, y, z, 0, -0.5, 0, 0.72, 1.02, 1.1, 0.68), 0.4);
  return Math.max(d, y + 0.72, -2.42 - y);
}, [-1.2, -2.6, -0.95, 1.2, -0.55, 0.95], 0.045));

/** Which bones carry which part of the surface. */
function weighted(g) {
  const segs = [[0, [0, -1.3, 0], [0, -0.75, 0], 0.62], [1, [0, 0.0, 0], [0, 1.3, 0], 0.66], [2, [0, 2.25, 0.05], [0, 2.9, 0.05], 0.4]];
  [-1, 1].forEach((s, i) => {
    const m = ([x, y, z]) => [x * s, y, z], b = 3 + i * 4;
    segs.push([b, m(J.shoulder), m(J.elbow), 0.23], [b + 1, m(J.elbow), m(J.wrist), 0.15], [b + 2, m(J.hip), m(J.knee), 0.38], [b + 3, m(J.knee), m(J.ankle), 0.22]);
  });
  const p = g.attributes.position, idx = new Uint16Array(p.count * 4), wt = new Float32Array(p.count * 4);
  for (let i = 0; i < p.count; i++) {
    const near = segs.map(([b, u, v, r]) => [b, capsule(p.getX(i), p.getY(i), p.getZ(i), u, v, r)]).sort((x, y) => x[1] - y[1]).slice(0, 4),
      w = near.map(([, d]) => Math.exp(-(d - near[0][1]) / 0.085)), sum = w.reduce((x, y) => x + y);
    near.forEach(([b], k) => { idx[i * 4 + k] = b; wt[i * 4 + k] = w[k] / sum; });
  }
  g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(idx, 4));
  g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(wt, 4));
  return g;
}

function handGeo(kind, s) {
  return solid((X, y, z) => {
    const x = X * s;
    let d = ball(x, y, z, 0, -0.17, 0, 0.17, 0.95, 1.1, 0.5);
    for (let f = 0; f < 4; f++) {
      const u = -0.105 + f * 0.07, long = [0.6, 0.65, 0.62, 0.54][f];
      if (kind === 'open') d = smin(d, capsule(x, y, z, [u, -0.28, 0], [u * 1.35, -long, 0.02], 0.045, 0.036), 0.03);
      else if (kind === 'point' && f === 0) d = smin(d, capsule(x, y, z, [u, -0.28, 0], [u, -0.72, 0], 0.05, 0.04), 0.03);
      else d = smin(d, capsule(x, y, z, [u, -0.33, 0.03], [u, -0.27, 0.15], 0.052, 0.045), 0.03);
    }
    return smin(d, kind === 'open' ? capsule(x, y, z, [-0.12, -0.1, 0.02], [-0.29, -0.32, 0.06], 0.05, 0.038) : capsule(x, y, z, [-0.1, -0.12, 0.06], [-0.02, -0.28, 0.17], 0.05, 0.042), 0.05);
  }, [-0.42, -0.85, -0.25, 0.42, 0.12, 0.35], 0.025);
}
function handBones(kind, s) {
  const list = [];
  for (let f = 0; f < 4; f++) {
    const u = (-0.105 + f * 0.07) * s, far = kind === 'open' || (kind === 'point' && f === 0);
    list.push(tube(far ? [[u * 0.5, -0.02, 0], [u, -0.28, 0], [u * 1.25, -[0.56, 0.61, 0.58, 0.5][f], 0.01]] : [[u * 0.5, -0.02, 0], [u, -0.3, 0.02], [u, -0.27, 0.14]], 0.014, 14, 6));
  }
  return merged(list);
}

function skeleton() {
  const parts = {};
  const skull = solid((X, y, z) => { const x = S(X); let d = ball(x, y, z, 0, 2.74, 0, 0.41, 0.88, 1, 1.08); d = smin(d, ball(x, y, z, 0, 2.34, 0.17, 0.2, 1, 0.85, 1), 0.15); d = -smin(-d, ball(x, y, z, 0.17, 2.64, 0.42, 0.14), 0.04); return -smin(-d, ball(x, y, z, 0, 2.47, 0.46, 0.05, 1, 1.3, 1), 0.03); }, [-0.6, 2, -0.65, 0.6, 3.3, 0.65], 0.028);
  parts.head = [skull];
  const chest = [], pelvis = [];
  for (let i = 0; i < 24; i++) {
    const y = 2.08 - i * 0.142, z = -0.2 + 0.11 * Math.sin(i * 0.33 + 2.5), w = 0.085 + 0.0035 * i;
    (y < -0.6 ? pelvis : chest).push(moved(solid((x, b, c) => smin(capsule(x, b, c, [0, -0.03, 0], [0, 0.03, 0], w), capsule(S(x), b, c, [0, 0, -0.06], [w * 1.8, 0.01, -0.12], 0.028), 0.03), [-0.4, -0.2, -0.3, 0.4, 0.2, 0.25], 0.034), 0, y, z));
  }
  for (let i = 0; i < 10; i++) for (const s of [-1, 1]) {
    const y = 1.5 - i * 0.165, w = 0.36 + 0.37 * Math.sin(Math.min(1, (i + 1.2) / 6.5) * 1.57), low = 0.2 + i * 0.035, end = i < 7 ? 0.1 : 0.32 + (i - 7) * 0.13;
    chest.push(tube([[s * 0.09, y, -0.24], [s * w * 0.72, y + 0.03, -0.36], [s * w, y - low * 0.45, -0.02], [s * w * 0.72, y - low, 0.36], [s * end, y - low * (i < 7 ? 0.75 : 1), 0.45]], 0.034, 36, 8));
  }
  chest.push(solid((x, y, z) => capsule(x, y, z, [0, 1.36, 0.44], [0, 0.62, 0.5], 0.07, 0.055), [-0.2, 0.4, 0.3, 0.2, 1.5, 0.65], 0.03));
  for (const s of [-1, 1]) {
    chest.push(tube([[s * 0.08, 1.42, 0.36], [s * 0.45, 1.52, 0.24], [s * 0.86, 1.36, -0.02]], 0.045, 24, 8));
    pelvis.push(solid((X, y, z) => { const x = X * s; let d = Math.max(ball(x, y, z, 0.36, -0.86, -0.08, 0.5, 0.82, 1, 0.62), -ball(x, y, z, 0.26, -0.7, 0.14, 0.44, 0.9, 1.05, 0.72)); d = smin(d, capsule(x, y, z, [0.5, -1.2, 0.02], [0.08, -1.32, 0.3], 0.075, 0.06), 0.09); return smin(d, capsule(x, y, z, [0.48, -1.22, 0], [0.26, -1.62, 0], 0.075, 0.06), 0.09); }, [-1, -1.85, -0.6, 1, -0.2, 0.6], 0.036));
  }
  parts.chest = chest;
  parts.pelvis = pelvis;
  // limbs, drawn along -y from their joint; the rig turns them to the rest direction
  const long = (len, r, head, foot) => solid((x, y, z) => { let d = capsule(x, y, z, [0, -0.05, 0], [0, -len + 0.05, 0], r); d = smin(d, ball(x, y, z, 0, -0.03, 0, head), 0.08); return smin(d, ball(x, y, z, 0, -len + 0.06, 0, foot, 1.2, 1, 1), 0.08); }, [-0.24, -len - 0.2, -0.24, 0.24, 0.24, 0.24], 0.034);
  parts.upper = [long(UP, 0.056, 0.12, 0.085)];
  parts.fore = [tube([[0.045, -0.04, 0], [0.06, -0.6, 0.02], [0.05, -FORE + 0.08, 0]], 0.036, 24, 8), tube([[-0.045, -0.02, 0], [-0.05, -0.6, -0.02], [-0.045, -FORE + 0.08, 0]], 0.038, 24, 8)];
  parts.thigh = [long(THIGH, 0.08, 0.13, 0.13), new THREE.SphereGeometry(0.1, 14, 10).translate(0, -THIGH + 0.02, 0.17)];
  parts.shin = [long(SHIN, 0.062, 0.11, 0.09), tube([[0.09, -0.15, -0.04], [0.11, -0.8, -0.04], [0.08, -SHIN + 0.05, -0.02]], 0.026, 20, 6), ...[0, 1, 2, 3].map((i) => tube([[-0.05 + i * 0.035, -SHIN - 0.08, 0.06], [-0.07 + i * 0.05, -SHIN - 0.16, 0.34], [-0.09 + i * 0.065, -SHIN - 0.2, 0.56]], 0.021, 14, 6))];
  return Object.fromEntries(Object.entries(parts).map(([k, l]) => [k, merged(l)]));
}

const insides = {
  lungs: () => merged([-1, 1].map((s) => solid((X, y, z) => { const x = X * s; let d = smin(ball(x, y, z, 0.36, 0.55, 0, 0.36, 0.78, 1.3, 0.85), ball(x, y, z, 0.27, 1.0, 0, 0.24, 0.8, 1.3, 0.9), 0.2); return d + 0.01 * noise(x * 8, y * 8, z * 8); }, [-0.8, -0.1, -0.5, 0.8, 1.5, 0.5], 0.04))),
  heart: () => solid((x, y, z) => { let d = smin(ball(x, y, z, 0.1, 0.62, 0.2, 0.2, 0.95, 1.1, 0.9), ball(x, y, z, 0.17, 0.42, 0.24, 0.14), 0.16); return smin(d, capsule(x, y, z, [0.04, 0.8, 0.16], [0, 1.05, 0.08], 0.07, 0.06), 0.08); }, [-0.3, 0.1, -0.15, 0.55, 1.2, 0.6], 0.03),
  gut: () => tube(Array.from({ length: 40 }, (_, i) => { const r = Math.floor(i / 5), k = i % 5, dir = r % 2 ? 4 - k : k; return [-0.36 + dir * 0.18, 0.02 - r * 0.092 - k * 0.012, 0.2 + 0.07 * Math.sin(i * 2.1)]; }), 0.052, 220, 8),
  kidneys: () => merged([-1, 1].map((s) => solid((X, y, z) => { const x = X * s; return -smin(-ball(x, y, z, 0.38, 0.02, -0.12, 0.25, 0.72, 1.22, 0.7), ball(x, y, z, 0.2, 0, -0.1, 0.12), 0.09); }, [-0.8, -0.45, -0.45, 0.8, 0.5, 0.25], 0.028))),
  brain: () => solid((X, y, z) => { const x = S(X), f = noise(X * 9 + 3, y * 9, z * 9), g = noise(X * 5, y * 6 + 9, z * 5); let d = ball(x, y, z, 0.12, 2.8, -0.02, 0.27, 0.92, 0.98, 1.25); d = smin(d, ball(x, y, z, 0.08, 2.6, -0.2, 0.13), 0.06); return d + 0.05 * S(f) + 0.035 * S(g) - 0.028 + 0.03 * Math.exp(-((x / 0.025) ** 2)); }, [-0.45, 2.4, -0.45, 0.45, 3.15, 0.42], 0.019),
};

export const PATH = [[0.02, -0.95, 0.0], [0.05, -0.4, -0.02], [-0.03, 0.4, 0.05], [0.03, 1.3, 0.02], [0, 2.1, 0.02], [0.02, 2.62, 0]];
export const NECK = [0, -1.47, 0.12]; // the outlet of the bladder: it grows from here

const wall = (o) => (x, y, z) => smin(ball(x, y, z, 0, 0.37, 0.02, 0.43 + o, 1.02, 0.9, 0.86), capsule(x, y, z, [0, 0.07, 0], [0, -0.19, -0.02], 0.1 + o * 0.6, 0.055 + o * 0.6), 0.14) + 0.006 * noise(x * 9, y * 9, z * 9);

const CLOTH = `${HEAD} uniform float wet; ${GLSL} void main(){ if(w.y>cut) discard; float f=1.-abs(dot(normalize(n),normalize(e))), hem=smoothstep(.06,.02,min(abs(q.y+.78),abs(q.y+2.36)));
  float d=length((q-vec3(0.,-1.62,.3))*vec3(1.,.72,.8)), stain=smoothstep(.04,-.04,d-wet*(1.+.16*sin(atan(q.y+1.6,q.x)*5.)));
  vec3 c=vec3(.6,.86,1.)*(.025+.3*pow(f,1.9)+.2*hem); gl_FragColor=vec4(mix(c,vec3(1.,.30,.03)*(.24+.4*f),stain)*a,1.); }`;

const EYE = {
  vertexShader: 'varying vec3 n,q,e; varying float h; void main(){ q=normalize(position); h=(modelMatrix*vec4(position,1.)).y; n=normalMatrix*normal; vec4 m=modelViewMatrix*vec4(position,1.); e=-m.xyz; gl_Position=projectionMatrix*m; }',
  fragmentShader: `varying vec3 n,q,e; uniform vec3 look; uniform float lid,low,a,cut; varying float h; void main(){ if(h>cut) discard; float d=acos(clamp(dot(q,normalize(look)),-1.,1.)), f=1.-abs(dot(normalize(n),normalize(e)));
    vec3 c=mix(vec3(.86,.96,1.),vec3(.2,.55,.75),pow(f,2.)); c=mix(c,vec3(.10,.42,.62),smoothstep(.56,.5,d)); c=mix(c,vec3(.005,.03,.05),smoothstep(.34,.29,d));
    c+=smoothstep(.17,.1,distance(q,normalize(look+vec3(-.25,.28,0.))))*.9;
    float shut=max(smoothstep(-.03,.03,q.y-lid),smoothstep(-.03,.03,low-q.y)); c=mix(c,vec3(.07,.27,.37)+vec3(.2,.5,.62)*pow(f,1.4),shut); gl_FragColor=vec4(c,.97*min(a,1.)); }`,
};

let made;
const quat = () => new THREE.Quaternion(), DOWN = V([0, -1, 0]);

/** A person. pose() takes targets, not angles: where the wrists and ankles are, and which way elbows and knees go. */
export class Figure {
  constructor({ ctl = control(), organs = true, clock = { value: 0 } } = {}) {
    made ??= { skin: skin(), bones: skeleton(), hands: {} };
    this.ctl = ctl;
    this.root = new THREE.Group();
    const bones = (this.bones = {}), list = [];
    const bone = (name, parent, at) => {
      const b = new THREE.Bone();
      b.userData.rest = V(at);
      b.position.copy(b.userData.rest).sub(parent ? parent.userData.rest : V([0, 0, 0]));
      (parent || this.root).add(b);
      bones[name] = b;
      list.push(b);
      return b;
    };
    const pelvis = bone('pelvis', null, [0, -0.9, 0]), chest = bone('chest', pelvis, J.chest);
    bone('head', chest, J.head);
    this.side = [-1, 1].map((s) => {
      const m = ([x, y, z]) => [x * s, y, z], u = bone('upper' + s, chest, m(J.shoulder)), f = bone('fore' + s, u, m(J.elbow)), t = bone('thigh' + s, pelvis, m(J.hip)), h = bone('shin' + s, t, m(J.knee));
      return { s, u, f, t, h, arm: V([OUT[0] * s, OUT[1], 0]), leg: V(J.knee).sub(V(J.hip)).multiply(V([s, 1, 1])).normalize(), shin: DOWN.clone() };
    });
    const mSkin = glass('#2f9fd0', 2.4, 0.95, 0.02, ctl), mBone = glass('#9fdcf2', 1.4, 0.36, 0.05, ctl);
    this.root.updateMatrixWorld(true);
    const body = new THREE.SkinnedMesh(made.skin, mSkin);
    body.frustumCulled = false;
    this.root.add(body);
    body.bind((this.skeleton = new THREE.Skeleton(list)), new THREE.Matrix4());
    const put = (parent, g, m, at) => { const q = new THREE.Mesh(g, m); q.position.copy(at ? V(at) : parent.userData.rest.clone().negate()); parent.add(q); return q; };
    this.put = put;
    for (const k of ['head', 'chest', 'pelvis']) put(bones[k], made.bones[k], mBone);
    for (const d of this.side) {
      const turn = quat().setFromUnitVectors(DOWN, d.arm);
      put(d.u, made.bones.upper, mBone, [0, 0, 0]).quaternion.copy(turn);
      put(d.f, made.bones.fore, mBone, [0, 0, 0]).quaternion.copy(turn);
      put(d.t, made.bones.thigh, mBone, [0, 0, 0]).quaternion.setFromUnitVectors(DOWN, d.leg);
      put(d.h, made.bones.shin, mBone, [0, 0, 0]);
      d.hand = new THREE.Group();
      d.hand.position.copy(d.arm).multiplyScalar(FORE);
      d.hand.scale.setScalar(1.12);
      d.f.add(d.hand);
      d.hands = {};
      for (const kind of ['open', 'point', 'fist']) {
        const g = (made.hands[kind + d.s] ??= [handGeo(kind, d.s), handBones(kind, d.s)]), h = (d.hands[kind] = new THREE.Group());
        h.add(new THREE.Mesh(g[0], mSkin), new THREE.Mesh(g[1], mBone));
        d.hand.add(h);
      }
    }
    this.face(bones.head, ctl, put);
    if (organs) this.organs(ctl, put, clock);
  }

  /** Returns the uniforms: wet.value is how far the stain has spread. */
  dress(ctl) {
    made.shorts ??= shorts();
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { k: { value: new THREE.Color(1, 1, 1) }, a: ctl.a, cut: ctl.cut, wet: { value: 0 } }, vertexShader: VERTEX, fragmentShader: CLOTH }), q = new THREE.SkinnedMesh(made.shorts, m);
    q.frustumCulled = false;
    this.root.add(q);
    q.bind(this.skeleton, new THREE.Matrix4());
    return m.uniforms;
  }

  face(head, ctl, put) {
    const lit = glass('#bfeeff', 0.8, 0.5, 0.5, ctl);
    this.eyes = [-1, 1].map((s) => {
      const m = new THREE.ShaderMaterial({ transparent: true, uniforms: { look: { value: V([0, 0, 1]) }, lid: { value: 0.8 }, low: { value: -0.95 }, a: ctl.a, cut: ctl.cut }, ...EYE });
      const q = put(head, (made.eye ??= new THREE.SphereGeometry(0.128, 28, 20)), m, [s * 0.175, 0.64, 0.4]);
      q.renderOrder = 8;
      return m.uniforms;
    });
    this.brows = [-1, 1].map((s) => { const q = put(head, (made.brow ??= tube([[-0.13, -0.012, 0], [0, 0.022, 0.02], [0.13, -0.012, 0]], 0.021, 14, 8)), lit, [s * 0.18, 0.86, 0.45]); q.renderOrder = 9; return q; });
    this.mouth = put(head, (made.mouth ??= tube([[-0.15, 0.045, -0.03], [-0.08, -0.012, 0.0], [0, -0.032, 0.01], [0.08, -0.012, 0.0], [0.15, 0.045, -0.03]], 0.019, 20, 8)), lit, [0, 0.3, 0.45]);
    this.gasp = put(head, (made.gasp ??= new THREE.TorusGeometry(0.07, 0.019, 10, 26)), lit, [0, 0.3, 0.45]);
  }

  organs(ctl, put, clock) {
    const { chest, pelvis, head } = this.bones, cold = glass('#4fc3e8', 1.7, 0.3, 0.025, ctl);
    this.heart = put(chest, insides.heart(), glass('#7fe0ff', 1.3, 0.5, 0.08, ctl));
    put(chest, insides.lungs(), cold);
    put(chest, insides.gut(), glass('#4fc3e8', 1.4, 0.22, 0.02, ctl));
    this.warm = control();
    put(chest, insides.kidneys(), glass('#ff9a55', 1.5, 0.8, 0.16, this.warm));
    for (const s of [-1, 1]) put(chest, tube([[s * 0.24, 0, -0.1], [s * 0.22, -0.4, -0.06], [s * 0.3, -0.75, 0], [s * 0.19, -1.02, 0.08]], 0.026), glass('#ffb070', 1, 0.7, 0.4, this.warm));
    this.brainHeat = { value: new THREE.Color('#5fc8ee') };
    this.brain = put(head, insides.brain(), glass('#5fc8ee', 1.2, 0.5, 0.06, ctl));
    this.brain.material.uniforms.k = this.brainHeat;
    this.nerve = control();
    put(chest, tube(PATH, 0.014, 160, 8), glass('#ffb45e', 0.4, 0.5, 0.6, this.nerve));
    this.path = new THREE.CatmullRomCurve3(PATH.map(V));
    this.pulses = Array.from({ length: 7 }, () => put(chest, (made.pulse ??= new THREE.SphereGeometry(0.055, 14, 10)), glass('#ffc46a', 0.4, 0.6, 1, this.nerve)));
    // the bladder hangs on a pivot at its outlet
    this.bladder = { ctl: control(), crack: { value: 0 }, level: { value: 0 }, pivot: new THREE.Group() };
    const b = this.bladder;
    b.pivot.position.copy(V(NECK).sub(pelvis.userData.rest));
    pelvis.add(b.pivot);
    const B = [-0.62, -0.38, -0.55, 0.62, 0.95, 0.6];
    b.inside = new THREE.Mesh(solid(wall(-0.05), B, 0.022), liquid('#ffb52e', b.level, b.ctl, clock));
    b.inside.renderOrder = 5;
    b.wall = new THREE.Mesh(solid(wall(0), B, 0.022), organ('#ff5a1f', 0.3, b.ctl, b.crack));
    b.wall.renderOrder = 6;
    b.pivot.add(b.inside, b.wall);
    // the muscle that holds it shut: a bundle of rings
    this.ring = new THREE.Group();
    this.ring.position.set(0, NECK[1] - 0.3 - pelvis.userData.rest.y, 0.1);
    pelvis.add(this.ring);
    this.ringCtl = control();
    const fibres = [];
    for (let i = 0; i < 9; i++) { const u = (i % 3) - 1, v = Math.floor(i / 3); const g = new THREE.TorusGeometry(0.085 + v * 0.036, 0.021, 10, 40); g.rotateX(Math.PI / 2 + 0.06 * Math.sin(i * 4)); g.translate(0, u * 0.042, 0); fibres.push(g); }
    const m = new THREE.Mesh(merged(fibres), organ('#ff6a2a', 0.92, this.ringCtl));
    m.renderOrder = 7;
    this.ring.add(m);
    put(pelvis, tube([[0, NECK[1] - 0.1, 0.1], [0, NECK[1] - 0.3, 0.1], [0, NECK[1] - 0.62, 0.13]], 0.045, 20), glass('#ffb070', 1.2, 0.5, 0.1, this.ringCtl));
  }

  /** size: 1 is comfortable. fill: 0 to 1 of the inside. */
  setBladder(size, fill, a = 1, crack = 0) {
    const b = this.bladder;
    b.pivot.scale.set(size, size * 0.98, size);
    b.pivot.updateWorldMatrix(true, false);
    const lo = V([0, -0.02, 0]).applyMatrix4(b.pivot.matrixWorld).y, hi = V([0, 0.72, 0]).applyMatrix4(b.pivot.matrixWorld).y;
    b.level.value = lo + (hi - lo) * fill;
    b.ctl.a.value = a;
    b.crack.value = crack;
    b.pivot.visible = a > 0.01;
  }

  setPulses(t, speed, on = 1) {
    this.nerve.a.value = 0.35 + 0.65 * on;
    this.pulses.forEach((p, i) => {
      const u = (i / this.pulses.length + t * speed) % 1;
      p.position.copy(this.path.getPoint(u)).sub(this.bones.chest.userData.rest);
      p.scale.setScalar(on * (0.6 + 0.4 * Math.sin(Math.PI * u)));
      p.visible = on > 0.02;
    });
  }

  /** p: { at, turn, lean:[x,y,z], hips:[x,y,z], head:[x,y,z], wrists:[[..],[..]], elbows, ankles, knees, hands:[kind,kind], palms:[dir|null], roll }
   *  Wrists are in the chest's frame at rest; ankles stay where they are put while the hips move. */
  pose(p) {
    const { pelvis, chest, head } = this.bones, inv = quat();
    this.root.position.set(...p.at);
    this.root.rotation.y = p.turn;
    pelvis.position.copy(pelvis.userData.rest).add(V(p.shift));
    pelvis.rotation.set(...p.hips);
    chest.rotation.set(...p.lean);
    head.rotation.set(...p.head);
    const limb = (from, target, hint, l1, l2) => {
      const d = target.clone().sub(from), len = clamp(d.length(), 0.4, l1 + l2 - 0.015), u = d.normalize(), side = hint.clone().addScaledVector(u, -hint.dot(u)).normalize(),
        c = clamp((l1 * l1 + len * len - l2 * l2) / (2 * l1 * len), -1, 1), mid = u.clone().multiplyScalar(l1 * c).addScaledVector(side, l1 * Math.sqrt(1 - c * c));
      return [mid.clone().normalize(), u.multiplyScalar(len).sub(mid).normalize()];
    };
    this.side.forEach((d, i) => {
      const from = d.u.userData.rest, [a, b] = limb(from, V(p.wrists[i]), V(p.elbows[i]), UP, FORE);
      d.u.quaternion.setFromUnitVectors(d.arm, a);
      const world = quat().setFromUnitVectors(d.arm, b);
      d.f.quaternion.copy(d.u.quaternion).invert().multiply(world);
      const way = p.palms[i] ? V(p.palms[i]).normalize() : b;
      d.hand.quaternion.copy(world).invert().multiply(quat().setFromUnitVectors(DOWN, way)).multiply(quat().setFromAxisAngle(DOWN, p.roll[i]));
      for (const k in d.hands) d.hands[k].visible = k === p.hands[i];
      // legs: the target is where the foot stands, seen from the hips
      inv.copy(pelvis.quaternion).invert();
      const ankle = V(p.ankles[i]).sub(pelvis.position).applyQuaternion(inv), hip = d.t.position, [e, f] = limb(hip, ankle, V(p.knees[i]).applyQuaternion(inv), THIGH, SHIN);
      d.t.quaternion.setFromUnitVectors(d.leg, e);
      d.h.quaternion.copy(d.t.quaternion).invert().multiply(quat().setFromUnitVectors(d.shin, f));
    });
    this.root.updateMatrixWorld(true);
  }

  /** look: [x, y] about -1 to 1. lid: 1 open, -1 shut. brow: above 0 worried, below angry. smile: 1 to -1. gasp: 0 to 1. */
  express({ look = [0, 0], lid = 0.8, low = -0.95, brow = 0, lift = 0, smile = 0.4, gasp = 0 }) {
    for (const u of this.eyes) { u.look.value.set(look[0] * 0.6, look[1] * 0.5, 1); u.lid.value = lid; u.low.value = low; }
    this.brows.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * brow * 0.55; b.position.y = 0.86 + lift * 0.09; });
    const s = Math.abs(smile) < 0.08 ? 0.08 : smile;
    this.mouth.scale.set(1 - 0.25 * gasp, s * 1.5, 1);
    this.mouth.visible = gasp < 0.35;
    this.gasp.visible = gasp >= 0.35;
    this.gasp.scale.set(0.8 + 0.3 * gasp, 0.7 + 0.8 * gasp, 1);
  }
}
