// Checks the face in the stand-in watch of monkey.js. `node mockup/check.js`
const { start } = require('./monkey.js');
let checks = 0;
const ok = (v, ...what) => { checks++; if (!v) { console.error('FAILED', ...what); process.exit(1); } };
const copy = s => Buffer.from(s.px);
const lit = px => { let n = 0; for (let i = 0; i < px.length; i += 3) if (px[i] | px[i + 1] | px[i + 2]) n++; return n; };
const LEVEL = Array.from({ length: 256 }, (_, v) => (v / 255) ** 2.2);
const light = px => { let n = 0; for (let i = 0; i < px.length; i++) n += LEVEL[px[i]]; return n / px.length; };
const ROUND = []; for (let y = 0; y < 390; y++) for (let x = 0; x < 390; x++) if (Math.hypot(x - 194.5, y - 194.5) > 195) ROUND.push((y * 390 + x) * 3);
const inRound = px => ROUND.every(i => !(px[i] | px[i + 1] | px[i + 2]));
const duck = f => f.count.drawn.map(d => d[0]).find(n => /^(duck|nap)/.test(n));

// every Body Battery value gives its duck, by day and at night, and no value gives the Suunto face's
for (const [hour, hat] of [[12, 'd'], [22, 'n'], [4, 'n'], [5, 'd']]) {
  for (let v = 0; v <= 100; v++) {
    const f = start({ hour, min: 7, steps: 5000, body: v }); f.draw();
    ok(duck(f) === 'duck' + (v > 80 ? 5 : v > 60 ? 4 : v > 40 ? 3 : v > 20 ? 2 : 1) + hat + '0', hour, v, duck(f));
  }
}
for (let hour = 0; hour < 24; hour++) for (const w of [{ body: null }, { body: [] }, { body: Array(30).fill(null) }, { noHistory: true }]) {
  const f = start({ hour, min: 0, steps: 0, ...w }); f.draw();
  ok(duck(f) === (hour < 4 || hour > 19 ? 'nap0' : hour < 5 ? 'duck4n0' : 'duck4d0'), 'no reading at', hour, duck(f));
}
{ const f = start({ hour: 12, min: 0, steps: 0, body: [null, null, 35, 90] }); f.draw(); ok(duck(f) === 'duck2d0', 'empty readings'); }

// the breads; a wake and a hold leave nothing behind; with and without the cached picture; the light of the screen
let most = 0, frames = 0;
for (let hour = 0; hour < 24; hour++) for (const body of [95, 70, 50, 30, 10, null]) for (const steps of [0, 999, 1000, 5320, 10000, 123456]) {
  const w = { hour, min: 34, steps, body, day: 30, weekday: 4, is24: hour % 2 === 0 };
  const f = start(w), still = copy(f.draw()), rested = JSON.stringify(f.count.drawn.filter(d => !/bread|room/.test(d[0])));
  ok(f.count.drawn.filter(d => /bread/.test(d[0])).length === Math.min(10, Math.floor(steps / 1000)), 'breads at', steps);
  ok(inRound(still), 'outside the round screen', hour, steps);
  most = Math.max(most, light(still));
  f.draw(); ok(f.count.rects === 0 && f.count.loads === 0 && f.count.bitmaps <= 5, 'a second update draws too much', JSON.stringify(f.count));
  const direct = start({ ...w, buffer: false });
  ok(copy(direct.draw()).equals(still), 'without the cached picture');
  if (steps !== 5320 && steps !== 123456 || ![0, 4, 6, 12, 17, 20].includes(hour)) continue;    // one or more hours of each light
  for (const act of ['wake', 'hold']) {
    if (act === 'wake') f.sleep();
    f[act](); direct.wake(); if (act === 'hold') direct.hold();
    let n = 0;
    do {
      const a = copy(f.draw()); ok(inRound(a), 'outside the round screen'); ok(a.equals(copy(direct.draw())), act, 'without the cached picture', n);
      most = Math.max(most, light(a)); n++; frames++;
    } while (f.tick() + direct.tick());
    ok(n === (act === 'wake' ? 30 : 45), act, 'takes', n);
    ok(copy(f.draw()).equals(still), act, 'leaves something behind', hour, body, steps);
  }
  f.hold(); for (let i = 0; i < 12; i++) f.tick();
  f.sleep(); ok(!f.moving(), 'moves in its sleep'); f.hold(); ok(!f.moving(), 'a hold in its sleep');
}

// Body Battery is read once a minute, not at each update
{ const f = start({ hour: 12, min: 0, steps: 10, body: 95 }); for (let i = 0; i < 60; i++) f.draw(); ok(f.count.reads === 1, 'reads', f.count.reads);
  f.watch.min = 1; f.watch.body = 15; f.draw(); ok(f.count.reads === 2 && duck(f) === 'duck1d0', 'the next minute'); }

// always-on: a whole day, minute by minute, on both clocks. The limits: 10 % of the screen, and 3 minutes for a pixel
let share = 0, longest = 0, glow = 0;
for (const is24 of [true, false]) {
  const f = start({ hour: 0, min: 0, steps: 0, body: 50, is24 }), run = new Uint16Array(390 * 390); f.sleep();
  for (let t = 0; t < 1440; t++) {
    f.watch.hour = Math.floor(t / 60); f.watch.min = t % 60;
    const px = f.draw().px; ok(inRound(px), 'always-on leaves the round screen');
    share = Math.max(share, lit(px) / 390 / 390); glow = Math.max(glow, light(px));
    for (let i = 0; i < run.length; i++) { run[i] = px[i * 3] | px[i * 3 + 1] | px[i * 3 + 2] ? run[i] + 1 : 0; if (run[i] > longest) longest = run[i]; }
  }
}
ok(share < .1 && longest < 3, 'always-on', share, longest);
console.log('%d checks and %d moving frames passed', checks, frames);
console.log('light, as a share of an all-white screen: %s % awake at most, %s % always-on', (most * 100).toFixed(1), (glow * 100).toFixed(2));
console.log('always-on: at most %s % of the pixels lit (limit 10), no pixel for more than %d minutes in a row (limit 3)', (share * 100).toFixed(1), longest);
