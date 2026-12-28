"""Build walls, joinery and floors from drawing dimensions, in metres.

A wall follows a path on its visible face. Walk along the path with the visible
side on your right. Positions on a wall are (s, z, d): distance along the path,
height, and distance out from the face. Negative d goes into the wall.
"""

from functools import wraps
from math import atan2, cos, degrees, hypot, pi, radians, sin, tan
import random

import bmesh
import numpy as np
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon
import shapely
from shapely import GEOSException, constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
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
        self.length, self.known = self.at[-1], None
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

    def joints(self):
        """Tell the corners from the curves. First, where two straights meet at a slight angle, as a point and a direction across the wall: a corner, which has
        to look like one. Then the lengths that are arcs, or a curve drawn as many short straights, from s to s."""
        if self.known is None:
            n, turn = len(self.parts), []
            for i in range(n):
                (ax, ay), (bx, by) = self._local(i - 1, self.parts[i - 1][1])[1], self._local(i, 0.0)[1]
                turn.append(degrees(atan2(ax * by - ay * bx, ax * bx + ay * by)) if i or self.closed else 0.0)
            short = [p[0] == "line" and long < 3.2 for p, long in self.parts]
            alike = lambda a, b: a * b > 0 and 0.25 < a / b < 4
            curve = [abs(w) > 0.02 and (short[i - 1] and alike(w, turn[i - 1]) or short[i] and alike(w, turn[(i + 1) % n])) for i, w in enumerate(turn)]
            corners = []
            for i, w in enumerate(turn):
                if 0.2 < abs(w) < 32 and not curve[i]:
                    (x, y), (u, v) = self.frame(self.at[i])
                    k = hypot(u, v)
                    corners.append((x, y, u / k, v / k))
            self.known = corners, [(self.at[i], self.at[i + 1]) for i, (p, _) in enumerate(self.parts) if p[0] == "arc" or short[i] and (curve[i] or curve[(i + 1) % n])]
        return self.known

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


def sides(shape):
    """Where the openings of a wall begin and end, along it."""
    out = set()
    for q in pieces(shape):
        for i, r in enumerate([q.exterior, *q.interiors]):
            pts = [p[:2] for p in r.coords]
            out |= {a for (a, c), (b, d) in zip(pts, pts[1:]) if abs(a - b) < 1e-7 < abs(c - d)}
            if i:
                out |= {min(p[0] for p in pts), max(p[0] for p in pts)}
    return sorted(out)


def noded(pts, marks):
    """An outline with the corners of its neighbours set into its uprights, so that the pieces of a wall share their edges."""
    out = []
    for (s, z), (u, w) in zip(pts, pts[1:] + pts[:1]):
        out.append((s, z))
        if abs(s - u) < 1e-7:
            between = [q for q in marks.get(round(s, 6), ()) if min(z, w) + 1e-6 < q < max(z, w) - 1e-6]
            out += [(s, q) for q in sorted(between, reverse=w < z)]
    return out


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


def whole(bm, bow):
    """Join the triangles of each flat face into one. Left in, their joints reach the edges, the rounding of the edges stops at them,
    and what it leaves there comes out black. A joint stays where the stones' way along the wall doesn't match on its two sides, and on a curve, where every
    upright holds the light's turn."""
    laid = bm.loops.layers.float_vector.get("laid")
    joints = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(9) < 9e-4 and not (e.link_faces[0][bow] and e.link_faces[1][bow])]
    if laid:
        way = lambda e: [{q.vert.index: q[laid] for q in f.loops if q.vert in e.verts} for f in e.link_faces]
        bm.verts.index_update()
        joints = [e for e in joints for a, b in [way(e)] if all((a[k] - b[k]).length < 1e-3 for k in a)]
    ends = {v for e in joints for v in e.verts}
    bmesh.ops.dissolve_limit(bm, angle_limit=9e-4, use_dissolve_boundaries=False, verts=list(ends), edges=joints, delimit={"MATERIAL"})


