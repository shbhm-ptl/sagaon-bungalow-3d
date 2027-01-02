# Sagaon bungalow in 3D

The house as a full 3D model: ground floor, upper floor with 3 bedrooms, and one staircase that goes up to the roof terrace. The current plan is **Plan 10** with **Roof 5** and the original balconies (white stone posts, black iron railing): the engineer's own ground floor, 11'-6" ceilings and three suites upstairs. Plan 9 and Plans A to H came before it.

| File | What it is |
|---|---|
| `bungalow_plan_a.blend` | The finished model of Plan A. Open it in Blender 5.3 or newer. Everything is inside the file. |
| `plans/plan_10.json`, `plans/Plan_10.pdf` | Plan 10, as numbers and as a set of ten drawing sheets for the engineer (list below). `plans/NOTES.md` lists what was decided. |
| `browser/Sagaon_Bungalow_Plan_10.html` | Plan 10 in 3D for any web browser, on a phone or computer. One file, nothing to install. |
| `plans/plan_9.json`, `plans/Plan_9.pdf`, `browser/Sagaon_Bungalow_Plan_9.html` | Plan 9, the same three things. |
| `browser/Sagaon_Bungalow_Plan_A.html` | Plan A in 3D for any web browser. |
| `plans/plan_a.json` | The plan itself: walls, doors, windows, rooms and stairs, in inches. |

## Look at it

