"""Read-only export of visible, evaluated geometry. Position, normal and material per indexed vertex."""

import hashlib
import json
from pathlib import Path

import bpy
import numpy as np

P = Path(__file__).resolve().parent
s = bpy.context.scene
src = Path(bpy.data.filepath)
dg = bpy.context.evaluated_depsgraph_get()
mats = []
idx = {}
sums = []
offset = 0


def mat(m):
    if m.name in idx:
        return idx[m.name]
    j = len(mats)
    idx[m.name] = j
    mats.append(dict(name=m.name, colour=list(m.diffuse_color[:3])))
    return j


def read(seq, name, cols, ty=np.float32):
    a = np.empty(len(seq) * cols, dtype=ty)
    seq.foreach_get(name, a)
    return a.reshape(-1, cols)


with open(P / "verts.bin", "wb") as vs, open(P / "tris.bin", "wb") as ts:
    for o in s.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render or not o.visible_get():
            continue
        ob = o.evaluated_get(dg)
        me = ob.to_mesh()
        if not len(me.polygons):
            ob.to_mesh_clear()
            continue
        me.calc_loop_triangles()
        M = np.array(ob.matrix_world, dtype="f")
        xyz = read(me.vertices, "co", 3) @ M[:3, :3].T + M[:3, 3]
        i = read(me.loops, "vertex_index", 1, np.int32).ravel()
        normals = read(me.corner_normals, "vector", 3) @ np.linalg.inv(M[:3, :3])
        normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-8)
        ma = np.array([mat(m) for m in me.materials], dtype=np.uint32)
        mid = ma[
            np.repeat(
                read(me.polygons, "material_index", 1, np.int32).ravel(),
                read(me.polygons, "loop_total", 1, np.int32).ravel(),
            )
        ]
        tris = read(me.loop_triangles, "loops", 3, np.int32)
        pts = np.empty((len(i), 7), np.float32)
        pts[:, :3] = xyz[i]
        pts[:, 3:6] = normals
        pts[:, 6] = mid
        pts.tofile(vs)
        (tris + offset).tofile(ts)
        sums.append(
            dict(
                name=o.name,
                triangles=len(tris),
                corners=len(i),
                lo=xyz.min(axis=0).tolist(),
                hi=xyz.max(axis=0).tolist(),
                materials=ma.tolist(),
            )
        )
        offset += len(i)
        ob.to_mesh_clear()
(P / "geometry.json").write_text(
    json.dumps(
        dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(), objects=sums, materials=mats),
        indent=1,
    )
)
print(
    "vertices",
    offset,
    "triangles",
    sum(x["triangles"] for x in sums),
    len(sums),
    len(mats),
    flush=True,
)
print([(i, m["name"]) for i, m in enumerate(mats)], flush=True)
