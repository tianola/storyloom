// "Could your bladder actually burst?", the first Body Signals video. One glass person, no cuts: the camera goes in and
// out of the body, and new things arrive under a scan line. Every time comes from the word it belongs to.
import * as THREE from 'three';
import { clock, cameraPath, phrasesOf } from '/tools/cubes/kit.js';
import { ramp, ease, out } from '/tools/cubes/engine.js';
import { solid, smin, ball, capsule, box, rng, layer, say, row, mix, clamp, GLSL } from '/tools/styles/lib.js';
import { Figure, control, glass, organ, liquid, tube, merged, HOT, ICE } from '/tools/styles/body.js';

const V = (a) => new THREE.Vector3(...a), FLOOR = -4.86, SANS = '"IBM Plex Sans Condensed"';
/** The value of a track at t: keys are [arrives, seconds to get there, value]. */
const track = (keys) => (t) => keys.slice(1).reduce((v, [at, d, to]) => { const u = ease(clamp((t - at + d) / d)); return u <= 0 ? v : v + (to - v) * u; }, keys[0][2]);
const blend = (a, b, u) => (Array.isArray(a) ? (Array.isArray(b) ? a.map((x, i) => blend(x, b[i], u)) : u < 0.5 ? a : b) : typeof a === 'number' && typeof b === 'number' ? a + (b - a) * u : u < 0.5 ? a : b);
const blendAll = (a, b, u) => Object.fromEntries(Object.keys(a).map((k) => [k, blend(a[k], b[k], u)]));

// ---- poses. Index 0 is the viewer's left.
const both = (x, y, z) => [[-x, y, z], [x, y, z]];
const STAND = { at: [0, 0, 0], turn: 0, shift: [0, 0, 0], hips: [0, 0, 0], lean: [0, 0, 0], head: [0, 0, 0], wrists: both(1.3, -1.0, 0.2), elbows: both(0.7, 0, -1), ankles: both(0.46, -4.46, 0), knees: both(0.15, 0, 1), hands: ['open', 'open'], palms: [null, null], roll: [0, 0] };
const HOLD = { ...STAND, shift: [0, -0.1, 0], lean: [0.1, 0, 0], wrists: both(0.3, -0.98, 0.5), elbows: both(1, 0, -0.15), palms: [[0.25, -1, 0.05], [-0.25, -1, 0.05]], ankles: [[0.2, -4.42, 0.3], [-0.2, -4.42, -0.12]], knees: [[0.25, 0, 1], [-0.25, 0, 1]] };
const POINT = { ...HOLD, lean: [0.02, -0.12, 0], wrists: [[-0.45, -0.9, 0.5], [1.0, 1.55, 1.7]], elbows: [[-1, 0, -0.15], [1, -0.9, 0]], palms: [[0.25, -1, 0.05], [-0.27, 0.4, 1]], hands: ['open', 'point'], roll: [0, 0] };
const STRAIN = { ...STAND, shift: [0, -0.22, 0], lean: [0.2, 0, 0], head: [-0.16, 0, 0], wrists: both(0.62, 0.35, 0.85), elbows: both(1, -0.5, -0.2), hands: ['fist', 'fist'], ankles: both(0.42, -4.44, 0), knees: both(-0.7, 0, 1) };
const WET = { ...STAND, lean: [0.12, 0, 0], head: [0.32, 0, 0], wrists: both(1.62, -0.55, 0.35), elbows: both(0.8, -0.2, -1), ankles: both(0.66, -4.44, 0), palms: [[-0.6, -0.55, 0.3], [0.6, -0.55, 0.3]] };
const LOOK = { ...STAND, wrists: both(0.75, -0.55, 0.62), elbows: both(1, 0, -0.4), palms: [[0.7, -0.5, 0.25], [-0.7, -0.5, 0.25]] };
const DRUNK = { ...STAND, lean: [0.02, 0.1, 0.1], head: [0.1, 0, 0.16], wrists: [[-1.35, -0.75, 0.35], [0.98, 0.95, 1.05]], elbows: [[-0.7, 0, -1], [0.9, -0.6, -0.3]], hands: ['open', 'fist'], palms: [null, [-0.35, 0.75, 0.5]], ankles: [[-0.6, -4.44, 0.1], [0.4, -4.44, -0.1]] };
const DINNER = { ...STAND, at: [0, -0.15, -0.2], wrists: [[-0.72, -0.02, 1.2], [0.86, 0.55, 1.05]], elbows: both(1, -0.5, -0.2), hands: ['open', 'fist'], palms: [[0.3, -0.15, 1], [-0.3, 0.7, 0.5]], ankles: both(0.42, -2.75, 1.45), knees: both(0.15, 1, 0.8) };
const GONE = { ...DINNER, lean: [0.62, 0, 0.1], head: [0.62, 0.1, 0.3], wrists: [[-1.0, -0.15, 1.0], [1.0, -0.1, 1.0]], hands: ['open', 'open'], palms: [[0.4, -0.3, 1], [-0.4, -0.3, 1]] };
const PHONE = { ...HOLD, lean: [0.06, 0.12, 0], head: [0.22, -0.22, 0.05], wrists: [[-0.55, 0.42, 1.1], [0.2, -0.98, 0.5]], elbows: [[-1, -0.6, 0], [1, 0, -0.15]], palms: [[0.35, 0.9, 0.25], [-0.25, -1, 0.05]], hands: ['fist', 'open'] };

