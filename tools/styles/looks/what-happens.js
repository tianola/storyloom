// What Happens: a tabletop in plasticine, shot like stop motion. Thumb marks stay in, twelve poses a second, one trick per video.
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { renderer, solid, smin, ball, capsule, box, noise, row, rng } from '../lib.js';

export const fonts = [['Baloo 2', 'baloo-2/files/baloo-2-latin-800-normal.woff2', 800]];
const WALL = '#35b3a2', TABLE = '#f7b844', CREAM = '#fff0cf', RED = '#f0402f', BLUE = '#2b59c9', WHITE = '#fbf7ee', SKIN = '#f3ab7c', DARK = '#33272f', MOON = '#e9e2cf';

/** Plasticine: matt, with pressed dents and thumb ridges. size = how large the marks are. */
function clay(color, size = 1) {
  const m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.62, sheen: 0.35, sheenRoughness: 0.5, sheenColor: new THREE.Color('#ffffff'), clearcoat: 0.12, clearcoatRoughness: 0.55 });
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vO;
        float hh(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
        float nn(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z); }
        float press(vec3 p){ p/=${size.toFixed(2)}; float d=nn(p*4.2)*.052+nn(p*11.)*.013; vec3 c=floor(p*1.7+.5)+.15*vec3(nn(floor(p*1.7+.5)*7.),nn(floor(p*1.7+.5)*5.+3.),0.); float r=length(p*1.7-c); d+=.0026*sin(r*95.+6.*nn(p*6.))*smoothstep(.34,.14,r)*step(.45,nn(floor(p*1.7+.5)*3.)); return d*${size.toFixed(2)}; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { float e=.012, h0=press(vO); vec3 g=vec3(press(vO+vec3(e,0,0))-h0,press(vO+vec3(0,e,0))-h0,press(vO+vec3(0,0,e))-h0)/e; vec3 w=normalize((viewMatrix*vec4(g,0.)).xyz+1e-6)*length(g); normal=normalize(normal-(w-dot(w,normal)*normal)*1.15); }`);
  };
  return m;
}

export async function build(W, H) {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(27, W / H, 0.1, 60);
  cam.position.set(0, 2.85, 17.6); cam.lookAt(0, 2.88, 0);
  const add = (g, color, size, at = [0, 0, 0], parent = scene) => { const m = new THREE.Mesh(g, clay(color, size)); m.position.set(...at); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  scene.add(new THREE.HemisphereLight('#fff4e0', '#3f8f86', 1.15));
  const key = new THREE.DirectionalLight('#fff0d8', 3.3); key.position.set(-5, 9, 8.5); key.target.position.set(0, 2.6, 0); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 9; key.shadow.blurSamples = 22; key.shadow.normalBias = 0.03; key.shadow.bias = -0.0004; Object.assign(key.shadow.camera, { left: -6, right: 6, top: 7, bottom: -6, near: 1, far: 26 }); scene.add(key, key.target);
  const rim = new THREE.DirectionalLight('#9fe8ff', 0.9); rim.position.set(6, 4, 2); scene.add(rim);
  // wall and table in one bent sheet
  add(solid((x, y, z) => box(x, y, z, 0, 3, -3.1, 6, 6, 0.3, 0.1), [-5, -2.2, -3.5, 5, 8.6, -2.6], 0.12), WALL, 2.6);
  add(solid((x, y, z) => box(x, y, z, 0, -1.05, 0, 6, 1.05, 4.2, 0.3) + 0.03 * noise(x * 1.3, z * 1.3), [-5, -2.3, -3.4, 5, 0.3, 4.4], 0.1), TABLE, 2.2);
  // stars pressed on the wall
  const r = rng(3);
  for (let i = 0; i < 17; i++) { const s = 0.05 + 0.07 * r(); add(new THREE.SphereGeometry(s, 14, 10), CREAM, 0.4, [-2.9 + 5.8 * r(), 1.9 + 3.1 * r(), -2.76]).scale.z = 0.5; }
  // the Moon
  const holes = [[-0.5, 0.42, 0.95, 0.34], [0.35, 0.1, 1.2, 0.26], [-0.2, -0.55, 1.1, 0.24], [0.72, 0.65, 0.8, 0.22], [-0.95, -0.2, 0.75, 0.24], [0.62, -0.62, 0.88, 0.17], [0.05, 0.85, 0.9, 0.17], [-0.55, -0.02, 1.13, 0.12]].map(([a, b, d, q]) => { const l = Math.hypot(a, b, d) / 1.27; return [a / l, b / l, d / l, q]; });
  const moon = add(solid((x, y, z) => { let d = ball(x, y, z, 0, 0, 0, 1.27) + 0.025 * noise(x * 2.4, y * 2.4, z * 2.4); for (const [a, b, e, q] of holes) { const l = Math.hypot(x - a, y - b, z - e); d = -smin(-d, l - q, 0.09); d -= 0.05 * Math.exp(-(((l - q * 1.12) / 0.07) ** 2)); } return d; }, [-1.5, -1.5, -1.5, 1.5, 1.5, 1.5], 0.032), MOON, 1, [0.82, 3.7, -0.5]);
  moon.rotation.z = -0.12;
  // the laser: a rolled string of clay from the lens to the Moon, with a second one coming back
  const lens = [-1.0, 1.72, 0.45], hit = [0.06, 3.1, 0.32];
  const beam = (a, b, w, ink, o) => add(solid((x, y, z) => capsule(x, y, z, a, b, w) + 0.012 * noise(x * 9 + o, y * 9, z * 9), [Math.min(a[0], b[0]) - 0.2, Math.min(a[1], b[1]) - 0.2, Math.min(a[2], b[2]) - 0.2, Math.max(a[0], b[0]) + 0.2, Math.max(a[1], b[1]) + 0.2, Math.max(a[2], b[2]) + 0.2], 0.022), ink, 0.5);
  beam(lens, hit, 0.075, RED, 0);
  for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2, d = 0.3 + 0.1 * (i % 2); beam([hit[0] + 0.15 * Math.cos(a), hit[1] + 0.15 * Math.sin(a), hit[2] + 0.03], [hit[0] + d * Math.cos(a), hit[1] + d * Math.sin(a), hit[2] + 0.1], 0.042, i % 2 ? '#ffd23f' : RED, i); }
  // telescope on a mount
  const tube = new THREE.Group(); tube.position.set(-1.42, 1.05, 0.4); tube.rotation.z = -0.635; scene.add(tube);
  add(solid((x, y, z) => { const q = Math.hypot(x, z); let d = Math.max(q - 0.33, Math.abs(y) - 0.68) - 0.05; d = Math.min(d, Math.max(Math.abs(q - 0.37) - 0.03, Math.abs(y - 0.68) - 0.08) - 0.04); return d; }, [-0.6, -0.95, -0.6, 0.6, 0.95, 0.6], 0.028), BLUE, 0.8, [0, 0, 0], tube);
  add(new THREE.CylinderGeometry(0.3, 0.3, 0.06, 40), CREAM, 0.5, [0, 0.72, 0], tube);
  for (const y of [-0.32, 0.3]) add(new THREE.TorusGeometry(0.39, 0.055, 14, 44), '#ffd23f', 0.5, [0, y, 0], tube).rotation.x = Math.PI / 2;
  add(solid((x, y, z) => smin(capsule(x, y, z, [0, 0, 0], [0, 0.78, 0], 0.17, 0.13), box(x, y, z, 0, 0.02, 0, 0.52, 0.1, 0.42, 0.09), 0.16), [-0.7, -0.15, -0.6, 0.7, 1, 0.6], 0.03), DARK, 0.7, [-1.46, 0.09, 0.28]);
  // the one who does the experiment
  const man = new THREE.Group(); man.position.set(0.95, 0, 1.0); man.rotation.y = -0.32; man.scale.setScalar(1.1); scene.add(man);
  const part = (f, b, ink, step = 0.024, size = 0.6) => add(solid(f, b, step), ink, size, [0, 0, 0], man);
  part((x, y, z) => smin(capsule(x, y, z, [0, 0.42, 0], [0, 0.92, 0], 0.4, 0.25), box(x, y, z, 0, 0.28, 0, 0.4, 0.13, 0.32, 0.1), 0.12), [-0.65, 0.05, -0.6, 0.65, 1.3, 0.6], WHITE);
  part((x, y, z) => Math.min(ball(x, y, z, -0.18, 0.1, 0.1, 0.16, 1, 0.75, 1.5), ball(x, y, z, 0.18, 0.1, 0.1, 0.16, 1, 0.75, 1.5)), [-0.45, -0.05, -0.25, 0.45, 0.3, 0.45], DARK);
  part((x, y, z) => { let d = ball(x, y, z, 0, 1.52, 0, 0.42, 1, 1.02, 0.95); d = smin(d, ball(x, y, z, 0, 1.46, 0.41, 0.085), 0.05); return Math.min(d, ball(x, y, z, -0.42, 1.5, 0, 0.1), ball(x, y, z, 0.42, 1.5, 0, 0.1)); }, [-0.6, 1, -0.5, 0.6, 2.05, 0.6], SKIN);
  part((x, y, z) => { let d = 9; for (const [a, b, e, q] of [[-0.34, 1.78, 0, 0.17], [-0.18, 1.94, 0.05, 0.19], [0.04, 2.0, 0.03, 0.2], [0.24, 1.92, 0, 0.18], [0.37, 1.74, -0.03, 0.15], [0, 1.72, -0.25, 0.3], [-0.42, 1.62, -0.08, 0.12], [0.43, 1.6, -0.1, 0.12]]) d = smin(d, ball(x, y, z, a, b, e, q), 0.05); return d; }, [-0.7, 1.35, -0.65, 0.7, 2.3, 0.4], '#ff7a33');
  for (const s of [-1, 1]) { const g = add(new THREE.TorusGeometry(0.135, 0.045, 14, 30), DARK, 0.3, [s * 0.165, 1.6, 0.375], man); g.rotation.y = s * 0.2; add(new THREE.SphereGeometry(0.125, 20, 14), WHITE, 0.4, [s * 0.165, 1.6, 0.345], man).scale.z = 0.5; add(new THREE.SphereGeometry(0.045, 14, 10), DARK, 0.2, [s * 0.165 - 0.045, 1.625, 0.42], man); }
  part((x, y, z) => ball(x, y, z, 0, 1.3, 0.35, 0.09, 1, 0.8, 0.6), [-0.15, 1.18, 0.2, 0.15, 1.42, 0.46], '#7a1620', 0.014, 0.3);
  part((x, y, z) => Math.min(smin(capsule(x, y, z, [-0.27, 0.95, 0.05], [-0.62, 0.86, 0.22], 0.12), capsule(x, y, z, [-0.62, 0.86, 0.22], [-0.76, 1.12, 0.3], 0.11), 0.06), smin(capsule(x, y, z, [0.27, 0.95, 0.05], [0.62, 1.12, 0.06], 0.12), capsule(x, y, z, [0.62, 1.12, 0.06], [0.7, 1.5, 0.12], 0.11), 0.06)), [-1, 0.65, -0.2, 0.95, 1.7, 0.5], WHITE);
  part((x, y, z) => Math.min(ball(x, y, z, -0.8, 1.24, 0.33, 0.12), ball(x, y, z, 0.71, 1.64, 0.13, 0.12)), [-1, 1.05, -0.05, 0.9, 1.82, 0.5], SKIN);
  // letters are part of the set
  const font = new Font(new TTFLoader().parse(await (await fetch('/fonts/Baloo2-ExtraBold.ttf')).arrayBuffer()));
  const say = (s, size, x, y, ink) => { const g = new TextGeometry(s, { font, size, depth: 0.13, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.075, bevelSize: 0.045, bevelSegments: 6 }); g.computeBoundingBox(); const m = add(g, ink, 0.7, [x - (g.boundingBox.max.x + g.boundingBox.min.x) / 2, y, 0.2]); return m; };
  say('What if you', 0.42, 0, 6.02, CREAM);
  say('laser the Moon?', 0.4, 0, 5.4, '#ffe873').position.z = 0.3;
  return (c, t) => {
    const pose = Math.floor(t * 12);
    man.rotation.z = 0.03 * noise(pose * 1.7, 4); moon.rotation.y = 0.02 * pose;
    const r3 = renderer(W, H, { tone: THREE.NeutralToneMapping }); r3.toneMappingExposure = 0.92; r3.shadowMap.enabled = true; r3.shadowMap.type = THREE.VSMShadowMap; r3.setClearColor(WALL, 1);
    r3.render(scene, cam); c.drawImage(r3.domElement, 0, 0, 1080, 1920); r3.shadowMap.enabled = false;
    c.font = '800 78px "Baloo 2"'; c.textAlign = 'left'; c.lineJoin = 'round';
    for (const [w, x] of row(c, ['it', 'comes', 'back', 'in', '2.5', 'seconds'], 540, 18)) { c.shadowColor = 'rgba(70,30,0,.45)'; c.shadowBlur = 8; c.shadowOffsetY = 7; c.lineWidth = 22; c.strokeStyle = w === '2.5' ? RED : DARK; c.strokeText(w, x, 1462); c.shadowColor = 'transparent'; c.fillStyle = CREAM; c.fillText(w, x, 1462); }
  };
}
