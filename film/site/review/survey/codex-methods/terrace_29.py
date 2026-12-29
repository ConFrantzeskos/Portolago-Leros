"""Reopen a bare town and measure sheet 28. Run in Blender's Python at project root.
    terrace_29.py town.blend plots.csv flights.csv
Original grid marks only, including misses and interferences. Three tracks per
threshold are written to sills.csv alongside plots.csv. Local wall sections
and stair lines are separate model checks. Distances and heights in metres.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon
import villas
from shapely.geometry import LineString, Point


def garden_surfaces(blend):
    """Use the same objects in the gate, terrace and stair checks."""
    with bpy.data.libraries.load(str(Path(blend).resolve())) as (data, _):
        groups = [[k for k in data.objects if k.startswith(prefix)] for prefix in
                  ("Garden walls, gates and paths", "Floors, steps and roofs", "Footings")]
    assert all(groups), "Missing garden, stair or footing geometry"
    return groups


def run(blend, marks, flights):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = garden_surfaces(blend)
    s.read(blend, [s.soil, s.walk, s.road] + sum(groups, []))

    def heights(key, q):
        base = canon.place(key)["level"]
        top = [s.top(k, q, base + 0.84) for k in (s.soil, s.walk, s.road)]
        hits = [max((z for k in group if (z := s.top(k, q, base + 0.84)) is not None), default=None) for group in groups]
        return [*top, *hits]

    names = ["earth", "walk", "road", "yard", "tread_or_floor", "footing"]
    with open(marks, "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["label", "site", "e", "n", "x", "y", "sheet", "tol", *names])
        for lab, e, n, z, tol, source in canon.layer("land")["written"]["gardens"]:
            if source != "incis-28":
                continue
            key = {"A1": "villa-01", "A1/B": "villa-01", "B": "villa-02",
                   "A": "villa-03", "B1": "villa-04"}[lab.split()[0]]
            x, y = canon.on_sheet(key, [(e, n)])[0]
            w.writerow([lab, key, e, n, round(x, 4), round(y, 4), z, tol, *heights(key, (e, n))])
    # Cross the threshold on three parallel tracks. The diagonal starts 8 m out.
    with open(Path(marks).with_name("sills.csv"), "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["site", "gate", "offset", "d", "e", "n", *names])
        for key in villas.SITES:
            g = villas.LAND[key]
            line = LineString(g["fence"])
            for gate, (x, y, width) in enumerate(g["gates"], 1):
                c = line.project(Point(x, y))
                def loc(d):
                    return np.array(line.interpolate(c + d).coords[0])
                t = loc(0.01) - loc(-0.01)
                t /= np.linalg.norm(t)
                for offset in (-0.3, 0, 0.3):
                    for d in np.arange(-160 if key == "villa-01" else -25, 26) / 20:
                        a = loc(0) + offset * t + d * np.array([-t[1], t[0]])
                        q = canon.on_grid(key, [a])[0]
                        row = heights(key, q)
                        w.writerow([key, gate, offset, d, *np.round(q, 5), *row])
                        if all(x is None for x in row[1:]):
                            # A deliberate joint in cast concrete is only 0.4 mm across.
                            for dx in (-0.01, -0.002, -0.001, 0.001, 0.002, 0.01):
                                near = canon.on_grid(key, [a + dx * np.array([-t[1], t[0]])])[0]
                                along = canon.on_grid(key, [a + dx * t])[0]
                                print("Bare point", key, gate, offset, d, dx, "fore", heights(key, near)[1],
                                      "across", heights(key, along)[1])
    # Travel along descent from each landing out past the bottom of the flight.
    with open(flights, "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["site", "line", "d", "e", "n", *names])
        lines = [
            ("villa-01", "east", 7.1, 23.3, 0, 1), ("villa-01", "south", 23.3, 7.1, 1, 0),
            ("villa-02", "front-N", 8.82, 0, 0, -1), ("villa-02", "front-S", 25.18, 0, 0, -1),
            ("villa-02", "rear-N", 6.45, 11.62, -1, 0), ("villa-02", "rear-S", 27.55, 11.62, 1, 0),
            ("villa-02", "rear-N2", 10.68, 8.95, 0, 1), ("villa-02", "rear-S2", 23.32, 8.95, 0, 1),
            ("villa-03", "front", 17.47, 1.05, 0, -1), ("villa-03", "side", 1.05, 14.30, -1, 0),
            ("villa-04", "turn-N", 4.95, 1.70, -1, 0), ("villa-04", "turn-S", 28.05, 1.70, 1, 0),
            ("villa-04", "kitchen-N", 1.10, 7.25, -1, 0), ("villa-04", "kitchen-S", 31.90, 7.25, 1, 0),
            ("villa-01", "wall-N", -2.5, 14.5, 0, 1), ("villa-01", "wall-S", 14.5, -2.5, 1, 0),
            ("villa-02", "wall-N", 4.2, -2.5, -1, 0), ("villa-02", "wall-S", 29.8, -2.5, 1, 0)]
        for key, runs in villas.RETURNS.items():
            for x, y, turn, width in runs:
                t = np.deg2rad(turn)
                label = "garden-" + ("N" if x < 10 and key != "villa-03" else "S")
                lines.append((key, label, x, y, round(np.cos(t)), round(np.sin(t))))
        for degrees in (31.05, 58.95):
            t = np.deg2rad(degrees)
            u, v = np.cos(t), np.sin(t)
            lines.append(("villa-01", "front-" + str(degrees), 8.8*u, 8.8*v, -u, -v))
        for key, label, x, y, dx, dy in lines:
            for d in np.arange(-5 if "wall" not in label else -20, 56) / 10:
                q = canon.on_grid(key, [(x + d*dx, y + d*dy)])[0]
                w.writerow([key, label, d, *np.round(q, 5), *heights(key, q)])


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
