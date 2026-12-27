"""Repeat the Mercato print test. No photograph is needed for numerical replay.
From the checkout, run with Python 3.12, NumPy and SciPy. See ../market-prints.md.
"""

import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve()
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "pipeline/vision"))
import moves  # noqa: E402

OUT = ROOT / "work/market-edges"
PRINTS = {
    "NE": (
        "print-1936",
        1217,
        913,
        ROOT / "film/site/archive/market-1936.jpg",
        "99f71f8d9dae36933130d31b47d586b31f4c63eb4106c95ba2d87b7ee3151571",
    ),
    "SE": (
        "south-east",
        1047,
        711,
        ROOT / "work/mercato-prints/neri-003.png",
        "d505c3f2cb671004762fc4cddf54c5b4a8024dc5aca572a377af8af1c72148eb",
    ),
}
# Silhouette ends, in roof order from top down. Do not fit the street or gate.
ENDS = {
    "NE": [(304, 386), (805, 398), (254, 409), (856, 424), (183, 438), (925, 452)],
    "SE": [(421, 319), (886, 313), (375, 343), (933, 336), (310, 370), (1000, 362)],
}
TOWER = {
    "NE": {
        "capES": (398, 88),
        "capEN": (679, 80),
        "capWN": (719, 115),
        "slit": (576, 246),
        "clock": (533, 207),
    },
    "SE": {
        "capWS": (55, 27),
        "capEN": (389, 30),
        "slit": (301.5, 175),
        "strip": (263, 292),
    },
}
# Independent reader marks. Vertical features are checked horizontally at
# the recorded row. A point at the foot has two components. No fitted scores.
READ = {
    "NE": [("N1", 753, 640), ("N2", 890.5, 645), ("fork", 816, 645)],
    "SE": [("S2", 293, 545), ("S3", 473, 550), ("S4", 602.5, 618)],
}


def camera(key, deg=0.0):
    name, w, h, _, _ = PRINTS[key]
    spec = moves.STILLS["market"][name]
    assert spec["level"]
    transform = np.linalg.solve(
        np.array(moves.MARKET), np.array(moves.PLACES["market"])
    )

    def local(field):
        return np.einsum("ij,j->i", transform, np.r_[spec[field], 1.0])[:3]

    eye, aim = local("at"), local("to")
    d = aim - eye
    length = np.linalg.norm(d[:2])
    f = spec["lens"] * w / 36
    offset = np.array(
        [
            (w - 1) * 0.5 - w * spec.get("slide", 0),
            (h - 1) * 0.5 + np.clip(f * d[2] / length, -w * 0.5, w * 0.5),
        ]
    )
    ray = d[:2] / length
    a = np.deg2rad(deg)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    ray = R @ ray
    eye[:2] = R @ eye[:2]
    right = ray[[1, 0]] * [1, -1]

    def project(xyz):
        v = np.atleast_2d(xyz) - eye
        dep = np.einsum("ij,j->i", v[:, :2], ray)
        assert np.all(dep > 0)
        pp = f / dep
        xy = np.column_stack((np.einsum("ij,j->i", v[:, :2], right), -v[:, 2]))
        return offset + xy * pp[:, None], pp

    return project


