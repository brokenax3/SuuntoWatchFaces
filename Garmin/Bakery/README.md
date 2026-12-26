# Bakery watch face (Garmin vívoactive 5)

A Connect IQ port of the Suunto face in [`../../Bakery`](../../Bakery): the same bakery in a slice of bread, for a
390 × 390 AMOLED screen. On the Garmin the duck shows your **Body Battery**.

**Not compiled yet.** It was written without Garmin's SDK, so expect that the first build may need a small fix. The
pictures below are drawn by the face's own code in a stand-in for the watch ([see below](#what-was-checked)); they are not
photos or Garmin's simulator.

![The five ducks and always-on](mockup/preview.png)

![The ducks moving, then touch and hold](mockup/moving.gif)

## The duck

| Body Battery | The duck | The oven |
| --- | --- | --- |
| 81 to 100 | jumps with its wings up | burns |
| 61 to 80 | bakes, as on the Suunto | burns |
| 41 to 60 | takes a coffee break | burns |
| 21 to 40 | is slumped and sweats | glows |
| 0 to 20 | lies flat under a rain cloud | glows |
| no reading | does what it does on the Suunto: it sleeps from 20:00 to 4:00, else it bakes | |

It wears a chef's hat by day and a nightcap from 20:00 to 5:00, in the same five states.

The value is the newest one from `SensorHistory.getBodyBatteryHistory`, which needs the **SensorHistory** permission (in
`manifest.xml`). It is read once a minute and at each wrist raise, only while the screen is awake. The ranges are in
`source/BodyBattery.mc`.

## The rest

| Part | On the Garmin |
| --- | --- |
| Shelves | a bread for every 1,000 steps, up to ten; a wrist raise puts them up one by one |
| Light in the room and window | day 8:00 to 17:00, night 20:00 to 5:00, dawn and dusk between |
| Baking a bread | **touch and hold** in place of a tap: Garmin passes no tap to a watch face on this watch |
| Time, date, steps | the same lettering; the 12 or 24-hour clock follows the watch |
| Always-on | the time in the outline of the slice, at another place each minute |

The squares are 3 px (4 px on the Suunto's 466 px screen), the time's 4 px.

**Battery:** the date, the time, the room, the breads and the steps are drawn once into a bitmap. The other updates of a
wrist raise copy it and draw only the fire and the duck. The movement stops after 3 seconds, and the pictures are given
back when the watch sleeps.

**Always-on:** Garmin turns the screen off when more than 10 % of the pixels are lit, or one is lit for more than 3
minutes. This view lights at most 1.8 %. Every third row of the screen is dark, another one each minute, so no pixel stays
lit for more than 2 minutes.

## Building

You need Garmin's [Connect IQ SDK](https://developer.garmin.com/connect-iq/sdk/) and Java. The SDK Manager asks you
to accept Garmin's agreement and to sign in with a Garmin account. In it, download an SDK, make it the current one, and download the **vívoactive 5** under Devices. Then, in a terminal (Git Bash on Windows):

```
cd Garmin/Bakery
scripts/build.sh                # -> bin/Bakery.prg, and a signing key in local-config/ the first time
scripts/run-simulator.sh        # builds it and opens it on a simulated vívoactive 5
```

Set `CONNECTIQ_KEY=/path/to/developer_key.der` to sign with a key you already have.

To install, connect the watch by USB, copy `bin/Bakery.prg` to `GARMIN/APPS` on it, disconnect, and pick Bakery as the
watch face.

## Changing it

`art/ducks.py` has the ducks. The room, breads and letters come from the Suunto face. `python3 art/make.py` (numpy and
Pillow) writes the pictures and `source/Glyphs.mc`: don't change those by hand. Building needs no Python.

## What was checked

`node mockup/check.js` runs the Monkey C of this folder, turned into JavaScript, with stand-ins for Garmin's API. It passes:

- each Body Battery value from 0 to 100, no value, and empty readings, by day and at night;
- every hour with different steps: the right breads, nothing outside the round screen;
- a wrist raise and a touch and hold end on the same picture as before;
- the cached picture and the direct drawing are the same;
- always-on for a whole day on both clocks, against the two limits above.

It can't see type errors, or what only Garmin's software knows. **To try first:**

1. Does it compile?
2. Does the duck match the Body Battery the watch shows?
3. Does touch and hold reach the face?
4. Is the movement smooth after a wrist raise?
5. Always-on in the simulator, with its heat map.