def rounding(bm, width):
    """How far each edge may be rounded. Blender would hold every edge of an object to what its thinnest part can bear, so that one line of paint
    leaves a whole house without a rounded corner."""
    weight = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0) < radians(40):
            continue
        a, way = e.verts[0].co, e.verts[1].co - e.verts[0].co
        way.normalize()
        room = width
        for f in e.link_faces:
            for v in f.verts:
                off = v.co - a
                far = (off - way * off.dot(way)).length
                if 1e-6 < far * 0.4 < room:
                    room = far * 0.4
        for v in e.verts:
            for o in v.link_edges:
                if o != e and o.calc_length() * 0.4 < room and abs((o.verts[1].co - o.verts[0].co).normalized().dot(way)) < 0.999:
                    room = o.calc_length() * 0.4
        e[weight] = room / width if room > 2e-4 else 0.0


def finish(ob, smooth=32):
    """Round the edges for good and set the light on them. Blender's own way with rounded edges bends the light of the large faces beside them
    and leaves black patches where an edge had no room."""
    b = ob.modifiers.get("Edges")
    if b:
        b.face_strength_mode = "FSTR_ALL"
        bpy.context.view_layer.update()
        mesh, old = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())), ob.data
        name = old.name
        ob.modifiers.remove(b)
        ob.data = mesh
        bpy.data.meshes.remove(old)
        mesh.name = name
        made = mesh.attributes.get("__mod_weightednormals_faceweight")
        new = np.zeros(len(mesh.polygons), np.int32)
        if made:
            made.data.foreach_get("value", new)
            new = (new < 16384).astype(np.int32)
            mesh.attributes.remove(made)
        mesh.attributes.new("rounded", "INT", "FACE").data.foreach_set("value", new)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)              # an edge without room leaves several points in one place
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bm.to_mesh(mesh)
        bm.free()
        unfold(mesh)
        light(mesh, smooth)
    return ob


PROUD = 0.0008      # how far one of two faces that lie in one another is moved
laid_down = {}      # collection: {object: its mesh, and the flat faces it has}


