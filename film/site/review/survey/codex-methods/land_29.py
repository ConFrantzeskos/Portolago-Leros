"""Independent interpolation test of the two INCIS sheets. Run at the repository root.
    ../bl/bin/python -B film/site/review/survey/codex-methods/land_29.py predictions.csv
Only the written levels enter. Neither a fitted map nor a house level may leak into the holdout.
"""
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import canon


def predict(xy, z, street, distance=60., hide_block=False):
    """Local plane and a fitted street rise, weighted by distance. Also try each surface alone."""
    result = []
    for i, point in enumerate(xy):
        offset = xy - point
        # Scale the neighbourhood to the width of the builder's blocks.
        weight = np.exp(-np.sum(offset ** 2, axis=1) / (2 * distance ** 2))
        keep = np.arange(len(z)) != i
        if hide_block:
            keep = np.any(xy // 60 != point // 60, axis=1)
        row = []
        for mixed in (True, False):
            use = keep if mixed else keep & (street == street[i])
            design = np.column_stack([np.ones(len(z)), offset])
            if mixed:
                design = np.column_stack([design, street - street[i]])
            w = np.sqrt(weight[use])
            coeff, _, rank, _ = np.linalg.lstsq(design[use] * w[:, None], z[use] * w, rcond=None)
            if rank != design.shape[1]:
                raise ValueError(f"Inadequate neighbours at {point}")
            row.append(coeff[0])
        result.append(row)
    return np.array(result)


def main(path):
    rows = [(group, *q) for group in ("streets", "gardens")
            for q in canon.layer("land")["written"][group] if q[5] in ("incis-28", "incis-29")]
    xy = np.array([q[2:4] for q in rows])
    z = np.array([q[4] for q in rows])
    street = np.array([int(q[0] == "streets") for q in rows])
    assert len(rows) == len(np.unique(xy, axis=0)) == 81
    single = predict(xy, z, street)
    block = predict(xy, z, street, hide_block=True)
    tests = np.column_stack([single, block])
    with open(path, "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(("surface", "name", "east", "north", "written", "tol", "sheet",
                      "single_joint", "single_separate", "block_joint", "block_separate"))
        for q, p in zip(rows, tests):
            out.writerow([*q, *np.round(p, 5)])
    for label, mask in (("all", street >= 0), ("streets", street == 1), ("gardens", street == 0)):
        v = (tests - z[:, None])[mask]
        print(label, len(v), "RMS", np.round(np.sqrt((v * v).mean(0)), 3),
              "abs 95%", np.round(np.percentile(abs(v), 95, axis=0), 3),
              "over 0.30 m", (abs(v) > .30).sum(0))
    for width in (30, 90):
        d = predict(xy, z, street, width) - z[:, None]
        print("sensitivity", width, np.round(np.sqrt((d * d).mean(0)), 3))


if __name__ == "__main__":
    main(sys.argv[1])
