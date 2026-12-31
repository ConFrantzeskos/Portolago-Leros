# The island in a browser

`export.py` reads `blender/Leros.blend` and writes a plain copy of the ground and the 45 building studies. `viewer.js` shows them on the island page.

```sh
"$BLENDER" -b blender/Leros.blend --python-exit-code 1 -P pipeline/web/export.py -- work/web
cd pipeline/web && npm ci && npm run build
python3 ../../scripts/check_web.py
```

`walker.js` is the person on foot: eyes 1.62 m above the ground, 2.2 m a second or 6 with Shift, a body 64 cm wide that walls stop, steps of up to 42 cm. The same file will serve single buildings. Collisions use [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) (MIT).

The export stops if simplifying a building moves its outline by 10 cm or more. `credit.py` puts back the copyright line which gltfpack removes.

The published `Leros.blend` (v1.1.0) has no ground in one patch of about 2.8 km² in the north of the island. `fill()` in [terrain.py](../atlas/terrain.py) closes it from the Copernicus surface. The browser copy already includes the repair. The next build of the Blender scene will too.

`leros_map.py` draws the map of the island for the page in `film/site`: coast, contour lines, the thirteen places and the gun batteries. `maquettes.py` makes the plain white models of four of those places.
