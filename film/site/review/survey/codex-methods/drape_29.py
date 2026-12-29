"""Audit the four tops projected onto the plans given to Network.drape. From the root:
    ../bl/bin/python -B .../drape_29.py build work/run
    ../bl/bin/python -B .../drape_29.py read work/run
    ../bl/bin/python -B .../drape_29.py gaps work/run
The first two jobs use Blender. The last uses NumPy and Shapely only.
"""
from collections import defaultdict
from pathlib import Path
import os
import runpy
import sys

import numpy as np
import shapely

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
names = ("carriageway", "gutter", "footpath", "mortar")


def build(home):
    """Record the exact cut polygons, excluding deliberate joints. No change to the build."""
    import streets
    drape = streets.Network.drape

    def capture(net, shape, rise, step=1.0):
        v, f = drape(net, shape, rise, step)
        caller = sys._getframe(1).f_locals
        name = "gutter" if step < 1 else "carriageway" if rise is caller.get("crown") else "footpath" if rise is caller.get("tread") else "mortar"
        shapes.write(f"{name}\t{len(v)}\t{len(f)}\t{shape.wkb_hex}\n")
        return v, f

    home.mkdir(parents=True, exist_ok=True)
    with (home / "shapes.tsv").open("w", buffering=1) as shapes:
        streets.Network.drape = capture
        sys.argv = ["town.py", "--", str(home / "new.blend"), "bare"]
        runpy.run_path("pipeline/vision/town.py", run_name="__main__")


def read(home):
    """Read actual stored coordinates. All four tops have identity world matrices."""
    import bpy
    import skins
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str((home / "new.blend").resolve())) as (_, chosen):
        chosen.objects = ["Street • " + name for name in names]
    for obj in chosen.objects:
        mesh = obj.data
        name = obj.name.split(" • ")[1]
        assert np.allclose(np.asarray(obj.matrix_world), np.eye(4))
        assert len(mesh.loops) == 3 * len(mesh.polygons)
        xyz = skins.read(mesh.vertices, "co", 3).astype(float)
        faces = skins.read(mesh.loops, "vertex_index", kind=int).reshape(-1, 3)
        tri = xyz[faces]
        z = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2]
        assert np.isfinite(tri).all() and len(np.unique(faces)) == len(xyz)
        norm = skins.read(mesh.corner_normals, "vector", 3)
        print(name, len(xyz), len(z), "back", (z < 0).sum(), "flat", (z == 0).sum(),
              "custom", mesh.has_custom_normals, "downward corners", (norm[:, 2] < 0).sum(),
              "zero", (norm[:, 2] == 0).sum(), "area at zero",
              round(z[np.any(norm[:, 2].reshape(-1, 3) == 0, axis=1)].sum() / 2, 7), flush=True)
        assert np.all(z > 0) and mesh.has_custom_normals
        np.save(home / (name + ".npy"), tri[:, :, :2])
    os._exit(0)


def gaps(home, tol=.0002):
    """Subtract all projected facets from each unrounded plan and erode the gaps by 0.20 mm.
    We test a 0.20 mm clearance even at the southern edge where half a northing ULP is 0.244 mm.
    """
    meshes = {name: np.load(home / (name + ".npy"), mmap_mode="r") for name in names}
    at, count, lost, left = (defaultdict(int) for _ in range(4))
    with (home / "shapes.tsv").open() as rows:
        for i, line in enumerate(rows):
            name, _, nf, wkb = line.rstrip().split("\t")
            start = at[name]
            at[name] += int(nf)
            triangles = meshes[name][start:at[name]]
            shape = shapely.from_wkb(wkb)
            count[name] += 1
            footprint = shapely.union_all(shapely.polygons(triangles))
            missing = shape.difference(footprint)
            lost[name] += missing.area
            if missing.area > tol * tol:
                parts = shapely.get_parts(missing)
                parts = parts[shapely.area(parts) > tol * tol]
                for batch in range(0, len(parts), 2000):
                    for item in shapely.buffer(parts[batch:batch + 2000], -tol):
                        if not item.is_empty:
                            left[name] += 1
                            if left[name] <= 3:
                                print("check", i, name, item.bounds, item.area, flush=True)
    for name in names:
        assert at[name] == len(meshes[name]) and count[name]
        print(name, count[name], "plans", at[name], "triangles", round(lost[name], 6),
              "m² before tolerance", left[name], "remaining")
    assert not any(left.values()), "Remaining gaps need inspection"


if __name__ == "__main__":
    mode, directory = sys.argv[1:]
    {"build": build, "read": read, "gaps": gaps}[mode](Path(directory))
