"""Portolago dressed for 21 April 1938: flags on their staffs, awnings down, tables out.

The day is the one on which the hotel opened, a public holiday in Italy, when public offices flew the flag by order.

Recorded for the building itself
* Hotel: a small tricolour on a leaning staff at the left end of the tower's balcony (postcard "La piazza", about 1937-39).
* Town hall: a tricolour on the round tower's staff (the same postcard and a second one of the square).
* Customs house: Bernabiti's sheet draws a flag on the staff. Barracks: the flag on the roof is in a photograph of a parade, about 1935.
* Hospital: a white flag with a red cross on the mast over the middle block (photograph of 1936, The Leros Way).
* Perfumer's shop: a small flag on a short staff beside the door (photograph in the Kafentzis collection, The Leros Way).
* Corner house: a crowd of cafe tables and bent chairs along two walls (postcard "Una via", about 1936).
Recorded for one like it: the flag on school, hospital and navy buildings (the headquarters at Lepida, 1933).
In keeping with the date, and inferred: the sizes of the cloths, the flags on shops, on the theatre and at the balconies of homes, the hotel's
tables, parasols and tubs. The market has one on its tower and nowhere else, as in a photograph in AIAL's booklet of 2023. The church has none.

The law of the day (royal decree 2072 of 1923 and act 2264 of 1925) put a crown over the shield for the state and the armed
forces and left it off for towns and private houses. No party flag or emblem is used.
"""

import json
from math import atan2, cos, degrees, hypot, pi, radians, sin

import bpy
from mathutils import Matrix, Vector
from shapely.geometry import LineString, MultiPoint, Point, Polygon

import life
import querini
import survey

