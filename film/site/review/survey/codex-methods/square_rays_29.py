"""From the repository root, use the Blender Python and a bare town.
square_rays_29.py town.blend directory
First visible material along sightlines of the stored square camera, then
down from above the finished floors. Does not render or alter the camera.
"""
import csv
import os
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon


def frame(c):
    a, d, r = np.radians([c[k] for k in ("azimuth", "down", "roll")])
    f = np.array([np.sin(a)*np.cos(d), np.cos(a)*np.cos(d), -np.sin(d)])
    right = np.cross(f, (0, 0, 1))
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    return f, right*np.cos(r) + up*np.sin(r), up*np.cos(r) - right*np.sin(r)


def scanlines():
    # Quarter of a *native* pixel. Include samples either side of the
    # measured piers. Horizontal cuts locate the dark bays independently.
    for x in (6, 19, 30, 39, 50, 65, 80, 92, 105, 125, 140, 146, 154, 161,
              167, 174, 178, 180, 190, 197, 204, 205, 210, 221, 228, 243,
              251, 262, 270, 287, 302, 310, 330, 341, 349, 362, 365, 372,
              378, 380, 388, 404, 429, 443, 461, 478, 491, 501, 520, 539,
              582, 600, 610, 635, 647.5, 653, 660.5, 688, 705, 732, 737,
              750, 752, 762.5, 764, 777, 787, 800, 818):
        for y in np.arange(252, 391, .25):
            yield "v", x, y
    for y in (285, 310, 321, 332, 340, 345, 357, 363, 370):
        for x in np.arange(0, 832, .5):
            yield "h", x, y


def sections():
    for x in (10, 32, 40):
        for y in np.arange(-11, -1.49, .025):
            yield "hotel", x, y
    for y in (-1, 10, 18.85):
        for x in np.arange(2.5, 4.51, .01):
            yield "cinema", x, y
    for x in (-7.88, -6.4, -9.4):
        for y in np.arange(30.4, 41.51, .01):
            yield "cinema", x, y
    for x in (24.96, 29.7, 34.495):
        for y in np.arange(19.3, 21.51, .005):
            yield "townhall", x, y
    for x in (5.735, 12.05):
        for y in np.arange(-1, 1.51, .01):
            yield "customs", x, y
    for x in np.arange(-1, 1.51, .01):
        yield "customs", x, 10.24


def run(blend, target):
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()), load_ui=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    def cast(p, d, length):
        hit, q, normal, face, obj, matrix = scene.ray_cast(
            graph, Vector(p), Vector(d), distance=length)
        if not hit:
            return [""]*6
        mesh = obj.evaluated_get(graph).data
        mat = mesh.materials[mesh.polygons[face].material_index].name if mesh.materials and 0 <= face < len(mesh.polygons) else ""
        return [obj.name, mat, *[round(v, 5) for v in q], round(normal.z, 3)]

    c = bench.camera("square")
    eye = np.array([c[k] for k in ("east", "north", "height")])
    f, right, up = frame(c)
    target = Path(target)
    target.mkdir(exist_ok=True, parents=True)
    with (target / "sight.csv").open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow("scan x y object material E N z normal_z".split())
        for scan, x, y in scanlines():
            d = f*c["focal"] + (x-c["centre"][0])*right - (y-c["centre"][1])/c.get("stretch", 1)*up
            d /= np.linalg.norm(d)
            w.writerow([scan, x, y, *cast(eye, d, 170.)])
            if scan == "v" and y == 252:
                assert np.linalg.norm(bench.seen(c, [eye + 40*d])[0] - [x, y]) < 1e-6
    with (target / "down.csv").open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow("house u v object material E N z normal_z".split())
        for k, u, v in sections():
            xy, = canon.on_grid(k, [(u, v)])
            w.writerow([k, round(u, 4), round(v, 4), *cast([*xy, 2.55], [0, 0, -1], 3.5)])


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
