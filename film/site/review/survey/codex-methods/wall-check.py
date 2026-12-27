"""Layer 2. Compare successive stations in the local grid. See ../wall-check.md."""

import csv
from pathlib import Path
import sys
import numpy as np
import quay21

SURVEY = Path(__file__).resolve().parents[1]
CANON = SURVEY.parents[3] / "pipeline/vision/canon"


def read(name):
    with (SURVEY / name).open() as f:
        return list(csv.DictReader(f))


def data():
    a = [
        r
        for r in read("codex.csv")
        if r["layer"] == "2"
        and r["source"] == "A24"
        and r["point"].startswith("s")
        and "junction" not in r["point"]
    ]
    b = read("codex-2021.csv")
    assert len(a) == len(b) == 192 and all(
        p["point"] == q["point"] for p, q in zip(a, b)
    )
    x = np.array([[float(r["east"]), float(r["north"])] for r in a])
    y = np.array([[float(r["east"]), float(r["north"])] for r in b])
    tangent = np.gradient(x, axis=0)
    t = tangent / np.linalg.norm(tangent, axis=1)[:, None]
    n = t[:, [1, 0]] * [1, -1]
    d = np.array([float(r["right of A24 m"]) for r in b])
    assert np.max(np.abs(np.sum(n * (y - x), axis=1) - d)) < 0.008
    return x, y, n, d, b


def fit(n, d):
    s, _, rank, _ = np.linalg.lstsq(n, -d, rcond=None)
    if rank < 2:
        raise ValueError("Cannot determine a slide along a straight wall")
    return s


def stats(k, r, mask):
    v = r[mask]
    m = np.abs(v)
    print(
        k,
        len(v),
        "mean, med abs, rms, max, s, counts > .5 and >1.5",
        *np.round([v.mean(), np.median(m), np.sqrt(np.mean(v * v)), m.max()], 3),
        np.where(mask)[0][np.argmax(m)] * 5,
        sum(m > 0.5),
        sum(m > 1.5),
    )


sys.path.insert(0, str(CANON.parent))
import canon  # noqa: E402

SHIFT = np.array([0.36, 1.84])


def sections(line, x, n, idx):
    result = np.full(len(x), np.nan)
    for i in np.flatnonzero(idx):
        hits = quay21.crossings(line, x[i], [-n[i, 1], n[i, 0]])
        if len(hits) == 1:
            result[i] = hits[0][3]
    return result


def check():
    nn = np.array([[0.0, -1], [0.0, -1], [1.0, 0], [-1.0, 0]])
    assert np.allclose(fit(nn, -nn @ SHIFT), SHIFT)
    try:
        fit(nn[:2], np.zeros(2))
    except ValueError:
        pass
    else:
        raise AssertionError("Accepted a straight wall as two-axis control")
    assert np.allclose(
        sections(np.array([[-1.0, -0.9], [1.0, -0.9]]), np.zeros((1, 2)), nn, [True]),
        [0.9],
    )


def main():
    check()
    x, _, n, d, b = data()
    reach = np.array([r["object"] for r in b])
    allp = np.ones(len(n), dtype=bool)
    long = reach == "Long quay"
    town = reach == "Main sweep"
    print("Normal fit", fit(n, d))
    trace = quay21.trace()[1]
    assert np.max(abs(sections(trace, x, n, allp) - d)) < 0.001
    r = sections(trace + SHIFT, x, n, allp)
    stats("linearised", d + n @ SHIFT, allp)
    stats("all", r, np.isfinite(r))
    stats("main", r, town)
    stats("long", r, long)
    for m in ["moorings", "visible paving margin"]:
        stats(m, r, long & np.array([row["margin"] == m for row in b]))
    print(
        "long pattern, first and last ten",
        *[np.mean(a) for a in (r[long][:10], r[long][-10:])],
    )
    print("missing", np.flatnonzero(~np.isfinite(r)) * 5)
    print(
        "outliers",
        [
            (int(i) * 5, str(reach[i]), b[i]["margin"], round(float(r[i]), 3))
            for i in np.flatnonzero(abs(r) > 1.5)
        ],
    )
    for mask in [long, town]:
        s = fit(n[~mask], d[~mask])
        print("outside fit", s)
        stats("held", sections(trace + s, x, n, mask), mask)
    for mask, name in [(long, "naval_quay"), (town, "town_wall")]:
        line = np.array(canon.line(canon.layer("edge")["lines"][name]))
        e = sections(line, x, n, mask)
        ok = mask & np.isfinite(e) & np.isfinite(r)
        print(name, "missing", np.flatnonzero(mask & ~ok) * 5)
        stats("24 - model", -e, ok)
        stats("21 - model", r - e, ok)
        print(
            "outliers",
            [
                (int(i * 5), round(float(r[i] - e[i]), 3))
                for i in np.flatnonzero(abs(r - e) > 1.5)
            ],
        )
        if name == "town_wall":
            # How would the fine model under test compare if a short length was
            # put too far towards the water? Both limits of this test are in m.
            for loc in [345, 520]:
                i = loc // 5
                print(
                    loc,
                    "at 24 and shifted 21, then after +1.5 m to sea",
                    np.round([-e[i], r[i] - e[i], -e[i] - 1.5, r[i] - e[i] - 1.5], 3),
                )
            print(
                "24 and 21 exceed 0.5 same side",
                (
                    np.flatnonzero(
                        (np.abs(e) > 0.5) & (np.abs(r - e) > 0.5) & (e * (r - e) < 0)
                    )
                    * 5
                ).tolist(),
            )
    for drift in [-1.5, -0.9, 0.9, 1.5]:
        # Subtract the normal displacement of a shifted reference. Fit only on other reaches.
        err = d - n[:, 1] * drift * town
        print(
            "plant on sweep north by",
            drift,
            "recovered as shift if refit",
            fit(n, err) - fit(n, d),
        )
        s = fit(n[~town], err[~town])
        assert np.allclose(s, fit(n[~town], d[~town]))
        stats("held differently", err + n @ s, town)


if __name__ == "__main__":
    main()