def measure():
    src = runpy.run_path(str(HERE.with_name("market-parts.py")))
    parts = src["read_parts"]()

    def groups(*names):
        return src["group"](parts, *names)

    def mid(a):
        return 0.5 * (a.min(0) + a.max(0))

    out = {}
    shafts = [mid(a) for a in groups("1930s", "oxblood")]
    assert len(shafts) == 12
    # Ordered by distance along the frontage, starting from each gate.
    for side in ["N", "S"]:
        row = [p for p in shafts if (p[1] > 0) == (side == "N")]
        row.sort(key=lambda p: np.arctan2(p[1], p[0]))
        for i, p in enumerate(row):
            out[side + str(i)] = p
    assert 13 < out["N1"][0] < 14 and out["S2"][1] < -16
    leaves = np.vstack(
        [
            a
            for a in groups("1930s", "Market boards")
            if 10.0 < mid(a)[1] < 12.5 and np.ptp(a[:, 2]) > 1.9
        ]
    )
    out["fork"] = mid(leaves[leaves[:, 1] < leaves[:, 1].min() + 0.012])
    out["clock"] = mid(groups("East • court", "baton", "bronze")[0])
    out["strip"] = mid(
        np.vstack(groups("long east", "open") + groups("long east", "glass"))
    )
    (slit,) = [
        a
        for a in groups("East • court", "fanlights", "Shop glass")
        if np.ptp(a[:, 2]) < 1.1
    ]
    out["slit"] = mid(slit)
    cap = groups("Terracotta • rolled coping | Lime")[0]
    cap = cap[cap[:, 2] > cap[:, 2].max() - 0.003]
    for x in ("W", "E"):
        for y in ("S", "N"):
            q = cap[
                ((cap[:, 0] < -17) == (x == "W")) & ((cap[:, 1] < -7) == (y == "S"))
            ]
            assert len(q) == 2
            out["cap" + x + y] = q[np.linalg.norm(q - cap.mean(0), axis=1).argmax()]
    for i, r in enumerate(["inner", "upper", "middle"]):
        lip = max(groups("red rounded", r, "oxblood"), key=len)
        for key in PRINTS:
            px = camera(key)(lip)[0]
            out[key + str(i) + "L"] = lip[np.argmin(px[:, 0])]
            out[key + str(i) + "R"] = lip[np.argmax(px[:, 0])]
        out["rim" + str(i)] = [
            np.linalg.norm(lip[:, :2], axis=1).max(),
            0.0,
            lip[:, 2].max(),
        ]
    for j, a in enumerate(groups("East", "folded", "ivory")):
        if np.ptp(a[:, 2]) < 2:
            continue
        p = mid(a)
        out["jamb" + ("N" if p[1] > 0 else "S")] = p
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "market-prints.csv").open("w") as f:
        f.write("name,x,y,z\n")
        for label, v in sorted(out.items()):
            f.write(label + "," + ",".join(f"{x:.5f}" for x in v) + "\n")
    return out


def model():
    with HERE.with_suffix(".csv").open() as f:
        return {
            r["name"]: np.array([float(r[k]) for k in ["x", "y", "z"]])
            for r in csv.DictReader(f)
        }


def similarity(x, y):
    # One orientation-preserving scale, rotation and translation.
    a = (x - x.mean(0)) @ np.array([1, 1j])
    b = (y - y.mean(0)) @ np.array([1, 1j])
    if np.vdot(a, a).real < 1e-9:
        raise ValueError("No baseline")
    z = np.vdot(a, b) / np.vdot(a, a)
    A = np.array([[z.real, z.imag], [-z.imag, z.real]])
    return A, y.mean(0) - x.mean(0) @ A


def map_print(key, M, deg=0.0, registered=True):
    ends = np.array([M[key + str(i) + side] for i in range(3) for side in ("L", "R")])
    px = camera(key)(ends)[0]
    A, b = (
        similarity(px, np.array(ENDS[key])) if registered else (np.eye(2), np.zeros(2))
    )
    scale = np.linalg.norm(A[0])
    cam = camera(key, deg)

    def mapped(q):
        uv, pp = cam(q)
        return uv @ A + b, pp * scale

    return mapped, px @ A + b - ENDS[key], scale


def orbit(key, M):
    pts = np.array([M[k] for k in TOWER[key]])
    obs = np.array(list(TOWER[key].values()))

    def err(d):
        view = map_print(key, M, d[0])[0]
        return view(pts)[0] - obs

    def trial(skip=None):
        return least_squares(
            lambda d: err(d)[np.arange(len(pts)) != skip].ravel(),
            [0.0],
            bounds=(-10, 10),
        ).x[0]

    angle = trial()
    return angle, err([0]), err([angle]), [trial(i) for i in range(len(pts))]


def vertical(p, view, row):
    q = np.array([(*p[:2], z) for z in (0.0, 2.88)])
    uv, pp = view(q)
    t = (row - uv[0, 1]) / (uv[1, 1] - uv[0, 1])
    return uv[0, 0] + t * (uv[1, 0] - uv[0, 0]), pp[0], t


def compare(key, M):
    theta, before, after, leave = orbit(key, M)
    for name, deg, align in [
        ("direct", 0.0, False),
        ("rim", 0.0, True),
        ("tower trial", theta, True),
    ]:
        view, err, scale = map_print(key, M, deg, align)
        print(
            key,
            name,
            "scale, ring-end RMS, orbit degrees",
            np.round([scale, np.sqrt((err**2).sum(1).mean()), deg], 4),
        )
        for label, x, y in READ[key]:
            u, pp, t = vertical(M[label], view, y)
            print(
                label,
                "u, du px, px/m, du m, inside segment",
                np.round([u, u - x, pp, (u - x) / pp], 3),
                0 <= t <= 1,
            )
        if key == "SE":
            for label, y in [("S3", 638), ("S4", 634)]:
                pt, pp = view([*M[label][:2], 0.0])
                print(
                    "foot",
                    label,
                    "v, dv px, dv m",
                    np.round([pt[0, 1], pt[0, 1] - y, (pt[0, 1] - y) / pp[0]], 3),
                )
        else:
            for label, goal in [("N1", 591), ("N2", 594)]:
                pt, pp = view([*M[label][:2], 2.88])
                print(
                    "head",
                    label,
                    "v, dv px, dv m",
                    np.round([pt[0, 1], pt[0, 1] - goal, (pt[0, 1] - goal) / pp[0]], 3),
                )
    print(
        "Tower errors before and after, leave out angles",
        np.c_[before, after, leave].round(2),
    )


