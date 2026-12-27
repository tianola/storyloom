// Space Oddity: 1970s silkscreen space poster. Five inks, sprayed grain instead of smooth shading, one tiny figure.
import { shader, say, row } from '../lib.js';

export const fonts = [['Righteous', 'righteous/files/righteous-latin-400-normal.woff2']];
const NIGHT = '#24123a', SUN = '#ffb52e', FIRE = '#f4582a', CREAM = '#ffe9c4', TEAL = '#1f8f8c';

export async function build(W, H) {
  const sky = shader(W, H, `
    float g=h21(floor(p/1.6)+3.), g2=h21(floor(p/1.6)+91.);
    col=mix(hex(0x24123a),hex(0x6b1d5c),step(g,smoothstep(200.,1150.,p.y)*.85));
    vec2 s=p-vec2(880.,640.); float r=length(s);                                             // the sun and its rings
    col=mix(col,hex(0x8a2560),step(g2,.55*smoothstep(360.,130.,r)));
    vec2 id=floor(p/46.), o=fract(p/46.)-.5; float st=h21(id);
    col=mix(col,hex(0xffe9c4),step(.93,st)*smoothstep(.10*st,.07*st,length(o-.5*(vec2(h21(id+3.),h21(id+8.))-.5)))*step(150.,r));
    if(r<92.) col=mix(hex(0xffe9c4),hex(0xffb52e),step(g,smoothstep(-70.,80.,s.x+s.y)));
    // Jupiter
    vec2 c=p-vec2(430.,1500.); float R=790., d=length(c);
    if(d<R){
      vec2 q=c/R; float z=sqrt(1.-dot(q,q)), a=-.24; mat2 M=mat2(cos(a),-sin(a),sin(a),cos(a));
      vec2 b=M*q; float lat=asin(clamp(b.y,-1.,1.)), lon=atan(b.x,z)+t*.12;
      vec2 e=vec2(lon*2.1,lat*9.); vec2 sp=vec2(lon-.30,(lat+.40)*1.9); float eye=length(sp)/.23;
      float ang=1.9*exp(-eye*eye*.7);
      vec2 w=vec2(fbm(e*vec2(1.3,.8)+vec2(0.,3.)),fbm(e*vec2(1.1,.9)+9.))-.5;
      float swirl=fbm(e*vec2(1.8,1.)+w*3.2);
      float band=lat*8.2+w.y*1.9+.55*sin(lon*9.+swirl*7.)*smoothstep(.1,.5,abs(fract(lat*1.6)-.5));
      if(eye<1.45){ band=eye*4.2+atan(sp.y,sp.x)*.32+swirl*.5; }
      float v2=fract(band*.31+.12);
      float n=(g-.5)*.10; v2+=n;
      vec3 k= v2<.20?hex(0xffe9c4): v2<.42?hex(0xffb52e): v2<.62?hex(0xf4582a): v2<.74?hex(0xffe9c4): v2<.90?hex(0xb8323f):hex(0x1f8f8c);
      if(eye<1.) k= fract(band*.42)<.5?hex(0xf4582a):hex(0xb8323f);
      if(eye>1.&&eye<1.22) k=hex(0xffe9c4);
      float lit=dot(vec3(q,z),normalize(vec3(.52,-.74,.42)));                                 // spray shade towards the dark side
      k=mix(k,hex(0x24123a),step(g2,smoothstep(.62,-.20,lit)*1.05));
      k=mix(k,hex(0xffe9c4),step(g,.55*smoothstep(.86,1.02,lit)));
      col=k;
      if(d>R-7.&&lit>.1) col=hex(0xffe9c4);
    } else col=mix(col,hex(0xf4582a),step(g,.75*exp(-(d-R)/42.)*smoothstep(-.1,.7,dot(normalize(c),vec2(.55,-.8)))));
    col*=.94+.09*fbm(p*.02); col+=(h21(p)-.5)*.035;`);
  return (c, t) => {
    c.drawImage(sky(t), 0, 0, 1080, 1920);
    figure(c, 612, 905, 1, t);
    c.textAlign = 'center';
    c.font = '400 122px Righteous';
    [['What if you', CREAM], ['fell into', CREAM], ['Jupiter?', SUN]].forEach(([s, ink], i) => {
      c.fillStyle = NIGHT;
      say(c, s, 546, 250 + i * 124);
      c.fillStyle = ink;
      say(c, s, 540, 243 + i * 124);
    });
    c.font = '400 74px Righteous';
    c.textAlign = 'left';
    for (const [w, x, wide] of row(c, ['Then', 'where’s', 'the', 'ground?'], 540, 20)) {
      c.lineWidth = 20;
      c.lineJoin = 'round';
      c.strokeStyle = NIGHT;
      c.strokeText(w, x, 1452);
      c.fillStyle = w === 'ground?' ? SUN : CREAM;
      c.fillText(w, x, 1452);
    }
  };
}
/** A falling astronaut in three flat inks, with the trail of the fall. */
function figure(c, x, y, k, t) {
  c.save();
  c.translate(x, y);
  c.rotate(0.35 + 0.1 * Math.sin(t));
  c.scale(k, k);
  c.lineCap = c.lineJoin = 'round';
  c.fillStyle = CREAM;
  for (const [dx, h] of [[-46, 190], [0, 260], [44, 160]]) {
    c.globalAlpha = 0.9;
    c.beginPath();
    c.moveTo(dx - 5, -84);
    c.lineTo(dx, -84 - h);
    c.lineTo(dx + 5, -84);
    c.fill();
  }
  c.globalAlpha = 1;
  const limb = (pts, w, ink) => {
    c.strokeStyle = ink;
    c.lineWidth = w;
    c.beginPath();
    pts.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p)));
    c.stroke();
  };
  const body = (o, ink) => {
    limb([[-20, -14], [-72, -44], [-98, -92]], 30 + o, ink);
    limb([[20, -14], [70, -30], [112, -74]], 30 + o, ink);
    limb([[-14, 48], [-44, 98], [-28, 150]], 34 + o, ink);
    limb([[14, 48], [54, 84], [92, 60]], 34 + o, ink);
    c.fillStyle = ink;
    c.beginPath();
    c.roundRect(-38 - o / 2, -34 - o / 2, 76 + o, 104 + o, 26);
    c.fill();
    c.beginPath();
    c.arc(0, -66, 42 + o / 2, 0, 7);
    c.fill();
  };
  body(14, NIGHT);
  body(0, CREAM);
  c.fillStyle = FIRE;
  c.fillRect(-38, 6, 76, 14);
  c.fillStyle = TEAL;
  c.beginPath();
  c.ellipse(4, -64, 31, 25, 0, 0, 7);
  c.fill();
  c.fillStyle = CREAM;
  c.beginPath();
  c.ellipse(-8, -73, 9, 5, -0.5, 0, 7);
  c.fill();
  c.restore();
}
