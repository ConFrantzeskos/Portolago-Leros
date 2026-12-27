"""1940 withheld market trial with the existing oblique solver.
Replay on the measured town of dc8c446. No town or raster files needed.
"""

from pathlib import Path
import runpy
import tomllib
import sys
import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[5]
C = runpy.run_path(str(HERE.with_name("camera.py")))
M = runpy.run_path(str(HERE.with_name("market-prints.py")))["model"]()
PLACES = tomllib.loads((ROOT / "pipeline/vision/canon/places.toml").read_text())
ZERO = np.array([2800.0, -3900.0, 0.0])


# Sheet coordinates, height over local datum, observed pixel centres.
# The full market is held out. Other checks use facing buildings.
def world(k, q):
    row = PLACES[k]
    a = np.deg2rad(row["turn"])
    s, c = np.sin(a), np.cos(a)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    origin = np.array([*row.get("drawn_on", row["sheet"]), 0.0])
    return (
        np.einsum("...j,ij->...i", np.asarray(q) - origin, R)
        + np.r_[row["grid"], row["level"]]
        - ZERO
    )


def solve(rows):
    X = np.array([world(k, p) for name, k, p, uv in rows])
    U = np.array([uv for name, k, p, uv in rows], float)
    p = C["solve"](X, U)
    return p, C["project"](X, p) - U


def part(name, site, z, marks):
    return [
        (name + str(i), site, (x, y, z), (u, v)) for i, (x, y, u, v) in enumerate(marks)
    ]


Q = "querini"
CONTROL = (
    part(
        "Customs",
        "customs",
        8.0,
        [
            (0, 16.9, 318, 806),
            (22.4, 16.9, 245, 967),
            (22.4, 0, 29, 965),
            (0, 7.25, 192, 805),
            (7.25, 0, 88, 850),
        ],
    )
    + part(
        "West",
        Q,
        9.55,
        [
            (2773.5, -3895.3, 574, 342),
            (2782.4, -3893.5, 605, 367),
            (2787.9, -3862.9, 837, 324),
        ],
    )
    + part("East", Q, 8.8, [(2851.8, -3891.8, 679, 692)])
    + part(
        "Corner",
        Q,
        9.20,
        [
            (2846.6, -3917.2, 408, 685),
            (2849.5, -3903.1, 558, 688),
            (2837.4, -3900.4, 581, 618),
        ],
    )
    + part(
        "Turret",
        Q,
        8.75,
        [
            (2844.6, -3846.1, 1135, 602),
            (2850.6, -3838.3, 1237, 621),
            (2843.7, -3826.0, 1330, 575),
        ],
    )
    + part("Hotel", "hotel", 13.96 * 0.945, [(43.02, -2.62, 488, 113)])
    + part("Hall", "townhall", 13 * 0.945, [(32.5, 27.85, 514, 58)])
)

# Separate near-edge and lateral marks before any market prediction.
# Dual boundaries are intentionally left separate. Use the rolled drip and
# first bright ledge below the roof. Never choose the closer one after fitting.
CAP = [
    ("capWS", 814.5, 57.5),
    ("capWN", 876.0, 47.5),
    ("capEN", 895.0, 59.5),
    ("capES", 833.0, 70.5),
]
# name, measured model radius and height, left and right, near, far
RIMS = [
    ("outer", 15.170, 5.522, 834.5, 1063.7, 240.0, None),
    ("middle", 9.704, 6.682, 875.0, 1021.0, 214.5, None),
    ("upper", 7.800, 7.512, 890.0, 1008.0, 203.3, None),
    ("opening", 6.348, 8.259, 902.0, 994.0, 193.0, 163.0),
]
EXTRA = part(
    "island",
    Q,
    9.0,
    [
        (2789.6, -3851.2, 974, 362),
        (2789.4, -3843.9, 1034, 355),
        (2784, -3834.6, 1099, 331),
        (2773, -3835.9, 1066, 293),
    ],
) + part("terrace", Q, 8.60, [(2803, -3861.4, 906, 427), (2817.5, -3860.2, 941, 486)])


