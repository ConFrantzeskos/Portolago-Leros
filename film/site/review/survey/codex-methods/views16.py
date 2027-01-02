"""Read existing key lists only. Run python3.12 -B film/site/review/survey/codex-methods/views16.py from codex."""

import sys, ast, math
from pathlib import Path
from collections import Counter
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points

V = Path.cwd() / "pipeline/vision"
sys.path.insert(0, str(V))
import canon, survey, moves, lago, raidplan

O = {
    k: g
    for k, g in canon.outlines().items()
    if k in ("hotel", "cinema", "market", "querini")
}


def world(k, p):
    if k in moves.PLACES:
        m = moves.PLACES[k]
        return tuple(sum(m[i][j] * p[j] for j in range(3)) + m[i][3] for i in range(3))
    return (*canon.on_grid(k, [p[:2]])[0], p[2] + canon.settled(k)["level"])


def signed(p, k):
    pt = Point(*p[:2])
    return (-1 if O[k].contains(pt) else 1) * pt.distance(O[k].boundary)


def xy(p):
    return " ".join(f"{v:.2f}" for v in p)


def chain(pts):
    return (
        LineString([p[:2] for p in pts])
        if len(set(p[:2] for p in pts)) > 1
        else Point(*pts[0][:2])
    )


def geoms(g):
    return (
        [v for g1 in g.geoms for v in geoms(g1)]
        if hasattr(g, "geoms")
        else [g]
        if not g.is_empty
        else []
    )


def values(f):
    # Literal data blocks only. Drop unrelated lighting defaults. No scene imports.
    x, y = canon.settled("querini")["drawn_on"]
    env = dict(
        dict=dict,
        eye=lambda a, b, z=1.6: (a - x, b - y, z),
        IP=5.50,
        ORATORY=4.50,
        uv=lambda u, v: (
            7.25 / 2 + (u + v) * math.sqrt(0.5),
            7.25 / 2 + (v - u) * math.sqrt(0.5),
        ),
        sin=math.sin,
        cos=math.cos,
        radians=math.radians,
        enumerate=enumerate,
    )
    for n in ast.parse(f.read_text()).body:
        if not isinstance(n, ast.Assign) or not isinstance(n.targets[0], ast.Name):
            continue
        key = n.targets[0].id
        if key not in ("VIEWS", "SHOTS") or isinstance(n.value, ast.DictComp):
            continue
        assert not any(isinstance(t, ast.Attribute) for t in ast.walk(n.value))
        env.update(
            {
                q.id: {}
                for q in ast.walk(n.value)
                if isinstance(q, ast.Name) and q.id not in env
            }
        )
        data = eval(compile(ast.Expression(n.value), str(f), "eval"), env)
        fields = (
            n.value.keywords
            if isinstance(n.value, ast.Call)
            else n.value.keys
            if key == "VIEWS"
            else n.value.elts
        )
        for rec, q in zip(data, fields, strict=True):
            d = data[rec] if key == "VIEWS" else rec
            k = d.get("site", f.stem if f.stem != "regina34" else "regina-1934")
            yield (
                key,
                k,
                rec if key == "VIEWS" else rec["shot"],
                d,
                f.stem + ":" + str(q.lineno),
            )


def line(f, name):
    return (
        f
        + ":"
        + str(
            next(
                i
                for i, s in enumerate((V / (f + ".py")).read_text().splitlines(), 1)
                if f'"{name}"' in s and ("shot(" in s or "shot=" in s)
            )
        )
    )


data = {}
times = {}
views = {}
counts = Counter()
for f in sorted(V.glob("*.py")):
    if "VIEWS =" not in f.read_text():
        continue
    for kind, k, name, v, src in values(f):
        counts[(f.stem, kind)] += 1
        if kind == "VIEWS":
            views[k, name] = (
                dict(v, at=survey.eye(k, v["at"]), to=survey.true(k, v["to"])),
                src,
            )
        else:
            times[name] = [q[0] for q in v["keys"]]
            data[name] = (
                k,
                [(survey.eye(k, q[1]), survey.true(k, q[2])) for q in v["keys"]],
                src,
            )
baseviews = views.copy()
node = next(
    n
    for n in ast.parse((V / "moves.py").read_text()).body
    if isinstance(n, ast.Assign)
    and isinstance(n.targets[0], ast.Name)
    and n.targets[0].id == "STILLS"
)
stilllines = {}
for top in node.value.keywords:
    for key, block in (
        [(top.arg, top.value)]
        if top.arg
        else [(a.value, b) for a, b in zip(top.value.keys, top.value.values)]
    ):
        for n in block.keys:
            stilllines[key, n.value] = n.lineno
for k, stills in moves.STILLS.items():
    for name, over in stills.items():
        v, src = views.get((k, name), ({}, ""))
        if "at" in over or "to" in over:
            src = "moves:" + str(stilllines[k, name])
        views[k, name] = ({**v, **over}, src)
