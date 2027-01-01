"""Thins a file too big for gltfpack, strip by strip, and writes it whole again. The rims of a strip stay as they are, so that no seam opens.
Goods, which are loose things smaller than half a metre or the size given, may be thinned across an edge of colour; walls never, or the light leaves shards on them.

python strips.py <in.glb from light.py> <out.glb> [strips, 4] [share, 0.3] [metres a wall may move, 0.007] [and goods, 0.007] [goods are smaller than, 0.5]        needs node and scipy
"""
import json
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

KIND = {5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
NAMES = ("POSITION", "NORMAL", "COLOR_0", "COLOR_1", "COLOR_2")
PACK = Path(__file__).resolve().parents[2] / "web" / "node_modules/.bin/gltfpack"


def read(path):
    """The five tables of a file's corners, and its triangles."""
    data = np.memmap(path, np.uint8, "r"); n = struct.unpack("<I", data[12:16].tobytes())[0]; doc = json.loads(data[20:20 + n].tobytes()); base = 28 + n
    def view(k):
        a = doc["accessors"][k]; v = doc["bufferViews"][a["bufferView"]]; wide = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; d = np.dtype(KIND[a["componentType"]])
        return np.ndarray((a["count"], wide), d, data, base + v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride", d.itemsize * wide), d.itemsize))
    p, = (p for m in doc["meshes"] for p in m["primitives"])
    return [view(p["attributes"][k]) for k in NAMES], view(p["indices"]).reshape(-1, 3)


def write(path, tables, tri):
    tables = [tables[0].astype("<f4"), tables[1].astype("<f4"), *(t.astype(np.uint8) for t in tables[2:])]; blob = [*tables, tri.astype("<u4")]; views, off = [], 0
    for i, x in enumerate(blob): views.append({"buffer": 0, "byteOffset": off, "byteLength": x.nbytes, "target": 34963 if i == 5 else 34962}); off += x.nbytes
    n = len(tables[0]); one = lambda k, kind, **more: {"bufferView": k, "componentType": kind, "count": n, **more}
    doc = {"asset": {"version": "2.0", "generator": "Portolago walk/light.py", "copyright": "Portolago contributors, CC BY-SA 4.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "walk"}],
           "meshes": [{"primitives": [{"attributes": {k: i for i, k in enumerate(NAMES)}, "indices": 5, "material": 0}]}], "materials": [{"doubleSided": True}], "buffers": [{"byteLength": off}], "bufferViews": views,
           "accessors": [one(0, 5126, type="VEC3", min=tables[0].min(0).tolist(), max=tables[0].max(0).tolist()), one(1, 5126, type="VEC3"), *(one(k, 5121, type="VEC4", normalized=True) for k in (2, 3, 4)),
                         {"bufferView": 5, "componentType": 5125, "count": tri.size, "type": "SCALAR"}]}
    j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + off) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", off, b"BIN\0"))
        for x in blob: f.write(x.tobytes())


def goods(at, tri, size):
    """Which triangles belong to a loose thing smaller than this, and which to a flat one: the letters of a sign, a label."""
    place = np.unique(np.round(at * 5000).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); n = place.max() + 1; e = place[tri]
    own = connected_components(coo_matrix((np.ones(2 * len(e), np.int8), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)), False)[1][place]
    lo = np.full((own.max() + 1, 3), 1e9); hi = -lo; np.minimum.at(lo, own, at); np.maximum.at(hi, own, at); big = (hi - lo).max(1); many = np.bincount(own).astype(float); k = len(many)
    off = at - np.stack([np.bincount(own, at[:, a], k) / many for a in range(3)], 1)[own]
    way = np.sqrt(np.maximum(np.linalg.eigvalsh(np.stack([np.stack([np.bincount(own, off[:, a] * off[:, b], k) / many for b in range(3)], 1) for a in range(3)], 1)), 0)) * 2
    flat = (way[:, 0] < 0.008) & (way[:, 1] > 0.2 * way[:, 2]) & (big < 0.5) & (big > 0.05); mine = own[tri[:, 0]]; return (big < size)[mine] & ~flat[mine], flat[mine]


def main(src, out, strips=4, share=0.3, walls=0.007, things=0.007, size=0.5):
    tables, tri = read(src); x = tables[0][:, 0]; mid = x[tri].mean(1); cuts = np.quantile(mid, np.linspace(0, 1, int(strips) + 1)[1:-1]); own = np.digitize(mid, cuts); del mid; got, base = [], 0
    for k in range(int(strips)):
        mine = np.array(tri[own == k], np.int64); loose, flat = goods(tables[0], mine, float(size)); a, b = Path(f"{out}.a.glb"), Path(f"{out}.b.glb")
        for name, which, slack, more in (("walls", ~loose & ~flat, walls, ["-slb"]), ("goods", loose, things, ["-sp"]), ("signs", flat, 0.001, ["-sp"])):
            if not which.any(): continue
            used, back = np.unique(mine[which], return_inverse=True); part = [t[used] for t in tables]; big = float(np.ptp(part[0], axis=0).max()); write(a, part, back.reshape(-1, 3)); del part, used
            subprocess.run([PACK, "-i", a, "-o", b, "-noq", "-kn", "-kv", *more, "-si", str(share), "-se", f"{float(slack) / big:.7f}"], check=True, capture_output=True); a.unlink()
            t, i = read(b); t, i = [np.array(y) for y in t], np.array(i, np.int64); b.unlink(); print("strip", k, name, back.size // 3, "->", len(i), "triangles", flush=True); got.append((t, i + base)); base += len(t[0])
    del tables, tri, x; write(out, [np.concatenate([g[0][c] for g in got]) for c in range(5)], np.concatenate([g[1] for g in got])); print("written", out, round(Path(out).stat().st_size / 1e6), "MB")


if __name__ == "__main__": main(*sys.argv[1:8])
