// Runs the face's own Monkey C on a computer without Garmin's SDK: a small translator to JavaScript for the part of the
// language that this face uses, with stand-ins for the parts of Garmin's API that it calls. It is NOT Garmin's compiler or
// simulator: it finds slips in the logic and the layout, not type errors, missing permissions or the watch's own behaviour.
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const FACE = path.join(__dirname, '..');

// ---------- Monkey C to JavaScript ----------
function tokens(src) {
  const re = /\/\/[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|0x[0-9a-fA-F]+|\d+(?:\.\d+)?|:[A-Za-z_]\w*|[A-Za-z_]\w*|=>|\+\+|--|<<|>>|&&|\|\||[=!<>+\-*\/%]=|\s+|./g;
  return src.match(re).filter(t => !/^\s+$|^\/\/|^\/\*/.test(t));
}
const WORD = /^[A-Za-z_]\w*$/;
function dropTypes(t) {
  // "as Array<Number>?", "as Number or Null"
  const out = [];
  for (let i = 0; i < t.length; i++) {
    if (t[i] !== 'as') { out.push(t[i]); continue; }
    const name = () => {
      i++;
      while (t[i + 1] === '.') i += 2;
      if (t[i + 1] === '<') { let n = 0; do { i++; if (t[i] === '<') n++; if (t[i] === '>') n--; } while (n); }
      if (t[i + 1] === '?') i++;
    };
    name();
    while (t[i + 1] === 'or') { i++; name(); }
  }
  return out;
}
function translate(src, file) {
  let t = dropTypes(tokens(src));
  const out = [];
  const members = new Set();
  let depth = 0, container = null, locals = null, bodyDepth = 0, inClass = false;
  // the names of the class or module
  for (let i = 0, d = 0; i < t.length; i++) {
    if (t[i] === '{') d++;
    if (t[i] === '}') d--;
    if (d === 1 && (t[i] === 'var' || t[i] === 'const' || t[i] === 'function')) members.add(t[i + 1]);
  }
  const fix = [];
  for (let i = 0; i < t.length; i++) {
    const w = t[i], prev = t[i - 1], next = t[i + 1];
    if (w === 'import') { while (t[i] !== ';') i++; continue; }
    if (w === 'hidden') continue;
    if (w === '{') depth++;
    if (w === '}') { depth--; if (locals && depth < bodyDepth) locals = null; }
    if (depth === 0 && w === 'module') { container = next; out.push('const', next, '=', 'new', '(', 'class'); i++; fix.push(1); continue; }
    if (depth === 0 && w === 'class') { container = next; inClass = true; }
    if (depth === 0 && w === '}' && container && !inClass) { out.push('}', ')', ';'); container = null; continue; }
    if (depth === 1 && (w === 'var' || w === 'const')) continue;
    if (depth === 1 && w === 'function') {
      locals = new Set(); bodyDepth = 2;
      let j = i + 3;
      for (; t[j] !== ')'; j++) if (WORD.test(t[j])) locals.add(t[j]);
      out.push(t[i + 1], '(', ...t.slice(i + 3, j + 1)); i = j; continue;
    }
    if (locals && w === 'var') { locals.add(next); out.push('let'); continue; }
    if (w === 'has') { const l = operand(out); out.push('$has', '(', ...l, ',', JSON.stringify(next.slice(1)), ')'); i++; continue; }
    if (w[0] === ':' && w.length > 1) {
      if (next === '=>') { out.push(w.slice(1), ':'); i++; } else out.push(JSON.stringify(w.slice(1)));
      continue;
    }
    if (w === '/') {
      // all numbers of this face are whole, and Monkey C drops the rest of such a division
      const l = operand(out);
      if (/^[*%]$/.test(out[out.length - 1])) throw Error(file + ': write brackets round ' + l.join(''));
      const r = [next]; i++;
      let n = next === '(' ? 1 : 0;
      while (n) { i++; r.push(t[i]); if (t[i] === '(') n++; if (t[i] === ')') n--; }
      if (/^[.(\[]$/.test(t[i + 1] || '')) throw Error(file + ': division by an expression');
      out.push('$div', '(', ...l, ',', ...r, ')'); continue;
    }
    if (w === 'new') { let j = i + 1; const n = []; while (t[j] !== '(') n.push(t[j++]); out.push('$new', '(', ...n, ','); i = j; continue; }
    if (locals && WORD.test(w) && prev !== '.' && members.has(w) && !locals.has(w)) { out.push('this', '.', w); continue; }
    if (w === 'method' && prev !== '.') { out.push('this', '.', 'method'); continue; }
    if (w === '==' || w === '!=') { out.push(w + '='); fix.push(0); continue; }
    out.push(w);
  }
  // null and undefined are one in Monkey C's null: compare loosely with null only
  let js = out.join(' ').replace(/([!=]=)= null/g, '$1 null');
  return js;
}
function operand(out) {
  // takes the last operand (a name with calls and indexes, or brackets) off the output
  let i = out.length;
  for (;;) {
    let k = out[i - 1];
    if (k === ')' || k === ']') { let n = 0; do { i--; if (/^[)\]]$/.test(out[i])) n++; if (/^[(\[]$/.test(out[i])) n--; } while (n); if (WORD.test(out[i - 1]) || /^\$/.test(out[i - 1]) || /^[)\]]$/.test(out[i - 1])) continue; }
    else i--;
    if (out[i - 1] === '.') { i--; continue; }
    break;
  }
  return out.splice(i);
}

// ---------- pictures ----------
function readPng(file) {
  const b = fs.readFileSync(file), idat = [];
  let w, h, type, pal, trns;
  for (let p = 8; p < b.length;) {
    const n = b.readUInt32BE(p), k = b.toString('latin1', p + 4, p + 8), d = b.subarray(p + 8, p + 8 + n);
    if (k === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); type = d[9]; if (d[8] !== 8 || type !== 6 || d[12]) throw Error('RGBA of 8 bits only: ' + file); }
    if (k === 'IDAT') idat.push(d);
    p += 12 + n;
  }
  const r = zlib.inflateSync(Buffer.concat(idat)), s = w * 4, px = Buffer.alloc(s * h);
  for (let y = 0; y < h; y++) {
    const f = r[y * (s + 1)];
    for (let x = 0; x < s; x++) {
      const a = x > 3 ? px[y * s + x - 4] : 0, u = y ? px[(y - 1) * s + x] : 0, c = x > 3 && y ? px[(y - 1) * s + x - 4] : 0;
      const q = a + u - c, pa = Math.abs(q - a), pb = Math.abs(q - u), pc = Math.abs(q - c);
      px[y * s + x] = r[y * (s + 1) + 1 + x] + [0, a, u, (a + u) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? u : c][f];
    }
  }
  return { w, h, px, name: path.basename(file, '.png') };
}
function writePng(file, w, h, rgb) {
  const crc = b => { let c = -1; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = c & 1 ? (c >>> 1) ^ 0xEDB88320 : c >>> 1; } return (c ^ -1) >>> 0; };
  const chunk = (k, d) => { const n = Buffer.alloc(4), e = Buffer.alloc(4), body = Buffer.concat([Buffer.from(k), d]); n.writeUInt32BE(d.length); e.writeUInt32BE(crc(body)); return Buffer.concat([n, body, e]); };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih.set([8, 2, 0, 0, 0], 8);
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0; y < h; y++) Buffer.from(rgb.buffer, rgb.byteOffset + y * w * 3, w * 3).copy(raw, y * (w * 3 + 1) + 1);
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}

