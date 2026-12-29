"""Pair the foot and coping of each wall at each station in court_sight_29.
Add the proposed faces to the intervening buildings. Use ordinary Python
with NumPy from the repository root. Supply the Blender ray table as input.
    court_pairs_29.py rays.csv sight.csv [local_folder_for_bench_draw]
The last argument is optional. Drawings on private photographs stay local.
"""
from collections import Counter
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon


def segments(rows):
    """Zero-thickness test faces through just the spans probed in the town."""
    faces = {}
    for tag in ("west", "middle", "east"):
        run = [r for r in rows if r["strip"] == tag and r["band"] == "top" and float(r["offset"]) == 0]
        assert len(run) == 13
        high = [[float(r[k]) for k in ("e", "n", "z")] for r in run]
        low = [[e, n, canon.pavement(e, n)] for e, n, z in high]
        faces[tag] = low + high[::-1] + low[:1]
    return faces


def intervenes(eye, row, faces):
    """Ray to the proposed target, intersected with each other trial plane.
    No extension to the buildings. Other walls stay at the central estimate
    when the target alone is tested half a metre to each side.
    """
    end = np.array([float(row[k]) for k in ("e", "n", "z")])
    for name, face in faces.items():
        if name == row["strip"]:
            continue
        e = face[0][0]
        if end[0] == eye[0]:
            continue
        t = (e-eye[0])/(end[0]-eye[0])
        if 0 < t < 1:
            _, n, z = eye + t*(end-eye)
            if face[0][1] <= n <= face[12][1]:
                cap = np.interp(n, *np.array(face[13:-1][::-1])[:, 1:].T)
                if canon.pavement(e, n) <= z <= cap:
                    return name
    return ""


def render(name, faces, folder):
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"faces.json"
        path.write_text(json.dumps(faces))
        uv = bench.seen(bench.camera(name), [p for face in faces.values() for p in face])
        left, top = np.floor(uv.min(0)-15).astype(int)
        right, bottom = np.ceil(uv.max(0)+15).astype(int)
        times = min(9, max(1, int(1060/max(right-left, bottom-top))))
        crop = tuple(map(int, [left, top, right, bottom]))
        bench.draw(path, name, str(Path(folder)/(name+"-court.png")), times=times, crop=crop)


def run(source, out, folder=None):
    with open(source) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2106
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("camera strip offset pairs foot_open top_open both_open high_open "
                    "both_after_walls foot_after_walls top_after_walls first_hits other_faces").split())
        for name in dict.fromkeys(r["camera"] for r in rows):
            group = [r for r in rows if r["camera"] == name]
            c = bench.camera(name)
            eye = np.array([c[k] for k in ("east", "north", "height")])
            faces = segments(group)
            if folder:
                render(name, faces, folder)
            for tag in faces:
                for offset in (-.5, 0., .5):
                    part = [r for r in group if r["strip"] == tag and float(r["offset"]) == offset]
                    assert len(part) == 39
                    direct, left = {}, {}
                    obstacles, trials = Counter(), Counter()
                    for band in ("foot", "top", "high"):
                        at = [r for r in part if r["band"] == band]
                        assert len(at) == len(set(r["n"] for r in at)) == 13
                        direct[band], left[band] = set(), set()
                        for r in at:
                            if r["state"] != "clear":
                                obstacles[(band, r["occluder"] or r["state"])] += 1
                                continue
                            direct[band].add(r["n"])
                            cut = intervenes(eye, r, faces)
                            if cut:
                                trials[(band, cut)] += 1
                            else:
                                left[band].add(r["n"])
                    def counts(items):
                        return " / ".join(f"{a} {b} ({n})" for (a, b), n in items.items())
                    w.writerow([name, tag, offset, 13, len(direct["foot"]), len(direct["top"]),
                                len(direct["foot"] & direct["top"]), len(direct["high"]),
                                len(left["foot"] & left["top"]), len(left["foot"]), len(left["top"]),
                                counts(obstacles), counts(trials)])


if __name__ == "__main__":
    run(*sys.argv[1:])
