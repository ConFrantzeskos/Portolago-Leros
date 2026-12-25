"""Ospedale della Marina, Gonià (register 20), 1935–36, as built and before the wartime damage.

Sheet axes: x runs along the entrance front, y runs away from it into the court. z = 0 is the ground at the entrance.

What governs each part
- Plan: the general plan of the base "dopo il 1934" (Martinoli and Perotti 1999, PDF 257): four ranges round a court,
  a many-sided bay from the entrance range into the court, a round garden with corner beds, and end pavilions that
  stand forward of the front. Outer sizes follow the mapped footprint used by the island model. The court is 34 x 28 m.
- Entrance front, court fronts, stair hall and floors: photographs of 2010 and later that the catalogue ties to the
  health centre (lakki-70 to lakki-79). The court, round garden and bay in them agree with the plan above, and
  the stair hall has the same three windows as the glazed storey over the porch.
- West side: the photograph in the same book, PDF 288 (stepped blocks, thin dark copings, a banded base,
  a glazed corner over a doorway with a thin canopy, a high strip of small windows).
- "Gardens in the Italian manner" round and inside the court: the text of the same book, scheda 77.
Left out because they came later: cooling units, white plastic frames, the ramp, signs, the lamps in the court.

(inferred) Every height and window size, scaled from the photographs against the 10.7 m entrance bay. The left half of the
front, hidden by trees. The north side, the east side and all wards. The steps under the later ramp. Hedges. Interior
colours follow later paint: ochre dado, white above, oxide red rails.
"""

from math import cos, hypot, pi, radians, sin
import random

import bpy
import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from kit import Body, Path, casement, disc, ledge, rect, roller, steps
import life
import materials as M
import rooms as R

SITES = {"hospital": dict(site="20", sheet=(0, 0), grid=(2222.865, -3719.658), turn=28.4, level=12.742,
                          plot=[(-36, -46), (37, -46), (37, 38), (-36, 38)], street=[(-36, -54), (37, -54), (37, -46), (-36, -46)])}
AM = dict(day="1939-03-21", hour=8.5, sky="blue")
VIEWS = dict(
    front=dict(at=(17.5, -43.5, 1.65), to=(-1.5, -20, 3.9), lens=30, **AM),
    entrance=dict(at=(0.0, -45.5, 1.65), to=(0.0, -25, 3.6), lens=36, **AM),
    porch=dict(at=(7.4, -32.6, 1.6), to=(-1.6, -24.2, 2.7), lens=30, **AM),
    window=dict(at=(16.4, -31.6, 1.65), to=(11.2, -26.2, 2.9), lens=50, **AM),
    court=dict(at=(12.6, -11.6, 1.65), to=(-9.0, 9.0, 3.4), lens=26, day="1939-03-21", hour=9.75, sky="high"),
    bay=dict(at=(-13.2, 7.4, 1.65), to=(1.2, -10.4, 3.9), lens=30, day="1939-03-21", hour=15.0, sky="high"),
    hall=dict(at=(0.55, -14.9, 2.1), to=(0.0, -26.0, 3.5), lens=20, stops=2.3, **AM),
    stair=dict(at=(4.1, -14.6, 2.1), to=(4.0, -22.2, 3.7), lens=26, stops=3.1, **AM),
    floor=dict(at=(0.2, -17.4, 2.0), to=(0.0, -13.9, 0.4), lens=30, stops=3.2, **AM),
    west=dict(at=(-48.0, -33.0, 1.65), to=(-27.5, -12.0, 3.6), lens=32, day="1939-03-21", hour=15.5, sky="blue"),
    corner=dict(at=(-39.0, -17.0, 1.65), to=(-31.0, -9.6, 3.5), lens=45, day="1939-03-21", hour=15.5, sky="blue"),
    rail=dict(at=(8.6, -29.0, 1.6), to=(11.4, -26.4, 1.55), lens=70, **AM))
VIEWS = {k: dict(site="hospital", **v) for k, v in VIEWS.items()}
SHOTS = [
    dict(shot="hospital-1-approach", site="hospital", light=dict(AM), keys=[
        (0, (13.0, -45.0, 1.7), (0.5, -25, 3.6), 30), (4, (9.8, -41.5, 1.7), (0.2, -25, 3.6), 31), (9, (6.0, -37.4, 1.7), (-0.4, -25, 3.5), 32)]),
    dict(shot="hospital-2-doors", site="hospital", light=dict(AM), keys=[
        (0, (1.2, -33.0, 1.7), (0.0, -24, 2.7), 28), (4, (0.8, -31.0, 1.72), (0.0, -22, 2.8), 28), (8, (0.45, -29.0, 1.8), (0.0, -20, 2.9), 28)]),
    dict(shot="hospital-3-stair", site="hospital", light=dict(AM, exposure=1.6), keys=[
        (0, (1.6, -14.7, 2.1), (0.2, -26, 3.3), 21), (4, (0.6, -16.2, 2.1), (0.0, -26, 3.7), 21), (8, (-0.4, -17.6, 2.1), (0.0, -26, 4.1), 21)]),
    dict(shot="hospital-4-court", site="hospital", light=dict(day="1939-03-21", hour=15.0, sky="high"), keys=[
        (0, (-13.6, 11.6, 1.7), (1.0, -11, 3.6), 28), (5, (-13.6, 7.8, 1.7), (1.2, -11, 3.9), 29), (9, (-13.4, 4.8, 1.7), (1.2, -11, 4.1), 30)]),
    dict(shot="hospital-5-west", site="hospital", light=dict(day="1939-03-21", hour=15.5, sky="blue"), keys=[
        (0, (-46.0, -36.0, 1.7), (-28, -18, 3.6), 30), (8, (-41.5, -29.8, 1.7), (-28.5, -11, 3.6), 32)]),
]


# Parts shared with the barracks and the Gonià buildings ---------------------

def common():
    """Materials used by every military building."""
    return dict(
        wall=M.plaster("Hospital white render", "ece6d8"),
        inside=R.wall("Interior cream"),
        ochre=M.plaster("Cream ochre render", "dfc398", dust=0.25),
        base=M.plaster("Base render", "d8c296", dust=0.6),
        dado=R.oil("Ochre dado", R.OCHRE),
        tile=M.plaster("Roof edge tile", "8c4030", 0.72, 0.6, 0),
        trim=M.plaster("Dressed cement", "d9cfb9", grain=0.7, dust=0.2),
        stone=M.stone("Dressed limestone", "d0c6b0", "b3a68c", rough=0.7),
        joinery=M.paint("Cream joinery", "e6dcc2", 0.42),
        door=M.paint("Green door", "44584a", 0.36),
        iron=M.paint("Black iron", "1d2022", 0.45, 0.4),
        steel=M.paint("White metal", "b9bab6", 0.28, 1.0),
        zinc=M.paint("Zinc", "8b8d8a", 0.42, 0.85),
        brass=M.paint("Brass", "a88746", 0.3, 0.9),
        milk=R.opal("Opal lamp"),
        blind=M.paint("Slatted blind", "b39c72", 0.55),
        cloth=M.plaster("Linen curtain", "ece5d4", 0.95, 0.25, 0),
        glass=M.glass(),
        roof=M.surface("Roof gravel", "sandy_gravel", "918877", 0.6, 0.5, 0.004),
        hall=R.terrazzo("Terrazzo tile"), laid=R.terrazzo("Terrazzo tile laid", gap=0),
        black=R.terrazzo("Black terrazzo", R.BLACKS, chip=0.006, rough=0.16, gap=0),
        cream=R.terrazzo("Cream terrazzo", R.WHITES, chip=0.006, gap=0),
        dark=R.terrazzo("Dark stair terrazzo", ("4d4b4a", ("9b9890", "2f2f32", "b9b4a8", "6b6966", "868078")), chip=0.0075, rough=0.22, gap=0),
        joint=M.paint("Tile joint", "7a715f", 0.8),
        red=M.paint("Oxide red paint", "a85638", 0.30),
        bed=M.surface("Bed earth", "sandy_gravel", "8a6a4c", 0.55, 0.9, 0.012),
        leaf=life.hedge_leaf(), sprig=M.paint("Young hedge leaf", "7a8f45", 0.5), twig=M.paint("Hedge shade", "2a3320", 0.95), bloom=M.paint("Pale flower", "e9d9c4", 0.6),
    )


def settle(ob):
    """Apply the bevel and shade flat the faces whose normals it bent.

    Where many openings stand in line, a bevel can fold the hair-thin triangles between their corners. The averaged
    normals of the large faces beside them then point away and those faces come out black. Objects without the fault
    keep their modifier."""
    if not any(m.type == "BEVEL" for m in ob.modifiers):
        return ob
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n, loops = len(me.polygons), len(me.loops)

    def read(source, name, size, kind=float):
        out = np.empty(size, kind)
        source.foreach_get(name, out)
        return out
    area, total = read(me.polygons, "area", n), read(me.polygons, "loop_total", n, int)
    face, smooth = read(me.polygons, "normal", n * 3).reshape(-1, 3), read(me.polygons, "use_smooth", n, bool)
    co, ends = read(me.vertices, "co", len(me.vertices) * 3).reshape(-1, 3), read(me.edges, "vertices", len(me.edges) * 2, int).reshape(-1, 2)
    owner = np.repeat(np.arange(n), total)
    around = np.bincount(owner, np.linalg.norm(co[ends[:, 0]] - co[ends[:, 1]], axis=1)[read(me.loops, "edge_index", loops, int)], n)
    wide = 2 * area / np.maximum(around, 1e-9) > 0.012              # leaves out the narrow strips of the bevel itself
    changed = False
    for _ in range(3):
        corner = read(me.corner_normals, "vector", loops * 3).reshape(-1, 3)
        bent = wide & smooth & (np.bincount(owner, (corner * face[owner]).sum(1) < 0.94, n) > 0)
        if not bent.any():
            break
        smooth[bent], changed = False, True
        me.polygons.foreach_set("use_smooth", smooth)
        me.update()
    if changed:
        ob.modifiers.clear()
        ob.data = me
    else:
        bpy.data.meshes.remove(me)
    return ob