// ---------- stand-ins for Garmin's API ----------
class Dc {
  constructor(w, h, count) { this.w = w; this.h = h; this.px = new Uint8Array(w * h * 3); this.c = 0; this.count = count; }
  getWidth() { return this.w; }
  getHeight() { return this.h; }
  setColor(f, b) { whole(f, b); this.c = f; this.b = b; }
  clear() { this.c2 = this.c; this.c = this.b; this.fillRectangle(0, 0, this.w, this.h); this.c = this.c2; }
  fillRectangle(x, y, w, h) {
    whole(x, y, w, h);
    if (this.c < 0) throw Error('drawing with a transparent colour');
    this.count.rects++;
    const r = this.c >> 16, g = this.c >> 8 & 255, b = this.c & 255, px = this.px, x0 = Math.max(0, x), x1 = Math.min(this.w, x + w);
    if (!this.c && x0 === 0 && x1 === this.w) { px.fill(0, Math.max(0, y) * this.w * 3, Math.min(this.h, y + h) * this.w * 3); return; }
    for (let j = Math.max(0, y); j < Math.min(this.h, y + h); j++) for (let p = (j * this.w + x0) * 3, e = (j * this.w + x1) * 3; p < e; p += 3) { px[p] = r; px[p + 1] = g; px[p + 2] = b; }
  }
  drawBitmap(x, y, b) {
    whole(x, y);
    if (b == null) throw Error('drawBitmap without a bitmap');
    this.count.bitmaps++;
    if (b.dc) { this.px.set(b.dc.px); return; }
    this.count.drawn.push([b.name, x, y]);
    if (x < 0 || y < 0 || x + b.w > this.w || y + b.h > this.h) throw Error(b.name + ' leaves the screen');
    const s = b.px, px = this.px;
    for (let j = 0, p = 0; j < b.h; j++) for (let i = 0, q = ((y + j) * this.w + x) * 3; i < b.w; i++, p += 4, q += 3) if (s[p + 3]) { px[q] = s[p]; px[q + 1] = s[p + 1]; px[q + 2] = s[p + 2]; }
  }
}
const whole = (...a) => { for (const v of a) if (!Number.isInteger(v)) throw Error('not a whole number: ' + v); };
const strict = (o, n) => new Proxy(o, { get(t, k) { if (typeof k === 'string' && !(k in t)) throw Error(n + ' has no ' + k); return t[k]; } });

