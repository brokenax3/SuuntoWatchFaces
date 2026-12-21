# Phosphor watch face (Suunto Race S)

A SuuntoPlus watch face for the Suunto Race S (466 × 466 AMOLED, display id `q`) that looks like an old
green phosphor terminal: blocky glowing digits with scan lines on a dark green screen, and Blip, a small
robot of our own, beside a few readout lines.

![Mock-up: 24 h clock at 11:09, and 12 h clock at 6:40 with Blip waving](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.py` from the face's own code and sample data, not a photo of the watch.*

- **Top:** system status icons, then the date as a prompt line, e.g. `>MON 21 DEC`
- **Second row:** steps (walking figure + count) on the left, weather icon and temperature on the right
- **Time:** big 5 × 9 block digits
- **Bottom left:** Blip the robot. It waves on even minutes, and a tap on it flips the pose for that minute.
- **Readouts:**
  - `HR` heart rate (experimental, see below)
  - `SUN` the next sunrise (arrow up) or sunset (arrow down)
  - `L/H` today's low and high from the forecast
  - `BAT` battery %
- **Bottom:** a 10-segment battery bar
- **Always-on display:** plain dim green time in the watch's own font, moved a little each minute (as DotMatrix)

Package id `zwphos01`, app id `phosph01`, its own ids rather than an official face's, so it doesn't replace
anything on the watch. That also means the phone app removes it on sync; see
[DotMatrix's notes](../DotMatrix/README.md#surviving-a-phone-sync) for the official-id workaround.

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, images (all `alpha2bit`), empty `complications`, default theme green |
| `main.js` | Chooses the view (same as DotMatrix) |
| `wf.html` | The face |
| `wf-lowp-q.html` | Always-on view |
| `wf-preview-q.html` | Thumbnail in the face picker |
| `en.json` | Name and description |
| `*-q.png` | Image strips, made by `mockup/make-images.py` (don't edit by hand) |
| `mockup/make-images.py` | Draws every strip (Python 3 + Pillow) |
| `mockup/run-face.js` | Runs `wf.html`'s own JavaScript in Node with sample data and prints the styles it sets |
| `mockup/make-mockup.py` | Draws a mock-up PNG from `wf.html`'s windows and those styles |

To preview after a change:

```
cd mockup
python make-images.py
node run-face.js 11:09 1 1 > styles.json     (time, weather type 0-8, 24 h clock 1/0)
python make-mockup.py styles.json preview.png
```

### Images

All white on transparent, 4 opacity levels only (so `alpha2bit` loses nothing). Each lit block has a 1 px gap
and a faint glow; the time digits and Blip also have scan lines (every third pixel row dimmer).

| Image | Cells | Used for |
| --- | --- | --- |
| `big-q.png` | 10 × (68 × 116) | Time digits 0–9 |
| `bcol-q.png` | 24 × 116 | Time colon |
| `med-q.png` | 49 × (26 × 34) | Date |
| `sml-q.png` | 49 × (19 × 25) | Steps, temperature, readouts |
| `wx-q.png` | 10 × (34 × 34) | Weather types 0–8 (same drawings as DotMatrix), 9 = no data |
| `bat-q.png` | 11 × (160 × 22) | Battery bar, 0–10 lit segments, unlit ones faint |
| `bot-q.png` | 2 × (106 × 126) | Blip: arms down, waving |

`med-q.png` and `sml-q.png` cells: 0–9 digits, 10–35 A–Z, 36 `:`, 37 blank, 38 `-`, 39 degree sign, 40 `%`,
41 `/`, 42 `>`, 43 `.`, 44 arrow up, 45 arrow down, 46 heart, 47 walking figure, 48 block. In `wf.html` strings
the symbols are written `~` degree, `^` arrow up, `_` arrow down, `*` heart, `@` walking figure, `#` block.

### Colour

Every image has class `t-color` **and** an inline colour: bright `#39FF6E`, dim `#1C9A43`. Suunto's own Race 2
face sets a colour on an image this way, but it hasn't been tried in this repo. If the watch ignores it, the
images take the theme colour instead, so choose the green theme for this face. The screen background and the
two divider lines are `<div>`s with `background-color`.

## Data

| Path | Used for | Seen working in |
| --- | --- | --- |
| `/Dev/Time/LocalTime/Min` | Time, date, Blip's pose, which sun time to show | DotMatrix |
| `/Activity/ActivityMonitor/StepsCount` | Steps | DotMatrix |
| `/Weather/Current/ValidWeatherData.weatherType` / `.temp` | Weather icon, temperature | DotMatrix |
| `/Weather/Future/0` … `11.temp` | Today's low / high (with the current temperature), refreshed each hour, one request at a time | A community face (Grid WF for the Vertical 2) |
| `/Outdoor/Sunrise/Today`, `/Outdoor/Sunset/Today` | Next sunrise / sunset | Grid WF |
| `/Device/Power/BatteryLevel` | Battery % and bar | Grid WF |
| `/Activity/Move/-1/HeartRate/Current` | Heart rate | **Only in sports apps during exercise.** Experimental here |

**Heart rate:** no watch face seen so far reads heart rate, and DotMatrix found that an unknown data path can
stop the rest of `onActivate`. So it is requested **last**: if the watch rejects it, only the `HR` line stays at
`---`. To leave it out, set `HR_ON = 0` at the top of `wf.html`'s `onLoad`. If the watch reports something
other than Hz (values under 5 are taken as Hz and multiplied by 60), adjust `onHr`.

**Not available:** a UV index. No data path for it has turned up, so the face doesn't show one.

## Building and installing

The same as DotMatrix (see its README for the editor patch and the command line), with app id `phosph01`:

```
"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" "%USERPROFILE%\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\node_modules\@suunto-internal\suuntoplus-tools\bin\build-app.js" --appID phosph01 --input <this folder> --output <build folder>
```

(with `set ELECTRON_RUN_AS_NODE=1` first). Push it to the watch from VS Code.

## Not tried on the watch yet

- That the build accepts it, and how fast it draws (66 image windows; DotMatrix has 42)
- Inline colours on images, and the full-screen background `<div>`
- The heart rate path, and the forecast / sunrise / sunset / battery paths on the Race S
- The status icons moved to the top (`top:22px`)
