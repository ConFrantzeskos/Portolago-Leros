"""Piazza Littoria, AIAL booklet p.11. Compare widths on the held hotel."""

import runpy
import sys
from pathlib import Path
import numpy as np


def run():
    previous = sys.argv
    try:
        sys.argv = [__file__, "--piazza"]
        h = runpy.run_path(str(Path(__file__).with_name("square-hotel.py")))
    finally:
        sys.argv = previous
    a = h["a"]
    keys = np.array(a["ikeys"])
    new = a["photo_groups"] == "piazza"
    hold = new & (np.char.startswith(keys, "H."))
    tops = hold & np.isin(keys, ["H.tSW", "H.tSE", "H.tNE"])
    assert (new.sum(), hold.sum()) == (31, 7)
    assert keys[tops].tolist() == ["H.tSW", "H.tSE", "H.tNE"]

    def spans(p):
        return np.diff(p[:, 0])

    obs = a["obs"][tops]
    print("observed", obs.tolist(), "horizontal spans", spans(obs))
    v = a["fit"](a["start"]).x
    a["lens_checks"](v)
    print(
        "two spans free with all marks",
        8.5 + v[h["ix"]] + np.array([0, v[h["aspect"]]]),
    )
    y = a["fit"](v, omit=hold).x
    pred = a["pack"](y)[1]
    print(
        "two spans free, hotel held", 8.5 + y[h["ix"]] + np.array([0, y[h["aspect"]]])
    )
    print("camera", a["blocks"](y)[-1][-1].round(3))
    print(
        "held predictions",
        pred[tops].round(3),
        "horizontal spans",
        spans(pred[tops]).round(3),
    )
    print(
        "width / extra cost / centre spacing / two x spans / RMS first pair / far dx dy"
    )
    for name, omit in [
        ("full", None),
        ("held hotel", hold),
        ("also remove square", hold | (a["photo_groups"] == "square")),
        (
            "also remove side canopy tips",
            hold | (new & np.char.startswith(keys, "C.can")),
        ),
    ]:
        best, t = h["solve"](v, omit=omit)
        for width in (7.30, None, 8.50):
            cost, z = (
                h["solve"](t, width, omit=omit) if width is not None else (best, t)
            )
            q = a["pack"](z)[1][tops]
            line = [
                8.5 + z[h["ix"]],
                cost - best,
                h["distances"](z)[0],
                *spans(q),
                a["rms"](q[:2] - obs[:2]),
                *(q[2] - obs[2]),
            ]
            print(name, " ".join(f"{x:.2f}" for x in line))
        if name == "held hotel":
            # The seven withheld readings must have no weight in this test.
            z = h["solve"](a["start"], omit=omit)[1]
            assert np.max(abs(a["pack"](z)[1][tops] - a["pack"](t)[1][tops])) < 0.04


if __name__ == "__main__":
    run()
