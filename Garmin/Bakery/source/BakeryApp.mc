import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

class BakeryApp extends Application.AppBase {

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        var view = new BakeryView();
        return [view, new BakeryDelegate(view)];
    }
}