def overlay(key, M):
    name, w, h, src, digest = PRINTS[key]
    if sha256(src.read_bytes()).hexdigest() != digest:
        raise ValueError("Check the source print, size and crop")
    theta = orbit(key, M)[0]

    def drawings(view):
        lines = []

        def path(points):
            uv, _ = view(points)
            lines.append(
                '<polyline points="'
                + " ".join(f"{x:.2f},{y:.2f}" for x, y in uv)
                + '"/>'
            )

        for k in ["rim0", "rim1", "rim2"]:
            r, _, z = M[k]
            # Both near and far curves are drawn.
            # There is no hidden-line removal.
            angle = np.linspace(0, 2 * np.pi, 361)
            path([(r * np.cos(t), r * np.sin(t), z) for t in angle])
        order = (
            ["capES", "capEN", "capWN"] if key == "NE" else ["capWS", "capES", "capEN"]
        )
        path([M[n] for n in order])
        for code in TOWER[key]:
            x, y, z = M[code]
            path([(x, y, z - 0.14), (x, y, z + 0.14)])
            path([(x, y - 0.14, z), (x, y + 0.14, z)])
        for j in range(6):
            x, y, _ = M[key[0] + str(j)]
            path([(x, y, 0), (x, y, 2.88)])
            for z in [0, 2.88]:
                path(
                    [
                        (x + 0.22 * np.cos(t), y + 0.22 * np.sin(t), z)
                        for t in np.linspace(0, 2 * np.pi, 41)
                    ]
                )
        for j in ("jambS", "jambN"):
            x, y, _ = M[j]
            path([(x, y, 0), (x, y, 3.25)])
        if key == "NE":
            x, y, _ = M["fork"]
            path([(x, y, 0.042), (x, y, 2.068)])
        return "".join(lines)

    import os

    OUT.mkdir(exist_ok=True, parents=True)
    layers = []
    options = ""
    tests = [
        ("raw", "Saved camera", 0.0, False),
        ("rings", "Roof alignment", 0.0, True),
        ("trial", "Tower trial", theta, True),
    ]
    for i, (label, title, deg, align) in enumerate(tests):
        view = map_print(key, M, deg, align)[0]
        edges = drawings(view)
        checked = "checked" if label == ("raw" if key == "NE" else "rings") else ""
        options += f'<input id="{label}" type="radio" name="test" {checked}><label for="{label}">{title}</label> '
        layers.append(
            f'<g class="layer {label}"><g stroke="#fff" stroke-width="2">{edges}</g><g stroke="#333" stroke-width=".9">{edges}</g></g>'
        )
    samples = "".join(f'<circle cx="{x}" cy="{y}" r="3"/>' for _, x, y in READ[key])
    file = OUT / f"{key}.html"
    file.write_text(f"""<!doctype html><meta charset="utf-8"><title>Mercato · {key}</title>
<style>body{{margin:0;font:15px system-ui}}.stage{{position:relative;width:{w}px;height:{h}px}}svg{{position:absolute;inset:0}}
.layer,.marks{{display:none}}
#rings:checked ~ .stage .rings,#trial:checked ~ .stage .trial,#raw:checked ~ .stage .raw,#picks:checked ~ .stage .marks{{display:inline}}
</style>{options}<input id="bare" name="test" type="radio"><label for="bare">Photograph only</label>
<input id="picks" type="checkbox"><label for="picks">Reader marks</label>
<div class="stage"><img width="{w}" height="{h}" src="{os.path.relpath(src, OUT)}" alt="Market print {key}">
<svg width="{w}" height="{h}" viewBox="-.5 -.5 {w} {h}" fill="none">{"".join(layers)}
<g class="marks" stroke="#b2250c" stroke-width="1.3">{samples}</g></svg></div>
{key} · {name} · Axes of round piers, east gate posts, lip outlines and tower. Lines continue through obstructions.
<br>The trial tests sensitivity to viewpoint. No building moved.</html>""")
    print(file.relative_to(ROOT))