def fitset():
    # West2 was associated across two levels, the rearward ridge above the terrace.
    return [row for row in CONTROL if row[0] != "West2"]


BASES = [
    ("drum", 15.121, 3.43, 254.0),
    ("middle", 9.649, 5.29, 225.5),
    ("upper", 7.745, 6.68, 207.5),
]


def shapes(p, bases=False):
    def project(pts):
        xyz = world("market", np.array(pts))
        R, eye = C["camera"](p)
        dep = np.einsum("ij,j->i", xyz - eye, R[2])
        assert (dep > 0).all()
        pp = p[-1] / dep
        # Keep the original projection. Small batches avoid Accelerate warnings
        # on long, thin array multiplies.
        result = np.vstack(
            [C["project"](xyz[i : i + 24], p) for i in range(0, len(xyz), 24)]
        )
        assert np.isfinite(result).all()
        return result, pp

    yield "cap", *project([M[name] for name, *_ in CAP])
    t = np.linspace(0.0, 2 * np.pi, 1441)
    for name, r, h, *_ in BASES if bases else RIMS:
        yield name, *project(np.c_[r * np.cos(t), r * np.sin(t), t * 0 + h])


def compare(p, verbose=True):
    geom = iter(shapes(p))
    _, uv, pp = next(geom)
    cap = uv - np.array([m[1:] for m in CAP])
    if verbose:
        for i, (label, *_) in enumerate(CAP):
            print(
                label,
                "where, resid, plane m",
                np.round([*uv[i], *cap[i], *(cap[i] / pp[i])], 2),
            )
    out = [*cap.ravel()]
    for record, (name, uv, pp) in zip(RIMS, geom):
        assert name == record[0]
        i = np.array(
            [
                np.argmin(uv[:, 0]),
                np.argmax(uv[:, 0]),
                np.argmax(uv[:, 1]),
                np.argmin(uv[:, 1]),
            ]
        )
        j = np.array([0, 0, 1, 1])
        n = 4 if record[-1] is not None else 3
        pred = uv[i, j][:n]
        resid = pred - record[3 : 3 + n]
        out.extend(resid)
        if verbose:
            print(
                name,
                "L R near [far]",
                pred.round(2),
                "err",
                resid.round(2),
                "m",
                (resid / pp[i[:n]]).round(2),
                "width err",
                round(resid[1] - resid[0], 2),
            )
    return np.array(out)


def rms(d):
    return np.sqrt(np.mean(np.sum(d * d, axis=1)))


