"""The floor plans of one building, cut from its own model a little above waist height, for the small map in the walk.

    python plan.py <model.blend | module:key> <out.json> --at E N --cut 1.35 6.1 [--reach 34] [--without regex]

--cut   heights above the sea at which to cut, one for each floor; for module:key, above the building's own level
Each solid that the plane meets is filled where it is solid. Paths are in the walk's own metres, x east and y south, rounded to the centimetre."""

import argparse
import importlib
import json
import re
import sys
from math import radians
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix
from shapely import make_valid, set_precision
from shapely.geometry import LineString, Polygon, box
from shapely.ops import linemerge, unary_union

p = argparse.ArgumentParser()
p.add_argument("blend"); p.add_argument("out"); p.add_argument("--at", type=float, nargs=2); p.add_argument("--cut", type=float, nargs="+", required=True)
p.add_argument("--reach", type=float, default=34); p.add_argument("--without", default="folded|arching|hanging|understory|leaf|frond|palm|crown|blade")
p.add_argument("--only", nargs="*", default=[], help="height=x0,y0,x1,y1: show only this part of that floor (y south), where the rest is the void under a roof")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
if ":" in a.blend:                                                       # built afresh on its plot, nothing saved
    sys.path.insert(0, str(Path(__file__).resolve().parents[1])); name, key = a.blend.split(":")
    bpy.ops.wm.read_factory_settings(use_empty=True); made = importlib.import_module(name); made.build(key); site = made.SITES[key]
    plot = Matrix.Translation((*site["grid"], site["level"])) @ Matrix.Rotation(radians(site["turn"]), 4, "Z") @ Matrix.Translation((-site["sheet"][0], -site["sheet"][1], 0))
    for o in bpy.data.objects:
        if o.parent is None: o.matrix_world = plot @ o.matrix_world
    bpy.context.view_layer.update(); a.at = a.at or site["grid"]; a.cut = [round(z + site["level"], 2) for z in a.cut]; print("SITE", key, [round(v, 2) for v in site["grid"]], site["level"])
else:
    bpy.ops.wm.open_mainfile(filepath=a.blend)
