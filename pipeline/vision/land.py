"""Ground, sea, quay, streets and planting around the bay, in island grid metres.

The shoreline and hills are surveyed. The quay section, paving, planting and
street furniture are inferred from period photographs and marked so in the scene.
"""

import random
from math import atan2, cos, pi, sin
from pathlib import Path as File

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import materials as M
from kit import Body, Path

# The shore from the cinema round to the point south of the school.
SHORE = [(2822.0, -3958.2), (2857.0, -3971.2), (2900.3, -3997.5), (2914.5, -4014.5), (2918.8, -4027.0), (2921.5, -4045.0), (2921.0, -4062.0)]
WALK, ROAD, SIDE = 5.0, 12.5, 15.0      # pavement, carriageway and second pavement, measured from the quay edge
QUAY = 1.30


def finish(scene):
    """Give the ground, sea and streets their materials."""
    t = M.Tree("Hillside")
    at = t.place()
    wide, scrub, fine = t.noise(at, 0.006, 6, 0.6), t.noise(at, 0.16, 7, 0.68), t.noise(at, 3.0, 6, 0.7)
    slope = t.add("ShaderNodeSeparateXYZ")
    t.link(t.add("ShaderNodeNewGeometry"), slope.inputs[0], "Normal")
    earth = t.mix(M.srgb("a8926a"), M.srgb("8b7850"), t.ramp(wide.outputs[0], 0.35, 0.65))
    green = t.mix(M.srgb("5d6239"), M.srgb("3f4a2b"), t.ramp(wide.outputs[0], 0.3, 0.7))
    c = t.mix(earth, green, t.ramp(scrub.outputs[0], 0.47, 0.56))
    rock = t.mix(M.srgb("9c9282"), M.srgb("77705f"), t.ramp(fine.outputs[0], 0.35, 0.65))
    c = t.mix(rock, c, t.ramp(slope.outputs[2], 0.80, 0.93))
    s = t.shader(None, 0.95)
    t.links.new(air(t, c), s.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.7, 0.12, t.bump(scrub.outputs[0], 0.9, 0.9)), s.inputs["Normal"])
    land = t.mat
    sea = M.water()
    wave = [n for n in sea.node_tree.nodes if n.type == "TEX_NOISE"]
    for k, n in enumerate(wave):
        n.noise_dimensions = "4D"
        w = n.inputs["W"]
        w.default_value = 0
        w.keyframe_insert("default_value", frame=0)
        w.default_value = 0.10 + 0.14 * k
        w.keyframe_insert("default_value", frame=24)
    for f in sea.node_tree.animation_data.action.fcurves:
        f.extrapolation = "LINEAR"
        for p in f.keyframe_points:
            p.interpolation = "LINEAR"
    road = M.surface("Macadam", "tarred_gravel", "857c6c", 0.75, 0.8, 0.006, dust="a8997c")
    pave = M.surface("Seafront paving", "marble_01", "c6baa1", 0.75, 0.6, 0.005)
    swap = {"01 Water": sea, "02 Shoreline": land, "03 Southern terrain": land, "04 Terrain display": land}
    for name, mat in swap.items():
        for o in bpy.data.collections[name].all_objects:
            o.data.materials.clear()
            o.data.materials.append(mat)
    for name in ("11 South roads", "13 Town streets"):
        for o in bpy.data.collections[name].all_objects:
            kerb = "00002" in o.name or "00003" in o.name
            if name[:2] == "13" and kerb:
                o.data.materials[0] = pave if "00003" in o.name else M.stone("Kerb", "cfc7b5", "b4aa95")
            else:
                o.data.materials[0] = road
    return dict(land=land, sea=sea, road=road, pave=pave,
                quay=M.stone("Quay stone", "c9bca0", "9d9078"), gravel=M.surface("Raked gravel", "stadium_limestone_gravel_floor", "c4b595", 0.9, 0.9, 0.010),
                kerb=M.stone("Quay coping", "d8d0bf", "bdb29b", 0.75), post=M.paint("Lamp green", "2c3b34", 0.4, 0.5),
                lamp=M.paint("Lamp globe", "f6f1e2", 0.15))


