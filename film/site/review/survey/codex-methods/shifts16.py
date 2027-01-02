"""Read-only check of the positions, from work or project root. No Blender."""

import ast
import math
import pathlib
import subprocess
import sys
import tomllib
from math import cos, sin, radians, hypot, degrees, atan2
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import nearest_points, unary_union
from types import SimpleNamespace as NS

src = pathlib.Path.cwd() / "pipeline" / "vision"
sys.path.insert(0, str(src))
import canon, streets, moves, survey, lago


def raw(f, rev=""):
    if rev:
        return subprocess.check_output(
            ["git", "-C", str(src), "show", rev + ":pipeline/vision/" + f], text=True
        )
    return (src / f).read_text()


def run(c, **inputs):
    d = {**globals(), **inputs}
    exec(c, d)
    return NS(**{k: v for k, v in d.items() if not k.startswith("__")})


def hist(r):
    x = raw("survey.py", r)
    s = run(x[: x.index("def refit")].split("def eye(")[0])
    if r == "cd71560":
        p = {
            k: dict(grid=g, turn=t, level=z, sheet=(0, 0))
            for k, g, t, z in [
                ("hotel", (2748, -3896), 191.8, 1.75),
                ("cinema", (2748, -3896), 191.8, 1.90),
                ("market", (2733.4265, -3842.8369), 10.54, 2.1163),
                ("querini", (2815, -3895), 0, 1.8),
            ]
        }
    else:
        p = tomllib.loads(raw("canon/places.toml", r))
    q = raw("querini.py", r)
    n = run(q[q.index("def bend(") : q.index("SITES = ")])
    return NS(p=p, s=s, q=n)


def frame(v, q):
    g, t, b = v["grid"], radians(v["turn"]), v["sheet"]
    x, y = q[0] - b[0], q[1] - b[1]
    return (
        g[0] + cos(t) * x - sin(t) * y,
        g[1] + sin(t) * x + cos(t) * y,
        v["level"] + (q[2] if len(q) > 2 else 0),
    )


def world(h, k, q):
    return frame(h.p[k], h.s.true(k, q))


def rnd(p, n=3):
    return tuple(round(k, n) for k in p)


def delta(v, u):
    return rnd((*[b - a for a, b in zip(u, v)], math.dist(u[:2], v[:2])))


def dist(h, p):
    return h.boundary.distance(p) * (-1 if h.contains(p) else 1)


def near(h, p):
    return rnd(nearest_points(p, h.boundary)[1].coords[0])


cycles_rc = raw("town.py")
cyc = run(
    cycles_rc[cycles_rc.index("MARKET_FOOT = ") : cycles_rc.index("def market():")]
    + cycles_rc[cycles_rc.index("CARS = [") : cycles_rc.index("def furnish(")]
)
foot = Polygon(cyc.MARKET_PLAN)
f = canon.outlines()
b = streets.measured()
assert (
    dist(box(0, 0, 2, 2), Point(0.2, 1)) == -0.2
    and dist(box(0, 0, 2, 2), Point(-1, 1)) == 1
)
assert frame(dict(grid=(0, 0), sheet=(0, 0), turn=90, level=0), (3, 4))[:2] == (
    -4,
    3.0000000000000004,
)
names = ["cd71560", "dc8c446", "a8e4b61", "ad6b1e9", ""]
past, early, mid, before, now = [hist(i) for i in names]


def shop(h, key):
    return Polygon(
        [frame(h.p["querini"], (x - 2815, y + 3895))[:2] for x, y in h.q.OUTLINE[key]]
    ).buffer(0)


def sq(h):
    return unary_union([shop(h, k) for k in h.q.OUTLINE])


prior, after = sq(past), sq(now)
K = ("hotel", "cinema", "market", "querini")
for k in K:
    assert rnd(frame(now.p[k], (1, 2))[:2], 6) == rnd(canon.on_grid(k, [(1, 2)])[0], 6)


