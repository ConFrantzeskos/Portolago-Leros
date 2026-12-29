"""From the repository root with Blender Python, pass bare town and directory.
Extend the established lines through the shop rooms. Resolve the single
oblique street miss using a grid. Check actual coping edges from the water.
"""
import csv
import sys
import os
from pathlib import Path
from doors_29 import samples, canon
import bpy
import numpy as np
from mathutils import Vector
from shapely.geometry import LineString


def run(folder):
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()

    def top(en, high=2.4):
        hit, q, n, i, ob, _ = scene.ray_cast(graph, Vector((*en, high)), Vector((0, 0, -1)), distance=4)
        if not hit:
            return [""]*3
        me = ob.evaluated_get(graph).data
        return [ob.name, me.materials[me.polygons[i].material_index].name, round(q.z, 5)]

    with (folder/"shops.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("pair d E N object material z".split())
        for i, (house, _, a, b) in enumerate(samples(), 1):
            if house != "querini":
                continue
            p, q = np.array(canon.on_grid(house, [a, b]))
            for d in np.arange(.20, 2.51, .025):
                en = q + d*(p-q)/np.linalg.norm(p-q)
                w.writerow([i, round(d, 3), *np.round(en, 5), *top(en, 2.15)])

    with (folder/"foot.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("u v E N object material z".split())
        for u in np.arange(-7.90, -7.859, .002):
            for v in np.arange(30.67, 30.711, .001):
                en, = canon.on_grid("cinema", [(u,v)])
                w.writerow([round(u, 3), round(v, 3), *np.round(en, 5), *top(en, 2.55)])

    line = LineString(canon.line(canon.layer("edge")["lines"]["town_wall"]))
    wall = bpy.data.objects["Seafront • wall"]
    inv = wall.matrix_world.inverted()
    with (folder/"coping.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("s E N signed_distance z".split())
        for s in np.arange(370., 510.1, .25):
            p = np.array(line.interpolate(s).coords[0])
            n = (np.array(line.interpolate(s+.1).coords[0])-p)[::-1] * [1,-1]
            n /= np.linalg.norm(n)
            hit, q, _, _ = wall.ray_cast(inv @ Vector((*(p+n), .75)), inv.to_3x3() @ Vector((*-n, 0)), distance=1.1)
            if not hit:
                w.writerow([s, *np.round(p, 4), "", ""])
                continue
            delta = n @ (np.array((wall.matrix_world @ q)[:2])-p)
            hit, q, _, _ = wall.ray_cast(inv @ Vector((*(p-.08*n), 1.1)), inv.to_3x3() @ Vector((0,0,-1)), distance=.45)
            w.writerow([s, *np.round(p, 4), round(delta,5), round((wall.matrix_world @ q).z,5) if hit else ""])


if __name__ == "__main__":
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()), load_ui=False)
    run(Path(sys.argv[2]))
    os._exit(0)
