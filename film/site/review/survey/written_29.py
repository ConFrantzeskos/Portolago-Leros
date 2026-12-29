"""Does the ground that was built stand where the sheets of the time write it?
    written_29.py town.blend [out.csv]          (the project's Blender Python, from anywhere)
Every written level of canon/land.toml, streets and gardens, against the finished town: earth, paving, steps and garden walls, looked at from above on a
small star of points round the place, because a written figure stands beside the thing it measures and not on it. A point passes when some surface within
1.5 m lies inside the figure's own margin and another 0.10 m. The lowest and the highest surface are printed too: a point that misses by the same amount as
its neighbours is a fault of the model and not of the reading.
"""
import csv
import os
import sys
import tomllib
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[4]
KINDS = ("Town ground", "Town streets", "Street • footpath", "Street • carriageway", "Street • kerb", "Garden walls", "Garden paths", "Steps", "Paving")
TABLES = ("streets", "gardens")
STAR = [(0.0, 0.0)] + [(r * cos(k * pi / 4), r * sin(k * pi / 4)) for r in (0.5, 1.0, 1.5) for k in range(8)]


def run(blend, out=None):
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()), load_ui=False)
    scene = bpy.context.scene
    land = tomllib.loads((ROOT / "pipeline/vision/canon/land.toml").read_text())["written"]
    for o in list(scene.objects):
        if o.type != "MESH" or not o.name.startswith(KINDS):
            bpy.data.objects.remove(o)
    graph = bpy.context.evaluated_depsgraph_get()
    rows, missed = [], {k: 0 for k in TABLES}
    unseen = 0
    for kind, points in land.items():
        if kind not in TABLES:
            continue
        for name, e, n, z, margin, source in points:
            seen = []
            for x, y in STAR:
                hit, p, *_ = scene.ray_cast(graph, Vector((e + x, n + y, z + 6)), Vector((0, 0, -1)), distance=12)
                if hit:
                    seen.append(p.z)
            if not seen:
                unseen += 1
                rows.append((kind, name, source, e, n, z, margin, "", "", "", "no ground"))
                continue
            best = min(seen, key=lambda v: abs(v - z))
            good = abs(best - z) <= margin + 0.10
            missed[kind] += not good
            rows.append((kind, name, source, e, n, z, margin, round(min(seen), 3), round(max(seen), 3), round(best - z, 3), "" if good else "misses"))
    head = "table place source e n written margin lowest highest nearest_less_written verdict".split()
    if out:
        with open(out, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([head, *rows])
    for r in rows:
        if r[-1]:
            print(f"{r[-1]:9s} {r[2]:10s} {r[1][:46]:46s} written {r[5]:6.2f} ±{r[6]:.2f}  built {r[7]} to {r[8]}  nearest {r[9]}")
    print(f"{len(rows)} written levels, {unseen} beyond the ground of the town;", ", ".join(f"{k}: {n} of {sum(r[0] == k for r in rows)} missed" for k, n in missed.items()))


if __name__ == "__main__":
    run(*sys.argv[1:])
    sys.stdout.flush()
    os._exit(0)