def world_report():
    for k, p in [
        ("hotel", (44.42, 6.40, 14.23)),
        ("hotel", (35.92, 6.4, 0)),
        ("hotel", (10.15, 4.94, 0)),
        ("hotel", (43.2, -21.60, 0)),
        ("cinema", (-7.94, 32.0, 0)),
        ("cinema", (-7.94, 40.04, 0)),
        ("cinema", (-15.98, -4.89, 0)),
        ("cinema", (0.10, 4.94, 0)),
    ]:
        last = world(now, k, p)
        print(
            k,
            p,
            "now",
            rnd(last),
            "old",
            rnd(world(past, k, p)),
            "d_old",
            delta(last, world(past, k, p)),
            "d_mid",
            delta(last, world(before, k, p)),
        )
    for k in ("N_SHOP", "S_SHOP", "N_EDGE", "S_EDGE"):
        for x in (2800, 2815, 2828):
            y = [
                LineString(
                    [
                        frame(h.p["querini"], (e - 2815, n + 3895))[:2]
                        for e, n in h.q.bend(getattr(h.q, k), 0.9)
                    ]
                )
                .intersection(LineString([(x, -3880), (x, -3910)]))
                .y
                for h in (past, before, now)
            ]
            print(k, x, rnd(y), "new vs old,mid", rnd((y[2] - y[0], y[2] - y[1])))
    for k, j in [("corner", 1), ("corner", 2), ("east", 1), ("island-turret", 0)]:
        l = [list(shop(h, k).exterior.coords) for h in (past, now)]
        r = [h.q.OUTLINE[k][j] for h in (past, now)]
        print(k, j, r, delta(r[1], r[0]))


def report_map():
    wheels = {
        "balilla": (1.122, -1.122, 0.585),
        "millecento": (1.235, -1.185, 0.615),
        "truck": (1.62, -1.38, 0.71),
        "bike": (0.55, -0.55, 0),
    }
    for key, x, y, t in [
        *cyc.CARS,
        *[("bike", x, y, t) for x, y, t, *_ in cyc.CYCLES],
        *[("palm", x, y, 0) for x, y, z in cyc.PALMS],
    ]:
        p = Point(x, y)
        k = min(K, key=lambda s: f[s].distance(p))
        h = min(b, key=lambda s: b[s].distance(p))
        print(
            key,
            rnd((x, y), 4),
            k,
            round(dist(f[k], p), 3),
            near(f[k], p),
            h,
            round(dist(b[h], p), 3),
            near(b[h], p),
            end=" ",
        )
        if k == "market":
            a, c = canon.on_sheet(k, [(x, y)])[0]
            print(
                "sheet",
                rnd((a, c)),
                "street",
                round((c + 15.332 + 0.057 * a) / hypot(1, 0.057), 3),
                "ownfoot",
                round(dist(foot, p), 3),
                end=" ",
            )
        if k == "querini":
            print("old,newfacade", rnd((dist(prior, p), dist(after, p))), end=" ")
        if key != "palm":
            A, B, C = wheels[key.split()[0]]
            u = cos(radians(t))
            v = sin(radians(t))
            print(
                "feet to kerb",
                rnd(
                    [
                        dist(b[h], Point(x + s * u - d * v, y + s * v + d * u))
                        for s in (A, B)
                        for d in ([C, -C] if C else [0])
                    ]
                ),
                end=" ",
            )
        print()


def report_q():
    s = raw("dress.py")
    walls = run(s[s.index("def wall(") : s.index("def dress(")], querini=now.q)
    flags = eval(
        s[s.index('(("sea",') : s.index("):\n            px, py, faces = wall(") + 1]
    )
    for key, x, y, z, seed, w, back in flags:
        a, c, t = walls.wall(key, x, y)
        p = Point(a - back * cos(radians(t)), c - back * sin(radians(t)))
        g = shop(now, key)
        print(
            seed,
            key,
            rnd((p.x, p.y)),
            "target to outer",
            rnd((dist(g, Point(x, y)), dist(f["querini"], Point(x, y)))),
            "actual to outer",
            rnd((dist(g, p), dist(f["querini"], p))),
            "station",
            round(g.boundary.project(p), 3),
        )
    caf = run(
        s[s.index("    corner = (2847") : s.index("    tones = (")].replace("    ", "")
    )
    for p in [Point(q) for q in caf.path]:
        print(
            "cafe",
            p,
            rnd((dist(f["querini"], p), dist(after, p), dist(b["lower_shops"], p))),
        )
    for j in (0, 1, 2, 3, 4, 5):
        p = Point(caf.path[j])
        print(j, "cafe wall", near(after, p), near(f["querini"], p))
    for i in (1, 2):
        a, b1 = [Point(caf.path[j]) for j in (4, 5)]
        q = LineString([a, b1]).interpolate([0, 9.95, 11.45][i])
        print("cafe door", q, rnd((dist(f["querini"], q), dist(after, q))))
    for k in ("lago-10", "lago-11"):
        for r in lago.CAST[k]:
            print(
                k,
                r["who"],
                "CN",
                rnd([dist(f["querini"], Point(p)) for p in r["path"]]),
                "actual",
                rnd([dist(after, Point(p)) for p in r["path"]]),
                "prior",
                rnd([dist(prior, Point(p)) for p in r["path"]]),
            )
    for s in [
        i
        for i in moves.FILM + lago.FILM
        if i["shot"] in ["lago-10", "lago-11", "film-12"]
    ]:
        for u, a, c, w in s["keys"]:
            print(
                s["shot"],
                u,
                "at",
                a,
                rnd(
                    [
                        dist(h, Point(a[:2]))
                        for h in [f["querini"], after, prior, b["upper_shops"]]
                    ]
                ),
                "to",
                c,
                rnd([dist(h, Point(c[:2])) for h in [f["querini"], after, prior]]),
            )


