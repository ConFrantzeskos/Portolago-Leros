"""Infermeria Autonoma della R. Marina, Gonià (register 20), about 1936, as built and before the wartime damage.

Sheet axes: x runs along the entrance front, y runs away from it into the court. z = 0 is the ground at the entrance.

What governs each part
- Plan: the general plan of the base "dopo il 1934" (Martinoli and Perotti 1999, PDF 257): four ranges round a court,
  a many-sided bay from the entrance range into the court, a round garden with corner beds, and a front of five parts:
  a middle block with a flight of steps, a recess on either side of it, and end pavilions that stand forward. Outer sizes
  follow the mapped footprint used by the island model. The court is 34 x 28 m.
- Entrance front: a photograph dated 1936 on the "Leros Then & Now" cards of The Leros Way, with the name in raised letters
  on the parapet. It shows a middle block of two storeys over a low basement, seven windows wide, its door under a thin
  canopy with a white cross on a dark shield over it, the glazed bay to the left with its porch on round columns, and a mast with a white
  flag and a red cross. Photographs of 2010 and later (lakki-71, lakki-72) show the bay to the right of the middle block and
  the pavilion beside it. The two cameras were solved together on the mapped pavilions, with an error under one pixel, and
  gave the sizes used here: middle block 16.5 m, bays 9.4 m, upper sills 5.20 and 5.36 m, parapet 8.16 m.
- Court fronts, stair hall and floors: photographs that the catalogue ties to the health centre (lakki-70 to lakki-79). The
  court, round garden and bay in them agree with the plan above. The stair hall has the same three windows as the glazed
  bays, and stands behind the right-hand one, which is the one that people enter by today.
- West side: the photograph in the same book, PDF 288 (stepped blocks, a banded base, a glazed corner over a doorway with a
  thin canopy, a high strip of small windows).
- "Gardens in the Italian manner" round and inside the court: the text of the same book, scheda 77. The bed before the front
  with its edge of rough stones, the agaves and the young trees: the photograph of 1936.
The book says that the hospital was bombed in the war and rebuilt afterwards. Today's front differs from that of 1936 in the
middle block. Left out because they came later: that rebuilding, the red-brown edge of the parapets, cooling units, white
plastic frames, the ramp, signs, the lamps in the court.

(inferred) The right half of the front as the mirror of the left, where the photograph of 1936 is hidden by a tree. The rooms
of the middle block. The hall behind the porch on the left. The north side, the east side and all wards. All colours: the
photograph of 1936 shows only that walls, posts and mouldings were equally pale. Interior colours follow later paint: ochre
dado, white above, oxide red rails.
"""

from math import ceil, cos, hypot, pi, sin
import random

import bpy
import numpy as np
from mathutils import Matrix
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from kit import Body, Path, bent, casement, disc, ledge, pieces, rect, roller, steps
import arredi
import customs
import life
import materials as M
import rooms as R
import tamarisk
import canon

LOW = -0.20                             # the ground before the front
SITES = {"hospital": dict(site="20", **canon.place("hospital"),
                          plot=[(-36, -62), (37, -62), (37, 38), (-36, 38)], front=(-36, -62, 37, -29.6, LOW))}
AM = dict(day="1939-03-21", hour=8.5, sky="blue")
VIEWS = dict(
    hero=dict(at=(13.90, -15.55, 1.72), to=(13.74, -18.60, 1.12), lens=27, level=False, day="1939-01-07", hour=8.3, sky="clear", focus=(5.6, 2.6), roof=True),      # the low sun of a winter morning comes in through the doors
    front=dict(at=(12.6, -58.5, 1.65), to=(-1.6, -30, 4.2), lens=33, **AM),
    entrance=dict(at=(0.5, -58.0, 1.65), to=(0.5, -30.8, 4.6), lens=42, **AM),
    porch=dict(at=(19.6, -36.4, 1.6), to=(12.2, -26.8, 2.9), lens=30, **AM),
    window=dict(at=(29.0, -40.5, 1.65), to=(24.2, -32.2, 3.2), lens=45, **AM),
    door=dict(at=(3.6, -36.3, 1.6), to=(0.3, -30.8, 3.1), lens=28, **AM),
    card=dict(at=(5.1, -60.8, 1.2), to=(-5.0, -27.3, 2.95), lens=46, **AM),
    court=dict(at=(12.6, -11.6, 1.65), to=(-9.0, 9.0, 3.4), lens=26, day="1939-03-21", hour=9.75, sky="high"),
    bay=dict(at=(-13.2, 7.4, 1.65), to=(1.2, -10.4, 3.9), lens=30, day="1939-03-21", hour=15.0, sky="high"),
    hall=dict(at=(14.0, -14.9, 2.1), to=(13.47, -26.5, 3.5), lens=20, stops=2.3, **AM),
    stair=dict(at=(17.1, -14.9, 2.1), to=(17.0, -23.0, 3.7), lens=26, stops=3.1, **AM),
    floor=dict(at=(13.7, -21.0, 2.0), to=(13.47, -17.2, 0.4), lens=30, stops=3.2, **AM),
    west=dict(at=(-48.0, -33.0, 1.65), to=(-27.5, -12.0, 3.6), lens=32, day="1939-03-21", hour=15.5, sky="blue"),
    corner=dict(at=(-39.0, -17.0, 1.65), to=(-31.0, -9.6, 3.5), lens=45, day="1939-03-21", hour=15.5, sky="blue"),
    rail=dict(at=(21.0, -36.0, 1.6), to=(24.0, -32.4, 1.55), lens=70, **AM))
