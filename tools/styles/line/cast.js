// People and animals for the one-line look. The line comes in at one side of the neck, goes round the head once and
// leaves at the other side, so any number of them can hang on the same line.
import { clamp, mix, smooth, TAU } from '../lib.js';
import { brush, blob, dot, INK, RED, PINK, WHITE } from './line.js';

const EAR = [[250, 60], [292, 66], [308, 4], [290, -58], [248, -36]];
const flip = (l) => l.map(([u, v, w]) => [-u, v, w]).reverse();
const scallops = (n) => [...Array(n)].flatMap((_, i) => [[0, 1], [0.22, 1.28], [0.78, 1.28]].map(([d, r]) => {
  const g = 0.12 + ((i + d) / n) * (Math.PI - 0.24);
  return [252 * r * Math.cos(g), -110 - 214 * r * Math.sin(g), d ? 18 : 12];
}));
/** The top of the head from the right temple to the left one. A point given twice is a sharp corner. */
const HAIR = {
  spikes: [[190, -225], [215, -360, 9], [215, -362, 9], [128, -285], [118, -418, 9], [118, -420, 9], [45, -318], [8, -440, 9], [8, -442, 9], [-42, -318], [-110, -418, 9], [-110, -420, 9], [-128, -285], [-212, -352, 9], [-212, -354, 9], [-190, -225]],
  bun: [[170, -262], [60, -316], [112, -400], [50, -486], [-50, -486], [-112, -400], [-60, -316], [-170, -262]],
  curls: scallops(8),
  hat: [[238, -175], [350, -160], [352, -162], [340, -205], [205, -222], [188, -400], [60, -385], [0, -365], [-60, -385], [-188, -400], [-205, -222], [-340, -205], [-352, -162], [-350, -160], [-238, -175]],
  tuft: [[150, -276], [30, -318], [60, -400], [0, -420], [-40, -370], [10, -345], [40, -380], [-20, -318], [-150, -276]],
  bald: [[150, -276], [0, -318], [-150, -276]],
};
const LONG = [[262, -120], [296, 60], [276, 300], [277, 302], [345, 296], [368, 40], [316, -210], [180, -345], [0, -384], [-180, -345], [-316, -210], [-368, 40], [-345, 296], [-277, 302], [-276, 300], [-296, 60], [-262, -120]];