for (k, name), (v, src) in views.items():
    data[k + "-" + name] = (k, [(v["at"], v["to"])], src)
for f, series in [
    ("moves", moves.FILM + moves.EXTRA),
    ("lago", lago.shots(moves.shot)),
    ("raidplan", raidplan.SHOTS),
]:
    for v in series:
        k = v.get("site", "grid")
        times[v["shot"]] = [q[0] for q in v["keys"]]
        data[v["shot"]] = (
            k,
            [(survey.eye(k, q[1]), survey.true(k, q[2])) for q in v["keys"]],
            line(f, v["shot"]),
        )
if __name__ == "__main__":
    print(counts, "final views", len(views), "total", len(data))


def screen():
    for name, (k, raw, src) in data.items():
        path = [(world(k, a), world(k, b)) for a, b in raw]
        for j, foot in O.items():
            e = chain([a for a, b in path])
            d = e.distance(foot)
            hits = [chain([a, b]).intersection(foot).length for a, b in path]
            to = min(signed(b, j) for a, b in path)
            if d < 5 or j == k or max(hits) > 0 or to < 5 or "raid-" in name:
                print(
                    src,
                    name,
                    j,
                    "eye",
                    ",".join(f"{signed(a, j):.2f}" for a, b in path),
                    "path",
                    round(d, 2),
                    "to",
                    ",".join(f"{signed(b, j):.2f}" for a, b in path),
                    "ray",
                    ",".join(f"{x:.2f}" for x in hits),
                )


if __name__ == "__main__":
    screen()


def cast():
    south = LineString([(-60, -15.332 + 0.057 * 60), (60, -15.332 - 0.057 * 60)])
    for row in lago.FILM:
        name, k = row["shot"], row["site"]
        for v in lago.CAST[name]:
            pts = [world(k, survey.true(k, (*p, 1))) for p in v["path"]]
            c = chain(pts)
            j = min(O, key=lambda g: O[g].distance(c))
            d = O[j].distance(c)
            if d > 7 and v not in row["cast"]:
                continue
            way = c.intersection(O[j]).length
            u = nearest_points(c, O[j])[0]
            s = min(signed(p, j) for p in pts)
            print(
                "CAST",
                name,
                v.get("who", v.get("prop", "-")),
                "active" if v in row["cast"] else "reserve",
                j,
                f"stand {s:.2f}, min {d:.2f} at {u.x:.2f} {u.y:.2f}, run {way:.2f}",
                end=" ",
            )
            if c.intersects(O[j]) and "who" in v:
                marks = [
                    c.interpolate(1.30 * t) if c.length else c
                    for t in range(int(row["seconds"]) + 1)
                ]
                print(
                    "inside at s",
                    [
                        (t, round(signed((q.x, q.y), j), 2))
                        for t, q in enumerate(marks)
                        if O[j].contains(q)
                    ],
                    end=" ",
                )
            if k == "market":
                local = chain(canon.on_sheet(k, [p[:2] for p in pts]))
                print(
                    "south crossing",
                    [
                        (round(g.x, 3), round(g.y, 3))
                        for g in geoms(local.intersection(south))
                    ],
                    end=" ",
                )
            print()


if __name__ == "__main__":
    cast()


