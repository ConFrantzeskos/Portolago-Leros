"""The streets of the town against their measured kerbs, in plan and in half a minute, before anybody spends half an hour on building the town.

    <Blender's python> nettest.py          says NET OK, or names the kerb that the town has left"""
import os
import sys

import bpy                                                                                     # noqa: F401  (has to come first)
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import canon
import streets
import town

HELD = 0.10          # so far a kerb may leave its measured line anywhere along a block
EASED = 0.80         # and so much of an open kerb has to lie on its line: its ends are bent into the junctions


def network():
    line, side, strip = town.seafront()
    rim, inland, apron, edges = town.working_quays()
    path, _, road = town.promenade(line)
    front, keep, shops = unary_union([path, inland(0, town.EDGE)]), [Polygon(town.MARKET_PLAN).buffer(-1.3)], Polygon()
    for k, g in canon.outlines().items():
        if canon.settled(k).get("state") in ("never built", "proposed"):
            continue
        if k == "querini":
            shops = g
        else:
            keep.append(g)
    return streets.Network(box(town.X0, town.Y0, town.X1, town.Y1), unary_union(keep), shops.union(Polygon(town.MARKET_PLAN)), unary_union([front, strip(0, -40), inland(0, -40)]),
                           unary_union([road, apron.difference(inland(0, town.EDGE + streets.KERB))]))


def test(net):
    edge, bad = net.road.boundary, []
    off = lambda g: np.array([edge.distance(g.interpolate(s)) for s in np.arange(0, g.length, 0.5)])
    # Read the actual carriageway after the road junctions have been rounded.
    # Widths include the coping and kerb. Measure from the outer edge, never the railing.
    shore = canon.layer("edge")
    wall = LineString(canon.line(shore["lines"]["town_wall"]))
    widths = shore["promenade"]["east_widths"]
    for (a, w), (b, v) in zip(widths, widths[1:]):
        for s in np.arange(a, b, 0.25):
            t = (s - a) / (b - a)
            expected = w + (v - w) * t * t * (3 - 2 * t)
            built = net.road.distance(wall.interpolate(s))
            if abs(built - expected) > 0.02:
                bad.append(f"promenade at {s:.2f} m: {built:.3f} m to the road, expected {expected:.3f}")
                break
    # A width check alone misses a triangular hole between the walk and a working quay.
    centre = town.seafront()[0]
    path, _, _ = town.promenade(centre)
    top = path.union(centre.buffer(town.LIP, cap_style=2))
    outer = town.wharf()[1]
    mortar = net.kerb.buffer(0.16).difference(net.road.buffer(0.03))
    for i, (line, _, strip, _), name in [(0, town.naval_front(), "naval"), (-1, town.headland(), "headland")]:
        p = np.array(outer.coords[i])
        n = (np.array(line.coords[-1 - i]) - p) / town.NAVAL_LIP
        t = n[::-1] * [1, -1]
        gap = Polygon([p + a * t + b * n for a, b in [(-5, 0.25), (5, 0.25), (5, 3.5), (-5, 3.5)]])
        for cover in (top, line.buffer(town.NAVAL_LIP, cap_style=2), strip(0, town.EDGE), net.road, net.kerb, net.walk, mortar):
            gap = gap.difference(cover)
        if gap.area > 0.0001:
            bad.append(f"{name} quay: {gap.area:.5f} m² of the join has no paving")
    blocks = streets.measured()
    for k, plan in blocks.items():
        d = off(plan.exterior)
        if k != "hotel_and_cinema" and d.max() > HELD:                                         # its west side is open to the square
            bad.append(f"{k}: the road leaves its kerb by {d.max():.2f} m")
    for k, v in canon.layer("streets")["lines"].items():
        if k not in blocks and not v.get("closed"):
            d = off(LineString(canon.line(v)))
            if (d < 0.02).mean() < EASED:
                bad.append(f"{k}: only {100 * (d < 0.02).mean():.0f} % of the open kerb lies on its line")
    whole = max(streets.polygons(net.road), key=lambda p: p.area)
    if whole.area < 0.98 * net.road.area:
        bad.append(f"the road falls into pieces: {whole.area:.0f} of {net.road.area:.0f} m2 hang together")
    return bad


if __name__ == "__main__":
    bad = test(network())
    print("\n".join(bad) or "NET OK", flush=True)
    os._exit(1 if bad else 0)