if __name__ == "__main__":
    world_report()
    report_map()
    report_q()


def history_more():
    for rev in ("a80d737", "ad6b1e9", "2a1485f", "bb761b2", ""):
        ctrls = tomllib.loads(raw("canon/streets.toml", rev))["lines"]
        print(
            rev,
            "car bikes market palm,cycle",
            *[
                round(dist(Polygon(canon.line(ctrls[block])), Point(pt)), 3)
                for block, pt in [
                    ("north_block", (2845.0, -3852.8)),
                    ("upper_shops", (2795.0, -3892.3)),
                    ("upper_shops", (2819.0, -3889.3)),
                    ("market", (2735.96, -3859.79)),
                    ("market", cyc.CYCLES[0][:2]),
                ]
            ],
        )
    for i in (10.15, 15.25, 20.5, 25.5, 30.55, 0.93):
        a = world(past, "hotel", (i if i != 0.93 else 0.12, 4.94, 0))
        q = world(now, "hotel", (i, 4.75, 0))
        print("hotel", i, rnd(a), rnd(q), delta(q, a))
    for a in [(0.37), (-0.37)]:
        q = (-7.94 + 8.04 * sin(a), 32 + 8.04 * cos(a), 4.85)
        at = world(now, "cinema", q)
        print("cin flag", rnd(at), round(dist(f["cinema"], Point(at[:2])), 3))
    for q in [
        (42.95, 6.46, 5.75),
        (11.9, 5.75, 0),
        (28.9, 5.75, 0),
        (36.9, 7.2, 0),
        (43.5, 7.2, 0),
    ] + [
        (x, 6.75 + 0.14 * sin(5 * k), 0)
        for k, x in enumerate((13.6, 16.3, 19.0, 21.7, 24.4, 27.1))
    ]:
        p = world(now, "hotel", q)
        print(
            "hotel detail",
            rnd(q),
            rnd(p),
            "outline and kerb",
            rnd([dist(h, Point(p[:2])) for h in (f["hotel"], b["hotel_and_cinema"])]),
        )


