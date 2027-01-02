"""Measurements for review 270, against 54b96b6. Run in a fresh Blender Python.

Uses unlinked copies of the public Market meshes. No scene, render or save.
Numbers describe the construction before bevels, materials and adjoining parts.
"""
import sys
from pathlib import Path
from types import FunctionType, SimpleNamespace
from unittest.mock import patch

import bpy
import numpy as np
from mathutils import Matrix
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "pipeline/vision"))
import asbuilt
import fronts
import loggia
import stair

IDENTITY = Matrix.Identity(4)
JOIN = -3.6  # asbuilt.py 61, held fixed in the comparison run


def source(*names):
    with bpy.data.libraries.load(str(ROOT / "blender/Market.blend")) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    assert len(dst.objects) == len(names)
    for o in dst.objects:
        assert o.type == "MESH" and not o.parent and o.matrix_basis == IDENTITY
    return SimpleNamespace(all_objects=list(dst.objects))


def points(o):
    return np.array([tuple(v.co) for v in o.data.vertices])


class EndOfCuts(Exception):
    """Stop wing() the moment it asks for the first new part."""


def wing(plan):
    group = source("Complete upper wing", "Complete upper wing floor")
    wall, floor = sorted(group.all_objects, key=lambda o: "floor" in o.name)
    with patch.object(asbuilt, "plan", plan):
        asbuilt.correct(group, IDENTITY)
        asbuilt.bend(group, IDENTITY)
        with patch.object(asbuilt, "Body", side_effect=EndOfCuts):
            try:
                asbuilt.wing(group, IDENTITY, {})
            except EndOfCuts:
                pass
            else:
                raise RuntimeError("The wing construction changed. Recheck the stop point.")

    # stair.py 229. Find whole faces selected by centre that extend beyond its box.
    limits = box(-16, -3, -12.6, -1.5)
    p = points(wall)
    faces = [p[f.vertices[:], :] for f in wall.data.polygons]
    selected = [q for q in faces if limits.contains(Point(q.mean(0)[:2]))]
    for q in selected:
        excess = max(limits.distance(Point(v[:2])) for v in q)
        if excess > 1e-5:
            print("Crossing face, centre xyz", q.mean(0).round(4), "overrun", round(excess, 4))
    stair.cut(wall, IDENTITY, None, None, lambda v: -16 < v.x < -12.6 and -3 < v.y < -1.5)
    assert len(faces) - len(selected) == len(wall.data.polygons)
    print("Wing faces before and after stair cut", len(faces), len(wall.data.polygons))
    return points(floor)


def compare():
    actual = asbuilt.plan
    # Change only the plan's lookup. The clock in fine() keeps its own value.
    separate = FunctionType(actual.__code__, dict(actual.__globals__, SOUTH=JOIN))
    sample = np.array([[-14.3, y] for y in (-3.6, 0, 0.2, 0.4, 14)])
    for plan in (actual, separate):
        print("Wing y", plan(sample)[:, 1].round(5))
    assert np.all(np.diff(separate(sample)[:, 1]) > 0)
    a, b = wing(actual), wing(separate)
    assert a.shape == b.shape == (120, 3)
    d = np.linalg.norm(a - b, axis=1)
    print("Floor vertices over 0.10 m", int((d > 0.1).sum()), "maximum", round(d.max(), 5))
    print("Largest change", a[d.argmax()].round(4), b[d.argmax()].round(4))


def tower():
    edge = np.array([(-19.25, -11.54, 20.), (-13.38, -10.84, 20.),
                     (-14.38, -1.56, 20.), (-20.25, -2.26, 20.)])
    asbuilt.snug(edge)
    angle = np.deg2rad(asbuilt.STANDS[1])
    for outline in (asbuilt.foot(), asbuilt.foot(edge[:, :2])):
        x = np.array(outline.exterior.coords) @ [np.cos(angle), np.sin(angle)]
        print("Tower steps west and east", round(x[6] - x[7], 6), round(x[3] - x[2], 6))
        assert abs(x[6] - x[7] + asbuilt.PROUD[0]) < 0.001  # west control


def room():
    group = source("southwest_room_east_wall_1_00", "southwest_room_east_wall_2_00",
                   "southwest_room_east_lintel_1_00")
    asbuilt.correct(group, IDENTITY)
    wall = next(o for o in group.all_objects if "wall_2" in o.name)
    # loggia.py 171, 189, 238. Compare with the half-plane, as trim leaves the end open.
    cap = fronts.sliced(group.all_objects, IDENTITY, 4.40)
    front = loggia.shops()
    a, b = (np.array(front.map(front.at[1] + s, 0, -loggia.THICK / 2)[:2]) for s in (0, 1))
    v = (b - a) / np.linalg.norm(b - a)
    n = np.array([-v[1], v[0]])
    loggia.trim(wall, IDENTITY)
    assert ((points(wall)[:, :2] - a) @ n).min() > -1e-5
    removed = Polygon([a + 50 * v, a - 50 * v, a - 50 * v - 50 * n, a + 50 * v - 50 * n])
    print("Cap past cut (m²)", round(cap.intersection(removed).area, 5))
    print("Wall top and cap base", round(points(wall)[:, 2].max(), 5), 4.499)

