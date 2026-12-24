# Building the atlas

An old photograph gives you an excellent view of whatever happened to be in front of the camera. A model obliges you to take an opinion about what was round the back. Start with the [evidence for each plate](../../data/atlas/) before changing a wall.

## Open a study

[Portolago_Atlas.blend](../../blender/Portolago_Atlas.blend) is self-contained. Each of the 28 numbered collections has its own camera and timeline marker. See the [guide to the frames](../../blender/#the-building-atlas). The [gallery and map](https://confrantzeskos.github.io/Portolago-Leros/buildings.html) use the same numbers. The plates are independently framed, so compare lengths in Blender.

## Rebuild from a clean checkout

From the repository root, use Python 3.10 or later and Blender 4.5 LTS. Substitute the path to the Blender executable for `blender` if needed. The builder refuses to replace an existing file. Choose a new filename for each experiment.

```sh
python3 scripts/check_atlas.py --inputs-only
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P pipeline/atlas/build.py -- work/atlas.blend
blender -b --factory-startup --disable-autoexec work/atlas.blend --python-exit-code 1 -P pipeline/atlas/review.py -- work/plates 100
```

The final command reopens the file, tests the scene and writes `views.json` and 28 JPEGs to `work/plates`. For a quick review of just the market and cinema, replace `100` with `40 16 17`. Omit the double hyphen and everything after it on the last line to run the scene checks without rendering.

- [build.py](build.py) assembles the studies. It reads the evaluated meshes of the [standalone market](../../blender/Market.blend) and the project’s [mesh archive](../../data/atlas/components.json.gz). The archive contains vertex positions, polygon indices, material names and slot indices for six earlier studies. The builder gives each component a colour from the atlas palette.
- [forms.py](forms.py) builds the new housing, shopfronts and customs house. [civic.py](civic.py) describes the hospital and Regina barracks. [club.py](club.py) interprets the surviving side elevation of the officers’ club.
- [grid.py](grid.py) places the shoreline, streets and comparative outlines on the local grid. [registration.json](../../data/atlas/registration.json) records the independent alignment of each residential plan.
- [review.py](review.py) checks the camera margins, mesh bounds, scene dependencies and both round columns at the cinema. Each plate uses the same sun direction relative to the viewer. These are comparative illustrations, unsuitable for a study of actual sun angles.

## Rebuild the companion scenes

Use Blender 4.5 LTS and Python 3.10 or later from the repository root. Start with the committed scenes in `blender/`. The review commands can also run against those files directly. The [plate and site notes](../../data/atlas/drawings.md) explain where the evidence changes from measurement to inference.

```sh
python3 scripts/check_history.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P pipeline/atlas/drawings.py -- build work/drawings.blend
blender -b --factory-startup --disable-autoexec work/drawings.blend --python-exit-code 1 -P pipeline/atlas/drawings.py -- review work/drawings 100
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P pipeline/atlas/history.py -- build work/sites.blend
blender -b --factory-startup --disable-autoexec work/sites.blend --python-exit-code 1 -P pipeline/atlas/history.py -- check work/sites
```

[drawings.py](drawings.py) collects the seven studies from [ginnasio.py](ginnasio.py), [balilla.py](balilla.py), [lepida.py](lepida.py) and [temenia.py](temenia.py). The review writes nine Cycles plates and `drawings.json`. Substitute `40` for `100` to render smaller previews. Keep just `-- review` at the end of the command to test the saved scene without rendering.

[history.py](history.py) reads **blender/Portolago_Atlas.blend** and **blender/Portolago_Drawings.blend**. A rebuild in `work/` has no effect on these inputs. To test revised geometry together, put the reviewed inputs under those names in a working copy. The builder copies five atlas collections and D3 into the local grid, adds 22W and draws four rings. The check reopens the result, compares the registration to the saved report, checks the meshes and anchors and tests the five camera changes. Omit the final folder after `-- check` to skip the preview images.

### Rebuild the eight photographic studies

The [field builder](field.py) shares the camera and material setup in [drawings.py](drawings.py). The gallery is independent of the geographical scene. Read [the assumptions](../../data/atlas/field.md) before changing a dimension.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P pipeline/atlas/field.py -- build work/field.blend
blender -b --factory-startup --disable-autoexec work/field.blend --python-exit-code 1 -P pipeline/atlas/field.py -- review work/field 100
python3 pipeline/atlas/photographs.py --check
```

The review produces eight JPEGs and a camera report. Compare them with the F plates under `docs/` and [field.json](../../data/atlas/field.json). To update the interactive map, edit [photographs.csv](../../docs/photographs.csv), then run `python3 pipeline/atlas/photographs.py`. This regenerates the SVG, menu, source panels and housing table in [drawings.html](../../docs/drawings.html). Add new pin offsets to `SHIFTS` as needed. Test for overlaps at phone width. Publish only links and observations for third-party imagery.

### Recheck the site readings

[controls.json](../../data/atlas/controls.json) records hand-picked points. The `compare()` function in [align.py](align.py) fits each image separately. The `sites()` function records the resulting editorial choices. Changing an observation leaves the chosen anchors untouched until someone reviews the new evidence. To regenerate `data/atlas/alignment.json` and `data/atlas/lost-sites.geojson`, run `python3 pipeline/atlas/align.py`. Review the diff and rerun the checks. Use this additional test to see how far a *target* moves when you omit each control in turn.

```sh
python3 - <<'PY'
import json
import math
import sys
sys.path.insert(0, "pipeline/atlas")
import align

picks = json.loads((align.DATA / "controls.json").read_text())
for key, solve in (("aerial", align.projective), ("plan", align.similarity)):
    group = picks[key]
    rows = [r["pixel"] + r["xy"] for r in group["controls"] if r["role"] == "fit"]
    full = solve(rows)
    trials = [solve(rows[:i] + rows[i+1:]) for i in range(len(rows))]
    for label, pixel in group["observations"].items():
        shifts = [math.dist(full(*pixel), trial(*pixel)) for trial in trials]
        print(key, label, round(max(shifts), 2), "m maximum shift")
PY
```

After review, keep the drawings report in `data/atlas/drawings.json` and the nine images in `docs/study-D1.jpg` through `docs/study-D9.jpg`. If you change the locations, check the site map, captions and rings against the revised coordinates. Run `python3 scripts/check_history.py` again after updating the public files.

## Update the public copy

Compare the old and new views. Put the reviewed scene in `blender/Portolago_Atlas.blend`, the report in `data/atlas/views.json` and each revised image in `docs/` with the prefix `plate-`, for example `docs/plate-17.jpg`. Record the source and the remaining doubts in the study notes.

To revise the map, update [the register generator](../../scripts/maptool.py) and run `python3 scripts/maptool.py`. It writes `docs/sites.csv`, `docs/atlas-map.svg` and `work/mapfragment.html`. Insert the fragment between the map comments in `docs/buildings.html`. Retain the credits and the geographic licences.

```sh
python3 scripts/check.py
python3 scripts/check_atlas.py
python3 scripts/check_history.py
python3 scripts/check_site.py
```

The offline checks compare the maps, register, source geometry, view reports, images, internal links and catalogue. Python 3.14 can also inspect the compressed scene blocks. Use Blender to evaluate the cameras, mesh bounds and placements. None of these tests establishes a historical attribution.

## Rebuild the island model

The [builder](island.py) starts from the released `Lakki_Town.blend` and checks its digest first. It takes the atlas and the lost sites from `blender/`, builds the later studies from their scripts and writes `island.geojson` beside the new scene.

```sh
python3 scripts/download.py town
blender -b --factory-startup --disable-autoexec --python-exit-code 1 blender/Lakki_Town.blend -P pipeline/atlas/island.py -- work/Leros.blend
blender -b --factory-startup --disable-autoexec work/Leros.blend --python-exit-code 1 -P pipeline/atlas/island_review.py -- work/island.geojson work/island 1280 A3
python3 scripts/check_island.py
```

The [review](island_review.py) reopens the scene, compares 38 camera stops with the register and renders the views you name. Leave out everything after `island.geojson` to skip the rendering.

## Regenerate the island maps

The [island page](../../docs/island.html) reads [island.geojson](../../docs/island.geojson) when served over HTTP. It uses an inline copy of the displayed fields if the request fails or the page opens directly from disk. After replacing the register with the one exported alongside `Leros.blend`, run these commands from the repository root in a Python 3.10 or later environment.

```sh
python3 -m pip install contourpy numpy rasterio scipy shapely
python3 pipeline/atlas/island_map.py
python3 pipeline/atlas/island_map.py --check
```

The [generator](island_map.py) projects the coastline, streets, building outlines and surface elevations in [data/island](../../data/island/) into the local metre grid. It simplifies the outlines, clips the street view to Lakki and draws five elevation bands on the island. The SVGs and offline register are updated together. If only the register changed, `python3 pipeline/atlas/island_map.py --register-only` uses the standard library. Add `--check` to either mode to check for changes without writing.

A place with a camera frame uses a 16:9 render in `docs/leros-{key}.jpg`. Keep leading zeroes in the numbered keys. F2 uses `leros-lepida.jpg` and P1 uses `leros-square.jpg`. The overview images are `leros-gonia.jpg` and `leros-centre.jpg`. The callout positions in [island.js](../../docs/island.js) keep labels clear of nearby buildings. Check the two maps at phone and desktop widths after adding a site.
