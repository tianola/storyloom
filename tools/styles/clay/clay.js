// Plasticine film: the material, the kneading from one scene to the next, the stage and the words on the picture.
// Everything in the 3D set moves twelve times a second, like stop motion. Captions keep the film's own rate.
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { solid, noise, rng, clamp, mix, smooth, box } from '../lib.js';

export const POSES = 12;
export const INK = {
  teal: '#35b3a2', table: '#f7b844', cream: '#fff0cf', red: '#f0402f', blue: '#2b59c9', white: '#fbf7ee', skin: '#f3ab7c', dark: '#33272f', moon: '#e9e2cf',
  yellow: '#ffd23f', orange: '#ff7a33', night: '#33408f', grey: '#a9a6a8', green: '#58b04a', pink: '#ff9d96', mouth: '#7a1620', gold: '#e2a52c',
};
const v3 = (a) => new THREE.Vector3(...a);

// ---- kneading: the whole set is pulled into one ball at uC, and the next set comes out of the same ball
const knead = { uK: { value: 0 }, uC: { value: v3([0, 2.7, 0.6]) }, uR: { value: 0.9 }, uSquash: { value: 1 }, uTurn: { value: 0 } },
  boil = { value: 0 };
const VERT = `uniform float uK,uR,uSquash,uTurn,uLate; uniform vec3 uC;`;
const MOVE = `
  vec4 wp4=vec4(transformed,1.);
  #ifdef USE_INSTANCING
    wp4=instanceMatrix*wp4;
  #endif
  wp4=modelMatrix*wp4;
  float kq=clamp(uK*1.45-uLate*.45,0.,1.); kq=kq*kq*(3.-2.*kq);
  vec3 kd=wp4.xyz-uC; float ka=uTurn*kq;
  kd=vec3(kd.x*cos(ka)-kd.y*sin(ka),kd.x*sin(ka)+kd.y*cos(ka),kd.z);
  float kl=length(kd)+1e-4;
  wp4.xyz=uC+kd*mix(1.,uR/(uR+kl)*.8,kq)*mix(vec3(1.),vec3(2.-uSquash,uSquash,1.),kq);
  vec4 mvPosition=viewMatrix*wp4; gl_Position=projectionMatrix*mvPosition;`;

