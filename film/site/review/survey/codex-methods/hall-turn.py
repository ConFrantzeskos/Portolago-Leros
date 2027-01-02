"""Read the long south front in the two satellites. No imagery required for replay.
Run --pick GE_NORTH GE_SOUTH WV_NORTH WV_SOUTH to verify from unmodified JPEG tiles.
"""

import sys
import csv
import runpy
import hashlib
from pathlib import Path
import numpy as np
from scipy.stats import theilslopes

HERE = Path(__file__).resolve()
ground = runpy.run_path(str(HERE.with_name("roof-wings.py")))["ground"]
DATA = HERE.with_suffix(".csv")


def trace(a, x, top, bot, sign):
    # Adjacent pixel differences in mean RGB. A row spans [y,y+1).
    # The boundary is y, with quadratic interpolation of its normal peak.
    y = np.arange(top - 1, bot + 2)
    d = sign * np.diff(a[256 + y[0] - 1 : 256 + y[-1] + 1, x - 1024])
    i = 1 + np.argmax(d[1:-1])
    if d[i] < 7 or d[i - 1] >= d[i] or d[i + 1] > d[i]:
        return None
    return (y[i] + 0.5 * (d[i - 1] - d[i + 1]) / (d[i - 1] - 2 * d[i] + d[i + 1]), d[i])


def selections(k, slope):
    # The tree breaks the light pavement. Its northern edge in the east
    # is recorded separately as an alternative, never a sure plinth.
    for x in range(1152, 1195):
        y = round(53 - slope * (x - 1172))
        if k == "ge":
            yield "eave", x, y - 2, y + 1, -1
            yield "base", x, y, y + 4, 1
            if 1172 <= x <= 1189:
                yield "dark", x, y + 2, y + 6, -1
        else:
            yield "eave", x, y - 6, y - 1, 1
            if x <= 1168:
                yield "base", x, y + 1, y + 6, 1
            if 1174 <= x <= 1189:
                yield "dark", x, y + 1, y + 6, -1
    if k == "ge":
        for x in range(1147, 1182):
            yield "north", x, -10, 2, 1


def read(files, slope=0.18):
    from PIL import Image

    result = []
    assert len(files) == 4
    for k, i in [("ge", 0), ("wv", 2)]:
        images = []
        for path in files[i : i + 2]:
            if slope == 0.18:
                print(k, hashlib.sha256(Path(path).read_bytes()).hexdigest())
            with Image.open(path) as im:
                assert im.size == (256, 256)
                images.append(np.asarray(im, dtype=float).mean(2))
        a = np.vstack(images)
        for part, x, top, bottom, sign in selections(k, slope):
            value = trace(a, x, top, bottom, sign)
            if value is None:
                continue
            y, g = value
            result.append(
                [k, part, x % 3 + 1, x + 0.5, round(y, 4), round(sign * g, 2)]
            )
    return result


def fit(xy):
    pts = np.array([ground(p) for p in xy])
    e, n = pts.T
    s = theilslopes(n, e).slope
    err = n - e * s
    return [
        np.rad2deg(np.arctan(s)),
        np.ptp(e),
        np.median(np.abs(err - np.median(err))),
    ]


def report():
    with DATA.open() as f:
        rows = list(csv.reader(f))[1:]
    groups = {}
    for k, part, i, x, y, g in rows:
        groups.setdefault((k, part), []).append((float(x), float(y), int(i)))

    def measure(k, keys, west=False):
        pts = np.array(
            sorted(p for key in keys for p in groups[k, key] if not west or p[0] < 1169)
        )
        r = [np.round(fit(pts[pts[:, 2] == j, :2])[0], 2) for j in [1, 2, 3]]
        a, L, m = fit(pts[:, :2])
        print(
            k,
            "+".join(keys),
            "west" if west else "whole",
            len(pts),
            np.array(r),
            np.round([a, L, m, np.degrees(np.arctan(0.475 / L))], 2),
        )
        return np.array(r)

    for k in ("ge", "wv"):
        measure(k, ["eave"])
        measure(k, ["base"])
        measure(k, ["base"], True)
        measure(k, ["dark"])
        if k == "ge":
            measure(k, ["north"])
        else:
            measure(k, ["base", "dark"])


if __name__ == "__main__":
    if "--pick" in sys.argv:
        rows = read(sys.argv[2:])
        with DATA.open() as f:
            recorded = list(csv.reader(f))[1:]
        assert recorded == [[str(x) for x in r] for r in rows], (
            "Source or peak differs from original readings"
        )
        for slope in [0.12, 0.24]:
            candidate = read(sys.argv[2:], slope)
            for image in ("ge", "wv"):
                xy = np.array(
                    [
                        [x, y]
                        for k, f, _, x, y, _ in candidate
                        if k == image and f == "eave"
                    ]
                )
                print("alternate window", slope, image, len(xy), fit(xy)[0].round(3))
    report()
