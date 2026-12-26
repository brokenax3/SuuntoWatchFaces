import Toybox.ActivityMonitor;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.Timer;
import Toybox.WatchUi;

// Bakery for the vivoactive 5 (390 x 390 AMOLED), ported from the Suunto Race S face in Bakery/.
//
// The room is drawn in squares of 3 px. Positions in the room are given in squares, as in the Suunto face's art.py:
// roomX() and roomY() turn them into pixels. The pictures come from art/make.py.
class BakeryView extends WatchUi.WatchFace {

    const PX = 3;
    const ROOM_X = 21;          // where the room's square 0, 0 is on the screen
    const ROOM_Y = 126;
    const SLICE_X = 54;         // the pictures of the room start at its square 11

    const WHITE = 0xFFF6E4;
    const CRUST = 0xF4B04C;
    const CREAM = 0xFFD890;

    // the time: digits of 11 x 16 squares of 4 px
    const TIME_PX = 4;
    const TIME_X = 89;
    const TIME_Y = 52;
    const DIGIT_AT = [0, 12, 30, 42];
    const COLON_AT = 25;
    const TEXT_PX = 4;
    const DATE_Y = 24;
    const STEPS_Y = 328;
    const DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];

    const TICK_MS = 100;
    const WAKE_TICKS = 30;
    const BAKE_TICKS = 45;
    // how long a state's two frames last, in ticks: asleep, then state 1 to 5. The baker of state 4 only winks.
    const PACE = [5, 8, 7, 6, 0, 3];

    // always-on: another place each minute, so that the wear spreads
    const AOD_AT = [[-6, -6], [-2, 3], [3, -2], [6, 6], [1, -5], [-4, 1], [5, 4], [-1, -1]];

    hidden var mSleeping as Boolean = false;

    // the animation: mTick counts up to mEnd, -1 when all stands still
    hidden var mTimer = null;
    hidden var mTick as Number = -1;
    hidden var mEnd as Number = 0;
    hidden var mBaking as Boolean = false;

    // What stands still is drawn once into this bitmap (390 x 390, about 300 KB of the 2 MB graphics pool): the date, the
    // time, the room, the breads and the steps. Every update copies it and draws only the fire and the duck over it.
    hidden var mBufferRef = null;
    hidden var mBuffer = null;
    hidden var mKey as String = "";
    hidden var mDrawnBreads as Number = 0;

    // read once a minute and at each wake
    hidden var mMinute as Number = -1;
    hidden var mState as Number = 0;

    // pictures, loaded when needed and given back when the watch sleeps
    hidden var mFire = null;
    hidden var mDucks = null;
    hidden var mDucksKey as Number = -1;
    hidden var mTools = null;
    hidden var mEdge = null;

    function initialize() {
        WatchFace.initialize();
    }

    // ---------- waking, sleeping and moving ----------

    function onExitSleep() as Void {
        mSleeping = false;
        mEdge = null;
        mMinute = -1;
        play(WAKE_TICKS, false);
    }

    function onEnterSleep() as Void {
        mSleeping = true;
        rest();
        release();
        WatchUi.requestUpdate();
    }

    function onHide() as Void {
        rest();
        release();
    }

    // Touch and hold: a bread comes out of the oven, whatever the duck was doing.
    function bake() as Void {
        if (!mSleeping) {
            play(BAKE_TICKS, true);
        }
    }

    hidden function play(ticks as Number, baking as Boolean) as Void {
        mBaking = baking;
        mTick = 0;
        mEnd = ticks;
        if (mTimer == null) {
            mTimer = new Timer.Timer();
        }
        mTimer.stop();
        mTimer.start(method(:onTick), TICK_MS, true);
        WatchUi.requestUpdate();
    }

    function onTick() as Void {
        mTick++;
        if (mTick >= mEnd) {
            rest();
        }
        WatchUi.requestUpdate();
    }

    hidden function rest() as Void {
        mTick = -1;
        mBaking = false;
        if (mTimer != null) {
            mTimer.stop();
        }
    }

    hidden function release() as Void {
        mBuffer = null;
        mBufferRef = null;
        mKey = "";
        mFire = null;
        mDucks = null;
        mDucksKey = -1;
        mTools = null;
    }

    // ---------- drawing ----------

    function onUpdate(dc as Graphics.Dc) as Void {
        var settings = System.getDeviceSettings();
        var clock = System.getClockTime();
        if (mSleeping && (settings has :requiresBurnInProtection) && settings.requiresBurnInProtection) {
            drawAlwaysOn(dc, clock, settings.is24Hour);
            return;
        }

        if (clock.min != mMinute) {
            mMinute = clock.min;
            mState = BodyBattery.state(BodyBattery.read());
        }
        var steps = 0;
        var info = ActivityMonitor.getInfo();
        if (info != null && info.steps != null) {
            steps = info.steps;
        }
        var breads = min(steps / 1000, 10);
        if (mTick >= 0 && !mBaking) {
            breads = min(breads, mTick);    // a wake puts them on the shelves one by one
        }

        var buffer = getBuffer(dc);
        if (buffer == null) {
            // no room in the graphics pool: draw all of it straight to the screen
            drawStill(dc, clock, settings.is24Hour, steps);
            drawBreads(dc, 0, breads);
        } else {
            var key = clock.hour.toString() + ":" + clock.min.toString() + " " + steps.toString() + (settings.is24Hour ? " 24" : " 12");
            if (!key.equals(mKey) || breads < mDrawnBreads) {
                drawStill(buffer.getDc(), clock, settings.is24Hour, steps);
                mKey = key;
                mDrawnBreads = 0;
            }
            if (breads > mDrawnBreads) {
                drawBreads(buffer.getDc(), mDrawnBreads, breads);
                mDrawnBreads = breads;
            }
            dc.drawBitmap(0, 0, buffer);
        }
        drawMoving(dc, clock.hour);
    }

    hidden function getBuffer(dc as Graphics.Dc) {
        if (mBuffer == null) {
            if (mBufferRef == null) {
                if (!(Graphics has :createBufferedBitmap)) {
                    return null;
                }
                mBufferRef = Graphics.createBufferedBitmap({ :width => dc.getWidth(), :height => dc.getHeight() });
            }
            mBuffer = mBufferRef.get();
            mKey = "";
        }
        return mBuffer;
    }

    hidden function min(a as Number, b as Number) as Number {
        return a < b ? a : b;
    }

    hidden function roomX(x as Number) as Number {
        return ROOM_X + x * PX;
    }

    hidden function roomY(y as Number) as Number {
        return ROOM_Y + y * PX;
    }

    // the light: 0 is day, from 8 to 17, 1 is dawn or dusk, 2 is night, from 20 to 5
    hidden function lightAt(hour as Number) as Number {
        if (hour < 5 || hour > 19) {
            return 2;
        }
        return (hour < 8 || hour > 16) ? 1 : 0;
    }

    hidden function drawStill(dc as Graphics.Dc, clock as System.ClockTime, is24 as Boolean, steps as Number) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        var today = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        drawText(dc, DAYS[today.day_of_week - 1] + " " + today.day.toString(), DATE_Y, CRUST);

        var d = timeDigits(clock, is24);
        var left = timeLeft(d);
        for (var i = 0; i < 4; i++) {
            if (d[i] >= 0) {
                drawBig(dc, Glyphs.DIGITS[d[i]], 11, left + DIGIT_AT[i] * TIME_PX);
            }
        }
        drawBig(dc, Glyphs.COLON, 3, left + COLON_AT * TIME_PX);

        var rooms = [Rez.Drawables.Room0, Rez.Drawables.Room1, Rez.Drawables.Room2];
        dc.drawBitmap(SLICE_X, ROOM_Y, WatchUi.loadResource(rooms[lightAt(clock.hour)]));

        var text = steps.toString();
        if (steps > 999) {
            text = (steps / 1000).toString() + "," + (steps % 1000).format("%03d");
        }
        drawText(dc, text, STEPS_Y, CREAM);
    }

    // the breads from number first up to, not including, last: five on the lower shelf, then five on the upper one
    hidden function drawBreads(dc as Graphics.Dc, first as Number, last as Number) as Void {
        var ids = [Rez.Drawables.Bread0, Rez.Drawables.Bread1, Rez.Drawables.Bread2, Rez.Drawables.Bread3, Rez.Drawables.Bread4,
            Rez.Drawables.Bread5, Rez.Drawables.Bread6, Rez.Drawables.Bread7, Rez.Drawables.Bread8, Rez.Drawables.Bread9];
        for (var i = first; i < last; i++) {
            dc.drawBitmap(roomX(18 + 16 * (i % 5)), roomY(i < 5 ? 19 : 8), WatchUi.loadResource(ids[i]));
        }
    }

    // the fire, the duck and what it holds
    hidden function drawMoving(dc as Graphics.Dc, hour as Number) as Void {
        var night = lightAt(hour) == 2;
        var tick = mTick < 0 ? 0 : mTick;
        // Without a Body Battery reading the duck does what it does on the Suunto: it sleeps from 20 to 4, else it bakes.
        var pose = mState;
        if (mBaking || (pose == 0 && hour >= 4 && hour < 20)) {
            pose = 4;
        }

        if (mFire == null) {
            mFire = [load(Rez.Drawables.Fire0), load(Rez.Drawables.Fire1), load(Rez.Drawables.Fire2), load(Rez.Drawables.Fire3)];
        }
        // only embers when the duck is tired, flat out or asleep
        dc.drawBitmap(roomX(24), roomY(47), mFire[pose < 3 ? 3 : (tick / 2) % 3]);

        // the bread comes out, a heart goes up, the next one goes in
        var out = 0;
        if (mBaking) {
            out = tick < 9 ? tick : (tick < 22 ? 9 : (tick < 31 ? 31 - tick : 0));
        }
        if (pose == 4) {
            if (mTools == null) {
                mTools = [load(Rez.Drawables.Peel), load(Rez.Drawables.Gold), load(Rez.Drawables.Dough),
                    load(Rez.Drawables.Steam0), load(Rez.Drawables.Steam1), load(Rez.Drawables.Heart)];
            }
            dc.drawBitmap(roomX(37 + out), roomY(50), mTools[0]);
            dc.drawBitmap(roomX(37 + out), roomY(47), mTools[(mBaking && tick > 21 && tick < 42) ? 2 : 1]);
        }

        var frame = 0;
        if (mTick >= 0) {
            if (pose == 4) {
                frame = (tick % 15 == 11 || tick % 15 == 12) ? 1 : 0;
            } else {
                var pace = PACE[pose];
                frame = (tick / pace) % 2;
            }
        }
        dc.drawBitmap(roomX(52 + out / 2), roomY(28), ducks(pose, night)[frame]);

        if (mBaking && tick > 8 && tick < 22) {
            dc.drawBitmap(roomX(47), roomY(42), mTools[3 + (tick / 2) % 2]);
            if (tick > 11) {
                dc.drawBitmap(roomX(73), roomY(30), mTools[5]);
            }
        }
    }

    hidden function load(id) {
        return WatchUi.loadResource(id);
    }

    // the two frames of the duck, in its chef's hat by day and its nightcap at night
    hidden function ducks(pose as Number, night as Boolean) {
        var key = pose * 2 + (night ? 1 : 0);
        if (mDucks == null || key != mDucksKey) {
            var all = [
                [Rez.Drawables.Nap0, Rez.Drawables.Nap1], [Rez.Drawables.Nap0, Rez.Drawables.Nap1],
                [Rez.Drawables.Duck1d0, Rez.Drawables.Duck1d1], [Rez.Drawables.Duck1n0, Rez.Drawables.Duck1n1],
                [Rez.Drawables.Duck2d0, Rez.Drawables.Duck2d1], [Rez.Drawables.Duck2n0, Rez.Drawables.Duck2n1],
                [Rez.Drawables.Duck3d0, Rez.Drawables.Duck3d1], [Rez.Drawables.Duck3n0, Rez.Drawables.Duck3n1],
                [Rez.Drawables.Duck4d0, Rez.Drawables.Duck4d1], [Rez.Drawables.Duck4n0, Rez.Drawables.Duck4n1],
                [Rez.Drawables.Duck5d0, Rez.Drawables.Duck5d1], [Rez.Drawables.Duck5n0, Rez.Drawables.Duck5n1]
            ];
            var ids = all[key];
            mDucks = [load(ids[0]), load(ids[1])];
            mDucksKey = key;
        }
        return mDucks;
    }

    // ---------- the time and the lettering ----------

    // the four digits; the first is -1 when a 12-hour clock has no use for it
    hidden function timeDigits(clock as System.ClockTime, is24 as Boolean) as Array<Number> {
        var h = clock.hour;
        if (!is24) {
            h = h % 12;
            if (h == 0) {
                h = 12;
            }
        }
        return [(h < 10 && !is24) ? -1 : h / 10, h % 10, clock.min / 10, clock.min % 10];
    }

    // 9:41 has one digit less: slide the time to keep it in the middle
    hidden function timeLeft(digits as Array<Number>) as Number {
        return digits[0] < 0 ? TIME_X - 6 * TIME_PX : TIME_X;
    }

    // a glyph of the time: white above, the colour of a crust below
    hidden function drawBig(dc as Graphics.Dc, rows as Array<Number>, cols as Number, x as Number) as Void {
        dc.setColor(WHITE, Graphics.COLOR_TRANSPARENT);
        drawRows(dc, rows, 0, 10, cols, x, TIME_Y, TIME_PX);
        dc.setColor(CRUST, Graphics.COLOR_TRANSPARENT);
        drawRows(dc, rows, 10, 16, cols, x, TIME_Y, TIME_PX);
    }

    // a line of small letters in the middle of the screen
    hidden function drawText(dc as Graphics.Dc, text as String, y as Number, colour as Number) as Void {
        var chars = text.toCharArray();
        var x = (dc.getWidth() - (chars.size() * 5 - 1) * TEXT_PX) / 2;
        dc.setColor(colour, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < chars.size(); i++) {
            var at = Glyphs.CHARS.find(chars[i].toString());
            if (at != null) {
                drawRows(dc, Glyphs.LETTERS[at], 0, 6, 4, x + i * 5 * TEXT_PX, y, TEXT_PX);
            }
        }
    }

    // the rows from first up to last of a glyph, a rectangle for each run of squares
    hidden function drawRows(dc as Graphics.Dc, rows as Array<Number>, first as Number, last as Number, cols as Number,
            x as Number, y as Number, px as Number) as Void {
        for (var r = first; r < last; r++) {
            var start = -1;
            for (var c = 0; c <= cols; c++) {
                var on = c < cols && (rows[r] & (1 << (cols - 1 - c))) != 0;
                if (on && start < 0) {
                    start = c;
                } else if (!on && start >= 0) {
                    dc.fillRectangle(x + start * px, y + r * px, (c - start) * px, px);
                    start = -1;
                }
            }
        }
    }

    // ---------- always-on: the time in the outline of the slice ----------

    hidden function drawAlwaysOn(dc as Graphics.Dc, clock as System.ClockTime, is24 as Boolean) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        var at = AOD_AT[clock.min % AOD_AT.size()];
        if (mEdge == null) {
            mEdge = load(Rez.Drawables.Edge);
        }
        dc.drawBitmap(SLICE_X + at[0], 99 + at[1], mEdge);

        var lines = [Rez.Drawables.Line0, Rez.Drawables.Line1, Rez.Drawables.Line2, Rez.Drawables.Line3, Rez.Drawables.Line4,
            Rez.Drawables.Line5, Rez.Drawables.Line6, Rez.Drawables.Line7, Rez.Drawables.Line8, Rez.Drawables.Line9];
        var d = timeDigits(clock, is24);
        var x = timeLeft(d) + at[0];
        var y = 177 + at[1];
        for (var i = 0; i < 4; i++) {
            if (d[i] >= 0) {
                dc.drawBitmap(x + DIGIT_AT[i] * TIME_PX, y, load(lines[d[i]]));
            }
        }
        dc.drawBitmap(x + COLON_AT * TIME_PX, y, load(Rez.Drawables.LineColon));

        // Garmin turns the screen off when a pixel stays lit for more than 3 minutes, and lines of one minute can fall on
        // those of the last. So every third row of the screen is dark, another one each minute: no pixel can stay lit for
        // more than 2 minutes, whatever is drawn.
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        for (var row = clock.min % 3; row < dc.getHeight(); row += 3) {
            dc.fillRectangle(0, row, dc.getWidth(), 1);
        }
    }
}
