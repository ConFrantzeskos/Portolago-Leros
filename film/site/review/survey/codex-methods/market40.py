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
    overlay(p, layers, bases)


def observations():
    return np.array(
        [x for _, *p in CAP for x in p]
        + [x for row in RIMS for x in row[3:] if x is not None]
        + [row[3] for row in BASES]
    )


def transform(uv, params):
    # A single orientation-preserving similarity in print coordinates.
    # The raster, grid, lens and measurements are never changed.
    a, b, x, y = params
    u, v = (uv - C["CENTER"]).T
    return C["CENTER"] + np.column_stack((a * u - b * v + x, b * u + a * v + y))


def readings(curves, params):
    cap, *edges = [transform(uv, params) for uv in curves]
    values = list(cap.ravel())
    for row, uv in zip(RIMS, edges):
        values.extend([uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].max()])
        if row[-1] is not None:
            values.append(uv[:, 1].min())
    values.extend(uv[:, 1].max() for uv in edges[len(RIMS) :])
    return np.asarray(values)


IDENTITY = np.array([1.0, 0.0, 0.0, 0.0])


def fit_outline(curves, picks, rim_only=False):
    from scipy.optimize import least_squares

    if rim_only:
        # Scale and translation from the outer left, right and near edge alone.
        lo, hi, near = readings(curves, IDENTITY)[8:11]
        left, right, bottom = picks[8:11]
        a = (right - left) / (hi - lo)
        x, y = (
            np.array([left, bottom])
            - C["CENTER"]
            - a * (np.array([lo, near]) - C["CENTER"])
        )
        return np.array([a, 0.0, x, y])

    # Tower roof corners and three outer lip coordinates. Re-evaluate the
    # silhouettes after turning. All thirteen other coordinates stay out.
    def residual(params):
        return readings(curves, params)[:11] - picks[:11]

    fit = least_squares(residual, IDENTITY, x_scale="jac")
    if not fit.success or not np.isfinite(fit.x).all() or fit.x[0] <= 0:
        raise ArithmeticError("Invalid outline registration")
    return fit.x


def outline_test(curves, picks):
    before = [q.copy() for q in curves]
    for only in [False, True]:
        planted = np.array([1.012, 0 if only else -0.025, 3.75, -1.25])
        target = readings(curves, planted)
        target[11:] += 12
        if only:
            target[0:8] -= 8
        recovered = fit_outline(curves, target, only)
        np.testing.assert_allclose(recovered, planted, atol=1e-8, rtol=0)
        residual = readings(curves, recovered) - target
        np.testing.assert_allclose(residual[11:], -12, atol=1e-7)
        if only:
            np.testing.assert_allclose(residual[:8], 8, atol=1e-7)
    for u, v in zip(curves, before, strict=True):
        np.testing.assert_array_equal(u, v)
    assert len(picks) == 24


def arc_segments(uv):
    # From left to right along the near half of the projected rim. The
    # reverse side of the mathematical circle is optional in the viewer.
    v = uv[:-1]
    lo, hi, near = v[:, 0].argmin(), v[:, 0].argmax(), v[:, 1].argmax()
    a = np.roll(v, -lo, axis=0)
    k = (hi - lo) % len(v)
    parts = [a[: k + 1], np.vstack((a[k:], a[0]))]
    if (near - lo) % len(v) > k:
        parts.reverse()
    assert parts[0][:, 1].max() == uv[:, 1].max()
    return parts


def lines(curves, params):
    def trace(q, cls, stride=4):
        sampled = np.vstack((q[:-1:stride], q[-1]))
        points = " ".join(f"{x:.3f},{y:.3f}" for x, y in sampled)
        return f'<polyline class="{cls}" points="{points}"/>'

    cap, *edges = [transform(uv, params) for uv in curves]
    result = [trace(np.vstack((cap, cap[0])), "cap", 1)]
    for i, uv in enumerate(edges):
        if i == len(RIMS) - 1:
            result.append(trace(uv, "opening"))
            continue
        group = "foot" if i >= len(RIMS) else "lip"
        front, back = arc_segments(uv)
        result.extend((trace(front, group), trace(back, group + " back")))
    return "".join(result)


