"""Portolago dressed for 21 April 1938: flags on their staffs, awnings down, tables out.

The day is the one on which the hotel opened, a public holiday in Italy, when public offices flew the flag by order.

Recorded for the building itself
* Hotel: a small tricolour on a leaning staff at the left end of the tower's balcony (postcard "La piazza", about 1937-39).
* Town hall: a tricolour on the round tower's staff (the same postcard and a second one of the square).
* Customs house: Bernabiti's sheet draws a flag on the staff. Barracks: the signal mast is in later photographs.
* Perfumer's shop: a small flag on a short staff beside the door (photograph in the Kafentzis collection, The Leros Way).
* Corner house: a crowd of cafe tables and bent chairs along two walls (postcard "Una via", about 1936).
Recorded for one like it: the flag on school, hospital and navy buildings (the headquarters at Lepida, 1933).
In keeping with the date, and inferred: the sizes of the cloths, the flags on shops and at balconies, the hotel's tables, parasols and tubs.

The law of the day (royal decree 2072 of 1923 and act 2264 of 1925) put a crown over the shield for the state and the armed
forces and left it off for towns and private houses. No party flag or emblem is used.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin

import bpy
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point

import life
import querini

# Shots set after 1939. Italian holiday cloth has no place in them.
LATER = "lago-26 lago-27 lago-28 lago-29 lago-30 lago-31 lago-32 lago-33 lago-34 lago-35 lago-36 lago-36b lago-37 lago-38 lago-39 lago-39b lago-40 lago-41 lago-42"
WIND = -14.0        # where a cloth streams on the grid, in degrees from east: a light north-westerly, as in the film


def parasol(colour="ddd0ae", band="8a5a3c", r=1.20, high=2.42, seed=1):
    """A cafe umbrella of canvas with eight ribs, on a painted pole and a cast foot."""
    k = life.Kit()
    cloth, edge = life.canvas("Parasol " + colour, colour), life.canvas("Parasol band " + band, band)
    pole, foot = life.pick("Parasol pole", lambda f: life.M.paint(f, "e4dcc6", 0.4)), life.iron("Parasol foot", "3a3b38", 0.3)
    n, m = 64, 14
    rows = []
    for j in range(m + 1):
        t = j / m
        row = []
        for i in range(n):
            a = 2 * pi * i / n
            rib = abs(cos(4 * a)) ** 0.7
            row.append((r * t * cos(a), r * t * sin(a), high - 0.44 * t ** 1.45 - 0.05 * sin(pi * t) * (1 - rib)))
        rows.append(row)
    k.grid(rows[:-2], cloth, True)
    k.grid(rows[-3:], edge, True)
    k.grid([[(x, y, z - 0.13 * s - 0.022 * s * abs(sin(16 * atan2(y, x)))) for x, y, z in rows[-1]] for s in (0, 0.5, 1)], cloth, True)
    k.tube([(0, 0, 0.05), (0, 0, high + 0.10)], 0.019, pole, 12)
    k.turned([(0, 0), (0.24, 0), (0.25, 0.03), (0.10, 0.07), (0.035, 0.12), (0.032, 0.36), (0, 0.36)], foot, n=36)
    for i in range(8):
        a = 2 * pi * i / 8
        k.tube([(0.03 * cos(a), 0.03 * sin(a), high - 0.03), (r * 0.98 * cos(a), r * 0.98 * sin(a), high - 0.455)], 0.0045, foot, 6)
        k.tube([(0.03 * cos(a), 0.03 * sin(a), high - 0.62), (r * 0.52 * cos(a), r * 0.52 * sin(a), high - 0.195)], 0.004, foot, 6)
    return [k.object("Dress • Parasol", 40)]


def tub(seed=1, wide=0.58, high=0.50):
    """A square tub of cast cement with a clipped bay in it."""
    k = life.Kit()
    grey = life.cement("Tub cement", "b9ae9a")
    w = wide / 2
    k.box(-w, w, -w, w, 0.03, high, grey, 0.012)
    k.box(-w - 0.025, w + 0.025, -w - 0.025, w + 0.025, high - 0.07, high, grey, 0.010)
    k.box(-w + 0.04, w - 0.04, -w + 0.04, w - 0.04, 0.0, 0.03, grey)
    bush = life.hedge(wide * 0.98, 0.78, wide * 0.98, seed, 0.034)
    for o in bush:
        o.matrix_world = Matrix.Translation((-wide * 0.49, 0, high - 0.10)) @ o.matrix_world
    return [k.object("Dress • Tub", 30), *bush]


def wall(key, x, y):
    """The nearest point of a shop block's wall to a place on the grid, and the way the wall faces, in degrees."""
    line, p, best = querini.OUTLINE[key], Point(x, y), None
    for a, b in zip(line, line[1:] + line[:1]):
        q = LineString([a, b])
        d = q.distance(p)
        if q.length > 0.01 and (best is None or d < best[0]):
            near = q.interpolate(q.project(p))
            best = d, near.x, near.y, degrees(atan2(-(b[0] - a[0]), b[1] - a[1]))
    return best[1:]


