"""Geographical overlays for the Eastern Mediterranean and Dodecanese looks.

Run with Python 3 and Shapely 2. Takes the supplied where/sea.geojson and
where/make.py. Writes lanes.json beside this script unless --output is given.
All points are [longitude, latitude] in degrees. Join vertices by straight
segments. The bends have already been sampled and checked against land.

Place dots and direct distances belong to the brief. The connecting lines and
spacing of region labels are illustrative cartographic choices. They document
no specific sailing, navigable channel, charted course or territorial boundary.
"""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
import runpy

from shapely.affinity import scale
from shapely.geometry import LineString, Point, shape
from shapely.ops import nearest_points, unary_union

HERE = Path(__file__).resolve().parent

# Text anchors only. Country names describe the period. The Suez Canal label
# belongs at its northern entrance, since Natural Earth omits the canal here.
LABELS = {
    "blackSea": ("Black Sea", 32.55, 43.25),
    "marmara": ("Sea of Marmara", 28.18, 40.665),
    "aegean": ("Aegean Sea", 24.95, 38.55),
    "mediterranean": ("Mediterranean Sea", 23.92, 33.65),
    "ionian": ("Ionian Sea", 18.27, 37.53),
    "dodecanese": ("Dodecanese", 26.22, 36.24),
    "italy": ("Italy", 15.76, 40.63),
    "greece": ("Greece", 22.21, 39.32),
    "turkey": ("Turkey", 30.93, 38.49),
    "romania": ("Romania", 26.21, 44.82),
    "egypt": ("Egypt", 30.54, 30.16),
    "palestine": ("Palestine", 35.12, 31.89),
    "cyprus": ("Cyprus", 33.26, 35.04),
    "crete": ("Crete", 25.10, 35.20),
    "suezCanal": ("Suez Canal", 32.305, 31.265),
}

# Ids in the same order as make.py. Explicit names avoid transliteration rules.
IDS = {
    "Dardanelles": "dardanelles", "Istanbul": "istanbul", "Smyrna / Izmir": "smyrna",
    "Rhodes": "rhodes", "Piraeus": "piraeus", "Souda Bay": "soudaBay",
    "Alexandria": "alexandria", "Port Said": "portSaid", "Haifa": "haifa",
    "Beirut": "beirut", "Limassol": "limassol", "Tobruk": "tobruk",
    "Benghazi": "benghazi", "Taranto": "taranto", "Rome": "rome", "Constanta": "constanta",
}


def network(places):
    # At 1:10m the bay centre is inside the Leros polygon. Start in open
    # water SW of the mouth. Keep port dots at their original coordinates.
    entry = (26.806, 37.107)
    mouth = places["dardanelles"]["at"]
    black = (29.148, 41.31)
    split = (27.63, 35.49)
    return {
        # West of Patmos and Ikaria, east of Psara, west of Lesbos.
        "north": [
            entry, (26.65, 37.135), (26.30, 37.25), (25.89, 37.455), (25.77, 37.62),
            (25.71, 38.1), (25.735, 38.54), (25.69, 39.075), (25.77, 39.51),
            (25.91, 39.81), (26.02, 39.95), (26.12, 40.018), mouth,
        ],
        # Dardanelles, north of Marmara Island, then the Bosphorus.
        "straits": [
            mouth, (26.217, 40.044), (26.273, 40.055), (26.334, 40.085),
            (26.372, 40.119), (26.389, 40.148), (26.377, 40.178), (26.39, 40.2),
            (26.475, 40.232), (26.535, 40.279), (26.6, 40.315), (26.68, 40.396),
            (26.742, 40.447), (26.895, 40.47), (27.18, 40.555), (27.5, 40.713),
            (27.85, 40.80), (28.52, 40.868), (28.855, 40.923), (28.972, 40.969),
            (29.004, 40.995), (29.005, 41.012), (28.998, 41.031), (29.013, 41.041),
            (29.031, 41.048), (29.039, 41.054), (29.048, 41.066), (29.06, 41.09),
            (29.068, 41.113), (29.081, 41.133), (29.057, 41.155), (29.069, 41.17),
            (29.098, 41.192), (29.123, 41.22), (29.14, 41.245), black,
        ],
        "constanta": [
            black, (29.17, 41.625), (29.08, 42.75), (28.905, 43.82),
            (28.81, 44.075), (28.728, 44.143), places["constanta"]["at"],
        ],
        # West of Kos, between Karpathos and Rhodes. Share this leg once.
        "south": [
            entry, (26.765, 37.061), (26.766, 36.878), (26.82, 36.63),
            (27.02, 36.367), (27.365, 36.06), (27.48, 35.884), split,
        ],
        "alexandria": [
            split, (27.919, 34.89), (29.22, 32.62), (29.766, 31.55), (29.862, 31.223),
        ],
        "portSaid": [
            split, (28.344, 34.745), (31.62, 32.06), (32.20, 31.55), (32.312, 31.29),
        ],
        "haifa": [
            split, (28.57, 35.011), (31.02, 34.13), (34.54, 32.998),
            (34.937, 32.89), (35.011, 32.84),
        ],
        # South of Anafi and Santorini, between Kythera and Antikythera.
        "taranto": [
            entry, (26.689, 37.02), (26.548, 36.837), (26.204, 36.641),
            (25.976, 36.449), (25.829, 36.238), (25.458, 36.141), (24.623, 36.079),
            (23.21, 36.011), (22.018, 36.23), (21.581, 36.45), (20.221, 37.65),
            (17.546, 39.577), (17.155, 40.046), (17.124, 40.29),
            (17.177, 40.401), (17.224, 40.456),
        ],
    }


