"""The streets of Portolago in the 1930s: cement carriageways, kerbs and footpaths.

What governs each part
* The middle of the town: the kerbs of the five blocks and those across from them, measured on the air photograph of
  1940 and kept in canon/streets.toml. They are true arcs and straight runs, and nothing here may ease them.
* Elsewhere: present-day street centrelines (OpenStreetMap), which lie on the streets of the 1930s aerial print to within
  about a metre, less the roundabouts and one-way pair made since.
* Widths: the "Piano regolatore, strade: I lotto" reproduced by the Royal College of Art studies, which colours the
  streets 16, 14 and 11 m wide. Streets it leaves uncoloured are given 9 m.
* Surface: the period photographs show smooth, pale, evenly graded carriageways, darker footpaths and a broad pale
  kerb. That they were cement is likely and not documented. Joints, gullies and the road's camber are inferred.

A height field from town.py gives the lie of the land. Everything here is draped on it.
"""

import json
from math import cos, hypot, pi, radians, sin, sqrt, tan
from pathlib import Path as File
import random

import numpy as np
from shapely.affinity import translate
from shapely.geometry import LineString, MultiPoint, MultiPolygon, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import linemerge, polygonize, unary_union
from shapely.strtree import STRtree

import canon

ROOT = File(__file__).resolve().parents[2]
E0, N0 = 484248.950103, 4113389.371344
KERB, UP, FALL, CAMBER = 0.32, canon.KERB_HIGH, 0.012, 0.018
LIP = 0.004       # so much a footpath stays below the pavement that a building was built to: enough to keep two faces from sharing a plane, and nothing to trip on
# OpenStreetMap way: whole width in metres, wall to wall
WIDTH = {569134401: 16, 303513042: 14, 303513038: 14, 569134451: 14, 303513047: 11, 303513050: 11, 303513049: 11, 303513052: 11, 360599166: 11, 360599167: 11,
         303513037: 9, 303513045: 9, 303513046: 9, 303513051: 9, 360599171: 9, 569134450: 9, 976319991: 13.6, 976319992: 9, 976319995: 9, 569134462: 11, 619555362: 12, 1534646932: 9}
# The street before the Caserma Regina is wider in its postcard than it is today: a path of 2.1 m under the wall, then 9.4 m of cement
MOVED = {# Today's road runs straight over the officers' club, where the plan of the base and the air view of August 1943 have its garden. The road of 1938 kept to the
         # quay, round the garden's wall. See film/site/review/survey/club.md
         619555362: [(2401.0, -4064.4), (2437.6, -4061.7), (2469.3, -4060.1), (2485.2, -4057.1), (2495.6, -4051.4), (2504.8, -4038.3), (2512.8, -4027.9), (2524.5, -4014.5), (2538.0, -3997.0), (2553.0, -3981.0)],
         976319991: [(2570.9, -3544.2), (2578.9, -3557.6), (2581.9, -3566.2), (2600.0, -3652.3), (2603.7, -3661.4)],
         # The side street behind the Balilla house ran straight on between its kerbs of 1940. Where it went beyond them nobody has seen
         976319992: [(2865.0, -3881.3), (2874.0, -3881.1), (2884.0, -3881.4), (2897.0, -3884.2), (2906.0, -3884.6), (2933.5, -3880.8)]}
# Today's map lies this far off the grid of the drawings (canon/frame.toml)
SHIFT = -0.9, 0.0
# The middle of the town is measured (canon/streets.toml): five blocks, and the kerbs across the street from them. All that lies between is carriageway, from the
# town hall to the customs house and from the promenade to the street behind the shops. Only the outline of that open ground is given here; the kerbs cut it to shape.
MIDDLE = [(2650.0, -3934.0), (2676.0, -3912.0), (2690.5, -3905.0), (2690.5, -3880.0), (2700.0, -3868.0), (2760.0, -3860.5), (2878.0, -3853.0), (2878.0, -3880.0), (2884.0, -3880.5), (2884.0, -3882.0), (2871.0, -3889.0), (2865.0, -3917.0), (2862.0, -3950.0), (2869.0, -3954.0),
          (2884.0, -3958.5), (2899.0, -3981.0), (2893.0, -3991.0), (2650.0, -3952.0)]
# So is the open cement behind the shops, where three streets meet round the end of the block
BEHIND = [(2700.0, -3828.0), (2752.0, -3816.0), (2834.0, -3799.0), (2846.0, -3806.0), (2862.0, -3834.0), (2873.0, -3833.0), (2872.0, -3856.0), (2850.0, -3856.0), (2800.0, -3830.0), (2700.0, -3832.0)]
# Where nothing is seen, a kerb is carried on: round the seaward side of the customs house, and behind the kerbs, where only the ground of the block has to be named
CUSTOMS = [(2860.1, -3930.5), (2859.2, -3938.5), (2860.2, -3945.0)]


def front(plan, wide):
    """The plan of a building with a footpath of an even width before it. Its straight runs are taken along the outermost faces, so small bays leave no mark."""
    q = plan.buffer(1.6, join_style=2).buffer(-1.6, join_style=2).simplify(1.2)
    return q.buffer(wide, join_style=1, quad_segs=24)


def measured():
    """The measured blocks, each the outer edge of its kerb. Before hotel and cinema the photographs show no kerb out in the square, so the footpath along
    their fronts is 3 m wide there, as in the views from the ground."""
    out = dict(canon.polygons("streets"))
    whole = out["hotel_and_cinema"]
    near = unary_union([front(canon.outlines()[k], 3.0) for k in ("hotel", "cinema")])
    near = near.buffer(2.0, quad_segs=24).buffer(-2.0, quad_segs=24)
    open_ = max((q for q in polygons(whole.difference(near)) if q.centroid.y < -3895), key=lambda q: q.area)
    out["hotel_and_cinema"] = max(polygons(whole.difference(open_).buffer(-0.3).buffer(0.3)), key=lambda q: q.area)
    return out


def low():
    """The kerbs whose stones were measured: the ground behind each, the two ends of an open line (nothing for a closed block), and the height, width and gutter of its
    stones. A block has one kind of stone all round. An open line gives way to the ordinary stone within four metres of its ends."""
    out = []
    for d in canon.layer("streets")["lines"].values():
        if d.get("stone"):
            s, q = d["stone"], canon.line(d)
            ground, ends = (Polygon(q), None) if d.get("closed") else (LineString(q).buffer(5.0, cap_style=2, join_style=2), MultiPoint([q[0], q[-1]]))
            out.append((ground, ends, s["high"], s["wide"], s["gutter"]))
    return out


def runs():
    """The measured kerbs across from the blocks as lines. Their last strides are left to the corner they lead into. North of the market the line is carried on,
    straight, to the avenue."""
    from shapely.ops import substring
    out = []
    for k, d in canon.layer("streets")["lines"].items():
        if d["kind"] == "kerb":
            q = LineString(canon.line(d))
            if k == "north_street_west":
                (a, b), (c, e) = q.coords[0], q.coords[9]
                n = 11.0 / hypot(c - a, e - b)
                q = LineString([(a - (c - a) * n, b - (e - b) * n), *q.coords])
            cut = 2.5 if q.length > 20 else 0.5
            out.append(substring(q, cut, q.length - cut))
    return out