/** x, y: the middle of the head; k: 1 is 500 wide. yawn 0..1, eyes 0..1 open, look [-1..1, -1..1], wide: scared round eyes. */
export function person({ x, y, k = 1, a = 0, hair = 'bald', yawn = 0, eyes = 1, look = [0, 0], wide = 0, smile = 0.5, back = false, glasses = false, beard = false, brow = 0, w = 1 }) {
  const C = Math.cos(a), S = Math.sin(a), thick = (0.42 + 0.58 * k) * w;
  const at = (l) => l.map(([u, v, q = 19]) => [x + k * (u * C - v * S), y + k * (u * S + v * C), q * thick]);
  const J = 46 * yawn, sides = hair === 'long' ? [] : EAR;
  const round = [
    [-66, 440 + J], [-72, 352 + J], [20, 346 + J], [110, 322 + J], [178, 252 + J * 0.6], [228, 150], ...sides, [236, -110],
    ...(hair === 'long' ? LONG : HAIR[hair]), [-236, -110], ...flip(sides), [-228, 150], [-178, 252 + J * 0.6], [-104, 330 + J], [10, 356 + J], [70, 350 + J], [66, 440 + J],
  ];
  const m = clamp(yawn), lip = (u, v, i) => [mix(u * 0.72, u, m), mix(150 - smile * 26 * Math.abs(u / 112) ** 1.6 + (i ? 5 : -5), v + J * 0.4 * (v > 100), m), mix(13, 18, m)];
  const mouth = at([lip(-112, 118, 0), lip(-92, 26, 0), lip(-22, -14, 0), lip(58, -2, 0), lip(112, 62, 0), lip(116, 160, 1), lip(70, 240, 1), lip(-6, 256, 1), lip(-78, 218, 1)]);
  const E = eyes * (1 - smooth(0.25, 0.7, yawn)), up = -30 * yawn - 26 * brow - 24 * wide;
  return {
    at,
    line: at(back ? flip(round) : round),
    chin: at([[0, 350 + J]])[0],
    /** Everything inside the outline, u of it drawn. */
    draw(c, u = 1) {
      if (u <= 0) return;
      const part = (i) => ({ to: smooth(i * 0.12, i * 0.12 + 0.4, u), dry: false });
      if (m > 0.04) {
        blob(c, mouth, RED);
        if (m > 0.3) {
          blob(c, at([[-62, 200], [0, 162], [66, 192], [50, 236 + J * 0.4], [-6, 246 + J * 0.4], [-50, 226 + J * 0.4]].map(([p, q]) => [p * m, mix(150, q, m)])), PINK);
          blob(c, at([[-50, 14], [-12, -2], [44, 6], [50, 34], [0, 40], [-42, 44]].map(([p, q]) => [p * mix(0.8, 1, m), mix(146, q, m)])), WHITE);
        }
      }
      brush(c, mouth, { ...part(3), close: true });
      for (const s of [-1, 1]) {
        const [[ex, ey]] = at([[s * 112, -66]]);
        if (wide > 0.05) {
          const r = 62 * k * wide;
          dot(c, ex, ey, r + 9 * thick); dot(c, ex, ey, r, r, WHITE);
          dot(c, ex + r * 0.45 * look[0], ey + r * 0.45 * look[1], r * 0.4 * u);
        } else if (E > 0.25) {
          const [[px, py]] = at([[s * 112 + 26 * look[0], -66 + 22 * look[1]]]);
          dot(c, px, py, 21 * k * smooth(0.1, 0.5, u), 31 * k * E * smooth(0.1, 0.5, u));
          if (E < 0.75) brush(c, at([[s * 160, -84, 8], [s * 112, -98, 17], [s * 62, -84, 8]]), part(0));
        } else {
          brush(c, at([[s * 170, -86, 9], [s * 118, -52, 22], [s * 52, -80, 10]]), part(0));
          if (yawn > 0.6) {
            brush(c, at([[s * 180, -54, 6], [s * 206, -42, 11], [s * 214, -28, 4]]), part(1));
            brush(c, at([[s * 186, -88, 5], [s * 212, -90, 10], [s * 220, -86, 4]]), part(1));
          }
        }
        brush(c, at([[s * 164, -168 + up + 10 * brow, 8], [s * 106, -196 + up, 24], [s * 50, -178 + up - 6 * brow, 9]]), part(1));
        if (glasses) brush(c, at([[s * 24, -70, 11], [s * 60, -128, 11], [s * 150, -130, 11], [s * 186, -66, 11], [s * 140, -4, 11], [s * 60, -8, 11], [s * 24, -68, 11]]), part(1));
      }
      brush(c, at([[-14, -92 - 10 * m, 8], [-30, -46 - 10 * m, 13], [0, -34 - 10 * m, 15], [26, -46 - 10 * m, 9]].map(([p, q, r]) => [p, q + 26 * (1 - m), r])), part(2));
      if (beard) for (let i = -4; i <= 4; i++) brush(c, at([[i * 34, 262 + J - 7 * i * i * 0.5, 8], [i * 36, 300 + J - 7 * i * i * 0.5, 14], [i * 37, 326 + J - 7 * i * i * 0.5, 4]]), part(3));
    },
  };
}

/** A sitting dog's head and chest, seen from the front. */
export function dog({ x, y, k = 1, yawn = 0, look = 0, wag = 0 }) {
  const at = (l) => l.map(([u, v, q = 20]) => [x + k * u, y + k * v, q * (0.42 + 0.58 * k)]), J = 70 * yawn, ear = 12 * wag - 26 * yawn;
  const m = clamp(yawn);
  return {
    line: at([
      [330, 560], [260, 440], [180, 300 + J * 0.4], [214, 190], [236, 60], [240, 58], [330, 130 + ear], [392, 60 + ear], [360, -120], [250, -230], [160, -232], [60, -262], [-60, -262], [-160, -232], [-250, -230], [-360, -120], [-392, 60 - ear],
      [-330, 130 - ear], [-240, 58], [-236, 60], [-214, 190], [-180, 300 + J * 0.4], [-250, 440], [-310, 560],
    ]),
    draw(c, u = 1) {
      if (u <= 0) return;
      const part = (i) => ({ to: smooth(i * 0.12, i * 0.12 + 0.4, u), dry: false });
      let hang;
      // the patch round one eye
      blob(c, at([[40, -120], [110, -190], [190, -130], [180, -20], [100, 10], [44, -40]]), RED);
      const mouth = at([[-130, 120], [-60, 104], [0, 118], [60, 104], [130, 120], [mix(90, 122, m), mix(150, 250, m)], [56, mix(166, 330, m)], [-56, mix(166, 330, m)], [-mix(90, 122, m), mix(150, 250, m)]]);
      if (m > 0.05) {
        blob(c, mouth, RED);
        const tongue = at([[-60, mix(150, 250, m), 12], [0, mix(150, 200, m), 12], [60, mix(150, 250, m), 12], [54, mix(160, 345, m), 14], [0, mix(166, 385, m), 14], [-54, mix(160, 345, m), 14]]);
        hang = () => { blob(c, tongue, PINK); if (m > 0.4) brush(c, tongue, { close: true, dry: false }); };
        if (m > 0.4) for (const s of [-1, 1]) blob(c, at([[s * 104, 118], [s * 74, 112], [s * 86, 118 + 52 * m]]), WHITE);
      }
      brush(c, mouth, { ...part(3), close: true });
      hang?.();
      const n = at([[0, 40 - 24 * m]])[0];
      blob(c, at([[-52, 24], [0, 10], [52, 24], [34, 62], [0, 78], [-34, 62]].map(([p, q]) => [p, q - 24 * m])), INK);
      dot(c, n[0] - 16 * k, n[1] - 8 * k, 9 * k, 6 * k, WHITE);
      brush(c, at([[0, 76 - 24 * m, 10], [0, 112, 12]]), part(2));
      for (const s of [-1, 1]) {
        if (m > 0.45) brush(c, at([[s * 160, -92, 9], [s * 112, -56, 24], [s * 62, -84, 10]]), part(1));
        else { const [e] = at([[s * 112 + 20 * look, -76]]); dot(c, e[0], e[1], 24 * k, 32 * k * (1 - m)); dot(c, e[0] - 7 * k, e[1] - 11 * k, 7 * k, 7 * k, WHITE); }
        brush(c, at([[s * 150, -158 - 26 * m, 8], [s * 108, -180 - 26 * m, 20], [s * 66, -160 - 26 * m, 8]]), part(1));
        for (const d of [0, 1]) dot(c, ...at([[s * (92 + 34 * d), 78 + 16 * d]])[0].slice(0, 2), 5 * k);
      }
    },
  };
}

