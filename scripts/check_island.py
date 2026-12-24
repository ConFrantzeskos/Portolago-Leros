"""Check the island edition, with or without the optional large Blender download."""
from collections import Counter, defaultdict
import csv
import json
from math import dist, isfinite
from pathlib import Path
import sys

from download import digest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm


def check(test, label):
    if not test:
        raise ValueError(label)


def main():
    docs = ROOT / "docs"
    report = json.loads((docs / "island.geojson").read_bytes())
    fs = report["features"]
    rows = {f["id"]: f["properties"] for f in fs}
    check(len(fs) == len(rows) == 46, "Missing or repeated island key")
    counts = Counter(p["status"] for p in rows.values())
    check(counts == dict(matched=19, survey=2, estimated=16, disputed=1,
                         lost=4, area=1, context=3), counts)
    data = ROOT / "data/island/microsoft/footprints.geojson"
    ids = {x["properties"]["source_line"] for x in json.loads(data.read_bytes())["features"]}
    sites = defaultdict(set)
    with (docs / "sites.csv").open(encoding="utf8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["map_key"]:
                sites[row["map_key"]].add(int(row["source_line"]))
    check(set(sites) == {f"{i:02d}" for i in range(1, 25)}, "Atlas key mismatch")
    for key, lines in sites.items():
        check(set(rows[key]["sources"]) == lines, "Atlas source mismatch " + key)
    frames, views, parts = [], {"gonia", "centre"}, 0
    for f in fs:
        p, key = f["properties"], f["id"]
        check(p["key"] == key and f["geometry"]["type"] == "Point", key)
        xy = utm(*f["geometry"]["coordinates"])
        check(dist(xy, [p["x"], p["y"]]) < 0.02, "Projection " + key)
        check(set(p["sources"]) <= ids and p["evidence"], "Evidence " + key)
        check((ROOT / "data/atlas" / p["note"]).is_file(), "Missing note " + key)
        check(isfinite(p["z"]), key)
        if p["status"] in {"context", "area", "lost"}:
            check(p["frame"] is None, "Unintended camera " + key)
            continue
        frames.append(p["frame"])
        parts += p["parts"]
        views.add({"F2": "lepida", "P1": "square"}.get(key, key))
        lo, hi = p["bounds"]
        check(len(lo) == len(hi) == 3 and all(isfinite(a) and isfinite(b) and a < b
              for a, b in zip(lo, hi)), "Invalid bounds " + key)
        check(p["parts"] > 0 and lo[2] - 0.05 <= p["grade"] <= hi[2], "Grade " + key)
        check(max(abs(x + .012) for x in p["rim_delta"]) < .002, "Ground joint " + key)
    check(sorted(frames) == list(range(13001, 15737, 72)), "Camera sequence")
    check(parts == 2440, "Part count")
    for view in views:
        image = docs / f"leros-{view}.jpg"
        content = image.read_bytes()
        check(content.startswith(b"\xff\xd8") and content.endswith(b"\xff\xd9"), image)
    print(f"{len(fs)} places, {len(frames)} site cameras, {parts} parts, {len(views)} views")
    model = ROOT / "blender/Leros.blend"
    if model.exists():
        checks = {line.split()[1]: line.split()[0] for line in (ROOT / "SHA256SUMS").read_text().splitlines()}
        check(digest(model) == checks[model.name], "Leros.blend differs from the release")
        print("Verified Leros.blend SHA-256")


if __name__ == "__main__":
    main()
