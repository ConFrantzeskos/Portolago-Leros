"""Rebuild one picture of a handed-over shot from its files alone, in Unreal's axes, and see whether everything falls where Blender put it.

python3 walk/check.py <folder of shot.py> <picture> <out.png>          needs numpy and pillow only

It reads the meshes as Unreal does (x, z, y of the glTF file, in centimetres), so it is also the shortest account of what goes where.
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

KIND = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def mesh(path):
    """The middle of every face, in Unreal's axes, and its colour in linear light."""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    top, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def read(i):
        a = top["accessors"][i]
        v, t, c, m = top["bufferViews"][a["bufferView"]], np.dtype(KIND[a["componentType"]]), WIDTH[a["type"]], a["count"]
        start, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or t.itemsize * c
        q = np.ndarray((m, c), t, data, start, (step, t.itemsize))
        return q / np.iinfo(t).max if a.get("normalized") else q

    at, colour = [], []
    for part in (p for m in top["meshes"] for p in m["primitives"]):
        f = read(part["indices"]).reshape(-1, 3).astype(int)
        at.append(read(part["attributes"]["POSITION"])[f].mean(1))
        colour.append(read(part["attributes"]["COLOR_0"])[:, :3][f].mean(1))
    at = np.concatenate(at)
    return np.stack([at[:, 0], at[:, 2], at[:, 1]], 1) * 100, np.concatenate(colour)


def turned(q, v):
    """A turn given as x y z w, applied to points."""
    u = np.array(q[:3])
    return v + 2 * np.cross(u, np.cross(u, v) + q[3] * v)


def seen(shot, cam, at):
    """Pixels from the left, pixels from the top, distance."""
    wide, tall = shot["size"]
    ahead, right, up = (turned(cam["turn"], np.array(a, float)) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    d = at - np.array(cam["place"])
    far, k = d @ ahead, cam["lens_mm"] / shot["film_width_mm"] * wide
    return wide / 2 + d @ right / far * k, tall / 2 - d @ up / far * k + cam["picture_moved_up_mm"] / shot["film_width_mm"] * wide, far


def main(folder, picture, out):
    folder, f = Path(folder), int(picture)
    shot = json.loads((folder / "shot.json").read_text())
    wide, tall = shot["size"]
    off = 0.0
    for c in shot["check_the_camera"]:
        x, y, _ = seen(shot, shot["camera"][c["picture"]], np.array([c["place"]], float))
        off = max(off, abs(x[0] - c["falls_on_pixel"][0]), abs(y[0] - c["falls_on_pixel"][1]))
    im, cam, meshes = np.full((tall, wide, 3), 0.55), shot["camera"][f], {}
    for name, thing in shot["things"].items():
        row = thing["pictures"][0] if thing.get("stays") else next((r for r in thing["pictures"] if r[0] == f), None)
        if row is None:
            continue
        at, colour = meshes.setdefault(thing["mesh"], None) or mesh(folder / "meshes" / f"{thing['mesh']}.glb")
        meshes[thing["mesh"]] = (at, colour)
        x, y, far = seen(shot, cam, turned(row[4:], at) + np.array(row[1:4]))
        ok = np.flatnonzero((far > 10) & (x >= 0) & (x < wide) & (y >= 0) & (y < tall))
        ok = ok[np.argsort(-far[ok])]
        im[y[ok].astype(int), x[ok].astype(int)] = colour[ok] ** (1 / 2.2)
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(out)
    print("CAMERA", "right to" if off < 0.2 else "WRONG BY", round(off, 2), "pixels")


if __name__ == "__main__":
    main(*sys.argv[1:4])
