# Five surprise watch faces (Suunto Race S)

Five faces that have nothing in common but their pen, for the Suunto Race S (466 × 466 AMOLED, display id `q`).
Each has its own folder and its own id, so none replaces another. A sync with the Suunto phone app may remove them.

*The pictures are mock-ups from each built face in a simulated watch, not photos.*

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
| `kit.py`, `common.js`, `asleep.js`, `main.js` | Images, windows and screens, and the script that all five share |
| `styles.js` | Runs a face once, so that the picker shows it at 10:09 |
| `build.sh <editor>/extension <face folder>` | Builds the `.wfa` with Suunto's own converter |
| `check.js <face folder> ...` | Reads the built face at every minute of a day, 24- and 12-hour, awake and always-on, and on every date of a year, and compares it with what it should say. Also: no image name shared with another face |
| `shots.js <face> <out.png> <per row> 10:09 a21:41/12 ...` | Draws situations side by side |

Points learned on the way, besides [docs/crashes-and-pitfalls.md](../docs/crashes-and-pitfalls.md):

- An image name takes at most 10 characters before `.png`, `-q` included. Build output says so, and no `.wfa` is written.
- Every image starts with the face's tag and a number (`dnd1`): change the number whenever an image changes, because the
  watch can show another face's image of the same name.
- Colour images (`c64`) with only a few colours came out of the converter with row marks that the face compiler can't read and no
  face known to work has. So all images here are `alpha2bit`.

## Not yet tried on the watch

Built on 25 Dec 2026 and tested without a watch. When you first install one, look for:

1. **Speed:** how smooth the animations are. Two wheels moves the most at once.
2. **Size:** Out loud (499 KB) and Threadwork (436 KB) are the largest files so far. The largest known to work is about 280 KB.
3. **Positions:** the pictures inside an image are placed by the screen file, not by the script. A face with wrong or repeated
   pieces would mean the watch ignores that.
4. **Always-on:** whether the thin lines are bright enough.