def loops(cut, tight=0.003):
    """The closed lines of a cut body, and the pieces that close nowhere. Two lines that meet at a corner are parted there, so that neither is lost."""
    near, at = {}, {}

    def same(q):
        """Where a long face meets two short ones, the two sides give the same corner a hair apart."""
        i, j = int(q[0] // tight), int(q[1] // tight)
        for cell in ((i + a, j + b) for a in (0, -1, 1) for b in (0, -1, 1)):
            for w in near.get(cell, ()):
                if abs(w[0] - q[0]) < tight and abs(w[1] - q[1]) < tight: return w
        near.setdefault((i, j), []).append(tuple(q)); return tuple(q)

    ends = [e for e in ((same(x), same(y)) for x, y in cut) if e[0] != e[1]]
    for i, e in enumerate(ends):
        for q in e: at.setdefault(q, set()).add(i)
    loose, bare = [], [q for q in at if len(at[q]) == 1]
    while bare:                                                          # a loose end is taken off before the walk, or the walk would leave its ring for it
        q = bare.pop()
        if len(at[q]) != 1: continue
        i = at[q].pop(); loose.append(ends[i]); w = ends[i][1] if ends[i][0] == q else ends[i][0]; at[w].discard(i)
        if len(at[w]) == 1: bare.append(w)
    out = []
    for first in range(len(ends)):
        if first not in at[ends[first][0]]: continue
        way, seen, here = [ends[first][0]], {ends[first][0]: 0}, first
        while here is not None:
            x, y = ends[here]; at[x].discard(here); at[y].discard(here); q = y if way[-1] == x else x
            if q in seen:
                k = seen[q]; ring = way[k:]
                if len(ring) > 2: out.append(ring)
                for w in way[k + 1:]: seen.pop(w, None)
                way = way[:k + 1]
            else:
                seen[q] = len(way); way.append(q)
            here = min(at[way[-1]], default=None)
        loose += zip(way, way[1:])
    return out, loose


def flat(shape):
    """Only the areas of a shape, each by itself: a point or a line among them would spoil what is done with the whole."""
    return [q for g in shape.geoms for q in flat(g)] if hasattr(shape, "geoms") else [shape] if shape.geom_type == "Polygon" and not shape.is_empty else []


def filled(rings):
    whole = Polygon()
    for ring in sorted((make_valid(Polygon(r)) for r in rings), key=lambda g: -g.area): whole = whole.symmetric_difference(ring)
    return unary_union(flat(whole))


bricks, lost = {z: [] for z in a.cut}, {}
home, graph = Matrix.Translation((-a.at[0], -a.at[1], 0)), bpy.context.evaluated_depsgraph_get()
for i in graph.object_instances:
    o = i.object
    if o.type != "MESH" or o.original.hide_render or not o.data.polygons or re.search(a.without, o.original.name, re.I):
        continue
    me, m = o.data, np.array(home @ i.matrix_world)
    at = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", at); at = at.reshape(-1, 3).astype(float) @ m[:3, :3].T + m[:3, 3]
    low, high = at.min(0), at.max(0)
    if np.hypot(*np.clip(0, low[:2], high[:2])) > a.reach or not any(low[2] < z < high[2] for z in a.cut):
        continue
    me.calc_loop_triangles(); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
    _, name = np.unique(np.round(at, 4), axis=0, return_inverse=True); tri = name.reshape(-1)[tri]; spot = np.zeros((name.max() + 1, 3)); spot[name.reshape(-1)] = at
    part = np.arange(len(spot))                                          # which closed body each corner belongs to
    while True:
        least = part[tri].min(1); new = part.copy(); [np.minimum.at(new, tri[:, k], least) for k in range(3)]; new = new[new]
        if (new == part).all(): break
        part = new
    for z in a.cut:
        up = spot[tri][..., 2] > z + 1e-6; n = up.sum(1); t = tri[(n == 1) | (n == 2)]
        if not len(t): continue
        up = spot[t][..., 2] > z + 1e-6; odd = np.where(up.sum(1) == 1, up.argmax(1), (~up).argmax(1)); r = np.arange(len(t)); tip = t[r, odd]; ends = []
        for k in (1, 2):
            x, y = np.minimum(tip, t[r, (odd + k) % 3]), np.maximum(tip, t[r, (odd + k) % 3]); s = (z - spot[x, 2]) / (spot[y, 2] - spot[x, 2])
            ends.append(spot[x, :2] + (spot[y, :2] - spot[x, :2]) * s[:, None])
        body, cut = part[tip], np.round(np.stack(ends, 1), 5)
        spare = []
        for b in np.unique(body):
            own = cut[body == b]; rings, loose = loops(own); spare += loose; whole = filled(rings)
            run = [LineString(q) for q in own if (q[0] != q[1]).any()]; merged = linemerge(run) if run else LineString()         # the same again without closing any gap: what either finds is there
            whole = whole.union(filled([g.coords for g in getattr(merged, "geoms", [merged]) if len(g.coords) > 3 and g.coords[0] == g.coords[-1]]))
            if not whole.is_empty: bricks[z].append(whole)
        rings, loose = loops(spare, 0.006)                               # a wall whose faces share no corner: its lines close only when all are put together
        whole = filled(rings); lost.setdefault(o.original.name.split('.')[0], {}).update({z: lost.get(o.original.name.split('.')[0], {}).get(z, 0) + sum(np.hypot(x[0] - y[0], x[1] - y[1]) for x, y in loose)})
        if not whole.is_empty: bricks[z].append(whole)
        if loose and re.search(r"wall|interior|partition|joinery|room", o.original.name, re.I):       # a board without its ends: two faces near each other are one wall, one alone is a thin line
            board = unary_union([LineString(e) for e in loose]).buffer(0.21, cap_style=2).buffer(-0.2, join_style=2)
            bricks[z] += [g for g in getattr(board, "geoms", [board]) if g.length > 0.6]
only = {float(k): [float(v) for v in b.split(",")] for k, b in (x.split("=") for x in a.only)}
plans = []
for z, all_ in bricks.items():
    if not all_: continue
    frame = box(only[z][0], -only[z][3], only[z][2], -only[z][1]) if z in only else box(-a.reach, -a.reach, a.reach, a.reach)
    solid = unary_union([q for g in all_ for q in flat(make_valid(g))]).intersection(frame).buffer(0.01, join_style=2).buffer(-0.01, join_style=2).simplify(0.015)
    mass = solid.buffer(-0.75, join_style=2).buffer(0.8, join_style=2).intersection(solid)        # a raised floor or the hill behind: solid, but no wall
    paths, corners = [], 0
    for shape in (solid.difference(mass), mass):
        d = ""
        for g in flat(set_precision(shape, 0.01)):
            if g.area < 0.02: continue
            for ring in (g.exterior, *g.interiors):
                q = np.round(np.array(ring.coords)[:-1] * (1, -1) * 100).astype(int); corners += len(q)
                d += f"M{q[0][0]} {q[0][1]}l" + " ".join(f"{x} {y}" for x, y in np.diff(q, axis=0)) + "z"
        paths.append(d.replace(" -", "-"))
    b = solid.bounds; plans.append({"cut": z, "box": [round(v, 2) for v in (b[0], -b[3], b[2], -b[1])], "d": paths[0], "mass": paths[1]})
    print(f"PLAN {z}: {len(all_)} solids, {corners} corners, {sum(map(len, paths)) / 1000:.0f} kB, box {plans[-1]['box']}")
for name, v in sorted(lost.items(), key=lambda n: -max(n[1].values()))[:8]:
    if max(v.values()) > 1: print("LOST, metres of line that close nowhere:", name, {z: round(float(k), 1) for z, k in v.items()})
json.dump(plans, open(a.out, "w"), separators=(",", ":"))
