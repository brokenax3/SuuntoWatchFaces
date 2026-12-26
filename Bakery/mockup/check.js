// What Surprise/kit/check.js can't know about this face: the breads, the baker and the light at every hour and step count,
// and that a tap bakes one bread and leaves the face as it was. Also draws the tap.
//   node check.js [out.png for the tap]
const fs = require('fs'), path = require('path');
const C = process.env.FACE_COMPILER || path.join(__dirname, '../../../suunto-face-compiler');
const { PNG } = require(path.join(C, 'node_modules/pngjs'));
const { readBuilt } = require(path.join(C, 'src/built'));
const { Screen, at } = require(path.join(C, 'src/simulate'));
const { drawScreen } = require(path.join(C, 'src/draw'));
const STEPS = '/Activity/ActivityMonitor/StepsCount';
const face = readBuilt(fs.readFileSync(path.join(__dirname, '../zwbake01-q-en.wfa')));
const problems = [], ok = (yes, what) => { if (!yes) problems.push(what); };
const screen = (h, m, steps) => new Screen(face, 0, { now: at(2026, 12, 26, h, m), readings: { [STEPS]: { value: steps } } }).wake();
const x = (s, id) => parseInt((s.styles.get(id) || {}).left, 10), here = (s, id) => x(s, id) > -200;
const all = (s, pre, n) => Array.from({ length: n }, (_, i) => i).filter((i) => here(s, pre + i)).join();
let n = 0;
for (let h = 0; h < 24; h++) for (const steps of [0, 999, 1000, 4999, 5000, 9999, 10000, 25000]) {
  const s = screen(h, 30, steps).pass(15000), when = `${h}:30, ${steps} steps`, sleeps = h >= 20 || h < 4;
  const breads = Math.min(10, Math.floor(steps / 1000));
  ok(all(s, 's', 10) === Array.from({ length: breads }, (_, i) => i).join(), `${when}: breads ${all(s, 's', 10)}`);
  ok(all(s, 'k', 3) === (sleeps ? '2' : '0'), `${when}: baker ${all(s, 'k', 3)}`);
  ok(all(s, 'f', 4) === (sleeps ? '3' : '0'), `${when}: fire ${all(s, 'f', 4)}`);
  ok(here(s, 'zzz') === sleeps && here(s, 'peel') === !sleeps && here(s, 'gold') === !sleeps && !here(s, 'raw') && !here(s, 'heart') && !all(s, 'm', 2), `${when}: something is out of place`);
  const light = h < 5 || h >= 20 ? 2 : h < 8 || h >= 17 ? 1 : 0;
  for (let i = 0; i < 3; i++) ok((s.styles.get('v' + i) || {}).visibility === 'VISIBLE' === (i === light), `${when}: room ${i}`);
  const before = JSON.stringify([...s.styles].sort());
  s.tap();
  let raw = 0, heart = 0;
  for (let k = 0; k < 60; k++) {
    s.pass(90);
    ok(all(s, 'k', 3).length === 1 && all(s, 'f', 4).length <= 1, `${when}: ${k} after a tap: two bakers or fires`);
    raw += here(s, 'raw'); heart += here(s, 'heart');
    ok(!(here(s, 'raw') && here(s, 'gold')), `${when}: ${k} after a tap: two breads on the peel`);
  }
  s.pass(15000);
  ok(raw > 5 && heart > 5, `${when}: the tap baked nothing`);
  const after = JSON.stringify([...s.styles].sort());
  ok(before === after, `${when}: the tap left something behind`);
  s.problems.forEach((p) => ok(false, `${when}: ${p}`));
  n++;
}
console.log(`Bakery: ${problems.length ? 'PROBLEMS' : 'no problems'} in ${n} situations, each with a tap`);
[...new Set(problems)].slice(0, 10).forEach((p) => console.log('  - ' + p));
if (process.argv[2]) {
  const s = screen(9, 41, 7240).pass(15000), S = 466, F = 45, png = new PNG({ width: S, height: S * F });
  s.tap();
  for (let k = 0; k < F; k++) {
    const px = drawScreen(s).pixels;
    for (let i = 0; i < S * S; i++) { const a = (k * S * S + i) * 4; png.data[a] = px[i * 3]; png.data[a + 1] = px[i * 3 + 1]; png.data[a + 2] = px[i * 3 + 2]; png.data[a + 3] = 255; }
    s.pass(90);
  }
  fs.writeFileSync(process.argv[2], PNG.sync.write(png));
}
process.exit(problems.length ? 1 : 0);
