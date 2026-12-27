"""Build walls, joinery and floors from drawing dimensions, in metres.

A wall follows a path on its visible face. Walk along the path with the visible
side on your right. Positions on a wall are (s, z, d): distance along the path,
height, and distance out from the face. Negative d goes into the wall.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin, tan
import random

import bmesh
import numpy as np
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from shapely import GEOSException, constrained_delaunay_triangles
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

EPS = 1e-6


class Path:
    """Straight lines and arcs joined end to end."""

    def __init__(self, *parts, closed=False):
        self.parts, self.closed, self.at = [], closed, [0.0]
        for p in parts:
            if p[0] == "line":
                _, a, b = p
                n = hypot(b[0] - a[0], b[1] - a[1])
                if n < EPS:
                    continue
            else:
                _, c, r, a0, a1 = p
                n = abs(radians(a1 - a0)) * r
            self.parts.append((p, n))
            self.at.append(self.at[-1] + n)
        self.length = self.at[-1]
        # Curved, or a curve drawn as many short straights
        way = [atan2(p[2][1] - p[1][1], p[2][0] - p[1][0]) for p, _ in self.parts if p[0] == "line"]
        self.bent = len(way) < len(self.parts) or any(0.2 < abs(degrees(atan2(sin(v - u), cos(v - u)))) < 30 for u, v in zip(way, way[1:]))

    @classmethod
    def poly(cls, points, closed=False):
        pts = list(points) + ([points[0]] if closed else [])
        return cls(*[("line", a, b) for a, b in zip(pts, pts[1:])], closed=closed)

    def _local(self, i, t):
        """Return the point and right-hand normal at t metres along part i."""
        p, n = self.parts[i]
        if p[0] == "line":
            _, a, b = p
            u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
            return (a[0] + u[0] * t, a[1] + u[1] * t), (u[1], -u[0])
        _, c, r, a0, a1 = p
        w = radians(a0 + (a1 - a0) * t / n)
        k = 1 if a1 > a0 else -1
        return (c[0] + r * cos(w), c[1] + r * sin(w)), (k * cos(w), k * sin(w))

    def frame(self, s):
        s = min(max(s, 0.0), self.length)
        n = len(self.parts)
        for i in range(n):
            if s < self.at[i + 1] - EPS or i == n - 1:
                break
        p, m = self._local(i, s - self.at[i])
        other = None
        if abs(s - self.at[i]) < EPS and (i or self.closed):
            other = self._local(i - 1, self.parts[i - 1][1])[1]
        elif abs(s - self.length) < EPS and self.closed:
            other = self._local(0, 0.0)[1]
        if other:
            k = 1 + m[0] * other[0] + m[1] * other[1]
            if k > 0.2:
                m = ((m[0] + other[0]) / k, (m[1] + other[1]) / k)
        return p, m

    def map(self, s, z, d=0.0):
        p, m = self.frame(s)
        return Vector((p[0] + m[0] * d, p[1] + m[1] * d, z))

    def cuts(self, s0=0.0, s1=None, step=2.5):
        """Return the stations needed to follow the corners and curves."""
        s1 = self.length if s1 is None else s1
        out = {round(s0, 6), round(s1, 6)}
        for i, (p, n) in enumerate(self.parts):
            a, b = self.at[i], self.at[i + 1]
            out |= {round(x, 6) for x in (a, b) if s0 < x < s1}
            if p[0] == "arc":
                k = max(2, int(abs(p[4] - p[3]) / step + 0.5))
                out |= {round(a + (b - a) * j / k, 6) for j in range(1, k) if s0 < a + (b - a) * j / k < s1}
        return sorted(out)


def rect(s, z, w, h):
    """An opening centred on s, with its sill at z."""
    return box(s - w / 2, z, s + w / 2, z + h)


def arch(s, z, w, spring, steps=20):
    """An opening with a round head. The spring height is measured from the sill."""
    r = w / 2
    pts = [(s - r, z), (s + r, z)]
    pts += [(s + r * cos(pi * k / steps), z + spring + r * sin(pi * k / steps)) for k in range(steps + 1)]
    return Polygon(pts)


def disc(s, z, r, steps=40):
    return Polygon([(s + r * cos(2 * pi * k / steps), z + r * sin(2 * pi * k / steps)) for k in range(steps)])


def pieces(shape):
    if shape.is_empty:
        return []
    if isinstance(shape, Polygon):
        return [shape] if shape.area > 1e-8 else []
    return [q for g in getattr(shape, "geoms", []) for q in pieces(g)]


def ring(r):
    pts = list(r.coords)[:-1]
    return [p for i, p in enumerate(pts) if hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 1e-7]


def triangles(poly):
    rings = [ring(poly.exterior)] + [ring(r) for r in poly.interiors]
    flat = [p for r in rings for p in r]
    tris = tessellate_polygon([[Vector((x, y, 0)) for x, y, *_ in r] for r in rings])
    out = []
    for a, b, c in tris:
        (ax, ay), (bx, by), (cx, cy) = (flat[i][:2] for i in (a, b, c))
        k = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(k) > 1e-10:
            out.append([flat[i][:2] for i in ((a, b, c) if k > 0 else (a, c, b))])
    # Blender's routine now and then loses a triangle where many openings line up. Then use one that never does.
    if abs(sum(area(t) for t in out) - poly.area) > 1e-7 + 1e-6 * poly.area:
        try:
            out = [t if area(t) > 0 else t[::-1] for t in ([c[:2] for c in t.exterior.coords[:3]] for t in constrained_delaunay_triangles(poly.buffer(0)).geoms)]
        except GEOSException:
            pass   # an outline that touches itself: the first answer is the better one
    return out


def area(t):
    """Signed area of a triangle, positive when it runs anticlockwise."""
    (ax, ay), (bx, by), (cx, cy) = t
    return ((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) / 2


def bent(points, r, steps=7):
    """A pipe bent on a former: the line through points with each of its corners taken on an arc of radius r, as far as the straights allow."""
    p = [Vector(q) for q in points]
    out = [p[0]]
    for a, q, b in zip(p, p[1:], p[2:]):
        u, v = (a - q), (b - q)
        m, n = u.length, v.length
        u, v = u / m, v / n
        half = u.angle(v) / 2
        if half > 1.55:
            out.append(q)
            continue
        cut = min(r / tan(half), m * 0.49, n * 0.49)
        own = cut * tan(half)
        middle = q + (u + v).normalized() * (own / sin(half))
        s, e = q + u * cut - middle, q + v * cut - middle
        way = s.angle(e)
        out += [middle + (s * sin(way * (1 - k / steps)) + e * sin(way * k / steps)) / sin(way) for k in range(steps + 1)]
    return [tuple(q) for q in out + [p[-1]]]


class Body:
    """Collect faces under one object, with a slot for each material."""

    def __init__(self, name, collection, bevel=0.0):
        self.name, self.collection, self.bevel = name, collection, bevel
        self.v, self.f, self.m, self.slots, self.runs = [], [], [], [], {}

    def slot(self, mat):
        if mat not in self.slots:
            self.slots.append(mat)
        return self.slots.index(mat)

    def face(self, pts, mat, run=None):
        """run is how far along a curved wall each corner lies, for masonry that must follow the curve; or, for each corner, how far along and how far across, for wood."""
        mat = self.slot(mat)
        if run:
            self.runs[len(self.f)] = run
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(n, n + len(pts))))
        self.m.append(mat)

    def wall(self, path, t, z0, z1, holes=(), face="wall", back=None, reveal=None, cap=None, step=2.5, ends=(0, 0)):
        """Raise a wall. z1 may be a height or a list of (s, z) points along the top.

        ends shortens the wall at its start and finish. At an outside corner one of
        the two walls must stop short by the thickness of the other."""
        if isinstance(z1, (list, tuple)):
            shape = Polygon([(0, z0), (path.length, z0)] + [p for p in reversed(z1)])
        else:
            shape = box(ends[0], z0, path.length - ends[1], z1)
        cut = unary_union([h for h in holes]) if holes else Polygon()
        self.panel(path, shape.difference(cut), 0.0, -t, face, back or face, reveal or face, cap or face, step, shape)

    def panel(self, path, shape, d0, d1, face, back, reveal, cap, step=2.5, outer=None):
        """Extrude a shape drawn in (s, z) between two depths."""
        cuts = path.cuts(step=step)
        outer, bent = (outer or shape).boundary, getattr(path, "bent", False)
        for a, b in zip(cuts, cuts[1:]):
            for q in pieces(shape.intersection(box(a, -999, b, 999))):
                for tri in triangles(q):
                    self.face([path.map(s, z, d0) for s, z in tri], face, bent and [s for s, _ in tri])
                    self.face([path.map(s, z, d1) for s, z in reversed(tri)], back, bent and [s for s, _ in reversed(tri)])
                for i, r in enumerate([q.exterior, *q.interiors]):
                    pts = ring(r)
                    if len(pts) < 3:
                        continue        # a splinter, where an opening ends a hair from a joint of the curve
                    if Polygon(pts).exterior.is_ccw != (i == 0):
                        pts.reverse()
                    for (s0, y0, *_), (s1, y1, *_) in zip(pts, pts[1:] + pts[:1]):
                        seam = abs(s0 - s1) < EPS and (abs(s0 - a) < EPS or abs(s0 - b) < EPS)
                        middle = Point((s0 + s1) / 2, (y0 + y1) / 2)
                        if seam and not (path.closed and s0 in (0, path.length)) and \
                                shape.buffer(1e-5).contains(Point(s0 - 2e-5, middle.y)) and \
                                shape.buffer(1e-5).contains(Point(s0 + 2e-5, middle.y)):
                            continue
                        if seam and path.closed and (s0 < EPS or s0 > path.length - EPS):
                            continue
                        edge = outer.distance(middle) < 1e-5
                        self.face([path.map(s0, y0, d0), path.map(s0, y0, d1), path.map(s1, y1, d1),
                                   path.map(s1, y1, d0)], cap if edge else reveal)

    def block(self, path, s0, s1, z0, z1, d0, d1, mat, step=2.5):
        """A bar that follows the path from s0 to s1."""
        d0, d1 = max(d0, d1), min(d0, d1)
        cuts = path.cuts(s0, s1, step)
        p = [[path.map(s, z, d) for z, d in ((z0, d0), (z1, d0), (z1, d1), (z0, d1))] for s in cuts]
        for a, b, u, w in zip(p, p[1:], cuts, cuts[1:]):
            for i in range(4):
                j = (i + 1) % 4
                self.face([a[i], b[i], b[j], a[j]], mat, getattr(path, "bent", False) and [u, w, w, u])
        if not (path.closed and s0 < EPS and s1 > path.length - EPS):
            self.face([p[0][i] for i in range(4)], mat)
            self.face([p[-1][i] for i in reversed(range(4))], mat)

    def profile(self, path, pts, mat, s0=0.0, s1=None, step=2.5):
        """Sweep a closed (d, z) outline along the path, listed anticlockwise."""
        s1 = path.length if s1 is None else s1
        cuts = path.cuts(s0, s1, step)
        p = [[path.map(s, z, d) for d, z in pts] for s in cuts]
        n = len(pts)
        for a, b, u, w in zip(p, p[1:], cuts, cuts[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.face([a[i], b[i], b[j], a[j]], mat, getattr(path, "bent", False) and [u, w, w, u])
        if not (path.closed and s0 < EPS and s1 > path.length - EPS):
            for tri in triangles(Polygon(pts)):
                self.face([path.map(s0, z, d) for d, z in tri], mat)
                self.face([path.map(s1, z, d) for d, z in reversed(tri)], mat)

    def slab(self, shape, z0, z1, top, side=None, under=None):
        """Extrude a plan shape between two levels."""
        for q in pieces(shape):
            for tri in triangles(q):
                self.face([(x, y, z1) for x, y in tri], top)
                self.face([(x, y, z0) for x, y in reversed(tri)], under or top)
            for i, r in enumerate([q.exterior, *q.interiors]):
                pts = ring(r)
                if r.is_ccw != (i == 0):
                    pts.reverse()
                for (ax, ay, *_), (bx, by, *_) in zip(pts, pts[1:] + pts[:1]):
                    self.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], side or top)

    def fan(self, shape, centre, height, mat, step=0.22, turn=5):
        """Lay a surface whose height depends on the distance from a centre."""
        cx, cy = centre
        x0, y0, x1, y1 = shape.bounds
        far = max(hypot(x - cx, y - cy) for x in (x0, x1) for y in (y0, y1))
        wedge = [Polygon([(cx, cy)] + [(cx + 2 * far * cos(radians(w + d)), cy + 2 * far * sin(radians(w + d)))
                                       for d in (0, turn)]) for w in range(0, 360, turn)]
        near = 0.0
        while near < far:
            band = shape.intersection(Point(cx, cy).buffer(near + step, 48).difference(Point(cx, cy).buffer(near, 48) if near else Polygon()))
            near += step
            for w in wedge:
                for q in pieces(band.intersection(w)):
                    for tri in triangles(q):
                        self.face([(x, y, height(hypot(x - cx, y - cy))) for x, y in tri], mat)

    def cube(self, x0, y0, z0, x1, y1, z1, mat):
        self.slab(box(x0, y0, x1, y1), z0, z1, mat)

    def turned(self, x, y, outline, mat, steps=40):
        """Turn an outline of (radius, height) points about a vertical axis."""
        for (r0, z0), (r1, z1) in zip(outline, outline[1:]):
            for k in range(steps):
                a, b = 2 * pi * k / steps, 2 * pi * (k + 1) / steps
                pts = [(x + r0 * cos(a), y + r0 * sin(a), z0), (x + r0 * cos(b), y + r0 * sin(b), z0),
                       (x + r1 * cos(b), y + r1 * sin(b), z1), (x + r1 * cos(a), y + r1 * sin(a), z1)]
                if r0 < EPS:
                    pts = pts[1:]
                elif r1 < EPS:
                    pts = pts[:3]
                self.face(pts, mat)

    def tube(self, points, r, mat, sides=8, closed=False, grain=False):
        """A round bar through a list of 3D points. grain: wood, which needs to know how far along and round the bar each corner lies."""
        p = [Vector(q) for q in points]
        n = len(p)
        rings, up, far = [], None, [0.0]
        for a, b in zip(p, p[1:] + p[:1]):
            far.append(far[-1] + (b - a).length)
        turn = 2 * pi * r / sides
        for i in range(n):
            a = p[i - 1] if i or closed else p[i]
            b = p[(i + 1) % n] if i < n - 1 or closed else p[i]
            t = (b - a).normalized()
            if up is None:
                up = t.orthogonal().normalized()
            up = (up - t * up.dot(t)).normalized()
            side = t.cross(up)
            rings.append([p[i] + (up * cos(2 * pi * k / sides) + side * sin(2 * pi * k / sides)) * r
                          for k in range(sides)])
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            for k in range(sides):
                j = (k + 1) % sides
                self.face([a[k], a[j], b[j], b[k]], mat, [(far[i], turn * k), (far[i], turn * (k + 1)), (far[i + 1], turn * (k + 1)), (far[i + 1], turn * k)] if grain else None)
        if not closed:
            self.face(list(reversed(rings[0])), mat)
            self.face(rings[-1], mat)

    def make(self, mats, smooth=32):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], self.f)
        for s in self.slots:
            mesh.materials.append(mats[s])
        mesh.polygons.foreach_set("material_index", self.m)
        if self.runs:
            # The way along a curved wall, corner by corner. materials.rubble lays its stones by it.
            laid = np.zeros((len(mesh.loops), 3), "f")
            for i, run in self.runs.items():
                a = mesh.polygons[i].loop_start
                run = np.asarray(run)
                laid[a:a + len(run), 0], laid[a:a + len(run), 2] = run if run.ndim == 1 else run[:, 0], 1.0
                if run.ndim == 2:
                    laid[a:a + len(run), 1] = run[:, 1]
            mesh.attributes.new("laid", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", laid.ravel())
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        for f in bm.faces:
            f.smooth = True
        limit = radians(smooth)
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < limit
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(self.name, mesh)
        self.collection.objects.link(ob)
        if self.bevel:
            b = ob.modifiers.new("Edges", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit = self.bevel, 2, "ANGLE", radians(40)
            b.harden_normals = False
        return ob


# Joinery ------------------------------------------------------------------

def casement(b, g, path, s, z, w, h, leaves=2, rows=3, d=-0.14, mat="joinery", head=None, muntin=0.024,
             frame=0.055, stile=0.05, bars=1, depth=0.06):
    """A timber window. head='arch' gives a round top above the stated height."""
    r = w / 2 if head == "arch" else 0
    outer = arch(s, z, w, h) if r else rect(s, z, w, h)
    inner = arch(s, z + frame, w - 2 * frame, h - frame) if r else rect(s, z + frame, w - 2 * frame, h - 2 * frame)
    b.panel(path, outer.difference(inner), d + depth / 2, d - depth / 2, mat, mat, mat, mat)
    each = (w - 2 * frame) / leaves
    solid, panes = [], []
    for k in range(leaves):
        a = s - w / 2 + frame + k * each
        leaf = inner.intersection(box(a + 0.003, -99, a + each - 0.003, 99))
        light = leaf.buffer(-stile, join_style=2)
        cut = [box(a - 1, z + frame + (h - 2 * frame + r) * i / rows - muntin / 2, a + each + 1,
                   z + frame + (h - 2 * frame + r) * i / rows + muntin / 2) for i in range(1, rows)]
        cut += [box(a + each * i / bars - muntin / 2, -99, a + each * i / bars + muntin / 2, 99) for i in range(1, bars)]
        glass = light.difference(unary_union(cut)) if cut else light
        solid.append(leaf.difference(glass))
        panes.append(light)
    for q in solid:
        b.panel(path, q, d + depth / 2 - 0.012, d - depth / 2 + 0.006, mat, mat, mat, mat)
    for q in panes:
        g.panel(path, q, d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")


def roller(b, path, s, z, w, h, drop, d=-0.07, mat="blind"):
    """A slatted blind let down by the stated distance."""
    n = int(drop / 0.045)
    for k in range(n):
        top = z + h - k * 0.045
        b.profile(path, [(d - 0.006, top - 0.043), (d + 0.004, top - 0.04), (d + 0.007, top - 0.02),
                         (d + 0.003, top - 0.003), (d - 0.006, top)], mat, s - w / 2 + 0.01, s + w / 2 - 0.01)


def steps(b, x0, y0, x1, y1, side, rise, tread, count, mat, nose=0.02, base=0.0):
    """A straight flight against one side ('x0', 'x1', 'y0' or 'y1') of a plan box, falling away from it."""
    for k in range(count):
        near, far, top = k * tread, (k + 1) * tread, base + rise * (count - k)
        e = {"x1": (x1 + near, y0, x1 + far, y1), "x0": (x0 - far, y0, x0 - near, y1),
             "y1": (x0, y1 + near, x1, y1 + far), "y0": (x0, y0 - far, x1, y0 - near)}[side]
        b.slab(box(*e), -0.05, top - 0.04, mat)
        out = {"x1": (0, nose), "x0": (-nose, 0), "y1": (0, nose), "y0": (-nose, 0)}[side]
        e = (e[0] + out[0], e[1], e[2] + out[1], e[3]) if side[0] == "x" else (e[0], e[1] + out[0], e[2], e[3] + out[1])
        b.slab(box(*e), top - 0.0399, top, mat)


def ledge(b, path, s0, s1, z, out, high, mat, into=0.03, fall=0.02, lip=0.03):
    """A sill or hood with a sloping top and a drip under its front edge."""
    b.profile(path, [(-into, z), (out - lip, z), (out - lip, z + 0.012), (out - lip + 0.012, z + 0.012),
                     (out - lip + 0.012, z), (out, z), (out, z + high - fall), (-into, z + high)], mat, s0, s1)


def coping(b, path, t, z, mat, out=0.05, high=0.14):
    """The moulded top of a parapet, over a wall of thickness t."""
    b.profile(path, [(-t - out, z), (out, z), (out, z + high * 0.45), (out + 0.03, z + high * 0.62),
                     (out + 0.03, z + high), (-t - out, z + high)], mat)


def stone(b, path, s0, s1, z0, z1, d, mat, rnd, swell=0.006):
    """One hand-squared stone: uneven edges and a face that is never quite flat. swell sets how rough the face is."""
    nx, nz = max(2, round((s1 - s0) / 0.09)), max(2, round((z1 - z0) / 0.07))
    jog = lambda k: rnd.uniform(-k, k)
    grid = []
    for i in range(nx + 1):
        row = []
        for j in range(nz + 1):
            rim = i in (0, nx) or j in (0, nz)
            s = s0 + (s1 - s0) * i / nx + (jog(0.003) if 0 < i < nx else jog(0.0025))
            z = z0 + (z1 - z0) * j / nz + jog(0.003)
            row.append((s, z, d - (0.010 + abs(jog(0.004)) if rim else -(rnd.uniform(0.2, 1) * swell if swell > 0.008 else abs(jog(0.006))))))
        grid.append(row)
    p = [[path.map(max(0, min(path.length, s)), z, e) for s, z, e in row] for row in grid]
    for i in range(nx):
        for j in range(nz):
            b.face([p[i][j], p[i + 1][j], p[i + 1][j + 1], p[i][j + 1]], mat)
    rim = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(nz)] + [(i, nz) for i in range(nx, 0, -1)] + [(0, j) for j in range(nz, 0, -1)]
    back = lambda q: path.map(max(0, min(path.length, grid[q[0]][q[1]][0])), grid[q[0]][q[1]][1], -0.01)
    for a, c in zip(rim, rim[1:] + rim[:1]):
        b.face([p[a[0]][a[1]], back(a), back(c), p[c[0]][c[1]]], mat)


def ashlar(b, path, z0, z1, mat, seed=1, out=0.045, joint=0.014, holes=(), swell=0.006):
    """Squared rubble in uneven courses, laid stone by stone in front of the wall face."""
    rnd = random.Random(seed)
    b.panel(path, box(0, z0, path.length, z1).difference(unary_union(list(holes)) if holes else Polygon()), out * 0.55, -0.02, "mortar", "mortar", "mortar", "mortar", step=4)
    blocked = [h.bounds for h in holes]
    z = z0
    while z < z1 - 0.05:
        high = min(rnd.uniform(0.17, 0.26), z1 - z)
        if z1 - z - high < 0.1:
            high = z1 - z
        s = -rnd.uniform(0, 0.4)
        while s < path.length:
            w = rnd.uniform(0.24, 0.62)
            a, c = max(s, 0) + joint / 2, min(s + w, path.length) - joint / 2
            s += w
            if c - a < 0.05 or any(a < q[2] and c > q[0] and z < q[3] - 0.01 and z + high > q[1] + 0.01 for q in blocked):
                continue
            proud = out + rnd.uniform(-0.012, 0.012)
            split = rnd.random() < 0.18 and high > 0.2
            for lo, hi in ([(z, z + high / 2), (z + high / 2, z + high)] if split else [(z, z + high)]):
                stone(b, path, a, c, lo + joint / 2, hi - joint / 2, proud, mat, rnd, swell)
        z += high


def quoins(b, path, z0, z1, mat, thick=0.45, start=False, seed=1, proud=0.008, joint=None):
    """Corner stones where a rubble wall stops: squared blocks that turn round its free end, long and short by turns. The end is the
    last of the path, or the first with start."""
    s = 0.0 if start else path.length
    (x, y), n = path.frame(s)
    (u, v), _ = path.frame(min(1.0, path.length) if start else max(0.0, path.length - 1.0))
    back = (x - n[0] * thick, y - n[1] * thick)
    round_ = Path.poly([back, (x, y), (u, v)] if start else [(u, v), (x, y), back])
    rnd, z, k, turn = random.Random(seed), z0, 0, round_.at[1]
    while z < z1 - 0.02:
        high = rnd.uniform(0.20, 0.31)
        high = z1 - z if z1 - z - high < 0.14 else high
        wall, side = (rnd.uniform(0.46, 0.62), rnd.uniform(0.20, 0.27)) if k % 2 else (rnd.uniform(0.24, 0.32), thick)
        a, c = (turn - side, turn + wall) if start else (turn - wall, turn + side)
        b.block(round_, max(0.0, a), min(round_.length, c), z + 0.004, z + high - 0.004, proud + rnd.uniform(-0.004, 0.005), -0.12, mat)
        z, k = z + high, k + 1
    # Mortar, nearly flush: without it the joints are black slots and the stones look merely piled.
    a, c = (0.195, 0.235) if start else (0.235, 0.195)
    b.block(round_, max(0.0, turn - a), min(round_.length, turn + c), z0, z1, proud - 0.007, -0.10, joint or mat)


def arc_points(c, r, a0, a1, n=12):
    return [(c[0] + r * cos(radians(a0 + (a1 - a0) * k / n)), c[1] + r * sin(radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def grille(b, path, s, z, w, h, d, mat="iron", bays=4, r=0.006):
    """The iron grille drawn for the school doors, 0.695 or 0.59 by 1.17 m on the sheet."""
    x0, x1, k = s - w / 2, s + w / 2, w / 0.695
    pitch, half = h / bays, h / bays / 4
    end = 0.23 * k

    def bar(points, radius=r):
        b.tube([path.map(p, q, d) for p, q in points], radius, mat, sides=6)

    bar([(x0, z), (x1, z), (x1, z + h), (x0, z + h), (x0, z)])
    for i in range(bays + 1):
        y = z + i * pitch
        lo, hi = (0 if i == 0 else -90), (0 if i == bays else 90)
        left = arc_points((x0 + end - half, y), half, lo, hi)
        right = [(x0 + x1 - p, q) for p, q in left]
        for side, edge in ((left, x0), (right, x1)):
            pts = list(side)
            if i:
                pts = [(edge, y - half)] + pts
            if i < bays:
                pts = pts + [(edge, y + half)]
            bar(pts)
        if 0 < i < bays:
            bar([(x0 + end, y), (x1 - end, y)])


def rosette(b, path, s, z, r, d, mat="iron", bar=0.011):
    """The round window grille of the ring court: a cross, a ring and four loops."""
    b.tube([path.map(s + r * cos(2 * pi * k / 40), z + r * sin(2 * pi * k / 40), d) for k in range(40)],
           bar * 1.6, mat, closed=True)
    for q in range(4):
        w = q * pi / 2
        b.tube([path.map(s + t * cos(w), z + t * sin(w), d) for t in (0, r)], bar, mat)
        c = 0.60 * r
        loop = []
        for k in range(17):
            u = radians(-118 + 236 * k / 16)
            x, y = c * cos(pi / 4) + 0.27 * r * cos(u + pi / 4 + pi), c * sin(pi / 4) + 0.27 * r * sin(u + pi / 4 + pi)
            loop.append((x * cos(w) - y * sin(w), x * sin(w) + y * cos(w)))
        b.tube([path.map(s + x, z + y, d) for x, y in loop], bar * 0.8, mat, sides=6)
