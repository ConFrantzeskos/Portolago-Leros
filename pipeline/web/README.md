# The island in a browser

`export.py` reads `blender/Leros.blend` and writes a plain copy of the ground and the 45 building studies. `viewer.js` shows them on the island page.

```sh
"$BLENDER" -b blender/Leros.blend --python-exit-code 1 -P pipeline/web/export.py -- work/web
cd pipeline/web && npm ci && npm run build
python3 ../../scripts/check_web.py
```

`walker.js` is the person on foot: eyes 1.62 m above the ground, 2.2 m a second or 6 with Shift, a body 64 cm wide that walls stop, steps of up to 42 cm. A click or a tap on the floor walks there. The same file serves the insides. Collisions use [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) (MIT).

The export stops if simplifying a building moves its outline by 10 cm or more. `credit.py` puts back the copyright line which gltfpack removes.

The published `Leros.blend` (v1.1.0) has no ground in one patch of about 2.8 km² in the north of the island. `fill()` in [terrain.py](../atlas/terrain.py) closes it from the Copernicus surface. The browser copy already includes the repair. The next build of the Blender scene will too.

`leros_map.py` draws the map of the island for the page in `film/site`: coast, contour lines, the thirteen places and the gun batteries. `maquettes.py` makes the plain white models of four of those places.

## Inside a building

`inside.js` opens one building as `docs/inside-3d.js`, for the page `walk.html`. Its file comes from `pipeline/vision/walk/bake.py` and `light.py`, and holds three colours for every corner: the paint, and the soft light of sky and sunlit walls on either face. The page shows the light of the face that is looked at, so it doesn't matter which way a wall was modelled. The sun itself is drawn in the browser, so shadows stay sharp up close.

1. Bake: `python pipeline/vision/walk/bake.py <town or module>.blend raw.npz --at <east> <north> --rays 160 --cards cards.npz`, with Blender's Python, then `python pipeline/vision/walk/light.py raw.npz out.glb`, with numpy, scipy and numba. With the cards kept, a second run takes a few minutes. The last lines give the sun for `site/inside.json`. Parts named Scar, which show a building's ruins, are left out. `--thin name=share` lightens heavy planting, for example `--thin tamarisk=0.03`. `--bulbs 10` burns the building's own lamps in rooms that no daylight reaches.
2. Pack both files: `bash pipeline/vision/walk/pack.sh <key> <absolute path of out.glb>`. The thinning may move nothing by more than 1 cm. `phone.py` makes the phone's file from the finished one and may move another centimetre; more, and a roof comes through its lining. It never thins across an edge of light, which leaves shards on the walls. Last, `buried.py` gives the faces inside the walls the light of the nearest visible one, or they would show as black specks through joints thinner than a hair. `glow.py` evens the light on a wall beside a lamp, which the baker's half-metre steps leave torn. A building too big for gltfpack (the shops of Via Querini, 16 million triangles) goes through `strips.py` first: it thins strip by strip, small goods more than walls.
3. Add the building and its stops to `site/inside.json`. The site then grows its own "Go inside" on the building's page and on the map.

## The floor plans

`pipeline/vision/walk/plan.py` cuts a model at the heights given and writes each floor as two paths, the walls and the solid ground. They stand in `site/plans/<key>.json` and serve twice: as the small map in the walk, and as drawings on the building's page.

| Building | Model | `--at` | `--cut` |
| --- | --- | --- | --- |
| market | m53 | 2732 -3843.2 | 2.05 |
| cinema | c18 | 2755 -3903 | 2.05 6.3 |
| hotel | h23 | 2722 -3885 | 1.4 6.19 |
| church | ch1 | 2852 -3762 | 3.85 |
| school | sch30 | 2936 -3961 | 2.05 7.4, `--only=7.4=-20,4.1,-3.3,23.5` |
| town hall | `townhall:townhall` | 2670 -3902 | 1.72 6.1 |
| customs house | `customs:customs` | 2874 -3937 | 1.76 5.51 |
| hospital | `hospital:hospital` | 2230 -3732 | 2.1 7.2, `--reach 58` |
| villas | villas | 2636.65 -3750.98 | 5.45, `--reach 24` |
| flats | `palazzine:palazzina-08` | 2917.67 -3745.49 | 1.7 5.3, `--reach 24` |
| workers' houses | `workers:workers-13` | | 2.45 6.1, `--reach 30` |
| Via Querini | `querini:querini` | | 1.7 6, `--reach 70` |
| Caserma Regina | `regina:regina` | 2575.81 -3607.52 | 2.6 7.6, `--reach 50` |
| sailors' barracks | `barracks:barracks` | 2363.21 -4044.77 | 2.2 7.9 12.9, `--reach 90` |
| Gonia store | `gonia:warehouse-25` | 2308.1 -4036.8 | 2.0, `--reach 90` |
| officers' club, secondary school, Casa del Balilla | `unbuilt:club`, `unbuilt:ginnasio`, `unbuilt:balilla` | | 1.7 6, `--reach 50` |

Where the model is given as `module:key` the building is made afresh on its plot, nothing is saved, and the cuts are heights above the building's own ground; otherwise they are heights in the town. `name` is added by hand where one of several blocks is drawn.