/** Plasticine: matt, with pressed dents and thumb ridges. size = how large the marks are. `swirl` = a second colour kneaded in. */
export function clay(color, size = 1, { fixed = false, swirl = null, late = 0, gloss = 0.12 } = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.62 - gloss * 0.4, sheen: 0.35, sheenRoughness: 0.5, sheenColor: new THREE.Color('#ffffff'), clearcoat: gloss, clearcoatRoughness: 0.55 });
  m.userData.late = { value: late };
  const own = { uLate: m.userData.late, uSwirl: { value: new THREE.Color(swirl || color) }, uBoil: fixed ? { value: 0 } : boil };
  m.userData.swirl = own.uSwirl;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, knead, own);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vO; ${VERT}`).replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
    if (!fixed)
      s.vertexShader = s.vertexShader
        .replace('#include <project_vertex>', MOVE)
        .replace('#include <worldpos_vertex>', 'vec4 worldPosition=wp4;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vO; uniform float uBoil; uniform vec3 uSwirl;
        float hh(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
        float nn(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z); }
        float press(vec3 p){ p/=${size.toFixed(2)}; float d=nn(p*4.2)*.052+nn(p*11.)*.013; vec3 i=floor(p*1.7+.5),c=i+.15*vec3(nn(i*7.),nn(i*5.+3.),0.); float r=length(p*1.7-c); d+=.0026*sin(r*95.+6.*nn(p*6.))*smoothstep(.34,.14,r)*step(.45,nn(i*3.)); return d*${size.toFixed(2)}; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${swirl ? 'diffuseColor.rgb=mix(diffuseColor.rgb,uSwirl,smoothstep(.42,.52,nn(vO*2.3+1.4*nn(vO*3.1))));' : ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { vec3 q=vO+uBoil; float e=.012, h0=press(q); vec3 g=vec3(press(q+vec3(e,0,0))-h0,press(q+vec3(0,e,0))-h0,press(q+vec3(0,0,e))-h0)/e; vec3 w=normalize((viewMatrix*vec4(g,0.)).xyz+1e-6)*length(g); normal=normalize(normal-(w-dot(w,normal)*normal)*1.15); }`);
  };
  m.customProgramCacheKey = () => `clay${size.toFixed(2)}${fixed}${!!swirl}`;
  return m;
}
function shadowOf(material) {
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  d.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, knead, { uLate: material.userData.late });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VERT}`).replace('#include <project_vertex>', MOVE);
  };
  d.customProgramCacheKey = () => 'clay-shadow';
  return d;
}

// ---- parts
const seen = new Map();
/** A solid that is meshed once per key, however many times it is used. */
export const mould = (key, f, bounds, step = 0.028) => {
  if (!seen.has(key)) seen.set(key, solid(f, bounds, step));
  return seen.get(key);
};
const late = rng(11);
export function add(parent, geometry, color, { size = 0.6, at = [0, 0, 0], turn = [0, 0, 0], scale = 1, ...rest } = {}) {
  const material = clay(color, size, { late: late(), ...rest }),
    m = new THREE.Mesh(geometry, material);
  m.position.set(...at);
  m.rotation.set(...turn);
  Array.isArray(scale) ? m.scale.set(...scale) : m.scale.setScalar(scale);
  m.castShadow = m.receiveShadow = true;
  m.frustumCulled = false;
  if (!rest.fixed) m.customDepthMaterial = shadowOf(material);
  parent.add(m);
  return m;
}
export const group = (parent, at = [0, 0, 0], scale = 1, turn = [0, 0, 0]) => {
  const g = new THREE.Group();
  g.position.set(...at);
  g.scale.setScalar(scale);
  g.rotation.set(...turn);
  parent.add(g);
  return g;
};
const SPHERE = new THREE.SphereGeometry(1, 30, 22);
export const bead = (parent, r, color, at, o = {}) => add(parent, SPHERE, color, { size: 0.4, at, scale: r, ...o });
/** Many small balls. set(i, x, y, z, r) places one, r = 0 hides it; done() after the last. */
export function beads(parent, n, color, o = {}, geometry = new THREE.SphereGeometry(1, 12, 9)) {
  const material = clay(color, 0.4, { late: 0.5, ...o }),
    m = new THREE.InstancedMesh(geometry, material, n),
    M = new THREE.Matrix4();
  m.castShadow = m.receiveShadow = true;
  m.frustumCulled = false;
  m.customDepthMaterial = shadowOf(material);
  for (let i = 0; i < n; i++) m.setMatrixAt(i, M.makeScale(0, 0, 0));
  parent.add(m);
  return { mesh: m, set: (i, x, y, z, r) => (Array.isArray(r) ? M.makeScale(...r) : M.makeScale(r, r, r), m.setMatrixAt(i, M.setPosition(x, y, z))), done: () => (m.instanceMatrix.needsUpdate = true) };
}
/** A rolled string of clay through points that change with every pose. */
export function string(parent, color, r, o = {}) {
  const g = group(parent),
    m = add(g, new THREE.BufferGeometry(), color, { size: 0.5, ...o }),
    ends = [0, 1].map(() => bead(g, r, color, [0, 0, 0]));
  ends.forEach((e) => ((e.material = m.material), (e.customDepthMaterial = m.customDepthMaterial)));
  return {
    g, mesh: m,
    set(points, wob = 0, seed = 0) {
      const p = points.map(v3);
      let long = 0;
      for (let i = 1; i < p.length; i++) long += p[i].distanceTo(p[i - 1]);
      g.visible = long > 0.02;
      if (!g.visible) return;
      const c = new THREE.CatmullRomCurve3(p, false, 'centripetal'),
        n = Math.max(6, Math.round(long * 9));
      m.geometry.dispose();
      m.geometry = new THREE.TubeGeometry(c, n, r, 12);
      if (wob) {
        const a = m.geometry.attributes.position;
        for (let i = 0; i < a.count; i++) a.setXYZ(i, a.getX(i) + wob * noise(a.getX(i) * 7 + seed, a.getY(i) * 7), a.getY(i) + wob * noise(a.getY(i) * 7, seed + 5), a.getZ(i));
      }
      ends[0].position.copy(p[0]);
      ends[1].position.copy(p.at(-1));
    },
  };
}
let font;
/** Letters pressed out of clay, one mesh a letter so they can drop in one by one; x is the middle. */
export function letters(parent, s, size, at, color, o = {}) {
  const g = group(parent, at),
    all = [];
  let x = 0;
  for (const ch of s) {
    const adv = (font.data.glyphs[ch] || font.data.glyphs['?']).ha * (size / font.data.resolution);
    if (ch !== ' ') {
      const geo = new TextGeometry(ch, { font, size, depth: 0.12, curveSegments: 8, bevelEnabled: true, bevelThickness: size * 0.17, bevelSize: size * 0.1, bevelSegments: 5 });
      const m = add(g, geo, color, { size: 0.7, at: [x, 0, 0], ...o });
      all.push(m);
    }
    x += adv + size * 0.045;
  }
  for (const m of all) m.position.x -= x / 2;
  g.userData.w = x;
  return { g, all };
}
/** Two eyes with lids and brows, for whoever needs a face. */
export function face(parent, { at = [0, 0, 0], gap = 0.4, r = 0.2, skin, brow = INK.dark, mouth = [0, -0.45, 0.02] }) {
  const g = group(parent, at),
    eyes = [-1, 1].map((s) => {
      const e = group(g, [s * gap, 0, 0]);
      bead(e, r, INK.white, [0, 0, 0], { size: 0.3 });
      const pupil = bead(e, r * 0.42, INK.dark, [0, 0, r * 0.82], { size: 0.2 }),
        lid = add(e, new THREE.SphereGeometry(r * 1.1, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), skin, { size: 0.4 }),
        bow = string(g, brow, r * 0.2);
      lid.material.side = THREE.DoubleSide;
      return { s, pupil, lid, bow, e };
    }),
    lips = string(g, INK.mouth, r * 0.2),
    hole = bead(g, 0.1, INK.mouth, mouth, { size: 0.3 });
  /** open 0..1, look [x, y], angry -1 (worried) .. 1, smile -1..1, gape 0..1 */
  return {
    g,
    set({ open = 1, look = [0, 0], angry = 0, smile = 0, gape = 0, lift = 0 }) {
      for (const { s, pupil, lid, bow } of eyes) {
        lid.rotation.x = mix(1.5, -1.0, open);
        const a = look[0] * 0.75,
          b = look[1] * 0.6;
        pupil.position.set(Math.sin(a) * r * 0.86, Math.sin(b) * r * 0.86, Math.cos(a) * Math.cos(b) * r * 0.86);
        pupil.visible = open > 0.15;
        const y = r * (1.3 + lift);
        bow.set([[s * (gap - r), y - angry * r * 0.55, r * 0.75], [s * gap, y + r * 0.12, r * 0.95], [s * (gap + r), y + angry * r * 0.45, r * 0.7]]);
      }
      const w = r * 1.05, [x, y, z] = mouth;
      hole.visible = gape > 0.05;
      hole.scale.set(r * (0.5 + 0.35 * gape), r * (0.15 + 0.95 * gape), r * 0.45);
      lips.g.visible = !hole.visible;
      if (!hole.visible) lips.set([[x - w, y + smile * r * 0.4, z], [x, y - smile * r * 0.35, z + 0.04], [x + w, y + smile * r * 0.4, z]]);
    },
  };
}

// ---- time
/** at(line, 'word', nth) = the second that word starts, lines counted from 1. */
export const clock = (words) => (line, word, nth = 1) => {
  const bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, ''),
    hits = words[line - 1].filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"`);
  return hits[nth - 1].s;
};
export const ramp = (x, a, b) => smooth(a, b, x);
/** 0 before a, then past 1 and back, like something dropped or stuck on by hand. */
export const pop = (t, a, d = 0.34) => {
  const u = clamp((t - a) / d);
  return u <= 0 ? 0 : 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2;
};
export const jit = (t, seed, a = 1) => a * noise(Math.floor(t * POSES) * 1.37 + seed * 9.1, seed);

