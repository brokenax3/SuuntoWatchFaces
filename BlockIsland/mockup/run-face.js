// The Block island copy, from Deep dive's, of docs/tools/run-face.js, with a date, a step count (or 'none'), 12/24 h and a number of
// animation steps as arguments. Prints
// the styles the face's code sets as JSON.
// Usage: node run-face.js <face folder> [HH:MM] [YYYY-MM-DD] [steps] [24h 1/0] [view file] [animation steps]
var fs = require('fs'), path = require('path');
var dir = process.argv[2], hm = (process.argv[3] || '10:08').split(':');
var ymd = (process.argv[4] || '2026-12-22').split('-'), STEPS = process.argv[5] || '6420';
var H24 = process.argv[6] || '1', VIEW = process.argv[7] || 'wf.html', TICKS = +(process.argv[8] || 0);
var html = fs.readFileSync(path.join(dir, VIEW), 'utf8');
function attr(name) {
  var i = html.indexOf(name + '="');
  if (i < 0) return '';
  var j = html.indexOf('"', i + name.length + 2);
  return html.substring(i + name.length + 2, j).split('&gt;').join('>').split('&lt;').join('<').split('&amp;').join('&');
}
var NOW = new Date(+ymd[0], +ymd[1] - 1, +ymd[2], +hm[0], +hm[1]).getTime();
var DATA = {
  '/Dev/Time/LocalTime/Min': NOW,
  '/Activity/ActivityMonitor/StepsCount': STEPS == 'none' ? null : { value: +STEPS }
};
var styles = {};
function setStyle(sel, prop, val) {
  String(sel).split(',').forEach(function (s) { s = s.trim(); (styles[s] = styles[s] || {})[prop] = val; });
}
function formatValue(t, f) {
  var d = new Date(t), p = function (n) { return (n < 10 ? '0' : '') + n; };
  if (f == 'time HHmm') return p(d.getHours()) + p(d.getMinutes());
  if (f == 'time MM') return p(d.getMonth() + 1);
  if (f == 'time dd') return p(d.getDate());
  if (f == 'time ddd') return ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][d.getDay()];
  return '';
}
var $ = {
  get: function (p, cb) { cb(p in DATA ? DATA[p] : null); },
  // the always-on view only subscribes
  subscribe: function (p, cb) { if (VIEW != 'wf.html') cb(p in DATA ? DATA[p] : null); }
};
function noop() {}
var every = null;                       // the face's timer, run by hand below
function setInt(f) { every = f; return 1; }
function clearInt() { every = null; }
var code = attr('onLoad') + '\n' + attr('onActivate') + '\n';
code = code.split('{SETTING_TIME_24H}').join(H24);
new Function('setStyle', 'formatValue', '$', 'control', 'setText', 'getValue', 'setInterval', 'clearInterval', code)(
  setStyle, formatValue, $, noop, noop, noop, setInt, clearInt);
var ran = 0;
while (ran < TICKS && every) { every(); ran++; }
process.stdout.write(JSON.stringify({ styles: styles, ran: ran, stopped: !every }, null, 1));
