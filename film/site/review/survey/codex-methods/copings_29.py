"""Read a stored bare town. From the root with the project Blender Python:
    copings_29.py town.blend folder
Writes cap triangles and ground for contact_29.py, sections across all
fifteen domestic plots, the Casa Rossa and both flights at B. All lengths in m.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from shapely.geometry import LineString, Point

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon
import villas
import palazzine
import workers


def triangles(obj, material=None, tops_only=True):
    me = obj.data
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    a = np.array(obj.matrix_world)
    points = v.reshape(-1, 3) @ a[:3, :3].T + a[:3, 3]
    me.calc_loop_triangles()
    idx = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", idx)
    idx = idx.reshape(-1, 3)
    if material:
        indices = np.empty(len(me.loop_triangles), np.int32)
        me.loop_triangles.foreach_get("material_index", indices)
        keep = [i for i, m in enumerate(me.materials) if m.name.split(".")[0] == material]
        assert keep, obj.name
        idx = idx[np.isin(indices, keep)]
    t = points[idx]
    if not tops_only:
        return t
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    return t[n[:, 2] > 0.70 * np.linalg.norm(n, axis=1)] if material else t[n[:, 2] > 1e-10]


def at_foot(folder):
    site = "villa-02"
    with (folder / "cheeks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("flight part x y e n base terrace embedment".split())
        for side, terrace in [("north", 4.0), ("south", 3.60)]:
            for part, x, y, name in [("left", 7.90, -.60, "Walls"), ("right", 9.76, -.60, "Walls"),
                                     ("flight", 8.82, -.45, "Floors, steps and roofs")]:
                if side == "south":
                    x = 34 - x
                e, n = canon.on_grid(site, [(x, y)])[0]
                hits = []
                for k, o in s.surfaces.items():
                    if k.split(".")[0] != name:
                        continue
                    inv = o.matrix_world.inverted()
                    ok, p, *_ = o.ray_cast(inv @ Vector((e, n, 0)), inv.to_3x3() @ Vector((0, 0, 1)), distance=5)
                    if ok:
                        hits.append((o.matrix_world @ p).z)
                assert len(hits) == 1, (part, e, n, hits)
                w.writerow([side, part, round(x, 3), y, round(e, 5), round(n, 5),
                            round(hits[0], 5), terrace, round(terrace - hits[0], 5)])


def offsets(folder):
    # Separate spot tests of the garden side. Retain the original grid
    # readings, including failures, in written_29.py and terrace_29.py.
    spots = [("villa-01", 1.5, 38.5), ("villa-03", 37, -3.5),
             ("villa-03", 26, -3), ("villa-03", 20, -2.6),
             ("villa-04", 27.5324, 8.5561), ("villa-04", 27.5, 10.5)]
    with (folder / "offsets.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("site x y e n soil walk yard".split())
        for k, x, y in spots:
            p = canon.on_grid(k, [(x, y)])[0]
            yard = max((z for name in s.surfaces if name.startswith("Garden walls")
                        if (z := s.top(name, p, 7)) is not None), default=None)
            w.writerow([k, x, y, *np.round(p, 5), s.top(s.soil, p), s.top(s.walk, p), yard])


def sections(key, g, caps, writer):
    # Use the actual coping, even under the slats. A ray through a pier
    # will take the pier cap. The triangle test covers the lower band too.
    pts = caps.reshape(-1, 3)
    tree = BVHTree.FromPolygons(pts.tolist(), np.arange(len(pts)).reshape(-1, 3).tolist(), all_triangles=True)
    for tag, runs in [("back", g["backs"]), ("return", g["walls"]), ("front", [g["fence"]] if g.get("fence") else [])]:
        for i, run in enumerate(runs, 1):
            line = LineString(run)
            gates = [(line.project(Point(x, y)), w) for x, y, w in g["gates"]] if tag == "front" else []
            for d in np.arange(.05, line.length, .1):
                if any(abs(d - c) < width/2 + .01 for c, width in gates):
                    continue
                u = np.array(line.interpolate(d).coords[0])
                t = u - line.interpolate(d-.01).coords[0]
                normal = np.array([t[1], -t[0]]) / np.linalg.norm(t)
                offset = .24 if key == "casarossa-27" else .16
                p, left, right = canon.on_grid(key, [u, u-offset*normal, u+offset*normal])
                hit = tree.ray_cast(Vector((*p, 10)), Vector((0, 0, -1)))[0]
                z = round(hit.z, 5) if hit else None
                earth = [s.top(s.soil, v, 10) for v in (left, p, right)]
                assert None not in earth
                writer.writerow([key, tag, i, round(d, 3), *np.round(p, 5), z, *earth,
                                 round(z-max(earth), 5) if hit else ""])


def run(blend, folder):
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(blend.resolve())) as (data, _):
        keys = [k for k in data.objects if k.split(".")[0] in
                (s.soil, s.walk, "Walls", "Floors, steps and roofs", "Plinth and steps", "Garden walls, gates and paths • inferred")]
    s.read(blend, keys)
    at_foot(folder)
    offsets(folder)
    # Locate the yards by position, never by the numbers Blender assigned.
    centres = {k: np.mean(canon.on_grid(k, g["plot"]), axis=0) for k, g in villas.LAND.items()}
    assert len(centres) == 15
    caps = {}
    for k, obj in s.surfaces.items():
        if not k.startswith("Garden walls"):
            continue
        t = triangles(obj, "Precast cap")
        mid = (t.max(axis=(0, 1)) + t.min(axis=(0, 1)))[:2] * .5
        site = min(centres, key=lambda q: np.linalg.norm(centres[q] - mid))
        assert site not in caps, (site, mid)
        caps[site] = t
        if site in ("villa-01", "villa-02"):
            name = "yard.npy" if site == "villa-01" else "endyard.npy"
            np.save(folder / name, triangles(obj, tops_only=False))
    assert set(caps) == set(centres)
    with (folder / "sides.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("site kind run d e n coping left centre right clear".split())
        for key in sorted(caps):
            sections(key, villas.LAND[key], caps[key], w)
    # Casa Rossa's separate stone course, gonia.casa_rossa, at y=-12.115.
    # Isolate the porch rail's two garden walls by their sheet positions.
    key = "casarossa-27"
    pieces = []
    for k, o in s.surfaces.items():
        if k.split(".")[0] == "Plinth and steps":
            t = triangles(o)
            a = np.array(canon.on_sheet(key, t.mean(axis=1)[:, :2]))
            on = (abs(a[:, 1]+12.115) < .34) & (abs(a[:, 0]-.825) < 9.72)
            if on.any():
                pieces.append(t[on])
    assert len(pieces) == 1
    caps[key] = pieces[0]
    runs = [[(.825 + side*x, -12.115) for x in (3.5, 9.4)] for side in (-1, 1)]
    with (folder / "sides.csv").open("a", newline="") as f:
        sections(key, dict(backs=[], walls=runs), caps[key], csv.writer(f, lineterminator="\n"))
    print("Sites", {k: len(v) for k, v in caps.items()})
    np.savez(folder / "tops.npz", **caps)
    np.save(folder / "earth.npy", triangles(s.surfaces[s.soil]))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
    sys.stdout.flush()
    os._exit(0)
