import Toybox.Lang;
import Toybox.WatchUi;

// Garmin passes no ordinary tap to a watch face on the vivoactive 5. Touch and hold does arrive (API 4.2), so it takes
// over from the tap on the Suunto face.
class BakeryDelegate extends WatchUi.WatchFaceDelegate {

    hidden var mView as BakeryView;

    function initialize(view as BakeryView) {
        WatchFaceDelegate.initialize();
        mView = view;
    }

    function onPress(clickEvent as WatchUi.ClickEvent) as Boolean {
        mView.bake();
        return true;
    }
}
