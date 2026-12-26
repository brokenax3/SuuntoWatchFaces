import Toybox.Lang;
import Toybox.SensorHistory;

module BodyBattery {

    // The newest Body Battery value, 0 to 100, or null without one. Needs the SensorHistory permission.
    function read() as Number? {
        if (!(Toybox has :SensorHistory) || !(SensorHistory has :getBodyBatteryHistory)) {
            return null;
        }
        // null and no options: some watches stop a face that passes them. The newest reading comes first.
        var history = SensorHistory.getBodyBatteryHistory(null);
        if (history == null) {
            return null;
        }
        // a reading can be empty, for example while the watch was off the wrist: take the first of 20 that isn't
        for (var i = 0; i < 20; i++) {
            var sample = history.next();
            if (sample == null) {
                return null;
            }
            if (sample.data != null) {
                return sample.data.toNumber();
            }
        }
        return null;
    }

    // The duck's state: 5 for 81 to 100, 4 for 61 to 80, 3 for 41 to 60, 2 for 21 to 40, 1 for 0 to 20, and 0 without
    // a reading.
    function state(value as Number?) as Number {
        if (value == null) {
            return 0;
        }
        return value > 80 ? 5 : (value > 60 ? 4 : (value > 40 ? 3 : (value > 20 ? 2 : 1)));
    }
}
