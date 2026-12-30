"""The land, sea, plants and light round one building elsewhere on Leros.

Each place on the page's list "The rest of Leros" is a small scene of its own. It has its own flat coordinates: x runs along the
main front, y away from it into the building, both in metres from the place's own origin. Heights are those of the whole study,
so the sea lies at -0.4 everywhere.

    s = Stage(at=(2700, -1035), turn=35)          the place on the study's grid, and which way its front lies
    s.level(polygon, 1.9, ease=6, kind="trod")    ground made level, or trodden bare, before the land is raised
    s.land(eye=(x, y))                            the island, finest where the camera stands
    s.sea(); s.scrub(...); s.meadow(...)          water, bushes on the slopes, grass at the camera's feet
    s.look(...)                                   sun, sky and camera

The large form of the land is the Copernicus surface model, with a point every 30 metres or so, and the coast is
OpenStreetMap's. What lies between them is invented, as it is round Portolago: crags on the steep ground, gullies, scrub.
"""

import json
import random
import sys
from functools import cache
from math import cos, degrees, hypot, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# The atlas has files of the same names as some here (gonia.py), so it comes last.
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))
if str(ROOT / "pipeline" / "atlas") not in sys.path:
    sys.path.append(str(ROOT / "pipeline" / "atlas"))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
import shapely  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from numba import njit, prange  # noqa: E402
from PIL import Image  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import materials as M  # noqa: E402

SEA = -0.4


@njit(cache=True, parallel=True)
def reach(x, y, a, b):
    """Distance from each point to the nearest of many short lines."""
    out = np.empty(len(x))
    for i in prange(len(x)):
        best = 1e18
        for k in range(len(a)):
            ux, uy = b[k, 0] - a[k, 0], b[k, 1] - a[k, 1]
            px, py = x[i] - a[k, 0], y[i] - a[k, 1]
            n = ux * ux + uy * uy
            t = min(1.0, max(0.0, (px * ux + py * uy) / n)) if n > 0 else 0.0
            d = (px - t * ux) ** 2 + (py - t * uy) ** 2
            if d < best:
                best = d
        out[i] = best ** 0.5
    return out


def edges(shape):
    """The outline of a shape as two lists of points, start and end."""
    a, b = [], []
    for g in getattr(shape, "geoms", [shape]):
        for r in [g.exterior, *g.interiors] if hasattr(g, "exterior") else [g]:
            c = np.array(r.coords)[:, :2]
            a.append(c[:-1])
            b.append(c[1:])
    return np.concatenate(a), np.concatenate(b)


def apart(shape, x, y):
    """Distance to a shape's outline, negative inside it."""
    d = reach(np.ravel(x).astype(float), np.ravel(y).astype(float), *edges(shape))
    return np.where(shapely.contains_xy(shape, np.ravel(x), np.ravel(y)), -d, d)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


@cache
def island():
    """The coast on the study's grid, and the surface model with a function that reads it."""
    from grid import utm
    data = json.loads((ROOT / "data/island/osm/leros.geojson").read_text())
    shape = data["features"][0]["geometry"]
    rings = [shape["coordinates"][0]] if shape["type"] == "Polygon" else [p[0] for p in shape["coordinates"]]
    coast = unary_union([Polygon([utm(*p[:2]) for p in r]).buffer(0) for r in rings])
    z = np.asarray(Image.open(ROOT / "data/island/copernicus/leros-dsm.tif"), np.float64)
    # Trees and roofs stand up in the model. A light blur takes the worst of them out.
    k, first = np.array([0.25, 0.5, 0.25]), z
    for axis in (0, 1):
        z = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 1, "edge"), k, "valid"), axis, z)
    # The blur would also take 4 to 7 m off the summits, which carry nothing but scrub, so there the model is left as it is. The hill of
    # the castle is the exception, because the castle stands up in it.
    a, m = degrees_from_grid()
    east, north = np.array([3200.0, -1180.0])
    row, col = (0.07 - (m[1, 0] * (east - a[0]) + m[1, 1] * (north - a[1]))) * 3600 - 0.5, (0.10 + m[0, 0] * (east - a[0]) + m[0, 1] * (north - a[1])) * 3600 - 0.5
    j, i = np.mgrid[:z.shape[0], :z.shape[1]]
    away = np.clip((np.hypot(j - row, i - col) - 14) / 6, 0, 1)
    z = z + (first - z) * np.clip((z - 100) / 40, 0, 1) * away
    return coast, z


@cache
def degrees_from_grid():
    """A flat fit of longitude and latitude over the island. It is out by less than a metre."""
    from grid import utm
    a, b, c = (np.array(utm(*p)) for p in ((26.85, 37.15), (26.90, 37.15), (26.85, 37.20)))
    return a, np.linalg.inv(np.c_[(b - a) / 0.05, (c - a) / 0.05])


# Where the surface model, whose points lie 30 m apart, has worn the hill smooth: a line, the metres to add along it, and half its width.
# Both come from one photograph of about 1935, taken beside the Carabinieri barracks, whose skyline agrees with the model everywhere
# else to a metre or two. The knoll of Prophet Elias, west of the castle, is 10 m higher in it. The foot of the cliff under the castle's
# south-west wall is lower, for in the photograph neither ground nor houses show over the roof of the barracks there.
CRESTS = [(LineString([(2985, -880), (3035, -930), (3066, -968), (3088, -1008), (3092, -1018)]), 10.0, 34.0),
          (LineString([(3152, -1252), (3200, -1250), (3250, -1258), (3300, -1271)]), -11.0, 22.0)]


def surveyed(e, n):
    """Heights from the surface model at places on the grid, curving smoothly between its points."""
    h = read(e, n)
    for line, more, wide in CRESTS:
        d = shapely.distance(line, shapely.points(np.asarray(e, float), np.asarray(n, float)))
        h = h + np.where(h > 40, more, more * np.clip(h, 0, 40) / 40) * np.exp(-(d / wide) ** 2 / 2)
    return h


def read(e, n):
    """The surface model as it is."""
    _, z = island()
    a, m = degrees_from_grid()
    u, v = np.asarray(e) - a[0], np.asarray(n) - a[1]
    row, col = (37.22 - (37.15 + m[1, 0] * u + m[1, 1] * v)) * 3600 - 0.5, (26.85 + m[0, 0] * u + m[0, 1] * v - 26.75) * 3600 - 0.5
    H, W = z.shape
    j, i = np.floor(row).astype(int), np.floor(col).astype(int)
    p, q = row - j, col - i

    def four(t):
        return ((-t + 2 * t ** 2 - t ** 3) / 2, (2 - 5 * t ** 2 + 3 * t ** 3) / 2, (t + 4 * t ** 2 - 3 * t ** 3) / 2, (-t ** 2 + t ** 3) / 2)
    out = 0.0
    for a_, f in enumerate(four(p)):
        for b_, g in enumerate(four(q)):
            out = out + f * g * z[np.clip(j + a_ - 1, 0, H - 1), np.clip(i + b_ - 1, 0, W - 1)]
    return np.where((j < 0) | (i < 0) | (j >= H) | (i >= W), 0.0, out)