def kerb_view(survey):
    # Fixed registration in the builder's frame. No camera fit or alignment
    # in this pass. World and sheet both use the current Mercato origin.
    frame = tomllib.loads((ROOT / "pipeline/vision/canon/frame.toml").read_text())
    c = frame["sources"]["oblique_1940"]["camera"]
    assert frame["sources"]["oblique_1940"]["picture"] == "film/site/archive/aerial.jpg"
    pose = np.array(
        [
            c["east"],
            c["north"],
            c["height"],
            c["azimuth"],
            -c["down"],
            c["roll"],
            c["focal"],
        ]
    )
    centre = np.array(c["centre"])

    def direct(pts, delta=0.0):
        xyz = world("market", np.array(pts)) + ZERO
        xyz[:, 2] += delta
        uv, d = survey["project"](pose, xyz, centre)
        assert min(d) > 0
        uv[:, 1] = centre[1] + (uv[:, 1] - centre[1]) * c["stretch"]
        return uv

    cap = [M[name] for name, *_ in CAP]
    curves = [direct(cap)]
    phase = np.linspace(0.0, 2 * np.pi, 1441)
    for _, r, h, *_ in RIMS + BASES:
        curves.append(
            direct(np.c_[r * np.cos(phase), r * np.sin(phase), phase * 0 + h])
        )
    print(
        "kerb height sensitivity per metre",
        np.mean(direct(cap, 1.0) - curves[0], axis=0).round(3),
    )
    return curves


def view_data(p, layers, bases):
    curves = [uv for _, uv, _ in layers + bases]
    obs = observations()
    outline_test(curves, obs)
    raw = readings(curves, IDENTITY) - obs
    np.testing.assert_allclose(raw[:21], compare(p, False), atol=1e-8, rtol=0)
    # An independent prediction in the same native print coordinates.
    # The square sees this market in other exposures only. No 2D fit.
    survey = runpy.run_path(str(HERE.with_name("square-joint.py")))
    _, _, v = survey["withhold_market"]()
    predicted = survey["original_view"](v)
    for name, profile, params in (
        ("local", curves, fit_outline(curves, obs)),
        ("rim", curves, fit_outline(curves, obs, True)),
        ("town", curves, IDENTITY),
        ("survey", predicted, IDENTITY),
        ("kerb", kerb_view(survey), IDENTITY),
    ):
        diff = readings(profile, params) - obs
        errors = diff[:8].reshape(-1, 2)
        values = dict(
            tower=rms(errors),
            outer=max(abs(diff[8:11])),
            steps=max(abs(diff[11:17])),
            gap=max(abs(diff[17:21])),
            base=max(abs(diff[21:])),
        )
        print(
            name,
            "a b shift from print centre",
            params.round(7),
            "scale turn",
            np.hypot(*params[:2]),
            np.degrees(np.arctan2(params[1], params[0])),
        )
        print(
            "cap mean",
            errors.mean(0).round(3),
            {k: round(float(v), 3) for k, v in values.items()},
        )
        print("all coordinates", diff.round(3))
        yield name, params, values, lines(profile, params)


def overlay(p, layers, bases):
    import hashlib
    import os
    from string import Template

    views = list(view_data(p, layers, bases))
    if "--overlay" not in sys.argv:
        return
    photo = ROOT / "film/site/archive/aerial.jpg"
    assert (
        hashlib.sha256(photo.read_bytes()).hexdigest()
        == "38f44097d52d252eae9fa8b14779e6e81b81262afebb88a3714a6d8d09e5e425"
    )
    proof = ROOT / "film/site/review/evidence/town-1940.jpg"
    # Keep the optional red overlay pinned to the proof for this camera.
    # A later plate must be reviewed before its marks enter the comparison.
    checked = (
        proof.exists()
        and hashlib.sha256(proof.read_bytes()).hexdigest()
        == "7cf9ff76b7d4f096c2fe4231bf8d3a19ff39d98067e5b82c85a0196dbe39b222"
    )
    out = ROOT / "work/market-edges"
    out.mkdir(parents=True, exist_ok=True)
    rows = dict(
        proof_image=(
            '<image id="builder" x="-.5" y="-.5" width="1610" height="1064" '
            f'href="{os.path.relpath(proof, out)}"/>'
            if checked
            else ""
        ),
        proof_controls="" if checked else "hidden",
    )
    paths = ""
    for name, params, values, drawing in views:
        paths += f'<g id="{name}" class="view">{drawing}</g>'
        rows[name + "_scale"] = f"{np.hypot(*params[:2]):.5f}"
        rows[name + "_turn"] = f"{np.degrees(np.arctan2(params[1], params[0])):.2f}"
    labels = {
        "tower": "Tower corners",
        "outer": "Outer rim",
        "steps": "Two steps",
        "gap": "Opening",
        "base": "Lower edges",
    }
    rows["table"] = "".join(
        f'<tr><th scope="row">{label}</th>'
        + "".join(
            f'<td class="col-{name}">{v[key]:.2f}</td>' for name, _, v, _ in views
        )
        + "</tr>"
        for key, label in labels.items()
    )
    marks = (
        [m[1:] for m in CAP]
        + [(949.0, m[5]) for m in RIMS]
        + [(949.0, m[3]) for m in BASES]
        + [(949.0, 163.0)]
    )
    pts = "".join(f'<circle cx="{x}" cy="{y}" r="1.8"/>' for x, y in marks)
    html = Template(HERE.with_suffix(".html.in").read_text()).substitute(
        photo=os.path.relpath(photo, out), paths=paths, marks=pts, **rows
    )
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
