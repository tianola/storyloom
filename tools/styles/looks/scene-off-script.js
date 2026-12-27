// Scene Off Script: shadow theatre. Cut leather puppets on rods behind a lit cloth; colour only where the leather is pierced.
import { shader, noise, row, say, path, curve, TAU } from '../lib.js';

export const fonts = [['Limelight', 'limelight/files/limelight-latin-400-normal.woff2']];
const INK = '#160a06', GLOW = '#ffe2a0', RED = '#e2321f', GREEN = '#2f9e63', BLUE = '#2a86c7', AMBER = '#ffab2e';

export async function build(W, H) {
  const cloth = shader(W, H, `
    vec2 q=p-vec2(560.,1010.); float r=length(q*vec2(1.,.86));
    col=mix(hex(0xfff0bd),hex(0xffb545),smoothstep(60.,560.,r)); col=mix(col,hex(0xc4501a),smoothstep(430.,980.,r)); col=mix(col,hex(0x3d1009),smoothstep(760.,1320.,r));
    float wv=.5+.5*sin(p.x*1.35)*sin(p.y*1.35); col*=.93+.09*wv; col*=.94+.12*fbm(p*vec2(.012,.004)+t*.05);
    col*=1.-.10*exp(-abs(p.x-250.-9.*sin(p.y*.004))/9.)-.08*exp(-abs(p.x-835.-7.*sin(p.y*.005))/8.);`);
  return (c, t) => {
    c.drawImage(cloth(t), 0, 0, 1080, 1920);
    // a set in the distance: softer, because it hangs further from the cloth
    c.save(); c.filter = 'blur(5px)'; c.globalAlpha = 0.5; far(c); c.restore();
    floor(c);
    camera(c, 235, 1290, t);
    actor(c, 690, 1290, t);
    crowd(c, t);
    curtain(c, t);
    c.textAlign = 'center';
    c.fillStyle = GLOW;
    c.font = '400 98px Limelight';
    say(c, 'His best line', 540, 222);
    c.fillStyle = AMBER;
    say(c, 'wasn’t written', 540, 338);
    c.font = '400 76px Limelight';
    c.textAlign = 'left';
    for (const [w, x, l] of row(c, ['He', 'just', 'said', 'it'], 540, 24)) {
      c.fillStyle = w === 'said' ? AMBER : GLOW;
      c.fillText(w, x, 1462);
      if (w === 'said') for (let i = 0; i * 17 < l; i++) { c.beginPath(); c.arc(x + 6 + i * 17, 1488, 4.5, 0, TAU); c.fill(); }
    }
  };
}
const solid = (c, pts, n = 10, ink = INK) => { c.fillStyle = ink; path(c, n ? curve(pts, n, true) : pts, true); c.fill(); };
/** A hole in the leather with dyed skin behind it. */
const pierce = (c, ink, draw) => { c.save(); c.beginPath(); draw(); c.fillStyle = ink; c.shadowColor = ink; c.shadowBlur = 16; c.fill(); c.restore(); };
const rod = (c, a, b) => { c.strokeStyle = INK; c.lineCap = 'round'; c.lineWidth = 9; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); };
const pin = (c, x, y, r = 13) => { c.fillStyle = INK; c.beginPath(); c.arc(x, y, r + 7, 0, TAU); c.fill(); pierce(c, GLOW, () => c.arc(x, y, r * 0.42, 0, TAU)); };