def grown(kinds, high):
    """Leave out seedlings: enlarged to the height asked for, their few leaves would be as long as an arm."""
    return [k for k in kinds if k["tall"] * 2.6 >= high] or [max(kinds, key=lambda k: k["tall"])]


def growing(key, high):
    """The plants of one kind that suit a height. Mastic is made here, leaf by leaf; the rest are scans."""
    import mastic
    import town
    return mastic.make(5) if key == "lentisk" else grown(town.plants()[key], high)


class Stage:
    def __init__(self, at, turn=0.0, seed=1912, title="Island"):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        self.at, self.turn, self.seed = at, turn, seed
        self.c, self.s = cos(radians(turn)), sin(radians(turn))
        self.scene = bpy.context.scene
        self.scene.unit_settings.system = "METRIC"
        self.group = bpy.data.collections.new(title)
        self.scene.collection.children.link(self.group)
        self.levels, self.no, self.deep, self.rnd = [], [], [], random.Random(seed)
        self.arc, self.eye = None, (0, 0)
        coast, _ = island()
        self.coast = shapely.transform(coast.intersection(Point(at).buffer(7000)), lambda p: np.stack(self.local(p[:, 0], p[:, 1]), 1))
        self.cut = []

    # Coordinates ------------------------------------------------------------

    def grid(self, x, y):
        return self.at[0] + self.c * x - self.s * y, self.at[1] + self.s * x + self.c * y

    def local(self, e, n):
        u, v = np.asarray(e) - self.at[0], np.asarray(n) - self.at[1]
        return self.c * u + self.s * v, -self.s * u + self.c * v

    # Ground -----------------------------------------------------------------

    def level(self, shape, z, ease=6.0, kind=None, rough=0.0):
        """Fix the ground inside a shape. z is a height, a function of (x, y), or None to leave the height alone.
        kind: 'trod' for bare earth, 'built' where nothing may grow, 'crag' for living rock."""
        self.levels.append((Polygon(shape) if isinstance(shape, (list, tuple)) else shape, z, ease, kind, rough))

    def reclaim(self, shape):
        """Land won from the sea since, or a quay that the modern coast does not know: joined to the island."""
        self.coast = self.coast.union(Polygon(shape) if isinstance(shape, (list, tuple)) else shape)

    def drown(self, shape):
        """Modern filling taken away again."""
        self.coast = self.coast.difference(Polygon(shape) if isinstance(shape, (list, tuple)) else shape)

    def dredge(self, shape, z=-3.4, slope=2.5):
        """Deep water up to the foot of a quay: the bed falls to z within slope metres of the shape's edge."""
        self.deep.append((Polygon(shape) if isinstance(shape, (list, tuple)) else shape, z, slope))

    def face(self, eye, to, half=36.0):
        """Say where the camera will stand and look, so that plants and houses are only set where it can see them."""
        self.eye = eye[:2]
        w = degrees(np.arctan2(to[1] - eye[1], to[0] - eye[0]))
        self.arc = (w - half, w + half)

    def seen(self, x, y, close=25.0):
        """Whether a place lies in the camera's view, or close enough to throw a shadow into it."""
        if self.arc is None:
            return True
        w, d = degrees(np.arctan2(y - self.eye[1], x - self.eye[0])), hypot(x - self.eye[0], y - self.eye[1])
        return d < close or (w - self.arc[0]) % 360 < self.arc[1] - self.arc[0]

    def natural(self, x, y, wild=None):
        """The land before anyone levelled it. wild (0 to 1) says how much the invented crags may show."""
        import shore
        e, n = self.grid(x, y)
        h = surveyed(e, n)
        d = -apart(self.coast, x, y)
        near = smooth(d / 70)
        h = np.maximum(h, 1.0) * near + np.minimum(np.maximum(h, 0.6), 0.05 + 0.16 * np.maximum(d, 0)) * (1 - near)
        step = 12.0
        slope = np.hypot(surveyed(e + step, n) - surveyed(e - step, n), surveyed(e, n + step) - surveyed(e, n - step)) / (2 * step)
        steep = smooth((slope - 0.10) / 0.35)
        big, mid = shore.noise(e, n, 46, 4, 0.55, True, 3), shore.noise(e, n, 13, 4, 0.55, True, 5)
        crag = steep * np.clip(big - 0.35, 0, None) * 3.2 + (0.25 + 0.75 * steep) * np.clip(mid - 0.45, 0, None) * 0.9
        gully = -steep * np.clip(shore.noise(e, n, 95, 3, 0.5, True, 8) - 0.55, 0, None) * 5.0
        lump = 0.10 * shore.noise(e, n, 4.2, 4, 0.6, False, 2)
        if self.eye is not None:           # across a bay their feet would draw a dark line round every gap, so there they swell out of the slope instead
            far = smooth((np.hypot(x - self.eye[0], y - self.eye[1]) - 350) / 700)
            crag = crag * (1 - far) + far * 0.7 * crag ** 2 / (crag + 0.7)
        k = near * (1 if wild is None else wild)
        rock = np.clip(crag / 1.6, 0, 1) * k
        h = np.where(d > 0, h + (crag + gully + lump) * k, h)
        # The shore is broken rock, and the bed falls away below the water.
        ledge = shore.noise(e, n, 5.5, 4, 0.6, True, 11) * 0.55 * smooth((14 - np.abs(d)) / 10)
        bed = SEA - 0.12 - 0.22 * np.maximum(-d, 0) ** 0.9
        h = np.where(d > 0, np.maximum(h, SEA + 0.05) + ledge * (k * 0.8 + 0.2), bed + 0.6 * ledge)
        return h, d, rock, slope

    @staticmethod
    def around(q, x, y, far):
        """Distance to a shape's outline, worked out only where the shape is near enough to matter."""
        a, b, c, d = q.bounds
        out, near = np.full(len(x), 1e6), (x > a - far) & (x < c + far) & (y > b - far) & (y < d + far)
        if near.any():
            out[near] = apart(q, x[near], y[near])
        return out

    def height(self, x, y):
        """Ground heights as laid, with what each point is: rock, trodden, built."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        shape = x.shape
        x, y = x.ravel(), y.ravel()
        wild, trod, built = np.ones(len(x)), np.zeros(len(x)), np.zeros(len(x), bool)
        away = [self.around(q, x, y, 3 * ease + 12) for q, _, ease, *_ in self.levels]
        for (q, z, ease, kind, rough), d in zip(self.levels, away):
            wild = np.minimum(wild, smooth((d - 0.5 * ease) / (2.5 * ease + 8)) if z is not None or kind != "trod" else 0.25 + 0.75 * smooth((d + 1.0) / 6.0))
        h, d0, rock, slope = self.natural(x, y, wild)
        import shore
        stray = 0.62 * shore.noise(x, y, 2.7, 3, 0.55, False, 23)         # feet do not keep to a line, and grass comes back unevenly
        for (q, z, ease, kind, rough), d in zip(self.levels, away):
            if z is not None:
                k = 1 - smooth(d / max(ease, 1e-6))
                to = z(x, y) if callable(z) else z
                if rough:
                    to = to + rough * (0.8 * shore.noise(x, y, 5.0, 3, 0.45, False, 21) + 0.25 * shore.noise(x, y, 0.7, 3, 0.5, False, 22))
                h = h * (1 - k) + to * k
                rock = np.maximum(rock * (1 - k), k if kind == "crag" else 0)
            if kind == "trod":
                trod = np.maximum(trod, 1 - smooth((d + stray + 0.5) / 3.0))
            built |= (d < 0.4) & (kind == "built")
        for q, z, fall in self.deep:
            d = self.around(q, x, y, 3.0)
            h = np.where(d < 0, np.minimum(h, z + (np.maximum(h, z) - z) * (1 - smooth(-d / fall)) - 0.8 * smooth(-d / 0.3)), h)
        return tuple(v.reshape(shape) for v in (h, d0, rock, trod, built, slope))

    def land(self, eye=(0, 0), near=0.35, far=7000.0, turns=1100, mat=None):
        """Raise the land in rings round the camera, fine at its feet and coarse on the horizon."""
        r = [near]
        while r[-1] < far:
            r.append(r[-1] + max(0.10, r[-1] * 2 * pi / turns * 1.05))
        r = np.array(r)
        w = np.linspace(0, 2 * pi, turns, endpoint=False)
        x, y = eye[0] + np.outer(r, np.cos(w)), eye[1] + np.outer(r, np.sin(w))
        self.eye = eye
        h, d, rock, trod, built, slope = self.height(x, y)
        n, m = x.shape
        co = np.stack([x, y, h], -1).reshape(-1, 3)
        idx = np.arange(n * m).reshape(n, m)
        nxt = np.roll(idx, -1, 1)
        q = np.stack([idx[:-1], idx[1:], nxt[1:], nxt[:-1]], -1).reshape(-1, 4)
        deep = (d < -60).ravel()
        q = q[~deep[q].all(1)]
        cap = len(co)
        co = np.vstack([co, [[eye[0], eye[1], float(h[0].mean())]]])
        for c in self.cut:       # cellars, trenches and tunnel mouths: no ground there
            inside = shapely.contains_xy(c, co[:, 0], co[:, 1])
            q = q[~inside[q].all(1)]
        me = bpy.data.meshes.new("Land")
        me.from_pydata([], [], [])
        me.vertices.add(len(co))
        me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        tri = np.stack([np.full(m, cap), idx[0], nxt[0]], 1)
        loops = np.concatenate([q.ravel(), tri.ravel()])
        start = np.concatenate([np.arange(len(q)) * 4, len(q) * 4 + np.arange(m) * 3])
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops.astype(np.int32))
        me.polygons.add(len(start))
        me.polygons.foreach_set("loop_start", start.astype(np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(start), bool))
        for name, v in (("rock", rock), ("flat", 1 - smooth((slope - 0.07) / 0.13)), ("trod", trod), ("open", np.ones_like(h)), ("wet", smooth((0.9 - h) / 1.0) * (d > -2)), ("far", np.repeat(smooth((r - 90) / 160)[:, None], m, 1)), ("remote", np.repeat(smooth((r - 350) / 900)[:, None], m, 1))):
            me.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.append(v.ravel(), v[0].mean()).astype(np.float32))
        me.materials.append(mat or ground())
        o = bpy.data.objects.new("Land", me)
        self.group.objects.link(o)
        self.tree = BVHTree.FromPolygons(co.tolist(), q.tolist())
        print("LAND", len(q), "faces", flush=True)
        return o

    def on(self, x, y):
        """Where a plumb line at (x, y) meets the ground, and which way the ground faces."""
        hit, up, *_ = self.tree.ray_cast(Vector((x, y, 2000)), Vector((0, 0, -1)))
        return (hit, up if up.z > 0 else -up) if hit else (None, None)

    def sea(self, level=SEA, chop=1.0):
        """The bay. chop raises the short waves near a beach."""
        import town
        me = bpy.data.meshes.new("Sea")
        n = 24
        ring = [(9000 * cos(2 * pi * k / n), 9000 * sin(2 * pi * k / n), level) for k in range(n)]
        me.from_pydata(ring, [], [tuple(range(n))])
        me.materials.append(town.sea(chop))
        o = bpy.data.objects.new("Sea", me)
        self.group.objects.link(o)
        return o

    # Plants and stones --------------------------------------------------------

    def keep(self, *shapes):
        """Nothing may grow here."""
        self.no += [Polygon(s) if isinstance(s, (list, tuple)) else s for s in shapes]

    def free(self, x, y):
        out = np.ones(len(x), bool)
        for q in self.no + [q for q, _, _, kind, _ in self.levels if kind == "built"]:
            out &= ~shapely.contains_xy(q, x, y)
        return out

    def scatter(self, key, count, near=6.0, far=900.0, size=(0.7, 1.7), gather=1.0, name=None, where=None, lowest=0.4, trodden=False, steepest=1.2, arc=None, seed=0, spread=1.6, dense=None):
        """Sow plants or stones over the open land, thinning with distance and gathering in drifts. size is their height in metres.
        dense: sow by the ground instead, so many to a square metre near by, fewer and larger farther off, and count is only the most there may be."""
        import shore
        r = np.random.default_rng(self.seed + seed + sum(map(ord, key)))
        d = near + (far - near) * r.random(count) ** spread
        arc = arc or self.arc
        if dense:
            step = np.linspace(near, far, 2000)
            thin = np.minimum(1, (80 / step) ** 0.75)
            total = np.cumsum(dense * thin * step) * (step[1] - step[0]) * (2 * pi if arc is None else np.radians(abs(arc[1] - arc[0])))
            count = int(min(count, total[-1]))
            d = np.interp(r.random(count) * total[-1], total, step)
        w = r.uniform(0, 2 * pi, count) if arc is None else np.radians(r.uniform(*arc, count))
        x, y = self.eye[0] + d * np.cos(w), self.eye[1] + d * np.sin(w)
        if where is not None and spread == 1.0 and not dense:            # sow within the shape itself
            a, b, c, e = where.bounds
            x, y = r.uniform(a, c, count), r.uniform(b, e, count)
            d = np.hypot(x - self.eye[0], y - self.eye[1])
        e, n = self.grid(x, y)
        drift = smooth(0.5 + 0.55 * shore.noise(e, n, 38, 3, 0.6, False, 31))
        ok = self.free(x, y) & (r.random(count) < (1 - gather) + gather * drift)
        if where is not None:
            ok &= shapely.contains_xy(where, x, y) & (d > near) & (d < far)
        x, y, d = x[ok], y[ok], d[ok]
        h, coast, rock, trod, built, slope = self.height(x, y)
        ok = (h > lowest) & ~built & (slope < steepest) & ((trod < 0.25) | trodden) & (coast > 1.0)
        x, y, d, h, slope = x[ok], y[ok], d[ok], h[ok], slope[ok]
        met = [self.on(a, b) for a, b in zip(x, y)]
        z = np.array([p.z if p else -99 for p, _ in met])
        up = np.array([tuple(q) if q else (0, 0, 1) for _, q in met]).reshape(-1, 3)
        self.set_down(key, name, size, x, y, z, up, slope, d if dense else None, r)

    def along(self, key, lines, step, wide, size, name, seed=0):
        """Sow along lines on the ground: one plant to every step metres, strayed up to wide metres to either side."""
        r = np.random.default_rng(self.seed + seed)
        x, y = [], []
        for line in lines:
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
            at = r.uniform(0, s[-1], r.poisson(s[-1] / step))
            x.append(np.interp(at, s, line[:, 0]) + r.uniform(-wide, wide, len(at)))
            y.append(np.interp(at, s, line[:, 1]) + r.uniform(-wide, wide, len(at)))
        if not x:
            return
        x, y = np.concatenate(x), np.concatenate(y)
        ok = self.free(x, y)
        x, y = x[ok], y[ok]
        met = [self.on(a, b) for a, b in zip(x, y)]
        z = np.array([p.z if p else -99 for p, _ in met])
        up = np.array([tuple(q) if q else (0, 0, 1) for _, q in met]).reshape(-1, 3)
        slope = np.hypot(up[:, 0], up[:, 1]) / np.maximum(up[:, 2], 0.1)
        self.set_down(key, name, size, x, y, z, up, slope, None, r)

    def set_down(self, key, name, size, x, y, z, up, slope, d, r):
        """Stand plants or stones of one kind at chosen places. d: how far off each is, if those far off are to be larger."""
        import hills
        kinds = growing(key, size[1])
        who = r.integers(0, len(kinds), len(x))
        for k, plant in enumerate(kinds):
            m = (who == k) & (z > -50)
            high = r.uniform(*size, m.sum()) / max(plant["tall"], 0.05) * (1 + d[m] / 900 if d is not None else 1)
            # The scale of the plant itself is kept by its own matrix when it is copied, so the squares carry the rest.
            # A bush leafs from the ground up, and on a slope its lower side hangs over nothing, so it is bedded in by a share of its height.
            bare, hang = dict(lentisk=(0.04, 0.45), spurge=(0.05, 0.25), heath=(0.05, 0.25), olive=(0.0, 0.10), rock=(0.10, 0.30), boulder=(0.10, 0.30)).get(key, (0.0, 0.1))
            # Cushions lie on the slope as moss does on a stone, so little of them hangs. A bush rights itself.
            lean = dict(heath=0.85, spurge=0.85, rock=0.9, stone=1.0, boulder=0.7, lentisk=0.35, grass=0.3).get(key, 0.0)
            sink = high * plant["tall"] * (bare + hang * (1 - lean) * np.minimum(slope[m], 0.8))
            p = np.stack([x[m], y[m], z[m] - 0.02 - sink, high, r.uniform(0, 2 * pi, m.sum())], 1)
            if len(p):
                hills.sow(bpy, f"{name or key} {k}", plant, p, high, self.group, up[m], lean)
        print("SOWN", name or key, len(x), flush=True)

    def carpet(self, near=8.0, far=700.0, dense=0.8, limit=200000, where=None, lowest=0.4, steepest=1.5, arc=None, seed=0, name="Hill", stones=0.25):
        """What covers every grazed hill of Leros: thorn and thyme cushions, close together, with spiny spurge in drifts and stones between."""
        more = dict(where=where, lowest=lowest, steepest=steepest, arc=arc)
        self.scatter("heath", limit, near, far, (0.22, 0.52), gather=0.35, name=f"{name} thorn and thyme", seed=seed + 41, dense=dense, **more)
        if near < 450:                                         # farther off spurge cannot be told from thyme
            self.scatter("spurge", limit // 10, near, min(far, 450), (0.24, 0.50), gather=0.9, name=f"{name} spurge", seed=seed + 42, dense=dense * 0.10, **more)
        self.scatter("rock", limit // 8, near, far, (0.12, 0.55), gather=0.5, name=f"{name} stones", seed=seed + 43, dense=dense * stones * 0.45, **more)

    def plant(self, key, spots, high, seed=0):
        """Set single plants at chosen spots, to a chosen height in metres."""
        import hills
        r, kinds = np.random.default_rng(self.seed + seed), growing(key, max(high) if isinstance(high, (tuple, list)) else high)
        for n, (x, y) in enumerate(spots):
            hit, up = self.on(x, y)
            if hit:
                plant = kinds[n % len(kinds)]
                k = np.array([(high if not isinstance(high, (tuple, list)) else r.uniform(*high)) / max(plant["tall"], 0.05)])
                # On a slope the lower side of the trunk's foot would stand clear of the ground, so the tree goes down until it is covered.
                sink = 0.03 + 0.10 * plant["tall"] * k[0] * min(np.hypot(up[0], up[1]) / max(up[2], 0.1), 0.8) if up else 0.03
                hills.sow(bpy, f"One {key} {seed} {n}", plant, np.array([[x, y, hit.z - sink, 1, r.uniform(0, 2 * pi)]]), k, self.group)

    def meadow(self, near=45.0, arc=None, dense=1.0, where=None, wild=1.0):
        """Spring grass and flowers at the camera's feet, where the ground is open."""
        import turf
        r, kinds = random.Random(self.seed), turf.patches()
        put = {k: [[] for _ in v] for k, v in kinds.items()}
        pts = []
        for step, lo, hi, far in ((0.95, 0.0, near, False), (2.1, near, near * 3.2, True)):
            for i in range(int(-hi / step), int(hi / step) + 1):
                for j in range(int(-hi / step), int(hi / step) + 1):
                    x, y = step * (i + r.uniform(-0.4, 0.4)), step * (j + r.uniform(-0.4, 0.4))
                    d, w = hypot(x, y), degrees(np.arctan2(y, x)) % 360
                    if not lo <= d < hi or arc and not ((w - arc[0]) % 360 <= (arc[1] - arc[0]) % 360) or r.random() > dense:
                        continue
                    pts.append((self.eye[0] + x, self.eye[1] + y, far))
        if not pts:
            return
        x, y, far = np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), np.array([p[2] for p in pts])
        h, coast, rock, trod, built, slope = self.height(x, y)
        ok = self.free(x, y) & ~built & (coast > 4) & (rock < 0.35) & (h > 0.5)
        if where is not None:
            ok &= shapely.contains_xy(where, x, y)
        drift = lambda a, b, s, o: 0.5 + 0.5 * sin(a / s + o + 1.2 * sin(b / s * 1.3 + o)) * cos(b / s * 0.9 + 0.7 * o)
        for a, b, f, t in zip(x[ok], y[ok], far[ok], trod[ok]):
            q = 0.6 * drift(a, b, 4.3, 0.0) + 0.4 * drift(a, b, 1.7, 2.0) + r.uniform(-0.15, 0.15)
            if t > 0.25:
                if t > 0.8 or r.random() > 0.45:
                    continue
                kind = "thin"
            elif drift(a, b, 6.7, 1.1) < 0.45 - 0.3 * wild:
                kind = "thin"
            else:
                kind = "far" if f else "tall" if q > 0.76 else "flowers" if q > 0.62 else "sward" if q > 0.32 else "mayweed" if q > 0.22 else "thin"
            hit, up = self.on(a, b)
            if hit:
                put[kind][r.randrange(len(kinds[kind]))].append((hit, up, r.uniform(0, 2 * pi), r.uniform(0.85, 1.15)))
        for kind, things in kinds.items():
            for k, thing in enumerate(things):
                turf.lay(f"Meadow {kind} {k}", thing, put[kind][k], self.group)
        print("MEADOW", {k: sum(map(len, v)) for k, v in put.items()}, flush=True)

    def boulders(self, line, count, size=(0.3, 1.2), spread=1.6, key="boulder", low=None, seed=5):
        """Rock along a line, as at the foot of a wall or a natural shore."""
        import hills
        import town
        r, kinds = np.random.default_rng(self.seed + seed), town.plants()[key]
        line = LineString(line) if isinstance(line, (list, tuple)) else line
        rows = [[] for _ in kinds]
        for _ in range(count):
            p = line.interpolate(r.uniform(0, line.length))
            x, y, k = p.x + r.normal(0, spread / 2), p.y + r.normal(0, spread / 2), r.integers(len(kinds))
            if not self.free(np.array([x]), np.array([y]))[0]:
                continue
            hit, _ = self.on(x, y)
            z = hit.z if hit else SEA - 0.4
            high = r.uniform(*size) * r.uniform(0.6, 1.0)
            rows[k].append((x, y, max(z, low if low is not None else -9) - high * 0.18, high / max(kinds[k]["tall"], 0.05), r.uniform(0, 2 * pi)))
        for k, rows_k in enumerate(rows):
            if rows_k:
                p = np.array(rows_k)
                hills.sow(bpy, f"Rocks {key} {seed} {k}", kinds[k], p, p[:, 3], self.group)

    def beach(self, shape, mat, step=0.10, rise=0.05, name="Beach", wet=0.55):
        """A strand of sand or shingle over the land: a finer skin that follows the ground, with small ridges left by the waves."""
        import shore
        shape = Polygon(shape) if isinstance(shape, (list, tuple)) else shape
        a, b, c, d = shape.bounds
        x, y = np.meshgrid(np.arange(a, c + step, step), np.arange(b, d + step, step))
        n, m = x.shape
        z = np.full(x.size, -9.0)
        inside = apart(shape, x, y) < step * 1.5
        z[inside] = [(lambda p: p.z if p else -9)(self.on(float(u), float(v))[0]) for u, v in zip(x.ravel()[inside], y.ravel()[inside])]
        edge = smooth(-apart(shape, x, y) / 0.8)
        z = z + rise * edge + edge * (0.035 * shore.noise(x.ravel(), y.ravel(), 2.6, 3, 0.55, False, 71) + 0.012 * shore.noise(x.ravel(), y.ravel(), 0.35, 3, 0.6, False, 72)) - 0.03 * (1 - edge)
        idx = np.arange(n * m).reshape(n, m)
        q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        q = q[inside[q].all(1)]
        used, back = np.unique(q, return_inverse=True)
        co = np.stack([x.ravel(), y.ravel(), z], 1)[used]
        me = bpy.data.meshes.new(name)
        me.from_pydata(co.tolist(), [], back.reshape(-1, 4).tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
        me.attributes.new("wet", "FLOAT", "POINT").data.foreach_set("value", smooth((SEA + wet - co[:, 2]) / wet).astype(np.float32))
        # Dry seaweed lies where the last high water left it.
        line = np.exp(-((co[:, 2] - SEA - wet - 0.17 - 0.05 * shore.noise(co[:, 0], co[:, 1], 5.0, 2, 0.5, False, 74)) / 0.055) ** 2)
        me.attributes.new("wrack", "FLOAT", "POINT").data.foreach_set("value", (line * smooth(0.55 + 0.9 * shore.noise(co[:, 0], co[:, 1], 1.3, 3, 0.6, False, 73))).astype(np.float32))
        self.shingle = shape, (a, b, step), z.reshape(n, m)
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        self.group.objects.link(o)
        print("BEACH", len(q), "faces", flush=True)
        return o

    # Buildings and things -------------------------------------------------------

    def pebbles(self, count, near, far, size, name="Pebbles", seed=0, sunk=0.35, deep=0.3):
        """Loose stones on the beach, as thick on the picture near by as far off, half sunk in it and going on under the water. size is how thick they are."""
        import hills
        shape, (a, b, step), grid = self.shingle
        r = np.random.default_rng(self.seed + 900 + seed)
        d, w = near + (far - near) * r.random(count) ** 1.25, np.radians(r.uniform(*self.arc, count))
        x, y = self.eye[0] + d * np.cos(w), self.eye[1] + d * np.sin(w)
        i, j = np.round((y - b) / step).astype(int), np.round((x - a) / step).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < grid.shape[0]) & (j < grid.shape[1]) & self.free(x, y)
        x, y, i, j = (q[ok] for q in (x, y, i, j))
        ok = shapely.contains_xy(shape, x, y) & (grid[i, j] > SEA - deep)
        x, y, z = x[ok], y[ok], grid[i, j][ok]
        kinds = worn()
        who, high = r.integers(0, len(kinds), len(x)), size[0] * (size[1] / size[0]) ** (r.random(len(x)) ** 1.7)
        for k, stone in enumerate(kinds):
            m = who == k
            if m.any():
                hills.sow(bpy, f"{name} {k}", stone, np.stack([x[m], y[m], z[m] - sunk * high[m], high[m], r.uniform(0, 2 * pi, m.sum())], 1), high[m] / max(stone["tall"], 0.05), self.group)
        print("SOWN", name, len(x), flush=True)

    def put(self, objects, x=0.0, y=0.0, z=0.0, turn=0.0, size=1.0, pose=None):
        """Move finished objects, or a collection's, to their place on the ground of this scene. pose: a matrix instead of a place and a turn."""
        m = pose or Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Scale(size, 4)
        for o in getattr(objects, "all_objects", objects):
            if o.parent is None:
                o.matrix_world = m @ o.matrix_world
        bpy.context.view_layer.update()

    # Light, camera, picture --------------------------------------------------------

    def look(self, day="1938-04-21", hour=9.5, sky="blue", warmth=0.0, trim=0.0, colour=0.95, sun=1.0, air=1.0):
        import light
        if not self.scene.world or "folder" not in self.scene.world:
            light.setup(self.scene)
        self.print = dict(warmth=warmth, trim=trim, colour=colour)
        # The sky is told where east lies: the scene's x axis points to grid east turned by self.turn.
        up, bearing = light.light(self.scene, day, hour, sky, turn=self.turn, sun=sun, air=air)
        print("SUN", round(up, 1), "up, bearing", round(bearing, 1), flush=True)


