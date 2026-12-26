    var H24 = {SETTING_TIME_24H};
    var H = 0, M = 0;
    function show(id, on) { setStyle(id, 'visibility', on ? 'VISIBLE' : 'HIDDEN'); }
    function cell(id, w, n) {
      if (n >= 0) setStyle(id, 'left', (-w * n) + 'px');
      show(id, n >= 0);
    }
    function onTime(t) {
      var s = formatValue(t, 'time HHmm'), h = +s.substr(0, 2);
      H = h;
      M = +s.substr(2, 2);
      if (!H24) h = (h % 12) || 12;
      cell('#aH', [[AW]], h < 10 && !H24 ? -1 : Math.floor(h / 10));
      cell('#ah', [[AW]], h % 10);
      cell('#aM', [[AW]], Math.floor(M / 10));
      cell('#am', [[AW]], M % 10);
      more();
    }
    // a new spot each minute, so that no pixel stays lit
    function move() {
      var angle = 2 * Math.PI * Math.random();
      setStyle('#aodcontent', 'left', Math.round([[AOD_MOVE]] * Math.cos(angle)) + 'px');
      setStyle('#aodcontent', 'top', Math.round([[AOD_MOVE]] * Math.sin(angle)) + 'px');
    }
