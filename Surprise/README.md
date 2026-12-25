# Surprise watch faces (Suunto Race S)

Faces that have little in common, for the Suunto Race S (466 × 466 AMOLED, display id `q`).
Each has its own folder and its own id, so none replaces another. A sync with the Suunto phone app may remove them.

*The pictures are mock-ups from each built face in a simulated watch, not photos.*

The second round, of 26 Dec 2026 (Malaysian time), with Out loud kept from the first:

| Face | Id | The idea |
| --- | --- | --- |
| **Road trip** | `zwroad01` | A drive with the dog. Every 2,000 steps lead to a new place: city, farm, desert, coast, mountains and, from 10,000, the moon. Each is drawn by day (8 to 17), at dawn and dusk, and by night (20 to 5). The steps are the number plate. A tap drives past all six places |
| **Planets** | `zwplan01` | In 4 px squares like Road trip: the eight planets where they really are today, seen from above the sun's north pole, with the moon on its side of the earth and the time in the sun. A flare lights up for every 500 steps. A tap plays the past year |
| **Ribbon** | `zwribn01` | Digits folded from two striped ribbons, warm for the hours and cool for the minutes |
| **Rose window** | `zwrose01` | Stained glass with a petal for every hour, noon at the top, in the colours of the day's light. The hour's petal is lit, and a flower opens for every 1,000 steps, up to 12 |
| **Out loud** | `zwword01` | The time as you would say it: see below |

![Road trip](RoadTrip/mockup/sample.png)
![The six places](RoadTrip/mockup/places.png)
![Planets](Planets/mockup/sample.png)
![Ribbon](Ribbon/mockup/sample.png)
![Rose window](RoseWindow/mockup/sample.png)

The first round, of 25 Dec 2026:

| Face | Id | The idea |
| --- | --- | --- |
| **Dandelion** | `zwdand01` | Sixty seeds at the full hour, and one flies off every minute. The stem is the colon. A flower opens in the grass for every 1,000 steps |
| **Two wheels** | `zwgear01` | Hours on one wheel, minutes on the other, and the time where their teeth meet. What was and what comes next sit round the rims |
| **Threadwork** | `zwthrd01` | Straight threads that together draw a flower with as many petals as the hour, in the hour's colour. Sixty nails round the rim count the minutes |
| **Out loud** | `zwword01` | The time as you would say it, the letters bent to fill the round screen, with HIGH NOON and MIDNIGHT. The exact time, date and steps are in a small line |
| **Munch** | `zwmunc01` | A creature that eats the minutes: it chews, and the next one is in its mouth. Its left eye looks where the hour hand would point, its right eye where the minute hand would. Heavy lids from 22 to 6, brows that rise with your steps, stars in its eyes from 10,000 |

![Dandelion](Dandelion/mockup/sample.png)
![Two wheels](TwoWheels/mockup/sample.png)
![Threadwork](Threadwork/mockup/sample.png)
![Out loud](OutLoud/mockup/sample.png)
![Munch](Munch/mockup/sample.png)

Awake, awake later with 11,200 steps, and always-on. A short animation plays on a wake, on a new minute and on a tap: seeds
sail off, the wheels turn, the flower is woven, the last word comes up, Munch blinks or chews. The time is there from
the first moment. Always-on is still and moves to a new spot each minute.

All art and lettering was drawn for these faces.

## For the OLED screen

The background is pure black. Highest values from `kit/check.js`, at 12,000 steps:

| Face | Light awake, of an all-white screen | Always-on | Pixels on, awake and always-on |
| --- | --- | --- | --- |
| Road trip | 16.4 % on the moon at 12,000 steps, about 23 % in the mountains by day | 0.89 % | 65 and 2.2 % |
| Planets | 10.0 % | 0.56 % | 40 and 1.7 % |
| Ribbon | 16.0 % | 0.53 % | 40 and 2.2 % |
| Rose window | 13.4 % | 0.59 % | 63 and 2.7 % |
| Dandelion | 5.7 % | 0.53 % | 17 and 2.9 % |
| Two wheels | 5.9 % | 0.51 % | 14 and 2.9 % |
| Threadwork | 7.0 % | 0.61 % | 19 and 1.9 % |
| Out loud | 11.0 % | 0.84 % | 21 and 2.9 % |
| Munch | 9.4 % | 0.67 % | 18 and 3.4 % |

These are counts from the pictures, not battery measurements.

## Making them

`face.py` in each folder writes that face's images, screens and manifest: change it, not the files it writes. Needs Python 3 with
NumPy and Pillow, Node.js, and [suunto-face-compiler](https://github.com/brokenax3/suunto-face-compiler) next to this
repository (or its path in `FACE_COMPILER`).

| In `kit/` | What it does |
| --- | --- |
| `ink.py` | The pen: lettering and lines as strokes that can be bent, with the four levels of `alpha2bit` |
| `kit.py`, `common.js`, `asleep.js`, `main.js` | Images, windows and screens, and the script that all faces here share |
| `styles.js` | Runs a face once, so that the picker shows it at 10:09 |
| `build.sh <editor>/extension <face folder>` | Builds the `.wfa` with Suunto's own converter |
| `check.js <face folder> ...` | Reads the built face at every minute of a day, 24- and 12-hour, awake and always-on, and on every date of a year, and compares it with what it should say. Also: no image name shared with another face |
| `shots.js <face> <out.png> <per row> 10:09 a21:41/12 ...` | Draws situations side by side |

Points learned on the way, besides [docs/crashes-and-pitfalls.md](../docs/crashes-and-pitfalls.md):

- An image name takes at most 10 characters before `.png`, `-q` included. Build output says so, and no `.wfa` is written.
- Every image starts with the face's tag and a number (`dnd1`): change the number whenever an image changes, because the
  watch can show another face's image of the same name.
- In colour images (`c64`) the converter stores a row that comes back further down only once, with a mark that the face compiler
  can't read and no face known to work has. Road trip's pictures therefore have no row twice: `scene.py` changes a square at
  the rim where it has to. All other images are `alpha2bit`.

## Not yet tried on the watch

Built on 25 and 26 Dec 2026 and tested without a watch. When you first install one, look for:

1. **Speed:** how smooth the animations are. Two wheels and Planets move the most at once.
2. **Size:** Out loud (499 KB) and Threadwork (436 KB) are the largest files so far. The largest known to work is about 280 KB. Road trip (316 KB) and Ribbon (298 KB) are a little over it.
   Road trip's colour pictures are also taller (252 px) than any that has run on the watch.
3. **Positions:** the pictures inside an image are placed by the screen file, not by the script. A face with wrong or repeated
   pieces would mean the watch ignores that.
4. **Always-on:** whether the thin lines are bright enough.