class Works:
    """The objects of one building and the parts that repeat on it."""

    def __init__(self, title, mats):
        self.group = bpy.data.collections.new(title)
        bpy.context.scene.collection.children.link(self.group)
        self.mats, g = mats, self.group
        self.walls = Body("Walls", g, 0.012)
        self.trims = Body("Copings, sills and hoods", g, 0.006)
        self.plinth = Body("Plinth and steps", g, 0.008)
        self.wood = Body("Joinery", g, 0.003)
        self.panes = Body("Glazing", g)
        self.iron = Body("Ironwork", g)
        self.floors = Body("Floors and roofs", g)
        self.inner = Body("Interior", g, 0.005)
        self.soft = Body("Curtains and lamps", g)
        self.green = Body("Hedges • inferred", g)
        self.rnd = random.Random(1936)

    def make(self):
        return [settle(b.make(self.mats)) for b in (self.walls, self.trims, self.plinth, self.wood, self.panes, self.iron,
                                                   self.floors, self.inner, self.soft, self.green) if b.f]

    def curtain(self, path, s, z, w, h, d=-0.42, fold=0.11):
        """A gathered linen curtain hanging behind a window."""
        n = max(6, int(w / fold * 6))
        j = self.rnd.uniform(0, 6)
        rows = []
        for k in range(n + 1):
            u = s - w / 2 + w * k / n
            wave = 0.028 * sin(2 * pi * (u - s) / fold + j) + 0.012 * sin(2 * pi * (u - s) / 0.31 + j)
            rows.append([path.map(u, z + h, d + 0.25 * wave), path.map(u, z + h * 0.5, d + 0.8 * wave), path.map(u, z + 0.01 * sin(u * 9), d + 1.2 * wave)])
        for a, b in zip(rows, rows[1:]):
            for i in (0, 1):
                self.soft.face([a[i], a[i + 1], b[i + 1], b[i]], "cloth")

    def window(self, path, s, z, w, h, leaves=2, rows=3, bars=1, d=-0.17, sill="trim", blind=None, curtain=None, surround=None,
               mat="joinery", head=None, out=0.09, muntin=0.026, thin=False):
        """A window in its frame, with a sill, a blind box, a blind or a curtain, and a handle."""
        slim = dict(frame=0.036, stile=0.032, depth=0.045) if thin else {}
        casement(self.wood, self.panes, path, s, z, w, h, leaves, rows, d, mat, head, 0.018 if thin else muntin, bars=bars, **slim)
        self.beads(path, s, z, w, h, leaves, d, mat, slim.get("frame", 0.055), slim.get("depth", 0.06))
        if leaves > 1:
            self.iron.tube([path.map(s + 0.02, z + h * 0.42, d + 0.045), path.map(s + 0.02, z + h * 0.42 + 0.11, d + 0.06)], 0.007, "brass", 6)
        if sill:
            ledge(self.trims, path, s - w / 2 - 0.07, s + w / 2 + 0.07, z - 0.075, out, 0.085, sill, into=-d - 0.025, fall=0.018)
        if surround:
            band = rect(s, z, w, h).buffer(0.17, join_style=2).difference(rect(s, z, w, h).buffer(-0.004, join_style=2))
            self.trims.panel(path, band, 0.035, -0.01, surround, surround, surround, surround)
        if blind:
            self.wood.block(path, s - w / 2 + 0.004, s + w / 2 - 0.004, z + h - 0.16, z + h - 0.004, d + 0.10, d + 0.035, mat)
            roller(self.wood, path, s, z, w, h - 0.16, blind, d + 0.065)
        if curtain:
            half = w * curtain / 2
            for k in (-1, 1):
                self.curtain(path, s + k * (w / 2 - half / 2 + 0.03), z - 0.2, half, h + 0.25, d - 0.24)
            self.iron.tube([path.map(s - w / 2 - 0.1, z + h + 0.06, d - 0.24), path.map(s + w / 2 + 0.1, z + h + 0.06, d - 0.24)], 0.011, "brass", 8)

    def beads(self, path, s, z, w, h, leaves, d, mat, frame=0.055, depth=0.06, wide=0.013):
        """Cover beads where the leaves of a window meet, so that no daylight shows between them."""
        for k in range(1, leaves):
            u = s - w / 2 + frame + k * (w - 2 * frame) / leaves
            self.wood.block(path, u - wide, u + wide, z + frame + 0.004, z + h - frame - 0.004, d + depth / 2 - 0.004, d + depth / 2 - 0.022, mat)

    def door(self, path, s, z, w, h, leaf=2.2, leaves=2, d=-0.17, mat="door", glazed=True, rows=3):
        """A pair of framed leaves with glass or panels, a kick plate, a pull and a light above."""
        o = self.wood
        o.panel(path, rect(s, z, w, h).difference(rect(s, z - 1, w - 0.12, h + 0.94)), d + 0.045, d - 0.045, mat, mat, mat, mat)
        inner = w - 0.12
        each = inner / leaves
        for k in range(leaves):
            c = s - inner / 2 + (k + 0.5) * each
            whole = rect(c, z + 0.008, each - 0.008, leaf - 0.012)
            low = rect(c, z + 0.27, each - 0.20, 0.52)
            top = z + 0.92
            light = [rect(c, top + (leaf - 1.04) * i / rows, each - 0.20, (leaf - 1.04) / rows - 0.04) for i in range(rows)]
            o.panel(path, whole.difference(unary_union([low] + light)), d + 0.024, d - 0.024, mat, mat, mat, mat)
            o.panel(path, low, d + 0.010, d - 0.010, mat, mat, mat, mat)
            for q in light:
                (self.panes if glazed else o).panel(path, q, d + 0.002, d - 0.002, *(["glass"] * 4 if glazed else [mat] * 4))
            self.iron.panel(path, rect(c, z + 0.03, each - 0.06, 0.16), d + 0.0275, d + 0.0245, "brass", "brass", "brass", "brass")
            e = c + (0.5 * each - 0.055) * (1 if k < leaves / 2 else -1)
            self.iron.tube([path.map(e, z + 0.95, d + 0.026), path.map(e, z + 0.95, d + 0.075), path.map(e, z + 1.28, d + 0.075), path.map(e, z + 1.28, d + 0.026)], 0.009, "brass", 8)
        if leaves == 2:
            o.block(path, s - 0.014, s + 0.014, z + 0.012, z + leaf - 0.008, d + 0.033, d + 0.012, mat)
        if h > leaf + 0.15:
            o.block(path, s - inner / 2, s + inner / 2, z + leaf, z + leaf + 0.06, d + 0.04, d - 0.04, mat)
            casement(o, self.panes, path, s, z + leaf + 0.06, inner, h - leaf - 0.12, leaves, 2 if h - leaf > 0.9 else 1, d, mat, muntin=0.024, frame=0.02)

    def guard(self, path, s, z, w, high=0.86, out=0.16, bars=4, mat="iron", posts=2):
        """A rail of flat bars before a tall window, with its ends turned back to the wall."""
        for k in range(bars):
            y = z + high * (k + 1) / bars
            r = 0.013 if k == bars - 1 else 0.009
            self.iron.tube([path.map(s - w / 2, y, -0.01), path.map(s - w / 2, y, out), path.map(s + w / 2, y, out), path.map(s + w / 2, y, -0.01)], r, mat, 8)
        for k in range(posts + 2):
            u = s - w / 2 + w * k / (posts + 1)
            self.iron.block(path, u - 0.006, u + 0.006, z + 0.03, z + high - 0.012, out + 0.018, out - 0.018, mat)
            self.iron.tube([path.map(u, z + 0.06, out), path.map(u, z + 0.06, -0.01)], 0.008, mat, 6)

    def globe(self, x, y, ceiling, drop, r=0.17):
        """An opal globe on a chain under a dark ceiling rose."""
        self.iron.turned(x, y, [(0, ceiling), (0.055, ceiling), (0.05, ceiling - 0.03), (0.018, ceiling - 0.045), (0, ceiling - 0.045)], "iron", 20)
        self.iron.tube([(x, y, ceiling - 0.04), (x, y, ceiling - drop)], 0.006, "iron", 6)
        z = ceiling - drop - r
        self.iron.turned(x, y, [(0, z + r + 0.02), (r * 0.42, z + r * 0.96), (r * 0.46, z + r * 0.88), (0, z + r * 0.88)], "iron", 24)
        self.soft.turned(x, y, [(0, z - r)] + [(r * sin(pi * k / 14), z - r * cos(pi * k / 14)) for k in range(1, 14)] + [(0, z + r)], "milk", 28)

    def pipe(self, path, s, z0, z1, d=0.075):
        """A zinc downpipe with its hopper, brackets and shoe."""
        o = self.iron
        o.tube([path.map(s, z1 - 0.34, d), path.map(s, z0 + 0.16, d), path.map(s, z0 + 0.06, d + 0.10)], 0.046, "zinc", 14)
        o.block(path, s - 0.12, s + 0.12, z1 - 0.34, z1 - 0.12, d + 0.09, 0.004, "zinc")
        o.block(path, s - 0.13, s + 0.13, z1 - 0.135, z1 - 0.115, d + 0.10, 0.003, "zinc")
        z = z0 + 0.7
        while z < z1 - 0.5:
            o.block(path, s - 0.062, s + 0.062, z, z + 0.03, d + 0.055, 0.002, "zinc")
            z += 1.9

    def edge(self, path, t, z, mat="tile", s0=0.0, s1=None):
        """The thin tiled edge over a parapet, seen as a dark line."""
        self.trims.profile(path, [(-t - 0.03, z), (0.06, z), (0.085, z + 0.02), (0.085, z + 0.070), (0.06, z + 0.088), (-t - 0.03, z + 0.11)], mat, s0, s1)

    def foot(self, path, high=0.45, mat="base", out=0.035, gaps=(), s0=0.0, s1=None, z0=-0.25):
        """A projecting base with a splayed top."""
        cuts = sorted(gaps)
        a, s1 = s0, path.length if s1 is None else s1
        for lo, hi in cuts + [(s1, s1)]:
            if lo - a > 0.05:
                self.plinth.profile(path, [(-0.01, z0), (out, z0), (out, high - 0.03), (0.0, high), (-0.01, high)], mat, a, min(lo, s1))
            a = max(a, hi)

    def raise_(self, points, z0, z1, openings=(), t=0.40, closed=True, face="wall", tile="tile", floors=(0.5,), ceilings=None, base=0.45,
               roof=True, ends=(0, 0), parts=(), gaps=(), top=None, inside="inside", shape=None):
        """Raise one block from its plan, walked with the outside on the right.

        openings: (edge, distance along it, z, w, h). Returns the path and a function giving s."""
        path = Path.poly(points, closed=closed)
        at = lambda e, u: path.at[e] + u
        holes = [rect(at(e, u), z, w, h) for e, u, z, w, h in openings]
        self.walls.wall(path, t, z0, z1, holes, face=face, back=inside, reveal=face, ends=ends)
        if tile:
            self.edge(path, t, z1, tile)
        if base:
            self.foot(path, base, gaps=[(at(e, u) - w / 2, at(e, u) + w / 2) for e, u, w in gaps])
        plan = shape or Polygon(points)
        clear = plan.buffer(-0.02, join_style=2)
        levels = ceilings or [z1 - 0.75]
        for k, f in enumerate(floors):
            self.floors.slab(clear, f - 0.22, f + 0.003, "hall", under="inside")
        self.floors.slab(clear, levels[-1], levels[-1] + 0.22, "roof" if roof else "inside", under="inside")
        if roof:
            self.floors.slab(plan.buffer(-t + 0.01, join_style=2), z1 - 0.36, z1 - 0.30, "roof")
        for a, b, lo, hi in parts:
            self.inner.wall(Path.poly([a, b]), 0.12, lo, hi, face=inside, back=inside)
        return path, at

    def leaves(self, at, out, size=0.040):
        """Small pointed leaves, each on its own stalk and turned outwards, so that hardly any of the dark middle shows."""
        rng = np.random.default_rng(len(at))
        n = len(at)
        d = out * 0.7 + rng.normal(0, 0.55, (n, 3)) + np.array([0, 0, 0.35])
        d /= np.linalg.norm(d, axis=1)[:, None]
        s = np.cross(d, rng.normal(0, 1, (n, 3)))
        s /= np.linalg.norm(s, axis=1)[:, None]
        m, k = np.cross(s, d), size * rng.uniform(0.7, 1.25, n)[:, None]
        for q in np.stack([at, at + d * k * 0.5 + s * k * 0.27 + m * k * 0.05, at + d * k, at + d * k * 0.5 - s * k * 0.27 + m * k * 0.05], 1).tolist():
            self.green.face(q, "leaf")

    def hedge(self, points, wide=0.42, high=0.55, thick=1900, closed=False):
        """A clipped hedge: single leaves over a dark core, its top edges rounded and its sides a little uneven."""
        rng = np.random.default_rng(int(1000 * (abs(points[0][0]) + wide)))
        path = Path.poly(points, closed=closed)
        self.green.block(path, 0.05, path.length - 0.05, 0.0, high - 0.11, wide / 2 - 0.09, -wide / 2 + 0.09, "twig")
        bend = min(0.09, wide / 4)
        ring = [(wide / 2, 0.0), (wide / 2, high - bend)] + [(wide / 2 - bend + bend * cos(t), high - bend + bend * sin(t)) for t in (0.4, 0.8, 1.2)] + [(wide / 2 - bend, high)]
        ring = np.array(ring + [(-a, b) for a, b in reversed(ring)])
        step = np.linalg.norm(np.diff(ring, axis=0), axis=1)
        along = np.r_[0, np.cumsum(step)]
        n = int(path.length * along[-1] * thick)
        s, u = rng.uniform(0, path.length, n), rng.uniform(0, along[-1], n)
        k = np.clip(np.searchsorted(along, u) - 1, 0, len(step) - 1)
        t = ((u - along[k]) / step[k])[:, None]
        p, way = ring[k] * (1 - t) + ring[k + 1] * t, (ring[k + 1] - ring[k]) / step[k][:, None]
        face = np.c_[way[:, 1], -way[:, 0]]
        deep = 0.022 * np.sin(s * 2.1) * np.cos(s * 0.7 + p[:, 1] * 3) + 0.012 * np.sin(s * 6.3 + p[:, 1] * 5) - rng.random(n) ** 1.6 * 0.07 + (rng.random(n) < 0.05) * rng.random(n) * 0.05
        q = p + face * deep[:, None]
        # Which way out is, taken from the path itself, since the hedge may run in any direction
        a = np.array([path.map(x, max(z, 0.01), d) for x, d, z in zip(s, q[:, 0], q[:, 1])])
        b = np.array([path.map(x, max(z, 0.01) + f1 * 0.05, d + f0 * 0.05) for x, d, z, f0, f1 in zip(s, q[:, 0], q[:, 1], face[:, 0], face[:, 1])])
        self.leaves(a, (b - a) / np.maximum(np.linalg.norm(b - a, axis=1)[:, None], 1e-6))
        # The corners, and the two ends of an open one, are clipped round
        r = wide / 2
        for x, y in points:
            n = int((2 * pi * r * high + pi * r * r) * thick)
            w, side = rng.uniform(0, 2 * pi, n), rng.random(n) < 2 * high / (2 * high + r)
            q = np.where(side, r, r * np.sqrt(rng.random(n))) - np.where(side, rng.random(n) ** 1.6 * 0.07, 0)
            z = np.where(side, rng.uniform(0, high, n), high - rng.random(n) ** 1.6 * 0.07)
            q = np.minimum(q, r - np.clip(z - high + bend, 0, None) ** 2 / bend)
            self.leaves(np.c_[x + q * np.cos(w), y + q * np.sin(w), z], np.c_[np.cos(w) * side, np.sin(w) * side, ~side * 1.0])

    def ball(self, x, y, wide, high, z=0.0, thick=1900):
        """A shrub clipped to a rounded cone, built like the hedges."""
        r = lambda t: wide / 2 * (1 - t ** 2.2) ** 0.55
        rows = [(0.0, z)] + [(max(0.0, r(k / 8) - 0.07), z + (high - 0.07) * k / 8) for k in range(9)]
        self.green.turned(x, y, rows, "twig", 14)
        rng = np.random.default_rng(int(100 * (abs(x) + abs(y))))
        n = int(3.1 * wide * high * thick)
        t, w = rng.random(n) ** 0.9, rng.uniform(0, 2 * pi, n)
        q = np.array([r(v) for v in t]) + 0.012 * np.sin(5 * w + 9 * t) - rng.random(n) ** 1.6 * 0.06
        out = np.c_[np.cos(w), np.sin(w), t * 0.9]
        self.leaves(np.c_[x + q * np.cos(w), y + q * np.sin(w), z + t * high], out / np.linalg.norm(out, axis=1)[:, None])

    def border(self, shape, z, dense=9.0, tall=(0.09, 0.22)):
        """Low bedding plants: loose rosettes of narrow leaves with a few pale flowers."""
        rnd = self.rnd
        if shape.is_empty:
            return
        x0, y0, x1, y1 = shape.bounds
        for _ in range(int((x1 - x0) * (y1 - y0) * dense)):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if not shape.contains(Point(x, y)):
                continue
            h = rnd.uniform(*tall)
            for k in range(rnd.randint(12, 18)):
                a, lean = rnd.uniform(0, 2 * pi), rnd.uniform(0.15, 0.95)
                l, w = h * rnd.uniform(0.7, 1.15), h * rnd.uniform(0.07, 0.12)
                ux, uy = cos(a), sin(a)
                mid = (x + ux * l * 0.55 * lean, y + uy * l * 0.55 * lean, z + l * (0.62 - 0.12 * lean))
                tip = (x + ux * l * 1.05 * lean, y + uy * l * 1.05 * lean, z + l * (1.05 - 0.75 * lean ** 1.5))
                self.green.face([(x + ux * 0.01, y + uy * 0.01, z - 0.01), (mid[0] + uy * w, mid[1] - ux * w, mid[2]), tip, (mid[0] - uy * w, mid[1] + ux * w, mid[2])], "sprig" if rnd.random() < 0.45 else "leaf")
            if rnd.random() < 0.5:
                for k in range(rnd.randint(2, 5)):
                    a, q = rnd.uniform(0, 2 * pi), rnd.uniform(0.02, 0.09)
                    c = (x + q * cos(a), y + q * sin(a), z + h * rnd.uniform(0.95, 1.25))
                    r = rnd.uniform(0.010, 0.018)
                    self.green.face([(c[0] + r * cos(t * pi / 3), c[1] + r * sin(t * pi / 3), c[2] + 0.004 * (t % 2)) for t in range(6)], "bloom")

    def paving(self, shape, z, size=0.333, mat="laid", joint=0.003):
        """Square terrazzo tiles with fine joints, laid over a slab."""
        self.floors.slab(shape.buffer(-0.004, join_style=2), z - 0.02, z - 0.0015, "joint")
        x0, y0, x1, y1 = shape.bounds
        for i in range(int((x1 - x0) / size) + 2):
            for j in range(int((y1 - y0) / size) + 2):
                cell = box(x0 + i * size + joint / 2, y0 + j * size + joint / 2, x0 + (i + 1) * size - joint / 2, y0 + (j + 1) * size - joint / 2)
                cell = cell.intersection(shape)
                if not cell.is_empty and cell.area > 1e-4:
                    self.floors.slab(cell, z - 0.012, z, mat)


