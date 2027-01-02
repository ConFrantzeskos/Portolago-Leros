"""Two straight boundaries on the unmarked 1940 print. No camera or mesh."""

from pathlib import Path
import numpy as np
from PIL import Image
from scipy.stats import theilslopes

photo = Path(__file__).resolve().parents[3] / "archive/aerial.jpg"


def edge(x, y, limit):
    # Linear interpolation, first rising edge in scan direction.
    i = np.flatnonzero((y[:-1] < limit) & (y[1:] >= limit))
    if len(i) == 0:
        return np.nan
    i = i[0]
    return x[i] + (limit - y[i]) * (x[i + 1] - x[i]) / (y[i + 1] - y[i])


def cross(img, back, side, rows, cols):
    # Long coping, from the dark background down into the white cap.
    y = np.arange(46, 61)
    yp = np.array([edge(y, img[y, j], back) for j in cols])
    # Short coping, from the exposed right side towards the bright strip.
    x = np.arange(900, 863, -1)
    xp = np.array([edge(x, img[i, x], side) for i in rows])
    ok = np.isfinite(xp)
    assert ok.sum() >= 7 and np.isfinite(yp).all()
    m, b, *_ = theilslopes(yp, cols, method="joint")
    n, d, *_ = theilslopes(xp[ok], rows[ok], method="joint")
    here = np.linalg.solve([[-m, 1], [1, -n]], [b, d])
    return here, np.array([m, b, n, d]), (cols, yp, rows[ok], xp[ok])


def run():
    with Image.open(photo) as f:
        assert f.size == (1610, 1064)
        a = np.asarray(f.convert("L"), float)
    rows = np.arange(50, 60)
    cols = np.arange(820, 856)
    q, coeff, (x, y, v, u) = cross(a, 130, 180, rows, cols)
    print("middle thresholds", q.round(2), coeff.round(4))
    print(
        "edge RMS y, x",
        np.sqrt(np.mean((y - np.polyval(coeff[:2], x)) ** 2)),
        np.sqrt(np.mean((u - np.polyval(coeff[2:], v)) ** 2)),
    )
    print("short boundary", list(zip(v.tolist(), u.round(2).tolist())))
    tests = np.array(
        [
            cross(a, back, side, subset, span)[0]
            for back in [105, 130, 155]
            for side in [175, 185, 195]
            for subset in [rows, rows[1:], rows[:-1], rows[1:-1]]
            for span in [cols, cols[3:-3]]
        ]
    )
    print(
        "windows",
        len(tests),
        "median",
        np.median(tests, axis=0).round(2),
        "range",
        tests.min(0).round(2),
        tests.max(0).round(2),
    )
    for candidate in [[876, 47.5], [862, 49]]:
        predicted = candidate[0] + coeff[2] * (v - candidate[1])
        print(
            "pick",
            candidate,
            "distance to crossing",
            round(np.linalg.norm(q - candidate), 2),
            "median horizontal miss",
            round(np.median(predicted - u), 2),
        )


if __name__ == "__main__":
    run()
