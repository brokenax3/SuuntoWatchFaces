import Toybox.ActivityMonitor;
import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;
import Toybox.Weather;

// Dot Matrix for the vivoactive 5 (390 x 390 AMOLED), ported from the Suunto Race S face in DotMatrix/.
//
// All positions below are the Suunto face's pixel positions on its 466 x 466 screen (from wf.html and
// make-digits.ps1). They are scaled to this watch's screen at draw time, so the layout matches the Suunto one.
// Suunto draws everything from pre-rendered PNG strips because its canvas is limited; Connect IQ draws the dots
// directly with fillCircle, so the font lives in Glyphs.mc and there are no images.
class DotMatrixView extends WatchUi.WatchFace {

    // Colours. The Suunto classes are t-base (white), t-color (theme colour), c-lightgrey and c-grey.
    const WHITE = 0xFFFFFF;
    const LIGHTGREY = 0xAAAAAA;
    const GREY = 0x6E6E6E;
    const FAINT = 0x262626;    // unlit chart dots (22% opacity in bars-q.png)
    const AOD_GREY = 0x9A9A9A; // always-on time, as in wf-lowp-q.html

    const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
    const DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
    const PAGES = ["ALL", "TOP", "RUN"];

    // Font sizes in Suunto pixels: dot pitch, dot diameter, first dot centre inside a cell, cell advance.
    const BIG_PITCH = 15.5;  const BIG_DOT = 12.0;  const BIG_OFF = 8.0;
    const SM_PITCH = 6.2;    const SM_DOT = 4.8;    const SM_OFF_X = 4.1;  const SM_OFF_Y = 3.9;
    const XS_PITCH = 4.6;    const XS_DOT = 3.2;    const XS_OFF_X = 2.3;  const XS_OFF_Y = 2.2;  const XS_ADV = 27;
    const BAR_PITCH = 11.5;  const BAR_DOT = 8.6;   const BAR_OFF_X = 5.75; const BAR_OFF_Y = 6.0;

    // Window positions from wf.html
    const TIME_X = [39, 132, 256, 349];
    const TIME_Y = 181;
    const COLON_X = 233;     // colon image left 225 + dot centre 8
    const DATE_X = [73, 110, 147, 198, 235, 285, 323, 360];
    const DATE_Y = 122;
    const TOP_Y = 80;
    const CHART_X = 114;     // bar k starts at 114 + 64 * k, each bar is two 23 px windows
    const CHART_Y = 302;
    const CAPTION_Y = 370;
    const STATUS_Y = 425;

    // Always-on: small dots that move to one of 4 positions each minute. The positions are 6 px apart and the
    // dots are about 4 px across, so no pixel is lit two minutes in a row (Garmin's limit is 3 minutes), and the
    // time lights well under the 10% pixel limit.
    const AOD_RADIUS = 2;
    const AOD_SHIFT = [[0, 0], [6, 0], [6, 6], [0, 6]];

    var mScale as Float = 1.0;
    var mAccent as Number = 0xFF7A00;
    var mPage as Number = 0;
    var mSleeping as Boolean = false;
    var mTraining as Training;

    // Cached awake face. The watch calls onUpdate every second for about 10 s after a wrist raise, but nothing on
    // the face changes within a minute unless the steps, chart page or status do. So the dots are drawn into this
    // bitmap only when mKey changes, and every other onUpdate just copies it to the screen.
    // 390 x 390 at 16 bits is about 300 KB of the 2 MB graphics pool; it is released while the watch sleeps.
    hidden var mBufferRef = null;      // Graphics.BufferedBitmapReference
    hidden var mBuffer = null;         // the BufferedBitmap, held while awake so the pool keeps it
    hidden var mKey as String? = null; // what the buffer shows

    function initialize() {
        WatchFace.initialize();
        mTraining = new Training();
        loadSettings();
    }

    function loadSettings() as Void {
        var c = Application.Properties.getValue("AccentColor");
        if (c instanceof Number) {
            mAccent = c;
        }
        mKey = null;
    }

    function onLayout(dc as Graphics.Dc) as Void {
        mScale = dc.getWidth() / 466.0;
    }

    function onEnterSleep() as Void {
        mSleeping = true;
        releaseBuffer();
        WatchUi.requestUpdate();
    }

    function onExitSleep() as Void {
        mSleeping = false;
        WatchUi.requestUpdate();
    }

    function onHide() as Void {
        releaseBuffer();
    }