def dress(sites, top, put, scene):
    """Hang and set out everything. put is town.py's own; top gives the height of the paving on the grid."""
    group = bpy.data.collections.new("Dressed")
    group["not"] = LATER
    scene.collection.children.link(group)
    stock = bpy.data.collections.new("Dress stock")          # the first copy of everything: never linked to the scene

    def held(objects):
        for o in objects:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            stock.objects.link(o)
        return objects

    cloth = {}

    def flag(kind, wide, high, wind, pole, lean, seed):
        key = kind, wide, high, wind, pole, lean, seed
        if key not in cloth:
            cloth[key] = held(life.flag(kind, wide, high, wind, seed, pole, lean))
        return cloth[key]

    def spot(site, x, y, z):
        return Matrix(sites[site]["matrix"]) @ Vector((x, y, z))

    def mast(site, x, y, foot, head, kind="state", wide=2.10, seed=3, wind=0.42):
        """Hoist a flag close up on a staff that the building already has."""
        if site in sites:
            p = spot(site, x, y, foot)
            put(flag(kind, wide, wide / 1.5, wind, head - foot, 0, seed), group, *p, radians(WIND))

    def staff(site, x, y, z, faces, kind="state", wide=1.35, seed=5, wind=0.16, lean=50, pole=2.1):
        """A short staff leaning out from a wall. faces is the way the wall looks, in the site's own degrees."""
        if site in sites:
            m = Matrix(sites[site]["matrix"])
            u = m.to_3x3() @ Vector((cos(radians(faces)), sin(radians(faces)), 0))
            put(flag(kind, wide, wide / 1.5, wind, pole, lean, seed), group, *spot(site, x, y, z), atan2(u.y, u.x) + pi / 2)

    # Staffs that stand on the buildings already -----------------------------------------------------------------
    if "townhall" in sites:
        import townhall
        p = townhall.DRUM.map(townhall.drum(-45), 0.0, 0.19)
        mast("townhall", p.x, p.y, 12.9, 16.27, "kingdom", 1.80, 3)
    mast("school", 50.4, 11.45, 11.9, 15.36, "state", 1.95, 4)
    if "customs" in sites:
        import customs
        mast("customs", *customs.uv(0, 0.20), 10.1, 12.98, "state", 1.65, 6)
    from regina import DEEP
    mast("regina", 0.0, DEEP - 0.34, 9.7, 13.28, "state", 2.10, 7)
    mast("barracks", 7.54 + 0.15, -5.10, 9.6, 13.58, "state", 2.40, 8)
    mast("club", -10.15, -6.07, 13.3, 17.18, "state", 1.95, 9)

    # Short staffs on walls ------------------------------------------------------------------------------------------
    import hotel
    # The tower's two balconies: the one towards the sea has the flag on the postcard, at its left end as you face it.
    staff("hotel", 42.95, hotel.S + 0.06, 5.75, 90, "kingdom", 1.35, 11, lean=46)
    staff("hotel", hotel.W + 0.06, 4.95, 5.75, 0, "kingdom", 1.35, 12, lean=46)

    # Shops and houses round Via Querini -------------------------------------------------------------------------
    if "querini" in sites:
        base = 1.80
        for key, x, y, z, seed, wide in (("sea", 2842.0, -3926.2, 5.35, 21, 1.20), ("sea", 2815.5, -3935.2, 5.05, 22, 1.20), ("sea", 2779.4, -3916.2, 3.25, 23, 1.05), ("corner", 2848.35, -3909.0, 3.70, 24, 1.05),
                                         ("east", 2855.95, -3876.9, 5.05, 25, 1.20), ("east", 2857.5, -3863.0, 4.95, 26, 1.20), ("west", 2771.0, -3883.4, 3.35, 27, 1.05), ("terrace", 2807.5, -3861.1, 4.95, 28, 1.05),
                                         ("island-east", 2813.9, -3849.1, 4.90, 29, 1.20), ("island-turret", 2848.0, -3841.6, 4.90, 30, 1.20)):
            px, py, faces = wall(key, x, y)
            put(flag("kingdom", wide, wide / 1.5, 0.14 + 0.03 * (seed % 3), 1.85, 50, seed), group, px, py, base + z, radians(faces + 90))
        cafe(top, group, put, held)
    if "hotel" in sites:
        terrace(sites["hotel"], top, group, put, held)
    print("DRESSED", len(group.objects), "pieces", flush=True)


