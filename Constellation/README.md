# Constellation watch face (Suunto Race S)

A pixel-art night sky for the Suunto Race S (466 × 466 AMOLED, display id `q`). It shows the zodiac constellation of
the current dates, drawn from real star positions, and your steps light it up through the day.

![Mock-up on 25 Dec at 18:15 with a blue theme: Capricornus, partly lit, over the Milky Way, with pixel lettering](mockup/sample.png)

*Mock-ups drawn by `mockup/draw.py` from the face's own code and sample data, not photos of the watch.*

- **The constellation:** the zodiac constellation of the dates, north up and east to the left, as in the sky, with its
  sign and name under it. A star's size follows its real brightness, and its colour is its real one: blue-white,
  yellow-white or orange (Aldebaran and Antares, for example).
- **Steps light it:** stars start as dim outlines joined by dim dashes. As your steps add up towards your daily step
  target, stars and lines light up from the left (east), and at 100 % the whole figure shines.
- **The pole star** on the right shows body resources: five sizes (0–19, 20–39, 40–59, 60–79, 80–100 %), with the value
  under it.
- **Time** in chunky pixel digits with a shadow in the theme colour, then **date and temperature**, then **steps and
  target**, all in a 5 × 7 pixel font.
- **Behind it:** a dithered Milky Way and small fixed stars.
- **Always-on display:** the time as outlined pixel digits, moved to a new spot each minute.

Everything sits on one grid of 3 × 3 px "big pixels". The lines, sign, shadow, steps and pole star follow the watch's
accent colour; the constellation's stars and the Milky Way keep their own colours.

![All twelve constellations at different step counts and theme colours](mockup/all-figures.png)

| From | Constellation | From | Constellation |
| --- | --- | --- | --- |
| 20 Jan | Aquarius | 23 Jul | Leo |
| 19 Feb | Pisces | 23 Aug | Virgo |
| 21 Mar | Aries | 23 Sep | Libra |
| 20 Apr | Taurus | 23 Oct | Scorpius |
| 21 May | Gemini | 22 Nov | Sagittarius |
| 21 Jun | Cancer | 22 Dec | Capricornus |

Watch face id `zwcons01`, app id `constl01` (its own ids, so it doesn't replace another face; see
[Phone sync](#phone-sync)).

## Files

| File | What it is |
| --- | --- |
| `manifest.json` | App type `watchface`, templates, 12 `alpha2bit` images, an empty `complications` list |
| `main.js` | Chooses the view: `wf`, `wf-lowp-q` (always-on) or `wf-preview-q` (face picker) |
| `wf.html`, `wf-lowp-q.html`, `wf-preview-q.html` | The three views, written by `mockup/build-wf.py`: don't edit them |
| `en.json` | Name and description |
| `fig0-q.png` … `fig3-q.png` | The figures' lines, three to an image, 282 × 192 each |
| `star-q.png`, `pole-q.png`, `dot-q.png` | The constellation's stars (33 × 33 cells), the pole star (45 × 45), background stars (15 × 15) |
| `sky-q.png`, `sign-q.png` | Milky Way tiles (78 × 78), zodiac signs (27 × 27) |
| `big-q.png`, `aod-q.png`, `txt-q.png` | Time digits and their outlines (54 × 72), the 5 × 7 font (18 × 21) |
| `mockup/pixels.py` | The art as text: both fonts, the stars and the signs. Change a letter or a star here |
| `mockup/make-images.py` | Draws every PNG from that art and the star data in `mockup/data` |
| `mockup/template-*.html`, `mockup/build-wf.py` | The script and layout, and what fills in the positions |
| `mockup/check-face.py` | Checks the face against the known Race S limits and runs it on 120 dates, times and step counts |
| `mockup/run-face.js`, `mockup/draw.py` | Run a view with sample data and draw it |

After changing the art or layout:

```
cd mockup
python make-images.py
python build-wf.py
python check-face.py
node run-face.js .. 18:15 2026-12-25 6420 0.68 > styles.json
python draw.py ../wf.html styles.json sample.png 8AB4FF
```

`run-face.js` takes the time, the date, the step count, body resources (0–1, or `none`), `1`/`0` for 24 h and the view.

## How it's drawn

Image strips in small clipping windows, as in the other faces: no canvas, no full-screen image or fill.

- **Stars** are a pool of 29 windows (13 blue-white, 11 yellow-white, 5 orange), moved into place when the constellation
  changes. Each holds a coloured glow and a white core; unused ones are hidden.
- **Lit lines** are a second copy of the dim ones in the theme colour. Its window slides right as the steps add up while
  the image inside slides left by the same amount, so the lines stay put and the lit part grows.
- **Text lines** sit in a box that slides to centre them.
- Each wake requests 5 paths, and `sty()` calls `setStyle` only when a value changes.

| Path | Used for |
| --- | --- |
| `/Dev/Time/LocalTime/Min` | Time, date and the constellation |
| `/Activity/ActivityMonitor/StepsCount` | Steps |
| `/Settings/User/Target/Steps` | Step target |
| `/Weather/Current/ValidWeatherData.temp` | Temperature (`Temperature_Fourdigits`) |
| `/Activity/TrainingLab/StressBalance` | Body resources (0–1 or 0–100) |

The first version of this face couldn't have worked: it had 18 images (the build takes 16 for a display) and asked for
`/Hrv/RecoveryData`, which stops the script on the Race S. `check-face.py` now checks both.

## Not yet tried on the watch

Checked with `mockup/check-face.py` only, not built. When you first install it, look for:

1. **The lit lines** should sit exactly on the dim ones. If they're shifted or missing, the watch doesn't move a window
   and its image together as expected.
2. **Speed.** The face has 164 image windows, about 110 of them shown at a time (the Pip-Boy face has about 155). If
   waking feels slow, take out the Milky Way (the `sky-q.png` windows) first: it's the largest part that is only
   decoration.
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

- Star positions, magnitudes and colours: [d3-celestial](https://github.com/ofrohn/d3-celestial) data by Olaf Frohn
  (BSD 3-Clause, `mockup/data/LICENSE-d3-celestial.txt`), from the Hipparcos catalogue.
- The fonts, signs and stars were drawn for this face.
