// Draws a face in the compiler's simulated watch, one picture for each situation, in rows.
//   node shots.js <face folder or .wfa> <out.png> <per row> <situation> ...
// A situation: [a]HH:MM[/steps][/12][/ms after waking][/YYYY-MM-DD]   a = always-on, p = picker
const fs = require('fs'), path = require('path');
const C = process.env.FACE_COMPILER || path.join(__dirname, '../../../suunto-face-compiler');
const { PNG } = require(path.join(C, 'node_modules/pngjs'));
const { compile } = require(path.join(C, 'src/compile'));
const { readBuilt } = require(path.join(C, 'src/built'));
const { Screen, at } = require(path.join(C, 'src/simulate'));
const { drawScreen, lit } = require(path.join(C, 'src/draw'));
const [folder, out, per, ...list] = process.argv.slice(2);
const face = readBuilt(fs.statSync(folder).isDirectory() ? compile(folder).data : fs.readFileSync(folder));
const S = 466, G = 10, N = +per, rows = Math.ceil(list.length / N);
const png = new PNG({ width: N * (S + G) - G, height: rows * (S + G) - G });
for (let i = 0; i < png.data.length; i += 4) { png.data[i] = png.data[i + 1] = png.data[i + 2] = 34; png.data[i + 3] = 255; }
const linear = (px) => { let t = 0; for (const v of px) t += (v / 255) ** 2.2; return 100 * t / 3 / (Math.PI * 233 * 233); };
list.forEach((spec, k) => {
  const [t, ...more] = spec.split('/');
  const mode = t[0] === 'a' ? 1 : t[0] === 'p' ? 2 : 0;
  const [h, m] = t.replace(/^[ap]/, '').split(':').map(Number);
  let [steps, h24, ms, day] = [7240, true, 15000, [2026, 12, 25]];
  more.forEach((x) => { if (x === '12') h24 = false; else if (/ms$/.test(x)) ms = parseInt(x, 10); else if (/-/.test(x)) day = x.split('-').map(Number); else if (x === 'none') steps = null; else steps = +x; });
  const s = new Screen(face, mode, { h24, now: at(...day, h || 0, m || 0), readings: { '/Activity/ActivityMonitor/StepsCount': steps === null ? null : { value: steps } } });
  s.wake().pass(ms);
  const d = drawScreen(s);
  [...s.problems, ...d.problems].forEach((p) => console.log(spec, 'PROBLEM', p));
  console.log(spec, 'light', linear(d.pixels).toFixed(2), '% on', (100 * lit(d.pixels)).toFixed(1), '% drawn', d.drawn, 'px calls', s.calls);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    if ((x - 232.5) ** 2 + (y - 232.5) ** 2 > 233 * 233) continue;
    const a = ((Math.floor(k / N) * (S + G) + y) * png.width + (k % N) * (S + G) + x) * 4, b = (y * S + x) * 3;
    png.data[a] = d.pixels[b]; png.data[a + 1] = d.pixels[b + 1]; png.data[a + 2] = d.pixels[b + 2];
  }
});
fs.writeFileSync(out, PNG.sync.write(png));
