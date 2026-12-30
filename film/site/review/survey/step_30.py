"""Extra checks on canon.step and the authority given to corrected surveys.

Run from the repository root with the project Python. The checks use in-memory
copies and return a nonzero status if a counterexample still passes.
"""
from copy import deepcopy
from math import dist
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "pipeline" / "vision"))
import canon


def valid_marks(points, rows):
    """Distinct picks can share a name. A copied coordinate supplies no new information."""
    return (bool(rows) and all(not name or name in points for name, *_ in rows)
            and len({(e, n) for _, e, n, *_ in rows}) == len(rows))


def at_register():
    surveys = marks = 0
    problems = []
    for k in canon.layer("places"):
        v = canon.settled(k)
        for name, rows in v.get("measured", {}).items():
            surveys += 1
            marks += len(rows)
            if not valid_marks(v.get("points", {}), rows):
                problems.append((k, name))
    print("Survey entries", surveys, "marks", marks, "check", problems)
    yield "no copied coordinates or unknown points within a survey", not problems
    points = {"middle": (0, 0)}
    mark = ["middle", 2500.2, -3900]
    yield "copied pick refused", not valid_marks(points, [mark] * 4)
    yield "unknown point refused", not valid_marks(points, [["middel", 2500.2, -3900]])
    yield "distinct picks of one point", valid_marks(points, [mark, ["middle", 2500.1, -3900]])


def at_school():
    """A change of sheet origin with the same physical walls must change nothing."""
    frame = canon.layer("frame")
    school = canon.settled("school")
    picture = frame["steps"]["school"]
    rows = picture["read"]
    root = "esri-2024"
    shape = canon.outlines()["school"]
    middle = canon.on_grid("school", [school["points"]["middle"]])[0]
    print("School centre", middle, "distances", [round(dist(middle, r[1:3]), 3) for r in rows])
    offset = canon.step("school", root)
    print("School correction", offset, "authority", canon.against("school", school, shape)[:3])
    assert not offset[3] and not any(error.startswith("school:") for error in canon.test_places())
    anchors = []
    for i, point in enumerate(school["foot"]):
        grid = canon.on_grid("school", [point])[0]
        with patch.dict(school, sheet=point, grid=grid):
            assert shape.hausdorff_distance(canon.outlines()["school"]) < 1e-8
            if canon.step("school", root) != offset:
                anchors.append(i)
    print("Changed verdict at corners (zero based)", anchors)
    yield "same outline, any origin", not anchors

    for label, read in [
        ("no close station", rows[1:]),
        ("same station under three names", [rows[0]] + [[str(i), *rows[1][1:]] for i in range(3)]),
        ("station on the school under another name", [["other", *middle, *rows[0][3:]], *rows[1:]]),
    ]:
        with patch.dict(picture, read=read):
            yield label, bool(canon.step("school", root)[3])


def at_wall(corrected=True):
    """A bad wall must not promote either corrected or low-precision pictures."""
    surveys = {k: canon.layer("frame")["surveys"][k] for k in ("fit", "microsoft")}
    stations = [[f"house{i}", 2500 + d, -3900, 1.1, 0] for i, d in enumerate((40, 140, 155, 170))]
    step = dict(holds=["box"], roots=[v["root"] for v in surveys.values()], read=stations)
    house = dict(name="box", state="built", grade="B", allowed=0.5,
                 grid=[2500, -3900], sheet=[0, 0], turn=0, level=1, points={"middle": [0, 0]},
                 foot=[[-6, -4], [6, -4], [6, 4], [-6, 4]])
    fixture = {name: {} for name, _ in canon.LAYERS}
    fixture["places"] = {"box": house}
    fixture["frame"] = dict(surveys=surveys, steps={"test": step} if corrected else {})
    # At zero displacement the uncorrected Microsoft wall carries 0.657 m
    # of doubt. The other survey misses by 0.20 with 0.391 m of doubt.
    # Neither can place this house to 0.50 m, even with no bad wall.
    wall, point = ("fit", "microsoft") if corrected else ("microsoft", "fit")
    at, centre = (2507.1, 2501.1) if corrected else (2506.0, 2500.2)
    errors = (0., 0.9, 2.4) if corrected else (0., 0.9, 1.2, 2.4)
    with patch.object(canon, "_read", fixture):
        for error in errors:
            house["measured"] = {
                wall: [["", at + (error if i == 2 else 0), -3900 + i] for i in range(-2, 3)],
                point: [["middle", centre, -3900]],
            }
            shift = canon.step("box", "esri-2024")
            assert (shift is not None and not shift[3]) if corrected else shift is None
            _, good, _, walls = canon.against("box", house, canon.outlines()["box"])
            print("Planted error", error, "placing roots", sorted(good), "shell flags", walls)
            yield f"no placing survey, {wall} wall mark {error:.1f} m out", not good and bool(canon.test_places())


def main():
    with patch.object(canon, "_read", deepcopy(canon._read)):
        results = [*at_register(), *at_school(), *at_wall(), *at_wall(corrected=False)]
    for name, passed in results:
        print("OK" if passed else "OPEN", name)
    return int(any(not passed for _, passed in results))


if __name__ == "__main__":
    sys.exit(main())
