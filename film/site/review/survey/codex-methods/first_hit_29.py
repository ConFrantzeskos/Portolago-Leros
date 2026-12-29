"""Check what covers each point of lips_29 with every mesh in the bare file.
Run with the project Blender Python at the repository root.
    first_hit_29.py town.blend sections.csv full.csv
This includes alternatives such as the town hall stumps. Do not read an
unfiltered first hit on one of these as the surface of the street in 1938.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def run(blend, source, dest):
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()), load_ui=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    with open(source, newline="") as f, open(dest, "w", newline="") as fp:
        rows = csv.DictReader(f)
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(rows.fieldnames + ["top", "z", "material"])
        for r in rows:
            u, v = map(float, (r["E"], r["N"]))
            hit, x, normal, face, obj, matrix = scene.ray_cast(
                graph, Vector((u, v, 1.95)), Vector((0, 0, -1)), distance=2.85)
            assert hit, (u, v)
            mesh = obj.evaluated_get(graph).data
            mat = ""
            if mesh.materials and 0 <= face < len(mesh.polygons):
                mat = mesh.materials[mesh.polygons[face].material_index].name
            w.writerow([*r.values(), obj.name, round(x.z, 5), mat])


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