def verges():
    """What lies behind the measured kerbs on the far side of the street. Where a line ends it is run on for a few metres, straight, so that no kerb stops with a hook."""
    row = lambda k: canon.line(canon.layer("streets")["lines"][k])

    def on(a, b, d):
        """A point d metres beyond b, coming from a."""
        n = hypot(b[0] - a[0], b[1] - a[1])
        return b[0] + (b[0] - a[0]) / n * d, b[1] + (b[1] - a[1]) / n * d
    post, north, south = row("post_office"), row("side_street_north"), row("side_street_south")
    side, sea, isle, back, west = (row(k) for k in ("customs_north", "customs_sea", "planted_island", "north_street", "north_street_west"))
    return [Polygon([on(post[1], post[0], 4.0), *post, (2676.4, -3908.0), (2664.0, -3905.0), (2646.0, -3911.0)]).buffer(0),
            Polygon([on(north[1], north[0], 3.0), *north, on(north[-2], north[-1], 6.0), (2894.0, -3850.0), (2902.0, -3870.0)]).buffer(0),
            Polygon([on(south[-2], south[-1], 3.0), *reversed(south), *reversed(side), *CUSTOMS, *sea, (2882.0, -3957.0), (2890.0, -3930.0), (2897.0, -3900.0)]).buffer(0),
            Polygon([on(isle[1], isle[0], 5.0), *isle, on(isle[-2], isle[-1], 3.0), (2856.0, -3806.0), (2866.0, -3812.0)]).buffer(0),
            Polygon([*back, (2828.0, -3785.0), (2760.0, -3800.0)]).buffer(0), Polygon([on(west[1], west[0], 8.0), *west, (2735.0, -3808.0), (2697.0, -3814.0)]).buffer(0)]


def utm(lon, lat):
    a, f, k = 6378137.0, 1 / 298.257223563, 0.9996
    e2 = f * (2 - f)
    ep, l, dl = e2 / (1 - e2), radians(lat), radians(lon - 27)
    n, t, c, q = a / sqrt(1 - e2 * sin(l) ** 2), tan(l) ** 2, ep * cos(l) ** 2, cos(l) * dl
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * l - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * sin(2 * l) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * sin(4 * l) - (35 * e2 ** 3 / 3072) * sin(6 * l))
    x = k * n * (q + (1 - t + c) * q ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * ep) * q ** 5 / 120) + 500000
    y = k * (m + n * tan(l) * (q * q / 2 + (5 - t + 9 * c + 4 * c * c) * q ** 4 / 24 + (61 - 58 * t + t * t + 600 * c - 330 * ep) * q ** 6 / 720))
    return x - E0, y - N0


