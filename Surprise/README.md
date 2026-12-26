# Surprise watch faces (Suunto Race S)

Five faces for the Suunto Race S (466 × 466 AMOLED, display id `q`), four of them pixel art in squares of 4 px. The ones that were
passed over are on the `surprise-faces` branch. Each has its own folder and its own id, so none replaces another. A sync with the Suunto
phone app may remove them (see [enabling-watch-faces.md](../docs/enabling-watch-faces.md)).

*The pictures are mock-ups from each built face in a simulated watch, not photos.*

| Face | Id | The idea |
| --- | --- | --- |
| **Road trip** | `zwroad01` | A drive with the dog. Every 2,000 steps lead to a new place: city, farm, desert, coast, mountains and, from 10,000, the moon. Each is drawn by day (8 to 17), at dawn and dusk, and by night (20 to 5). The steps are the number plate. A tap drives past all six places |
| **Planets** | `zwplan01` | The eight planets where they really are today, seen from above the sun's north pole, with the moon on its side of the earth and the time in the sun. A flare lights up for every 500 steps. A tap plays the past year |
| **Quest** | `zwqust01` | A hero with a new monster to face for every 1,000 steps, from a blob to the dragon at 10,000, and the treasure at 11,000. The hearts are the watch's battery, the bar is the way to the next level. A tap shows all twelve |
| **Noodle bar** | `zwnood01` | The time is the neon sign of a stall. The guests change by the hour, the cook naps from 2 to 5, and a lantern lights up for every 1,000 steps. A tap lets a day pass |
| **Out loud** | `zwword01` | The time as you would say it, the letters bent to fill the round screen, with HIGH NOON and MIDNIGHT. The exact time, date and steps are in a small line |

![Road trip](RoadTrip/mockup/sample.png)
![The six places](RoadTrip/mockup/places.png)
![Planets](Planets/mockup/sample.png)
![Quest](Quest/mockup/sample.png)
![The twelve monsters](Quest/mockup/monsters.png)
![Noodle bar](NoodleBar/mockup/sample.png)
![Out loud](OutLoud/mockup/sample.png)

In the pictures with three screens: awake, awake with other steps at another hour, and always-on. A short animation plays
on a wake, on a new minute and on a tap. The time is there from the first moment. Always-on is still and moves to a new spot each
minute. All characters, places and lettering were drawn for these faces.

## For the OLED screen

The background is pure black. Counts from the pictures, not battery measurements:

| Face | Light awake, of an all-white screen | Always-on | Pixels on, awake and always-on |
| --- | --- | --- | --- |
| Road trip | 16.4 % on the moon, about 23 % in the mountains by day | 0.89 % | 65 and 2.2 % |
| Planets | 10.0 % | 0.56 % | 40 and 1.7 % |
| Quest | 13.6 % at the mountain, about 18 % in the fields by day | 0.89 % | 56 and 1.9 % |
| Noodle bar | 19.9 % at most | 0.66 % | 67 and 2.4 % |
| Out loud | 11.0 % | 0.84 % | 21 and 2.9 % |

## Making them

`face.py` in each folder holds the layout and script; `art.py` or `scene.py`, where there is one, the drawings. `python face.py` writes that face's images, screens
and manifest: change those, not the files they write. Needs Python 3 with NumPy and Pillow, Node.js, and the owner's
`suunto-face-compiler` next to this repository (or its path in `FACE_COMPILER`).

| In `kit/` | What it does |
| --- | --- |
| `pixel.py` | Pixel art: sprites written as letters, 4 px lettering, colour pictures |
| `ink.py` | The pen of Out loud: lettering as strokes that can be bent |
| `kit.py`, `common.js`, `asleep.js`, `main.js` | Images, windows and screens, and the script that the faces share |
| `styles.js` | Runs a face once, so that the picker shows it at a sample time |
| `build.sh <editor>/extension <face folder>` | Builds the `.wfa` with Suunto's own converter |
| `check.js <face folder> ...` | Reads the built face at every minute of a day, 24- and 12-hour, awake and always-on, and on every date of a year, and compares it with what it should say. Also: no image name shared with another face |
| `shots.js <face> <out.png> <per row> 10:09 a21:41/12 ...` | Draws situations side by side |

Points learned on the way, besides [crashes-and-pitfalls.md](../docs/crashes-and-pitfalls.md):

- An image name takes at most 10 characters before `.png`, `-q` included. No `.wfa` is written otherwise.
- Every image starts with the face's tag and a number (`qst1`). Change the number whenever an image changes, because the watch can
  show another face's image of the same name.
- In colour images (`c64`) the converter stores a row that comes back further down only once, with a mark that no face known to
  work has. `paint()` in `pixel.py` therefore makes every row different, in a square at the rim.

## Not yet tried on the watch

Built and tested without a watch on 25 and 26 Dec 2026. When you first install one, look for how smooth the animation is, whether the
characters sit in the right places, and whether the always-on outlines are bright enough. Out loud (499 KB) and Road trip (316 KB) are larger than any face known to
work, about 280 KB.
