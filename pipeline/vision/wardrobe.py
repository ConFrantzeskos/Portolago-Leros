"""What people wore, left where they left it: sailors' jumpers and caps, greatcoats, school smocks, hats, washing on a line.

blender -b -P wardrobe.py -- wardrobe.blend      cut and drape everything, and save it as one library
dress(library, sites, group)                     hang it in the town

Nobody stands in the pictures, because a figure would freeze between the key renders. Their clothes can hang still.
Each garment is cut flat from a pattern, sewn along its seams and let fall from a peg under its own weight, so the
folds are those of cloth. Every garment and hat is inferred from the general dress of the 1930s and not from a photograph
of Portolago: the sailor's blue collar with two white bands and a star in each corner, the black cap ribbon, and the
black smock with a white collar and a blue bow that Italian schoolchildren wore.
"""

import subprocess
import sys
from math import cos, hypot, pi, radians, sin
from pathlib import Path

import bpy
import bmesh      # only there once bpy is
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials as M


# ---------------------------------------------------------------- cloth

def fabric(name, hexa, rough=0.92, sheen=0.25, fade=0.10, stripes=None, thread=900, lines=None):
    """Woven cloth. stripes = (colour, pitch, share). lines = (colour, left, right, foot, [distances], width) draws bands inside an edge."""
    full = "Wardrobe • " + name
    if full in bpy.data.materials:
        return bpy.data.materials[full]
    t = M.Tree(full)
    uv = t.add("ShaderNodeUVMap", uv_map="UVMap")
    at = t.place()
    wear = t.noise(at, 5.0, 5, 0.6)
    base = M.srgb(hexa)
    c = t.mix(M.shade(base, 1 - fade), M.shade(base, 1 + fade), t.ramp(wear.outputs[0], 0.3, 0.7))
    xy = t.add("ShaderNodeSeparateXYZ")
    t.link(uv, xy.inputs[0])

    def maths(kind, a, b=None):
        n = t.add("ShaderNodeMath", operation=kind)
        for v, s in zip((a, b), n.inputs):
            if v is None:
                continue
            if hasattr(v, "is_output"):
                t.links.new(v, s)
            else:
                s.default_value = v
        return n.outputs[0]

    if stripes:
        colour, pitch, share = stripes
        k = maths("LESS_THAN", maths("FRACT", maths("DIVIDE", maths("ADD", xy.outputs[0], 10.0), pitch)), share)
        c = t.mix(c, M.srgb(colour), k)
    if lines:
        colour, left, right, foot, where, wide = lines
        edge = maths("MINIMUM", maths("MINIMUM", maths("SUBTRACT", xy.outputs[0], left), maths("SUBTRACT", right, xy.outputs[0])), maths("SUBTRACT", xy.outputs[1], foot))
        for d in where:
            c = t.mix(c, M.srgb(colour), maths("LESS_THAN", maths("ABSOLUTE", maths("SUBTRACT", edge, d)), wide / 2))
    s = t.shader(None, rough)
    s.inputs["Sheen Weight"].default_value, s.inputs["Sheen Roughness"].default_value = sheen, 0.5
    t.links.new(c, s.inputs["Base Color"])
    grain = t.noise(at, thread, 2, 0.5)
    t.link(t.bump(grain.outputs[0], 0.25, 0.0008), s.inputs["Normal"])
    return t.mat


def flip(p):
    return [(-x, z) for x, z in reversed(p)]


def both(half):
    """A whole outline from its right half, read from the top of the middle to the bottom of the middle."""
    return Polygon(half + flip(half)).buffer(0)


def mesh_of(outline, h, marks=()):
    """Fill an outline with even triangles whose edges follow the outline and every mark drawn on it."""
    pts, edges = [], []

    def loop(ring, closed=True):
        n = max(3, round(ring.length / h))
        q = [ring.interpolate(k / n, normalized=True).coords[0] for k in range(n)]
        # Keep true corners.
        for c in list(ring.coords)[:-1]:
            k = min(range(len(q)), key=lambda i: hypot(q[i][0] - c[0], q[i][1] - c[1]))
            q[k] = c[:2]
        m = len(pts)
        pts.extend(q)
        edges.extend((m + i, m + (i + 1) % len(q)) for i in range(len(q)))

    loop(outline.exterior)
    for m in marks:
        loop(m.exterior)
    lines = unary_union([outline.exterior] + [m.exterior for m in marks])
    x0, y0, x1, y1 = outline.bounds
    inside, j = prep(outline.buffer(-0.45 * h)), 0
    y = y0
    while y < y1:
        x = x0 + (h / 2 if j % 2 else 0)
        while x < x1:
            p = Point(x, y)
            if inside.contains(p) and lines.distance(p) > 0.5 * h:
                pts.append((x, y))
            x += h
        y += h * 0.866
        j += 1
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 1, 1e-5)
    v = np.array([p[:] for p in v])
    ok = prep(outline.buffer(1e-4))
    f = [q for q in f if ok.contains(Point(*v[list(q)].mean(0)))]
    return v, np.array(f)


