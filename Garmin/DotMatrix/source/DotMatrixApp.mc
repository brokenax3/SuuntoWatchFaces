import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

class DotMatrixApp extends Application.AppBase {

    hidden var mView as DotMatrixView?;

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        var view = new DotMatrixView();
        mView = view;
        return [view, new DotMatrixDelegate(view)];
    }

    // The accent colour was changed in the Garmin Connect app
    function onSettingsChanged() as Void {
        if (mView != null) {
            mView.loadSettings();
        }
        WatchUi.requestUpdate();
    }
}
