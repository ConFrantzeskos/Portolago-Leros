"""Two faults that show as black patches in plain grey light, looked for in a building or a whole town.

Twins: two surfaces lying in one another and facing the same way. The renderer can't tell which is in front.
Borrowed light: a corner of a wide wall that would be lit by the direction of a sliver beside it, because the renderer keeps one direction to a point.

    <Blender's python> skins.py querini hotel cinema          buildings by their module, built afresh
    <Blender's python> skins.py hospital:rifugio               one site of a module
    <Blender's python> skins.py town.blend                     a saved file, twins only, and nothing smaller than a square centimetre

It prints a line for each building and then the worst places. OUT means open to the sky, in means indoors. A few tens of twins of a hand's breadth are what the
kit leaves. Areas sum pair intersections with an exposed probe. Triple covers count for each pair. Hundreds, or any borrowed light at all, are a fault
for every building and need checking in kit.py.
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


PLANE = 3e-5 + 1e-11  # metres, the old tolerance plus roundoff at the boundary
FACING = 0.9999
MIN_LAP = 1e-9         # m², ignore roundoff at a shared edge
MIN_WIDTH = 1e-6       # m, reject hairline contact from float32 transforms


def crossings(points, faces, way, area):
    """Yield a triangle pair once, its common area and interior points for visibility tests.

    Index boxes in the best projection of the larger face. Include near ties on
    the other face, which can be almost parallel yet have a different dominant
    axis. Check depth and both planes in 3D before intersecting in a local frame.
    """
    import shapely
    dominant = abs(way).argmax(1)
    dot = lambda u, v: np.einsum("...i,...i->...", u, v)
    for axis in range(3):
        large = np.flatnonzero((dominant == axis) & (area > MIN_LAP))
        if not len(large):
            continue
        # The dominant component is >= 1/sqrt(3). Matching normals differ
        # by at most sqrt(2 - 2*FACING) in any one component.
        eligible = np.flatnonzero((abs(way[:, axis]) >= 1 / np.sqrt(3) - np.sqrt(2 - 2*FACING)) & (area > MIN_LAP))
        u, v = (axis + 1) % 3, (axis + 2) % 3
        xyz = points[faces[eligible]]
        lo, hi = xyz.min(1), xyz.max(1)
        del xyz
        index = shapely.STRtree(shapely.box(lo[:, u], lo[:, v], hi[:, u], hi[:, v]))
        for start in range(0, len(large), 256):
            rows = np.searchsorted(eligible, large[start:start + 256])
            left, right = index.query(shapely.box(lo[rows, u] - PLANE, lo[rows, v] - PLANE,
                                                  hi[rows, u] + PLANE, hi[rows, v] + PLANE))
            left = rows[left]
            i, j = eligible[left], eligible[right]
            keep = ((area[i] > area[j]) | ((area[i] == area[j]) & (i < j))) & (
                lo[left, axis] <= hi[right, axis] + PLANE) & (lo[right, axis] <= hi[left, axis] + PLANE)
            i, j = i[keep], j[keep]
            close = dot(way[i], way[j]) >= FACING
            i, j = i[close], j[close]
            if not len(i):
                continue
            p, q = points[faces[i]], points[faces[j]]
            coplanar = ((abs(dot(q - p[:, :1], way[i, None])).max(1) <= PLANE) &
                        (abs(dot(p - q[:, :1], way[j, None])).max(1) <= PLANE))
            if not coplanar.any():
                continue
            i, j, p, q = i[coplanar], j[coplanar], p[coplanar], q[coplanar]
            side = p[:, 1] - p[:, 0]
            side /= np.linalg.norm(side, axis=1)[:, None]
            axes = np.stack([side, np.cross(way[i], side)], axis=1)
            def flat(tri):
                return (tri - p[:, :1]) @ axes.transpose(0, 2, 1)
            a, b = flat(p), flat(q)
            # Shared edges and vertices are common. Reject a separating edge
            # of either counter-clockwise triangle before calling GEOS.
            def touches_only(a, b):
                edge = np.roll(a, -1, axis=1) - a
                d = b[:, None] - a[:, :, None]
                cross = edge[:, :, None, 0] * d[..., 1] - edge[:, :, None, 1] * d[..., 0]
                return (cross.max(2) <= MIN_LAP).any(1)
            ids = np.flatnonzero(~(touches_only(a, b) | touches_only(b, a)))
            if not len(ids):
                continue
            pieces = shapely.intersection(shapely.polygons(a[ids]), shapely.polygons(b[ids]))
            for k, piece, size in zip(ids, pieces, shapely.area(pieces)):
                if size <= MIN_LAP or 2*size <= MIN_WIDTH*piece.length:
                    continue
                # The intersection is convex. All probes are strictly inside.
                centre = np.array(piece.centroid.coords[0])
                probes = np.vstack([centre, (np.asarray(piece.exterior.coords)[:-1] + centre) * 0.5])
                yield int(i[k]), int(j[k]), float(size), p[k, 0] + probes @ axes[k], side[k], axes[k, 1]
        del index, lo, hi


def twins(least=0.0):
    """least: triangles smaller than this, in m², are left out. A saved town has millions of them on its shelves and doesn't fit into memory with them."""
    dg = bpy.context.evaluated_depsgraph_get()
    points, faces, whose, names, base = [], [], [], [], 0
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not len(ob.data.polygons) or ob.instance_type != "NONE":
            continue
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        turn = np.array(ob.matrix_world)
        points.append(read(me.vertices, "co", 3) @ turn[:3, :3].T + turn[:3, 3])
        corners = read(me.loop_triangles, "vertices", 3, int)
        p, q, r = (points[-1][corners[:, k]] for k in range(3))
        big = np.linalg.norm(np.cross(q - p, r - p), axis=1) > 2 * least
        looks = [m.name if m else "-" for m in me.materials] or ["-"]
        faces.append(corners[big] + base)
        whose.append(np.minimum(read(me.loop_triangles, "material_index", kind=int), len(looks) - 1)[big] + len(names))
        names += [(ob.name, look) for look in looks]
        base += len(points[-1])
        ob.evaluated_get(dg).to_mesh_clear()
    if not faces:
        return {}
    points, faces, whose = np.concatenate(points), np.concatenate(faces), np.concatenate(whose)
    middle = points.mean(0)
    points = points - middle
    a, b, c = (points[faces[:, k]] for k in range(3))
    way = np.cross(b - a, c - a)
    area = np.linalg.norm(way, axis=1) / 2
    way /= np.maximum(area[:, None] * 2, 1e-12)
    tree, found = BVHTree.FromPolygons([Vector(p) for p in points], faces.tolist(), all_triangles=True), {}
    for i, j, size, probes, side, over in crossings(points, faces, way, area):
        up = Vector(way[i])
        visible = None
        for probe in probes:
            p = Vector(probe)
            if tree.ray_cast(p + up * 2e-4, up, 0.05)[0] is not None:
                continue
            sky = any(tree.ray_cast(p + up * 3e-4, Vector(way[i] + side*x + over*y).normalized(), 60)[0] is None for x, y in ROUND)
            visible = probe
            if sky:
                break
        if visible is not None:
            group = (sky, *sorted([names[whose[i]], names[whose[j]]]))
            found.setdefault(group, {})[min(i, j), max(i, j)] = size, (visible + middle).round(2).tolist()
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


def report(name, light=True, least=0.0):
    bpy.context.view_layer.update()
    found, lent = twins(least), borrowed() if light else []
    count = [sum(len(v) for k, v in found.items() if k[0] == sky) for sky in (True, False)]
    print(f"{name}: twin pairs {count[0]} outside, {count[1]} indoors" + (f"; borrowed light {len(lent)}" if light else ""), flush=True)
    for (sky, one, two), v in sorted(found.items(), key=lambda q: (-q[0][0], -sum(x[0] for x in q[1].values())))[:SHOW]:
        print("   ", "OUT" if sky else "in ", " / ".join(one), "|", " / ".join(two), f"| {len(v)}, {sum(x[0] for x in v.values()):.3f} m2, largest at", max(v.values())[1])
    for row in lent[:SHOW]:
        print("    light", *row)


if __name__ == "__main__":
    for what in sys.argv[1:]:
        if what.endswith(".blend"):
            bpy.ops.wm.open_mainfile(filepath=what)
            report(Path(what).name, light=False, least=1e-4)
            continue
        module, _, site = what.partition(":")
        module = importlib.import_module(module)
        for s in [site] if site else module.SITES:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            module.build(s)
            report(s)
    sys.stdout.flush()
    os._exit(0)
