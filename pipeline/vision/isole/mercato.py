"""The small covered market on the shore road at Agia Marina, drawn by Rodolfo Petracco in 1933-34.

Local axes: x along the road, left to right as seen from it, which is east to west; y from the road into the building; z = 0 is the floor
of the court. The front looks north, to the water.

* Martinoli and Perotti (1999, p. 260) give the land taken on 20 January 1934, the start that year, a small flat-roofed U round a court
  open to the street, and canopies in a strong "dynamic line", now lost, like those of the shops at Portolago.
* Their photograph of the 1990s shows the rest: one floor behind a plain parapet at one level, no cornice; the wings rounded at the
  corners; each opening framed by a thick half-round roll; a court raised three steps above the road, the steps returning before the
  wings; timber shopfronts to the full opening, with a row of lights above glazed doors.
* The plan is footprint 4700 of today, the only U in the quarter: 16.6 by 12.4 m, wings of 4.8 m, a court 6.9 m wide and 6.5 m deep.

(inferred) That this footprint is the market. Heights, from a door leaf of 2.2 m. The section of the canopy, copied from the shops of
Via Querini Stampalia at Portolago. The sign, the trades and the goods. It is shown new and washed white, early on
Sunday 7 June 1936, the holiday of the Statute, with the flags of the commune on the wings.
"""

import random
from math import cos, radians, sin

import numpy as np
from mathutils import Matrix
from shapely.geometry import LineString, Polygon, box

import stage
import materials as M
from gonia import begin, end, rooms
from kit import Path, rect

AT, TURN = (2576.35, -1132.85), 188.0
L, A, B, R = -8.30, -3.50, 3.40, 8.30        # the ends of the front and the two sides of the court
BACK, DEEP = 6.50, 12.30
HEAD, TOP, ROAD = 3.00, 4.45, -0.45
ROUND = 0.60
LIFT = 1.55                                  # the court above the study's zero


