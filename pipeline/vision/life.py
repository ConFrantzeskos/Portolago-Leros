"""Street life of the late 1930s: motor cars, a light truck, bicycles, lamps, the seafront rail, flags, awnings, tables.

Everything is built at the origin, in metres, standing on z = 0 and facing +x (awnings and flags face -y from the wall
line y = 0). Every function returns a list of objects that belong to no collection: link them, or instance their meshes.

What the period photographs of Portolago show, and this follows: small Italian saloons with upright bodies, separate
wings and a spare wheel on the tail, parked before the cinema and on the seafront; a light truck with a tall divided
shield grille; roadster bicycles; low masonry drums (cippi) with a rail along the water's edge. The lamps follow the
account in Arredo & Città 1/2017, pp. 51–55, cited by Raspollini p. 26 (research File 08). Tall concrete posts carry a single globe.
On the quay they take the place of railing piers. Heights are inferred. The quay arm is at 5.78 m and the avenue arm at 6.20 m.
Makes and sizes of the vehicles are inferred from general types of 1934 to 1938. No registration number is invented.
"""

from math import atan2, cos, hypot, pi, radians, sin, sqrt
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import materials as M

V = lambda *a: np.array(a, float)


# ---------------------------------------------------------------- curves and sheets

def spline(points, n, keep=False):
    """A smooth curve drawn towards control points (cubic B-spline, open ends). points may have any trailing shape."""
    c = np.asarray(points, float)
    k = len(c)
    d = min(3, k - 1)
    knots = np.concatenate([np.zeros(d), np.linspace(0, 1, k - d + 1), np.ones(d)])
    t = np.linspace(0, 1, n) if np.isscalar(n) else np.asarray(n, float)
    t = np.clip(t, 0, 1 - 1e-9)
    b = ((knots[:-1] <= t[:, None]) & (t[:, None] < knots[1:])).astype(float)
    for j in range(1, d + 1):
        a = np.zeros((len(t), b.shape[1] - 1))
        for i in range(a.shape[1]):
            p, q = knots[i + j] - knots[i], knots[i + j + 1] - knots[i + 1]
            a[:, i] = (b[:, i] * (t - knots[i]) / p if p else 0) + (b[:, i + 1] * (knots[i + j + 1] - t) / q if q else 0)
        b = a
    return np.tensordot(b, c, 1)


