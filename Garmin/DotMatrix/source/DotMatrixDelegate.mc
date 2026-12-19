import Toybox.Lang;
import Toybox.WatchUi;

// Garmin watch faces don't receive ordinary taps (onTap only works while the face is being configured).
// Press and hold is available from API 4.2, so it takes over from Suunto's tap on the chart.
class DotMatrixDelegate extends WatchUi.WatchFaceDelegate {

    hidden var mView as DotMatrixView;

    function initialize(view as DotMatrixView) {
        WatchFaceDelegate.initialize();
        mView = view;
    }

    function onPress(clickEvent as WatchUi.ClickEvent) as Boolean {
        mView.nextPage();
        return true;
    }
}
