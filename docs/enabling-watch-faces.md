# Making a custom watch face visible

Two things have to be in place before a custom face appears on the watch: watch-face support has to be
turned on in the SuuntoPlus Editor, and the project has to have the files and settings a watch face needs.

## 1. Turn on watch-face support in the SuuntoPlus Editor

SuuntoPlus Editor 1.45.0 (the VS Code extension `suunto.suuntoplus-editor`) can build and simulate watch
faces, but the feature is switched off. A single function in the extension's bundled code returns the flag,
and it returns `false`.

**File:**
`%USERPROFILE%\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\out\out.js`

**Change:** this function appears once, right after the `suuntoplus-tools` require:

```js
// before
function $(){return!1}
// after
function $(){return!0}
```

(`!1` is `false` and `!0` is `true`.) Only that function changes. The one after it, `function Nt(){return!1}`,
must stay as it is.

The flag is called `supportWatchFace` inside the extension. Turning it on enables:
- watch-face projects (`"type": "watchface"`) in the app list, simulator and build commands. Without it
  they're filtered out, so the editor reports **"no suunto plus app found"**;
- the complication simulator;
- the **Watch faces** group in the connected-watch tree;
- the HTML preview for watch faces.

**How to apply it**
1. Close VS Code, or at least stop using the extension.
2. Back up the original: `out.js` → `out.js.bak-original` (this machine already has the backup).
3. Replace the text exactly as shown above. It must occur exactly once.
4. Reload VS Code.

**Things to know**
- **An extension update overwrites `out.js` and undoes the change.** After every update, check the
  version in the folder name and apply the change again. The exact function name (`$`) can change in a
  new version. Search for the function returning `!1` that is used as `const supportWatchFace = …`.
- To undo it, copy `out.js.bak-original` back over `out.js`.
- This only changes the editor on your PC. Nothing on the watch is modified.

## 2. What the project needs

Without these the build fails, or the face builds but never shows in the watch's face picker.

### manifest.json

```json
{
  "name": "{{dial_name}}",
  "description": "{{dial_description}}",
  "type": "watchface",
  "usage": "watchface",
  "watchface": {
    "id": "zw??????",
    "buildTarget": [
      { "variant": "Porvoo",  "isDefault": false },
      { "variant": "Tianjin", "isDefault": false },
      { "variant": "Ulsan",   "isDefault": true  },
      { "variant": "Wismar",  "isDefault": false }
    ]
  },
  "template": [
    { "name": "wf.html",           "displays": ["q"] },
    { "name": "wf-lowp-q.html",    "displays": ["q"] },
    { "name": "wf-preview-q.html", "displays": ["q"] }
  ],
  "image": [ { "name": "example-q.png", "type": "alpha2bit" } ],
  "complications": [],
  "capabilityRequirements": ["feat_zappwf_v4"],
  "defaultTheme": "orange"
}
```

- **`type` and `usage`** must both be `watchface`.
- **`watchface.id`** must be your own unique id: `zw` plus 6 lower-case letters or digits. DotMatrix
  was created as `zwdotm01`, with app id `dotmat01`. Don't reuse the id of a face that's already on the watch.
- **`template`** must list the three views `main.js` can return (see below).
- **`image`** must list every PNG, with its format. The simulator supports `a64`, `alpha2bit`, `alpha8bit`,
  `c64`, `rgba4444` and `tsc6a`, but **not `rgba8888`**.
- **`complications`** is required. Use `[]` for none. Every entry must be used by
  `<import src="{@WF_COMPL n}"/>` in `wf.html`, or the build fails (see the pitfalls doc).
- **`capabilityRequirements`:** `feat_zappwf_v4` worked. The DotMatrix manifest now asks for `feat_zappwf_v5`.
- **Names** come from `en.json` (`dial_name`, `dial_description`).

### main.js

The watch asks `getUserInterface()` which template to show:

```js
function getUserInterface() {
  var view = 'wf';
  switch (+translate('[viewMode]')) {
    case 1: view = 'wf-lowp-{{DISPLAY_ID}}'; break;    // always-on / low power
    case 2: view = 'wf-preview-{{DISPLAY_ID}}'; break; // face picker thumbnail
    default: view = 'wf'; break;                        // normal (viewMode 3 = customize)
  }
  return { template: view };
}
```

### The three templates

| File | Shown | Notes |
| --- | --- | --- |
| `wf.html` | Normal face | Root `<uiView id="wf" class="t-base css-cc" ...>`; include `<import src="#c-helper" />` |
| `wf-lowp-q.html` | Always-on display | Keep it very simple: text only, `<import src="#c-helper-lowp" />`, move the content a few px every minute to protect the AMOLED |
| `wf-preview-q.html` | Face picker | A static thumbnail. No data needed |

## 3. Building and installing

- **Build** from VS Code, or from the command line (useful for agents):
  ```
  set ELECTRON_RUN_AS_NODE=1
  "%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" ^
    "%USERPROFILE%\.vscode\extensions\suunto.suuntoplus-editor-1.45.0\node_modules\@suunto-internal\suuntoplus-tools\bin\build-app.js" ^
    --appID <appid> --input <project folder> --output <output folder>
  ```
  Success ends with `Build successful`; the output is one `<appid>-q-en.wfa` bundle.
- **Install** from VS Code: connect the watch, then deploy the app. On this PC only Bluetooth worked;
  Windows never detected the watch over USB. SuuntoLink doesn't support the Race S, and running it can
  conflict with the editor.
- **Select it** on the watch in the face picker (a deploy normally selects it straight away).
- **The editor log** is at `%APPDATA%\Code\User\globalStorage\suunto.suuntoplus-editor\suuntoplus-editor.log`.
  It shows every request to the watch, the installed apps, and the size of each deployed bundle.
- **Syncing with the Suunto phone app can remove side-loaded faces.** Suunto's editor README says so.
  Re-deploy after a sync.
