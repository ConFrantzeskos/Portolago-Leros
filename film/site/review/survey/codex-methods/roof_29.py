"""Compare two saved Via Querini shells at the square-ended corner, using Blender Python.
    roof_29.py before.blend after.blend
Measure in both directions, outside two small volumes. Sample the finished surface,
so a change in vertex numbering or a new triangulation does not read as a moved wall.
"""
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np


sites = [(2842.6, -3909.2), (2846.6, -3913.2)]


def sample(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(Path(path).resolve())) as (src, dst):
        if "S • corner" not in src.objects:
            raise ValueError(f"Corner house missing from {path}")
        dst.objects = ["S • corner"]
    ob = dst.objects[0]
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    mesh = ob.data
    mesh.calc_loop_triangles()
    points = [tuple(ob.matrix_world @ v.co) for v in mesh.vertices]
    tri = np.array([t.vertices[:] for t in mesh.loop_triangles], dtype=int)
    vertices = np.array(points)
    tree = BVHTree.FromPolygons(points, tri.tolist(), all_triangles=True)
    samples = np.vstack((vertices, vertices[tri].mean(axis=1)))
    skip = np.zeros(len(samples), dtype=bool)
    tops = []
    for east, north in sites:
        xyz, _, _, _ = tree.ray_cast(Vector((east, north, 17)), Vector((0, 0, -1)))
        if xyz is None:
            raise ValueError(f"Hole at {east}, {north}")
        tops.append(xyz.z)
        skip |= ((abs(samples[:, 0] - east) < .37) & (abs(samples[:, 1] - north) < .31)
                 & (samples[:, 2] >= 9.499))
    print("Tops, metres", np.round(tops, 4))
    return samples[~skip], tree, tops


def main(before, after):
    old, first, high = sample(before)
    new, second, low = sample(after)
    assert np.allclose(high, 10.55, atol=.001) and np.allclose(low, 9.50, atol=.001)
    for pts, tree in ((old, second), (new, first)):
        d = np.array([tree.find_nearest(x)[3] for x in pts])
        print("Samples", len(pts), "99th percentile and maximum in mm",
              np.round(np.percentile(d, [99, 100]) * 1000, 4), "at", pts[d.argmax()])
        assert d.max() < .010, "Review a change greater than 10 mm away from the two stacks"


if __name__ == "__main__":
    main(*sys.argv[1:])
    sys.stdout.flush()
    os._exit(0)