# The hospital ----------------------------------------------------------------

F, G = 0.49, 3.97                       # ground floor, floor of the glazed storey
HALL = 5.35                             # half the entrance bay


def key_border(o, x0, x1, y, z, unit=0.333):
    """The black Greek key between two lines set in the threshold tiles."""
    bars = []
    line = lambda a, b, c, d: bars.append(box(a, c, b, d))
    o.floors.slab(box(x0, y, x1, y + unit), z - 0.01, z + 0.0004, "cream")
    line(x0, x1, y, y + 0.030)
    line(x0, x1, y + unit - 0.030, y + unit)
    n = int((x1 - x0) / unit)
    a = (x1 - x0) / n
    for k in range(n):
        x = x0 + k * a
        lo, hi, w = y + 0.066, y + unit - 0.066, 0.034
        # One unit: a bracket standing on the lower line and a bar that hooks to the next.
        for q in ((x + 0.02, x + a - 0.06, lo, lo + w), (x + 0.02, x + 0.02 + w, lo, y + 0.196), (x + a - 0.06 - w, x + a - 0.06, lo, y + 0.196),
                  (x + 0.02, x + 0.115, y + 0.162, y + 0.196), (x + a - 0.155, x + a - 0.06, y + 0.162, y + 0.196),
                  (x + 0.081, x + 0.115, y + 0.162, hi), (x + a - 0.155, x + a - 0.121, y + 0.162, hi),
                  (x - 0.121 if k else x, x + 0.115, hi - w, hi), (x + a - 0.155, x + a, hi - w, hi)):
            line(*q)
    o.floors.slab(unary_union(bars), z - 0.01, z + 0.0008, "black")


