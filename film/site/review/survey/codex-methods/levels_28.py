"""Print the corner ledger for the 15abfc9 audit. Reads the canon in a fresh process, never saves it.
python -B film/site/review/survey/codex-methods/levels_28.py > levels-28.csv
"""
import csv
import sys
from pathlib import Path
from math import dist
from unittest.mock import patch
import numpy as np
from shapely.geometry import Point

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline" / "vision"))
import canon


def measure():
    assert not canon.test_land()
    marks = canon.layer("land")["written"]["streets"]
    shapes = canon.outlines()
    marks_xy = np.array([m[1:3] for m in marks])
    marks_z = canon.pavement(*marks_xy.T)
    answer = {}
    for key in canon.layer("places"):
        if key == "querini":
            continue
        d = canon.settled(key)
        if not canon.stands(d):
            assert "foot" not in d and "feet" not in d
            continue
        shape = shapes[key]
        foot = d["foot"]
        xy = canon.line(foot, 0.1) if isinstance(foot, dict) else foot
        if dist(xy[0], xy[-1]) < 0.001:
            xy = xy[:-1]
        en = np.array(canon.on_grid(key, xy))
        assert np.allclose(canon.on_sheet(key, en), xy, atol=1e-8, rtol=0)
        assert len(shape.exterior.coords) == len(xy) + 1
        assert max(shape.boundary.distance(Point(p)) for p in en) < 1e-7
        z = d["level"]
        g = canon.ground(*en.T)
        p = canon.pavement(*en.T)
        assert np.isfinite([g, p]).all()
        # Omit only this outline's input to pavement, leaving ground and the other
        # buildings, quay and written points in place. Also rebuild the near field.
        others = {k: v for k, v in shapes.items() if k != key}
        saved = canon._read["pavement"]
        with patch.object(canon, "outlines", return_value=others), patch.dict(canon._read):
            del canon._read["pavement"]
            withheld = canon.pavement(*en.T)
        assert canon._read["pavement"] is saved and np.isfinite(withheld).all()
        idx = int(np.argmax(abs(p-z)))
        assert abs(canon.pavement(*en[idx]) - p[idx]) < 1e-8
        if z >= 6 and "street" not in d:
            assert np.allclose(withheld, p, atol=1e-8, rtol=0)
        near = sorted((shape.boundary.distance(Point(q)), j) for j, q in enumerate(marks_xy))
        rows = []
        for i, pt in enumerate(en):
            distance, j = min((dist(pt, q), j) for j, q in enumerate(marks_xy))
            name, e, n, h, err, root = marks[j]
            rows.append(dict(building=key, corner=i+1, sheet_x=xy[i][0], sheet_y=xy[i][1],
                             e=pt[0], n=pt[1], level=z, ground=g[i], pavement=p[i],
                             pavement_minus_level=p[i]-z, pavement_without_own=withheld[i],
                             mark=f"S{j+1:02}", source=root, mark_name=name, mark_e=e, mark_n=n,
                             mark_distance=distance, mark_z=h, mark_uncertainty=err,
                             mark_minus_level=h-z, pavement_at_mark=marks_z[j],
                             pavement_at_mark_minus_mark=marks_z[j]-h))
        answer[key] = dict(rows=rows, peak=abs(p[idx]-z), worst=idx+1, z=z, p=p, g=g, en=en,
                           withheld=withheld, near=near, xy=xy)
    return dict(sorted(answer.items(), key=lambda item: -item[1]["peak"]))


if __name__ == "__main__":
    data = measure()
    lines = [row for a in data.values() for row in a["rows"]]
    out = csv.DictWriter(sys.stdout, fieldnames=lines[0], lineterminator="\n")
    out.writeheader()
    for row in lines:
        out.writerow({k: f"{v:.4f}" if isinstance(v, (float, np.floating)) else v for k, v in row.items()})
