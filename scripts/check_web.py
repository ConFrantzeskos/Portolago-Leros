"""Check the browser model against the island register, offline."""

import json
from math import dist
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def check(test, label):
    if not test:
        raise ValueError(label)


def read(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data)
    check(magic == b"glTF" and version == 2 and length == len(data), f"Damaged file {path.name}")
    size, kind = struct.unpack_from("<I4s", data, 12)
    check(kind == b"JSON", path.name)
    scene = json.loads(data[20:20 + size])
    check(scene["asset"]["copyright"].startswith("ConFrantzeskos"), f"Missing credit in {path.name}")
    check("images" not in scene, f"Unexpected image in {path.name}")
    check(b"/Users/" not in data and b"/home/" not in data, f"Local path in {path.name}")
    return scene


def triangles(scene):
    return sum(scene["accessors"][p["indices"]]["count"] // 3 for m in scene["meshes"] for p in m["primitives"])


def extent(scene, node, at=(0, 0, 0), scale=(1, 1, 1)):
    """Return the lower and upper corners of a node, undoing the stored rounding."""
    move, size = node.get("translation", [0, 0, 0]), node.get("scale", [1, 1, 1])
    at = [a + s * m for a, s, m in zip(at, scale, move)]
    scale = [a * b for a, b in zip(scale, size)]
    corners = []
    if "mesh" in node:
        for p in scene["meshes"][node["mesh"]]["primitives"]:
            a = scene["accessors"][p["attributes"]["POSITION"]]
            corners += [[o + s * v for o, s, v in zip(at, scale, a[k])] for k in ("min", "max")]
    for child in node.get("children", []):
        corners += extent(scene, scene["nodes"][child], at, scale)
    return [[f(c[i] for c in corners) for i in range(3)] for f in (min, max)] if corners else []


def main():
    features = json.loads((DOCS / "island.geojson").read_text(encoding="utf-8"))["features"]
    places = {f["id"]: f["properties"] for f in features}
    ground, sites = read(DOCS / "leros-ground.glb"), read(DOCS / "leros-sites.glb")
    top = {n["name"]: n for n in (ground["nodes"][i] for i in ground["scenes"][0]["nodes"])}
    check({"terrain", "roads"} <= set(top), "Missing terrain or roads")
    lo, hi = extent(ground, top["terrain"])
    check(hi[0] - lo[0] > 12000 and hi[2] - lo[2] > 15000 and 320 < hi[1] < 335, "Terrain extent")
    built = {}
    for i in sites["scenes"][0]["nodes"]:
        node = sites["nodes"][i]
        key = node["name"].removeprefix("site-")
        check(key in places and node["extras"]["key"] == key, f"Unknown building {node['name']}")
        check(node["extras"]["lost"] == (places[key]["status"] == "lost"), f"Lost flag {key}")
        built[key] = extent(sites, node)
    check(set(places) - set(built) == {"F3"}, "Every place but the Merikia grounds needs a building")
    for key, (lo, hi) in built.items():
        p = places[key]
        check(dist(((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2), (p["x"], -p["y"])) < 60, f"Building {key} is out of place")
        if p.get("bounds"):
            a, b = p["bounds"]
            want = [a[0], a[2], -b[1]], [b[0], b[2], -a[1]]
            # The register boxes each part before turning it, so an angled building sits inside its bounds.
            out = max(max(w - x for x, w in zip(lo, want[0])), max(x - w for x, w in zip(hi, want[1])))
            check(out < 0.1, f"Building {key} leaves its registered bounds by {out:.2f} m")
            check(abs(hi[1] - want[1][1]) < 0.1, f"Building {key} has the wrong height")
    views = json.loads((DOCS / "leros-3d.json").read_text(encoding="utf-8"))["views"]
    check({k for k, v in views.items() if v} == {k for k, p in places.items() if p["frame"]} |
          {"gonia", "centre", "leros"}, "Camera views")
    script = (DOCS / "leros-3d.js").read_text(encoding="utf-8")
    check("SPDX-License-Identifier: MIT" in script, "Missing library licence")
    version = json.loads((ROOT / "pipeline/web/package.json").read_text(encoding="utf-8"))["dependencies"]["three"]
    check(f'"{version.split(".")[1]}"' in script, "Rebuild docs/leros-3d.js")
    size = sum((DOCS / n).stat().st_size for n in ("leros-ground.glb", "leros-sites.glb"))
    page = (DOCS / "island.html").read_text(encoding="utf-8")
    shown = int(re.search(r'id="model-size">(\d+) MB', page)[1])
    check(abs(size / 1e6 - shown) < 0.6, f"The page says {shown} MB, the files are {size / 1e6:.1f} MB")
    print(f"{len(built)} buildings, {triangles(ground) + triangles(sites):,} triangles, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
