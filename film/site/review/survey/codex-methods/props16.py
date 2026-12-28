"""Run with python3.12 -B film/site/review/survey/codex-methods/props16.py from codex. No scene, mesh or file output."""

import ast, sys, types, textwrap
from pathlib import Path as File
from math import *
import numpy as np
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import nearest_points, unary_union

folder = File.cwd() / "pipeline/vision"
sys.path.insert(0, str(folder))
import canon, survey, moves


def src(name, i, j=None):
    return (
        textwrap.dedent(
            "\n".join((folder / f"{name}.py").read_text().splitlines()[i - 1 : j or i])
        )
        + "\n"
    )


def point(q):
    return Point(q[:2])


def delta(p, g):
    return p.distance(g.boundary) * (-1 if g.contains(p) else 1)


def coords(q):
    return ",".join(f"{v:.3f}" for v in q)


def grid(s, q):
    a, b, z = survey.true(s, (*q, 0)[:3])
    return (*canon.on_grid(s, [(a, b)])[0], z + canon.place(s)["level"])


def site(s, q):
    return canon.on_sheet(s, [q[:2]])[0]


def nearest(d, p):
    return min(d, key=lambda k: d[k].distance(p))


exec(
    src("town", 60, 61)
    + src("town", 687, 694)
    + src("town", 802, 816)
    + src("town", 883, 889)
    + src("town", 1037)
    + src("town", 1117, 1126)
    + src("town", 1382, 1388)
)
exec(src("streets", 53, 68) + src("streets", 143, 146))
exec(src("life", 1353) + src("life", 1086))
exec(src("asbuilt", 52) + src("asbuilt", 69, 71))
M, H, C, Q = "market", "hotel", "cinema", "querini"
foot = {k: canon.outlines()[k] for k in (M, H, C, Q)}
kerb = measured()
print("Canon", canon.version(), canon.place(Q))


def show(label, q, s=None):
    p = point(q)
    s = s or nearest(foot, p)
    k = nearest(kerb, p)
    print(
        label,
        coords(q),
        s,
        f"{delta(p, foot[s]):+.3f}",
        k,
        f"{delta(p, kerb[k]):+.3f}",
        "sheet",
        coords(site(s, q)),
        ("step %+.3f" % delta(p, Polygon(MARKET_PLAN))) if s == M else "",
    )


def row(label, s, q):
    show(label + " " + coords(q), grid(s, q), s)


for k, (name, x, y, turn) in enumerate(CARS):
    show(f"car{k + 1}", (x, y))
for k, (x, y, turn, *_) in enumerate(CYCLES):
    show(f"cycle{k + 1}", (x, y))
    for a in (-0.55, 0.55):
        show(" wheel", (x + a * cos(radians(turn)), y + a * sin(radians(turn))))
for k, (x, y, t) in enumerate(PALMS):
    show(f"palm{k + 1}", (x, y))
for q in (
    (2768.2, -3824.4),
    (2771.9, -3823.3),
    (2776.3, -3822.75),
    (2789.0, -3820.0),
    (2766.8, -3824.9),
    (2766.1, -3847.4),
):
    show("garden", q, M)
line, side, _ = seafront()
spots = []
for k in range(int((line.length - 2) / SPAN) + 1):
    p, q = line.interpolate(1 + k * SPAN), line.interpolate(1.1 + k * SPAN)
    spots.append(
        (p.x + 10 * (q.y - p.y) * side * RAIL, p.y - 10 * (q.x - p.x) * side * RAIL)
    )
k = min(range(len(spots)), key=lambda k: dist(LAMP_1935, spots[k]))
show("lamp" + str(k), (*spots[k], QUAY), C)
print("lamp pick", dist(spots[k], LAMP_1935), point(spots[k]).distance(wharf()[1]))
for s in (M, C, H):
    for i, r in enumerate(LIGHTS[s]):
        q = grid(s, r[:3])
        if s == M:
            v = tuple((np.array(moves.PLACES[s]) @ [*r[:3], 1])[:3])
            print("lighting vs plan", coords(np.subtract(v, q)), dist(q[:2], v[:2]))
            q = v
        show(f"{s}Light{i + 1} " + coords(r[:3]), q, s)
row("projector", C, (-7.59, 29.25, 8.55))
row("screen", C, (-7.94, 7.70, 4.02))
row("mast", M, MAST[:3])
row("staff", H, (42.95, 6.46, 5.75))
exec(src("cinema", 75) + src("cinema", 154, 155))
for a in (0.37, -0.37):
    row("staff", C, (*polar(a, R), 4.85))
