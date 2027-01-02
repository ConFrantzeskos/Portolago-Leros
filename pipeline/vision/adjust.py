"""Every reading of every building, solved at once. A building may move, each picture may be shifted and may lean a little more or less than was reckoned, and
each reader slips. What comes out is where each building stands by all the evidence together, how sure that is, and which picture pulls the other way.

    python adjust.py            every building: move, turn, and the margin at two chances in three
    python adjust.py townhall   one building, with each source left out in turn
    python adjust.py tests      the surveyor's tests of the whole net, and every margin at 19 chances in 20
"""
import sys
from math import hypot, radians

import numpy as np

import canon

LEAN = {"esri-2024": (0.02, 0.03), "wv03-2021": (0.04, 0.10), "microsoft": (0.02, 0.02)}      # how far each picture's lean may be out, metres of east and north per metre of height
MEANT = 1.2                                                                                    # the plan of 1934 shows where a house was meant to stand; what was built may lie this far off
ALONG = 2.5                                                                                    # the photograph of 1940 looks west: along its line it reads a roof no better than this


def table():
    """Every reading as (building, point on the building, height, root, survey, east, north, error east, error north, is it a whole point)."""
    surveys, out = canon.layer("frame")["surveys"], []
    from shapely.geometry import Point
    shapes = canon.outlines()
    for k, v in canon.layer("places").items():
        for who, rows in v.get("measured", {}).items():
            s = surveys[who]
            moved = canon.step(k, s["root"])                                                   # a picture that lies off just here, by what its neighbours say: the same knowledge as canon.py
            for name, e, n, *_ in rows:
                h = v.get("reads_at", {}).get(name, v.get("high", 9.0))
                a = b = max(s["reading"], 0.05)                                                # nobody reads a wall better than 5 cm; a survey whose whole doubt stands in `common` says 0
                if name in v.get("points", {}):
                    x, y = canon.on_grid(k, [v["points"][name]])[0]
                    normal = None
                else:
                    edge = shapes[k].boundary
                    p = edge.interpolate(edge.project(Point(e, n)))
                    x, y, d = p.x, p.y, hypot(e - p.x, n - p.y)
                    normal = ((e - p.x) / d, (n - p.y) / d) if d > 1e-6 else None
                if s.get("reads") == "north":
                    a = ALONG
                if s["root"].startswith("plan"):
                    a, b = hypot(a, MEANT), hypot(b, MEANT)
                de, dn = e - x, n - y
                if moved:
                    de, dn, a, b = de - moved[0], dn - moved[1], hypot(a, moved[2]), hypot(b, moved[2])
                out.append((k, (x, y), h, s["root"], who, de, dn, a, b, normal))
    return out


