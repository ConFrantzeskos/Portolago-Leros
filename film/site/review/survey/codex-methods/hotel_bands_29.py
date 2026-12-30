"""Check two dark bands across the hotel apron. With ordinary Python from
the root, supply the CSV made by hotel_stones_29.py.
    hotel_bands_29.py stones.csv scan.csv [local.jpg]
"""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon


def band(col, lo, hi):
    # Three-row centres against the two shoulders, eight pixels away.
    # Keep weak or absent bands. A dark edge alone has one pale side.
    rows = np.arange(lo, hi+1)
    smooth = np.convolve(col, np.ones(3)/3., "same")
    other = np.minimum(smooth[rows-8], smooth[rows+8])
    rise = other-smooth[rows]
    i = rise.argmax()
    return int(rows[i]), round(rise[i], 2)


def at(edge, x):
    # Include every crossing of the profile, even if it turns back on itself.
    u, v = edge.T
    i, = np.where((u[:-1] <= x) != (u[1:] <= x))
    return v[i]+(x-u[i])*(v[i+1]-v[i])/(u[i+1]-u[i])


def run(stones, out, proposal=None):
    camera = bench.camera("hotel-1938")
    grey = np.array(bench.picture(camera).convert("L"), float)
    data = np.loadtxt(stones, delimiter=",", skiprows=1)
    foot, head = data[:, :3], data[:, 3:]
    assert np.all(np.diff(foot[:, 0]) > 0)
    base, rim = (bench.seen(camera, chord) for chord in (foot, head))
    assert np.isfinite(base).all() and np.isfinite(rim).all()
    for i in range(len(base)):
        # Check complete projection against one section at a time.
        assert np.allclose(base[i], bench.seen(camera, [foot[i]])[0])
        assert np.allclose(rim[i], bench.seen(camera, [head[i]])[0])
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("x upper upper_depth lower lower_depth rim foot crossings upper_to_face lower_to_face upper_9 upper_15 upper_33 upper_45".split())
        for x in range(1380, 2021, 5):
            col = grey[:, x-10:x+11].mean(1)
            high, a = band(col, 993, 1014)
            low, b = band(col, 1021, 1043)
            roof, toe = at(rim, x), at(base, x)
            assert len(toe) and len(roof)
            top, end = roof.min(), toe.max()
            def miss(row):
                return round(row-np.clip(row, top, end), 2)
            writer.writerow([x, high, a, low, b, round(top, 2), round(end, 2),
                             len(toe), miss(high), miss(low),
                             *(band(grey[:, x-w:x+w+1].mean(1), 993, 1014)[0] for w in (4, 7, 16, 22))])
    local = np.array(canon.on_sheet("hotel", foot[:, :2]))
    a = np.median(local[(local[:, 0] > 36) & (local[:, 0] < 41), 1])
    b = np.median(local[(local[:, 0] > 20) & (local[:, 0] < 30), 1])
    print("Two parallel runs on the hotel sheet", a, b)
    # Compare the two extended lines at the same print column, never
    # compare the screen displacements of two points at equal station.
    def row(along, z):
        xy = canon.on_grid("hotel", [(40., along), (25., along)])
        uv = bench.seen(camera, [[*q, z] for q in xy])
        assert uv[0, 0] < 1560 < uv[1, 0]
        return np.interp(1560, *uv.T)

    for z in (.856, .896, .936):
        print("At x1560, level", z, "rows", row(a, z), row(b, z),
              "difference", row(a, z)-row(b, z))
    if proposal:
        with TemporaryDirectory() as d:
            path = Path(d)/"lines.json"
            path.write_text(json.dumps(dict(foot=foot.tolist(), rim=head.tolist())))
            bench.draw(path, "hotel-1938", proposal, 5, (1380, 964, 1720, 1053))
    square = bench.seen(bench.camera("square"), foot)
    for tag, edge in (("rim", rim), ("foot", base)):
        ix = np.where((edge[:, 0] > 1530) & (edge[:, 0] < 1590))[0]
        first, end = ix[0], ix[-1]
        start, finish = max(((a, b) for a in range(first, end) for b in range(a+1, end+1)),
                            key=lambda ab: edge[ab[0], 0]-edge[ab[1], 0])
        print(tag, "turns at", edge[start], foot[start], "and", edge[finish], foot[finish])
        print("Same two feet in square", square[start], square[finish])


if __name__ == "__main__":
    run(*sys.argv[1:])