def ornament(o, x, y, z, unit=0.333):
    """The framed square with scrolled corners, three tiles wide."""
    h = 1.5 * unit
    o.floors.slab(box(x - h, y - h, x + h, y + h), z - 0.01, z + 0.0004, "cream")
    ring = lambda a, b: box(x - a, y - a, x + a, y + a).difference(box(x - b, y - b, x + b, y + b))
    bars = [ring(h, h - 0.075)]
    for k in range(4):
        w = k * pi / 2
        turn = lambda px, py: (x + px * cos(w) - py * sin(w), y + px * sin(w) + py * cos(w))
        bars.append(Polygon([turn(*p) for p in ((-0.21, -0.315), (0.21, -0.315), (0.21, -0.27), (-0.21, -0.27))]))
        for sx in (-1, 1):
            bars.append(Point(turn(sx * 0.225, -0.322)).buffer(0.046).difference(Point(turn(sx * 0.225, -0.338)).buffer(0.013)))
        bars.append(Polygon([turn(*p) for p in ((-0.335, -0.375), (-0.375, -0.335), (-0.345, -0.325), (-0.325, -0.345))]))
        bars.append(Polygon([turn(*p) for p in ((-0.205, -0.225), (-0.185, -0.225), (-0.185, -0.205), (-0.205, -0.205))]))
    o.floors.slab(unary_union(bars), z - 0.008, z + 0.0008, "black")