def bend(x, y, r, a0, a1, n=8):
    """Points round a corner. (x, y) is the centre of the curve."""
    return [(x + r * cos(radians(a0 + (a1 - a0) * k / n)), y + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def outline():
    r = ROUND
    return [*bend(L + r, r, r, 180, 270), *bend(A - r, r, r, -90, 0), (A, BACK), (B, BACK), *bend(B + r, r, r, 180, 270), *bend(R - r, r, r, -90, 0), (R, DEEP), (L, DEEP)]


def along(path, x, y):
    """The distance along the wall of the point nearest to (x, y)."""
    pts = np.array([path.map(s, 0, 0)[:2] for s in np.linspace(0, path.length - 1e-6, 4001)])
    return float(np.linspace(0, path.length, 4001)[np.hypot(*(pts - (x, y)).T).argmin()])


def roll(o, path, s, w, h, r=0.105):
    """The half-round roll round an opening."""
    pts = [path.map(s - w / 2 - 0.02, -0.02, 0.0)]
    for c, a0, a1 in ((s - w / 2 - 0.02 + 0.16, 180, 90), (s + w / 2 + 0.02 - 0.16, 90, 0)):
        pts += [path.map(c + 0.16 * cos(radians(a0 + (a1 - a0) * k / 6)), h + 0.02 - 0.16 + 0.16 * sin(radians(a0 + (a1 - a0) * k / 6)), 0.0) for k in range(7)]
    pts.append(path.map(s + w / 2 + 0.02, -0.02, 0.0))
    o.trims.tube([tuple(p) for p in pts], r, "roll", 20)


def light(o, path, s, w, h, d, mat="green", dado=0.72, leaf=2.28):
    """A fixed light over a boarded dado, with a transom light above."""
    whole = rect(s, 0.02, w, h - 0.02)
    glass = [rect(s, dado + 0.06, w - 0.12, leaf - dado - 0.12), rect(s, leaf + 0.07, w - 0.12, h - leaf - 0.13)]
    low = rect(s, 0.12, w - 0.14, dado - 0.18)
    o.wood.panel(path, whole.difference(glass[0]).difference(glass[1]).difference(low), d + 0.04, d - 0.04, mat, mat, mat, mat)
    n = max(2, round((w - 0.14) / 0.11))
    for k in range(n):
        a = s - w / 2 + 0.07 + (w - 0.14) * k / n
        o.wood.block(path, a + 0.002, a + (w - 0.14) / n - 0.002, 0.12, dado - 0.06, d + 0.012, d - 0.012, mat)
    for q in glass:
        o.panes.panel(path, q, d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")


def shopfront(o, path, s, parts, h=HEAD, d=-0.27):
    """Doors and lights side by side across an opening. parts lists (kind, width) from left to right."""
    total = sum(w for _, w in parts)
    u = s - total / 2
    for kind, w in parts:
        if kind == "door":
            o.door(path, u + w / 2, 0.02, w, h - 0.02, leaf=2.26, leaves=2 if w > 1.05 else 1, d=d, mat="green", rows=1)
        elif kind == "post":
            o.wood.block(path, u, u + w, 0.02, h, d + 0.06, d - 0.06, "green")
        else:
            light(o, path, u + w / 2, w, h, d)
        u += w


def house():
    o = begin("Mercato di Santa Marina")
    o.mats.update(wall=M.plaster("Market white", "f1ede2", rough=0.93, grain=1.0, dust=0.28), roll=M.plaster("Market rolls", "efeadd", rough=0.9, grain=0.7, dust=0.25), cap=M.plaster("Canopy edge", "ece6d8", rough=0.88, grain=0.6, dust=0.35),
                  screed=M.surface("Canopy screed", "sandy_gravel", "cfc6b3", 0.4, 0.4, 0.004), green=M.paint("Market green", "3f5f55", 0.42), court=M.tiles("Court tiles", "b9ae98", "a39782", 0.20, 0.55, "8d8472"),
                  stone=M.stone("Step stone", "b8ab94", "9b8e78"), letter=M.paint("Letter green", "3f5f55", 0.45), milk=M.paint("Unlit globe", "e9e6dc", 0.12), deal=M.boards("Deal", "wood_table_001", "a9845a", 0.6))
    pts = outline()
    path = Path.poly(pts, closed=True)
    find = lambda x, y: along(path, x, y)
    holes = []

    def opening(s, w):
        holes.append(rect(s, 0.0, w, HEAD))
        roll(o, path, s, w, HEAD)
        return s
    # The wings to the street
    for x, flip in ((-5.95, 1), (5.90, -1)):
        shopfront(o, path, opening(find(x, 0), 3.00), [("light", 1.75), ("door", 1.25)][::flip])
    # Their sides on the court: a show-case towards the street, a door towards the back
    for x, flip in ((A, 1), (B, -1)):
        shopfront(o, path, opening(find(x, 3.45), 3.90), [("light", 1.25), ("post", 0.10), ("door", 1.45), ("light", 1.10)][::flip])
    # The back of the court
    shopfront(o, path, opening(find(-0.05, BACK), 5.40), [("door", 1.35), ("post", 0.14), ("light", 0.80), ("light", 0.80), ("door", 1.56), ("light", 0.75)])
    for x, y in ((R, 4.2), (R, 9.2), (L, 4.2), (L, 9.2)):
        s = find(x, y)
        holes.append(rect(s, 2.30, 1.30, 0.75))
        o.window(path, s, 2.30, 1.30, 0.75, 2, 1, d=-0.16, sill="roll", mat="green")
    s = find(0.0, DEEP)
    holes.append(rect(s, 0.0, 1.2, 2.3))
    o.door(path, s, 0.0, 1.2, 2.3, leaf=2.25, leaves=2, d=-0.16, mat="green", glazed=False)
    o.walls.wall(path, 0.42, -1.2, TOP, holes, "wall", "inside", "wall", "cap")
    o.trims.profile(path, [(-0.44, TOP), (0.0, TOP), (0.018, TOP + 0.012), (0.018, TOP + 0.05), (0.0, TOP + 0.062), (-0.44, TOP + 0.062)], "cap")
    # The canopy: one thin line that runs from the end of one wing round the court to the end of the other
    a, b = find(-7.85, 0), find(7.85, 0)
    line = LineString([tuple(path.map(q, 0, 0)[:2]) for q in np.linspace(a, b, 420)])
    shape = line.buffer(-1.0, single_sided=True, join_style=1).union(line.buffer(0.02)).buffer(0)
    shape = shape.buffer(-0.42, join_style=1).buffer(0.42, quad_segs=14).union(line.buffer(0.30, cap_style=2).intersection(shape))
    shape = shape.simplify(0.002)
    o.trims.slab(shape, 3.25, 3.36, "screed", "cap", "cap")
    o.trims.slab(shape.buffer(-0.07), 3.36, 3.385, "screed", "cap", "cap")
    o.trims.slab(shape.buffer(-0.12).difference(shape.buffer(-0.15)), 3.244, 3.2499, "cap", "cap", "dust")
    o.mats["dust"] = M.plaster("Drip shadow", "b9b09f", 0.95)
    # Lamps under it
    for x, y in ((-5.95, -0.55), (5.90, -0.55), (A + 0.52, 3.45), (B - 0.52, 3.45), (-1.7, BACK - 0.52), (1.6, BACK - 0.52)):
        o.globe(x, y, 3.25, 0.16, 0.12)
    from customs import lettering
    lettering(o.trims, path, "MERCATO", find(-0.05, BACK), 3.70 + 900, 900, 0.035, 0.44, "letter", step=2.6)
    for x, words in ((-5.95, "FRUTTA E VERDURA"), (5.90, "SALI E TABACCHI")):
        lettering(o.trims, path, words, find(x, 0), 3.76 + 900, 900, 0.02, 0.235, "letter", step=1.35)
    # Roofs and rooms
    plan = Polygon(pts)
    o.floors.slab(plan.buffer(-0.40, join_style=2), 3.62, 3.80, "screed", under="inside")
    rooms(o, plan.buffer(-0.40, join_style=2), [(0.0, 3.45)], [((A - 0.4, 7.0), (L + 0.4, 7.0)), ((R - 0.4, 7.0), (B + 0.4, 7.0)), ((A - 0.02, BACK + 0.4), (A - 0.02, DEEP - 0.4)), ((B + 0.02, DEEP - 0.4), (B + 0.02, BACK + 0.4))])
    # Court and steps
    floor = Polygon([(A - 0.02, 0.0), (B + 0.02, 0.0), (B + 0.02, BACK + 0.02), (A - 0.02, BACK + 0.02)])
    front = box(L, -0.02, R, 1.0)
    o.plinth.slab(floor.union(box(A - 0.6, -0.9, B + 0.6, 0.7)).difference(plan.buffer(-0.005)), -0.02, 0.0, "court", "stone")
    for k in range(3):
        ring = front.buffer(0.90 + 0.33 * k, join_style=1, quad_segs=8).intersection(box(-20, -9, 20, 1.6))
        z = -0.15 * k
        o.plinth.slab(ring.difference(plan.buffer(-0.02)).difference(floor), ROAD - 0.6, z - 0.045, "stone")
        o.plinth.slab(ring.buffer(0.02, join_style=1).difference(plan.buffer(-0.02)).difference(floor) if k else ring.buffer(0.02).difference(plan.buffer(-0.02)).difference(box(A - 0.6, -0.88, B + 0.6, 0.7)).difference(floor.buffer(-0.01)), z - 0.0449, z, "stone")
    return end(o)


def goods(s):
    """Shops behind the glass, and what stood out on the court."""
    import shops
    group, made = s.group, []

    def shop(kind, x, y, turn, width, depth, **more):
        for q in shops.room(kind, width, depth, 3.40, group, **more):
            q.matrix_world = Matrix.Translation((x, y, LIFT + 0.004)) @ Matrix.Rotation(radians(turn), 4, "Z") @ q.matrix_world
            made.append(q)
    shop("frutta", -5.98, 0.46, 0, 3.66, 2.35, sill=0.80, door=0.88, way=1.25, seed=1)
    shop("tabacchi", 5.95, 0.46, 0, 3.66, 2.35, sill=0.80, door=-0.88, way=1.25, seed=2)
    shop("latteria", A - 0.46, 4.98, 90, 3.60, 3.60, sill=0.80, door=-0.45, way=1.45, seed=3)
    shop("panificio", B + 0.46, 4.98, -90, 3.60, 3.60, sill=0.80, door=0.45, way=1.45, seed=4)
    shop("salsamenteria", -0.05, BACK + 0.46, 0, 6.0, 4.6, sill=0.80, door=-1.98, way=1.4, seed=5)
    mats, r = shops.paints(), random.Random(7)
    st = shops.Store((0, 0, LIFT), (1, 0, 0), (0, 1, 0))
    # Trestles along the back and one side of the court, with crates tipped towards the buyer
    for x0, x1, y, kinds in ((-3.05, -1.35, 1.55, ("orange", "lemon", "orange")), (1.45, 3.0, 1.35, ("lemon", "orange", "lemon"))):
        st.box(x0, x1, y - 0.32, y + 0.32, 0.66, 0.70, "deal")
        for x in (x0 + 0.12, x1 - 0.12):
            for q in (-0.26, 0.26):
                st.box(x - 0.025, x + 0.025, y + q - 0.025, y + q + 0.025, 0.0, 0.66, "deal")
        for k, fruit in enumerate(kinds):
            shops.crate(st, r, x0 + 0.30 + k * 0.53, y, 0.70, fruit)
    for x, y, fruit in ((-2.85, 2.55, "lemon"), (-2.85, 3.05, "orange")):
        shops.crate(st, r, x, y, 0.0, fruit)
        shops.crate(st, r, x + 0.02, y + 0.02, 0.15, fruit)
    for x, y, k in ((2.95, 2.35, 1.0), (2.92, 2.90, 0.9), (2.55, 5.95, 1.05)):
        st.turned(x, y, 0.0, shops.SACK, "sack", k, 22)
        st.turned(x, y, 0.0, shops.FILL, "bean", k, 22)
    st.turned(-2.95, 5.85, 0.0, shops.CHURN, "tin", 1.05, 26)
    st.turned(-2.55, 6.02, 0.0, shops.CHURN, "tin", 0.95, 26)
    made.append(st.make("Market • goods on the court", mats, group))
    return made


def scene(view=None):
    from village import castle, green, settle_in, village
    s = stage.Stage(AT, TURN, title="Mercato")
    eye = (3.6, -14.6)
    s.face(eye, (-0.9, 4.0), 40)
    s.level(box(-70, -17.5, 40, -1.0), LIFT + ROAD, 2.0, "trod", rough=0.01)
    s.level(box(L - 1.0, -1.6, R + 1.0, DEEP + 0.8), LIFT + ROAD - 0.02, 1.2, "built")
    s.level(box(-24, -1.0, L - 0.6, 3.0), LIFT + ROAD + 0.1, 2.0, "trod")
    s.level(box(-34, 3.0, L - 0.6, 17.0), LIFT + ROAD + 0.30, 3.0, "trod")      # the lane before the houses beside it, so that none stands in a bank
    homes = village(s, eye, 700, 1.0, avoid=box(L - 0.8, -40, R + 0.8, DEEP + 0.6).union(box(-60, -30, 60, -0.8)), dry=LIFT + ROAD + 0.1, town=0.9, close=120)
    s.land(eye, mat=stage.ground(painted=0.4))
    s.sea()
    s.put(house()[0], z=LIFT)
    goods(s)
    settle_in(s, homes, 120)
    castle(s)
    green(s)
    import life

    def link(objects):
        for o in objects:
            if not o.users_collection:
                s.group.objects.link(o)
        return objects
    # Flags for the opening, on short staffs at the ends of the wings, and a barrow in the road
    for x, seed in ((-7.35, 51), (5.9, 52)):
        s.put(link(life.flag("kingdom", 1.50, 1.00, 0.55, seed, 2.7, 0)), x, 0.62, LIFT + TOP - 0.2)
    s.put(link(life.handcart()), -5.0, -3.9, LIFT + ROAD, turn=14)
    s.put(link(life.bicycle(False, "1b1c1d", 31.0, 0.0, "rear")), 5.5, -2.15, LIFT + ROAD, turn=183)
    return s, dict(main=dict(at=(*eye, LIFT + ROAD + 1.62), to=(eye[0] - 4.1, eye[1] + 16.0, LIFT + 3.75), lens=30, day="1936-06-07", hour=6.75, fstop=9))