class Cloth:
    """Flat pattern pieces, sewn, hung and let fall."""

    def __init__(self, name, outline, h=0.018, marks=(), open_at=None, layers=2, gap=0.030):
        self.name, self.outline, self.h = name, outline, h
        self.flat, self.tri = mesh_of(outline, h, marks)
        n = len(self.flat)
        rim = np.array([outline.exterior.distance(Point(*p)) for p in self.flat])
        self.layers = layers
        full = gap * np.sqrt(np.clip(rim / 0.10, 0, 1))
        if layers == 1:
            self.v = np.stack([self.flat[:, 0], np.zeros(n) - 0.02, self.flat[:, 1]], 1)
            self.f, self.uv = self.tri.copy(), self.flat.copy()
            self.front = np.ones(len(self.f), bool)
            self.back_of = np.arange(n)
            return
        sewn = (rim < 1e-4) & ~np.array([bool(open_at and open_at(*p)) for p in self.flat])
        a = np.stack([self.flat[:, 0], -0.030 - full, self.flat[:, 1]], 1)
        b = np.stack([self.flat[:, 0], np.full(n, -0.018), self.flat[:, 1]], 1)
        a[sewn, 1] = b[sewn, 1] = -0.022
        # The two sheets share the points of a closed seam.
        index = np.where(sewn, np.arange(n), n + np.arange(n))
        keep = np.concatenate([np.ones(n, bool), ~sewn])
        new = np.cumsum(keep) - 1
        self.v = np.concatenate([a, b])[keep]
        self.uv = np.concatenate([self.flat, self.flat])[keep]
        back = new[index]
        self.f = np.concatenate([self.tri, back[self.tri][:, ::-1]])
        self.front = np.arange(len(self.f)) < len(self.tri)
        self.back_of = back

    def fall(self, pins, frames=110, weight=0.25, stiff=15.0, bend=0.6, wind=0.0, wall=True, draw=None, seed=1):
        """Pin the points near each place in pins (on the back sheet), then let gravity work."""
        scene = bpy.context.scene
        for o in list(scene.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v.tolist(), [], self.f.tolist())
        o = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(o)
        g = o.vertex_groups.new(name="pin")
        held = set()
        for x, z, r in pins:
            d = np.hypot(self.flat[:, 0] - x, self.flat[:, 1] - z)
            near = np.where(d < max(r, d.min() + 1e-6))[0]
            held |= set(self.back_of[near].tolist())
        g.add(sorted(held), 1.0, "ADD")
        if draw:
            # Pinned points may start gathered together, as when a strap goes over one hook.
            for i in held:
                me.vertices[i].co.x *= draw
        c = o.modifiers.new("cloth", "CLOTH")
        s = c.settings
        s.quality, s.mass, s.air_damping = 9, weight, 1.2
        s.tension_stiffness = s.compression_stiffness = stiff
        s.shear_stiffness, s.bending_stiffness = stiff * 0.5, bend
        s.tension_damping = s.compression_damping = s.shear_damping = 8
        s.bending_damping = 0.6
        s.vertex_group_mass = "pin"
        k = c.collision_settings
        k.use_self_collision, k.self_distance_min, k.self_friction = True, 0.004, 6
        k.collision_quality, k.distance_min, k.friction = 4, 0.004, 8
        if wall:
            w = bpy.data.meshes.new("wall")
            if wall is True:
                w.from_pydata([(-2, 0, -3), (2, 0, -3), (2, 0, 1), (-2, 0, 1)], [], [(0, 1, 2, 3)])
            else:
                w.from_pydata([(-3, -wall, 0), (3, -wall, 0), (3, wall, 0), (-3, wall, 0), (-3, -wall, -3), (3, -wall, -3), (3, wall, -3), (-3, wall, -3)], [], [(0, 1, 2, 3), (4, 5, 1, 0), (6, 7, 3, 2)])
            q = bpy.data.objects.new("wall", w)
            scene.collection.objects.link(q)
            q.modifiers.new("hit", "COLLISION")
            q.collision.thickness_outer = 0.004
        if wind:
            bpy.ops.object.effector_add(type="WIND", location=(0, 2, -0.5), rotation=(radians(90), 0, radians(12)))
            e = bpy.context.object
            e.field.strength, e.field.noise, e.field.seed, e.field.flow = wind, 2.5, seed, 0.6
        c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
        for f in range(1, frames + 1):
            scene.frame_set(f)
        me2 = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        self.p = np.array([v.co[:] for v in me2.vertices])
        moved = np.linalg.norm(self.p - self.v, axis=1)
        print("DRAPED", self.name, len(self.v), "points", "span", np.round(np.ptp(self.p, axis=0), 2).tolist(), "moved", round(float(moved.max()), 2), flush=True)
        return self

    def part(self, shape=None, look=None, lift=0.0, sheet=True, less=()):
        """Faces of the front (or back) sheet whose place on the pattern lies in a shape, raised by lift."""
        keep = (self.front == sheet) if shape is not None or less else np.ones(len(self.f), bool)
        mid = self.uv[self.f].mean(1)
        if shape is not None:
            p = prep(shape)
            keep &= np.array([p.contains(Point(*m)) for m in mid])
        return dict(faces=self.f[keep], look=look, lift=lift)

    def normals(self):
        a = np.cross(self.p[self.f[:, 1]] - self.p[self.f[:, 0]], self.p[self.f[:, 2]] - self.p[self.f[:, 0]])
        n = np.zeros_like(self.p)
        for k in range(3):
            np.add.at(n, self.f[:, k], a)
        return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)

    def mesh(self, parts, smooth=1, thick=0.0014):
        """Join the parts into one mesh, smoothed once and given the thickness of cloth."""
        n, v, f, uv, mat, looks = self.normals(), [], [], [], [], []
        for q in parts:
            used, inv = np.unique(q["faces"], return_inverse=True)
            m = sum(map(len, v))
            v.append(self.p[used] + n[used] * q["lift"])
            uv.append(self.uv[used])
            f.append(inv.reshape(-1, 3) + m)
            if q["look"] not in looks:
                looks.append(q["look"])
            mat += [looks.index(q["look"])] * len(q["faces"])
        v, f, uv = np.concatenate(v), np.concatenate(f), np.concatenate(uv)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(v.tolist(), [], f.tolist())
        lay = me.uv_layers.new(name="UVMap")
        lay.data.foreach_set("uv", uv[f.ravel()].ravel())
        for k in looks:
            me.materials.append(k)
        me.polygons.foreach_set("material_index", mat)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        if smooth:
            s = o.modifiers.new("smooth", "SUBSURF")
            s.levels = s.render_levels = smooth
        t = o.modifiers.new("thick", "SOLIDIFY")
        t.thickness, t.offset = thick, 0.0
        bpy.context.view_layer.update()
        out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        out.name = self.name
        bpy.data.objects.remove(o, do_unlink=True)
        return out

    def at(self, x, z):
        """Where a point of the pattern has gone on the front sheet: place and direction outwards."""
        k = int(np.argmin(np.hypot(self.flat[:, 0] - x, self.flat[:, 1] - z)))
        return self.p[k], self.normals()[k]


def sleeve(shoulder, long, wide, down, armpit):
    """Points of a sleeve from the shoulder to the armpit, falling at an angle below the horizontal."""
    a = radians(down)
    end = (shoulder[0] + long * cos(a), shoulder[1] - long * sin(a))
    return [shoulder, end, (end[0] - wide * sin(a), end[1] - wide * cos(a)), armpit]


def star(x, z, r):
    return Polygon([(x + (r if k % 2 == 0 else 0.42 * r) * sin(k * pi / 5), z + (r if k % 2 == 0 else 0.42 * r) * cos(k * pi / 5)) for k in range(10)])


# ---------------------------------------------------------------- garments

def jumper(name, cloth, seed=1):
    """A sailor's jumper, its square collar outwards."""
    half = [(0, -0.015), (0.06, -0.008), (0.10, 0.012), *sleeve((0.245, -0.045), 0.56, 0.125, 58, (0.265, -0.25)), (0.275, -0.67), (0, -0.67)]
    o = both(half)
    a = radians(58)
    cuff = lambda x, z: (abs(x) - 0.245) * cos(a) - (z + 0.045) * sin(a) > 0.555
    collar = Polygon([(-0.105, 0.0), (0.105, 0.0), (0.185, -0.045), (0.185, -0.275), (-0.185, -0.275), (-0.185, -0.045)]).intersection(o.buffer(-0.002))
    c = Cloth(name, o, 0.018, [collar], lambda x, z: z < -0.669 or cuff(x, z) or (abs(x) < 0.10 and z > -0.02))
    c.fall([(0, -0.012, 0.022)], weight=0.32, stiff=18, bend=1.2, seed=seed)
    blue = fabric("Sailor collar", "466892", 0.85, 0.1, 0.06, lines=("eeeae0", -0.185, 0.185, -0.275, (0.014, 0.030), 0.007))
    white = fabric("White braid", "f1ede2", 0.85, 0.1, 0.03)
    return c.mesh([c.part(look=cloth), c.part(collar, blue, 0.0050), *(c.part(star(k * 0.140, -0.232, 0.013), white, 0.0062) for k in (-1, 1))])


def greatcoat(name, cloth, lining):
    """A heavy double-breasted coat, buttons outwards."""
    half = [(0, -0.01), (0.07, 0.0), (0.095, 0.03), *sleeve((0.25, -0.035), 0.60, 0.165, 66, (0.285, -0.29)), (0.375, -1.12), (0, -1.12)]
    o = both(half)
    a = radians(66)
    cuff = lambda x, z: (abs(x) - 0.25) * cos(a) - (z + 0.035) * sin(a) > 0.595
    lapel = Polygon([(0.0, -0.36), (0.02, -0.34), (0.185, -0.135), (0.13, -0.105), (0.155, -0.075), (0.10, 0.02), (0.05, -0.03)])
    flaps = [lapel.intersection(o.buffer(-0.002)), Polygon(flip(list(lapel.exterior.coords)[:-1])).intersection(o.buffer(-0.002))]
    c = Cloth(name, o, 0.022, flaps, lambda x, z: z < -1.119 or cuff(x, z) or (abs(x) < 0.09 and z > -0.02))
    c.fall([(0, -0.008, 0.026)], frames=100, weight=0.55, stiff=25, bend=5.0)
    me = c.mesh([c.part(look=cloth), *(c.part(q, cloth, 0.009) for q in flaps)], thick=0.003)
    k = life().Kit()
    gold = life().metal("Uniform buttons", "c9a65a", 0.28)
    for z in (-0.42, -0.55, -0.68):
        for x in (-0.075, 0.075):
            p, n = c.at(x, z)
            k.turned([(0, 0.006), (0.006, 0.0055), (0.010, 0.003), (0.011, 0.0), (0.010, -0.002)], gold, p + n * 0.003, n, 16)
    return join(name, [me, k.mesh("buttons")])