def round_bends(knots):
    """Sample one quadratic Bezier per bend, keeping all endpoints exact."""
    points = [knots[0]]
    for a, b, c in zip(knots, knots[1:], knots[2:]):
        for step in range(5):
            t = step / 4
            start, end = 0.38 * (1 - t)**2, 0.38 * t**2
            points.append([round(a[i] * start + b[i] * (1 - start - end) + c[i] * end, 5)
                           for i in (0, 1)])
    return points + [knots[-1]]


def check_lanes(lanes, land):
    lines = {key: LineString(points) for key, points in lanes.items()}
    for key, line in lines.items():
        if not line.is_simple or line.intersects(land):
            raise ValueError(f"{key} touches land or crosses itself at {line.intersection(land)}")
    for (a, one), (b, two) in combinations(lines.items(), 2):
        # An intersection is valid only where both polylines terminate.
        if not one.intersection(two).equals(one.boundary.intersection(two.boundary)):
            raise ValueError(f"Unexpected crossing or overlap between {a} and {b}")


def build(source):
    geo = json.loads((source / "sea.geojson").read_text(encoding="utf8"))
    meta = runpy.run_path(str(source / "make.py"))
    bay = meta["LEROS"]
    places, coasts, marked = {}, [], {}
    for feature in geo["features"]:
        item, geom = feature["properties"], feature["geometry"]
        if geom["type"] == "Point":
            name = item["name"]
            places[IDS[name]] = {
                "name": name, "at": geom["coordinates"], "km": item["km"],
                "nm": item["nautical_miles"], "bearing": item["bearing"],
                "what": item["what"], "today": item["today"],
            }
        else:
            polygon = shape(geom)
            coasts.append(polygon)
            if "dodecanese" in item:
                marked[item["dodecanese"]] = polygon
    if set(places) != set(IDS.values()):
        raise ValueError("Missing place from the supplied chart")

    # The coast is in the brief but is not one of the supplied dots. Find
    # the nearest point on the Anatolian polygon in a local equirectangular
    # projection, then check the brief's direct distance using its own method.
    asia = next(g for g in coasts if g.contains(Point(28, 38)))
    factor = math.cos(math.radians(bay[1]))
    projected = scale(asia, xfact=factor, origin=bay)
    dot = nearest_points(Point(bay), projected)[1]
    coast = [round(v, 5) for v in scale(dot, xfact=1 / factor, origin=bay).coords[0]]
    places["bodrum"] = {
        "name": "Bodrum peninsula", "at": coast, "km": 34, "nm": 18,
        "bearing": round(meta["bearing"](bay, coast)), "what": "nearest coast of Turkey",
        "today": None,
    }
    for place in places.values():
        km = meta["far"](bay, place["at"])
        if (round(km), round(km / 1.852)) != (place["km"], place["nm"]):
            raise ValueError(f"Direct distances disagree for {place['name']}")

    islands = {}
    for name, at in meta["DODECANESE"].items():
        if name in marked and not marked[name].covers(Point(at)):
            raise ValueError(f"{name} is outside its supplied polygon")
        islands[name.lower()] = {"name": name, "at": at, "pointOnly": name not in marked}
    if {i["name"] for i in islands.values() if i["pointOnly"]} != {"Lipsi", "Castellorizo"}:
        raise ValueError("Check which islands need point symbols")

    lanes = {key: round_bends(knots) for key, knots in network(places).items()}
    check_lanes(lanes, unary_union(coasts))
    return {
        "bay": bay,
        "titles": ["The eastern Mediterranean", "The Dodecanese"],
        "distanceNote": "Straight-line distances from the bay. Sea lanes are indicative.",
        "places": places, "islands": islands,
        "labels": {key: {"name": name, "at": (x, y)} for key, (name, x, y) in LABELS.items()},
        "lanes": lanes,
        "credit": geo["credit"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("film/site/review/where"))
    parser.add_argument("--output", type=Path, default=HERE / "lanes.json")
    args = parser.parse_args()
    data = build(args.source)
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
    print("Checked", len(data["lanes"]), "lanes,", len(data["places"]), "places and",
          len(data["islands"]), "islands. Wrote", args.output.name)
