// docs/tools/run-face.js for this face: also takes the date, steps, battery and clock setting, and can run a sleep and
// a second wake. Prints the styles the face's script sets as JSON, for docs/tools/draw-face.py.
// Usage: node run-face.js <face folder> [HH:MM] [YYYY-MM-DD] [steps] [battery 0-100 or none] [1 = 24 h, 0 = 12 h] [HH:MM of a second wake]
//        node run-face.js --always-on <face folder> ... runs wf-lowp-q.html, whose subscriptions answer (it makes no requests)
var fs = require('fs'), path = require('path'), a = process.argv.slice(), on = a.indexOf('--always-on') > 0;
if (on) a.splice(a.indexOf('--always-on'), 1);
var html = fs.readFileSync(path.join(a[2], on ? 'wf-lowp-q.html' : 'wf.html'), 'utf8');
var ymd = (a[4] || '2026-12-24').split('-');
function at(hm) { hm = hm.split(':'); return new Date(+ymd[0], ymd[1] - 1, +ymd[2], +hm[0], +hm[1]).getTime(); }
function attr(name) {
  var i = html.indexOf(name + '="'), j = html.indexOf('"', i + name.length + 2);
  return i < 0 ? '' : html.substring(i + name.length + 2, j);
}
var DATA = {
  '/Dev/Time/LocalTime/Min': at(a[3] || '09:21'),
  '/Activity/ActivityMonitor/StepsCount': { value: +(a[5] || 6420) },
  '/Device/Power/BatteryLevel': a[6] == 'none' ? null : { value: +(a[6] || 80) }
};
var styles = {};
function setStyle(sel, prop, val) {
  sel.split(',').forEach(function (s) { s = s.trim(); (styles[s] = styles[s] || {})[prop] = val; });
}
function formatValue(t, f) {
  var d = new Date(t), p = function (n) { return (n < 10 ? '0' : '') + n; };
  if (f == 'time HHmm') return p(d.getHours()) + p(d.getMinutes());
  if (f == 'time MM') return p(d.getMonth() + 1);
  if (f == 'time dd') return p(d.getDate());
  if (f == 'time ddd') return ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][d.getDay()];
  throw new Error('format not known: ' + f);
}
var $ = {
  get: function (p, cb) { if (!(p in DATA)) throw new Error('path not known: ' + p); cb(DATA[p]); },
  subscribe: function (p, cb) { if (!(p in DATA)) throw new Error('path not known: ' + p); if (on) cb(DATA[p]); return p; }
};
var again = a[8] ? function () { DATA['/Dev/Time/LocalTime/Min'] = at(a[8]); } : null;
var code = attr('onLoad') + '\nfunction wake() {' + attr('onActivate') + '\n}\nfunction sleep() {' + attr('onDeactivate') +
  '\n}\nwake(); if (again) { sleep(); again(); wake(); }';
code = code.split('{SETTING_TIME_24H}').join(a[7] || '1');
new Function('setStyle', 'formatValue', '$', 'again', code)(setStyle, formatValue, $, again);
process.stdout.write(JSON.stringify({ styles: styles }, null, 1));