# Shots set after 1939. Italian holiday cloth has no place in them.
# Nor has it before 1923, in the film's view over the marsh.
LATER = "marsh lago-02 lago-26 lago-27 lago-28 lago-29 lago-30 lago-31 lago-32 lago-33 lago-34 lago-35 lago-36 lago-36b lago-37 lago-38 lago-39 lago-39b lago-40 lago-41 lago-42"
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

    flying = []

    def flag(kind, wide, wind, pole, lean, seed, x, y, z, turn, skin=0.0):
        """Hang a flag, and note it down: in a moving shot alive/flags.py takes the still cloth away and flies one in its place."""
        made = held(life.flag(kind, wide, wide / 1.5, wind, seed, pole, lean, skin))
        for o in made[1:]:
            o["flies"] = len(flying)
        flying.append(dict(kind=kind, wide=wide, high=wide / 1.5, wind=wind, pole=pole, lean=lean, seed=seed, at=[x, y, z], turn=turn, skin=skin))
        put(made, group, x, y, z, turn)

    def spot(site, x, y, z):
        """A point on a building's sheet, on the grid. The survey has moved the hotel and the cinema, so it goes through that first."""
        return Matrix(sites[site]["matrix"]) @ Vector(survey.true(site, (x, y, z)))

    def mast(site, x, y, foot, head, skin, kind="state", wide=2.10, seed=3, wind=0.42):
        """Hoist a flag close up on a staff that the building already has. skin is that staff's radius where the flag is."""
        if site in sites:
            p = spot(site, x, y, foot)
            flag(kind, wide, wind, spot(site, x, y, head).z - p.z, 0, seed, *p, radians(WIND), skin)

    def staff(site, x, y, z, faces, kind="state", wide=1.35, seed=5, wind=0.16, lean=50, pole=2.1):
        """A short staff leaning out from a wall. faces is the way the wall looks, in the site's own degrees."""
        if site in sites:
            m = Matrix(sites[site]["matrix"])
            u = m.to_3x3() @ Vector((cos(radians(faces)), sin(radians(faces)), 0))
            flag(kind, wide, wind, pole, lean, seed, *spot(site, x, y, z), atan2(u.y, u.x) + pi / 2)

    # Staffs that stand on the buildings already -----------------------------------------------------------------
    if "townhall" in sites:
        import townhall
        p = townhall.DRUM.map(townhall.drum(townhall.STAFF), 0.0, -0.10)
        mast("townhall", p.x, p.y, townhall.TOWER + 0.10, townhall.TOWER + 2.80, 0.034, "kingdom", 1.80, 3)
    mast("school", 50.30, 15.17, 12.4, 15.15, 0.030, "state", 1.95, 4)
    if "customs" in sites:
        import customs
        mast("customs", *customs.uv(*customs.STAFF), 10.5, 13.8, 0.04, "state", 1.65, 6)
    from regina import MASTS
    mast("regina", *MASTS["right"][:2], 12.4, MASTS["right"][2], 0.050, "state", 1.80, 7)
    from barracks import ROOF_STAFF
    mast("barracks", *ROOF_STAFF, 0.036, "state", 3.40, 8)
    mast("club", -10.15, -6.07, 13.3, 17.18, 0.040, "state", 1.95, 9)
    if "hospital" in sites:
        import hospital
        mast("hospital", *hospital.MAST, 0.038, "redcross", 3.0, 10, 0.5)

    # The market flew a small flag from the staff on the west wall of its tower (asbuilt.py). In the print of about 1940 it hangs a metre below the head.
    import asbuilt
    import moves
    x, y, shoe, _, head = asbuilt.MAST
    p = Matrix(moves.MARKET) @ Vector((x, y, shoe))
    flag("kingdom", 0.95, 0.42, head - 1.05 - shoe, 0, 13, *p, radians(WIND), 0.032)

    # Short staffs on walls ------------------------------------------------------------------------------------------
    import hotel
    # The tower's balcony towards the sea has the flag on the postcard, at its left end as you face it.
    staff("hotel", 42.95, hotel.S + 0.06, 5.75, 90, "kingdom", 1.35, 11, lean=46)

    # The theatre: a pair on the drum, either side of the tall stone panel over the canopy.
    if "cinema" in sites:
        import cinema
        for a, seed in ((0.37, 12), (-0.37, 13)):
            x, y = cinema.polar(a, cinema.R)
            staff("cinema", x, y, 4.85, 90 - degrees(a), "kingdom", 1.35, seed, 0.14 + 0.01 * (seed % 3))
    staff("airmen", 9.25, -0.77, 5.95, 270, "state", 1.50, 14, 0.18)
    # Homes. The day was also the holiday of labour, so the workers' balconies have theirs too.
    for site, x, y, z, seed, wide in (("villa-03", 8.9, 0.03, 0.77, 41, 1.05), ("palazzina-05", 12.2, -0.49, 3.95, 42, 1.20), ("palazzina-06", 4.7, 0.04, 3.95, 43, 1.20), ("palazzina-08", 4.7, 0.04, 3.95, 44, 1.20),
                                      ("workers-11", 4.2, -0.06, 5.05, 45, 1.05), ("workers-13", 18.4, -0.06, 5.05, 46, 1.05)):
        staff(site, x, y, z, 270, "kingdom", wide, seed, 0.13 + 0.03 * (seed % 3), lean=48, pole=1.85)

    # Shops and houses round Via Querini -------------------------------------------------------------------------
    if "querini" in sites:
        # On plain wall, clear of windows, over the balconies: each socket was tried on the model as built. The last figure is how far the plaster lies behind the outline there.
        base = querini.SITES["querini"]["level"]
        for key, x, y, z, seed, wide, back in (("sea", 2841.16, -3930.47, 5.90, 21, 1.20, 0.0), ("sea-west", 2799.42, -3933.14, 6.60, 22, 1.20, 0.0), ("north-west", 2779.81, -3913.16, 5.90, 23, 1.05, 0.0),
                                               ("corner", 2850.40, -3910.04, 5.60, 24, 1.05, -0.03), ("east", 2858.80, -3877.33, 5.60, 25, 1.20, 0.0), ("east", 2857.73, -3864.27, 5.60, 26, 1.20, 0.0),
                                               ("west", 2771.11, -3884.39, 5.80, 27, 1.05, 0.0), ("terrace-3", 2812.60, -3863.24, 5.60, 28, 1.05, 0.0),
                                               ("island-east", 2815.52, -3852.20, 5.80, 29, 1.20, 0.0), ("island-turret", 2849.32, -3846.15, 5.80, 30, 1.20, 0.0)):
            px, py, faces = wall(key, x, y)
            px, py = px - back * cos(radians(faces)), py - back * sin(radians(faces))
            flag("kingdom", wide, 0.14 + 0.03 * (seed % 3), 1.85, 50, seed, px, py, base + z, radians(faces + 90))
        cafe(top, group, put, held)
        morning(top, group)
    if "hotel" in sites:
        terrace(sites["hotel"], top, group, put, held)
    if "townhall" in sites:
        # A lady's bicycle against the wall of the portico, between the letter box and the first window.
        m = sites["townhall"]["matrix"]
        put(held(life.bicycle(True, "39463c", -28, 9, None)), group, *spot("townhall", 35.888, 39.45, 0.154), atan2(m[1][0], m[0][0]) - pi / 2)
    scene["flags"] = json.dumps(flying)
    print("DRESSED", len(group.objects), "pieces,", len(flying), "flags", flush=True)