def smock(name, cloth, bow=True, seed=1):
    """A child's black smock with a white collar and a blue bow."""
    half = [(0, -0.055), (0.035, -0.045), (0.062, -0.02), (0.075, 0.008), *sleeve((0.180, -0.030), 0.40, 0.105, 60, (0.195, -0.19)), (0.285, -0.70), (0, -0.70)]
    o = both(half)
    a = radians(60)
    cuff = lambda x, z: (abs(x) - 0.18) * cos(a) - (z + 0.03) * sin(a) > 0.395
    flap = Polygon([(0.002, -0.058), (0.035, -0.046), (0.062, -0.02), (0.075, 0.006), (0.140, -0.014), (0.142, -0.055), (0.120, -0.092), (0.080, -0.118), (0.040, -0.122), (0.010, -0.105)])
    flaps = [q.intersection(o.buffer(-0.001)) for q in (flap, Polygon(flip(list(flap.exterior.coords)[:-1])))]
    ribbons = [Polygon([(k * 0.004, -0.128), (k * 0.024, -0.128), (k * 0.050, -0.30), (k * 0.026, -0.315)]) for k in (1, -1)]
    c = Cloth(name, o, 0.014, [*flaps, *ribbons], lambda x, z: z < -0.699 or cuff(x, z) or (abs(x) < 0.074 and z > -0.06))
    c.fall([(0, -0.052, 0.018)], weight=0.20, stiff=12, bend=0.35, seed=seed)
    white, blue = fabric("Smock collar", "f0ece1", 0.8, 0.1, 0.03), fabric("Smock ribbon", "4a78b0", 0.45, 0.5, 0.08)
    parts = [c.part(look=cloth), *(c.part(q, white, 0.0040) for q in flaps)]
    if not bow:
        return c.mesh(parts, thick=0.0012)
    me = c.mesh(parts + [c.part(q, blue, 0.0050) for q in ribbons], thick=0.0012)
    # The bow itself: two flat loops and a knot, sitting where the collar meets.
    p, n = c.at(0, -0.112)
    side = np.cross(n, (0, 0, 1))
    side /= np.linalg.norm(side)
    up, k = np.cross(side, n), life().Kit()
    where = lambda x, y, z: p + side * x + n * (y + 0.012) + up * z
    t = np.linspace(0, 1, 17)
    for s in (-1, 1):
        half_ = lambda u: 0.007 + 0.011 * sin(pi * min(1.0, 1.35 * u)) ** 0.8 if u < 0.74 else 0.018 * (1 - ((u - 0.74) / 0.26) ** 3) ** 0.5
        k.grid([[where(s * 0.052 * u, 0.010 * sin(pi * u) + 0.0025 * cos(3 * w), w * max(0.002, half_(u)) - 0.010 * u * u) for w in np.linspace(-1, 1, 9)] for u in t], blue)
        k.grid([[where(s * 0.052 * u, 0.001 - 0.002 * u, w * max(0.002, half_(u)) - 0.010 * u * u) for w in np.linspace(-1, 1, 9)] for u in t], blue)
    k.turned([(0.0, 0.009), (0.005, 0.008), (0.009, 0.004), (0.0095, 0.0), (0.008, -0.006), (0, -0.008)], blue, where(0, 0.004, 0), n, 16)
    return join(name, [me, k.mesh("bow")])


def shirt(name, cloth, seed=1, wind=60):
    """A shirt pegged upside down by its tail."""
    half = [(0, -0.02), (0.05, -0.01), (0.085, 0.012), *sleeve((0.23, -0.045), 0.56, 0.13, 58, (0.26, -0.25)), (0.265, -0.76), (0.20, -0.80), (0, -0.82)]
    turned = Polygon([(x, -0.82 - z) for x, z in both(half).exterior.coords]).buffer(0)
    a = radians(58)
    cuff = lambda x, z: (abs(x) - 0.23) * cos(a) - (-0.82 - z + 0.045) * sin(a) > 0.555
    c = Cloth(name, turned, 0.019, (), lambda x, z: z > -0.061 or cuff(x, z) or (abs(x) < 0.085 and z < -0.79))
    c.fall([(-0.24, -0.05, 0.02), (0.24, -0.05, 0.02)], weight=0.18, stiff=12, bend=0.3, wind=wind, wall=False, draw=0.94, seed=seed)
    return c.mesh([c.part(look=cloth)], thick=0.0010)


def sheet(name, cloth, wide=1.7, drop=1.05, seed=1, wind=60, pegs=4, tight=0.93, wave=0.30):
    """A bed sheet folded over the line: two leaves that share the fold."""
    o = box(-wide / 2, -drop, wide / 2, 0)
    c = Cloth(name, o, 0.030, (), lambda x, z: z < -1e-4, gap=0.02)
    x, out = gathered(c.uv[:, 0], tight, wave, seed)
    c.v[:, 0] = x
    c.v[:, 1] -= out * np.clip(-c.uv[:, 1] / 0.35, 0.10, 1)
    c.fall([(q, 0, 0.022) for q in np.linspace(-wide / 2 + 0.02, wide / 2 - 0.02, pegs * 4)], frames=80, weight=0.22, stiff=14, bend=0.35, wind=wind, wall=False, seed=seed)
    return c.mesh([c.part(look=cloth)], thick=0.0008)


def gathered(x, tight, wave, seed):
    """Cloth gathered along x into uneven folds: where each point goes, and how far its fold stands out."""
    r = np.random.default_rng(seed)
    bend = x + 0.35 * wave * np.sin(2 * pi * x / (2.7 * wave) + r.uniform(0, 6)) + 0.2 * wave * np.sin(2 * pi * x / (4.3 * wave) + r.uniform(0, 6))
    high = wave / pi * np.sqrt(1 / tight - 1)
    size = 0.75 + 0.35 * np.sin(2 * pi * x / (5.1 * wave) + r.uniform(0, 6))
    return tight * x, high * size * (1 + np.sin(2 * pi * bend / wave))


def over(name, cloth, wide, outer, inner, thick=0.14, seed=1, tight=0.86, wave=0.24, skew=0.05):
    """Bedding aired over a solid parapet. z = 0 is the top of the parapet, and the street is towards -y."""
    c = Cloth(name, box(-wide / 2, -outer, wide / 2, thick + inner), 0.026, (), layers=1)
    z, d = c.flat[:, 1], thick / 2 + 0.008
    x, out = gathered(c.flat[:, 0], tight, wave, seed)
    # Little stands up along the top, where the weight pulls the cloth flat.
    over_ = np.clip((np.abs(z - thick / 2) - thick / 2) / 0.18, 0, 1)
    out = out * (0.25 + 0.75 * over_)
    c.v[:, 0] = x + skew * z
    c.v[:, 1] = np.where(z < 0, -d - out, np.where(z > thick, d + out, -d + 2 * d * z / thick))
    c.v[:, 2] = np.where(z < 0, z, np.where(z > thick, thick - z, 0)) + 0.008 + np.where((z >= 0) & (z <= thick), out, 0)
    c.fall([(q, thick / 2, 0.02) for q in np.linspace(-wide / 2 + 0.03, wide / 2 - 0.03, int(wide / 0.05))], frames=70, weight=0.30, stiff=14, bend=0.8, wall=thick / 2, seed=seed)
    return c.mesh([c.part(look=cloth)], thick=0.0025)


