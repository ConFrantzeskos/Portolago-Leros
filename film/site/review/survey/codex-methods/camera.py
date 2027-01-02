"""Leros blind camera trial. Standalone numerical replay, no network or raster copies.

python3.12 -B camera.py > camera.csv
Requires numpy and scipy. Diagnostics to stderr, point comparisons to stdout.
Image (u,v) runs right and down, zero-based. See camera.md for provenance.
"""

import csv
import sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares, minimize_scalar

CENTER = np.array([804.5, 531.5])
ORIGIN = np.array([550.0, 390.0])
SCALE = np.array([1.58, 1.58])
LIMIT = 0.5  # m. A conditional discrepancy, not a ground survey.

# Roof readings from Raspollini, printed p.59, PDF p.30, image object 368,
# native 883 by 502. Name, u, v, trial z, u1940, v1940. N1..5 run west
# to east on the long north parapet. Qs W1..2 run south from its NW corner.
CONTROLS = (
    ("M NE", 540, 292, 4.5, 1104, 231),
    ("M SE", 541, 342, 4.5, 868, 280),
    ("M SW", 477, 340, 4.5, 780, 154),
    ("M oculus", 516, 317, 8, 944, 179),
    ("M tower SW", 484, 337, 19.5, 815, 59),
    ("M tower NE", 495, 321, 19.5, 894, 64),
    ("M upper NW", 478, 292, 9.5, 983, 99),
    ("Qn SW", 564, 410, 8, 573, 342),
    ("Qn SE", 684, 429, 8, 679, 692),
    ("Qn E seam", 699, 395, 8, 932, 696),
    ("Qn NW", 560, 362, 8, 810, 296),
    ("Qn N1", 577, 364, 8, 830, 324),
    ("Qn N2", 598, 366, 8, 869, 368),
    ("Qn N3", 620, 369, 8, 906, 427),
    ("Qn N4", 642, 371, 8, 939, 486),
    ("Qn N5", 665, 374, 8, 982, 557),
    ("Qs NW", 563, 427, 8, 485, 362),
    ("Qs NE", 676, 445, 8, 558, 688),
    ("Qs E seam", 668, 461, 8, 410, 685),
    ("Qs S seam", 623, 482, 8, 220, 548),
    ("Qs W seam", 589, 473, 8, 248, 451),
    ("Qs W1", 566, 441, 8, 414, 372),
    ("Qs W2", 568, 458, 8, 322, 395),
)
# Modern outer pale paving edge proxies. Measurements at 6x inspection,
# origin (365,410). This cubic is a local interpolator for the transfer only.
WALL = np.array(
    [
        [0, 194],
        [180, 200],
        [360, 212],
        [517, 236],
        [683, 276],
        [832, 324],
        [997, 377],
        [1142, 445],
        [1270, 494],
    ]
) / 6 + [365, 410]
ROWS = np.array([160, 200, 265, 310, 365, 400, 438])
DARK_EDGE = np.array([209, 213, 211, 203, 184, 171, 155])


def log(*a):
    print(*a, file=sys.stderr)


def local(uv, z, scale=SCALE, origin=ORIGIN):
    xy = (np.atleast_2d(uv) - origin) / (np.array(scale) * [1, -1])
    return np.column_stack((xy, np.broadcast_to(z, len(xy))))


def camera(p):
    x, y, distance, heading, tilt, roll, f = p
    a, b, c = np.deg2rad([heading, tilt, roll])
    right = np.array([np.sin(a), np.cos(a), 0])
    forward = np.array([-np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), -np.sin(b)])
    down = np.cross(forward, right)
    R = np.vstack(
        (
            np.cos(c) * right - np.sin(c) * down,
            np.sin(c) * right + np.cos(c) * down,
            forward,
        )
    )
    return R, np.array([x, y, 0]) - distance * forward


def project(X, p):
    R, loc = camera(p)
    q = (X - loc) @ R.T
    return CENTER + p[-1] * q[:, :2] / q[:, 2:3]


def on_plane(uv, z, p):
    R, loc = camera(p)
    offsets = (np.atleast_2d(uv) - CENTER) / p[-1]
    rays = np.column_stack((offsets, np.ones(len(offsets)))) @ R
    return loc + rays * ((z - loc[2]) / rays[:, 2])[:, None]


def solve(X, U):
    def error(p):
        return (project(X, p) - U).ravel()

    result = least_squares(
        error,
        (30, 0, 300, 0, 30, 0, 2100),
        x_scale="jac",
        bounds=(
            [-200, -200, 80, -40, 1, -30, 400],
            [200, 200, 2000, 40, 89, 30, 14000],
        ),
        ftol=1e-13,
        xtol=1e-13,
    )
    if not result.success or np.any(result.active_mask):
        raise ArithmeticError("Fit unstable or at boundary")
    return result.x