def ground(earthy=("b7a583", "a8977a"), painted=1.0):
    """The hillside of the far shore, worn to bare earth where people walked. earthy: the two shades of that earth.
    painted: how strongly the bushes painted on the far ground show, less where real ones are sown thickly over it."""
    import hills
    from town import attribute, times
    mat = hills.surface()
    mat.name = "Island ground"
    t = M.Tree.__new__(M.Tree)
    t.mat, t.nodes, t.links = mat, mat.node_tree.nodes, mat.node_tree.links
    t.out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    s = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    colour, normal = s.inputs["Base Color"].links[0].from_socket, s.inputs["Normal"].links[0].from_node
    at = t.place()
    mid, spot = t.noise(at, 0.35, 6, 0.65), t.noise(at, 2.6, 6, 0.7)
    one, _, h1 = t.scan("sandy_gravel", 2.3)
    two, _, h2 = t.scan("brown_mud_dry", 2.6, 0.7)
    pick = t.ramp(mid.outputs[0], 0.42, 0.58)
    earth = t.mix(t.tinted("sandy_gravel", M.srgb(earthy[0]), 0.8, one), t.tinted("brown_mud_dry", M.srgb(earthy[1]), 1.2, two), pick)
    earth = t.mix(earth, t.mix((0.80, 0.79, 0.77, 1), (1.10, 1.09, 1.06, 1), t.ramp(mid.outputs[0], 0.32, 0.68)), 1.0, "MULTIPLY")
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value, k.inputs[2].default_value = 0.7, -0.35
    t.links.new(spot.outputs[0], k.inputs[0])
    a = t.add("ShaderNodeMath", operation="ADD")
    t.links.new(attribute(t, "trod"), a.inputs[0])
    t.link(k, a.inputs[1])
    worn = t.ramp(a.outputs[0], 0.38, 0.62)
    # Mastic and thorn cushions too far off to plant one by one, and pale crags where the hill is steep.
    bush, tuft = t.add("ShaderNodeTexVoronoi", feature="F1"), t.add("ShaderNodeTexVoronoi", feature="F1")
    bush.inputs["Scale"].default_value, tuft.inputs["Scale"].default_value = 0.42, 1.15
    sway = t.add("ShaderNodeVectorMath", operation="ADD")
    t.link(at, sway.inputs[0])
    t.links.new(mid.outputs["Color"], sway.inputs[1])
    t.link(sway, bush.inputs["Vector"])
    t.link(sway, tuft.inputs["Vector"])
    wide = t.noise(at, 0.016, 5, 0.62)
    far = t.ramp(attribute(t, "far"), 0.0, 1.0)
    if painted < 1:
        dim = t.add("ShaderNodeMath", operation="MULTIPLY")
        dim.inputs[1].default_value = painted
        t.links.new(far, dim.inputs[0])
        far = dim.outputs[0]
    low = times(t, times(t, t.ramp(tuft.outputs["Distance"], 0.62, 0.40), t.ramp(wide.outputs[0], 0.62, 0.30)), far)
    colour = t.mix(colour, t.mix(M.srgb("77735a"), M.srgb("64634a"), t.ramp(tuft.outputs["Color"], 0.2, 0.8)), low)
    cover = times(t, times(t, t.ramp(bush.outputs["Distance"], 0.60, 0.42), t.ramp(wide.outputs[0], 0.46, 0.66)), far)
    colour = t.mix(colour, t.mix(M.srgb("62634a"), M.srgb("4d5139"), t.ramp(bush.outputs["Color"], 0.15, 0.85)), cover)
    crag = t.noise(at, 0.045, 7, 0.68)
    pale = t.mix(M.srgb("b5ab98"), M.srgb("7f7768"), t.ramp(spot.outputs[0], 0.42, 0.62))
    # Limestone is never smooth: broken faces from a scanned shore, cracks along the beds, lichen in grey and rust.
    face, _, high_ = t.scan("coast_sand_rocks_02", 9.0, 0.5)
    crack = t.noise(at, 1.1, 9, 0.74)
    pale = t.mix(pale, t.tinted("coast_sand_rocks_02", M.srgb("9b917f"), 1.35, face), 0.62)
    pale = t.mix(pale, t.mix((0.50, 0.49, 0.47, 1), (1.12, 1.11, 1.08, 1), t.ramp(crack.outputs[0], 0.36, 0.60)), 0.9, "MULTIPLY")
    pale = t.mix(pale, M.srgb("8a7350"), times(t, t.ramp(mid.outputs[0], 0.55, 0.72), 0.45))
    bare = times(t, t.ramp(crag.outputs[0], 0.55, 0.64), t.ramp(attribute(t, "rock"), 0.05, 0.45))
    colour = t.mix(colour, pale, bare)
    # Fade from the planted thorn to groups of low crowns on the surface between 350 and about 740 m.
    remote = t.ramp(attribute(t, "remote"), 0.0, 0.40)
    drift, field = t.noise(at, 0.021, 9, 0.74), t.add("ShaderNodeTexVoronoi", feature="F1")
    broad = t.noise(at, 0.0055, 5, 0.6)
    field.inputs["Scale"].default_value = 0.016
    t.link(at, field.inputs["Vector"])
    hill = t.mix(M.srgb("978663"), M.srgb("77774f"), t.ramp(broad.outputs[0], 0.38, 0.60))
    plot = t.mix(M.srgb("687041"), M.srgb("8c7c56"), t.ramp(field.outputs["Color"], 0.35, 0.65))
    hill = t.mix(hill, plot, times(t, t.ramp(attribute(t, "flat"), 0.15, 0.85), 0.55))
    # Turn the axes before scaling them to cut broken limestone beds obliquely across the slope.
    beds = t.add("ShaderNodeMapping", vector_type="TEXTURE")
    beds.inputs["Scale"].default_value = (1.25, 1.0, 0.26)
    beds.inputs["Rotation"].default_value = (0.12, -0.08, 0.0)
    t.link(at, beds.inputs[0])
    ribs = t.noise(beds, 0.045, 6, 0.64)
    speck = t.noise(at, 0.55, 5, 0.70)
    ledges = times(t, t.ramp(ribs.outputs[0], 0.43, 0.63), t.ramp(attribute(t, "flat"), 1.1, 0.25))
    stony = times(t, ledges, t.ramp(speck.outputs[0], 0.34, 0.56))
    hill = t.mix(hill, t.mix(M.srgb("b1a895"), M.srgb("776e5e"), t.ramp(speck.outputs[0], 0.50, 0.68)), stony)
    # The scrub stands in single bushes at any distance. Each cell holds one bush or none, by its own lot against how thick the
    # scrub is there, so that it thickens into the gullies and thins on the ribs and no patch of it ends in a line.
    dense = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    dense.inputs[1].default_value, dense.inputs[2].default_value = 3.9, -1.40
    t.links.new(drift.outputs[0], dense.inputs[0])
    roots = times(t, dense.outputs[0], t.ramp(ledges, 1.28, 0.14))
    thickets = []
    for size_, less, a_, b_ in ((0.62, 0.00, "6b6a4f", "595b42"), (0.36, 0.04, "616141", "41432e"), (0.24, 0.17, "57583b", "373926")):
        one_ = t.add("ShaderNodeTexVoronoi", feature="F1")
        one_.inputs["Scale"].default_value = size_
        t.link(sway, one_.inputs["Vector"])
        lot, stands, own = t.add("ShaderNodeSeparateColor"), t.add("ShaderNodeMath", operation="SUBTRACT"), t.add("ShaderNodeMath", operation="SUBTRACT")
        own.inputs[1].default_value = less
        t.links.new(one_.outputs["Color"], lot.inputs[0])
        t.links.new(roots, own.inputs[0])
        t.links.new(own.outputs[0], stands.inputs[0])
        t.links.new(lot.outputs[0], stands.inputs[1])
        present = t.ramp(stands.outputs[0], -0.04, 0.04)
        there = times(t, present, t.ramp(one_.outputs["Distance"], 0.57, 0.34))
        if size_ < 0.5:
            thickets.append((present, t.ramp(one_.outputs["Distance"], 0.52, 0.09), 0.16 / size_))
        hill = t.mix(hill, t.mix(M.srgb(a_), M.srgb(b_), t.ramp(lot.outputs[1], 0.2, 0.8)), times(t, there, 0.92))
    place, high = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeSeparateXYZ")
    t.link(place, high.inputs[0], "Position")
    # The washed edge: broken rock in grey and brown, wider and narrower, sand only here and there, and a dark wet line at the water.
    lap, strand_ = t.noise(at, 0.05, 5, 0.7), t.noise(at, 0.0045, 3, 0.5)
    up = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    up.inputs[1].default_value = -7.0
    t.links.new(lap.outputs[0], up.inputs[0])
    t.links.new(high.outputs[2], up.inputs[2])
    edge = t.mix(t.mix(M.srgb("9a8f7c"), M.srgb("6f6656"), t.ramp(ribs.outputs[0], 0.44, 0.60)), M.srgb("b7ab93"), t.ramp(strand_.outputs[0], 0.56, 0.62))
    hill = t.mix(hill, edge, t.ramp(up.outputs[0], -1.2, -2.6))
    hill = t.mix(hill, M.srgb("4f4a3f"), t.ramp(high.outputs[2], 0.35, -0.05))
    colour = t.mix(colour, hill, times(t, remote, 0.86))
    t.links.new(t.mix(colour, earth, worn), s.inputs["Base Color"])
    fine = t.bump(t.mix(h1, h2, pick), 0.9, 0.012, t.bump(spot.outputs[0], 0.35, 0.03))
    both = t.add("ShaderNodeMix", data_type="VECTOR")
    t.links.new(worn, both.inputs[0])
    gully = t.add("ShaderNodeBump")
    gully.inputs["Distance"].default_value = 1.6
    t.links.new(times(t, remote, 0.55), gully.inputs["Strength"])
    t.links.new(ribs.outputs[0], gully.inputs["Height"])
    t.links.new(normal.outputs["Normal"], gully.inputs["Normal"])
    for height, deep in ((high_, 0.55), (crack.outputs[0], 0.30)):
        rough = t.add("ShaderNodeBump")
        rough.inputs["Distance"].default_value = deep
        t.links.new(bare, rough.inputs["Strength"])
        t.link(height, rough.inputs["Height"])
        t.links.new(gully.outputs["Normal"], rough.inputs["Normal"])
        gully = rough
    # Only the two larger kinds have room for a lit crown at this distance.
    for present, crown, deep in thickets:
        gully = t.bump(crown, 1.0, deep, gully)
        t.links.new(times(t, present, remote), gully.inputs["Strength"])
    t.links.new(gully.outputs["Normal"], both.inputs[4])
    t.links.new(fine.outputs["Normal"], both.inputs[5])
    t.links.new(both.outputs[1], s.inputs["Normal"])
    return mat


