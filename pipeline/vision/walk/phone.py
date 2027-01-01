"""The phone's file, made from the finished computer file.

On leaves, all corners that stand at one place become one, so the thinning can run through a palm and the file carries each corner once. On walls they stay apart:
joined, they let the light of one face run on to the next. It moves nothing by more than another centimetre, or a roof comes through its lining, and never runs across an edge of light, which would leave shards on the walls.

python phone.py <walk.glb> <walk-phone.glb> [metres it may move, 0.01]        needs node
"""
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from buried import UNPACK

SLACK, MOST = 0.01, 0.8e6                   # metres the surface may move; triangles aimed at


def main(src, out, slack=SLACK):
    web = Path(__file__).resolve().parents[2] / "web" / "node_modules"
    with tempfile.TemporaryDirectory(dir=Path(out).resolve().parent) as t:
        t = Path(t); (t / "u.mjs").write_text(UNPACK % (web / "three/examples/jsm/libs/meshopt_decoder.module.js").as_uri()); subprocess.run(["node", t / "u.mjs", src, t / "x"], check=True)
        doc, data = json.loads((t / "x.json").read_text()), bytearray((t / "x.bin").read_bytes()); (t / "x.bin").unlink(); kind = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5126: "<f4"}
        def view(k):
            a = doc["accessors"][k]; v = doc["bufferViews"][a["bufferView"]]; wide = {"VEC3": 3, "VEC4": 4}[a["type"]]; d = np.dtype(kind[a["componentType"]])
            return np.ndarray((a["count"], wide), d, data, v["byteOffset"] + a.get("byteOffset", 0), (v.get("byteStride", d.itemsize * wide), d.itemsize))
        node, = (n for n in doc["nodes"] if "mesh" in n); p, = doc["meshes"][node["mesh"]]["primitives"]; a = p["attributes"]
        at, nor, paint, one, two = (view(a[k]) for k in ("POSITION", "NORMAL", "COLOR_0", "COLOR_1", "COLOR_2")); big = float(np.ptp(at.astype(float), axis=0).max()) * float(node.get("scale", [1])[0])
        i = doc["accessors"][p["indices"]]; v = doc["bufferViews"][i["bufferView"]]; tri = np.ndarray((i["count"],), {5123: "<u2", 5125: "<u4"}[i["componentType"]], data, v["byteOffset"])
        c = paint[:, :3].astype(int); leaf = (c[:, 1] > c[:, 0] + 8) & (c[:, 1] > c[:, 2] + 8)
        key = np.concatenate([at.astype(np.float64).view(np.int64).reshape(-1, 3), np.where(leaf, -1, np.arange(len(at)))[:, None]], 1)
        _, first, back, many = np.unique(key, axis=0, return_index=True, return_inverse=True, return_counts=True); back = back.ravel()
        for x in (nor, paint, one, two):
            m = np.stack([np.bincount(back, x[:, k].astype(float)) for k in range(x.shape[1])], 1) / many[:, None]
            if x is nor: lost = np.linalg.norm(m[:, :3], axis=1) < 1e-3; m[lost] = x[first][lost]
            x[first] = np.round(m).astype(x.dtype) if x.dtype.kind in "iu" else m.astype(x.dtype)
        tri[:] = first[back[tri]].astype(tri.dtype)
        j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4)
        with open(t / "y.glb", "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(data)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(data), b"BIN\0")); f.write(data)
        done = subprocess.run([web / ".bin/gltfpack", "-i", t / "y.glb", "-o", out, "-cc", "-kn", "-kv", "-vp", "14", "-vc", "8", "-vn", "8", "-si", f"{min(1, MOST * 3 / i['count']):.3f}", "-se", f"{float(slack) / big:.7f}", "-v"], check=True, capture_output=True, text=True)
    print(Path(out).name, len(back), "corners made", len(first), *(x[8:60] for x in (done.stdout + done.stderr).splitlines() if x.startswith("output: 1 mesh")), round(Path(out).stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__": main(*sys.argv[1:4])
