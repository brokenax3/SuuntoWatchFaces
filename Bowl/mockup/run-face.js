// Runs a view of the face with made-up readings and a clock of its own, without a watch.
// Reads a list of runs on stdin and prints the styles after every step of each, as JSON:
//   [{ "view": "wf.html", "h24": 1, "timers": 1, "steps": [["wake", "2026-12-25 09:41", 5240], ["frame"], ...] }, ...]
// Steps: wake <time> <step count or null>, minute <time>, count <step count>, frame (the next timer), settle (all
// timers), tap, sleep.
// Usage: node run-face.js <face folder> < runs.json
var fs = require('fs'), path = require('path');
var dir = process.argv[2];
function attr(html, name) {
  var i = html.indexOf(name + '="');
  if (i < 0) return '';
  var j = html.indexOf('"', i + name.length + 2);
  return html.substring(i + name.length + 2, j).split('&gt;').join('>').split('&lt;').join('<').split('&amp;').join('&');
}
function ms(s) {
  var m = s.split(/[- :]/);
  return new Date(+m[0], +m[1] - 1, +m[2], +m[3], +m[4]).getTime();
}
function formatValue(t, f) {
  var d = new Date(t), p = function (n) { return (n < 10 ? '0' : '') + n; };
  if (f == 'time HHmm') return p(d.getHours()) + p(d.getMinutes());
  if (f == 'time MM') return p(d.getMonth() + 1);
  if (f == 'time dd') return p(d.getDate());
  if (f == 'time ddd') return ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][d.getDay()];
  throw new Error('format ' + f);
}
var TIME = '/Dev/Time/LocalTime/Min', COUNT = '/Activity/ActivityMonitor/StepsCount';
function run(r) {
  var html = fs.readFileSync(path.join(dir, r.view), 'utf8').replace(/<!--[\s\S]*?-->/g, '');
  var styles = {}, data = {}, subs = {}, timers = [], seq = 0, calls = 0, out = [];
  function setStyle(sel, prop, val) {
    calls++;
    String(sel).split(',').forEach(function (s) {
      s = s.trim();
      if (html.indexOf('id="' + s.substr(1) + '"') < 0) throw new Error('no element ' + s);
      if (/NaN|undefined/.test(val)) throw new Error(s + ' ' + prop + ' ' + val);
      (styles[s] = styles[s] || {})[prop] = val;
    });
  }
  var known = {};
  known[TIME] = known[COUNT] = 1;
  function look(p) { if (!known[p]) throw new Error('path ' + p); return p in data ? data[p] : null; }
  var $ = {
    get: function (p, cb) { cb(look(p)); },
    subscribe: function (p, cb) { subs[p] = cb; if (data[p] != null) cb(look(p)); else look(p); }
  };
  var set = r.timers === 0 ? undefined : function (f, t) { timers.push({ id: ++seq, f: f, t: t }); return seq; };
  var clear = r.timers === 0 ? undefined : function (id) { timers = timers.filter(function (x) { return x.id != id; }); };
  var code = attr(html, 'onLoad') + '\nreturn { on: function () {' + attr(html, 'onActivate') + '\n}, off: function () {' +
    attr(html, 'onDeactivate') + '\n}, tap: function () {' + attr(html, 'onTap') + '\n} };';
  code = code.split('{SETTING_TIME_24H}').join(r.h24 === 0 ? '0' : '1');
  var face = new Function('setStyle', 'formatValue', '$', 'setTimeout', 'clearTimeout', code)(setStyle, formatValue, $, set, clear);
  function frame() { var x = timers.shift(); if (x) x.f(); }
  r.steps.forEach(function (s) {
    calls = 0;
    if (s[0] == 'wake') {
      data[TIME] = ms(s[1]);
      data[COUNT] = s[2] == null ? null : { value: s[2] };
      face.on();
    } else if (s[0] == 'minute') { data[TIME] = ms(s[1]); if (subs[TIME]) subs[TIME](data[TIME]);
    } else if (s[0] == 'count') { data[COUNT] = { value: s[1] }; if (subs[COUNT]) subs[COUNT](data[COUNT]);
    } else if (s[0] == 'frame') frame();
    else if (s[0] == 'settle') { for (var i = 0; i < 200 && timers.length; i++) frame(); if (timers.length) throw new Error('never settles');
    } else if (s[0] == 'tap') face.tap();
    else if (s[0] == 'sleep') { face.off(); subs = {}; }
    if (timers.length > 1) throw new Error('two timers at once');
    out.push({ styles: JSON.parse(JSON.stringify(styles)), waiting: timers.length, calls: calls });
  });
  return out;
}
process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0, 'utf8')).map(run)));
