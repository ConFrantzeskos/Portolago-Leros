"""The list for a day of measuring in Lakki: the points that still stand as they were built, more than thirty of them named beforehand as check points.

    python pipeline/vision/points.py            writes film/site/review/survey/points-in-lakki.csv

A check point is never used to move anything. It only tells how far the map was off (ASPRS 2024, 7.14: thirty at least, spread over the ground). Each building gives the corner
that is easiest to reach from a street as its check point, and the corner farthest from that one goes into the sum. On the sea wall and the kerbs any spot on the line will do,
since it's the distance to the line that counts; they take turns. Places are those of canon/, so they are good enough to find the corner and never to be copied."""
import csv
from math import atan2, degrees, hypot
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import canon
import streets

OUT = Path(__file__).resolve().parents[2] / "film/site/review/survey/points-in-lakki.csv"
BACK = Transformer.from_crs(32635, 4326, always_xy=True)
SIDES = ("east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east")
DOORS = {"townhall": "main door", "hotel": "street door of the hall", "cinema": "main door", "market": "floor of the loggia", "customs": "door to the avenue", "school": "main door",
         "church": "main door", "hospital": "main door", "regina": "main door", "barracks": "main door"}


def corners(shape, least=2.0):
    """Outer corners near a right angle between two walls of `least` metres or more."""
    found = []
    for g in getattr(shape, "geoms", [shape]):
        p = [q[:2] for q in g.simplify(0.15).exterior.coords[:-1]]
        for a, b, c in zip(p[-1:] + p[:-1], p, p[1:] + p[:1]):
            u, v = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
            m, n = hypot(*u), hypot(*v)
            if min(m, n) > least and abs(u[0] * v[0] + u[1] * v[1]) / (m * n) < 0.25 and not g.contains(Point(b[0] - 0.3 * (u[0] / m + v[0] / n), b[1] - 0.3 * (u[1] / m + v[1] / n))):
                found.append(b)
    return found


def row(rows, kind, what, e, n, role, heights):
    lon, lat = BACK.transform(e + canon_e, n + canon_n)
    rows.append(dict(point=f"{'K' if role == 'check' else 'S'}{1 + sum(r['role'] == role for r in rows):02}", role=role, kind=kind, what=what, latitude=f"{lat:.6f}", longitude=f"{lon:.6f}",
                     east=f"{e:.1f}", north=f"{n:.1f}", height=heights, measured_east="", measured_north="", measured_height="", still_as_built="", by="", date=""))


canon_e, canon_n = 484248.950103, 4113389.371344


