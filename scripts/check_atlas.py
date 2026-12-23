"""Audit the atlas offline with Python 3.9+. Run with --inputs-only before building.

The saved bounds and margins come from pipeline/atlas/review.py. Rerun that
script in Blender after changing the scene. This check cannot evaluate a blend.
"""

import argparse
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

KEYS = [f"{n:02}" for n in range(1, 25)]
PLATES = KEYS + ["X1", "X2", "X3", "X4"]
GROUPS = ["officers"] * 4 + ["nco"] * 6 + ["workers"] * 5 + ["civic"] * 9
LIBRARY = {
    "INCIS": "03",
    "Cinema": "17",
    "School": "18",
    "Church": "19",
    "Poseidonio": "21",
    "Civic": "22",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def project_root():
    here = Path(__file__).resolve().parent
    for root in (here.parent, here, here / "repo", Path.cwd()):
        if (root / "data/atlas").is_dir() and (root / "docs").is_dir():
            return root
    raise ValueError(
        "Cannot find data/atlas and docs beside the script or in the project root"
    )


def read(path):
    return json.loads(path.read_bytes())


def vector(v, size):
    return len(v) == size and all(
        type(x) in (float, int) and math.isfinite(x) for x in v
    )


def area_vector(points):
    """Twice the oriented polygon area, projected onto each coordinate plane."""
    return [
        sum(
            p[i - 2] * q[i - 1] - p[i - 1] * q[i - 2]
            for p, q in zip(points, points[1:] + points[:1])
        )
        for i in range(3)
    ]


def check_components(data):
    with gzip.open(data / "components.json.gz") as stream:
        library = json.load(stream)
    require(library.keys() == LIBRARY.keys(), "Expected the six architectural studies")
    counts = {}
    vertices = faces = 0
    for study, parts in library.items():
        names = set()
        points = []
        for part in parts:
            name = part["name"]
            where = f"{study} / {name}"
            require(
                name.strip() and name not in names,
                f"Empty or duplicate name in {where}",
            )
            names.add(name)
            pts, fs, mats, ids = (part[key] for key in ("pts", "fs", "mats", "ids"))
            require(
                pts and all(vector(p, 3) for p in pts), f"Invalid vertex in {where}"
            )
            require(
                fs and len(fs) == len(ids), f"Missing faces or material IDs in {where}"
            )
            require(
                mats and all(m.strip() for m in mats), f"Missing material in {where}"
            )
            for n, (face, material) in enumerate(zip(fs, ids)):
                label = f"{where}, face {n}"
                require(
                    type(material) is int and 0 <= material < len(mats),
                    f"Material index in {label}",
                )
                require(
                    len(face) >= 3
                    and len(set(face)) == len(face)
                    and all(type(i) is int and 0 <= i < len(pts) for i in face),
                    f"Indices in {label}",
                )
                poly = [tuple(pts[i]) for i in face]
                require(
                    len(set(poly)) == len(face)
                    and math.hypot(*area_vector(poly)) > 1e-10,
                    f"Collapsed polygon in {label}",
                )
            points.extend(pts)
            faces += len(fs)
        require(points, f"No geometry in {study}")
        dx, dy, dz = [max(axis) - min(axis) for axis in zip(*points)]
        require(
            5 < min(dx, dy) <= max(dx, dy) < 120 and 2 < dz < 28,
            f"Unexpected source extents in {study}: {dx}, {dy}, {dz}",
        )
        vertices += len(points)
        counts[LIBRARY[study]] = len(parts)
    # Two archived cinema piers become two round shafts in one mesh.
    piers = [
        p
        for p in library["Cinema"]
        if p["name"].startswith("Cinema front entrance support")
    ]
    require(
        len(piers) == 2 and counts["03"] == 476,
        "Check the cinema piers and Type A parts",
    )
    counts["17"] -= 1
    print(f"{len(library)} studies, {vertices:,} vertices, {faces:,} faces")
    return counts


def check_register(root):
    docs = root / "docs"
    footprints = read(root / "data/island/microsoft/footprints.geojson")["features"]
    ids = {str(f["properties"]["source_line"]) for f in footprints}
    require(len(ids) == len(footprints), "Duplicate Microsoft source line")
    groups = dict(zip(KEYS, GROUPS))
    groups[""] = "footprint"
    rows, labels = {}, {}
    with (docs / "sites.csv").open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            line, key = r["source_line"], r["map_key"]
            require(
                line in ids and line not in rows,
                f"Missing or repeated footprint MS{line}",
            )
            require(
                r["group"] == groups[key] and r["site_label"].strip(),
                f"Label for MS{line}",
            )
            require(
                r["licence"] == "CDLA-Permissive-2.0"
                and r["source"].strip()
                and r["licence_text"] == "CDLA-Permissive-2.0.txt",
                f"Source notice for MS{line}",
            )
            rows[line] = key
            if key:
                label = (r["group"], r["site_label"])
                require(
                    labels.setdefault(key, label) == label,
                    f"Inconsistent label for site {key}",
                )
    require(
        (docs / "CDLA-Permissive-2.0.txt").read_bytes()
        == (root / "data/island/microsoft/CDLA-Permissive-2.0.txt").read_bytes(),
        "CDLA text differs",
    )
    expected = Counter(KEYS + ["02", "19", "19"] + [""] * 302)
    require(
        Counter(rows.values()) == expected,
        "Expected 329 footprints across 24 sites and context",
    )

    # The printable map gives each Microsoft outline in metres from its top left.
    svg = ElementTree.parse(docs / "atlas-map.svg")
    paths, markers, sites = {}, {}, defaultdict(list)
    for p in svg.iterfind(".//{*}path[@data-ms]"):
        line, key, shape = p.get("data-ms"), p.get("data-key"), p.get("d")
        require(
            line in rows and rows[line] == key and line not in paths,
            f"SVG mapping for MS{line}",
        )
        require(shape.startswith("M") and shape.endswith("Z"), f"Open outline MS{line}")
        ring = [tuple(map(float, pt.split(","))) for pt in shape[1:-1].split()]
        require(
            len(set(ring)) >= 3 and all(0 < x < 1080 and 0 < y < 720 for x, y in ring),
            f"Invalid map extent for MS{line}",
        )
        paths[line] = (key, shape)
        if key:
            sites[key].extend((2048 + x, -3518 - y) for x, y in ring)
    for m in svg.iterfind(".//{*}g[@data-key]"):
        key = m.get("data-key")
        require(key not in markers, f"Duplicate marker {key}")
        markers[key] = (m.get("data-group"), m.get("data-name"))
    require(
        paths.keys() == rows.keys() and markers == labels,
        "Printable map and register differ",
    )
    print(f"{len(rows)} footprints, {len(sites)} sites, including splits at 02 and 19")
    return rows, sites, paths, markers


def check_registration(root, rows):
    r = read(root / "data/atlas/registration.json")
    require(
        "EPSG:32635" in r["crs"]
        and vector(r["origin"], 2)
        and math.dist(r["origin"], (484248.950103, 4113389.371344)) < 1e-5,
        "Atlas grid origin",
    )
    roads = read(root / "data/island/osm/roads.geojson")["features"]
    ways = {f["properties"]["osm_way"] for f in roads}
    centres = {}
    for group in ("officers", "nco", "workers"):
        tr, sites = r[group]["transform"], r[group]["sites"]
        keys = [k for k, g in zip(KEYS, GROUPS) if g == group]
        require(len(sites) == len(keys), f"Site count for {group}")
        scale = tr.get("scale_m_px", tr.get("uniform_grid_m_per_pixel"))
        (a, b), (c, d) = tr["A"]
        require(
            scale > 0
            and abs(math.hypot(a, b) - scale) < 1e-8
            and abs(a + d) < 1e-8
            and abs(b - c) < 1e-8,
            f"Pixel transform for {group}",
        )

        def project(pixel):
            x, y = (p - o for p, o in zip(pixel, tr.get("source_origin_px", [0, 0])))
            u, v = tr.get("local_origin_m", tr.get("offset_xy"))
            return a * x + b * y + u, c * x + d * y + v

        # Positions and residuals are independently rounded to centimetres.
        controls = tr.get("controls", tr.get("road_controls"))
        require(len(controls) >= 2, f"Road controls for {group}")
        for control in controls:
            predicted = project(control.get("px", control.get("native_px")))
            measured = control.get("local_m", control.get("OSM_local_xy"))
            residual = control.get("residual_m", control.get("residual_norm_m"))
            require(
                abs(math.dist(predicted, measured) - residual) < 0.02
                and set(control.get("osm_way_ids", [])) <= ways,
                f"Road control for {group}",
            )
        for key, site in zip(keys, sites):
            centre = site["mapped_xy"]
            predicted = project(site.get("pixel", site.get("source_px")))
            require(
                vector(centre, 2) and math.dist(predicted, centre) < 0.02,
                f"Position of {key}",
            )
            if group == "officers":
                ids = site["candidates"]
            else:
                ids = [site["nearest_source_id"]]
                delta = math.dist(centre, site["current_centroid_xy"])
                require(
                    abs(delta - site["offset_m"]) < 0.02
                    and site["street_osm_way"] in ways
                    and abs(math.hypot(*site["plan_outward_xy"]) - 1) < 1e-4,
                    f"Street match for {key}",
                )
            require(
                {str(-i) for i in ids}
                == {line for line, k in rows.items() if k == key},
                f"Registration and register differ for {key}",
            )
            centres[key] = centre
    print(
        f"{len(centres)} residential positions checked against three sheet transforms"
    )
    return centres


def check_views(views, counts, sites, centres):
    require(views.keys() == set(PLATES), "Expected views 01–24 and X1–X4")
    for i, key in enumerate(PLATES):
        view = views[key]
        require(
            view["name"].startswith(key + " ") and view["frame"] == 1 + 72 * i,
            f"Marker for {key}",
        )
        require(
            type(view["parts"]) is int
            and view["parts"] > 0
            and (key not in counts or view["parts"] == counts[key]),
            f"Mesh count for {key}",
        )
        require(0.015 < view["screen_margin"] < 0.5, f"Camera margin for {key}")
        lo, hi = view["bounds"]
        require(vector(lo, 3) and vector(hi, 3), f"Non-finite bounds for {key}")
        require(
            abs(lo[2]) < 0.5
            and 2 < hi[2] < 28
            and all(1 < hi[j] - lo[j] < 150 for j in (0, 1)),
            f"Unexpected extents for {key}: {lo} to {hi}",
        )
        if key in centres:
            require(
                all(lo[j] <= v <= hi[j] for j, v in enumerate(centres[key])),
                f"Model {key} misses the registered centre",
            )
        if key in sites:
            # A modern comparison outline may cover only part of the old building.
            require(
                all(
                    max(axis) >= lo[j] and min(axis) <= hi[j]
                    for j, axis in enumerate(zip(*sites[key]))
                ),
                f"Model {key} misses its site",
            )
        else:
            # The projects occupy separate spaces on the display strip.
            x = 2380 + 50 * (int(key[1]) - 1)
            require(
                x - 25 < lo[0] < hi[0] < x + 25 and -3296 < lo[1] < hi[1] < -3254,
                f"Unplaced project {key} outside its display area",
            )
    print(f"{len(views)} markers, camera margins and model extents checked")


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths, self.markers, self.images = {}, {}, set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        key = a.get("data-key")
        if tag == "path" and "data-ms" in a:
            line = a["data-ms"]
            require(line not in self.paths, f"Repeated MS{line} on the web map")
            self.paths[line] = (key, a["d"])
        if tag == "g" and key:
            require(key not in self.markers, f"Repeated marker {key} on the web map")
            self.markers[key] = (a["data-group"], a["data-name"])
        if tag == "img" and "src" in a:
            self.images.add(Path(a["src"]).name)


def check_gallery(docs, paths, markers):
    page = Gallery()
    page.feed((docs / "buildings.html").read_text(encoding="utf-8"))
    page.close()
    require(
        page.paths == paths and page.markers == markers, "Web and printable maps differ"
    )
    seen = set()
    for key in PLATES:
        plate = docs / f"plate-{key}.jpg"
        require(
            plate.name in page.images, f"Missing image in buildings.html: {plate.name}"
        )
        data = plate.read_bytes()
        require(
            data.startswith(b"\xff\xd8\xff")
            and data.endswith(b"\xff\xd9")
            and len(data) > 1024,
            f"Missing JPEG data in {plate.name}",
        )
        require(data not in seen, f"Repeated plate image: {plate.name}")
        seen.add(data)
    print(f"{len(seen)} different JPEG plates and both maps checked")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inputs-only", action="store_true", help="skip Blender and gallery outputs"
    )
    args = parser.parse_args()
    root = project_root()
    data = root / "data/atlas"
    rows, sites, paths, markers = check_register(root)
    centres = check_registration(root, rows)
    counts = check_components(data)
    if args.inputs_only:
        return
    check_views(read(data / "views.json"), counts, sites, centres)
    scene = root / "blender/Portolago_Atlas.blend"
    with scene.open("rb") as stream:
        header = stream.read(64)
    # Blender 4.5 writes either raw blocks or a Zstandard stream.
    require(
        scene.stat().st_size > 1024
        and header.startswith((b"BLENDER", b"\x28\xb5\x2f\xfd")),
        f"Missing Blender header or compressed scene: {scene.name}",
    )
    check_gallery(root / "docs", paths, markers)


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        EOFError,
        KeyError,
        TypeError,
        ValueError,
        ElementTree.ParseError,
    ) as exc:
        raise SystemExit(f"Atlas check failed: {exc}")
