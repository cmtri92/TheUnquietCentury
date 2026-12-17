# The Unquiet Century

An original grand strategy game that starts on 1 January 2000. Lead any of 173 countries through the modern era: run the economy, arms production, research, politics, intelligence and diplomacy, and command armies, fleets and air forces on a 3D world map.

It runs in the browser on Windows, Mac, Android and iOS. There is nothing to install and no build step.

![The title scene](art/renders/s_title.png)

## Play

**From this folder.** Browsers block pages opened straight from disk from loading their own data, so start a small web server:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

**Offline, one file.** Open [`offline/The-Unquiet-Century.html`](offline/The-Unquiet-Century.html) in a browser. It holds the whole game and needs no server.

**On the web.** The repository root is a finished static site, so GitHub Pages or any static host can serve it as it is.

## Controls

| | Mouse and keyboard | Touch |
|---|---|---|
| Move the map | Drag, arrows or WASD | Drag |
| Zoom | Wheel, + and − | Pinch |
| Select units | Click, or Shift-drag for several | Tap, or the dashed-square button |
| Give an order | Right-click | Tap the target |
| Pause and speed | Space, 1 to 5 | The clock buttons |
| Cheats | C, or Menu, Cheats | Menu, Cheats |

Cheats are switches for your own country only: endless money, recruits, fuel, steel and weapons, invincible forces and buildings, instant building and research, faster troops and clock, and more. They are stored in the save. Switching one off brings the old treasury and stocks back.

## Layout

| Path | What it holds |
|---|---|
| `index.html`, `css/`, `fonts/` | The page and its look |
| `js/data.js` | Countries, technologies, programmes, events |
| `js/sim.js`, `js/systems.js`, `js/ai.js` | The simulation. No browser code, so it also runs in Node |
| `js/cheats.js`, `js/cheatmenu.js` | Cheat rules and the cheat screen |
| `js/map.js`, `js/models.js` | WebGL 2 map, 3D models, effects |
| `js/ui.js`, `js/panels.js`, `js/screens.js` | Interface |
| `js/sound.js` | Music and effects, composed and synthesised by code |
| `js/loader.js`, `js/main.js` | Loading and start |
| `data/` | Regions, borders and packed 3D models |
| `img/` | Pictures the game uses |
| `art/renders/` | Full-size renders |
| `tools/art/` | Blender scripts that model and render all the artwork |
| `tools/map/` | Script that generates the regions |
| `offline/` | The one-file build |
| `tests/` | Automated checks and saves from earlier editions |

The scripts share one global scope and load in the order listed in `index.html`.

## Change and test

After changing anything the game loads, rebuild the one-file version:

```
python3 tools/build_offline.py
```

If you add, remove or rename a picture, update the `PICS` list in `js/loader.js` too.

```
node tests/simulation.js      # 25-year runs, old saves, war lengths
python3 tests/browser.py      # plays both builds at desktop and phone size
```

The browser test needs `pip install playwright` and `playwright install chromium`.

To render the artwork again, run the scripts in `tools/art/` with Blender's `bpy` module (`pip install bpy`): `run.py`, `scenes.py`, `faces.py`, `flags.py`, then `web.py` for the game's images and `bake.py` for the map models. They write to `tools/art/`. Copy the pictures into `img/`, `mesh.json` to `data/models.json`, and wrap `mesh.bin` as base64 in `data/model-data.json` (same shape as the current file). `flags.py` and the map script also need the source files named in [CREDITS.md](CREDITS.md), placed in a `dl/` folder next to the script.

## Notes

Saves stay in the player's browser. Use "Save to a file" where it is offered to move one between devices. History is simplified for play, and borders are approximate and take no position on disputes.
