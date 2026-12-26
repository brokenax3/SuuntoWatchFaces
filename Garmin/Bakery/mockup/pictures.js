// Draws the pictures of the README from the face's own code, in the stand-in watch of monkey.js.
// `node mockup/pictures.js <folder for the frames of the moving picture>`
const fs = require('fs'), path = require('path'), { start, writePng } = require('./monkey.js');
const D = 390, GAP = 12;
function sheet(file, screens, cols) {
  const rows = Math.ceil(screens.length / cols), W = cols * (D + GAP) + GAP, H = rows * (D + GAP) + GAP, o = new Uint8Array(W * H * 3).fill(38);
  screens.forEach((px, k) => {
    for (let y = 0; y < D; y++) for (let x = 0; x < D; x++) if (Math.hypot(x - 194.5, y - 194.5) <= 195)
      for (let c = 0; c < 3; c++) o[((GAP + Math.floor(k / cols) * (D + GAP) + y) * W + GAP + k % cols * (D + GAP) + x) * 3 + c] = px[(y * D + x) * 3 + c];
  });
  writePng(file, W, H, o);
}
const day = [
  { hour: 9, min: 41, steps: 3240, body: 92 }, { hour: 13, min: 5, steps: 6300, body: 71 }, { hour: 18, min: 20, steps: 8100, body: 48 },
  { hour: 21, min: 15, steps: 10320, body: 27 }, { hour: 23, min: 8, steps: 11050, body: 11 }];
const asleep = start({ hour: 21, min: 15, steps: 10320, body: 27 }); asleep.sleep();
sheet(path.join(__dirname, 'preview.png'), [...day.map(w => start(w).draw().px), asleep.draw().px], 3);
const out = process.argv[2];
if (out) {
  let n = 0;
  for (const w of day) {
    const f = start(w); f.wake();
    for (let i = 0; i < 30; i++) { writePng(path.join(out, String(n++).padStart(3, '0') + '.png'), D, D, f.draw().px); f.tick(); }
  }
  const f = start(day[1]); f.draw(); f.hold();
  for (let i = 0; i < 45; i++) { writePng(path.join(out, String(n++).padStart(3, '0') + '.png'), D, D, f.draw().px); f.tick(); }
}