def cafe(top, group, put, held):
    """The tables of the postcard: two loose rows along the end of the seafront block and the corner house."""
    path = [(2842.9, -3926.0), (2844.5, -3923.3), (2845.6, -3920.8), (2846.6, -3917.2), (2847.6, -3912.3), (2848.6, -3907.5), (2849.4, -3903.6)]
    line = LineString(path)
    tones = ("7a5a3a", "4d5a4a", "8c7656")
    made = [held(life.cafe_table(n, tones[k % 3], 40 + k, k % 4 == 1)) for k, n in enumerate((4, 3, 4, 2, 3, 4))]
    k = 0
    for row, (out, start, gap) in enumerate(((1.25, 0.7, 1.95), (2.95, 1.6, 2.05))):
        s = start
        while s < line.length - 0.5:
            a, b = line.interpolate(s), line.interpolate(s + 0.05)
            u = hypot(b.x - a.x, b.y - a.y)
            nx, ny = (b.y - a.y) / u, -(b.x - a.x) / u
            jig = 0.16 * sin(3.7 * k + row)
            x, y = a.x + nx * (out + jig), a.y + ny * (out + jig)
            put(made[k % len(made)], group, x, y, top(x, y), 1.9 * k)
            k += 1
            s += gap + 0.18 * sin(2.3 * k)


def terrace(site, top, group, put, held):
    """The hotel's tables on the pavement towards the sea, three parasols, and bays in tubs at the foot of the piers."""
    m = Matrix(site["matrix"])
    turn = atan2(m[1][0], m[0][0])
    made = [held(life.cafe_table(n, "6f7f6a", 70 + k, k == 1)) for k, n in enumerate((3, 4, 3, 2))]
    shade = [held(parasol(seed=k)) for k in range(1)]
    green = [held(tub(k)) for k in (1, 2)]
    for k, x in enumerate((13.6, 16.3, 19.0, 21.7, 24.4, 27.1)):
        p = m @ Vector((x, 6.75 + 0.14 * sin(5 * k), 0))
        put(made[k % 4], group, p.x, p.y, top(p.x, p.y), 2.1 * k)
        if k % 2 == 0:
            q = m @ Vector((x + 0.10, 6.75 + 0.14 * sin(5 * k) + 0.02, 0))
            put(shade[0], group, q.x, q.y, top(q.x, q.y) + 0.0, 0.35 * k)
    for k, (x, y) in enumerate(((11.9, 5.75), (28.9, 5.75), (36.9, 7.2), (43.5, 7.2))):
        p = m @ Vector((x, y, 0))
        put(green[k % 2], group, p.x, p.y, top(p.x, p.y), turn)
