    // ---------- shared by the five faces (kit/common.js) ----------
    var DAYS = { Mon: 'MON', Tue: 'TUE', Wed: 'WED', Thu: 'THU', Fri: 'FRI', Sat: 'SAT', Sun: 'SUN' };
    var MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    var H24 = {SETTING_TIME_24H};
    var ST = {};
    function sty(id, prop, val) {
      var k = id + ' ' + prop;
      if (ST[k] == val) return;
      ST[k] = val;
      setStyle(id, prop, val);
    }
    function show(id, on) { sty(id, 'visibility', on ? 'VISIBLE' : 'HIDDEN'); }
    function put(id, x, y) {
      sty(id, 'left', Math.round(x) + 'px');
      sty(id, 'top', Math.round(y) + 'px');
    }
    // cell n of a strip of cells w wide; -1 for none
    function cell(id, w, n) {
      if (n >= 0) sty(id, 'left', (-w * n) + 'px');
      show(id, n >= 0);
    }
    // text s in windows pre0 .. pre(n-1), centred on mid by sliding the line's box
    var CELL = {};
    function makeCells(all) {
      var i;
      for (i = 0; i < all.length; i++) CELL[all.substr(i, 1)] = i;
    }
    makeCells('[[CHARS]]');
    function txt(pre, n, s, mid) {
      var i, c;
      for (i = 0; i < n; i++) {
        c = i < s.length ? CELL[s.substr(i, 1)] : null;
        cell('#' + pre + i, [[TW]], c == null ? -1 : c);
      }
      sty('#' + pre + 'box', 'left', Math.round(mid - s.length * [[TW]] / 2) + 'px');
    }
    function thousands(n) {
      var s = '' + n;
      return n > 999 ? s.substr(0, s.length - 3) + ',' + s.substr(s.length - 3) : s;
    }
    // ---------- a short animation: frame(0) .. frame(n), the last one being the face at rest ----------
    var animT = null, animF = 0, animN = 0, animMs = 0;
    function animStop() {
      if (animT != null) clearTimeout(animT);
      animT = null;
    }
    function animEnd() {
      animStop();
      animF = animN;
      frame(animF);
    }
    function animTick() {
      animT = null;
      animF = animF + 1;
      frame(animF);
      if (animF < animN) animT = setTimeout(animTick, animMs);
    }
    function animGo(n, ms) {
      animN = n;
      animMs = ms;
      if (typeof setTimeout != 'function' || typeof clearTimeout != 'function') { animF = n; frame(n); return; }
      animStop();
      animF = 0;
      frame(0);
      animT = setTimeout(animTick, ms);
    }
    // ---------- readings ----------
    // H 0 to 23, M; HD, hd, MD, md the digits to show, HD -1 when there is none (9:41 in 12-hour time)
    var H = -1, M = -1, HD = -1, hd = 0, MD = 0, md = 0, dateKey = '', DAY = '', DD = '', MON = '';
    function onTime(t) {
      var s, h, w;
      if (!t) return;
      s = formatValue(t, 'time HHmm');
      h = +s.substr(0, 2);
      M = +s.substr(2, 2);
      H = h;
      if (!H24) h = (h % 12) || 12;
      HD = Math.floor(h / 10);
      if (HD == 0 && !H24) HD = -1;
      hd = h % 10;
      MD = Math.floor(M / 10);
      md = M % 10;
      w = formatValue(t, 'time ddd');
      DD = '' + +formatValue(t, 'time dd');
      DAY = DAYS[w] || '';
      MON = MONTHS[+formatValue(t, 'time MM') - 1];
      setTime();
      if (dateKey != DAY + DD + MON) {
        dateKey = DAY + DD + MON;
        setDate();
      }
    }
    var STEPS = -1;
    function onSteps(v) {
      var n = Math.floor(+((v && v.value != null) ? v.value : v));
      if (!(n > 0)) n = 0;
      if (n > 99999) n = 99999;
      if (n == STEPS) return;
      STEPS = n;
      setSteps();
    }
    // ---------- this face ----------
