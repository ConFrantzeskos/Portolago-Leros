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

## Update the public copy

Compare the old and new views. Put the reviewed scene in `blender/Portolago_Atlas.blend`, the report in `data/atlas/views.json` and each revised image in `docs/` with the prefix `plate-`, for example `docs/plate-17.jpg`. Record the source and the remaining doubts in the study notes.

To revise the map, update [the register generator](../../scripts/maptool.py) and run `python3 scripts/maptool.py`. It writes `docs/sites.csv`, `docs/atlas-map.svg` and `work/mapfragment.html`. Insert the fragment between the map comments in `docs/buildings.html`. Retain the credits and the geographic licences.

```sh
python3 scripts/check.py
python3 scripts/check_atlas.py
python3 scripts/check_site.py
```

The offline checks compare the two maps, register, source geometry, view report, images, internal links and catalogue. Only the Blender check reads the scene itself. None of these tests establishes a historical attribution.