def entrance(o):
    """Porch, glazed storey, stair hall and the bay to the court."""
    front, back = -26.80, -14.0
    # Glazed storey over the porch.
    path = Path.poly([(-HALL, back - 0.2), (-HALL, front), (HALL, front), (HALL, back - 0.2)])
    mid = path.at[1] + HALL
    lights = [(mid - 3.66, 1.88, 2), (mid, 4.16, 4), (mid + 3.66, 1.88, 2)]
    # One wall in one piece: down to the ground along the hall, and only from the lintel up over the porch.
    whole = box(0, F - 0.3, path.length, 8.06).difference(box(path.at[1] - 2.595, -9, path.at[2] + 2.595, G - 0.38))
    o.walls.panel(path, whole.difference(unary_union([rect(s, 5.20, w, 2.18) for s, w, _ in lights])), 0.0, -0.30, "wall", "inside", "wall", "wall", 2.5, whole)
    o.edge(path, 0.30, 8.06)
    for s, w, n in lights:
        o.window(path, s, 5.20, w, 2.18, n, 3, sill=None, d=-0.13, bars=0, thin=True)
    ledge(o.trims, path, mid - 4.72, mid + 4.72, 5.105, 0.085, 0.095, "ochre", into=0.12)
    o.trims.block(path, mid - 4.72, mid + 4.72, 7.38, 7.47, 0.03, -0.02, "ochre")
    for s in (mid - 2.40, mid + 2.40):
        o.trims.block(path, s - 0.315, s + 0.315, 5.20, 7.38, 0.022, -0.02, "ochre")
    for s in (mid - 4.66, mid + 4.66):
        o.trims.block(path, s - 0.06, s + 0.06, 5.20, 7.38, 0.022, -0.02, "ochre")
    o.trims.block(path, path.at[1], path.at[2], G - 0.40, G - 0.20, 0.025, -0.31, "ochre")
    o.floors.slab(box(-HALL + 0.31, front + 0.31, HALL - 0.31, -24.55), G - 0.32, G - 0.26, "inside")
    o.floors.slab(box(-HALL + 0.02, front + 0.29, HALL - 0.02, -22.10), G - 0.26, G - 0.02, "inside")
    o.paving(box(-HALL + 0.30, front + 0.30, HALL - 0.30, -22.105), G)
    for pts in ([(HALL, -24.33), (HALL, -25.75)], [(-HALL, -26.7), (-HALL, -24.33)]):
        o.walls.wall(Path.poly(pts), 0.30, -0.2, G - 0.02, back="inside")
    # Porch: four round columns, floor, steps and the glazed screen.
    for x in (-5.02, -2.62, 2.62, 5.02):
        o.trims.turned(x, front + 0.27, [(0.245, F), (0.245, F + 0.12), (0.225, F + 0.125), (0.225, G - 0.40)], "ochre", 40)
    o.plinth.slab(box(-HALL + 0.004, front - 0.35, HALL - 0.004, -24.0), -0.2, F - 0.045, "base")
    o.plinth.slab(box(-HALL + 0.002, front - 0.38, HALL - 0.002, front - 0.05), F - 0.045, F + 0.001, "stone")
    o.paving(box(-HALL + 0.01, front - 0.05, HALL - 0.01, -24.46), F + 0.001)
    steps(o.plinth, -3.0, front - 0.35, 3.0, front - 0.35, "y0", F / 3, 0.34, 3, "stone", base=-F / 3)
    for x in (-3.22, 3.22):
        o.plinth.slab(box(x - 0.22, front - 1.42, x + 0.22, front - 0.36), -0.2, F, "stone")
        o.plinth.slab(box(x - 0.25, front - 1.45, x + 0.25, front - 0.33), F, F + 0.06, "stone")
    screen = Path.poly([(-HALL, -24.45), (HALL, -24.45)])
    gaps = [(HALL - 3.92, 2.06), (HALL, 4.40), (HALL + 3.92, 2.06)]
    o.walls.wall(screen, 0.24, F, G - 0.30, [rect(s, F if w > 3 else F + 0.42, w, 3.0 if w > 3 else 2.58) for s, w in gaps], back="inside", reveal="ochre")
    for s, w in gaps[::2]:
        o.window(screen, s, F + 0.42, w, 2.58, 3, 4, d=-0.11, sill="ochre", out=0.05, bars=0, mat="iron", thin=True)
    o.door(screen, HALL, F, 2.0, 3.0, 2.35, 2, d=-0.11, mat="door")
    for k in (-1, 1):
        casement(o.wood, o.panes, screen, HALL + k * 1.60, F, 1.20, 3.0, 2, 5, -0.11, "iron", muntin=0.018, frame=0.04, stile=0.03, bars=0)
        o.beads(screen, HALL + k * 1.60, F, 1.20, 3.0, 2, -0.11, "iron", 0.04)
    for x in (-3.7, 0, 3.7):
        o.globe(x, -25.55, G - 0.32, 0.42, 0.15)
    # Stair hall between the two flights. Twenty risers of 17.4 cm (inferred).
    risers, go, near = 20, 0.29, -22.12
    rise = (G - F) / risers
    for k in (-1, 1):
        a, b = sorted((k * 3.12, k * 5.05))
        for i in range(1, risers):          # the landing itself is the twentieth riser
            y = near + go * (risers - 1 - i)
            o.inner.slab(box(a, y - 0.0, b, y + go + 0.022), F + rise * i - 0.045, F + rise * i, "dark")
            o.inner.slab(box(a, y + 0.0, b, y + go), F + rise * (i - 1) - 0.001, F + rise * i - 0.045, "dark")
        far = near + go * (risers - 1)
        slope = lambda y, up=0.0: F + (G - F) * (far - y) / (far - near) + up
        side = Path.poly([(k * 3.06, near), (k * 3.06, far)]) if k > 0 else Path.poly([(k * 3.06, far), (k * 3.06, near)])
        span = far - near
        y_of = (lambda s: near + s) if k > 0 else (lambda s: far - s)
        low = Polygon([(0, F), (span, F), (span, slope(y_of(span), 0.42)), (0, slope(y_of(0), 0.42))])
        o.inner.panel(side, low, 0.06, -0.06, "inside", "inside", "inside", "inside")
        cap = Polygon([(0, slope(y_of(0), 0.40)), (span, slope(y_of(span), 0.40)), (span, slope(y_of(span), 0.55)), (0, slope(y_of(0), 0.55))])
        o.wood.panel(side, cap, 0.075, -0.075, "red", "red", "red", "red")
        for y in (near + 0.0, far + 0.1):
            z = slope(y) if y < far else F
            o.inner.slab(box(k * 3.06 - 0.13, y - 0.13, k * 3.06 + 0.13, y + 0.13), z - (0.4 if y < far else 0), z + 1.02, "ochre")
            o.wood.slab(box(k * 3.06 - 0.15, y - 0.15, k * 3.06 + 0.15, y + 0.15), z + 1.02, z + 1.07, "red")
        o.iron.tube([(k * 3.06, near + 0.12, slope(near + 0.12, 0.90)), (k * 3.06, far - 0.02, slope(far - 0.02, 0.90))], 0.032, "red", 16)
        for q in (0.22, 0.5, 0.78):
            y = near + span * q
            o.iron.tube([(k * 3.06, y, slope(y, 0.54)), (k * 3.06, y, slope(y, 0.90))], 0.022, "red", 12)
        # Ochre dado on the outer wall, stepped up with the flight.
        outer = Path.poly([(k * 5.052, near - 4.2), (k * 5.052, back - 0.25)]) if k < 0 else Path.poly([(k * 5.052, back - 0.25), (k * 5.052, near - 4.2)])
        length = back - 0.25 - near + 4.2
        us = (lambda y: y - near + 4.2) if k < 0 else (lambda y: back - 0.25 - y)
        run = [(us(near - 4.2), G), (us(near), G), (us(far), F), (us(back - 0.25), F)]
        over = [(s, z + 1.28) for s, z in run]
        o.inner.panel(outer, Polygon(run + over[::-1]).buffer(0), 0.012, -0.004, "dado", "dado", "dado", "dado")
        o.inner.panel(outer, Polygon([(s, z + 1.28) for s, z in run] + [(s, z + 1.30) for s, z in run[::-1]]).buffer(0), 0.016, -0.004, "red", "red", "red", "red")
    # Landing parapet over the doors.
    well = Path.poly([(3.0, near), (-3.0, near)])
    o.inner.panel(well, box(0, G - 0.42, 6.0, G + 0.40), 0.06, -0.06, "inside", "inside", "inside", "inside")
    o.wood.panel(well, box(0, G + 0.40, 6.0, G + 0.53), 0.075, -0.075, "red", "red", "red", "red")
    o.iron.tube([(-3.0, near, G + 0.90), (3.0, near, G + 0.90)], 0.032, "red", 16)
    for x in (-1.5, 0, 1.5):
        o.iron.tube([(x, near, G + 0.52), (x, near, G + 0.90)], 0.022, "red", 12)
    # A cast radiator under the middle window.
    for i in range(17):
        x = -0.48 + 0.06 * i
        o.iron.slab(box(x - 0.021, front + 0.42, x + 0.021, front + 0.56), G + 0.10, G + 0.72, "joinery")
    for z in (G + 0.14, G + 0.66):
        o.iron.tube([(-0.5, front + 0.49, z), (0.5, front + 0.49, z)], 0.03, "joinery", 10)
    dado = Path.poly([(HALL - 0.31, front + 0.302), (-HALL + 0.31, front + 0.302)])
    o.inner.panel(dado, box(0, G, dado.length, G + 1.10), 0.010, -0.004, "dado", "dado", "dado", "dado")
    # The opening to the corridor, floor and beamed ceiling.
    deep = Path.poly([(-HALL, back - 0.2), (HALL, back - 0.2)])
    o.walls.wall(deep, 0.35, F, 7.30, [rect(HALL, F, 3.4, 2.75), rect(HALL, G + 0.1, 5.6, 2.3)], face="inside", back="inside", reveal="ochre")
    floor = box(-5.05, -24.20, 5.05, back - 0.2)
    o.floors.slab(box(-2.2, -24.46, 2.2, -24.195), F - 0.03, F + 0.008, "stone")
    o.floors.slab(box(-1.7, back - 0.2, 1.7, back + 0.16), F - 0.03, F + 0.004, "black")
    o.floors.slab(floor, F - 0.25, F - 0.025, "hall")
    o.paving(floor.difference(box(-1.7, back - 0.533, 1.7, back - 0.2)), F)
    key_border(o, -1.7, 1.7, back - 0.533, F)
    ornament(o, 0.0, -17.35, F)
    o.floors.slab(box(-HALL + 0.02, front + 0.29, HALL - 0.02, back + 0.4), 7.30, 7.52, "roof", under="inside")
    for y in (-23.2, -20.2, -17.2):
        o.inner.slab(box(-5.06, y - 0.16, 5.06, y + 0.16), 7.02, 7.31, "inside")
    for x in (-3.06, 3.06):
        o.inner.slab(box(x - 0.14, -26.4, x + 0.14, back - 0.21), 7.06, 7.312, "inside")
    for y in (-21.7, -18.7, -15.7):
        o.globe(0, y, 7.30, 1.35, 0.20)
    roofline = Path.poly([(-HALL, front), (HALL, front)])
    o.floors.slab(box(-HALL + 0.29, front + 0.29, HALL - 0.29, -20.0), 7.62, 7.70, "roof")
    # The many-sided bay towards the court.
    w, reach, cant = 4.60, -8.35, 1.75
    pts = [(w, back), (w, reach - cant), (w - cant, reach), (-w + cant, reach), (-w, reach - cant), (-w, back)]
    face = 2 * (w - cant)
    slant = cant * 2 ** 0.5
    ops, tall = [], []
    for e, u, wide in ((0, 1.95, 1.55), (1, slant / 2, 1.45), (2, face / 2 - 1.42, 1.55), (2, face / 2 + 1.42, 1.55), (3, slant / 2, 1.45), (4, 1.95, 1.55)):
        ops += [(e, u, 1.30, min(wide, 1.05) if e in (1, 3) else 1.35, 1.25)]
        tall += [(e, u, 4.62, wide, 2.85)]
    path, at = o.raise_(pts, -0.2, 8.45, ops + tall, t=0.35, closed=False, tile="trim", floors=(F, G), ceilings=[7.6], base=0.42)
    for e, u, z, wide, h in ops:
        o.window(path, at(e, u), z, wide, h, 2, 3, curtain=0.35)
    for k, (e, u, z, wide, h) in enumerate(tall):
        o.window(path, at(e, u), z, wide, h, 2, 5, surround=None, sill=None, blind=(0.0, 0.5, 0.0, 0.95, 0.3, 0.0)[k], curtain=0.45 if k % 2 else None)
        o.guard(path, at(e, u), z + 0.02, wide + 0.02, 0.80, 0.10, 4, posts=1)
    o.trims.profile(path, [(-0.02, 4.50), (0.07, 4.50), (0.07, 4.57), (-0.02, 4.605)], "trim")