def air(t, colour):
    """Fade distant ground towards the horizon colour."""
    d = t.add("ShaderNodeCameraData")
    k = t.add("ShaderNodeMath", operation="MULTIPLY")
    k.inputs[1].default_value = -1 / 9000
    t.link(d, k.inputs[0], "View Distance")
    e = t.add("ShaderNodeMath", operation="EXPONENT")
    t.link(k, e.inputs[0])
    f = t.add("ShaderNodeMath", operation="SUBTRACT")
    f.inputs[0].default_value = 1
    t.link(e, f.inputs[1])
    return t.mix(colour, M.srgb("a9bccb"), f.outputs[0])


class Ground:
    """Surveyed ground heights, with a way to level a building plot."""

    def __init__(self):
        self.objects = [o for n in ("04 Terrain display", "03 Southern terrain", "02 Shoreline") for o in bpy.data.collections[n].all_objects]
        self.read()

    def read(self):
        v, f = [], []
        for o in self.objects:
            n, m = len(v), o.matrix_world
            v += [m @ p.co for p in o.data.vertices]
            f += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
        self.tree = BVHTree.FromPolygons(v, f)

    def at(self, x, y):
        hit = self.tree.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))[0]
        return hit.z if hit else 0.0

    def level(self, shape, z):
        """Press the ground down below a plot so that it cannot show through."""
        near = shape.buffer(14)
        x0, y0, x1, y1 = near.bounds
        for o in self.objects:
            m, back = o.matrix_world, o.matrix_world.inverted()
            for p in o.data.vertices:
                w = m @ p.co
                if x0 < w.x < x1 and y0 < w.y < y1 and w.z > z and near.contains(Point(w.x, w.y)):
                    w.z = z
                    p.co = back @ w
            o.data.update()
        self.read()


def quay(mats, group, ground, plots):
    """The seafront from the cinema to the school: quay wall, pavement, road, pavement."""
    line = LineString(SHORE)
    land = lambda d: line.buffer(d, single_sided=True, join_style=1)
    side = 1 if land(5).contains(Point(2880, -3978)) else -1
    strip = lambda a, b: land(side * b).difference(line.buffer(a, cap_style=2, join_style=1) if a else Polygon())
    b = Body("Seafront • inferred section", group)
    everything = land(side * SIDE)
    ground.level(unary_union([everything] + plots), QUAY - 0.5)
    b.slab(strip(0.6, WALK), 0.2, QUAY, "pave")
    b.slab(strip(WALK, WALK + 0.18), 0.2, QUAY + 0.003, "kerb")
    b.slab(strip(WALK + 0.18, ROAD), 0.2, QUAY - 0.13, "road")
    b.slab(strip(ROAD, ROAD + 0.18), 0.2, QUAY + 0.003, "kerb")
    b.slab(strip(ROAD + 0.18, SIDE), 0.2, QUAY, "pave")
    b.slab(line.buffer(0.6, cap_style=2, join_style=1), -3.0, QUAY - 0.22, "quay")
    b.slab(line.buffer(0.68, cap_style=2, join_style=1), QUAY - 0.2199, QUAY + 0.02, "kerb")
    s, spots = 8.0, []
    while s < line.length - 6:
        p, q = line.interpolate(s), line.interpolate(s + 0.5)
        u = ((q.x - p.x) / 0.5, (q.y - p.y) / 0.5)
        n = (-u[1] * side, u[0] * side)
        spots.append(((p.x + n[0] * 4.2, p.y + n[1] * 4.2), (p.x + n[0] * 13.6, p.y + n[1] * 13.6)))
        s += 11.0
    for k, (a, c) in enumerate(spots):
        if k % 2 == 0:
            lamp(b, *a)
    b.make(mats)
    return [q for k, pair in enumerate(spots) for q in ([pair[1]] if k % 2 == 0 else pair)], everything


