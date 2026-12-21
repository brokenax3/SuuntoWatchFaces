"""Writes ../wf.html: the script (JS below) and every window at its exact pixel position. Run it after changing the
layout here or the sizes in make-images.py, then run check-face.py.

  python build-wf.py"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FIG = (93, 72, 280, 196)        # figure window x, y, w, h
BIG_W, BIG_H, COL_W = 46, 72, 18
SML_W, SML_H = 11, 20
STAR = (390, 146, 44)           # pole star x, y, size
TIME_Y = 290
NAME_Y, DATE_Y, STEP_Y = 270, 370, 394
BODY_Y = 192
NAME_N, DATE_N, STEP_N, BODY_N = 11, 15, 15, 7
BLANK_SML = 37                  # ' ' in the small font (cell index)
# background stars: (x, y, size cell 0 small / 1 medium), clear of the figure, the text and the round edge
DOTS = [(52, 180, 1), (40, 246, 0), (66, 312, 0), (104, 360, 1), (138, 44, 0), (196, 30, 1), (288, 34, 0),
        (352, 54, 1), (418, 236, 0), (404, 300, 1), (364, 352, 0), (336, 412, 0), (116, 412, 1), (74, 130, 0),
        (414, 120, 0), (24, 214, 0)]

HEAD = '''<!-- WATCH FACE : CONSTELLATION
     A star-chart face for the Race S (466 x 466). The figure is the zodiac constellation of the current dates
     (Capricornus from 22 Dec to 19 Jan, Aquarius from 20 Jan, and so on), drawn from real star positions, north up.
     Your steps light it: it starts dim, and a dimming cover slides off from the west (left) edge as your steps
     reach the daily target, so at 100 % the whole figure shines.

       top        status icons, a few background stars
       middle     the constellation (280 x 196), its name under it, the pole star on the right: the brighter it is,
                  the higher your body resources, with the value under it
       bottom     the time in thin digits, the date and temperature, then steps / step target

     Images (all white alpha2bit, made by mockup/make-images.py, positions here written by mockup/build-wf.py):
       fig00-q.png .. fig11-q.png  one figure each, 280 x 196: Aqr Psc Ari Tau Gem Cnc Leo Vir Lib Sco Sgr Cap.
                                   Only the current one is visible; the others stay hidden.
       cov-q.png    280 x 196 black (class c-black) at alpha level 2 of 3: over the figure it leaves a third of its
                    light. Its left offset is 0 (all dim) to 280 px (slid off: all bright).
       big-q.png    time digits 0-9 + blank, cells 46 x 72     col-q.png  the colon, 18 x 72
       sml-q.png    small font, cells 11 x 20: 0-9, A-Z, then : space - degree % / , .
       pole-q.png   the pole star, 5 cells of 44 x 44 (body resources 0-19 / 20-39 / 40-59 / 60-79 / 80-100 %)
       dot-q.png    background star, 2 cells of 8 x 8

     Rules from DotMatrix and the Pip-Boy face (docs/crashes-and-pitfalls.md): exact px positions, every offset set
     from JavaScript, plain JS only (substr, Math, formatValue; no regex, bitwise operators or toString(16)), setStyle
     only when a value changes (sty), no full-screen images (they made a face laggy), and little work per wake:
     placeholders are written on the first wake only. -->
<uiView id="wf" class="t-base css-cc" style="performance:high;postpone-rendering:true;"
  onLoad="
    var now = 0;
    var started = 0;
    var BL = 37;
    var DAYS = { Mon: 'MON', Tue: 'TUE', Wed: 'WED', Thu: 'THU', Fri: 'FRI', Sat: 'SAT', Sun: 'SUN' };
    var MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    var LET = {
      A: 10, B: 11, C: 12, D: 13, E: 14, F: 15, G: 16, H: 17, I: 18, J: 19, K: 20, L: 21, M: 22,
      N: 23, O: 24, P: 25, Q: 26, R: 27, S: 28, T: 29, U: 30, V: 31, W: 32, X: 33, Y: 34, Z: 35
    };
    // symbols: ~ is the degree sign
    var CH = { ':': 36, ' ': 37, '-': 38, '~': 39, '%': 40, '/': 41, ',': 42, '.': 43 };
    function cell(ch) {
      if (ch >= '0' && ch <= '9') return +ch;
      if (LET[ch] != null) return LET[ch];
      if (CH[ch] != null) return CH[ch];
      return BL;
    }

    var ST = {};
    function sty(id, prop, val) {
      var k = id + ' ' + prop;
      if (ST[k] == val) return;
      ST[k] = val;
      setStyle(id, prop, val);
    }
    // text s, centred in windows pre0 .. pre(n-1) of the small font (cells 11 px wide)
    function txt(pre, n, s) {
      var pad = Math.floor((n - s.length) / 2), i, j;
      if (pad < 0) pad = 0;
      for (i = 0; i < n; i++) {
        j = i - pad;
        sty('#' + pre + i, 'left', (-11 * (j >= 0 && j < s.length ? cell(s.substr(j, 1)) : BL)) + 'px');
      }
    }
    function raw(v) {
      return (v && v.value != null) ? v.value : v;
    }
    function bad(x) {
      if (x == null) return true;
      x = +x;
      return x != x;
    }
    // 6420 -> 6,420
    function grp(n) {
      var s = '' + n;
      if (s.length > 3) s = s.substr(0, s.length - 3) + ',' + s.substr(s.length - 3);
      return s;
    }

    // ---------- TIME ----------
    function setTime() {
      var hhmm, H;
      if (!now) return;
      hhmm = formatValue(now, 'time HHmm');
      H = +hhmm.substr(0, 2);
      if (!{SETTING_TIME_24H}) H = (H % 12) || 12;
      sty('#H', 'left', (-46 * (H < 10 && !{SETTING_TIME_24H} ? 10 : Math.floor(H / 10))) + 'px');
      sty('#h', 'left', (-46 * (H % 10)) + 'px');
      sty('#M', 'left', (-46 * +hhmm.substr(2, 1)) + 'px');
      sty('#m', 'left', (-46 * +hhmm.substr(3, 1)) + 'px');
      sty('#H', 'visibility', 'VISIBLE');
      sty('#h', 'visibility', 'VISIBLE');
      sty('#M', 'visibility', 'VISIBLE');
      sty('#m', 'visibility', 'VISIBLE');
    }

    // ---------- DATE + TEMPERATURE: MON 22 DEC  28~ ----------
    var dateTxt = '', tempTxt = '--';
    function showDate() {
      txt('d', 15, dateTxt + '  ' + tempTxt);
    }
    // whole degrees in the user's unit, as text ('' if no value)
    function deg(x) {
      var s, o = '', i, ch;
      if (bad(x)) return '';
      s = '' + formatValue(x, 'Temperature_Fourdigits');
      for (i = 0; i < s.length; i++) {
        ch = s.substr(i, 1);
        if (ch == '.' || ch == ',') break;
        if ((ch >= '0' && ch <= '9') || ch == '-') o = o + ch;
      }
      return o;
    }
    function onTemp(v) {
      var d = deg(raw(v));
      tempTxt = d == '' ? '--' : d + '~';
      showDate();
    }

    // ---------- THE CONSTELLATION OF THE DATES ----------
    // Sun-sign dates: the sign in month m starts on day START[m - 1]; before it, the previous one runs.
    // Images fig00 .. fig11 are in the order of the signs that start in January .. December.
    var START = [20, 19, 21, 20, 21, 21, 23, 23, 23, 23, 22, 22];
    var NAME = ['AQUARIUS', 'PISCES', 'ARIES', 'TAURUS', 'GEMINI', 'CANCER', 'LEO', 'VIRGO', 'LIBRA', 'SCORPIUS',
      'SAGITTARIUS', 'CAPRICORNUS'];
    var sign = -1, dateKey = '';
    function setSky() {
      var w, dd, mm, key, n, i;
      if (!now) return;
      w = formatValue(now, 'time ddd');
      dd = formatValue(now, 'time dd');
      mm = formatValue(now, 'time MM');
      key = w + dd + mm;
      if (key == dateKey) return;
      dateKey = key;
      dateTxt = (DAYS[w] || w.substr(0, 3)) + ' ' + dd + ' ' + MON[+mm - 1];
      showDate();
      n = +mm - 1;
      if (+dd < START[n]) n = (n + 11) % 12;
      if (n == sign) return;
      for (i = 0; i < 12; i++) sty('#f' + i, 'visibility', i == n ? 'VISIBLE' : 'HIDDEN');
      sign = n;
      txt('n', 11, NAME[n]);
    }

    // ---------- STEPS: light the figure from west to east ----------
    var STEPS = 0, GOAL = 0;
    function showSteps() {
      var p = 0;
      if (GOAL > 0) p = STEPS / GOAL;
      if (p > 1) p = 1;
      sty('#cov', 'left', Math.round(p * 280) + 'px');   // 0 = all dim, 280 = slid off, all bright
      txt('s', 15, grp(STEPS) + (GOAL > 0 ? ' / ' + grp(GOAL) : ''));
    }
    function onSteps(v) {
      var n = Math.floor(+raw(v));
      if (!(n > 0)) n = 0;
      if (n > 99999) n = 99999;
      STEPS = n;
      showSteps();
    }
    function onGoal(v) {
      var g = Math.floor(+raw(v));
      GOAL = g > 0 && g < 100000 ? g : 0;
      showSteps();
    }

    // ---------- BODY RESOURCES: the pole star ----------
    // As the Pip-Boy face reads them: /Activity/TrainingLab/StressBalance (0-1 or 0-100), with /Hrv/RecoveryData's
    // recovery as a fallback.
    var RES = null, RES_HRV = null;
    function pct(v) {
      if (bad(v) || +v < 0) return null;
      v = +v;
      if (v <= 1) v = v * 100;
      if (v > 100) return null;
      return Math.round(v);
    }
    function showRes() {
      var p = RES != null ? RES : RES_HRV, lv = 0;
      if (p != null) lv = Math.floor(p / 20);
      if (lv > 4) lv = 4;
      sty('#pole', 'left', (-44 * lv) + 'px');
      txt('b', 7, 'BODY ' + (p == null ? '--' : p));
    }
    function onRes(v) {
      RES = pct(raw(v));
      showRes();
    }
    function onRec(v) {
      if (v && v.data) v = v.data.recovery;
      else if (v && v.recovery != null) v = v.recovery;
      RES_HRV = pct(v);
      showRes();
    }

    function onTime(t) {
      now = t;
      setTime();
      setSky();
    }
  "
  onActivate="
    if (!started) {
      started = 1;
      DOTS_JS
      sty('#cov', 'left', '0px');
      showRes();
      showSteps();
      showDate();
    }
    // time and date first, so a failing request can't blank them
    $.get('/Dev/Time/LocalTime/Min', onTime);
    $.subscribe('/Dev/Time/LocalTime/Min', onTime);
    $.get('/Activity/ActivityMonitor/StepsCount', onSteps);
    $.subscribe('/Activity/ActivityMonitor/StepsCount', onSteps);
    $.get('/Settings/User/Target/Steps', onGoal);
    $.subscribe('/Settings/User/Target/Steps', onGoal);
    $.get('/Weather/Current/ValidWeatherData.temp', onTemp);
    $.subscribe('/Weather/Current/ValidWeatherData.temp', onTemp);
    $.get('/Activity/TrainingLab/StressBalance', onRes);
    $.subscribe('/Activity/TrainingLab/StressBalance', onRes);
    $.get('/Hrv/RecoveryData', onRec);
    $.subscribe('/Hrv/RecoveryData', onRec);
  "
  onDeactivate="
    setStyle('#H, #h, #M, #m', 'visibility', 'HIDDEN');
    ST['#H visibility'] = ST['#h visibility'] = ST['#M visibility'] = ST['#m visibility'] = '';
  ">

  <!-- import helper scripts and onActivate/onDeactivate -->
  <import src="#c-helper" />

  <div style="left:0px; top:0px; width:466px; height:466px; background-color:#000000;"></div>
'''

TAIL = '''
  <!-- STATUS-ICONS: SYNC, CHARGING, STORM ALARM & DND -->
  <:statusIcons style="#positionStyle{top:20px;left:218px;}" />

  <!-- CIRCULAR SCREEN MASK -->
  <img src="fullscreen-mask.png" id="circ-mask" class="c-black" style="visibility:hidden;" />
</uiView>
'''


def win(x, y, w, h, iid, cls, src, left=0, extra=''):
    return ('  <div style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;"><img id="%s" class="%s" src="%s" '
            'style="left:%dpx;%s" /></div>\n' % (x, y, w, h, iid, cls, src, left, extra))


def row(pre, n, x0, y, cls):
    return ''.join(win(x0 + i * SML_W, y, SML_W, SML_H, '%s%d' % (pre, i), cls, 'sml-q.png', -SML_W * BLANK_SML)
                   for i in range(n))


def main():
    body = []
    body.append('\n  <!-- BACKGROUND STARS: 8 x 8 windows onto dot-q.png (small / medium), dim -->\n')
    for i, (x, y, s) in enumerate(DOTS):
        body.append(win(x, y, 8, 8, 'g%d' % i, 'c-grey', 'dot-q.png', -8 * s))
    dots_js = ' '.join("sty('#g%d', 'left', '%dpx');" % (i, -8 * s) for i, (x, y, s) in enumerate(DOTS))

    x, y, w, h = FIG
    body.append('\n  <!-- CONSTELLATION: one figure per zodiac sign, only the current one visible, then the dimming cover\n'
                '       (c-black at 2/3) that slides right off the figure as the steps add up -->\n')
    body.append('  <div style="left:%dpx; top:%dpx; width:%dpx; height:%dpx;">\n' % (x, y, w, h))
    for i in range(12):
        body.append('    <img id="f%d" class="t-color" src="fig%02d-q.png" style="left:0px; visibility:hidden;" />\n' % (i, i))
    body.append('    <img id="cov" class="c-black" src="cov-q.png" style="left:0px;" />\n  </div>\n')

    body.append('\n  <!-- NAME of the constellation, dim, centred under it -->\n')
    body.append(row('n', NAME_N, 233 - NAME_N * SML_W // 2, NAME_Y, 'c-grey'))

    sx, sy, ss = STAR
    body.append('\n  <!-- POLE STAR: body resources, 5 levels, and the value under it -->\n')
    body.append(win(sx, sy, ss, ss, 'pole', 't-base', 'pole-q.png'))
    body.append(row('b', BODY_N, sx + ss // 2 - BODY_N * SML_W // 2, BODY_Y, 'c-grey'))

    tw = 4 * BIG_W + COL_W
    tx = 233 - tw // 2
    body.append('\n  <!-- TIME: thin digits, 46 x 72 windows onto big-q.png (cell 10 = blank), hidden until the first update -->\n')
    body.append(win(tx, TIME_Y, BIG_W, BIG_H, 'H', 't-base', 'big-q.png', 0, ' visibility:hidden;'))
    body.append(win(tx + BIG_W, TIME_Y, BIG_W, BIG_H, 'h', 't-base', 'big-q.png', 0, ' visibility:hidden;'))
    body.append(win(tx + 2 * BIG_W, TIME_Y, COL_W, BIG_H, 'col', 't-color', 'col-q.png'))
    body.append(win(tx + 2 * BIG_W + COL_W, TIME_Y, BIG_W, BIG_H, 'M', 't-base', 'big-q.png', 0, ' visibility:hidden;'))
    body.append(win(tx + 3 * BIG_W + COL_W, TIME_Y, BIG_W, BIG_H, 'm', 't-base', 'big-q.png', 0, ' visibility:hidden;'))

    body.append('\n  <!-- DATE and TEMPERATURE, light grey -->\n')
    body.append(row('d', DATE_N, 233 - DATE_N * SML_W // 2, DATE_Y, 'c-lightgrey'))
    body.append('\n  <!-- STEPS / TARGET, theme colour -->\n')
    body.append(row('s', STEP_N, 233 - STEP_N * SML_W // 2, STEP_Y, 't-color'))

    html = HEAD.replace('DOTS_JS', dots_js + "\n      sty('#col', 'left', '0px');") + ''.join(body) + TAIL
    open(os.path.join(ROOT, 'wf.html'), 'w', encoding='utf8').write(html)
    print('wrote wf.html')


if __name__ == '__main__':
    main()
