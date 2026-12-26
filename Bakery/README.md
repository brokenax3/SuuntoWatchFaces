# Bakery watch face (Suunto Race S)

A small bakery inside a slice of bread, in 4 px squares, for the Suunto Race S (466 × 466 AMOLED, display id `q`). A duck
bakes there, and the shelves get one more bread for every 1,000 steps.

![At 9:41 with 4,240 steps, at 21:15 with 10,320, and always-on](mockup/sample.png)
![A tap bakes a bread](mockup/tap.gif)

*Drawn from the built face in a simulated watch, not photos.*

- **The shelves** hold ten breads, from a roll at 1,000 steps to a melon pan at 10,000. The ones to come are shadows.
- **The baker** works from 4:00 to 20:00, then sleeps while the oven glows.
- **The light** in the room and the window: day from 8:00 to 17:00, night from 20:00 to 5:00, dawn and dusk between.
- **A wake** puts the breads on the shelves one by one while the fire flickers. **A tap** bakes a bread, also at night.
- **Time**, **date** and **steps**. **Always-on:** the time in the outline of the slice, at a new spot each minute.

All the art was drawn for this face. Id `zwbake01`, its own, so it replaces nothing. A sync with the Suunto phone app may
remove it.

## For the OLED screen

Highest values from `Surprise/kit/check.js` at 12,000 steps, as a share of the light of an all-white screen: 16.0 % awake,
0.88 % always-on. These are counts from the pictures, not battery measurements.

## Changing it

`art.py` draws the room, the breads and the baker. `face.py` has the layout and the script, and writes the images, screens
and manifest: change these two, not the files they write. The rest comes from [Surprise/kit](../Surprise/README.md#making-them),
which says what it needs.

```
python face.py
sh ../Surprise/kit/build.sh <editor>/extension "$PWD"
node ../Surprise/kit/check.js "$PWD"
node mockup/check.js
```

`mockup/check.js` checks the breads, the baker and the light at every hour, and that a tap leaves nothing behind. When an image
changes, raise the number in the tag `bak1` in `face.py`: the watch can show another face's image of the same name.

## Not yet tried on the watch

Built on 26 Dec 2026 and tested without a watch. Look for smooth movement on a tap, wrong or repeated pieces, and whether
the always-on lines are bright enough.
