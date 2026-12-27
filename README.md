# Sagaon bungalow in 3D

Plan A of the new floor plans as a full 3D model: ground floor, upper floor with 3 bedrooms and 2 walk-in closets, and one staircase that goes up to the open roof.

| File | What it is |
|---|---|
| `bungalow_plan_a.blend` | The finished model. Open it in Blender 5.3 or newer. Everything is inside the file. |
| `browser/Sagaon_Bungalow_Plan_A.html` | The same house for any web browser, on a phone or computer. One file, nothing to install. |
| `plans/plan_a.json` | The plan itself: walls, doors, windows, rooms and stairs, in inches. |

## Look at it

**In Blender (Mac or PC):** install Blender from [blender.org/download](https://www.blender.org/download/), then double-click `bungalow_plan_a.blend`.

- Hold the middle mouse button to turn, scroll to zoom. On a trackpad, use two fingers to turn and pinch to zoom.
- The cameras are in the **Cameras** collection. Select one and choose View > Cameras > Set Active Object as Camera.
- Press `Z` and pick **Rendered** to see real light. Press `F12` to make a finished picture.
- To look inside from above, untick **Roof and stair hall** and **Ceiling lights** in the list at the top right.

**In a browser:** open `browser/Sagaon_Bungalow_Plan_A.html`.

## Make the 2-minute walkthrough video

The camera walk is in `blender/walk.py`. Rendering takes many hours, so it can be split across two Macs and stopped at any time. Finished frames are kept.

On the MacBook:

```sh
cd ~/code/sagaon-bungalow-3d && ./run.sh video mac
```

On the Mac Mini:

```sh
cd ~/code/sagaon-bungalow-3d && ./run.sh video mini
```

Each Mac shows how long its share still needs. Press Ctrl+C to stop, and run the same line again to carry on. A Mac that finishes early starts on the other one's frames.

When both are done, on the MacBook (`mini` is the Mini's name on the network, with Remote Login on):

```sh
./run.sh join mini
```

Without Remote Login, copy the files from the Mini's `renders/video` folder into the same folder on the MacBook, then run `./run.sh join`. The video ends up in `renders/`.

## Change it and build it again

The same commands work on a Mac and on a Linux machine without a screen, so the work can move between the two. GitHub holds the main copy.

```sh
./run.sh setup                                  # once
./run.sh model                                  # plan -> 3D shapes, with checks for overlaps and blocked doors
./run.sh blend                                  # 3D shapes -> bungalow_plan_a.blend
./run.sh pictures --cam 10,21 --samples 512     # pictures into renders/, uses the Mac's graphics chip
./run.sh web                                    # the browser version (see the note)
```

Note: `./run.sh web` works out the light with Embree and has only been run on Linux so far.

| Folder | Inside |
|---|---|
| `plans/` | the plan data |
| `model/` | code that turns the plan into walls, stairs, furniture, the outside and the garden |
| `blender/` | code that builds the Blender file: materials, sky, lamps, cameras, cloth |
| `web/` | the browser version |
| `assets/` | textures, trees, cloth and the list of ready-made models |

`assets/cache/` is not stored here. The build downloads those files from Poly Haven when it needs them.

## What to keep in mind

- This is for choosing a layout. An engineer still has to check the structure: the new floor over the living room, the stair openings, the balconies and the roof.
- Plan A is not final. To try another plan, copy `plans/plan_a.json`, change it, and run with `PLAN=plan_b ./run.sh model`. The furniture positions are in `model/scene.mjs`.
- The look of the outside is a first idea based on the reference photo.

## Credits

Furniture, plants, scanned materials and the sky are from [Poly Haven](https://polyhaven.com) and are free to use for anything (CC0). The full list is in `assets/manifest.json` and `model/textures.py`.
