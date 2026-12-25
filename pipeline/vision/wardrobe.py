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

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import LineString, Point, Polygon, box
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
    fly = LineString([(0.09, -0.36), (0.10, -1.12)]).buffer(0.004).intersection(o.buffer(-0.002))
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
    uv = b.loops.layers.uv.new("UVMap")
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
    """A naval officer's cap with a white cover, a black band, a gilt badge and a black peak."""
    L = life()
    top, black = fabric("Cap cover white", "f0ece2", 0.9, 0.15, 0.04), fabric("Cap band", "141416", 0.6, 0.3, 0.03)
    gold, peak = L.metal("Gilt thread", "c7a24e", 0.45), fabric("Peak leather", "0b0b0c", 0.32, 0.0, 0.05)
    k = L.Kit()
    n = 72
    t = np.arange(n) * 2 * pi / n
    # The crown rises at the front.
    rise = lambda a: 1 + 0.42 * np.clip(np.cos(a + pi / 2), 0, 1) ** 1.5
    rings = [(0.094, 0.040), (0.112, 0.052), (0.131, 0.064), (0.138, 0.072), (0.136, 0.078), (0.118, 0.080), (0.07, 0.077), (0.0, 0.074)]
    k.grid([[(r * cos(a), 1.06 * r * sin(a), 0.040 + (z - 0.040) * rise(a) * (1 if r > 0.05 else 1)) for a in t] for r, z in rings], top, True)
    k.grid([[(r * cos(a), 1.06 * r * sin(a), z) for a in t] for r, z in ((0.0915, 0.0), (0.0935, 0.002), (0.0935, 0.040), (0.0925, 0.043))], black, True)
    arc = np.linspace(radians(-150), radians(-30), 28)
    bow = lambda a: max(0.0, sin((a + radians(150)) / radians(120) * pi)) ** 0.6
    out = lambda a, u: 0.093 + 0.052 * u * bow(a)
    k.grid([[(out(a, u) * cos(a), 1.06 * out(a, u) * sin(a), 0.004 - 0.030 * u ** 1.3 + 0.004 * v) for a in arc]
            for u, v in ((0, 0), (0.4, 0), (0.8, 0), (1, 0), (1, 1), (0.8, 1), (0.4, 1), (0, 1))], peak)
    k.tube([(0.0955 * cos(a), 1.06 * 0.0965 * sin(a), 0.006 + 0.002 * sin(6 * a)) for a in np.linspace(radians(-172), radians(-8), 40)], 0.0035, gold, 6)
    for x, z, r in ((0, 0.030, 0.012), (-0.012, 0.026, 0.006), (0.012, 0.026, 0.006), (0, 0.045, 0.007)):
        k.turned([(0, 0.004), (r * 0.6, 0.0032), (r, 0.0)], gold, (x, -1.06 * 0.0935, z), (0, -1, 0), 14)
    return k.mesh(name)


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
    }
    return {n: todo[n](n) for n in only} if only else list(todo)


# ---------------------------------------------------------------- where everything hangs

def places():
    """Every piece, by building, in the coordinates of that building's sheets: name, place, turn in degrees, and mirrored or not."""
    out = {k: [] for k in ("barracks", "school", "hotel", "villa-03", "palazzina-06", "workers-11", "workers-12", "workers-13")}
    put = lambda key, name, at, turn=0.0, mirror=False: out[key].append((name, at, turn if isinstance(turn, tuple) else (0.0, 0.0, turn), mirror))
    # Dormitory: the pegs under each shelf, and the shelves themselves.
    wall, floor = 5.84, 11.45
    for k, j, what, side, on_shelf in ((6, 0.0, "Jumper blue", 3, "Cap white"), (5, -0.2, "Jumper white", -4, None), (4, 0.0, "Jumper blue", -5, "Cap white"), (3, 0.2, "Jumper white", 4, "Cap white"),
                                       (2, 0.0, "Jumper blue", 2, None), (1, 0.0, "Jumper white", -3, "Cap white"), (0, 0.0, "Jumper blue", 5, "Cap white")):
        x = -9.25 + 1.02 * k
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
    put("villa-03", "Officer's cap", (23.80, 2.16, 1.3645), 245)
    put("palazzina-06", "Officer's cap", (17.10, 3.44, 4.5615), 60)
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
            if not part.exists():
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