def left_tangent(curve):
    result = minimize_scalar(
        lambda a: curve(a)[0],
        bounds=(0, np.pi),
        method="bounded",
        options={"xatol": 1e-12},
    )
    if not result.success:
        raise ArithmeticError("Failed to find tangent")
    return result.x, curve(result.x)


def row_crossings(uv, rows, project_one):
    spline = CubicSpline(*uv.T)

    def image(u):
        return project_one([u, float(spline(u))])

    if not np.all(np.diff([image(u)[1] for u in uv[:, 0]]) > 0):
        raise ArithmeticError("Not monotone in image rows")
    roots = [brentq(lambda u: image(u)[1] - v, uv[0, 0], uv[-1, 0]) for v in rows]
    return np.array([image(u) for u in roots])


def known():
    # Closed-form independent projection. 250 m range due west, 30 degrees down.
    X = np.array(
        [
            [0, 0, 0],
            [10, 20, 0],
            [-10, 30, 0],
            [-30, -20, 10],
            [25, -15, 10],
            [0, 0, 20],
            [-50, 10, 5],
            [40, -25, 0],
        ]
    )
    x, y, z = X.T
    U = (
        CENTER
        + 2000
        * np.column_stack((y, 0.5 * x - np.sqrt(3) / 2 * z))
        / (250 - np.sqrt(3) / 2 * x - 0.5 * z)[:, None]
    )
    p = solve(X, U)
    for actual, expected in (
        (p, [0, 0, 250, 0, 30, 0, 2000]),
        (project(X, p), U),
        (on_plane(U, z, p), X),
        (local([[551.58, 388.42]], 3), [[1, 1, 3]]),
    ):
        np.testing.assert_allclose(actual, expected, atol=1e-6, rtol=0)
    _, tangent = left_tangent(lambda a: [8 - 4 * np.sin(a), 6 + 2 * np.cos(a)])
    np.testing.assert_allclose(tangent, [4, 6], atol=1e-6, rtol=0)
    crossings = row_crossings(
        np.array([[0, 0], [1, 1], [2, 4], [3, 9]]), [2.25, 6.25], lambda pt: pt
    )
    np.testing.assert_allclose(crossings, [[1.5, 2.25], [2.5, 6.25]], atol=1e-6, rtol=0)
    log(
        "Known pose, pixels, inverse planes, units, tangent and row roots pass at 1e-6."
    )


def fit(rows=CONTROLS, scale=SCALE, dz=0.0):
    data = np.array([row[1:] for row in rows])
    data[:, 2] += np.array([dz if r[0].startswith("Q") else 0 for r in rows])
    X = local(data[:, :2], data[:, 2], scale)
    U = data[:, 3:]
    return solve(X, U), X, U


def targets(p, scale=SCALE, cinema_z=10.0, hotel_z=12.0, wall_z=0.0):
    # Circle from flanks at 525.5 and 548.5, centre row 437 and tip 448.5.
    # Find the image tangent analytically in one angular parameter.
    def cap(a):
        return [537 + 11.5 * np.cos(a), 437 + 11.5 * np.sin(a)]

    a, cinema = left_tangent(lambda t: project(local(cap(t), cinema_z, scale), p)[0])
    hotel = project(local([459, 402], hotel_z, scale), p)[0]
    wall = row_crossings(WALL, ROWS, lambda uv: project(local(uv, wall_z, scale), p)[0])
    return np.vstack([cinema, hotel, wall]), cap(a)


def rms(delta):
    return np.sqrt(np.mean(np.sum(delta**2, axis=1)))


def plan_trial():
    # Earlier, weaker alternative using the 1934 drawing alone. Inspected at
    # 4x from (1140,950). Assumed 2.10 px/m and nominal parapet heights.
    points = np.array(
        [
            [730, 126],
            [795, 380],
            [425, 441],
            [996, 748],
            [1755, 751],
            [1815, 512],
            [1710, 418],
            [932, 490],
            [1020, 845],
            [1733, 853],
            [1710, 970],
            [1546, 1153],
            [1200, 1070],
        ]
    )
    U = np.array(
        [
            [1104, 231],
            [868, 280],
            [780, 154],
            [573, 342],
            [679, 692],
            [932, 696],
            [1000, 581],
            [810, 296],
            [485, 362],
            [558, 688],
            [410, 685],
            [217, 583],
            [248, 451],
        ]
    )

    def map_to_local(uv, z):
        return local(uv / 4 + [1140, 950], z, [2.1, 2.1], [1350, 1100])

    X = map_to_local(points, [4.5] * 3 + [8.5] * 10)
    p = solve(X, U)
    t = map_to_local(np.array([[862, 1023], [398, 812], [782, 1164]]), [10, 13, 0])
    log(
        "1934 plan RMS px",
        rms(project(X, p) - U),
        "approximate cap midpoint / SW corner / pier root",
        project(t, p),
    )