VIEWS = {k: dict(site="hospital", **v) for k, v in VIEWS.items()}
SHOTS = [
    dict(shot="hospital-1-approach", site="hospital", light=dict(AM), keys=[
        (0, (15.5, -58.0, 1.7), (-1.0, -30, 4.2), 30), (4, (12.0, -55.6, 1.7), (-1.0, -30, 4.2), 31), (9, (7.6, -52.6, 1.7), (-0.6, -30, 4.2), 32)]),
    dict(shot="hospital-2-doors", site="hospital", light=dict(AM), keys=[
        (0, (14.7, -35.6, 1.7), (13.47, -26, 2.7), 28), (4, (14.3, -33.3, 1.72), (13.47, -24, 2.8), 28), (8, (13.9, -31.0, 1.8), (13.47, -22, 2.9), 28)]),
    dict(shot="hospital-3-stair", site="hospital", light=dict(AM, exposure=1.6), keys=[
        (0, (15.0, -14.9, 2.1), (13.67, -26.5, 3.3), 21), (4, (14.1, -16.4, 2.1), (13.47, -26.5, 3.7), 21), (8, (13.1, -17.8, 2.1), (13.47, -26.5, 4.1), 21)]),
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
        roof=M.roofing("Roof gravel"),
        hall=R.terrazzo("Terrazzo tile"), laid=R.terrazzo("Terrazzo tile laid", gap=0),
        black=R.terrazzo("Black terrazzo", R.BLACKS, chip=0.006, rough=0.16, gap=0),
        cream=R.terrazzo("Cream terrazzo", R.WHITES, chip=0.006, gap=0),
        dark=R.terrazzo("Dark stair terrazzo", ("4d4b4a", ("9b9890", "2f2f32", "b9b4a8", "6b6966", "868078")), chip=0.0075, rough=0.22, gap=0),
        joint=M.paint("Tile joint", "4b4437", 0.85),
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

    def __init__(self, title, mats, group=None):
        self.group = group or bpy.data.collections.new(title)
        if group is None:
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
        # The rebate: a stop on the far side of the frame that the leaves close against, so that no daylight comes round them.
        o.panel(path, rect(s, z, w - 0.121, h - 0.0605).difference(rect(s, z - 1, w - 0.15, h + 0.925)), d - 0.0265, d - 0.0445, mat, mat, mat, mat)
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
            # Within: a lever on its plate with the keyhole below it, a bolt at the foot of the second leaf, and three hinges to each.
            q = s + 0.052 * (1 if c > s else -1)
            if c > s or leaves == 1:
                self.iron.panel(path, rect(q, z + 0.92, 0.042, 0.23), d - 0.0238, d - 0.0275, "brass", "brass", "brass", "brass")
                self.iron.panel(path, rect(q, z + 0.950, 0.006, 0.020).union(disc(q, z + 0.970, 0.0055)), d - 0.0274, d - 0.0280, "iron", "iron", "iron", "iron")
                self.iron.tube(bent([path.map(q, z + 1.09, d - 0.026), path.map(q, z + 1.09, d - 0.072), path.map(q + 0.115, z + 1.086, d - 0.070)], 0.014, 6), 0.0085, "brass", 14)
            else:
                self.iron.panel(path, rect(q, z + 0.03, 0.030, 0.24), d - 0.0238, d - 0.0270, "brass", "brass", "brass", "brass")
                self.iron.tube([path.map(q, z + 0.045, d - 0.032), path.map(q, z + 0.225, d - 0.032)], 0.0055, "brass", 10)
                self.iron.tube([path.map(q, z + 0.215, d - 0.030), path.map(q, z + 0.215, d - 0.050)], 0.0065, "brass", 10)
            far = c + (0.5 * each - 0.002) * (1 if c >= s else -1)
            for up in (0.24, 1.08, leaf - 0.30):
                self.iron.tube([path.map(far, z + up, d + 0.033), path.map(far, z + up + 0.11, d + 0.033)], 0.0085, "brass", 12)
        if leaves == 2:
            o.block(path, s - 0.014, s + 0.014, z + 0.012, z + leaf - 0.008, d + 0.033, d + 0.012, mat)
            o.block(path, s - 0.016, s + 0.004, z + 0.012, z + leaf - 0.008, d - 0.012, d - 0.031, mat)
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

    def paving(self, shape, z, size=0.333, mat="laid", joint=0.003, start=None):
        """Square terrazzo tiles with fine joints, laid over a slab. start: a point where four of them meet."""
        self.floors.slab(shape.buffer(-0.004, join_style=2), z - 0.02, z - 0.0008, "joint")
        x0, y0, x1, y1 = shape.bounds
        if start:
            x0, y0 = start[0] - ceil((start[0] - x0) / size) * size, start[1] - ceil((start[1] - y0) / size) * size
        for i in range(int((x1 - x0) / size) + 2):
            for j in range(int((y1 - y0) / size) + 2):
                cell = box(x0 + i * size + joint / 2, y0 + j * size + joint / 2, x0 + (i + 1) * size - joint / 2, y0 + (j + 1) * size - joint / 2)
                cell = cell.intersection(shape)
                if not cell.is_empty and cell.area > 1e-4:
                    self.floors.slab(cell, z - 0.012, z, mat)


# The hospital ----------------------------------------------------------------

F, G = 0.49, 3.97                       # ground floor, floor of the bay on the court
L = G + 0.23                            # upper floor of the ranges and the front
AX, HALF, YC = 0.50, 8.25, -30.85       # the middle block: its axis, half its width, its front
B0, TOP = 1.07, 8.16                    # its ground floor, over the basement, and its parapet
WEST, EAST = -17.85, 18.20              # the inner sides of the two pavilions
HALL = (EAST - AX - HALF) / 2           # half a glazed bay
RIGHT, LEFT = AX + HALF + HALL, AX - HALF - HALL
MAST = (AX - 0.2, -28.8, 9.1, 13.70)     # the mast over the middle block: place, foot of its slim part, head


def inlay(o, x0, y0, n, m, z, black, unit=0.333, joint=0.0034):
    """n by m patterned tiles from the corner (x0, y0): black and pale terrazzo ground down to one face, with the joints of the floor running through both."""
    o.floors.slab(box(x0, y0, x0 + n * unit, y0 + m * unit), z - 0.02, z - 0.0008, "joint")
    for i in range(n):
        for j in range(m):
            cell = box(x0 + i * unit, y0 + j * unit, x0 + (i + 1) * unit, y0 + (j + 1) * unit).buffer(-joint / 2, join_style=2)
            for shape, mat in ((cell.difference(black), "cream"), (cell.intersection(black), "black")):
                for q in pieces(shape):
                    if q.area > 2e-6:
                        o.floors.slab(q, z - 0.012, z, mat)


def key_border(o, x, y, n, z, unit=0.333):
    """A Greek key between two lines, n tiles long from x, the threshold on its lower side. Measured from a straightened photograph of the hospital's own floor:
    one turn of the key to a tile, the band of the key a tenth of a tile wide."""
    bar = lambda a, b, c, d: box(x + a * unit, y + c * unit, x + b * unit, y + d * unit)
    bars = [bar(0, n, 0, 0.12), bar(0, n, 0.89, 1)]
    for k in range(-1, n + 1):
        low, top = (0.0675, 0.9325), (0.5475, 1.4525)                              # the lower bar of this tile, and the upper one over the joint to the next
        bars += [bar(k + low[0], k + low[1], 0.25, 0.35), bar(k + top[0], k + top[1], 0.68, 0.78)]
        for a, b in ((low[0], low[0] + 0.105), (low[1] - 0.105, low[1])):
            bars.append(bar(k + a, k + b, 0.25, 0.565))
        for a, b in ((top[0], top[0] + 0.105), (top[1] - 0.105, top[1])):
            bars.append(bar(k + a, k + b, 0.465, 0.78))
        bars += [bar(k + low[0], k + 0.4525, 0.465, 0.565), bar(k + 0.5475, k + low[1], 0.465, 0.565)]
    inlay(o, x, y, n, 1, z, unary_union(bars).intersection(box(x, y, x + n * unit, y + unit)), unit)


def eased(points, each=6):
    """A closed outline drawn through points given by hand."""
    p, out = np.array(points, float), []
    for k in range(len(p)):
        a, b, c, d = p[k - 1], p[k], p[(k + 1) % len(p)], p[(k + 2) % len(p)]
        for t in np.linspace(0, 1, each, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def ornament(o, x, y, z, unit=0.333):
    """The framed square, three tiles wide, its bars ending in scrolls. Traced from a straightened photograph of the hospital's own floor, 300 dots to a tile."""
    curl = [(352, 320), (322, 309), (298, 291), (280, 271), (269, 247), (271, 224), (286, 207), (310, 200), (333, 206), (347, 221), (351, 239), (345, 254), (333, 262), (320, 264), (336, 267.5)]
    curl = eased(curl)[:-5] + [(356, 268), (551, 268), (551, 322), (380, 322)]
    leaf = []
    for (ax, ay), (bx, by), (cx, cy) in (((210, 213), (236, 224), (258, 207)), ((258, 207), (247, 229), (250, 250)), ((250, 250), (229, 247), (207, 258)), ((207, 258), (224, 236), (210, 213))):
        leaf += [((1 - t) ** 2 * ax + 2 * t * (1 - t) * bx + t * t * cx, (1 - t) ** 2 * ay + 2 * t * (1 - t) * by + t * t * cy) for t in np.linspace(0, 1, 7)[:-1]]
    square = lambda a: box(550 - a, 550 - a, 550 + a, 550 + a)
    corner = [Polygon(curl).buffer(0), Polygon([(b, a) for a, b in curl]).buffer(0), Polygon(leaf).buffer(0), box(342, 342, 368, 368)]
    parts = [square(450).difference(square(365))]
    for k in range(4):
        parts += [affinity.rotate(q, 90 * k, origin=(550, 550)) for q in corner]
    black = affinity.affine_transform(unary_union(parts), (unit / 300, 0, 0, unit / 300, x - 550 * unit / 300, y - 550 * unit / 300))
    middle = box(x - unit / 2, y - unit / 2, x + unit / 2, y + unit / 2)
    inlay(o, x - 1.5 * unit, y - 1.5 * unit, 3, 3, z, black, unit)
    return middle


def tall_window(o, path, s):
    """The one great window in the front of a pavilion, in its raised frame, behind a rail of four bars."""
    o.window(path, s, 1.01, 3.00, 3.72, 4, 5, sill=None, curtain=0.4)
    band = rect(s, 1.01, 3.00, 3.72).buffer(0.21, join_style=2).difference(rect(s, 1.014, 2.992, 3.712))
    o.trims.panel(path, band, 0.04, -0.01, "trim", "trim", "trim", "trim")
    ledge(o.trims, path, s - 1.85, s + 1.85, 0.68, 0.24, 0.12, "trim", into=0.02)
    o.guard(path, s, 0.84, 3.5, 0.86, 0.19, 4, posts=2)


def shutter(o, path, s, z, w, h, push):
    """A slatted wooden shutter in its guides, near the face of the wall: rolled up out of sight, let down, or let down and pushed out at the foot."""
    d, mat = -0.045, "shutter"
    for k in (-1, 1):
        o.wood.block(path, *sorted((s + k * (w / 2 - 0.002), s + k * (w / 2 - 0.032))), z + 0.002, z + h - 0.002, d + 0.022, d - 0.028, mat)
    if push is None:
        o.wood.block(path, s - w / 2 + 0.034, s + w / 2 - 0.034, z + h - 0.055, z + h - 0.002, d + 0.010, d - 0.012, mat)
        return
    pitch, n = 0.047, int((h - 0.02) / 0.047)
    for k in range(n):
        top = z + h - 0.004 - k * pitch
        out = lambda v: d + push * ((z + h - v) / h) ** 1.15
        a, b = out(top), out(top - pitch)
        o.wood.profile(path, [(b - 0.007, top - pitch + 0.003), (b + 0.004, top - pitch + 0.004), (a + 0.008, top - pitch / 2), (a + 0.004, top - 0.002), (a - 0.007, top)], mat, s - w / 2 + 0.034, s + w / 2 - 0.034)
    foot = d + push
    o.wood.block(path, s - w / 2 + 0.034, s + w / 2 - 0.034, z + 0.006, z + h - n * pitch - 0.002, foot + 0.010, foot - 0.012, mat)
    if push:
        for k in (-1, 1):
            u = s + k * (w / 2 - 0.05)
            o.iron.tube([path.map(u, z + h * 0.30, d), path.map(u, z + 0.03, foot - 0.01)], 0.007, "iron", 6)


def middle(o):
    """The two-storey block in the middle of the front, over its low basement, with the name, the cross and the mast."""
    x0, x1 = AX - HALF, AX + HALF
    pts = [(x0, -19.9), (x0, YC), (x1, YC), (x1, -19.9)]
    row = [(k * c, w, n) for c, w, n in ((5.83, 1.08, 2), (3.855, 2.22, 4), (1.90, 1.065, 2)) for k in (-1, 1)]
    low, high, tall = 1.915, 5.20, 1.475
    ops = [(1, HALF + c, z, w, tall) for z in (low, high) for c, w, n in row] + [(1, HALF, high, 1.87, tall), (1, HALF, B0, 1.87, low + tall - B0)]
    cellar = [(1, HALF + c, 0.13, w, 0.45) for c, w, n in row]
    parts = []
    for f, top in ((B0, 3.95), (L, 7.30)):
        parts += [((AX - 2.58, YC + 0.38), (AX - 2.58, -24.2), f, top), ((AX + 2.58, YC + 0.38), (AX + 2.58, -24.2), f, top), ((x0 + 0.38, -24.2), (x1 - 0.38, -24.2), f, top)]
    path, at = o.raise_(pts, -0.6, TOP, ops + cellar, closed=False, floors=(B0, L), ceilings=[7.30], base=0, shape=box(x0, YC, x1, -19.95), parts=parts)
    m = at(1, HALF)
    # The base stands a little forward and is cut for the basement lights.
    whole = box(0.0, -0.55, path.length, 0.93)
    o.plinth.panel(path, whole.difference(unary_union([rect(at(e, u), z, w, h) for e, u, z, w, h in cellar] + [rect(m, -1, 1.87, 3)])), 0.035, -0.01, "base", "base", "base", "base", 2.5, whole)
    for e, u, z, w, h in cellar:
        casement(o.wood, o.panes, path, at(e, u), z, w, h, 2 if w > 2 else 1, 1, -0.22, "joinery", muntin=0.02, frame=0.04)
        for k in range(1, round(w / 0.13)):
            q = at(e, u) - w / 2 + 0.13 * k
            if q < at(e, u) + w / 2 - 0.05:
                o.iron.tube([path.map(q, z, -0.09), path.map(q, z + h, -0.09)], 0.008, "iron", 6)
    # Windows, with their slatted shutters down, up or pushed out at the foot as on the day of the photograph.
    down = {(high, -1.90): 0.0, (high, 0.0): 0.0, (high, 1.90): 0.20, (high, 5.83): 0.0, (low, -1.90): 0.13, (low, 1.90): 0.0, (low, 3.855): 0.0}
    for z in (low, high):
        for c, w, n in row + ([(0.0, 1.87, 2)] if z == high else []):
            o.window(path, m + c, z, w, tall, n, 3, sill=None, curtain=0.5 if (z, c) not in down and c != -5.83 else None)
            shutter(o, path, m + c, z, w, tall, down.get((z, c)))
    ledge(o.trims, path, m - 6.62, m + 6.62, high - 0.085, 0.085, 0.085, "wall", into=0.15)
    for k in (-1, 1):
        a, b = sorted((m + k * 1.36, m + k * 6.62))
        ledge(o.trims, path, a, b, low - 0.085, 0.085, 0.085, "wall", into=0.15)
    o.trims.profile(path, [(-0.01, 7.90), (0.035, 7.905), (0.045, 7.935), (0.035, 7.965), (-0.01, 7.97)], "wall")
    # The door under its canopy, and the flight of steps that spreads to three sides.
    o.door(path, m, B0, 1.87, low + tall - B0, 2.31, 2, d=-0.30, mat="door")
    o.trims.slab(box(AX - 3.0, YC - 1.25, AX + 3.0, YC + 0.02), 3.43, 3.60, "roof", side="wall", under="wall")
    o.globe(AX, YC - 0.70, 3.43, 0.10, 0.13)
    rise = (B0 - LOW - 0.035) / 7
    for i in range(7):
        half, y = 1.12 + 0.255 * i, YC - 0.36 - 0.285 * i
        top = B0 - rise * i
        o.plinth.slab(box(AX - half + 0.02, y + 0.02, AX + half - 0.02, YC + 0.02), top - rise - (0.3 if i == 6 else 0.0), top - 0.045, "stone")
        o.plinth.slab(box(AX - half, y, AX + half, YC + 0.02), top - 0.045, top, "stone")
    o.plinth.slab(box(AX - 0.93, YC + 0.01, AX + 0.93, YC + 0.30), B0 - 0.2, B0 + 0.004, "stone")
    # The shield with its cross between two branches of laurel.
    s, z0, z1 = m + 0.02, 4.10, 5.00
    shield = Polygon([(s - 0.37, z1), (s + 0.37, z1), (s + 0.37, z0 + 0.30), (s + 0.26, z0 + 0.12), (s, z0), (s - 0.26, z0 + 0.12), (s - 0.37, z0 + 0.30)])
    o.trims.panel(path, shield.buffer(0.035, join_style=1), 0.045, -0.01, "chalk", "chalk", "chalk", "chalk")
    o.trims.panel(path, shield, 0.056, 0.03, "cross", "cross", "cross", "cross")
    c = (z0 + z1) / 2 + 0.04
    o.trims.panel(path, box(s - 0.085, c - 0.28, s + 0.085, c + 0.28).union(box(s - 0.28, c - 0.085, s + 0.28, c + 0.085)), 0.068, 0.04, "chalk", "chalk", "chalk", "chalk")
    for k in (-1, 1):
        stem = [(s + k * (0.04 + 0.60 * sin(1.45 * t) ** 0.8), z0 - 0.10 + 1.02 * t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        o.iron.tube([path.map(a, b, 0.05) for a, b in stem], 0.009, "laurel", 6)
        for i in range(17):
            t = 0.10 + 0.90 * i / 16
            a, b = np.interp(t, (0, 0.2, 0.4, 0.6, 0.8, 1.0), [q[0] for q in stem]), np.interp(t, (0, 0.2, 0.4, 0.6, 0.8, 1.0), [q[1] for q in stem])
            for w in (-0.75, 0.75):
                w = pi / 2 - k * 0.45 + w
                p, q = (0.13 * cos(w), 0.13 * sin(w)), (-0.026 * sin(w), 0.026 * cos(w))
                leaf = [(a, b, 0.052), (a + p[0] / 2 + q[0], b + p[1] / 2 + q[1], 0.072), (a + p[0], b + p[1], 0.056), (a + p[0] / 2 - q[0], b + p[1] / 2 - q[1], 0.072)]
                o.iron.face([path.map(*v) for v in leaf], "laurel")
    # Rainwater, chimneys and the mast on the roof.
    o.pipe(path, m + 6.98, 0.0, TOP - 0.05)
    for x, y, high_ in ((AX + 5.8, -24.8, 9.70), (AX + 7.55, -24.8, 9.82), (AX - 5.8, -24.8, 9.70)):
        o.walls.slab(box(x - 0.27, y - 0.27, x + 0.27, y + 0.27), 7.4, high_ - 0.32, "wall")
        for dx in (-0.22, 0.22):
            for dy in (-0.22, 0.22):
                o.walls.slab(box(x + dx - 0.05, y + dy - 0.05, x + dx + 0.05, y + dy + 0.05), high_ - 0.32, high_ - 0.10, "wall")
        o.trims.slab(box(x - 0.33, y - 0.33, x + 0.33, y + 0.33), high_ - 0.10, high_, "trim")
        o.inner.slab(box(x - 0.17, y - 0.17, x + 0.17, y + 0.17), high_ - 0.33, high_ - 0.30, "black")
    x, y, _, head = MAST
    o.iron.turned(x, y, [(0.0, 7.4), (0.085, 7.4), (0.085, 9.05), (0.05, 9.08), (0.045, 9.10), (0.026, head - 0.10), (0.012, head - 0.09), (0.012, head - 0.06), (0.05, head - 0.035), (0.058, head), (0.045, head + 0.04), (0.0, head + 0.058)], "iron", 16)
    for x, y in ((AX, -27.4), (AX - 5.4, -27.4), (AX + 5.4, -27.4)):
        o.globe(x, y, 3.95, 0.7)
        o.globe(x, y, 7.30, 0.8)


def bay(o, side, stairs):
    """A glazed storey over a porch on round columns, between the middle block and a pavilion, on its own middle line.

    side is the side on which the middle block stands. Behind the bay on the right lies the stair hall."""
    front, back = -26.80, -17.0 if stairs else -20.3
    inside = HALL - 0.30
    path = Path.poly([(-HALL, back), (-HALL, front), (HALL, front), (HALL, back)])
    mid = path.at[1] + HALL
    lights = [(mid - 3.52, 1.80, 2), (mid, 4.02, 4), (mid + 3.52, 1.80, 2)]
    if stairs:
        low = [rect(mid - 3.72, F + 0.42, 1.66, 2.08), rect(mid, F, 4.04, 2.50), rect(mid + 3.72, F + 0.42, 1.66, 2.08)]
    else:
        low = [rect(mid - side * 3.52, 1.20, 1.66, 1.79), rect(mid, 1.20, 4.02, 1.79), rect(mid + side * 3.60, F, 1.10, 2.50)]
    o.walls.wall(path, 0.30, -0.6, 8.42, [rect(s, 5.36, w, 2.40) for s, w, _ in lights] + low, back="inside")
    o.edge(path, 0.30, 8.42)
    for s, w, n in lights:
        o.window(path, s, 5.36, w, 2.40, n, 3, sill=None, d=-0.13, bars=0, thin=True)
    ledge(o.trims, path, mid - 4.60, mid + 4.60, 5.265, 0.085, 0.095, "trim", into=0.12)
    o.trims.block(path, mid - 4.60, mid + 4.60, 7.76, 7.85, 0.03, -0.02, "trim")
    for s in (mid - 2.315, mid + 2.315):
        o.trims.block(path, s - 0.295, s + 0.295, 5.36, 7.76, 0.022, -0.02, "trim")
    for s in (mid - 4.51, mid + 4.51):
        o.trims.block(path, s - 0.08, s + 0.08, 5.36, 7.76, 0.022, -0.02, "trim")
    # The porch: a flat canopy on two round columns, reaching across the corner of the middle block, and three steps.
    far = -side * (HALL if stairs else HALL + 0.64)
    a, b, c = side * HALL, side * (HALL + 0.80), -31.35
    roof = Polygon([(far, front), (far, c), (b, c), (b, YC - 0.006), (a - side * 0.004, YC - 0.006), (a - side * 0.004, front)]).buffer(0)
    o.trims.slab(roof, 3.28, 3.52, "roof", side="wall", under="wall")
    for x in (-2.34, 2.34):
        o.trims.turned(x, -30.10, [(0.0, 0.16), (0.27, 0.16), (0.27, 0.25), (0.250, 0.26), (0.250, 3.285)], "wall", 48)
        o.globe(x * 0.55, -28.7, 3.28, 0.30, 0.13)
    lo, hi = sorted((far, a - side * 0.004))
    rise = F / 3
    o.plinth.slab(box(lo + 0.02, -31.13, hi - 0.02, front), -0.6, rise - 0.045, "stone")
    o.plinth.slab(box(lo, -31.15, hi, -30.75), rise - 0.045, rise, "stone")
    for i in (1, 2):                    # two more steps in front, down to the path
        o.plinth.slab(box(lo + 0.02, -31.13 - 0.33 * i, hi - 0.02, -31.0), -0.6, rise - 0.18 * i - 0.045, "stone")
        o.plinth.slab(box(lo, -31.15 - 0.33 * i, hi, -31.0), rise - 0.18 * i - 0.045, rise - 0.18 * i, "stone")
    o.paving(box(lo, -30.75, hi, -27.90), rise)
    for i, y in ((1, -27.92), (2, -27.58)):
        o.plinth.slab(box(lo + 0.004, y + 0.02, hi - 0.004, front + 0.02), rise * i - 0.01, rise * (i + 1) - 0.045, "stone")
        o.plinth.slab(box(lo, y, hi, front + 0.02), rise * (i + 1) - 0.045, rise * (i + 1), "stone")
    # Floors, ceiling and roof.
    o.floors.slab(box(-HALL + 0.02, front + 0.29, HALL - 0.02, -14.03 if stairs else back), 7.80, 7.94, "roof", under="inside")
    o.floors.slab(box(-HALL + 0.29, front + 0.29, HALL - 0.29, -20.0), 8.02, 8.08, "roof")
    if not stairs:
        for f in (F, L):
            o.floors.slab(box(-HALL + 0.02, front + 0.02, HALL - 0.02, back), f - 0.22, f + 0.002, "hall", under="inside")
            o.globe(0.0, -24.0, 3.98 if f == F else 7.80, 0.7)
        o.inner.wall(Path.poly([(-inside, back + 0.1), (inside, back + 0.1)]), 0.12, F, 7.81, face="inside", back="inside")
        o.window(path, mid - side * 3.52, 1.20, 1.66, 1.79, 2, 3, sill="trim", curtain=0.45)
        o.window(path, mid, 1.20, 4.02, 1.79, 4, 3, sill="trim", curtain=0.35)
        o.door(path, mid + side * 3.60, F, 1.10, 2.50, 2.10, 2, d=-0.15, mat="door")
        # The low wall that closes the gap to the pavilion.
        end = Path.poly([(far, -27.3), (-side * (HALL - 0.01), -27.3)] if far < 0 else [(-side * (HALL - 0.01), -27.3), (far, -27.3)])
        o.walls.wall(end, 0.30, -0.6, 5.2, [rect(end.length / 2, 2.25, 0.32, 0.80)], back="inside")
        o.edge(end, 0.30, 5.2)
        return
    # The glazed screen in the bay's own wall.
    for s in (mid - 3.72, mid + 3.72):
        o.window(path, s, F + 0.42, 1.66, 2.08, 3, 4, d=-0.15, sill="trim", out=0.05, bars=0, mat="iron", thin=True)
    o.door(path, mid, F, 2.0, 2.50, 2.12, 2, d=-0.15, mat="door")
    for k in (-1, 1):
        casement(o.wood, o.panes, path, mid + k * 1.51, F, 1.02, 2.50, 2, 5, -0.15, "iron", muntin=0.018, frame=0.04, stile=0.03, bars=0)
        o.beads(path, mid + k * 1.51, F, 1.02, 2.50, 2, -0.15, "iron", 0.04)
    # Stair hall between the two flights, rising to a landing over the doors. Twenty-one risers of 17.7 cm (inferred).
    risers, go, near = 21, 0.29, -23.0
    rise, c = (L - F) / risers, 2.56
    o.floors.slab(box(-inside + 0.004, front + 0.29, inside - 0.004, near + 0.02), L - 0.26, L - 0.02, "inside", under="inside")
    o.paving(box(-inside, front + 0.30, inside, near + 0.015), L)
    for k in (-1, 1):
        a, b = sorted((k * (c + 0.06), k * (inside + 0.004)))
        for i in range(1, risers):          # the landing itself is the last riser
            y = near + go * (risers - 1 - i)
            o.inner.slab(box(a, y - 0.0, b, y + go + 0.022), F + rise * i - 0.045, F + rise * i, "dark")
            o.inner.slab(box(a, y + 0.0, b, y + go), F + rise * (i - 1) - 0.001, F + rise * i - 0.045, "dark")
        far = near + go * (risers - 1)
        slope = lambda y, up=0.0: F + (L - F) * (far - y) / (far - near) + up
        flank = Path.poly([(k * c, near), (k * c, far)]) if k > 0 else Path.poly([(k * c, far), (k * c, near)])
        span = far - near
        y_of = (lambda s: near + s) if k > 0 else (lambda s: far - s)
        low = Polygon([(0, F), (span, F), (span, slope(y_of(span), 0.42)), (0, slope(y_of(0), 0.42))])
        o.inner.panel(flank, low, 0.06, -0.06, "inside", "inside", "inside", "inside")
        cap = Polygon([(0, slope(y_of(0), 0.40)), (span, slope(y_of(span), 0.40)), (span, slope(y_of(span), 0.55)), (0, slope(y_of(0), 0.55))])
        o.wood.panel(flank, cap, 0.075, -0.075, "red", "red", "red", "red")
        for y in (near + 0.0, far + 0.1):
            z = slope(y) if y < far else F
            o.inner.slab(box(k * c - 0.13, y - 0.13, k * c + 0.13, y + 0.13), z - (0.4 if y < far else 0), z + 1.02, "ochre")
            o.wood.slab(box(k * c - 0.15, y - 0.15, k * c + 0.15, y + 0.15), z + 1.02, z + 1.07, "red")
        o.iron.tube([(k * c, near + 0.12, slope(near + 0.12, 0.90)), (k * c, far - 0.02, slope(far - 0.02, 0.90))], 0.032, "red", 16)
        for q in (0.22, 0.5, 0.78):
            y = near + span * q
            o.iron.tube([(k * c, y, slope(y, 0.54)), (k * c, y, slope(y, 0.90))], 0.022, "red", 12)
        # Ochre dado on the outer wall, stepped up with the flight.
        w = inside + 0.002
        outer = Path.poly([(k * w, front + 0.31), (k * w, back)]) if k < 0 else Path.poly([(k * w, back), (k * w, front + 0.31)])
        us = (lambda y: y - front - 0.31) if k < 0 else (lambda y: back - y)
        run = [(us(front + 0.31), L), (us(near), L), (us(far), F), (us(back), F)]
        over = [(s, z + 1.28) for s, z in run]
        o.inner.panel(outer, Polygon(run + over[::-1]).buffer(0), 0.012, -0.004, "dado", "dado", "dado", "dado")
        o.inner.panel(outer, Polygon([(s, z + 1.28) for s, z in run] + [(s, z + 1.30) for s, z in run[::-1]]).buffer(0), 0.016, -0.004, "red", "red", "red", "red")
        # The corridor along the court goes on through a pair of glazed doors at each end.
        x = k * (inside + 0.10)
        end = Path.poly([(x, back - 0.1), (x, -14.30)]) if k < 0 else Path.poly([(x, -14.30), (x, back - 0.1)])
        s = end.length / 2
        o.inner.wall(end, 0.2, F, 7.81, [rect(s, F, 1.70, 2.75)], face="inside", back="inside", reveal="inside")
        o.wood.panel(end, rect(s, F, 1.88, 2.84).difference(rect(s, F - 1, 1.69, 3.745)), 0.022, -0.004, "joinery", "joinery", "joinery", "joinery")
        o.door(end, s, F, 1.70, 2.75, 2.15, 2, d=-0.07, mat="joinery", rows=4)
    # Landing parapet over the doors.
    well = Path.poly([(c - 0.06, near), (-c + 0.06, near)])
    wide = well.length
    o.inner.panel(well, box(0, L - 0.42, wide, L + 0.40), 0.06, -0.06, "inside", "inside", "inside", "inside")
    o.wood.panel(well, box(0, L + 0.40, wide, L + 0.53), 0.075, -0.075, "red", "red", "red", "red")
    o.iron.tube([(-c, near, L + 0.90), (c, near, L + 0.90)], 0.032, "red", 16)
    for x in (-1.28, 0, 1.28):
        o.iron.tube([(x, near, L + 0.52), (x, near, L + 0.90)], 0.022, "red", 12)
    # A cast radiator under the middle window.
    for i in range(17):
        x = -0.48 + 0.06 * i
        o.iron.slab(box(x - 0.021, front + 0.42, x + 0.021, front + 0.56), L + 0.10, L + 0.72, "joinery")
    for z in (L + 0.14, L + 0.66):
        o.iron.tube([(-0.5, front + 0.49, z), (0.5, front + 0.49, z)], 0.03, "joinery", 10)
    dado = Path.poly([(inside, front + 0.302), (-inside, front + 0.302)])
    o.inner.panel(dado, box(0, L, dado.length, L + 1.10), 0.010, -0.004, "dado", "dado", "dado", "dado")
    # The wall to the court beside the last window of its strip, the floor and the beamed ceiling.
    o.inner.wall(Path.poly([(inside + 0.3, -14.36), (17.05 - RIGHT, -14.36)]), 0.06, F, 7.81, face="inside", back="inside")
    floor = box(-inside, front + 0.30, inside, -14.37)
    o.floors.slab(box(-2.02, front - 0.01, 2.02, front + 0.305), F - 0.03, F + 0.008, "stone")
    o.floors.slab(floor, F - 0.25, F - 0.025, "hall")
    unit, foot = 0.333, back - 0.20 - 0.333                        # a tile lies in the middle of the hall, and the joints of the patterns are those of the floor
    rows = round((foot + 20.0) / unit - 1.5)
    centre = foot - (rows + 1.5) * unit
    o.paving(floor.difference(box(-5.5 * unit, foot, 5.5 * unit, foot + unit)).difference(box(-1.5 * unit, centre - 1.5 * unit, 1.5 * unit, centre + 1.5 * unit)), F, unit, "laid", 0.0034, (0.5 * unit, foot))
    key_border(o, -5.5 * unit, foot, 11, F)
    ornament(o, 0.0, centre, F)
    for y in (-24.2, -21.2, -18.2):
        o.inner.slab(box(-inside - 0.01, y - 0.16, inside + 0.01, y + 0.16), 7.52, 7.81, "inside")
    for x in (-2.315, 2.315):
        o.inner.slab(box(x - 0.14, front + 0.40, x + 0.14, -14.39), 7.56, 7.812, "inside")
    for y in (-22.7, -19.7, -16.2):
        o.globe(0, y, 7.80, 1.55, 0.20)


# The garden before the front, taken off the photograph of 1936 through its solved camera, with the ground 20 cm below the
# foot of the steps' second tread. Lines of small whitened stones mark the beds. Their ends outside the picture are inferred.
STONES = [
    [(-34.0, -46.6), (-24.0, -45.6), (-14.0, -45.0), (-9.16, -44.22), (-7.52, -42.96), (-5.42, -41.92), (-1.88, -40.85), (1.66, -39.79), (5.21, -39.13), (9.5, -38.75), (20.0, -38.6), (34.0, -38.6)],
    [(-12.5, -52.0), (-6.0, -52.9), (-0.54, -53.62), (0.35, -53.81), (0.89, -54.01), (1.42, -54.23), (1.91, -54.52), (2.29, -54.80), (2.30, -54.62), (1.78, -53.79), (0.86, -52.38), (-0.21, -50.73)],
    [(-0.05, -50.57), (0.85, -51.08), (1.87, -51.55), (2.86, -51.93), (3.50, -52.20), (4.09, -52.50), (4.63, -52.77), (5.06, -52.97)],
    [(-3.14, -49.54), (-2.15, -50.01), (-1.37, -49.98), (-0.68, -49.71), (-0.23, -49.06), (-0.11, -48.12), (-1.07, -47.48), (-2.23, -47.40), (-3.10, -47.9), (-3.50, -48.8), (-3.14, -49.50)],
    [(-13.0, -46.9), (-6.79, -46.67), (-4.91, -47.11), (-3.45, -47.85)],
    [(-0.10, -47.58), (0.69, -46.12), (1.56, -44.93), (2.93, -42.90)],
    [(5.97, -44.31), (5.03, -45.65), (4.24, -47.32), (3.45, -48.47), (3.10, -48.85), (3.75, -50.21), (4.27, -51.35), (4.71, -52.37)],
    [(9.4, -44.6), (10.6, -47.6), (13.4, -50.0), (17.5, -50.6), (21.0, -48.6), (21.8, -45.4), (19.6, -43.0), (15.2, -42.4), (11.2, -42.9), (9.4, -44.5)],
    [(24.5, -42.2), (26.0, -46.2), (29.6, -49.4), (34.0, -50.8)],
    [(8.2, -54.6), (13.0, -55.6), (20.0, -55.4), (28.0, -56.2)],
]
# Foot of each tree and its crown: middle from the foot, breadth, lowest and highest point, stems, seed
TREES = [(-9.61, -41.86, (0.0, 0.15, 1.95, 1.60, 2.95), 1, 4), (-6.43, -40.90, (0.75, -0.35, 2.45, 1.95, 3.60), 1, 7), (1.21, -38.95, (1.70, -0.45, 2.30, 1.45, 3.52), 1, 12),
         (7.64, -39.30, (-0.20, 0.10, 5.20, 1.55, 5.15), 2, 11), (-14.8, -43.2, (0.3, -0.1, 2.2, 1.7, 3.2), 1, 21), (14.6, -40.3, (0.8, -0.3, 2.9, 1.8, 3.9), 1, 23), (24.0, -40.6, (0.9, -0.2, 3.3, 1.7, 4.1), 2, 29)]
AGAVES = [(-10.48, -42.58, 0.62, 1), (-7.78, -41.77, 0.68, 2), (-5.22, -40.54, 0.52, 3), (-2.61, -40.21, 1.12, 4), (-0.47, -39.35, 1.10, 5), (2.83, -38.95, 0.60, 6), (5.90, -38.95, 1.00, 7), (4.71, -52.37, 0.36, 8),
          (6.75, -55.0, 1.42, 9), (-2.0, -48.7, 0.55, 10), (11.4, -39.2, 0.9, 11), (18.2, -39.3, 1.05, 12), (21.6, -46.2, 1.25, 13), (15.6, -46.4, 0.7, 14), (27.8, -39.4, 0.8, 15), (9.3, -44.0, 0.45, 16)]


def dug(x, y):
    """Height of the garden's earth above LOW: raked and trodden, heaped along the lines of stones, and dug out round each plant."""
    n = lambda k, a, b: np.sin(x * k + a + 1.7 * np.sin(y * k * 0.61 + b)) * np.sin(y * k * 1.13 + b + 1.3 * np.sin(x * k * 0.53 + a))
    z = 0.020 + 0.016 * n(0.9, 0.4, 2.0) + 0.010 * n(2.7, 1.9, 0.3) + 0.011 * n(7.1, 4.0, 1.1) + 0.008 * n(17.3, 2.2, 5.0)
    for points in STONES:
        near = np.full(np.shape(x), 9.0)
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            dx, dy = bx - ax, by - ay
            s = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            near = np.minimum(near, np.hypot(x - ax - s * dx, y - ay - s * dy))
        near = near + 0.07 * n(3.1, 0.7, 3.3)
        z = z + 0.085 * (1 + 0.45 * n(1.9, 2.6, 0.9)) * np.exp(-(near / 0.24) ** 2)
    for px, py, r in [(t[0], t[1], 0.55) for t in TREES] + [(a[0], a[1], 0.26 + 0.34 * a[2]) for a in AGAVES]:
        q = np.hypot(x - px, y - py) / r + 0.14 * n(4.3, px, py)
        z = z - 0.085 * np.exp(-(q / 0.72) ** 4) + 0.050 * np.exp(-((q - 1.12) / 0.26) ** 2)
    return z


def earth(o, walk):
    """The bare earth itself, in a mesh of 9 cm, its edges carried down under the ground round it."""
    x0, x1, y0, y1, step = -35.6, 35.6, -58.5, -38.3, 0.09
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    edge = np.minimum(np.minimum(x - x0, x1 - x), y - y0) / 1.6
    ease = np.clip(edge, 0, 1) ** 2 * (3 - 2 * np.clip(edge, 0, 1))
    z = LOW + dug(x, y) * ease - 0.06 * (1 - ease)
    grid = np.arange(nx * ny).reshape(ny, nx)
    faces = np.stack([grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("Forecourt • earth")
    me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], faces.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(M.surface("Garden earth", "brown_mud_dry", "a8977c", keep=1.0, relief=1.5, height=0.022, dust=0))
    ob = bpy.data.objects.new("Forecourt • earth", me)
    o.group.objects.link(ob)
    return ob


def forecourt(o):
    """The path along the front and the lines of stones in the bare earth before it."""
    rnd = random.Random(36)
    high = lambda x, y: LOW + float(dug(np.float64(x), np.float64(y)))
    walk = Polygon([(-29.5, -34.60), (WEST + 0.05, -34.60), (WEST + 0.05, -31.2), (EAST - 0.05, -31.2), (EAST - 0.05, -32.25), (31.0, -32.25), (31.0, -38.10), (9.5, -38.25), (5.2, -38.60), (1.66, -39.25), (-1.88, -40.30), (-5.42, -41.35), (-8.0, -42.4), (-12.0, -43.4), (-29.5, -44.6)])
    o.floors.slab(walk, LOW - 0.3, LOW + 0.075, "walk")
    earth(o, walk)
    for points in STONES:
        line, s = LineString(points), 0.0
        while s < line.length - 0.05:
            wide = 0.10 + 0.19 * rnd.random() ** 1.7
            p, q = line.interpolate(s + wide / 2), line.interpolate(s + wide / 2 + 0.02)
            if rnd.random() > 0.05:                      # a stone is missing here and there
                a = np.arctan2(q.y - p.y, q.x - p.x) + rnd.uniform(-0.45, 0.45)
                sx, sy = p.x + rnd.gauss(0, 0.026), p.y + rnd.gauss(0, 0.026)
                rough_stone(o.trims, sx, sy, a, wide * 1.10, wide * rnd.uniform(0.55, 0.92), wide * rnd.uniform(0.36, 0.68), rnd, high(sx, sy) - 0.16 * wide * rnd.random())
            s += wide * rnd.uniform(0.78, 1.08)
    # Small stones that worked up out of the ground and were left
    for _ in range(1500):
        sx, sy, wide = rnd.uniform(-33, 33), rnd.uniform(-56.5, -39.4), 0.016 + 0.05 * rnd.random() ** 3
        rough_stone(o.trims, sx, sy, rnd.uniform(0, 3.1), wide * 1.2, wide * 0.9, wide * 0.55, rnd, high(sx, sy) + 0.004, 7, 3, 0.012)
    # Low tufts on the bare earth, thickest along the stones
    for points in STONES:
        line = LineString(points)
        for _ in range(int(line.length / 2.2)):
            p = line.interpolate(rnd.uniform(0, line.length))
            x, y = p.x + rnd.gauss(0, 0.4), p.y + rnd.gauss(0, 0.4)
            o.border(Point(x, y).buffer(rnd.uniform(0.10, 0.30)), high(x, y) - 0.01, dense=16.0, tall=(0.04, 0.13))
    for _ in range(420):                                 # weeds come up everywhere, thinly
        x, y = rnd.uniform(-33, 33), rnd.uniform(-56.5, -39.4)
        o.border(Point(x, y).buffer(rnd.uniform(0.05, 0.16)), high(x, y) - 0.012, dense=70.0, tall=(0.02, 0.08))
    # Last year's grass, dead and thin
    for _ in range(2600):
        x, y, tall = rnd.uniform(-33, 33), rnd.uniform(-57.0, -39.4), rnd.uniform(0.03, 0.14)
        z = high(x, y) - 0.008
        for _ in range(rnd.randint(5, 13)):
            a, lean, l = rnd.uniform(0, 2 * pi), rnd.uniform(0.1, 1.3), tall * rnd.uniform(0.6, 1.2)
            q, w = (x + rnd.gauss(0, 0.022), y + rnd.gauss(0, 0.022)), rnd.uniform(0.0012, 0.0026)
            up, out = l * cos(lean), l * sin(lean)
            o.green.face([(q[0] - sin(a) * w, q[1] + cos(a) * w, z), (q[0] + sin(a) * w, q[1] - cos(a) * w, z), (q[0] + cos(a) * out, q[1] + sin(a) * out, z + up)], "straw")
    # Two vats and a cask by the wall, as in the photograph
    for x, y, r, h in ((-4.62, -31.75, 0.43, 1.05), (-3.60, -31.62, 0.31, 0.88), (-5.62, -31.66, 0.33, 0.78)):
        customs.barrel(o.wood, x, y, LOW + 0.07, r, h)
    # The wooden post at the west end
    o.iron.turned(-9.16, -42.18, [(0.0, LOW - 0.1), (0.085, LOW - 0.1), (0.062, 5.05), (0.0, 5.12)], "post", 14)


def rough_stone(b, x, y, a, long, wide, high, rnd, low=LOW, n=11, m=5, sunk=0.05):
    """A field stone, half sunk: a lumpy dome with a few flat breaks."""
    cuts = [(rnd.uniform(0, 2 * pi), rnd.uniform(0.55, 0.93)) for _ in range(6)]
    rows = []
    for j in range(m + 1):
        t = pi / 2 * j / m
        row = []
        for i in range(n):
            w = 2 * pi * i / n
            r = cos(t) ** 0.8 * (1 + 0.13 * sin(3 * w + 2 * t + cuts[0][0]) + 0.10 * cos(2 * w + 4 * t + cuts[1][0]))
            for c, d in cuts:
                r = min(r, d / max(cos(w - c), 1e-3)) if cos(w - c) > 0.2 else r
            u, v = r * long / 2 * cos(w), r * wide / 2 * sin(w)
            row.append((x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), low - sunk + (high + sunk) * sin(t) ** 0.8 * (1 + 0.28 * cos(w - cuts[2][0]) * cos(t))))
        rows.append(row)
    for j in range(m):
        for i in range(n):
            b.face([rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i]] if j < m - 1 else [rows[j][i], rows[j][(i + 1) % n], rows[m][0]], "rough")


def trees(group):
    """The young tamarisks and the agaves of the bed."""
    plume, bark = tamarisk.plume(), tamarisk.bark()
    out = []
    for x, y, crown, stems, seed in TREES:
        ob = tamarisk.tree("Forecourt • tamarisk", seed, (bark, plume), crown, stems=stems, early=stems == 1)
        ob.data.transform(Matrix.Translation((x, y, LOW + float(dug(np.float64(x), np.float64(y))) - 0.015)))
        out.append(ob)
    # The bicycles that lean on the base beside the steps, their front wheels fallen away from the wall
    for x, turn, lady, colour, steer, lean in ((4.15, 4, False, "1b1c1d", -38, -13), (4.75, 176, False, "2f3331", 41, 13), (7.45, 3, False, "1b1c1d", -35, -12)):
        for ob in life.bicycle(lady, colour, steer, lean, None):
            ob.name = "Forecourt • bicycle"
            ob.data.transform(Matrix.Translation((x, -31.18 - (0.10 if turn < 90 else 0.34), LOW + 0.076)) @ Matrix.Rotation(turn * pi / 180, 4, "Z"))
            out.append(ob)
    skin, thorn = tamarisk.flesh(), M.paint("Agave thorn", "3a2f26", 0.6)
    for x, y, high, seed in AGAVES:
        ob = tamarisk.agave("Forecourt • agave", seed, high, (skin, thorn), 13 + int(9 * high))
        ob.data.transform(Matrix.Rotation(seed * 1.7, 4, "Z"))
        ob.data.transform(Matrix.Translation((x, y, LOW + float(dug(np.float64(x), np.float64(y))) - 0.015)))
        out.append(ob)
    for ob in out:
        group.objects.link(ob)
    return out


def court_bay(o):
    """The many-sided bay from the entrance range into the court."""
    back = -14.0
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
    ringroof = box(-23.4, -20.0, 23.4, 20.0).difference(box(-16.99, -13.99, 16.99, 13.99)).difference(box(RIGHT - HALL - 0.02, -21, RIGHT + HALL + 0.02, -13.9))
    for f in (F, G + 0.23):
        o.floors.slab(ringroof.buffer(-0.02, join_style=2), f - 0.22, f, "hall", under="inside")
    o.floors.slab(ringroof.buffer(-0.02, join_style=2), 7.35, 7.60, "roof", under="inside")
    outer = [(-23.4, 20.0), (-23.4, -20.0), (RIGHT - HALL, -20.0)], [(RIGHT + HALL, -20.0), (23.4, -20.0), (23.4, 20.0), (-23.4, 20.0)]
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
                       (-11.4, 14.3, 0, 5.6), (-3.2, 14.3, 0, 5.6), (3.2, 14.3, 0, 5.6), (11.4, 14.3, 0, 5.6), (-11.0, -19.8, 0, 5.6), (4.8, -19.8, 0, 5.6)):
        o.inner.wall(Path.poly([(x, y), (x + w, y + h)]), 0.12, F, 4.21 if x == 17.3 else 7.36, face="inside", back="inside")
    gallery(o)
    for x, y in [(-14, 16.5), (-7, 16.5), (7, 16.5), (14, 16.5), (-19.5, -5), (-19.5, 5), (-8, -16.6), (3.4, -16.6), (-14, -16.6)]:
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
    tiles = int((x1 - x0 - 0.66) / 0.333)
    ends = [box((x0 + x1 - tiles * 0.333) / 2, y, (x0 + x1 + tiles * 0.333) / 2, y + 0.333) for y in (y0 + 0.62, y1 - 0.62 - 0.333)]
    o.floors.slab(plan.difference(unary_union(ends)), z - 0.01, f, "hall")
    o.floors.slab(plan.buffer(-0.25, join_style=2).difference(plan.buffer(-0.32, join_style=2)), f - 0.004, f + 0.0006, "black")
    for y in (y0 + 0.62, y1 - 0.62 - 0.333):
        key_border(o, (x0 + x1 - tiles * 0.333) / 2, y, tiles, f)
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
    """The end pavilions, the outer wards and the service rooms."""
    # South-west pavilion, with its banded base.
    pts = [(WEST, -20.0), (-28.24, -20.0), (-28.24, -34.49), (WEST, -34.49)]
    ops = [(1, 3.0, 1.35, 1.25, 3.7), (1, 7.25, F, 1.45, 3.95), (1, 11.5, 1.35, 1.25, 3.7), (2, 5.195, 1.01, 3.00, 3.72)]
    path, at = o.raise_(pts, -0.6, 6.45, ops, floors=(F,), ceilings=[5.6], base=0, parts=[((-28.0, -29.4), (-18.1, -29.4), F, 5.6), ((-28.0, -25.0), (-18.1, -25.0), F, 5.6)])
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
    tall_window(o, path, at(2, 5.195))
    o.pipe(path, at(1, 0.4), 0, 6.3)
    for y in (-32, -27.2, -22.5):
        o.globe(-22.7, y, 5.6, 1.2)
    # South-east pavilion.
    pts = [(30.15, -13.0), (EAST, -13.0), (EAST, -32.2), (30.15, -32.2)]
    ops = [(2, 6.0, 1.01, 3.00, 3.72), (3, 3.4, 1.9, 1.6, 1.7), (3, 8.0, 1.9, 1.6, 1.7), (3, 12.6, 1.9, 1.6, 1.7), (3, 16.6, 1.9, 1.6, 1.7)]
    path, at = o.raise_(pts, -0.6, 6.64, ops, floors=(F,), ceilings=[5.6], parts=[((18.5, -20.0), (29.8, -20.0), F, 5.6), ((18.5, -26.5), (29.8, -26.5), F, 5.6)])
    tall_window(o, path, at(2, 6.0))
    for e, u, z, w, h in ops[1:]:
        o.window(path, at(e, u), z, w, h, 2, 3, curtain=0.4 if u > 5 else None, blind=0.5 if u < 5 else None)
    o.globe(24.2, -29.2, 5.6, 0.9)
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
                path=M.surface("Court gravel", "stadium_limestone_gravel_floor", "cbb896"),
                tile=M.plaster("Pale parapet edge", "ddd4c0", 0.8, 0.5, 0), base=M.plaster("Pale base render", "ddd3bd", dust=0.6),
                cross=M.paint("Red cross red", "9c2a22", 0.5), chalk=M.paint("White enamel", "ece8de", 0.4), laurel=M.paint("Bronzed laurel", "4d5a3a", 0.5, 0.2),
                rough=M.stone("Garden stones", "c3b8a4", "8d8270", rough=0.95), walk=M.surface("Rolled path", "stadium_limestone_gravel_floor", "cfc2a8"), post=M.timber("Tarred post", "4b3d31", 0.8),
                shutter=M.paint("Shutter green", "66705f", 0.5), straw=M.paint("Dry grass", "b9a878", 0.9), cask=M.boards("Cask staves", hexa="7a6248", rough=0.75))
    o = Works("Infermeria della Marina", mats)
    middle(o)
    court_bay(o)
    court(o)
    garden(o)
    fronts(o)
    made = o.make()
    g = Works("Forecourt", mats, o.group)
    forecourt(g)
    for ob in g.make():
        ob.name = f"Forecourt • {ob.name}"
    trees(o.group)
    # The two bays are drawn on their own middle lines and set down on either side of the middle block.
    for x, side, stairs, name in ((RIGHT, -1, True, "East bay"), (LEFT, 1, False, "West bay")):
        q = Works(name, mats, o.group)
        bay(q, side, stairs)
        for ob in q.make():
            ob.data.transform(Matrix.Translation((x, 0, 0)))
            ob.name = f"{name} • {ob.name}"
            made.append(ob)
    import querini
    querini.lettering("INFERMERIA AUTONOMA R. MARINA", Path.poly([(AX - HALF, YC), (AX + HALF, YC)]), HALF + 0.2, 7.31, 0.60, "wall", o.group, mats, d=0.045, spread=1.0)
    arredi.hospital(o.group, F, RIGHT)
    return o.group, mats, made