def points():
    ways = unary_union([q for _, _, q in streets.lines(box(2120, -4330, 3080, -3520))])
    rows, ours = [], canon.outlines()
    for key, v in canon.layer("places").items():
        if key not in ours or v.get("state") == "lost" or not canon.stands(v) or key == "rifugio":
            continue
        good = corners(ours[key]) or corners(ours[key], 0.9)
        if not good:
            continue
        mid = ours[key].centroid
        side = lambda p: SIDES[round(degrees(atan2(p[1] - mid.y, p[0] - mid.x)) / 45) % 8]
        first = min(good, key=lambda p: ways.distance(Point(p)))
        last = max(good, key=lambda p: hypot(p[0] - first[0], p[1] - first[1]) - 2 * max(0, ways.distance(Point(p)) - 15))
        row(rows, "corner", f"{v['name']} ({key}): {side(first)} corner, at the foot of the wall", *first, "check", "foot of the wall")
        if last != first:
            row(rows, "corner", f"{v['name']} ({key}): {side(last)} corner, at the foot of the wall", *last, "sum", "foot of the wall")
    role = 0
    for name, entry in canon.layer("edge")["lines"].items():
        line = LineString(canon.line(entry))
        for k in range(round(line.length / 110)):
            q = line.interpolate((k + 0.5) * 110)
            row(rows, "sea wall", f"Outer edge of the coping ({name.replace('_', ' ')}), any sound spot within ten metres", q.x, q.y, ("check", "sum")[role % 2], "top of the coping, and the water with its hour")
            role += 1
    for name, entry in canon.layer("streets")["lines"].items():
        if any("esri" in r for r in entry.get("roots", [])):
            q = LineString(canon.line(entry)).interpolate(0.5, normalized=True)
            row(rows, "kerb", f"Face of the old kerbstone, any sound spot within five metres ({name.replace('_', ' ')})", q.x, q.y, ("check", "sum")[role % 2], "top of the stone and the gutter")
            role += 1
    for key, door in DOORS.items():
        c = ours[key].centroid
        row(rows, "threshold", f"{canon.layer('places')[key]['name']}: top of the threshold, {door}", c.x, c.y, "sum", "threshold, and the pavement before it")
    # Three more checks at the rims of the town, and one corner that is gone: Codex, readings-03/field.md. Numbers once given stay with their points.
    for key in ("hospital", "regina"):
        free = [p for p in corners(ours[key]) if all(hypot(p[0] - float(r["east"]), p[1] - float(r["north"])) > 3 for r in rows)]
        p = max(free, key=lambda p: p[1])
        row(rows, "corner", f"{canon.layer('places')[key]['name']} ({key}): northern corner, at the foot of the wall", *p, "check", "foot of the wall")
    quay = LineString(canon.line(canon.layer("edge")["lines"]["naval_quay"]))
    q = max((quay.interpolate(5), quay.interpolate(quay.length - 5)), key=lambda q: min(hypot(q.x - float(r["east"]), q.y - float(r["north"])) for r in rows if r["role"] == "check"))
    row(rows, "sea wall", "Outer edge of the coping (naval quay, its far end), any sound spot within ten metres", q.x, q.y, "check", "top of the coping, and the water with its hour")
    # The two kerbs that closed with a question: every edge across them, in one line from the wall to the middle of the road. readings-03/concessions.md
    lines = canon.layer("streets")["lines"]
    q = LineString(canon.line(lines["customs_north"])).interpolate(0.5, normalized=True)
    row(rows, "kerb", "Footpath north of the customs house, a cut from the foot of the wall into the road: every edge there is, old or new (customs north)", q.x, q.y, "check", "each edge, and the gutter")
    q = min((Point(p) for p in canon.line(lines["market"])), key=lambda p: p.distance(Point(2752, -3856)))
    row(rows, "kerb", "Mercato, south-east turn, a cut from the foot of the step into the road: both edges of the old gutter (market)", q.x, q.y, "check", "each edge, and the gutter")
    for r in rows:
        if r["point"] == "S03":
            assert "(cinema)" in r["what"]
            r.update(role="gone", what="Cinema (cinema): outer corner of the side portico, which is gone. Photograph the spot, measure nothing")
    return rows


def chart(rows):
    """The same points on a plan of the town, north up, a hundred metres to the square."""
    from PIL import Image, ImageDraw, ImageFont
    k, x0, y1, x1, y0 = 2.6, 2150, -3560, 3000, -4320
    im = Image.new("RGB", (int((x1 - x0) * k), int((y1 - y0) * k)), "white")
    d = ImageDraw.Draw(im)
    at = lambda p: ((p[0] - x0) * k, (y1 - p[1]) * k)
    font = ImageFont.load_default(18)
    for g in range(x0 // 100 * 100, x1 + 1, 100):
        d.line([at((g, y0)), at((g, y1))], fill=(228, 228, 228))
    for g in range(-4300, y1 + 1, 100):
        d.line([at((x0, g)), at((x1, g))], fill=(228, 228, 228))
    for _, w, q in streets.lines(box(x0, y0, x1, y1)):
        for g in getattr(q.buffer(w / 2, cap_style=2), "geoms", [q.buffer(w / 2, cap_style=2)]):
            d.polygon([at(p) for p in g.exterior.coords], fill=(236, 231, 220))
    for entry in canon.layer("edge")["lines"].values():
        d.line([at(p) for p in canon.line(entry)], fill=(40, 90, 140), width=4)
    for key, shape in canon.outlines().items():
        if canon.layer("places")[key].get("state") != "lost" and canon.stands(canon.layer("places")[key]):
            for g in getattr(shape, "geoms", [shape]):
                d.polygon([at(p) for p in g.exterior.coords], fill=(205, 196, 182), outline=(110, 100, 90))
    taken = []
    for r in rows:
        x, y = at((float(r["east"]), float(r["north"])))
        colour = {"check": (190, 30, 30), "gone": (170, 170, 170)}.get(r["role"], (30, 30, 30))
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=colour)
        for dx, dy in ((7, -20), (7, 3), (-42, -20), (-42, 3), (-18, -30), (-18, 10), (14, -38), (14, 22)):
            b = box(x + dx, y + dy, x + dx + 36, y + dy + 18)
            if not any(b.intersects(t) for t in taken):
                break
        taken += [b, box(x - 5, y - 5, x + 5, y + 5)]
        d.text((x + dx, y + dy), r["point"], fill=colour, font=font)
    im.save(OUT.with_suffix(".png"), optimize=True)


if __name__ == "__main__":
    rows = points()
    with OUT.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    chart(rows)
    print(len(rows), "points,", sum(r["role"] == "check" for r in rows), "of them check points")