class Tables:
    """Sets a table with its chairs down only where every foot has pavement under it, no kerb and no step, and nobody else is in the way."""

    def __init__(self, top, group, put, clear=()):
        self.top, self.group, self.put, self.taken, self.set = top, group, put, list(clear), 0
        self.known = {}

    def shape(self, made):
        """The points in which a set touches the ground, and all the room it takes."""
        k = made[0].name
        if k not in self.known:
            v = [o.matrix_world @ w.co for o in made for w in o.data.vertices]
            low = MultiPoint([(p.x, p.y) for p in v if p.z < 0.03])
            ring = [q for g in getattr(low.buffer(0.03).simplify(0.01), "geoms", [low.buffer(0.03).simplify(0.01)]) for q in g.exterior.coords]
            self.known[k] = ring, list(MultiPoint([(p.x, p.y) for p in v]).convex_hull.exterior.coords)
        return self.known[k]

    def fits(self, made, x, y, turn):
        c, s = cos(turn), sin(turn)
        go = lambda P: [(x + c * a - s * b, y + s * a + c * b) for a, b in P]
        feet, room = self.shape(made)
        whole = Polygon(go(room))
        if any(whole.intersects(q) for q in self.taken):
            return None
        z = self.top(x, y)
        return whole if all(abs(self.top(*q) - z) < 0.012 for q in go(feet)) else None

    def try_(self, made, x, y, turn, moves=((0, 0),)):
        """Turn it, then shift it, until it fits. True if it stands."""
        for dx, dy in moves:
            for k in range(12):
                a = turn + k * pi / 6
                whole = self.fits(made, x + dx, y + dy, a)
                if whole:
                    self.put(made, self.group, x + dx, y + dy, self.top(x + dx, y + dy), a)
                    self.taken.append(whole.buffer(0.10))
                    self.set += 1
                    return True
        return False


