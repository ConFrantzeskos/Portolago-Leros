"""Read the footpath on the bare mesh against the precise written marks, at repo root.
    ../bl/bin/python -B film/site/review/survey/codex-methods/marks_29.py town.blend marks.csv
All heights on the local zero. The optional nearby hit is a search aid, never a substitute.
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


def nearby(e, n, z):
    """First hit on successive 10 cm rings, 100 directions clockwise from north."""
    angles = np.linspace(0, 2 * np.pi, 100, endpoint=False)
    for radius in np.arange(0, 3.001, .1):
        for x, y in zip(e + radius * np.sin(angles), n + radius * np.cos(angles)):
            height = s.top(s.walk, (x, y))
            if height is not None:
                return [round(x, 3), round(y, 3), height, round(height - z, 3)]
            if radius == 0:
                break
    return [None] * 4


def main(blend, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    surfaces = [s.walk, s.kerb, s.road, s.soil]
    s.read(blend, surfaces)
    with open(output, "w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["e", "n", "survey", "tol", "pavement", "walk", "kerb", "road", "soil",
                    "near_E", "near_N", "near_walk", "difference", "label"])
        for label, e, n, z, tol, *_ in canon.layer("land")["written"]["streets"]:
            if tol <= .10:
                w.writerow([e, n, z, tol, round(canon.pavement(e, n), 4),
                            *(s.top(k, (e, n)) for k in surfaces), *nearby(e, n, z), label])


if __name__ == "__main__":
    main(*sys.argv[1:])
    sys.stdout.flush()
    os._exit(0)
