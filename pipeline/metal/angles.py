import json
from pathlib import Path

import numpy as np

p = Path(__file__).resolve().parent
v = np.memmap(p / "verts.bin", "f", "r").reshape(-1, 7)
g = json.load(open(p / "geometry.json"))
i = 0
vs = []
ts = []
for obj in g["objects"]:
    w = v[i : i + obj["corners"]]
    i += obj["corners"]
    if obj["name"] == "Street • neutral surround":
        continue
    pts = w[:, :3]
    # An object's eight bounding corners conservatively include its silhouette.
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    box = np.array(np.meshgrid(*zip(lo, hi))).reshape(3, -1).T
    vs.append(box)
    if hi[2] > 15 or "Loggia masonry" in obj["name"] or "Threshold  /" in obj["name"]:
        ts.append(box)
pose = np.fromfile(p / "flight.bin", "f").reshape(3600, 4, 4)


def measure(V):
    projected = []
    for subset in np.array_split(pose, 36):
        eye = subset[:, 0, :3]
        h = (V[None] - eye[:, None]) @ subset[:, 1:, :3].transpose(0, 2, 1)
        xy = (
            h[:, :, :2]
            * np.array([1.0, -16.0 / 9])
            * subset[:, 0:1, 3:]
            / (h[:, :, 2:3].clip(0.001) * 36.0)
            + 0.5
        )
        projected.append(np.column_stack((xy.min(1), 1 - xy.max(1))))
    return np.vstack(projected)


def ranges(x):
    edges = np.diff(np.r_[0, x.astype(int), 0])
    return [
        [round(float(a / 30), 2), round(float(b / 30), 2)]
        for a, b in zip(np.where(edges == 1)[0], np.where(edges == -1)[0])
        if b - a >= 10
    ]


allb = measure(np.vstack(vs))
tower = measure(np.vstack(ts))
result = {
    "scope": "Conservative image bounds of the exported architecture, including palms and railings. Object bounding boxes before occlusion, sampled every frame. Times are seconds.",
    "block": ranges(allb.min(1) > 0.025),
    "tower_and_portico": ranges(tower.min(1) > 0.025),
}
print(result)
for t in [
    0,
    3,
    6,
    8,
    9,
    11,
    12,
    13,
    14,
    15,
    16,
    17,
    18,
    19,
    20,
    21,
    22,
    23,
    24,
    25,
    38,
    39,
    40,
    41,
    42,
    43,
    44,
    45,
    46,
    47,
    67,
    116,
    117,
    118,
    119,
    119.97,
]:
    a = int(t * 30)
    print(t, allb[a].round(2) if t < 37 or t > 107 else tower[a].round(2))
(p / "framing.json").write_text(json.dumps(result, indent=2))
