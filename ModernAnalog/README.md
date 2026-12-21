# Modern analog face (backup)

This folder is for a backup of the **official Modern analog watch face** that came on the Suunto Race S,
package id **`zw6qqp01`**.

Keep the official bundle here as `zw6qqp01.wfa` (alongside this file), the way the official Race 2 face is kept
in `../Race2/zwxa3h01.wfa`. It is **not** in the repository yet, because the package only lives on the watch;
download it once from the watch as below and it will be safe here.

## Why

A custom face built under an official face id replaces that face on the watch — DotMatrix and Fallout Pip-Boy
both use the Race 2 id `zwxa3h01`, so they replace Race 2. The official faces cannot be re-downloaded from
Suunto, so keep a copy before you replace one. `zw6qqp01` is the other official face id the watch reports
(see `docs/enabling-watch-faces.md`), so if a face is ever built under it, this backup is how the Modern analog
face comes back.

## Downloading the backup from the watch

1. Connect the watch in VS Code (Bluetooth; USB was never detected on this PC).
2. Open the SuuntoPlus view and expand the watch's app list.
3. Find the **Modern analog** face (id `zw6qqp01`) and use its **Download** command
   (`suuntoplus.downloadApp`).
4. Save the downloaded `.wfa` here as `zw6qqp01.wfa`.

The editor's log (`%APPDATA%\Code\User\globalStorage\suunto.suuntoplus-editor\suuntoplus-editor.log`) lists the
installed packages with their ids and types if you need to confirm which one is `zw6qqp01`.

## Restoring it

Use VS Code's **Add SuuntoPlus Binary to Watch** command with `zw6qqp01.wfa`. Remove any custom face installed
under `zw6qqp01` first, then deploy this bundle.