def apron(name, cloth):
    """A kitchen apron on one hook, held by its neck strap."""
    half = [(0, -0.13), (0.125, -0.13), (0.135, -0.36), (0.36, -0.42), (0.37, -1.00), (0, -1.00)]
    c = Cloth(name, both(half), 0.018, (), layers=1)
    c.fall([(-0.115, -0.135, 0.018), (0.115, -0.135, 0.018)], weight=0.2, stiff=12, bend=0.3, draw=0.42)
    me = c.mesh([c.part(look=cloth)], thick=0.0012)
    k = life().Kit()
    for s in (-1, 1):
        p, _ = c.at(s * 0.115, -0.135)
        k.tube([p, (p + np.array([0, -0.03, 0.0])) / 2 + np.array([s * 0.01, -0.012, 0]), (0.0, -0.045, 0.0)], 0.008, cloth, 6, flat=0.2)
    return join(name, [me, k.mesh("strap")])


# ---------------------------------------------------------------- hats and stands

def life():
    import life as L
    return L


def join(name, meshes):
    out = bpy.data.meshes.new(name)
    b, looks = bmesh.new(), []
    b.loops.layers.uv.new("UVMap")
    for m in meshes:
        n = len(b.faces)
        b.from_mesh(m)
        b.faces.ensure_lookup_table()
        for f in b.faces[n:]:
            q = m.materials[f.material_index]
            if q not in looks:
                looks.append(q)
            f.material_index = looks.index(q)
            f.smooth = True
    b.to_mesh(out)
    b.free()
    for q in looks:
        out.materials.append(q)
    return out


def lettering(text, r, size, depth, look):
    """Letters wrapped round a cylinder of radius r, centred on -y, standing on z = 0."""
    c = bpy.data.curves.new("letters", "FONT")
    c.body, c.size, c.align_x, c.extrude, c.space_character = text, size, "CENTER", depth, 1.12
    o = bpy.data.objects.new("letters", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o, do_unlink=True)
    for v in m.vertices:
        a, q = v.co.x / r, r + v.co.z
        v.co = Vector((q * sin(a), -q * cos(a), v.co.y))
    m.materials.clear()
    m.materials.append(look)
    return m


def cap(name, white=True):
    """A sailor's round cap: a flat crown wider than its band, and a black ribbon lettered in gold. It stands on z = 0."""
    L = life()
    top = fabric("Cap cover white" if white else "Cap cloth blue", "f0ece2" if white else "1d2433", 0.9, 0.15, 0.04)
    black, gold = fabric("Cap ribbon", "121215", 0.5, 0.2, 0.03), L.metal("Gilt thread", "c7a24e", 0.45)
    k = L.Kit()
    k.turned([(0.084, 0.0), (0.090, 0.0), (0.0905, 0.002), (0.0905, 0.034), (0.0895, 0.0355)], black, n=64)
    k.turned([(0.088, 0.034), (0.092, 0.037), (0.108, 0.046), (0.126, 0.058), (0.1325, 0.066), (0.1330, 0.070), (0.129, 0.0735), (0.110, 0.0745), (0.06, 0.071), (0.0, 0.068)], top, n=64)
    k.turned([(0.084, 0.0), (0.083, 0.03), (0.0, 0.034)], black, n=32)
    # The two tails of the ribbon.
    for s in (-1, 1):
        w = np.array([[(s * (0.004 + 0.012 * i) + s * 0.013 * j, 0.0905 + 0.004 * sin(i * 1.4) + 0.002 * j, 0.030 - 0.030 * i) for j in range(2)] for i in range(2)])
        k.grid(w, black)
    return join(name, [k.mesh(name), lettering("REGIA MARINA", 0.0909, 0.019, 0.0002, gold)])