def bend(p, step=1.2, closed=True):
    q = [p[-1], *p, p[0], p[1]] if closed else [p[0], *p, p[-1]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(1, round(hypot(c[0] - b[0], c[1] - b[1]) / step))
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out + ([] if closed else [p[-1]])


def villa_axes(key, q):
    """Hold the axis halfway between the two garden walls on sheet 28.
    Rejoin the map beyond their ends. The houses and their floors stay put."""
    if key not in (569134401, 303513052):
        return q
    pts = list(q.coords)
    # Replace the common junction, regardless of how many bends precede it.
    j = min(range(len(pts)), key=lambda n: hypot(pts[n][0] - 2665.88, pts[n][1] + 3770.09))
    if hypot(pts[j][0] - 2665.88, pts[j][1] + 3770.09) > 0.1:
        raise ValueError("Street map changed at the villa crossing")
    junction = (2665.80, -3771.49)
    if key == 569134401:
        # A and B at N−3745, B1 further down. Return to the present axis below B1.
        pts[j:j+1] = [(2659.04, -3745.0), junction]
    if key == 303513052:
        # At E2688 the old line fell 1.12 m north of the middle of B and B1.
        # The western arm already follows A. Reach the new line in the junction.
        pts[j:j+1] = [(2652.0, -3772.77), junction, (2704.0, -3764.17)]
    return LineString(pts)


def carriage(key, w, q):
    """The avenue has about 3 m of footpath each side at the villas.
    Keep its 16 m reservation from the streets plan, easing back to the
    usual sections at the next junction. The side street has about 2 m."""
    if key != 569134401:
        return q.buffer((w - 4.2) / 2, cap_style=2, join_style=1)
    from shapely.ops import substring
    at = q.project(Point(2680.61, -3830.91))
    return substring(q, 0, at).buffer((w - 6) / 2, cap_style=2, join_style=1).union(
        substring(q, at - 0.1, q.length).buffer((w - 4.2) / 2, cap_style=2, join_style=1))


def lines(window):
    """The street centrelines that cross the window, with their widths."""
    out = []
    for f in json.loads((ROOT / "data" / "island" / "osm" / "roads.geojson").read_text())["features"]:
        w = WIDTH.get(f["properties"]["osm_way"])
        if w:
            q = MOVED.get(f["properties"]["osm_way"]) or [(e + SHIFT[0], n + SHIFT[1]) for e, n in (utm(*p[:2]) for p in f["geometry"]["coordinates"])]
            q = villa_axes(f["properties"]["osm_way"], LineString(q).simplify(0.3))
            if q.intersects(window):
                out.append((f["properties"]["osm_way"], w, q))
    out.append((0, 9, LineString([(2524.0, -3996.0), (2536.0, -3991.5), (2553.0, -3981.0), (2572.0, -3968.0), (2592.0, -3957.5)])))   # the shore road, where today's map breaks off
    out.append((0, 22, LineString([(2613.4, -3656.7), (2604.1, -3612.6)])))   # the open cement of the square before the left half of the Caserma Regina
    out = [r for r in out if r[2].intersects(window)]
    return sorted(out, key=lambda r: -r[1])


def polygons(shape):
    if shape.is_empty:
        return []
    return [shape] if isinstance(shape, Polygon) else [q for g in getattr(shape, "geoms", []) for q in polygons(g)]


def bonded(lines, rim, reach=7.0):
    """Joints as they are cut: from edge to edge, or from one joint to the next. A loose end runs on to the nearest edge or
    joint ahead of it. Where none lies within reach it is taken back to the last joint it crossed."""
    lines = [LineString([p[:2] for p in q.coords]) for q in lines]
    for turn in range(3):
        tree, out = STRtree(lines), []
        for i, q in enumerate(lines):
            c = [np.array(p) for p in q.coords]
            for side in (0, 1):
                e, b = (c[-1], c[-2]) if side else (c[0], c[1])
                u = (e - b) / max(np.hypot(*(e - b)), 1e-9)
                here = Point(*e)
                near = [lines[k] for k in tree.query(here.buffer(reach + 0.5)) if k != i]
                if rim.distance(here) < 0.004 or any(o.distance(here) < 0.004 for o in near):
                    continue
                ray = LineString([e, e + u * reach])
                hits = [here.distance(o.intersection(ray)) for o in [rim, *near] if o.intersects(ray)]
                if hits:
                    c = [*c, e + u * min(hits)] if side else [e + u * min(hits), *c]
                    continue
                whole = LineString(c)
                marks = [whole.project(Point(p)) for o in near for g in [o.intersection(whole)] if not g.is_empty for p in [g.representative_point().coords[0]]]
                if not marks:
                    c = []
                    break
                cut = max(marks) if side else min(marks)
                rest = [whole.interpolate(cut).coords[0]]
                body = [tuple(p) for p in c if (whole.project(Point(*p)) < cut - 1e-6 if side else whole.project(Point(*p)) > cut + 1e-6)]
                c = [np.array(p) for p in (body + rest if side else rest + body)]
                if len(c) < 2:
                    c = []
                    break
            if len(c) > 1 and LineString(c).length > 1.5:
                out.append(LineString(c))
        lines = out
    return lines


def to_rim(line, rim, near=0.05, over=0.06):
    """Carry the ends of a joint that stop just short of the kerb on to it, so that it parts the cement from edge to edge."""
    c = [np.array(p) for p in line.coords]
    for i, j in ((0, 1), (-1, -2)):
        if rim.distance(Point(*c[i])) < near:
            c[i] = c[i] + (c[i] - c[j]) / max(np.hypot(*(c[i] - c[j])), 1e-9) * over
    return LineString(c)


def poured(lines, road, least=9.0, narrow=0.95, sharp=38.0, most=58.0, cell=6.0):
    """The joints of a paving that somebody could have poured. Where streets meet, two sets of bays leave slivers, stubs and pointed wedges between them.
    Each of those is joined to the neighbour with which it makes the squarest bay, and only the joints between the bays that remain are cut."""
    noded = unary_union([road.boundary, *(to_rim(q, road.boundary, near=0.12, over=0.15) for q in lines)])
    bays = {k: orient(q) for k, q in enumerate(q for q in polygonize(noded) if road.contains(q.representative_point()))}

    def corner(q):
        """The sharpest corner of a bay between two sides of more than a stride."""
        c = np.array(q.simplify(0.05).exterior.coords)[:-1]
        a, b = np.roll(c, 1, 0) - c, np.roll(c, -1, 0) - c
        m, n = np.hypot(*a.T), np.hypot(*b.T)
        turn = np.degrees(np.arccos(np.clip((a * b).sum(1) / (m * n + 1e-9), -1, 1)))
        turn = turn[(m > 0.9) & (n > 0.9)]
        return turn.min() if len(turn) else 180.0

    def fault(q):
        if q.area < least or q.buffer(-narrow).is_empty:
            return 1
        return 2 if corner(q) < sharp else 0
    def cells(q):
        x0, y0, x1, y1 = q.bounds
        return [(i, j) for i in range(int(x0 // cell), int(x1 // cell) + 1) for j in range(int(y0 // cell), int(y1 // cell) + 1)]
    place = {}
    for k, q in bays.items():
        for c in cells(q):
            place.setdefault(c, set()).add(k)
    square = lambda q: q.area / q.convex_hull.area
    left, tried = {k for k, q in bays.items() if fault(q)}, set()
    while left - tried:
        k = min(left - tried, key=lambda i: bays[i].area)
        q = bays[k]
        near = {i for c in cells(q) for i in place[c]}
        best = None
        for i in sorted(near - {k}):
            shared = q.boundary.intersection(bays[i].boundary).length
            if shared < 0.35:
                continue
            both = unary_union([q, bays[i]])
            if not isinstance(both, Polygon):
                continue
            both = Polygon(both.exterior, [r for r in both.interiors if Polygon(r).area > 0.05])
            worth = square(both) + 0.12 * min(corner(both), 80) / 80 - 0.4 * max(0.0, (both.area - most) / most)
            if best is None or worth > best[0]:
                best = worth, i, both
        if not best or (fault(q) == 2 and (best[0] < 0.80 or best[2].area > 1.4 * most)):
            tried.add(k)
            continue
        _, i, both = best
        for n in (k, i):
            for c in cells(bays[n]):
                place[c].discard(n)
        del bays[k]
        bays[i] = both
        for c in cells(both):
            place.setdefault(c, set()).add(i)
        left.discard(k)
        left.discard(i)
        tried.discard(i)
        if fault(both):
            left.add(i)
    rim = road.boundary.buffer(0.004)
    cut = unary_union([q.boundary for q in bays.values()]).difference(rim)
    cut = linemerge(cut)
    return [q.simplify(0.02) for q in getattr(cut, "geoms", [cut]) if q.length > 0.3]


def eased(road, hard, deep=1.3):
    """The road with its kerbs drawn in easy lines.

    Kerbs that follow a building step by step run in and out with every plinth and buttress. Dents shallower than deep are
    paved over, on one block at a time so that no street closes up. The corners left standing are then turned off, except
    where that would bring the kerb against a wall."""
    frame = box(*road.bounds).buffer(5.0)
    blocks = []
    for q in polygons(frame.difference(road)):
        for r in (30.0, 14.0, 7.0, 4.0):
            dents = [p for p in polygons(q.buffer(r, join_style=1, quad_segs=24).buffer(-r, join_style=1, quad_segs=24).difference(q)) if p.buffer(-deep / 2).is_empty]
            q = unary_union([q, *(p.buffer(0.01) for p in dents)])
        blocks.append(q)
    out = frame.difference(unary_union(blocks)).buffer(-1.2, join_style=1).buffer(1.2, join_style=1)
    turned = out.buffer(3.0, join_style=1, quad_segs=24).buffer(-3.0, join_style=1, quad_segs=24)
    out = unary_union([out, *(p for p in polygons(turned.difference(out)) if p.area < 6)]).difference(hard).buffer(-0.6, join_style=1).buffer(0.6, join_style=1)
    out = MultiPolygon([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 4]).simplify(0.01) for q in polygons(out) if q.area > 60])
    # Filling the pinholes and simplifying may have crept back over something that stands there.
    return MultiPolygon([q for q in polygons(out.difference(hard)) if q.area > 60])


class Network:
    """Carriageway and footpath as plan shapes.

    keep     ground that no street may cross: buildings and walled plots
    quay     the sea wall and its footpath, which are built apart
    shore    the strip of carriageway that runs beside them
    outer_walks   the two walks across the ends of the officers’ plots, INCIS 28
    courts   cement between a building and the footpath, so that no wedge of earth is left at its door"""

    def __init__(self, window, keep=Polygon(), blocks=Polygon(), quay=Polygon(), shore=Polygon(), aprons=(), courts=Polygon(), outer_walks=Polygon()):
        self.blocks, self.aprons = blocks, list(aprons)     # aprons: (width, middle line) of the quay road and of open cement: their joints are laid out first, and the streets run up to them
        streets = lines(window)
        # A round-headed footpath 2 m wide on each side of every street, and corners eased to a 4 m radius.
        road = unary_union([carriage(k, w, q) for k, w, q in streets])
        ease = lambda s, r: s.buffer(r, join_style=1).buffer(-r, join_style=1)
        road = ease(road, 4.0)
        whole = ease(unary_union([q.buffer(w / 2, cap_style=2, join_style=1) for _, w, q in streets]), 2.0)
        named, verge = measured(), verges()
        self.islands, south, centre, island, market, stage = list(named.values()), *(named[k] for k in ("lower_shops", "upper_shops", "north_block", "market", "hotel_and_cinema"))
        hub = unary_union([Polygon(MIDDLE), Polygon(BEHIND), shore])
        # Buildings with steps and porches of their own: the kerb runs round them in an easy line.
        tidy = unary_union([unary_union([Polygon(q.exterior) for q in polygons(k.buffer(3.0, join_style=1).buffer(-3.0, join_style=1))]) if k.intersects(hub) else k for k in polygons(keep)])
        fore = unary_union([verge[0], *(k.buffer(1.0, join_style=1) for k in polygons(tidy) if k.intersects(verge[0].buffer(-1.0)))]).buffer(-2.5).buffer(5.0).buffer(-2.5)
        isles, verge = unary_union(self.islands), unary_union([fore, *verge[1:]])
        kerbs = runs()
        # A measured kerb holds back the open ground altogether, and a street of the map for the first two metres behind it.
        held = unary_union([outer_walks, isles, fore, unary_union([q.buffer(2.0, cap_style=2, join_style=1) for q in kerbs]).intersection(verge)])
        hub = hub.difference(verge).difference(isles)
        # Between a measured kerb and a street of the map there may be a gap of a stride or two: that is road.
        road = ease(unary_union([road, hub, held]).buffer(-0.4), 2.5).buffer(0.4).difference(held)
        # The shops on the island reach the kerb. Behind them the plot was left rough.
        shopping = unary_union([translate(blocks, 0.05 * k, -0.4 * k) for k in range(1, 8)])
        band = unary_union([south, centre, market, island.difference(island.buffer(-2.3)), shopping.intersection(island), stage.difference(stage.buffer(-3.0))])
        clear = tidy.buffer(KERB + 0.1, join_style=1)
        self.road = road.intersection(window).difference(clear).difference(quay.buffer(KERB, join_style=1)).buffer(-0.9).buffer(0.9)
        ring = unary_union([isles.boundary, *kerbs]).buffer(1.2, cap_style=2).difference(held).intersection(self.road)
        self.road = eased(MultiPolygon([q for q in polygons(self.road) if q.area > 60]), tidy.buffer(KERB + 0.04, join_style=1))
        # Easing may cut a corner or fill a hollow. The measured kerbs are put back as they were.
        self.road = MultiPolygon([q for q in polygons(unary_union([self.road, ring]).buffer(0.02).buffer(-0.02).difference(held)) if q.area > 60])
        # Where a measured line ends and a street of the map takes over, the two may stand a stride apart. The kerb goes from one to the other in an easy bend.
        ends = unary_union([Point(q.coords[i]).buffer(7.0) for q in kerbs for i in (0, -1)])
        bent = self.road.buffer(3.0, quad_segs=24).buffer(-4.6, quad_segs=24).buffer(1.6, quad_segs=24)
        self.road = unary_union([self.road.difference(ends), bent.intersection(ends)]).buffer(0.01).buffer(-0.01).difference(tidy.buffer(KERB, join_style=1)).difference(isles)
        self.road = MultiPolygon([q for q in polygons(self.road) if q.area > 60])
        # Two streets that nearly meet leave scraps between them. Unless something stands there, that is all road.
        held = unary_union([tidy, blocks, quay, isles, verge])
        scrap = lambda r: Polygon(r).area < 40 and not Polygon(r).buffer(-0.2).intersects(held)
        self.road = MultiPolygon([Polygon(q.exterior, [r for r in q.interiors if not scrap(r)]) for q in polygons(self.road)])
        # Most kerbs are KERB wide and UP high. Some were measured and are narrower and lower, with a gutter of cement before them.
        self.low, broad = low(), self.road.buffer(KERB, join_style=1)
        for ground, _, _, wide, _ in self.low:
            ground = ground.buffer(0.02)
            broad = broad.difference(ground).union(self.road.buffer(wide, join_style=1).intersection(ground)).union(self.road)
        self.gutter = unary_union([ground.boundary.buffer(g).intersection(self.road) if not ends else self.road.boundary.intersection(ground).buffer(g, cap_style=2).intersection(self.road) for ground, ends, _, _, g in self.low])
        self.kerb = broad.difference(self.road)
        self.walk = unary_union([whole, band, fore, courts, outer_walks]).union(hub.buffer(3.6, join_style=1)).intersection(window).difference(broad).difference(blocks).difference(quay).difference(keep.buffer(-0.3))
        self.walk = MultiPolygon([q for q in polygons(self.walk.buffer(-0.15).buffer(0.15)) if q.area > 3])
        self.kerb = self.kerb.difference(keep).difference(quay).difference(blocks)
        self.streets, self.window, self.keep, self.quay = streets, window, keep, quay
        self.solid = unary_union([keep, blocks])

    # Heights -------------------------------------------------------------------

    def stone(self, x, y):
        """How high the kerb stands over the road at each point, and how wide its stone is."""
        import shapely
        at = shapely.points(np.asarray(x, float), np.asarray(y, float))
        high, wide = np.full(at.shape, float(UP)), np.full(at.shape, float(KERB))
        for ground, ends, h, w, _ in self.low:
            shapely.prepare(ground)
            if ends:
                share = np.clip(shapely.distance(ends, at) / 4.0, 0, 1) * shapely.contains(ground, at)
            else:                                           # the block, and the three metres of road before it
                share = np.clip(1 - shapely.distance(ground, at) / 3.0, 0, 1)
            high, wide = high + (h - high) * share, np.where(shapely.dwithin(ground, at, 0.02), w, wide)
        return high, wide

    def level(self, field, soft, floors=()):
        """Settle a graded height for every street, and press the ground just below it.

        floors lists (outline, height) for the pavement each building was built to. The footpath meets it there."""
        self.field = field
        x, y = np.meshgrid(field.x, field.y)
        up, _ = self.stone(x, y)
        z = field.z - 0.03 - up - 0.04
        held, want = np.zeros_like(field.dry), np.zeros_like(z)
        # The footpath rises a little from its kerb to the wall, so the grade lies the lower the further a wall stands from the kerb.
        import shapely
        edge = shapely.boundary(self.road)
        shapely.prepare(edge)
        inside = field.cells(self.road)
        for shape, height in floors:
            c = field.cells(shape.buffer(2.6))
            back = np.zeros_like(want)
            back[c & ~inside] = np.clip(shapely.distance(edge, shapely.points(x[c & ~inside], y[c & ~inside])) - KERB, 0, 5.0)
            held, want = held | c, np.where(c, height - up - LIP - FALL * back, want)
        for _ in range(40):
            z = np.where(held, want, soft(z))
        self.grade = soft(z, 2)
        road, walk = field.cells(self.road.buffer(1.45)), field.cells(self.walk.union(self.kerb))
        built = field.kind["built"]
        field.z = np.where(walk & ~road & ~built, self.grade - 0.02, field.z)
        field.z = np.where(road & ~built, self.grade - 0.22, field.z)
        # The ground under a wall must not show through the pavement at its foot.
        near = walk | road
        for _ in range(2):
            near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        field.z = np.where(near & built, np.minimum(field.z, self.grade - 0.06), field.z)
        field.kind["road"] |= field.cells(self.road.union(self.kerb))
        field.kind["walk"] |= field.cells(self.walk)
        # The 1.45 m margin can extend beyond a narrow footpath.
        # Distinguish that margin from a level held by a building.
        self.shoulder = road & ~field.fixed
        field.fixed |= road | walk

    def at(self, x, y):
        f = self.field
        u, v = np.clip((x - f.x[0]) / (f.x[1] - f.x[0]), 0, f.nx - 1.001), np.clip((y - f.y[0]) / (f.y[1] - f.y[0]), 0, f.ny - 1.001)
        i, j = u.astype(int), v.astype(int)
        a, b, z = u - i, v - j, self.grade
        return (z[j, i] * (1 - a) + z[j, i + 1] * a) * (1 - b) + (z[j + 1, i] * (1 - a) + z[j + 1, i + 1] * a) * b

    # Meshes ----------------------------------------------------------------------

    def drape(self, shape, rise, step=1.0):
        """Triangulate a plan shape in small tiles. rise(x, y) is added to the graded height."""
        from kit import pieces, triangles
        import shapely
        v, f = [], []
        parts = polygons(shape)
        for q in parts:
            x0, y0, x1, y1 = q.bounds
            shapely.prepare(q)
            for i in range(int(x0 // step), int(x1 // step) + 1):
                strip = q.intersection(box(i * step, y0 - 1, (i + 1) * step, y1 + 1))
                for s in pieces(strip):
                    a0, a1 = s.bounds[1], s.bounds[3]
                    for j in range(int(a0 // step), int(a1 // step) + 1):
                        for t in pieces(s.intersection(box(i * step - 1, j * step, (i + 1) * step + 1, (j + 1) * step))):
                            for tri in triangles(t):
                                n = len(v)
                                v += tri
                                f.append((n, n + 1, n + 2))
        v = np.array(v, float).reshape(-1, 2)
        if not len(v):
            return np.zeros((0, 3)), []
        # At the town's grid coordinates Blender rounds to about a quarter millimetre. Weld there first:
        # rounding a second time after the winding test used to turn narrow triangles upside down.
        v, back = np.unique(v.astype(np.float32), axis=0, return_inverse=True)
        v, f = v.astype(float), back.reshape(-1)[np.array(f)]
        a, b, c = (v[f[:, i]] for i in range(3))
        size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        # Keep even the smallest sliver that still covers ground.
        f = np.where((size > 0)[:, None], f, f[:, ::-1])[size != 0]
        used, back = np.unique(f, return_inverse=True)
        v = v[used]
        return np.column_stack([v, self.at(v[:, 0], v[:, 1]) + rise(v)]), [tuple(t) for t in back.reshape(-1, 3).tolist()]

    def lay(self, group, mats):
        """Build the road, kerbs, footpaths, joints and gullies."""
        import bpy
        import shapely
        edge = shapely.boundary(self.road)
        shapely.prepare(edge)
        far = lambda v: shapely.distance(edge, shapely.points(v))
        crown = lambda v: CAMBER * np.minimum(far(v), 3.6)
        tread = lambda v: self.stone(v[:, 0], v[:, 1])[0] + FALL * np.minimum(np.maximum(0, far(v) - KERB), 5.0)

        def mesh(name, v, f, mat, smooth=True, **extra):
            me = bpy.data.meshes.new(name)
            me.from_pydata(v.tolist(), [], f)
            for key, value in extra.items():
                me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.asarray(value, np.float32))
            me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
            if smooth and len(f):
                # The four draped tops share their light in proportion to area. A nearly edge-on triangle
                # must not darken an entire slab. Kerbstones have their own sharp edges.
                xyz, faces = np.asarray(v, np.float32).astype(float), np.asarray(f)
                a, b, c = (xyz[faces[:, i]] for i in range(3))
                cross = np.cross(b - a, c - a)
                normal = np.zeros_like(xyz)
                for i in range(3):
                    np.add.at(normal, faces[:, i], cross)
                normal /= np.maximum(np.linalg.norm(normal, axis=1)[:, None], 1e-17)
                me.update()
                me.normals_split_custom_set_from_vertices(normal.astype(np.float32).tolist())
                me.update()
            me.materials.append(mats[mat])
            o = bpy.data.objects.new(name, me)
            group.objects.link(o)
            return o

        # The carriageway is cast bay by bay between its joints. Each bay is its own piece with a number of its own, for its tone, and knows how far it lies from the
        # middle of the wheels' way on either side of the street.
        self.sealed = self.seams()
        away = lambda lines, v: 1 + np.minimum(shapely.distance(lines, shapely.points(v)), 9.0)       # see paving.py: a distance, with 1 added
        lines = shapely.union_all(self.sealed)
        shapely.prepare(lines)
        self.sealed = [g for q in self.sealed for c in [q.difference(self.gutter)] for g in getattr(c, "geoms", [c]) if g.length > 0.05]     # the gutter was cast by itself, stone by stone
        cuts = shapely.unary_union([*(to_rim(q, edge, over=0.12).buffer(0.002, cap_style=2) for q in self.sealed), self.gutter.buffer(0.08).intersection(shapely.unary_union([self.gutter, self.kerb]))])
        under = self.road.union(self.road.buffer(0.07).intersection(self.kerb.buffer(0.001)))       # the kerbstones are straight and stand clear of the road's edge in a bend
        bays, rnd = polygons(under.difference(cuts)), random.Random(1938)
        middles, half = [q for _, _, q in self.streets], np.array([(w - 4.2) / 2 for _, w, _ in self.streets])
        v, f, tone, lane, run, start = [], [], [], [], [], 0
        for q in bays:
            a, b = self.drape(q, crown)
            if not len(a):
                continue
            f += [tuple(i + start for i in t) for t in b]
            v.append(a)
            start += len(a)
            tone.append(np.full(len(a), rnd.random()))
            c = shapely.points(q.representative_point().x, q.representative_point().y)
            k = min(range(len(middles)), key=lambda i: shapely.distance(middles[i], c) - half[i]) if middles else None
            at = shapely.points(a[:, :2])
            lane.append(shapely.distance(middles[k], at) - half[k] / 2 if middles else np.full(len(a), 9.0))
            run.append(shapely.line_locate_point(middles[k], at) if middles else a[:, 0])
        v = np.concatenate(v)
        mesh("Street • carriageway", v, f, "road", edge=far(v[:, :2]), kerb=1 + np.minimum(far(v[:, :2]), 9.0), seam=away(lines, v[:, :2]), bay=np.concatenate(tone), lane=np.concatenate(lane), run=np.concatenate(run))

        # The gutter, a shallow band of finer cement before the low kerbs, jointed every four metres.
        if not self.gutter.is_empty:
            marks = []
            for q in polygons(self.gutter):
                for r in (q.exterior, *q.interiors):
                    r = LineString(r.coords)
                    for k in range(int(r.length / 4.0)):
                        a, b = r.interpolate(4.0 * k), r.interpolate(4.0 * k + 0.1)
                        t = np.array([b.x - a.x, b.y - a.y]) / max(a.distance(b), 1e-9)
                        if far(np.array([[a.x, a.y]]))[0] < 0.02:
                            marks += [LineString([(a.x + s * t[1], a.y - s * t[0]) for s in (-0.6, 0.6)])]
            lines = shapely.union_all(marks + [LineString(r.coords) for q in polygons(self.gutter) for r in (q.exterior, *q.interiors)])
            shapely.prepare(lines)
            skirt = unary_union([self.gutter, self.gutter.buffer(0.07).intersection(self.kerb.buffer(0.001))])
            v, f = self.drape(skirt.difference(shapely.unary_union([m.buffer(0.0002, cap_style=2) for m in marks])), crown, 0.5)
            mesh("Street • gutter", v, f, "walk", edge=far(v[:, :2]), kerb=1 + np.minimum(far(v[:, :2]), 9.0), seam=away(lines, v[:, :2]), bay=np.full(len(v), 0.7))

        # The footpath is cut along the lines struck in it, so that the distance to them is true everywhere. Three squares make one pour.
        self.stones(edge)
        struck = self.strikes()
        lines, solid = shapely.union_all(struck) if struck else LineString([(0, 0), (0, 1)]), self.solid.boundary
        shapely.prepare(lines)
        shapely.prepare(solid)
        v, f, tone, start = [], [], [], 0
        for q in polygons(self.walk.difference(shapely.unary_union([k.buffer(0.0002, cap_style=2) for k in struck]))):
            a, b = self.drape(q, tread)
            if not len(a):
                continue
            f += [tuple(i + start for i in t) for t in b]
            v.append(a)
            start += len(a)
            tone.append(np.full(len(a), rnd.random()))
        v = np.concatenate(v)
        mesh("Street • footpath", v, f, "walk", edge=far(v[:, :2]), kerb=1 + np.minimum(far(v[:, :2]), 9.0), seam=away(lines, v[:, :2]), wall=away(solid, v[:, :2]), bay=np.concatenate(tone))
        # Mortar under the kerbstones. They are straight and the footpath's edge is curved, and the slit between them opened on nothing.
        v, f = self.drape(self.kerb.buffer(0.16).difference(self.road.buffer(0.03)), lambda p: tread(p) - 0.03)
        mesh("Street • mortar", v, f, "walk", edge=far(v[:, :2]))
        # A cement edge that runs down into the earth wherever the paving stops at open ground.
        whole = shapely.unary_union([self.road, self.walk, self.kerb]).buffer(0.01)
        v, f = [], []
        for q in polygons(whole):
            for r in (q.exterior, *q.interiors):
                n = max(8, round(r.length / 1.0))
                p = np.array([(c.x, c.y) for c in (r.interpolate(r.length * k / n) for k in range(n))])
                walked = shapely.dwithin(shapely.points(p), self.walk, 0.05)
                z = self.at(p[:, 0], p[:, 1]) + np.where(walked, tread(p), 0.0) - 0.004
                b0 = len(v)
                v += [(*c, h) for c, h in zip(p, z)] + [(*c, h - 0.9) for c, h in zip(p, z)]
                f += [(b0 + k, b0 + (k + 1) % n, b0 + n + (k + 1) % n, b0 + n + k) for k in range(n)]
        mesh("Street • edge", np.array(v), f, "kerb", smooth=False)
        self.kerbs(group, mats)
        self.joints(group, mats, crown, tread)

    def stones(self, edge):
        """Where the kerb runs: for each edge of the roadway its points a metre apart, the way out from it, its height, and whether a footpath stands behind."""
        import shapely
        inner = self.kerb.buffer(0.02)
        shapely.prepare(inner)
        self.runs, self.bends = [], []
        for r in [r for q in polygons(self.road) for r in (q.exterior, *q.interiors)]:
            n = max(8, round(r.length / 1.0))
            p = np.array([(q.x, q.y) for q in (r.interpolate(r.length * k / n) for k in range(n))])
            t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
            t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            m = np.column_stack([t[:, 1], -t[:, 0]])
            # The outward side is the one that leaves the carriageway.
            if self.road.contains(Point(*(p[0] + m[0] * 0.2))):
                m = -m
            # A wall may stand closer to the road than a kerbstone is wide, as the Mercato's loggia does: the stone then runs in under its foot.
            self.runs.append((p, m, self.at(p[:, 0], p[:, 1]), shapely.contains(inner, shapely.points(p + m * KERB * 0.25)), *self.stone(*(p + m * 0.05).T)))
            # Round a corner the stones are cut to the curve: three more points to each.
            p = np.array([(q.x, q.y) for q in (r.interpolate(r.length * k / (4 * n)) for k in range(4 * n))])
            t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
            t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            self.bends.append((p, np.column_stack([t[:, 1], -t[:, 0]]) * (1 if np.dot(m[0], (t[0, 1], -t[0, 0])) > 0 else -1)))

    def kerbs(self, group, mats):
        """A broad cast kerb with a rounded nose, cut into metre lengths, along every edge that has a footpath behind it. Its points know how far up
        the stone they are and how far from its ends, for the whitewash (paving.py)."""
        import bpy
        from paving import NOSE
        turn = np.linspace(0, pi / 2, 6)

        def section(high, broad):
            """The stone from below its foot to its back, and how far up it each point lies: counted so that the rounded edge comes where paving.py looks for it."""
            sec = np.array([(-0.004, -0.10), (-0.004, 0.0), (-0.004, high * 0.4), *((NOSE - 0.004 - NOSE * cos(a), high - NOSE + NOSE * sin(a)) for a in turn), (broad * 0.28, high + 0.0004), (broad * 0.62, high + 0.0012), (broad, high + 0.002)])
            way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sec, axis=0).T))])
            return sec, np.maximum(way - way[1], 0) + np.where(np.arange(len(sec)) > 1, UP - high, 0.0)
        rnd, gap, wide = random.Random(1936), 0.004, len(section(UP, KERB)[0])
        v, f, rise, seam, bay = [], [], [], [], []
        for (p, m, z, seen, high, broad), (fine, out) in zip(self.runs, self.bends):
            n = len(p)
            left = np.cross(np.roll(p, -1, 0)[0] - p[0], m[0]) > 0
            for k in range(n):
                j = (k + 1) % n
                if not (seen[k] and seen[j]):
                    continue
                along = p[j] - p[k]
                long = np.hypot(*along)
                (sec, way), (far_, way_) = section(high[k], min(broad[k], broad[j])), section(high[j], min(broad[k], broad[j]))
                u, own, b0 = along / long, rnd.random(), len(v)
                low, tip = rnd.gauss(0, 0.0016), rnd.gauss(0, 0.0012)       # no two stones were bedded quite alike
                arc = [(4 * k + i) % (4 * n) for i in range(5)]
                bent = max(abs(np.cross(fine[i] - p[k], u)) for i in arc[1:4]) > 0.002
                steps = (0.0, 0.25, 0.5, 0.75, 1.0) if bent else (0.0, 0.5, 1.0)
                for s in steps:
                    if bent:
                        w = 4 * (gap / long + (1 - 2 * gap / long) * s)
                        i = min(3, int(w))
                        q = fine[arc[i]] * (1 - w + i) + fine[arc[i + 1]] * (w - i)
                        o = out[arc[i]] * (1 - w + i) + out[arc[i + 1]] * (w - i)
                    else:
                        q = p[k] + u * (gap + (long - 2 * gap) * s)
                        o = m[k] * (1 - s) + m[j] * s
                    h = z[k] * (1 - s) + z[j] * s + (low + tip * (s - 0.5)) 
                    v += [(q[0] + o[0] * d, q[1] + o[1] * d, h + e) for d, e in sec * (1 - s) + far_ * s]
                    rise += list(1 + way * (1 - s) + way_ * s)
                    seam += [1 + min(s, 1 - s) * long] * wide
                    bay += [own] * wide
                for c in range(len(steps) - 1):
                    for i in range(wide - 1):
                        a = b0 + c * wide + i
                        q = (a, a + wide, a + wide + 1, a + 1)
                        f.append(q if left else q[::-1])
                # The ends have points of their own, or the light would run round the corner on to them.
                for c, turn_ in ((0, left), (len(steps) - 1, not left)):
                    b1, ring = len(v), list(range(b0 + c * wide, b0 + (c + 1) * wide))
                    foot = v[ring[-1]]
                    v += [v[i] for i in ring] + [(foot[0], foot[1], foot[2] - 0.22)]
                    rise += [rise[i] for i in ring] + [1.45]
                    seam += [1.0] * (wide + 1)
                    bay += [own] * (wide + 1)
                    q = tuple(range(b1, b1 + wide + 1))
                    f.append(q if turn_ else q[::-1])
        me = bpy.data.meshes.new("Street • kerb")
        me.from_pydata(v, [], f)
        for key, value in (("rise", rise), ("seam", seam), ("bay", bay)):
            me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.asarray(value, np.float32))
        me.polygons.foreach_set("use_smooth", np.array([len(q) == 4 for q in f]))
        me.materials.append(mats["kerb"])
        group.objects.link(bpy.data.objects.new("Street • kerb", me))

    def strikes(self):
        """The lines struck in the footpath: across at every second kerbstone, and once along it, a short step in from the kerb."""
        polys, out = polygons(self.walk), []
        near = STRtree(polys)
        for p, m, z, seen, _, broad in self.runs:
            last = []
            for k in range(0, len(p), 2):
                if not seen[k]:
                    continue
                here, line = Point(*(p[k] + m[k] * broad[k])), LineString([p[k] + m[k] * (broad[k] - 0.05), p[k] + m[k] * 5.4])
                for i in near.query(line):
                    cut = line.intersection(polys[i])
                    for q in getattr(cut, "geoms", [cut]):
                        # Only the stretch that starts at this kerb, and only as far as the line struck before it
                        if q.geom_type != "LineString" or q.length < 0.3 or q.distance(here) > 0.1:
                            continue
                        met = [here.distance(o.intersection(q)) for o in last if o.intersects(q)]
                        if met:
                            c = np.array(here.coords[0])
                            q = LineString([c - m[k] * 0.05, c + m[k] * min(met)])
                        if q.length > 0.3:
                            out.append(q)
                            last = [*last[-11:], q]
        ring = self.road.buffer(KERB + 1.15, join_style=1, quad_segs=16).boundary.simplify(0.004)
        for q in polys:
            cut = ring.intersection(q)
            out += [g for g in getattr(cut, "geoms", [cut]) if g.geom_type == "LineString" and g.length > 0.4]
        return out

    def ribbon(self, b, path, wide, mat, rise, rnd):
        """A narrow dark line laid on the surface: a joint, sealed by hand."""
        n = max(1, int(path.length / 0.22))
        p = np.array([(q.x, q.y) for q in (path.interpolate(path.length * k / n) for k in range(n + 1))])
        t = np.gradient(p, axis=0) if n > 1 else np.repeat((p[1] - p[0])[None], 2, 0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        m = np.column_stack([t[:, 1], -t[:, 0]])
        z = self.at(p[:, 0], p[:, 1]) + rise(p) + 0.0025
        w = np.array([wide * (rnd.uniform(0.75, 1.15) + (rnd.random() < 0.06) * rnd.uniform(0.2, 0.7)) / 2 for _ in p])[:, None]
        a, c = p - m * w, p + m * w
        for k in range(n):
            b.face([(*a[k], z[k]), (*c[k], z[k]), (*c[k + 1], z[k + 1]), (*a[k + 1], z[k + 1])], mat)

    def seams(self):
        """The lines along which the carriageway was cast: down the middle of every street, and across it every five metres. A strip that no street reaches takes
        its bays from the street or the quay it lies along. Only an open place with nothing beside it to go by is laid out square to its own longest side."""
        rnd, done, core, sealed = random.Random(1935), Polygon(), self.road.buffer(-0.02), []
        keep = lambda shape: sealed.extend(q for q in getattr(shape, "geoms", [shape]) if q.geom_type == "LineString" and q.length > 0.8)
        laid = []
        for half, wide, q in [(w / 2 + 0.3, w, q) for w, q in self.aprons] + [((w - 4.2) / 2 + 0.6, 0.0, q) for _, w, q in self.streets]:
            strip, marks, s = q.buffer(half, cap_style=2).intersection(core).difference(done), [], 2.0 if wide else rnd.uniform(1, 4)
            while s < q.length:
                p, r = q.interpolate(s), q.interpolate(min(q.length, s + 0.4))
                d = hypot(r.x - p.x, r.y - p.y)
                if d > 0.01:
                    marks.append(((p.x, p.y), (-(r.y - p.y) / d, (r.x - p.x) / d)))
                s += 5.0
            laid.append((q, half, marks, strip))
            done = done.union(q.buffer(half, cap_style=2))
        def cast(q, half, marks, strip, reach):
            for k in range(-int(reach / 5), int(reach / 5) + 1):
                if k == 0 or abs(k) * 5.0 > half - 0.6 or half > 8:
                    line = q.offset_curve(5.0 * k, join_style=1) if k else q
                    keep(line.intersection(strip))
            for (x, y), (a, b) in marks:
                keep(LineString([(x - a * reach, y - b * reach), (x + a * reach, y + b * reach)]).intersection(strip))
        for q, half, marks, strip in laid:
            cast(q, half, marks, strip, half + 1.0)
        for q in polygons(core.difference(done).buffer(-0.8, join_style=2).buffer(0.8, join_style=2).intersection(core)):
            if q.area < 12:
                continue
            along = [(q.boundary.intersection(o[3].buffer(0.05)).length, i) for i, o in enumerate(laid) if o[3].distance(q) < 0.05]
            far, i = max(along, default=(0, 0))
            if far > 5.0 and far > 0.18 * q.length:
                o, half, marks, _ = laid[i]
                cast(o, half, marks, q, half + max(o.distance(Point(p)) for p in q.exterior.coords))
            elif q.area >= 40:
                c = list(q.minimum_rotated_rectangle.exterior.coords)[:3]
                o, u, w = np.array(c[0]), np.array(c[1]) - np.array(c[0]), np.array(c[2]) - np.array(c[1])
                for a, b in ((u, w), (w, u)):
                    n = max(1, round(float(np.hypot(*a)) / 5.0))
                    for k in range(1, n):
                        m = o + a * k / n
                        keep(LineString([m - b * 0.1, m + b * 1.1]).intersection(q))
        return poured(bonded(sealed, core.boundary), self.road)

    def joints(self, group, mats, crown, tread):
        from kit import Body
        rnd = random.Random(1935)
        b = Body("Street • joints", group)
        lay = lambda shape, wide, mat, rise: [self.ribbon(b, q, wide, mat, rise, rnd) for q in (getattr(shape, "geoms", [shape])) if q.geom_type == "LineString" and q.length > 0.4]
        for q in self.sealed:
            lay(q, 0.015, "tar", crown)
        # A cast-iron gully every forty metres of kerb
        for p, m, z, seen, *_ in self.runs:
            for k in range(6, len(p) - 1, 38):
                if seen[k]:
                    t = (p[k + 1] - p[k]) / np.hypot(*(p[k + 1] - p[k]))
                    c = p[k] - m[k] * 0.22
                    for i in range(7):
                        a = c + t * (0.06 * i - 0.19)
                        q = [a - m[k] * 0.15, a + t * 0.032 - m[k] * 0.15, a + t * 0.032 + m[k] * 0.15, a + m[k] * 0.15]
                        h = z[k] + 0.012
                        b.face([(*r, h) for r in q], "iron")
                        b.face([(*r, h) for r in q[::-1]], "iron")
        b.make(mats)

    def spots(self, gap=42.0, off=0.62, first=9.0):
        """Places for street lamps, just behind the kerb and clear of shops and corners."""
        out = []
        for p, m, z, seen, high, _ in self.runs:
            k = int(first)
            while k < len(p) - 2:
                q = p[k] + m[k] * (KERB + off)
                turn = abs(np.cross(m[k - 2], m[(k + 2) % len(p)]))
                if seen[k] and turn < 0.1 and all(hypot(q[0] - a, q[1] - c) > gap * 0.8 for a, c, *_ in out) and self.walk.contains(Point(*q)) and self.solid.distance(Point(*q)) > 3.0:
                    out.append((q[0], q[1], float(z[k] + high[k]), float(np.arctan2(-m[k][1], -m[k][0]))))
                    k += int(gap)
                else:
                    k += 2
        return out


def wet(amount):
    """Hose the streets down, as a film crew does before an evening take, so that the ground carries the lamps and the sky.

    0 is dry and gives back the plain material. At 1 the cement is dark with water, with pools where it lies low and along the kerbs."""
    import bpy

    changed = 0
    for m in bpy.data.materials:
        base = m.name.split(".")[0]
        if base not in ("Street cement", "Footpath cement", "Kerb cement", "Bitumen joint", "Scored joint") or not m.use_nodes or m.get("wet", 0.0) == amount:
            continue
        n, l = m.node_tree.nodes, m.node_tree.links
        skin = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        sockets = [skin.inputs[k] for k in ("Base Color", "Roughness", "Normal")]
        old = next((x for x in n if x.name == "Wet mix 0"), None)
        if amount == 0 or old:
            for k, socket in enumerate(sockets):   # take the old water off first
                mix = n.get(f"Wet mix {k}")
                if mix:
                    dry = next((x for x in mix.inputs if x.enabled and x.name == "A"), None)
                    if dry.links and "from dry" in mix:
                        l.new(dry.links[0].from_socket, socket)
                    else:
                        for link in list(socket.links):
                            l.remove(link)
            for x in [x for x in n if x.name.startswith("Wet ")]:
                n.remove(x)
        m["wet"], changed = amount, changed + 1
        if amount == 0:
            continue

        def node(kind, name, **values):
            x = n.new(kind)
            x.name = "Wet " + name
            for k, v in values.items():
                setattr(x, k, v)
            return x

        def band(socket, lo, hi, name):
            r = node("ShaderNodeMapRange", name, interpolation_type="SMOOTHSTEP")
            r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = lo, hi
            l.new(socket, r.inputs["Value"])
            return r.outputs[0]

        def sum_(kind, a, b, name):
            x = node("ShaderNodeMath", name, operation=kind)
            for v, socket in ((a, x.inputs[0]), (b, x.inputs[1])):
                if hasattr(v, "is_output"):
                    l.new(v, socket)
                else:
                    socket.default_value = v
            return x.outputs[0]

        where = node("ShaderNodeNewGeometry", "place")
        low, small = node("ShaderNodeTexNoise", "low ground"), node("ShaderNodeTexNoise", "ripple")
        low.inputs["Scale"].default_value, low.inputs["Detail"].default_value, low.inputs["Roughness"].default_value = 0.21, 5, 0.55
        small.inputs["Scale"].default_value, small.inputs["Detail"].default_value = 2.6, 4
        l.new(where.outputs["Position"], low.inputs["Vector"])
        l.new(where.outputs["Position"], small.inputs["Vector"])
        pool = band(low.outputs[0], 0.49, 0.60, "pools")
        if base in ("Street cement",):
            near = node("ShaderNodeAttribute", "kerb", attribute_name="edge")
            side = sum_("ADD", near.outputs["Fac"], sum_("MULTIPLY", small.outputs[0], 0.8, "wander"), "side")
            pool = sum_("MAXIMUM", pool, band(side, 1.15, 0.55, "gutter"), "all pools")
        film = sum_("MULTIPLY", amount, band(small.outputs[0], 0.12, 0.42, "film"), "damp")
        pool = sum_("MULTIPLY", pool, amount, "standing")
        up = where.outputs["Normal"]
        for k, socket in enumerate(sockets):
            mix = node("ShaderNodeMix", f"mix {k}", data_type=("RGBA", "FLOAT", "VECTOR")[k])
            a, b = [next(x for x in mix.inputs if x.enabled and x.name == q) for q in "AB"]
            out = next(x for x in mix.outputs if x.enabled)
            if socket.links:
                l.new(socket.links[0].from_socket, a)
                mix["from dry"] = 1
            elif k < 2:
                a.default_value = socket.default_value
            if k == 0:
                dark = node("ShaderNodeMix", "dark", data_type="RGBA", blend_type="MULTIPLY")
                dark.inputs[0].default_value = 1.0
                if socket.links:
                    l.new(socket.links[0].from_socket, dark.inputs[6])
                else:
                    dark.inputs[6].default_value = socket.default_value
                dark.inputs[7].default_value = (0.44, 0.42, 0.39, 1)
                l.new(dark.outputs[2], b)
                l.new(film, mix.inputs[0])
            elif k == 1:
                gloss = node("ShaderNodeMapRange", "gloss")
                gloss.inputs["To Min"].default_value, gloss.inputs["To Max"].default_value = 0.36, 0.045
                l.new(pool, gloss.inputs["Value"])
                l.new(gloss.outputs[0], b)
                l.new(film, mix.inputs[0])
            else:
                if not socket.links:
                    n.remove(mix)
                    continue
                l.new(up, b)
                l.new(sum_("MAXIMUM", sum_("MULTIPLY", pool, 0.985, "calm"), amount * 0.35, "level"), mix.inputs[0])
            l.new(out, socket)
    return changed


def palette():
    """Cement for roadway, footpath and kerb, bitumen joints and iron. The aerial of about 1938 has the roadway darkest and the kerb limewashed."""
    import paving

    return paving.palette()