    // Press and hold (WatchFaceDelegate.onPress) cycles ALL -> TOP -> RUN, like tapping the chart on Suunto.
    function nextPage() as Void {
        mPage = (mPage + 1) % 3;
        WatchUi.requestUpdate();
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        var settings = System.getDeviceSettings();
        if (mSleeping && (settings has :requiresBurnInProtection) && settings.requiresBurnInProtection) {
            clearScreen(dc);
            drawAlwaysOn(dc, settings);
            return;
        }

        mTraining.refresh(false);
        var key = contentKey(settings);
        var buffer = getBuffer(dc);
        if (buffer == null) {
            // No room in the graphics pool: draw straight to the screen, as before.
            drawFace(dc, settings);
            return;
        }
        if (mKey == null || !key.equals(mKey)) {
            drawFace(buffer.getDc(), settings);
            mKey = key;
        }
        dc.drawBitmap(0, 0, buffer);
    }

    // Everything the awake face shows, except the weather. Weather is read when the face is redrawn, which happens
    // at least once a minute, so a new forecast shows within a minute without being read every second.
    hidden function contentKey(settings as System.DeviceSettings) as String {
        var clock = System.getClockTime();
        var steps = 0;
        var info = ActivityMonitor.getInfo();
        if (info != null && info.steps != null) {
            steps = info.steps as Number;
        }
        var stats = System.getSystemStats();
        var charging = (stats has :charging) && stats.charging;
        var dnd = (settings has :doNotDisturb) && settings.doNotDisturb;
        return clock.hour.toString() + ":" + clock.min.toString() + "|" + steps.toString() + "|" + mPage + "|" + mAccent + "|" + charging
            + "|" + dnd + "|" + settings.is24Hour + "|" + mTraining.version;
    }

    hidden function getBuffer(dc as Graphics.Dc) {
        if (mBuffer != null) {
            return mBuffer;
        }
        if (mBufferRef == null) {
            if (!(Graphics has :createBufferedBitmap)) {
                return null;
            }
            mBufferRef = Graphics.createBufferedBitmap({ :width => dc.getWidth(), :height => dc.getHeight() });
        }
        mBuffer = mBufferRef.get();
        mKey = null;   // a new or reloaded bitmap holds nothing yet
        return mBuffer;
    }

    hidden function releaseBuffer() as Void {
        mBuffer = null;
        mBufferRef = null;
        mKey = null;
    }

