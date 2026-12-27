"""Separate diagnostics for source outlines. No ground controls in this file."""

import csv
import json

import numpy as np

from frame import CAPTURES, HEADER, HERE, ROOT, check, ground, rms, utm

# Microsoft source_line, zero-based northwest vertex, apparent NW roof corner
# x/y in GE01, x/y in WV03, each from C panel origin. No parallax correction.
NW = (
    (32897, 0, 84, 396, 85, 389),
    (37936, 0, 284, 105, 285, 101),
    (42031, 2, 334, 164, 333, 158),
    (43265, 2, 338, 445, 341, 437),
    (4713, 3, 477, 69, 480, 66),
    (22101, 2, 499, 116, 500, 108),
    (46826, 3, 451, 146, 450, 141),
    (36514, 1, 1062, 353, 1064, 349),
    (15446, 3, 1079, 269, 1079, 264),
    (1761, 3, 294, 273, 295, 267),
    (41315, 0, 633, 254, 632, 248),
    (42291, 3, 956, 115, 955, 111),
    (26937, 0, 894, 124, 893, 120),
    (27411, 1, 1247, 137, 1247, 136),
)


def main():
    src = ROOT / "data/island/microsoft/footprints.geojson"
    shapes = {
        f["properties"]["source_line"]: f["geometry"]["coordinates"][0]
        for f in json.loads(src.read_text())["features"]
    }
    sectors, pts, rows = [], [], []
    for idx, vertex, x, y, a, b in NW:
        ring = shapes[idx]
        assert len(ring) == 5
        assert ring[vertex] == min(ring, key=lambda p: 0.8 * p[0] - p[1])
        p = np.array([utm(*ring[vertex]), ground("C", x, y), ground("C", a, b)])
        assert np.linalg.norm(p - p[0], axis=1).max() < 10, (idx, p)
        pts.append(p)
        sectors.append(x // 400)
        for k, (pos, pixel) in enumerate(zip(p, [None, (x, y), (a, b)])):
            if pixel is None:
                label = (
                    f"Microsoft footprints.geojson source_line {idx} vertex {vertex}"
                )
                err = "absolute unknown, outline height unknown"
            else:
                label = f"{CAPTURES[k]} tile origin 150623/101913 pixel {pixel[0]}/{pixel[1]}"
                err = "5 m source accuracy, ~1.4 m pick, parallax unknown"
            rows.append(
                (
                    0,
                    "ROOF PROXY ONLY / NW outline",
                    "M" + str(idx),
                    f"{pos[0]:.2f}",
                    f"{pos[1]:.2f}",
                    "",
                    label,
                    err,
                )
            )
    with (HERE / "roof-proxy.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(rows)
    pts = np.array(pts)
    for k, name in enumerate(("GE01", "WV03"), 1):
        shift = pts[:, k] - pts[:, 0]
        print(
            f"{name} minus Microsoft proxy, n={len(pts)}, "
            f"shift {shift.mean(0)}, raw RMS {rms(shift):.3f}"
        )
        for kind in ("shift", "similarity", "affine"):
            check(pts[:, 0], pts[:, k], np.array(sectors), kind)
    diff = pts[:, 2] - pts[:, 1]
    print("WV03 minus GE01 at roofs", diff.mean(0), rms(diff))


if __name__ == "__main__":
    main()
