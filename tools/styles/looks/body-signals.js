// Body Signals: a glass body lit from inside. Everything is cold X-ray blue except the organ the story is about, which glows warm.
import * as THREE from 'three';
import { renderer, shader, solid, smin, ball, capsule, noise, row, say } from '../lib.js';

export const fonts = [['IBM Plex Sans Condensed', 'ibm-plex-sans-condensed/files/ibm-plex-sans-condensed-latin-700-normal.woff2', 700]];
const HOT = '#ff8a3d', ICE = '#dff6ff';

/** Glass: clear where you look straight through, bright where it turns away. */
const glass = (color, power, gain, base = 0) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
  uniforms: { k: { value: new THREE.Color(color) }, p: { value: power }, g: { value: gain }, b: { value: base } },
  vertexShader: 'varying vec3 n,e; varying float y; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); n=normalMatrix*normal; e=-m.xyz; y=(modelMatrix*vec4(position,1.)).y; gl_Position=projectionMatrix*m; }',
  fragmentShader: 'varying vec3 n,e; varying float y; uniform vec3 k; uniform float p,g,b; void main(){ float f=1.-abs(dot(normalize(n),normalize(e))); gl_FragColor=vec4(k*(b+g*pow(f,p))*smoothstep(-2.0,-1.35,y),1.); }',
});
export async function build(W, H) {
  const back = shader(W, H, `float r=length((p-vec2(540.,900.))*vec2(1.,.72)); col=mix(hex(0x0b3a52),hex(0x03090f),smoothstep(40.,860.,r)); col+=vec3(.55,.20,.05)*.55*exp(-pow(length(p-vec2(540.,1290.))/260.,2.)); col+=(h21(p+t)-.5)*.018;`);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 0.1, 60), all = new THREE.Group(); scene.add(all);
  cam.position.set(0, 0.35, 14.6); cam.lookAt(0, 0.35, 0);
  const add = (g, m, at = [0, 0, 0]) => { const q = new THREE.Mesh(g, m); q.position.set(...at); all.add(q); return q; };
  const tube = (pts, r, m, n = 60) => add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), n, r, 12), m);
  // skin
  const S = (x) => Math.abs(x);
  add(solid((X, y, z) => {
    const x = S(X);
    let d = ball(x, y, z, 0, 2.62, 0.05, 0.5, 0.86, 1.14, 1);
    d = smin(d, ball(x, y, z, 0, 2.28, 0.14, 0.3, 1, 1, 1), 0.25);
    d = smin(d, capsule(x, y, z, [0, 1.5, -0.05], [0, 2.2, -0.02], 0.27, 0.24), 0.2);
    d = smin(d, capsule(x, y, z, [0.1, 1.5, -0.05], [0.86, 1.3, -0.05], 0.2, 0.27), 0.35);
    d = smin(d, ball(x, y, z, 0.24, 0.85, 0, 0.72, 0.92, 1.05, 0.66), 0.4);
    d = smin(d, ball(x, y, z, 0, -0.15, 0, 0.72, 1, 1.2, 0.62), 0.5);
    d = smin(d, ball(x, y, z, 0.28, -1.0, 0, 0.66, 1, 0.95, 0.72), 0.45);
    d = smin(d, capsule(x, y, z, [0.42, -1.2, 0], [0.46, -3.2, 0], 0.5, 0.36), 0.22);
    let a = capsule(x, y, z, [0.98, 1.24, -0.05], [1.3, -0.05, -0.08], 0.27, 0.2);
    a = smin(a, capsule(x, y, z, [1.3, -0.05, -0.08], [1.42, -1.25, 0.12], 0.2, 0.13), 0.12);
    a = smin(a, ball(x, y, z, 1.44, -1.52, 0.16, 0.24, 0.62, 1.2, 0.8), 0.14);
    return smin(d, a, 0.16);
  }, [-1.9, -3, -0.95, 1.9, 3.4, 0.95], 0.045), glass('#2f9fd0', 2.6, 0.95, 0.018));
  // skeleton
  const bone = glass('#9fdcf2', 1.4, 0.40, 0.06);
  add(solid((X, y, z) => { const x = S(X); let d = ball(x, y, z, 0, 2.74, 0, 0.41, 0.88, 1, 1.08); d = smin(d, ball(x, y, z, 0, 2.34, 0.17, 0.2, 1, 0.85, 1), 0.15); d = -smin(-d, ball(x, y, z, 0.15, 2.6, 0.43, 0.115), 0.04); d = -smin(-d, ball(x, y, z, 0, 2.44, 0.46, 0.06, 1, 1.4, 1), 0.03); return d; }, [-0.6, 2, -0.65, 0.6, 3.3, 0.65], 0.026), bone);
  for (const s of [-1, 1]) add(new THREE.TorusGeometry(0.1, 0.022, 12, 36), bone, [s * 0.15, 2.66, 0.37]).rotation.y = s * 0.35;
  for (let i = 0; i < 24; i++) { const y = 2.08 - i * 0.142, z = -0.2 + 0.11 * Math.sin(i * 0.33 + 2.5), w = 0.085 + 0.0035 * i; add(solid((x, b, c) => smin(capsule(x, b, c, [0, -0.03, 0], [0, 0.03, 0], w), capsule(S(x), b, c, [0, 0, -0.06], [w * 1.8, 0.01, -0.12], 0.028), 0.03), [-0.4, -0.2, -0.3, 0.4, 0.2, 0.25], 0.026), bone, [0, y, z]); }
  for (let i = 0; i < 10; i++) for (const s of [-1, 1]) { const y = 1.5 - i * 0.165, w = 0.36 + 0.37 * Math.sin(Math.min(1, (i + 1.2) / 6.5) * 1.57), low = 0.2 + i * 0.035, end = i < 7 ? 0.1 : 0.32 + (i - 7) * 0.13; tube([[s * 0.09, y, -0.24], [s * w * 0.72, y + 0.03, -0.36], [s * w, y - low * 0.45, -0.02], [s * w * 0.72, y - low, 0.36], [s * end, y - low * (i < 7 ? 0.75 : 1), 0.45]], 0.034, bone); }
  add(solid((x, y, z) => capsule(x, y, z, [0, 1.36, 0.44], [0, 0.62, 0.5], 0.07, 0.055), [-0.2, 0.4, 0.3, 0.2, 1.5, 0.65], 0.026), bone);
  for (const s of [-1, 1]) {
    tube([[s * 0.08, 1.42, 0.36], [s * 0.45, 1.52, 0.24], [s * 0.9, 1.42, -0.04]], 0.045, bone);
    add(solid((X, y, z) => { const x = X * s; let d = capsule(x, y, z, [0.98, 1.24, -0.05], [1.28, 0.02, -0.07], 0.058); d = smin(d, ball(x, y, z, 0.96, 1.27, -0.05, 0.12), 0.08); return smin(d, ball(x, y, z, 1.29, -0.02, -0.07, 0.085, 1.25, 1, 1), 0.08); }, [-1.5, -0.2, -0.3, 1.5, 1.5, 0.2], 0.026), bone);
    tube([[s * 1.31, -0.06, -0.07], [s * 1.33, -0.65, 0.02], [s * 1.44, -1.2, 0.13]], 0.04, bone); tube([[s * 1.24, -0.06, -0.09], [s * 1.25, -0.65, -0.02], [s * 1.36, -1.2, 0.1]], 0.036, bone);
    for (let f = 0; f < 4; f++) tube([[s * (1.36 + f * 0.035), -1.26, 0.1 + f * 0.03], [s * (1.37 + f * 0.05), -1.55, 0.13 + f * 0.05], [s * (1.37 + f * 0.045), -1.72, 0.16 + f * 0.045]], 0.021, bone, 20);
    add(solid((X, y, z) => { const x = X * s; let d = Math.max(ball(x, y, z, 0.36, -0.86, -0.08, 0.5, 0.82, 1, 0.62), -ball(x, y, z, 0.26, -0.7, 0.14, 0.44, 0.9, 1.05, 0.72)); d = smin(d, capsule(x, y, z, [0.5, -1.2, 0.02], [0.08, -1.32, 0.3], 0.075, 0.06), 0.09); return smin(d, capsule(x, y, z, [0.48, -1.22, 0], [0.26, -1.62, 0], 0.075, 0.06), 0.09); }, [-1, -1.85, -0.6, 1, -0.2, 0.6], 0.03), bone);
    tube([[s * 0.52, -1.2, 0], [s * 0.7, -1.32, 0], [s * 0.6, -2, 0.02], [s * 0.5, -3.1, 0]], 0.082, bone);
  }
  // the way it fills: kidneys and the two pipes down
  const warm = glass('#ff9a55', 1.5, 0.8, 0.16);
  for (const s of [-1, 1]) {
    add(solid((X, y, z) => { const x = X * s; return -smin(-ball(x, y, z, 0.38, 0.02, -0.12, 0.25, 0.72, 1.22, 0.7), ball(x, y, z, 0.2, 0, -0.1, 0.12), 0.09); }, [-0.8, -0.45, -0.45, 0.8, 0.5, 0.25], 0.022), warm);
    tube([[s * 0.24, 0, -0.1], [s * 0.22, -0.4, -0.06], [s * 0.3, -0.75, 0], [s * 0.19, -1.02, 0.08]], 0.028, glass('#ffb070', 1, 0.7, 0.4));
    for (let i = 0; i < 5; i++) add(new THREE.SphereGeometry(0.045, 14, 10), glass('#ffcf80', 0.5, 0.5, 0.8), [s * [0.23, 0.215, 0.27, 0.3, 0.22][i], -0.12 - i * 0.2, [-0.09, -0.06, -0.03, 0, 0.06][i]]);
  }
  const organ = (color, a) => new THREE.ShaderMaterial({ transparent: true, side: THREE.FrontSide, uniforms: { k: { value: new THREE.Color(color) }, a: { value: a } }, vertexShader: 'varying vec3 n,e; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); n=normalMatrix*normal; e=-m.xyz; gl_Position=projectionMatrix*m; }', fragmentShader: 'varying vec3 n,e; uniform vec3 k; uniform float a; void main(){ vec3 N=normalize(n),E=normalize(e); float f=1.-abs(dot(N,E)), s=pow(max(0.,dot(N,normalize(vec3(-.45,.6,.65)))),26.); gl_FragColor=vec4(k*(.62+.5*pow(f,1.6)+.25*N.y)+vec3(1.,.9,.7)*s*.8,mix(a,1.,pow(f,2.))); }' });
  const wall = (o) => (x, y, z) => { let d = ball(x, y, z, 0, -1.12, 0.14, 0.43 + o, 1.02, 0.9, 0.86); d = smin(d, capsule(x, y, z, [0, -1.4, 0.12], [0, -1.66, 0.1], 0.1 + o * 0.6, 0.055 + o * 0.6), 0.14); return d + 0.006 * noise(x * 9, y * 9, z * 9); };
  const B = [-0.62, -1.85, -0.45, 0.62, -0.55, 0.75];
  
  add(solid((x, y, z) => Math.max(wall(-0.055)(x, y, z), y + 0.93 - 0.02 * Math.sin(x * 9)), B, 0.02), organ('#ffb52e', 0.94)).renderOrder = 5;
  add(solid(wall(0), B, 0.02), organ('#ff5a1f', 0.34)).renderOrder = 6;
  // the nerve that calls the brain
  tube([[0.02, -0.85, -0.1], [0.06, -0.4, -0.12], [-0.04, 0.4, -0.02], [0.03, 1.3, -0.04], [0, 2.1, -0.02], [0.02, 2.6, 0]], 0.013, glass('#ffb45e', 0.4, 0.5, 0.7), 160);
  const pulses = [0.1, 0.34, 0.58, 0.82].map(() => add(new THREE.SphereGeometry(0.06, 16, 12), glass('#ffc46a', 0.4, 0.6, 1)));
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 3.6), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 v; void main(){ v=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; void main(){ float r=length(v)*2.; gl_FragColor=vec4(vec3(1.,.42,.12)*.20*pow(max(0.,1.-r),2.2),1.); }' }));
  halo.position.set(0, -1.12, 0.9); all.add(halo);
  all.position.y = 0.03; all.scale.setScalar(0.68);
  const glow = (c, src) => { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.5; c.filter = 'blur(14px)'; c.drawImage(src, 0, 0, 1080, 1920); c.restore(); };
  return (c, t) => {
    c.drawImage(back(t), 0, 0, 1080, 1920);
    all.rotation.y = -0.2 + 0.12 * Math.sin(t);
    pulses.forEach((p, i) => { const u = (0.1 + i * 0.24 + t * 0.4) % 1; p.position.set(0.02, -0.85 + 3.4 * u, -0.05); });
    const r = renderer(W, H); r.setClearColor(0, 0); r.render(scene, cam);
    c.save(); c.globalCompositeOperation = 'lighter'; c.drawImage(r.domElement, 0, 0, 1080, 1920); c.restore(); glow(c, r.domElement);
    c.textAlign = 'center'; c.font = '700 112px "IBM Plex Sans Condensed"'; c.letterSpacing = '-2px';
    c.shadowColor = '#02070c'; c.shadowBlur = 24;
    c.fillStyle = ICE; say(c, 'What if you', 540, 206); c.fillStyle = HOT; say(c, 'hold it too long?', 540, 318);
    c.letterSpacing = '0px'; c.font = '700 74px "IBM Plex Sans Condensed"'; c.textAlign = 'left';
    for (const [w, x, l] of row(c, ['your', 'bladder', 'calls', 'the', 'brain'], 540, 18)) {
      c.shadowBlur = 26; c.fillStyle = w === 'bladder' ? HOT : ICE;
      for (let i = 0; i < 2; i++) c.fillText(w, x, 1462);
      if (w === 'bladder') { c.shadowColor = HOT; c.fillRect(x, 1480, l, 5); c.shadowColor = '#02070c'; }
    }
  };
}
