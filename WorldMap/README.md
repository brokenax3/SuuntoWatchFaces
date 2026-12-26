# World map watch face (Suunto Race S)

A dotted world map for the Suunto Race S (466 × 466 AMOLED, display id `q`), with a crosshair on where you are, over a big
time made of dots.

![Mock-up on 24 Aug at 10:23: weather and moon, the map with a crosshair, steps, heart rate and body resources, the time between two gauges, the date, sunrise and sunset; the always-on time beside it](mockup/sample.png)

*Mock-ups drawn by `mockup/draw.py` from the face's own code and sample data, not photos of the watch. The place is made up.*

| On the face | What it shows |
| --- | --- |
| Top | Weather (a moon in place of the sun at night), temperature, and today's moon phase |
| Map | One pixel to a degree. The crosshair marks the last position the watch knows, see below |
| Footprints, heart | Steps today, and one heart rate reading each time the screen wakes |
| Two arrows | Body resources, in % |
| Time | Left gauge: battery. Right gauge: body resources |
| Bottom | Date, then sunrise and sunset |
| Always-on | The time in small dots, moved to a new spot each minute |

Icons, crosshair and gauges follow the watch's accent colour. A value that the watch hasn't given shows as `--`, or not at all.

## Where the crosshair comes from

The face reads the watch's own last known position (`/Fusion/Location/GeoCoordinates`) on each wake. Reading it doesn't
switch GPS on, so the crosshair is as fresh as the last time the watch used GPS, for an exercise or in its navigation screens.
If the watch has never given a position, the place of the watch's weather report is used. With neither there is no crosshair.

Nothing about the place is stored in the face or in this folder.

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 11 `alpha2bit` images, an empty `complications` list |
| `main.js` | Chooses the view: `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html`, `wf-lowp-q.html`, `wf-preview-q.html` | The three views, written by `mockup/build-wf.py`: don't edit them |
| `en.json` | Name and description |
| `zwwmap01-q-en.wfa` | The built face, ready to send to the watch |
| `wm4*-q.png` | The images, listed at the top of `mockup/make-images.py`. Their names start with a tag of this face's own, because the watch can show another face's image of the same name; take the next number when an image changes |
| `mockup/map.txt` | The map as text, 6° to a dot. Add or remove land here |
| `mockup/make-map.py` | Writes `map.txt` from Natural Earth's outlines, only needed for another size |
| `mockup/pixels.py` | The line font, icons, time digits and moon |
| `mockup/make-images.py`, `mockup/build-wf.py`, `mockup/template-*.html` | Draw the images; write the views from the script and layout |
| `mockup/check-face.py` | Checks the face against the known Race S limits and reads it back with many times, dates, readings and places |
| `mockup/run-face.js`, `mockup/draw.py`, `mockup/make-samples.py` | Run a view with sample data, draw it, draw this page's picture |

After changing the art or layout, in `mockup`:

```
python make-images.py
python build-wf.py
python check-face.py
python make-samples.py
```

## How it's drawn

Image strips in small clipping windows, as in the other faces: no canvas, no full-screen image or fill, no animation. Each
line of the crosshair is a window as long as the map, moved one way while the line inside slides the other way.

On this branch the map is 49 small windows, one for each stretch of land in a row of dots, so the sea isn't drawn. See
`../OPTIMISED.md`.

| Path | Used for | Asked for |
| --- | --- | --- |
| `/Dev/Time/LocalTime/Min` | Time, date, moon | each wake and minute |
| `/Activity/ActivityMonitor/StepsCount` | Steps | each wake and change |
| `/Device/Measurement/Ohr/HeartRateData.average` | Heart rate | once a wake, then unsubscribed |
| `/Fusion/Location/GeoCoordinates.latitude`, `.longitude` | Crosshair | once a wake, last of all |
| `/Weather/Info.latitude`, `.longitude` | Crosshair, if there is no position | only then |
| `/Weather/Current/ValidWeatherData.weatherType`, `.temp` | Weather | every ten minutes |
| `/Outdoor/Sunrise/Today`, `/Outdoor/Sunset/Today` | Sunrise, sunset | every ten minutes |
| `/Activity/TrainingLab/StressBalance` | Body resources (0–1 or 0–100) | every ten minutes |
| `/Device/Power/BatteryLevel` | Battery | every ten minutes |

The moon phase is worked out from the date and is right to about a degree. South of the equator it's drawn the other way round.

**Light:** about 10 % of a full white screen while awake, and 0.4 % always-on. Everything else is fully black.

## Not yet tried on the watch

This version was built on 25 Dec 2026 with the face compiler and checked with `mockup/check-face.py`, but not yet run on the watch. When you first install it, look for:

1. **The crosshair.** The other faces here don't read the position. The paths are in Suunto's documentation, and a public sports
   app reads them on a Race S, but nobody has shown them working in a watch face. If they don't, there is no crosshair.
2. **The dot and both lines** should meet at the same place.
3. **The year and the moon.** The year is worked out from the watch's clock and weekday.

## Building and installing

See "Building" in `../OPTIMISED.md`, with `--fast`. For Suunto's editor the app id is `zwwmap01`.

With its own id it doesn't replace another face, but the Suunto phone app removes such a face on the next sync. To keep it,
build it under an official face's id, or let Face Sender put it in the place of an installed face.

## Credits

Land outlines: [Natural Earth](https://www.naturalearthdata.com), public domain. The dots, font, icons and digits were drawn
for this face. The place is read as the [Qibla Compass](https://github.com/xhtml-id/suunto-qibla-compass) app does it, in
degrees times 10,000,000.
