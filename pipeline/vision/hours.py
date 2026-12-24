"""Work out when the light flatters each building.

Usage: python hours.py [table.json]
For every main face, on spring days from first to last light, this casts the
sun through the hills, the neighbours and the building's own wings, then scores
what an architectural photographer looks for: a face mostly lit, by a low warm
sun, coming across it from the side.
"""

import json
import random
import re
import sys
from collections import defaultdict
from math import atan2, cos, degrees, exp, radians, sin
from pathlib import Path as File

HERE = File(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import land
from light import sun_at

DAYS = ("1938-03-21", "1938-04-07", "1938-04-21", "1938-05-07", "1938-05-21")
HOURS = [5 + k / 4 for k in range(57)]
KEY = re.compile(r"(\d\d)  (.*)")


def toward(up, bearing):
    a, b = radians(up), radians(bearing)
    return Vector((sin(b) * cos(a), cos(b) * cos(a), sin(a)))


def apart(a, b):
    return abs((a - b + 180) % 360 - 180)


def score(lit, side, up):
    """Best at a fully lit face, a sun 60 degrees off square and 18 degrees high."""
    return lit * exp(-(((side - 60) / 22) ** 2)) * exp(-(((up - 18) / 13) ** 2))


def main():
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parents[1] / "blender" / "Leros.blend"))
    ground, rnd = land.Ground(), random.Random(18)
    v, f, own = [], [], defaultdict(list)
    for c in bpy.data.collections:
        m = KEY.match(c.name)
        if not m:
            continue
        for o in c.all_objects:
            if o.type != "MESH" or not o.data.polygons:
                continue
            w = o.matrix_world
            if w.translation.length < 1 and max(abs(x) for p in o.bound_box for x in (w @ Vector(p))[:2]) < 60:
                continue
            n = len(v)
            pts = [w @ p.co for p in o.data.vertices]
            v += pts
            turn = w.to_3x3().inverted().transposed()
            for p in o.data.polygons:
                f.append(tuple(i + n for i in p.vertices))
                d = (turn @ p.normal).normalized()
                if abs(d.z) < 0.3 and p.area > 0.02:
                    own[(m.group(1), m.group(2))].append((w @ p.center, d, p.area))
    town = BVHTree.FromPolygons(v, f)
    table = {}
    for (key, name), faces in sorted(own.items()):
        # The four sides follow the directions that hold the most wall.
        votes = defaultdict(float)
        for _, d, area in faces:
            votes[round(degrees(atan2(d.x, d.y)) / 3) * 3 % 90] += area
        axis = max(votes, key=votes.get)
        x, y = (sum(q[0][k] for q in faces) / len(faces) for k in (0, 1))
        rows = {}
        for side in (axis, axis + 90, axis + 180, axis + 270):
            wall = [q for q in faces if apart(degrees(atan2(q[1].x, q[1].y)), side) < 25]
            if sum(q[2] for q in wall) < 12:
                continue
            n = toward(0, side)
            sea = next((s for s in range(10, 200, 5) if ground.at(x + n.x * s, y + n.y * s) <= 0.05), None)
            # Sample only walls that look out, not those facing into a room.
            pick = rnd.choices(wall, [q[2] for q in wall], k=260)
            pick = [q for q in pick if not town.ray_cast(q[0] + q[1] * 0.08, q[1], 9)[0]][:90]
            if len(pick) < 25:
                continue
            best = []
            for day in DAYS:
                for hour in HOURS:
                    up, b = sun_at(day, hour)
                    if up < 2 or apart(b, side) > 88:
                        continue
                    s = toward(up, b)
                    lit = 0
                    for p, d, _ in pick:
                        q = p + d * 0.08
                        if d.dot(s) > 0 and not town.ray_cast(q, s, 400)[0] and not ground.tree.ray_cast(q, s, 9000)[0]:
                            lit += 1
                    best.append((score(lit / len(pick), apart(b, side), up), day, hour, up, b, lit / len(pick), apart(b, side)))
            rows[round(side % 360)] = dict(sea=sea, area=round(sum(q[2] for q in wall)), best=sorted(best, reverse=True)[:400])
        table[key] = dict(name=name, faces=rows)
        for side, r in rows.items():
            show = []
            for half in ("am", "pm"):
                t = [q for q in r["best"] if (q[2] < 12) == (half == "am")]
                if t:
                    q = t[0]
                    same = max([z for z in t if z[1] == "1938-04-21"] or [(0,) * 7])
                    show.append(f"{half} {q[1][5:]} {q[2]:05.2f}h up {q[3]:.0f} lit {q[5]:.0%} off {q[6]:.0f} = {q[0]:.2f} (21 Apr {same[2]:.2f}h {same[0]:.2f})")
            print(f"{key} {name[:26]:26s} faces {side:3d} sea {r['sea'] or '-':>3} | " + " | ".join(show), flush=True)
    if len(sys.argv) > 1:
        File(sys.argv[1]).write_text(json.dumps(table))


main()