def ribbon(o, path, s0, s1, z, h, seed, storey):
    """The long window strips of the court: a narrow light and a wide one by turns, between short piers."""
    rnd = random.Random(seed)
    span = s1 - s0
    n = max(1, round(span / 4.05))
    each = span / n
    out = []
    for k in range(n):
        a = s0 + k * each
        small, wide = 0.92, each - 0.92 - 0.72
        out.append((a + 0.18 + small / 2, small, 1))
        out.append((a + 0.18 + small + 0.36 + wide / 2, wide, 2))
    ledge(o.trims, path, s0 + 0.06, s1 - 0.06, z - 0.085, 0.085, 0.095, "trim", into=0.15)
    o.trims.block(path, s0 + 0.06, s1 - 0.06, z + h, z + h + 0.07, 0.055, -0.02, "trim")
    holes = []
    for s, w, n in out:
        holes.append(rect(s, z, w, h))
        o.window(path, s, z, w, h, n, 3, sill=None, curtain=rnd.choice((None, None, 0.4, 0.55)) if n == 2 else None,
                 blind=rnd.choice((None, None, None, 0.35, 0.6)) if n == 2 else None)
    return holes


def court(o):
    """Two storeys of long corridors round the garden, with a stair block in the middle of the north side."""
    for name, a, b, seed in (("west", (-17, -14), (-17, 14), 1), ("east", (17, 14), (17, -14), 2),
                             ("north a", (2.9, 14), (17, 14), 3), ("north b", (-17, 14), (-2.9, 14), 4),
                             ("south a", (-4.6, -14), (-17, -14), 5), ("south b", (17, -14), (4.6, -14), 6)):
        path = Path.poly([a, b])
        holes = ribbon(o, path, 0.9, path.length - 0.9, 1.45, 1.15, seed, 0) + ribbon(o, path, 0.9, path.length - 0.9, 5.05, 1.15, seed + 9, 1)
        o.walls.wall(path, 0.38, -0.2, 8.0, holes, back="inside")
        o.edge(path, 0.38, 8.0, "trim")
        o.foot(path, 0.42)
        o.pipe(path, 0.45, 0.0, 7.9)
        if path.length > 20:
            o.pipe(path, path.length / 2, 0.0, 7.9)
    # Stair block: a door, a balcony window with its blind half down, and a higher parapet.
    pts = [(-2.9, 14.05), (-2.9, 13.35), (2.9, 13.35), (2.9, 14.05)]
    path = Path.poly(pts)
    m = path.at[1] + 2.9
    holes = [rect(m, F, 1.70, 3.05), rect(m, 4.35, 1.70, 2.75), rect(m - 2.05, 1.45, 0.8, 1.15), rect(m + 2.05, 1.45, 0.8, 1.15), rect(m - 2.05, 5.05, 0.8, 1.15), rect(m + 2.05, 5.05, 0.8, 1.15)]
    o.walls.wall(path, 0.38, -0.2, 8.45, holes, back="inside")
    o.edge(path, 0.38, 8.45, "trim")
    o.foot(path, 0.42, gaps=[(m - 0.85, m + 0.85)])
    o.door(path, m, F, 1.70, 3.05, 2.25)
    o.window(path, m, 4.35, 1.70, 2.75, 2, 5, sill=None, blind=0.75)
    for k in (-2.05, 2.05):
        for z in (1.45, 5.05):
            o.window(path, m + k, z, 0.8, 1.15, 1, 3)
    o.trims.block(path, m - 1.25, m + 1.25, 4.15, 4.30, 0.62, -0.05, "trim")
    o.guard(path, m, 4.34, 2.40, 0.92, 0.55, 4, posts=2)
    steps(o.plinth, -1.35, 13.35, 1.35, 13.35, "y0", F / 3, 0.32, 3, "stone")
    # Shell of the ranges behind the court fronts, seen above the outer wards.
    ringroof = box(-23.4, -20.0, 23.4, 20.0).difference(box(-16.99, -13.99, 16.99, 13.99)).difference(box(-HALL - 0.02, -21, HALL + 0.02, -13.9))
    for f in (F, G + 0.23):
        o.floors.slab(ringroof.buffer(-0.02, join_style=2), f - 0.22, f, "hall", under="inside")
    o.floors.slab(ringroof.buffer(-0.02, join_style=2), 7.35, 7.60, "roof", under="inside")
    outer = [(-23.4, 20.0), (-23.4, -20.0), (-HALL, -20.0)], [(HALL, -20.0), (23.4, -20.0), (23.4, 20.0), (-23.4, 20.0)]
    for k, pts in enumerate(outer):
        path = Path.poly(pts)
        holes = []
        for e, n in (((0, 9),) if k == 0 else ((1, 9), (2, 10))):
            for i in range(n):
                s = path.at[e] + (path.at[e + 1] - path.at[e]) * (i + 0.5) / n
                holes.append(rect(s, 6.45, 1.9, 0.85))
                o.window(path, s, 6.45, 1.9, 0.85, 3, 1)
        o.walls.wall(path, 0.30, -0.2, 8.0, holes, back="inside", ends=(0, 0.30 * k))
        o.edge(path, 0.30, 8.0)
    # Cross walls, doors and lamps in the corridors.
    for x, y, w, h in ((-23.2, -9.3, 6.0, 0), (-23.2, 0, 6.0, 0), (-23.2, 9.3, 6.0, 0), (17.3, -9.3, 6.0, 0), (17.3, 0, 6.0, 0), (17.3, 9.3, 6.0, 0),
                       (-11.4, 14.3, 0, 5.6), (-3.2, 14.3, 0, 5.6), (3.2, 14.3, 0, 5.6), (11.4, 14.3, 0, 5.6), (-11.0, -19.8, 0, 5.6), (11.0, -19.8, 0, 5.6)):
        o.inner.wall(Path.poly([(x, y), (x + w, y + h)]), 0.12, F, 4.21 if x == 17.3 else 7.36, face="inside", back="inside")
    gallery(o)
    for x, y in [(-14, 16.5), (-7, 16.5), (7, 16.5), (14, 16.5), (-19.5, -5), (-19.5, 5), (-8, -16.6), (8, -16.6), (-14, -16.6), (14, -16.6)]:
        o.globe(x, y, G, 0.55)
        o.globe(x, y, 7.35, 0.75)
    for y in (-5, 5):
        o.globe(19.5, y, G, 0.55)


def gallery(o, z=G + 0.23, top=7.35):
    """The upper corridor of the east range: windows on the court all along one side, the doors of the wards along the other.

    That long corridors ran round the court follows from the unbroken window strips. Their width, the doors and the
    fittings are inferred. The floor, dado, line, beams and globes are those of the entrance hall and the landings."""
    x0, x1, y0, y1 = 17.38, 20.02, -13.9, 14.1
    w, back = 0.14, 23.1
    # The ward side: eight pairs of doors with lights above, standing open or closed.
    side = Path.poly([(x1, y1), (x1, y0)])
    n, wide, high = 8, 1.16, 2.78
    at = [side.length * (k + 0.5) / n for k in range(n)]
    o.inner.wall(side, w, z, top, [rect(s, z, wide, high) for s in at], face="inside", back="inside", reveal="inside")
    ajar = (0, 1, 0, 1, 1, 0, 1, 0)
    for s, wideopen in zip(at, ajar):
        o.wood.panel(side, rect(s, z, wide + 0.18, high + 0.09).difference(rect(s, z - 1, wide - 0.01, high + 0.995)), 0.022, -0.004, "joinery", "joinery", "joinery", "joinery")
        if not wideopen:
            o.door(side, s, z, wide, high, 2.12, 2, d=-0.05, mat="joinery")
            continue
        o.wood.block(side, s - wide / 2, s + wide / 2, z + 2.12, z + 2.18, -0.01, -0.09, "joinery")
        casement(o.wood, o.panes, side, s, z + 2.18, wide, high - 2.18, 2, 1, -0.05, "joinery", muntin=0.02, frame=0.03)
        for k in (-1, 1):
            # Each leaf stands back into the ward.
            e = s + k * (wide / 2 - 0.02)
            px, py = side.map(e, 0, -w)[:2]
            leaf = Path.poly([(px, py), (px + 0.56, py + (0.05 if k > 0 else -0.05))])
            frame = rect(0.28, z + 0.01, 0.55, 2.09)
            lights = [rect(0.28, z + 0.92 + 0.39 * i, 0.39, 0.34) for i in range(3)]
            o.wood.panel(leaf, frame.difference(unary_union(lights)), 0.02, -0.02, "joinery", "joinery", "joinery", "joinery")
            for q in lights:
                o.panes.panel(leaf, q, 0.002, -0.002, "glass", "glass", "glass", "glass")
    # Dado with its line and a dark foot on both sides, broken at the doors.
    court = Path.poly([(x0 + 0.002, y0), (x0 + 0.002, y1)])
    ends = [Path.poly([(x1, y0), (x0, y0)]), Path.poly([(x0, y1), (x1, y1)])]
    cuts = sorted([(s - wide / 2 - 0.09, s + wide / 2 + 0.09) for s in at])
    runs = [(side, a, b, 1.40) for a, b in zip([0] + [c[1] for c in cuts], [c[0] for c in cuts] + [side.length])] + [(court, 0, court.length, 0.80)]
    for path, a, b, h in runs:
        # On the court side the sills run at 85 cm, and the paint stops beneath them.
        o.inner.block(path, a, b, z + 0.10, z + h, 0.004, -0.004, "dado")
        o.inner.block(path, a, b, z + h, z + h + 0.016, 0.006, -0.004, "red")
        o.inner.block(path, a, b, z, z + 0.10, 0.014, -0.004, "black")
    # Both ends close with a wall and a glazed double door to the next range.
    for k, path in enumerate(ends):
        s = path.length / 2
        o.inner.wall(path, 0.2, z, top, [rect(s, z, 1.70, 2.95)], face="inside", back="inside", reveal="inside")
        o.wood.panel(path, rect(s, z, 1.88, 3.04).difference(rect(s, z - 1, 1.69, 3.945)), 0.022, -0.004, "joinery", "joinery", "joinery", "joinery")
        o.door(path, s, z, 1.70, 2.95, 2.25, 2, d=-0.07, mat="joinery", rows=4)
        for a, b in ((0, s - 0.94), (s + 0.94, path.length)):
            o.inner.block(path, a, b, z + 0.10, z + 1.40, 0.004, -0.004, "dado")
            o.inner.block(path, a, b, z + 1.40, z + 1.416, 0.006, -0.004, "red")
            o.inner.block(path, a, b, z, z + 0.10, 0.014, -0.004, "black")
    # Polished floor with a border, and the Greek key before each end.
    f = z + 0.004
    plan = box(x0, y0, x1, y1)
    o.floors.slab(plan, z - 0.01, f, "hall")
    o.floors.slab(plan.buffer(-0.25, join_style=2).difference(plan.buffer(-0.32, join_style=2)), f - 0.004, f + 0.0006, "black")
    for y in (y0 + 0.62, y1 - 0.62 - 0.333):
        key_border(o, x0 + 0.33, x1 - 0.33, y, f)
    # Beams from wall to wall, a globe in every other bay, and radiators under the windows.
    for k in range(1, n):
        y = y0 + (y1 - y0) * k / n
        o.inner.slab(box(x0, y - 0.11, x1, y + 0.11), top - 0.24, top + 0.01, "inside")
    for k in range(n):
        if k % 2 == 0:
            o.globe((x0 + x1) / 2, y0 + (y1 - y0) * (k + 0.5) / n, top, 0.55, 0.16)
        else:
            y = y0 + (y1 - y0) * (k + 0.5) / n
            for i in range(15):
                o.iron.slab(box(x0 + 0.05, y - 0.42 + 0.06 * i - 0.021, x0 + 0.17, y - 0.42 + 0.06 * i + 0.021), z + 0.10, z + 0.66, "joinery")
            for h in (0.14, 0.60):
                o.iron.tube([(x0 + 0.11, y - 0.45, z + h), (x0 + 0.11, y + 0.45, z + h)], 0.024, "joinery", 10)
    # The wards behind, one lamp in each.
    for y in (-9.3, 0.0, 9.3):
        o.inner.wall(Path.poly([(x1 + w, y), (back + 0.1, y)]), 0.12, z, top + 0.01, face="inside", back="inside")
        o.globe((x1 + back) / 2 + 0.1, y - 4.4, top, 0.75)


