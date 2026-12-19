import json
from pathlib import Path

import numpy as np

P = Path(__file__).parent
geo = json.loads((P / "geometry.json").read_text())
assert geo["materials"][39]["name"] == "Plaza" and geo["materials"][2]["name"] == "Pane"
np.array([m["colour"] + [1] for m in geo["materials"]], dtype="f").tofile(P / "colours.bin")
rng = np.random.default_rng(201)


def field(sz):
    a = rng.normal(size=(sz, sz)).astype("f")
    i = np.arange(1024) * sz / 1024
    t = i - np.floor(i)
    t = t * t * (3.0 - 2 * t)
    for j in range(2):
        a = ((1 - t) * a[:, i.astype("i")] + t * a[:, (i.astype("i") + 1) % sz]).T
    return a


a = sum(
    field(2**k) * [0, 0, 0.23, 0.29, 0.32, 0.32, 0.39, 0.31, 0.31, 0.34, 0.43][k]
    for k in range(2, 11)
)
b = field(512)
c = field(1024)
a = np.stack([a / a.std(), b, c, rng.normal(size=a.shape)], -1)
np.clip(128 + a * 43, 0, 255).astype("u1").tofile(P / "noise.bin")
# Spatially coherent batches for camera frustum culling.
p = np.fromfile(P / "verts.bin", "f").reshape(-1, 7)
tr = np.fromfile(P / "tris.bin", "i").reshape(-1, 3)
# Suppress only the neutral presentation plane. Use mapped town geometry beyond it.
tr = tr[p[tr[:, 0], 6] != 39]
ctx = np.load(P / "context.npz")
verts = ctx["xyz"]
tq = ctx["tri"]
ii = ctx["id"]
mats = ctx["mats"]
with open(P / "colours.bin", "ab") as f:
    np.column_stack([mats, np.ones(len(mats))]).astype("f").tofile(f)
t0 = verts[tq]
norm = np.cross(t0[:, 1] - t0[:, 0], t0[:, 2] - t0[:, 0])
norm /= np.maximum(np.linalg.norm(norm, axis=1)[:, None], 1e-10)
q = np.empty((len(tq), 3, 7), "f")
q[:, :, :3] = t0
q[:, :, 3:6] = norm[:, None, :]
q[:, :, 6] = ii[:, None] + 59
tr = np.concatenate([tr, np.arange(len(tq) * 3, dtype="i").reshape(-1, 3) + len(p)])
p = np.concatenate([p, q.reshape(-1, 7)])
del q, norm, t0
p.tofile(P / "staged.bin")
xyz = p[tr[:, 0], :3]
tags = np.clip(np.floor((xyz + 130) / 3.6), 0, 90).astype("i") @ np.array([1, 96, 9216])
tr = tr[tags.argsort(kind="stable")]
_, starts = np.unique(np.sort(tags), return_index=True)
parts = []
for start, stop in zip(starts, list(starts[1:]) + [len(tags)]):
    q = p[tr[start:stop].ravel(), :3]
    lo = q.min(axis=0)
    hi = q.max(axis=0)
    parts.append([*lo, *hi, 3 * start, 3 * (stop - start)])
# Store draw offsets and counts as integers. Over 2**24, single-precision floats
# may round a start to the middle of a triangle and produce stray faces.
batches = np.array([(k[:6], k[6:]) for k in parts], dtype=[("bounds", "<f4", 6), ("draw", "<u4", 2)])
assert batches.dtype.itemsize == 32
start, count = batches["draw"].T
assert (start % 3 == 0).all() and (count % 3 == 0).all() and (start[1:] == (start + count)[:-1]).all()
assert start[0] == 0 and start[-1] + count[-1] == tr.size
batches.tofile(P / "bounds.bin")
tr.tofile(P / "indices.bin")
print(len(parts), "batches")
