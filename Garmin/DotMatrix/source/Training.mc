import Toybox.Activity;
import Toybox.Lang;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.UserProfile;

// Training time per week for the chart: this week (index 0) and the 3 weeks before it, weeks starting Monday.
// Suunto gives weekly totals directly (/Activity/History/Total/0..-3). Connect IQ has no weekly totals, so this
// adds up the activities in UserProfile.getUserActivityHistory(). That list holds only the activities saved on
// this watch (about the last 200) and leaves out ones synced from other Garmin devices.
class Training {

    const WEEK = 604800;
    const REFRESH = 600;   // read the history at most every 10 minutes
    const MAX_READ = 400;  // the watch keeps about 200 activities; stop well before the watchdog limit

    var total as Array<Number> = [0, 0, 0, 0];   // all training per week, seconds
    var top as Array<Number> = [0, 0, 0, 0];     // the week's most-trained sport, seconds
    var run as Array<Number> = [0, 0, 0, 0];     // running per week, seconds (Suunto only had this week)
    var available as Boolean = false;
    var version as Number = 0;                   // goes up when the numbers change, so the face redraws

    hidden var mLast as Number = 0;

    function initialize() {
    }

    function refresh(force as Boolean) as Void {
        var now = Time.now().value();
        if (!force && mLast != 0 && now - mLast < REFRESH) {
            return;
        }
        mLast = now;

        if (!(Toybox has :UserProfile) || !(UserProfile has :getUserActivityHistory)) {
            available = false;
            return;
        }

        // Monday 00:00 local time of this week. day_of_week: 1 = Sunday ... 7 = Saturday.
        var info = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var sinceMonday = ((info.day_of_week as Number) + 5) % 7;
        var weekStart = Time.today().value() - sinceMonday * 86400;
        var oldest = weekStart - 3 * WEEK;

        var t = [0, 0, 0, 0];
        var r = [0, 0, 0, 0];
        var perSport = [{}, {}, {}, {}];

        var it = UserProfile.getUserActivityHistory();
        var a = it.next();
        var read = 0;
        while (a != null && read < MAX_READ) {
            read++;
            var start = a.startTime;
            var dur = a.duration;
            if (start != null && dur != null) {
                var s = start.value();
                if (s >= oldest) {
                    var w = (s >= weekStart) ? 0 : ((weekStart - s - 1) / WEEK) + 1;
                    if (w >= 0 && w <= 3) {
                        var d = dur.value();
                        t[w] += d;
                        var sport = (a.type == null) ? -1 : (a.type as Number);
                        if (sport == Activity.SPORT_RUNNING) {
                            r[w] += d;
                        }
                        var prev = perSport[w].get(sport);
                        perSport[w].put(sport, (prev == null) ? d : (prev as Number) + d);
                    }
                }
            }
            a = it.next();
        }

        var tp = [0, 0, 0, 0];
        for (var j = 0; j < 4; j++) {
            var values = perSport[j].values();
            for (var i = 0; i < values.size(); i++) {
                if ((values[i] as Number) > tp[j]) {
                    tp[j] = values[i] as Number;
                }
            }
        }

        for (var k = 0; k < 4; k++) {
            if (t[k] != total[k] || tp[k] != top[k] || r[k] != run[k]) {
                version++;
                break;
            }
        }
        total = t;
        top = tp;
        run = r;
        available = true;
    }
}