def officer(name="Officer's cap"):
    """A naval peaked cap with its white summer cover: washed cotton drawn over a wire ring, a ribbed black band, a chin strap on two buttons, a bound leather peak.

    The badge is laurel, anchor and crown, as dealers describe an officer's. What a petty officer wore we have not found, so in his flat the cap lies with its front turned away.
    """
    L = life()
    top, black = fabric("Cap cover white", "ece7da", 0.93, 0.20, 0.04), fabric("Cap band", "141416", 0.6, 0.3, 0.03)
    gold, peak = L.metal("Gilt thread", "b0904c", 0.45), fabric("Peak leather", "0b0b0c", 0.32, 0.0, 0.05)
    hide, sweat = fabric("Peak underside", "1d2620", 0.55, 0.0, 0.05), fabric("Cap sweatband", "6b4a2e", 0.6, 0.0, 0.08)
    r = np.random.default_rng(11)
    k = L.Kit()
    n = 420
    t = np.arange(n) * 2 * pi / n
    front = np.cos(t + pi / 2)                                          # 1 at the peak, -1 at the back
    waves = lambda lo, hi, m: sum(np.cos(int(f) * t + q) * w for f, q, w in zip(r.integers(lo, hi, m), r.uniform(0, 6.28, m), r.uniform(0.4, 1.0, m))) / m
    pulls, soft, ease = waves(17, 46, 9), waves(3, 9, 5), waves(9, 30, 7)
    seam = sum(np.exp(-((np.angle(np.exp(1j * (t - a)))) / 0.013) ** 2) for a in (radians(-90), radians(90), radians(2), radians(178)))
    R = 0.1335 + 0.0040 * front + 0.0009 * soft
    H = 0.0640 + 0.0135 * front + 0.0060 * np.clip(front, 0, 1) ** 2 + 0.0011 * soft
    ring = lambda rad, z: np.column_stack([rad * np.cos(t), 1.06 * rad * np.sin(t), z])
    rows = []
    for u in np.linspace(0, 1, 20):                                      # the four quarters, from the band out to the ring
        bell = sin(pi * u)
        rad = 0.0940 + (R - 0.0945) * u ** 1.25 + bell * (0.0021 * pulls * (1 - 0.35 * front) - 0.0011 * seam)
        rows.append(ring(rad, 0.0395 + (H - 0.0045 - 0.0395) * u ** 0.92 + 0.0010 * bell * soft))
    for q in np.linspace(-0.9, pi / 2 + 0.25, 9):                        # round the wire
        rows.append(ring(R + 0.0032 * cos(q) - 0.0004 * seam, H - 0.0016 + 0.0032 * sin(q)))
    rows.append(ring(R - 0.0030, H + 0.0008))                            # the seam of the round top, a shade lower than the edge
    level = lambda x, y: 0.0640 - 0.0135 * y / 0.139 + 0.0060 * np.clip(-y / 0.139, 0, 1) ** 2
    folds = [(0.35, 0.030, 0.00055, -0.050), (1.75, -0.045, 0.00045, 0.040), (2.55, 0.062, 0.00038, 0.010), (1.05, -0.078, 0.00040, -0.020)]           # way, distance from the middle, height, where it is strongest
    for u in np.concatenate([np.linspace(0.972, 0.925, 12), np.linspace(0.91, 0.02, 70)]):      # the round top: flat cloth, sagging a little, drawn at its edge
        rad = R * u
        x, y = rad * np.cos(t), 1.06 * rad * np.sin(t)
        z = level(x, y) + (0.0011 * soft + 0.0009 * ease * u ** 5) * u ** 3 - 0.0052 * (1 - u ** 2) + 0.0011 * np.sin(41 * x + 0.6) * np.sin(33 * y + 1.1) * (1 - u ** 4)
        z = z - 0.0007 * np.exp(-((u - 0.949) / 0.0060) ** 2) + 0.0004 * np.exp(-((u - 0.966) / 0.0060) ** 2)                  # the seam that joins top and quarters, and the welt beside it
        for q, d, w, mid in folds:                                            # creases of a cover that has been washed, folded and put on again
            along = y * cos(q) - x * sin(q)
            z = z + w * np.exp(-((x * cos(q) + y * sin(q) - d + 0.005 * np.sin(19 * along + 9 * q)) / 0.0062) ** 2 - ((along - mid) / 0.055) ** 2)
        rows.append(np.column_stack([x, y, z]))
    k.grid(rows, top, True)
    last = rows[-1]
    k.add([tuple(v) for v in last] + [tuple(last.mean(0))], [(i, (i + 1) % n, n) for i in range(n)], top)
    ribs = [(0.0918, 0.0)] + [(0.0934 + 0.00045 * (i % 2), 0.0016 + i * 0.00125) for i in range(31)] + [(0.0925, 0.0408)]
    k.grid([ring(np.full(n, a), np.full(n, z)) for a, z in ribs], black, True)
    k.grid([ring(np.full(n, a), np.full(n, z)) for a, z in ((0.0918, 0.0), (0.0902, 0.0006), (0.0900, 0.036))], sweat, True)
    arc = np.linspace(radians(-156), radians(-24), 60)
    bow = lambda a: max(0.0, sin((a + radians(156)) / radians(132) * pi)) ** 0.62
    out = lambda a, u: 0.0925 + 0.0500 * u * bow(a)
    drop = lambda a, u, up: 0.0050 - 0.0270 * u ** 1.25 * (0.55 + 0.45 * bow(a)) - 0.0050 * u * sin(a) ** 6 + up
    leaf = lambda us, up: [[(out(a, u) * cos(a), 1.06 * out(a, u) * sin(a), drop(a, u, up)) for a in arc] for u in us]
    k.grid(leaf(np.linspace(0, 1, 12), 0.0011), peak)
    k.grid(leaf(np.linspace(1, 0, 12), -0.0011), hide)
    edge = [(out(a, 1.0) * cos(a), 1.06 * out(a, 1.0) * sin(a), drop(a, 1.0, 0.0)) for a in arc]
    k.tube(edge, 0.0021, peak, 10)
    strap = np.linspace(radians(-171), radians(-9), 90)
    lies = lambda a: 0.0105 + 0.0030 * np.cos(2 * (a + pi / 2)) + 0.0012 * np.sin(5 * a)
    k.grid([[((0.0957 + d) * cos(a), 1.06 * (0.0957 + d) * sin(a), lies(a) + h) for a in strap] for d, h in ((-0.0008, -0.0062), (0.0008, -0.0060), (0.0012, -0.003), (0.0013, 0), (0.0012, 0.003), (0.0008, 0.0060), (-0.0008, 0.0062))], peak)
    for a in (radians(-171), radians(-9)):
        d = (cos(a), 1.06 * sin(a), 0.0)
        k.turned([(0.0062, 0.0), (0.0064, 0.0008), (0.0058, 0.0016), (0.0050, 0.0021), (0.0025, 0.0031), (0, 0.0034)], gold, (0.0962 * d[0], 0.0962 * d[1], float(lies(a))), d, 28)
    badge(k, gold, -1.06 * 0.0950, 0.0290)
    # Put down, a cap rests on the edge of its peak and the back of its band.
    m = k.mesh(name)
    m.transform(Matrix.Rotation(-radians(7.0), 4, "X"))
    m.transform(Matrix.Translation((0, 0, -min(v.co.z for v in m.vertices))))
    return m


def badge(k, gold, y, z):
    """Laurel, anchor and crown in padded gilt thread on the front of the band."""
    wide = 0.0011
    at = lambda x, h: (x, y - 0.0006 + 0.5 * x * x / 0.095, z + h)
    for s in (-1, 1):
        stem = [at(s * 0.0155 * sin(q), -0.0125 * cos(q) - 0.002) for q in np.linspace(0.05, 2.35, 16)]
        k.tube(stem, 0.0006, gold, 6)
        for i, q in enumerate(np.linspace(0.25, 2.25, 9)):
            for side in (-1, 1):
                x0, h0 = s * 0.0155 * sin(q), -0.0125 * cos(q) - 0.002
                turn = q + side * 0.62
                tip = (x0 + s * 0.0062 * cos(turn), h0 + 0.0062 * sin(turn))
                k.tube([at(x0 + (tip[0] - x0) * u, h0 + (tip[1] - h0) * u) for u in (0, 0.25, 0.5, 0.75, 1)], [0.0004, 0.0011, 0.0013, 0.0009, 0.0002], gold, 7)
    k.tube([at(0, -0.0085), at(0, 0.0060)], wide, gold, 8)
    k.tube([at(-0.0042, 0.0032), at(0.0042, 0.0032)], 0.0009, gold, 8)
    k.tube([at(0.0072 * sin(q), 0.0008 - 0.0092 * cos(q)) for q in np.linspace(-1.15, 1.15, 15)], [0.0004] + [0.0011] * 13 + [0.0004], gold, 8)
    k.tube([at(0.0021 * cos(q), 0.0081 + 0.0021 * sin(q)) for q in np.linspace(0, 2 * pi, 15)[:-1]], 0.0006, gold, 6, True)
    k.tube([at(x, 0.0125) for x in np.linspace(-0.0062, 0.0062, 7)], 0.0011, gold, 8)
    for x in (-0.0056, -0.0028, 0, 0.0028, 0.0056):
        k.tube([at(x, 0.0130), at(x * 1.25, 0.0168 - 0.05 * abs(x)), at(x * 0.55, 0.0202 - 0.05 * abs(x)), at(0, 0.0212)], 0.0007, gold, 6)
    k.turned([(0.0001, 0.0), (0.0013, 0.0008), (0.0015, 0.0016), (0.0008, 0.0026), (0, 0.0028)], gold, at(0, 0.0210), (0, 0, 1), 10)


def straw(name="Straw hat"):
    """A stiff straw boater with a black ribbon."""
    L = life()
    k = L.Kit()
    t = M.Tree("Wardrobe • Straw")
    at = t.place()
    g = t.add("ShaderNodeSeparateXYZ")
    t.link(at, g.inputs[0])
    n = t.noise(at, 240, 3, 0.6)
    c = t.mix(M.srgb("c9a869"), M.srgb("e5cf98"), t.ramp(n.outputs[0], 0.35, 0.65))
    s = t.shader(None, 0.55)
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(n.outputs[0], 0.5, 0.002), s.inputs["Normal"])
    ribs = lambda a, b, m: [(r + 0.0, 0.0006 * (i % 2)) for i, r in enumerate(np.linspace(a, b, m))]
    k.turned([(0.090, 0.0)] + [(r, z) for r, z in ribs(0.092, 0.150, 24)] + [(0.1515, 0.002), (0.150, 0.004)] + [(r, z + 0.004) for r, z in ribs(0.149, 0.091, 24)], t.mat, n=72)
    k.turned([(0.090, 0.003), (0.0885, 0.085), (0.086, 0.088)] + [(r, 0.089 + 0.0006 * (i % 2)) for i, r in enumerate(np.linspace(0.085, 0.002, 30))], t.mat, n=72)
    k.turned([(0.0912, 0.005), (0.0920, 0.007), (0.0908, 0.045), (0.0900, 0.046)], fabric("Hat ribbon", "17171a", 0.4, 0.3, 0.04), n=72)
    return k.mesh(name)