def strand(name="Shingle", scan="clean_pebbles", hexa="a59a88", size=1.7, keep=0.85, height=0.02, wet_low=0.42):
    """Shingle or sand, darker and shinier towards the water."""
    from town import attribute
    mat = M.surface(name, scan, hexa, keep, 1.0, height, size)
    t = M.Tree.__new__(M.Tree)
    t.mat, t.nodes, t.links = mat, mat.node_tree.nodes, mat.node_tree.links
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    wet = attribute(t, "wet")
    for key, low in (("Base Color", wet_low), ("Roughness", 0.30)):
        into = b.inputs[key]
        old = into.links[0].from_socket if into.is_linked else None
        if key == "Base Color" and old:
            dark = t.add("ShaderNodeMix")
            dark.data_type, dark.blend_type = "RGBA", "MULTIPLY"
            dark.inputs[7].default_value = (low, low, low, 1)
            t.links.new(wet, dark.inputs[0])
            t.links.new(old, dark.inputs[6])
            t.links.new(dark.outputs[2], into)
        elif key == "Roughness":
            mix = t.add("ShaderNodeMix")
            mix.inputs[2].default_value, mix.inputs[3].default_value = into.default_value, low
            if old:
                t.links.new(old, mix.inputs[2])
            t.links.new(wet, mix.inputs[0])
            t.links.new(mix.outputs[0], into)
    into = b.inputs["Base Color"]
    if into.is_linked:
        weed = t.noise(t.place(), 34, 5, 0.75)
        k = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.links.new(attribute(t, "wrack"), k.inputs[0])
        t.links.new(t.ramp(weed.outputs[0], 0.42, 0.56), k.inputs[1])
        t.links.new(t.mix(into.links[0].from_socket, t.mix(M.srgb("4a3b2b"), M.srgb("2b241c"), t.ramp(weed.outputs[0], 0.5, 0.7)), k.outputs[0]), into)
    return mat


