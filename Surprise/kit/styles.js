// Runs a face's normal screen in the compiler's simulated watch and prints the styles it ends up with.
//   node styles.js <face folder> <hour> <minute> <steps>
const path = require('path');
const C = process.env.FACE_COMPILER || path.join(__dirname, '../../../suunto-face-compiler');
const { compile } = require(path.join(C, 'src/compile'));
const { readBuilt } = require(path.join(C, 'src/built'));
const { Screen, at } = require(path.join(C, 'src/simulate'));
const [folder, h, m, steps] = process.argv.slice(2);
const built = compile(folder);
const s = new Screen(readBuilt(built.data || built), 0, { now: at(2026, 12, 25, +h, +m), readings: { '/Activity/ActivityMonitor/StepsCount': { value: +steps } } });
s.wake().pass(15000);
if (s.problems.length) { console.error(s.problems.join('\n')); process.exit(1); }
console.log(JSON.stringify(Object.fromEntries(s.styles)));