def report_yards():
    src_ = raw("querini.py").splitlines()
    select = lambda i: src_[i - 1]
    wallshape = lambda pts, d: LineString(pts).buffer(
        d, single_sided=True, join_style=2
    )
    L = eval((select(1114) + select(1115)).split(" = ")[1])
    fence = wallshape(L, 0.22)
    print("wall start, actual full side and back end, actual to common fence")
    for x, y, u, v in eval(select(1118).split(" in ")[1][:-1]):
        wall = wallshape([(x, y), (u, v)], 0.22)
        print(
            "yard",
            x,
            y,
            "canon",
            round(dist(f["querini"], Point(x, y)), 3),
            "row, joined face, fence",
            rnd(
                (
                    dist(shop(now, "row-north"), Point(x, y)),
                    shop(now, "row-north").distance(wall),
                    wall.distance(fence),
                )
            ),
        )
    for p, q, d in [
        ((2836.8, -3890.40), (2839.1, -3890.72), 0.26),
        ((2836.25, -3901.49), (2832.50, -3900.40), 0.25),
        ((2786.35, -3904.0), (2797.0, -3902.4), 0.22),
    ]:
        print(
            "gate",
            p,
            q,
            "outline, shell, with thickness at either end",
            rnd([dist(f["querini"], Point(a)) for a in (p, q)]),
            rnd([dist(after, Point(a)) for a in (p, q)]),
            rnd(
                [
                    after.distance(
                        wallshape([a, c], t).intersection(Point(a).buffer(0.5))
                    )
                    for a, c, t in [(p, q, d), (q, p, -d)]
                ]
            ),
        )
    for p in [(2832.45, -3900.73), (2832.85, -3900.73)]:
        print("lamp", p, rnd([dist(g, Point(p)) for g in (f["querini"], after)]))
    for x in [2832.85 - 4.87 * i for i in range(10)]:
        p = Point(x, -3891.4 if x < 2790 else -3889.0)
        print(
            "Nshop",
            rnd((x, p.y)),
            round(dist(f["querini"], p), 3),
            round(dist(shop(now, "row-north"), p), 3),
            near(shop(now, "row-north"), p),
        )


def flags_check():
    s = raw("dress.py")
    walls = run(s[s.index("def wall(") : s.index("def dress(")], querini=now.q)
    flags = eval(
        s[s.index('(("sea",') : s.index("):\n            px, py, faces = wall(") + 1]
    )
    for key, x, y, z, seed, w, back in flags:
        a, c, t = walls.wall(key, x, y)
        p = Point(a, c)
        l = LineString([*now.q.OUTLINE[key], now.q.OUTLINE[key][0]])
        pos = lambda x, y: l.project(Point(x, y))
        j = l.project(p)
        print(seed, key, z, "offsets", end=" ")
        if key == "sea":
            print(
                round(pos(2846.65, -3918.09) - j, 3), round(j - pos(2778.4, -3915.1), 3)
            )
        if key == "corner":
            print(round(j - pos(2847.0, -3918.09), 3))
        if key == "east":
            print(
                round(j - pos(2852.30, -3894.45), 3),
                round(j - pos(2858.35, -3872.08), 3),
            )
        if key == "west":
            s0 = pos(2766.55, -3870.9)
            print(
                round(j - s0, 3),
                [
                    round(j - (s0 + 1.2 + (l.length - s0 - 4.9) * k / 7), 3)
                    for k in range(8)
                ],
            )
        if key == "terrace":
            y = lambda x: -3865.27 + (x - 2775.62) * (3.62 / 59.03)
            s1, s0 = pos(2803.2, y(2803.2)), pos(2817.9, y(2817.9))
            print(
                round(j - s0, 3),
                [round(j - (s0 + (s1 - s0) * (i + 0.5) / 5), 3) for i in range(5)],
            )
        if key == "island-turret":
            print(round(j - pos(2845.55, -3849.78), 3))
        if key == "island-east":
            print(round(j - pos(2808.95, -3852.85), 3))


def market_check():
    import numpy as np

    d = raw("fronts.py")
    a_ = run(
        d[d.index("GROUND = ") : d.index("LOW, FOOT = ")]
        + d[d.index("def ground(") : d.index("def lay(")],
        np=np,
    )
    for a, c in [cyc.CYCLES[0][:2], (2735.96, -3859.79)]:
        j, k = canon.on_sheet("market", [(a, c)])[0]
        outside = -(k + 15.332 + 0.057 * j) / hypot(1, 0.057)
        top = a_.ground(j, k, 0) * (1 - min(1, outside / 1.48)) + a_.ground(
            j, k, 1
        ) * min(1, outside / 1.48)
        print(
            "street test",
            a,
            c,
            "paving",
            canon.pavement(a, c),
            "walk",
            1.93 + top,
            "lower step",
            1.93 + a_.ground(j, k, 2) - 0.03 * max(0, min(1, (outside - 1.48) / 0.4)),
        )
    v = moves.PLACES["market"]
    pt = lambda x, y: (
        v[0][0] * x + v[0][1] * y + v[0][3],
        v[1][0] * x + v[1][1] * y + v[1][3],
    )
    on = lambda x, y: canon.on_sheet("market", [pt(x, y)])[0]
    for q in [
        (1.69, 14.81),
        (1.06, -12.06),
        (-7.41, -7.83),
        (-21.1, -9.6),
        (-15, -11.8),
        (-18, -5.1),
        (-15.04, -11.51),
        (-19.24, -11.35),
    ]:
        print(
            "market local",
            q,
            "actual local",
            rnd(on(*q)),
            rnd(pt(*q)),
            "canon",
            round(dist(f["market"], Point(pt(*q))), 3),
        )
    for k in ["lago-14", "lago-28", "lago-34", "lago-37"]:
        for row in lago.CAST[k]:
            if len(row["path"]) > 1:
                line = LineString([on(*p) for p in row["path"]])
                cross = line.intersection(
                    LineString([(-3, -15.332 + 0.057 * 3), (3, -15.332 - 0.057 * 3)])
                )
                if not cross.is_empty:
                    print(
                        k,
                        row["who"],
                        rnd((cross.x, cross.y)),
                        rnd(canon.on_grid("market", [(cross.x, cross.y)])[0]),
                    )
    for q in [(2745, -3870), (2740, -3846.4), (2740.06, -3846.0), (2739.99, -3846.0)]:
        print(
            "aerial",
            q,
            "centre, outline, inside foot",
            rnd(
                [
                    math.dist(q, (2732.0, -3843.2)),
                    dist(f["market"], Point(q)),
                    dist(foot, Point(q)),
                ]
            ),
        )


