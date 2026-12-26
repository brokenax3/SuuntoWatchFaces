// Reads each built face in the compiler's simulated watch and compares what it says with what it should say, for every
// minute of a day in 24- and 12-hour time, awake and always-on. The compiler's own test covers the rest.
//   node check.js <face folder> ...
const fs = require('fs'), path = require('path');
const C = process.env.FACE_COMPILER || path.join(__dirname, '../../../suunto-face-compiler');
const { readBuilt } = require(path.join(C, 'src/built'));
const { Screen, at } = require(path.join(C, 'src/simulate'));
const { drawScreen, lit } = require(path.join(C, 'src/draw'));
const STEPS = '/Activity/ActivityMonitor/StepsCount';
const W1 = 'TWELVE ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN'.split(' ');
const TEENS = ['THIR', 'FOUR', 'FIF', 'SIX', 'SEVEN', 'EIGH', 'NINE'], TENS = ['TWENTY', 'THIRTY', 'FORTY', 'FIFTY'];
function said(h, m) {                                       // written apart from the face's own script
  const hour = W1[h % 12];
  if (m === 0) return h === 12 ? ['HIGH', 'NOON', 'SHARP'] : h === 0 ? ['MID', 'NIGHT', 'SHARP'] : [hour, "O'CLOCK", 'SHARP'];
  if (m < 10) return [hour, 'OH', W1[m]];
  if (m <= 12) return [hour, W1[m % 12], 'SHARP'];
  if (m < 20) return [hour, TEENS[m - 13], 'TEEN'];
  return [hour, TENS[Math.floor(m / 10) - 2], m % 10 ? W1[m % 10] : 'SHARP'];
}
// Where the planets are, worked out apart from the face: Kepler's equation solved, with the orbits' tilt (JPL's mean elements)
function sky(day) {
  const T = day / 36525, r = Math.PI / 180;
  return [[7.00498, .20563593, 252.2503235, 149472.67411175, 77.45779628, 48.33076593], [3.39467605, .00677672, 181.9790995, 58517.81538729, 131.60246718, 76.67984255],
    [0, .01671123, 100.46457166, 35999.37244981, 102.93768193, 0], [1.84969142, .0933941, -4.55343205, 19140.30268499, -23.94362959, 49.55953891],
    [1.30439695, .04838624, 34.39644051, 3034.74612775, 14.72847983, 100.47390909], [2.48599187, .05386179, 49.95424423, 1222.49362201, 92.59887831, 113.66242448],
    [.77263783, .04725744, 313.23810451, 428.48202785, 170.9542763, 74.01692503], [1.77004347, .00859048, -55.12002969, 218.45945325, 44.96476227, 131.78422574]].map(([I, e, L, dL, w, node]) => {
    const M = (L + dL * T - w) * r;
    let E = M;
    for (let k = 0; k < 50; k++) E = M + e * Math.sin(E);
    const u = 2 * Math.atan(Math.sqrt((1 + e) / (1 - e)) * Math.tan(E / 2)) + (w - node) * r;
    return node * r + Math.atan2(Math.sin(u) * Math.cos(I * r), Math.cos(u));
  });
}
// The watch can show another face's image of the same name, so no other folder or branch here may use one of ours
const repo = path.join(__dirname, '../..'), git = (...a) => require('child_process').execFileSync('git', ['-C', repo, ...a], { encoding: 'utf8', maxBuffer: 1e8 }).split('\n').filter(Boolean);
const taken = new Map();
for (const ref of ['HEAD', ...git('for-each-ref', '--format=%(refname)', 'refs/remotes').filter((r) => !r.endsWith('/HEAD'))])
  for (const f of git('ls-tree', '-r', '--name-only', ref)) if (f.endsWith('-q.png')) taken.set(path.basename(f), (taken.get(path.basename(f)) || new Set()).add(path.basename(path.dirname(f))));