def felt(name="Felt hat", hexa="6b665c"):
    """A soft felt hat, pinched at the front and dented along the crown."""
    L = life()
    wool, band = fabric("Hat felt", hexa, 0.95, 0.5, 0.08), fabric("Hat ribbon", "17171a", 0.4, 0.3, 0.04)
    k = L.Kit()
    n = 84
    t = np.arange(n) * 2 * pi / n

    def ring(r, z, brim=0.0, crown=0.0):
        out = []
        for a in t:
            x, y = 0.90 * r * cos(a), 1.10 * r * sin(a)
            up = brim * (0.020 * abs(cos(a)) ** 2 - 0.018 * max(0.0, -sin(a)) ** 2 + 0.010 * max(0.0, sin(a)))
            if crown:
                x *= 1 - 0.30 * crown * max(0.0, -sin(a)) ** 1.2       # the pinch
                up += -0.012 * crown * max(0.0, sin(a))
            out.append((x, y, z + up))
        return out
    rows = [ring(0.094, 0.0), ring(0.105, 0.0005, 0.1), ring(0.125, 0.002, 0.5), ring(0.147, 0.004, 1.0), ring(0.1480, 0.0055, 1.0), ring(0.147, 0.007, 1.0), ring(0.125, 0.005, 0.5), ring(0.105, 0.0035, 0.1), ring(0.0935, 0.004),
            ring(0.0925, 0.030), ring(0.090, 0.060, crown=0.35), ring(0.086, 0.088, crown=0.75), ring(0.080, 0.104, crown=1.0), ring(0.070, 0.112, crown=1.0), ring(0.055, 0.108, crown=1.0), ring(0.035, 0.092, crown=0.8), ring(0.0, 0.086)]
    k.grid(rows, wool, True)
    k.grid([ring(0.0945, 0.004), ring(0.0950, 0.006), ring(0.0940, 0.036), ring(0.0928, 0.037)], band, True)
    return k.mesh(name)


def stand(name="Hat stand"):
    """A bentwood hat stand, 1.95 m high: a turned post, four feet, two rings of curled hooks and a rail for umbrellas."""
    L = life()
    k, wood = L.Kit(), L.enamel("Bentwood", "3a2014", rough=0.22)
    curve = lambda p, m=22: L.spline(p, m)
    k.turned([(0.0, 0.10), (0.022, 0.10), (0.024, 0.14), (0.0185, 0.20), (0.0185, 1.80), (0.021, 1.82), (0.024, 1.86), (0.020, 1.90), (0.012, 1.935), (0.0, 1.945)], wood, n=20)
    turn = lambda p, a: [(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z) for x, y, z in p]
    for j in range(4):
        a = j * pi / 2 + 0.4
        k.tube(turn(curve([(0.016, 0, 0.62), (0.05, 0, 0.44), (0.10, 0, 0.26), (0.20, 0, 0.08), (0.27, 0, 0.012), (0.31, 0, 0.018)]), a), 0.013, wood, 10)
        k.tube(turn(curve([(0.018, 0, 1.52), (0.08, 0, 1.50), (0.155, 0, 1.56), (0.17, 0, 1.66), (0.12, 0, 1.73), (0.10, 0, 1.79), (0.145, 0, 1.86), (0.19, 0, 1.87)]), a), 0.011, wood, 10)
        k.tube(turn(curve([(0.018, 0, 1.40), (0.07, 0, 1.36), (0.12, 0, 1.40), (0.13, 0, 1.46)]), a + pi / 4), 0.010, wood, 10)
    ring = lambda r, z: [(r * cos(a), r * sin(a), z) for a in np.linspace(0, 2 * pi, 49)[:-1]]
    k.tube(ring(0.135, 0.70), 0.009, wood, 8, closed=True)
    for j in range(2):
        k.tube(turn([(-0.135, 0, 0.70), (0.135, 0, 0.70)], j * pi / 2 + 0.4), 0.007, wood, 8)
    return k.mesh(name)


def rail(name, count, step=0.24):
    """A board with pegs, for a school corridor. Its foot is z = 0 and the wall is y = 0."""
    L = life()
    k, wood, peg = L.Kit(), L.enamel("Peg board", "7b5a38", rough=0.4), L.metal("Brass hooks", "a88a4c", 0.35)
    w = count * step / 2 + 0.06
    k.box(-w, w, -0.022, 0.0, 0.0, 0.10, wood, 0.004)
    for j in range(count):
        x = (j - (count - 1) / 2) * step
        k.tube(L.spline([(x, -0.022, 0.05), (x, -0.045, 0.042), (x, -0.062, 0.05), (x, -0.066, 0.075)], 12), 0.0042, peg, 8)
        k.turned([(0.0, 0.004), (0.010, 0.003), (0.012, 0.0)], peg, (x, -0.022, 0.05), (0, -1, 0), 16)
        k.turned([(0, 0.006), (0.005, 0.004), (0.006, 0.0)], peg, (x, -0.066, 0.074), (0, 0, 1), 12)
    return k.mesh(name)


def hook(name="Door hook"):
    """One brass hook on a door. Its tip is at the origin of what hangs from it."""
    L = life()
    k, brass = L.Kit(), L.metal("Brass hooks", "a88a4c", 0.35)
    k.box(-0.010, 0.010, 0.012, 0.018, -0.03, 0.03, brass, 0.003)
    k.tube(L.spline([(0, 0.012, 0.0), (0, -0.015, -0.012), (0, -0.040, -0.006), (0, -0.045, 0.018)], 12), 0.004, brass, 8)
    return k.mesh(name)


def line(name, long, high=1.75, sag=0.06):
    """A washing line between two posts, with wooden pegs added where the washing hangs."""
    L = life()
    k, post, cord = L.Kit(), L.iron("Line post", "5d6a5e", 0.4), L.dull("Cotton cord", "cfc6b0")
    for x in (-long / 2, long / 2):
        k.tube([(x, 0, -0.3), (x, 0, high + 0.05)], 0.022, post, 12)
        k.tube([(x - 0.0, -0.14, high), (x, 0.14, high)], 0.012, post, 8)
    s = np.linspace(-1, 1, 41)
    k.tube([(x * long / 2, 0, high - sag * (1 - x * x)) for x in s], 0.0025, cord, 6)
    return k.mesh(name)


def pegs(name, places):
    k, wood = life().Kit(), life().dull("Peg wood", "b99a6b")
    for x, y, z in places:
        for s in (-1, 1):
            k.box(x - 0.005, x + 0.005, y + s * 0.006 - 0.004, y + s * 0.006 + 0.004, z - 0.045, z + 0.045, wood, 0.0015)
    return k.mesh(name)


# ---------------------------------------------------------------- table linen