def more():
    import numpy as np

    # Numerical position interpolant of reel.py lines 34–45, no lens or scene.
    herm = next(
        x
        for x in ast.parse((V / "reel.py").read_text()).body
        if isinstance(x, ast.FunctionDef) and x.name == "hermite"
    )
    h = {"np": np}
    exec(compile(ast.Module([herm], type_ignores=[]), "reel.py", "exec"), h)
    for name, (k, raw, src) in data.items():
        if len(raw) < 3 or name.startswith("raid"):
            continue
        pp = [world(k, a) for a, b in raw]
        at = times[name]
        c = chain(
            [
                tuple(h["hermite"](at, pp, t))
                for t in np.linspace(at[0], at[-1], int(24 * (at[-1] - at[0])) + 1)
            ]
        )
        for j, foot in O.items():
            if c.distance(foot) < 5:
                print("curve", name, j, round(c.distance(foot), 3))
    for (k, name), (old, src) in baseviews.items():
        new, ns = views[k, name]
        if old["at"] == new["at"]:
            continue
        e = world(k, old["at"])
        t = world(k, new["at"])
        print(
            "replace",
            name,
            src,
            ns,
            xy(e),
            "now",
            xy(t),
            "by",
            round(math.dist(e[:2], t[:2]), 2),
            "nearest before",
            min((round(signed(e, g), 2), g) for g in O),
        )
    for a in [
        (67.817, 26.331, 2.04),
        (22.41, 5.39, 5.02),
        (47.16, -25.72, 1.304),
        (9.17, -6.58, 6.22),
    ]:
        print(
            "market round trip",
            a,
            math.dist(
                world("market", moves.on_sheet(*a)),
                (
                    *canon.on_grid("market", [a[:2]])[0],
                    a[2] + canon.settled("market")["level"],
                ),
            ),
        )
    for name in [
        "lago-43",
        "lago-07",
        "lago-14",
        "lago-25",
        "lago-10",
        "lago-11",
        "lago-22",
        "lago-32",
        "film-06",
        "film-21",
        "market-1-tower",
        "market-2-loggia",
        "market-gate",
        "market-air",
        "balilla-air",
        "hotel-eye",
        "hotel-back",
        "cinema-exits",
        "townhall-post",
        "balilla-arches",
        "querini-hero",
        "raid-01",
    ]:
        k, pp, src = data[name]
        for a, b in pp:
            e, t = world(k, a), world(k, b)
            u, v = canon.on_sheet("market", [e[:2], t[:2]])
            print(
                "test",
                name,
                src,
                xy(e),
                "to",
                xy(t),
                "market sheet",
                xy(u),
                xy(v),
                "ring radii",
                round(math.hypot(*u), 3),
                round(math.hypot(*v), 3),
            )
            if name == "hotel-eye":
                c = survey.true("hotel", (30.55, 4.75, 7.02))
                print(
                    "porthole",
                    xy(c),
                    xy(world(k, c)),
                    "plan and spatial target differences",
                    math.dist(b[:2], c[:2]),
                    math.dist(b, c),
                )
            if name == "film-06":
                print(
                    "hotel sightline",
                    [
                        (
                            e[2]
                            + math.dist((x, y), e[:2])
                            / math.dist(e[:2], t[:2])
                            * (t[2] - e[2])
                        )
                        for g in geoms(chain([e, t]).intersection(O["hotel"]))
                        for x, y in g.coords
                    ],
                )
    print(
        "cast totals",
        sum(len(s.get("cast", [])) for s in lago.FILM),
        sum(map(len, lago.CAST.values())),
    )
    print(
        "moored",
        [
            (pt, min((round(signed(pt, k), 2), k) for k in O))
            for pt in (raidplan.OLGA, raidplan.INTREPID)
        ],
    )
    tracks = []
    for s in raidplan.strikes():
        if s["course"] is not None:
            course = s["course"]
            path = raidplan.dive(round(s["angle"], 1), turn=float(s["turn"]))[0]
            tracks.append(
                (
                    "plane",
                    LineString([raidplan.path(p, s["at"], course)[:2] for p in path]),
                )
            )
        tracks.append(
            (
                "bomb",
                LineString(
                    [
                        raidplan.path(p, s["at"], course)[:2]
                        for p in raidplan.dive(52.0)[1]
                    ]
                ),
            )
        )
    for label in ["plane", "bomb"]:
        print(
            label,
            min(
                (round(c.distance(f), 2), j)
                for w, c in tracks
                if w == label
                for j, f in O.items()
            ),
        )


if __name__ == "__main__":
    more()


def details():
    # Existing subject positions as printed in asbuilt.py and hotel.py.
    angle = math.radians(6.09)
    co, si = math.cos(angle), math.sin(angle)

    def tower(p):
        x, y = p[0] + 19.28, p[1] + 11.80
        return (co * x + si * y, -si * x + co * y, p[2] - 1.93)

    def local(pt):
        return tower((*canon.on_sheet("market", [pt[:2]])[0], pt[2]))

    sh, pts, src = data["film-21"]
    a, b = [tuple((p + q) / 2 for p, q in zip(*u)) for u in zip(*pts)]
    e, t = world(sh, a), world(sh, b)
    u, v = local(e), local(t)
    axis = tuple(p + (q - p) * (-0.12 - u[0]) / (v[0] - u[0]) for p, q in zip(u, v))
    hub = (-0.12, 4.55, 15.66)
    print(
        "clock",
        xy(e),
        xy(t),
        "in tower",
        xy(u),
        xy(v),
        "wall",
        xy(axis),
        "offset",
        math.dist(axis, hub),
        "foot",
        signed(t, sh),
    )
    print(
        "probe",
        signed((2742, -3862), "market"),
        math.dist((2742, -3862), canon.settled("market")["grid"]),
    )
    p = chain([world("market", (*q, 1)) for q in lago.CAST["lago-25"][1]["path"]])
    print(
        "corner",
        min(
            (signed(q, "market"), q)
            for q in (
                p.interpolate(0.01 * t).coords[0] for t in range(int(p.length * 100))
            )
        ),
    )
    for row in lago.FILM:
        for c in lago.CAST[row["shot"]]:
            if c.get("push") == "bicycle" or c.get("driver"):
                g = chain([world(row["site"], (*p, 1)) for p in c["path"]])
                print(
                    "parked",
                    row["shot"],
                    c.get("push", "car"),
                    xy(g.coords[0]),
                    xy(g.coords[-1]),
                    min((g.distance(o), k) for k, o in O.items()),
                )


if __name__ == "__main__":
    details()