def garden(o):
    """Round bed, four corner beds and paths, after the general plan. Planting is inferred."""
    kerb, soil = [], []
    cy = 1.8
    ringed = lambda a, b: Point(0, cy).buffer(a, 48).difference(Point(0, cy).buffer(b, 48))
    field = box(-15.0, -12.2, 15.0, 11.2).difference(box(-6.4, -14, 6.4, -6.6)).difference(box(-1.1, -20, 1.1, 20)).difference(box(-20, cy - 1.1, 20, cy + 1.1)).difference(Point(0, cy).buffer(6.4, 48)).difference(box(-3.0, 9.6, 3.0, 13))
    soil += [field, ringed(4.7, 2.1).difference(box(-1.1, -20, 1.1, 20)).difference(box(-20, cy - 1.1, 20, cy + 1.1)), Point(0, cy).buffer(1.1, 48)]
    for shape in soil:
        for q in getattr(shape, "geoms", [shape]):
            o.plinth.slab(q.difference(q.buffer(-0.13, join_style=2)), -0.15, 0.13, "stone")
            o.floors.slab(q.buffer(-0.12, join_style=2), -0.15, 0.07, "bed")
            line = q.buffer(-0.42, join_style=2)
            for r in getattr(line, "geoms", [line]):
                if r.area > 1.0:
                    pts = list(r.exterior.simplify(0.03).coords)[:-1]
                    if Polygon(pts).exterior.is_ccw is False:
                        pts.reverse()
                    o.hedge(pts, 0.34, 0.42, closed=True)
                    o.border(r.buffer(-0.35), 0.07)
                    c = r.buffer(-0.02, join_style=2).simplify(0.4).exterior.coords
                    for x, y in list(c)[:-1]:
                        if abs(x) > 12 or (hypot(x, y - cy) < 7.6 and abs(x) < 3.0):
                            o.ball(x, y, 0.62, 0.95, 0.05)
    o.floors.slab(box(-16.9, -13.9, 16.9, 13.9).difference(unary_union(soil)).difference(Polygon([(4.55, -14.1), (4.55, -10.08), (2.83, -8.40), (-2.83, -8.40), (-4.55, -10.08), (-4.55, -14.1)])), -0.14, 0.0, "path")


