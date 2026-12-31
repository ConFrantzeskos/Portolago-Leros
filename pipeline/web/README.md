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

1. Bake: `python pipeline/vision/walk/bake.py <town or module>.blend raw.npz --at <east> <north> --rays 160 --cards cards.npz`, with Blender's Python, then `python pipeline/vision/walk/light.py raw.npz out.glb`, with numpy, scipy and numba. With the cards kept, a second run takes a few minutes. The last lines give the sun for `site/inside.json`. Parts named Scar, which show a building's ruins, are left out. `--thin name=share` lightens heavy planting, for example `--thin tamarisk=0.03`.
2. Pack for a computer: `gltfpack -i out.glb -o site/walks/walk-<key>.glb -cc -kn -kv -vp 16 -vc 8 -vn 8 -si 0.4 -se 0.0006`. For a phone: `-vp 15 -si 0.15 -se 0.0015`, named `walk-<key>-phone.glb`. Without `-se`, brickwork melts into smooth arches.
3. Add the building and its stops to `site/inside.json`. The site then grows its own "Go inside" on the building's page and on the map.