def linen(name, hexa, line, wide):
    """Woven linen seen from close by: threads over and under, thicker here and thinner there, a hem with its row of stitches, and two woven lines inside it."""
    full = "Wardrobe • " + name
    if full in bpy.data.materials:
        return bpy.data.materials[full]
    t = M.Tree(full)
    uv, xy = t.add("ShaderNodeUVMap", uv_map="UVMap"), t.add("ShaderNodeSeparateXYZ")
    t.link(uv, xy.inputs[0])

    def maths(kind, *given):
        n = t.add("ShaderNodeMath", operation=kind)
        for v, q in zip(given, n.inputs):
            if hasattr(v, "is_output"):
                t.links.new(v, q)
            else:
                q.default_value = v
        return n.outputs[0]
    x, y = xy.outputs[0], xy.outputs[1]
    edge = maths("MINIMUM", maths("MINIMUM", x, maths("SUBTRACT", wide, x)), maths("MINIMUM", y, maths("SUBTRACT", wide, y)))
    slub = maths("MULTIPLY", t.noise(uv, 140.0, 2, 0.5).outputs[0], 0.00025)
    threads = maths("MULTIPLY", *(maths("SINE", maths("MULTIPLY", maths("ADD", c, slub), 2 * pi / 0.00124)) for c in (x, y)))
    lines = maths("MAXIMUM", maths("COMPARE", edge, 0.026, 0.0020), maths("COMPARE", edge, 0.0325, 0.0007))
    c = t.mix(M.srgb(hexa), M.srgb(line), maths("MULTIPLY", lines, 0.86))
    c = t.mix(t.mix(c, (0.80, 0.79, 0.77, 1), 1.0, "MULTIPLY"), c, maths("ADD", maths("MULTIPLY", threads, 0.5), 0.5))
    s = t.shader(None, 0.92)
    t.links.new(c, s.inputs["Base Color"])
    s.inputs["Sheen Weight"].default_value = 0.15
    high = maths("ADD", maths("MULTIPLY", threads, 0.0001), maths("MULTIPLY", maths("COMPARE", edge, 0.0095, 0.0004), -0.00025))
    b = t.add("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.55, 1.0
    t.links.new(high, b.inputs["Height"])
    t.links.new(b.outputs[0], s.inputs["Normal"])
    return t.mat


def turned_back(a, at, r):
    """How far along, and how high, a cloth lies that is folded back at a distance at, round a fold of radius r."""
    b = a - at
    q = np.clip(b, 0, pi * r) / r
    return np.where(b < 0, a, np.where(b < pi * r, at + r * np.sin(q), at - (b - pi * r))), np.where(b < 0, 0, r - r * np.cos(q)), np.cos(q), np.sin(q)


def napkin(name="Napkin", wide=0.40, n=61, frames=70, stiff=0.3, calm=3):
    """A linen napkin ironed, folded twice and laid down by hand. The cloth is folded on paper and let fall the last few millimetres, so that its four leaves settle on
    one another as they would. It lies on z = 0 about its middle."""
    u = np.linspace(0, wide, n)
    a, b = np.meshgrid(u, u, indexing="ij")
    r1, r2 = 0.0030, 0.0062
    x, z1, *_ = turned_back(a, 0.197, r1)                      # once across,
    y, z2, up, out = turned_back(b, 0.203, r2)                 # and once more the other way
    y, z = y + (z1 - r1) * out, z2 + (z1 - r1) * up + r1
    z = z + 0.003 + 0.0016 * np.sin(17 * x + 1.1) * np.sin(14 * y + 0.4) + 0.0010 * np.sin(29 * x - 11 * y)
    face = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    scene = bpy.context.scene
    for o in list(scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], face)
    o = bpy.data.objects.new(name, me)
    table = bpy.data.meshes.new("table")
    table.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    under = bpy.data.objects.new("table", table)
    for q in (o, under):
        scene.collection.objects.link(q)
    under.modifiers.new("hit", "COLLISION")
    under.collision.thickness_outer, under.collision.cloth_friction = 0.0006, 20
    c = o.modifiers.new("cloth", "CLOTH")
    s, k = c.settings, c.collision_settings
    s.quality, s.mass, s.air_damping = 14, 0.18, 1.0
    s.tension_stiffness = s.compression_stiffness = 12
    s.shear_stiffness, s.bending_stiffness, s.bending_damping = 5, stiff, 0.6          # ironed, and used since
    s.tension_damping = s.compression_damping = s.shear_damping = 6
    k.use_self_collision, k.self_distance_min, k.self_friction = True, 0.0011, 12
    k.collision_quality, k.distance_min, k.friction = 6, 0.0006, 14
    before, scene.render.fps = scene.render.fps, 48
    c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        scene.frame_set(f)
    fallen = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    p = np.array([v.co[:] for v in fallen.vertices])
    scene.render.fps = before
    print("LAID", name, "span", np.round(np.ptp(p, axis=0), 3).tolist(), flush=True)
    q = p.reshape(n, n, 3)                                      # the iron takes out what is smaller than a thumb
    for _ in range(calm):
        q[1:-1] += 0.25 * (q[2:] - 2 * q[1:-1] + q[:-2])
        q[:, 1:-1] += 0.25 * (q[:, 2:] - 2 * q[:, 1:-1] + q[:, :-2])
    p = q.reshape(-1, 3)
    p -= (*((p.max(0) + p.min(0)) / 2)[:2], p[:, 2].min() - 0.0003)
    o.modifiers.clear()
    me.vertices.foreach_set("co", p.ravel())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([a, b], -1).reshape(-1, 2)[np.array(face).ravel()].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(face))
    me.materials.append(linen("Table linen", "ece8dd", "3f5f8c", wide))
    m = o.modifiers.new("smooth", "SUBSURF")
    m.levels = m.render_levels = 1
    m = o.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = 0.00045, 0.0
    bpy.context.view_layer.update()
    made = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    made.name = name
    for q in (o, under):
        bpy.data.objects.remove(q, do_unlink=True)
    return made


# ---------------------------------------------------------------- the library

def make(only=()):
    """The named pieces. With no names given, the list of names."""
    navy, canvas, wool = fabric("Navy serge", "1f2738", 0.95, 0.35, 0.10), fabric("White canvas", "e9e3d3", 0.95, 0.1, 0.05), fabric("Greatcoat wool", "20242f", 0.98, 0.5, 0.10)
    black = fabric("Black sateen", "19191b", 0.75, 0.3, 0.14)
    todo = {
        "Jumper blue": lambda n: jumper(n, navy, 1), "Jumper white": lambda n: jumper(n, canvas, 2),
        "Greatcoat": lambda n: greatcoat(n, wool, wool),
        "Smock one": lambda n: smock(n, black, True, 1), "Smock two": lambda n: smock(n, black, True, 5),
        "Shirt striped": lambda n: shirt(n, fabric("Shirt stripe", "ece7da", 0.9, 0.1, 0.03, stripes=("6f8bb0", 0.016, 0.22)), 3, 70),
        "Shirt white": lambda n: shirt(n, fabric("Shirt white", "efebe0", 0.9, 0.1, 0.03), 7, 90),
        "Sheet": lambda n: sheet(n, fabric("Bed sheet", "efebe1", 0.9, 0.05, 0.03), seed=4, wind=70),
        "Towel": lambda n: sheet(n, fabric("Towel stripe", "e8e2d2", 0.95, 0.2, 0.04, stripes=("a4483c", 0.20, 0.10)), 0.55, 0.55, 9, 80, 2),
        "Sheet over": lambda n: over(n, fabric("Ticking", "e6e2d6", 0.92, 0.1, 0.03, stripes=("6d86a6", 0.055, 0.30)), 1.35, 0.92, 0.45, seed=3),
        "Blanket over": lambda n: over(n, fabric("Wool blanket", "86604a", 0.98, 0.6, 0.10, stripes=("cdbb93", 0.62, 0.10)), 1.30, 0.70, 0.40, seed=8, tight=0.92, wave=0.36, skew=-0.04),
        "Apron": lambda n: apron(n, fabric("Apron check", "d9dfe3", 0.9, 0.1, 0.05, stripes=("5b7fa6", 0.024, 0.5))),
        "Cap white": lambda n: cap(n, True), "Cap blue": lambda n: cap(n, False), "Officer's cap": officer, "Straw hat": straw, "Felt hat": felt,
        "Door hook": hook, "Hat stand": stand, "Peg rail": lambda n: rail(n, 6),
        "Washing line": lambda n: line(n, 4.3),
        "Napkin": napkin,
    }
    return {n: todo[n](n) for n in only} if only else list(todo)