// ---- things
const lathe = (pts, n = 44) => new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), n);
const cupGeo = () => merged([lathe([[0.02, 0], [0.36, 0], [0.4, 0.03], [0.43, 1.1], [0.46, 1.14], [0.42, 1.13], [0.39, 0.08], [0.02, 0.06]]), tube([[0.41, 0.92, 0], [0.7, 0.86, 0], [0.7, 0.36, 0], [0.4, 0.26, 0]], 0.045, 30), ...[0.25, 0.5, 0.75].map((u) => new THREE.TorusGeometry(0.4 + 0.03 * u, 0.008, 6, 30, 0.8).rotateX(Math.PI / 2).rotateY(-1.1).translate(0, 0.08 + u, 0))]);
const cupFill = () => lathe([[0, 0.07], [0.37, 0.07], [0.405, 1.08], [0, 1.08]]);
const gobletGeo = () => lathe([[0, 0], [0.24, 0], [0.22, 0.03], [0.04, 0.07], [0.035, 0.38], [0.16, 0.46], [0.23, 0.62], [0.21, 0.88], [0.19, 0.88], [0.2, 0.62], [0, 0.48]]);
const candleGeo = () => merged([lathe([[0, 0], [0.12, 0], [0.12, 0.03], [0.045, 0.05], [0.045, 0.55], [0, 0.56]], 16)]);
const roastGeo = () => merged([solid((X, y, z) => { const x = Math.abs(X); let d = ball(x, y, z, 0, 0.32, 0, 0.36, 1.25, 0.8, 0.95); d = smin(d, capsule(x, y, z, [0.3, 0.3, 0.12], [0.56, 0.46, 0.2], 0.14, 0.06), 0.08); return smin(d, ball(x, y, z, 0.6, 0.49, 0.21, 0.06), 0.03); }, [-0.8, -0.1, -0.5, 0.8, 0.8, 0.5], 0.04), lathe([[0, 0], [0.72, 0.03], [0.76, 0.07], [0.7, 0.06], [0, 0.03]])]);
const toiletGeo = () => solid((x, y, z) => {
  let d = -smin(-ball(x, y, z, 0, 1.35, 0.3, 0.72, 0.95, 0.85, 1.12), ball(x, y, z, 0, 1.55, 0.32, 0.56, 0.9, 0.9, 1.1), 0.05);
  d = Math.max(d, y - 1.5);
  d = smin(d, capsule(x, y, z, [0, 0.1, 0.1], [0, 0.9, 0.15], 0.42, 0.3), 0.25);
  d = Math.min(d, Math.max(Math.abs(ball(x, y, z, 0, 1.56, 0.34, 0.66, 0.92, 1, 1.14)) - 0.1, Math.abs(y - 1.57) - 0.05));
  d = Math.min(d, box(x, y, z, 0, 2.25, -0.62, 0.72, 0.62, 0.25, 0.1), box(x, y, z, 0, 2.93, -0.62, 0.78, 0.07, 0.3, 0.05));
  return smin(Math.max(d, -y), box(x, y, z, 0, 2.3, -0.36, 0.6, 0.72, 0.05, 0.05), 0.02);
}, [-0.95, -0.1, -1.05, 0.95, 3.1, 1.25], 0.05);
const personGeo = () => solid((X, y, z) => { const x = Math.abs(X); let d = ball(x, y, z, 0, 2.65, 0, 0.5, 0.86, 1.14, 1); d = smin(d, capsule(x, y, z, [0, 1.4, 0], [0, 2.2, 0], 0.26), 0.2); d = smin(d, ball(x, y, z, 0.2, 0.7, 0, 0.75, 0.95, 1.1, 0.6), 0.4); d = smin(d, ball(x, y, z, 0.24, -0.9, 0, 0.66, 1, 1, 0.7), 0.4); d = smin(d, capsule(x, y, z, [0.42, -1.3, 0], [0.45, -4.6, 0], 0.4, 0.2), 0.2); return smin(d, capsule(x, y, z, [0.95, 1.2, 0], [1.35, -1.3, 0.1], 0.26, 0.16), 0.15); }, [-1.8, -5, -0.9, 1.8, 3.4, 0.9], 0.21);
const ruffGeo = () => { const g = []; for (let k = 0; k < 2; k++) { const pts = []; for (let i = 0; i <= 150; i++) { const a = (i / 150) * Math.PI * 2, r = 0.55 + 0.14 * k + 0.05 * Math.sin(a * 22); pts.push([Math.sin(a) * r, 0.085 * Math.sin(a * 22 + k * 1.6), Math.cos(a) * r * 0.95]); } g.push(tube(pts, 0.022, 420, 6)); } g.push(new THREE.TorusGeometry(0.36, 0.05, 8, 40).rotateX(Math.PI / 2)); return merged(g); };
const moustacheGeo = () => merged([-1, 1].flatMap((s) => [tube([[s * 0.02, 0, 0.02], [s * 0.14, -0.03, 0.04], [s * 0.3, -0.13, 0.0], [s * 0.42, -0.06, -0.08]], 0.034, 24, 8), tube([[s * 0.03, -0.02, 0.03], [s * 0.15, -0.07, 0.04], [s * 0.3, -0.19, -0.02]], 0.026, 20, 8)]));
const beardGeo = () => merged([-2, -1, 0, 1, 2].map((i) => tube([[i * 0.045, 0, 0], [i * 0.035, -0.16, 0.05], [i * 0.012, -0.34, 0.06]], 0.026, 14, 6)));
const noseGeo = () => solid((x, y, z) => smin(capsule(x, y, z, [0, 0.1, 0], [0, -0.05, 0.08], 0.04, 0.07), ball(Math.abs(x), y, z, 0.055, -0.07, 0.04, 0.045), 0.04), [-0.18, -0.2, -0.12, 0.18, 0.22, 0.24], 0.018);

function bubble(text, reply) {
  const cv = layer(640, 230), c = cv.getContext('2d');
  c.font = `700 104px ${SANS}`;
  const w = Math.max(c.measureText(text).width + 110, 200), x = 320 - w / 2;
  c.fillStyle = reply ? '#c9efff' : HOT;
  c.beginPath();
  c.roundRect(x, 24, w, 150, 66);
  c.fill();
  c.beginPath();
  const tail = reply ? x + w - 60 : x + 60, dir = reply ? 1 : -1;
  c.moveTo(tail - 34, 150); c.lineTo(tail + 34, 150); c.lineTo(tail + dir * 46, 214); c.fill();
  c.fillStyle = '#071520';
  c.textAlign = 'center';
  c.fillText(text, 320, 135);
  const map = new THREE.CanvasTexture(cv);
  map.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 230 / 640), new THREE.MeshBasicMaterial({ map, transparent: true, depthTest: false, depthWrite: false }));
  m.renderOrder = 20;
  m.visible = false;
  return m;
}

