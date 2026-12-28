"""Two faults that show as black patches in plain grey light, looked for in a building or a whole town.

Twins: two surfaces lying in one another and facing the same way. The renderer can't tell which is in front.
Borrowed light: a corner of a wide wall that would be lit by the direction of a sliver beside it, because the renderer keeps one direction to a point.

    <Blender's python> skins.py querini hotel cinema          buildings by their module, built afresh
    <Blender's python> skins.py hospital:rifugio               one site of a module
    <Blender's python> skins.py town.blend                     a saved file, twins only

It prints a line for each building and then the worst places. OUT means open to the sky, in means indoors. A few tens of twins of a hand's breadth are what the
kit leaves. Hundreds, or any borrowed light at all, are a fault to be cured in kit.py, for every building, and not patched in one of them.
"""
import importlib
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
SHOW = 12
ROUND = [(x, y) for x in (0, 1, -1) for y in (0, 1, -1)] + [(2, 2), (-2, 2), (2, -2), (-2, -2)]


def read(data, name, wide=1, kind=float):
    """One property of every item of a mesh, as an array."""
    out = np.empty(len(data) * wide, kind)
    data.foreach_get(name, out)
    return out.reshape(-1, wide) if wide > 1 else out


def twins():
    dg = bpy.context.evaluated_depsgraph_get()
    points, faces, whose, base = [], [], [], 0
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not len(ob.data.polygons) or ob.instance_type != "NONE":
            continue
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        turn = np.array(ob.matrix_world)
        points.append(read(me.vertices, "co", 3) @ turn[:3, :3].T + turn[:3, 3])
        faces.append(read(me.loop_triangles, "vertices", 3, int) + base)
        looks = [m.name if m else "-" for m in me.materials] or ["-"]
        whose += [(ob.name, looks[min(k, len(looks) - 1)]) for k in read(me.loop_triangles, "material_index", kind=int)]
        base += len(points[-1])
        ob.evaluated_get(dg).to_mesh_clear()
    points, faces = np.concatenate(points), np.concatenate(faces)
    middle = points.mean(0)
    points = points - middle
    a, b, c = (points[faces[:, k]] for k in range(3))
    way = np.cross(b - a, c - a)
    area = np.linalg.norm(way, axis=1) / 2
    way /= np.maximum(area[:, None] * 2, 1e-12)
    tree, found = BVHTree.FromPolygons([Vector(p) for p in points], faces.tolist()), {}
    for i in np.flatnonzero(area > 2e-3):
        for s, t in ((1 / 3, 1 / 3), (0.15, 0.15), (0.7, 0.15), (0.15, 0.7)):
            p = Vector(a[i] + (b[i] - a[i]) * s + (c[i] - a[i]) * t)
            for _, _, j, _ in tree.find_nearest_range(p, 3e-5):
                if j == i or area[j] < 1e-4 or way[i] @ way[j] < 0.9999:
                    continue
                up = Vector(way[i])
                if tree.ray_cast(p + up * 2e-4, up, 0.05)[0] is None:                                       # nothing lies on top of the two
                    side = Vector(b[i] - a[i]).normalized()
                    over = up.cross(side)
                    sky = any(tree.ray_cast(p + up * 3e-4, (up + side * x + over * y).normalized(), 60)[0] is None for x, y in ROUND)
                    found.setdefault((sky, *sorted([whose[i], whose[j]])), {})[int(i)] = float(area[i]), (np.array(p) + middle).round(2).tolist()
    return found


def borrowed():
    dg, out = bpy.context.evaluated_depsgraph_get(), []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.data.attributes.get("rounded"):
            continue
        me = ob.evaluated_get(dg).to_mesh()
        area, face = read(me.polygons, "area"), np.repeat(np.arange(len(me.polygons)), read(me.polygons, "loop_total", kind=int))
        made = read(me.attributes["rounded"].data, "value", kind=int)                                       # the narrow faces that rounding adds
        me.split_faces()
        point, light = read(me.loops, "vertex_index", kind=int), read(me.corner_normals, "vector", 3)
        last = np.zeros(len(me.vertices), int)
        last[point] = np.arange(len(point))
        for k in np.flatnonzero(((light[last[point]] * light).sum(1) < 0.98) & (area[face] > 5e-3) & (made[face] == 0)):
            out.append((round(float(area[face[k]]), 3), ob.name, [round(v, 2) for v in ob.matrix_world @ me.vertices[point[k]].co]))
        ob.evaluated_get(dg).to_mesh_clear()
    return sorted(out, reverse=True)


def report(name, light=True):
    bpy.context.view_layer.update()
    found, lent = twins(), borrowed() if light else []
    count = [sum(len(v) for k, v in found.items() if k[0] == sky) for sky in (True, False)]
    print(f"{name}: twins {count[0]} outside, {count[1]} indoors" + (f"; borrowed light {len(lent)}" if light else ""), flush=True)
    for (sky, one, two), v in sorted(found.items(), key=lambda q: (-q[0][0], -sum(x[0] for x in q[1].values())))[:SHOW]:
        print("   ", "OUT" if sky else "in ", " / ".join(one), "|", " / ".join(two), f"| {len(v)}, {sum(x[0] for x in v.values()):.3f} m2, largest at", max(v.values())[1])
    for row in lent[:SHOW]:
        print("    light", *row)


if __name__ == "__main__":
    for what in sys.argv[1:]:
        if what.endswith(".blend"):
            bpy.ops.wm.open_mainfile(filepath=what)
            report(what, light=False)
            continue
        module, _, site = what.partition(":")
        module = importlib.import_module(module)
        for s in [site] if site else module.SITES:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            module.build(s)
            report(s)
    sys.stdout.flush()
    os._exit(0)
