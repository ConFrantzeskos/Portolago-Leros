"""Portolago in the spring of 1939: ground, streets, quay, planting and hills, with the finished buildings in place.

"$BLENDER" -b --python-exit-code 1 -P town.py -- out.blend [module ...]
The shore, hills and street lines are surveyed. Paving, planting and street
furniture are inferred from period photographs. Buildings without a finished
module keep their earlier study.
"""

import json
import random
import re
import sys
from math import atan2, cos, pi, radians, sin
from pathlib import Path as File

HERE = File(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

import boats
import light
import materials as M
import moves
import gum
import turf
from hospital import settle
from kit import Body

ROOT = HERE.parents[1]
ASSETS = ROOT / "work" / "vision" / "assets"
ALL = ["school", "townhall", "cinema", "hotel", "church", "customs", "barracks", "villas", "palazzine", "workers", "hospital", "regina", "gonia", "unbuilt"]
# Groups traced from present-day maps, superseded studies and old cameras. The buildings have two spaces after their number.
LATER = re.compile(r"(05|09|12|14|15|16|19|20|21|22) \S|Previous |Ring |D \| |T  |G \| ")
X0, Y0, X1, Y1, STEP = 2170.0, -4150.0, 3020.0, -3550.0, 1.25
# The shore from the town hall past the hotel and cinema, then round to the point south of the school.
SHORE = [(2588.0, -3971.0), (2614.0, -3959.0), (2640.0, -3949.6), (2668.0, -3943.0), (2700.0, -3939.4), (2730.0, -3939.4), (2760.0, -3943.2), (2790.0, -3949.8), (2822.0, -3958.2), (2857.0, -3971.2), (2900.3, -3997.5), (2914.5, -4014.5), (2918.8, -4027.0), (2921.5, -4045.0), (2921.0, -4062.0)]
OUT, WALK, ROAD, SIDE, QUAY = 8.0, 5.0, 12.5, 15.0, 1.60   # how far the quay stands out from the surveyed shore, then pavement, carriageway and far pavement from its edge, and its level


def matrix(p):
    turn = Matrix.Rotation(radians(p["turn"]), 4, "Z")
    s = turn @ Vector((*p["sheet"], 0))
    return Matrix.Translation(Vector((*p["grid"], p["level"])) - Vector((s.x, s.y, 0))) @ turn


def drop(collection):
    for o in list(collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(collection.children_recursive) + [collection]:
        bpy.data.collections.remove(c)


def prepared(shape, points):
    """Say which points lie over a plan shape."""
    shape = prep(shape)
    return np.array([shape.contains(Point(x, y)) for x, y in points[:, :2]], bool)


def skirt(o, low=-3.0):
    """Hang a wall from every open edge of a ground, so that no one sees beneath it from the water."""
    g = bmesh.new()
    g.from_mesh(o.data)
    new = bmesh.ops.extrude_edge_only(g, edges=[e for e in g.edges if e.is_boundary])["geom"]
    for v in new:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z = min(v.co.z, low)
    g.to_mesh(o.data)
    g.free()


def study(key):
    return next((c for c in bpy.data.collections if c.name.startswith(key + "  ")), None)


# Ground ---------------------------------------------------------------------

def tree_of(objects):
    v, f = [], []
    for o in objects:
        n, m = len(v), o.matrix_world
        v += [m @ p.co for p in o.data.vertices]
        f += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f) if f else None


def soft(a, times=1):
    for _ in range(times):
        p = np.pad(a, 1, "edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * p[1:-1, 1:-1]) / 6
    return a


def grow(mask, times=1):
    for _ in range(times):
        p = np.pad(mask, 1)
        mask = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[1:-1, 1:-1]
    return mask


class Field:
    """The town's ground as a fine grid that plots, streets and planting can write on."""

    def __init__(self, objects):
        self.nx, self.ny = int((X1 - X0) / STEP) + 1, int((Y1 - Y0) / STEP) + 1
        self.x, self.y = X0 + STEP * np.arange(self.nx), Y0 + STEP * np.arange(self.ny)
        tree, down = tree_of(objects), Vector((0, 0, -1))
        z = np.zeros((self.ny, self.nx))
        for j, y in enumerate(self.y):
            for i, x in enumerate(self.x):
                hit = tree.ray_cast(Vector((x, y, 900)), down)[0]
                z[j, i] = hit.z if hit else -3
        self.dry = z > 0.12
        self.natural = np.where(self.dry, soft(z, 4), z)
        self.fixed, self.target = np.zeros_like(self.dry), np.zeros_like(z)
        self.kind = {k: np.zeros_like(self.dry) for k in ("plot", "road", "built", "walk", "bed")}

    def cells(self, shape):
        """Return the grid cells whose centres lie inside a plan shape."""
        out = np.zeros_like(self.dry)
        for q in getattr(shape, "geoms", [shape]):
            if q.is_empty:
                continue
            x0, y0, x1, y1 = q.bounds
            i0, i1 = max(0, int((x0 - X0) / STEP)), min(self.nx, int((x1 - X0) / STEP) + 2)
            j0, j1 = max(0, int((y0 - Y0) / STEP)), min(self.ny, int((y1 - Y0) / STEP) + 2)
            if i1 <= i0 or j1 <= j0:
                continue
            gx, gy = np.meshgrid(self.x[i0:i1], self.y[j0:j1])
            inside = np.zeros(gx.shape, bool)
            for r in [q.exterior] + list(q.interiors):
                p = np.array(r.coords)
                for (ax, ay, *_), (bx, by, *_) in zip(p, p[1:]):
                    if ay != by:
                        inside ^= ((ay > gy) != (by > gy)) & (gx < (bx - ax) * (gy - ay) / (by - ay) + ax)
            out[j0:j1, i0:i1] |= inside
        return out

    def level(self, mask, z):
        self.target = np.where(mask, z, self.target)
        self.fixed |= mask

    def settle(self, turns=90, hold=0.965):
        """Ease the open ground into every level that has been fixed."""
        rise = np.where(self.fixed, self.target - self.natural, 0.0)
        for _ in range(turns):
            rise = np.where(self.fixed, self.target - self.natural, soft(rise) * hold)
        edge = np.ones_like(rise)
        ramp = np.minimum.reduce([np.arange(self.nx)[None] * np.ones((self.ny, 1)), np.arange(self.nx)[::-1][None] * np.ones((self.ny, 1)),
                                  np.arange(self.ny)[:, None] * np.ones((1, self.nx)), np.arange(self.ny)[::-1][:, None] * np.ones((1, self.nx))])
        self.z = self.natural + rise * np.clip(ramp / 12, 0, 1) * edge + 0.03
        self.ramp = ramp

    def at(self, x, y):
        u, v = (x - X0) / STEP, (y - Y0) / STEP
        i, j = int(u), int(v)
        if not (0 <= i < self.nx - 1 and 0 <= j < self.ny - 1):
            return None
        f, g, z = u - i, v - j, self.z
        return (z[j, i] * (1 - f) + z[j, i + 1] * f) * (1 - g) + (z[j + 1, i] * (1 - f) + z[j + 1, i + 1] * f) * g

    def cell(self, x, y):
        i, j = int((x - X0) / STEP + 0.5), int((y - Y0) / STEP + 0.5)
        return (j, i) if 0 <= i < self.nx and 0 <= j < self.ny else None

    def mesh(self, group, mat):
        gx, gy = np.meshgrid(self.x, self.y)
        rough = np.random.default_rng(3).normal(0, 1, self.z.shape)
        lump = soft(rough, 2) * 0.035 + soft(rough[::-1], 14) * 0.25
        quiet = soft((self.kind["plot"] | self.kind["road"] | self.kind["built"]).astype(float), 3)
        z = self.z + lump * (1 - 0.85 * np.clip(quiet, 0, 1))
        keep = grow(self.dry, 1) | self.fixed
        idx = np.arange(self.nx * self.ny).reshape(self.ny, self.nx)
        q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        ok = (keep[:-1, :-1] & keep[:-1, 1:] & keep[1:, 1:] & keep[1:, :-1]).ravel()
        q = q[ok]
        mesh = bpy.data.meshes.new("Town ground")
        mesh.from_pydata(np.stack([gx, gy, z], -1).reshape(-1, 3).tolist(), [], q.tolist())
        mesh.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
        bare = np.clip(soft((self.kind["plot"] | self.kind["walk"]).astype(float), 2), 0, 1)
        road = np.clip(soft(self.kind["road"].astype(float), 1), 0, 1)
        near = np.clip(soft(grow(self.kind["built"] | self.kind["road"] | self.kind["plot"], 2).astype(float), 5), 0, 1)
        # Where nobody walks, gravel greens over from the edges in uneven drifts.
        r = np.random.default_rng(11)
        drift = soft(r.normal(0, 1, self.z.shape), 5)
        drift = drift / drift.std() + 0.8 * (lambda q: q / q.std())(soft(r.normal(0, 1, self.z.shape), 40))
        rim = soft((~(self.kind["plot"] | self.kind["walk"]) | self.kind["built"]).astype(float), 6)
        self.moss = np.clip((drift + 2.2 * rim - 1.0) * 0.9, 0, 1) * ~self.kind["road"] * ~self.kind["built"]
        for name, v in (("bare", bare), ("road", road), ("near", near), ("moss", self.moss)):
            mesh.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", v.ravel().astype(np.float32))
        mesh.materials.append(mat)
        o = bpy.data.objects.new("Town ground", mesh)
        group.objects.link(o)
        return o


# Surfaces -------------------------------------------------------------------

def air(t, colour, far=11000):
    """Fade distant ground towards the horizon colour."""
    d = t.add("ShaderNodeCameraData")
    k = t.add("ShaderNodeMath", operation="MULTIPLY")
    k.inputs[1].default_value = -1 / far
    t.link(d, k.inputs[0], "View Distance")
    e = t.add("ShaderNodeMath", operation="EXPONENT")
    t.link(k, e.inputs[0])
    f = t.add("ShaderNodeMath", operation="SUBTRACT")
    f.inputs[0].default_value = 1
    t.link(e, f.inputs[1])
    return t.mix(colour, M.srgb("a9bccb"), f.outputs[0])


def attribute(t, name):
    a = t.add("ShaderNodeAttribute", attribute_name=name)
    return a.outputs["Fac"]


def times(t, a, b):
    m = t.add("ShaderNodeMath", operation="MULTIPLY", use_clamp=True)
    for v, s in ((a, m.inputs[0]), (b, m.inputs[1])):
        if hasattr(v, "is_output"):
            t.links.new(v, s)
        else:
            s.default_value = v
    return m.outputs[0]


def meadow(t, at, wide):
    """Spring turf over stony earth, from aerial scans at two scales."""
    fine, _, h1 = t.scan("aerial_grass_rock")
    broad, _, h2 = t.scan("aerial_grass_rock", 47, 0.0, (0.31, 0.12, 0.4))
    c = t.mix(fine, broad, 0.45)
    # The scan was made in autumn. Take out its red and grow it green again.
    grey = t.add("ShaderNodeHueSaturation")
    grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = 0.30, 1.25
    t.links.new(c, grey.inputs["Color"])
    tint = t.mix(M.srgb("8a9a58"), M.srgb("b3ab78"), t.ramp(wide.outputs[0], 0.40, 0.66))
    c = t.mix(grey.outputs[0], t.mix(tint, grey.outputs[0], 1.0, "OVERLAY"), 0.80)
    return c, t.mix(h1, h2, 0.4)


def hillside():
    """Leros in spring: thin green over pale rock, with stone showing on the steeper ground."""
    t = M.Tree("Hillside")
    at = t.place()
    wide, patch, scrub = t.noise(at, 0.0045, 6, 0.6), t.noise(at, 0.022, 7, 0.62), t.noise(at, 0.14, 7, 0.7)
    turf, h = meadow(t, at, wide)
    rock, _, h3 = t.scan("coast_sand_rocks_02", 19)
    rock = t.mix(rock, M.srgb("a39a88"), 0.45)
    face = t.add("ShaderNodeSeparateXYZ")
    t.link(t.add("ShaderNodeNewGeometry"), face.inputs[0], "Normal")
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value, k.inputs[2].default_value = 0.42, -0.21
    t.links.new(patch.outputs[0], k.inputs[0])
    s = t.add("ShaderNodeMath", operation="ADD")
    t.link(face, s.inputs[0], "Z")
    t.link(k, s.inputs[1])
    stony = t.ramp(s.outputs[0], 0.97, 0.86)
    c = t.mix(turf, rock, stony)
    # Low scrub too distant to plant one by one.
    c = t.mix(c, t.mix(M.srgb("4b5434"), M.srgb("6a6b45"), t.ramp(patch.outputs[0], 0.35, 0.65)), times(t, t.ramp(scrub.outputs[0], 0.50, 0.60), 0.72))
    s = t.shader(None, 0.95)
    t.links.new(air(t, c), s.inputs["Base Color"])
    t.link(t.bump(scrub.outputs[0], 0.8, 0.8, t.bump(t.mix(h, h3, stony), 0.9, 0.35)), s.inputs["Normal"])
    return t.mat


def town_earth():
    """Raked gravel by the buildings, beaten earth between them, rough turf beyond."""
    t = M.Tree("Town ground")
    at = t.place()
    wide, mid, spot = t.noise(at, 0.03, 6, 0.6), t.noise(at, 0.35, 6, 0.65), t.noise(at, 2.6, 6, 0.7)
    turf, h0 = meadow(t, at, wide)
    earth, _, h1 = t.scan("sandy_gravel", 2.3)
    earth2, _, h2 = t.scan("rocky_gravel", 3.1, 0.7)
    pick = t.ramp(mid.outputs[0], 0.42, 0.58)
    earth, h1 = t.mix(earth, earth2, pick), t.mix(h1, h2, pick)
    earth = t.mix(earth, t.tinted("rocky_gravel", M.srgb("a8977a"), 1.25, earth2), 0.6)
    gravel, _, h3 = t.scan("stadium_limestone_gravel_floor", 2.0, 0.3)
    gravel = t.tinted("stadium_limestone_gravel_floor", M.srgb("b9ac93"), 1.7, gravel)
    # Rain and feet leave gravel uneven: thin places show the earth beneath.
    gravel = t.mix(gravel, t.tinted("rocky_gravel", M.srgb("a3937a"), 1.3, earth2), t.ramp(mid.outputs[0], 0.50, 0.66))

    def edge(name, lo, hi, amount=0.55):
        """Break up the border between two kinds of ground."""
        n = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        n.inputs[1].default_value, n.inputs[2].default_value = amount, -amount / 2
        t.links.new(spot.outputs[0], n.inputs[0])
        a = t.add("ShaderNodeMath", operation="ADD")
        t.links.new(attribute(t, name), a.inputs[0])
        t.link(n, a.inputs[1])
        return t.ramp(a.outputs[0], lo, hi)

    beaten, raked = edge("near", 0.35, 0.72), edge("bare", 0.45, 0.62, 0.35)
    # Grass creeps back over the earth in patches.
    beaten = times(t, beaten, t.ramp(mid.outputs[0], 0.72, 0.50))
    c, h = t.mix(turf, earth, beaten), t.mix(h0, h1, beaten)
    c, h = t.mix(c, gravel, raked), t.mix(h, h3, raked)
    sward = edge("moss", 0.45, 0.80, 0.9)
    young = t.mix(M.srgb("6f7a45"), M.srgb("8f9160"), t.ramp(spot.outputs[0], 0.35, 0.65))
    c = t.mix(c, t.mix(young, c, 0.35), times(t, sward, 0.75))
    # Paths worn by feet and wheels are paler. Damp hollows are darker.
    c = t.mix(c, t.mix((0.80, 0.79, 0.77, 1), (1.12, 1.11, 1.08, 1), t.ramp(mid.outputs[0], 0.32, 0.68)), 1.0, "MULTIPLY")
    s = t.shader(None, 0.95)
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(h, 0.9, 0.012, t.bump(spot.outputs[0], 0.35, 0.03)), s.inputs["Normal"])
    return t.mat


def sea():
    """The bay on a light breeze, moving slowly."""
    t = M.Tree("Sea")
    s = t.shader(M.srgb("0a2b36"), 0.05, IOR=1.33)
    at = t.place()
    last = None
    for scale, depth, detail, speed in ((0.22, 0.30, 5, 0.10), (0.9, 0.10, 6, 0.24), (4.5, 0.022, 5, 0.5)):
        n = t.noise(at, scale, detail, 0.62)
        n.noise_dimensions = "4D"
        w = n.inputs["W"]
        for frame, v in ((0, 0.0), (24, speed)):
            w.default_value = v
            w.keyframe_insert("default_value", frame=frame)
        last = t.bump(n.outputs[0], 0.55, depth, last)
    t.link(last, s.inputs["Normal"])
    for f in t.mat.node_tree.animation_data.action.fcurves:
        f.extrapolation = "LINEAR"
        for p in f.keyframe_points:
            p.interpolation = "LINEAR"
    return t.mat


def pane():
    """Shop glass seen from the street by day: a dark room behind a sheet that is not quite flat."""
    t = M.Tree("Shop glass")
    at = t.place()
    s = t.shader(M.srgb("12181a"), 0.03, IOR=1.52)
    t.link(t.bump(t.noise(at, 1.6, 2).outputs[0], 0.05, 0.02), s.inputs["Normal"])
    return t.mat


# The trades remembered in Via Querini Stampalia, in street order (Nikos Kafentzis, The Leros Way).
TRADES = "MESCITA", "LATTERIA", "CALZOLAIO", "DROGHERIA", "ACQUA E GHIACCIO", "BARBIERE"


def signs():
    """Raised letters on the band over the market's north-west shops."""
    font = bpy.data.fonts.load(str(HERE / "fonts" / "JosefinSans-SemiBold.ttf"), check_existing=True)
    ink, group = M.paint("Shop lettering", "2c2622", 0.45), next(c for c in bpy.data.collections if c.name.startswith("16  "))
    a, b = Vector((-20.98, 17.17, 0)), Vector((-6.25, 15.27, 0))
    along = (b - a).normalized()
    out = Vector((-along.y, along.x, 0))
    for word, x in zip(TRADES, (-19.5, -16.5, -13.5, -10.5, -7.45, -4.45)):
        c = bpy.data.curves.new("Sign " + word, "FONT")
        c.body, c.font, c.size, c.extrude, c.bevel_depth, c.align_x, c.align_y, c.space_character = word, font, 0.27, 0.009, 0.002, "CENTER", "CENTER", 1.12
        c.materials.append(ink)
        o = bpy.data.objects.new("16 • Lettering " + word, c)
        group.objects.link(o)
        p = a + along * ((x - a.x) / along.x) + out * 0.012 + Vector((0, 0, 3.735))
        turn = Matrix((-along, Vector((0, 0, 1)), out)).transposed().to_4x4()
        o.matrix_world = Matrix(moves.PLACES["market"]) @ Matrix.Translation(p) @ turn


def lines():
    """Clock hands, balcony rails and rolled copings. They are curves in the market's own file, and the island file kept only meshes.

    The hands are set to ten past ten."""
    with bpy.data.libraries.load(str((ROOT / "blender" / "Market.blend").resolve())) as (src, dst):
        dst.objects = [n for n in src.objects if "applied hour batons" in n or any(k in n for k in CURVES)]
    group = next(c for c in bpy.data.collections if c.name.startswith("16  "))
    found = [o for o in dst.objects if o]
    for o in found:
        group.objects.link(o)
    bpy.context.view_layer.update()
    seen = bpy.context.evaluated_depsgraph_get()

    def points(o, mesh=None):
        me = mesh or o.data
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        return v.reshape(-1, 3).astype(float) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)

    # The same hour marks stand in both files, and give the place and turn of one in the other.
    dials = {o.name.split(" ")[0]: points(o, bpy.data.meshes.new_from_object(o.evaluated_get(seen))) for o in found if "hour batons" in o.name}
    island = {o.name.split(" ")[2]: points(o) for o in group.objects if o.name.startswith("16 • ") and "hour batons" in o.name}
    a, b = (np.concatenate([d[k] for k in sorted(dials)]) for d in (dials, island))
    u, _, v = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
    turn = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T
    move = b.mean(0) - turn @ a.mean(0)
    print("MARKET LINES fit", float(np.abs(a @ turn.T + move - b).max()), "m", flush=True)
    for o in found:
        if o.type != "MESH":
            me = bpy.data.meshes.new_from_object(o.evaluated_get(seen))
            p = points(o, me)
            if "openwork hand" in o.name:
                marks = dials[o.name.split(" ")[0]]
                hub = (marks.min(0) + marks.max(0)) / 2
                _, _, w = np.linalg.svd(marks - marks.mean(0), full_matrices=False)
                out = w[2] * np.sign(w[2] @ (p.mean(0) - np.array([-17.0, -6.6, p[:, 2].mean()])))
                right = np.cross(-out, [0, 0, 1.0])
                q = p - hub
                x, y = q @ right, q[:, 2]
                tip = np.argmax(np.hypot(x, y))
                aim = radians(60 if "hand 1" in o.name else 305)
                k = aim - atan2(x[tip], y[tip])
                p = hub + np.outer(x * cos(k) + y * sin(k), right) + np.outer(y * cos(k) - x * sin(k), [0, 0, 1.0]) + np.outer(q @ out, out)
            me.vertices.foreach_set("co", (p @ turn.T + move).astype(np.float32).ravel())
            me.update()
            for i, m in enumerate(me.materials):
                name = f"Market • {m.name.split('.0')[0].split(' • ')[-1]}"
                me.materials[i] = bpy.data.materials.get(name) or bpy.data.materials.new(name)
            group.objects.link(bpy.data.objects.new("16 • Line • " + o.name, me))
        bpy.data.objects.remove(o, do_unlink=True)


