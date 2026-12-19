"""Place the same footings as the project town build under the market without changing survey meshes."""

import json
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent
st = np.load(P / "setting.npz", allow_pickle=False)
vectors = [st["xyz"]]
faces = [st["tri"]]
colours = [st["id"]]
geo = json.loads((P / "geometry.json").read_text())
o = next(m for m in geo["objects"] if m["name"] == "complete_ground_plinth")
i = geo["objects"].index(o)
k = sum(m["triangles"] for m in geo["objects"][:i])
t = np.fromfile(P / "tris.bin", "i").reshape(-1, 3)[k : k + o["triangles"]]
u, inv = np.unique(t.ravel(), return_inverse=True)
v = np.fromfile(P / "verts.bin", "f").reshape(-1, 7)[u, :3].copy()
depth = 1.16521
v[:, 2] = np.where(v[:, 2] < -0.09, -depth, -0.172)


def add(v, f):
    faces.append(np.array(f, dtype=np.int32) + sum(map(len, vectors)))
    colours.append(np.full(len(f), 3, dtype=int))
    vectors.append(np.array(v, "f"))


add(v, inv.reshape(-1, 3))


def strip(p, h):
    v = [(*a, z) for z in (-depth, h) for a in p]
    f = []
    for a, b, c, d in [(3, 2, 1, 0), (4, 5, 6, 7)] + [
        (i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)
    ]:
        f.extend([(a, b, c), (a, c, d)])
    add(v, f)


strip([(-21.22, -1.725), (-14.25, -1.75), (-14.42, 1.51), (-21.65, 1.42)], -0.06)
for i, (a, n) in enumerate(
    [
        ((-24.155134, -4.98448), (-0.994745, -0.102381)),
        ((-23.163552, -14.618817), (-0.081566, -0.996668)),
    ]
):
    a, n = np.array(a), np.array(n)
    d = np.array([-n[1], n[0]])
    b = a + d * (9.685 if i == 0 else 9.906)
    strip(
        [
            a + n * 0.97 - d * 0.25,
            b + n * 0.97 + d * 0.25,
            b - n * 0.06 + d * 0.25,
            a - n * 0.06 - d * 0.25,
        ],
        -0.238,
    )
mats = np.array(
    [
        [0.41, 0.35, 0.275],
        [0.085, 0.242, 0.32],
        [0.174, 0.167, 0.164],
        [0.506, 0.462, 0.41],
        [0.072, 0.105, 0.053],
        [0.133, 0.088, 0.054],
        [0.101, 0.146, 0.175],
        [0.187, 0.159, 0.138],
        [0.44, 0.388, 0.327],
        [0.77, 0.619, 0.426],
        [0.798, 0.762, 0.687],
    ],
    dtype="f",
)


# Street planting based on the arcade, street and piazza photos.
# Retain the surrounding town as a separate illustrative setting.
def place(v, f, k, origin, offset, scale, rotation=0):
    u, ff = np.unique(f.ravel(), return_inverse=True)
    a = v[u, :3].astype(float) - origin
    c = np.cos(rotation)
    s = np.sin(rotation)
    a[:, :2] = a[:, :2] @ np.array([[c, s], [-s, c]])
    a = a * np.array(scale) + offset
    faces.append(ff.reshape(-1, 3).astype(np.int32) + sum(map(len, vectors)))
    vectors.append(a.astype("f"))
    colours.append(k.astype(int))


# Reuse a landmark pine, the actual Phoenix fronds, and court understory.
vv = st["xyz"]
ff = st["tri"]
mm = st["id"]


def tree(x, y, z, size, rot):
    q = np.r_[np.flatnonzero(mm == 5)[:121380], np.flatnonzero(mm == 4)[:115632]]
    place(vv, ff[q], mm[q], [1.3425, -29.014, -0.792], [x, y, z], size, rot)


vv0 = np.fromfile(P / "verts.bin", "f").reshape(-1, 7)
ff0 = np.fromfile(P / "tris.bin", "i").reshape(-1, 3)


def group(test):
    mask = np.repeat(
        [test(o["name"]) for o in geo["objects"]], [o["triangles"] for o in geo["objects"]]
    )
    g = ff0[mask]
    return g, vv0[g[:, 0], 6].astype(int)


fr, kind = group(lambda n: n.startswith("Phoenix  /") and "." not in n)
shrub, sk = group(lambda n: n == "Context • broadleaf understory")
sxy = vv0[shrub, :3].mean(axis=1)
shrubpart = (sxy[:, 0] > 1) & (sxy[:, 1] > 2.0)


def palm(x, y, z, size, rot):
    place(vv0, fr, kind - 29, [0.84, 0.17, 0], [x, y, z], size, rot)


def bush(x, y, z, sx, sy, sz, rot=0):
    k = sk[shrubpart]
    place(
        vv0,
        shrub[shrubpart],
        np.where(k == 1, 5, k - 30),
        [2.12, 4.0, 0],
        [x, y, z],
        [sx, sy, sz],
        rot,
    )


tree(-29.9, 8.4, -0.82, [0.89, 0.84, 0.89], 1.38)
tree(-45.8, 20.9, -0.65, [1.07, 1.06, 1.04], 2.7)
palm(-6.4, -25.8, -0.64, [1.1, 1.12, 0.91], 1.4)
for j in range(7):
    bush(
        -29.8 + 0.17 * j,
        -5.0 + j * 1.22,
        -0.52 - j * 0.023,
        1.0,
        1.0,
        0.8 + 0.13 * np.sin(j),
        j * 2.39,
    )
for j in range(4):
    bush(-30.26 + 0.16 * j, 6.21 + j * 1.12, -0.79, 1.0, 1.1, 0.94, j * 1.58)
mats = np.vstack(
    [
        mats,
        np.asarray(
            [m["colour"] for m in geo["materials"][40:54] + geo["materials"][55:58]], dtype="f"
        ),
    ]
)
np.savez(
    P / "context.npz",
    xyz=np.concatenate(vectors),
    tri=np.concatenate(faces),
    id=np.concatenate(colours),
    mats=mats,
)
