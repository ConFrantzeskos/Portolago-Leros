"""Validate the public camera and geographic data with the Python standard library."""
import csv
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MARKET = ROOT / "data/market"
ISLAND = ROOT / "data/island"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def coordinates(values, label):
    for lon, lat in values:
        require(26 < lon < 27.5 and 36.5 < lat < 38, f"Unexpected coordinates in {label}")


def layer(path, kind, key=None):
    data = json.loads((ISLAND / path).read_bytes())
    require(data["type"] == "FeatureCollection" and data["features"], path)
    require(data["attribution"] and data["license"], f"Missing source in {path}")
    seen = set()
    for i, item in enumerate(data["features"]):
        label = f"{path} feature {i}"
        geometry = item["geometry"]
        require(geometry["type"] == kind, label)
        points = geometry["coordinates"]
        if kind == "Polygon":
            require(points, label)
            for ring in points:
                require(len(ring) >= 4 and ring[0] == ring[-1], label)
                coordinates(ring, label)
        else:
            require(len(points) >= 2, label)
            coordinates(points, label)
        if key:
            value = item["properties"][key]
            require(value not in seen, f"Duplicate {key} {value}")
            seen.add(value)
    print(path, len(data["features"]), "features")


def animation():
    path = json.loads((MARKET / "path.json").read_bytes())
    require(len(path) == 3600, "Expected 120 seconds at 30 fps")
    for i, p in enumerate(path, 1):
        label = f"Invalid camera sample at frame {i}"
        require(len(p["eye"]) == 3 and len(p["quat"]) == 4, label)
        require(all(map(math.isfinite, [*p["eye"], *p["quat"], p["lens"], p["gain"]])), label)
        require(abs(math.hypot(*p["quat"]) - 1) < 1e-5, label)
        require(p["lens"] > 0 and p["gain"] > 0, label)
    chapters = (ROOT / "pipeline/chapters.txt").read_text()
    times = re.findall(r"START=(\d+)\s+END=(\d+)", chapters)
    end = 0
    for start, stop in times:
        require(end == int(start) < int(stop), "Gap or overlap between chapters")
        end = int(stop)
    require(len(times) == 10 and end == 120000, "Check chapter count or duration")
    print(len(path), "camera samples and", len(times), "chapters")


def research():
    with (MARKET / "dimensions.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(rows, "Empty dimensions file")
    for row in rows:
        if row["Metres"]:
            require(0 < float(row["Metres"]) < math.inf, "Invalid dimension")
        else:
            require(row["Reading"] == "Uncertain", "Missing dimension")
    with (MARKET / "sources.csv").open(encoding="utf-8", newline="") as stream:
        refs = list(csv.DictReader(stream))
    require(refs and all(r["title"] and r["url"].startswith("https://") for r in refs),
            "Missing title or source URL")
    print(len(rows), "plan readings and", len(refs), "source records")


if __name__ == "__main__":
    animation()
    research()
    layer("osm/leros.geojson", "Polygon")
    layer("osm/roads.geojson", "LineString", "osm_way")
    layer("microsoft/footprints.geojson", "Polygon", "source_line")
    with (ISLAND / "copernicus/leros-dsm.tif").open("rb") as image:
        require(image.read(4) in (b"II*\x00", b"MM\x00*"), "Invalid TIFF header")
    print("All checks passed.")
