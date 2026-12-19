import Toybox.Lang;

// The Dot Matrix dot font, copied from DotMatrix/mockup/make-digits.ps1 (the Suunto face's image generator).
// Each glyph is 7 rows; in a 5-column glyph 16 is the leftmost dot, in a 7-column weather icon 64 is.
module Glyphs {

    const DIGITS = [
        [14, 17, 17, 17, 17, 17, 14], [4, 12, 4, 4, 4, 4, 14], [14, 17, 1, 2, 4, 8, 31],
        [31, 2, 4, 2, 1, 17, 14], [2, 6, 10, 18, 31, 2, 2], [31, 16, 30, 1, 1, 17, 14],
        [6, 8, 16, 30, 17, 17, 14], [31, 1, 2, 4, 8, 8, 8], [14, 17, 17, 14, 17, 17, 14],
        [14, 17, 17, 15, 1, 2, 12]
    ];

    const LETTERS = [
        [14, 17, 17, 31, 17, 17, 17], [30, 17, 17, 30, 17, 17, 30], [14, 17, 16, 16, 16, 17, 14], // A B C
        [28, 18, 17, 17, 17, 18, 28], [31, 16, 16, 30, 16, 16, 31], [31, 16, 16, 30, 16, 16, 16], // D E F
        [14, 17, 16, 23, 17, 17, 15], [17, 17, 17, 31, 17, 17, 17], [14, 4, 4, 4, 4, 4, 14],      // G H I
        [7, 2, 2, 2, 2, 18, 12],      [17, 18, 20, 24, 20, 18, 17], [16, 16, 16, 16, 16, 16, 31], // J K L
        [17, 27, 21, 21, 17, 17, 17], [17, 17, 25, 21, 19, 17, 17], [14, 17, 17, 17, 17, 17, 14], // M N O
        [30, 17, 17, 30, 16, 16, 16], [14, 17, 17, 17, 21, 18, 13], [30, 17, 17, 30, 20, 18, 17], // P Q R
        [15, 16, 16, 14, 1, 1, 30],   [31, 4, 4, 4, 4, 4, 4],       [17, 17, 17, 17, 17, 17, 14], // S T U
        [17, 17, 17, 17, 17, 10, 4],  [17, 17, 17, 21, 21, 21, 10], [17, 17, 10, 4, 10, 17, 17], // V W X
        [17, 17, 17, 10, 4, 4, 4],    [31, 1, 2, 4, 8, 16, 31]                                    // Y Z
    ];

    const COLON = [0, 0, 4, 0, 4, 0, 0];
    const WALK = [4, 0, 14, 21, 4, 10, 17];     // steps icon: walking figure
    const MINUS = [0, 0, 0, 14, 0, 0, 0];
    const DEGREE = [12, 18, 12, 0, 0, 0, 0];
    const BOLT = [2, 4, 8, 31, 2, 4, 8];        // charging (new for Garmin)
    const MOON = [6, 12, 24, 24, 24, 12, 6];    // do not disturb (new for Garmin)

    // Weather icons, 7 columns: Suunto weather types 0-8 (clear, few clouds, scattered clouds, broken clouds,
    // shower rain, rain, thunderstorm, snow, mist) and 9 = no data.
    const WEATHER = [
        [8, 34, 28, 93, 28, 34, 8],
        [32, 112, 38, 15, 63, 127, 0],
        [0, 0, 24, 62, 127, 127, 0],
        [0, 6, 15, 48, 124, 126, 0],
        [24, 62, 127, 127, 0, 36, 0],
        [24, 62, 127, 127, 0, 85, 85],
        [24, 62, 127, 127, 12, 24, 8],
        [8, 42, 28, 127, 28, 42, 8],
        [0, 127, 0, 127, 0, 127, 0],
        [0, 0, 0, 54, 0, 0, 0]
    ];

    // Garmin Weather.CONDITION_* (0-53) -> one of the 10 icons above.
    const WEATHER_FOR_CONDITION = [
        0, 2, 3, 5, 7, 2, 6, 7, 8, 8,   //  0 clear, partly cloudy, mostly cloudy, rain, snow, windy, thunder, wintry mix, fog, hazy
        7, 4, 6, 5, 5, 5, 7, 7, 7, 7,   // 10 hail, scattered showers, scattered thunder, unknown precip, light/heavy rain, light/heavy snow, light/heavy rain+snow
        3, 7, 1, 1, 4, 4, 4, 4, 6, 8,   // 20 cloudy, rain+snow, partly clear, mostly clear, light/normal/heavy/chance of showers, chance of thunder, mist
        8, 5, 6, 8, 7, 8, 6, 8, 8, 8,   // 30 dust, drizzle, tornado, smoke, ice, sand, squall, sandstorm, volcanic ash, haze
        0, 6, 6, 7, 7, 5, 7, 7, 7, 5,   // 40 fair, hurricane, tropical storm, chance of snow, chance of rain+snow, cloudy chance of rain/snow/rain+snow, flurries, freezing rain
        7, 7, 1, 9                      // 50 sleet, ice+snow, thin clouds, unknown
    ];

    // Rows for one character of a string, or null for a blank. '*' is the degree sign and '#' the walking figure.
    function rowsFor(ch as Char) as Array<Number>? {
        var c = ch.toNumber();
        if (c >= 48 && c <= 57) {
            return DIGITS[c - 48] as Array<Number>;
        }
        if (c >= 97 && c <= 122) {
            c -= 32;   // lowercase -> uppercase
        }
        if (c >= 65 && c <= 90) {
            return LETTERS[c - 65] as Array<Number>;
        }
        if (c == 58) {
            return COLON as Array<Number>;
        }
        if (c == 45) {
            return MINUS as Array<Number>;
        }
        if (c == 42) {
            return DEGREE as Array<Number>;
        }
        if (c == 35) {
            return WALK as Array<Number>;
        }
        return null;
    }
}
