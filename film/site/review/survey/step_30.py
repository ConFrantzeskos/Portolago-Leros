"""Extra checks on canon.step and the authority given to corrected surveys.

Run from the repository root with the project Python. The checks use in-memory
copies and return a nonzero status if a counterexample still passes.
"""
from copy import deepcopy
from math import dist
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline" / "vision"))
import canon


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


def at_wall():
    """Two corrected pictures and no precise survey cannot place a house."""
    surveys = {k: canon.layer("frame")["surveys"][k] for k in ("fit", "microsoft")}
    stations = [[f"house{i}", 2500 + d, -3900, 1.1, 0] for i, d in enumerate((40, 140, 155, 170))]
    step = dict(holds=["box"], roots=[v["root"] for v in surveys.values()], read=stations)
    house = dict(name="box", state="built", grade="B", allowed=0.5,
                 grid=[2500, -3900], sheet=[0, 0], turn=0, level=1, points={"middle": [0, 0]},
                 foot=[[-6, -4], [6, -4], [6, 4], [-6, 4]])
    fixture = {name: {} for name, _ in canon.LAYERS}
    fixture["places"] = {"box": house}
    fixture["frame"] = dict(surveys=surveys, steps={"test": step})
    with patch.object(canon, "_read", fixture):
        for error in (0., 0.9, 2.4):
            house["measured"] = {
                "fit": [["", 2507.1 + (error if i == 2 else 0), -3900 + i] for i in range(-2, 3)],
                "microsoft": [["middle", 2501.1, -3900]],
            }
            assert not canon.step("box", "esri-2024")[3]
            _, good, _, walls = canon.against("box", house, canon.outlines()["box"])
            print("Planted error", error, "placing roots", sorted(good), "shell flags", walls)
            yield f"no placing survey, one wall mark {error:.1f} m out", not good and bool(canon.test_places())


def main():
    with patch.object(canon, "_read", deepcopy(canon._read)):
        results = [*at_school(), *at_wall()]
    for name, passed in results:
        print("OK" if passed else "OPEN", name)
    return int(any(not passed for _, passed in results))


if __name__ == "__main__":
    sys.exit(main())