def solve(rows, leave=()):
    rows = [r for r in rows if r[3] not in leave and r[4] not in leave]
    houses, roots, surveys = sorted({r[0] for r in rows}), sorted({r[3] for r in rows}), canon.layer("frame")["surveys"]
    at = {k: 3 * i for i, k in enumerate(houses)}
    off = {r: 3 * len(houses) + 4 * i for i, r in enumerate(roots)}
    n = 3 * len(houses) + 4 * len(roots)
    middle = {k: np.mean([r[1] for r in rows if r[0] == k], axis=0) for k in houses}
    A, y, w, tag = [], [], [], []

    def add(row, value, error, name):
        A.append(row), y.append(value), w.append(1 / error), tag.append(name)
    for k in houses:                                                                           # nothing is known beforehand but that no house is ten metres or ten degrees out
        for j, big in enumerate((10.0, 10.0, radians(2.0))):
            row = np.zeros(n)
            row[at[k] + j] = 1
            add(row, 0, big, None)
    for r in roots:
        common = 0.02 if r == "esri-2024" else max(s.get("common", 0) for s in surveys.values() if s.get("root") == r)      # the picture of 2024 carries the grid, so it stays
        for j, sd in enumerate((common, common, *LEAN.get(r, (1e-3, 1e-3)))):
            row = np.zeros(n)
            row[off[r] + j] = 1
            add(row, 0, sd, None)
    for i, (k, p, h, r, who, de, dn, a, b, normal) in enumerate(rows):
        x, z = p[0] - middle[k][0], p[1] - middle[k][1]
        e, m = np.zeros(n), np.zeros(n)
        e[at[k]], e[at[k] + 2], e[off[r]], e[off[r] + 2] = 1, -z, 1, h
        m[at[k] + 1], m[at[k] + 2], m[off[r] + 1], m[off[r] + 3] = 1, x, 1, h
        if normal:                                                                             # a wall is read only square to itself
            add(e * normal[0] + m * normal[1], de * normal[0] + dn * normal[1], hypot(a * normal[0], b * normal[1]), i)
        else:
            add(e, de, a, i), add(m, dn, b, i)
    for k in houses:                                                                           # the direction of a house's walls, each source by itself, says how it is turned
        v = canon.layer("places")[k]
        for who, (turn, margin) in v.get("turned", {}).items():
            if who not in leave and surveys[who]["root"] not in leave:
                row = np.zeros(n)
                row[at[k] + 2] = 1
                add(row, radians((turn - v["turn"] + 45) % 90 - 45), radians(hypot(margin, canon.LINES)), None)
    A, y, w = np.array(A), np.array(y), np.array(w)
    soft = np.ones(len(y))
    for _ in range(30):                                                                        # a reading far off the rest loses its say, by its distance (Huber, 1.5)
        s = np.sqrt(soft) * w
        x = np.linalg.lstsq(A * s[:, None], y * s, rcond=None)[0]
        miss = (y - A @ x) * w
        soft = np.array([1.0 if t is None or abs(q) < 1.5 else 1.5 / abs(q) for q, t in zip(miss, tag)])
    s = np.sqrt(soft) * w
    C = np.linalg.inv((A * s[:, None]).T @ (A * s[:, None]))
    J = A * (np.sqrt(soft) * w)[:, None]
    spare = 1 - np.einsum("ij,jk,ik->i", J, C, J)                                              # the share of each reading that the others check: 0 is nobody, 1 is fully
    told = [(t, float(q), float(r)) for q, t, r in zip(miss, tag, spare) if t is not None]
    return houses, roots, at, off, x, C, [(rows[t], float(q)) for q, t in zip(miss, tag) if t is not None], middle, told


def margins(got):
    """How far any corner of each house may be from its true place at 19 chances in 20, in metres, its offset included. A house may sit right in its middle and
    still be turned, so the move and the turn go to every corner together, with one region for all three (chi-square, 3 degrees of freedom) so that the promise holds for
    the whole outline at once. The length of the move plus the long half-axis is the safe side of the truth. (Codex, 2 January: a planted turn had passed.)"""
    ours, far = canon.outlines(), {}
    for k, i in got[2].items():
        if k not in ours:
            continue
        move, C, mid = got[4][i:i + 3], got[5][i:i + 3, i:i + 3], got[7][k]
        corners = np.vstack([np.array(g.exterior.coords)[:, :2] for g in getattr(ours[k], "geoms", [ours[k]])]) - mid
        J = np.array([[[1, 0, -y], [0, 1, x]] for x, y in corners])
        far[k] = max(np.linalg.norm(q @ move) + (7.815 * np.linalg.eigvalsh(q @ C @ q.T)[-1]) ** .5 for q in J)
    return far