def apart(collection, v, f, part):
    """Two parts drawn at exactly one height or in one plane lie in one another, and the renderer draws the place black. The smaller part then stands
    a hair proud of the larger. v, f: the points and faces of a Body; part: the primitive that each face came from.
    Returns the points, moved, and the flat faces for the bodies that come after."""
    given, v, total = v, np.array(v, float), np.array([len(q) for q in f])
    corner, start = np.concatenate([np.asarray(q, int) for q in f]), np.cumsum(total) - total
    after = np.arange(len(corner)) + 1
    after[start + total - 1] = start
    face, part = np.repeat(np.arange(len(f)), total), np.array(part, int)
    if (part < 0).any():                                                # faces drawn one by one: those that touch are one part
        on, label = part[face] < 0, np.arange(len(f))
        spot = np.unique(np.round(v[corner[on]] / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
        while True:
            low = np.full(spot.max() + 1, len(f))
            np.minimum.at(low, spot, label[face[on]])
            new = label.copy()
            np.minimum.at(new, face[on], low[spot])
            if (new == label).all():
                break
            label = new
        part = np.where(part < 0, part.max() + 1 + label, part)
    if collection.name not in laid_down:
        for old in list(laid_down)[:-2]:                                # the last three groups are enough, and a whole town would fill the memory
            del laid_down[old]
    known = laid_down.setdefault(collection.name, {})
    for other in list(known):
        ob = bpy.data.objects.get(other)
        if not ob or not ob.data or ob.data.as_pointer() != known[other][0]:
            del known[other]
    known = [q for _, faces in known.values() for q in faces]
    belongs = np.argsort(part[face], kind="stable")
    moved = False
    for phase in (0.3183, 0.8183, 0.0683, None):                        # two faces in one plane may fall to either side of a round figure, so three times
        own = v[corner] - np.repeat(v[corner[start]], total, 0)
        way = np.add.reduceat(np.cross(own, own[after]), start) / 2
        size = np.linalg.norm(way, axis=1)
        way /= np.maximum(size, 1e-12)[:, None]
        whole_size, keep = np.bincount(part, size), np.flatnonzero(size > 2e-4)
        here = [(way[i], v[corner[start[i]:start[i] + total[i]]], int(part[i]), whole_size[part[i]]) for i in keep]
        if phase is None:
            break
        for p, planes in parted(here, known, phase).items():
            lo, hi = np.searchsorted(part[face][belongs], (p, p + 1))
            q = np.unique(corner[belongs[lo:hi]])
            old = v[q].copy()
            for w, at, k in planes:
                v[q[abs((old - at) @ w) < 1e-4]] += w * (k * PROUD)
                moved = True
    return [tuple(p) for p in v.tolist()] if moved else given, here


def parted(here, known, phase):
    """One pass of apart: for each part, the planes in which it has to move and by how many steps."""
    every, mine = here + known, len(here)
    if len(every) < 2:
        return {}
    way, at = np.array([q[0] for q in every]), np.array([q[1][0] for q in every])
    key = np.concatenate([np.floor(way / 2e-3 + phase), np.floor((way * at).sum(1)[:, None] / 2e-4 + phase)], 1).astype(np.int64)
    order, who = np.lexsort(key.T), np.array([q[2] if i < mine else -1 - i for i, q in enumerate(every)])
    first = np.concatenate([[0], np.flatnonzero((key[order][1:] != key[order][:-1]).any(1)) + 1, [len(order)]])
    moves = {}
    for g in np.flatnonzero(np.diff(first) > 1):
        group = order[first[g]:first[g + 1]]
        ids = who[group]
        if len(group) < 2 or group.min() >= mine or (ids == ids[0]).all():
            continue
        w = way[max(group, key=lambda i: np.ptp(every[i][1], 0).max())]                     # the widest face gives the truest direction
        a = np.cross(w, (0, 0, 1) if abs(w[2]) < 0.9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        flat = [np.stack([every[i][1] @ a, every[i][1] @ np.cross(w, a)], 1) for i in group]
        low, high = np.array([q.min(0) for q in flat]), np.array([q.max(0) for q in flat])
        x = int(np.argmin((high - low).sum(0) / np.maximum(np.ptp(low, 0), 1e-3)))
        by = np.argsort(low[:, x], kind="stable")
        last = np.searchsorted(low[by, x], high[by, x] - 5e-4)
        meets = {}
        for k, i in enumerate(by):
            j = by[k + 1:last[k]]
            j = j[(ids[j] != ids[i]) & ((group[j] < mine) | (group[i] < mine)) & (low[j, 1 - x] < high[i, 1 - x] - 5e-4) & (high[j, 1 - x] > low[i, 1 - x] + 5e-4)]
            if not len(j):
                continue
            q = shapely.make_valid(np.array([Polygon(flat[n]) for n in (i, *j)], object))
            for n in j[shapely.area(shapely.intersection(q[0], q[1:])) > 2e-5]:
                meets.setdefault(ids[i], set()).add(ids[n])
                meets.setdefault(ids[n], set()).add(ids[i])
        if not meets:
            continue
        big, done = {p: every[i][3] for p, i in zip(ids, group)}, {p: 0 for p in meets if p < 0}
        for p in sorted((p for p in meets if p >= 0), key=lambda p: -big[p]):
            taken = [q for q in meets[p] if q in done]
            up = sum(1 if big[p] <= big[q] else -1 for q in taken) >= 0
            used = {done[q] for q in taken}
            done[p] = next(k for k in sorted(range(-9, 10), key=lambda k: (k * (1 if up else -1) < 0, abs(k))) if k not in used or abs(k) == 9)          # a third part goes a second step the same way, not one step back: that would open a crack against the part it stands on
            if done[p]:
                moves.setdefault(p, []).append((w, at[group[0]], done[p]))
    return moves


def turned_whole(mesh, way):
    """The numbers of the slivers that lie face down on the wall they belong to."""
    n, m = len(mesh.loops), len(mesh.polygons)
    edge, total, area = np.empty(n, int), np.empty(m, int), np.empty(m)
    mesh.loops.foreach_get("edge_index", edge)
    mesh.polygons.foreach_get("loop_total", total)
    mesh.polygons.foreach_get("area", area)
    made = mesh.attributes.get("rounded")
    soft = np.zeros(m, int)
    if made:
        made.data.foreach_get("value", soft)
    face, by = np.repeat(np.arange(m), total), np.argsort(edge, kind="stable")
    uses = np.bincount(edge, minlength=len(mesh.edges))
    first = (np.cumsum(uses) - uses)[uses == 2]
    f, g = face[by[first]], face[by[first + 1]]
    f, g = np.where(area[f] < area[g], f, g), np.where(area[f] < area[g], g, f)
    long = np.empty(len(mesh.edges) * 2, int)
    mesh.edges.foreach_get("vertices", long)
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    co, long = co.reshape(-1, 3), long.reshape(-1, 2)
    long = np.linalg.norm(co[long[:, 0]] - co[long[:, 1]], axis=1)[uses == 2]
    down = ((way[f] * way[g]).sum(1) < -0.98) & (area[f] < 0.01 * long) & (area[f] < 0.1 * area[g]) & (soft[f] == 0) & (soft[g] == 0)
    return np.unique(f[down])


def unfold(mesh):
    """Cut a flat area afresh where its faces have run over one another. The hidden joints between the faces of one wall take part in the rounding of its
    edges, and their ends can be drawn a few millimetres past one another. Blender then draws a triangle turned over: black, or across a window.
    A sliver of the wall
    can also be turned over whole, and then it lends its backward light to the wide faces beside it.
    The area is taken by its own outline, openings and all, without the joints."""
    mesh.calc_loop_triangles()
    n, m = len(mesh.loop_triangles), len(mesh.polygons)
    if not n:
        return 0
    co, tri, of, way = np.empty(len(mesh.vertices) * 3), np.empty(n * 3, int), np.empty(n, int), np.empty(m * 3)
    mesh.vertices.foreach_get("co", co)
    mesh.loop_triangles.foreach_get("vertices", tri)
    mesh.loop_triangles.foreach_get("polygon_index", of)
    mesh.polygons.foreach_get("normal", way)
    co, tri, way = co.reshape(-1, 3), tri.reshape(-1, 3), way.reshape(-1, 3)
    back = turned_whole(mesh, way)
    way[back] *= -1
    over = (np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]]) * way[of]).sum(1) / 2
    turned = over < -1e-7
    if not turned.any():
        return 0
    over = np.bincount(of, np.maximum(-over, 0), m)                     # how much of each face lies turned over
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    narrow = bm.faces.layers.int.get("rounded")
    back = {bm.faces[int(i)] for i in back}
    facing = lambda f: -f.normal if f in back else f.normal
    numbers = [bm.loops.layers.float.values(), bm.loops.layers.int.values()]
    fields = [k for kind in ("float_vector", "float_color", "color") for k in getattr(bm.loops.layers, kind).values()]
    maps, numbers = bm.loops.layers.uv.values(), [k for q in numbers for k in q]

    def same(e, f, g):
        """Is this edge only a joint in one flat area, with the stones laid alike on both sides?"""
        if (narrow and (f[narrow] or g[narrow])) or f.material_index != g.material_index or facing(f).dot(facing(g)) < (0.98 if f in back or g in back else 1 - 2e-6):
            return False
        for v in e.verts:
            a, b = (next(q for q in h.loops if q.vert == v) for h in (f, g))
            if any((a[k] - b[k]).length > 1e-3 for k in fields if hasattr(a[k], "length")) or any((a[k].uv - b[k].uv).length > 1e-3 for k in maps):
                return False
        return True

    seen, gone, worst = set(), [], 0.0
    over = {bm.faces[int(i)]: over[i] for i in np.unique(of[turned])}
    for first in over:
        if first in seen:
            continue
        area, todo = {first}, [first]
        while todo:
            f = todo.pop()
            for e in f.edges:
                if len(e.link_faces) == 2:
                    g = e.link_faces[0] if e.link_faces[1] == f else e.link_faces[1]
                    if g not in area and same(e, f, g):
                        area.add(g)
                        todo.append(g)
        seen |= area
        rim = [e for f in area for e in f.edges if sum(g in area for g in e.link_faces) == 1]
        if len(rim) < 3:
            continue
        wide = max(area, key=lambda f: f.calc_area())
        turn, o = facing(wide).to_track_quat("Z", "Y").inverted(), wide.verts[0].co.copy()
        verts = list({v: 0 for e in rim for v in e.verts})
        at = {v: k for k, v in enumerate(verts)}
        flat = [(turn @ (v.co - o)).to_2d() for v in verts]
        pts, _, faces, came, _, _ = delaunay_2d_cdt(flat, [(at[e.verts[0]], at[e.verts[1]]) for e in rim], [], 0, 1e-7)
        a, b = (np.array([flat[at[e.verts[k]]] for e in rim]) for k in (0, 1))
        cut = []
        for q in faces:
            x, y = (pts[q[0]] + pts[q[1]] + pts[q[2]]) / 3
            cross = (a[:, 1] > y) != (b[:, 1] > y)
            with np.errstate(divide="ignore", invalid="ignore"):
                if (cross & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0])).sum() % 2:
                    cut.append(q)
        size = sum(abs((pts[q[1]] - pts[q[0]]).cross(pts[q[2]] - pts[q[0]])) / 2 for q in cut)
        off = abs(size - sum(f.calc_area() for f in area))
        if off > 1e-3 + 1e-3 * size + 4 * sum(over.get(f, 0.0) for f in area):      # never lose a piece of wall for the sake of a speck
            worst = max(worst, off)
            continue
        source, up = {}, facing(wide).copy()
        for f in area:
            for q in f.loops:
                source.setdefault(q.vert, q)
        made, given = {}, []
        for q in cut:
            own = []
            for k in q:
                if came[k]:
                    own.append(verts[came[k][0]])
                else:                                                   # two edges cross here: a point of its own
                    if k not in made:
                        made[k] = bm.verts.new(turn.inverted() @ Vector((*pts[k], 0)) + o)
                        source[made[k]] = source[min(verts, key=lambda v: (flat[at[v]] - pts[k]).length_squared)]
                    own.append(made[k])
            if len(set(own)) == 3:
                given.append(own if (own[1].co - own[0].co).cross(own[2].co - own[0].co).dot(up) > 0 else own[::-1])
        for own in given:
            if bm.faces.get(own):
                continue
            g = bm.faces.new(own, first)
            for new, v in zip(g.loops, own):
                for k in numbers + fields:
                    new[k] = source[v][k]
                for k in maps:
                    new[k].uv = source[v][k].uv
        gone += list(area)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(mesh)
    bm.free()
    if worst:
        print("UNFOLD", mesh.name, "a flat area left as it was, %.3f m2 in doubt" % worst, flush=True)
    return len(gone)