// ---- captions
function chunks(words, c) {
  const out = [];
  for (const line of words) {
    let now = [];
    for (const w of line) {
      const say = w.w.replace(/[.,]$/, '');
      const wide = c.measureText([...now.map((x) => x.say), say].join(' ')).width;
      if (now.length && (now.length === 4 || wide > 860)) out.push(now), (now = []);
      now.push({ ...w, say });
      if (/[.,?]$/.test(w.w)) out.push(now), (now = []);
    }
    if (now.length) out.push(now);
  }
  return out;
}

/** scenes: [{ name, whole, dur, wall, table, cam: (t) => [position, look], make: (group) => update(t) }]. `whole` = when the set is finished. */
export async function film(W, H, words, duration, scenes, tags = []) {
  font = new Font(new TTFLoader().parse(await (await fetch('/tools/styles/fonts/Baloo2-ExtraBold.ttf')).arrayBuffer()));
  const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  gl.setPixelRatio(1);
  gl.setSize(W, H, false);
  gl.toneMapping = THREE.NeutralToneMapping;
  gl.toneMappingExposure = 0.92;
  gl.shadowMap.enabled = true;
  gl.shadowMap.type = THREE.VSMShadowMap;
  const stage = new THREE.Scene(),
    cam = new THREE.PerspectiveCamera(27, W / H, 0.1, 60),
    sky = new THREE.HemisphereLight('#fff4e0', '#3f8f86', 1.15),
    key = new THREE.DirectionalLight('#fff0d8', 3.3),
    rim = new THREE.DirectionalLight('#9fe8ff', 0.9);
  key.position.set(-5, 9, 8.5);
  key.target.position.set(0, 2.6, 0);
  key.castShadow = true;
  const S = W > 800 ? 3072 : 2048;
  key.shadow.mapSize.set(S, S);
  key.shadow.radius = S / 450;
  key.shadow.blurSamples = 14;
  key.shadow.normalBias = 0.03;
  key.shadow.bias = -0.0004;
  Object.assign(key.shadow.camera, { left: -6, right: 6, top: 7, bottom: -6, near: 1, far: 26 });
  rim.position.set(6, 4, 2);
  stage.add(sky, key, key.target, rim);
  const wall = add(stage, solid((x, y, z) => box(x, y, z, 0, 3, -3.1, 7, 7, 0.3, 0.1), [-6, -2.2, -3.5, 6, 9.6, -2.6], 0.12), INK.teal, { size: 2.6, fixed: true }),
    table = add(stage, solid((x, y, z) => box(x, y, z, 0, -1.05, 0, 7, 1.05, 4.6, 0.3) + 0.03 * noise(x * 1.3, z * 1.3), [-6, -2.3, -3.4, 6, 0.3, 4.9], 0.1), INK.table, { size: 2.2, fixed: true });
  const lump = bead(stage, 1, INK.orange, [0, 0, 0], { size: 0.9, fixed: true, swirl: INK.cream });

  for (const [i, s] of scenes.entries()) {
    s.dur ??= 0.75;
    s.from = s.whole - s.dur;
    s.mid = s.from + s.dur * 0.48;
    s.i = i;
  }
  const made = new Map();
  const set = (s) => {
    if (!made.has(s)) {
      const g = new THREE.Group(),
        update = s.make(g);
      stage.add(g);
      made.set(s, { g, update });
    }
    return made.get(s);
  };
  const canvas = document.createElement('canvas'),
    c = canvas.getContext('2d');
  canvas.width = W;
  canvas.height = H;
  const LINE = 1462, FONT = '800 82px Baloo';
  c.font = FONT;
  const rows = chunks(words, c);
  let drawn = -1;

  function pose(t) {
    const i = scenes.findLastIndex((s) => t >= s.mid),
      now = scenes[Math.max(0, i)],
      next = scenes[i + 1],
      k = Math.max(1 - clamp((t - now.mid) / (now.whole - now.mid)), next ? clamp((t - next.from) / (next.mid - next.from)) : 0);
    const { g, update } = set(now);
    for (const [, m] of made) m.g.visible = m.g === g;
    update(t);
    const p = Math.floor(t * POSES + 1e-6);
    knead.uK.value = k;
    knead.uTurn.value = 0.45 * (p % 2 ? 1 : -0.6);
    knead.uSquash.value = 1 + 0.13 * (p % 2 ? 1 : -1);
    knead.uC.value.set(0.12 * noise(p * 3.1, 2), 2.75 + 0.12 * noise(p * 2.3, 7), 0.6);
    boil.value = 0.07 * (Math.floor(p / 3) % 4);
    const fill = ramp(k, 0.3, 0.85);
    lump.visible = fill > 0;
    lump.scale.set(1.0 * fill * (2 - knead.uSquash.value), 1.0 * fill * knead.uSquash.value, fill);
    lump.position.copy(knead.uC.value);
    lump.rotation.set(p, p * 0.7, 0);
    lump.material.color.set(now.lump?.[0] || INK.orange);
    lump.material.userData.swirl.value.set(now.lump?.[1] || INK.cream);
    // the backdrop is repainted in the poses around the ball
    const prev = scenes[now.i - 1] || now,
      u = now.i ? clamp((t - now.mid) / 0.25) : 1;
    wall.material.color.set(prev.wall || INK.teal).lerp(new THREE.Color(now.wall || INK.teal), u);
    table.material.color.set(prev.table || INK.table).lerp(new THREE.Color(now.table || INK.table), u);
    sky.groundColor.set(now.wall === INK.night ? '#55508a' : '#3f8f86');
    const [a, b] = now.cam(t);
    cam.position.set(a[0] + 0.012 * noise(p * 1.9, 1), a[1] + 0.012 * noise(p * 1.7, 3), a[2]);
    cam.lookAt(...b);
    gl.render(stage, cam);
  }

  function frame(t) {
    const p = Math.floor(t * POSES + 1e-6);
    if (p !== drawn) pose(p / POSES);
    drawn = p;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.drawImage(gl.domElement, 0, 0);
    c.setTransform(W / 1080, 0, 0, W / 1080, 0, 0);
    c.textAlign = 'left';
    c.lineJoin = 'round';
    for (const [from, to, text, y = 158] of tags) {
      const u = pop(t, from, 0.25) * (1 - ramp(t, to - 0.12, to));
      if (u <= 0.01) continue;
      c.font = '800 40px Baloo';
      const w = c.measureText(text).width + 56;
      c.save();
      c.translate(540, y);
      c.scale(u, u);
      c.rotate(-0.012);
      c.fillStyle = INK.dark;
      c.beginPath(), c.roundRect(-w / 2, -40, w, 72, 34), c.fill();
      c.fillStyle = INK.cream;
      c.fillText(text, -w / 2 + 28, 11);
      c.restore();
    }
    c.font = FONT;
    const row = rows.findLast((r) => t >= r[0].s - 0.04);
    if (row && t < row.at(-1).e + 0.35) {
      const gap = 21,
        ws = row.map((w) => c.measureText(w.say).width),
        all = ws.reduce((a, b) => a + b, 0) + gap * (row.length - 1),
        fit = Math.min(1, 960 / all);
      c.save();
      c.translate(540, LINE);
      c.scale(fit, fit);
      let x = -all / 2;
      const on = row.findLastIndex((w) => t >= w.s - 0.04);
      const place = row.map((w, i) => {
        const at = x;
        x += ws[i] + gap;
        return at;
      });
      c.lineWidth = 24;
      for (const pass of [0, 1, 2])
        row.forEach((w, i) => {
          if (pass === 1 ? i !== on : false) return;
          c.shadowColor = pass === 0 ? 'rgba(70,30,0,.45)' : 'transparent';
          c.shadowBlur = 8;
          c.shadowOffsetY = 7;
          if (pass < 2) (c.strokeStyle = pass ? INK.red : INK.dark), c.strokeText(w.say, place[i], 0);
          else (c.fillStyle = INK.cream), c.fillText(w.say, place[i], 0);
        });
      c.restore();
      c.shadowColor = 'transparent';
    }
  }
  return { canvas, frame, scenes: scenes.map(({ name, from, dur }) => ({ name, from, dur })) };
}
