// Scenes, camera and captions, all timed on the voice (words.json). Rendered by tools/make_reel.py.
// A finished one to read next to this: work/reel-paper-mill/reel.js.
import * as S from '/tools/cubes/shapes.js';
import { Stage, seat, ramp } from '/tools/cubes/engine.js';
import { N, clock, fit, byY, sway, cameraPath, overlay } from '/tools/cubes/kit.js';
import { makePhone } from '/tools/cubes/phone.js';

export async function build(canvas, W, H, world, words, duration) {
  const stage = new Stage(canvas, W, H, N),
    phone = makePhone(stage),
    at = clock(words); // at(line, 'word') = when that word starts, lines counted from 1

  // every shape once, however many scenes it is in
  const list = {
    first: fit((s) => S.photo(s)),
    second: fit((s) => S.cloud(s)),
  };
  const sizes = Object.fromEntries(Object.entries(list).map(([k, v]) => [k, v.length]));
  const s = Object.fromEntries(Object.entries(list).map(([k, v], i) => [k, seat(v, N, 31 + i)]));

  // `from` + `dur` lands on the key word: the shape is whole as the word is said
  const opening = {
    seat: s.first,
    at: [0, 2.1, 0],
    k: 0.9,
    tilt: -0.1,
    lift: (t) => 0.05 * Math.sin(t * 1.7),
  };
  const again = (f) => (t) => f(t - duration); // the last picture moves as the first one will
  const turn = (t) => -0.3 + 0.2 * t;
  const scenes = [
    { name: 'first', from: -1, dur: 0.1, ...opening, rot: turn },
    { name: 'second', from: at(1, 'WORD') - 0.55, dur: 0.6, seat: s.second, at: [0, 1.6, 0], rot: sway(0.28, 0.8), order: byY, swirl: 0.3 },
    { name: 'first', from: duration - 0.78, dur: 0.74, ...opening, rot: again(turn), lift: again(opening.lift), swirl: 0.3 },
  ];

  // [time it arrives, seconds to get there, position, look-at]; the last row is the first one again
  const camera = cameraPath(
    stage,
    [
      [0, 0, [0, 2.15, 11.6], [0, 1.62, 0]],
      [at(1, 'WORD'), 0.6, [0, 1.8, 10.8], [0, 1.5, 0]],
      [duration - 0.04, 0.72, [0, 2.15, 11.6], [0, 1.62, 0]],
    ],
    duration,
  );

  const text = overlay(W, H, {
    title: { rows: [['First line'], ['second line'], ['key words', 1]], until: at(2) - 0.05, again: duration - 0.4 },
    words: words.slice(1), // the title says the first line
  });
  // [name, small line, x, y, from, to]
  const labels = [];

  function frame(t, f, dt) {
    camera(t);
    const here = Math.max(1 - ramp(t, 1.75, 2.35), ramp(t, duration - 0.78, duration - 0.1));
    phone.visible = here > 0.001;
    phone.position.set(0, 0.68 - 1.9 * (1 - here), 1.15 + 1.2 * (1 - here));
    phone.rotation.set(-1.02, 0, -0.1);
    phone.scale.setScalar(1.12);
    phone.show('gallery');
    stage.spill.position.set(0, 1.0, 1.7);
    stage.spill.intensity = here * 3.4;
    stage.place(scenes, t, dt);
    stage.draw(t, f, t / duration, 0); // the last number is 1 in a room: no snow, dark sky
    return text(t, labels);
  }
  return { frame, sizes, scenes: scenes.map((q) => ({ name: q.name, from: q.from, dur: q.dur })), stage };
}
