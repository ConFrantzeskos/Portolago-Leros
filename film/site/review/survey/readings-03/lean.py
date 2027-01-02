"""Ten houses against the roof corners that Codex read on the picture of 2 July 2021, each house left out in turn.

    python film/site/review/survey/readings-03/lean.py         print the table, and check that lean.csv says the same

The corners are Codex's (eaves21-codex.csv, three passes, no model in sight). The corner of our roof is taken by rule from the built town: of the main roof's own hull the
point farthest along the two walls that the corner is named after (model_corners in lean.csv, from town 37). On one exposure every roof of like height is thrown the same
way, so the shift of each house is the median of all the corners of the OTHER houses, never of its own."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def left_out(rows):
    k = np.array([r["item"] for r in rows])
    d = np.array([[float(r["read_e"]) - float(r["model_e"]), float(r["read_n"]) - float(r["model_n"])] for r in rows])
    got = {}
    for b in dict.fromkeys(k):
        mine = k == b
        off = d[mine] - np.median(d[~mine], axis=0)
        got[b] = (off, off.mean(0), float(np.hypot(*off.T).max()))
    return got


if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open(HERE / "lean.csv", encoding="utf8")) if r["used"] == "yes"]
    got = left_out(rows)
    every = np.vstack([v[0] for v in got.values()])
    for b, (off, mean, worst) in got.items():
        print(f"{b:13s} {len(off)} corners   middle off by {mean[0]:5.2f} E {mean[1]:5.2f} N   worst corner {worst:.2f} m")
    print(f"all {len(every)} corners: {every[:, 0].std():.2f} m east and west, {every[:, 1].std():.2f} north and south, worst {np.hypot(*every.T).max():.2f}")
    for r in rows:                                                     # a house planted 3 m off has to show
        r["model_e"] = float(r["model_e"]) - (3 if r["item"] == "palazzina-05" else 0)
    if abs(left_out(rows)["palazzina-05"][1][0] - got["palazzina-05"][1][0] - 3) > 0.01:
        sys.exit("a house moved by 3 m was not found")