# ---------------------------------------------------------------- where everything hangs

def places():
    """Every piece, by building, in the coordinates of that building's sheets: name, place, turn in degrees, and mirrored or not."""
    out = {k: [] for k in ("barracks", "school", "hotel", "villa-03", "palazzina-06", "workers-11", "workers-12", "workers-13")}
    put = lambda key, name, at, turn=0.0, mirror=False: out[key].append((name, at, turn if isinstance(turn, tuple) else (0.0, 0.0, turn), mirror))
    # Dormitory: the pegs under each shelf, and the shelves themselves.
    wall, floor = 5.84, 11.45
    for k, j, what, side, on_shelf in ((6, 0.0, None, 3, "Cap white"), (5, -0.2, "Jumper white", -7, None), (4, 0.0, None, -5, "Cap white"), (3, 0.2, None, 4, None),
                                       (2, 0.2, "Jumper blue", 11, None), (1, 0.0, None, -3, "Cap white"), (0, 0.0, None, 5, "Cap blue")):
        x = -9.25 + 1.02 * k
        if what:             # the rest of the kit is folded on the shelves, as for an inspection
            put("barracks", what, (x + j, wall - 0.048, floor + 1.662), side, k % 2 == 1)
        if on_shelf:
            put("barracks", on_shelf, (x + 0.205, wall - 0.128, floor + 1.7255), 25 * side)
    # Corridor: pegs over the benches on the south wall.
    south, floor = 6.24, 0.72
    for bench, things in ((16.2, ((1, "Greatcoat"), (3, "Jumper blue"))), (8.8, ((1, "Greatcoat"), (2, "Greatcoat"), (5, "Jumper white"))), (-9.0, ((2, "Greatcoat"), (4, "Jumper blue"))), (-16.6, ((3, "Greatcoat"),))):
        for k, what in things:
            put("barracks", what, (bench + 1.0 - 0.16 - 0.28 * k, south + 0.062, floor + 1.785), 180 + 3 * (k % 3 - 1), k % 2 == 1)
        put("barracks", "Cap white" if bench != -9.0 else "Cap blue", (bench + 0.42, south + 0.23, floor + 0.459), 205)
    # The covered walk round the school court.
    for y, things in ((22.15, "12 1h2"), (24.05, "2 12 1")):
        put("school", "Peg rail", (43.65, y, 0.65 + 1.27), 90)
        for j, c in enumerate(things):
            at = (43.65 + 0.050, y + (j - 2.5) * 0.24, 0.65 + 1.27 + 0.098)
            if c in "12":
                put("school", "Smock one" if c == "1" else "Smock two", at, 90 + 4 * ((j * 7) % 3 - 1), j % 2 == 1)
            elif c == "h":
                put("school", "Straw hat", (43.65 + 0.075, at[1], at[2] - 0.045), (0.0, 78.0, 0.0))
    put("hotel", "Hat stand", (13.05, -15.18, 0.227), 20)
    put("hotel", "Straw hat", (13.23, -15.11, 0.227 + 1.80), (14.0, 24.0, 0.0))
    put("hotel", "Felt hat", (12.98, -15.00, 0.227 + 1.80), (-24.0, -8.0, 165.0))
    put("hotel", "Felt hat", (28.64, -12.25, 1.2485), 115)
    put("villa-03", "Officer's cap", (24.06, 2.125, 1.3638), 110)
    put("villa-03", "Napkin", (24.56, 2.685, 1.3639), 17)
    put("palazzina-06", "Officer's cap", (17.10, 3.44, 4.5605), -48)
    # The kitchen door stands open at 28 degrees.
    put("workers-13", "Door hook", (3.905, 3.408, 2.60), -28)
    put("workers-13", "Apron", (3.905, 3.408, 2.65), -28)
    for key, sheet_, blanket in (("workers-13", 2.35, 4.45), ("workers-11", 18.35, 20.75)):
        put(key, "Sheet over", (sheet_, 0.05, 5.551))
        put(key, "Blanket over", (blanket, 0.05, 5.551))
    at = (18.05, -1.70, 0.03)
    put("workers-12", "Washing line", at)
    for name, x, m in (("Shirt striped", -1.62, False), ("Shirt white", -0.95, True), ("Towel", -0.32, False), ("Sheet", 1.02, False)):
        dip = 1.75 - 0.06 * (1 - (x / 2.15) ** 2)
        put("workers-12", name, (at[0] + x, at[1], at[2] + dip + (0.055 if "Shirt" in name else 0.004)), 0, m)
    return out


def dress(library, sites, group):
    """Hang everything in the town. sites gives each building's own matrix, as town.py records it."""
    with bpy.data.libraries.load(str(library)) as (a, b):
        b.meshes = [m for m in a.meshes if m.startswith("Wardrobe • ")]
    have = {m.name.split(" • ")[1].split(".")[0]: m for m in b.meshes}
    n = 0
    for key, things in places().items():
        if key not in sites:
            continue
        base = Matrix(sites[key]["matrix"])
        for name, at, turn, mirror in things:
            o = bpy.data.objects.new(f"Wardrobe • {name} • {key}", have[name])
            r = Matrix.Rotation(radians(turn[2]), 4, "Z") @ Matrix.Rotation(radians(turn[1]), 4, "Y") @ Matrix.Rotation(radians(turn[0]), 4, "X")
            o.matrix_world = base @ Matrix.Translation(at) @ r @ Matrix.Diagonal((-1 if mirror else 1, 1, 1, 1))
            group.objects.link(o)
            n += 1
    print("DRESSED", n, "pieces", flush=True)


def main():
    """Each piece is made in a process of its own, which keeps the memory of one drape from piling on the next."""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out, names = Path(a[0]).resolve(), a[1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if names:
        for n, m in make(names).items():
            m.name = "Wardrobe • " + n
            m.use_fake_user = True
            print("MADE", n, len(m.polygons), "faces", [round(max(v.co[k] for v in m.vertices) - min(v.co[k] for v in m.vertices), 2) for k in range(3)], flush=True)
    else:
        parts = out.parent / "wardrobe"
        parts.mkdir(exist_ok=True)
        for n in make():
            part = parts / (n + ".blend")
            if not part.exists() or part.stat().st_mtime < Path(__file__).stat().st_mtime:      # a piece older than its pattern is cut again
                blender = [bpy.app.binary_path, "-b", "--python-exit-code", "1", "-P", __file__, "--"] if bpy.app.binary_path else [sys.executable, __file__]
                subprocess.run([*blender, str(part), n], check=True)
            with bpy.data.libraries.load(str(part)) as (a, b):
                b.meshes = [m for m in a.meshes if m.startswith("Wardrobe • ")]
            for m in b.meshes:
                m.use_fake_user = True
        # One copy of each cloth, however many pieces are cut from it.
        for m in list(bpy.data.materials):
            if m.name[-4:-3] == "." and m.name[-3:].isdigit() and m.name[:-4] in bpy.data.materials:
                m.user_remap(bpy.data.materials[m.name[:-4]])
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)


if __name__ == "__main__":
    main()