**In Blender (Mac or PC):** install Blender from [blender.org/download](https://www.blender.org/download/), then double-click `bungalow_plan_a.blend`.

- Hold the middle mouse button to turn, scroll to zoom. On a trackpad, use two fingers to turn and pinch to zoom.
- The cameras are in the **Cameras** collection. Select one and choose View > Cameras > Set Active Object as Camera.
- Press `Z` and pick **Rendered** to see real light. Press `F12` to make a finished picture.
- To look inside from above, untick **Roof and stair hall** and **Ceiling lights** in the list at the top right.

**Online:** the latest version is always at https://claude.ai/artifact/LvHh1bgxxLZD9tEAjgm3QK (artifact id a14e56fe-c20b-4c1e-8825-c627eb19abe0). Every update goes to this same page, never a new one.

**In a browser:** open `browser/Sagaon_Bungalow_Plan_10.html`.

## Plans 13, 14 and 15 (not picked yet)

```
python3 tools/drawings/sheets13.py    # plans/Plans_13_14_15.pdf and pictures in out/drawings/options13/
python3 tools/drawings/check13.py     # areas, doors, furniture, bathroom rules
```

It needs `python3 -m pip install reportlab shapely` and poppler (`brew install poppler`). Walls, rooms and furniture are in `tools/drawings/plans13.py`.

## Film the quick walkthrough of Plan 10

```
./run.sh web     # only if out/ does not have the browser version yet
./run.sh film
```

This films the browser version, not Blender: 2 minutes at 1280 x 720. It takes about an hour on a small computer without a graphics card and should be faster on a Mac. It needs Google Chrome, ffmpeg and `python3 -m pip install playwright`. Finished scenes are kept, so you can stop it and start it again. The video ends up in `renders/`. The camera path is the list at the top of `web/film.py`.

## Make the 2-minute walkthrough video in full quality

The camera walk is in `blender/walk.py`. Rendering takes many hours, so up to three Macs can share it, and each one can be stopped at any time. Finished frames are kept.

```sh
./run.sh video mac      # MacBook: two of every five frames
./run.sh video work     # second laptop: another two of every five
./run.sh video mini     # Mac Mini: the fifth one
```

Each Mac shows how long its share still needs. Press Ctrl+C to stop, and run the same line again to carry on. A Mac that finishes its share goes on with the frames of the others, so it also works with only two of them.

When they are done, bring the frames together on one Mac. `mini` is a Mac's name on the network (with Remote Login on). For a Mac without Remote Login, copy its `renders/video` folder over and give the place where it landed:

```sh
./run.sh join mini ~/Downloads/video
```

If frames are missing it says how many, and `./run.sh video` makes just those. The video ends up in `renders/`.

## The drawing set

`plans/Plan_10.pdf` has ten sheets in A1. The scales also work on A3, at half the size: 1:50 becomes 1:100.

| Sheet | Drawing |
|---|---|
| A-00 | Cover, areas and main sizes |
| A-01 | Ground floor plan, furniture, room list, doors and windows |
| A-02 | Upper floor plan, the same |
| A-03 | Roof plan: terrace, drains, solar panels, stair room, tank room |
| A-04 | Elevations: front, back, left, right |
| A-05 | Sections: four cuts through the house |
| A-06 | Stairs, roof edge, balcony edge, open frame, floor layers |
| A-07 | Doors and windows |
| A-08 | Water, waste, rain and power |
| A-09 | Points for the engineer: rule check, beams to plan, open questions |

`./run.sh drawings` makes it again after a change. The elevations and sections are drawn from the 3D model, the plans and lists from `plans/plan_10.json`, so they always match. The version number and the list of versions are in `plans/plan_10.json` too: raise them with every change. The furniture in the plans comes from `plan10()` in `tools/drawings/options.py`, the sheets from `tools/drawings/set10.py`. The cover picture is `tools/drawings/cover_10.jpg`, rendered in Blender.

## Plans 11 and 12

`plans/Plans_10_11_12.pdf` shows three upper floors on the engineer's own ground floor, with 11'-6" ceilings, Roof 5 and three balcony styles. Plan 10 was picked from these on 28 December 2026. Plans 11 and 12 are drawings only.

- `./run.sh options` draws the sheets again (`tools/drawings/options.py`, plan pictures in `out/drawings/options/`).
- To try another balcony on Plan 10, put one of these in front of `./run.sh model`: `BALCONY=1` glass with terracotta corners, `2` cream screens with dark slats, `3` terracotta screens, `5` white stone balusters.

## Change it and build it again

The same commands work on a Mac and on a Linux machine without a screen, so the work can move between the two. GitHub holds the main copy.

```sh
./run.sh setup                                  # once
./run.sh model                                  # plan -> 3D shapes, with checks for overlaps and blocked doors
./run.sh blend                                  # 3D shapes -> bungalow_plan_10.blend
./run.sh pictures --cam 10,21 --samples 512     # pictures into renders/, uses the Mac's graphics chip
./run.sh web                                    # the browser version (see the note)
./run.sh drawings                               # the drawing set, plans/Plan_10.pdf
```

Note: `./run.sh web` works out the light with Embree and has only been run on Linux so far.

| Folder | Inside |
|---|---|
| `plans/` | the plan data |
| `model/` | code that turns the plan into walls, stairs, furniture, the outside and the garden |
| `blender/` | code that builds the Blender file: materials, sky, lamps, cameras, cloth |
| `web/` | the browser version |
| `tools/drawings/` | code that makes the drawing set |
| `assets/` | textures, trees, cloth and the list of ready-made models |

`assets/cache/` is not stored here. The build downloads those files from Poly Haven when it needs them.

## Names

Nothing is ever called "new". Plans, roofs and rooms have a number that stays the same, and each change to a plan raises its version.

- Ground floor: Bedroom 1 (back left), Bedroom 2 (front right), Bathroom 1 (guests, also for bedroom 1), Bathroom 2 (bedroom 2). Plan 9 also has Storage 1; in Plan 10 the space under the stairs is closed and used instead.
- Upper floor: Bedroom 3 (back right), Bedroom 4 (front right), Bedroom 5 (front left), Storage 2 (back left), pooja. A bathroom, walk-in closet or balcony has the number of its bedroom. Balcony 6 is the one at storage 2.

## What to keep in mind

- This is for choosing a layout. An engineer still has to check the structure: the floor over the living room, the stair openings, the balconies and the roof.
- Plan 10 is what gets built by default. For another plan, put `PLAN=plan_9` or `PLAN=plan_a` in front of the command, for example `PLAN=plan_9 ./run.sh model`. The Blender file, the pictures and the video in this folder are still Plan A. They will be made again when the plan is settled.
- Roof ideas: put `ROOF=1` to `ROOF=4` in front of the command to try a sloped roof (1 full slope, 2 slope round the edge, 3 front slope with a pediment, 4 slope above an open terrace) or Roof 5 (`ROOF=5`, middle-size edge over each balcony and a small tiled room on top). Without it you get the roof of the plan: Roof 5 in Plan 10, Roof 3 in Plan 9. `straight` in the plan file makes the left, back and right edges one straight line, with a step only at the front.
- The look of the outside is a first idea based on the reference photo.

## Credits

Furniture, plants, scanned materials and the sky are from [Poly Haven](https://polyhaven.com) and are free to use for anything (CC0). The full list is in `assets/manifest.json` and `model/textures.py`.
