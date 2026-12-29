"""Which sightlines to the three proposed walls are open in a bare town?
With Blender Python at repository root, pass town.blend and a CSV target.
No change to the camera or geometry. The 1938 town is the occlusion test
for every picture, so a hit is a prediction to check on the actual print.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon

# Central luminance cut in court_29, then test half a metre on either
# side across the available part of the court. Leave both abutments out.
bands = [("west", 2793.66, -3880, -3874, 1.11),
         ("middle", 2805.92, -3878.5, -3873, 2.20),
         ("east", 2820.38, -3878, -3871.5, 2.45)]
views = ["air-1940", "centre-east", "centre-north-east", "centre-before-the-raids",
         "air-2024-south-east", "air-2024-south-west"]


def run(blend, out):
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()), load_ui=False)
    graph = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("camera strip offset e n band z u v state occluder short_m".split())
        for name in views:
            camera = bench.camera(name)
            eye = Vector([camera[k] for k in ("east", "north", "height")])
            size = camera.get("size", camera.get("of"))
            for tag, e, start, end, high in bands:
                for d in (-.5, 0., .5):
                    for n in np.linspace(start, end, 13):
                        for band, h in (("foot", .12), ("top", high), ("high", 3.0)):
                            z = canon.pavement(e+d, n) + h
                            xyz = (e+d, n, z)
                            x, y = bench.seen(camera, [xyz])[0]
                            label, obstruction, short = "outside", "", ""
                            if 0 <= x < size[0] and 0 <= y < size[1]:
                                line = Vector(xyz)-eye
                                hit, p, _, _, o, _ = scene.ray_cast(graph, eye, line.normalized(), distance=line.length-.05)
                                label = "clear"
                                if hit:
                                    short = round(float((p-Vector(xyz)).length), 2)
                                    obstruction = o.name
                                    label = "blocked" if short >= 1. else "near"
                            w.writerow([name, tag, d, e+d, round(n, 4), band,
                                        *np.round([z, x, y], 3), label, obstruction, short])
    print("Read", blend)


if __name__ == "__main__":
    run(*sys.argv[1:])
    sys.stdout.flush()
    os._exit(0)
