"""Where Leros lies, measured: the data for the map passage of the main film and for the map on the page.

python3 make.py <land-10m.json>     writes sea.geojson beside this file

* The coasts are Natural Earth's at 1:10 million (public domain), as packed in the npm package world-atlas 2.0.2 (package/land-10m.json).
* The outline of Leros is OpenStreetMap's (© OpenStreetMap contributors, ODbL), from data/island/osm/leros.geojson.
* Distances are great circles on a sphere of 6,371 km: the straight line, not the course a ship steers round the islands."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
LEROS = (26.853, 37.130)                                        # the middle of the bay
WINDOW = (6.0, 28.5, 38.5, 47.5)                                # west, south, east, north: Rome to Suez, the Black Sea's west shore to the Levant
# name as it was in 1938, name today where it differs, longitude, latitude, what it is
PLACES = [
    ("Dardanelles", None, 26.179, 40.045, "the strait to the Sea of Marmara and the Black Sea; the point is the southern mouth"),
    ("Istanbul", None, 28.98, 41.01, "city"), ("Smyrna / Izmir", "Izmir", 27.14, 38.43, "port"), ("Rhodes", None, 28.227, 36.445, "seat of the Italian governor"),
    ("Piraeus", None, 23.62, 37.94, "port of Athens"), ("Souda Bay", None, 24.14, 35.49, "Crete"), ("Alexandria", None, 29.89, 31.20, "base of the British Mediterranean Fleet"),
    ("Port Said", None, 32.305, 31.265, "northern mouth of the Suez Canal"), ("Haifa", None, 35.00, 32.82, "port in Palestine, then under British mandate; Israel today"),
    ("Beirut", None, 35.51, 33.90, "port in Lebanon, then under French mandate"), ("Limassol", None, 33.04, 34.67, "Cyprus, then a British colony"),
    ("Tobruk", None, 23.98, 32.08, "Libya, then Italian"), ("Benghazi", None, 20.07, 32.12, "Libya, then Italian"), ("Taranto", None, 17.24, 40.47, "Italian naval base"),
    ("Rome", None, 12.50, 41.90, "capital"), ("Constanta", None, 28.65, 44.17, "Romanian oil port on the Black Sea")]
# The islands Italy held from 1912, and Castellorizo, by a point on each.
DODECANESE = {"Leros": (26.85, 37.15), "Rhodes": (28.0, 36.25), "Kos": (27.15, 36.83), "Kalymnos": (26.97, 36.99), "Patmos": (26.55, 37.33), "Lipsi": (26.76, 37.30), "Astypalaia": (26.35, 36.55),
              "Nisyros": (27.17, 36.59), "Tilos": (27.37, 36.43), "Symi": (27.84, 36.59), "Chalki": (27.57, 36.23), "Karpathos": (27.15, 35.58), "Kasos": (26.92, 35.39), "Castellorizo": (29.59, 36.145)}


def far(a, b):
    p, q, l = math.radians(a[1]), math.radians(b[1]), math.radians(b[0] - a[0])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(l / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def bearing(a, b):
    p, q, l = math.radians(a[1]), math.radians(b[1]), math.radians(b[0] - a[0])
    return math.degrees(math.atan2(math.sin(l) * math.cos(q), math.cos(p) * math.sin(q) - math.sin(p) * math.cos(q) * math.cos(l))) % 360


def land(path):
    """The polygons of a TopoJSON file."""
    t = json.loads(Path(path).read_text())
    (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        line = []
        for dx, dy in a:
            x, y = x + dx, y + dy
            line.append((x * sx + tx, y * sy + ty))
        arcs.append(line)

    def ring(ids):
        out = []
        for i in ids:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += a if not out else a[1:]
        return out
    for g in t["objects"]["land"]["geometries"]:
        for poly in g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]:
            yield [ring(r) for r in poly]


def main():
    from shapely.geometry import Point, Polygon, box, mapping
    window = box(*WINDOW)
    out, italian = [], set()
    for rings in land(sys.argv[1]):
        p = Polygon(rings[0], rings[1:]).buffer(0)
        if not p.intersects(window):
            continue
        name = next((n for n, at in DODECANESE.items() if p.distance(Point(at)) < 0.035 and p.area < 0.3), None)
        q = p.intersection(window)
        if name:
            italian.add(name)
        for part in getattr(q, "geoms", [q]):
            if part.area > 1e-5:
                out.append({"type": "Feature", "properties": {"dodecanese": name} if name else {}, "geometry": json.loads(json.dumps(mapping(part)), parse_float=lambda v: round(float(v), 4))})
    places = [{"type": "Feature", "properties": {"name": n, "today": now, "what": what, "km": round(far(LEROS, (x, y))), "nautical_miles": round(far(LEROS, (x, y)) / 1.852), "bearing": round(bearing(LEROS, (x, y)))},
               "geometry": {"type": "Point", "coordinates": [x, y]}} for n, now, x, y, what in PLACES]
    (HERE / "sea.geojson").write_text(json.dumps({"type": "FeatureCollection", "credit": "Coasts: Natural Earth 1:10m, public domain", "features": out + places}, separators=(",", ":")))
    print(len(out), "pieces of land;", "of the Dodecanese:", sorted(italian), "missing:", sorted(set(DODECANESE) - italian))
    for f in sorted(places, key=lambda f: f["properties"]["km"]):
        print("%-16s %5d km %5d nautical miles, bearing %3d" % tuple(f["properties"][k] for k in ("name", "km", "nautical_miles", "bearing")))


if __name__ == "__main__":
    main()