def strip(path, a, b, outer, inner):
    stations = path.cuts(a, b)
    return Polygon([path.map(s, 0, depth)[:2]
                    for depth, row in ((outer, stations), (inner, stations[::-1])) for s in row])


def shop():
    def line(x):
        return x, asbuilt.STREET(x) + stair.SHOP[1]

    path = stair.Path(*stair.rounded([stair.GATE[1], line(stair.SHOP[2]), line(-2.20)], stair.SHOP[0]))
    chord = stair.Path.poly([path.map(s, 0)[:2] for s in stair.DOOR])
    print("Shop radius, tangent station, door chord", path.parts[1][0][2], path.at[1], chord.length)
    # Horizontal section at z=1. Stop on the straight before the next opening.
    wall = unary_union([strip(path, 0, stair.DOOR[0], 0, -0.28),
                        strip(path, stair.DOOR[1], path.at[2], 0, -0.28)])

    def section(path, a, b, z0, z1, d0, d1, mat):
        if z0 < 1 < z1 and (mat == "glass" or z1 - z0 > 2.99):
            part = strip(path, a, b, d0, d1)
            print(mat, "in wall at 1 m", f"{wall.intersection(part).area / part.area:.1%}")

    loggia.glazed(SimpleNamespace(block=section), chord, 0, chord.length, stair.SILL, True, -0.12)
    # At the gate the stepped jamb and this straight wall share a footprint.
    gate = fronts.Front(stair.Path.poly([line(-5.29), line(-2.17)]))
    blocks = []
    fronts.jamb(SimpleNamespace(slab=lambda q, *args: blocks.append(q)), gate,
                gate.path.length - 0.81, gate.path.length, 1, 0.51, 0.27)
    straight = strip(path, path.length - 1.5, path.length, 0, -0.28)
    print("Gate and wall overlap at 1 m (m²)", round(unary_union(blocks).intersection(straight).area, 5))

    rim = stair.edge()
    for d in (0, -0.042, -0.122):
        linework = LineString([rim.map(q, 0, d)[:2] for q in rim.cuts()])
        print("Canopy depth", d, "simple", linework.is_simple)


def corners():
    # loggia.py 215–224. Only the outermost 30 mm of each run move at the mitre.
    for face in (loggia.PROUD, -loggia.WALL - loggia.INNER):
        back = face - np.sign(face) * loggia.HALF
        widths = []
        for i, (*_, openings) in enumerate(loggia.sides()):
            for end in (0, 1):
                if i + end in (0, len(loggia.LINE) - 1):
                    continue
                x, width = openings[-1 if end else 0]
                start = loggia.corner(i, end, face)
                stop = x + (end - 0.5) * width
                run = loggia.upright(start, stop, lambda a, b: (a, b))
                a, b = run[-1 if end else 0]
                assert b - a > 0.03
                change = loggia.corner(i, end, back) - start
                widths.append(b - a + (2 * end - 1) * change)
        print("Corner bricks at depth", face, "reversed", sum(w < 0 for w in widths), np.round(widths, 5))
    # Both rows start at the inside face. Check at every jamb, clear of mortar.
    start = -loggia.WALL - loggia.INNER
    depth = loggia.upright(start, loggia.PROUD - loggia.HALF, lambda a, b: b - a)[0]
    common = []
    for i, (*_, openings) in enumerate(loggia.sides()):
        ends = [loggia.corner(i, 0, start)]
        for x, w in openings:
            ends.extend((x - w / 2, x + w / 2))
        ends.append(loggia.corner(i, 1, start))
        for j in range(0, len(ends), 2):
            row = loggia.upright(*ends[j:j+2], lambda a, b: b - a)
            if j:
                common.append(min(row[0], loggia.HALF) * min(depth, loggia.HALF))
            if j + 2 < len(ends):
                common.append(min(row[-1], loggia.HALF) * min(depth, loggia.HALF))
    print("Inner jamb feet", len(common), "first brick overlap at least (m²)", round(min(common), 6))
    first, wide = loggia.ENDS[3]
    limit = first - wide / 2 - loggia.BAND + 0.012
    print("East plaster widths", [round(limit - loggia.corner(3, 0, d), 5)
                                   for d in (-0.35, -loggia.WALL)])


if __name__ == "__main__":
    compare()
    tower()
    room()
    shop()
    corners()