def fronts(o):
    """The two halves of the entrance front and the outer wards."""
    # Right of the porch: one tall window in an ochre frame, behind a rail.
    pts = [(HALL, -26.15), (17.0, -26.15), (17.0, -19.9)]
    path, at = o.raise_(pts, -0.2, 6.94, [(0, 6.25, 0.98, 2.50, 3.85)], closed=False, floors=(F,), ceilings=[5.7],
                        shape=box(HALL + 0.01, -26.15, 17.0, -20.0), parts=[((HALL + 0.2, -20.3), (16.8, -20.3), F, 5.7)])
    s = at(0, 6.25)
    casement(o.wood, o.panes, path, s, 0.98, 2.50, 2.62, 4, 3, -0.17)
    casement(o.wood, o.panes, path, s, 3.60, 2.50, 1.23, 4, 2, -0.17)
    o.beads(path, s, 0.98, 2.50, 2.62, 4, -0.17, "joinery")
    o.beads(path, s, 3.60, 2.50, 1.23, 4, -0.17, "joinery")
    band = rect(s, 0.98, 2.50, 3.85).buffer(0.19, join_style=2).difference(rect(s, 0.984, 2.492, 3.842))
    o.trims.panel(path, band, 0.04, -0.01, "ochre", "ochre", "ochre", "ochre")
    ledge(o.trims, path, s - 1.62, s + 1.62, 0.70, 0.24, 0.12, "ochre", into=0.02)
    o.guard(path, s, 0.84, 3.0, 0.86, 0.19, 4, posts=2)
    for k in (-1, 1):
        o.curtain(path, s + k * 0.86, 0.95, 0.72, 3.9, -0.42)
    o.globe(11.6, -23.3, 5.7, 1.1, 0.2)
    o.pipe(path, 0.42, 0.0, 6.8)
    # Left of the porch: two windows and a second doorway in an ochre frame.
    pts = [(-17.0, -19.9), (-17.0, -27.2), (-HALL, -27.2), (-HALL, -26.7)]
    ops = [(1, 2.9, F, 1.80, 2.95), (1, 6.35, 2.00, 1.30, 1.62), (1, 9.25, 2.00, 1.30, 1.62)]
    path, at = o.raise_(pts, -0.2, 6.66, ops, closed=False, floors=(F,), ceilings=[5.5], gaps=[(1, 2.9, 1.80)],
                        shape=box(-17.0, -27.2, -HALL - 0.01, -20.0), parts=[((-12.2, -26.8), (-12.2, -20.2), F, 5.5), ((-16.8, -20.3), (-5.6, -20.3), F, 5.5)])
    for e, u, z, w, h in ops[1:]:
        o.window(path, at(e, u), z, w, h, 2, 3, sill="ochre", surround="ochre", curtain=0.4)
    s = at(1, 2.9)
    o.door(path, s, F, 1.80, 2.95, 2.25)
    frame = rect(s, F, 1.792, 2.946).union(rect(s, F - 0.3, 1.792, 0.4))
    frame = rect(s, F - 0.05, 2.30, 3.25).difference(frame)
    o.trims.panel(path, frame, 0.10, -0.01, "ochre", "ochre", "ochre", "ochre")
    o.trims.block(path, s - 1.55, s + 1.55, F + 3.20, F + 3.32, 0.78, -0.05, "trim")
    steps(o.plinth, -17 + 2.9 - 1.3, -27.2, -17 + 2.9 + 1.3, -27.2, "y0", F / 3, 0.32, 3, "stone")
    o.globe(-14.5, -23.6, 5.5, 1.0)
    o.globe(-8.8, -23.6, 5.5, 1.0)
    # South-west pavilion, the tallest on the west side, with its banded base.
    pts = [(-17.15, -20.0), (-28.24, -20.0), (-28.24, -34.49), (-17.15, -34.49)]
    ops = [(1, 3.0, 1.35, 1.25, 3.7), (1, 7.25, F, 1.45, 3.95), (1, 11.5, 1.35, 1.25, 3.7), (2, 5.545, 1.30, 3.60, 2.75), (3, 3.2, 1.90, 1.5, 1.7)]
    path, at = o.raise_(pts, -0.2, 6.95, ops, floors=(F,), ceilings=[5.9], base=0, parts=[((-28.0, -29.4), (-17.4, -29.4), F, 5.9), ((-28.0, -25.0), (-17.4, -25.0), F, 5.9)])
    gap = [(at(1, 7.25) - 0.725, at(1, 7.25) + 0.725)]
    for i in range(6):
        z = -0.2 + 0.2 * i
        o.foot(path, z + 0.2, "bandb" if i % 2 else "banda", 0.05 if i % 2 else 0.03, gap, z0=z)
    for e, u, z, w, h in (ops[0], ops[2]):
        o.window(path, at(e, u), z, w, h, 2, 5, surround="frame", sill="trim", curtain=0.5)
        o.trims.block(path, at(e, u) - w / 2, at(e, u) + w / 2, z + 2.55, z + 2.63, -0.10, -0.23, "frame")
    s = at(1, 7.25)
    o.door(path, s, F, 1.45, 3.95, 2.35)
    o.trims.panel(path, rect(s, F, 1.45, 3.95).buffer(0.17, join_style=2).difference(rect(s, F - 1, 1.442, 4.946)).intersection(box(-9, F, 99, 9)), 0.035, -0.01, "frame", "frame", "frame", "frame")
    steps(o.plinth, -28.24, -28.35, -28.24, -26.15, "x0", F / 3, 0.32, 3, "stone")
    o.window(path, at(2, 5.545), 1.30, 3.60, 2.75, 6, 4, sill="trim", surround="ochre", curtain=0.35, blind=0.5)
    o.guard(path, at(2, 5.545), 1.30, 3.7, 0.82, 0.14, 4, posts=3)
    o.window(path, at(3, 3.2), 1.90, 1.5, 1.7, 2, 3, curtain=0.4)
    o.pipe(path, at(1, 0.4), 0, 6.8)
    for y in (-32, -27.2, -22.5):
        o.globe(-22.7, y, 5.9, 1.2)
    # South-east pavilion.
    pts = [(30.15, -13.0), (18.2, -13.0), (18.2, -32.2), (30.15, -32.2)]
    ops = [(2, 5.98, 1.30, 3.60, 2.75), (3, 3.4, 1.9, 1.6, 1.7), (3, 8.0, 1.9, 1.6, 1.7), (3, 12.6, 1.9, 1.6, 1.7), (3, 16.6, 1.9, 1.6, 1.7), (1, 9.9, 1.9, 1.5, 1.7), (1, 15.8, 1.9, 1.5, 1.7)]
    path, at = o.raise_(pts, -0.2, 5.84, ops, floors=(F,), ceilings=[4.95], parts=[((18.5, -20.0), (29.8, -20.0), F, 4.95), ((18.5, -26.5), (29.8, -26.5), F, 4.95)])
    o.window(path, at(2, 5.98), 1.30, 3.60, 2.75, 6, 4, surround="ochre", curtain=0.35, blind=0.9)
    o.guard(path, at(2, 5.98), 1.30, 3.7, 0.82, 0.14, 4, posts=3)
    for e, u, z, w, h in ops[1:]:
        o.window(path, at(e, u), z, w, h, 2, 3, curtain=0.4 if u > 5 else None, blind=0.5 if u < 5 else None)
    o.globe(24.2, -29.2, 4.95, 0.9)
    # Outer wards, one storey, behind the pavilions.
    ward(o, [(-21.7, 20.0), (-21.7, 29.6), (-30.51, 29.6), (-30.51, -20.4), (-28.24, -20.4)], 5.54, 2, 50.0, skip=(23.0, 32.4), shape=box(-30.5, -20.39, -23.42, 20.0).union(box(-30.5, 19.9, -21.71, 29.6)))
    ward(o, [(29.3, -13.0), (29.3, -5.25), (31.6, -5.25), (31.6, 18.3), (27.2, 18.3), (27.2, 32.8), (16.3, 32.8), (16.3, 20.0)], 5.84, 2, 23.55, shape=box(23.42, -5.25, 31.6, 18.3).union(box(23.42, -12.99, 29.3, 20.0)).union(box(16.3, 19.9, 27.2, 32.8)))
    # Service rooms along the north side.
    for x0, x1, y1, top, n in ((-11.74, 7.0, 29.84, 5.0, 5), (9.18, 14.2, 29.7, 4.7, 1), (-19.07, -14.31, 27.7, 4.7, 1)):
        wide = (x1 - x0) / n
        ops = [(1, wide * (k + 0.5), 2.0, 1.7, 1.4) for k in range(n)]
        path, at = o.raise_([(x1, 20.0), (x1, y1), (x0, y1), (x0, 20.0)], -0.2, top, ops, closed=False, floors=(F,), ceilings=[top - 0.8], parts=[((-1, 20.3), (-1, 29.4), F, 4.2)] if n > 1 else ())
        for e, u, z, w, h in ops:
            o.window(path, at(e, u), z, w, h, 2, 3, curtain=0.4)
    west_bay(o)


def ward(o, pts, top, edge, length, shape, skip=(-9, -9)):
    n = round(length / 3.4)
    ops = [(edge, length * (k + 0.5) / n, 1.75, 2.10, 1.55) for k in range(n) if not skip[0] < length * (k + 0.5) / n < skip[1]]
    path, at = o.raise_(pts, -0.2, top, ops, closed=False, floors=(F,), ceilings=[top - 0.85], shape=shape)
    x, step = pts[edge][0], -1 if pts[edge][1] > pts[edge + 1][1] else 1
    for k, (e, u, z, w, h) in enumerate(ops):
        o.window(path, at(e, u), z, w, h, 3, 3, curtain=(0.4, None, 0.55)[k % 3], blind=(None, 0.4, None, 0.75)[k % 4])
        if k % 3 == 0:
            y = pts[edge][1] + step * (u - 1.7)
            o.inner.wall(Path.poly([(x + (0.3 if x < 0 else -0.3), y), (-23.7 if x < 0 else 23.7, y)]), 0.12, F, top - 0.85, face="inside", back="inside")
            o.globe(x + (3.6 if x < 0 else -3.6), y + step * 3, top - 0.85, 0.8)
    for u in (0.5, length / n * round(n * 0.34), length / n * round(n * 0.7)):
        o.pipe(path, at(edge, u), 0.0, top - 0.1)


def west_bay(o):
    """The projecting bay of the west side: a glazed corner over a doorway with a thin canopy, and a strip window beside it."""
    x0, x1, y0, y1 = -31.25, -30.2, -2.6, 6.4
    path = Path.poly([(x1, y1), (x0, y1), (x0, y0), (x1, y0)])
    b, c = path.at[1], path.at[2]
    r = 0.115                                                   # the slim post at the glazed corner
    glass = [box(c - 2.55, 3.55, c - r, 5.55), box(c + r, 3.55, c + 0.70, 5.55)]
    holes = [rect(c - 1.45, F, 1.60, 2.55), rect(b + 3.0, 3.55, 4.4, 1.15), rect(b + 2.4, 1.45, 2.2, 1.2)] + glass
    o.walls.wall(path, 0.38, -0.2, 6.35, holes, back="inside")
    o.edge(path, 0.38, 6.35)
    o.foot(path, 0.45, gaps=[(c - 2.25, c - 0.65)])
    for q, n in zip(glass, (4, 1)):
        a, z0, e, z1 = q.bounds
        o.window(path, (a + e) / 2, z0, e - a, z1 - z0, n, 5, d=-0.10, sill=None)
    ledge(o.trims, path, c - 2.62, c + 0.76, 3.465, 0.08, 0.095, "trim", into=0.09)
    o.trims.block(path, c - 2.55, c + 0.70, 5.55, 5.62, 0.045, -0.02, "trim")
    o.door(path, c - 1.45, F, 1.60, 2.55, 2.5)
    o.trims.block(path, c - 2.75, c + 0.74, 3.13, 3.245, 0.90, -0.05, "trim")
    o.window(path, b + 3.0, 3.55, 4.4, 1.15, 6, 3, curtain=0.35)
    o.window(path, b + 2.4, 1.45, 2.2, 1.2, 3, 3, blind=0.4)
    steps(o.plinth, x0, y0 + 0.4, x0, y0 + 2.5, "x0", F / 3, 0.32, 3, "stone")
    plan = box(x0 + 0.02, y0 + 0.02, x1 - 0.2, y1 - 0.02)
    o.floors.slab(plan, F - 0.2, F, "hall")
    o.floors.slab(plan, 3.0, 3.2, "hall", under="inside")
    o.floors.slab(plan, 5.65, 5.95, "roof", under="inside")


def build(key="hospital"):
    mats = common()
    mats.update(banda=M.plaster("Banded base light", "e2d6ba", dust=0.5), bandb=M.plaster("Banded base dark", "a98f69", dust=0.5),
                frame=M.plaster("Umber window frame", "8d7350", dust=0.1),
                path=M.surface("Court gravel", "stadium_limestone_gravel_floor", "cbb896"))
    o = Works("Ospedale della Marina", mats)
    entrance(o)
    court(o)
    garden(o)
    fronts(o)
    # Clipped hedges before the front, where later photographs show them.
    for a, b in (((4.1, -29.3), (9.0, -29.3)), ((9.9, -29.3), (16.6, -29.3)), ((-9.6, -29.9), (-4.1, -29.9))):
        o.hedge([a, b], 0.55, 0.62)
    return o.group, mats, o.make()
