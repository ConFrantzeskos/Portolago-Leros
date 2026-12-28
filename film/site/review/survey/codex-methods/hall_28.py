"""Town Hall at 3fe8ca7. Run in fresh standalone Blender Python with optional texture folder.
Record construction calls, run the farm visibility switch and probe refitted bodies.
Nothing is saved or rendered. Line numbers select this revision's construction calls.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline" / "vision"))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from shapely.geometry import LineString
import kit
import townhall as t
import farm
import survey

watched = {
    "townhall.py": {
        718,
        740,
        846,
        847,
        848,
        860,
        880,
        913,
        1059,
        1065,
        1066,
        1133,
        1228,
        1233,
        1236,
        1243,
        1259,
        1281,
        1283,
        1284,
        1285,
    },
    "ruin.py": {134, 165, 186, 192},
}


def capture(method):
    def record(body, *a, **kw):
        frame = sys._getframe(1)
        src = Path(frame.f_code.co_filename).name
        line = frame.f_lineno
        if line in watched.get(src, set()):
            n = len(body.v)
            out = method(body, *a, **kw)
            pts = np.array(body.v[n:])
            print(line, method.__name__, pts.min(0).round(4), pts.max(0).round(4))
            if method.__name__ == "wall":
                print("  start/end", tuple(a[0].map(0, 0)), tuple(a[0].map(a[0].length, 0)))
                if line in (718, 880, 1133, 165):
                    print("  openings", [tuple(round(u, 4) for u in h.bounds) for h in a[4]][:12])
            if line == 186 and a[0].length > 18:
                path, shape = a[:2]
                cut = shape.intersection(LineString([(0, 0.145), (path.length, 0.145)]))
                print("  remains at z .145", cut)
            return out
        return method(body, *a, **kw)

    return record


if __name__ == "__main__":
    for name in ("wall", "slab", "panel", "cube"):
        setattr(kit.Body, name, capture(getattr(kit.Body, name)))
    if len(sys.argv) == 2:
        t.M.ASSETS = Path(sys.argv[1]).resolve()
    before = set(bpy.data.objects)
    group, _, made = t.build()
    objs = set(bpy.data.objects) - before
    wing = [o for o in objs if o.name.startswith("Lost • Seaward wing")]
    (scar,) = [c for c in group.children if c.name.startswith("Scar")]
    print("wing and scar", [o.name for o in wing], [o.name for o in scar.objects])
    assert len(wing) == 3 and len(scar.objects) == 3
    farm.stage(bpy.context.scene, {})
    for shot in ["lago-36", "lago-36b", "lago-36"]:
        farm.shoot.show(shot, "grid")
        print(
            shot, "wing objects visible", sum(not o.hide_render for o in wing), "scar on", not scar.hide_render
        )
        assert all(o.hide_render == (shot == "lago-36b") for o in wing)
        assert scar.hide_render == (shot != "lago-36b")

    survey.refit("townhall", objs)
    for h in (t.FL, t.CEIL - t.FL, t.UP - t.CEIL, t.UP, t.TOPC, t.ROOF, t.PAR, t.TOWER, 2.55, 1.10):
        new = survey.townhall(0, 0, h)[2]
        print("height, refit, change", h, new, new - h)

    def tree(name):
        obj = next(o for o in objs if o.name == name)
        assert not obj.parent and obj.matrix_basis.is_identity
        mesh = obj.data
        return BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons])

    def ray(mesh, x, y, z, vec=(0, 1, 0), length=3):
        hit = mesh.ray_cast((x, y, survey.townhall(0, 0, z + t.LIFT)[2]), vec, length)[0]
        return None if hit is None else tuple(round(u, 4) for u in hit)

    for key in (
        "Walls",
        "Lost • Seaward wing",
        "Scar • Party wall",
        "Scar • Stumps of the wing",
        "Floors and roofs",
    ):
        mesh = tree(key)
        if key == "Floors and roofs":
            for x, y in [(10, 20.10), (10, 20.25), (17.9, 20.15), (17.9, 20.35), (17.9, 20.61)]:
                print("permanent floors", x, y, ray(mesh, x, y, 1, (0, 0, -1), 2))
            continue
        for x, z in [
            (5, 2),
            (6.75, 1),
            (8.7, 2),
            (10, 2),
            (13, 2),
            (15.52, 2),
            (17.9, 2),
            (20.8, 2),
            (11.8, 6),
            (13, 6),
            (11.8, 10),
            (14, 10),
        ]:
            print(key, x, z, ray(mesh, x, 18.8, z))
        if key in ("Scar • Stumps of the wing", "Lost • Seaward wing"):
            for y in (5.12, 10.72, 16.32):
                offsets = (0, 1.75, 1.90)
                print(key, "east", y, [ray(mesh, 22, y + dy, 0.25, (-1, 0, 0), 2) for dy in offsets])
            print(key, "short", ray(mesh, 19, 1, 0.25, (0, 1, 0), 1.5))
            print(key, "west end", ray(mesh, 6.75, 20.10, 1, (0, -1, 0)))
        if key == "Scar • Stumps of the wing":
            print("front", [(x, ray(mesh, x, -3, 0.25)) for x in (6.5, 7.4, 11.51, 16.01)])
            for x in (10, 17.9):
                for y in (19.43, 19.45):
                    print("scar floor", x, y, ray(mesh, x, y, 1, (0, 0, -1), 2))
        if key == "Lost • Seaward wing":
            print("loft", ray(mesh, 12.55, 20.55, 10, (0, -1, 0), 16))
            print("loft roof above", ray(mesh, 12.55, 15, 10, (0, 0, 1), 1))
            print("wing floor", [(y, ray(mesh, 17.9, y, 1, (0, 0, -1), 2)) for y in (19.98, 20.01)])
