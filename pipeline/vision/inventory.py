"""The objects of one building in a town file, with their boxes on the grid: what research/objects.py ties to the record.

    python inventory.py town.blend "16  " ../../research/record/objects/market-model.csv
"""
import csv
import sys

import bpy
from mathutils import Vector


def main(town, group, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(town) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith(group)]
    for c in dst.collections:
        bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.update()
    lines = []
    for c in dst.collections:
        for o in c.all_objects:
            if o.type not in ("MESH", "CURVE", "FONT") or o.type == "MESH" and not len(o.data.vertices):
                continue
            p = [o.matrix_world @ Vector(q) for q in o.bound_box]
            lines.append([o.name, *(" ".join(f"{f(q[i] for q in p):.1f}" for i in range(3)) for f in (min, max))])
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["object", "from", "to"])
        w.writerows(sorted(lines))
    print(len(lines), "objects")


if __name__ == "__main__":
    main(*sys.argv[1:4])
