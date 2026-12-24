# Binary watch face (Suunto Race S)

A binary clock for the Suunto Race S (466 × 466 AMOLED, display id `q`), with the date and your steps under it.

![Mock-up at 09:21 with the green theme](mockup/sample.png)

*Mock-up drawn by `docs/tools/draw-face.py` from the face's own code and sample data, not a photo of the watch.*

## Reading it

Each row is one digit of the time: hour tens, hour ones, minute tens, minute ones. In every row the squares are worth
**8 4 2 1** from left to right, and you add up the solid ones. The picture reads 0, 8 + 1, 2, 1: 09:21.

- **Hour rows:** theme colour. **Minute rows:** white.
- **Battery:** in tenths, in the grid's empty corner.
- **Date and steps:** lined up with the grid's left edge, with the weekday and the step count in the theme colour.
- **12-hour clock:** follows the watch's setting. There is no AM/PM mark.
- **Always-on display:** the same four rows as small squares, with a dot where a square is off, each ending in its
  ordinary digit. Hours take the theme colour, minutes are light grey, and everything moves 24 px each minute.

  ![Always-on mock-up at 09:21](mockup/sample-always-on.png)

Package/app id and watch face id `zwwatc01` (it replaces the Vertical face), default theme `green`.

## Files

| File | What it is |
| --- | --- |
| `wf.html`, `wf-lowp-q.html` | The face and its always-on view, written by `mockup/build.py` (don't edit them by hand) |
| `wf-preview-q.html` | Face-picker preview (text only) |
| `bit-q.png` | A square: off (outline at 2/3 opacity) and on (solid), 2 cells of 54 × 54 |
| `txt-q.png` | 0–9, A–Z and a blank, 37 cells of 15 × 26 |
| `stp-q.png` | The word STEPS, 75 × 26 |
| `bat-q.png` | The battery, 11 cells of 54 × 26 |
| `abt-q.png` | An always-on square: off (dot) and on, 2 cells of 16 × 16 |
| `adg-q.png` | The always-on digits 0–9, 10 cells of 38 × 46 |
| `mockup/template.html`, `mockup/template-lowp.html` | The scripts of the two views, and where the windows go |
| `mockup/build.py` | Sizes and positions; draws the images and writes both views |
| `mockup/check-face.py` | Checks the face against the known Race S limits and reads every minute of the day back from the squares |
| `mockup/check-always-on.py` | The same for the always-on view, reading both squares and digits, and how much of the screen it lights |
| `mockup/run-face.js` | `docs/tools/run-face.js`, also taking the date, steps, battery and clock setting |

After a change:

```
python mockup/build.py
python mockup/check-face.py
python mockup/check-always-on.py
node mockup/run-face.js . 09:21 > mockup/styles.json
python ../docs/tools/draw-face.py . mockup/styles.json mockup/sample.png 4FE07A
```

## Data

| Path | Used for |
| --- | --- |
| `/Dev/Time/LocalTime/Min` | Time and date |
| `/Activity/ActivityMonitor/StepsCount` | Steps |
| `/Device/Power/BatteryLevel` | Battery (hidden until there is a reading) |

Other faces in this repository read the same three on the watch. The face has 28 small image windows and about 10 KB of
images (14 KB with the always-on view), and a new minute usually moves one to four squares.

## Status

Works as intended on a Race S. It was first built under its own id, `zwbina01`; the build under `zwwatc01` has the same
screens, script and images, and only the id and the build date differ.

**Not yet tried on the watch:** the always-on view above. `zwwatc01-q-en.wfa` was built before it and still has the old
one, plain grey digits, so build again to get it. It is drawn like Suunto's own Race 2 always-on view, with image strips
moved once a minute, and lights at most 3 % of the screen. On the watch, check how bright it looks in daylight and in the
dark, and that the hour rows take the theme colour.

## Building and installing

As Dot Matrix (see `../DotMatrix/README.md` and `../docs/enabling-watch-faces.md`), with `--appID zwwatc01`. The built
file is `zwwatc01-q-en.wfa`, made with SuuntoPlus Editor 1.45.0.

**Installing it replaces the Vertical face on the watch**, because both use package id `zwwatc01`. There is no copy of
Vertical in this repository, so download it from the watch first, the way
[ModernAnalog/README.md](../ModernAnalog/README.md#downloading-the-backup-from-the-watch) describes. To bring it back,
remove this face and add that copy to the watch.

Whether the face stays after a sync with the Suunto phone app hasn't been checked under this id. See
[Surviving a phone sync](../DotMatrix/README.md#surviving-a-phone-sync).

## Credits

Font: JetBrains Mono by The JetBrains Mono Project Authors (SIL Open Font License 1.1, `mockup/fonts/JetBrainsMono-OFL.txt`).