/** A lion's head, mane first. from: the angle where the line meets the mane. */
export function lion({ x, y, k = 1, yawn = 0, look = [0, 0], from = 1.9, t = 0 }) {
  const at = (l) => l.map(([u, v, q = 20]) => [x + k * u, y + k * v, q * (0.42 + 0.58 * k)]), m = clamp(yawn), N = 15, mane = [];
  for (let i = 0; i <= N; i++) {
    const g = from + (i / N) * TAU, sway = 14 * Math.sin(t * 2.4 + i * 1.7);
    mane.push([292 * Math.cos(g), 300 * Math.sin(g)], [(424 + sway) * Math.cos(g + 0.1), (430 + sway) * Math.sin(g + 0.1), 22], [(420 + sway) * Math.cos(g + 0.3), (426 + sway) * Math.sin(g + 0.3), 22]);
  }
  return {
    line: at(mane),
    draw(c, u = 1) {
      if (u <= 0) return;
      const part = (i) => ({ to: smooth(i * 0.12, i * 0.12 + 0.4, u), dry: false });
      const mouth = at([[-130, 130], [-60, 106], [0, 120], [60, 106], [130, 130], [mix(92, 128, m), mix(154, 236, m)], [50, mix(166, 290, m)], [-50, mix(166, 290, m)], [-mix(92, 128, m), mix(154, 236, m)]]);
      if (m > 0.05) {
        blob(c, mouth, RED);
        blob(c, at([[-50, mix(150, 256, m)], [0, mix(150, 214, m)], [50, mix(150, 256, m)], [0, mix(160, 284, m)]]), PINK);
        for (const s of [-1, 1]) {
          blob(c, at([[s * 100, 124], [s * 56, 114], [s * 78, 120 + 70 * m]]), WHITE);
          blob(c, at([[s * 82, mix(150, 262, m)], [s * 52, mix(150, 282, m)], [s * 66, mix(150, 214, m)]]), WHITE);
        }
      }
      brush(c, mouth, { ...part(3), close: true });
      for (const s of [-1, 1]) {
        brush(c, at([[s * 120, -218, 12], [s * 150, -292, 18], [s * 226, -274, 20], [s * 222, -170, 14]]), part(0));
        brush(c, at([[s * 46, 20, 9], [s * 40, -70, 14], [s * 62, -130, 9]]), part(1));
        const [e] = at([[s * 118, -72]]);
        if (m > 0.5) brush(c, at([[s * 166, -86, 9], [s * 118, -50, 24], [s * 66, -78, 10]]), part(1));
        else {
          blob(c, at([[s * 168, -92], [s * 118, -112], [s * 66, -62], [s * 116, -42]]), WHITE);
          brush(c, at([[s * 172, -102, 10], [s * 118, -118, 24], [s * 60, -62, 12]]), part(1));
          dot(c, e[0] + 18 * k * look[0], e[1] + 4 * k + 10 * k * look[1], 17 * k, 21 * k);
        }
        for (const d of [0, 1, 2]) brush(c, at([[s * 150, 86 + 24 * d, 9], [s * 230, 74 + 32 * d, 8], [s * 312, 80 + 46 * d, 3]]), part(3));
      }
      blob(c, at([[-62, 26], [0, 14], [62, 26], [30, 68], [0, 86], [-30, 68]].map(([p, q]) => [p, q - 14 * m])), INK);
      brush(c, at([[0, 84 - 14 * m, 10], [0, 116, 12]]), part(2));
    },
  };
}
