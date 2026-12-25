// What every reel shares: fitting shapes into the cloud, the camera path, and the words on the picture.
// The title, caption and label styles are here only, so all reels look alike. Sizes are for 1080x1920.
import * as THREE from 'three';
import { ramp, out, ease } from './engine.js';
import { HOT, COLD } from './shapes.js';

export const N = 23000,
  TAU = Math.PI * 2,
  ACCENT = '#d9822b',
  ON_ACCENT = '#140b03';

/** at(line, 'word', nth) = the second that word starts, lines counted from 1; at(line) = when the line starts. */
export const clock = (words) => (line, word, nth = 1) => {
  const said = words[line - 1],
    bare = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}'%]/gu, '');
  if (word === undefined) return said[0].s;
  const hits = said.filter((w) => bare(w.w) === bare(word));
  if (hits.length < nth) throw new Error(`line ${line} does not say "${word}"${nth > 1 ? ` ${nth} times` : ''}`);
  return hits[nth - 1].s;
};

/** The shape at the finest grid that stays under `cap` cubes: make(step) returns the list. */
export function fit(make, cap = N * 0.93, step = 0.03) {
  let l = make(step);
  while (l.length > cap) {
    step *= 1.045;
    l = make(step);
  }
  return l;
}

// scene.order: the new shape fills from the bottom up, or from the front to the back
export const byY = (A, B, i) => (B.p[i * 3 + 1] - B.lo[1]) / (B.hi[1] - B.lo[1] + 1e-6);
export const byZ = (A, B, i) => 1 - (B.p[i * 3 + 2] - B.lo[2]) / (B.hi[2] - B.lo[2] + 1e-6);

/** scene.rot that swings by `a` radians either way. */
export const sway =
  (a, w = 0.5, p = 0) =>
  (t) =>
    a * Math.sin((t * w * TAU) / 4 + p);

const blink = (t, i) => 0.55 + 0.45 * Math.sin(t * (3 + (i % 7)) + i * 1.7) ** 2;
/** scene.lamp for shapes.aisle: the cabinet lights come on front to back at `on` and turn cold at `cool`. */
export const lights =
  (on, cool = 1e9) =>
  (x, y, z, t, part, i, a) => {
    if (part === 10) return ramp(t, on - 0.1 + (0.6 - z) * 0.05, on + (0.6 - z) * 0.05);
    if (part !== 9) return 1;
    const d = (0.6 - z) * 0.055,
      k = ramp(t, on + d, on + 0.14 + d) * blink(t, i),
      c = ramp(t, cool + d * 0.6, cool + 0.2 + d * 0.6);
    return k * (1 - c + (c * COLD[a]) / HOT[a]);
  };

export const M4 = () => new THREE.Matrix4();
/** Turn by `a` around an axis that goes through (x, y, z). */
export const rotAt = (axis, a, x, y, z) =>
  M4()
    .makeTranslation(x, y, z)
    .multiply(axis === 'x' ? M4().makeRotationX(a) : axis === 'y' ? M4().makeRotationY(a) : M4().makeRotationZ(a))
    .multiply(M4().makeTranslation(-x, -y, -z));

/** scene.parts for shapes.person. at(t) = [x, z], turn(t) in radians, gait(t) and hold(t) from 0 to 1. */
export function walker(at, turn, gait, hold) {
  return (part, t) => {
    const g = gait(t),
      a = Math.sin(t * 7.4) * 0.52 * g,
      bob = Math.abs(Math.cos(t * 7.4)) * 0.025 * g,
      h = hold(t);
    let m = M4();
    if (part === 2) m = rotAt('x', 0.1 + 0.3 * h, 0, 1.44, 0).multiply(rotAt('y', 0.1 * Math.sin(t * 1.1), 0, 1.5, 0));
    if (part === 3) m = rotAt('x', -a * 0.8 * (1 - h) - 1.25 * h, -0.255, 1.36, 0);
    if (part === 4) m = rotAt('x', a * 0.8 * (1 - h) - 1.25 * h, 0.255, 1.36, 0);
    if (part === 5) m = rotAt('x', a, -0.095, 0.84, 0);
    if (part === 6) m = rotAt('x', -a, 0.095, 0.84, 0);
    const [x, z] = at(t);
    return M4()
      .makeTranslation(x, bob, z)
      .multiply(M4().makeRotationY(turn(t)))
      .multiply(m);
  };
}

/** Moves stage.cam. cams: [time it arrives, seconds to get there, position, look-at]; push(t) is how much closer
 *  it stands (0.1 = a tenth of the way), for the slow move while a picture holds. */
export function cameraPath(stage, cams, duration, push = () => 0) {
  const V = (a) => new THREE.Vector3(...a);
  return (t) => {
    const p = V(cams[0][2]),
      l = V(cams[0][3]);
    for (const [at, d, P, L] of cams.slice(1)) {
      const u = ease(Math.max(0, Math.min(1, (t - at + d) / d)));
      p.lerp(V(P), u);
      l.lerp(V(L), u);
    }
    p.sub(l)
      .multiplyScalar(1 - push(t))
      .add(l);
    p.x += 0.07 * Math.sin(((t * TAU) / duration) * 3);
    p.y += 0.04 * Math.sin(((t * TAU) / duration) * 4);
    stage.cam.position.copy(p);
    stage.cam.lookAt(l);
    stage.cam.updateMatrixWorld();
  };
}

