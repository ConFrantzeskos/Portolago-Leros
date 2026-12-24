"""Rebuild the island page's two base maps and its offline register.

Run from the repository root with Python 3.10 or later.
    python3 -m pip install contourpy numpy rasterio scipy shapely
    python3 pipeline/atlas/island_map.py
    python3 pipeline/atlas/island_map.py --check

Pass --register-only to update just the inline snapshot after editing
docs/island.geojson. That operation uses the Python standard library.
"""

import argparse
import json
from pathlib import Path
import re

from grid import utm

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/island"
PAGE = ROOT / "docs/island.html"
REGISTER = PAGE.with_suffix(".geojson")
MAJOR = {"secondary", "tertiary", "unclassified"}
FIELDS = "key name x y status sources evidence note frame".split()


def features(src):
    return json.loads(src.read_text(encoding="utf-8"))["features"]


def snapshot():
    rows = []
    for source in features(REGISTER):
        properties = source["properties"]
        rows.append(
            {
                "geometry": source["geometry"],
                "properties": {field: properties[field] for field in FIELDS},
            }
        )
    if not rows or len({row["properties"]["key"] for row in rows}) != len(rows):
        raise ValueError("Check for missing places or duplicate register keys")
    # Keep any HTML in the public descriptions inside this JSON script element.
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )


def path(shape, tolerance):
    """Simplify in atlas metres, then convert northings to SVG screen coordinates."""
    if shape.is_empty:
        return ""
    if hasattr(shape, "geoms"):
        return "".join(path(s, tolerance) for s in shape.geoms)
    s = shape.simplify(tolerance)
    if s.geom_type == "Polygon":
        return path(s.exterior, tolerance) + "".join(
            path(i, tolerance) for i in s.interiors
        )
    points = [(round(x), round(-y)) for x, y in s.coords]
    if len(points) < 2:
        return ""
    return (
        "M"
        + " ".join(f"{x},{y}" for x, y in points)
        + ("Z" if points[0] == points[-1] else "")
    )


def draw(kind, lines):
    return f'<path class="{kind}" d="{lines}"/>\n'


def name(x, y, text, size, kind):
    return f'<text class="place {kind}" x="{x}" y="{-y}" font-size="{size}">{text}</text>\n'


def scale(x, y, width, label, size):
    return (
        f'<g class="scale"><path d="M{x},{y}h{width}" />'
        f'<text x="{x + width / 2}" y="{y - size / 2}" font-size="{size}">{label}</text></g>\n'
    )


def svg(scope, view, title):
    return (
        f'<svg class="cartography" id="{scope}-base" viewBox="{view}" '
        f'role="img" aria-label="{title}" xmlns="http://www.w3.org/2000/svg">\n'
    )


def relief(coast):
    """Draw broad elevation bands, suppressing small islands of noisy DSM values."""
    import contourpy
    import numpy as np
    import rasterio
    from scipy.ndimage import gaussian_filter
    from shapely.geometry import Polygon

    with rasterio.open(DATA / "copernicus/leros-dsm.tif") as src:
        z = gaussian_filter(src.read(1), 2.0)
        contour = contourpy.contour_generator(z=z)
        for i, level in enumerate([40, 95, 150, 210, 270]):
            paths = ""
            for line in contour.lines(level):
                if len(line) < 10 or not np.allclose(line[0], line[-1]):
                    continue
                polygon = Polygon(
                    [
                        utm(*(src.transform * (col + 0.5, row + 0.5)))
                        for col, row in line
                    ]
                )
                if polygon.area >= 40000:
                    paths += path(polygon.intersection(coast), 35)
            if paths:
                yield draw("ridge elev-" + str(i), paths)


def overview(coast, roads):
    out = svg(
        "leros",
        "-7780 -4700 16700 13360",
        "Leros, north up. Lakki lies on the northern shore of the large bay in the south.",
    )
    out += draw("land", path(coast, 21))
    out += "".join(relief(coast))
    out += draw("arteries", "".join(path(w, 25) for t, w in roads if t in MAJOR))
    out += name(-4610, -1600, "Aegean Sea", 385, "ocean")
    # Public OpenStreetMap place nodes © contributors, ODbL 1.0.
    # Last pair is the text position, to avoid overlap with callouts.
    towns = [
        ("Partheni", 26.8083568, 37.1882292, -1400, 2600),  # 3595861770
        ("Alinda", 26.8345615, 37.1635294, 475, -365),  # 1842646860
        ("Xirokampos", 26.8681794, 37.1103882, 4120, -6800),  # 1842646865
    ]
    for town, lon, lat, x, y in towns:
        u, v = utm(lon, lat)
        out += f'<circle cx="{round(u)}" cy="{round(-v)}" r="48" fill="#173334"/>'
        out += name(x, y, town, 345, "town")
    return out + scale(-6630, 7600, 2000, "2 km", 330) + "</svg>"


def district(coast, roads):
    from shapely.geometry import Polygon, box

    out = svg(
        "lakki",
        "2050 3490 1100 715",
        "Lakki, north up. Gonia lies at the west end of the waterfront. The market is near the middle of town.",
    )
    # The narrower mobile view exposes additional terrain above and below.
    bounds = box(2045, -4580, 3155, -3100)
    out += draw("land", path(coast.intersection(bounds), 1))
    blocks = (
        Polygon([utm(*p) for p in f["geometry"]["coordinates"][0]])
        for f in features(DATA / "microsoft/footprints.geojson")
    )
    out += draw(
        "blocks",
        "".join(
            path(b.intersection(bounds), 0.7) for b in blocks if b.intersects(bounds)
        ),
    )
    for kind, major in [("lanes", False), ("arteries", True)]:
        out += draw(
            kind,
            "".join(
                path(w.intersection(bounds), 0.65)
                for t, w in roads
                if (t in MAJOR) == major and w.intersects(bounds)
            ),
        )
    out += name(2875, -4147, "Lakki Bay", 27, "ocean")
    return out + scale(2090, 3555, 100, "100 m", 21) + "</svg>"


def maps():
    from shapely.geometry import LineString, Polygon

    outline = features(DATA / "osm/leros.geojson")[0]["geometry"]["coordinates"][0]
    coast = Polygon([utm(*p) for p in outline])
    roads = [
        (
            e["properties"]["highway"],
            LineString([utm(*p) for p in e["geometry"]["coordinates"]]),
        )
        for e in features(DATA / "osm/roads.geojson")
    ]
    return {"leros": overview(coast, roads), "lakki": district(coast, roads)}


def replace(html, pattern, text):
    result, count = re.subn(pattern, lambda _: text, html, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one place to insert {pattern}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report stale content without editing the page",
    )
    parser.add_argument(
        "--register-only",
        action="store_true",
        help="Skip the map layers and their GIS dependencies",
    )
    args = parser.parse_args()
    original = PAGE.read_text(encoding="utf-8")
    tag = '<script type="application/json" id="island-backup">'
    updated = replace(original, tag + ".*?</script>", tag + snapshot() + "</script>")
    if not args.register_only:
        for key, markup in maps().items():
            updated = replace(
                updated, f'<svg class="cartography" id="{key}-base".*?</svg>', markup
            )
    if original == updated:
        print("Island page is current")
    elif args.check:
        raise SystemExit("Run pipeline/atlas/island_map.py to refresh docs/island.html")
    else:
        PAGE.write_text(updated, encoding="utf-8")
        print("Updated docs/island.html")


if __name__ == "__main__":
    main()
