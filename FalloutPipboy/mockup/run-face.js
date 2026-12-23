// Runs the onLoad and onActivate code of ../wf.html in Node with sample watch data and prints the
// resulting styles (left / visibility per #id) as JSON. make-mockup.py draws them.
// Usage: node run-face.js [HH:MM] [weatherType] [24h 0/1] [body resources %] [steps]
var fs = require('fs'), path = require('path');
var html = fs.readFileSync(path.join(__dirname, '..', 'wf.html'), 'utf8');
function attr(name) {
  var i = html.indexOf(name + '="'), j = html.indexOf('"', i + name.length + 2);
  return html.substring(i + name.length + 2, j);
}
var args = process.argv.slice(2), hm = (args[0] || '11:09').split(':'), wxType = +(args[1] || 1), h24 = args[2] == null ? 1 : +args[2];
var res = args[3] == null ? 62 : +args[3], steps = args[4] == null ? 4504 : +args[4];
var NOW = new Date(2026, 11, 21, +hm[0], +hm[1]).getTime();
var DATA = {
  '/Dev/Time/LocalTime/Min': NOW,
  '/Activity/ActivityMonitor/StepsCount': { value: steps },
  '/Activity/TrainingLab/StressBalance': { value: res / 100 },
  '/Weather/Current/ValidWeatherData.weatherType': wxType,
  '/Weather/Current/ValidWeatherData.temp': 301.55,                     // 28.4 C
  '/Outdoor/Sunrise/Today': new Date(2026, 11, 21, 7, 9).getTime(),
  '/Outdoor/Sunset/Today': new Date(2026, 11, 21, 19, 7).getTime(),
  '/Settings/User/Target/Steps': 10000,
  '/Message/History/Size': 3,
  '/Device/Measurement/Ohr/HeartRateData.average': 1.12                // Hz = 67 bpm
};
for (var i = 0; i < 12; i++) DATA['/Weather/Future/' + i + '.temp'] = 296.15 + 8 * Math.sin(i / 3);
var styles = {};
function setStyle(sel, prop, val) {
  sel.split(',').forEach(function (s) { s = s.trim(); (styles[s] = styles[s] || {})[prop] = val; });
}
function formatValue(t, f) {
  var d = new Date(t), p = function (n) { return (n < 10 ? '0' : '') + n; };
  if (f == 'time HHmm') return p(d.getHours()) + p(d.getMinutes());
  if (f == 'Temperature_Fourdigits') return (t - 273.15).toFixed(1);
  if (f == 'HeartRate_Fourdigits') return '' + Math.round(t > 10 ? t : t * 60);
  if (f == 'time MM') return p(d.getMonth() + 1);
  if (f == 'time dd') return p(d.getDate());
  if (f == 'time ddd') return ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][d.getDay()];
  throw new Error('formatValue format not mocked: ' + f);
}
var requested = [];
var unsubscribed = [];
var $ = {
  get: function (p, cb) { requested.push(p); if (!(p in DATA)) throw new Error('no sample data for ' + p); cb(DATA[p]); },
  // the heart rate answers through its subscription (a one-off get gives nothing on the watch)
  subscribe: function (p, cb) { if (p.indexOf('/Ohr/') >= 0) cb(DATA[p]); return p; },
  unsubscribe: function (tok) { unsubscribed.push(tok); }
};
// The watch face starts its mascot animation with setInterval; the mock-up only needs the first frame,
// but the timer must not keep Node alive.
var timers = {}, timerId = 0;
function setInterval(fn, ms) { timers[++timerId] = fn; return timerId; }
function clearInterval(id) { delete timers[id]; }
function setTimeout(fn, ms) { timers[++timerId] = fn; return timerId; }
function clearTimeout(id) { delete timers[id]; }
var code = attr('onLoad') + '\n' + attr('onActivate') + '\n';
code = code.split('{SETTING_TIME_24H}').join(String(h24)).split('{APP_UNIT_TEMPERATURE_METRIC}').join('1');
new Function('setStyle', 'formatValue', '$', 'styles', 'setInterval', 'clearInterval', 'setTimeout', 'clearTimeout',
             code + '\nreturn ST;')(setStyle, formatValue, $, styles, setInterval, clearInterval, setTimeout, clearTimeout);
process.stdout.write(JSON.stringify({ styles: styles, requested: requested, unsubscribed: unsubscribed }, null, 1));