for k, x in enumerate((13.6, 16.3, 19.0, 21.7, 24.4, 27.1)):
    row(f"table{k + 1}", H, (x, 6.75 + 0.14 * sin(5 * k)))
    if k % 2 == 0:
        row(f"parasol{k // 2 + 1}", H, (x + 1.35, 6.95 + 0.05 * sin(5 * k)))
for k, (x, y) in enumerate(((11.9, 5.75), (28.9, 5.75), (36.9, 7.2), (43.5, 7.2))):
    row(f"tub{k + 1}", H, (x, y))
    anchor = [(10.15, 4.75), (30.55, 4.75), (35.92, 6.4), (44.42, 6.4)][k]
    print(
        "offset to pier or corner",
        coords(np.subtract(survey.true(H, (x, y, 0)), survey.true(H, (*anchor, 0)))),
    )

exec(src("asbuilt", 36, 39))
exec(src("fronts", 52, 53))
x, y, turn, _, _, steer, lean, stand = CYCLES[0]
V = lambda *p: np.array(p, float)
exec(
    src("life", 1117, 1118)
    + src("life", 1183, 1191)
    .replace("foot", "foot0")
    .replace("v @ u", "(v * u).sum(1)")
    + src("life", 1194, 1205)
)
t = radians(turn)
q = pose(fore)[:, :2] @ np.array([[cos(t), sin(t)], [-sin(t), cos(t)]]) + [x, y]
v = np.array(canon.on_sheet(M, q))
centre = np.array([10.78, STREET(10.78)]) + LINE * np.array([-0.057, -1]) / hypot(
    1, 0.057
)
i = np.linalg.norm(v - centre, axis=1).argmin()
print(
    "cycle centre depth",
    (STREET(site(M, (x, y))[0]) - site(M, (x, y))[1]) / hypot(1, 0.057),
    "column",
    centre,
    "rim pick",
    v[i],
    q[i],
    pose(fore)[i, 2],
    "column clear",
    dist(centre, v[i]) - ROUND,
)
# Same angular samples as the front tyre tube. Bound pitch over a range of longitudinal road grades.
g = np.linspace(0, 2 * pi, 57)[:-1]
rub = pose(
    swing(np.stack([0.56 + 0.333 * np.cos(g), 0 * g, 0.35 + 0.333 * np.sin(g)], 1))
)
for rise in (-0.20, -0.10, 0, 0.10, 0.20):
    d = rub[:, 0:2].copy()
    d[:, 0] = (rub[:, 0] - rise * rub[:, 2]) / hypot(1, rise)
    q = d @ np.array([[cos(t), sin(t)], [-sin(t), cos(t)]]) + [x, y]
    v = np.array(canon.on_sheet(M, q))
    i = np.linalg.norm(v - centre, axis=1).argmin()
    print(
        "tyre sample grade",
        rise,
        "tube centre",
        coords(v[i]),
        "height",
        rub[i, 2],
        "pier distance",
        dist(v[i], centre) - ROUND,
    )
print(
    "gate palm clearance",
    site(M, PALMS[-1]),
    "signed depth beyond walk",
    STREET(site(M, PALMS[-1])[0]) - 1.48 - site(M, PALMS[-1])[1],
)
for name, x, y, turn in CARS:
    t = radians(turn)
    f, b, h = WHEELS[name.split()[0]]
    k = nearest(kerb, Point(x, y))
    wheel = [
        Point(x + i * cos(t) - j * sin(t), y + i * sin(t) + j * cos(t))
        for i in (f, b)
        for j in (-h, h)
    ]
    print("car", x, "wheel clear", coords([delta(p, kerb[k]) for p in wheel]))
exec(
    src("asbuilt", 32)
    + src("asbuilt", 60, 61)
    + src("asbuilt", 98)
    + src("asbuilt", 108, 114)
    + src("asbuilt", 172, 173)
    + src("asbuilt", 191, 197)
)


def gate_xy(q):
    a, b = wider(plan(np.array([q])), False)[0]
    if 12.8 < a < 15 and -2.2 < b < -0.6:
        return a + 0.54, b + 0.11
    if abs(a) < 2.6 and b < -12.5:
        return a - (0.17 if a > 0 else 0), b - 0.54
    return a, b


for q in (
    (1.945, 13.78),
    (1.945, -13.78),
    (-1.945, 13.78),
    (-1.945, -13.78),
    (13.84, 1.445),
    (13.84, -1.445),
    (-13.84, 1.445),
    (-13.84, -1.445),
):
    row("irons", M, gate_xy(q))