let bad = 0;
for (const folder of process.argv.slice(2)) {
  const name = path.basename(folder), problems = new Set(), ok = (yes, what) => { if (!yes) problems.add(what); };
  const wfa = fs.readdirSync(folder).find((f) => f.endsWith('.wfa')), face = readBuilt(fs.readFileSync(path.join(folder, wfa)));
  for (const f of face.images.keys()) for (const other of taken.get(f.replace('.pxb', '.png')) || []) ok(other === name, `${f} is also an image of ${other}`);
  const html = { 0: fs.readFileSync(path.join(folder, 'wf.html'), 'utf8'), 1: fs.readFileSync(path.join(folder, 'wf-lowp-q.html'), 'utf8') };
  const wide = (mode, id) => +new RegExp(`width:(\\d+)px; height:\\d+px;"><img id="${id}"`).exec(html[mode])[1];
  const style = (s, id) => s.styles.get(id) || {};
  const seen = (s, id) => style(s, id).visibility === 'VISIBLE';
  const read = (s, mode, ids) => ids.map((id) => (seen(s, id) ? String(-parseInt(style(s, id).left, 10) / wide(mode, id)) : ' ')).join('');
  const chars = /makeCells\('([^']*)'\)/.exec(html[0])[1];
  const text = (s, mode, pre, n) => { let t = ''; for (let i = 0; i < n; i++) t += seen(s, pre + i) ? chars[-parseInt(style(s, pre + i).left, 10) / wide(mode, pre + i)] : ' '; return t.trim(); };
  const digits = [...'HhMm'].map((d) => (name === 'Quest' ? 't' : 'n') + d);
  // sprites are hidden by moving them away
  const here = (s, id, n) => Array.from({ length: n }, (_, i) => i).filter((i) => parseInt(style(s, id + i).left, 10) > -200);
  const MONSTERS = 'BLOB SNAIL FUNGUS BEE BAT BONES CHEST GHOST OGRE TITAN DRAGON TREASURE'.split(' '), GUESTS = 'fox rabbit frog penguin owl panda'.split(' ');
  // the guests from the left, written apart from the face's own table
  const SEATED = ('owl/owl/owl///rabbit/rabbit frog/rabbit fox frog/penguin frog/panda/fox/frog panda/fox rabbit penguin/panda frog rabbit/penguin/owl/rabbit fox/' +
    'frog panda/fox panda rabbit/penguin frog panda/owl fox penguin/owl panda/fox owl/owl penguin').split('/');
  const words = name === 'OutLoud' && { r1: [], r2: [], r3: [] };
  if (words) {
    const src = fs.readFileSync(path.join(folder, 'face.py'), 'utf8');
    for (const [k, v] of [['r1', 'HOURS'], ['r2', 'TENS'], ['r3', 'ONES']]) words[k] = src.slice(src.indexOf(v + ' = ['), src.indexOf(']', src.indexOf(v + ' = ['))).match(/'[A-Z]+'|"[^"]+"/g).map((w) => w.slice(1, -1));
  }
  const spoken = (s) => ['r1', 'r2', 'r3'].map((r) => {
    const per = r === 'r3' ? 3 : 4, on = [0, 1, 2, 3, 4, 5].filter((i) => seen(s, `${r}i${i}`));
    if (on.length !== 1) return `${on.length} pictures`;
    const h = +new RegExp(`height:(\\d+)px;">\\s*(?:<div[^>]*height:(\\d+)px;">)?<img id="${r}i0"`).exec(html[0])[1];
    return words[r][on[0] * per - parseInt(style(s, `${r}i${on[0]}`).top, 10) / h];
  });
  let n = 0;
  for (const h24 of [true, false]) {
    for (const mode of [0, 1]) {
      const s = new Screen(face, mode, { h24, now: at(2026, 12, 25), readings: { [STEPS]: { value: 0 } } }).wake().pass(15000);
      for (let k = 0; k < 1440; k++) {
        const h = Math.floor(k / 60), m = k % 60, when = `${h}:${m} ${h24 ? 24 : 12} ${mode ? 'always-on' : 'awake'}`;
        s.calls = 0;
        s.setTime(at(2026, 12, 25, h, m)).pass(15000);
        const hh = h24 ? String(h).padStart(2, '0') : String(h % 12 || 12).padStart(2, ' ');
        const want = hh + String(m).padStart(2, '0');
        n++;
        if (words && !mode) {
          ok(spoken(s).join() === said(h, m).join(), `${when}: says ${spoken(s)}`);
          ok(text(s, 0, 't', 5) === `${hh.trim()}:${want.slice(2)}`, `${when}: the small time reads ${text(s, 0, 't', 5)}`);
        } else ok(read(s, mode, mode ? ['aH', 'ah', 'aM', 'am'] : digits) === want, `${when}: reads ${read(s, mode, mode ? ['aH', 'ah', 'aM', 'am'] : digits)}`);
        const count = (pre, to) => { let c = 0; for (let i = 0; i < to; i++) c += seen(s, pre + i); return c; };
        if (name === 'Dandelion' && !mode) ok(count('s', 60) === 60 - m, `${when}: ${count('s', 60)} seeds`);
        if (name === 'Threadwork' && !mode) for (let f = 1; f < 13; f++) ok(count(`f${f}x`, 9) === (f === (h % 12 || 12) ? 9 : 0), `${when}: ${count(`f${f}x`, 9)} pieces of flower ${f}`);
        if (name === 'Ribbon' && !mode) for (const [i, d] of [...'HhMm'].entries()) for (const k of ['', 1, 2, 3]) ok(read(s, 0, [`n${d}`]) === want[i] && (want[i] === ' ' ? !seen(s, `n${d}${k}`) : style(s, `n${d}${k}`).left === style(s, `n${d}`).left && seen(s, `n${d}${k}`)), `${when}: stripe ${k} of ${d} is another digit`);
        if (name === 'RoseWindow') for (let q = 0; q < 24; q++) for (const p of mode ? [''] : ['b', 'c', 'm']) ok(seen(s, `h${q}${p}`) === (q === h), `${when}: petal ${q}${p} is ${q === h ? 'dark' : 'lit'}`);
        if (name === 'RoadTrip' && !mode) {
          const l = h < 5 || h >= 20 ? 2 : h < 8 || h >= 17 ? 1 : 0;
          for (const d of 'HhMm') ok(style(s, `n${d}s`).left === style(s, `n${d}`).left && seen(s, `n${d}s`) === seen(s, `n${d}`), `${when}: the halves of ${d} differ`);
          for (let q = 0; q < 6; q++) {
            ok(seen(s, 'v' + q) === (q === 0), `${when}: view ${q}`);
            for (const n of [0, 1]) ok(seen(s, `g${n}${q}`) === (q === 0 && n === (l === 2 ? 1 : 0)), `${when}: land ${n}${q}`);
          }
          ok(style(s, 'v0').top === `${-84 * l}px` || (!l && /^-?0px$/.test(style(s, 'v0').top)), `${when}: light ${style(s, 'v0').top}, not ${l}`);
          ok(seen(s, 'q00') && !seen(s, 'q10'), `${when}: the dog has two faces`);
        }
        if ((name === 'Quest' || name === 'NoodleBar') && !mode) {
          const l = h < 5 || h >= 20 ? 2 : h < 8 || h >= 17 ? 1 : 0, views = name === 'Quest' ? 5 : 3;
          for (let q = 0; q < views; q++) ok(seen(s, 'v' + q) === (q === l), `${when}: view ${q}`);
          if (name === 'Quest') ok(here(s, 'e', 12).join() === '0' && here(s, 'xf', 5).length === 4 && here(s, 'xh', 5).length === 0, `${when}: monsters ${here(s, 'e', 12)}, hearts ${here(s, 'xf', 5)}`);
          else {
            const at = here(s, 'g', 6).sort((a, b) => parseInt(style(s, 'g' + a).left, 10) - parseInt(style(s, 'g' + b).left, 10)).map((q) => GUESTS[q]).join(' ');
            ok(at === SEATED[h], `${when}: guests ${at}`);
            for (const d of 'HhMm') ok(style(s, `n${d}s`).left === style(s, `n${d}`).left && seen(s, `n${d}s`) === seen(s, `n${d}`), `${when}: the halves of ${d} differ`);
            ok(here(s, 'm', 3).length === (h > 1 && h < 5 ? 0 : 1), `${when}: steam`);
          }
        }
        if (name === 'TwoWheels' && !mode) for (const [i, d] of [[0, 2], [1, 1], [2, -1], [3, -2]]) {
          const two = (side) => read(s, 0, []) + [0, 1].map((j) => (seen(s, `n${side}${i}${j}`) ? String(((-parseInt(style(s, `n${side}${i}${j}`).left, 10) - base[side + i]) / 40)) : ' ')).join('');
          const base = JSON.parse(/NX = (\{[^}]*\})/.exec(html[0])[1].replace(/'/g, '"')); for (const q of 'lr') base[q].forEach((x, z) => { base[q + z] = x; });
          const H = (h + d + 24) % 24, a = h24 ? String(H).padStart(2, '0') : String(H % 12 || 12).padStart(2, ' ');
          ok(two('l') === a && two('r') === String((m + d + 60) % 60).padStart(2, '0'), `${when}: the wheels read ${two('l')} and ${two('r')} at place ${i}`);
        }
        s.problems.forEach((p) => problems.add(`${when}: ${p}`));
      }
    }
  }
  // dates and step counts
  for (let d = 0; d < 366; d++) {
    const day = new Date(Date.UTC(2028, 0, 1 + d)), steps = [0, 7, 999, 1000, 9999, 10000, 12345, 99999, 250000][d % 9];
    const s = new Screen(face, 0, { now: at(2028, 1, 1 + d, 9, 21), readings: { [STEPS]: { value: steps } } }).wake().pass(15000);
    const D = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'][day.getUTCDay()], N = String(day.getUTCDate());
    const M = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ')[day.getUTCMonth()];
    const got = name === 'TwoWheels' ? `${text(s, 0, 'd', 3)} ${text(s, 0, 'e', 6)}` : text(s, 0, 'd', 6);
    ok(got === (name === 'TwoWheels' ? `${D} ${N} ${M}` : `${D} ${N}`), `day ${d}: reads ${got}`);
    if (name === 'RoadTrip') {
      let plate = '';
      for (let i = 0; i < 5; i++) if (seen(s, 'p' + i)) plate += -parseInt(style(s, 'p' + i).left, 10) / 16;
      ok(plate === String(Math.min(steps, 99999)), `${steps} steps: the plate says ${plate}`);
      ok(seen(s, 'v' + Math.min(5, Math.floor(steps / 2000))), `${steps} steps: another place`);
    } else ok(text(s, 0, 'p', 6) === Math.min(steps, 99999).toLocaleString('en-US'), `${steps} steps: reads ${text(s, 0, 'p', 6)}`);
    if (name === 'Dandelion') { let c = 0; for (let i = 0; i < 10; i++) c += seen(s, 'gp' + i); ok(c === Math.min(10, Math.floor(steps / 1000)), `${steps} steps: ${c} flowers`); }
    if (name === 'NoodleBar') ok(here(s, 's', 10).length === Math.min(10, Math.floor(steps / 1000)), `${steps} steps: ${here(s, 's', 10).length} lanterns`);
    if (name === 'Quest') {
      const k = Math.min(11, Math.floor(steps / 1000)), all = Math.min(steps, 99999), left = parseInt(style(s, 'xp').left, 10);
      ok(here(s, 'e', 12).join() === String(k) && text(s, 0, 'n', 8) === MONSTERS[k], `${steps} steps: ${text(s, 0, 'n', 8)}, sprites ${here(s, 'e', 12)}`);
      ok(text(s, 0, 'l', 5) === `LV ${Math.min(99, Math.floor(all / 1000) + 1)}`, `${steps} steps: ${text(s, 0, 'l', 5)}`);
      ok(seen(s, 'v' + (k > 7 ? 4 : k > 3 ? 3 : 0)), `${steps} steps: another place`);
      ok(left === 4 * Math.floor((all % 1000) / 20) - 200, `${steps} steps: the bar is at ${left}`);
    }
    if (name === 'RoseWindow') { let c = 0; for (let i = 0; i < 12; i++) c += seen(s, `s${i}l`) && seen(s, `s${i}r`); ok(c === Math.min(12, Math.floor(steps / 1000)), `${steps} steps: ${c} flowers`); }
    if (name === 'Planets') {
      let c = 0;
      for (let i = 0; i < 20; i++) c += seen(s, 's' + i);
      ok(c === Math.min(20, Math.floor(steps / 500)), `${steps} steps: ${c} flares`);
      const orbit = JSON.parse(/RINGS = (\[[^\]]*\])/.exec(html[0])[1]);
      sky(day / 864e5 - 10957.5 + .5).forEach((a, i) => {
        const x = parseInt(style(s, 'w' + i).left, 10) + 36 - 233, y = 233 - parseInt(style(s, 'w' + i).top, 10) - 36;
        const off = Math.hypot(x - orbit[i] * Math.cos(a), y - orbit[i] * Math.sin(a));
        ok(off < 3.6, `day ${d}: planet ${i} is ${off.toFixed(1)} px from where it should be`);
      });
    }
    n++;
  }
  // light: share of the light of an all-white screen, and pixels on
  const light = (px) => { let t = 0; for (const v of px) t += (v / 255) ** 2.2; return 100 * t / 3 / (Math.PI * 233 * 233); };
  const most = [0, 0], on = [0, 0];
  for (const mode of [0, 1]) for (let k = 0; k < 1440; k += 37) {
    const s = new Screen(face, mode, { now: at(2026, 12, 25, Math.floor(k / 60), k % 60), readings: { [STEPS]: { value: 12000 } } }).wake().pass(15000), px = drawScreen(s).pixels;
    most[mode] = Math.max(most[mode], light(px)); on[mode] = Math.max(on[mode], 100 * lit(px));
  }
  ok(most[1] < 1, `always-on gives ${most[1]} % light`);
  bad += problems.size;
  console.log(`${name}: ${problems.size ? 'PROBLEMS' : 'no problems'} in ${n} screens read. Light at most ${most[0].toFixed(1)} % awake, ${most[1].toFixed(2)} % always-on; pixels on ${on[0].toFixed(0)} and ${on[1].toFixed(1)} %`);
  [...problems].slice(0, 8).forEach((p) => console.log('  - ' + p));
}
process.exit(bad ? 1 : 0);
