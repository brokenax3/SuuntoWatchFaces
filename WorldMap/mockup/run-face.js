// Runs a view of the World map face with made-up readings and prints the styles its code sets as JSON.
// Usage: node run-face.js <face folder> '<readings as JSON>'
//   at '2026-12-25 18:42', steps, hr, res, battery, wx, temp, rise 'HH:MM', set 'HH:MM', lat, lon (degrees, times 10^7
//   as the watch gives them), wlat, wlon (the weather's place), h24 1/0, view, wakes (runs onActivate that many times),
//   geo 'throws' (the watch refuses the request), clock 's' or a word (what the watch's time is as a number). A reading that is left out or null isn't answered with a value.
var fs = require('fs'), path = require('path');
var dir = process.argv[2], R = JSON.parse(process.argv[3] || '{}'), VIEW = R.view || 'wf.html';
var html = fs.readFileSync(path.join(dir, VIEW), 'utf8');
function attr(name) {
  var i = html.indexOf(name + '="');
  if (i < 0) return '';
  var j = html.indexOf('"', i + name.length + 2);
  return html.substring(i + name.length + 2, j).split('&gt;').join('>').split('&lt;').join('<').split('&amp;').join('&');
}
function when(day, hm) {
  var d = day.split('-'), t = hm.split(':');
  return new Date(+d[0], +d[1] - 1, +d[2], +t[0], +t[1]).getTime();
}
var AT = (R.at || '2026-12-25 18:42').split(' '), NOW = when(AT[0], AT[1]);
// the clock's own number: in ms, or with clock 's' in seconds, or something else
var CLOCK = R.clock == 's' ? NOW / 1000 : R.clock || NOW;
function some(v) { return v == null ? null : { value: v }; }
var DATA = {
  '/Dev/Time/LocalTime/Min': CLOCK,
  '/Activity/ActivityMonitor/StepsCount': some(R.steps),
  '/Device/Measurement/Ohr/HeartRateData.average': some(R.hr == null ? null : R.hr / 60),
  '/Activity/TrainingLab/StressBalance': some(R.res),
  '/Device/Power/BatteryLevel': some(R.battery),
  '/Weather/Current/ValidWeatherData.weatherType': some(R.wx),
  '/Weather/Current/ValidWeatherData.temp': some(R.temp == null ? null : R.temp + 273.15),
  '/Outdoor/Sunrise/Today': some(R.rise ? when(AT[0], R.rise) : null),
  '/Outdoor/Sunset/Today': some(R.set ? when(AT[0], R.set) : null),
  '/Fusion/Location/GeoCoordinates.latitude': some(R.lat),
  '/Fusion/Location/GeoCoordinates.longitude': some(R.lon),
  '/Weather/Info.latitude': some(R.wlat),
  '/Weather/Info.longitude': some(R.wlon)
};
var styles = {}, asked = [], open = 0, calls = 0;
function setStyle(sel, prop, val) {
  calls++;
  String(sel).split(',').forEach(function (s) { s = s.trim(); (styles[s] = styles[s] || {})[prop] = val; });
}
function formatValue(t, f) {
  if (f == 'Temperature_Fourdigits') return String(Math.round((t - 273.15) * 10) / 10);
  if (f == 'HeartRate_Fourdigits') return String(Math.round(t * 60));
  var d = new Date(t == CLOCK ? NOW : t), p = function (n) { return (n < 10 ? '0' : '') + n; };
  if (f == 'time HHmm') return p(d.getHours()) + p(d.getMinutes());
  if (f == 'time MM') return p(d.getMonth() + 1);
  if (f == 'time dd') return p(d.getDate());
  if (f == 'time ddd') return ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][d.getDay()];
  return '';
}
var hr = null, queue = [];
var $ = {
  get: function (p, cb) {
    asked.push(p);
    if (R.geo == 'throws' && p.indexOf('GeoCoordinates') > 0) throw new Error('404');
    if (!(p in DATA)) throw new Error('unknown path ' + p);
    // answers come after the script, one by one, as on the watch
    queue.push(function () { cb(DATA[p]); });
  },
  subscribe: function (p, cb) {
    asked.push(p);
    if (p.indexOf('Ohr') > 0) { open++; hr = cb; }
    queue.push(function () { cb(DATA[p]); });
    return 7;
  },
  unsubscribe: function () { open--; }
};
var code = attr('onLoad').split('{SETTING_TIME_24H}').join(R.h24 == null ? 1 : R.h24).split('{APP_UNIT_TEMPERATURE_METRIC}').join('1');
var fill = function (s) { return s.split('{SETTING_TIME_24H}').join(R.h24 == null ? 1 : R.h24); };
var view = new Function('setStyle', 'formatValue', '$', code + '\nreturn { on: function () {' + fill(attr('onActivate')) +
  '\n}, off: function () {' + fill(attr('onDeactivate')) + '\n} };')(setStyle, formatValue, $);
var wakes = [];
for (var w = 0; w < (R.wakes || 1); w++) {
  if (w) view.off();
  asked = []; calls = 0;
  try { view.on(); } catch (e) { if (e.message != '404') throw e; }
  while (queue.length) queue.shift()();
  wakes.push({ asked: asked, calls: calls, hrOpen: open });
}
process.stdout.write(JSON.stringify({ styles: styles, wakes: wakes }, null, 1));
