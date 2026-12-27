"""Reproject the square at c7764ac. Run with Python 3.12, NumPy and SciPy.
No target points enter the camera fit. No source photograph is needed for replay.
"""

import csv
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares
from camera import camera

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[5] / "pipeline/vision"))
import canon  # noqa: E402
import survey  # noqa: E402

CENTRE = np.array([415.5, 205.5])


def world(site, points):
    a = np.array([survey.true(site, q) for q in points])
    return np.column_stack(
        (canon.on_grid(site, a[:, :2]), a[:, 2] + canon.place(site)["level"])
    )


def project(p, xyz, centre=CENTRE):
    # Use the same basis as camera.py. Heading in p is clockwise from north.
    basis, _ = camera([0, 0, 0, p[3] - 270, -p[4], p[5], p[6]])
    local = np.einsum("ij,kj->ik", np.atleast_2d(xyz) - p[:3], basis)
    return centre + p[6] * local[:, :2] / np.maximum(local[:, 2:], 0.01), local[:, 2]


def controls():
    with HERE.with_suffix(".csv").open() as f:
        rows = list(csv.DictReader(f))
    xyz = np.array([[float(r[k]) for k in ["x", "y", "z"]] for r in rows])
    xyz[:, 2] += 0.12
    obs = np.array([[float(r[k]) for k in ["u", "v"]] for r in rows])
    fit = np.array([r["use"] == "fit" for r in rows])
    assert np.sum(~fit) >= max(4, len(rows) / 3)
    return world("townhall", xyz), obs, fit


def solve(xy, obs, centre=CENTRE, initial=None):
    if initial is None:
        initial = [2710, -3930, 3, 336, 8, 0, 570]
    params = least_squares(
        lambda p: (project(p, xy, centre)[0] - obs).ravel(),
        initial,
        x_scale="jac",
        max_nfev=1000,
        bounds=(
            [2680, -4070, 0, 270, -30, -20, 100],
            [2850, -3898, 12, 395, 40, 20, 2400],
        ),
    )
    assert params.success and not params.active_mask.any(), params
    return params.x


def targets(p, centre=CENTRE, shift=False):
    # Crown profile, z=13.96 - .03 + .30 and the upper lip 5 cm outside the face.
    h = np.array(
        [
            [x, y, z]
            for z in (14.23, 0)
            for x, y in ((44.47, 6.45), (35.87, 6.45), (35.87, -2.15), (44.47, -2.15))
        ]
    )
    hotel = world("hotel", h)
    theta = np.linspace(0, np.pi, 1801)
    c = np.column_stack(
        (
            -7.94 + 8.20 * np.cos(theta),
            32 + 8.20 * np.sin(theta),
            np.full_like(theta, 11.80),
        )
    )
    drum = world("cinema", c)
    if shift:
        hotel[:, :2] += [2705.5, -3901.0] - hotel[0, :2]
        drum[:, :2] += [2759.0, -3921.4] - drum[900, :2]
    uv, dep = project(p, drum, centre)
    assert np.all(dep > 0), dep.min()
    idx = [np.argmin(uv[:, 0]), 900, np.argmax(uv[:, 0]), np.argmin(uv[:, 1])]
    # Extra fixed marks if identifiable. The outer edge of the cinema
    # canopy spans +/-0.635 radians from the middle of the drum.
    lights = world(
        "hotel", [(35.92, 2.05, 12.45), (40.17, 6.4, 5.49), (40.17, 6.4, 8.55)]
    )
    lights[:, :2] += hotel[0, :2] - world("hotel", h[:1])[0, :2]
    canopy = world(
        "cinema",
        [
            (-7.94 + 9.60 * np.sin(a), 32 + 9.60 * np.cos(a), 4.55)
            for a in (0.635, 0, -0.635)
        ],
    )
    canopy[:, :2] += drum[900, :2] - world("cinema", c[900:901])[0, :2]
    pos = np.vstack((hotel, drum[idx], lights, canopy))
    return pos, *project(p, pos, centre)


