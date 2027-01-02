"""Probe townhall at 8eb8259 in a fresh Blender Python, optional texture folder as argument.
No render, save, camera, scene placement or farm switch. Building metres before modifiers.
A clear ray through a wall ignores the separate wood and glass of its doors.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline" / "vision"))
import bpy  # Loads the bundled mathutils module.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import townhall as hall


def crossings(tree, start, end):
    point = Vector(start)
    delta = Vector(end) - point
    unit = delta.normalized()
    axis = max(range(3), key=lambda i: abs(delta[i]))
    hits = []
    while (Vector(end) - point).dot(unit) > 0:
        p = tree.ray_cast(point, unit, (Vector(end) - point).length)[0]
        if p is None:
            break
        hits.append(round(p[axis], 4))
        point = p + unit * 0.0002
    return hits


if __name__ == "__main__":
    if len(sys.argv) > 1:
        hall.M.ASSETS = Path(sys.argv[1]).resolve()
    group, _, made = hall.build()
    trees = {}
    for obj in made:
        mesh = obj.data
        trees[obj.name] = BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],
                                               [p.vertices[:] for p in mesh.polygons])
    print("Bodies", list(trees))
    for label, a, b in [
        ("Council north control", (18.2, 44.1, 1.6), (18.2, 44.6, 1.6)),
        ("Council east", (19.9, 43, 1.6), (20.7, 43, 1.6)),
        ("Landing west", (15.6, 25.9, 5.7), (16.4, 25.9, 5.7)),
        ("Landing east", (20.1, 25.9, 5.7), (20.8, 25.9, 5.7)),
        ("Landing front", (18.25, 24.4, 5.7), (18.25, 25.2, 5.7)),
        ("Passage control", (18.55, 19.2, 1.6), (18.55, 20.6, 1.6)),
        ("Wing upper join", (18.55, 19.2, 5.7), (18.55, 20.6, 5.7)),
        ("Wing ground floor", (12.75, 13, -0.5), (12.75, 13, 0.3)),
        ("Door edge", (35.8, 33.06, 1.65), (34.5, 33.06, 1.65)),
        ("Door centre", (35.8, 33.6, 1.65), (34.5, 33.6, 1.65)),
        ("Court window", (28, 34.45, 1.65), (29.2, 34.45, 1.65)),
        ("Office 1", (34.7, 32.65, 5.7), (35.7, 32.65, 5.7)),
        ("Office 2", (34.7, 36.4, 5.7), (35.7, 36.4, 5.7)),
        ("Office 3", (34.7, 40.2, 5.7), (35.7, 40.2, 5.7)),
        ("Ceiling at strip", (14.4, 14.5, 9.0), (14.4, 14.5, 9.9)),
        ("Hall before", (14.6, 19.33, 9.0), (15.4, 19.33, 9.0)),
        ("Hall joint", (14.6, 19.355, 9.0), (15.4, 19.355, 9.0)),
        ("Hall after", (14.6, 19.38, 9.0), (15.4, 19.38, 9.0)),
        ("Store before", (11.78, 29.2, 2), (11.78, 30.15, 2)),
        ("Store joint", (11.82, 29.2, 2), (11.82, 30.15, 2)),
        ("Store after", (11.86, 29.2, 2), (11.86, 30.15, 2)),
        ("Store south", (9.99, 19.2, 2), (9.99, 20.6, 2)),
        ("West gap", (10.2, 19.2, 2), (10.2, 20.6, 2)),
        ("Store back", (11.0, 19.2, 2), (11.0, 20.6, 2)),
        ("Low end return", (15.15, 20.28, 1.7), (16, 20.28, 1.7)),
    ]:
        print(label, {name: h for name, tree in trees.items() if (h := crossings(tree, a, b))})
