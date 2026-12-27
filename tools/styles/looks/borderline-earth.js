// Borderline Earth: a relief map built from stacked sheets of cut paper. The border is a strip of red tape.
import { shader, say, row, path, curve } from '../lib.js';

export const fonts = [['Overpass', 'overpass/files/overpass-latin-900-normal.woff2', 900], ['Overpass', 'overpass/files/overpass-latin-700-normal.woff2', 700]];
const RED = '#e4312b', INK = '#12303a', WHITE = '#fdfcf7';
const LINE = curve([[1130, 640], [930, 760], [800, 850], [560, 1010], [330, 1130], [230, 1300], [300, 1500], [180, 1700], [60, 1960]], 20);

export async function build(W, H) {
  const map = shader(W, H, `
    const int N=9; float z=-1.; vec2 hit=p; float lev=0.;
    float me=land(p); lev=floor(me*9.); lev=clamp(lev,0.,8.);
    float sh=0.;                                                    // light from the upper left: higher sheets drop a shadow
    for(int i=1;i<=22;i++){ float s=float(i)*2.1; float o=clamp(floor(land(p+vec2(-.62,-.78)*s)*9.),0.,8.);
      if(o>lev) sh=max(sh,(1.-s/(17.*(o-lev)+6.))); }
    vec3 k[9]; k[0]=hex(0x1c6f8c);k[1]=hex(0x2f93a8);k[2]=hex(0x6cc0bf);k[3]=hex(0xf2dfa6);k[4]=hex(0xa9cf6b);k[5]=hex(0x72b356);k[6]=hex(0x3f9150);k[7]=hex(0x2b7049);k[8]=hex(0xfdfcf7);
    col=k[int(lev)];
    float f=land(p)*9.; float up=clamp(floor(land(p+vec2(-2.4,-3.))*9.),0.,8.);
    if(up<lev) col=mix(col,vec3(1.),.55);                           // the lit cut edge
    col*=1.-.58*clamp(sh,0.,1.);
    col*=.95+.07*fbm(p*.35)+.05*(vn(p*vec2(.05,1.2))-.5);
  `, {}, 'float land(vec2 p){ vec2 q=p/430.; q+=.35*(vec2(vn(q*1.3+4.),vn(q*1.3+17.))-.5); float r=vn(q+vec2(8.3,2.1))*.62+vn(q*2.1+vec2(1.7,9.))*.27+vn(q*4.3)*.11; r=(r-.5)*1.45+.5; float home=smoothstep(430.,150.,length((p-vec2(560.,1010.))*vec2(1.,1.25))); r=mix(r,.51,home); return clamp(r,0.,.999); }');
  return (c, t) => {
    c.drawImage(map(0), 0, 0, 1080, 1920);
    tape(c);
    house(c, 560, 1010);
    c.textAlign = 'center';
    [['This border runs', INK], ['through a house', RED]].forEach(([s, ink], i) => {
      c.font = '900 98px Overpass';
      const w = c.measureText(s).width + 64,
        y = 158 + i * 142;
      sheet(c, () => { c.beginPath(); c.roundRect(540 - w / 2, y, w, 128, 10); }, ink === INK ? WHITE : RED, 14);
      c.fillStyle = ink === INK ? INK : WHITE;
      say(c, s, 540, y + 98);
    });
    c.font = '700 62px Overpass';
    c.textAlign = 'left';
    const words = row(c, ['you', 'sleep', 'in', 'Belgium'], 540, 20),
      x0 = words[0][1] - 34,
      wide = words.at(-1)[1] + words.at(-1)[2] + 34 - x0;
    sheet(c, () => { c.beginPath(); c.roundRect(x0, 1384, wide, 98, 10); }, WHITE, 12);
    for (const [w, x, l] of words) {
      c.fillStyle = w === 'Belgium' ? RED : INK;
      c.fillText(w, x, 1454);
      if (w === 'Belgium') c.fillRect(x, 1465, l, 7);
    }
  };
}
function sheet(c, shape, fill, lift) {
  c.save();
  c.shadowColor = 'rgba(8,30,34,.55)';
  c.shadowBlur = lift;
  c.shadowOffsetX = lift * 0.6;
  c.shadowOffsetY = lift * 0.8;
  c.fillStyle = fill;
  shape();
  c.fill();
  c.restore();
}
function tape(c) {
  c.save();
  c.lineCap = 'butt';
  c.shadowColor = 'rgba(8,30,34,.5)';
  c.shadowBlur = 7;
  c.shadowOffsetX = 4;
  c.shadowOffsetY = 6;
  c.strokeStyle = WHITE;
  c.lineWidth = 34;
  path(c, LINE);
  c.stroke();
  c.shadowColor = 'transparent';
  c.strokeStyle = RED;
  c.lineWidth = 20;
  c.setLineDash([46, 22]);
  path(c, LINE);
  c.stroke();
  c.restore();
}
/** A folded paper house, cut by the border: x to the right, y back, z up. */
function house(c, X, Y) {
  const P = (x, y, z) => [X + (x - y) * 0.87, Y + (x + y) * 0.44 - z],
    A = 178, D = 178, h = 205, top = 365;
  const face = (pts, fill, lift = 0) => sheet(c, () => path(c, pts.map((p) => P(...p)), true), fill, lift);
  c.save();
  c.fillStyle = 'rgba(8,40,30,.42)';
  c.filter = 'blur(9px)';
  path(c, [P(-A, D, 0), P(A, D, 0), P(A + 150, D - 10, 0), P(A + 150, -D - 20, 0), P(A, -D, 0)], true);
  c.fill();
  c.restore();
  // walls in two sheets each side of the border
  face([[-A, D, 0], [0, D, 0], [0, D, h], [-A, D, h]], '#ffd34f', 10);
  face([[0, D, 0], [A, D, 0], [A, D, h], [0, D, h]], '#4aa3df', 10);
  face([[A, D, 0], [A, -D, 0], [A, -D, h], [A, 0, top], [A, D, h]], '#2f7fb8');
  // roof
  face([[-A - 26, D + 30, h - 34], [0, D + 30, h - 34], [0, 0, top + 10], [-A - 26, 0, top + 10]], '#e88f2a', 12);
  face([[0, D + 30, h - 34], [A + 26, D + 30, h - 34], [A + 26, 0, top + 10], [0, 0, top + 10]], '#173f63', 12);
  // the tape climbs over it
  const strip = (w, ink) => face([[-w, D + 30, h - 34], [w, D + 30, h - 34], [w, 0, top + 12], [-w, 0, top + 12]], ink);
  strip(17, WHITE);
  for (let i = 0; i < 5; i++) {
    const a = i / 5 + 0.03, b = a + 0.13,
      q = (u) => [D + 30 - (D + 30) * u, h - 34 + (top + 44 - h) * u];
    face([[-10, ...q(a)], [10, ...q(a)], [10, ...q(b)], [-10, ...q(b)]], RED);
  }
  face([[-17, D, 0], [17, D, 0], [17, D, h - 26], [-17, D, h - 26]], WHITE);
  for (let i = 0; i < 3; i++) face([[-10, D, 8 + i * 58], [10, D, 8 + i * 58], [10, D, 46 + i * 58], [-10, D, 46 + i * 58]], RED);
  // windows, a door, and a bed's worth of life on each side
  face([[-140, D, 78], [-62, D, 78], [-62, D, 150], [-140, D, 150]], WHITE, 3);
  face([[-133, D, 85], [-104, D, 85], [-104, D, 143], [-133, D, 143]], '#7a5a12');
  face([[-98, D, 85], [-69, D, 85], [-69, D, 143], [-98, D, 143]], '#7a5a12');
  face([[58, D, 0], [128, D, 0], [128, D, 138], [58, D, 138]], WHITE, 3);
  face([[66, D, 0], [120, D, 0], [120, D, 130], [66, D, 130]], '#173f63');
  face([[A, 70, 80], [A, -30, 80], [A, -30, 160], [A, 70, 160]], WHITE, 3);
  face([[A, 62, 88], [A, -22, 88], [A, -22, 152], [A, 62, 152]], '#ffe58a');
  // flags
  const flag = (x, y, inks) => {
    const [a, b] = P(x, y, 0);
    c.fillStyle = INK;
    c.fillRect(a - 4, b - 210, 8, 210);
    inks.forEach((k, i) => sheet(c, () => { c.beginPath(); inks.vertical ? c.rect(a + 4 + i * 34, b - 210, 34, 70) : c.rect(a + 4, b - 210 + i * 23.4, 102, 23.4); }, k, 3));
  };
  const be = ['#1a1a1a', '#ffd34f', '#e4312b'];
  be.vertical = true;
  flag(-A - 120, D - 20, be);
  flag(A + 95, D - 60, ['#d2232a', '#fdfcf7', '#274b9f']);
}