def rms(v):
    return np.sqrt((v**2).sum(axis=1).mean())


# Dark silhouette in the visible upper left. Columns beneath the flag and the
# ambiguous low stretch at left omitted. This is a diagnostic, not a control.
RIDGE = np.array(
    [
        (70, 218),
        (85, 215),
        (100, 212),
        (115, 210),
        (130, 206),
        (145, 203),
        (160, 204),
        (175, 202),
        (190, 201),
        (205, 201),
        (220, 199),
        (235, 196),
        (248, 197),
    ]
)


def terrain():
    from heights import surface

    sys.path.insert(0, str(HERE.parents[5] / "pipeline/atlas"))
    from grid import utm

    h, geo = surface(HERE.parents[5] / "data/island/copernicus/leros-dsm.tif")

    def poly(e, n):
        a, b = e / 5000, n / 5000
        return np.stack(np.broadcast_arrays(a, b, a**2, a * b, b**2, 1.0), axis=-1)

    def nodes(samples):
        rc = np.array([(r, c) for r in samples for c in samples])
        return poly(*np.array([utm(*geo(r, c)) for r, c in rc]).T), rc

    inv = np.linalg.lstsq(*nodes(np.arange(0, 540, 60)), rcond=None)[0]
    s, t = nodes(np.arange(15, 540, 30))
    assert abs(np.einsum("ij,jk->ik", s, inv) - t).max() < 0.01
    return h, lambda e, n: np.einsum("...i,ij->j...", poly(e, n), inv)


def skyline(p, ground, centre=CENTRE):
    from scipy.ndimage import map_coordinates

    h, grid = ground
    u, v = RIDGE.T.astype(float)
    basis, _ = camera([0, 0, 0, p[3] - 270, -p[4], p[5], p[6]])
    d = np.arange(300, 6001, 10)[None, :]
    # Follow the ray of each column. Iterate for small roll and pitch.
    for _ in range(4):
        xy = np.column_stack((u - centre[0], v - centre[1], np.full_like(u, p[6])))
        ray = np.einsum("ij,jk->ik", xy, basis)[:, :2]
        ray /= np.linalg.norm(ray, axis=1)[:, None]
        e = p[0] + d * ray[:, 0, None]
        n = p[1] + d * ray[:, 1, None]
        z = map_coordinates(h, grid(e, n), order=1, cval=-100.0)
        take = np.argmax((z - p[2]) / d, axis=1)
        pt = np.array([arr[np.arange(len(u)), take] for arr in (e, n, z)]).T
        q, _ = project(p, pt, centre)
        v = q[:, 1]
    assert abs(u - q[:, 0]).max() < 0.1
    return v - RIDGE[:, 1], d[0, take]


def alternatives(p, xyz, obs, fit):
    line = np.array(canon.line(canon.layer("edge")["lines"]["town_wall"]))
    line = line[(line[:, 0] >= 2700) & (line[:, 0] <= 2820)]

    def wall(e):
        return np.interp(e, *line.T)

    print("At free E, wall northing, to wall", wall(p[0]), wall(p[0]) - p[1])
    yield "free", p
    # Two points tied to recorded ground features. Allow the orientation, lens
    # and height above sea to float. For the promenade, vary easting too.
    for offset in (1.30,):

        def from_e(q, offset=offset):
            return np.r_[q[0], wall(q[0]) + offset, q[1:]]

        alt = least_squares(
            lambda q: (project(from_e(q), xyz[fit])[0] - obs[fit]).ravel(),
            p[[0, 2, 3, 4, 5, 6]],
            x_scale="jac",
        )
        assert alt.success
        yield "wall+" + str(offset), from_e(alt.x)
    for key in ("short", "main"):
        start, end = np.array(canon.layer("edge")["piers"][key]["pieces"][0]["line"])

        def on_pier(q, start=start, end=end):
            return np.r_[start + q[0] * (end - start), q[1:]]

        alt = least_squares(
            lambda q: (project(on_pier(q), xyz[fit])[0] - obs[fit]).ravel(),
            np.r_[0.5, p[2:]],
            bounds=([0, 1.0, 270, -30, -20, 100], [1, 5.0, 395, 40, 20, 2400]),
            x_scale="jac",
        )
        assert alt.success
        yield key, on_pier(alt.x)


