// The Constellation copy of docs/tools/run-face.js, with a date, a step count, body resources and 12/24 h as
// arguments, so the zodiac dates and the step lighting can be checked. Prints the styles the face's code sets as JSON.
// Usage: node run-face.js <face folder> [HH:MM] [YYYY-MM-DD] [steps] [body 0-1 or 'none'] [24h 1/0] [view file]
var fs = require('fs'), path = require('path');
var dir = process.argv[2], hm = (process.argv[3] || '10:08').split(':');
var ymd = (process.argv[4] || '2026-12-22').split('-'), STEPS = +(process.argv[5] || 6420);
var BODY = process.argv[6] || '0.68', H24 = process.argv[7] || '1', VIEW = process.argv[8] || 'wf.html';
var html = fs.readFileSync(path.join(dir, VIEW), 'utf8');
function attr(name) {
  var i = html.indexOf(name + '="');
  if (i < 0) return '';
  var j = html.indexOf('"', i + name.length + 2);
  return html.substring(i + name.length + 2, j).split('&gt;').join('>').split('&lt;').join('<').split('&amp;').join('&');
}
var NOW = new Date(+ymd[0], +ymd[1] - 1, +ymd[2], +hm[0], +hm[1]).getTime(), H = 3600;
var DATA = {
  '/Dev/Time/LocalTime/Min': NOW,
  '/Activity/ActivityMonitor/StepsCount': { value: STEPS },
  '/Settings/User/Target/Steps': 10000,
  '/Weather/Current/ValidWeatherData.weatherType': 1,
  '/Weather/Current/ValidWeatherData.temp': 301.55,
  '/Outdoor/Sunrise/Today': new Date(2026, 11, 21, 7, 9).getTime(),
  '/Outdoor/Sunset/Today': new Date(2026, 11, 21, 19, 7).getTime(),
  '/Activity/TrainingLab/StressBalance': BODY == 'none' ? null : { value: +BODY },
  '/Activity/History/Total/0/Duration': 3 * H + 36 * 60, '/Activity/History/Total/-1/Duration': 6 * H,
  '/Activity/History/Total/-2/Duration': 1.5 * H, '/Activity/History/Total/-3/Duration': 4 * H,
  '/Activity/History/Top1/0/Duration': 2 * H + 16 * 60, '/Activity/History/Top1/-1/Duration': 3 * H,
  '/Activity/History/Top1/-2/Duration': 1 * H, '/Activity/History/Top1/-3/Duration': 2 * H,
  '/Activity/History/CurrentWeek/0/Duration': 1 * H + 20 * 60
};
for (var i = 0; i < 12; i++) DATA['/Weather/Future/' + i + '.temp'] = 296.15 + 8 * Math.sin(i / 3);
var styles = {};
function setStyle(sel, prop, val) {
  String(sel).split(',').forEach(function (s) { s = s.trim(); (styles[s] = styles[s] || {})[prop] = val; });
}
function formatValue(t, f) {
  var d = new Date(t), p = function (n) { return (n < 10 ? '0' : '') + n; };
  if (f == 'time HHmm') return p(d.getHours()) + p(d.getMinutes());
  if (f == 'Temperature_Fourdigits') return (t - 273.15).toFixed(1);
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
var code = attr('onLoad') + '\n' + attr('onActivate') + '\n';
code = code.split('{SETTING_TIME_24H}').join(H24).split('{APP_UNIT_TEMPERATURE_METRIC}').join('1');
new Function('setStyle', 'formatValue', '$', 'control', 'setText', 'getValue', code)(setStyle, formatValue, $, noop, noop, noop);
process.stdout.write(JSON.stringify({ styles: styles }, null, 1));
