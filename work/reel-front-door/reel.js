// "Her house was in the wrong country", the first Borderline Earth video. One relief map that never cuts: its layers sink and rise into
// the next place. Yellow paper is Belgium, green and blue the Netherlands, red tape the border. Every time comes from the word it belongs to.
import { clock, film, form, track, ramp, pop, tape, upright, label, title, disc, rect, poly, sheet, RED, INK, WHITE, YELLOW, BLUE } from '/tools/styles/relief/relief.js';
import { front, climb, corner, granny, person, flag, waved, plate, stand, crown, feather, helmet, WALL } from '/tools/styles/relief/cast.js';
import { clamp, mix } from '/tools/styles/lib.js';

const shapeOf = (g, rings) => { g.beginPath(); for (const r of rings) { r.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); } g.fill('evenodd'); };
const blinks = (t) => +(t % 2.7 < 0.1);
const arc = (u, a, b, up) => [mix(a[0], b[0], u), mix(a[1], b[1], u) - up * 4 * u * (1 - u)];

export async function build(W, H, words, T, json) {
  const at = clock(words), [pieces, lands] = await Promise.all([json('/enclaves.json'), json('/lowlands.json')]);
  const GROUND = 1262, MID = 540, STRAIGHT = [GROUND - WALL - 240, GROUND + 20], PLOT = [540, 1120, 760, 0.53];

  // the house of the story. line = where the border is, home = door and window, who = the woman
  const house = (c, t, k, line, opts) => {
    const pts = upright(MID + line, STRAIGHT);
    tape(c, pts.filter((p) => p[1] <= STRAIGHT[0] + 10)); tape(c, pts.filter((p) => p[1] >= GROUND - 20));
    stand(c, MID, GROUND, k, () => { front(c, MID, GROUND, { split: line, ...opts }); tape(c, climb(MID + line, GROUND)); });
  };
  const ring = (c, x, y, w, h, u, ink = RED) => { if (u <= 0) return; c.save(); c.strokeStyle = WHITE; c.lineWidth = 24; c.setLineDash([2 * (w + h) * u, 9999]); c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, 24); c.stroke(); c.strokeStyle = ink; c.lineWidth = 14; c.stroke(); c.restore(); };

  // 1 and 15: her house on the wrong side. t runs through 0 when the video starts again.
  const wrong = at(1, 'wrong'), again = at(9, 'wrong'), TITLE = [['Her house was in', false], ['the wrong country', true]];
  const opening = (back) => {
    const slide = back ? track([0, 0, 190], [again + 0.35, 0.8, 0]) : () => 0, next = at(9, "what's");
    return {
      seed: [0, 0, 430], wrap: back ? T : 0, flat: PLOT, straight: STRAIGHT, border: (t) => MID + slide(t),
      view: (t) => (back ? [540, 960, 1 + 0.05 * ramp(t, at(9, 'So'), again) * (1 - ramp(t, T - 0.75, T - 0.05))] : [540, 960 + 20 * ramp(t, 1, 4), 1 + 0.07 * ramp(t, 0.4, 4.2)]),
      draw(c, t, { k, out }) {
        const s = back ? t - T : t, hop = back ? Math.sin(clamp((t - next) / 0.9) * Math.PI * 3) * (1 - clamp((t - next) / 0.9)) : 0, oh = back ? t > again && t < again + 1.1 : t > wrong - 0.05;
        house(c, s, k, slide(t), { move: { window: [0, -Math.abs(hop) * 46, 1 + 0.1 * Math.abs(hop)] } });
        if (back) ring(c, MID - 95, GROUND - 205, 190, 220, ramp(t, next, next + 0.4) * (t < T - 0.35 ? 1 : 1 - ramp(t, T - 0.35, T - 0.1)), '#1d6a52');
        const nl = back ? pop(t, again + 0.5) * (1 - ramp(t, T - 0.5, T - 0.15)) : pop(t, wrong + 0.02) * 1;
        flag(c, 'be', 120, GROUND + 50, s, { k, h: 270, w: 140 });
        flag(c, 'nl', 738, GROUND + 20, s + 1, { k: nl * out, h: 520, w: 190 });
        const wave = Math.sin(s * 6.28 * 0.8);
        stand(c, 850, GROUND + 92, k, () => granny(c, 850, GROUND + 92, 1.12, {
          mood: oh ? 'oh' : 'smile', look: oh ? 0.7 : -0.5, blink: blinks(s + 2.0), lean: oh ? -0.05 : 0.02 * wave, hands: oh ? [[-62, -42], [62, -42]] : [[-112, 30 + 12 * wave], [88, 128]], hold: oh ? {} : { left: waved('be', s) },
        }));
      },
      over(c, t, { k }) { title(c, TITLE, (i) => (back ? pop(t, T - 0.95 + i * 0.12, 0.28) : k)); },
    };
  };

  // 2: how does that happen? A lake in the shape of the question
  const asks = {
    seed: [3.1, 1.2, 360], heart: [560, 900],
    map: () => form((g) => {
      g.fillStyle = '#a8a8a8'; g.beginPath(); g.ellipse(560, 820, 420, 600, 0, 0, 7); g.fill();
      g.strokeStyle = g.fillStyle = '#000'; g.lineWidth = 150; g.lineCap = 'butt'; g.beginPath(); g.arc(560, 640, 180, Math.PI * 1.02, Math.PI * 2.28); g.quadraticCurveTo(560, 860, 560, 1010); g.stroke();
      g.beginPath(); g.arc(560, 1180, 92, 0, 7); g.fill();
    }, { soft: [4, 22, 52] }),
    view: (t) => [540, 960, 1 + 0.06 * ramp(t, at(2, 'How') - 0.3, at(2, 'She'))],
    draw(c, t, { k }) {
      const row = t * 1.3, bx = 560 + 150 * Math.cos(row - 2.6), by = 640 + 150 * Math.sin(row - 2.6) * 0.95;
      stand(c, bx, by + 20, k, () => { c.save(); c.translate(bx, by); c.rotate(0.07 * Math.sin(t * 5)); poly(c, [[-44, 0], [44, 0], [28, 26], [-28, 26]], RED, 6); poly(c, [[-3, -84], [-3, -8], [-46, -8]], WHITE, 5); poly(c, [[5, -96], [5, -8], [50, -8]], YELLOW, 5); c.restore(); });
      stand(c, 190, 1330, k, () => granny(c, 190, 1330, 1.05, { mood: 'flat', look: 0.8, lean: 0.03 * Math.sin(t * 3), blink: blinks(t), hands: [[-70, 140], [52, -30 + 6 * Math.sin(t * 9)]] }));
    },
  };

  // 3: where Baarle is
  const S = 215, geo = ([x, y]) => [540 + x * S, 880 + y * S], rings = (k) => lands[k].map((r) => r.map(geo));
  const near = (p) => lands.nl.some((r) => r.some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.07));
  const border = (() => { const r = lands.be[0], on = r.map(near); let best = [], now = []; for (let i = 0; i < 2 * r.length; i++) { if (on[i % r.length]) now.push(geo(r[i % r.length])); else { if (now.length > best.length) best = now; now = []; } } return best.length ? best : now; })();
  const lived = at(2, 'Baarle'), many = at(2, 'twenty-two'), inside = at(2, 'inside');
  const lowlands = {
    seed: [5.5, 7.7, 250], rough: 0.8, heart: [540, 900],
    map: () => form((g) => {
      g.fillStyle = '#141414'; g.fillRect(-270, -480, 1620, 2880);
      g.fillStyle = '#868686'; for (const k of ['fr', 'de', 'lu', 'gb']) shapeOf(g, rings(k));
      g.fillStyle = '#9c9c9c'; for (const k of ['nl', 'be']) shapeOf(g, rings(k));
    }, { soft: [3, 14], yellow: (g) => shapeOf(g, rings('be')) }),
    view: (t) => [540, 940 - 20 * ramp(t, lived - 0.6, lived + 0.5), 1 + 0.22 * ramp(t, lived - 0.9, lived + 0.5)],
    draw(c, t, { k }) {
      tape(c, border, { w: 17, to: k > 0.9 ? 1 : k, run: t * 14 });
      label(c, 'Netherlands', 590, 560, { size: 50, k: k * pop(t, at(2, 'She') - 0.25), fill: BLUE, ink: WHITE });
      label(c, 'Belgium', 520, 1085, { size: 50, k: k * pop(t, at(2, 'She') - 0.1), fill: YELLOW });
      const u = pop(t, lived - 0.25, 0.28) * k, drop = 260 * (1 - ramp(t, lived - 0.28, lived - 0.04));
      if (u > 0.02) { disc(c, 540, 882, 15 * u, 9 * u, 'rgba(8,40,30,.5)'); c.save(); c.translate(540, 880 - drop); c.scale(0.9, 0.9 * u); sheet(c, () => { c.beginPath(); c.arc(0, -84, 42, Math.PI * 0.87, Math.PI * 2.13); c.lineTo(0, 0); c.closePath(); }, RED, 10); disc(c, 0, -84, 17, 17, WHITE); c.restore(); label(c, 'Baarle', 690, 800, { size: 58, k: u, fill: RED, ink: WHITE }); }
    },
  };

  // 4: the real shapes of the 22 Belgian pieces
  const m = 0.315, spot = ([x, y]) => [540 + (x - 250) * m, 850 + (y + 250) * m], bits = pieces.map((p) => p.map((r) => r.map(spot))).map((p) => { const xs = p[0].map((q) => q[0]), ys = p[0].map((q) => q[1]); return { p, x: (Math.min(...xs) + Math.max(...xs)) / 2, y: (Math.min(...ys) + Math.max(...ys)) / 2, small: Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) }; });
  const begin = many - 0.08, each = (inside - 0.25 - begin) / 22, born = (i) => begin + i * each;
  const enclaves = {
    seed: [9.1, 3.3, 520], rough: 1, flat: [-200, 1150, 3000, 0.56], heart: [540, 880],
    view: (t) => { const z = mix(1, 0.385, ramp(t, many + 0.8, inside + 0.7)), u = (1 / z - 1) / (1 / 0.385 - 1); return [mix(540, -313, u), mix(880, 1480, u), z]; },
    draw(c, t, { k }) {
      bits.forEach((b, i) => {
        const u = pop(t, born(i), 0.26) * k;
        if (u <= 0.02) return;
        c.save(); c.translate(b.x, b.y); c.scale(u, u); c.translate(-b.x, -b.y);
        sheet(c, () => { c.beginPath(); for (const r of b.p) { r.forEach((q, n) => (n ? c.lineTo(...q) : c.moveTo(...q))); c.closePath(); } }, WHITE, 13);
        c.fillStyle = YELLOW; c.beginPath(); for (const r of b.p) { r.forEach((q, n) => (n ? c.lineTo(...q) : c.moveTo(...q))); c.closePath(); } c.fill('evenodd');
        c.strokeStyle = WHITE; c.lineWidth = 11; c.stroke(); c.strokeStyle = RED; c.lineWidth = 6; c.setLineDash([16, 9]); c.stroke();
        c.restore();
        if (b.small < 60) { const far = ramp(t, many + 0.5, inside + 0.3); if (far > 0.02) { c.strokeStyle = WHITE; c.lineWidth = 30; c.beginPath(); c.arc(b.x, b.y, 66 * far, 0, 7); c.stroke(); c.strokeStyle = RED; c.lineWidth = 17; c.stroke(); } }
      });
    },
    over(c, t, { k }) {
      const n = clamp(Math.floor((t - begin) / each) + 1, 0, 22);
      if (n) label(c, `${n}`, 540, 262, { size: 150, small: 58, k: k * (1 + 0.1 * Math.max(0, 1 - (t - born(n - 1)) / 0.12)), fill: YELLOW, sub: n > 1 ? 'pieces of Belgium' : 'piece of Belgium' });
      label(c, 'Map data: OpenStreetMap contributors', 540, 1335, { size: 30, k, lift: 5 });
    },
  };

  // 5: the swap
  const swap = at(3, 'swapped'), cards = [[360, 1010], [720, 1010]];
  const tile = (c, ink, x, y, a, k) => { c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); poly(c, [[-92, -40], [-30, -76], [70, -58], [98, 10], [40, 66], [-60, 58]], WHITE, 16); poly(c, [[-78, -35], [-26, -62], [61, -47], [84, 8], [35, 53], [-53, 46]], ink); poly(c, [[-40, -18], [-8, -34], [34, -22], [40, 8], [8, 24], [-30, 18]], ink === YELLOW ? '#f0ae2c' : '#3f9150', 5); c.restore(); };
  const nobles = {
    seed: [12.4, 5.2, 400], flat: [540, 1150, 900, 0.5], straight: [500, 1400], amp: 60, border: () => 540, heart: [540, 1100],
    view: (t) => [540, 960 + 10 * Math.sin(t), 1 + 0.05 * ramp(t, at(3, 'Some'), at(3, 'Ages'))],
    draw(c, t, { k }) {
      tape(c, upright(540, [500, 1400], 60));
      const u = ramp(t, swap - 0.1, swap + 0.75), v = ramp(t, swap + 1.15, swap + 1.9), nod = 0.03 * Math.sin(t * 5);
      const reach = Math.sin(Math.PI * clamp((t - swap + 0.5) / 1.5)) , wide = (s) => [[-96 + (s > 0 ? -18 * reach : 0), 118 - (s > 0 ? 70 * reach : 0)], [96 + (s < 0 ? 18 * reach : 0), 118 - (s < 0 ? 70 * reach : 0)]];
      stand(c, 250, 1330, k, () => person(c, 250, 1330, 1.62, { dress: '#b8452f', apron: '#f0ae2c', hair: 'long', hairInk: '#6b3d1f', hat: crown, beard: '#6b3d1f', look: 0.8, mood: u > 0.5 ? 'smile' : 'flat', lean: nod, blink: blinks(t), hands: wide(-1) }));
      stand(c, 830, 1330, k, () => person(c, 830, 1330, 1.62, { dress: '#2f5f8f', apron: '#6cc0bf', hair: 'short', hairInk: '#2a2420', hat: feather, look: -0.8, mood: u > 0.5 ? 'smile' : 'flat', lean: -nod, blink: blinks(t + 1.1), hands: wide(1) }));
      const a = arc(u, cards[0], cards[1], 150), b = arc(u, cards[1], cards[0], -60), a2 = arc(v, cards[1], cards[0], 170), b2 = arc(v, cards[0], cards[1], -70);
      tile(c, '#72b356', ...(v ? b2 : b), 0.5 - 6.28 * u * 0.5 + v * 3.1, k * 0.95);
      tile(c, YELLOW, ...(v ? a2 : a), -0.2 + 6.28 * u - v * 6.28, k * 1.05);
    },
    over(c, t, { k }) { label(c, 'The Middle Ages', 540, 300, { size: 84, k: k * pop(t, at(3, 'Middle') - 0.08), a: -0.02 }); },
  };

  // 6: the border runs through the houses
  const runs = at(3, 'runs'), homes = [[300, 620, 0.78], [770, 850, 0.86], [330, 1130, 0.95]], street = [[1180, 180], [820, 400], [420, 500], [300, 640], [420, 760], [640, 760], [770, 870], [760, 1000], [560, 1010], [360, 1040], [330, 1150], [440, 1330], [700, 1480], [1000, 1960]];
  const road = Array.from({ length: (street.length - 1) * 14 + 1 }, (_, i) => { const n = Math.min(street.length - 2, Math.floor(i / 14)), u = i / 14 - n, p = (j) => street[clamp(j, 0, street.length - 1)], [a, b, d, e] = [p(n - 1), p(n), p(n + 1), p(n + 2)]; return [0, 1].map((q) => 0.5 * (2 * b[q] + (d[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * d[q] - e[q]) * u * u + (3 * b[q] - a[q] - 3 * d[q] + e[q]) * u ** 3)); });
  const village = {
    seed: [2.2, 9.4, 430], flat: [540, 900, 1000, 0.55], heart: [900, 300],
    view: track([0, 0, [540, 940, 1.04]], [runs + 1.9, 2.0, [500, 1000, 1.16]]),
    draw(c, t, { k }) {
      const u = ramp(t, runs - 0.5, runs + 1.5);
      tape(c, road, { to: u * 0.999 });
      homes.forEach(([x, y, s], i) => { const on = ramp(u, 0.2 + i * 0.22, 0.34 + i * 0.22); stand(c, x, y + 80, k * (1 + 0.05 * Math.sin(Math.PI * on)), () => corner(c, x, y, s, { cut: on, strip: on > 0.5 })); });
    },
  };

  // 7 and 8: cut in half, and the door decides
  const cuts = at(4, 'cuts'), which = at(4, 'which'), rule = at(4, 'Whichever'), doors = at(4, "door's");
  const half = {
    seed: [6.3, 2.8, 430], flat: [540, 1010, 760, 0.53], heart: [540, 950],
    view: track([0, 0, [540, 960, 1]], [which, 1.2, [540, 950, 1.1]], [doors, 0.7, [600, 1000, 1.22]]),
    draw(c, t, { k }) {
      const gap = track([0, 0, 0], [cuts + 0.45, 0.4, 62], [rule + 0.35, 0.35, 0])(t), win = ramp(t, doors + 0.05, doors + 0.55), big = 1 + 0.38 * Math.sin(Math.PI * clamp((t - doors + 0.15) / 0.9));
      stand(c, 540, 1130, k, () => corner(c, 540, 1000, 1.28, { gap, win, door: big, strip: win < 0.5 }));
      const sway = (s) => (t > which && t < rule ? 0.12 * Math.max(0, Math.sin((t - which) * 6 * s)) : 0);
      flag(c, 'be', 150, 1010, t, { k: k * (1 + sway(1)) * (1 - ramp(t, doors, doors + 0.35)), h: 270, w: 140 });
      flag(c, 'nl', 850, 1265, t + 1, { k: k * (1 + sway(-1)) * (1 + 0.15 * win), h: 250, w: 140 });
    },
    over(c, t, { k }) { const q = pop(t, which - 0.05) * (1 - ramp(t, rule - 0.1, rule + 0.15)) * k; label(c, '?', 540, 330, { size: 230, k: q, fill: RED, ink: WHITE, a: 0.07 * Math.sin(t * 5) }); },
  };

  // 9: 1995, cut out of the land itself
  const year = at(5, '1995'), measure = at(5, 'measured');
  const survey = {
    seed: [14.2, 1.1, 380], rough: 0.7, heart: [540, 620],
    map: () => form((g) => {
      g.fillStyle = '#747474'; g.beginPath(); g.ellipse(540, 760, 700, 620, 0, 0, 7); g.fill();
      g.font = '900 400px Overpass'; g.textAlign = 'center'; g.fillStyle = '#fff'; g.fillText('1995', 540, 720);
    }, { soft: [2, 9, 20] }),
    view: (t) => [540, 960, 1.0 + 0.07 * ramp(t, year - 0.4, measure + 1.2)],
    draw(c, t, { k }) {
      const u = ramp(t, measure - 0.35, measure + 0.75);
      tape(c, [[250, 1045], [420, 1030], [640, 1060], [900, 1020], [1200, 1060]], { to: u });
      stand(c, 860, 1262, k, () => person(c, 860, 1262, 1.02, { dress: '#f08a2a', apron: '#ffd34f', skirt: false, hair: 'short', hairInk: '#5a3a22', hat: helmet, look: -0.8, mood: 'flat', hands: [[-60, 20], [84, 130]], blink: blinks(t) }));
      stand(c, 700, 1270, k, () => { c.translate(700, 1270); for (const x of [-60, 0, 62]) poly(c, [[-7 + x * 0.1, -190], [7 + x * 0.1, -190], [x + 6, 0], [x - 6, 0]], '#8a4f2a', 6); rect(c, -45, -262, 90, 74, YELLOW, 8, 8); rect(c, -84, -246, 46, 42, INK, 5, 5); disc(c, 0, -225, 15, 15, INK); });
      stand(c, 200, 1280, k, () => { for (let i = 0; i < 8; i++) rect(c, 186, 1280 - 330 + i * 41, 28, 41, i % 2 ? WHITE : RED, 4, 0); });
      const beam = ramp(t, measure - 0.2, measure + 0.2) * k; if (beam > 0.02) { c.save(); c.globalAlpha = 0.9; c.strokeStyle = RED; c.lineWidth = 7; c.setLineDash([22, 14]); c.lineDashOffset = t * 120; c.beginPath(); c.moveTo(612, 1045); c.lineTo(mix(612, 216, beam), mix(1045, 1010, beam)); c.stroke(); c.restore(); }
    },
  };

  // 10: the line is on the other side of her door
  const turned = at(5, 'turned'), theDoor = at(5, 'door');
  const found = {
    seed: [0, 0, 430], flat: PLOT, straight: STRAIGHT, border: (t) => MID + found.line(t), heart: [540, 1000],
    line: track([0, 0, 190], [theDoor + 0.1, 0.8, 0]),
    view: track([0, 0, [540, 960, 1]], [theDoor + 0.6, 1.1, [590, 1010, 1.24]]),
    draw(c, t, { k }) {
      house(c, t, k, found.line(t), {});
      ring(c, MID + 95, GROUND - 145, 200, 330, ramp(t, theDoor + 0.1, theDoor + 0.5) * k);
      flag(c, 'nl', 800, GROUND + 40, t, { k: k * pop(t, at(5, 'Netherlands') - 0.05), h: 400, w: 170 });
    },
  };

  // 11 and 12: she wants to stay
  const move = at(6, 'move'), did = at(6, 'did');
  const stay = {
    seed: [7.9, 6.1, 420], yellow: 1, heart: [540, 1000], flat: [540, 1300, 800, 0.55],
    view: track([0, 0, [540, 820, 1.02]], [did + 0.2, 0.9, [540, 960, 0.98]]),
    draw(c, t, { k }) {
      const u = ramp(t, did - 0.55, did + 0.3), s = Math.sin(t * 6), K = mix(2.25, 1.75, u), x = mix(540, 410, u), y = mix(1560, 1340, u);
      stand(c, x, y, k, () => granny(c, x, y, K, u < 0.5
        ? { mood: 'smile', look: 0.25 * s, blink: blinks(t), lean: 0.03 * s, hands: [[-104, 40 + 16 * s], [104, 40 - 16 * s]], hold: { left: waved('be', t, -1, 78), right: waved('be', t + 0.4, 1, 78) } }
        : { mood: 'sad', look: 0.8, blink: blinks(t), lean: 0.02 * s, hands: [[-92, 128], [104, 150]] }));
      const b = pop(t, did - 0.05) * k;
      stand(c, 790, 1345, b, () => { rect(c, 745, 1085, 90, 50, 'rgba(0,0,0,0)'); c.strokeStyle = '#5b3216'; c.lineWidth = 16; c.beginPath(); c.roundRect(735, 1082, 110, 70, 20); c.stroke(); rect(c, 620, 1120, 340, 225, '#a8643a', 14, 18); rect(c, 620, 1160, 340, 20, '#8a4f2a'); for (const X of [676, 872]) rect(c, X, 1120, 30, 225, '#8a4f2a', 3); label(c, 'NL?', 790, 1262, { size: 62, a: -0.08, fill: BLUE, ink: WHITE, k: pop(t, move - 0.1) }); });
    },
    over(c, t, { k }) { title(c, [['84 and Belgian', true]], () => k * (1 - ramp(t, did - 0.4, did - 0.1)), 190, 104); },
  };

  // 13: door and window change places
  const windowWord = at(7, 'window'), still = at(7, 'still'), they = at(7, 'just') - 0.2;
  const trick = {
    seed: [0, 0, 430], flat: PLOT, straight: STRAIGHT, border: () => MID, heart: [540, 1000],
    view: track([0, 0, [540, 960, 1.06]], [still, 0.9, [470, 1000, 1.2]], [they, 0.5, [540, 960, 1.06]]),
    draw(c, t, { k }) {
      const u = ramp(t, they - 0.15, they + 0.55), done = u >= 1, d = arc(u, [0, 0], [-190, 0], 210), w = arc(u, [0, 0], [190, 0], -95), big = 1 + 0.22 * Math.sin(Math.PI * u), near = pop(t, they + 0.62, 0.35) * k;
      house(c, t, k, 0, done ? { door: 'left', open: ramp(t, they + 0.6, they + 0.95) } : { move: { door: [d[0], d[1], big], window: [w[0], w[1], big] } });
      ring(c, MID - 95, GROUND - 205, 190, 220, ramp(t, windowWord - 0.05, windowWord + 0.35) * k * (1 - ramp(t, they - 0.35, they - 0.15)), '#1d6a52');
      flag(c, 'be', 130, GROUND + 50, t, { k: k * pop(t, at(7, 'Belgium') - 0.05) * (1 - ramp(t, they + 0.35, they + 0.6)), h: 300, w: 160 });
      flag(c, 'nl', 868, GROUND + 50, t + 1, { k, h: 270, w: 130 });
      const s = Math.sin(t * 9);
      stand(c, 285, GROUND + 92, near, () => granny(c, 285, GROUND + 92, 1.05, { mood: 'smile', look: 0.2, lean: 0.05 * s, hands: [[-112, 0 + 14 * s], [112, 0 - 14 * s]], hold: { left: waved('be', t) } }));
    },
    over(c, t, { k }) { label(c, 'Still Belgian', 540, 300, { size: 92, k: k * pop(t, they + 0.75), fill: RED, ink: WHITE, a: -0.03 }); },
  };

  // 14: the line in the middle of a door
  const dead = at(8, 'dead'), two = at(8, 'two');
  const both = {
    seed: [4.4, 11.3, 430], flat: PLOT, straight: STRAIGHT, border: () => MID, heart: [540, 1000],
    view: track([0, 0, [540, 960, 1]], [dead + 0.5, 1.0, [540, 1040, 1.3]], [two, 0.6, [540, 970, 1.05]]),
    draw(c, t, { k }) {
      const pts = upright(MID, STRAIGHT), u = ramp(t, at(8, 'line') - 0.2, dead + 0.1);
      tape(c, pts.filter((p) => p[1] <= STRAIGHT[0] + 10));
      stand(c, MID, GROUND, k, () => { front(c, MID, GROUND, { single: true, left: '#f3e6c4', right: '#dfe9e6', roofL: '#b8452f', roofR: '#8f3324', doorInk: '#7b4fa3' }); tape(c, climb(MID, GROUND).reverse(), { to: u }); });
      if (u >= 1) tape(c, pts.filter((p) => p[1] >= GROUND - 20));
      plate(c, 'be', '2', 'Loveren', MID - 205, GROUND - 90, k * pop(t, two - 0.05), t); plate(c, 'nl', '19', 'Loveren', MID + 205, GROUND - 90, k * pop(t, two + 0.2), t + 1);
    },
    over(c, t, { k }) { label(c, 'One door, two addresses', 540, 290, { size: 74, k: k * pop(t, two - 0.02) }); },
  };

  return film(W, H, words, [
    { name: 'house', whole: 0, ...opening(false) },
    { name: 'question', whole: at(2, 'How') + 0.25, ...asks },
    { name: 'lowlands', whole: at(2, 'lived') + 0.1, ...lowlands },
    { name: 'enclaves', whole: many + 0.12, dur: 0.62, ...enclaves },
    { name: 'nobles', whole: at(3, 'dukes') + 0.1, ...nobles },
    { name: 'village', whole: runs - 0.1, ...village },
    { name: 'half', whole: cuts - 0.02, ...half },
    { name: 'survey', whole: year + 0.1, ...survey },
    { name: 'found', whole: turned + 0.1, ...found },
    { name: 'stay', whole: at(6, 'Belgian'), ...stay },
    { name: 'trick', whole: at(7, 'because') + 0.15, ...trick },
    { name: 'both', whole: at(8, 'where') + 0.05, ...both },
    { name: 'loop', whole: at(9, 'your') + 0.1, ...opening(true) },
  ]);
}