def cafe(top, group, put, held):
    """The tables of the postcard: two loose rows along the end of the seafront block and the corner house, a way left free along the wall."""
    corner, end = querini.OUTLINE["corner"][1:3]
    curve = [q for q in querini.SEA_FRONT if q[0] > 2842.5]                                                                     # the last eleven metres of the bend
    line = LineString([*curve, *([corner] if hypot(curve[-1][0] - corner[0], curve[-1][1] - corner[1]) > 0.02 else []), end])
    tones = ("7a5a3a", "4d5a4a", "8c7656")
    made = [held(life.cafe_table(n, tones[k % 3], 40 + k, k % 4 == 1)) for k, n in enumerate((4, 3, 4, 2, 3, 2, 3, 2))]
    # Free: a way along the wall, and the last steps to the house door and the café's two doors (querini.corner)
    home, doors = line.project(Point(corner)), []
    for q in (3.50, 10.35, 11.60):
        a, b = line.interpolate(home + q), line.interpolate(home + q + 0.05)
        u = hypot(b.x - a.x, b.y - a.y)
        doors.append(LineString([(a.x, a.y), (a.x + 1.9 * (b.y - a.y) / u, a.y - 1.9 * (b.x - a.x) / u)]).buffer(0.45, cap_style=2))
    tables = Tables(top, group, put, [line.buffer(0.30), *doors])
    k = 0
    for row, (out, start, gap) in enumerate(((2.45, 0.9, 1.75), (1.20, 0.5, 1.75))):       # the row by the kerb first, as it has the least choice
        s = start
        while s < line.length - 0.4:
            a, b = line.interpolate(s), line.interpolate(s + 0.05)
            u = hypot(b.x - a.x, b.y - a.y)
            nx, ny = (b.y - a.y) / u, -(b.x - a.x) / u
            jig = out + 0.12 * sin(3.7 * k + row)
            for n in range(len(made)):                                                       # another set if this one has no room here
                if tables.try_(made[(k + n) % len(made)], a.x + nx * jig, a.y + ny * jig, 1.9 * k, [(nx * d, ny * d) for d in (0.0, -0.12, 0.12, -0.24, 0.24)]):
                    k += 1
                    s += gap - 0.25 + 0.18 * sin(2.3 * k)
                    break
            s += 0.25
    print("CAFE", tables.set, "tables on level pavement", flush=True)


def morning(top, group):
    """The shops of Via Querini that stand open put some of their stock before the door (see shops.outside)."""
    import shops
    for o in [o for o in bpy.data.objects if o.get("trade")]:
        m = o.matrix_world @ Matrix.Translation((o.get("mid", 0.0), 0, 0))   # the middle of the front, which need not be the middle of the room
        near = lambda x, y: top(*(m @ Vector((x, y, 0))).xy) - m.translation.z
        made = shops.outside(o["trade"], o["front"], o["door"], o["leaf"], o["wall"], near, int(o.name.split(" • ")[1].split()[-1]))
        if made:
            for c in list(made.users_collection):
                c.objects.unlink(made)
            group.objects.link(made)
            made.matrix_world = m


def terrace(site, top, group, put, held):
    """The hotel's tables on the pavement towards the sea, three parasols, each standing between two of them, and bays in tubs at the foot of the piers."""
    m = Matrix(site["matrix"])
    turn = atan2(m[1][0], m[0][0])
    made = [held(life.cafe_table(n, "6f7f6a", 70 + k, k == 1)) for k, n in enumerate((3, 4, 3, 2))]
    shade = [held(parasol(seed=k)) for k in range(1)]
    green = [held(tub(k)) for k in (1, 2)]
    tables, back = Tables(top, group, put), (m.to_3x3() @ Vector((0, 1, 0))).xy
    for k, x in enumerate((13.6, 16.3, 19.0, 21.7, 24.4, 27.1)):
        p = m @ Vector(survey.true("hotel", (x, 6.75 + 0.14 * sin(5 * k), 0)))
        if not any(tables.try_(made[(k + n) % 4], p.x, p.y, 2.1 * k, [(back.x * d, back.y * d) for d in (0.0, -0.15, 0.15, -0.3, 0.3)]) for n in range(4)):
            print("NO ROOM for the hotel's table", k, flush=True)
        if k % 2 == 0:
            q = m @ Vector(survey.true("hotel", (x + 1.35, 6.95 + 0.05 * sin(5 * k), 0)))
            put(shade[0], group, q.x, q.y, top(q.x, q.y) + 0.0, 0.35 * k)
    for k, (x, y) in enumerate(((11.9, 5.75), (28.9, 5.75), (36.9, 7.2), (43.5, 7.2))):
        p = m @ Vector(survey.true("hotel", (x, y, 0)))
        put(green[k % 2], group, p.x, p.y, top(p.x, p.y), turn)