@cache
def worn():
    """Beach pebbles: smooth flat stones of a few shapes, each copy with a shade of its own, from white marble to dark schist."""
    t = M.Tree("Beach pebble")
    chance = t.add("ShaderNodeObjectInfo").outputs["Random"]
    r = t.add("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "LINEAR"
    shades = ((0.0, "57544d"), (0.12, "77736a"), (0.35, "938c7e"), (0.55, "a69c8a"), (0.75, "b7ac99"), (0.88, "a48a72"), (0.95, "d2cabb"), (1.0, "ddd8cd"))
    while len(r.color_ramp.elements) < len(shades):
        r.color_ramp.elements.new(0.5)
    for e, (at, colour) in zip(r.color_ramp.elements, shades):
        e.position, e.color = at, M.srgb(colour)
    t.links.new(chance, r.inputs[0])
    grain = t.noise(t.place(), 3.2, 5, 0.65)
    t.links.new(t.mix(r.outputs[0], M.srgb("4d483f"), t.ramp(grain.outputs[0], 0.55, 1.15)), t.shader(None, 0.72).inputs["Base Color"])
    out = []
    for k in range(7):
        rnd = np.random.default_rng(60 + k)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
        o = bpy.context.object
        o.name = f"Pebble {k}"
        n = len(o.data.vertices)
        co = np.empty(3 * n)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        # Knock a few soft flats on the ball, then squash it.
        for _ in range(5):
            v = rnd.normal(size=3)
            v /= np.linalg.norm(v)
            d = co @ v
            cut = rnd.uniform(0.62, 0.86)
            co -= np.outer(np.where(d > cut, (d - cut) * 0.72, 0), v)
        co *= (rnd.uniform(0.85, 1.25), rnd.uniform(0.70, 0.95), rnd.uniform(0.38, 0.62))
        co[:, 2] -= co[:, 2].min()
        o.data.vertices.foreach_set("co", co.ravel())
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        o.data.materials.append(t.mat)
        o["tall"] = float(co[:, 2].max())
        for c in list(o.users_collection):
            c.objects.unlink(o)
        out.append(o)
    return out


rubble = M.rubble


def brickwork(name="Old brick", hexes=("7a5a4a", "67493d", "886854", "584238"), mortar="a99a84", long=0.262, high=0.064, joint=0.0055, deep=0.006):
    """Brick, or with other sizes squared stone, in courses, uneven in colour, with weathered lime joints. For walls that run along x or y."""
    t = M.Tree(name)
    at = t.add("ShaderNodeTexCoord")
    part, face = t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeSeparateXYZ")
    t.links.new(at.outputs["Object"], part.inputs[0])
    t.links.new(at.outputs["Normal"], face.inputs[0])
    side = t.add("ShaderNodeMath", operation="ABSOLUTE")
    t.links.new(face.outputs["X"], side.inputs[0])
    along = t.add("ShaderNodeMix")
    t.links.new(side.outputs[0], along.inputs[0])
    t.links.new(part.outputs["X"], along.inputs[2])
    t.links.new(part.outputs["Y"], along.inputs[3])
    flat = t.add("ShaderNodeCombineXYZ")
    t.links.new(along.outputs[0], flat.inputs[0])
    t.links.new(part.outputs["Z"], flat.inputs[1])
    drift = t.noise(at.outputs["Object"], 2.2, 3, 0.5)
    push = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    t.links.new(drift.outputs[1], push.inputs[0])
    push.inputs[1].default_value = (0.012, 0.012, 0)
    t.links.new(flat.outputs[0], push.inputs[2])
    b = t.add("ShaderNodeTexBrick")
    b.offset, b.inputs["Scale"].default_value = 0.5, 1.0
    b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = long, high
    b.inputs["Mortar Size"].default_value, b.inputs["Mortar Smooth"].default_value, b.inputs["Bias"].default_value = joint, 0.35, 0.0
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value, b.inputs["Mortar"].default_value = (0, 0, 0, 1), (1, 1, 1, 1), (0.5, 0.5, 0.5, 1)
    t.links.new(push.outputs[0], b.inputs["Vector"])
    pick = t.add("ShaderNodeValToRGB")
    while len(pick.color_ramp.elements) < len(hexes):
        pick.color_ramp.elements.new(0.5)
    for k, (e, h) in enumerate(zip(pick.color_ramp.elements, hexes)):
        e.position, e.color = k / (len(hexes) - 1), M.srgb(h)
    t.links.new(b.outputs["Color"], pick.inputs[0])
    fine, wide = t.noise(at.outputs["Object"], 45, 5, 0.65), t.noise(at.outputs["Object"], 0.6, 5, 0.6)
    tone = t.mix(pick.outputs[0], M.srgb("4e3a30"), t.ramp(fine.outputs[0], 0.5, 1.1))
    colour = t.mix(tone, M.srgb(mortar), b.outputs["Fac"])
    colour = t.mix(colour, M.srgb("a89b86"), t.ramp(wide.outputs[0], 0.52, 1.0))
    s = t.shader(None, 0.92)
    t.links.new(colour, s.inputs["Base Color"])
    low = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    t.links.new(b.outputs["Fac"], low.inputs[0])
    low.inputs[1].default_value = -1.0
    t.links.new(fine.outputs[0], low.inputs[2])
    t.links.new(t.bump(low.outputs[0], 0.7, deep).outputs[0], s.inputs["Normal"])
    return t.mat
