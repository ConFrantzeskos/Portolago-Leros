"""Faces that stand inside a wall get the light of the nearest face that is seen, instead of black.

Where two parts of a building only touch, a joint thinner than a hair is left between them, and here and there a point of the picture falls through it on to a
face that no light ever reached: a black speck on a white wall. This changes no shape and nothing that can be seen by itself.

python buried.py <in.glb> <out.glb>       a finished, packed file (needs node for the unpacking; the result is packed again by gltfpack without thinning)
"""
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree

from glow import even, lamps
from rays import grow, meets

DIM, LIT, PART = 0.03, 0.04, 0.5             # PART: a joint between two boards still shows as a joint; only corners dimmer than DIM are asked whether they are shut in; LIT is surely seen
WAYS = np.array([(np.sqrt(u) * np.cos(a), np.sqrt(u) * np.sin(a), np.sqrt(1 - u)) for k in range(11) for u, a in [((k + 0.5) / 11, 2.399963 * k)]])


@njit(cache=True)
def roomy(o, A, U, V, box, wide):
    """Whether this is a place in the open: on every axis one can go `wide` metres one way or the other. Inside a wall, however long, one can't."""
    d = np.zeros(3)
    for k in range(3):
        d[:] = 0; d[k] = wide
        if meets(o, d, A, U, V, box, 1e-3, 1.0, False) < 2:
            d[k] = -wide
            if meets(o, d, A, U, V, box, 1e-3, 1.0, False) < 2: return False
    return True


@njit(parallel=True, cache=True)
def shut(P, Q, R, way, T, B, ways, A, U, V, box, free):
    """Whether a face is shut in on the side it looks to: of the rays from four points of it, no more than one comes out into the open."""
    out = np.ones(len(P), np.bool_)
    for i in prange(len(P)):
        n = way[i]; ok = 0
        if not 0.9 < (n * n).sum() < 1.1: continue                    # a face without a surface has no side
        t, b = T[i], B[i]
        for k in range(4):
            f = 1 / 3 if k == 0 else 0.1; o = (P[i] + Q[i] + R[i]) * f + n * 0.004
            if k == 1: o = o + P[i] * 0.7
            elif k == 2: o = o + Q[i] * 0.7
            elif k == 3: o = o + R[i] * 0.7
            for w in ways:
                d = (t * w[0] + b * w[1] + n * w[2]) * free
                if meets(o, d, A, U, V, box, 1e-3, 1.0, False) == 2 and roomy(o + d * 0.95, A, U, V, box, 0.5): ok += 1
                if ok > 1: break
            if ok > 1: break
        out[i] = ok < 2
    return out


def lift(at, nor, tri, c, c2, A, U, V, box, reach=0.6, free=0.5):
    """Both faces' light with the buried corners filled. Returns c, c2 and how many were changed."""
    a, b = c.mean(1), c2.mean(1); c, c2 = c.copy(), c2.copy(); hid = []
    for x, s in ((a, 1.0), (b, -1.0)):
        h = x < DIM; t = tri[h[tri].any(1)]; P, Q, R = (at[t[:, k]].astype(np.float64) for k in range(3)); way = np.cross(Q - P, R - P); way /= np.linalg.norm(way, axis=1)[:, None] + 1e-15
        way *= np.where((way * nor[t].mean(1)).sum(1) < 0, -s, s)[:, None]; T = np.cross(way, np.eye(3)[np.abs(way).argmin(1)]); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-15
        seen = ~shut(P, Q, R, way, T, np.cross(way, T), WAYS, A, U, V, box, free); h[t[seen].ravel()] = False; hid.append(h)      # a corner counts as buried only if every face that meets there is
    h1, h2 = hid; one, two = h1 & ~h2 & (b > DIM), h2 & ~h1 & (a > DIM); rest = np.flatnonzero((h1 | h2) & ~one & ~two); lit = np.flatnonzero(np.maximum(a * ~h1, b * ~h2) > LIT)
    c[one], c2[two] = PART * c2[one], PART * c[two]; changed = int(one.sum() + two.sum())
    if len(rest) and len(lit):
        far, k = cKDTree(at[lit]).query(at[rest], k=8, distance_upper_bound=reach, workers=4); ok = np.isfinite(far); near = lit[np.where(ok, k, 0)]; n = nor[rest]
        alike = np.abs((nor[near] * n[:, None]).sum(2)); w = np.exp(-np.where(ok, far, 9) / 0.05) * ok * (0.15 + alike ** 2)
        side = np.where((a[near] * ~h1[near] > b[near] * ~h2[near])[..., None], c[near], c2[near]); total = w.sum(1); good = total > 1e-12
        fill = (side * w[..., None]).sum(1) / np.maximum(total, 1e-12)[:, None]
        for x, h in ((c, h1), (c2, h2)): m = good & h[rest]; x[rest[m]] = PART * fill[m]
        changed += int(good.sum())
    return c, c2, changed


