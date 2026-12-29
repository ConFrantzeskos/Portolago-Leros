"""Read the built town in metres above datum. Run at repository root with Blender Python.
    film/site/review/survey/section_29.py town.blend stations.csv [replacement-querini.blend] [--verify]
Only the yards come from the optional replacement, against unchanged assembled soil.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector
import numpy as np
from shapely.geometry import Polygon, Point

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import canon

soil, walk, kerb, road, gutter, mortar, yard = names = [
    "Town ground", "Street • footpath", "Street • kerb", "Street • carriageway",
    "Street • gutter", "Street • mortar", "S • yards"]
surfaces = {}


def read(path, keys):
    with bpy.data.libraries.load(str(Path(path).resolve())) as (available, chosen):
        chosen.objects = [n for n in available.objects if n in keys]
        print("Reading", chosen.objects)
        for k in keys:
            if k not in chosen.objects:
                raise ValueError(f"Missing {k} in {path}")
    for ob in chosen.objects:
        bpy.context.collection.objects.link(ob)
        surfaces[ob.name] = ob
    bpy.context.view_layer.update()


def top(k, p, start=6.0):
    if k not in surfaces:
        return None
    o = surfaces[k]
    inv = o.matrix_world.inverted()
    ok, xyz, normal, face = o.ray_cast(inv @ Vector((*p, start)), inv.to_3x3() @ Vector((0, 0, -1)), distance=start + 3)
    if ok:
        return round((o.matrix_world @ xyz).z, 5)


def probes():
    for key, xy in (("hotel", [(10, -3.92), (32, -3.88), (40, -2.45)]),
                    ("cinema", [(4.12, -1), (4.12, 10), (4.12, 21)])):
        for j, p in enumerate(canon.on_grid(key, xy)):
            yield key + "-299", j + 1, p, None
    yield "mark", 1, (2716, -3821), 2.15
    for key in ("hotel", "cinema", "townhall", "customs", "querini", "market"):
        d = canon.settled(key)
        for j, (x, y, dz) in enumerate(d["street"]):
            p, = canon.on_grid(key, [(x, y)])
            yield key, j + 1, p, d["level"] + dz + canon.KERB_HIGH
    # Survey positions as drawn on 29 December. Sample both ends, through the centre and across each strip.
    paths = [
        [(2796.4, -3873.3), (2797.8, -3873.2), (2797.4, -3879.8), (2795.8, -3880.0)],
        [(2805.5, -3872.7), (2807.0, -3869.95), (2808.2, -3869.9), (2807.2, -3878.8), (2805.8, -3879.0)],
        [(2819.3, -3869.8), (2819.95, -3870.95), (2820.6, -3870.95), (2820.4, -3878.2), (2818.8, -3878.2)]]
    for i, q in enumerate(paths, 1):
        inside = Polygon(q).buffer(-0.02)
        # The last path has a re-entrant corner. The average of three door vertices is outside it.
        a, b = np.mean(q[-4:-2], axis=0), np.mean(q[-2:], axis=0)
        for j in [*range(len(q) - 3), len(q) - 2]:
            mid = np.mean(q[j:j + 2], axis=0)
            step = np.subtract(q[j+1], q[j])
            point = mid + 0.03 * np.array([step[1], -step[0]]) / np.linalg.norm(step)
            assert inside.contains(Point(point))
            yield "end-" + str(i), j + 1, point, None
        for j, f in enumerate(np.linspace(0.004, 0.996, 21)):
            p = (1 - f) * a + f * b
            assert inside.contains(Point(p))
            yield "path-" + str(i), j, p, None
        x0, y0, x1, y1 = inside.bounds
        j = 0
        for x in np.arange(x0, x1, 0.12):
            for y in np.arange(y0, y1, 0.12):
                if inside.contains(Point(x, y)):
                    j += 1
                    yield "strip-" + str(i), j, (x, y), None


def solid_check():
    """Check all edges in each connected path, including faces under the garden and the bevel."""
    ob = surfaces[yard]
    mesh = bmesh.new()
    mesh.from_mesh(ob.data)
    mesh.faces.ensure_lookup_table()
    done = set()
    inv = ob.matrix_world.inverted()
    for p in [(2796.85, -3876.575), (2806.7, -3874.875), (2819.775, -3874.383)]:
        ok, _, _, idx = ob.ray_cast(inv @ Vector((*p, 2.1)), inv.to_3x3() @ Vector((0, 0, -1)), distance=1)
        assert ok
        todo, found = [mesh.faces[idx]], set()
        while todo:
            f = todo.pop()
            if f in found:
                continue
            found.add(f)
            for e in f.edges:
                assert e.is_manifold and e.is_contiguous, (p, "open or reversed edge", e.index)
                todo.extend(g for g in e.link_faces if g not in found)
        assert not done.intersection(found)
        done.update(found)
        print("Closed path", p, len(found), "faces")
    mesh.free()


def main():
    verify = "--verify" in sys.argv
    town, dest, *other = [arg for arg in sys.argv[1:] if arg != "--verify"]
    read(town, names[:-1] if other else names)
    if other:
        read(other[0], [yard])
    pts = list(probes())
    levels = canon.pavement(*np.array([p for _, _, p, _ in pts]).T)
    with open(dest, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "index", "e", "n", "target", "canon", "soil", "walk", "kerb", "road", "gutter", "mortar", "cement", "yards_above"])
        for (k, j, p, target), z in zip(pts, levels):
            vals = [top(key, p) for key in names[:-1]]
            if k.startswith(("path", "strip", "end")):
                vals += [top(yard, p, 2.1), top(yard, p)]
            else:
                vals += [None, None]
            w.writerow([k, j, *np.round(p, 5), None if target is None else round(target, 5), round(z, 5), *vals])
    with open(dest, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["group"].startswith(("path-", "strip-", "end-"))]
    assert rows and all(r["walk"] and r["cement"] for r in rows), "A surface is missing"
    gap = [float(r["cement"]) - float(r["walk"]) for r in rows]
    print("Stations", len(pts), "on paths", len(rows), "lip (mm)", round(min(gap)*1000, 1), round(max(gap)*1000, 1), flush=True)
    if verify:
        solid_check()
        # Regression band for this model, not a historical measurement.
        assert min(gap) > 0 and max(gap) < 0.032, "A path is buried or stands too high"


if __name__ == "__main__":
    main()
    os._exit(0)