def even(p, n, closed=False):
    """Points spread evenly along a run of points."""
    p = np.asarray(p, float)
    if closed:
        p = np.concatenate([p, p[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, s[-1], n + (1 if closed else 0))[: n]
    return np.stack([np.interp(t, s, p[:, i]) for i in range(p.shape[1])], 1)


def fillet(points, r, steps=6):
    """A closed outline with its corners rounded. r is one radius, or one for each corner."""
    p = [np.asarray(q, float) for q in points]
    out = []
    for i, b in enumerate(p):
        a, c, k = p[i - 1], p[(i + 1) % len(p)], (r if np.isscalar(r) else r[i])
        u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        if k <= 0:
            out.append(b)
            continue
        half = np.arccos(np.clip(u @ w, -1, 1)) / 2
        d = min(k / np.tan(half), 0.48 * np.linalg.norm(a - b), 0.48 * np.linalg.norm(c - b))
        for t in np.linspace(0, 1, steps + 1):
            out.append((1 - t) ** 2 * (b + u * d) + 2 * t * (1 - t) * b + t ** 2 * (b + w * d))
    return np.array(out)


def outline(xf, xr, w, nf, nr, n):
    """A rounded loaf seen from above, as a closed run of n points from the middle of the nose, round to the left."""
    a = np.linspace(0, pi, 1441)
    xm = xr + (xf - xr) * 0.5
    x, y = np.empty_like(a), np.empty_like(a)
    f = a <= pi / 2
    for m, e, end in ((f, nf, xf), (~f, nr, xr)):
        c, s = np.abs(np.cos(a[m])) ** (2 / e), np.sin(a[m]) ** (2 / e)
        x[m], y[m] = xm + (end - xm) * c, w * s
    half = even(np.stack([x, y], 1), n // 2 + 1)
    return np.concatenate([half, half[-2:0:-1] * [1, -1]])


class Kit:
    """Gathers sheets, turned parts and tubes into one mesh with several materials."""

    def __init__(self):
        self.v, self.f, self.m, self.n, self.looks = [], [], [], 0, []
        self.laid = []          # where a cloth or skin lies flat: the first point and, for each from there on, its place on the cloth in metres

    def slot(self, look):
        if look not in self.looks:
            self.looks.append(look)
        return self.looks.index(look)

    def add(self, v, f, look):
        """look is a material, or one for each face."""
        v = np.asarray(v, float)
        self.v.append(v)
        self.f += [tuple(i + self.n for i in q) for q in f]
        self.m += [self.slot(k) for k in look] if isinstance(look, list) else [self.slot(look)] * len(f)
        self.n += len(v)

    def grid(self, p, look, round=False, flip=False):
        """A sheet of points (rows, columns, 3). round joins the last column to the first. look may be a function of row and column."""
        p = np.asarray(p, float)
        r, c = p.shape[:2]
        k = c if round else c - 1
        f, m = [], []
        for i in range(r - 1):
            for j in range(k):
                q = (i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j)
                f.append(q[::-1] if flip else q)
                if callable(look):
                    m.append(look(i, j))
        self.add(p.reshape(-1, 3), f, m if callable(look) else look)

    def tube(self, path, r, look, n=8, closed=False, flat=1.0, up=(0, 0, 1)):
        """A round bar along a run of points. r may change along it; flat squashes it across up."""
        p = np.asarray(path, float)
        d = np.gradient(p, axis=0) if not closed else np.roll(p, -1, 0) - np.roll(p, 1, 0)
        d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
        a = np.empty_like(p)
        u = np.cross(d[0], up)
        if np.linalg.norm(u) < 1e-3:
            u = np.cross(d[0], (1, 0, 0) if abs(d[0][0]) < 0.9 else (0, 1, 0))
        for i in range(len(p)):
            u = u - d[i] * (u @ d[i])
            u /= np.linalg.norm(u)
            a[i] = u
        b = np.cross(d, a)
        t = np.arange(n) * 2 * pi / n
        r = np.broadcast_to(np.asarray(r, float), (len(p),))
        q = p[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * a[:, None] + flat * np.sin(t)[None, :, None] * b[:, None])
        if closed:
            q = np.concatenate([q, q[:1]])
        self.grid(q, look, True)
        if not closed:
            for e, s in ((0, 1), (-1, -1)):
                self.add(q[e], [tuple(range(n))[::s]], look)

    def turned(self, profile, look, at=(0, 0, 0), axis=(0, 0, 1), n=32, start=0.0):
        """Spin a run of (radius, height) points about an axis. look may be a function of the profile step."""
        z = np.asarray(axis, float)
        z /= np.linalg.norm(z)
        x = np.cross(z, (0, 1, 0) if abs(z[1]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        t = start + np.arange(n) * 2 * pi / n
        ring = np.cos(t)[:, None] * x + np.sin(t)[:, None] * y
        q = np.array([np.asarray(at, float) + r * ring + h * z for r, h in profile])
        self.grid(q, (lambda i, j: look(i)) if callable(look) else look, True)

    def join(self, other, move=lambda v: v):
        """Take in everything another kit has gathered, moved on the way."""
        slots = [self.slot(k) for k in other.looks]
        self.v += [move(v) for v in other.v]
        self.f += [tuple(i + self.n for i in q) for q in other.f]
        self.m += [slots[i] for i in other.m]
        self.laid += [(n + self.n, a) for n, a in other.laid]
        self.n += other.n

    def slab(self, points, a, b, look, axis=1):
        """An outline in the two other axes, thick from a to b along one axis."""
        p = np.asarray(points, float)
        n = len(p)
        side = lambda k: np.insert(p, axis, k, 1)
        self.add(np.concatenate([side(a), side(b)]), [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], look)

    def box(self, x0, x1, y0, y1, z0, z1, look, r=0.0, turn=None):
        """A block with rounded edges. turn is a 4 x 4 matrix applied to it."""
        o = bmesh.new()
        bmesh.ops.create_cube(o, size=1.0)
        for v in o.verts:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        if r:
            bmesh.ops.bevel(o, geom=o.edges[:], offset=min(r, 0.49 * min(x1 - x0, y1 - y0, z1 - z0)), segments=3 if r > 0.012 else 1, profile=0.5, affect="EDGES")
        if turn:
            o.transform(turn)
        o.verts.index_update()
        self.add([v.co[:] for v in o.verts], [[v.index for v in f.verts] for f in o.faces], look)
        o.free()

    def take(self, mesh, looks=None):
        """Bring in a finished Blender mesh."""
        looks = looks or list(mesh.materials)
        self.add([v.co[:] for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons], [looks[min(p.material_index, len(looks) - 1)] for p in mesh.polygons])

    def twin(self, start=0, first=0):
        """Add the mirror image, across y, of everything gathered since a mark."""
        v = np.concatenate(self.v)[start:] * [1, -1, 1]
        f, m = [tuple(i - start for i in q)[::-1] for q in self.f[first:]], self.m[first:]
        self.v.append(v)
        self.f += [tuple(i + self.n for i in q) for q in f]
        self.m += m
        self.n += len(v)

    def mark(self):
        return self.n, len(self.f)

    def mesh(self, name, sharp=38):
        m = bpy.data.meshes.new(name)
        m.from_pydata(np.concatenate(self.v).tolist(), [], self.f)
        for k in self.looks:
            m.materials.append(k)
        m.polygons.foreach_set("material_index", self.m)
        if self.laid:
            flat = np.zeros((self.n, 3), np.float32)
            for n, a in self.laid:
                flat[n:n + len(a)] = a
            m.attributes.new("laid", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", flat.ravel())
        b = bmesh.new()
        b.from_mesh(m)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-6)
        b.to_mesh(m)
        b.free()
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
        m.set_sharp_from_angle(angle=radians(sharp))
        m.validate()
        return m

    def object(self, name, sharp=38):
        return bpy.data.objects.new(name, self.mesh(name, sharp))


# ---------------------------------------------------------------- finishes

def pick(name, make):
    """One copy of each finish, however often it is asked for."""
    full = "Life • " + name
    m = bpy.data.materials.get(full)
    return m or make(full)


def times(t, a, b):
    m = t.add("ShaderNodeMath", operation="MULTIPLY")
    for x, s in ((a, m.inputs[0]), (b, m.inputs[1])):
        if hasattr(x, "is_output"):
            t.links.new(x, s)
        else:
            s.default_value = x
    return m.outputs[0]


def number(t, a, b, fac):
    """Blend two plain numbers by a socket."""
    m = t.add("ShaderNodeMapRange")
    m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = a, b
    t.links.new(fac, m.inputs[0])
    return m.outputs[0]


def dirt(t, at, low, high, share):
    """How much road dust lies here: heaviest near the ground, and a film on whatever faces up."""
    part = t.add("ShaderNodeSeparateXYZ")
    t.link(at, part.inputs[0])
    n, w = t.noise(at, 9, 6, 0.65), t.noise(at, 2.3, 4, 0.6)
    wob = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    wob.inputs[1].default_value, wob.inputs[2].default_value = 0.35, -0.17
    t.links.new(n.outputs[0], wob.inputs[0])
    z = t.add("ShaderNodeMath", operation="ADD")
    t.link(part, z.inputs[0], "Z")
    t.link(wob, z.inputs[1])
    near = times(t, t.ramp(z.outputs[0], high, low), t.ramp(w.outputs[0], 0.05, 0.62))
    g, up = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeSeparateXYZ")
    t.link(g, up.inputs[0], "Normal")
    film = times(t, t.ramp(up.outputs["Z"], 0.35, 1.0), t.ramp(n.outputs[0], 0.25, 0.85))
    s = t.add("ShaderNodeMath", operation="ADD", use_clamp=True)
    t.links.new(times(t, near, share), s.inputs[0])
    t.links.new(times(t, film, 0.30 * share), s.inputs[1])
    return s.outputs[0]


DUST = "b3a283"


def enamel(name, hexa, share=0.55, low=0.05, high=0.75, rough=0.26, coat=1.0):
    """Car enamel under a day's road dust. Dust is pale and has no shine."""
    def make(full):
        t = M.Tree(full)
        at, c = t.place(), M.srgb(hexa)
        n, d = t.noise(at, 1.7, 5, 0.6), dirt(t, at, low, high, share)
        s = t.shader(None, rough, Coat_Roughness=0.07, IOR=1.5)
        t.links.new(t.mix(t.mix(M.shade(c, 0.90), M.shade(c, 1.10), n.outputs[0]), M.srgb(DUST), d), s.inputs["Base Color"])
        t.links.new(number(t, rough, 0.85, d), s.inputs["Roughness"])
        t.links.new(number(t, coat, 0.0, d), s.inputs["Coat Weight"])
        p = t.noise(at, 11, 3, 0.5)   # hand-beaten steel is never quite true
        t.link(t.bump(p.outputs[0], 0.10, 0.004), s.inputs["Normal"])
        t.link(t.bump(p.outputs[0], 0.10, 0.004), s.inputs["Coat Normal"])
        return t.mat
    return pick(name, make)


def metal(name="Chrome", hexa="cfcbc2", rough=0.14, share=0.12):
    def make(full):
        t = M.Tree(full)
        at = t.place()
        n, d = t.noise(at, 28, 6, 0.7), dirt(t, at, 0.1, 0.8, share)
        s = t.shader(None, rough, Metallic=1.0)
        t.links.new(t.mix(t.mix(M.shade(M.srgb(hexa), 0.86), M.srgb(hexa), n.outputs[0]), M.srgb("8f826a"), d), s.inputs["Base Color"])
        t.links.new(number(t, rough, rough + 0.22, n.outputs[0]), s.inputs["Roughness"])
        return t.mat
    return pick(name, make)


def dull(name, hexa, rough=0.7, share=0.35, low=0.02, high=0.7, bump=0.0, scale=60):
    """Rubber, cloth, cast iron and anything else that hardly shines."""
    def make(full):
        t = M.Tree(full)
        at, c = t.place(), M.srgb(hexa)
        n = t.noise(at, scale, 5, 0.65)
        s = t.shader(None, rough)
        t.links.new(t.mix(t.mix(M.shade(c, 0.82), M.shade(c, 1.16), n.outputs[0]), M.srgb(DUST), dirt(t, at, low, high, share)), s.inputs["Base Color"])
        if bump:
            t.link(t.bump(n.outputs[0], 0.6, bump), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def iron(name, hexa, rust=0.35):
    """Painted ironwork by the sea: sound paint, with rust starting where the brush was thin."""
    def make(full):
        t = M.Tree(full)
        at, c = t.place(), M.srgb(hexa)
        n, f = t.noise(at, 3.5, 6, 0.7), t.noise(at, 40, 5, 0.7)
        s = t.shader(None, 0.42)
        k = times(t, t.ramp(n.outputs[0], 0.60, 0.72), t.ramp(f.outputs[0], 0.40, 0.60))
        t.links.new(t.mix(t.mix(M.shade(c, 0.85), M.shade(c, 1.1), f.outputs[0]), M.srgb("6e3f24"), times(t, k, rust * 2)), s.inputs["Base Color"])
        t.links.new(number(t, 0.38, 0.9, k), s.inputs["Roughness"])
        t.link(t.bump(f.outputs[0], 0.35, 0.0015), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def cement(name="Cement", hexa="bdb3a0", dark="8f8573", scale=1.0):
    """Cast or rendered cement that has stood through some winters: streaked, spotted, pale where hands rub it."""
    def make(full):
        t = M.Tree(full)
        at, c = t.place(), M.srgb(hexa)
        w, f = t.noise(at, 2.4 * scale, 6, 0.65), t.noise(at, 48, 6, 0.75)
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (9, 9, 0.45)
        t.link(at, m.inputs[0])
        run = t.noise(m, 1.0, 5, 0.65)
        pit = t.add("ShaderNodeTexVoronoi")
        pit.inputs["Scale"].default_value = 38
        t.link(at, pit.inputs["Vector"])
        s = t.shader(None, 0.88)
        k = t.mix(M.shade(c, 1.06), M.srgb(dark), t.ramp(w.outputs[0], 0.42, 0.85))
        k = t.mix(k, M.srgb(dark), times(t, t.ramp(run.outputs[0], 0.52, 0.80), 0.7))
        k = t.mix(k, M.shade(M.srgb(dark), 0.6), times(t, t.ramp(pit.outputs["Distance"], 0.10, 0.04), 0.7))
        t.links.new(t.mix(k, M.shade(c, 1.12), t.ramp(f.outputs[0], 0.62, 0.85)), s.inputs["Base Color"])
        t.link(t.bump(f.outputs[0], 0.5, 0.003, t.bump(w.outputs[0], 0.4, 0.008)), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def canvas(name, hexa="d9cdb2", stripe=None, pitch=0.16, laid=False):
    """Woven cotton duck: matt, lit through from behind, bleached along the folds. The stripes run down it, spaced along x. laid: spaced along the cloth itself, which
    the mesh gives in its attribute of that name, so that they keep their width where the cloth turns down."""
    def make(full):
        t = M.Tree(full)
        at = t.place()
        part = t.add("ShaderNodeSeparateXYZ")
        t.link(at, part.inputs[0])
        c = M.srgb(hexa)
        if stripe:
            w = t.add("ShaderNodeMath", operation="PINGPONG")
            w.inputs[1].default_value = pitch
            if laid:
                own, part = t.add("ShaderNodeAttribute", attribute_name="laid"), t.add("ShaderNodeSeparateXYZ")
                t.link(own, part.inputs[0], "Vector")
            t.link(part, w.inputs[0], "X")
            c = t.mix(c, M.srgb(stripe), t.ramp(w.outputs[0], pitch / 2 - 0.002, pitch / 2 + 0.002))
        n, f = t.noise(at, 1.6, 6, 0.65), t.noise(at, 220, 3, 0.6)
        c = t.mix(c, t.mix((0.84, 0.81, 0.75, 1), (1.04, 1.04, 1.02, 1), t.ramp(n.outputs[0], 0.25, 0.62)), 1.0, "MULTIPLY")
        a, b, m = t.add("ShaderNodeBsdfDiffuse"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
        m.inputs[0].default_value = 0.30
        for s, slot in ((a, 1), (b, 2)):
            t.links.new(c, s.inputs[0])
            t.link(t.bump(f.outputs[0], 0.3, 0.0008), s.inputs["Normal"])
            t.link(s, m.inputs[slot])
        t.link(m, t.out.inputs[0])
        return t.mat
    return pick(name, make)


def globe_glass():
    """Opal glass, milky and faintly lit by the sky from inside."""
    def make(full):
        t = M.Tree(full)
        s = t.shader(M.srgb("efece2"), 0.12, Subsurface_Weight=0.35, Subsurface_Scale=0.08, Coat_Weight=0.5, Coat_Roughness=0.03)
        n = t.noise(t.place(), 7, 4)
        t.links.new(t.mix(M.srgb("e2ddcd"), M.srgb("f0eee6"), n.outputs[0]), s.inputs["Base Color"])
        return t.mat
    return pick("Opal globe", make)


def lens():
    """Fluted headlamp glass: it looks pale by day, as the ribs scatter the sky."""
    def make(full):
        t = M.Tree(full)
        w = t.add("ShaderNodeTexWave", bands_direction="Y")
        w.inputs["Scale"].default_value = 26
        t.link(t.place(), w.inputs["Vector"])
        s = t.shader(M.srgb("b4b6ad"), 0.08, Transmission_Weight=0.68, IOR=1.3, Coat_Weight=0.6, Coat_Roughness=0.03)
        t.link(t.bump(w.outputs[0], 0.35, 0.004), s.inputs["Normal"])
        return t.mat
    return pick("Headlamp lens", make)


def pane():
    return pick("Car glass", lambda full: M.glass(full, "d6ddd2"))


# ---------------------------------------------------------------- cutting

class Bench:
    """A scene of its own where solids are cut, so that a large town is not worked through each time."""

    def __init__(self):
        self.scene = bpy.data.scenes.new("Life bench")

    def cut(self, body, tools):
        o = bpy.data.objects.new("Body", body)
        self.scene.collection.objects.link(o)
        made = [o]
        for k in tools:
            c = bpy.data.objects.new("Tool", solid(k, "Tool"))
            self.scene.collection.objects.link(c)
            m = o.modifiers.new("Cut", "BOOLEAN")
            m.operation, m.solver, m.object = "DIFFERENCE", "EXACT", c
            made.append(c)
        v = self.scene.view_layers[0]
        v.update()
        d = v.depsgraph
        out = bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d)
        for q in made:
            bpy.data.objects.remove(q)
        return out

    def close(self):
        bpy.data.scenes.remove(self.scene)


def solid(k, name):
    """The gathered shell as a clean closed solid, facing outward."""
    m = k.mesh(name)
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(m)
    b.free()
    return m


def normals(p):
    """Unit normals of a sheet whose columns run round."""
    du = np.roll(p, -1, 1) - np.roll(p, 1, 1)
    dv = np.gradient(p, axis=0)
    n = np.cross(du, dv)
    return n / (np.linalg.norm(n, axis=2)[..., None] + 1e-9)


# ---------------------------------------------------------------- vehicles

def loaf(rings, nu, nv, power=None):
    """The coachwork: a skin through rounded outlines stacked from the sill to the roof.

    Each ring is (z at the nose, z at the tail, crown, x nose, x tail, half width, nose corner, tail corner)."""
    rows = []
    for zf, zr, crown, xf, xr, w, nf, nr in rings:
        q = outline(xf, xr, max(w, 1e-4), nf, nr, nu)
        s = (q[:, 0] - xr) / (xf - xr)
        rows.append(np.column_stack([q, zr + (zf - zr) * s + crown * (1 - (2 * s - 1) ** 2)]))
    return spline(rows, nv if power is None else power)


def wheel(k, x, y, r, wide, side, looks, rim=0.62, holes=0, hub=0.075, dish=0.0, spin=0.3):
    """A tyre on a pressed steel disc, standing at x, y with its face towards side."""
    rubber, steel, chrome = looks
    c, a, w = (x, y, r), (0, side, 0), wide / 2
    R = r * rim
    # Tyre: sidewall, shoulder and a tread with two grooves.
    q = [(R - 0.012, -w * 0.62), (R + 0.004, -w * 0.80), (R + (r - R) * 0.45, -w * 1.0), (r - 0.022, -w * 0.93), (r - 0.007, -w * 0.74), (r, -w * 0.42)]
    t = [(r, -w * 0.30), (r - 0.007, -w * 0.28), (r - 0.007, -w * 0.18), (r + 0.001, -w * 0.16)]
    k.turned(q + t + [(a_, -b_) for a_, b_ in (q + t)[::-1]], rubber, c, a, 48)
    for s in (-1, 1):   # a moulded ring on each wall
        k.turned([(R + (r - R) * 0.60 + 0.006 * cos(u), s * (w * 0.965 + 0.004 * sin(u) * s)) for u in np.linspace(0, 2 * pi, 5)], rubber, c, a, 40)
    # Rim and disc.
    f = w * 0.62
    k.turned([(R - 0.012, -f), (R + 0.006, -f - 0.004), (R + 0.006, -f + 0.006), (R - 0.022, -f + 0.02), (R - 0.022, f - 0.02), (R + 0.006, f - 0.006), (R + 0.006, f + 0.004), (R - 0.012, f),
              (R - 0.026, f - 0.022), (R - 0.040, f - 0.040 + dish)], steel, c, a, 40)
    h = f - 0.040 + dish
    k.turned([(R - 0.040, h), (R - 0.052, h + 0.006), (R * 0.72, h + 0.020), (R * 0.56, h + 0.034), (R * 0.44, h + 0.030), (0, h + 0.030)], steel, c, a, 40)
    k.turned([(R - 0.040, h - 0.03), (0, h - 0.03)], steel, c, a, 24)
    k.turned([(hub, h + 0.028), (hub * 0.98, h + 0.044), (hub * 0.80, h + 0.060), (hub * 0.45, h + 0.069), (0, h + 0.071)], chrome, c, a, 32)
    for i in range(holes):
        t = spin + i * 2 * pi / holes
        u = R * 0.76
        k.turned([(0, 0.0022), (0.0155, 0.0022), (0.0175, 0.0030), (0.0200, -0.001)], lambda j: rubber if j < 1 else steel, (x + u * cos(t), y + side * (h + 0.0165), r + u * sin(t)), a, 12)


def lamp_head(k, x, y, z, r, looks, long=0.16, tilt=0.0):
    """A headlamp: bullet shell, bright rim, mirror and lens."""
    shell, chrome, glass = looks
    a = (cos(tilt), 0, sin(tilt))
    k.turned([(0, -long), (r * 0.30, -long * 0.96), (r * 0.62, -long * 0.78), (r * 0.86, -long * 0.50), (r * 0.97, -long * 0.20), (r, 0)], shell, (x, y, z), a, 32)
    k.turned([(r * 0.99, -0.006), (r * 1.05, 0.0), (r * 1.06, 0.010), (r * 1.01, 0.018), (r * 0.94, 0.016)], chrome, (x, y, z), a, 32)
    k.turned([(r * 0.95, 0.006), (r * 0.80, -r * 0.18), (r * 0.5, -r * 0.42), (r * 0.2, -r * 0.55), (0, -r * 0.57)], chrome, (x, y, z), a, 28)
    k.turned([(r * 0.95, 0.014), (r * 0.70, 0.024), (r * 0.36, 0.030), (0, 0.032)], glass, (x, y, z), a, 28)
    k.turned([(0, -0.008), (0.012, -0.004), (0.014, 0.006), (0, 0.014)], glass, (x - 0.02, y, z), a, 10)


def wing(k, stations, table, look, under, n=46, thick=0.012, skirt=0):
    """A mudguard: a cross section carried along a curve over the wheel.

    stations are (x, z). table gives, for each station, the section as (y, height off the curve) points from the body outward."""
    c = spline([(x, 0, z) for x, z in stations], n)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.stack([d[:, 2], 0 * d[:, 0], -d[:, 0]], 1)
    up *= np.where(up[n // 2, 2] < 0, -1, 1)
    s = spline(np.asarray(table, float), n)                      # along the curve
    s = np.stack([spline(q, 15) for q in s])                     # across it
    p = c[:, None] + s[..., 1:2] * up[:, None] + np.stack([0 * s[..., 0], s[..., 0], 0 * s[..., 0]], -1)
    k.grid(p, look)
    q = np.gradient(p, axis=0), np.gradient(p, axis=1)
    m = np.cross(q[0], q[1])
    m /= np.linalg.norm(m, axis=2)[..., None] + 1e-9
    m *= np.sign((m * up[:, None]).sum(2).mean())
    k.grid(p - m * thick, under, flip=True)
    if skirt:   # the splash panel that closes the wing against the bonnet
        q = p[: int(n * skirt), 0]
        q = np.stack([q, q + V(-0.012, -0.030, -0.030), q + V(-0.022, -0.050, -0.10), q + V(-0.03, -0.075, -0.30)], 1)
        q[..., 2] = np.maximum(q[..., 2], q[0, 0, 2] - 0.03)
        k.grid(q, look)
    k.tube(p[:, -1] - m[:, -1] * thick / 2, thick * 0.62, look, 6)   # the wired edge
    for e in (0, -1):
        k.tube(p[e] - m[e] * thick / 2, thick * 0.55, look, 6)
    return p


def shield(top, bottom, w, low, point, n=64, square=2.6):
    """Half a grille outline as (y, z), from the top middle round to the lowest point. low is the width near the foot."""
    a = np.linspace(0, 1, 200)
    z = top + (bottom - top) * a
    head = (1 - np.clip(1 - a / 0.30, 0, 1) ** square) ** (1 / square)
    foot = (1 - np.clip((a - (1 - point)) / point, 0, 1) ** 1.7) ** (1 / 1.5)
    return even(np.stack([(w + (low - w) * a) * head * foot, z], 1), n)


def grille(k, x, half, rake, vee, look, chrome, dark, bars=11, mid=0.010, bright=False, lean=0.0, slats=False, cross=None):
    """A divided radiator grille. rake moves the top back, vee pushes the middle forward."""
    y, z = half[:, 0], half[:, 1]
    lo, hi = z.min(), z.max()
    at = lambda yy, zz: np.stack([x - (zz - lo) * rake - np.abs(yy) * vee - 0.35 * lean * ((zz - lo) / (hi - lo)) ** 2, yy, zz], -1)
    ring = np.concatenate([half, half[-2:0:-1] * [-1, 1]])
    k.tube(at(ring[:, 0], ring[:, 1]) + V(0.006, 0, 0), 0.011, chrome, 8, True)
    if cross:                                                                  # the bar across, so far down from the top
        zz = hi - cross * (hi - lo)
        w = np.interp(zz, z[::-1], y[::-1])
        k.tube(at(np.linspace(-w, w, 21), np.full(21, zz)) + V(0.007, 0, 0), mid, chrome, 8)
    k.tube(at(np.zeros(24), np.linspace(lo, hi, 24)) + V(0.010, 0, 0), mid, chrome, 8)
    t = np.linspace(0, 1, 28)
    b = np.interp(t, np.linspace(0, 1, len(half)), y), np.interp(t, np.linspace(0, 1, len(half)), z)
    back = np.stack([at(b[0] * f, b[1]) - V(0.030, 0, 0) for f in np.linspace(-1, 1, 9)], 1)
    k.grid(back, dark)
    a, h = np.linspace(-1, 1, 15), np.linspace(lo - 0.02, lo + 0.62 * (hi - lo), 8)   # the sheet either side of the point
    k.grid(np.stack([at(a * y.max() * 1.12, np.full(15, q)) - V(0.042, 0, 0) for q in h]), look)
    bar = chrome if bright else metal("Grille bars", "8a867c", 0.32, 0.3)
    if slats:
        for zz in np.linspace(lo, hi, bars + 2)[1:-1]:
            w = np.interp(zz, z[::-1], y[::-1])
            yy = np.linspace(-w, w, 15)
            k.tube(at(yy, np.full(15, zz)) - V(0.004, 0, 0), 0.0032, bar, 5)
        return at
    w = y.max()
    for i in range(1, bars + 1):
        yy = w * i / (bars + 0.6)
        ok = z[y >= yy]
        if len(ok) > 1:
            zz = np.linspace(ok.min(), ok.max(), 9)
            for s in (-1, 1):
                k.tube(at(np.full(9, s * yy), zz) - V(0.004, 0, 0), 0.0030, bar, 4)
    return at


def cowl(k, sheet, at, half, look, seam, chrome=None, rim=0.021):
    """The shell round the grille. It carries the bonnet's line on to the front and rolls over to the bright frame, so nothing stands up above
    the bonnet: see the 1100 in the postcard of the square (tlwm_portolago3) and any Balilla of 1934."""
    edge, before = sheet[-1], sheet[-2]
    down = half[half[:, 1] > edge[0, 2] - 0.03]
    tangent = np.gradient(down, axis=0)
    out = np.stack([-tangent[:, 1], tangent[:, 0]], 1)
    out /= np.linalg.norm(out, axis=1)[:, None]
    out[0] = 0, 1
    along = lambda p: np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    n = len(edge) // 2
    rows = []
    for side, half_edge, half_before in ((1, edge[n::-1], before[n::-1]), (-1, edge[n:], before[n:])):
        t, u = along(half_edge[:, 1:]), along(down)
        g, d = (np.stack([np.interp(t, u, q[:, i]) for i in (0, 1)], 1) for q in (down, out))
        frame = at(side * g[:, 0], g[:, 1])
        lip = at(side * (g[:, 0] + d[:, 0] * rim), g[:, 1] + d[:, 1] * rim)
        run = half_edge - half_before
        run /= np.linalg.norm(run, axis=1)[:, None]
        far = np.linalg.norm(lip - half_edge, axis=1)[:, None]
        v = np.linspace(0, 1, 15)[:, None, None]
        rows.append((1 - v) ** 4 * half_edge + 4 * v * (1 - v) ** 3 * (half_edge + run * far * 0.55) + 6 * (v * (1 - v)) ** 2 * lip + 4 * v ** 3 * (1 - v) * lip + v ** 4 * frame)
    p = np.concatenate([rows[0][:, ::-1], rows[1][:, 1:]], 1)
    k.grid(p, look)
    k.tube(edge, 0.0022, seam, 5)
    if chrome:                                                                 # the bright strip down the middle of the bonnet, into the bar of the grille
        k.tube(p[:, n] + V(0, 0, 0.001), np.linspace(0.0050, 0.0085, len(p)), chrome, 7)
    return p


def onto(tree, path, axis, side):
    """Lay a flat outline on the coachwork, looking along one axis from one side."""
    out = []
    for p in path:
        o, d = np.insert(np.asarray(p, float), axis, 5.0 * side), np.zeros(3)
        d[axis] = -side
        hit = tree.ray_cast(Vector(o), Vector(d))
        if hit[0] is None:
            return None
        out.append(np.array(hit[0]) + np.array(hit[1]) * 0.0)
    return np.array(out)


def coach(k, bench, spec, looks):
    """The body: skin, lining, windows and doors cut through both, glass between them, seams and mouldings on top."""
    paint, roof, lining, glass, seam, trim, rubber = (looks[i] for i in ("body", "roof", "lining", "glass", "seam", "trim", "rubber"))
    nu, nv = spec.get("grain", (156, 50))
    p = loaf(spec["rings"], nu, nv)
    n = normals(p)
    if (n[nv // 3, nu // 4] @ V(0, 1, 0)) < 0:
        n = -n
    thick = np.ones((nv, 1, 1)) * 0.028
    inner = p - n * thick
    s = Kit()
    split = spec.get("roof from", 9.0)
    s.grid(p, lambda i, j: roof if p[i:i + 2, j, 2].mean() > split else paint, True)
    s.grid(inner, lining, True, True)
    s.grid(np.stack([p[0], inner[0]]), paint, True)
    m = solid(s, "Body")
    tools = []
    for shape, axis, a, b in spec["holes"]:
        c = Kit()
        c.slab(shape, a, b, paint, axis)
        tools.append(c)
    cut = bench.cut(m, tools)
    k.take(cut)
    # Glass lies between skin and lining, a little larger than each opening.
    g = p - n * 0.016
    q = g[:-1].copy()
    mid = (g[:-1] + np.roll(g[:-1], -1, 1) + g[1:] + np.roll(g[1:], -1, 1)) / 4
    keep = np.zeros(mid.shape[:2], bool)
    for shape, axis, a, b in spec["holes"]:
        if axis == 1 and not spec.get("arch") is shape or axis == 0:
            two = np.delete(mid, axis, 2)
            lo, hi = shape.min(0) - 0.035, shape.max(0) + 0.035
            keep |= ((two >= lo) & (two <= hi)).all(2) & (mid[..., axis] > min(a, b)) & (mid[..., axis] < max(a, b)) & (mid[..., 2] > spec["belt"] - 0.02)
    f = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i, j in np.argwhere(keep)]
    k.add(g.reshape(-1, 3), f, glass)
    tree = BVHTree.FromPolygons([tuple(v) for v in p.reshape(-1, 3)], [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)])
    k.tree = tree
    for shape, axis, a, b in spec["holes"]:
        if shape is spec.get("arch"):
            continue
        for side in ((1, -1) if axis == 1 else (1 if b > 0 and a > -0.5 else -1,)):
            e = onto(tree, even(shape, 72, True), axis, side)
            if e is not None:
                k.tube(e, 0.0065, trim if spec.get("bright frames") else rubber, 6, True)
    for line, closed in spec["doors"]:
        for side in (1, -1):
            e = onto(tree, even(line, 90, closed), 1, side)
            if e is not None:
                k.tube(e, 0.0030, seam, 5, closed)
    for z, a, b, r, look in spec.get("mouldings", ()):
        # Follow the skin at a height that changes along the car. With no end given, the line runs on round the tail.
        end = spec["rings"][0][4] if b is None else b
        e = []
        for c in range(nu):
            q = p[:, c]
            low = q[:, 2] - np.interp(-q[:, 0], np.linspace(-a, -end, len(z)), z)
            h = np.argmax(low > 0)
            t = low[h - 1] / (low[h - 1] - low[h])
            e.append(q[h - 1] * (1 - t) + q[h] * t)
        e = np.array(e)
        first = int(np.argmax(e[:, 0] < a))
        if b is None:
            k.tube(e[first:nu - first + 1], r, looks[look], 7)
        else:
            e = e[first: int(np.argmax(e[:, 0] < b))]
            for side in (1, -1):
                k.tube(e * [1, side, 1], r * np.clip(np.minimum(np.arange(len(e)), np.arange(len(e))[::-1]) / 3 + 0.3, 0, 1), looks[look], 7)
    return p


def bonnet(k, sections, look, seam, louvres=None, n=34, chrome=None, cuts=()):
    """The bonnet and scuttle: arched sections, each (x, half width at the foot, foot, half width at the shoulder, shoulder, top)."""
    rows = []
    for x, w0, z0, w1, z1, top, lean in sections:
        half = [(x + lean * 0, w0, z0), (x, w0, z0 + (z1 - z0) * 0.45), (x, w1, z1 - 0.02), (x, w1 * 0.985, z1 + (top - z1) * 0.42), (x, w1 * 0.80, top - 0.012), (x, w1 * 0.42, top), (x, 0, top + 0.004)]
        half = [(a - lean * (c - z0), b, c) for a, b, c in half]
        rows.append(half + [(a, -b, c) for a, b, c in half[-2::-1]])
    p = spline(np.asarray(rows), n)
    p = np.stack([spline(q, 41) for q in p])
    k.grid(p, look)
    k.tube(p[:, 20] + V(0, 0, 0.001), 0.0045 if chrome else 0.003, chrome or seam, 6)
    for c in cuts:
        k.tube(p[int(c * (n - 1))], 0.003, seam, 5)
    for j in (7, 33):   # the hinge along each shoulder
        k.tube(p[:, j], 0.0026, seam, 5)
    if louvres:
        a, b, count, lo, hi = louvres
        for s in (3, 37):
            for i in range(count):
                t = a + (b - a) * i / (count - 1)
                u = t * (n - 1)
                i0 = int(u)
                col = p[i0] * (1 - u + i0) + p[min(i0 + 1, n - 1)] * (u - i0)
                half = col[:21] if s < 20 else col[20:][::-1]
                z = np.linspace(lo, hi, 7)
                q = np.stack([np.interp(z, half[:, 2], half[:, c]) for c in (0, 1)] + [z], 1)
                side = 1 if s < 20 else -1
                k.tube(q + V(0.004, 0.003 * side, 0), [0.001, 0.0055, 0.006, 0.006, 0.006, 0.0055, 0.001], look, 6)
                k.tube(q + V(-0.006, 0.001 * side, 0), [0.0006, 0.003, 0.0032, 0.0032, 0.0032, 0.003, 0.0006], seam, 4)
    return p


def apron(k, line, w, look, bow=0.10):
    """The valance under the grille: a rolled panel across the front, bowed forward in the middle."""
    q = spline(line, 12)
    k.grid([[(x - bow * (y / w) ** 2, y, z) for x, z in q] for y in np.linspace(-w, w, 15)], look)


def seat(k, x, y0, y1, z, look, back=0.52, deep=0.46, lean=0.22):
    """A bench or a chair of the car, stuffed and piped."""
    k.box(x - deep / 2, x + deep / 2, y0, y1, z - 0.13, z, look, 0.045)
    k.box(-0.055, 0.055, y0, y1, 0, back, look, 0.05, Matrix.Translation((x - deep / 2 + 0.01, 0, z - 0.03)) @ Matrix.Rotation(-lean, 4, "Y"))


def plate(k, at, wide, high, face, looks, car):
    """A number plate of the possession, white on black, with the place before the number as from 1935: in one line in front, in two behind. Which numbers were
    given out on Leros is not known, so each car has one drawn from the name of its own paint. The fasces and the cross of the real plates are left out."""
    text = f"RODI{' ' if face > 0 else chr(10)}{random.Random(car.name).randint(104, 896)}"
    dark, white = looks
    m = Matrix.Translation(at) @ Matrix.Rotation(0 if face > 0 else pi, 4, "Z")
    k.box(-0.003, 0.003, -wide / 2, wide / 2, -high / 2, high / 2, dark, 0.002, m)
    c = bpy.data.curves.new("Plate", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude, c.resolution_u = text, high * (0.62 if face > 0 else 0.44), "CENTER", "CENTER", 0.0006, 3
    o = bpy.data.objects.new("Plate", c)
    t = bpy.data.meshes.new_from_object(o)
    t.transform(m @ Matrix.Translation((0.0035, 0, 0)) @ Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Rotation(pi / 2, 4, "X"))
    k.take(t, [white])
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(c)
    bpy.data.meshes.remove(t)


def bumper(k, pts, looks, r=0.030, n=40):
    chrome, dark = looks
    p = spline(pts, n)
    k.tube(p, r, chrome, 10, flat=0.36, up=(1, 0, 0))
    return p


def coats(body, wings=None, roof=None, share=0.30):
    """The finishes of one car."""
    e = lambda h, tag: enamel(f"Enamel {h} {tag}", h, share)
    return dict(body=e(body, "a"), wings=e(wings or body, "b"), roof=e(roof or body, "c"), lining=dull("Car lining", "6d6350", 0.9, 0.0, scale=300), leather=dull("Car leather", "4b3426", 0.5, 0.0, bump=0.001, scale=90),
                glass=pane(), lens=lens(), seam=dull("Seam", "0f0e0d", 0.9, 0.15), trim=metal(), rubber=dull("Rubber" if share < 0.4 else "Rubber, dusty", "242220", 0.72, 0.24 if share < 0.4 else 0.55, 0.0, 0.62), dark=dull("Under parts", "1c1a18", 0.85, 0.30, 0.0, 0.6),
                steel=enamel("Wheel " + (wings or body), wings or body, 0.34, 0.0, 0.7, 0.34, 0.6), pale=enamel("Wheel pale", "c9bd9e", 0.35, 0.0, 0.7, 0.34, 0.6), white=dull("Plate letters", "d8d4c6", 0.6, 0.1),
                red=dull("Tail lamp", "6b1713", 0.25, 0.1))


def chassis(k, base, r, track, looks, rear, z=0.30, wide=0.36):
    """What shows below: frame, axles, springs, floor, sump and exhaust."""
    d = looks["dark"]
    a, b = base
    for s in (-1, 1):
        k.box(b - 0.45, a + 0.40, s * wide - 0.025, s * wide + 0.025, z - 0.02, z + 0.07, d, 0.01)
        for x in (a, b):
            k.tube([(x - 0.42, s * (wide + 0.02), z + 0.02), (x - 0.2, s * (wide + 0.02), r - 0.06), (x, s * (wide + 0.02), r - 0.075), (x + 0.2, s * (wide + 0.02), r - 0.06), (x + 0.42, s * (wide + 0.02), z + 0.02)], 0.022, d, 6)
    k.tube([(a, -track / 2, r), (a, -track / 4, r - 0.05), (a, track / 4, r - 0.05), (a, track / 2, r)], 0.025, d, 8)
    k.tube([(b, -track / 2, r), (b, track / 2, r)], 0.036, d, 10)
    k.turned([(0, -0.10), (0.08, -0.08), (0.115, 0), (0.08, 0.08), (0, 0.10)], d, (b, 0, r), (0, 1, 0), 16)
    k.box(a - 0.75, a + 0.08, -0.14, 0.14, z - 0.06, z + 0.30, d, 0.03)
    k.tube([(a - 0.5, 0.24, z), (b + 0.5, 0.26, z - 0.02), (rear, 0.28, z - 0.03)], 0.019, d, 8)
    k.box(b + 0.35, b + 0.8, 0.18, 0.32, z - 0.09, z + 0.03, d, 0.05)


def balilla(looks):
    """A four-door saloon of the 508 Balilla kind, 1934 to 1937: 3.52 m long, 1.40 m wide, 1.53 m high, wheelbase 2.25 m."""
    k, bench = Kit(), Bench()
    r, a, b, y, tyre = 0.322, 1.15, -1.15, 0.585, 0.112
    front = fillet([(0.300, 1.085), (0.205, 1.405), (-0.300, 1.405), (-0.300, 1.085)], [0.03, 0.05, 0.03, 0.03])
    back = fillet([(-0.375, 1.085), (-0.375, 1.405), (-0.880, 1.395), (-0.945, 1.085)], [0.03, 0.03, 0.12, 0.05])
    arch = np.array([(b + 0.385 * cos(t), r - 0.02 + 0.385 * sin(t)) for t in np.linspace(-0.6, pi + 0.6, 30)])
    screen = fillet([(-0.485, 1.105), (0.485, 1.105), (0.455, 1.405), (-0.455, 1.405)], 0.035)
    light = fillet([(-0.27, 1.16), (0.27, 1.16), (0.25, 1.365), (-0.25, 1.365)], 0.05)
    spec = dict(
        rings=[(0.36, 0.40, 0, 0.55, -1.56, 0.575, 12, 5), (0.50, 0.50, 0, 0.55, -1.64, 0.600, 12, 4.6), (0.80, 0.80, 0, 0.53, -1.62, 0.622, 12, 4.4), (0.99, 0.98, 0.0, 0.47, -1.53, 0.618, 12, 4.4),
               (1.035, 1.02, 0.0, 0.455, -1.51, 0.612, 12, 4.4), (1.06, 1.05, 0.0, 0.440, -1.49, 0.604, 12, 4.4), (1.22, 1.20, 0, 0.385, -1.44, 0.590, 12, 4.2), (1.40, 1.36, 0.01, 0.320, -1.34, 0.566, 10, 4.0),
               (1.500, 1.455, 0.03, 0.270, -1.24, 0.538, 7, 3.8), (1.545, 1.50, 0.035, 0.16, -1.10, 0.43, 5, 3.4), (1.555, 1.51, 0.04, 0.02, -0.96, 0.22, 4, 3), (1.558, 1.515, 0.04, -0.05, -0.90, 0.0, 4, 3)],
        belt=1.05,
        holes=[(front, 1, -1.2, 1.2), (back, 1, -1.2, 1.2), (arch, 1, -1.2, 1.2), (screen, 0, 0.10, 1.2), (light, 0, -2.4, -1.0)], arch=arch,
        doors=[(fillet([(0.385, 0.43), (0.385, 1.05), (0.262, 1.452), (-0.336, 1.460), (-0.336, 0.43)], [0.03, 0.0, 0.05, 0.02, 0.03]), True), (np.array([(-0.336, 1.460), (-0.93, 1.440), (-1.005, 1.05), (-1.005, 0.76), (-0.86, 0.62), (-0.79, 0.43), (-0.336, 0.43)]), False)],
        mouldings=[((1.045, 1.040, 1.030, 1.026), 0.44, None, 0.0095, "body"), ((1.018, 1.013, 1.004, 1.000), 0.44, None, 0.0040, "seam"), ((1.486, 1.494, 1.488, 1.462), 0.245, -1.10, 0.0065, "body")],
        grain=(164, 56))
    spec["roof from"] = 1.062 if looks["roof"] is not looks["body"] else 9.0
    coach(k, bench, spec, looks)
    sheet = bonnet(k, [(0.30, 0.603, 0.46, 0.606, 0.93, 1.082, 0), (0.42, 0.592, 0.46, 0.594, 0.93, 1.088, 0), (0.56, 0.548, 0.46, 0.548, 0.92, 1.080, 0), (0.80, 0.425, 0.47, 0.430, 0.89, 1.058, 0.02), (1.08, 0.315, 0.48, 0.325, 0.86, 1.035, 0.06), (1.33, 0.235, 0.48, 0.255, 0.84, 1.012, 0.10)],
           looks["body"], looks["seam"], (0.50, 0.84, 17, 0.60, 0.84), chrome=looks["trim"], cuts=(0.40,))
    half = shield(0.986, 0.440, 0.228, 0.150, 0.34)
    at = grille(k, 1.400, half, 0.115, 0.13, looks["body"], looks["trim"], looks["dark"], 11)
    shell = cowl(k, sheet, at, half, looks["body"], looks["seam"], looks["trim"])
    k.turned([(0, -0.004), (0.021, -0.003), (0.022, 0.003), (0.012, 0.008), (0, 0.010)], looks["trim"], tuple(shell[6, 20]), (0.12, 0, 1), 18)
    # Wings: over the front wheel and down to the running board; over the back wheel to the tail.
    side = k.mark()
    wing(k, [(1.545, 0.400), (1.555, 0.545), (1.44, 0.700), (1.20, 0.760), (0.93, 0.715), (0.70, 0.520), (0.55, 0.385), (0.40, 0.350)],
         [[(0.27, -0.03), (0.38, 0.0), (0.52, 0.012), (0.64, 0.0), (0.698, -0.035), (0.700, -0.060), (0.692, -0.070)],
          [(0.24, -0.02), (0.36, 0.0), (0.52, 0.018), (0.64, 0.002), (0.702, -0.045), (0.704, -0.090), (0.698, -0.105)],
          [(0.25, 0.00), (0.35, -0.02), (0.50, 0.022), (0.64, 0.005), (0.704, -0.055), (0.706, -0.115), (0.700, -0.135)],
          [(0.30, 0.02), (0.38, -0.03), (0.50, 0.020), (0.64, 0.005), (0.704, -0.055), (0.706, -0.125), (0.700, -0.145)],
          [(0.38, 0.01), (0.44, -0.03), (0.52, 0.012), (0.64, 0.005), (0.704, -0.050), (0.706, -0.105), (0.700, -0.125)],
          [(0.46, 0.00), (0.52, -0.01), (0.58, 0.006), (0.65, 0.002), (0.702, -0.030), (0.704, -0.060), (0.700, -0.075)],
          [(0.54, 0.00), (0.57, 0.000), (0.61, 0.002), (0.66, 0.000), (0.700, -0.012), (0.702, -0.028), (0.698, -0.038)],
          [(0.56, 0.00), (0.59, 0.000), (0.62, 0.000), (0.66, 0.000), (0.698, -0.004), (0.700, -0.020), (0.696, -0.030)]], looks["wings"], looks["dark"], 54, skirt=0.62)
    wing(k, [(-0.66, 0.350), (-0.74, 0.440), (-0.80, 0.640), (-0.98, 0.770), (-1.22, 0.785), (-1.46, 0.700), (-1.60, 0.540), (-1.68, 0.400)],
         [[(0.56, 0), (0.60, 0), (0.64, 0.002), (0.67, 0.0), (0.698, -0.010), (0.700, -0.025), (0.696, -0.032)],
          [(0.56, 0), (0.60, 0), (0.64, 0.004), (0.68, 0.0), (0.702, -0.030), (0.704, -0.060), (0.700, -0.070)],
          [(0.58, 0), (0.60, -0.005), (0.63, 0.006), (0.68, 0.0), (0.704, -0.040), (0.706, -0.090), (0.700, -0.105)],
          [(0.58, -0.005), (0.60, -0.008), (0.63, 0.008), (0.68, 0.002), (0.705, -0.045), (0.707, -0.105), (0.701, -0.125)],
          [(0.57, -0.005), (0.59, -0.008), (0.63, 0.008), (0.68, 0.002), (0.705, -0.045), (0.707, -0.105), (0.701, -0.125)],
          [(0.52, -0.005), (0.56, -0.008), (0.62, 0.006), (0.68, 0.0), (0.704, -0.040), (0.706, -0.095), (0.700, -0.112)],
          [(0.44, 0), (0.52, -0.004), (0.60, 0.004), (0.67, 0.0), (0.701, -0.030), (0.703, -0.070), (0.697, -0.085)],
          [(0.42, 0), (0.50, 0), (0.60, 0.002), (0.66, 0.0), (0.697, -0.020), (0.699, -0.045), (0.694, -0.055)]], looks["wings"], looks["dark"], 50)
    k.box(-0.68, 0.42, 0.555, 0.700, 0.318, 0.346, looks["wings"], 0.010)
    for i in range(7):
        k.box(-0.66, 0.40, 0.575 + i * 0.0165, 0.583 + i * 0.0165, 0.345, 0.351, looks["rubber"])
    k.box(-0.70, 0.44, 0.545, 0.560, 0.345, 0.43, looks["wings"])
    wheel(k, a, y, r, tyre, 1, (looks["rubber"], looks["steel"], looks["trim"]), 0.655, 10)
    wheel(k, b, y, r, tyre, 1, (looks["rubber"], looks["steel"], looks["trim"]), 0.655, 10, spin=0.1)
    lamp_head(k, 1.345, 0.330, 0.800, 0.092, (looks["trim"], looks["trim"], looks["lens"]))
    k.tube([(1.290, 0.24, 0.735), (1.290, 0.330, 0.725), (1.290, 0.330, 0.77)], 0.013, looks["trim"], 8)
    k.turned([(0, -0.055), (0.018, -0.045), (0.026, -0.01), (0.027, 0.0), (0.020, 0.012), (0, 0.018)], looks["trim"], (1.335, 0.585, 0.775), (1, 0, 0), 14)
    k.tube([(1.30, 0.585, 0.72), (1.31, 0.585, 0.76)], 0.007, looks["trim"], 6)
    for x, d in ((-0.270, -1), (-0.405, -1)):   # door handles
        k.tube([(x, 0.612, 0.955), (x, 0.648, 0.955)], 0.007, looks["trim"], 6)
        k.tube([(x + 0.014, 0.649, 0.956), (x - 0.03, 0.652, 0.955), (x - 0.085, 0.646, 0.951)], [0.0075, 0.0085, 0.006], looks["trim"], 7)
    for x in (0.375, -0.985):
        for z in (0.62, 0.93):
            k.turned([(0.0, -0.028), (0.0075, -0.027), (0.0075, 0.027), (0, 0.028)], looks["body"], (x, 0.622, z), (0, 0, 1), 8)
    k.turned([(0, -0.05), (0.024, -0.045), (0.026, 0), (0.022, 0.010), (0, 0.014)], lambda i: looks["trim"] if i < 2 else looks["red"], (-1.655, 0.56, 0.60), (-1, 0, 0), 14)
    k.twin(*side)
    # Tail: spare wheel, plate, bumpers, tank apron.
    m = Kit()
    wheel(m, 0, 0, 0.318, 0.108, 1, (looks["rubber"], looks["steel"], looks["trim"]), 0.655, 10)
    turn = np.array(Matrix.Translation((-1.700, 0.0, 0.735)) @ Matrix.Rotation(radians(9), 4, "Y") @ Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Translation((0, 0, -0.318)))
    vv = np.concatenate(m.v)
    k.add((np.c_[vv, np.ones(len(vv))] @ turn.T)[:, :3], m.f, [m.looks[i] for i in m.m])
    k.box(-1.70, -1.52, -0.44, 0.44, 0.33, 0.44, looks["wings"], 0.04)
    apron(k, [(1.370, 0.452), (1.43, 0.436), (1.505, 0.425), (1.550, 0.38), (1.535, 0.31), (1.46, 0.28)], 0.36, looks["wings"])
    plate(k, (1.600, 0.0, 0.440), 0.30, 0.075, 1, (looks["dark"], looks["white"]), looks["body"])
    plate(k, (-1.735, 0.44, 0.565), 0.24, 0.13, -1, (looks["dark"], looks["white"]), looks["body"])
    bumper(k, [(1.42, -0.66, 0.42), (1.58, -0.52, 0.42), (1.655, -0.25, 0.42), (1.665, 0, 0.42), (1.655, 0.25, 0.42), (1.58, 0.52, 0.42), (1.42, 0.66, 0.42)], (looks["trim"], looks["dark"]))
    bumper(k, [(-1.72, 0.66, 0.42), (-1.86, 0.50, 0.42), (-1.90, 0.25, 0.42), (-1.905, 0, 0.42), (-1.90, -0.25, 0.42), (-1.86, -0.50, 0.42), (-1.72, -0.66, 0.42)], (looks["trim"], looks["dark"]))
    for s in (-1, 1):
        k.tube([(1.35, s * 0.33, 0.36), (1.645, s * 0.27, 0.42)], 0.016, looks["dark"], 6)
        k.tube([(-1.45, s * 0.33, 0.36), (-1.885, s * 0.30, 0.42)], 0.016, looks["dark"], 6)
        k.box(0.300, 0.335, s * 0.23 - 0.022, s * 0.23 + 0.022, 1.412, 1.432, looks["dark"], 0.006)
        k.tube([(0.332, s * 0.23, 1.420), (0.392, s * 0.23 - 0.05, 1.300)], 0.0035, looks["trim"], 5)
        k.tube([(0.362, s * 0.23 - 0.030, 1.385), (0.408, s * 0.23 - 0.064, 1.215)], 0.0045, looks["dark"], 5)
    inside(k, looks, 0.02, -0.72, 0.74, 0.30, 0.52)
    chassis(k, (a, b), r, 2 * y, looks, -1.75)
    bench.close()
    size = Kit()
    size.join(k, lambda v: np.asarray(v) * (0.976, 1, 0.976))                # drawn a little large; the wheels stay round
    return size.object("Car • Balilla type saloon")


def inside(k, looks, x1, x2, z, front, w, rhd=False):
    """Seats, wheel, dash and floor, seen darkly through the glass."""
    seat(k, x1 - 0.06, 0.04, w - 0.02, z, looks["leather"])
    seat(k, x1 - 0.06, -w + 0.02, -0.04, z, looks["leather"])
    seat(k, x2, -w, w, z + 0.02, looks["leather"], 0.50)
    k.box(front - 0.02, front + 0.03, -w, w, 0.90, 1.075, looks["leather"], 0.02)
    d = -1 if rhd else 1
    c, n = V(front - 0.20, d * 0.27, 0.985), V(cos(radians(48)), 0, -sin(radians(48)))   # the wheel leans back towards the driver
    u = np.cross(n, (0, 1, 0))
    k.tube([c + 0.20 * (cos(t) * u + sin(t) * V(0, 1, 0)) for t in np.linspace(0, 2 * pi, 37)[:-1]], 0.011, looks["dark"], 7, True)
    for t in (0.3, 0.3 + 2 * pi / 3, 0.3 + 4 * pi / 3):
        k.tube([c + n * 0.03, c + 0.20 * (cos(t) * u + sin(t) * V(0, 1, 0))], 0.006, looks["trim"], 5)
    k.tube([c, c + n * 0.5], 0.018, looks["dark"], 8)
    k.box(x2 - 0.45, front + 0.45, -w, w, 0.34, 0.37, looks["dark"])
    k.box(front + 0.16, front + 0.19, -w, w, 0.36, 1.02, looks["dark"])


def millecento(looks):
    """A saloon of the 508 C (1100) and 1500 kind, 1936 to 1938: 4.03 m long, 1.48 m wide, 1.55 m high, wheelbase 2.42 m.

    Raked rounded grille, lamps faired in between bonnet and wing, sloping tail that carries the spare wheel."""
    k, bench = Kit(), Bench()
    r, a, b, y, tyre = 0.325, 1.235, -1.185, 0.615, 0.130
    front = fillet([(0.330, 1.070), (0.145, 1.375), (-0.300, 1.390), (-0.300, 1.070)], [0.03, 0.06, 0.03, 0.03])
    back = fillet([(-0.375, 1.070), (-0.375, 1.390), (-0.800, 1.375), (-1.025, 1.215), (-1.040, 1.070)], [0.03, 0.03, 0.18, 0.12, 0.05])
    arch = np.array([(b + 0.385 * cos(t), r - 0.02 + 0.385 * sin(t)) for t in np.linspace(-0.6, pi + 0.6, 30)])
    screen = fillet([(-0.515, 1.100), (0.515, 1.100), (0.455, 1.385), (-0.455, 1.385)], 0.05)
    light = fillet([(-0.29, 1.155), (0.29, 1.155), (0.25, 1.335), (-0.25, 1.335)], 0.075)
    spec = dict(
        rings=[(0.35, 0.37, 0, 0.60, -1.90, 0.590, 10, 3.6), (0.48, 0.48, 0, 0.60, -1.955, 0.630, 10, 3.2), (0.72, 0.70, 0, 0.58, -1.90, 0.655, 10, 3.0), (0.95, 0.90, 0.0, 0.53, -1.78, 0.655, 10, 3.0),
               (1.015, 0.955, 0.0, 0.505, -1.735, 0.648, 10, 3.0), (1.045, 0.985, 0.0, 0.485, -1.705, 0.640, 10, 3.0), (1.19, 1.12, 0.01, 0.400, -1.590, 0.620, 9, 3.0), (1.355, 1.265, 0.035, 0.285, -1.420, 0.580, 8, 3.0),
               (1.470, 1.370, 0.055, 0.180, -1.240, 0.520, 6, 3.0), (1.515, 1.425, 0.060, 0.05, -1.06, 0.40, 4.5, 3), (1.525, 1.445, 0.062, -0.08, -0.92, 0.20, 4, 3), (1.528, 1.450, 0.062, -0.13, -0.86, 0.0, 4, 3)],
        belt=1.02,
        holes=[(front, 1, -1.2, 1.2), (back, 1, -1.2, 1.2), (arch, 1, -1.2, 1.2), (screen, 0, 0.05, 1.2), (light, 0, -2.4, -0.95)], arch=arch,
        doors=[(fillet([(0.430, 0.42), (0.430, 1.03), (0.190, 1.425), (-0.336, 1.445), (-0.336, 0.42)], [0.05, 0.02, 0.07, 0.02, 0.03]), True), (np.array([(-0.336, 1.445), (-0.84, 1.418), (-1.095, 1.225), (-1.105, 1.03), (-1.09, 0.84), (-0.93, 0.72), (-0.82, 0.55), (-0.80, 0.42), (-0.336, 0.42)]), False)],
        mouldings=[((1.030, 1.015, 0.985, 0.945), 0.46, None, 0.0075, "body"), ((1.006, 0.991, 0.962, 0.922), 0.46, None, 0.0038, "seam"), ((1.440, 1.476, 1.470, 1.420), 0.165, -0.96, 0.0065, "body")],
        grain=(164, 56))
    spec["roof from"] = 1.045 if looks["roof"] is not looks["body"] else 9.0
    coach(k, bench, spec, looks)
    sheet = bonnet(k, [(0.32, 0.638, 0.46, 0.640, 0.92, 1.070, 0), (0.45, 0.622, 0.46, 0.624, 0.92, 1.078, 0), (0.62, 0.560, 0.46, 0.562, 0.90, 1.070, 0), (0.92, 0.420, 0.47, 0.430, 0.87, 1.045, 0.05), (1.24, 0.305, 0.48, 0.320, 0.83, 1.005, 0.15), (1.50, 0.215, 0.47, 0.240, 0.79, 0.965, 0.24)],
           looks["body"], looks["seam"], (0.52, 0.80, 11, 0.68, 0.82), chrome=looks["trim"], cuts=(0.42,))
    half = shield(0.918, 0.405, 0.212, 0.120, 0.42, square=2.2)
    at = grille(k, 1.640, half, 0.30, 0.20, looks["body"], looks["trim"], looks["dark"], 21, 0.009, True, slats=True, cross=0.24)
    cowl(k, sheet, at, half, looks["body"], looks["seam"], looks["trim"], 0.026)
    side = k.mark()
    wing(k, [(1.690, 0.390), (1.715, 0.545), (1.60, 0.715), (1.33, 0.785), (1.03, 0.745), (0.78, 0.560), (0.62, 0.395), (0.46, 0.345)],
         [[(0.22, -0.04), (0.36, -0.005), (0.52, 0.020), (0.68, -0.015), (0.735, -0.075), (0.738, -0.110), (0.728, -0.125)],
          [(0.20, -0.03), (0.34, -0.005), (0.52, 0.030), (0.69, -0.010), (0.740, -0.090), (0.743, -0.150), (0.734, -0.168)],
          [(0.22, -0.01), (0.34, -0.015), (0.52, 0.034), (0.69, -0.005), (0.742, -0.095), (0.745, -0.170), (0.736, -0.190)],
          [(0.28, 0.01), (0.38, -0.020), (0.53, 0.030), (0.69, -0.005), (0.742, -0.095), (0.745, -0.170), (0.736, -0.190)],
          [(0.38, 0.00), (0.45, -0.020), (0.55, 0.020), (0.69, 0.000), (0.742, -0.080), (0.745, -0.145), (0.736, -0.165)],
          [(0.50, 0.00), (0.55, -0.010), (0.61, 0.008), (0.69, 0.000), (0.741, -0.045), (0.743, -0.085), (0.736, -0.100)],
          [(0.57, 0.00), (0.60, 0.000), (0.64, 0.002), (0.69, 0.000), (0.738, -0.018), (0.740, -0.038), (0.734, -0.048)],
          [(0.58, 0.00), (0.61, 0.000), (0.64, 0.000), (0.69, 0.000), (0.735, -0.005), (0.738, -0.022), (0.732, -0.032)]], looks["wings"], looks["dark"], 56, skirt=0.62)
    wing(k, [(-0.68, 0.345), (-0.76, 0.450), (-0.83, 0.670), (-1.03, 0.800), (-1.30, 0.805), (-1.58, 0.690), (-1.79, 0.520), (-1.90, 0.385)],
         [[(0.57, 0), (0.62, 0), (0.67, 0.002), (0.71, 0.0), (0.735, -0.012), (0.738, -0.030), (0.732, -0.040)],
          [(0.58, 0), (0.62, 0), (0.67, 0.004), (0.71, -0.002), (0.739, -0.040), (0.742, -0.075), (0.735, -0.090)],
          [(0.61, 0), (0.63, -0.005), (0.67, 0.010), (0.715, 0.0), (0.742, -0.060), (0.745, -0.130), (0.736, -0.150)],
          [(0.62, -0.005), (0.64, -0.008), (0.68, 0.014), (0.72, 0.0), (0.744, -0.075), (0.747, -0.160), (0.738, -0.180)],
          [(0.61, -0.005), (0.63, -0.008), (0.67, 0.014), (0.72, 0.0), (0.744, -0.075), (0.747, -0.160), (0.738, -0.180)],
          [(0.54, -0.005), (0.58, -0.008), (0.65, 0.012), (0.71, 0.0), (0.742, -0.065), (0.745, -0.140), (0.736, -0.160)],
          [(0.44, 0), (0.52, -0.004), (0.62, 0.008), (0.70, -0.004), (0.735, -0.050), (0.738, -0.105), (0.730, -0.120)],
          [(0.40, 0), (0.50, 0), (0.61, 0.004), (0.69, -0.004), (0.728, -0.035), (0.731, -0.070), (0.724, -0.082)]], looks["wings"], looks["dark"], 52)
    k.box(-0.70, 0.48, 0.575, 0.738, 0.312, 0.341, looks["wings"], 0.010)
    for i in range(8):
        k.box(-0.68, 0.46, 0.600 + i * 0.0165, 0.608 + i * 0.0165, 0.340, 0.346, looks["rubber"])
    k.box(-0.72, 0.50, 0.570, 0.585, 0.338, 0.42, looks["wings"])
    disc = looks["pale"] if looks.get("pale wheels") else looks["steel"]
    wheel(k, a, y, r, tyre, 1, (looks["rubber"], disc, looks["trim"]), 0.60, 12)
    wheel(k, b, y, r, tyre, 1, (looks["rubber"], disc, looks["trim"]), 0.60, 12, spin=0.1)
    # The lamp grows out of the valley between bonnet and wing as one long pod.
    lamp_head(k, 1.560, 0.385, 0.735, 0.096, (looks["wings"], looks["trim"], looks["lens"]), 0.44, 0.03)
    k.box(1.18, 1.50, 0.350, 0.420, 0.60, 0.70, looks["wings"], 0.03)
    for x in (-0.265, -0.410):
        k.tube([(x, 0.645, 0.930), (x, 0.682, 0.930)], 0.007, looks["trim"], 6)
        k.tube([(x + 0.014, 0.683, 0.931), (x - 0.03, 0.686, 0.930), (x - 0.090, 0.680, 0.926)], [0.0075, 0.0085, 0.006], looks["trim"], 7)
    k.turned([(0, -0.07), (0.022, -0.055), (0.030, 0), (0.024, 0.012), (0, 0.017)], lambda i: looks["wings"] if i < 2 else looks["red"], (-1.79, 0.62, 0.60), (-1, 0, 0), 14)
    k.twin(*side)
    m = Kit()
    wheel(m, 0, 0, 0.315, 0.125, 1, (looks["rubber"], disc, looks["trim"]), 0.60, 12)
    turn = np.array(Matrix.Translation((-1.862, 0.0, 0.780)) @ Matrix.Rotation(radians(24), 4, "Y") @ Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Translation((0, 0, -0.315)))
    vv = np.concatenate(m.v)
    k.add((np.c_[vv, np.ones(len(vv))] @ turn.T)[:, :3], m.f, [m.looks[i] for i in m.m])
    k.box(-1.93, -1.70, -0.46, 0.46, 0.32, 0.43, looks["wings"], 0.045)
    apron(k, [(1.60, 0.425), (1.67, 0.412), (1.735, 0.395), (1.765, 0.35), (1.74, 0.29), (1.66, 0.26)], 0.36, looks["wings"])
    plate(k, (1.775, 0.0, 0.420), 0.30, 0.075, 1, (looks["dark"], looks["white"]), looks["body"])
    plate(k, (-1.985, 0.46, 0.565), 0.24, 0.13, -1, (looks["dark"], looks["white"]), looks["body"])
    bumper(k, [(1.56, -0.71, 0.41), (1.75, -0.56, 0.41), (1.825, -0.27, 0.41), (1.835, 0, 0.41), (1.825, 0.27, 0.41), (1.75, 0.56, 0.41), (1.56, 0.71, 0.41)], (looks["trim"], looks["dark"]), 0.034)
    bumper(k, [(-1.93, 0.71, 0.41), (-2.10, 0.54, 0.41), (-2.145, 0.27, 0.41), (-2.15, 0, 0.41), (-2.145, -0.27, 0.41), (-2.10, -0.54, 0.41), (-1.93, -0.71, 0.41)], (looks["trim"], looks["dark"]), 0.034)
    for s in (-1, 1):
        k.tube([(1.50, s * 0.33, 0.35), (1.81, s * 0.28, 0.41)], 0.017, looks["dark"], 6)
        k.tube([(-1.65, s * 0.35, 0.35), (-2.13, s * 0.31, 0.41)], 0.017, looks["dark"], 6)
        k.tube([(0.475, s * 0.21 - 0.02, 1.105), (0.440, s * 0.21 - 0.20, 1.18)], 0.0035, looks["dark"], 5)
    inside(k, looks, 0.02, -0.80, 0.72, 0.36, 0.56)
    chassis(k, (a, b), r, 2 * y, looks, -1.98)
    bench.close()
    return k.object("Car • 1100 type saloon")


def truck(looks):
    """A light truck of the 618 kind, 1934 to 1937, as in the ceremony photograph: tall divided shield grille, pressed cab, dropside body.

    4.85 m long, 1.86 m wide, 2.06 m to the cab roof, wheelbase 3.00 m."""
    k, bench = Kit(), Bench()
    r, a, b, y, tyre = 0.405, 1.62, -1.38, 0.72, 0.165
    door = fillet([(0.560, 1.415), (0.485, 1.850), (-0.045, 1.850), (-0.045, 1.415)], [0.04, 0.07, 0.04, 0.04])
    screen = fillet([(-0.590, 1.425), (0.590, 1.425), (0.545, 1.850), (-0.545, 1.850)], 0.05)
    light = fillet([(-0.30, 1.50), (0.30, 1.50), (0.30, 1.78), (-0.30, 1.78)], 0.05)
    spec = dict(
        rings=[(0.62, 0.62, 0, 0.76, -0.30, 0.690, 12, 12), (0.72, 0.72, 0, 0.76, -0.31, 0.715, 12, 12), (1.10, 1.10, 0, 0.74, -0.31, 0.735, 12, 12), (1.34, 1.34, 0, 0.71, -0.31, 0.728, 12, 11),
               (1.375, 1.375, 0, 0.695, -0.305, 0.722, 12, 11), (1.40, 1.40, 0, 0.680, -0.30, 0.715, 12, 11), (1.62, 1.62, 0, 0.630, -0.295, 0.700, 12, 10), (1.86, 1.86, 0.0, 0.575, -0.285, 0.672, 11, 10),
               (1.985, 1.975, 0.015, 0.545, -0.265, 0.632, 7, 8), (2.040, 2.030, 0.025, 0.42, -0.19, 0.50, 5, 5), (2.055, 2.045, 0.03, 0.27, -0.03, 0.24, 4, 4), (2.058, 2.048, 0.03, 0.22, 0.02, 0.0, 4, 4)],
        belt=1.40, holes=[(door, 1, -1.2, 1.2), (screen, 0, 0.40, 1.4), (light, 0, -1.0, 0.0)],
        doors=[(fillet([(0.655, 0.70), (0.655, 1.40), (0.545, 1.905), (-0.110, 1.905), (-0.110, 0.70)], [0.04, 0, 0.06, 0.04, 0.04]), True)],
        mouldings=[((1.385, 1.385), 0.67, None, 0.009, "body"), ((1.360, 1.360), 0.68, None, 0.004, "seam"), ((1.945, 1.95), 0.52, -0.22, 0.008, "body")], grain=(150, 56))
    coach(k, bench, spec, looks)
    sheet = bonnet(k, [(0.55, 0.715, 0.74, 0.718, 1.24, 1.408, 0), (0.70, 0.690, 0.74, 0.692, 1.24, 1.415, 0), (0.88, 0.610, 0.74, 0.614, 1.22, 1.408, 0), (1.22, 0.450, 0.74, 0.462, 1.18, 1.385, 0.02), (1.60, 0.335, 0.72, 0.350, 1.15, 1.360, 0.05), (1.96, 0.262, 0.70, 0.282, 1.12, 1.335, 0.08)],
           looks["body"], looks["seam"], (0.48, 0.82, 12, 0.84, 1.10), cuts=(0.38,))
    half = shield(1.306, 0.520, 0.250, 0.165, 0.24)
    at = grille(k, 2.055, half, 0.095, 0.16, looks["body"], looks["trim"], looks["dark"], 12, 0.013)
    cowl(k, sheet, at, half, looks["body"], looks["seam"])
    side = k.mark()
    wing(k, [(2.085, 0.560), (2.110, 0.690), (2.00, 0.880), (1.70, 0.965), (1.36, 0.920), (1.10, 0.745), (0.93, 0.590), (0.76, 0.540)],
         [[(0.30, -0.03), (0.45, 0.0), (0.62, 0.012), (0.76, 0.0), (0.830, -0.035), (0.833, -0.065), (0.824, -0.078)],
          [(0.27, -0.02), (0.42, 0.0), (0.62, 0.020), (0.77, 0.004), (0.834, -0.045), (0.837, -0.095), (0.828, -0.110)],
          [(0.29, 0.00), (0.42, -0.02), (0.62, 0.026), (0.77, 0.006), (0.835, -0.055), (0.838, -0.115), (0.829, -0.132)],
          [(0.34, 0.02), (0.45, -0.03), (0.62, 0.024), (0.77, 0.006), (0.835, -0.055), (0.838, -0.115), (0.829, -0.132)],
          [(0.43, 0.01), (0.52, -0.03), (0.63, 0.016), (0.77, 0.006), (0.835, -0.050), (0.838, -0.100), (0.829, -0.116)],
          [(0.55, 0.00), (0.61, -0.01), (0.68, 0.008), (0.78, 0.002), (0.834, -0.030), (0.836, -0.060), (0.829, -0.072)],
          [(0.64, 0.00), (0.68, 0.000), (0.72, 0.002), (0.78, 0.000), (0.832, -0.012), (0.834, -0.030), (0.828, -0.040)],
          [(0.66, 0.00), (0.69, 0.000), (0.72, 0.000), (0.78, 0.000), (0.830, -0.004), (0.832, -0.020), (0.826, -0.030)]], looks["wings"], looks["dark"], 54, skirt=0.62)
    k.box(-0.36, 0.78, 0.640, 0.832, 0.500, 0.535, looks["wings"], 0.010)
    for i in range(9):
        k.box(-0.34, 0.76, 0.665 + i * 0.0165, 0.673 + i * 0.0165, 0.534, 0.540, looks["rubber"])
    k.box(-0.36, 0.78, 0.635, 0.650, 0.53, 0.64, looks["wings"])
    trio = (looks["rubber"], looks["steel"], looks["trim"])
    wheel(k, a, y, r, tyre, 1, trio, 0.62, 8, 0.095)
    wheel(k, b, y - 0.02, r, tyre, 1, trio, 0.62, 8, 0.095, -0.03)
    lamp_head(k, 1.985, 0.430, 1.010, 0.108, (looks["wings"], looks["trim"], looks["lens"]), 0.18)
    k.tube([(1.92, 0.27, 0.930), (1.92, 0.430, 0.915), (1.92, 0.430, 0.98)], 0.015, looks["wings"], 8)
    k.tube([(-0.02, 0.715, 1.235), (-0.02, 0.760, 1.235)], 0.008, looks["trim"], 6)
    k.tube([(0.0, 0.762, 1.236), (-0.04, 0.765, 1.235), (-0.10, 0.758, 1.231)], [0.008, 0.009, 0.007], looks["trim"], 7)
    for z in (0.90, 1.30):
        k.turned([(0.0, -0.032), (0.009, -0.031), (0.009, 0.031), (0, 0.032)], looks["body"], (0.655, 0.736, z), (0, 0, 1), 8)
    # Back mudguard, flat and plain.
    wing(k, [(-0.88, 0.66), (-0.95, 0.80), (-1.13, 0.905), (-1.38, 0.925), (-1.63, 0.905), (-1.81, 0.80), (-1.88, 0.66)], [[(0.60, 0), (0.66, 0.0), (0.72, 0.003), (0.80, 0.0), (0.835, -0.006), (0.838, -0.020), (0.832, -0.030)]] * 7, looks["wings"], looks["dark"], 30)
    k.twin(*side)
    # The load body: bearers, floor, dropsides of three boards with iron straps, hoops left off.
    wood = pick("Truck boards", lambda full: M.boards(full, hexa="6f7a68", rough=0.75))
    raw = pick("Truck floor", lambda full: M.boards(full, hexa="8d7655", rough=0.85))
    x0, x1, w, z = -2.62, -0.42, 0.905, 1.02
    for s in (-0.40, 0.40):
        k.box(x0 + 0.05, x1 + 0.10, s - 0.05, s + 0.05, 0.84, 0.94, looks["dark"], 0.006)
    for x in np.linspace(x0 + 0.12, x1 - 0.10, 5):
        k.box(x - 0.035, x + 0.035, -w, w, 0.935, z - 0.022, wood, 0.005)
    n = 11
    for i in range(n):
        k.box(x0, x1, -w + 2 * w * i / n + 0.003, -w + 2 * w * (i + 1) / n - 0.003, z - 0.022, z, raw, 0.002)
    for i in range(3):
        lo, hi = z + 0.012 + i * 0.128, z + 0.012 + i * 0.128 + 0.122
        for s in (-1, 1):
            k.box(x0, x1, min(s * w, s * (w - 0.026)), max(s * w, s * (w - 0.026)), lo, hi, wood, 0.004)
        k.box(x0 - 0.002, x0 + 0.024, -w + 0.028, w - 0.028, lo, hi, wood, 0.004)
        k.box(x1 - 0.024, x1 + 0.002, -w + 0.028, w - 0.028, lo, hi + (0.10 if i == 2 else 0), wood, 0.004)
    strap = iron("Truck straps", "3b3f3a")
    for s in (-1, 1):
        for x in np.linspace(x0 + 0.05, x1 - 0.05, 4):
            k.box(x - 0.022, x + 0.022, min(s * (w + 0.001), s * (w + 0.008)), max(s * (w + 0.001), s * (w + 0.008)), z - 0.05, z + 0.40, strap, 0.002)
    for v in np.linspace(-0.62, 0.62, 3):
        k.box(x0 - 0.010, x0 - 0.002, v - 0.022, v + 0.022, z - 0.05, z + 0.40, strap, 0.002)
    apron(k, [(1.98, 0.535), (2.05, 0.520), (2.10, 0.500), (2.125, 0.46), (2.10, 0.42), (2.02, 0.40)], 0.36, looks["wings"])
    k.box(2.112, 2.118, -0.20, 0.20, 0.440, 0.520, looks["white"], 0.002)   # the photograph shows a pale plate low down; it is left blank
    k.box(-2.703, -2.697, 0.42, 0.68, 0.725, 0.875, looks["white"], 0.002)
    for s in (-1, 1):
        k.tube([(1.75, s * 0.38, 0.50), (2.08, s * 0.36, 0.49), (2.11, s * 0.36, 0.46)], 0.024, looks["dark"], 6)
        k.box(-2.65, 0.2, s * 0.38 - 0.03, s * 0.38 + 0.03, 0.62, 0.76, looks["dark"], 0.01)
    k.tube([(0.665, 0.24, 1.83), (0.690, 0.18, 1.56)], 0.004, looks["dark"], 5)
    seat(k, 0.05, -0.62, 0.62, 1.00, looks["leather"], 0.50)
    c, nn = V(0.30, 0.34, 1.30), V(cos(radians(55)), 0, -sin(radians(55)))
    u = np.cross(nn, (0, 1, 0))
    k.tube([c + 0.215 * (cos(t) * u + sin(t) * V(0, 1, 0)) for t in np.linspace(0, 2 * pi, 37)[:-1]], 0.012, looks["dark"], 7, True)
    k.tube([c, c + nn * 0.6], 0.02, looks["dark"], 8)
    k.box(0.55, 0.62, -0.66, 0.66, 1.20, 1.395, looks["leather"], 0.02)
    k.box(-0.28, 0.80, -0.68, 0.68, 0.62, 0.65, looks["dark"])
    k.box(0.72, 0.75, -0.66, 0.66, 0.64, 1.34, looks["dark"])
    chassis(k, (a, b), r, 2 * y, looks, -2.2, 0.48, 0.38)
    bench.close()
    return k.object("Car • Light truck")


# Colours that Italian cars of the time were sold in: mostly black, then deep blue, grey-green, and a two-tone cream.
FINISHES = dict(black=("121314",), blue=("16202f",), green=("4d524a",), cream=("c6b894", "191817"), grey=("84867a",))


# Where the axles stand along each kind of car, and half its track, in metres: what town.py needs to set it on a sloping road.
WHEELS = {"balilla": (1.122, -1.122, 0.585), "millecento": (1.235, -1.185, 0.615), "truck": (1.62, -1.38, 0.71)}


def cars(which=None):
    """The vehicles, by name, each a list with one object. Lend their meshes to as many linked copies as wanted.

    balilla black, balilla green, balilla cream, millecento blue, millecento black, millecento cream, truck grey."""
    made = {}
    for name in which or ("balilla black", "balilla green", "balilla cream", "millecento blue", "millecento black", "millecento cream", "truck grey"):
        kind, colour = name.split()
        body, *rest = FINISHES[colour]
        looks = coats(body, rest[0] if rest else None, None if kind == "millecento" or not rest else rest[0], 0.46 if kind == "truck" else 0.30)
        looks["pale wheels"] = colour == "cream"
        o = dict(balilla=balilla, millecento=millecento, truck=truck)[kind](looks)
        o.name = o.data.name = "Life • " + name.capitalize()
        made[name] = [o]
    return made


# ---------------------------------------------------------------- bicycle and handcart

def bicycle(lady=False, colour="1b1c1d", steer=34.0, lean=0.0, stand="rear"):
    """A parked roadster with 28-inch wheels and rod brakes, 1.80 m long, facing +x with its wheels on z = 0.

    steer    how far the front wheel has fallen to one side, in degrees, + to the rider's left. The bars, fork, guard and lamp go with it.
             Nobody's wheel stays straight when the bicycle is let go.
    lean     degrees, + to the rider's right
    stand    "rear", two legs from the back axle that lift the wheel off the ground; "side", a prop on the left, so lean is negative;
             None when it leans against something"""
    k, front = Kit(), Kit()     # front is all that turns with the bars
    paint, chrome, rubber, leather = enamel(f"Cycle {colour}", colour, 0.12, 0.0, 0.5, 0.25, 0.8), metal("Nickel", "aaa598", 0.26, 0.12), dull("Cycle tyre", "2e2b27", 0.8, 0.18, 0.0, 0.5), dull("Saddle leather", "412d20", 0.45, 0.1, scale=25)
    r, a, b = 0.350, 0.56, -0.56
    bb, seat_, head, low = V(-0.115, 0, 0.29), V(-0.265, 0, 0.80), V(0.36, 0, 0.87), V(0.395, 0, 0.74)
    for x in (a, b):
        whole, k = k, front if x > 0 else k
        t = np.linspace(0, 2 * pi, 57)[:-1]
        k.tube([(x + (r - 0.017) * cos(u), 0, r + (r - 0.017) * sin(u)) for u in t], 0.0185, rubber, 9, True, up=(0, 1, 0))
        k.turned([(r - 0.034, -0.014), (r - 0.022, -0.016), (r - 0.026, 0), (r - 0.022, 0.016), (r - 0.034, 0.014), (r - 0.038, 0), (r - 0.034, -0.014)], chrome, (x, 0, r), (0, 1, 0), 56)
        k.turned([(0, -0.048), (0.010, -0.048), (0.011, -0.034), (0.024, -0.032), (0.024, -0.028), (0.012, -0.026), (0.012, 0.026), (0.024, 0.028), (0.024, 0.032), (0.011, 0.034), (0.010, 0.048), (0, 0.048)], chrome, (x, 0, r), (0, 1, 0), 14)
        for i in range(32):
            s, u = (1 if i % 2 else -1), i * 2 * pi / 32
            v = u + (0.9 if i % 4 < 2 else -0.9)
            k.tube([(x + 0.022 * cos(v), s * 0.030, r + 0.022 * sin(v)), (x + (r - 0.036) * cos(u), s * 0.004, r + (r - 0.036) * sin(u))], 0.0011, chrome, 3)
        # Mudguard and its stays.
        lo, hi = (-0.25, pi * 0.80) if x > 0 else (pi * 0.18, pi + 0.35)
        lo, hi = (pi * 0.16, pi * 0.98 + 0.25) if x > 0 else (pi * 0.10, pi * 1.10)
        q = [[(x + (r + 0.024 + 0.010 * cos(w * 1.35)) * cos(u), 0.027 * sin(w * 1.45) / sin(1.45), r + (r + 0.024 + 0.010 * cos(w * 1.35)) * sin(u)) for w in np.linspace(-1, 1, 7)] for u in np.linspace(lo, hi, 30)]
        if x > 0:   # the front guard reaches back over the wheel
            q = [[(2 * x - p[0], p[1], p[2]) for p in row] for row in [[(x + (r + 0.024 + 0.010 * cos(w * 1.35)) * cos(u), 0.027 * sin(w * 1.45) / sin(1.45), r + (r + 0.024 + 0.010 * cos(w * 1.35)) * sin(u)) for w in np.linspace(-1, 1, 7)] for u in np.linspace(-0.10, pi * 0.62, 26)]]
        k.grid(q, paint)
        e = V(*q[-1][3]) if x < 0 else V(*q[0][3])
        for s in (-1, 1):
            k.tube([(x, s * 0.05, r), (e[0], s * 0.026, e[2])], 0.0025, chrome, 4)
        k = whole
    tube = lambda p, q, w, look=paint: k.tube([p, q], w, look, 9)
    tube(bb, seat_, 0.0145)
    tube(bb, low, 0.0150)
    tube(head + V(-0.012, 0, 0.055), low + V(0.012, 0, -0.045), 0.0185)
    if lady:
        k.tube(spline([head, V(0.20, 0, 0.70), V(0.02, 0, 0.50), V(-0.17, 0, 0.47)], 14), 0.0135, paint, 9)
    else:
        tube(head, seat_ + V(0.008, 0, 0.03), 0.0130)
    for s in (-1, 1):
        k.tube([(bb[0], s * 0.028, bb[2]), (bb[0] - 0.09, s * 0.040, bb[2] + 0.008), (b, s * 0.055, r)], 0.0090, paint, 7)
        k.tube([(seat_[0], s * 0.012, seat_[2] - 0.02), (b, s * 0.055, r)], 0.0070, paint, 7)
        front.tube(spline([(low[0] + 0.010, s * 0.028, low[2] - 0.05), (0.435, s * 0.045, 0.62), (0.470, s * 0.050, 0.47), (a, s * 0.050, r)], 12), np.linspace(0.0125, 0.007, 12), paint, 8)
        # Pedal and crank.
        d = V(0.12, 0, -0.12) * s
        k.tube([bb + V(0, s * 0.055, 0), bb + d + V(0, s * 0.070, 0)], 0.0085, chrome, 7)
        c = bb + d + V(0, s * 0.115, 0)
        k.box(c[0] - 0.035, c[0] + 0.035, c[1] - 0.045, c[1] + 0.045, c[2] - 0.010, c[2] + 0.010, rubber, 0.004)
        # Handlebar half, with grip and rod brake lever under it.
        h = spline([(0.335, 0, 1.00), (0.345, s * 0.10, 1.005), (0.350, s * 0.235, 1.03), (0.275, s * 0.265, 1.035), (0.150, s * 0.262, 1.010)], 22)
        front.tube(h, 0.0110, chrome, 8)
        front.tube(h[-7:], 0.0165, rubber, 9)
        front.tube(h[4:] - V(0, 0, 0.030), 0.0040, chrome, 5)
    k.turned([(0, -0.04), (0.022, -0.038), (0.022, 0.038), (0, 0.04)], paint, bb, (0, 1, 0), 14)
    front.tube([head + V(-0.010, 0, 0.05), (0.335, 0, 1.00)], 0.0125, chrome, 9)
    k.tube([seat_, seat_ + V(-0.030, 0, 0.115)], 0.0120, chrome, 9)
    # Chain case, ring and chain in one flat pan.
    pan = fillet([(bb[0] + 0.115, bb[2] - 0.10), (bb[0] + 0.115, bb[2] + 0.10), (b + 0.02, r + 0.055), (b - 0.055, r), (b + 0.02, r - 0.055)], [0.09, 0.09, 0.04, 0.045, 0.04])
    k.slab(pan, -0.058, -0.046, paint, 1)
    k.turned([(0.075, 0.0), (0.085, 0.002), (0.085, 0.006), (0.075, 0.008)], chrome, (bb[0], -0.066, bb[2]), (0, 1, 0), 28)
    # Sprung leather saddle.
    top = [[(-0.42 + 0.30 * u, (0.105 * (1 - u) ** 1.3 + 0.020) * w, 0.945 + 0.018 * (2 * u - 1) ** 2 - 0.045 * abs(w) ** 2.2) for w in np.linspace(-1, 1, 11)] for u in np.linspace(0, 1, 14)]
    k.grid(top, leather)
    k.grid(np.asarray(top) - V(0, 0, 0.006), leather, flip=True)
    for s in (-1, 1):
        k.tube([(-0.39 + 0.016 * cos(t), s * 0.062 + 0.016 * sin(t), 0.860 + 0.07 * t / (8 * pi)) for t in np.linspace(0, 8 * pi, 57)], 0.0025, chrome, 4)
        k.tube([(-0.41, s * 0.062, 0.858), (-0.29, s * 0.020, 0.882), (-0.14, s * 0.008, 0.925)], 0.0045, chrome, 5)
    # Lamp and carrier.
    front.turned([(0, -0.05), (0.020, -0.045), (0.036, -0.015), (0.038, 0.0), (0.030, 0.008), (0, 0.012)], chrome, (0.425, 0, 0.915), (1, 0, -0.08), 18)
    for s in (-1, 1):
        k.tube([(-0.30, s * 0.05, 0.735), (-0.72, s * 0.06, 0.745), (-0.74, s * 0.045, 0.745)], 0.0045, chrome, 5)
        k.tube([(-0.62, s * 0.06, 0.742), (b, s * 0.058, r)], 0.0040, chrome, 5)
    for x in np.linspace(-0.36, -0.72, 5):
        k.tube([(x, -0.055, 0.742), (x, 0.055, 0.742)], 0.0032, chrome, 5)
    # Turn the steering about its own sloping axis.
    foot = low + V(0.012, 0, -0.045)
    u = head + V(-0.012, 0, 0.055) - foot
    u /= np.linalg.norm(u)
    w = radians(steer)

    def swing(v):
        v = np.asarray(v, float) - foot
        return foot + v * cos(w) + np.cross(u, v) * sin(w) + (v @ u)[:, None] * u * (1 - cos(w))
    k.join(front, swing)
    # Set it down: the front wheel on the ground, the back one on the ground or lifted by its stand.
    t = np.linspace(0, 2 * pi, 361)
    rim = lambda x: np.stack([x + r * np.cos(t), 0 * t, r + r * np.sin(t)], 1)
    fore, back, lift, roll, pitch, up = swing(rim(a)), rim(b), 0.025 if stand == "rear" else 0.0, radians(lean), 0.0, 0.0

    def pose(v):
        x, y, z = np.asarray(v, float).T
        x, z = x * cos(pitch) + z * sin(pitch), z * cos(pitch) - x * sin(pitch)
        return np.stack([x, y * cos(roll) - z * sin(roll), y * sin(roll) + z * cos(roll) + up], 1)
    for _ in range(6):
        f, g = pose(fore)[:, 2].min(), pose(back)[:, 2].min() - lift
        pitch += (f - g) / (a - b)
        up -= pose(back)[:, 2].min() - lift
    k.v = [pose(v) for v in k.v]
    bar = metal("Stand", "6d6a62", 0.42, 0.3)
    if stand == "rear":
        for s in (-1, 1):
            hub, toe = pose([(b, s * 0.060, r)])[0], V(b + 0.075, s * 0.135, 0.009)
            k.tube([hub + V(0, 0, 0.022), hub + (toe - hub) * 0.12, toe + V(0, 0, 0.05), toe], [0.010, 0.0085, 0.0085, 0.0085], bar, 8)
            k.tube([toe + V(-0.045, s * 0.004, 0), toe + V(0.045, -s * 0.004, 0)], 0.009, bar, 8)
        low_ = [V(b + 0.066, s * 0.122, 0.075) for s in (-1, 1)]
        k.tube(low_, 0.0075, bar, 8)
    elif stand == "side":
        top_, toe = pose([(-0.40, 0.050, r - 0.030)])[0], pose([(-0.40, 0.050, r - 0.030)])[0] * V(1, 1, 0) + V(0.035, 0.155, 0.008)
        k.tube([top_, top_ + (toe - top_) * 0.5, toe], [0.0095, 0.008, 0.008], bar, 8)
        k.tube([toe - V(0.012, 0.010, 0), toe + V(0.020, 0.030, 0)], 0.009, bar, 8)
    return [k.object(f"Life • Bicycle {colour} {steer:.0f}" + (" (lady's)" if lady else ""))]


def handcart():
    """A two-wheeled porter's or grocer's barrow: 1.30 m bed, spoked wooden wheels with iron tyres, legs down, shafts towards -x."""
    k = Kit()
    wood, rail, tyre = pick("Cart boards", lambda f: M.boards(f, hexa="8a7352", rough=0.85)), pick("Cart frame", lambda f: M.boards(f, hexa="55685f", rough=0.7)), iron("Cart iron", "3a342e", 0.8)
    r, z = 0.40, 0.66
    for s in (-1, 1):
        c = (0.08, s * 0.47, r)
        k.turned([(r - 0.045, -0.020), (r - 0.006, -0.022), (r - 0.006, 0.022), (r - 0.045, 0.020), (r - 0.045, -0.020)], rail, c, (0, 1, 0), 48)
        k.turned([(r - 0.007, -0.023), (r, -0.022), (r, 0.022), (r - 0.007, 0.023)], tyre, c, (0, 1, 0), 48)
        k.turned([(0, -0.075), (0.030, -0.075), (0.045, -0.045), (0.055, 0), (0.045, 0.045), (0.030, 0.075), (0, 0.078)], rail, c, (0, 1, 0), 18)
        for i in range(12):
            u = i * pi / 6
            k.tube([(c[0] + 0.045 * cos(u), c[1], r + 0.045 * sin(u)), (c[0] + (r - 0.04) * cos(u), c[1], r + (r - 0.04) * sin(u))], [0.016, 0.012], rail, 7)
        k.box(-1.25, 0.72, s * 0.34 - 0.025, s * 0.34 + 0.025, z - 0.075, z - 0.010, rail, 0.006)
        k.tube([(-1.25, s * 0.34, z - 0.045), (-1.42, s * 0.335, z - 0.035)], [0.022, 0.017], rail, 8)
        k.box(-0.62, -0.57, s * 0.33 - 0.022, s * 0.33 + 0.022, 0.0, z - 0.02, rail, 0.005)
        k.box(-0.56, 0.74, s * 0.40 - 0.011, s * 0.40 + 0.011, z + 0.012, z + 0.150, wood, 0.003)
    k.tube([(0.08, -0.47, r), (0.08, 0.47, r)], 0.016, tyre, 8)
    k.box(0.02, 0.14, -0.36, 0.36, r + 0.01, z - 0.07, rail, 0.008)
    for i in range(7):
        y = -0.40 + 0.80 * i / 7
        k.box(-0.56, 0.74, y + 0.002, y + 0.80 / 7 - 0.002, z - 0.010, z + 0.012, wood, 0.002)
    k.box(0.718, 0.740, -0.39, 0.39, z + 0.012, z + 0.150, wood, 0.003)
    k.box(-0.62, -0.57, -0.33, 0.33, 0.20, 0.25, rail, 0.005)
    return [k.object("Life • Handcart")]


# ---------------------------------------------------------------- lamps, seafront, kerbs

def strap(k, path, wide, thick, look):
    """A flat iron bar bent on edge along a run of (x, z) points, in the plane y = 0."""
    p = np.asarray(path, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    m = np.column_stack([-t[:, 1], t[:, 0]]) * thick / 2
    rows = [[(q[0] + n[0], -wide / 2, q[1] + n[1]), (q[0] + n[0], wide / 2, q[1] + n[1]), (q[0] - n[0], wide / 2, q[1] - n[1]), (q[0] - n[0], -wide / 2, q[1] - n[1])] for q, n in zip(p, m)]
    mid = lambda r, q: [[(q[0], 0, q[1])] * 4, r]
    k.grid(rows, look, True)
    k.grid(mid(rows[0], p[0]), look, True)
    k.grid(mid(rows[-1], p[-1])[::-1], look, True)


def feather(k, length, z, thick, wide, look, rise=0.018):
    """One tier of the winged arm: a concrete bar that thins towards its tip, where the under side sweeps up to the top."""
    x = np.concatenate([np.linspace(0.05, length - 0.10, 9), length - 0.10 * np.cos(np.linspace(0, pi / 2, 9)[1:])])
    rows = []
    for u in x:
        f = u / length
        top, w = z - rise * f, wide / 2 * (1 - 0.35 * f)
        e = max(0.0, (u - length + 0.10) / 0.10)
        low = top - 0.012 - (thick * (1 - 0.22 * f) - 0.012) * (1 - e * e) ** 0.5
        c = min(0.007, (top - low) / 3)
        rows.append([(u, -w, low + c), (u, -w + c, low), (u, w - c, low), (u, w, low + c), (u, w, top - c), (u, w - c, top), (u, -w + c, top), (u, -w, top - c)])
    k.grid(rows, look, True)
    end = np.mean(rows[-1], axis=0)
    k.grid([rows[-1], [end] * 8], look, True)


ARM, LAMP_OUT, GLASS = 5.78, 1.03, 0.150   # top of the winged arm above the ground, the lamp's distance from the post, half the width of its glass


def lamp_glass(arm=ARM):
    """Height of the middle of the glass."""
    return arm - 0.085 - 0.165 - 0.050 - GLASS


def winged(k, foot, arm, across, tall=False, box=False):
    """The lamp of Portolago's squares, avenues and seafront. SCAC of Rovereto is a comparison. The local supplier is still unknown.
    An eight-sided concrete post that narrows upward, a block, an arm of
    three tiers like the feathers of an eagle's wing on one side, and a glass globe under an iron bell hung from its tip. foot is where the post leaves its
    base. The arm points along +x. tall carries the post on above the arm, with a collar of insulators for the wires and a rounded head."""
    c = cement("Lamp concrete", "cbc4b4", "978f80", 0.7)
    dark = iron("Lamp iron", "343a37")
    f = 1 / cos(pi / 8)   # from half the width across the flats to the corner
    low, high = across / 2 * f, 0.150 / 2 * f
    under = arm - 0.29
    k.turned([(low, foot - 0.05), (low, foot), (high, under - 0.10)] + [(high + 0.018, under - 0.085), (high + 0.018, under - 0.055), (high + 0.004, under - 0.045), (high + 0.004, under - 0.015), (high + 0.026, under)], c, n=8, start=pi / 8)
    k.box(-0.105, 0.105, -0.105, 0.105, under, arm, c, 0.012)
    k.box(-0.118, 0.118, -0.118, 0.118, arm - 0.005, arm + 0.030, c, 0.010)
    for length, z, wide in ((1.17, arm - 0.006, 0.118), (0.82, arm - 0.080, 0.104), (0.47, arm - 0.155, 0.092)):
        feather(k, length, z, 0.078, wide, c)
    if tall:
        top = arm + 1.42
        r = 0.142 / 2 * f
        k.turned([(high + 0.004, arm + 0.02), (r, top - 0.36), (r + 0.016, top - 0.35), (r + 0.016, top - 0.29), (r, top - 0.28), (r, top - 0.10)], c, n=8, start=pi / 8)
        k.turned([(r - 0.006, top - 0.115), (r + 0.006, top - 0.105), (r + 0.006, top - 0.06), (r - 0.012, top - 0.030), (r - 0.045, top - 0.006), (0, top)], c, n=32)
        at = [(q * (r + 0.050), 0, top - 0.32) for q in (-1, 1)]
    else:
        k.box(-0.060, 0.060, -0.060, 0.060, arm + 0.02, arm + 0.085, c, 0.006)
        k.turned([(0.050, arm + 0.08), (0.086, arm + 0.135), (0.082, arm + 0.165), (0.045, arm + 0.245), (0, arm + 0.33)], c, n=4, start=pi / 4)
        at = [(q * 0.098, 0, arm + 0.075) for q in (-1, 1)]
    porcelain = enamel("Insulator porcelain", "e6e2d6", 0.35, 0.0, 0.3, 0.2, 0.5)
    for x, y, z in at:
        k.tube([(x * 0.55, y, z - 0.03), (x, y, z - 0.03), (x, y, z)], 0.007, dark, 6)
        k.turned([(0, z - 0.008), (0.024, z - 0.006), (0.027, z + 0.012), (0.016, z + 0.022), (0.021, z + 0.034), (0.018, z + 0.050), (0, z + 0.056)], porcelain, (x, y, 0), n=16)
    # The lamp: an eye under the tip, a rod, the iron bell, the glass.
    x, z = LAMP_OUT, arm - 0.085
    k.turned([(0.030, z + 0.022), (0.030, z + 0.004), (0.012, z - 0.004), (0.012, z - 0.150), (0.021, z - 0.152), (0.026, z - 0.170), (0.040, z - 0.180), (0.055, z - 0.196), (0.092, z - 0.212), (0.150, z - 0.228), (0.156, z - 0.236), (0.150, z - 0.240), (0.090, z - 0.226), (0.0, z - 0.215)], dark, (x, 0, 0), n=36)
    q = lamp_glass(arm)
    k.turned([(GLASS * sin(t), q + GLASS * cos(t)) for t in np.linspace(radians(30), pi, 26)], globe_glass(), (x, 0, 0), n=40)
    if box:   # the small box two thirds of the way up, in the photograph of 1935
        k.box(-0.075, 0.075, -across / 2 - 0.055, -across / 2 + 0.035, 3.98, 4.20, dark, 0.006)


def lamp_street(arm=6.20):
    """The lamp of the avenues, with a base inferred from the Littoria example of 1933. Three courses cut to diamond points under a moulded cap."""
    k = Kit()
    c = cement("Lamp concrete", "cbc4b4", "978f80", 0.7)
    h = 0.19
    k.box(-h - 0.045, h + 0.045, -h - 0.045, h + 0.045, -0.30, 0.10, c, 0.012)
    k.box(-h + 0.022, h - 0.022, -h + 0.022, h - 0.022, 0.08, 1.06, c)
    for n in range(3):
        z0 = 0.115 + n * 0.262
        z1, w = z0 + 0.235, h - 0.006
        k.box(-w, w, -w, w, z0, z1, c, 0.008)
        for a in range(4):   # the point on each face
            ca, sa = cos(a * pi / 2), sin(a * pi / 2)
            out = lambda u, v, d: (ca * d - sa * u, sa * d + ca * u, v)
            e, m = 0.022, (z0 + z1) / 2
            ring = [out(-w + e, z0 + e, w), out(w - e, z0 + e, w), out(w - e, z1 - e, w), out(-w + e, z1 - e, w)]
            for i in range(4):
                k.grid([[ring[i], ring[(i + 1) % 4]], [out(0, m, w + 0.060)] * 2], c)
    k.box(-h + 0.004, h - 0.004, -h + 0.004, h - 0.004, 0.900, 1.010, c, 0.006)
    s = 2 ** 0.5
    k.turned([((h - 0.01) * s, 1.005), ((h + 0.030) * s, 1.030), ((h + 0.034) * s, 1.062), ((h + 0.010) * s, 1.078), ((h - 0.035) * s, 1.092), (0.146 * s, 1.150), (0, 1.152)], c, n=4, start=pi / 4)
    k.turned([(0.158, 1.14), (0.162, 1.150), (0.162, 1.178), (0.140, 1.200), (0.10, 1.202)], c, n=8, start=pi / 8)
    winged(k, 1.20, arm, 0.235)
    return [k.object("Life • Street lamp", 20)]


# Piers and rail are measured on photographs of 1935 to 1937 and on the row that still stands: 4.5 m from pier to pier (within 0.3 m), 0.56 m across, 0.62 m to
# the shoulder and 0.86 m to the crown, one pipe at 0.52 m, and halfway an iron standard with a scroll on either side.
DRUM, DRUM_HIGH, SPAN, PIPE = 0.28, 0.62, 4.50, 0.515


def drum(k, body="d9d0bd"):
    """One masonry pier: a rendered drum with a narrow shoulder and a dome, all in one pale colour. The red caps came later."""
    b = pick("Pier render " + body, lambda f: M.plaster(f, body, dust=0.7))
    r, h, q = DRUM, DRUM_HIGH, DRUM - 0.040
    k.turned([(0, -0.25), (r + 0.004, -0.25), (r + 0.004, 0.015), (r, 0.04), (r, h - 0.010), (r - 0.004, h - 0.003), (r - 0.012, h), (q + 0.012, h + 0.002), (q + 0.002, h + 0.008)] + [(q * cos(t), h + 0.004 + 0.232 * sin(t)) for t in np.linspace(0.06, pi / 2, 18)], b, n=52)


def bollard(high=0.46):
    """A cast-iron mooring post, narrow at the neck and broad at the head, on a square base plate."""
    k = Kit()
    look = iron("Bollard iron", "2f302e", 0.45)
    k.turned([(0, 0.0), (0.24, 0.0), (0.24, 0.028), (0.19, 0.034), (0.155, 0.07), (0.128, 0.16), (0.120, 0.24), (0.130, 0.30), (0.165, 0.345), (0.205, 0.372), (0.215, 0.395), (0.205, 0.418), (0.15, high - 0.018), (0.07, high - 0.004), (0, high)], look, n=40)
    for a in range(4):
        k.turned([(0, 0.028), (0.020, 0.028), (0.020, 0.044), (0.010, 0.048), (0, 0.048)], look, (0.19 * cos(pi / 4 + a * pi / 2), 0.19 * sin(pi / 4 + a * pi / 2), 0.004), n=6)
    return [k.object("Life • Bollard")]


def mushroom():
    """The mooring post of the naval quay in the colour slide of 1944: a pale stem that spreads into a broad flat head, 0.75 m high and 0.73 m across."""
    k = Kit()
    look = pick("Mooring post cream", lambda f: M.plaster(f, "d9cbbd", 0.7, 0.8, 0.5))
    k.turned([(0, -0.02), (0.300, -0.02), (0.300, 0.035), (0.262, 0.060), (0.236, 0.110), (0.226, 0.22), (0.224, 0.34), (0.236, 0.42), (0.275, 0.495), (0.330, 0.545), (0.360, 0.580), (0.366, 0.615), (0.360, 0.650), (0.335, 0.680), (0.26, 0.715), (0.14, 0.742), (0, 0.750)], look, n=48)
    return [k.object("Life • Mooring post")]


def cippo():
    """A pier of the seafront railing, 0.56 m across and 0.86 m to the crown."""
    k = Kit()
    drum(k)
    return [k.object("Life • Cippo")]


SCROLL = [(0.380, -0.105), (0.383, -0.126), (0.401, -0.134), (0.422, -0.122), (0.429, -0.098), (0.417, -0.067), (0.388, -0.050), (0.361, -0.057), (0.338, -0.084),
          (0.292, -0.159), (0.239, -0.247), (0.184, -0.300), (0.127, -0.319), (0.073, -0.290), (0.040, -0.226), (0.051, -0.162), (0.084, -0.137), (0.120, -0.136),
          (0.158, -0.160), (0.174, -0.201), (0.158, -0.236), (0.128, -0.249), (0.102, -0.232), (0.096, -0.205), (0.112, -0.188), (0.133, -0.190)]


def scroll(size=1.0):
    """The iron scroll beneath the rail, traced from one that still stands: a curl at the pipe, a long sweep down, and a spiral beside the standard. (x, z) from
    the middle of the standard and of the pipe."""
    p = np.array(SCROLL)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, 7)[:-1, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(out + [p[-1:]]) * size


def rail(span=SPAN, sag=0.003, colour="1f2624"):
    """The iron between a pier at the origin and the next one at x = span: one pipe, a standard halfway with a scroll on either side, and a scroll at each pier."""
    k = Kit()
    look = iron("Quay rail " + colour, colour, 0.6)
    x = np.linspace(DRUM - 0.05, span - DRUM + 0.05, 9)
    s = (2 * x / span - 1) ** 2
    k.tube(np.column_stack([x, 0 * x, PIPE - sag * (1 - s)]), 0.028, look, 18)
    for e, d in ((x[0] + 0.048, 1), (x[-1] - 0.048, -1)):
        k.turned([(0.028, 0.0), (0.040, 0.0), (0.040, 0.006), (0.029, 0.010)], look, (e, 0, PIPE), (d, 0, 0), 16)
    m = span / 2
    k.turned([(0, 0.0), (0.046, 0.0), (0.046, 0.008), (0.031, 0.012), (0.029, 0.020), (0.029, PIPE - sag - 0.01), (0, PIPE - sag - 0.01)], look, (m, 0, 0), n=24)
    k.turned([(0.028, -0.055), (0.033, -0.053), (0.033, 0.053), (0.028, 0.055)], look, (m, 0, PIPE - sag), (1, 0, 0), 20)
    full, half = scroll(), scroll(0.80)
    for d in (-1, 1):
        strap(k, full * (d, 1) + (m, PIPE), 0.022, 0.013, look)
        # The scrolls at the piers are in the pictures of the 1930s and gone today.
        strap(k, half * (d, 1) + (DRUM - 0.026 if d > 0 else span - DRUM + 0.026, PIPE - 0.006), 0.022, 0.012, look)
    return [k.object("Life • Quay rail", 40)]


def lamp_quay(arm=ARM, box=False):
    """The seafront lamp. It stands in the row of piers, in the place of one, on a broad rendered base with sloping shoulders, and its post goes on 1.4 m above the
    arm. The first photograph of one, of 1935, shows the short head instead, and the small box: box gives that one."""
    k = Kit()
    b = pick("Pier render d9d0bd", lambda f: M.plaster(f, "d9d0bd", dust=0.7))
    h, s = 0.262, 2 ** 0.5
    k.turned([(0, -0.25), ((h + 0.006) * s, -0.25), ((h + 0.006) * s, 0.02), (h * s, 0.05), (h * s, 0.520), ((h + 0.012) * s, 0.530), ((h + 0.012) * s, 0.565), ((h - 0.012) * s, 0.590), (0.128 * s, 0.800), (0.116 * s, 0.815), (0, 0.815)], b, n=4, start=pi / 4)
    winged(k, 0.80, arm, 0.195, tall=not box, box=box)
    return [k.object("Life • Quay lamp", 26)]


# ---------------------------------------------------------------- cloth

def flag(kind="kingdom", wide=1.35, high=0.90, wind=0.18, seed=2, pole=2.10, lean=52, skin=0.0):
    """The flag of the Kingdom of Italy on a staff that leans out from a wall (y = 0) towards -y, its foot at the origin.

    kind is 'state' (arms under a royal crown: the state's buildings and the forces), 'kingdom' (tricolour with the plain Savoy shield: town
    halls and private houses), 'redcross' (white with a red cross: the infirmary) or 'plain' (tricolour only). wind runs from 0, hanging, to 1. Returns the staff and the cloth.
    lean is the staff's angle from upright. Use lean=0 for a mast: the cloth then hangs from an upright staff towards +x.
    skin is the radius of a mast that a building already has: no second staff is made then, only the two lashings that hold the cloth to it."""
    k = Kit()
    rnd = random.Random(seed)
    wood, brass = pick("Flag staff", lambda f: M.paint(f, "6b5136", 0.55)), metal("Flag brass", "b08d4a", 0.3, 0.1)
    a = radians(lean)
    up = V(0, -sin(a), cos(a))
    if skin:
        cord = pick("Flag lashing", lambda f: M.paint(f, "b9ad93", 0.9))
        for z in (pole - 0.075, pole - 0.045 - high):
            k.tube([V((skin + 0.006) * cos(q), (skin + 0.006) * sin(q), z + 0.004 * sin(2 * q)) for q in np.linspace(0, 2 * pi, 17)], 0.0045, cord, 6)
            k.tube([V(skin + 0.004, 0, z), V(skin + 0.024, 0, z - 0.006)], 0.0045, cord, 6)
    else:
        k.tube([up * t for t in np.linspace(0, pole, 6)], np.linspace(0.019, 0.015, 6) * np.linspace(max(1, pole / 2.6), 1, 6), wood, 10)
        k.turned([(0, 0.0), (0.014, 0.0), (0.024, 0.02), (0.026, 0.035), (0.018, 0.055), (0.006, 0.075), (0, 0.085)], brass, up * pole, up, 14)
    if lean:
        k.turned([(0, -0.02), (0.055, -0.02), (0.055, 0.0), (0.030, 0.015), (0.028, 0.10), (0.022, 0.105)], iron("Flag socket", "3a3a38"), (0, 0, 0), up, 16)
    staff, k = k.object("Life • Flag staff", 80), Kit()
    # Cloth: u runs from the staff to the fly, v from the head down. It falls into folds that grow towards the fly.
    nu, nv = 72, 48
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    p1, p2, p3 = (rnd.uniform(0, 6) for _ in range(3))
    drop = (1 - wind) * (0.55 if lean == 0 else 0.35)
    along = wide * u * (0.30 + 0.70 * wind if lean == 0 else 1.0)
    fold = (0.055 + 0.035 * v) * np.sin(u * 13 + p1 + 1.2 * v) * u ** 0.6 + 0.030 * np.sin(u * 27 + p2 - 2.2 * v) * u + 0.020 * np.sin(v * 5 + u * 6 + p3) * u
    if lean:
        # Hung from a leaning staff, the hoist follows the staff and the rest hangs straight down, blown a little along the wall.
        head = up * (pole - 0.05) - up * high * v[..., None]
        fall = np.stack([along * (0.10 + 0.75 * wind) + fold * 0.9, fold * 0.8 - 0.10 * u * wide * 0.4, -along * sqrt(max(0.05, 1 - (0.10 + 0.75 * wind) ** 2)) * (0.92 + 0.05 * np.sin(v * 4 + p1))], -1)
        p = head + fall
    else:
        p = np.stack([0.02 + skin + along, fold * 1.5, pole - 0.06 - high * v - drop * wide * u ** 1.15], -1)
    if kind in ("state", "redcross"):
        import banners
        o = banners.cloth("Life • State flag", p, u, v, f"State flag {wide / high:.2f}", banners.savoy(wide, high, 900)) if kind == "state" else \
            banners.cloth("Life • Red cross flag", p, u, v, f"Red cross flag {wide / high:.2f}", banners.relief(wide, high))
        bpy.context.scene.collection.objects.unlink(o)
        return [staff, o]
    green, white, red = "426b4c", "ded8c8", "a04a3d"
    cloth = [canvas("Flag " + c, c) for c in (green, white, red)]
    k.grid(p, lambda i, j: cloth[min(2, int(j / (nu - 1) * 3))])
    if kind == "kingdom":
        # Savoy: a red shield with a white cross and a blue border, sewn on both faces.
        blue, crimson = canvas("Flag blue", "3f587c"), canvas("Flag crimson", "a04a3d")
        gu, gv = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 1, 49))
        x, y = 2 * gu - 1, gv * 2 - 1
        w = np.sqrt(np.clip(1 - (np.clip(y - 0.1, 0, None) / 0.9) ** 2.2, 0, 1))
        x = x * w
        cu, cv = 0.5 + x * 0.115, 0.5 + y * 0.215
        bi = lambda c: (lambda fu, fv: ((1 - (fu % 1))[..., None] * (1 - (fv % 1))[..., None] * c[fv.astype(int), fu.astype(int)] + (fu % 1)[..., None] * (1 - (fv % 1))[..., None] * c[fv.astype(int), fu.astype(int) + 1]
                         + (1 - (fu % 1))[..., None] * (fv % 1)[..., None] * c[fv.astype(int) + 1, fu.astype(int)] + (fu % 1)[..., None] * (fv % 1)[..., None] * c[fv.astype(int) + 1, fu.astype(int) + 1]))(cu * (nu - 1), cv * (nv - 1))
        s = bi(p)
        n = np.cross(np.gradient(s, axis=1), np.gradient(s, axis=0))
        n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
        def tone(i, j):
            X, Y = abs(gu[0, j] * 2 - 1), gv[i, 0] * 2 - 1
            if X > 0.86 or Y < -0.88 or Y > 0.90:
                return blue
            return cloth[1] if X < 0.20 or abs(Y + 0.05) < 0.17 else crimson
        for d in (0.0025, -0.0025):
            k.grid(s + n * d, tone)
    return [staff, k.object("Life • Flag cloth", 80)]


def awning(width=3.0, projection=1.6, drop=0.75, stripe=None, colour="d6c8a6", valance=0.20, seed=1, arms=True):
    """A canvas shop blind. Its top edge runs along the wall, y = 0, z = 0, from x = -width/2 to width/2; it falls to z = -drop at y = -projection.

    stripe is a second colour, or None for plain duck. The frame has a roller box, a front bar and two folding arms."""
    k = Kit()
    rnd = np.random.default_rng(seed)
    cloth = canvas(f"Awning {colour} {stripe or 'plain'}", colour, stripe)
    look = iron("Awning iron", "4a4c49", 0.5)
    nu, nv = max(12, int(width / 0.06)), 22
    x = np.linspace(-width / 2 + 0.03, width / 2 - 0.03, nu)
    t = np.linspace(0, 1, nv)
    slack = 0.045 * width / 3
    sag = lambda s: slack * np.sin(pi * s)
    ripple = lambda s, q: 0.010 * np.sin(q * 9 + s * 3 + rnd.uniform(0, 0.01)) * np.sin(pi * s) + 0.012 * np.sin(q * 2.3 + 1.7 * seed) * np.sin(pi * s)
    p = np.array([[(q, -projection * s, -drop * s - sag(s) * (0.8 + 0.2 * np.cos(q * 2)) + ripple(s, q)) for q in x] for s in t])
    k.grid(p, cloth)
    # The hanging front edge, cut in shallow scallops where it is striped.
    e = p[-1]
    rows = []
    for s in np.linspace(0, 1, 6):
        scallop = 0.035 * np.abs(np.sin(pi * x / 0.32)) if stripe else 0
        rows.append(np.column_stack([x, e[:, 1] - 0.022 + 0.020 * s * np.sin(x * 7 + seed), e[:, 2] - (valance + scallop - 0.035 * bool(stripe)) * s]))
    k.grid(np.array(rows), cloth)
    k.tube([(-width / 2, -projection, -drop - 0.012), (width / 2, -projection, -drop - 0.012)], 0.016, look, 10)
    k.box(-width / 2 - 0.02, width / 2 + 0.02, -0.085, 0.0, 0.0, 0.055, look, 0.012)
    k.tube([(-width / 2, -0.05, -0.005), (width / 2, -0.05, -0.005)], 0.030, cloth, 12)
    if arms:
        for s in (-1, 1):
            u = s * (width / 2 + 0.005)
            k.tube([(u, -0.02, -drop - 0.45), (u, -projection, -drop - 0.012)], 0.011, look, 8)
            k.box(u - 0.03, u + 0.03, -0.02, 0.0, -drop - 0.51, -drop - 0.40, look, 0.004)
    return [k.object("Life • Awning", 60)]


# ---------------------------------------------------------------- seats, tables, hedge, board

def bench(long=1.90):
    """A public bench: three cast cement legs' worth of weight in two rounded ends, slats of painted timber. It faces -y."""
    k = Kit()
    c, w = cement("Bench cement", "c2b8a4", "938975"), pick("Bench slats", lambda f: M.boards(f, hexa="626a5e", rough=0.6))
    for s in (-1, 1):
        x = s * (long / 2 - 0.22)
        foot = fillet([(-0.27, 0.0), (-0.27, 0.40), (0.14, 0.43), (0.26, 0.86), (0.34, 0.86), (0.25, 0.0)], [0.02, 0.07, 0.03, 0.03, 0.03, 0.02])
        k.slab(foot, x - 0.045, x + 0.045, c, 0)
    for i in range(5):
        y = -0.25 + i * 0.080
        k.box(-long / 2, long / 2, y, y + 0.066, 0.405 + 0.006 * i, 0.438 + 0.006 * i, w, 0.006)
    for i in range(4):
        m = Matrix.Translation((0, 0.150 + 0.030 * i, 0.540 + 0.088 * i)) @ Matrix.Rotation(radians(-17), 4, "X")
        k.box(-long / 2, long / 2, -0.014, 0.014, -0.034, 0.034, w, 0.006, m)
    return [k.object("Life • Bench")]


def hedge_leaf():
    """A small dusty evergreen leaf that lets some light through, each one its own green."""
    def make(full):
        t = M.Tree(full)
        g = t.add("ShaderNodeNewGeometry")
        c = t.mix(M.srgb("37452a"), M.srgb("67744a"), g.outputs["Random Per Island"])
        c = t.mix(c, M.srgb("8c9a4e"), t.ramp(g.outputs["Random Per Island"], 0.80, 0.84))      # this spring's leaves
        c = t.mix(c, M.srgb(DUST), times(t, t.ramp(t.noise(t.place(), 5, 4).outputs[0], 0.4, 0.8), 0.35))
        a, b, m = t.shader(None, 0.42), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
        t.links.new(c, a.inputs["Base Color"])
        t.links.new(t.mix(c, M.srgb("8fa03e"), 0.5), b.inputs[0])
        m.inputs[0].default_value = 0.28
        t.link(a, m.inputs[1])
        t.link(b, m.inputs[2])
        t.link(m, t.out.inputs[0])
        return t.mat
    return pick("Hedge leaf", make)


def hedge(length=4.0, high=0.90, wide=0.70, seed=3, leaf=0.036, thick=1.0, bend=None):
    """A clipped evergreen hedge along x, from 0 to length. A dark core with small leaves set all over it, a little ragged at the top.
    bend: how wide its edges are rounded."""
    rnd = np.random.default_rng(seed)
    k = Kit()
    core = dull("Hedge core", "2a3320", 0.95, 0.05, scale=18)
    bend = bend or min(0.24, 0.30 * wide)
    k.box(0.05, length - 0.05, -wide / 2 + 0.09, wide / 2 - 0.09, 0.02, high - 0.09, core, bend * 0.5)
    look = hedge_leaf()
    # Leaves on each face, by area.
    faces = [((0, -wide / 2, 0), (length, 0, 0), (0, 0, high), (0, -1, 0)), ((0, wide / 2, 0), (length, 0, 0), (0, 0, high), (0, 1, 0)), ((0, -wide / 2, high), (length, 0, 0), (0, wide, 0), (0, 0, 1)),
             ((0, -wide / 2, 0), (0, wide, 0), (0, 0, high), (-1, 0, 0)), ((length, -wide / 2, 0), (0, wide, 0), (0, 0, high), (1, 0, 0))]
    at, out = [], []
    for o, a, b, n in faces:
        o, a, b, n = map(np.asarray, (o, a, b, n))
        count = int(np.linalg.norm(a) * np.linalg.norm(b) * 2600 * thick)
        q = rnd.random((count, 2))
        p = o + q[:, :1] * a + q[:, 1:] * b
        bulge = 0.030 * np.sin(p[:, 0] * 2.1 + seed) + 0.022 * np.sin(p[:, 0] * 5.3 + p[:, 2] * 4) + 0.016 * np.sin(p[:, 0] * 11.7 + p[:, 1] * 9 + seed) * np.cos(p[:, 2] * 8.3 + p[:, 1] * 5)
        deep = rnd.random(count) ** 1.6 * 0.075 - (rnd.random(count) < 0.06) * rnd.random(count) * 0.07
        at.append(p + n * (bulge - deep)[:, None])
        out.append(np.broadcast_to(n, p.shape))
    at, out = np.concatenate(at), np.concatenate(out).astype(float)
    # Shears leave every edge round, along the top and at the ends: what lies beyond the quarter circle is brought back to it, and its leaves face outward there.
    inner = np.stack([np.clip(at[:, 0], bend, length - bend), np.clip(at[:, 1], -wide / 2 + bend, wide / 2 - bend), np.clip(at[:, 2], None, high - bend)], 1)
    off = at - inner
    far = np.linalg.norm(off, axis=1)
    edge = (np.abs(off) > 1e-4).sum(1) > 1
    at[edge] = (inner + off / np.maximum(far, 1e-6)[:, None] * np.minimum(far, bend + 0.12 * (far - bend))[:, None])[edge]
    out[edge] = (off / np.maximum(far, 1e-6)[:, None])[edge]
    n = len(at)
    d = out * 0.7 + rnd.normal(0, 0.55, (n, 3)) + V(0, 0, 0.35)
    d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.cross(d, rnd.normal(0, 1, (n, 3)))
    s /= np.linalg.norm(s, axis=1)[:, None]
    m = np.cross(s, d)
    size = leaf * rnd.uniform(0.7, 1.25, n)[:, None]
    v = np.stack([at, at + d * size * 0.5 + s * size * 0.27 + m * size * 0.05, at + d * size, at + d * size * 0.5 - s * size * 0.27 + m * size * 0.05], 1).reshape(-1, 3)
    k.add(v, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], look)
    mesh = bpy.data.meshes.new("Life • Hedge")
    mesh.from_pydata(np.concatenate(k.v).tolist(), [], k.f)   # leaves must stay apart, so nothing is merged here
    for q in k.looks:
        mesh.materials.append(q)
    mesh.polygons.foreach_set("material_index", k.m)
    return [bpy.data.objects.new("Life • Hedge", mesh)]


def cafe_table(chairs=3, colour="8c7656", seed=1, cloth=False):
    """A round marble café table on an iron foot, with chairs of bent steel tube and woven cane, of the Rationalist kind."""
    rnd = random.Random(seed)
    k = Kit()
    tube, dark, top = metal("Bent tube", "c4c0b6", 0.20, 0.20), iron("Café iron", "2e302e", 0.3), pick("Café marble", lambda f: M.marble(f, ("dedad0",), 0.16, keep=0.85, wear=0.2))
    k.turned([(0, 0.722), (0.315, 0.722), (0.325, 0.730), (0.325, 0.742), (0.318, 0.750), (0, 0.750)], top, n=56)
    k.turned([(0.321, 0.720), (0.332, 0.722), (0.332, 0.742), (0.326, 0.744)], tube, n=56)
    k.turned([(0, 0), (0.215, 0.0), (0.220, 0.012), (0.205, 0.024), (0.060, 0.046), (0.034, 0.075), (0.026, 0.12), (0.026, 0.690), (0.040, 0.705), (0.150, 0.722), (0, 0.722)], dark, n=36)
    if cloth:
        q = [[((0.33 + 0.02 * s + 0.03 * s * sin(6 * t)) * cos(t), (0.33 + 0.02 * s + 0.03 * s * sin(6 * t)) * sin(t), 0.754 - 0.20 * s) for t in np.linspace(0, 2 * pi, 73)[:-1]] for s in np.linspace(0, 1, 6)]
        k.grid([[(0.0 + 0.0005 * cos(t), 0.0005 * sin(t), 0.754) for t in np.linspace(0, 2 * pi, 73)[:-1]]] + q, canvas("Table cloth", "ddd6c4"), True)
    seat_ = canvas("Café canvas " + colour, colour)
    m = Kit()
    for s in (-1, 1):   # one bent tube: back, down, seat, front leg, floor
        y = s * 0.215
        m.tube(spline([(-0.255, y, 0.840), (-0.225, y, 0.60), (-0.215, y, 0.47), (-0.185, y, 0.445), (0.0, y, 0.452), (0.185, y, 0.458), (0.235, y, 0.445), (0.240, y, 0.39), (0.225, y, 0.05), (0.215, y, 0.013), (0.16, y, 0.012), (0.0, y, 0.012), (-0.255, y, 0.012)], 64), 0.0115, tube, 8)
    for x, z in ((-0.255, 0.840), (-0.255, 0.012), (0.06, 0.440)):
        m.tube([(x, -0.215, z), (x, 0.215, z)], 0.0115 if z != 0.440 else 0.007, tube, 8)
    m.grid([[(-0.185 + 0.385 * u, w * 0.205, 0.466 - 0.018 * sin(pi * u) * (1 - w * w)) for w in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 11)], seat_)
    m.grid([[(-0.222 - 0.030 * u + 0.022 * (1 - w * w) * -1, w * 0.215, 0.60 + 0.235 * u) for w in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 7)], seat_)
    vv = np.concatenate(m.v)
    start = rnd.uniform(0, 6)
    for i in range(chairs):
        t = start + i * 2 * pi / chairs + rnd.uniform(-0.25, 0.25)
        d = rnd.uniform(0.50, 0.66)
        turn = np.array(Matrix.Rotation(t, 4, "Z") @ Matrix.Translation((d, 0, 0)) @ Matrix.Rotation(pi + rnd.uniform(-0.3, 0.3), 4, "Z"))
        k.add((np.c_[vv, np.ones(len(vv))] @ turn.T)[:, :3], m.f, [m.looks[j] for j in m.m])
    return [k.object("Life • Café table", 50)]


def tabella(wide=1.10, high=1.45):
    """A notice board on two posts, glazed frame over pinned blank sheets. No text is shown, since none is recorded."""
    k = Kit()
    wood, paper, back = pick("Board frame", lambda f: M.paint(f, "4c5b4d", 0.55)), [dull(f"Board paper {c}", c, 0.95, 0.1, scale=8) for c in ("d8cfb8", "cbbf9f", "dcd6c6", "c7b79a")], pick("Board back", lambda f: M.boards(f, hexa="7d6a4c", rough=0.85))
    for s in (-1, 1):
        k.box(s * (wide / 2 + 0.035) - 0.035, s * (wide / 2 + 0.035) + 0.035, -0.035, 0.035, -0.3, 0.70 + high, wood, 0.006)
    k.box(-wide / 2, wide / 2, 0.005, 0.025, 0.62, 0.62 + high, back)
    for z in (0.60, 0.62 + high):
        k.box(-wide / 2 - 0.0, wide / 2 + 0.0, -0.035, 0.035, z - 0.03, z + 0.03, wood, 0.006)
    k.box(-wide / 2 - 0.12, wide / 2 + 0.12, -0.09, 0.07, 0.68 + high, 0.705 + high, wood, 0.006)
    rnd = random.Random(4)
    x = -wide / 2 + 0.07
    for row, z in ((0, 0.62 + high - 0.10), (1, 0.62 + high * 0.48)):
        x = -wide / 2 + 0.07
        while x < wide / 2 - 0.30:
            w = rnd.uniform(0.21, 0.34)
            h = w * rnd.uniform(1.25, 1.5)
            m = Matrix.Translation((x + w / 2, 0.002, z - h / 2)) @ Matrix.Rotation(rnd.uniform(-0.03, 0.03), 4, "Y")
            k.box(-w / 2, w / 2, 0, 0.002, -h / 2, h / 2, rnd.choice(paper), 0, m)
            x += w + rnd.uniform(0.02, 0.05)
    return [k.object("Life • Notice board")]