UNPACK = """
import {readFileSync, writeFileSync} from 'node:fs'; import {MeshoptDecoder} from '%s';
await MeshoptDecoder.ready; const b = readFileSync(process.argv[2]), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), parts = []; let off = 0;
for (const v of j.bufferViews) { const e = v.extensions.EXT_meshopt_compression, out = new Uint8Array(e.count * e.byteStride);
  MeshoptDecoder.decodeGltfBuffer(out, e.count, e.byteStride, bin.subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength), e.mode, e.filter);
  v.buffer = 0; v.byteOffset = off; v.byteLength = out.length; delete v.extensions; parts.push(out); const pad = -out.length & 3; if (pad) parts.push(new Uint8Array(pad)); off += out.length + pad; }
j.buffers = [{byteLength: off}]; for (const k of ['extensionsUsed', 'extensionsRequired']) if (j[k]) j[k] = j[k].filter(x => x !== 'EXT_meshopt_compression');
writeFileSync(process.argv[3] + '.json', JSON.stringify(j)); writeFileSync(process.argv[3] + '.bin', Buffer.concat(parts));
"""


def main(src, out):
    web = Path(__file__).resolve().parents[2] / "web" / "node_modules"
    with tempfile.TemporaryDirectory(dir=Path(out).resolve().parent) as t:
        t = Path(t); (t / "u.mjs").write_text(UNPACK % (web / "three/examples/jsm/libs/meshopt_decoder.module.js").as_uri()); subprocess.run(["node", t / "u.mjs", src, t / "x"], check=True)
        doc, data = json.loads((t / "x.json").read_text()), bytearray((t / "x.bin").read_bytes()); (t / "x.bin").unlink(); total = beside = 0
        kind = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5126: "<f4"}
        def view(k):
            a = doc["accessors"][k]; v = doc["bufferViews"][a["bufferView"]]; wide = {"VEC3": 3, "VEC4": 4}[a["type"]]; d = np.dtype(kind[a["componentType"]])
            return np.ndarray((a["count"], wide), d, data, v["byteOffset"] + a.get("byteOffset", 0), (v.get("byteStride", d.itemsize * wide), d.itemsize))
        for node in doc["nodes"]:
            if "mesh" not in node: continue
            size = float(node.get("scale", [1])[0])
            for p in doc["meshes"][node["mesh"]]["primitives"]:
                a = p["attributes"]; at = view(a["POSITION"]).astype(np.float32) * size; nor = view(a["NORMAL"]).astype(np.float32); nor /= np.linalg.norm(nor, axis=1)[:, None] + 1e-9
                v1, v2 = view(a["COLOR_1"]), view(a["COLOR_2"]); down = lambda v: 4 * (v[:, :3].astype(np.float32) / 255) ** 2
                i = doc["accessors"][p["indices"]]; v = doc["bufferViews"][i["bufferView"]]; tri = np.frombuffer(data, {5123: "<u2", 5125: "<u4"}[i["componentType"]], i["count"], v["byteOffset"]).reshape(-1, 3).astype(np.int64)
                one, two, three = (at[tri[:, k]].astype(np.float64) for k in range(3)); all_ = np.stack([one, two, three]); box = grow(all_.min(0), all_.max(0), all_.mean(0)); del all_
                (x, y), m = even(at, nor, lamps(v1, v2), down(v1), down(v2)); beside += m
                c, c2, n = lift(at, nor, tri, x, y, one, two - one, three - one, box); del one, two, three, box
                up = lambda x: (np.sqrt(np.clip(x / 4, 0, 1)) * 255 + 0.5).astype(np.uint8); v1[:, :3], v2[:, :3] = up(c), up(c2); total += n
        j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4)
        with open(t / "y.glb", "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(data)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(data), b"BIN\0")); f.write(data)
        bits = doc["accessors"][0]["max"]; bits = str(max(14, int(np.ceil(np.log2(max(bits) + 1))))) if doc["accessors"][0]["componentType"] == 5123 else "16"
        subprocess.run([web / ".bin/gltfpack", "-i", t / "y.glb", "-o", out, "-cc", "-kn", "-kv", "-vp", bits, "-vc", "8", "-vn", "8"], check=True, stdout=subprocess.DEVNULL)
    print(Path(src).name, total, "buried corners lit,", beside, "beside lamps evened;", round(Path(src).stat().st_size / 1e6, 1), "->", round(Path(out).stat().st_size / 1e6, 1), "MB, positions in", bits, "bits")


if __name__ == "__main__": main(*sys.argv[1:3])
