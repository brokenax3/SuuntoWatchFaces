# Constellation watch face (Suunto Race S)

A star-chart face for the Suunto Race S (466 × 466 AMOLED, display id `q`). It shows the zodiac constellation of
the current dates, drawn from real star positions, and your steps light it up through the day.

![Mock-up on 22 Dec at 18:15 with a blue theme: Capricornus, two thirds lit, the pole star, the time, date and steps](mockup/sample.png)

*Mock-up drawn by `mockup/make-mockup.py` from the face's own code and sample data, not a photo of the watch.*

- **The constellation:** the zodiac constellation of the dates, north up and east to the left, as it looks in
  the sky. Its name is under it. It changes on the usual zodiac dates:

  | From | Constellation | From | Constellation |
  | --- | --- | --- | --- |
  | 20 Jan | Aquarius | 23 Jul | Leo |
  | 19 Feb | Pisces | 23 Aug | Virgo |
  | 21 Mar | Aries | 23 Sep | Libra |
  | 20 Apr | Taurus | 23 Oct | Scorpius |
  | 21 May | Gemini | 22 Nov | Sagittarius |
  | 21 Jun | Cancer | 22 Dec | Capricornus |

- **Steps light it:** the figure starts the day dim. As your steps add up towards your daily step target, it
  lights from the west (left) edge, and at 100 % the whole figure shines. Steps and the target are under the date.
- **The pole star** on the right shows body resources: five brightness levels (0–19, 20–39, 40–59, 60–79, 80–100 %),
  with the value under it.
- **Time** in thin digits, the colon in the theme colour; **date and temperature** under it.
- **Background stars** are fixed dim dots.
- **Always-on display:** plain time in the watch's own font, moved a little each minute (as DotMatrix).

Colours follow the watch's accent colour: the figure, colon and steps use `t-color`; the time is white; the name,
labels and background stars are grey.

Watch face id `zwcons01`, app id `constl01` (its own ids, so it doesn't replace another face; see
[Phone sync](#phone-sync)).

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 18 `alpha2bit` images, an empty `complications` list |
| `main.js` | Chooses the view: `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html` | The face, written by `mockup/build-wf.py`. Its header comment lists the image sizes |
| `wf-lowp-q.html`, `wf-preview-q.html` | Always-on view and face-picker preview (text only, no images) |
| `en.json` | Name and description |
| `fig00-q.png` … `fig11-q.png` | One figure per constellation, 280 × 196: Aqr, Psc, Ari, Tau, Gem, Cnc, Leo, Vir, Lib, Sco, Sgr, Cap |
| `cov-q.png` | The dimming cover, 280 × 196, black at alpha level 2 of 3 |
| `big-q.png`, `col-q.png` | Time digits 0–9 + blank (cells 46 × 72) and the colon (18 × 72) |
| `sml-q.png` | Small font, cells 11 × 20: 0–9, A–Z, `:`, space, `-`, degree, `%`, `/`, `,`, `.` |
| `pole-q.png` | The pole star, 5 cells of 44 × 44 |
| `dot-q.png` | Background star, 2 cells of 8 × 8 |
| `mockup/make-images.py` | Draws every PNG (Inter fonts in `mockup/fonts`, star data in `mockup/data`) |
| `mockup/build-wf.py` | Writes `wf.html`: the script and every window at its exact position |
| `mockup/check-face.py` | Checks the face against the known Race S limits and runs the script on 95 dates and times |
| `mockup/run-face.js`, `mockup/make-mockup.py` | Draw a mock-up (copies of `docs/tools/` that also take a date and draw the cover) |

After changing the images or layout:

```
python mockup/make-images.py
python mockup/build-wf.py
python mockup/check-face.py
node mockup/run-face.js . 18:15 2026-12-22 6420 0.68 > mockup/styles.json
python mockup/make-mockup.py . mockup/styles.json mockup/sample.png 8AB4FF
```

`run-face.js` takes the time, the date, the step count, body resources (0–1, or `none`) and `1`/`0` for 24 h.

## How it's drawn

Everything is an image strip in a small clipping window, as in DotMatrix: no canvas, no full-screen image.

- All 12 figures sit in one 280 × 196 window, all hidden but the current one. The script picks it from the
  month and day (`START` and `NAME` in `wf.html`) and only touches it when the date changes.
- Above the figure is `cov-q.png`, a black image (class `c-black`) at alpha level 2 of 3. Over the figure it
  leaves a third of the light. Its `left` goes from `0px` (no steps: all dim) to `280px` (target reached: slid
  off, all bright), so the lit part grows from the left.
- On each wake the script requests 6 paths. Placeholders and the background stars are set on the first wake only,
  and `sty()` calls `setStyle` only when a value changes.

### Data (all used by faces that work on this watch)

| Path | Used for |
| --- | --- |
| `/Dev/Time/LocalTime/Min` | Time, date and the constellation |
| `/Activity/ActivityMonitor/StepsCount` | Steps |
| `/Settings/User/Target/Steps` | Step target (how far the cover slides) |
| `/Weather/Current/ValidWeatherData.temp` | Temperature (`Temperature_Fourdigits`) |
| `/Activity/TrainingLab/StressBalance` | Body resources (0–1 or 0–100) |
| `/Hrv/RecoveryData` | Recovery, used when there's no body resources reading |

## Not yet tried on the watch

Built and checked with `mockup/check-face.py` only. When you first install it, look for:

1. **The dimming cover.** Before you reach your step target, the right part of the figure should be dim, not
   gone. If the unlit part is fully black, the watch draws `c-black` images without their transparency: make
   `cov-q.png` 1 alpha level instead of 2 (in `make-images.py`), or report back. If the whole figure is bright
   with few steps, the cover isn't drawn at all.
2. **Speed.** The 12 figure images are about 165 KB together, though only one is shown. If the face is slow to
   wake, the watch may be loading all 12; they can be combined into fewer, smaller images.
3. **The default theme** is `blue`. If the build rejects it, use `orange`, `green` or `red`, which other faces in
   this repository use.

## Building and installing

As DotMatrix (see `../DotMatrix/README.md` and `../docs/enabling-watch-faces.md`), with app id `constl01`:

```
--appID constl01 --input <this folder> --output <build folder>
```

### Phone sync

With its own ids the face doesn't replace Race 2, the Pip-Boy face or Modern analog, but the Suunto phone app
removes a side-loaded face with its own id on the next sync. To keep it through syncs, build it under an official
face id as DotMatrix explains (`zwxa3h01` replaces whatever is installed under the Race 2 id, `zw6qqp01` replaces
Modern analog, whose backup is in `../ModernAnalog/`).

## Credits

- Star positions and magnitudes: [d3-celestial](https://github.com/ofrohn/d3-celestial) data by Olaf Frohn
  (BSD 3-Clause, `mockup/data/LICENSE-d3-celestial.txt`), from the Hipparcos catalogue.
- Fonts: Inter by The Inter Project Authors (SIL Open Font License 1.1, `mockup/fonts/Inter-OFL.txt`).
