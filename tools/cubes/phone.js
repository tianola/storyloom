// The one solid object: a phone. Its screen is a drawn canvas.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const rr = (w, h, r) => {
  const s = new THREE.Shape(),
    a = w / 2,
    b = h / 2;
  s.moveTo(-a + r, -b);
  s.lineTo(a - r, -b);
  s.quadraticCurveTo(a, -b, a, -b + r);
  s.lineTo(a, b - r);
  s.quadraticCurveTo(a, b, a - r, b);
  s.lineTo(-a + r, b);
  s.quadraticCurveTo(-a, b, -a, b - r);
  s.lineTo(-a, -b + r);
  s.quadraticCurveTo(-a, -b, -a + r, -b);
  return s;
};

/** screens: {name(c, p)} draws a reel's own screen on the 512x1090 canvas; phone.show(name, p) puts it up. */
export function makePhone(stage, screens = {}) {
  const pm = new THREE.PMREMGenerator(stage.r),
    env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  const g = new THREE.Group(),
    w = 1.0,
    h = 2.08,
    r = 0.16;
  const body = new THREE.Mesh(
    new THREE.ExtrudeGeometry(rr(w, h, r), {
      depth: 0.07,
      bevelEnabled: true,
      bevelThickness: 0.018,
      bevelSize: 0.018,
      bevelSegments: 5,
      curveSegments: 20,
    }),
    new THREE.MeshStandardMaterial({ color: 0x2b2d31, metalness: 0.92, roughness: 0.3, envMap: env, envMapIntensity: 0.55 }),
  );
  body.castShadow = true;
  body.position.z = -0.07;
  g.add(body);
  const glass = new THREE.Mesh(
    new THREE.ShapeGeometry(rr(w - 0.02, h - 0.02, r - 0.01), 20),
    new THREE.MeshStandardMaterial({ color: 0x020203, roughness: 0.08, metalness: 0.2, envMap: env, envMapIntensity: 0.5 }),
  );
  glass.position.z = 0.0195;
  g.add(glass);
  const cv = document.createElement('canvas');
  cv.width = 512;
  cv.height = 1090;
  const c = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  const geo = new THREE.ShapeGeometry(rr(w - 0.075, h - 0.075, r - 0.035), 20),
    uv = geo.attributes.uv,
    ps = geo.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, ps.getX(i) / (w - 0.075) + 0.5, ps.getY(i) / (h - 0.075) + 0.5);
  const screen = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, toneMapped: true, color: 0xd8d8d8 }));
  screen.position.z = 0.021;
  g.add(screen);
  stage.scene.add(g);

  const tile = (x, y, s, k) => {
    const G = c.createLinearGradient(0, y, 0, y + s),
      P = [
        ['#31475c', '#c98a52'],
        ['#1f3340', '#7d9aa3'],
        ['#4a3b34', '#b98b63'],
        ['#24303a', '#56717f'],
        ['#5b4a3a', '#d2a56e'],
        ['#1c2a33', '#93a8a6'],
      ][k % 6];
    G.addColorStop(0, P[0]);
    G.addColorStop(1, P[1]);
    c.fillStyle = G;
    c.fillRect(x, y, s, s);
    c.fillStyle = 'rgba(8,12,16,.55)';
    c.beginPath();
    c.moveTo(x, y + s);
    for (let i = 0; i <= 8; i++) c.lineTo(x + (s * i) / 8, y + s * (0.72 - 0.16 * Math.sin(i * 1.3 + k * 2.1) - 0.07 * Math.sin(i * 2.9 + k)));
    c.lineTo(x + s, y + s);
    c.fill();
  };
  const paint = {
    gallery() {
      c.fillStyle = '#0b0d10';
      c.fillRect(0, 0, 512, 1090);
      c.fillStyle = '#f1efea';
      c.font = '700 46px Inter';
      c.fillText('Photos', 34, 118);
      const s = 150,
        gap = 8;
      for (let i = 0; i < 18; i++) {
        const x = 23 + (i % 3) * (s + gap),
          y = 160 + Math.floor(i / 3) * (s + gap);
        if (i === 4) {
          c.fillStyle = '#d9822b';
          c.fillRect(x, y, s, s);
        } else tile(x, y, s, i * 5 + 2);
      }
    },
    backup(p = 1) {
      c.fillStyle = '#0b0d10';
      c.fillRect(0, 0, 512, 1090);
      c.textAlign = 'center';
      c.fillStyle = '#f1efea';
      c.font = '700 54px Inter';
      c.fillText(p < 1 ? 'Backing up' : 'Backed up', 256, 300);
      c.fillStyle = '#9aa3aa';
      c.font = '500 36px Inter';
      c.fillText(p < 1 ? 'Uploading 1 photo' : 'Your photo is in the cloud', 256, 362);
      c.fillStyle = '#23282d';
      c.beginPath();
      c.roundRect(76, 420, 360, 14, 7);
      c.fill();
      c.fillStyle = '#d9822b';
      c.beginPath();
      c.roundRect(76, 420, Math.max(14, 360 * p), 14, 7);
      c.fill();
      c.textAlign = 'left';
    },
    ...Object.fromEntries(Object.entries(screens).map(([name, draw]) => [name, (p) => draw(c, p)])),
  };
  let last = '';
  g.show = (name, p) => {
    const k = name + (p === undefined ? '' : p.toFixed(2));
    if (k !== last) {
      paint[name](p);
      tex.needsUpdate = true;
      last = k;
    }
  };
  return g;
}