if __name__ == "__main__":
    history_more()
    flags_check()
    report_yards()
    market_check()


def mescita():
    import numpy as np

    line = LineString(now.q.OUTLINE["row-north"])
    s = line.project(Point(2832.85, -3889.0))
    a = np.array(line.interpolate(s).coords[0])
    u = (np.array(line.interpolate(s + 0.01).coords[0]) - a) * 100
    v = np.array((-u[1], u[0]))
    origin = a + 0.39 * v

    def local(p):
        return np.dot((u, v), np.array(p) - origin)

    clear = []
    for k in (-0.42, -0.21, 0, 0.21, 0.42):
        run = LineString(
            [a + u * 3.65 * k + v * 0.44, a + u * 3.65 * k + v * 9.44]
        ).intersection(Polygon(now.q.OUTLINE["row-north"]).buffer(-0.42, join_style=2))
        clear.append(
            max([q.length for q in getattr(run, "geoms", [run])], default=4) + 0.05
        )
    clear = sorted(clear)
    d = min(4, round((clear[0] if clear[0] > 0.6 * clear[2] else clear[1]) - 0.02, 2))
    eye = local((2832.95, -3885.95))
    target = local((2831.46, -3886.65))
    print(
        "a, u, v, origin, eye, target, clear, d", a, u, v, origin, eye, target, clear, d
    )
    m = (-0.625, 1.68) if d - 0.06 >= 3.6 else (-1.125, d - 1.22)
    ray = np.array([*(target - eye), 1.26 - 1.56])
    forward = ray / np.linalg.norm(ray)
    right = np.cross(forward, (0, 0, 1))
    right /= np.linalg.norm(right)
    print(
        "machine",
        m,
        origin + u * m[0] + v * m[1],
        "angle",
        degrees(
            math.acos(
                np.dot((m - eye), (target - eye))
                / (np.linalg.norm(m - eye) * np.linalg.norm(target - eye))
            )
        ),
    )
    for p in [(*m, 0.938 + 0.06), (*m, 0.938 + 0.86 + 0.06), (-0.875, -0.39, 1.560)]:
        q = np.array(p) - np.array([*eye, 1.56])
        print(
            "horizontal angle",
            p,
            degrees(atan2(right @ q, forward @ q)),
            "half field",
            degrees(atan2(18, 28)),
        )


def palm_cast():
    vec = moves.PLACES["market"]
    pt = lambda x, y: (
        vec[0][0] * x + vec[0][1] * y + vec[0][3],
        vec[1][0] * x + vec[1][1] * y + vec[1][3],
    )
    palm = Point(2735.96, -3859.79)
    for k in ["lago-14", "lago-28", "lago-34", "lago-37"]:
        for row in lago.CAST[k]:
            if len(row["path"]) > 1:
                line = LineString([pt(*p) for p in row["path"]])
                print(k, row["who"], round(line.distance(palm), 3))


if __name__ == "__main__":
    mescita()
    palm_cast()