const HANGS = /^(a|an|the|of|in|on|at|to|for|by|with|from|and|or|but|so|that|which|your|my|his|her|its|their|this|is|are|was|it's|that's)$/i;
/** Words of one line in caption phrases of up to four: a comma or full stop ends one, and none ends on "the". */
export function phrasesOf(line, most = 4) {
  const found = [];
  let rest = line.slice();
  while (rest.length) {
    const stop = rest.findIndex((w) => /[.,?!;:]$/.test(w.w)) + 1 || rest.length;
    let k = Math.min(stop, most);
    if (stop > most) {
      if (stop - k === 1) k--; // no single word left behind
      while (k > 1 && HANGS.test(rest[k - 1].w)) k--;
    }
    found.push(rest.slice(0, k));
    rest = rest.slice(k);
  }
  return found;
}

/** The title, captions and labels, drawn on a canvas of their own.
 *  title: {rows: [[text, boxed?], ...], until: when the voice takes over, again: when it returns for the loop}
 *  words: the lines that get captions; cut: words a phrase, a list a line, when phrasesOf cuts badly.
 *  draw(t, labels): labels = [[name, small line, x, y, from, to], ...] */
export function overlay(W, H, { title, words, cut }) {
  const ov = document.createElement('canvas');
  ov.width = W;
  ov.height = H;
  const c = ov.getContext('2d'),
    k = W / 1080,
    phrases = [],
    plain = (w) => w.w.replace(/[,.]+$/, '');
  words.forEach((line, n) => {
    if (!cut) return phrases.push(...phrasesOf(line));
    let i = 0;
    for (const many of cut[n]) {
      phrases.push(line.slice(i, i + many));
      i += many;
    }
    if (i !== line.length) throw new Error(`"${line[0].w} ${line[1]?.w}...": ${i} of ${line.length} words are in a phrase`);
  });
  phrases.forEach((p, i) => {
    p.from = p[0].s - 0.04;
    p.to = i + 1 < phrases.length ? Math.min(phrases[i + 1][0].s - 0.04, p.at(-1).e + 0.45) : p.at(-1).e + 0.1;
  });

  function heading(t) {
    const a = Math.max(1 - ramp(t, title.until - 0.25, title.until), ramp(t, title.again, title.again + 0.35));
    if (a <= 0) return;
    c.globalAlpha = a;
    c.font = '800 104px InterDisplay';
    c.letterSpacing = '-3px';
    c.textAlign = 'center';
    title.rows.forEach(([s, hot], i) => {
      const y = 236 + i * 112,
        w = c.measureText(s).width;
      if (w > 960) throw new Error(`the title line "${s}" is ${Math.round(w)} wide, 960 fit`);
      if (hot) {
        c.fillStyle = ACCENT;
        c.beginPath();
        c.roundRect(540 - w / 2 - 26, y - 92, w + 52, 120, 20);
        c.fill();
      }
      c.shadowColor = 'rgba(0,0,0,.55)';
      c.shadowBlur = hot ? 0 : 22;
      c.fillStyle = hot ? ON_ACCENT : '#fff';
      c.fillText(s, 540, y);
      c.shadowBlur = 0;
    });
    c.letterSpacing = '0px';
  }
  function caption(t) {
    const p = phrases.find((q) => t >= q.from && t < q.to);
    if (!p) return;
    c.font = '700 66px Inter';
    c.letterSpacing = '-1px';
    c.textAlign = 'left';
    const sp = 19,
      ws = p.map((w) => c.measureText(plain(w)).width),
      tot = ws.reduce((a, b) => a + b, 0) + sp * (p.length - 1);
    let x = 540 - tot / 2;
    const y = 1450 + 10 * (1 - out((t - p.from) / 0.16));
    c.globalAlpha = ramp(t, p.from, p.from + 0.07);
    p.forEach((w, i) => {
      const said = t >= w.s - 0.04,
        on = said && (i + 1 === p.length || t < p[i + 1].s - 0.04);
      if (on) {
        const u = out((t - w.s + 0.04) / 0.12);
        c.fillStyle = ACCENT;
        c.beginPath();
        c.roundRect(x - 13, y - 62 + 4 * (1 - u), ws[i] + 26, 82, 15);
        c.fill();
      }
      c.shadowColor = 'rgba(0,0,0,.8)';
      c.shadowBlur = on ? 0 : 16;
      c.fillStyle = on ? ON_ACCENT : said ? '#fff' : 'rgba(255,255,255,.42)';
      c.fillText(plain(w), x, y);
      c.shadowBlur = 0;
      x += ws[i] + sp;
    });
    c.letterSpacing = '0px';
  }
  function label([s, sub, x, y, from, to], t) {
    const a = ramp(t, from, from + 0.16) * (1 - ramp(t, to - 0.16, to));
    if (a <= 0) return;
    c.globalAlpha = a;
    c.font = '700 40px Inter';
    const w1 = c.measureText(s).width;
    c.font = '500 31px Inter';
    const w = Math.max(w1, sub ? c.measureText(sub).width : 0) + 56,
      h = sub ? 118 : 74,
      Y = y + 14 * (1 - a);
    c.fillStyle = 'rgba(9,13,17,.80)';
    c.strokeStyle = 'rgba(255,255,255,.16)';
    c.lineWidth = 2;
    c.beginPath();
    c.roundRect(x - w / 2, Y, w, h, 20);
    c.fill();
    c.stroke();
    c.textAlign = 'center';
    c.fillStyle = '#f3f0ea';
    c.font = '700 40px Inter';
    c.fillText(s, x, Y + 51);
    if (sub) {
      c.fillStyle = '#a9b3ba';
      c.font = '500 31px Inter';
      c.fillText(sub, x, Y + 95);
    }
  }
  return (t, labels = []) => {
    c.clearRect(0, 0, W, H);
    c.save();
    c.scale(k, k);
    c.textBaseline = 'alphabetic';
    c.lineJoin = 'round';
    heading(t);
    caption(t);
    for (const l of labels) label(l, t);
    c.restore();
    return ov;
  };
}