function far(c) {
  c.fillStyle = '#5a1a0a';
  for (const [x, y, w, h] of [[420, 830, 110, 480], [540, 740, 90, 570], [640, 880, 130, 430], [890, 800, 110, 510]]) { c.fillRect(x, y, w, h); path(c, [[x - 14, y], [x + w / 2, y - 80], [x + w + 14, y]], true); c.fill(); }
}
function floor(c) {
  c.fillStyle = INK; c.fillRect(0, 1290, 1080, 640);
  for (let x = 40; x < 1080; x += 100) pierce(c, x % 200 === 40 ? RED : AMBER, () => { c.moveTo(x, 1318); c.lineTo(x + 24, 1340); c.lineTo(x, 1362); c.lineTo(x - 24, 1340); c.closePath(); });
  for (let x = 90; x < 1080; x += 100) pierce(c, GLOW, () => c.arc(x, 1340, 6, 0, TAU));
}
/** The first rows of the audience, against the light that falls off the cloth. */
function crowd(c, t) {
  const g = c.createLinearGradient(0, 1500, 0, 1900);
  g.addColorStop(0, INK); g.addColorStop(0.35, '#7a2a10'); g.addColorStop(1, '#3a0f08');
  c.fillStyle = g; c.fillRect(0, 1505, 1080, 420);
  for (const [y, k, ink, off] of [[1690, 0.8, '#2c0c07', 40], [1800, 1.05, INK, -30]])
    for (let i = 0; i < 9; i++) {
      const x = off + i * 150 * k + 14 * noise(i, y), b = y + 16 * noise(i * 3, y) + 3 * Math.sin(t * 2 + i), r = (52 + 9 * noise(i, 7)) * k;
      c.fillStyle = ink; c.beginPath(); c.ellipse(x, b, r * 0.86, r, 0, 0, TAU); c.fill();
      if (i % 4 === 1) { c.beginPath(); c.arc(x, b - r * 1.05, r * 0.42, 0, TAU); c.fill(); }
      c.beginPath(); c.roundRect(x - r * 1.5, b + r * 0.85, r * 3, 300, r); c.fill(); c.fillRect(x - r * 0.35, b, r * 0.7, r * 1.4);
    }
}
function camera(c, x, y, t) {
  // tripod, box, two film reels
  c.save(); c.translate(x, y);
  c.strokeStyle = INK; c.lineWidth = 19; c.lineCap = 'round';
  for (const d of [-125, 10, 130]) { c.beginPath(); c.moveTo(0, -330); c.lineTo(d, 6); c.stroke(); }
  c.lineWidth = 9; c.beginPath(); c.moveTo(-62, -165); c.lineTo(66, -165); c.stroke();
  c.translate(0, -400); c.rotate(-0.05);
  c.fillStyle = INK; c.beginPath(); c.roundRect(-125, -88, 235, 170, 14); c.fill();
  path(c, [[105, -30], [152, -34], [205, -76], [205, 66], [152, 26], [105, 22]], true); c.fill();
  for (const [a, b, r] of [[-78, -172, 86], [70, -158, 72]]) {
    c.beginPath(); c.arc(a, b, r, 0, TAU); c.fillStyle = INK; c.fill();
    for (let i = 0; i < 5; i++) { const q = (i / 5) * TAU + t * 1.6; pierce(c, i % 2 ? AMBER : GLOW, () => c.ellipse(a + r * 0.56 * Math.cos(q), b + r * 0.56 * Math.sin(q), r * 0.25, r * 0.19, q, 0, TAU)); }
    pierce(c, RED, () => c.arc(a, b, r * 0.13, 0, TAU));
  }
  pierce(c, GREEN, () => c.roundRect(-98, -58, 80, 46, 6));
  pierce(c, RED, () => c.arc(62, -36, 15, 0, TAU));
  for (let i = 0; i < 7; i++) pierce(c, GLOW, () => c.rect(-98 + i * 28, 30, 14, 26));
  c.restore();
}
function actor(c, x, y, t) {
  const swing = 0.05 * Math.sin(t * 2);
  c.save(); c.translate(x, y); c.scale(0.98, 0.98);
  rod(c, [20, -300], [245, 700]); 
  // cloak
  solid(c, [[-30, -505], [60, -515], [120, -450], [176, -300], [232, -120], [262, -24], [190, -44], [150, -8], [96, -40], [48, -10], [20, -160], [-20, -330]]);
  for (let i = 0; i < 5; i++) pierce(c, i % 2 ? AMBER : RED, () => { const X = 82 + i * 27, Y = -372 + i * 66; c.moveTo(X, Y - 25); c.quadraticCurveTo(X + 23, Y, X, Y + 25); c.quadraticCurveTo(X - 23, Y, X, Y - 25); });
  // legs with boots
  solid(c, [[-34, -260], [30, -262], [36, -150], [24, -20], [56, -6], [54, 4], [-26, 4], [-22, -60], [-36, -150]], 8);
  solid(c, [[-46, -262], [10, -262], [-30, -140], [-92, -26], [-74, -6], [-120, 4], [-150, -2], [-136, -30], [-84, -140]], 8);
  for (const [a, b] of [[4, -130], [-68, -118]]) pierce(c, BLUE, () => c.ellipse(a, b, 9, 30, a ? 0.35 * (a < 0) : 0, 0, TAU));
  // body
  solid(c, [[-62, -500], [0, -522], [62, -500], [70, -400], [52, -320], [78, -238], [0, -222], [-78, -238], [-54, -320], [-74, -400]]);
  pierce(c, GREEN, () => { c.moveTo(-34, -474); c.lineTo(34, -474); c.lineTo(22, -372); c.lineTo(-22, -372); c.closePath(); });
  c.fillStyle = INK; c.fillRect(-5, -480, 10, 112); for (let i = 0; i < 3; i++) c.fillRect(-40, -452 + i * 30, 80, 6);
  for (let i = 0; i < 5; i++) pierce(c, AMBER, () => c.arc(-42 + i * 21, -318, 7, 0, TAU));
  for (let i = 0; i < 4; i++) pierce(c, RED, () => { const X = -50 + i * 33; c.moveTo(X, -292); c.lineTo(X + 12, -248); c.lineTo(X - 12, -248); c.closePath(); });
  // near arm, raised: the script has just been thrown away
  c.save(); c.translate(-50, -478); c.rotate(0.1 + swing);
  solid(c, [[-26, -14], [26, -14], [-40, 80], [-120, 118], [-150, 96], [-76, 56]], 8); pin(c, -4, 2);
  c.translate(-126, 104); c.rotate(-0.5 + swing);
  solid(c, [[-18, -16], [16, -20], [-24, -128], [-10, -168], [-34, -160], [-44, -178], [-52, -156], [-72, -160], [-58, -126]], 8); pin(c, 0, -4, 11);
  rod(c, [-40, -130], [-290, 640]);
  c.restore();
  // head in profile, mouth open, hat with a plume
  c.save(); c.translate(0, -520); c.rotate(-0.06 + swing * 0.5);
  solid(c, [[34, 22], [46, -40], [62, -96], [40, -156], [-24, -170], [-62, -146], [-66, -112], [-88, -88], [-68, -72], [-76, -58], [-54, -46], [-74, -26], [-56, 0], [-20, 4], [-26, 26]], 7);
  pierce(c, GLOW, () => c.ellipse(-36, -106, 15, 8, 0.1, 0, TAU)); c.fillStyle = INK; c.beginPath(); c.arc(-41, -106, 6, 0, TAU); c.fill();
  pierce(c, RED, () => c.arc(0, -66, 15, 0, TAU));
  solid(c, [[-142, -140], [-60, -168], [-52, -240], [20, -262], [62, -226], [66, -166], [112, -146], [40, -138], [-60, -138]], 8);
  for (let i = 0; i < 5; i++) pierce(c, i % 2 ? RED : AMBER, () => c.arc(-34 + i * 21, -176, 7, 0, TAU));
  solid(c, [[40, -232], [92, -330], [190, -352], [262, -290], [272, -196], [232, -248], [226, -190], [186, -258], [170, -204], [138, -262], [110, -212], [84, -222]], 8);
  for (const [a, b] of [[110, -292], [156, -308], [204, -296]]) pierce(c, BLUE, () => c.ellipse(a, b, 17, 7, -0.5, 0, TAU));
  c.restore();
  // loose pages in the air
  for (const [a, b, r, k] of [[-230, -700, 0.5, 1], [-330, -520, -0.4, 0.8], [-120, -790, -0.25, 0.75], [-292, -380, 1.0, 0.7]]) {
    c.save(); c.translate(a, b + 6 * Math.sin(t * 3 + a)); c.rotate(r); c.scale(k, k); c.fillStyle = INK; c.fillRect(-38, -50, 76, 100);
    for (let i = 0; i < 5; i++) pierce(c, GLOW, () => c.rect(-26, -36 + i * 17, i % 2 ? 36 : 52, 6)); c.restore();
  }
  c.restore();
}
function curtain(c, t) {
  const drape = (x0, x1, y0, y1, ink, edge) => { const g = c.createLinearGradient(x0, 0, x1, 0); for (let i = 0; i <= 10; i++) g.addColorStop(i / 10, i % 2 ? ink : edge); return g; };
  // pelmet behind the title, with a scalloped gold hem
  c.save(); c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 30; c.shadowOffsetY = 12;
  c.fillStyle = drape(0, 1080, 0, 0, '#5c0d12', '#3a070c'); c.beginPath(); c.moveTo(0, 0); c.lineTo(1080, 0); c.lineTo(1080, 400);
  for (let i = 5; i >= 0; i--) c.quadraticCurveTo(i * 180 + 90, 500, i * 180, 400);
  c.closePath(); c.fill(); c.restore();
  c.strokeStyle = AMBER; c.lineWidth = 9; c.beginPath(); c.moveTo(0, 400); for (let i = 0; i < 6; i++) c.quadraticCurveTo(i * 180 + 90, 500, i * 180 + 180, 400); c.stroke();
  for (let i = 0; i < 54; i++) { const x = i * 20 + 10, u = (x % 180) / 180, y = 400 + 200 * u * (1 - u); c.lineWidth = 4; c.beginPath(); c.moveTo(x, y + 4); c.lineTo(x + 2 * Math.sin(t + i), y + 26); c.stroke(); }
}