# Sample arredi placements without constructing any objects.
Vector = tuple
exec(src("kit", 22, 103) + src("cinema", 416) + src("cinema", 427, 430))
exec(src("hotel", 1214, 1215))
desk_top = desk.buffer(0.035)
desk = types.SimpleNamespace(
    register="register",
    bell="bell",
    inkstand="inkstand",
    blotter="blotter",
    keys="keys",
)
for name in "santelia settee low_table ashtray luminator ponti bilia kentia aspidistra runner bill lariana".split():
    globals()[name] = name


class Room:
    def __init__(self, group, level):
        self.group, self.level = group, level

    def __call__(self, tag, x, y, turn=0, z=0, *a, **kw):
        row(tag, self.group, (x, y, z + self.level))
        if self.group == H and z == 1.081:
            from shapely.ops import transform

            def h(a, b):
                return survey.true(H, (a, b, 0))[:2]

            print("desk edge", delta(Point(h(x, y)), transform(h, desk_top)))


exec(
    src("arredi", 1091, 1124).replace("    import desk", "") + src("arredi", 1398, 1414)
)
hotel(H, 0.24, 5.55, -1.33)
cinema(C, 0.60, CX, CY, [(case(side), CASE_Z + 0.56) for side in (1, -1)])
key = survey.true(H, (28.62, -3.75, 1.56))
for j in range(4):
    z = key[2] + 0.018 + 0.19 * j
    low = survey.true(H, (28.62, -3.75, 1.56 + 0.03 + 0.19 * j))[2]
    high = survey.true(H, (28.62, -3.75, 1.56 + 0.195 + 0.19 * j))[2]
    print("hook", j, "height", z, "opening", low, high, "inset", z - low)
print("rack face", key, "last hook along", key[1] + 0.635)
print(
    "mat runner gap",
    survey.true(C, (CX, 33.57, 0.6))[1]
    - 4.25 / 2
    - survey.true(C, (CX, 31.36, 0.6))[1],
)
print(
    "poster", survey.true(C, (CX, 29.765, 0.6))[1] - survey.true(C, (CX, 29.75, 0.6))[1]
)
# Shop grid roots and café path.
exec(src("querini", 38) + src("querini", 43, 96))
querini = types.SimpleNamespace(OUTLINE=OUTLINE)
exec(src("dress", 78, 87))
for key, x, y, z, seed, wide, back in ast.literal_eval(
    ast.parse(src("dress", 177, 180) + "    pass").body[0].iter
):
    px, py, faces = wall(key, x, y)
    q = (
        px - back * cos(radians(faces)),
        py - back * sin(radians(faces)),
        canon.place(Q)["level"] + z,
    )
    show(f"staff{seed}", q, Q)
    print(
        "raw snap",
        hypot(px - x, py - y),
        "offset",
        back,
        "if moved",
        coords(np.subtract(q[:2], grid(Q, (q[0] - X, q[1] - Y))[:2])),
    )
exec(src("dress", 239, 241))
for q in path:
    show("cafe", q, Q)
home = line.project(Point(corner))
for q in (3.16, 9.95, 11.45, 9.57 + 1.60 * 0.29, 11.80 - 1.50 * 0.29):
    show("lane " + str(q), line.interpolate(home + q).coords[0], Q)
print(
    "path gap min max",
    minmax := (lambda a: (min(a), max(a)))(
        [delta(line.interpolate(d), foot[Q]) for d in np.arange(0, line.length, 0.01)]
    ),
)
for out, start in ((2.45, 0.9), (1.2, 0.5)):

    def here(d, r):
        a, b = line.interpolate(d), line.interpolate(d + 0.05)
        u = hypot(b.x - a.x, b.y - a.y)
        return a.x + r * (b.y - a.y) / u, a.y - r * (b.x - a.x) / u

    show("first table", here(start, out), Q)
    print(
        "row envelope",
        out,
        "wall",
        min(
            delta(Point(here(d, out - 0.36)), foot[Q])
            for d in np.arange(start, line.length - 0.4, 0.01)
        ),
        "kerb max",
        max(
            delta(Point(here(d, out + 0.36)), kerb["lower_shops"])
            for d in np.arange(start, line.length - 0.4, 0.01)
        ),
    )

for tag in [M, H, C, Q]:
    print("site", tag, canon.place(tag))