def light(mesh, smooth=32):
    """Set the way every corner of a finished mesh faces. A wall keeps its own direction up to its edge, a curve turns evenly from one upright to the
    next, and the narrow rounding of an edge turns from the one wall to the other. Run it again whenever the points of the mesh have been moved."""
    made, n, loops = mesh.attributes.get("rounded"), len(mesh.polygons), len(mesh.loops)
    if not made or not n:
        return

    def read(source, name, size, kind=float):
        out = np.empty(size, kind)
        source.foreach_get(name, out)
        return out
    new = read(made.data, "value", n, np.int32) > 0
    co, corner, start, total = read(mesh.vertices, "co", len(mesh.vertices) * 3).reshape(-1, 3), read(mesh.loops, "vertex_index", loops, np.int32), read(mesh.polygons, "loop_start", n, np.int32), read(mesh.polygons, "loop_total", n, np.int32)
    face, edge = np.repeat(np.arange(n), total), read(mesh.loops, "edge_index", loops, np.int32)
    after = np.arange(loops) + 1
    after[start + total - 1] = start
    way = read(mesh.polygons, "normal", n * 3).reshape(-1, 3)
    here = np.unique(np.round(co / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()[corner]      # points in one place count as one

    # Which corners share their light: those of faces that meet at an edge without a break, and those of one face in one place.
    group = np.arange(loops)
    order = np.lexsort((face, here))
    same = (here[order][1:] == here[order][:-1]) & (face[order][1:] == face[order][:-1])
    a, b = [order[1:][same]], [order[:-1][same]]
    by = np.argsort(edge, kind="stable")
    uses = np.bincount(edge, minlength=len(mesh.edges))
    first = np.cumsum(uses) - uses
    pairs = np.flatnonzero(uses == 2)
    p, q = by[first[pairs]], by[first[pairs] + 1]
    sides, busy = (p, q), uses > 2
    kink = mesh.attributes.get("kink")
    kink = read(kink.data, "value", len(mesh.edges), np.int32)[pairs] > 0 if kink else np.zeros(len(pairs), bool)
    ok = ~new[face[p]] & ~new[face[q]] & ~kink & ((way[face[p]] * way[face[q]]).sum(1) > cos(radians(smooth))) & (corner[p] != corner[q])
    p, q = p[ok], q[ok]
    a, b = np.concatenate(a + [p, after[p]]), np.concatenate(b + [after[q], q])
    while True:
        low = group.copy()
        np.minimum.at(low, a, group[b])
        np.minimum.at(low, b, group[a])
        low = low[low]
        if (low == group).all():
            break
        group = low

    back = np.empty(loops, np.int64)
    back[after] = np.arange(loops)
    u, v = co[corner[after]] - co[corner], co[corner[back]] - co[corner]
    size = np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1)
    wide = np.where(size > 1e-10, np.arccos(np.clip((u * v).sum(1) / np.maximum(size, 1e-10), -1, 1)), 0.0)
    long = np.zeros(n)
    np.maximum.at(long, face, np.linalg.norm(u, axis=1))
    wide *= np.clip(read(mesh.polygons, "area", n) / np.maximum(long, 1e-9) / 0.008, 1e-3, 1)[face]      # a sliver has no say in how the wall beside it is lit
    out = np.stack([np.bincount(group, wide * way[face, k], loops) for k in range(3)], 1)[group]
    long = np.linalg.norm(out, axis=1)
    out = np.where(long[:, None] > 1e-6, out / np.maximum(long, 1e-6)[:, None], way[face])

    # The rounding takes the light of the wall that it touches, and along its middle the mean of its own two strips.
    soft = np.flatnonzero(new[face])
    if len(soft):
        by = np.argsort(here, kind="stable")
        uses = np.bincount(here)
        first = np.cumsum(uses) - uses
        many = uses[here[soft]]
        p = np.repeat(soft, many)
        q = by[np.repeat(first[here[soft]] - (np.cumsum(many) - many), many) + np.arange(many.sum())]
        near = (way[face[p]] * out[q]).sum(1)
        wall, own = ~new[face[q]] & (near > 0.5), new[face[q]] & ((way[face[p]] * way[face[q]]).sum(1) > 0.5)
        mean = np.stack([np.bincount(p[own], way[face[q[own]], k], loops) for k in range(3)], 1)[soft]
        out[soft] = mean / np.maximum(np.linalg.norm(mean, axis=1), 1e-9)[:, None]
        best = np.full(loops, -1.0)
        np.maximum.at(best, p[wall], near[wall])
        hit = wall & (near >= best[p] - 1e-9)
        out[p[hit]] = out[q[hit]]
        void = np.linalg.norm(out, axis=1) < 0.5
        out[void] = way[face[void]]
    if "custom_normal" in mesh.attributes:
        mesh.attributes.remove(mesh.attributes["custom_normal"])
    mesh.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", out.ravel().astype(np.float32))

    # The renderer keeps one light to a point and parts the points only along edges marked sharp. So every edge across which the light changes is marked.
    p, q = sides
    even = (corner[p] != corner[q]) & ((out[p] * out[after[q]]).sum(1) > 1 - 1e-5) & ((out[after[p]] * out[q]).sum(1) > 1 - 1e-5)
    sharp = mesh.attributes.get("sharp_edge") or mesh.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    mark = read(sharp.data, "value", len(mesh.edges), bool)
    mark[pairs[~even]] = True
    mark[busy] = True
    sharp.data.foreach_set("value", mark)

    # Where a point still serves two lights, at a speck of a face in a corner, the widest face there decides.
    trial = mesh.copy()
    trial.split_faces()
    point, area = read(trial.loops, "vertex_index", loops, np.int32), read(mesh.polygons, "area", n)[face]
    chief = np.empty(len(trial.vertices), np.int64)
    by = np.argsort(area, kind="stable")
    chief[point[by]] = by
    chief = chief[point]
    lent = (out * out[chief]).sum(1) < 0.98
    bpy.data.meshes.remove(trial)
    if lent.any():
        out[lent] = out[chief[lent]]
        mesh.attributes["custom_normal"].data.foreach_set("vector", out.ravel().astype(np.float32))
    mesh.update()


def one_part(draw):
    """Everything that this call draws belongs together."""
    @wraps(draw)
    def drawn(self, *a, **k):
        if not self.within:
            self.parts += 1
        self.within += 1
        try:
            return draw(self, *a, **k)
        finally:
            self.within -= 1
    return drawn


class Body:
    """Collect faces under one object, with a slot for each material."""

    def __init__(self, name, collection, bevel=0.0):
        self.name, self.collection, self.bevel = name, collection, bevel
        self.v, self.f, self.m, self.slots, self.runs, self.corners, self.bowed = [], [], [], [], {}, set(), set()
        self.part, self.parts, self.within = [], 0, 0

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
        self.part.append(self.parts if self.within else -1)

    @one_part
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

    @one_part
    def panel(self, path, shape, d0, d1, face, back, reveal, cap, step=2.5, outer=None):
        """Extrude a shape drawn in (s, z) between two depths."""
        cuts = path.cuts(step=step)
        self.corners.update(path.joints()[0])
        outer, bent = (outer or shape).boundary, getattr(path, "bent", False)
        # On a curve the wall is also cut at both sides of each opening. Every piece then runs from one upright to the next, and the light turns evenly across it.
        bows = path.joints()[1]
        if bows:
            cuts = sorted(cuts + [x for x in sides(shape) if any(a < x < b for a, b in bows) and min(abs(x - c) for c in cuts) > 1e-5])
        cells = [(a, b, any(p - EPS < a and b < q + EPS for p, q in bows), pieces(shape.intersection(box(a, -999, b, 999)))) for a, b in zip(cuts, cuts[1:])]
        marks = {}
        for a, b, bow, found in cells:
            for q in found if bows else ():
                for s, z, *_ in q.exterior.coords:
                    if s - a < 1e-7 or b - s < 1e-7:
                        marks.setdefault(round(s, 6), set()).add(round(z, 7))
        for a, b, bow, found in cells:
            for q in found:
                flat = triangles(q)
                if bow and not q.interiors:
                    flat = [noded(ring(q.exterior) if q.exterior.is_ccw else ring(q.exterior)[::-1], marks)]
                    self.bowed |= {len(self.f), len(self.f) + 1}
                for tri in flat:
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

    @one_part
    def block(self, path, s0, s1, z0, z1, d0, d1, mat, step=2.5):
        """A bar that follows the path from s0 to s1."""
        d0, d1 = max(d0, d1), min(d0, d1)
        cuts = path.cuts(s0, s1, step)
        self.corners.update(path.joints()[0])
        p = [[path.map(s, z, d) for z, d in ((z0, d0), (z1, d0), (z1, d1), (z0, d1))] for s in cuts]
        for a, b, u, w in zip(p, p[1:], cuts, cuts[1:]):
            for i in range(4):
                j = (i + 1) % 4
                self.face([a[i], b[i], b[j], a[j]], mat, getattr(path, "bent", False) and [u, w, w, u])
        if not (path.closed and s0 < EPS and s1 > path.length - EPS):
            self.face([p[0][i] for i in range(4)], mat)
            self.face([p[-1][i] for i in reversed(range(4))], mat)

    @one_part
    def profile(self, path, pts, mat, s0=0.0, s1=None, step=2.5):
        """Sweep a closed (d, z) outline along the path, listed anticlockwise."""
        s1 = path.length if s1 is None else s1
        cuts = path.cuts(s0, s1, step)
        self.corners.update(path.joints()[0])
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

    @one_part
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

    @one_part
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

    @one_part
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

    def outwards(self):
        """Turn round every face that looks into the solid it belongs to."""
        bm = bmesh.new()
        points = [bm.verts.new(p) for p in self.v]
        number, faces = bm.faces.layers.int.new("number"), []
        for i, f in enumerate(self.f):
            faces.append(bm.faces.new([points[k] for k in f]))
            faces[-1][number] = i
        bm.normal_update()
        before = {i: f.normal.copy() for i, f in enumerate(faces)}
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            i = f[number]
            if f.normal.dot(before[i]) < 0:
                self.f[i] = self.f[i][::-1]
                if i in self.runs:
                    self.runs[i] = list(self.runs[i])[::-1]
        bm.free()

    def make(self, mats, smooth=32, outward=False):
        """outward turns every face away from the solid it belongs to, where a drawing gave them in either order."""
        flat = []
        if self.f:
            if outward:
                self.outwards()
            self.v, flat = apart(self.collection, self.v, self.f, self.part if len(self.part) == len(self.f) else [-1] * len(self.f))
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
        bow, kink = bm.faces.layers.int.new("bow"), bm.edges.layers.int.new("kink")
        for i, f in enumerate(bm.faces):
            f[bow] = i in self.bowed
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        if outward:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        whole(bm, bow)
        for f in bm.faces:
            f.smooth = True
        limit = radians(smooth)
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < limit
            if e.smooth and self.corners:
                (ax, ay, _), (bx, by, _) = (v.co for v in e.verts)
                if any(max(abs((ax - x) * v - (ay - y) * u), abs((bx - x) * v - (by - y) * u)) < 3e-4 and abs((ax - x) * u + (ay - y) * v) < 2 for x, y, u, v in self.corners):
                    e.smooth, e[kink] = False, 1
        if self.bevel:
            rounding(bm, self.bevel)
        bm.faces.layers.int.remove(bow)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(self.name, mesh)
        self.collection.objects.link(ob)
        if self.bevel:
            b = ob.modifiers.new("Edges", "BEVEL")
            b.width, b.segments, b.limit_method, b.use_clamp_overlap = self.bevel, 2, "WEIGHT", False
            finish(ob, smooth)
        if flat:
            laid_down.setdefault(self.collection.name, {})[ob.name] = ob.data.as_pointer(), flat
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
