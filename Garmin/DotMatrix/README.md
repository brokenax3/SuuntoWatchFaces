# Dot Matrix watch face (Garmin vívoactive 5)

A Connect IQ port of the Suunto face in [`../../DotMatrix`](../../DotMatrix). It keeps the same layout, the same dot font
and the same colours, scaled from the Race S's 466 px screen to the vívoactive 5's 390 × 390 AMOLED.

**Status: written without the Connect IQ SDK, so it has not been compiled or run yet.** The layout was checked by
rendering the same coordinates in a Python mock-up (`mockup-preview.png`, not a simulator screenshot). Expect a
few compiler fixes on the first build.

![Mock-up of the layout at 390 px](mockup-preview.png)

## What's on it

| Part | Suunto source | Garmin source |
| --- | --- | --- |
| Weather icon + temperature | `/Weather/Current/ValidWeatherData` | `Weather.getCurrentConditions()`; Garmin's 54 conditions are mapped to the 9 Suunto icons in `Glyphs.WEATHER_FOR_CONDITION`. Temperature comes in °C and is converted when the watch uses statute units |
| Steps | `/Activity/ActivityMonitor/StepsCount` | `ActivityMonitor.getInfo().steps` |
| Date `SAT 19 DEC` | `formatValue(time ...)` | `Gregorian.info(Time.now(), FORMAT_SHORT)`, English names in code |
| Time, 25 × 7 dots | `dig-q.png` strip | `fillCircle` per dot from `Glyphs.DIGITS` |
| Training chart, 4 weeks | `/Activity/History/Total`, `Top1`, `CurrentWeek` | Adds up `UserProfile.getUserActivityHistory()` per week (see below) |
| Chart pages ALL / TOP / RUN | tap on the chart | **press and hold** anywhere (`WatchFaceDelegate.onPress`) |
| Theme colour | watch theme | **Accent colour setting** in the Garmin Connect app |
| Status icons | `<:statusIcons>` | charging and do not disturb only |
| Always-on | grey system-font time, moved each minute | grey dot time with small dots, moved each minute |

### Drawing

Suunto's canvas couldn't draw this many dots, so the Suunto face uses pre-rendered PNG strips. Connect IQ can, so
every dot is drawn with `fillCircle` from the glyph tables in `source/Glyphs.mc`, which are copied from
`DotMatrix/mockup/make-digits.ps1`. There are no images apart from the launcher icon. All positions in
`DotMatrixView.mc` are the Suunto face's pixel positions and are multiplied by `390 / 466` when drawn.

### Battery: cached face

While the screen is awake the watch calls `onUpdate` every second for about 10 s after a wrist raise, but the face
only changes once a minute (or when the steps, chart page, charging or do-not-disturb change). The view draws the
dots into a full-screen `BufferedBitmap` only when that state changes, and every other second just copies the
bitmap to the screen. Weather is read only when the face is redrawn, not every second. The bitmap is about 300 KB of
the 2 MB graphics pool and is released while the watch sleeps. If the pool has no room, the face draws straight to
the screen as before.

### Training chart

Connect IQ has no weekly training totals. `Training.mc` reads the activity list once every 10 minutes and adds up
the duration per week (weeks start on Monday):

- **ALL:** all activities. **TOP:** the week's most-trained sport. **RUN:** running, now for all 4 weeks (Suunto only
  had this week).
- The list only holds activities saved on this watch (about the last 200). Activities synced from another Garmin
  device are not in it.
- Garmin's docs don't say whether a watch face may call `getUserActivityHistory`. If it isn't available, the chart
  stays empty (all faint dots).

### Always-on display

The vívoactive 5 turns the screen off if an always-on face lights more than 10% of the pixels or keeps a pixel lit for
more than 3 minutes. The always-on view draws only the time, with 2 px dots, and moves it between 4 positions 6 px
apart each minute. The Python mock-up measured at most 0.8% of pixels lit, and no pixel lit for 2 minutes in a row.
Check it with the simulator's low-power mode and its burn-in heat map.

## Building

Same setup as `ottai-garmin`: Connect IQ SDK Manager with a selected SDK, and Java.

```
cd Garmin/DotMatrix
scripts/build.sh                # -> bin/DotMatrix.prg, makes local-config/developer_key.der the first time
scripts/run-simulator.sh        # builds and opens it on a simulated vívoactive 5
```

Set `CONNECTIQ_KEY=/path/to/developer_key.der` to sign with an existing key instead.

To install, copy `bin/DotMatrix.prg` to `GARMIN/APPS` on the watch over USB (the same way as
`ottai-garmin/scripts/prepare-linux-sideload.sh`), then pick Dot Matrix as the watch face. A side-loaded face stays
on the watch; there is no equivalent of the Suunto phone-sync removal.

`scripts/make-icon.py` redraws the launcher icon (needs Pillow).

## To test first

1. Does it compile? Written against API 4.2+ and built without strict type checking.
2. Does the chart fill in on the watch (`getUserActivityHistory` in a watch face)? It reads at most 400 activities,
   once every 10 minutes, while the screen is awake.
3. Does press and hold reach the face, or does the watch open its own menu?
4. Always-on heat map in the simulator.
5. The cached face: after a wrist raise the face should appear at once and not flicker; changing the accent colour
   in Garmin Connect should redraw it.
