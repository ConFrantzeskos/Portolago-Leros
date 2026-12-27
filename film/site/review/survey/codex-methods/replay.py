"""Rebuild the first blind returns from their raw picks. No model inputs.
From the checkout run python3.12 -B film/site/review/survey/codex-methods/replay.py.
Needs numpy, scipy, opencv-python and Pillow. Install pyproj to test against PROJ too.
"""

from pathlib import Path
from subprocess import run
import csv
import math
import sys

import numpy as np
from scipy.interpolate import make_lsq_spline

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WORK = ROOT / "work/ground-test/observations"
HEADER = "layer,object,point,east,north,up,grade,state,source,may be out by".split(",")
# The code identifies the source type. The numerical ground assignment remains a trial.
SOURCES = (
    ("frame", 0, "B", 48),
    ("water", 2, "B", 206),
    ("oblique-checks", 2, "A", 18),
    ("archive-checks", 2, "A", 28),
    ("streets", 3, None, 195),
    ("places", 4, "B", 136),
)


def known():
    from frame import fit, residual, utm
    from places import centroid, angle
    import survey_streets

    survey_streets.checks()
    np.testing.assert_allclose(
        utm(27, 0), [500000 - 484248.950103, -4113389.371344], atol=1e-6, rtol=0
    )
    square = np.array([[0.0, 0.0], [3, 0], [3, 4], [0, 4]])
    np.testing.assert_allclose(centroid(square), [1.5, 2])
    assert angle(square[1], square[2]) == 90
    for mode, matrix in [
        ("shift", np.eye(2)),
        ("similarity", [[0, -2], [2, 0]]),
        ("affine", [[1, 0.1], [0.5, 2]]),
    ]:
        moved = square @ np.array(matrix).T + [7.0, -16.0]
        solution = fit(square, moved, mode)
        np.testing.assert_allclose(solution[2], matrix, atol=1e-10)
        np.testing.assert_allclose(residual(square, moved, solution), 0.0, atol=1e-10)
    # A straight 3:4 diagonal has a known five-metre length per unit of parameter.
    t = np.linspace(0, 3, 19)
    spline = make_lsq_spline(
        t, np.c_[3 * t, 4 * t], np.r_[[0.0] * 4, 1.0, 2.0, [3.0] * 4]
    )
    np.testing.assert_allclose(spline([1.0, 2.0]), [[3, 4], [6, 8]], atol=1e-10)


def validate(rows):
    keys = set()
    for row in rows:
        if set(row) != set(HEADER) or any(
            not row[k].strip() for k in HEADER if k != "up"
        ):
            raise ValueError("Missing field")
        if row["state"] != "found" or row["grade"] not in ("A", "B", "D") or row["up"]:
            raise ValueError("Unwarranted grade, state or level")
        e, n = (float(row[k]) for k in ["east", "north"])
        if not (1500 < e < 3600 and -5000 < n < -3000):
            raise ValueError("Beyond the local working envelope")
        key = tuple(row[k] for k in ["layer", "object", "point", "source"])
        if key in keys:
            raise ValueError("Duplicate reading")
        keys.add(key)


def invalid_inputs():
    row = dict(
        zip(
            HEADER,
            ["2", "wall", "s0", "2400", "-3900", "", "B", "found", "test", "unknown"],
        )
    )
    validate([row])
    for values in [
        [row, row],
        [dict(row, state="locked")],
        [dict(row, up="0")],
        [dict(row, east="nan")],
        [dict(row, north="inf")],
        [dict(row, source="")],
    ]:
        try:
            validate(values)
        except ValueError:
            continue
        raise ValueError("Bad input accepted")


def observations():
    all_rows = []
    for name, layer, grade, count in SOURCES:
        with (WORK / (name + ".csv")).open(newline="", encoding="utf8") as f:
            group = list(csv.DictReader(f))
        if len(group) != count:
            raise ValueError(f"Recheck {name} count")
        for row in group:
            if row["layer"] != str(layer):
                raise ValueError("Unexpected layer")
            if grade:
                row.update(grade=grade, state="found")
            if layer == 2:
                row["may be out by"] += " m"
            all_rows.append(row)
        if layer == 4:
            assert all(
                sum(r["object"] == obj for r in group) >= 3
                for obj in set(r["object"] for r in group)
            )
        if name == "water":
            stations = [
                r
                for r in group
                if r["point"].startswith("s") and "junction" not in r["point"]
            ]
            assert [float(r["point"][1:].split()[0]) for r in stations] == list(
                range(0, 956, 5)
            )
            p = [(float(r["east"]), float(r["north"])) for r in stations]
            assert all(0 < math.dist(a, b) < 5.02 for a, b in zip(p, p[1:]))
    validate(all_rows)
    return all_rows


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    WORK.mkdir(parents=True, exist_ok=True)
    run(
        [sys.executable, "-B", str(ROOT / "pipeline/vision/ruler.py"), "test"],
        check=True,
    )
    known()
    invalid_inputs()
    for name in (
        "frame",
        "proxy",
        "measure",
        "history",
        "oblique",
        "survey_streets",
        "places",
        "camera",
    ):
        script = HERE / (name + ".py")
        report = WORK / (name + (".csv" if name == "camera" else ".log"))
        with report.open("w") as output, (WORK / (name + ".err")).open("w") as log:
            run(
                [sys.executable, "-B", str(script)],
                stdout=output,
                stderr=log,
                check=True,
            )
    dest = WORK / "codex.csv"
    with dest.open("w", newline="", encoding="utf8") as f:
        out = csv.DictWriter(f, fieldnames=HEADER, lineterminator="\n")
        out.writeheader()
        rows = observations()
        out.writerows(rows)
    print(len(rows), "trial observations. See work/ground-test/observations.")
    for original in [
        HERE.parent / "codex.csv",
        HERE / "camera.csv",
        HERE / "curve.csv",
    ]:
        if (
            not original.exists()
            or original.read_bytes() != (WORK / original.name).read_bytes()
        ):
            raise SystemExit(
                "Check the regenerated "
                + original.name
                + " against the published copy."
            )
    print(
        "All three published tables reproduced. This is a replay, not a second survey."
    )


if __name__ == "__main__":
    main()
