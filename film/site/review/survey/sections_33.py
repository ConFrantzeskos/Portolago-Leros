"""Cuts through the finished bare town at the places Codex named before the seal (older-01.md).
    sections_33.py town.blend out.csv          (the project's Blender Python, from anywhere)
At each place two lines, one along and one across, a height every quarter of a metre from above. Printed: holes, and steps of more than 0.45 m between two neighbours,
with what lies on either side. A step is right at a wall, a kerb, a quay or a terrace, and wrong in open ground."""
import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from pipeline.engine.mesh_audit import section_vegetation

PLACES = {"1 school yard end": [(2966.25, -3943.75), (2960, -3980)], "2 store and parade": [(2290, -3966.25), (2280, -3942.5), (2330, -3935)],
          "3 Casa Rossa": [(2198.75, -4105), (2218.75, -4130)], "4 Regina and the survey margin": [(2587.64, -3562), (2760, -3560), (2910, -3556.25), (2178.75, -4021.25), (2600, -3550)],
          "5 Gonia and Temenia shore": [(2268.75, -4262.5), (2235, -4308.75), (2210, -4303.75), (3015, -4076.25), (2960, -4090), (2988.75, -4087.5)]}
HALF, EACH = 45.0, 0.25

bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()), load_ui=False)
s = bpy.context.scene
s.render.engine = "CYCLES"
for o in s.objects:                                                        # trees and the like are not ground
    if o.type == "MESH" and section_vegetation(o.name):
        o.hide_set(True)
        o.hide_viewport = True
deps = bpy.context.evaluated_depsgraph_get()


def top(e, n):
    hit, at, normal, _, ob, _ = s.ray_cast(deps, Vector((e, n, 90.0)), Vector((0, 0, -1)))
    return (at.z, ob.name) if hit else (None, "")


rows = []
for what, points in PLACES.items():
    for e, n in points:
        for way, (x, y) in (("west-east", (1, 0)), ("south-north", (0, 1))):
            line = []
            for k in range(int(2 * HALF / EACH) + 1):
                t = -HALF + k * EACH
                z, name = top(e + x * t, n + y * t)
                line.append((t, z, name))
                rows.append([what, e, n, way, t, "" if z is None else round(z, 3), name])
            holes = sum(z is None for _, z, _ in line)
            steps = [(t, z, v, a, b) for (_, z, a), (t, v, b) in zip(line, line[1:]) if z is not None and v is not None and abs(z - v) > 0.45]
            bare = [q for q in steps if q[3] == q[4]]
            print(f"{what} | {e:.0f} {n:.0f} {way}: holes {holes}, steps {len(steps)}, of them inside one surface {len(bare)}")
            for t, z, v, a, b in bare[:6]:
                print(f"      at {t:+.2f} m: {z:.2f} to {v:.2f}, {a[:40]}")
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("place,east,north,way,along,height,surface".split(","))
    w.writerows(rows)