def test_solver(xyz):
    # A synthetic view with a withheld pair and a point displaced in image right.
    known = np.array([2777.0, -3951.0, 2.5, 306.0, 5.0, 1.0, 1200.0])
    uv, depth = project(known, xyz)
    assert min(depth) > 0
    got = solve(xyz[:-2], uv[:-2], initial=known + [5, -3, 0.2, 2, -1, -0.5, 140])
    assert (
        np.max(np.abs(got - known)) < 1e-3
        and np.max(abs(project(got, xyz[-2:])[0] - uv[-2:])) < 0.001
    )
    right = camera([0, 0, 0, known[3] - 270, -known[4], known[5], known[6]])[0][0]
    q, _ = project(got, xyz + 0.90 * right)
    assert np.max(abs((q - uv)[:, 0] * depth / got[6] - 0.90)) < 1e-6


def sensitivity(xyz, obs, fit, p):
    readings = []
    for i in np.flatnonzero(fit):
        train = fit.copy()
        train[i] = False
        q = solve(xyz[train], obs[train], initial=p)
        pos, uv, depth = targets(q)
        readings.append(np.r_[q[:3], q[6], uv[[0, 8]].ravel()])
    print("Leave one fit point out. ENZ, lens, SW, drum left")
    print(np.round([np.min(readings, axis=0), np.max(readings, axis=0)], 2))
    for step in [[-40.0, 0.0], [40.0, 0.0], [0.0, -20.0], [0.0, 20.0]]:
        c = CENTRE + step
        q = solve(xyz[fit], obs[fit], c, p)
        print(
            "Principal point",
            c,
            "ENZ, lens, SW, drum left",
            np.round(np.r_[q[:3], q[6], targets(q, c)[1][[0, 8]].ravel()], 2),
        )


def main():
    np.set_printoptions(linewidth=116, suppress=True)
    xyz, obs, fit = controls()
    test_solver(xyz[fit])
    p = solve(xyz[fit], obs[fit])
    uv, depth = project(p, xyz)
    diff = uv - obs
    assert np.all(depth > 0)
    print(
        "Camera ENZ, heading up roll f",
        p,
        "HFOV",
        np.degrees(2 * np.arctan(416 / p[6])),
    )
    print("Fit and held radial RMS", rms(diff[fit]), rms(diff[~fit]))
    print("Held u v, offsets, radial pixels, transverse m")
    print(
        np.round(
            np.column_stack(
                (
                    uv,
                    diff,
                    np.linalg.norm(diff, axis=1),
                    np.linalg.norm(diff, axis=1) * depth / p[6],
                )
            )[~fit],
            2,
        )
    )
    for shift in [False, True]:
        pos, uv, depth = targets(p, shift=shift)
        print("Sealed translation?", shift, "ENZ, uv, depth, px per m")
        print(np.round(np.column_stack((pos, uv, depth, p[6] / depth)), 2))
    sensitivity(xyz, obs, fit, p)
    ground = terrain()
    for name, q in alternatives(p, xyz, obs, fit):
        err = project(q, xyz)[0] - obs
        skyline_error, range_m = skyline(q, ground)
        print(
            name,
            np.round(q, 2),
            np.round(
                [rms(err[fit]), rms(err[~fit]), np.sqrt(np.mean(skyline_error**2))], 2
            ),
        )
        print("ridge", np.round(skyline_error, 1), range_m.min(), range_m.max())
        if name == "main":
            continue
        print(
            "SW,SE,NE,drum left,tip",
            np.round(targets(q)[1][[0, 1, 2, 8, 9]].ravel(), 1),
        )


if __name__ == "__main__":
    main()