export async function build(cv, W, H, _world, words, duration) {
  const font = await new FontFace('IBM Plex Sans Condensed', 'url(/tools/styles/node_modules/@fontsource/ibm-plex-sans-condensed/files/ibm-plex-sans-condensed-latin-700-normal.woff2)', { weight: '700' }).load();
  document.fonts.add(font);
  const at = clock(words), T = duration;
  const gl = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
  gl.setPixelRatio(1);
  gl.setSize(W, H, false);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 0.1, 140), now = { value: 0 };
  const add = (g, m, p = [0, 0, 0], parent = scene) => { const q = new THREE.Mesh(g, m); q.position.set(...p); parent.add(q); return q; };

  // the dark room, with the warm light of the organ thrown on it
  const room = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, uniforms: { t: now, warm: { value: new THREE.Vector3(540, 1290, 1) }, dim: { value: 1 }, far: { value: 1 } },
    vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,1.,1.); }',
    fragmentShader: `varying vec2 v; uniform float t,dim,far; uniform vec3 warm; ${GLSL} void main(){ vec2 p=vec2(v.x*1080.,(1.-v.y)*1920.); float r=length((p-vec2(540.,860.))*vec2(1.,.72));
      vec3 col=mix(vec3(.011,.050,.088),vec3(.0012,.0035,.0065),smoothstep(40.,900.,r)); col*=.8+.5*fbm(p*.0021+vec2(t*.05,-t*.03));
      col*=dim; col+=vec3(.26,.06,.012)*.5*warm.z*exp(-pow(length(p-warm.xy)/(250.*far),2.)); col+=(h21(p+t)-.5)*.0035; gl_FragColor=vec4(max(col,0.),1.); #include <colorspace_fragment>
    }`.replace('#include <colorspace_fragment>', '\n#include <colorspace_fragment>\n'),
  });
  const back = add(new THREE.PlaneGeometry(2, 2), room);
  back.frustumCulled = false;
  back.renderOrder = -100;

  // the plate the person stands on
  const floorCtl = control();
  const plate = add(new THREE.PlaneGeometry(15, 15).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { a: floorCtl.a, t: now, wet: { value: 0 } },
    vertexShader: 'varying vec2 p; void main(){ p=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 p; uniform float a,t,wet; void main(){ float r=length(p), w=fwidth(r)*1.2, l=0.; for(int i=1;i<5;i++) l+=smoothstep(w+.012,0.,abs(r-float(i)*.95))*(1.1-.2*float(i));
      float th=atan(p.y,p.x), ticks=smoothstep(.02,0.,abs(fract(th*11.459)-.5)-.03)*step(3.86,r)*step(r,4.02); float s=exp(-pow((r-mod(t*2.2,6.5))/.3,2.))*.16*step(wet,.01);
      gl_FragColor=vec4(vec3(.18,.62,.86)*(l*.5+ticks*.35+s+.17*exp(-r*r*.28))*a,1.); }`,
  }), [0, FLOOR, 0]);
  // dust that drifts in the light
  const R = rng(5), dustP = new Float32Array(180 * 3).map((_, i) => (R() - 0.5) * [11, 13, 9][i % 3]);
  const dust = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(dustP, 3)), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: now, px: { value: H } },
    vertexShader: 'uniform float t,px; varying float g; void main(){ vec3 p=position; p.x+=.3*sin(t*.4+p.y*3.); p.y=mod(p.y+t*.12+6.5,13.)-6.5; vec4 m=modelViewMatrix*vec4(p,1.); g=.35+.3*sin(t*2.+position.x*20.); gl_PointSize=min(px*.05/-m.z,px*.012); gl_Position=projectionMatrix*m; }',
    fragmentShader: 'varying float g; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(.35,.75,.95)*g*pow(max(0.,1.-r),2.),1.); }',
  }));
  dust.frustumCulled = false;
  scene.add(dust);

  const man = new Figure({ clock: now });
  scene.add(man.root);

  const wearCtl = control(0), wear = man.dress(wearCtl);

  // the net of nerve endings round the bladder
  const netCtl = control(0), net = new THREE.Group(), nodes = [];
  man.bladder.pivot.add(net);
  const C = [0, 0.37, 0.02], RAD = [0.455, 0.405, 0.385], on = (d) => [C[0] + d.x * RAD[0], C[1] + d.y * RAD[1], C[2] + d.z * RAD[2]];
  const strands = [], q = rng(11);
  for (let i = 0; i < 17; i++) {
    const n = V([q() - 0.5, (q() - 0.5) * 0.7, q() - 0.5]).normalize(), u = V([n.y, -n.x, 0.001]).normalize(), v = n.clone().cross(u), pts = [];
    for (let k = 0; k <= 40; k++) { const a = (k / 40) * Math.PI * 2, d = u.clone().multiplyScalar(Math.cos(a)).addScaledVector(v, Math.sin(a)).addScaledVector(n, 0.12 * Math.sin(a * 3 + i)).normalize(); pts.push(on(d)); if (k % 8 === i % 8) nodes.push(on(d)); }
    strands.push(tube(pts, 0.0058, 90, 5));
  }
  const netMesh = add(merged(strands), glass('#ffe2b8', 0.5, 0.5, 0.35, netCtl), [0, 0, 0], net);
  netMesh.renderOrder = 9;
  const spark = nodes.map((p) => { const m = add(new THREE.IcosahedronGeometry(0.017, 1), glass('#fff2d8', 0.4, 0.8, 0.9, netCtl), p, net); m.renderOrder = 10; return m; });

  // cups
  const cupCtl = control(1, -9), cups = [-1, 1].map((s) => { const g = new THREE.Group(); g.position.set(s * 0.53, -1.3, 1.9); if (s < 0) g.rotation.y = Math.PI; scene.add(g); const level = { value: -9 }; add(cupFill(), liquid('#ffb52e', level, cupCtl, now), [0, 0, 0], g).renderOrder = 5; add(cupGeo(), glass('#a9e6ff', 1.3, 0.75, 0.05, cupCtl), [0, 0, 0], g).renderOrder = 6; return { g, level }; });

  // drops, used three times: the burst, the way back, the wet pants
  const DROPS = 260, drops = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), organ('#ffa02e', 0.94), DROPS), M = new THREE.Matrix4(), rr = rng(3), seed = Array.from({ length: DROPS }, () => [rr(), rr(), rr(), rr(), rr()]);
  drops.frustumCulled = false;
  drops.renderOrder = 7;
  scene.add(drops);

  // puddle
  const pool = { value: 0 }, puddle = add(new THREE.PlaneGeometry(7, 5).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { r: pool, t: now, a: { value: 1 } },
    vertexShader: 'varying vec2 p; void main(){ p=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 p; uniform float r,t,a; void main(){ float th=atan(p.y,p.x), d=length(p*vec2(.8,1.25))-r*(1.+.11*sin(th*3.+1.)+.07*sin(th*5.)); if(d>0.||r<.02) discard; float ri=sin(length(p)*15.-t*9.)*exp(-length(p)*.8);
      vec3 c=vec3(1.,.40,.06)*(.62+.25*ri)+vec3(1.,.75,.4)*smoothstep(-.1,0.,d)*.6+vec3(1.,.9,.7)*pow(max(0.,ri),6.)*.7; gl_FragColor=vec4(c,.93*a); }`,
  }), [0, FLOOR + 0.02, 0.35]);
  puddle.renderOrder = 4;

  // the crowd
  const crowdCtl = control(0.42, FLOOR - 1), crowd = [];
  for (let z = -13; z <= 6; z++) for (let x = -11; x <= 11; x++) if (Math.abs(x) + Math.abs(z) > 0) crowd.push([x * 4.3 + (z % 2 ? 2.15 : 0) + 0.5 * Math.sin(x * 7 + z), z * 4.6 + 0.5 * Math.sin(x * 3 + z * 5)]);
  const folk = new THREE.InstancedMesh(personGeo(), glass('#3fb4e6', 1.5, 0.75, 0.05, crowdCtl), crowd.length);
  crowd.forEach(([x, z], i) => folk.setMatrixAt(i, new THREE.Matrix4().makeTranslation(x, 0, z).multiply(new THREE.Matrix4().makeRotationY(Math.sin(i * 9) * 0.6)).scale(V([1, 0.92 + 0.1 * Math.sin(i * 5), 1]))));
  folk.frustumCulled = false;
  scene.add(folk);

  // the bar
  const barCtl = control(1, -9), bar = new THREE.Group(), mugGeo = cupGeo(), steel = glass('#8fdcff', 1.3, 0.6, 0.04, barCtl);
  scene.add(bar);
  bar.position.set(0, 0, 0);
  add(solid((x, y, z) => box(x, y, z, 0, 0, 0, 2.6, 0.09, 0.5, 0.07), [-2.8, -0.25, -0.65, 2.8, 0.25, 0.65], 0.07), steel, [0, -2.15, 1.75], bar);
  [[-1.25, 1.75], [-0.72, 1.95], [-0.98, 1.4], [1.45, 1.7], [0.95, 1.95]].forEach(([x, z], i) => { const m = add(mugGeo, steel, [x, -2.05, z], bar); m.scale.setScalar(0.72); m.rotation.y = i * 1.9; if (i === 4) { m.rotation.set(Math.PI / 2, 0, 0.8); m.position.y = -1.75; } });
  const mug = new THREE.Group(), beer = { value: -9 };
  scene.add(mug);
  add(cupFill(), liquid('#ffc24a', beer, barCtl, now), [0, 0, 0], mug).renderOrder = 5;
  add(mugGeo, glass('#b9ecff', 1.2, 0.8, 0.06, barCtl), [0, 0, 0], mug).renderOrder = 6;
  const foam = add(solid((x, y, z) => [[0, 0, 0.3], [0.22, 0.05, 0.19], [-0.2, 0.06, 0.2], [0.05, 0.04, 0.24], [0, 0.03, -0.22]].reduce((d, [a, b, c], i) => smin(d, ball(x, y, z, a, b, i ? c * 0.5 : 0, i ? 0.19 : 0.3, 1, 0.55, 1), 0.08), 9), [-0.55, -0.3, -0.5, 0.55, 0.35, 0.5], 0.04), glass('#e9fbff', 0.8, 0.55, 0.3, barCtl), [0, 1.12, 0], mug);
  foam.renderOrder = 7;

  // the dinner of 1601
  const dineCtl = control(1, -9), dine = new THREE.Group(), g1 = glass('#6fcdf5', 1.5, 0.34, 0.02, dineCtl), TOP = -0.5;
  scene.add(dine);
  add(solid((x, y, z) => box(x, y, z, 0, 0, 0, 2.75, 0.1, 0.72, 0.08), [-2.95, -0.25, -0.9, 2.95, 0.25, 0.9], 0.07), g1, [0, TOP - 0.1, 1.5], dine);
  for (const s of [-1, 1]) add(lathe([[0, 0], [0.3, 0], [0.12, 0.3], [0.2, 1.2], [0.1, 2.2], [0.24, 3.6], [0.3, 4.1]], 20), g1, [s * 2.1, FLOOR, 1.4], dine);
  add(roastGeo(), glass('#8fdcff', 1.6, 0.42, 0.02, dineCtl), [-0.98, TOP, 1.5], dine).scale.setScalar(0.8);
  for (const [x, z] of [[-1.85, 1.1], [1.75, 1.2]]) add(gobletGeo(), g1, [x, TOP, z], dine);
  const cup = add(gobletGeo(), glass('#b9ecff', 1.2, 0.7, 0.06, dineCtl), [0, 0, 0], dine);
  const flames = [], cg = candleGeo(), fg = lathe([[0, 0], [0.045, 0.05], [0.05, 0.1], [0.02, 0.2], [0, 0.27]], 14), halo = new THREE.PlaneGeometry(0.9, 0.9);
  const haloMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { a: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform float a; void main(){ gl_FragColor=vec4(vec3(.55,.85,1.)*.5*a*pow(max(0.,1.-length(v)*2.),2.5),1.); }' });
  for (let i = 0; i < 11; i++) {
    const x = (i - 5) * 0.34, z = 2.02 - 0.012 * (i - 5) ** 2;
    add(cg, g1, [x, TOP, z], dine);
    const c = control(0);
    flames.push({ c, f: add(fg, glass('#e6f8ff', 0.5, 0.6, 0.9, c), [x, TOP + 0.57, z], dine), h: add(halo, haloMat(), [x, TOP + 0.68, z], dine) });
  }
  const guests = [-1, 1].map((s) => { const g = new Figure({ ctl: control(0.6, -9), organs: false }); g.root.scale.setScalar(0.92); scene.add(g.root); return { g, s }; });
  // what makes him Tycho Brahe: the ruff, the moustache and the brass nose
  const oldCtl = control(1, -9), lace = glass('#dff6ff', 0.9, 0.6, 0.18, oldCtl), rest = (b) => b.userData.rest;
  add(ruffGeo(), lace, V([0, 1.98, 0.02]).sub(rest(man.bones.chest)).toArray(), man.bones.chest);
  add(moustacheGeo(), lace, [0, 0.42, 0.5], man.bones.head).renderOrder = 11;
  add(beardGeo(), lace, [0, 0.16, 0.42], man.bones.head).renderOrder = 11;
  add(noseGeo(), organ('#e9c46a', 0.96, oldCtl), [0, 0.5, 0.5], man.bones.head).renderOrder = 12;

  // the bathroom, and the phone this is playing on
  const homeCtl = control(1, -9), wc = add(toiletGeo(), glass('#c4f0ff', 1.3, 0.75, 0.05, homeCtl), [1.62, FLOOR, -0.55]);
  wc.rotation.y = -0.5;
  wc.scale.setScalar(0.88);
  const roll = add(merged([lathe([[0.09, -0.22], [0.27, -0.22], [0.27, 0.22], [0.09, 0.22], [0.09, -0.22]], 26).rotateZ(Math.PI / 2), new THREE.PlaneGeometry(0.42, 0.6, 1, 6).translate(0, -0.3, 0.27)]), glass('#e9fbff', 0.9, 0.5, 0.12, homeCtl), [2.15, -2.2, -1.2]);
  roll.rotation.y = -0.3;
  const phone = new THREE.Group(), screen = layer(360, 640), sc = screen.getContext('2d');
  scene.add(phone);
  sc.fillStyle = '#0b3a52'; sc.fillRect(0, 0, 360, 640);
  sc.textAlign = 'center'; sc.font = `700 60px ${SANS}`; sc.fillStyle = ICE; sc.fillText('Could your', 180, 90); sc.fillStyle = HOT; sc.fillText('bladder burst?', 180, 154, 330);
  sc.strokeStyle = '#5fc8ee'; sc.lineWidth = 7; sc.beginPath(); sc.arc(180, 270, 52, 0, 7); sc.moveTo(90, 560); sc.quadraticCurveTo(76, 350, 180, 344); sc.quadraticCurveTo(284, 350, 270, 560); sc.stroke();
  sc.fillStyle = HOT; sc.beginPath(); sc.arc(180, 500, 44, 0, 7); sc.fill();
  const map = new THREE.CanvasTexture(screen);
  map.colorSpace = THREE.SRGBColorSpace;
  const glow = add(new THREE.PlaneGeometry(0.5, 0.89), new THREE.MeshBasicMaterial({ map, transparent: true, side: THREE.DoubleSide }), [0, 0, 0.045], phone);
  glow.renderOrder = 6;
  add(solid((x, y, z) => box(x, y, z, 0, 0, 0, 0.29, 0.5, 0.04, 0.04), [-0.4, -0.6, -0.12, 0.4, 0.6, 0.12], 0.03), glass('#c4f0ff', 1, 0.8, 0.08, homeCtl), [0, 0, 0], phone);

  // ---- when things happen
  const t = {
    bladder: at(1, 'bladder'), burst: at(1, 'bursts') + 0.14, cups: at(2, 'cups'), bug: at(2, 'bugging'), wall: at(3, 'wall'), stretch: at(3, 'stretching'), text: at(3, 'texting'), brain: at(3, 'brain'),
    why: at(4), muscle: at(4, 'muscle'), squeeze: at(4, 'squeezing'), now: at(4, 'right'), never: at(5), gives: at(5, 'gives'), wet: at(5, 'wet'), pants: at(5, 'pants'),
    bursts: at(6, 'bursts'), can: at(6, 'can'), rare: at(6, 'rare'), some: at(6, 'somebody'), drunk: at(6, 'drunk'), feel: at(6, 'feel'), has: at(7), killed: at(7, 'killed'), maybe: at(7, 'maybe'), year: at(7, '1601'), polite: at(7, 'polite'), dinner: at(7, 'dinner'), eleven: at(7, 'eleven'), dead: at(7, 'dead'), so: at(8), watch: at(8, 'watch'), again: at(8, 'again'), go: at(8, 'go'),
  };
  const START = [[-1.3, 0.75, 20.4], [0, 0.52, 0]];
  const CAMS = [
    [0, 0, ...START],
    [t.bladder + 0.35, 1.1, [0.5, -0.3, 8.6], [0, -0.55, 0.1]],
    [t.burst + 0.5, 0.5, [0.2, -0.1, 12.5], [0, -0.35, 0.3]],
    [t.cups + 0.1, 1.9, [0, 0.3, 11.6], [0, -1.0, 1.6]],
    [t.bug + 0.3, 0.95, [-1.8, 0.8, 18], [0, 0.3, 0]],
    [t.wall + 0.1, 1.1, [1.6, -0.1, 4.6], [0, -1.12, 0.15]],
    [t.brain + 0.1, 1.15, [-1.4, 2.9, 9.6], [0, 2.3, 0.1]],
    [t.why + 0.85, 0.9, [-2.4, 0.4, 25], [0, -1.35, 0]],
    [t.muscle, 0.95, [0.8, -1.0, 4.9], [0, -1.86, 0.1]],
    [t.now + 0.05, 0.75, [0.25, 1.2, 11.8], [0.1, 0.75, 0.6]],
    [t.never + 0.8, 0.8, [-0.9, 0.3, 14.5], [0, 0.1, 0]],
    [t.gives + 0.05, 0.65, [-0.8, -1.2, 5.2], [0, -1.8, 0.1]],
    [t.wet + 0.15, 0.85, [0.5, 0.6, 24], [0, -1.75, 0]],
    [t.bursts + 0.35, 1.0, [1.0, -0.1, 7.6], [0, -0.95, 0.1]],
    [t.rare + 0.1, 1.15, [0, 23, 42], [0, -4.4, 0]],
    [t.drunk, 1.15, [-1.2, 0.9, 16.2], [0.1, 0.35, 0.3]],
    [t.killed, 0.9, [0.4, 1.9, 10.4], [0, 1.55, 0.2]],
    [t.year, 1.2, [0.8, 1.8, 22.6], [0, 0.6, 0.4]],
    [t.dinner - 0.1, 1.2, [-0.4, 0.7, 14.6], [0, 0.3, 0.4]],
    [t.dead - 0.4, 1.3, [0, 1.7, 21.6], [0, 0.55, 0.5]],
    [t.so + 0.95, 1.1, [1.3, 0.2, 23], [0.5, -1.2, 0]],
    [T, 1.35, ...START],
  ];
  const push = (s) => 0.05 * ramp(s, 0.05, 1) * ramp(s, 1.3, 0.8) + 0.035 * (1 - Math.cos((s / T) * Math.PI * 14)) * 0.5;
  const move = cameraPath({ cam }, CAMS, T, push);

  // poses: [starts, seconds, pose]
  const POSES = [
    [-9, 1, HOLD], [t.bug - 0.1, 0.5, { ...HOLD, lean: [-0.02, 0, 0], head: [-0.05, 0, 0] }], [t.why - 0.2, 0.6, HOLD], [t.squeeze + 0.35, 0.65, POINT], [t.never - 0.1, 0.5, STRAIN], [t.gives + 0.35, 0.7, WET],
    [at(6) - 0.1, 0.7, LOOK], [t.rare - 0.6, 0.7, STAND], [t.rare + 0.45, 0.7, DRUNK], [t.killed + 0.15, 1.0, DINNER], [t.dead - 0.35, 0.55, GONE], [t.so - 0.02, 0.85, PHONE], [T - 1.5, 1.1, HOLD],
  ];
  /** A slow sine that is back where it started when the video loops. */
  const loop = (s, turns) => Math.sin((s / T) * Math.PI * 2 * turns);
  const pose = (s) => POSES.slice(1).reduce((p, [a, d, to]) => (s <= a ? p : blendAll(p, to, ease(clamp((s - a) / d)))), POSES[0][2]);

  // the bladder: size, how full, how visible, cracks
  const size = track([[0, 0, 1.28], [t.burst, 1.0, 2.0], [t.burst + 0.6, 0.3, 0.8], [t.bug, 0.7, 0.92], [t.stretch + 0.4, 1.0, 1.4], [t.muscle, 1, 1.3], [t.gives, 1.3, 1.6], [t.wet + 0.3, 0.8, 0.8], [t.can + 0.1, 0.95, 1.85], [t.rare, 0.6, 1.35], [t.feel + 0.2, 1.8, 1.75], [t.maybe, 0.8, 1.2], [t.dead - 0.2, 4, 1.8], [t.so + 0.6, 0.6, 1.28]]);
  const fill = track([[0, 0, 0.86], [t.burst, 0.9, 0.98], [t.burst + 0.3, 0.1, 0], [t.bug + 0.2, 0.75, 0.42], [t.stretch + 0.4, 1.4, 0.88], [t.gives, 1, 0.97], [t.wet + 0.35, 0.9, 0.06], [t.can, 0.95, 0.96], [t.rare, 0.6, 0.86], [t.feel, 1.5, 0.98], [t.maybe, 0.8, 0.6], [t.dead - 0.2, 4, 0.97], [t.so + 0.6, 0.6, 0.86]]);
  const seen = track([[0, 0, 1], [t.burst + 0.1, 0.1, 0], [t.cups + 0.75, 0.5, 1], [t.dead + 0.2, 0.7, 0.12], [t.so + 0.4, 0.4, 1]]);
  const crack = track([[0, 0, 0], [t.burst, 0.55, 1], [t.burst + 0.3, 0.1, 0], [t.can + 0.15, 0.6, 1], [t.rare - 0.1, 0.4, 0]]);
  const light = track([[0, 0, 1], [t.cups - 0.2, 0.8, 0.42], [t.bug, 0.6, 1], [t.wall, 0.8, 0.5], [t.brain, 0.8, 0.95], [t.muscle, 0.7, 0.5], [t.now - 0.1, 0.5, 1], [t.gives, 0.5, 0.5], [t.wet, 0.5, 1], [t.bursts + 0.3, 0.7, 0.6], [t.rare - 0.2, 0.5, 1], [t.maybe, 0.7, 0.72], [t.dead + 0.25, 0.7, 0.2], [t.so + 0.35, 0.35, 1]]);
  const scan = (from, till, lo, hi) => (s) => (s < till ? mix(lo, hi, clamp((s - from) / 0.75)) : mix(hi, lo, clamp((s - till) / 0.55)));
  const cutCups = scan(t.cups - 1.05, t.bug + 0.35, -1.5, 0.3), cutCrowd = scan(t.rare - 0.95, t.some + 0.05, FLOOR - 0.5, 4.5), cutBar = scan(t.some - 0.15, t.has + 0.35, -2.6, 3.2), cutDine = scan(t.killed + 0.1, t.so - 0.15, FLOOR - 0.4, 4), cutHome = scan(t.so + 0.1, T - 1.15, FLOOR - 0.3, 3.4);

  const TEXTS = [['hey', t.stretch - 0.15, 1], ['hey!', t.text - 0.5, -1], ["it's me again", t.text - 0.05, 1], ['HELLO??', t.brain - 0.35, -1]].map(([w, s, side]) => ({ m: bubble(w), s, side }));
  const REPLY = bubble('in a minute', true);
  const LATE = [['hey', t.drunk - 0.85, 0], ['um, hello?', t.drunk - 0.45, 1], ['HELLO??', t.drunk - 0.05, 2], ['WAKE UP', t.feel - 0.2, 3]].map(([w, s, i]) => ({ m: bubble(w), s, i }));
  for (const m of [...TEXTS, ...LATE].map((b) => b.m).concat(REPLY)) scene.add(m);

  function face(s) {
    const blink = [0.75, 3.9, 6.2, 14.9, 18.2, 27.4, 33.6, 36.1, 41.4].some((b) => Math.abs(s - b) < 0.07), jit = 0.05 * Math.sin(s * 31);
    let f = { look: [0.1 * loop(s, 9), -0.05], lid: 0.85, brow: 0.7, lift: 0.4, smile: -0.5 };
    if (s > t.bladder - 0.2 && s < t.burst) f = { look: [0, -0.9], lid: 0.98, brow: 1, lift: 0.8, gasp: 0.8 };
    else if (s >= t.burst && s < t.bug - 0.4) f = { look: [0, -0.6], lid: 0.98, brow: 0.8, lift: 1, gasp: 1 };
    else if (s >= t.bug - 0.4 && s < t.wall) f = { look: [0.55 * Math.sin(s * 5), -0.5], lid: 0.9, brow: 0.6, lift: 0.5, smile: -0.35 };
    else if (s >= t.wall && s < t.why - 0.1) f = { look: [0.7, 0.55], lid: 0.55, brow: -0.1, lift: 0.1, smile: 0.12 };
    else if (s >= t.why - 0.1 && s < t.squeeze) f = { look: [0.7 * Math.sin(s * 4), -0.1], lid: 0.9, brow: 1, lift: 0.6, smile: -0.8 };
    else if (s >= t.squeeze && s < t.never) f = { look: [0, 0], lid: 0.62, low: -0.75, brow: -0.6, lift: 0.1, smile: 0.95 };
    else if (s >= t.never && s < t.gives) f = { look: [jit, 0.4], lid: 0.28, low: -0.42, brow: -1, lift: -0.4, smile: -0.7 + jit };
    else if (s >= t.gives && s < at(6)) f = { look: [0, -0.95], lid: s < t.wet ? 0.98 : 0.6, brow: 1, lift: 0.7, smile: -0.3, gasp: s < t.pants ? 0.9 : 0 };
    else if (s >= at(6) && s < t.rare - 0.3) f = { look: [0, -0.9], lid: 0.95, brow: 0.8, lift: 0.8, gasp: 0.4 };
    else if (s >= t.rare - 0.3 && s < t.has) f = { look: [0.35 * Math.sin(s * 2.1), 0.1], lid: 0.12, low: -0.8, brow: 0.35, lift: 0.5, smile: 1 };
    else if (s >= t.has && s < t.maybe) f = { look: [0, 0], lid: 0.8, brow: 0.5, lift: 0.4, smile: -0.2 };
    else if (s >= t.maybe && s < t.dead - 0.3) f = { look: [s > t.polite - 0.2 ? Math.sin(s * 5.2) : 0.2, s > t.dinner ? -0.5 : 0], lid: 0.75, brow: s > t.polite - 0.4 ? 1 : 0.2, lift: 0.4, smile: s > t.dinner + 0.5 ? -0.6 : 0.85 };
    else if (s >= t.dead - 0.3 && s < t.so) f = { lid: -1.2, brow: 0.3, lift: 0, smile: -0.2 };
    else if (s >= t.so && s < T - 1.3) f = { look: s > t.watch - 0.2 && s < t.again + 0.3 ? [0, 0.05] : [-0.8, -0.7], lid: 0.8, brow: s > t.watch - 0.2 ? 0.9 : 0.1, lift: 0.5, smile: s > t.watch - 0.2 ? -0.5 : 0.6 };
    if (blink) f.lid = -1.2;
    man.express(f);
  }

  const wp = new THREE.Vector3(), tmp = new THREE.Vector3(), bladderAt = () => man.bladder.pivot.localToWorld(new THREE.Vector3(0, 0.37, 0));
  function dropAt(i, s) {
    const [a, b, c, d, e] = seed[i], r = 0.035 + 0.05 * e;
    if (s >= t.burst && s < t.bug - 0.45) {
      const k = s - t.burst, th = a * 6.283, ph = Math.acos(2 * b - 1), sp = 1.5 + 2.6 * c, go = 1 - Math.exp(-k * 5.5);
      const x = Math.sin(ph) * Math.cos(th) * sp * go * 0.75, y = -0.75 + Math.cos(ph) * sp * go * 0.85, z = 0.3 + Math.abs(Math.sin(ph) * Math.sin(th)) * sp * go * 0.7;
      const n = i % 2, start = t.burst + 0.55 + 1.15 * d, u = clamp((s - start) / 0.95), w = u * u * (3 - 2 * u), side = n ? 1 : -1;
      const p = [mix(x, side * 0.53 + 0.2 * (a - 0.5), w), mix(y, -1.1 + 0.2 * c, w) + 1.9 * Math.sin(Math.PI * w) * (0.6 + 0.4 * b), mix(z, 1.9 + 0.2 * (b - 0.5), w)];
      return [...p, u >= 1 ? 0 : r * (0.8 + 0.5 * ramp(k, 0, 0.2)), 0];
    }
    if (s >= t.bug - 0.6 && s < t.bug + 1.2) {
      const start = t.bug - 0.55 + 0.75 * d, u = clamp((s - start) / 0.6), side = i % 2 ? 1 : -1;
      if (u <= 0 || u >= 1) return [0, 0, 0, 0, 0];
      const to = bladderAt();
      return [mix(side * 0.53, to.x, u) + side * 0.35 * Math.sin(Math.PI * u) * a, mix(-0.4, to.y, u) + 0.9 * Math.sin(Math.PI * u) * (0.5 + b), mix(1.9, to.z, u), r * 0.8 * Math.sin(Math.PI * Math.min(1, u * 1.4 + 0.1)), 0];
    }
    if (s >= t.gives + 0.12 && s < t.pants + 1.1) {
      const start = t.gives + 0.12 + (t.pants + 0.2 - t.gives) * d, k = s - start, leg = i % 3 ? (i % 2 ? 1 : -1) : 0;
      if (k < 0) return [0, 0, 0, 0, 0];
      const y = -1.95 - 1.1 * k - 5.2 * k * k;
      if (y < FLOOR) return [0, 0, 0, 0, 0];
      const f = (-1.95 - y) / 2.9;
      return [leg * mix(0.05, 0.6, Math.min(1, f * 1.25)) + 0.12 * (a - 0.5), y, 0.12 + 0.16 * (b - 0.5) + 0.12 * f, r * (leg ? 0.7 : 0.6) * Math.min(1, k * 9), 0.9];
    }
    return [0, 0, 0, 0, 0];
  }

  // ---- words on the picture
  const over = document.createElement('canvas');
  over.width = W;
  over.height = H;
  const c = over.getContext('2d'), soft = layer(W / 4, H / 4), sg = soft.getContext('2d');
  const phrases = words.flatMap((l) => phrasesOf(l)), plain = (w) => w.w.replace(/[,.]+$/, '');
  phrases.forEach((p, i) => { p.from = i ? p[0].s - 0.04 : -1; p.to = i + 1 < phrases.length ? Math.min(phrases[i + 1][0].s - 0.04, p.at(-1).e + 0.45) : p.at(-1).e + 0.15; });
  const LABELS = [
    ['2 cups is about 500 ml', 250, t.cups + 0.05, t.bug - 0.35],
    ['first nudge: about 150 ml', 160, t.bug - 0.1, t.bug + 1.35],
    ['external sphincter', 250, t.muscle - 0.05, t.squeeze + 0.55],
    ['one study: about 1 in 126,000', 250, t.rare - 0.15, t.some + 0.45],
    ['Tycho Brahe, Prague', 352, t.year + 0.45, t.polite + 0.2],
    ['the real cause is still debated', 352, t.eleven + 0.3, t.so - 0.1],
  ];
  function text(s) {
    c.setTransform(W / 1080, 0, 0, W / 1080, 0, 0);
    c.textBaseline = 'alphabetic';
    c.shadowColor = '#02070c';
    const ti = Math.max(1 - ramp(s, t.burst - 0.3, t.burst), ramp(s, T - 0.75, T - 0.35));
    if (ti > 0) {
      c.globalAlpha = ti;
      c.textAlign = 'center'; c.font = `700 112px ${SANS}`; c.letterSpacing = '-2px'; c.shadowBlur = 24;
      c.fillStyle = ICE; say(c, 'Could your bladder', 540, 206);
      c.fillStyle = HOT; say(c, 'actually burst?', 540, 318);
      c.letterSpacing = '0px';
    }
    // the year, then the days
    const yr = ramp(s, t.year - 0.05, t.year + 0.2) * (1 - ramp(s, t.polite - 0.1, t.polite + 0.2)), dy = ramp(s, t.eleven - 0.15, t.eleven + 0.05) * (1 - ramp(s, t.so - 0.25, t.so - 0.02));
    const big = (w, a, size) => { c.globalAlpha = a; c.textAlign = 'center'; c.font = `700 ${size}px ${SANS}`; c.shadowBlur = 30; c.shadowColor = 'rgba(80,200,255,.55)'; c.fillStyle = 'rgba(150,225,255,.16)'; c.fillText(w, 540, 262); c.strokeStyle = '#bdeeff'; c.lineWidth = 5; c.strokeText(w, 540, 262); c.shadowColor = '#02070c'; };
    if (yr > 0) big('1601', yr, 260);
    const day = clamp(1 + Math.floor((11 * (s - t.eleven + 0.1)) / (t.dead - 0.15 - t.eleven)), 1, 11);
    if (dy > 0) big(`day ${day}`, dy, 210);
    for (const [w, y, a, b] of LABELS) {
      const k = ramp(s, a, a + 0.16) * (1 - ramp(s, b - 0.16, b));
      if (k <= 0) continue;
      c.globalAlpha = k; c.textAlign = 'center'; c.font = `700 50px ${SANS}`; c.shadowBlur = 0;
      const wide = c.measureText(w).width + 64, u = out((s - a) / 0.35), Y = y - 50;
      c.fillStyle = 'rgba(4,20,30,.74)'; c.beginPath(); c.roundRect(540 - (wide * u) / 2, Y, wide * u, 76, 12); c.fill();
      c.strokeStyle = 'rgba(120,215,250,.6)'; c.lineWidth = 2.5; c.stroke();
      c.save(); c.clip(); c.fillStyle = ICE; c.fillText(w, 540, y + 5); c.restore();
    }
    const p = phrases.find((x) => s >= x.from && s < x.to);
    if (p) {
      c.globalAlpha = ramp(s, p.from, p.from + 0.07); c.textAlign = 'left'; c.font = `700 78px ${SANS}`;
      const y = 1462 + 10 * (1 - out((s - p.from) / 0.16)), r = row(c, p.map(plain), 540, 19);
      const x0 = r[0][1] - 130, x1 = r.at(-1)[1] + r.at(-1)[2] + 130, mid = (x0 + x1) / 2, half = (x1 - x0) / 2;
      // a soft dark pool behind the words only, so bright glass never swallows them
      c.save(); c.translate(mid, y - 26); c.scale(half / 100, 1.05); const g = c.createRadialGradient(0, 0, 0, 0, 0, 100);
      g.addColorStop(0, 'rgba(2,8,14,.72)'); g.addColorStop(0.55, 'rgba(2,8,14,.55)'); g.addColorStop(1, 'rgba(2,8,14,0)'); c.fillStyle = g; c.shadowBlur = 0; c.fillRect(-100, -100, 200, 200); c.restore();
      r.forEach(([w, x, l], i) => {
        const said = s >= p[i].s - 0.04, hot = said && (i + 1 === p.length || s < p[i + 1].s - 0.04);
        c.shadowColor = '#02070c'; c.shadowBlur = 22; c.fillStyle = hot ? HOT : said ? ICE : 'rgba(200,232,245,.55)';
        c.fillText(w, x, y);
        if (hot) { c.shadowBlur = 0; c.fillRect(x, y + 18, l * out((s - p[i].s + 0.04) / 0.14), 6); }
      });
    }
    c.globalAlpha = 1;
    c.shadowBlur = 0;
  }

  const screenOf = (v) => { tmp.copy(v).project(cam); return [(tmp.x + 1) * 540, (1 - tmp.y) * 960]; };

  return {
    sizes: {},
    scenes: CAMS.slice(1).map(([a, d], i) => ({ name: `cam ${i + 1}`, from: a - d, dur: d })),
    frame(s) {
      now.value = s;
      move(s);
      // acting: the pose of the moment, plus the fidgeting of someone who has to go
      const p = structuredClone(pose(s)), dance = Math.max(1 - ramp(s, t.burst - 0.2, t.burst + 0.4), ramp(s, t.why - 0.1, t.why + 0.4) * (1 - ramp(s, t.squeeze, t.now)), ramp(s, t.so + 0.4, t.so + 0.9)), W1 = (Math.PI * 2 * Math.round(T * 1.9)) / T, beat = Math.sin(s * W1), shake = ramp(s, t.never + 0.2, t.never + 0.6) * (1 - ramp(s, t.gives + 0.2, t.gives + 0.35));
      p.shift = [p.shift[0] + 0.13 * beat * dance + 0.02 * Math.sin(s * 47) * shake, p.shift[1] - 0.1 * Math.abs(beat) * dance, p.shift[2]];
      p.lean = [p.lean[0] + 0.015 * loop(s, 13), p.lean[1] + 0.06 * Math.sin(s * W1 * 0.5) * dance, p.lean[2] - 0.07 * beat * dance + 0.012 * Math.sin(s * 53) * shake];
      p.hips = [p.hips[0], p.hips[1] + 0.12 * beat * dance, p.hips[2] + 0.05 * beat * dance];
      p.head = [p.head[0] + 0.02 * loop(s, 16), p.head[1] + 0.07 * loop(s, 8), p.head[2] + 0.05 * beat * dance + 0.03 * Math.sin(s * 49) * shake];
      const sway = ramp(s, t.rare + 0.9, t.drunk) * (1 - ramp(s, t.killed, t.killed + 0.5));
      p.lean[2] += 0.13 * Math.sin(s * 3.1) * sway; p.lean[0] += 0.08 * Math.cos(s * 3.1) * sway; p.head[2] += 0.12 * Math.sin(s * 3.1 - 0.7) * sway;
      const no = ramp(s, t.wet + 0.2, t.pants) * (1 - ramp(s, at(6), at(6) + 0.3));
      p.head[1] += 0.18 * Math.sin(s * 11) * no;
      const wag = ramp(s, t.now - 0.3, t.now) * (1 - ramp(s, t.never - 0.1, t.never + 0.1));
      p.wrists[1][2] += 0.14 * Math.sin((s - t.now) * 15) * wag;
      man.pose(p);
      face(s);
      const L = light(s);
      man.ctl.a.value = L;
      man.heart.scale.setScalar(1 + 0.035 * Math.max(0, Math.sin(s * 8)) ** 4);
      const wob = 1 + 0.018 * Math.sin(s * 9) + 0.03 * Math.sin(s * 40) * crack(s) + 0.07 * Math.max(0, Math.sin((s - t.bug) * 10)) * ramp(s, t.bug + 0.3, t.bug + 0.6) * (1 - ramp(s, t.wall - 0.3, t.wall));
      man.setBladder(size(s) * wob, fill(s), seen(s), crack(s));
      man.warm.a.value = 0.25 + 0.75 * seen(s) * Math.min(1, L * 1.4);
      const sleep = ramp(s, t.rare - 0.2, t.some + 0.4) * (1 - ramp(s, t.killed, t.maybe)), off = ramp(s, t.dead - 0.1, t.dead + 0.4) * (1 - ramp(s, t.so + 0.3, t.so + 0.6));
      man.setPulses(s, 18 / T, 1 - Math.max(off, 0.8 * ramp(s, t.burst, t.burst + 0.2) * (1 - ramp(s, t.bug - 0.4, t.bug))));
      const heat = ramp(s, t.text + 0.2, t.brain + 0.2) * (1 - ramp(s, t.muscle - 0.4, t.muscle));
      man.brainHeat.value.set('#5fc8ee').lerp(new THREE.Color('#ffb070'), heat).multiplyScalar((1 - 0.15 * heat + 0.2 * heat * Math.sin(s * 22)) * (1 - 0.65 * sleep));
      // the muscle
      const tight = 0.92 + 0.07 * Math.sin(s * 13), open = ramp(s, t.gives + 0.05, t.gives + 0.25) * (1 - ramp(s, at(6), at(6) + 0.5)), clench = Math.max(ramp(s, t.squeeze - 0.05, t.squeeze + 0.12) * (1 - ramp(s, t.now, t.now + 0.4)), shake);
      man.ring.scale.set((tight - 0.2 * clench) * (1 + 0.6 * open), 1 + 0.35 * clench - 0.25 * open, (tight - 0.2 * clench) * (1 + 0.6 * open));
      man.ringCtl.a.value = Math.min(1, 0.3 + ramp(s, t.muscle - 0.8, t.muscle) * (1 - ramp(s, at(6) + 0.2, at(6) + 0.6))) * (1 - 0.8 * off);
      wearCtl.a.value = L * (ramp(s, t.why + 0.1, t.why + 0.7) * (1 - 0.8 * ramp(s, t.muscle - 0.7, t.muscle - 0.2) * (1 - ramp(s, t.squeeze + 0.2, t.now))) * (1 - 0.75 * ramp(s, t.gives - 0.5, t.gives) * (1 - ramp(s, t.wet - 0.6, t.wet))) * (1 - ramp(s, at(6), at(6) + 0.5)) + ramp(s, t.so + 0.3, t.so + 0.8) * (1 - ramp(s, T - 1.2, T - 0.7)));
      wear.wet.value = s < t.has ? 1.0 * ramp(s, t.gives + 0.4, t.pants + 0.3) : 0;
      // the net
      netCtl.a.value = ramp(s, t.wall - 0.75, t.wall - 0.1) * (1 - ramp(s, t.brain - 0.2, t.brain + 0.3));
      net.visible = netCtl.a.value > 0.01;
      if (net.visible) spark.forEach((m, i) => { const f = Math.max(0, Math.sin(s * 9 - i * 1.7)) ** 6 * ramp(s, t.wall + 0.2, t.stretch + 0.2); m.scale.setScalar(0.8 + 2.4 * f); });
      // cups
      cupCtl.cut.value = cutCups(s);
      cups.forEach(({ g, level }, i) => {
        g.visible = cutCups(s) > -1.45;
        const full = ramp(s, t.burst + 1.3, t.cups + 0.25) * (1 - 0.45 * ramp(s, t.bug - 0.5, t.bug + 0.4));
        level.value = -1.3 + 0.06 + 1.0 * full;
        g.position.y = -1.3 + 0.05 * Math.sin(s * 2.4 + i * 2);
        level.value += g.position.y + 1.3;
      });
      for (let i = 0; i < DROPS; i++) { const [x, y, z, r, st] = dropAt(i, s); M.makeScale(r, r * (1 + st), r).setPosition(x, y, z); drops.setMatrixAt(i, M); }
      drops.instanceMatrix.needsUpdate = true;
      drops.visible = (s > t.burst && s < t.bug + 1.2) || (s > t.gives && s < t.pants + 1.2);
      pool.value = 1.75 * ramp(s, t.gives + 0.75, t.pants + 0.7) * (1 - ramp(s, t.can - 0.5, t.can + 0.3));
      puddle.visible = pool.value > 0.02;
      // crowd, bar, dinner, home
      crowdCtl.cut.value = cutCrowd(s);
      folk.visible = cutCrowd(s) > FLOOR - 0.4;
      barCtl.cut.value = cutBar(s);
      bar.visible = mug.visible = cutBar(s) > -2.55;
      man.side[1].hand.getWorldPosition(wp);
      mug.position.copy(wp).add(V([-0.42, -0.35, 0.3]));
      mug.rotation.set(0, 0, 0.22 + 0.2 * Math.sin(s * 3.1 + 0.5));
      mug.scale.setScalar(0.85);
      beer.value = mug.position.y + 0.72;
      const dc = cutDine(s);
      dineCtl.cut.value = oldCtl.cut.value = dc;
      dine.visible = dc > FLOOR - 0.35;
      const dimmed = 1 - 0.6 * off;
      dineCtl.a.value = dimmed;
      cup.position.copy(wp).add(V([-0.16, -0.45, 0.22]));
      cup.visible = s < t.dead - 0.3;
      flames.forEach(({ c: k, f, h }, i) => {
        const outAt = t.eleven + ((i + 0.6) * (t.dead - 0.05 - t.eleven)) / 11, a = ramp(s, t.maybe - 0.1 + i * 0.03, t.maybe + 0.15 + i * 0.03) * (1 - ramp(s, outAt - 0.04, outAt + 0.05));
        k.a.value = a; h.material.uniforms.a.value = a * (0.85 + 0.15 * Math.sin(s * 17 + i * 3)); f.scale.set(1, 1 + 0.18 * Math.sin(s * 19 + i * 2), 1); h.quaternion.copy(cam.quaternion);
        f.visible = h.visible = a > 0.01 && dine.visible;
      });
      guests.forEach(({ g, s: side }) => {
        g.root.visible = dine.visible;
        if (!dine.visible) return;
        g.ctl.cut.value = dc; g.ctl.a.value = 0.55 * dimmed;
        const toast = Math.max(0, Math.sin(s * 2.2 + side)), d = off;
        g.pose({ ...DINNER, at: [side * 1.95, -0.1, -0.9], turn: -side * 0.42, lean: [0.05 + 0.04 * Math.sin(s * 3 + side), 0, 0], head: [0.05 * Math.sin(s * 6 + side * 2) + 0.2 * d, -side * (0.25 + 0.2 * d), 0], wrists: [[-0.72, 0.0, 1.15], [0.8, 0.35 + 0.5 * toast * (1 - d), 1.1]] });
        g.express({ look: [-side * 0.7, d > 0.3 ? -0.5 : 0], lid: d > 0.3 ? 0.98 : 0.6, brow: d > 0.3 ? 0.9 : 0, lift: d, smile: 1, gasp: d > 0.3 ? 0.8 : Math.max(0, Math.sin(s * 7 + side * 2)) * 0.5 });
      });
      const hc = cutHome(s);
      homeCtl.cut.value = hc;
      wc.visible = roll.visible = hc > FLOOR - 0.25;
      phone.visible = s > t.so + 0.15 && s < T - 0.75;
      man.side[0].hand.getWorldPosition(wp);
      phone.position.copy(wp).add(V([0.16, 0.42, 0.1]));
      phone.rotation.set(-0.25, 0.35, 0.06);
      phone.scale.setScalar(1.25 * ramp(s, t.so + 0.15, t.so + 0.5) * (1 - ramp(s, T - 1.2, T - 0.8)) + 0.001);
      // messages
      const facing = (m) => m.quaternion.copy(cam.quaternion);
      for (const { m, s: a, side } of TEXTS) {
        const u = (s - a) / 1.15;
        m.visible = u > 0 && u < 1.12;
        if (!m.visible) continue;
        const e = clamp(u) ** 1.25;
        man.path.getPoint(e, tmp);
        const k = out(u * 6) * (1 - ramp(u, 0.98, 1.1));
        m.position.set(tmp.x + side * (0.2 + 0.08 * e) * k, tmp.y + 0.05, 0.75);
        m.scale.setScalar(0.86 * k * (1 + 0.5 * ramp(u, 0.96, 1.1)));
        facing(m);
      }
      const ru = ramp(s, t.brain + 0.12, t.brain + 0.3) * (1 - ramp(s, t.why + 0.05, t.why + 0.25));
      REPLY.visible = ru > 0.01;
      REPLY.position.set(0.2, 3.72, 0.5); REPLY.scale.setScalar(1.45 * ru * (1 + 0.04 * Math.sin(s * 12))); facing(REPLY);
      for (const { m, s: a, i } of LATE) {
        const u = s - a, gone = 1 - ramp(s, t.has, t.has + 0.25);
        m.visible = u > 0 && gone > 0.01;
        if (!m.visible) continue;
        const e = ramp(u, 0, 0.5);
        man.path.getPoint(e, tmp);
        const px = [-1.12, 1.05, -1.0, 0.95][i], py = [2.3, 2.5, 2.86, 3.08][i];
        m.position.set(mix(tmp.x, px, e * e), mix(tmp.y, py, e) + 0.03 * Math.sin(s * 3 + i), 0.8);
        m.scale.setScalar(1.15 * out(u * 5) * gone); facing(m);
      }
      // light on the wall behind
      const [bx, by] = screenOf(bladderAt()), dist = cam.position.distanceTo(bladderAt());
      room.uniforms.warm.value.set(bx, by, seen(s) * clamp(size(s) - 0.35, 0, 1.4));
      room.uniforms.far.value = clamp(14 / dist, 0.5, 2.2);
      room.uniforms.dim.value = 1 - 0.55 * off;
      floorCtl.a.value = 1 - 0.7 * ramp(s, t.killed, t.maybe) * (1 - ramp(s, t.so, t.so + 0.4));
      plate.material.uniforms.wet.value = pool.value;
      gl.render(scene, cam);
      // bloom at a quarter of the size, then the words
      sg.globalCompositeOperation = 'copy'; sg.filter = `blur(${W / 300}px)`; sg.drawImage(cv, 0, 0, W / 4, H / 4); sg.filter = 'none';
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H);
      c.drawImage(cv, 0, 0);
      c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.42; c.drawImage(soft, 0, 0, W, H); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
      text(s);
      return over;
    },
  };
}
