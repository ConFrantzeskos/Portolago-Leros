"""Place the finished buildings on the island scene and clear away what came later.

Usage: python setting.py out.blend plant_folder [building ...]
The island scene supplies the ground, the bay and the studies of buildings that
have not been rebuilt here yet.
"""

import json
import re
import sys
from math import radians
from pathlib import Path as File

HERE = File(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
from mathutils import Matrix, Vector

from shapely import affinity
from shapely.geometry import Polygon, box

import land
import light
import shots

ROOT = HERE.parents[1]
# A sheet point, the same point on the island grid, the turn from sheet x to grid
# east in degrees, and the ground level. The school matches the surveyed outline
# at the ring court, both ends of the portico and the far end of the classrooms.
PLACE = {"school": dict(site="18", sheet=(54.40, 26.45), grid=(2939.15, -3984.9), turn=-102.67, level=2.04,
                      plot=[(-7, -4.5), (71, -4.5), (75.5, 8), (76, 42), (-7, 42)], street=[(-60, -13.5), (74, -13.5), (74, -4.5), (-60, -4.5)])}
# Context groups traced from present-day maps, superseded studies and old cameras.
# Their names have one space after the number. The buildings have two.
LATER = re.compile(r"(05|09|12|14|15|16|19|20|21|22) \S|Previous |Ring |D \| |T  |G \| ")


def matrix(p):
    turn = Matrix.Rotation(radians(p["turn"]), 4, "Z")
    s = turn @ Vector((*p["sheet"], 0))
    return Matrix.Translation(Vector((*p["grid"], p["level"])) - Vector((s.x, s.y, 0))) @ turn


def drop(collection):
    for o in list(collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(collection.children_recursive) + [collection]:
        bpy.data.collections.remove(c)


def site(key):
    return next((c for c in bpy.data.collections if c.name.startswith(key + "  ")), None)


def on_grid(p, points):
    m = matrix(p)
    return Polygon([(m @ Vector((x, y, 0))).to_2d() for x, y in points])


def camera(scene, m, spec):
    """Turn a list of timed views into an animated camera."""
    c = bpy.data.cameras.new(spec["shot"])
    o = bpy.data.objects.new(spec["shot"], c)
    scene.collection.objects.link(o)
    c.clip_start, c.clip_end, c.sensor_width = 0.05, 60000, 36
    o.rotation_mode = "QUATERNION"
    times = [k[0] for k in spec["keys"]]
    ease = spec.get("ease", 0.8)
    total = round(times[-1] * 24)

    def value(t, i):
        """Catmull-Rom between the timed views."""
        k = max(j for j in range(len(times) - 1) if t >= times[j] or j == 0)
        pick = lambda j: Vector(spec["keys"][min(max(j, 0), len(times) - 1)][i]) if i < 3 else Vector((spec["keys"][min(max(j, 0), len(times) - 1)][3], 0, 0))
        a, b, d, e = pick(k - 1), pick(k), pick(k + 1), pick(k + 2)
        u = (t - times[k]) / (times[k + 1] - times[k])
        return 0.5 * ((2 * b) + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u ** 2 + (3 * b - a - 3 * d + e) * u ** 3)

    last = None
    for f in range(total + 1):
        u = f / total
        u = (1 - ease) * u + ease * (u * u * (3 - 2 * u))
        t = u * times[-1]
        at, to = m @ value(t, 1), m @ value(t, 2)
        q = (to - at).to_track_quat("-Z", "Y")
        if last and q.dot(last) < 0:
            q.negate()
        last = q.copy()
        o.location, o.rotation_quaternion, c.lens = at, q, value(t, 3).x
        o.keyframe_insert("location", frame=f + 1)
        o.keyframe_insert("rotation_quaternion", frame=f + 1)
        c.keyframe_insert("lens", frame=f + 1)
    o["shot"], o["first"], o["last"], o["light"] = spec["shot"], 1, total + 1, json.dumps(spec["light"])


def footprints():
    """Return the plan corners of every building and street part, to keep planting clear."""
    for c in bpy.data.collections:
        if re.match(r"\w+  \S", c.name) or c.name in ("11 South roads", "13 Town streets"):
            for o in c.all_objects:
                if o.type == "MESH" and len(o.data.vertices):
                    if max(o.dimensions.x, o.dimensions.y) < 90:
                        yield [(o.matrix_world @ Vector(k)).to_2d() for k in o.bound_box]
                    else:
                        v = [(o.matrix_world @ p.co).to_2d() for p in o.data.vertices]
                        for i in range(0, len(v) - 3, 4):
                            yield v[i:i + 4]


def build(names, assets):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "blender" / "Leros.blend"))
    for name in [c.name for c in bpy.data.collections if LATER.match(c.name)]:
        c = bpy.data.collections.get(name)
        if c:
            drop(c)
    bpy.context.scene.timeline_markers.clear()
    scene = bpy.context.scene
    for o in [o for o in scene.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o, do_unlink=True)
    mats, ground = land.finish(scene), land.Ground()
    group = bpy.data.collections.new("Setting")
    scene.collection.children.link(group)
    plots = [on_grid(PLACE[n], PLACE[n]["plot"]) for n in names]
    lanes = [on_grid(PLACE[n], PLACE[n]["street"]) for n in names]
    trees, front = land.quay(mats, group, ground, plots + lanes)
    b = land.Body("Plots and lanes • inferred", group)
    for n, plot, lane in zip(names, plots, lanes):
        top = PLACE[n]["level"]
        b.slab(plot.difference(front), 0.3, top, "gravel", side="quay")
        lane = lane.difference(front).difference(plot)
        b.slab(lane.buffer(-1.6, join_style=2), 0.3, top - 0.16, "road")
        b.slab(lane.difference(lane.buffer(-1.6, join_style=2)), 0.3, top - 0.03, "pave")
    b.make(mats)
    sites = [box(min(x for x, _ in c), min(y for _, y in c), max(x for x, _ in c), max(y for _, y in c)).buffer(4) for c in footprints()]
    land.planting(group, ground, assets, trees, [front] + plots + lanes + sites)
    light.setup(scene)
    out = {}
    for n in names:
        p = PLACE[n]
        old = site(p["site"])
        if old:
            drop(old)
        group, mats, objects = __import__(n).build()
        group.name = f"{p['site']} as designed"
        m = matrix(p)
        for o in objects:
            o.matrix_world = m
        out[n] = (group, mats, objects, m)
        for spec in shots.ALL[n]:
            camera(scene, m, spec)
    return out


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    build(a[2:] or list(PLACE), a[1])
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(File(a[0]).resolve()), compress=True)
    print("SAVED", len(bpy.data.objects), "objects")