def record(p):
    layers = list(shapes(p))
    bases = list(shapes(p, True))[1:]
    for (name, uv, pp), (_, r, h, y) in zip(bases, BASES):
        i = uv[:, 1].argmax()
        print(
            name,
            "base y, err, m",
            np.round([uv[i, 1], uv[i, 1] - y, (uv[i, 1] - y) / pp[i]], 3),
        )
    cap = np.array([M[k] for k, *_ in CAP])
    print("effect of height at tower in pixels")
    for z in (19.5, 19.85, 20.30):
        a = cap.copy()
        a[:, 2] = z
        uv = C["project"](world("market", a), p)
        print(z, (uv - layers[0][1]).mean(0).round(2))

    def xy(obs):
        return np.asarray(obs, float)

    v = xy([m[1:] for m in CAP])
    discrepancies = layers[0][1] - v
    print(
        "cap rms and centroid-removed rms",
        rms(discrepancies),
        rms(discrepancies - discrepancies.mean(0)),
    )
    obs = xy([m[3:5] for m in RIMS])
    widths = np.diff(obs).ravel()
    predicted = np.asarray([np.ptp(q[:, 0]) for _, q, _ in layers[1:]])
    scales = predicted / widths
    print(
        "widths pred vs read and relative errors normalised by the outer ring",
        np.round(np.c_[predicted, widths, scales / scales[0] - 1], 4),
    )
    if "--overlay" not in sys.argv:
        return
    import hashlib
    import os

    photo = ROOT / "film/site/archive/aerial.jpg"
    assert (
        hashlib.sha256(photo.read_bytes()).hexdigest()
        == "38f44097d52d252eae9fa8b14779e6e81b81262afebb88a3714a6d8d09e5e425"
    )
    out = ROOT / "work/market-edges"
    out.mkdir(parents=True, exist_ok=True)

    def line(curve):
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y in curve)
        return f'<polyline points="{points}"/>'

    polylines = ""
    for label, uv, pp in layers + bases:
        if label == "cap":
            uv = uv[[0, 1, 2, 3, 0]]
        else:
            uv = uv[::4]
        polylines += line(uv)
    marks = (
        [m[1:] for m in CAP]
        + [(949.0, m[5]) for m in RIMS]
        + [(949.0, m[3]) for m in BASES]
        + [(949.0, 163.0)]
    )
    pts = "".join(f'<circle cx="{x}" cy="{y}" r="2"/>' for x, y in marks)
    html = f"""<!doctype html><meta charset=utf-8><title>Market held out · 1940</title>
 <style>body{{margin:0;font:16px system-ui}}#base{{position:relative}}svg{{position:absolute;inset:0}}
 #hide:checked ~ div .lines,#marks:not(:checked) ~ div .points{{display:none}}</style>
 <input type=checkbox id=hide><label for=hide>Photograph only</label>
 <input type=checkbox id=marks><label for=marks>Reader's height and corner marks</label>
 <div id=base><img width=1610 height=1064 src="{os.path.relpath(photo, out)}" alt="Portolago from the air">
 <svg width=1610 height=1064 viewBox="-.5 -.5 1610 1064" fill="none">
 <g class=lines><g stroke="white" stroke-width="1.9">{polylines}</g><g stroke="#333" stroke-width=".8">{polylines}</g></g>
 <g class=points stroke="#b52b10">{pts}</g></svg></div>
 Greys show the tower coping, lips, opening and bases of the steps. The far arcs continue through the tower. No adjustment on the market.</html>"""
    (out / "market40.html").write_text(html)


def test():
    assert all(k != "market" for _, k, _, _ in CONTROL + EXTRA)
    known = np.array([7.0, 23.0, 275.0, 9.0, 29.0, -1.0, 2500.0])
    X = np.array([world(k, p) for _, k, p, _ in fitset()])
    u = C["project"](X, known)
    recovered = C["solve"](X, u)
    assert np.allclose(recovered, known, atol=1e-5)
    assert np.max(abs(compare(known, False) - compare(recovered, False))) < 1e-5
    # Shifting the market grid by a metre must be visible to this test.
    p = PLACES["market"]["grid"]
    before = compare(known, False)
    try:
        PLACES["market"]["grid"] = [p[0], p[1] + 1.0]
        assert np.min((compare(known, False) - before)[:8:2]) > 6
    finally:
        PLACES["market"]["grid"] = p


if __name__ == "__main__":
    test()
    p, err = solve(fitset())
    print(
        "pose",
        p.round(4),
        "RMS",
        rms(err).round(2),
        "first RMS",
        rms(solve(CONTROL)[1]).round(2),
    )
    print("eye", (C["camera"](p)[1] + ZERO).round(2))
    z = compare(p)
    record(p)
    extras = []
    for mark, k, q, ref in EXTRA:
        delta = C["project"](world(k, [q]), p)[0] - ref
        extras.append(delta)
        print(mark, "err", delta.round(2))
    print("other six RMS", rms(np.array(extras)))
    groups = ["Customs", "West", "Turret", "Hotel", "Hall", "Corner", "East"]
    for name in groups + ["all"]:
        sub = (
            [row for row in fitset() if not row[0].startswith(name)]
            if name != "all"
            else CONTROL
        )
        pose, e = solve(sub)
        case = compare(pose, False)
        move = case - z
        diam = np.array([r[4] - r[3] for r in RIMS])
        ratio = 1 + (case[9:20:3] - case[8:19:3]) / diam
        print(
            "alternate tower error and normalized rim widths",
            np.round(np.r_[case[:8].reshape(4, 2).mean(0), ratio / ratio[0]], 4),
        )
        print(
            name,
            "residual, max change, outer dWidth",
            np.round([rms(e), abs(move).max(), move[9] - move[8]], 2),
        )