def spacing(u, references, scale):
    fraction = (u[1] - u[0]) / (u[2] - u[0])
    miss = references[0] + fraction * (references[2] - references[0]) - references[1]
    return fraction, miss, miss / scale


def displaced(mark, d):
    """Follow the centreline of the piers, including the tangents at both ends.
    Refer to fronts.py, SOUTH. A round pier sits .225 m back from the masonry."""
    k = 1.058
    a, b, c = k * np.array([[1.80, -14.87], [15.64, -15.94], [14.34, -1.62]])
    u, v = b - a, c - b
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
    turn = np.arccos(u @ v)
    r = 2.4 * k
    p = b - u * (r * np.tan(turn / 2))
    center = p + [-u[1] * r, u[0] * r]
    r -= 0.225

    def arc(s):
        t = np.arctan2(-u[0], u[1]) + s / r
        return center + np.array([np.cos(t), np.sin(t)]) * r

    def point(s):
        if s < 0:
            return arc(0) + s * u
        if s > r * turn:
            return arc(r * turn) + (s - r * turn) * v
        return arc(s)

    w = mark[:2] - center
    s = r * (np.arctan2(w[1], w[0]) - np.arctan2(-u[0], u[1]))
    assert 0 <= s <= r * turn and np.linalg.norm(point(s) - mark[:2]) < 0.001
    return mark + np.r_[point(s + d) - point(s), 0]


def plants(M):
    theta, _, _, leave = orbit("SE", M)
    for deg in [0.0, theta, min(leave), max(leave)]:
        view = map_print("SE", M, deg)[0]
        baseline = np.array(
            [vertical(M[label], view, y)[0] for label, x, y in READ["SE"]]
        )
        actual = np.array([x for _, x, _ in READ["SE"]])
        print("Change in u and relative miss for an arc move, orbit", round(deg, 3))
        for i, (label, x, y) in enumerate(READ["SE"][:2]):
            for d in [-0.26, 0.0, 0.26]:
                q = displaced(M[label], d)
                assert np.isclose(np.linalg.norm(M[label] - q), abs(d), atol=0.001)
                u = baseline.copy()
                u[i] = vertical(q, view, y)[0]
                print(
                    label,
                    d,
                    np.round([u[i] - baseline[i], spacing(u, actual, 1)[1]], 2),
                )


def trial_spacing(M):
    key = "SE"
    theta, _, _, leave = orbit(key, M)
    print(
        "SE pier intervals, model minus observed intervals, fraction, local u miss and equivalent metres"
    )
    for deg in [0, theta, min(leave), max(leave)]:
        view = map_print(key, M, deg, True)[0]
        q = np.array([vertical(M[label], view, y) for label, x, y in READ[key]])
        u = q[:, 0]
        x = np.array([x for _, x, _ in READ[key]])
        f, du, dm = spacing(u, x, q[1, 1])
        print(np.round([deg, *np.diff(u), *(np.diff(u) - np.diff(x)), f, du, dm], 3))


def test(M):
    # Known crop and rotation, also a collapsed baseline.
    x = np.array([[0, 1], [2, 4], [-6, 3], [2, 6]], float)
    y = x @ np.array([[1.0, 0.5], [-0.5, 1.0]]) + [7.0, -31.0]
    A, b = similarity(x, y)
    assert np.allclose(x @ A + b, y)
    try:
        similarity(x * 0, y)
    except ValueError:
        pass
    else:
        raise AssertionError("Degenerate points accepted")
    # A shift of all three cannot move the middle relatively. A displacement
    # of the middle alone must survive the endpoint comparison.
    spans = np.array([200, 400, 600])
    for delta in [-0.26, 0, 0.26]:
        changed = spans + [0, 50 * delta, 0]
        assert abs(spacing(changed + 75, spans + 20, 50)[2] - delta) < 1e-7
    # Compare to the old printed view independently of our saved data file.
    for key in PRINTS:
        view = camera(key)
        q, pp = view(np.array([[0, 0, 0], [0, 0, 2]]))
        assert np.isclose(q[0, 0], q[1, 0]) and np.isclose(q[0, 1] - q[1, 1], 2 * pp[0])
    assert abs(camera("NE")(M["N2"])[0][0, 0] - 891.2) < 0.5
    assert abs(camera("NE")(M["N1"])[0][0, 0] - 752.0) < 0.5


if __name__ == "__main__":
    if "--measure" in sys.argv:
        measure()
    else:
        points = model()
        test(points)
        for k in PRINTS:
            compare(k, points)
            if "--overlay" in sys.argv:
                overlay(k, points)
        trial_spacing(points)
        plants(points)