def lamp(b, x, y, z=QUAY):
    b.turned(x, y, [(0, z), (0.17, z), (0.17, z + 0.12), (0.12, z + 0.2), (0.10, z + 0.75), (0.07, z + 0.85),
                    (0.05, z + 3.7), (0.09, z + 3.75), (0.09, z + 3.85), (0, z + 3.85)], "post", 16)
    b.turned(x, y, [(0, z + 3.84)] + [(0.2 * sin(pi * k / 12), z + 4.04 - 0.2 * cos(pi * k / 12)) for k in range(1, 12)] + [(0, z + 4.24)], "lamp", 20)


def plants(assets):
    """Load Poly Haven plants (CC0), keeping one light copy of each."""
    want = dict(olive=("island_tree_02", ["island_tree_02_LOD1"]), young=("tree_small_02", ["tree_small_02_LOD1"]),
                lentisk=("searsia_burchellii", [f"searsia_burchellii_{k}_LOD2" for k in ("small", "medium", "large")]),
                spurge=("searsia_lucida", [f"searsia_lucida_{k}_LOD2" for k in ("a", "c", "e")]))
    out = {}
    for key, (name, objects) in want.items():
        with bpy.data.libraries.load(str(File(assets) / name / f"{name}.blend")) as (src, dst):
            dst.objects = [o for o in objects if o in src.objects]
        out[key] = [o for o in dst.objects if o]
        if len(out[key]) != len(objects):
            raise SystemExit(f"{name}: expected {objects}")
    return out


def sow(name, plant, places, group):
    """Repeat a plant at (x, y, z, turn, scale) with a mesh of small faces."""
    v, f = [], []
    for x, y, z, w, k in places:
        n = len(v)
        for a in (0.25, 0.75, 1.25, 1.75):
            v.append((x + k * cos(w + a * pi) / 2 ** 0.5, y + k * sin(w + a * pi) / 2 ** 0.5, z))
        f.append((n, n + 1, n + 2, n + 3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, mesh)
    group.objects.link(o)
    o.instance_type, o.use_instance_faces_scale = "FACES", True
    o.show_instancer_for_render = o.show_instancer_for_viewport = False
    c = bpy.data.objects.new(plant.name + " • " + name, plant.data)
    group.objects.link(c)
    c.parent = o
    return o


def planting(group, ground, assets, streets, keep, centre=(2850, -3900)):
    """Olives and scrub on open ground, young trees along the seafront."""
    p, rnd = plants(assets), random.Random(1938)
    keep = unary_union(keep)
    for k, plant in enumerate(p["young"]):
        sow(f"Seafront trees {k}", plant, [(x, y, QUAY - 0.02, rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.05)) for x, y in streets], group)

    def scatter(count, reach, low, high, size, share, slope=0.0):
        out = []
        for _ in range(count):
            r, w = reach * rnd.random() ** 0.62, rnd.uniform(0, 2 * pi)
            x, y = centre[0] + r * cos(w), centre[1] + r * sin(w)
            z = ground.at(x, y)
            if not low < z < high or keep.contains(Point(x, y)) or rnd.random() > share(x, y):
                continue
            out.append((x, y, z - 0.05, rnd.uniform(0, 6.28), rnd.uniform(*size)))
        return out

    clump = lambda x, y: 0.5 + 0.5 * sin(x / 41 + 1.3 * sin(y / 57)) * cos(y / 37)
    sow("Olives", p["olive"][0], scatter(1500, 700, 2.2, 70, (0.9, 1.35), lambda x, y: clump(x, y) ** 2), group)
    for k, plant in enumerate(p["lentisk"]):
        sow(f"Lentisk {k}", plant, scatter(9000, 1500, 1.9, 240, (0.5, 1.1), lambda x, y: 0.35 + 0.65 * clump(y, x)), group)
    for k, plant in enumerate(p["spurge"]):
        sow(f"Low scrub {k}", plant, scatter(9000, 600, 1.8, 120, (0.5, 1.0), lambda x, y: 0.8), group)