def main():
    np.set_printoptions(precision=3, suppress=True)
    known()
    plan_trial()
    p, X, U = fit()
    pred = project(X, p)
    R, loc = camera(p)
    projected, cinema_source = targets(p)
    observed = np.vstack(([332, 292], [488, 113], np.column_stack((DARK_EDGE, ROWS))))
    log("Aim xy, range, direction from left towards up, depression, roll, f", p)
    log("Centre local xyz", loc, "R", R, "HFOV", 2 * np.rad2deg(np.arctan(805 / p[-1])))
    log("RMS pixels", rms(pred - U), "Worst", np.linalg.norm(pred - U, axis=1).max())
    leave = []
    test = []
    for i in range(len(X)):
        q = solve(np.delete(X, i, 0), np.delete(U, i, 0))
        leave.append(project(X[i : i + 1], q)[0])
        test.append(targets(q)[0])
    leave = np.array(leave)
    log(
        "Leave-one RMS px",
        rms(leave - U),
        "range of target positions",
        np.min(test, axis=0),
        np.max(test, axis=0),
    )
    for group in ("M", "Qn", "Qs"):
        mask = np.array([r[0].startswith(group) for r in CONTROLS])
        q = solve(X[~mask], U[~mask])
        log(
            "Drop",
            group,
            "withheld RMS px",
            rms(project(X[mask], q) - U[mask]),
            "cap xy, tower xy, wall x at 365",
            targets(q)[0][[0, 1, 6]],
        )
    sensitivity = []
    for s in ([1.50, 1.50], SCALE, [1.70, 1.70], [1.70, 1.55]):
        for dz in (-0.5, 0.0, 0.5):
            q, _, _ = fit(scale=s, dz=dz)
            for a in (-1, 1):
                for b in (-2, 2):
                    for c in (-0.5, 0.5):
                        sensitivity.append(targets(q, s, 10 + a, 12 + b, c)[0])
    log("Stress cases range", np.min(sensitivity, axis=0), np.max(sensitivity, axis=0))
    ground_err = np.linalg.norm(on_plane(U, X[:, 2], p) - X, axis=1)
    log(
        "At assumed z, controls within 0.5m",
        np.sum(ground_err <= LIMIT),
        "of",
        len(X),
        "horizontal RMS m",
        np.sqrt(np.mean(ground_err**2)),
    )
    heights = np.array([10, 12] + [0] * len(ROWS))
    misses = np.linalg.norm(
        on_plane(observed, heights, p) - on_plane(projected, heights, p), axis=1
    )
    log(
        "Checks predicted and residual",
        projected,
        projected - observed,
        "at-z chord m",
        misses,
    )
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "role",
            "feature",
            "overhead_u_px",
            "overhead_v_px",
            "assumed_z_m",
            "observed_u_px",
            "observed_v_px",
            "predicted_u_px",
            "predicted_v_px",
            "du_px",
            "dv_px",
            "radial_error_px",
            "conditional_xy_m",
            "leave_one_error_px",
        ]
    )

    def write(role, name, xy, z, obs, pr, miss, loo=""):
        w.writerow(
            [
                role,
                name,
                *xy,
                z,
                *obs,
                *np.round(pr, 2),
                *np.round(pr - obs, 2),
                round(np.linalg.norm(pr - obs), 2),
                round(miss, 2),
                loo,
            ]
        )

    for i, row in enumerate(CONTROLS):
        write(
            "control",
            row[0],
            row[1:3],
            row[3],
            U[i],
            pred[i],
            ground_err[i],
            round(np.linalg.norm(leave[i] - U[i]), 2),
        )
    names = ["cinema left rim tangent", "hotel SW tower rim"] + [
        f"wall row {r}" for r in ROWS
    ]
    source = [np.round(cinema_source, 2), [459, 402]] + [["", ""]] * len(ROWS)
    for i, name in enumerate(names):
        write(
            "held out",
            name,
            source[i],
            heights[i],
            observed[i],
            projected[i],
            misses[i],
        )


if __name__ == "__main__":
    main()
