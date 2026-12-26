// What Surprise/kit/check.js can't know about this face: the fillings, the top half and the mouse at every hour and step
// count, the sandwich at every moment of a tap, and that a tap leaves the face as it was. Also draws the tap.
//   node check.js [out.png for the tap]
const fs = require('fs'), path = require('path');
const C = process.env.FACE_COMPILER || path.join(__dirname, '../../../suunto-face-compiler');
const { PNG } = require(path.join(C, 'node_modules/pngjs'));
const { readBuilt } = require(path.join(C, 'src/built'));
const { Screen, at } = require(path.join(C, 'src/simulate'));
const { drawScreen } = require(path.join(C, 'src/draw'));
const STEPS = '/Activity/ActivityMonitor/StepsCount';
const face = readBuilt(fs.readFileSync(path.join(__dirname, '../zwsand01-q-en.wfa')));
const problems = [], ok = (yes, what) => { if (!yes) problems.push(what); };
const screen = (h, m, steps) => new Screen(face, 0, { now: at(2026, 12, 26, h, m), readings: { [STEPS]: { value: steps } } }).wake();
const px = (s, id, side) => parseInt((s.styles.get(id) || {})[side], 10), here = (s, id) => px(s, id, 'left') > -200;
const all = (s, pre, n) => Array.from({ length: n }, (_, i) => i).filter((i) => here(s, pre + i)).join();
const first = (k) => Array.from({ length: k }, (_, i) => i).join();
const ROWS = [4, 3, 3, 4, 4, 3, 3, 4, 4, 3];                  // how high each filling is, in squares of 4 px
const bunAt = (k) => 1 + 4 * (92 - 6 - 9 - ROWS.slice(0, k).reduce((a, b) => a + b, 0));
let n = 0;
for (let h = 0; h < 24; h++) for (const steps of [0, 999, 1000, 3999, 4000, 9999, 10000, 25000]) {
  const s = screen(h, 30, steps).pass(15000), when = `${h}:30, ${steps} steps`, sleeps = h >= 22 || h < 6;
  const k = Math.min(10, Math.floor(steps / 1000));
  ok(all(s, 's', 10) === first(k), `${when}: fillings ${all(s, 's', 10)}`);
  ok(px(s, 'bun', 'top') === bunAt(k), `${when}: the top half is at ${px(s, 'bun', 'top')}, not ${bunAt(k)}`);
  ok(here(s, 'olive') === (k === 10), `${when}: olive`);
  ok(all(s, 'k', 4) === (sleeps ? '3' : '0') && here(s, 'zzz') === sleeps && !here(s, 'heart'), `${when}: mouse ${all(s, 'k', 4)}`);
  const before = JSON.stringify([...s.styles].sort());
  s.tap();
  let most = 0, least = 99;
  for (let q = 0; q < 45; q++) {
    s.pass(90);
    const on = all(s, 's', 10), c = on ? on.split(',').length : 0;
    ok(on === first(c) && c <= k && c >= most, `${when}: ${q} after a tap: fillings ${on}`);
    // the top half never cuts into what lies under it
    if (c) ok(px(s, 'bun', 'top') + 9 * 4 <= px(s, 's' + (c - 1), 'top') + 4 * (6 - ROWS[c - 1]) + 16 + 1, `${when}: ${q} after a tap: the top half is in filling ${c}`);
    ok(all(s, 'k', 4).length === 1, `${when}: ${q} after a tap: mice ${all(s, 'k', 4)}`);
    most = Math.max(most, c); least = Math.min(least, c);
  }
  s.pass(15000);
  ok(most === k && least < 2, `${when}: the tap built ${least} to ${most} fillings`);
  ok(JSON.stringify([...s.styles].sort()) === before, `${when}: the tap left something behind`);
  s.problems.forEach((p) => ok(false, `${when}: ${p}`));
  n++;
}
// a filling that is earned while the face is on
const s = screen(9, 41, 3990).pass(15000);
ok(all(s, 's', 10) === first(3), 'before the 4,000th step');
s.send(STEPS, { value: 4010 });
s.pass(1000);
ok(all(s, 's', 10) === first(4) && px(s, 'bun', 'top') === bunAt(4), 'the 4,000th step adds no filling');
console.log(`Sandwich: ${problems.length ? 'PROBLEMS' : 'no problems'} in ${n} situations, each with a tap`);
[...new Set(problems)].slice(0, 10).forEach((p) => console.log('  - ' + p));
if (process.argv[2]) {
  const t = screen(9, 41, 10320).pass(15000), S = 466, F = 34, png = new PNG({ width: S, height: S * F });
  t.tap();
  for (let q = 0; q < F; q++) {
    const d = drawScreen(t).pixels;
    for (let i = 0; i < S * S; i++) { const a = (q * S * S + i) * 4; png.data[a] = d[i * 3]; png.data[a + 1] = d[i * 3 + 1]; png.data[a + 2] = d[i * 3 + 2]; png.data[a + 3] = 255; }
    t.pass(90);
  }
  fs.writeFileSync(process.argv[2], PNG.sync.write(png));
}
process.exit(problems.length ? 1 : 0);
