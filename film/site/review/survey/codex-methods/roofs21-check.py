"""Compare only named marks of the 2021 reading pushed in 2003ba6.
Run on the review revision with the first measured placement sheet (dc8c446).
"""

from pathlib import Path
from hashlib import sha256
import csv
import tomllib
import numpy as np

HERE = Path(__file__).resolve()
SOURCE = HERE.with_name("roofs21.csv")
assert (
    sha256(SOURCE.read_bytes()).hexdigest()
    == "4f9b2a908a92a9ddca16842b4bea7aff571795596bbcee168259418cbdabde1d"
)
with SOURCE.open() as f:
    rows = list(csv.DictReader(f))
places = tomllib.loads(
    (HERE.parents[5] / "pipeline/vision/canon/places.toml").read_text()
)


def frame(k):
    p = places[k]
    a = np.deg2rad(p["turn"])
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])

    def project(v):
        return (np.array(v) - p["sheet"]) @ R.T + p["grid"]

    assert np.allclose(project(p["sheet"]), p["grid"]) and np.isclose(
        np.linalg.det(R), 1
    )
    return project, R


def point(name, *marks):
    data = [r for r in rows if r["roof"] == name and (not marks or r["point"] in marks)]
    assert len(data) == (len(marks) or 4)
    return np.array(
        [
            [[float(r[f"{prefix}_{axis}"]) for axis in ("E", "N")] for r in data]
            for prefix in ("aligned", "shadow_toe")
        ]
    ).mean(1)


def check(label, Q, P):
    d = Q - np.array(P)
    print(
        label,
        "(EN, dE dN radius, short dE dN radius)",
        np.round([*Q[0], *d[0], np.linalg.norm(d[0]), *d[1], np.linalg.norm(d[1])], 2),
    )
    return d


def measured(k, t):
    return np.array(places[k]["measured"][t][0][1:])


if __name__ == "__main__":
    hall, _ = frame("townhall")
    drum = point("hall round", "centre")
    cap = point("hotel tower", "SW")
    expected = hall([32.5, 27.85])
    hotel = measured("hotel", "own")
    check("Drum", drum, expected)
    check("Hotel SW", cap, hotel)
    check("Hotel SW vs drum", cap - drum, hotel - expected)
    print(
        "base and two readings",
        np.linalg.norm(hotel - expected),
        np.linalg.norm(cap - drum, axis=1),
    )
    check("Workers 12", point("workers 12"), measured("workers-12", "fit"))
    key = "warehouse-25"
    w, A = frame(key)
    front = point("warehouse", "SW", "SE")
    check("Gable", front, w([0, 0]))
    check("Outer end", front, w(places[key]["points"]["one end"]))
    check(
        "Warehouse hidden N trial",
        point("warehouse", "SW", "SE", "NW hidden band", "NE hidden band"),
        measured(key, "fit"),
    )
    key = "palazzina-09"
    b, B = frame(key)
    end = point("palazzina 09", "NW", "NE")
    one = b(places[key]["points"]["other end"])
    d = check("Flat 09 N end", end, one)
    print("along and across", np.round(d @ B, 2))
    axis = B[:, 0]
    check("Flat implied using half-length", end - 9.8 * axis, measured(key, "fit"))
    for k in ["hotel tower", "workers 12", "palazzina 09", "warehouse"]:
        p = point(k, "NE" if k != "warehouse" else "SE") - point(
            k, "NW" if k != "warehouse" else "SW"
        )
        print(
            k,
            "span and turn",
            np.linalg.norm(p[0]).round(2),
            np.degrees(np.arctan2(p[0, 1], p[0, 0])).round(2),
        )
    import runpy

    trial = runpy.run_path(str(HERE.with_name("roofs21.py")))
    for mark, y, lean, shift in [
        ("21 band", 69.5, trial["LEAN"], trial["SHIFT"]),
        ("24 eave", 71.0, [0.04, 0.12], np.zeros(2)),
    ]:
        raw = trial["ground"]((407, y + 256))
        q = trial["reduce"](raw, 7.86, lean, shift)
        print(mark, q.round(2), "miss of gable", np.linalg.norm(q - w([0, 0])).round(2))