const cache = {};
let source = null;

// watch: { hour, min, day, weekday, steps, body: a list of readings or null, is24, burnIn, buffer }
function start(watch) {
  const count = { rects: 0, bitmaps: 0, loads: 0, drawn: [], reads: 0 };
  let updates = 0, timers = [];
  const base = () => class { static initialize() {} initialize() {} method(n) { if (typeof this[n] !== 'function') throw Error('no method ' + n); return this[n].bind(this); } };
  const drawables = {};
  for (const m of fs.readFileSync(path.join(FACE, 'resources/drawables/drawables.xml'), 'utf8').matchAll(/id="(\w+)" filename="([\w.]+)"/g)) drawables[m[1]] = m[2];
  const env = {
    $has: (o, k) => k in o, $div: (a, b) => { whole(a, b); return Math.trunc(a / b); },
    $new: (C, ...a) => { const o = new C(...a); if (o.initialize) o.initialize(...a); return o; },
    Rez: strict({ Drawables: strict(drawables, 'Rez.Drawables') }, 'Rez'),
    Application: { AppBase: base() },
    WatchUi: strict({ WatchFace: base(), WatchFaceDelegate: base(), requestUpdate() { updates++; }, loadResource(f) { count.loads++; return cache[f] = cache[f] || readPng(path.join(FACE, 'resources/drawables', f)); } }, 'WatchUi'),
    Graphics: strict({ COLOR_BLACK: 0, COLOR_TRANSPARENT: -1, createBufferedBitmap: o => { const b = { dc: new Dc(o.width, o.height, count), getDc() { return this.dc; } }; return { get: () => watch.buffer === false ? null : b }; } }, 'Graphics'),
    System: strict({ getDeviceSettings: () => ({ is24Hour: watch.is24 !== false, requiresBurnInProtection: watch.burnIn !== false }), getClockTime: () => ({ hour: watch.hour, min: watch.min, sec: 0 }) }, 'System'),
    ActivityMonitor: { getInfo: () => ({ steps: watch.steps }) },
    Time: { now: () => 0, FORMAT_SHORT: 0 }, Gregorian: { info: () => ({ day: watch.day || 25, day_of_week: watch.weekday || 6 }) },
    Timer: { Timer: class { start(f, ms, again) { if (watch.asleep) throw Error('a timer in low power'); if (ms < 50 || !again) throw Error('timer'); this.f = f; timers.push(this); } stop() { timers = timers.filter(t => t !== this); } } },
  };
  env.AppBase = env.Application.AppBase; env.WatchFace = env.WatchUi.WatchFace; env.WatchFaceDelegate = env.WatchUi.WatchFaceDelegate;
  const history = o => { count.reads++; if (o !== null) throw Error('options'); if (watch.body === null) return null; const l = [].concat(watch.body); return { next: () => l.length ? { data: l.shift() } : null }; };
  env.SensorHistory = watch.noHistory ? {} : { getBodyBatteryHistory: history };
  env.Toybox = watch.noHistory ? {} : { SensorHistory: env.SensorHistory };
  source = source || ['Glyphs', 'BodyBattery', 'BakeryView', 'BakeryDelegate', 'BakeryApp'].map(n => translate(fs.readFileSync(path.join(FACE, 'source', n + '.mc'), 'utf8'), n + '.mc')).join('\n');
  const app = new Function(...Object.keys(env), '"use strict";\n' + source + '\nreturn $new(BakeryApp);')(...Object.values(env));
  const [view, delegate] = app.getInitialView();
  const screen = new Dc(390, 390, count);
  const draw = () => { count.rects = count.bitmaps = count.loads = 0; count.drawn = []; screen.px.fill(255); view.onUpdate(screen); updates = 0; return screen; };
  return {
    view, delegate, screen, count, draw, watch,
    wake() { watch.asleep = false; view.onExitSleep(); }, sleep() { view.onEnterSleep(); watch.asleep = true; if (timers.length) throw Error('a timer runs on'); },
    hold: () => delegate.onPress(null), tick() { for (const t of timers.slice()) t.f(); return timers.length > 0; }, moving: () => timers.length > 0, wanted: () => updates > 0,
  };
}
String.prototype.toCharArray = function () { return [...this]; };
String.prototype.equals = function (o) { return String(this) === o; };
String.prototype.find = function (s) { const i = this.indexOf(s); return i < 0 ? null : i; };
Number.prototype.toNumber = function () { return Math.trunc(this); };
Number.prototype.format = function (f) { if (f !== '%03d') throw Error(f); return String(this).padStart(3, '0'); };
Object.defineProperty(Array.prototype, 'size', { value() { return this.length; } });
module.exports = { start, writePng, translate };