def tests(got, rows):
    """What a surveyor asks of a solved net, before any single answer counts. Are the margins that we gave the readings true, all of them together (the global test)?
    Which reading stands out (the local test, at 3.29, one in a thousand)? How much of each place is checked by others at all? And the margin of each house at 19
    chances in 20, as an ellipse, not at 2 in 3."""
    from scipy.stats import chi2
    houses, roots, at, off, x, C, miss, _, told = got
    dof = sum(r for _, _, r in told)
    square = sum(q * q for _, q, _ in told)
    low, high = chi2.ppf(0.025, dof), chi2.ppf(0.975, dof)
    print(f"global test: {len(told)} readings, {dof:.0f} of them spare, {square:.0f} where {low:.0f} to {high:.0f} was to be expected: "
          + ("passes" if low <= square <= high else "the margins we gave are too wide" if square < low else "the margins we gave are too narrow"), f"(factor {(square / dof) ** .5:.2f})")
    out = [(abs(q) / max(r, 1e-6) ** .5, t, r) for t, q, r in told]
    print("local test:", "; ".join(f"{rows[t][0]} by {rows[t][4]} {z:.1f}" for z, t, r in sorted(out, reverse=True) if z > 3.29 and r > 0.05) or "no reading stands out")
    loose = [t for z, t, r in out if z > 3.29 and r > 0.05] or square > high
    far = margins(got)
    for k in houses:
        e = far.get(k, float("nan"))
        mine = [(rows[t][3], r) for t, _, r in told if rows[t][0] == k]
        print(f"{k:14s} within {e:.2f} m at 19 in 20, {sum(r for _, r in mine):.1f} spare readings from {len({r for r, _ in mine})} roots")
    return loose


def report(k, got):
    houses, roots, at, off, x, C, *_ = got
    i = at[k]
    return x[i], x[i + 1], np.degrees(x[i + 2]), C[i, i] ** .5, C[i + 1, i + 1] ** .5, np.degrees(C[i + 2, i + 2] ** .5)


if __name__ == "__main__":
    rows = table()
    got = solve(rows)
    if sys.argv[1:] == ["tests"]:
        loose = tests(got, rows)
        house = "palazzina-05"                                                                 # and the net tried itself: one house moved by 0.9 m, and one reading spoilt by 3 m
        off = [(*r[:5], r[5] + 0.9, *r[6:]) if r[0] == house else r for r in rows]
        found = report(house, solve(off))[0] - report(house, got)[0]
        print(f"planted 0.90 m east at {house}: found {found:.2f}")
        spoilt = next(i for i, r in enumerate(rows) if r[0] == "barracks" and r[9] is None)
        bad = solve([(*r[:5], r[5] + 3.0, *r[6:]) if i == spoilt else r for i, r in enumerate(rows)])
        z = {spoilt: max(abs(q) / max(s, 1e-6) ** .5 for t, q, s in bad[8] if t == spoilt)}
        print(f"planted 3 m in one reading of the barracks by {rows[spoilt][4]}: it stands out at {z[spoilt]:.1f}, the limit is 3.29")
        if abs(found - 0.9) > 0.1 or z[spoilt] <= 3.29:
            raise SystemExit("adjust.py is broken: a planted mistake went through")
        if loose:
            raise SystemExit("the net doesn't hold: a reading stands out, or the margins given are too narrow")
        sys.exit()
    if len(sys.argv) > 1:
        for k in sys.argv[1:]:
            print(k, "all together: east %+.2f north %+.2f turn %+.1f, give or take %.2f, %.2f, %.1f" % report(k, got))
            for r in sorted({r[3] for r in rows if r[0] == k}):
                less = solve(rows, (r,))
                if k in less[0]:
                    print("   without", r, "%+.2f %+.2f (%.2f %.2f)" % tuple(report(k, less)[j] for j in (0, 1, 3, 4)))
            for r, q in got[6]:
                if r[0] == k:
                    print("     ", r[4], "%+.2f %+.2f" % (r[5], r[6]), "miss %.1f" % q)
        sys.exit()
    for k in got[0]:
        e, n, t, a, b, c = report(k, got)
        print("%-14s east %+.2f north %+.2f turn %+.1f   give or take %.2f %.2f %.1f%s" % (k, e, n, t, a, b, c, "   MOVES" if hypot(e / a, n / b) > 2.4 else ""))
    for r in got[1]:
        print(r, "shift %+.2f %+.2f lean %+.3f %+.3f" % tuple(got[4][got[3][r] + j] for j in range(4)))
