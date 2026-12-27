"""The streets of Portolago in the 1930s: cement carriageways, kerbs and footpaths.

What governs each part
* Lines: present-day street centrelines (OpenStreetMap), which lie on the streets of the 1930s aerial print to within
  about a metre, less the roundabouts and one-way pair made since.
* Widths: the "Piano regolatore, strade: I lotto" reproduced by the Royal College of Art studies, which colours the
  streets 16, 14 and 11 m wide. Streets it leaves uncoloured are given 9 m.
* Kerbs in the centre: traced from the same aerial print, flattened with its solved camera.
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
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import linemerge, polygonize, unary_union
from shapely.strtree import STRtree

ROOT = File(__file__).resolve().parents[2]
E0, N0 = 484248.950103, 4113389.371344
KERB, UP, FALL, CAMBER = 0.32, 0.13, 0.012, 0.018
# OpenStreetMap way: whole width in metres, wall to wall
WIDTH = {569134401: 16, 303513042: 14, 303513038: 14, 569134451: 14, 303513047: 11, 303513050: 11, 303513049: 11, 303513052: 11, 360599166: 11, 360599167: 11,
         303513037: 9, 303513045: 9, 303513046: 9, 303513051: 9, 360599171: 9, 569134450: 9, 976319991: 13.6, 976319992: 9, 976319995: 9, 569134462: 11, 619555362: 12, 1534646932: 9}
# The street before the Caserma Regina is wider in its postcard than it is today: a path of 2.1 m under the wall, then 9.4 m of cement
MOVED = {976319991: [(2570.9, -3544.2), (2578.9, -3557.6), (2581.9, -3566.2), (2600.0, -3652.3), (2603.7, -3661.4)]}
# Kerbs of the four blocks in the centre
SOUTH = [(2774.0, -3900.4), (2780.0, -3900.6), (2790.0, -3898.6), (2800.0, -3896.5), (2810.0, -3895.5), (2820.0, -3895.4), (2829.0, -3895.8), (2839.3, -3898.2), (2848.5, -3900.4), (2851.6, -3902.4), (2852.4, -3905.6), (2851.4, -3911.0),
         (2849.4, -3918.6), (2846.8, -3924.6), (2842.0, -3931.4), (2838.4, -3934.8), (2834.6, -3937.0), (2828.0, -3938.3), (2820.0, -3938.0), (2806.0, -3936.8), (2793.0, -3935.6), (2786.8, -3933.8), (2781.6, -3930.0), (2777.8, -3924.6), (2775.6, -3918.0), (2773.4, -3910.4), (2772.6, -3904.2)]
CENTRE = [(2771.4, -3897.4), (2778.0, -3896.4), (2790.0, -3893.1), (2800.0, -3890.9), (2810.0, -3890.0), (2820.0, -3890.1), (2830.0, -3890.9), (2842.0, -3892.9), (2852.6, -3894.6), (2854.9, -3893.8), (2856.6, -3890.4), (2859.2, -3880.0), (2861.2, -3870.3), (2861.2, -3864.6), (2859.6, -3860.4),
          (2856.6, -3857.2), (2852.6, -3855.4), (2847.0, -3855.0), (2833.0, -3856.8), (2803.0, -3859.2), (2776.0, -3862.2), (2768.6, -3862.8), (2765.8, -3864.6), (2765.2, -3868.2), (2767.0, -3880.0), (2769.4, -3893.6)]
ISLAND = [(2764.0, -3856.4), (2775.0, -3855.7), (2788.5, -3854.6), (2817.5, -3851.7), (2843.6, -3848.6), (2850.7, -3847.8), (2854.7, -3845.8), (2855.9, -3842.1), (2854.4, -3837.4), (2850.8, -3829.9), (2845.1, -3822.1), (2837.7, -3816.6), (2830.4, -3813.6), (2818.5, -3810.6), (2801.7, -3810.2),
          (2779.2, -3814.6), (2759.6, -3818.9), (2757.0, -3821.4), (2756.8, -3825.0), (2759.8, -3840.0), (2761.4, -3852.0), (2762.2, -3855.0)]
# The market stands on cement of its own; the plan of 1934 gives a footpath 1.5 m wide round it, the aerial shows more at the corner by the loggia
MARKET = [(2754.2, -3855.0), (2753.0, -3857.4), (2749.0, -3858.7), (2740.0, -3859.9), (2727.0, -3861.6), (2721.0, -3863.0), (2715.0, -3863.8), (2709.0, -3864.2), (2706.2, -3863.2), (2705.0, -3860.4), (2703.6, -3850.0), (2702.8, -3838.0), (2703.6, -3831.4), (2707.0, -3828.8),
          (2726.0, -3825.8), (2741.0, -3822.0), (2746.4, -3821.6), (2749.2, -3823.8), (2751.2, -3835.0), (2753.4, -3848.0)]
# Everything between those blocks and round them is carriageway
HUB = [(2764.6, -3948.0), (2764.6, -3921.5), (2762.6, -3903.0), (2760.0, -3878.0), (2756.2, -3861.5), (2759.0, -3856.5), (2768.0, -3853.0), (2855.0, -3843.0), (2866.5, -3843.0), (2868.5, -3860.0), (2867.2, -3878.0), (2862.4, -3897.0), (2857.4, -3920.0), (2855.4, -3936.0), (2856.4, -3974.0)]

# The square, from the fronts that enclose it. The kerb round the town hall's seaward wing is the pale line on the aerial;
# the footpath along the hotel and the cinema follows the 1930s photographs and is given 3 m.
SQUARE = [(2681.4, -3941.0), (2681.4, -3925.6), (2680.8, -3916.0), (2681.6, -3910.2), (2684.4, -3906.6), (2689.2, -3904.4), (2692.8, -3901.2), (2693.6, -3896.0), (2692.6, -3887.0), (2700.6, -3886.0), (2701.7, -3897.0), (2702.0, -3902.6),
          (2703.0, -3904.9), (2705.4, -3905.7), (2713.6, -3904.4), (2716.0, -3903.0), (2718.0, -3901.4), (2738.6, -3897.2), (2741.8, -3897.4), (2743.6, -3899.6), (2748.8, -3919.4), (2750.2, -3922.0), (2752.8, -3923.2), (2766.4, -3920.4), (2766.4, -3941.0)]
FORE = [(2652.0, -3928.4), (2677.6, -3928.4), (2680.4, -3927.6), (2681.4, -3925.0), (2680.8, -3916.0), (2681.6, -3910.2), (2684.4, -3906.6), (2692.8, -3901.2), (2693.6, -3896.0), (2692.6, -3887.0), (2684.0, -3888.0), (2664.0, -3904.0), (2652.0, -3910.0)]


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


def lines(window):
    """The street centrelines that cross the window, with their widths."""
    out = []
    for f in json.loads((ROOT / "data" / "island" / "osm" / "roads.geojson").read_text())["features"]:
        w = WIDTH.get(f["properties"]["osm_way"])
        if w:
            q = LineString(MOVED.get(f["properties"]["osm_way"]) or [utm(*p[:2]) for p in f["geometry"]["coordinates"]]).simplify(0.3)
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
    courts   cement between a building and the footpath, so that no wedge of earth is left at its door"""

    def __init__(self, window, keep=Polygon(), blocks=Polygon(), quay=Polygon(), shore=Polygon(), aprons=(), courts=Polygon()):
        self.blocks, self.aprons = blocks, list(aprons)     # aprons: (width, middle line) of the quay road and of open cement: their joints are laid out first, and the streets run up to them
        streets = lines(window)
        # A round-headed footpath 2 m wide on each side of every street, and corners eased to a 4 m radius.
        road = unary_union([q.buffer((w - 4.2) / 2, cap_style=2, join_style=1) for _, w, q in streets])
        ease = lambda s, r: s.buffer(r, join_style=1).buffer(-r, join_style=1)
        road = ease(road, 4.0)
        whole = ease(unary_union([q.buffer(w / 2, cap_style=2, join_style=1) for _, w, q in streets]), 2.0)
        self.islands = [Polygon(bend(k)).buffer(0) for k in (SOUTH, CENTRE, ISLAND, MARKET)]
        hub = unary_union([Polygon(HUB), Polygon(SQUARE), shore, Polygon(MARKET).buffer(5.5).intersection(box(2722, -3875, 2770, -3815))])
        # Buildings with steps and porches of their own: the kerb runs round them in an easy line.
        tidy = unary_union([unary_union([Polygon(q.exterior) for q in polygons(k.buffer(3.0, join_style=1).buffer(-3.0, join_style=1))]) if k.intersects(hub) else k for k in polygons(keep)])
        fore = unary_union([Polygon(FORE), *(k.buffer(1.1, join_style=1) for k in polygons(tidy) if k.intersects(Polygon(SQUARE).buffer(-1.0)))]).buffer(-2.5).buffer(5.0).buffer(-2.5)
        isles = unary_union(self.islands)
        road = ease(unary_union([road.difference(isles.buffer(1.0)), hub]).buffer(-0.4), 1.5).buffer(0.4).difference(isles).difference(fore)
        south, centre, island, market = self.islands
        # The shops on the island reach the kerb. Behind them the plot was left rough.
        shopping = unary_union([translate(blocks, 0.05 * k, -0.4 * k) for k in range(1, 8)])
        band = unary_union([south, centre, market, island.difference(island.buffer(-2.3)), shopping.intersection(island)])
        self.road = road.intersection(window).difference(tidy.buffer(KERB + 0.1, join_style=1)).difference(quay.buffer(KERB, join_style=1)).buffer(-0.9).buffer(0.9)
        self.road = eased(MultiPolygon([q for q in polygons(self.road) if q.area > 60]), tidy.buffer(KERB + 0.04, join_style=1))
        # Two streets that nearly meet leave scraps between them. Unless something stands there, that is all road.
        held = unary_union([tidy, blocks, quay, isles, fore])
        scrap = lambda r: Polygon(r).area < 40 and not Polygon(r).buffer(-0.2).intersects(held)
        self.road = MultiPolygon([Polygon(q.exterior, [r for r in q.interiors if not scrap(r)]) for q in polygons(self.road)])
        self.kerb = self.road.buffer(KERB, join_style=1).difference(self.road)
        self.walk = unary_union([whole, band, fore, courts]).union(hub.buffer(3.6, join_style=1)).intersection(window).difference(self.road.buffer(KERB, join_style=1)).difference(blocks).difference(quay).difference(keep.buffer(-0.3))
        self.walk = MultiPolygon([q for q in polygons(self.walk.buffer(-0.15).buffer(0.15)) if q.area > 3])
        self.kerb = self.kerb.difference(keep).difference(quay).difference(blocks)
        self.streets, self.window, self.keep, self.quay = streets, window, keep, quay
        self.solid = unary_union([keep, blocks])

    # Heights -------------------------------------------------------------------

    def level(self, field, soft, floors=()):
        """Settle a graded height for every street, and press the ground just below it.

        floors lists (outline, height) for the pavement each building was built to. The footpath meets it there."""
        self.field = field
        z = field.z - 0.03 - UP - 0.04
        held, want = np.zeros_like(field.dry), np.zeros_like(z)
        for shape, height in floors:
            c = field.cells(shape.buffer(2.6))
            held, want = held | c, np.where(c, height - UP - 0.04, want)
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
        # Points that lie on one another become one. A triangle that this leaves as thin as a hair can turn over, and would drag the light on its neighbours with it.
        _, first, back = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True)
        v, f = v[first], back.reshape(-1)[np.array(f)]
        a, b, c = (v[f[:, i]] for i in range(3))
        size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        f = np.where((size > 0)[:, None], f, f[:, ::-1])[np.abs(size) > 2e-6]
        return np.column_stack([v, self.at(v[:, 0], v[:, 1]) + rise(v)]), [tuple(t) for t in f.tolist()]

    def lay(self, group, mats):
        """Build the road, kerbs, footpaths, joints and gullies."""
        import bpy
        import shapely
        edge = shapely.boundary(self.road)
        shapely.prepare(edge)
        far = lambda v: shapely.distance(edge, shapely.points(v))
        crown = lambda v: CAMBER * np.minimum(far(v), 3.6)
        tread = lambda v: UP + FALL * np.minimum(np.maximum(0, far(v) - KERB), 5.0)

        def mesh(name, v, f, mat, smooth=True, **extra):
            me = bpy.data.meshes.new(name)
            me.from_pydata(v.tolist(), [], f)
            for key, value in extra.items():
                me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.asarray(value, np.float32))
            me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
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
        cuts = shapely.unary_union([to_rim(q, edge, over=0.12).buffer(0.002, cap_style=2) for q in self.sealed])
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
        self.runs = []
        for r in [r for q in polygons(self.road) for r in (q.exterior, *q.interiors)]:
            n = max(8, round(r.length / 1.0))
            p = np.array([(q.x, q.y) for q in (r.interpolate(r.length * k / n) for k in range(n))])
            t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
            t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            m = np.column_stack([t[:, 1], -t[:, 0]])
            # The outward side is the one that leaves the carriageway.
            if self.road.contains(Point(*(p[0] + m[0] * 0.2))):
                m = -m
            self.runs.append((p, m, self.at(p[:, 0], p[:, 1]), shapely.contains(inner, shapely.points(p + m * KERB * 0.5))))

    def kerbs(self, group, mats):
        """A broad cast kerb with a rounded nose, cut into metre lengths, along every edge that has a footpath behind it. Its points know how far up
        the stone they are and how far from its ends, for the whitewash (paving.py)."""
        import bpy
        from paving import NOSE
        turn = np.linspace(0, pi / 2, 6)
        sec = [(-0.004, -0.10), (-0.004, 0.0), (-0.004, 0.05), *((NOSE - 0.004 - NOSE * cos(a), UP - NOSE + NOSE * sin(a)) for a in turn), (0.09, UP + 0.0004), (0.20, UP + 0.0012), (KERB, UP + 0.002)]
        sec = np.array(sec)
        way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sec, axis=0).T))])
        way = np.maximum(way - way[1], 0)
        rnd, gap, wide = random.Random(1936), 0.004, len(sec)
        v, f, rise, seam, bay = [], [], [], [], []
        for p, m, z, seen in self.runs:
            n = len(p)
            left = np.cross(np.roll(p, -1, 0)[0] - p[0], m[0]) > 0
            for k in range(n):
                j = (k + 1) % n
                if not (seen[k] and seen[j]):
                    continue
                along = p[j] - p[k]
                long = np.hypot(*along)
                u, own, b0 = along / long, rnd.random(), len(v)
                low, tip = rnd.gauss(0, 0.0016), rnd.gauss(0, 0.0012)       # no two stones were bedded quite alike
                for s in (0.0, 0.5, 1.0):
                    q = p[k] + u * (gap + (long - 2 * gap) * s)
                    o = m[k] * (1 - s) + m[j] * s
                    h = z[k] * (1 - s) + z[j] * s + (low + tip * (s - 0.5)) 
                    v += [(q[0] + o[0] * d, q[1] + o[1] * d, h + e) for d, e in sec]
                    rise += list(1 + way)
                    seam += [1 + min(s, 1 - s) * long] * wide
                    bay += [own] * wide
                for c in (0, 1):
                    for i in range(wide - 1):
                        a = b0 + c * wide + i
                        q = (a, a + wide, a + wide + 1, a + 1)
                        f.append(q if left else q[::-1])
                # The ends have points of their own, or the light would run round the corner on to them.
                for c, turn_ in ((0, left), (2, not left)):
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
        for p, m, z, seen in self.runs:
            last = []
            for k in range(0, len(p), 2):
                if not seen[k]:
                    continue
                here, line = Point(*(p[k] + m[k] * KERB)), LineString([p[k] + m[k] * (KERB - 0.05), p[k] + m[k] * 5.4])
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
        for p, m, z, seen in self.runs:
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
        for p, m, z, seen in self.runs:
            k, last = int(first), None
            while k < len(p) - 2:
                q = p[k] + m[k] * (KERB + off)
                turn = abs(np.cross(m[k - 2], m[(k + 2) % len(p)]))
                if seen[k] and turn < 0.1 and all(hypot(q[0] - a, q[1] - c) > gap * 0.8 for a, c, *_ in out) and self.walk.contains(Point(*q)) and self.solid.distance(Point(*q)) > 3.0:
                    out.append((q[0], q[1], float(z[k]) + UP, float(np.arctan2(-m[k][1], -m[k][0]))))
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