for key, x, y, z, seed, wide, back in ast.literal_eval(
    ast.parse(src("dress", 177, 180) + "    pass").body[0].iter
):
    curve = LineString(OUTLINE[key] + [OUTLINE[key][0]])
    st = lambda x, y: curve.project(Point(x, y))
    station = st(x, y)
    print(
        "seed",
        seed,
        "station",
        round(station, 3),
        "reference",
        coords(
            {
                "sea": (st(2846.65, -3918.09) - station, station - st(2778.4, -3915.1)),
                "corner": (station - st(2847, -3918.09),),
                "east": (
                    station - st(2852.3, -3894.45),
                    station - st(2858.35, -3872.08),
                ),
                "west": (
                    station - st(2766.55, -3870.9),
                    curve.length - st(2766.55, -3870.9),
                ),
                "terrace": (
                    station - st(2817.9, -3865.27 + (2817.9 - 2775.62) * 3.62 / 59.03),
                    st(2803.2, -3865.27 + (2803.2 - 2775.62) * 3.62 / 59.03)
                    - st(2817.9, -3865.27 + (2817.9 - 2775.62) * 3.62 / 59.03),
                ),
                "island-east": (station,),
                "island-turret": (station - st(2845.55, -3849.78),),
            }[key]
        ),
    )
exec(src("fronts", 61, 66) + src("fronts", 127, 132))
for q in [CYCLES[0], PALMS[-1]]:
    x, y = site(M, q)
    print(
        "pave",
        canon.pavement(*q[:2]),
        "market levels",
        coords([canon.place(M)["level"] + ground(x, y, i) for i in range(3)]),
    )
for y, t in ((-1.95, -1.75), (-5.2, -5.55)):
    for x in (25, 19.9, 14.9):
        d = min(
            hypot(*(np.subtract(grid(H, (x, y))[:2], grid(H, (v, t))[:2])))
            for v in (26.1, 23.6, 21.1, 18.6, 16 if t > -3 else 16.1)
        )
        print("dining", x, y, d)
d = max(
    np.arange(0, line.length, 0.005), key=lambda d: delta(line.interpolate(d), foot[Q])
)
print("max path miss at", d, home, coords(line.interpolate(d).coords[0]))
p = Point(2766.1, -3847.4)
gate = LineString(canon.on_grid(M, [(EAST(y), y) for y in (-1.41, 1.7)]))
print("tree gate closest", gate.distance(p), gate.coords[:])
for k, v in enumerate(LIGHTS[M]):
    q = (np.array(moves.PLACES[M]) @ [*v[:3], 1])[:3]
    dx, dy = np.subtract(site(M, q), STANDS[0])
    print(
        "market light relative tower",
        k + 1,
        coords(
            (
                dx * cos(_t) + dy * sin(_t),
                dy * cos(_t) - dx * sin(_t),
                q[2] - canon.place(M)["level"],
            )
        ),
    )

for j in range(4):
    for i in range(5 if j else 4):
        hook_y = survey.true(H, (28.62, -3.75, 1.56))[1] + 0.075 + 0.14 * i
        hole_y = survey.true(H, (28.62, -3.75 + 0.06 + 0.14 * i, 1.56))[1]
        print("rack", j, i, "edge displacement", round(hook_y - hole_y, 4))
z = lambda h: survey.true(C, (CX, 7.70, h))[2]
print(
    "beam face",
    z(4.02) - (z(2.05) + z(5.99)) / 2,
    "projector from port",
    coords(
        np.subtract(
            survey.true(C, (-7.59, 29.25, 8.55)), survey.true(C, (-7.59, 29.45, 8.63))
        )
    ),
)
print("shop profile")
for key, start, right, seed in [
    ("east", (2858.35, -3872.08), 8.22, 26),
    ("terrace", (2817.9, -3865.27 + (2817.9 - 2775.62) * 3.62 / 59.03), None, 28),
]:
    curve = LineString(OUTLINE[key] + [OUTLINE[key][0]])
    st = lambda x, y: curve.project(Point(x, y))
    r = st(*start)
    if right is None:
        right = (st(2803.2, -3865.27 + (2803.2 - 2775.62) * 3.62 / 59.03) - r) * 0.7
    _, x, y, _, _, _, back = next(
        p
        for p in ast.literal_eval(
            ast.parse(src("dress", 177, 180) + "    pass").body[0].iter
        )
        if p[4] == seed
    )
    px, py, faces = wall(key, x, y)
    at = st(px - back * cos(radians(faces)), py - back * sin(radians(faces)))
    print(
        seed,
        "root",
        at - r,
        "opening",
        right,
        "difference",
        at - r - right,
        "inside by",
        (0.475 if seed == 26 else 0.5) - abs(at - r - right),
    )
print("post-on-board vertical space", z(3.055) - z(2.025) - 0.9 * 1.036)

print(
    "control", delta(Point(1, 1), box(0, 0, 2, 2)), delta(Point(-1, 1), box(0, 0, 2, 2))
)
assert abs(delta(Point(1, 1), box(0, 0, 2, 2)) + 1) < 1e-10
assert abs(delta(Point(-1, 1), box(0, 0, 2, 2)) - 1) < 1e-10
assert dist(site(M, grid(M, (2, 4))), (2, 4)) < 1e-8
