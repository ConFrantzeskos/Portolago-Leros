"""Repeat the nineteen floor to pavement rays, this time across the boundary.
    lips_29.py town.blend sections.csv
Positions relative to the indoor ray in doors_29.py, in metres. The public
ray may be behind a kerb, so keep results for the full line including misses.
"""
import csv
import os
import sys
from pathlib import Path
import numpy as np

import bpy

from doors_29 import samples, s, canon


def run(blend, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pairs = list(samples())
    with bpy.data.libraries.load(str(Path(blend).resolve())) as (avail, _):
        keys = [k for k in avail.objects if any(k.split(".")[0] == label for _, label, *_ in pairs)]
    s.read(blend, [s.walk, s.road, s.kerb, s.soil, *keys])
    with open(output, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("pair site d E N floor walk road kerb earth".split())
        for i, (site, label, a, b) in enumerate(pairs, 1):
            p, q = np.array(canon.on_grid(site, (a, b)))
            length = np.linalg.norm(q-p)
            direction = (q-p)/length
            meshes = [k for k in keys if k.split(".")[0] == label]
            # Start inside and walk to a metre past the earlier outside station.
            for j in range(-16, round((length+1)*40)+1):
                d = j/40
                u = p + d*direction
                floor = max((z for k in meshes if (z := s.top(k, u, 1.95)) is not None), default=None)
                walks = [s.top(k, u) for k in (s.walk, s.road, s.kerb, s.soil)]
                w.writerow([i, site, d, *np.round(u, 5), floor, *walks])


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