    hidden function clearScreen(dc as Graphics.Dc) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        if (dc has :setAntiAlias) {
            dc.setAntiAlias(true);
        }
    }

    hidden function drawFace(dc as Graphics.Dc, settings as System.DeviceSettings) as Void {
        clearScreen(dc);
        drawTopRow(dc);
        drawDate(dc);
        drawTime(dc, settings);
        drawChart(dc);
        drawStatus(dc, settings);
    }

    // ---------- drawing helpers (all coordinates in Suunto 466 px space) ----------

    hidden function glyph(dc as Graphics.Dc, rows as Array<Number>, cols as Number,
            x as Float, y as Float, pitch as Float, d as Float) as Void {
        var r = d * mScale / 2.0;
        var top = 1 << (cols - 1);
        for (var row = 0; row < 7; row++) {
            var v = rows[row];
            if (v == 0) {
                continue;
            }
            var bit = top;
            for (var col = 0; col < cols; col++) {
                if ((v & bit) != 0) {
                    dc.fillCircle((x + col * pitch) * mScale, (y + row * pitch) * mScale, r);
                }
                bit = bit >> 1;
            }
        }
    }

    // A string in the small caption font (xs-q.png): one 27 px cell per character from left.
    hidden function xsText(dc as Graphics.Dc, s as String, left as Number, top as Number) as Void {
        var chars = s.toCharArray();
        for (var i = 0; i < chars.size(); i++) {
            var rows = Glyphs.rowsFor(chars[i]);
            if (rows != null) {
                glyph(dc, rows, 5, left + i * XS_ADV + XS_OFF_X, top + XS_OFF_Y, XS_PITCH, XS_DOT);
            }
        }
    }

    // ---------- top row: weather icon + temperature, walking figure + steps ----------

    hidden function drawTopRow(dc as Graphics.Dc) as Void {
        var icon = 9;
        var temp = "--";
        if ((Toybox has :Weather) && (Weather has :getCurrentConditions)) {
            var cond = Weather.getCurrentConditions();
            if (cond != null) {
                var c = cond.condition as Number?;
                if (c != null && c >= 0 && c < Glyphs.WEATHER_FOR_CONDITION.size()) {
                    icon = Glyphs.WEATHER_FOR_CONDITION[c] as Number;
                }
                if (cond.temperature != null) {
                    temp = tempText(cond.temperature as Numeric);
                }
            }
        }
        dc.setColor(mAccent, Graphics.COLOR_TRANSPARENT);
        glyph(dc, Glyphs.WEATHER[icon] as Array<Number>, 7, 65 + 2.2, TOP_Y + 2.2, XS_PITCH, XS_DOT);
        dc.setColor(WHITE, Graphics.COLOR_TRANSPARENT);
        xsText(dc, temp, 102, TOP_Y);

        var steps = 0;
        var info = ActivityMonitor.getInfo();
        if (info != null && info.steps != null) {
            steps = info.steps as Number;
        }
        if (steps > 99999) {
            steps = 99999;
        }
        dc.setColor(mAccent, Graphics.COLOR_TRANSPARENT);
        xsText(dc, "#", 241, TOP_Y);
        dc.setColor(WHITE, Graphics.COLOR_TRANSPARENT);
        xsText(dc, steps.toString(), 270, TOP_Y);
    }

    // Garmin gives Celsius; convert when the watch is set to statute units. Decimals are dropped, as on Suunto.
    hidden function tempText(celsius as Numeric) as String {
        var unit = "C";
        var v = celsius.toFloat();
        if (System.getDeviceSettings().temperatureUnits == System.UNIT_STATUTE) {
            unit = "F";
            v = v * 9.0 / 5.0 + 32.0;
        }
        var n = Math.round(v).toNumber();
        if (n < -99) {
            n = -99;
        } else if (n > 999) {
            n = 999;
        }
        return n.toString() + "*" + unit;
    }

    // ---------- date: WED 16 DEC, weekday in the accent colour ----------

    hidden function drawDate(dc as Graphics.Dc) as Void {
        var info = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var day = info.day as Number;
        var text = (DAYS[(info.day_of_week as Number) - 1] as String)
            + (day < 10 ? "0" : "") + day.toString()
            + (MONTHS[(info.month as Number) - 1] as String);
        var chars = text.toCharArray();
        for (var i = 0; i < 8; i++) {
            dc.setColor(i < 3 ? mAccent : LIGHTGREY, Graphics.COLOR_TRANSPARENT);
            var rows = Glyphs.rowsFor(chars[i]);
            if (rows != null) {
                glyph(dc, rows, 5, DATE_X[i] + SM_OFF_X, DATE_Y + SM_OFF_Y, SM_PITCH, SM_DOT);
            }
        }
    }

    // ---------- time: 25 x 7 big dots, colon in the accent colour ----------

    hidden function timeDigits(settings as System.DeviceSettings) as Array<Number> {
        var clock = System.getClockTime();
        var h = clock.hour;
        if (!settings.is24Hour) {
            h = h % 12;
            if (h == 0) {
                h = 12;
            }
        }
        // -1 = no leading zero on a 12-hour clock
        var h1 = h / 10;
        if (h1 == 0 && !settings.is24Hour) {
            h1 = -1;
        }
        return [h1, h % 10, clock.min / 10, clock.min % 10];
    }

    hidden function drawTime(dc as Graphics.Dc, settings as System.DeviceSettings) as Void {
        var d = timeDigits(settings);
        dc.setColor(WHITE, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < 4; i++) {
            if (d[i] >= 0) {
                glyph(dc, Glyphs.DIGITS[d[i]] as Array<Number>, 5,
                    TIME_X[i] + BIG_OFF, TIME_Y + BIG_OFF, BIG_PITCH, BIG_DOT);
            }
        }
        dc.setColor(mAccent, Graphics.COLOR_TRANSPARENT);
        var r = BIG_DOT * mScale / 2.0;
        dc.fillCircle(COLON_X * mScale, (TIME_Y + BIG_OFF + 2 * BIG_PITCH) * mScale, r);
        dc.fillCircle(COLON_X * mScale, (TIME_Y + BIG_OFF + 4 * BIG_PITCH) * mScale, r);
    }

    // ---------- training chart: 4 weeks, this week on the right ----------

    hidden function level(v as Number, mx as Number) as Number {
        if (v <= 0) {
            return 0;
        }
        var l = Math.round(v.toFloat() / mx * 5).toNumber();
        return l < 1 ? 1 : (l > 5 ? 5 : l);
    }

    hidden function drawChart(dc as Graphics.Dc) as Void {
        var t = mTraining;
        var mx = 3600;   // the scale never goes below 1 hour
        for (var j = 0; j < 4; j++) {
            if (t.total[j] > mx) {
                mx = t.total[j];
            }
        }
        var r = BAR_DOT * mScale / 2.0;
        for (var k = 0; k < 4; k++) {
            var w = 3 - k;
            // ALL: total in the accent colour. TOP / RUN: total in grey, that part in the accent colour.
            var lit = level(mPage == 0 ? t.total[w] : (mPage == 1 ? t.top[w] : t.run[w]), mx);
            var grey = (mPage == 0) ? 0 : level(t.total[w], mx);
            var left = CHART_X + 64 * k;
            for (var col = 0; col < 4; col++) {
                var x = left + BAR_OFF_X + (col < 2 ? col * BAR_PITCH : 23 + (col - 2) * BAR_PITCH);
                for (var row = 0; row < 5; row++) {
                    var fromBottom = 5 - row;
                    var colour = (fromBottom <= lit) ? mAccent : ((fromBottom <= grey) ? GREY : FAINT);
                    dc.setColor(colour, Graphics.COLOR_TRANSPARENT);
                    dc.fillCircle(x * mScale, (CHART_Y + BAR_OFF_Y + row * BAR_PITCH) * mScale, r);
                }
            }
        }

        // Caption: page name (accent) on the left, this week's time (light grey) right-aligned, e.g. ALL 3H36
        var sec = (mPage == 0) ? t.total[0] : (mPage == 1 ? t.top[0] : t.run[0]);
        var m = sec / 60;
        var h = m / 60;
        if (h > 99) {
            h = 99;
        }
        m = m % 60;
        var value = h.toString() + "H" + (m < 10 ? "0" : "") + m.toString();
        dc.setColor(mAccent, Graphics.COLOR_TRANSPARENT);
        xsText(dc, PAGES[mPage] as String, 110, CAPTION_Y);
        dc.setColor(LIGHTGREY, Graphics.COLOR_TRANSPARENT);
        xsText(dc, value, 225 + (5 - value.length()) * XS_ADV, CAPTION_Y);
    }

    // ---------- status icons: charging and do not disturb, centred under the chart ----------

    hidden function drawStatus(dc as Graphics.Dc, settings as System.DeviceSettings) as Void {
        var icons = [];
        var stats = System.getSystemStats();
        if ((stats has :charging) && stats.charging) {
            icons.add(Glyphs.BOLT);
        }
        if ((settings has :doNotDisturb) && settings.doNotDisturb) {
            icons.add(Glyphs.MOON);
        }
        if (icons.size() == 0) {
            return;
        }
        dc.setColor(LIGHTGREY, Graphics.COLOR_TRANSPARENT);
        var left = 233 - (icons.size() * XS_ADV - 4) / 2;
        for (var i = 0; i < icons.size(); i++) {
            glyph(dc, icons[i] as Array<Number>, 5, left + i * XS_ADV + XS_OFF_X, STATUS_Y + XS_OFF_Y, XS_PITCH, XS_DOT);
        }
    }

    // ---------- always-on: the dot time in grey, small dots, moved every minute ----------

    hidden function drawAlwaysOn(dc as Graphics.Dc, settings as System.DeviceSettings) as Void {
        var clock = System.getClockTime();
        var shift = AOD_SHIFT[clock.min % 4] as Array<Number>;
        var dx = shift[0];
        var dy = shift[1];
        var d = timeDigits(settings);
        dc.setColor(AOD_GREY, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < 4; i++) {
            if (d[i] < 0) {
                continue;
            }
            var rows = Glyphs.DIGITS[d[i]] as Array<Number>;
            for (var row = 0; row < 7; row++) {
                var bit = 16;
                for (var col = 0; col < 5; col++) {
                    if ((rows[row] & bit) != 0) {
                        dc.fillCircle((TIME_X[i] + BIG_OFF + col * BIG_PITCH) * mScale + dx,
                            (TIME_Y + BIG_OFF + row * BIG_PITCH) * mScale + dy, AOD_RADIUS);
                    }
                    bit = bit >> 1;
                }
            }
        }
        dc.fillCircle(COLON_X * mScale + dx, (TIME_Y + BIG_OFF + 2 * BIG_PITCH) * mScale + dy, AOD_RADIUS);
        dc.fillCircle(COLON_X * mScale + dx, (TIME_Y + BIG_OFF + 4 * BIG_PITCH) * mScale + dy, AOD_RADIUS);
    }
}