CURVES = "openwork hand", "tubular return", "timber transom", "light feed", "coloured drop", "undercroft cable", "oxide bead", "red coping", "white drip", "lower bullnose", "rolled coping", "half-round fascia", "drip bead", "fine drip"


def market():
    """The market and its neighbours came from an earlier study with flat colours. Give each one a real surface."""
    lines()
    old = {m.name: m for m in bpy.data.materials if m.name.startswith(("Market • ", "Portolago • ", "Island • ground"))}
    dark, wall = pane(), lambda n, c, **k: M.plaster(f"Wall {n}", c, **k)
    new = {
        "Ivory": wall("ivory", "ebe3d2"), "Stucco": wall("stucco", "e9e0cd"), "Honey": wall("honey", "d8ac60"), "Ochre": wall("ochre", "cfa058"),
        "Corn silk": wall("columns", "dfc084"), "Roof membrane": wall("roof", "a89d8c", rough=0.95, dust=0), "Limestone": M.stone("Market limestone", "cfc4b0", "b5a78e"),
        "Pale": M.paint("Market pale paint", "e9e2d3", 0.45), "Oxblood": M.paint("Market oxblood", "6a2a22", 0.42), "Timber": M.paint("Market timber", "57301f", 0.36),
        "Pane": dark, "Frost": M.paint("Market frosted glass", "d9d2bd", 0.3), "Dark": M.paint("Market dark metal", "24201e", 0.42), "Shutter": M.paint("Market shutter", "d8d1c1", 0.5),
        "Bronze": M.paint("Market bronze", "6b4730", 0.32, 1.0), "Steel": M.paint("Market steel", "8a9092", 0.35, 1.0), "Clock": M.paint("Market clock", "1b1c1c", 0.35),
        "Plaza": M.ground("Market gravel", "b9af9c", "978b75"), "Soil": M.ground("Market soil", "6f5a43", "4f3f2f"),
        "Mortar": wall("mortar", "8b745b", dust=0), "Warm joint": wall("joint", "8f7253", dust=0), "Grout": wall("grout", "857a6c", dust=0),
        "blue": dark, "glass": dark, "shadow": dark, "plaster": wall("house", "ece2cd"), "ground": wall("house reveals", "e4d9c2"), "roof": wall("house roof", "bcae96", rough=0.95, dust=0),
        "trim": wall("house trim", "ede6d6"), "ochre": wall("house ochre", "cda15f"), "terracotta": wall("house terracotta", "b56a4f"), "stone": M.stone("House stone", "c9b795", "a89676"),
        "paving": M.stone("House paving", "cdbfa5", "aa9b80"), "tile": M.stone("House red tile", "9c4630", "7d3522", 0.5), "wood": M.paint("House wood", "643a2c", 0.4), "metal": M.paint("House metal", "2f4a4b", 0.4),
    }
    for name, m in old.items():
        key = name.split(" • ", 1)[1]
        shown = "%02x%02x%02x" % tuple(round(255 * max(0.0, min(1.0, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in m.diffuse_color[:3])
        if key.startswith("Buff clay"):
            made = M.stone(f"Brick {key[-2:]}", shown, "8c6340", 0.9, 3.0)
        elif key.startswith("Terrazzo"):
            made = M.terrazzo(f"Terrazzo {key[-2:]}", shown, ("b09880", "8d7763", "e8dcc8", "a3836a"))
        elif key.startswith(("Phoenix", "Leaf")):
            made = M.paint(f"Palm {key}", shown, 0.45)
        else:
            made = new.get(key)
        if made:
            m.user_remap(made)
    signs()
    for o in [o for o in bpy.context.scene.objects if "Sign " in o.name and o.name.startswith(("P • ", "S • "))]:
        bpy.data.objects.remove(o, do_unlink=True)


def finish():
    land = hillside()
    road = M.surface("Macadam", "tarred_gravel", "8d8371", 0.75, 0.8, 0.006, dust="a8997c")
    pave = M.surface("Seafront paving", "marble_01", "c6baa1", 0.75, 0.6, 0.005)
    kerb = M.stone("Quay coping", "d2c9b6", "b7ac95", 0.78)
    water = sea()
    swap = {"01 Water": water, "02 Shoreline": land, "03 Southern terrain": land, "04 Terrain display": land}
    for name, mat in swap.items():
        for o in bpy.data.collections[name].all_objects:
            o.data.materials.clear()
            o.data.materials.append(mat)
    for name in ("11 South roads", "13 Town streets"):
        for o in bpy.data.collections[name].all_objects:
            last = o.name.split(" | ")[0][-1]
            o.data.materials.clear()
            o.data.materials.append({"2": kerb, "3": pave}.get(last, road) if name[:2] == "13" else road)
    return dict(sea=water, road=road, pave=pave, kerb=kerb, quay=M.stone("Quay stone", "c0b397", "94876f"),
                post=M.paint("Lamp green", "2c3b34", 0.4, 0.5), lamp=M.paint("Lamp globe", "f6f1e2", 0.15))


# Seafront -------------------------------------------------------------------

def quay(mats, group):
    """The seafront from the cinema to the school: quay wall, pavement, road, pavement."""
    line = LineString(SHORE).offset_curve(-OUT, join_style=1).simplify(0.05)
    land = lambda d: line.buffer(d, single_sided=True, join_style=1)
    side = 1 if land(26).contains(Point(2720, -3930)) else -1
    strip = lambda a, b: land(side * b).difference(line.buffer(a, cap_style=2, join_style=1) if a else Polygon())
    b = Body("Seafront • inferred section", group, 0.012)
    b.slab(strip(0.6, WALK), 0.2, QUAY, "pave")
    b.slab(strip(WALK, WALK + 0.18), 0.2, QUAY + 0.003, "kerb")
    b.slab(strip(WALK + 0.18, ROAD), 0.2, QUAY - 0.13, "road")
    b.slab(strip(ROAD, ROAD + 0.18), 0.2, QUAY + 0.003, "kerb")
    b.slab(strip(ROAD + 0.18, SIDE), 0.2, QUAY, "pave")
    b.slab(unary_union([land(side * SIDE), line.buffer(0.6, cap_style=2, join_style=1)]), -3.0, 0.21, "quay")
    b.slab(line.buffer(0.6, cap_style=2, join_style=1), 0.2, QUAY - 0.22, "quay")
    b.slab(line.buffer(0.68, cap_style=2, join_style=1), QUAY - 0.2199, QUAY + 0.02, "kerb")
    spots, s = [], 8.0
    while s < line.length - 6:
        p, q = line.interpolate(s), line.interpolate(s + 0.5)
        n = (-(q.y - p.y) * 2 * side, (q.x - p.x) * 2 * side)
        spots.append(((p.x + n[0] * 4.2, p.y + n[1] * 4.2), (p.x + n[0] * 13.6, p.y + n[1] * 13.6)))
        s += 11.0
    # A lamp every 22 m on the sea side, and one for each second pair across the road.
    posts = [a for k, (a, _) in enumerate(spots) if k % 2 == 0] + [c for k, (_, c) in enumerate(spots) if k % 4 == 0]
    for q in posts:
        lamp(b, *q)
    b.make(mats)
    return [q for pair in spots for q in pair if q not in posts], land(side * SIDE), posts, land(-side * 26), land(side * 45)


# Boats along the wall: sort, metres along the quay from the town hall end, which way the bow points. Then boats at anchor.
MOORED = [("varka", 38, 1), ("ochre", 46, 1), ("caique", 71, -1), ("skiff", 88, 1), ("blue", 131, -1), ("varka", 138.5, -1), ("sakoleva", 163, 1), ("ochre", 186, 1),
          ("skiff", 191.5, -1), ("varka", 222, 1), ("caique", 262, 1), ("blue", 284, -1), ("skiff", 316, 1), ("varka", 341, 1), ("ochre", 348, -1), ("sakoleva", 372, -1), ("blue", 401, 1)]
ANCHORED = [("caique", 2877.0, -4012.0, 2.5), ("varka", 2851.5, -3996.0, 2.2), ("sakoleva", 2872.0, -4070.0, 0.3), ("skiff", 2904.0, -4049.0, 2.9),
            ("varka", 2749.0, -4098.0, 0.4), ("caique", 2724.0, -4052.0, 3.4), ("blue", 2768.0, -4030.0, 2.8)]
SEA = -0.4


def harbour(group):
    """Moor the boats: a line from each bow to the coping, and a few lying to their anchors in the bay."""
    line = LineString(SHORE).offset_curve(-OUT, join_style=1).simplify(0.05)
    land = line.buffer(26, single_sided=True, join_style=1)
    side = 1 if land.contains(Point(2720, -3930)) else -1
    sizes, places = {n: (long, wide) for n, long, wide, *_ in boats.SORTS}, []
    for sort, s, way in MOORED:
        if s > line.length - 8:
            continue
        p, q = line.interpolate(s), line.interpolate(s + 0.5)
        along = Vector((q.x - p.x, q.y - p.y)).normalized()
        out = Vector((along.y, -along.x)) * side
        long, wide = sizes[sort]
        x, y = Vector((p.x, p.y)) + out * (0.68 + wide / 2 + 0.55)
        tie = line.interpolate(s + way * (long / 2 + 2.6))
        places.append((sort, x, y, atan2(along.y * way, along.x * way) + 0.04 * side * way, (tie.x, tie.y, QUAY + 0.03)))
    places += ANCHORED
    print("BOATS", boats.fleet(places, SEA, group), flush=True)


def lamp(b, x, y, z=QUAY):
    b.turned(x, y, [(0, z), (0.17, z), (0.17, z + 0.12), (0.12, z + 0.2), (0.10, z + 0.75), (0.07, z + 0.85),
                    (0.05, z + 3.7), (0.09, z + 3.75), (0.09, z + 3.85), (0, z + 3.85)], "post", 16)
    b.turned(x, y, [(0, z + 3.84)] + [(0.2 * sin(pi * k / 12), z + 4.04 - 0.2 * cos(pi * k / 12)) for k in range(1, 12)] + [(0, z + 4.24)], "lamp", 20)


# Rooms and lamps that are lit after sunset: place, watts, size. Points are on each building's sheet.
LIGHTS = dict(
    school=[(14.0, 3.6, 3.5, 260, 0.12), (20.5, 3.6, 3.5, 260, 0.12), (51.0, 8.0, 5.2, 160, 0.15)],
    cinema=[(-7.0, 33.4, 4.2, 1900, 0.2), (-10.8, 33.0, 4.2, 1500, 0.2), (-7.9, 37.6, 4.6, 700, 0.2), (2.1, 30.0, 3.4, 130, 0.15), (2.0, 20.0, 3.4, 130, 0.15)],
    hotel=[(39.5, 2.4, 8.7, 320, 0.2), (33.0, -3.2, 3.3, 300, 0.2), (21.0, -4.0, 3.3, 420, 0.2), (39.6, 2.6, 3.2, 180, 0.15), (28.0, 3.0, 3.1, 120, 0.15), (17.0, 3.0, 3.1, 120, 0.15), (40.0, -11.0, 7.6, 160, 0.12), (24.0, -3.0, 7.4, 150, 0.12)],
    townhall=[(36.6, 26.0, 3.3, 260, 0.2), (31.0, 25.5, 7.6, 220, 0.2)],
    market=[(-20.5, -9.2, 3.7, 420, 0.12), (-14.4, -11.4, 3.7, 380, 0.12), (-17.4, -4.7, 13.4, 900, 0.12)],
)


def shine(name, x, y, z, watts, size, group):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    o.data.color, o.data.energy, o.data.shadow_soft_size = (1.0, 0.70, 0.40), 0.0, size
    o.location, o["glow"] = (x, y, z), float(watts)
    group.objects.link(o)


SCREEN = 5.40, 3.94


def gate(lamp, wide, high):
    """The film gate: the beam is the shape of the picture, not of the lens."""
    lamp.data.use_nodes = True
    n, l = lamp.data.node_tree.nodes, lamp.data.node_tree.links
    light = next(x for x in n if x.type == "EMISSION")
    at, part = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    l.new(at.outputs["Normal"], part.inputs[0])
    last = None
    for axis, edge in (("X", wide), ("Y", high)):
        ratio, size, inside = (n.new("ShaderNodeMath") for _ in range(3))
        ratio.operation, size.operation, inside.operation = "DIVIDE", "ABSOLUTE", "LESS_THAN"
        l.new(part.outputs[axis], ratio.inputs[0])
        l.new(part.outputs["Z"], ratio.inputs[1])
        l.new(ratio.outputs[0], size.inputs[0])
        l.new(size.outputs[0], inside.inputs[0])
        inside.inputs[1].default_value = edge
        if last:
            both = n.new("ShaderNodeMath")
            both.operation = "MULTIPLY"
            l.new(last.outputs[0], both.inputs[0])
            l.new(inside.outputs[0], both.inputs[1])
            last = both
        else:
            last = inside
    l.new(last.outputs[0], light.inputs["Strength"])


def evening(sites, group, posts):
    """Everything that is switched on after sunset. shoot.py decides how brightly."""
    for x, y in posts:
        # A little larger than the globe, so that the globe does not shade it.
        shine("Quay lamp", x, y, QUAY + 4.04, 210, 0.26, group)
    globe = next(m for m in bpy.data.materials if m.name.startswith("Lamp globe"))
    globe["glow"] = 9.0
    next(n for n in globe.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = (1.0, 0.74, 0.45, 1)
    # The lamps inside the other buildings shine like the one on the quay, only less.
    for m in bpy.data.materials:
        if "opal glass" in m.name.lower() and "glow" not in m:
            m["glow"] = 5.0
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = (1.0, 0.76, 0.48, 1)
    for key, rows in LIGHTS.items():
        m = moves.PLACES.get(key) or (sites.get(key) or {}).get("matrix")
        if m:
            for x, y, z, watts, size in rows:
                p = Matrix(m) @ Vector((x, y, z))
                shine(f"Room {key}", p.x, p.y, p.z, watts, size, group)
    # The beam in the cinema, from the projection window above the balcony to the screen.
    if "cinema" in sites:
        m = Matrix(sites["cinema"]["matrix"])
        a, b = m @ Vector((-7.59, 29.25, 8.55)), m @ Vector((-7.94, 7.70, 4.02))
        o = bpy.data.objects.new("Projector", bpy.data.lights.new("Projector", "SPOT"))
        o.location, o.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
        o.data.spot_size, o.data.spot_blend, o.data.shadow_soft_size, o.data.color, o["glow"] = radians(17), 0.05, 0.03, (0.93, 0.97, 1.0), 9000.0
        gate(o, SCREEN[0] / 2 / (b - a).length, SCREEN[1] / 2 / (b - a).length)
        beam = bpy.data.collections.new("Projector")
        beam["only"] = "film-16"
        bpy.context.scene.collection.children.link(beam)
        beam.objects.link(o)
    camp()


def camp(count=30):
    """One row of small white lights at Lepida, for the last hour of the film, standing wherever the bay camera can see the shore."""
    group = bpy.data.collections.get("Lights across the bay") or bpy.data.collections.new("Lights across the bay")
    group["only"] = "film-37"
    if group.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(group)
    for o in list(group.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    t = M.Tree("White lamp")
    s = t.shader((0.8, 0.8, 0.8, 1), 0.5)
    s.inputs["Emission Color"].default_value, s.inputs["Emission Strength"].default_value = (0.92, 0.97, 1.0, 1), 25.0
    b, rnd, made = Body("Lights across the bay", group, 0), random.Random(5), 0
    shore = tree_of([o for n in ("04 Terrain display", "03 Southern terrain", "02 Shoreline") for o in bpy.data.collections[n].all_objects])
    eye = Vector(moves.BAY[0][1])
    for k in range(count):
        w = radians(158.0 + 0.32 * k + rnd.uniform(-0.05, 0.05))
        for rise in (0.0052, 0.0060, 0.0070, 0.0085, 0.0100):
            way = Vector((sin(w), cos(w), rise + rnd.uniform(-0.0002, 0.0002))).normalized()
            hit, _, _, far = shore.ray_cast(eye + way * 30, way)
            if hit and far > 700:
                p, z = hit - way * 2.0, hit.z + 1.2
                b.turned(p.x, p.y, [(0, z - 0.42)] + [(0.42 * sin(pi * i / 6), z - 0.42 * cos(pi * i / 6)) for i in range(1, 6)] + [(0, z + 0.42)], "white", 8)
                made += 1
                break
    b.make(dict(white=t.mat))
    print("LIGHTS ACROSS THE BAY", made, flush=True)


# Planting -------------------------------------------------------------------

PLANTS = dict(
    olive=("island_tree_02", r"_LOD1$"), young=("tree_small_02", r"_LOD1$"), lentisk=("searsia_burchellii", r"(small|medium|large)_LOD2$"),
    spurge=("searsia_lucida", r"_[ace]_LOD2$"), bush=("shrub_02", r"_LOD1$"), heath=("wild_rooibos_bush", r"_LOD3$"),
    grass=("grass_medium_02", r"_[a-e]$"), stem=("shrub_03", r"_LOD2$"), broad=("shrub_04", r"_LOD2$"), dock=("weed_plant_02", r"_LOD1$"),
    dandelion=("dandelion_01", r"_LOD1$"), nettle=("nettle_plant", r"_LOD1$"), flower=("flower_heliophila", r"(small|medium)_LOD3$"),
    stone=("namaqualand_stones_01", r"_LOD3$"), rock=("namaqualand_rocks_01", r"_LOD3$"), boulder=("namaqualand_boulders_01", r"_LOD3$"),
    twig=("dry_branches_medium_01", r"_[a-c]$"))


def plants():
    """Load Poly Haven plants and stones (CC0)."""
    out = {}
    for key, (name, want) in PLANTS.items():
        with bpy.data.libraries.load(str(ASSETS / name / f"{name}.blend")) as (src, dst):
            dst.objects = [o for o in src.objects if re.search(want, o)]
        out[key] = [o for o in dst.objects if o and o.type == "MESH"]
        if key in ("stone", "rock", "boulder"):
            for m in {s.material for o in out[key] for s in o.material_slots if s.material}:
                limestone(m)
        for o in out[key]:
            o["tall"] = max(v.co.z for v in o.data.vertices) * o.scale.z if o.data.vertices else 1
    out["gum"] = gum.make(4)
    return out


def limestone(m):
    """The scanned stones are red desert quartz. Leros is grey limestone."""
    n, l = m.node_tree.nodes, m.node_tree.links
    for b in [x for x in n if x.type == "BSDF_PRINCIPLED"]:
        into = b.inputs["Base Color"]
        if into.is_linked:
            grey, tint = n.new("ShaderNodeHueSaturation"), n.new("ShaderNodeMix")
            grey.inputs["Saturation"].default_value, grey.inputs["Value"].default_value = 0.16, 1.05
            tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
            tint.inputs[0].default_value, tint.inputs[7].default_value = 1, (1.0, 0.95, 0.86, 1)
            l.new(into.links[0].from_socket, grey.inputs["Color"])
            l.new(grey.outputs[0], tint.inputs[6])
            l.new(tint.outputs[2], into)


def sow(name, plant, places, group):
    """Repeat a plant at (x, y, z, turn, scale, lean) with a mesh of small faces."""
    if not places:
        return
    v, f = [], []
    for x, y, z, w, k, *lean in places:
        n = len(v)
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(lean[0] if lean else 0, 4, (cos(3 * w), sin(3 * w), 0)) @ Matrix.Rotation(w, 4, "Z")
        for a in (0.25, 0.75, 1.25, 1.75):
            v.append(tuple(m @ Vector((k * cos(a * pi) / 2 ** 0.5, k * sin(a * pi) / 2 ** 0.5, 0))))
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


class Garden:
    def __init__(self, field, hills, group, sight, eyes):
        self.f, self.hills, self.group, self.sight, self.eyes = field, hills, group, sight, eyes
        self.p, self.rnd = plants(), random.Random(1938)
        self.view = prep(unary_union(sight))
        self.busy = field.kind["built"] | field.kind["road"] | field.kind["walk"]

    def height(self, x, y):
        z = self.f.at(x, y)
        if z is None:
            hit = self.hills.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))[0]
            z = hit.z if hit else -1
        return z

    def spread(self, name, key, count, where, size, lean=0.0, sink=0.03, low=1.0, high=260):
        """Scatter one kind of plant. where() gives a trial point, or None."""
        r, kinds = self.rnd, self.p[key]
        out = [[] for _ in kinds]
        tall = key in ("spurge", "heath", "bush", "stem", "broad", "lentisk")
        for _ in range(count):
            q = where()
            if not q or tall and r.random() < 0.85 and self.view.contains(Point(q)):
                continue
            z = self.height(*q)
            if low < z < high:
                k = r.uniform(*size)
                out[r.randrange(len(kinds))].append((*q, z - sink * k, r.uniform(0, 2 * pi), k, r.gauss(0, lean)))
        for plant, places in zip(kinds, out):
            sow(f"{name} {plant.name[-6:]}", plant, places, self.group)
        return sum(map(len, out))

    def cells(self, mask):
        """Pick points at random within a mask of grid cells."""
        j, i = np.nonzero(mask)
        r = self.rnd
        if not len(i):
            return lambda: None

        def pick():
            n = r.randrange(len(i))
            return X0 + STEP * (i[n] + r.uniform(-0.5, 0.5)), Y0 + STEP * (j[n] + r.uniform(-0.5, 0.5))
        return pick

    def slopes(self, near, far, centre=(2650, -3850)):
        """Points on open hillside, thinning with distance and gathering in drifts."""
        r = self.rnd
        drift = lambda x, y: 0.5 + 0.5 * sin(x / 41 + 1.3 * sin(y / 57)) * cos(y / 37 + sin(x / 90))

        def pick():
            d, w = near + (far - near) * r.random() ** 1.25, r.uniform(0, 2 * pi)
            x, y = centre[0] + d * cos(w), centre[1] + d * sin(w)
            c = self.f.cell(x, y)
            if c and (self.busy[c] or self.f.kind["plot"][c] or not self.f.dry[c]):
                return None
            return (x, y) if r.random() < 0.15 + 0.85 * drift(x, y) ** 1.5 else None
        return pick

    def trees(self, name, key, spots, size, gap):
        """Trees at chosen spots, kept out of the main views and apart from each other."""
        r, out = self.rnd, []
        for x, y in spots:
            c = self.f.cell(x, y)
            if c is None or self.f.kind["road"][c] or self.clear[c] or any((x - a) ** 2 + (y - b) ** 2 < gap ** 2 for a, b, *_ in out):
                continue
            if any(s.contains(Point(x, y)) for s in self.sight):
                continue
            out.append((x, y, self.height(x, y) - 0.03, r.uniform(0, 6.28), r.uniform(*size), r.gauss(0, 0.03)))
        for k, plant in enumerate(self.p[key]):
            sow(f"{name} {k}", plant, out[k::len(self.p[key])], self.group)
        return len(out)


GROVE = (2797.0, -3937.0)


def plant_town(garden, front):
    f, g = garden.f, garden
    built, road, plot = f.kind["built"], f.kind["road"], f.kind["plot"]
    g.clear = grow(built, 3)
    open_ground = f.dry & ~g.busy & ~plot & ~grow(built, 1)
    r = g.rnd
    count = {}
    verge = grow(road, 3) & ~grow(road, 1) & open_ground
    pick = g.cells(verge)
    count["street trees"] = g.trees("Street trees", "young", [q for q in (pick() for _ in range(5000)) if q], (0.75, 1.15), 8.5)
    # Eucalyptus drained the marsh behind the shore: a grove by the quay and young trees along the avenues.
    grove, edge = [], grow(road, 1)
    for k in range(64):
        x, y = GROVE[0] + 5.2 * (k % 8) + r.uniform(-1.3, 1.3), GROVE[1] + 5.2 * (k // 8) + r.uniform(-1.3, 1.3)
        c = f.cell(x, y)
        if c and not (g.clear[c] or edge[c] or f.kind["walk"][c]):
            grove.append((x, y, g.height(x, y) - 0.03, r.uniform(0, 6.28), r.uniform(0.85, 1.25), r.gauss(0, 0.03)))
    for k, plant in enumerate(g.p["gum"]):
        sow(f"Grove {k}", plant, grove[k::4], g.group)
    count["grove"] = len(grove)
    pick = g.cells(verge)
    count["gums"] = g.trees("Avenue gums", "gum", [q for q in (pick() for _ in range(4000)) if q], (0.45, 0.80), 11)
    count["quay trees"] = g.trees("Seafront trees", "young", front, (0.8, 1.0), 5)
    pick = g.cells(open_ground & ~grow(road, 4))
    count["olives"] = g.trees("Olives", "olive", [q for q in (pick() for _ in range(700)) if q], (0.7, 1.25), 11)
    # Growth at the foot of walls and along kerbs, where nobody sweeps.
    foot = grow(built, 2) & ~grow(built, 1) & f.dry & ~road
    for key, n, size in (("grass", 900, (0.5, 1.1)), ("dock", 260, (0.7, 1.4)), ("dandelion", 300, (0.6, 1.2)), ("nettle", 160, (0.6, 1.2)), ("stone", 500, (0.2, 0.7))):
        count["foot " + key] = g.spread("Wall foot", key, n, g.cells(foot), size, 0.12)
    rough = open_ground
    for key, n, size in (("grass", 16000, (0.6, 1.5)), ("stem", 4000, (0.7, 1.4)), ("broad", 2500, (0.7, 1.5)), ("flower", 1600, (0.6, 1.2)), ("dandelion", 2600, (0.6, 1.2)),
                         ("dock", 1500, (0.7, 1.5)), ("spurge", 3500, (0.4, 0.95)), ("heath", 2500, (0.6, 1.3)), ("bush", 700, (0.4, 0.95)), ("stone", 14000, (0.3, 1.3)),
                         ("rock", 1500, (0.6, 1.8)), ("twig", 160, (0.4, 0.9))):
        count["rough " + key] = g.spread("Rough ground", key, n, g.cells(rough), size, 0.10)
    count["litter"] = g.spread("Forecourt stones", "stone", 9000, g.cells(plot & ~built), (0.05, 0.22), 0.3)
    # The ground a viewer stands on needs every stone and blade.
    near = np.zeros_like(built)
    for x, y in g.eyes:
        near |= f.cells(Point(x, y).buffer(34, 12))
    bare = near & (plot | f.kind["walk"]) & ~built & ~road
    size = near.sum() * STEP ** 2
    count["near pebbles"] = g.spread("Near pebbles", "stone", int(min(260000, 7 * bare.sum() * STEP ** 2)), g.cells(bare), (0.025, 0.10), 0.4, sink=0.02)
    tufts = bare & (f.moss > 0.42)
    for key, n, s in (("grass", 5, (0.18, 0.62)), ("dandelion", 1.2, (0.35, 0.8)), ("dock", 0.7, (0.4, 0.8)), ("flower", 0.5, (0.5, 0.9))):
        count["near weeds " + key] = g.spread("Near weeds", key, int(min(160000, n * tufts.sum() * STEP ** 2)), g.cells(tufts), s, 0.1)
    wild = near & open_ground
    for key, n, s in (("stem", 0.12, (0.6, 1.2)), ("stone", 0.8, (0.06, 0.5)), ("heath", 0.05, (0.6, 1.2))):
        count["near wild " + key] = g.spread("Near wild", key, int(min(220000, n * wild.sum() * STEP ** 2)), g.cells(wild), s, 0.12)
    for key, n, near, far, size in (("lentisk", 60000, 250, 1500, (0.55, 1.4)), ("spurge", 60000, 220, 900, (0.6, 1.4)), ("bush", 50000, 220, 1700, (0.6, 1.4)),
                                    ("heath", 26000, 220, 1100, (0.9, 2.2)), ("boulder", 14000, 250, 1300, (1.2, 4.5)), ("rock", 12000, 220, 900, (1.0, 4.0))):
        count["hill " + key] = g.spread("Hills", key, n, g.slopes(near, far), size, 0.10, sink=0.08, low=1.6)
    print("PLANTED", count, flush=True)


def meadows(g, ground, looks, near=46.0, far=150.0):
    """Lay the spring meadow over open ground wherever a camera at eye level can see it.

    Patches overlap at every metre as far as `near`, then larger and coarser ones carry on to `far`."""
    f, r, kinds = g.f, random.Random(421), turf.patches()
    built, road, plot, walk = (f.kind[k] for k in ("built", "road", "plot", "walk"))
    firm = built | road | walk
    open_ground = f.dry & ~firm & ~plot & ~f.kind["bed"]
    # Grass thins out towards roads, walls and trodden plots.
    rim = grow(firm | plot, 2)
    put = {k: [[] for _ in v] for k, v in kinds.items()}

    def wedge(reach):
        cones = []
        for a, b, lens in looks:
            n = (b - a).normalized() if (b - a).length > 0.1 else Vector((1, 0))
            w, wide = Vector((-n.y, n.x)), 18.0 / lens * 1.12
            cones.append(Polygon([a - n * 2 - w * 2, a - n * 2 + w * 2, a + n * reach + w * (2 + reach * wide), a + n * reach - w * (2 + reach * wide)]))
        return f.cells(unary_union(cones))

    def drift(x, y, s, o):
        return 0.5 + 0.5 * sin(x / s + o + 1.2 * sin(y / s * 1.3 + o)) * cos(y / s * 0.9 + 0.7 * o)

    close = wedge(near)
    for step, mask, name in ((0.95, close, None), (2.1, wedge(far) & ~close, "far")):
        for i in range(int((X1 - X0) / step)):
            for j in range(int((Y1 - Y0) / step)):
                x, y = X0 + step * (i + r.uniform(0.1, 0.9)), Y0 + step * (j + r.uniform(0.1, 0.9))
                c = f.cell(x, y)
                if not c or not mask[c] or firm[c] or not f.dry[c]:
                    continue
                if not open_ground[c]:
                    # Trodden plots green over from their edges only.
                    if name or f.kind["bed"][c] or f.moss[c] < 0.42 or r.random() > (f.moss[c] - 0.25) * 1.3:
                        continue
                    kind = "thin"
                elif name:
                    kind = name
                else:
                    q = 0.6 * drift(x, y, 4.3, 0.0) + 0.4 * drift(x, y, 1.7, 2.0) + r.uniform(-0.15, 0.15)
                    kind = "tall" if q > 0.74 else "flowers" if q > 0.60 else "sward" if q > 0.32 else "mayweed" if q > 0.22 else "thin"
                    if rim[c]:
                        kind = "thin"
                hit, up, *_ = ground.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))
                if hit and hit.z > 0.5:
                    put[kind][r.randrange(len(kinds[kind]))].append((hit, up if up.z > 0 else -up, r.uniform(0, 2 * pi), r.uniform(0.85, 1.15)))
    for kind, things in kinds.items():
        for k, thing in enumerate(things):
            turf.lay(f"Meadow {kind} {k}", thing, put[kind][k], g.group)
    print("MEADOW", {k: sum(map(len, v)) for k, v in put.items()}, flush=True)


# The scene ------------------------------------------------------------------

def modules(names):
    for n in names:
        if (HERE / f"{n}.py").exists():
            yield n, __import__(n)


def build(names):
    bpy.ops.wm.open_mainfile(filepath=str((ROOT / "blender" / "Leros.blend").resolve()))
    for name in [c.name for c in bpy.data.collections if LATER.match(c.name)]:
        c = bpy.data.collections.get(name)
        if c:
            drop(c)
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    for o in [o for o in scene.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o, do_unlink=True)
    group = bpy.data.collections.new("Setting")
    scene.collection.children.link(group)
    mats = finish()
    market()
    hills = [o for n in ("04 Terrain display", "03 Southern terrain", "02 Shoreline") for o in bpy.data.collections[n].all_objects]
    field = Field(hills)
    trees, front, posts, bay, yard = quay(mats, group)
    paved = field.cells(front.buffer(1.3))
    # One built quay replaces the surveyed road, which follows the slope of the beach, and the ground stops at its wall.
    for o in bpy.data.collections["13 Town streets"].all_objects:
        g = bmesh.new()
        g.from_mesh(o.data)
        area = prep(front.buffer(9))
        bmesh.ops.delete(g, geom=[f for f in g.faces if area.intersects(Point((o.matrix_world @ f.calc_center_median()).to_2d()))], context="FACES")
        g.to_mesh(o.data)
        g.free()
    wet = field.cells(bay) & ~paved
    field.dry &= ~wet
    field.natural = np.where(wet, -3.0, field.natural)
    behind = field.cells(yard) & ~paved & ~wet
    field.dry |= behind
    field.natural = np.where(behind, np.maximum(field.natural, QUAY - 0.2), field.natural)
    field.level(paved, QUAY - 0.45)
    field.kind["walk"] |= field.cells(front.buffer(9)) & ~wet

    streets = tree_of([o for o in bpy.data.collections["13 Town streets"].all_objects])
    down = Vector((0, 0, -1))
    seen, z = np.zeros_like(field.dry), np.zeros_like(field.z if hasattr(field, "z") else field.natural)
    for j, y in enumerate(field.y):
        for i, x in enumerate(field.x):
            hit = streets.ray_cast(Vector((x, y, 900)), down)[0]
            if hit and not paved[j, i]:
                seen[j, i], z[j, i] = True, hit.z
    field.target = np.where(seen, z - 0.10, field.target)
    field.fixed |= seen
    field.kind["road"] |= seen

    sites, sight, eyes, looks = {}, [], [], []
    for name, model in modules(names):
        for key, p in model.SITES.items():
            old = study(p["site"])
            if old:
                drop(old)
            before = set(bpy.data.objects)
            made, _, objects = model.build(key)
            objects = [settle(o) if o.type == "MESH" else o for o in objects]   # bevels can bend the shading of large walls
            made.name = f"{p['site']} as designed • {key}"
            if key in ("ginnasio", "airmen"):
                # Drawn and never built, with no known site: seen in their own shots alone.
                made["only"] = key
            m = matrix(p)
            for o in set(bpy.data.objects) - before:
                if o.parent is None:
                    o.matrix_world = m @ o.matrix_world
            bpy.context.view_layer.update()
            foot = np.zeros_like(field.dry)
            for o in objects:
                v = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", v)
                v = v.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
                v = v[v[:, 2] < p["level"] + 2.2]
                i, j = ((v[:, 0] - X0) / STEP + 0.5).astype(int), ((v[:, 1] - Y0) / STEP + 0.5).astype(int)
                ok = (i >= 0) & (i < field.nx) & (j >= 0) & (j < field.ny)
                foot[j[ok], i[ok]] = True
            # Close the outline, then fill what lies inside it.
            wall = grow(foot, 1)
            outside = np.zeros_like(wall)
            outside[0], outside[-1], outside[:, 0], outside[:, -1] = True, True, True, True
            for _ in range(2000):
                more = grow(outside, 1) & ~wall
                if (more == outside).all():
                    break
                outside = more
            filled = ~outside & (foot | ~wall)
            field.kind["built"] |= filled
            field.level(grow(filled, 3) & ~paved, p["level"] - 0.02)
            on = lambda pts: Polygon([(m @ Vector((x, y, 0))).to_2d() for x, y in pts])
            if p.get("plot"):
                c = field.cells(on(p["plot"]))
                field.level(c & ~seen & ~paved, p["level"] - 0.02)
                field.kind["plot"] |= c & ~seen & ~paved
            if p.get("street"):
                field.kind["walk"] |= field.cells(on(p["street"])) & ~seen
            if p.get("court"):
                # Clay with nothing growing on it, and the ground kept below its base.
                c = field.cells(on([(x, y) for x, y in box(*p["court"]).buffer(0.6).exterior.coords]))
                field.level(c, p["level"] - 0.12)
                field.kind["built"] |= c
            for bed in getattr(model, "GARDENS", {}).get(key, []):
                field.kind["bed"] |= field.cells(on(bed.exterior.coords if hasattr(bed, "exterior") else bed))
            views = {k: v for k, v in model.VIEWS.items() if v.get("site", key) == key}
            own = [s for s in getattr(model, "SHOTS", []) if s.get("site", key) == key]
            sites[key] = dict(matrix=[list(r) for r in m], turn=p["turn"], views=views, shots=own)
            for a, b, lens in [(v["at"], v["to"], v.get("lens", 35)) for v in views.values()] + [(k[1], k[2], k[3]) for s in own for k in s["keys"]]:
                low = a[2] < 6
                a, b = (m @ Vector(a)).to_2d(), (m @ Vector(b)).to_2d()
                if low:
                    eyes.append((a.x, a.y))
                    looks.append((a, b, lens))
                n = (b - a).normalized() if (b - a).length > 0.1 else Vector((1, 0))
                w = Vector((-n.y, n.x))
                side = 3 + 0.27 * (b - a).length
                sight.append(Polygon([a - n * 3 - w * 2.5, a - n * 3 + w * 2.5, b + w * side, b - w * side]))
            print("PLACED", key, int(filled.sum() * STEP ** 2), "m2 at", p["level"], sum(len(o.data.polygons) for o in objects), "faces", flush=True)
    for a, b, lens in moves.eyes(sites):
        if a[2] < 14 and X0 < a[0] < X1 and Y0 < a[1] < Y1:
            a, b = Vector(a).to_2d(), Vector(b).to_2d()
            eyes.append((a.x, a.y))
            looks.append((a, b, lens))
            n = (b - a).normalized() if (b - a).length > 0.1 else Vector((1, 0))
            w = Vector((-n.y, n.x))
            side = 3 + 0.27 * (b - a).length
            sight.append(Polygon([a - n * 3 - w * 2.5, a - n * 3 + w * 2.5, b + w * side, b - w * side]))
    field.kind["plot"] &= ~field.kind["bed"]
    field.settle()
    # The surveyed ground sinks out of sight under the finer grid.
    for o in hills:
        n = len(o.data.vertices)
        v = np.empty(n * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        r, t = np.array(o.matrix_world.to_3x3()), np.array(o.matrix_world.translation)
        w = v @ r.T + t
        w[prepared(front.buffer(34), w), 2] -= 6.0
        inside = (w[:, 0] > X0 + 22) & (w[:, 0] < X1 - 22) & (w[:, 1] > Y0 + 22) & (w[:, 1] < Y1 - 22)
        w[inside, 2] -= 4.0
        o.data.vertices.foreach_set("co", ((w - t) @ np.linalg.inv(r).T).astype(np.float32).ravel())
        o.data.update()
        skirt(o)
    earth = field.mesh(group, town_earth())
    ground = tree_of([earth])
    skirt(earth)
    garden = Garden(field, tree_of(hills), group, sight, eyes)
    plant_town(garden, trees)
    meadows(garden, ground, looks)
    harbour(group)
    light.setup(scene)
    evening(sites, group, posts)
    scene["sites"] = json.dumps(sites)
    return sites


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sites = build(a[1:] or ALL)
    File(a[0]).with_suffix(".sites.json").write_text(json.dumps(sites))
    File(a[0]).with_suffix(".shots.json").write_text(json.dumps(moves.table(sites)))
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(File(a[0]).resolve()), compress=False)
    print("SAVED", len(bpy.data.objects), "objects")
