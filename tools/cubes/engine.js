// One cloud of cubes that moves from shape to shape on the words. Every frame is a function of time,
// so frames can be drawn in any order and in several browsers at once.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { rng, HOT } from './shapes.js';

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const ease = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
export const out = (u) => 1 - Math.pow(1 - clamp(u), 4);
export const ramp = (t, a, b) => {
  const u = clamp((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};
export const spring = (t, k = 9) => (t <= 0 ? 0 : 1 - Math.exp(-k * t) * Math.cos(k * 1.05 * t));

/** Give every cube of every shape a seat; cube 17 takes seat 17 in each of them. */
export function seat(list, N, seed) {
  if (list.length > N) throw new Error(`shape has ${list.length} cubes, the cloud has ${N}`);
  const r = rng(seed),
    all = list.slice();
  while (all.length < N) all.push({ ...list[Math.floor(r() * list.length)], s: 0 });
  let lo = [1e9, 1e9, 1e9],
    hi = [-1e9, -1e9, -1e9];
  for (const v of all)
    ['x', 'y', 'z'].forEach((k, i) => {
      lo[i] = Math.min(lo[i], v[k]);
      hi[i] = Math.max(hi[i], v[k]);
    });
  // Columns with equal counts from left to right, each cut into equal layers from bottom to top. The
  // leftmost tenth of one shape becomes the leftmost tenth of the next, so neighbours fly side by side.
  const jig = all.map(() => r()),
    ix = all.map((v, i) => i),
    by = (f) => (p, q) => f(all[p]) - f(all[q]) || jig[p] - jig[q],
    order = [],
    A = 40,
    B = 40;
  ix.sort(by((v) => v.x));
  for (let i = 0; i < A; i++) {
    const col = ix.slice(Math.round((N * i) / A), Math.round((N * (i + 1)) / A)).sort(by((v) => v.y));
    for (let j = 0; j < B; j++)
      order.push(...col.slice(Math.round((col.length * j) / B), Math.round((col.length * (j + 1)) / B)).sort(by((v) => v.z)));
  }
  all.splice(0, N, ...order.map((i) => all[i]));
  const S = {
    n: N,
    p: new Float32Array(N * 3),
    s: new Float32Array(N),
    c: new Float32Array(N * 3),
    g: new Float32Array(N * 3),
    part: new Uint8Array(N),
    lo,
    hi,
  };
  all.forEach((v, i) => {
    S.p.set([v.x, v.y, v.z], i * 3);
    S.s[i] = v.s;
    S.part[i] = v.part;
    const j = v.ao * (0.9 + 0.16 * r());
    S.c.set([v.c[0] * j, v.c[1] * j, v.c[2] * j], i * 3);
    S.g.set(v.g, i * 3);
  });
  return S;
}

const SKY = `
  float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vn(p); p=p*2.03+7.1; a*=.5; } return s; }
  vec3 sky(vec3 d, float t){
    float az=atan(d.x,-d.z), el=d.y;
    vec3 c=mix(vec3(.010,.017,.026),vec3(.002,.004,.009),smoothstep(-.02,.55,el));
    c+=vec3(.026,.013,.006)*exp(-max(el,0.)/.040)*(.55+.45*cos(az*1.3-.5));                // town light on the horizon
    float w=.085+.05*sin(az*3.3+t*.11)+.10*(fbm(vec2(az*2.2,t*.07))-.5);                     // aurora, two curtains
    float w2=.20+.05*sin(az*2.6-1.2-t*.09)+.12*(fbm(vec2(az*1.7+9.,t*.06))-.5);
    float ray=.45+.75*fbm(vec2(az*16.+t*.16,el*1.4));
    float a1=smoothstep(w-.015,w+.03,el)*exp(-max(el-w,0.)*8.), a2=smoothstep(w2-.02,w2+.04,el)*exp(-max(el-w2,0.)*6.);
    c+=ray*(a1*vec3(.008,.050,.044)+a2*vec3(.010,.034,.050));
    vec2 g=vec2(az*62.,el*70.); vec2 id=floor(g); float st=h21(id); vec2 o=fract(g)-.5-.6*(vec2(h21(id+3.),h21(id+8.))-.5);
    c+=step(.955,st)*vec3(.75,.85,1.)*smoothstep(.09,.0,length(o))*(.18+.5*h21(id+1.))*smoothstep(.04,.25,el);
    return c;
  }`;

export class Stage {
  constructor(canvas, W, H, N) {
    this.N = N;
    this.W = W;
    this.H = H;
    const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }));
    r.setPixelRatio(1);
    r.setSize(W, H, false);
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.12;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 80);
    this.lights();
    this.sky();
    this.floor();
    this.cubes();
    this.snow();
    this.post();
  }
  lights() {
    const s = this.scene;
    s.add((this.hemi = new THREE.HemisphereLight(0x9fb8cc, 0x1b1511, 0.55)));
    const k = (this.key = new THREE.DirectionalLight(0xfff1e2, 2.9));
    k.position.set(-3.4, 7.2, 5.6);
    k.castShadow = true;
    k.shadow.mapSize.set(2048, 2048);
    k.shadow.radius = 4;
    k.shadow.bias = -0.0006;
    k.shadow.normalBias = 0.02;
    Object.assign(k.shadow.camera, { left: -4, right: 4, top: 4.6, bottom: -3, near: 1, far: 20 });
    s.add(k, k.target);
    const rim = (this.rim = new THREE.DirectionalLight(0x5aa8d6, 1.7));
    rim.position.set(4.5, 3.4, -5);
    s.add(rim);
    const warm = (this.warm = new THREE.DirectionalLight(0xe07a24, 0.9));
    warm.position.set(-5, 1.2, -3.5);
    s.add(warm);
    this.spill = new THREE.PointLight(0xff8a30, 0, 7, 1.8);
    s.add(this.spill);
  }
  sky() {
    this.skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      toneMapped: false,
      uniforms: { t: { value: 0 }, dim: { value: 1 } },
      vertexShader:
        'varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
      fragmentShader: `varying vec3 d; uniform float t, dim; ${SKY} void main(){ gl_FragColor=vec4(sky(normalize(d),t)*dim,1.); }`,
    });
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), this.skyMat);
    m.frustumCulled = false;
    m.renderOrder = -10;
    this.scene.add(m);
  }
  floor() {
    const f = (this.mirror = new Reflector(new THREE.PlaneGeometry(60, 60), {
      textureWidth: this.W / 2,
      textureHeight: this.H / 2,
      clipBias: 0.003,
      multisample: 0,
      shader: {
        name: 'floor',
        uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, t: { value: 0 }, dim: { value: 1 } },
        vertexShader:
          'uniform mat4 textureMatrix; varying vec4 u; varying vec3 w; void main(){ u=textureMatrix*vec4(position,1.); w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
        fragmentShader: `uniform sampler2D tDiffuse; uniform float t, dim; varying vec4 u; varying vec3 w; ${SKY}
          void main(){
            vec2 q=u.xy/u.w; float far=length(w-cameraPosition), n=vn(w.xz*3.1)-.5;
            vec3 s=vec3(0.); float k=0.;
            for(int i=-3;i<=3;i++) for(int j=-1;j<=1;j++){ float a=exp(-float(i*i)*.16-float(j*j)*.5);
              s+=a*min(texture2D(tDiffuse,q+vec2(float(j)*.0032+n*.004,float(i)*.0052)).rgb,vec3(3.)); k+=a; }
            s/=k;
            vec3 V=normalize(cameraPosition-w); float fr=.16+.62*pow(1.-max(V.y,0.),3.);
            float grit=.86+.28*fbm(w.xz*2.3);
            vec3 c=vec3(.0052,.0066,.0084)*grit+s*fr*grit;
            vec3 hz=sky(normalize(vec3(w.x-cameraPosition.x,.012*far,w.z-cameraPosition.z)),t);
            gl_FragColor=vec4(mix(c,hz*dim,smoothstep(10.,27.,far)),1.);
          }`,
      },
    }));
    f.rotation.x = -Math.PI / 2;
    this.scene.add(f);
    const sh = (this.shade = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({ opacity: 0.55 })));
    sh.rotation.x = -Math.PI / 2;
    sh.position.y = 0.002;
    sh.receiveShadow = true;
    this.scene.add(sh);
  }
  cubes() {
    const N = this.N,
      g = new THREE.BoxGeometry(1, 1, 1),
      m = new THREE.MeshStandardMaterial({ roughness: 0.62, metalness: 0 });
    this.glow = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
    g.setAttribute('glow', this.glow);
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec3 glow; varying vec3 vGlow; varying vec2 vFace;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow=glow; vFace=uv;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vGlow; varying vec2 vFace;')
        .replace(
          '#include <color_fragment>',
          `#include <color_fragment>
          vec2 e2=min(vFace,1.-vFace); float e=min(e2.x,e2.y), aa=fwidth(e)*.75;
          float seam=mix(smoothstep(.0,.09,e),1.,clamp(aa*5.5,0.,.72)); diffuseColor.rgb*=mix(.42,1.,seam);`,
        )
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vGlow*mix(.55,1.,seam);');
    };
    const mesh = (this.mesh = new THREE.InstancedMesh(g, m, N));
    mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 3).fill(1), 3);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    this.scene.add(mesh);
    const r = rng(5);
    this.rand = Float32Array.from({ length: N * 4 }, () => r());
  }
  snow() {
    const n = 520,
      r = rng(9),
      p = new Float32Array(n * 3),
      k = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      p.set([(r() - 0.5) * 13, r() * 8, -7 + r() * 15], i * 3);
      k[i] = r();
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    g.setAttribute('k', new THREE.BufferAttribute(k, 1));
    this.snowMat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: { t: { value: 0 }, a: { value: 1 }, H: { value: this.H } },
      vertexShader: `attribute float k; uniform float t,H; varying float o; void main(){ vec3 p=position; p.y=mod(p.y-8.*t*(1.+floor(k*2.)),8.); p.x+=.35*sin(6.2832*t*2.+k*40.);
        vec4 v=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; float d=-v.z, blur=abs(1./d-1./9.)*9.; gl_PointSize=H*(.010+.016*k)/d*(1.+1.9*blur); o=(.30+.4*k)/(1.+3.4*blur*blur)*smoothstep(1.2,3.,d); }`,
      fragmentShader:
        'uniform float a; varying float o; void main(){ float d=length(gl_PointCoord-.5); gl_FragColor=vec4(vec3(.62,.74,.86)*o*a*smoothstep(.5,.12,d),1.); }',
    });
    const m = new THREE.Points(g, this.snowMat);
    m.frustumCulled = false;
    this.scene.add(m);
  }
  post() {
    const rt = new THREE.WebGLRenderTarget(this.W, this.H, { type: THREE.HalfFloatType, samples: 4 });
    const c = (this.composer = new EffectComposer(this.r, rt));
    c.addPass(new RenderPass(this.scene, this.cam));
    c.addPass((this.bloom = new UnrealBloomPass(new THREE.Vector2(this.W / 2, this.H / 2), 0.42, 0.55, 1.0)));
    c.addPass(new OutputPass());
    this.finish = new ShaderPass({
      uniforms: { tDiffuse: { value: null }, f: { value: 0 } },
      vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `uniform sampler2D tDiffuse; uniform float f; varying vec2 v;
        float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
        void main(){ vec3 c=texture2D(tDiffuse,v).rgb; vec2 d=v-.5; c*=1.-.55*smoothstep(.25,.85,length(d*vec2(.95,.80)));
          c+=(h(gl_FragCoord.xy+f*17.3)-.5)*.022; gl_FragColor=vec4(c,1.); }`,
    });
    c.addPass(this.finish);
  }

  /** World position of cube i in scene S at time t, written to o[0..2]. */
  at(S, i, t, o) {
    const q = S.seat,
      j = i * 3;
    let x = q.p[j],
      y = q.p[j + 1],
      z = q.p[j + 2];
    const part = q.part[i];
    if (S.parts && part) {
      const m = S.parts(part, t);
      if (m) {
        const e = m.elements,
          X = x,
          Y = y,
          Z = z;
        x = e[0] * X + e[4] * Y + e[8] * Z + e[12];
        y = e[1] * X + e[5] * Y + e[9] * Z + e[13];
        z = e[2] * X + e[6] * Y + e[10] * Z + e[14];
      }
    }
    if (S.wave) {
      const w = S.wave(x, y, z, t, part);
      x += w[0];
      y += w[1];
      z += w[2];
    }
    const a = S.rot ? S.rot(t) : 0,
      tx = S.tilt || 0,
      c = Math.cos(a),
      s = Math.sin(a),
      k = S.k || 1;
    if (tx) {
      const C = Math.cos(tx),
        D = Math.sin(tx),
        Y = y * C - z * D;
      z = y * D + z * C;
      y = Y;
    }
    const p = S.at || [0, 0, 0],
      dy = S.lift ? S.lift(t) : 0;
    o[0] = p[0] + k * (x * c + z * s);
    o[1] = p[1] + dy + k * y;
    o[2] = p[2] + k * (z * c - x * s);
  }

  place(scenes, t, dt) {
    let b = 0;
    while (b + 1 < scenes.length && t >= scenes[b + 1].from) b++;
    const B = scenes[b],
      A = b ? scenes[b - 1] : null,
      moving = A && t < B.from + B.dur + dt;
    const N = this.N,
      M = this.mesh.instanceMatrix.array,
      C = this.mesh.instanceColor.array,
      G = this.glow.array,
      R = this.rand;
    const o = [0, 0, 0],
      p = [0, 0, 0],
      q0 = [0, 0, 0],
      pos = [0, 0, 0],
      prev = [0, 0, 0];
    const span = B.stagger ?? 1.3,
      swirl = B.swirl ?? 0.55,
      lift = B.arc ?? 0.5,
      qB = B.seat,
      qA = A && A.seat;
    const rA = A && A.rot ? A.rot(t) : 0,
      rB = B.rot ? B.rot(t) : 0,
      tA = A ? A.tilt || 0 : 0,
      tB = B.tilt || 0;
    const kA = A ? A.k || 1 : 1,
      kB = B.k || 1;
    const path = (i, T, out3) => {
      if (!moving) {
        this.at(B, i, T, out3);
        return 1;
      }
      const n = R[i * 4],
        order = B.order ? B.order(qA, qB, i) : i / N,
        u = clamp(((T - B.from) / B.dur) * (1 + span) - span * (0.9 * order + 0.1 * n));
      if (u <= 0) {
        this.at(A, i, T, out3);
        return 0;
      }
      if (u >= 1) {
        this.at(B, i, T, out3);
        return 1;
      }
      this.at(A, i, T, o);
      this.at(B, i, T, p);
      const e = ease(u),
        h = Math.sin(Math.PI * e),
        w = h * swirl;
      const a = o[1] * 1.3 + p[1] * 0.8 + T * 1.5,
        d = o[0] * 1.1 + p[0] * 0.7;
      const J = 0.05 * h;
      out3[0] = o[0] + (p[0] - o[0]) * e + w * Math.sin(a) + J * (R[i * 4 + 1] - 0.5);
      out3[1] = Math.max(0.03, o[1] + (p[1] - o[1]) * e + h * lift * (0.5 + 0.5 * Math.cos(d)) + J * (R[i * 4 + 2] - 0.5));
      out3[2] = o[2] + (p[2] - o[2]) * e + w * Math.cos(a * 0.8 + d) + J * (R[i * 4 + 3] - 0.5);
      return u;
    };
    for (let i = 0; i < N; i++) {
      const u = path(i, t, pos),
        un = u;
      path(i, t - dt, prev);
      const e = !moving ? 1 : u <= 0 ? 0 : u >= 1 ? 1 : ease(u),
        h = Math.sin(Math.PI * e),
        j = i * 3;
      let size = (moving ? qA.s[i] * kA * (1 - e) : 0) + qB.s[i] * kB * e;
      if (B.size && e === 1) size *= B.size(qB.p[j], qB.p[j + 1], qB.p[j + 2], t, qB.part[i], i);
      size *= 0.965 * (1 - 0.42 * h);
      let vx = pos[0] - prev[0],
        vy = pos[1] - prev[1],
        vz = pos[2] - prev[2];
      const v = Math.hypot(vx, vy, vz);
      let st = size > 1e-5 ? Math.min((v * 0.95) / size, 11) : 0;
      if (v > 1e-7) {
        vx /= v;
        vy /= v;
        vz /= v;
      }
      if (B.spare && !moving && qB.s[i] === 0) {
        // cubes the shape does not need: a stream beside it
        const a = B.spare(i, t, R),
          b = a && B.spare(i, t - dt, R);
        if (a) {
          size = a[3];
          for (let q = 0; q < 3; q++) pos[q] = a[q];
          const dx = a[0] - b[0],
            dy = a[1] - b[1],
            dz = a[2] - b[2],
            w = Math.hypot(dx, dy, dz) || 1;
          vx = dx / w;
          vy = dy / w;
          vz = dz / w;
          st = size > 1e-5 ? Math.min((w * 0.95) / size, 1.2) : 0;
        }
      }
      // rest rotation, plus a tumble on the way
      const ry = (moving ? rA * (1 - e) : 0) + rB * e + h * (R[i * 4 + 1] - 0.5) * 1.2,
        rx = (moving ? tA * (1 - e) : 0) + tB * e + h * (R[i * 4 + 2] - 0.5) * 1.2;
      const c = Math.cos(ry),
        s = Math.sin(ry),
        cx = Math.cos(rx),
        sx = Math.sin(rx),
        thin = size * (1 - 0.035 * st);
      const m = [c, 0, -s, s * sx, cx, c * sx, s * cx, -sx, c * cx],
        K = i * 16;
      for (let a = 0; a < 3; a++) {
        const X = m[a * 3] * thin,
          Y = m[a * 3 + 1] * thin,
          Z = m[a * 3 + 2] * thin,
          d = (X * vx + Y * vy + Z * vz) * st;
        M[K + a * 4] = X + vx * d;
        M[K + a * 4 + 1] = Y + vy * d;
        M[K + a * 4 + 2] = Z + vz * d;
        M[K + a * 4 + 3] = 0;
      }
      M[K + 12] = pos[0];
      M[K + 13] = pos[1];
      M[K + 14] = pos[2];
      M[K + 15] = 1;
      const hot = h * (R[i * 4 + 3] > 0.74 ? 0.34 : 0.02);
      for (let a = 0; a < 3; a++) {
        const cA = moving ? qA.c[j + a] : 0,
          gA = moving ? qA.g[j + a] * (A.lamp ? A.lamp(qA.p[j], qA.p[j + 1], qA.p[j + 2], t, qA.part[i], i, a) : 1) : 0;
        C[j + a] = cA * (1 - e) + qB.c[j + a] * e;
        G[j + a] =
          gA * (1 - e) +
          qB.g[j + a] * (B.lamp ? B.lamp(qB.p[j], qB.p[j + 1], qB.p[j + 2], t, qB.part[i], i, a) : 1) * e +
          (hot + (B.spare && !moving && qB.s[i] === 0 ? 0.1 : 0)) * HOT[a];
      }
    }
    this.mesh.instanceMatrix.needsUpdate = this.mesh.instanceColor.needsUpdate = this.glow.needsUpdate = true;
  }
  draw(t, f, loop, indoor = 0, dim = indoor) {
    this.skyMat.uniforms.dim.value = this.mirror.material.uniforms.dim.value = 1 - 0.93 * dim;
    this.snowMat.uniforms.a.value = 1 - indoor;
    this.key.position.set(-3.4 + 3.0 * indoor, 7.2, 5.6 + 1.6 * indoor);
    this.rim.intensity = 1.7 + 0.5 * indoor;
    this.skyMat.uniforms.t.value = this.mirror.material.uniforms.t.value = 5 * Math.sin(2 * Math.PI * loop);
    this.snowMat.uniforms.t.value = loop;
    this.finish.uniforms.f.value = f;
    this.composer.render();
  }
}
