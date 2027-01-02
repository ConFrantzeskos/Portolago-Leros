"""Independent challenge to accept.py first run at 6978a606. Run with the project Python.

Use an imaginary wall in memory. Exercise sheet and refused in memory.
No measurements from the town, no sheet written and no seal requested.
Exit 1 for a fault admitted and 2 for a control that needs attention. Use --extra for the second round.
"""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "pipeline/vision"))
import accept
import adjust


def probe(**change):
    # The input claims only a blind measurement. It contains no second
    # opinion on conceding a larger error. All source names are synthetic.
    wall = dict(roots=["print-a", "plan-b"], read_by=["codex"],
                read_at=["film/site/review/survey/accept_challenge_02.py#19"], may_be_out=0.3)
    wall.update(change)
    layers = {"edge": {"lines": {"wall": wall}}}
    with (patch.object(accept.canon, "layer", lambda name: layers.get(name, {})),
          patch.object(accept.canon, "outlines", lambda: {}),
          patch.object(adjust, "table", lambda: []),
          patch.object(adjust, "solve", lambda rows: None),
          patch.object(adjust, "margins", lambda fit: {}),
          patch.object(accept.canon, "TESTS", {k: lambda: [] for k in accept.MOST})):
        return accept.refused("edge")


def rectangle(shift, degrees):
    """Exercise the actual adjustment and exact column on a 30 by 12 metre house."""
    from math import radians, sqrt

    import numpy as np
    from shapely.geometry import Polygon

    points = {"sw": (-15, -6), "se": (15, -6), "ne": (15, 6), "nw": (-15, 6)}
    turns = radians(degrees)
    sources = {r: dict(root=r, common=0.04, reading=0.05) for r in ("camera-a", "camera-b")}
    seen = [(name, x + shift - y * turns, y + x * turns) for name, (x, y) in points.items()]
    house = dict(grid=[0, 0], sheet=[0, 0], turn=0, high=0, foot=list(points.values()), points=points,
                 measured={name: seen for name in sources}, allowed=0.5, read_by=["codex"])
    layers = {"frame": {"surveys": sources}, "places": {"house": house}}
    with (patch.object(accept.canon, "layer", lambda key: layers.get(key, {})),
          patch.object(accept.canon, "settled", lambda key: house),
          patch.object(accept.canon, "step", lambda *a: None),
          patch.object(accept.canon, "outlines", lambda: {"house": Polygon(house["foot"])}),
          patch.object(accept.canon, "against", lambda *a: ([], set(), set(sources))),
          patch.object(accept.canon, "TESTS", {k: lambda: [] for k in accept.MOST})):
        fit = adjust.solve(adjust.table())
        row = next(r for r in accept.sheet() if r["item"] == "house")
    # The two south corners have east correction dx + 6 * turn. The east
    # extent alone is a lower bound on how far the 2D ellipse reaches.
    i = fit[2]["house"]
    move, cov = fit[4][i:i+3], fit[5][i:i+3, i:i+3]
    if not np.isfinite(move).all() or not np.isfinite(cov).all():
        raise ArithmeticError("non-finite fit")
    # Independent check for this symmetric fixture. Each camera has its
    # own common shift and four equally precise corners. The centred
    # rotation is orthogonal to translation. Match solve's weak priors.
    position = 2 / (0.04**2 + 0.05**2 / 4)
    turn = 8 * (15**2 + 6**2) / 0.05**2
    var_p = 1 / (position + 1 / 10**2)
    var_t = 1 / (turn + 1 / radians(2)**2)
    np.testing.assert_allclose(cov, np.diag([var_p, var_p, var_t]), atol=1e-10)
    np.testing.assert_allclose(move, [shift * position * var_p, 0, turns * turn * var_t], atol=1e-9)
    east = abs(move[0] + 6 * move[2]) + sqrt(5.991 * (cov[0, 0] + 12 * cov[0, 2] + 36 * cov[2, 2]))
    print(f"shift {shift:.2f} m, turn {degrees:.2f}°, sheet {row['margin']} m, south corner reaches {east:.4f} m east, exact {row['exact']}")
    return row["exact"], east


def comparisons():
    """Challenge each step between a source row, its check and the resulting margin."""
    old = dict(file="kerbs.csv", item="wall", line="2", end="1", source="1940", note="reading", offset_m="1.0")
    small = dict(old, line="3", offset_m="0.01")
    originals = {"kerbs.csv": [dict(item="lines.wall", east2="", source="1940")]}
    accept.paired([old], originals)
    results = []
    with patch.object(accept, "confirmed", lambda: accept.evidence([old], {})):
        if not probe() or not probe(confirmed_to=0.30):
            results.append("manual margin concealed the measured difference")
    with patch.object(accept, "confirmed", lambda: {"wall": 0.20}):
        if probe() or not probe(confirmed_to=0.70) or not probe(may_be_out=-1.0):
            results.append("the larger valid margin or the invalid input did not prevail")
    end = {("wall", "2", "1"): dict(offset_m="1", past_end_m="0.80", across_m="0.60")}
    if accept.evidence([old], end) != {"wall": 0.60}:
        results.append("correct kerb components rejected")
    end["wall", "2", "1"]["past_end_m"] = "0.1"
    for label, test in [
        ("duplicate", lambda: accept.evidence([old] + 20 * [small], {})),
        ("impossible end", lambda: accept.evidence([old], end)),
        ("empty", lambda: accept.evidence([dict(old, offset_m="")], {})),
        ("NaN", lambda: accept.evidence([dict(old, offset_m="nan")], {})),
        ("negative", lambda: accept.evidence([dict(old, offset_m="-0.2")], {})),
        ("missing", lambda: accept.paired([], originals)),
        ("other source", lambda: accept.paired([dict(old, source="2024")], originals)),
        ("other item", lambda: accept.paired([dict(old, item="other")], originals)),
    ]:
        try:
            test()
        except ValueError:
            continue
        results.append(label)
    # The header cannot support a reader. Only check the item name, never use the town's positions.
    kerbs = "film/site/review/survey/readings-03/kerbs.csv"
    if not accept.found([kerbs + "#2"], "north_block"):
        results.append("correct label rejected")
    for suffix in ("", "#1", "#2"):
        if not probe(read_at=[kerbs + suffix]):
            results.append("unrelated reading " + suffix)
    return results


def main():
    controls = [({}, None), (dict(roots=["a", "a"]), "researched"), (dict(read_by=[]), "agreed"),
                (dict(may_be_out=1.1), "exact"), (dict(job="pending"), "clean")]
    for change, expected in controls:
        refusal = probe(**change)
        if (expected is None and refusal) or (expected and not any(expected in s for s in refusal)):
            print("Control failed. Check the fixture against the current format.", change, refusal)
            return 2
    cases = [
        ("empty second root", dict(roots=["print-a", " "])),
        ("same root with trailing space", dict(roots=["a", "a "])),
        ("builder with a capital", dict(read_by=["Builder"])),
        ("empty name", dict(read_by=[""])),
        ("no reading reference", dict(read_at=[])),
        ("negative margin", dict(may_be_out=-3.0)),
        ("concession with no second opinion", dict(may_be_out=3.0, beyond="only the outline survives")),
        ("blank reason", dict(may_be_out=3.0, beyond=" ")),
    ]
    if "--extra" in sys.argv[1:]:
        cases.extend([
            ("string in place of roots", dict(roots="single-source")),
            ("string in place of readers", dict(read_by="builder")),
            ("false as a margin", dict(may_be_out=False)),
            ("missing row in a real file", dict(read_at=["film/site/review/survey/accept_challenge_02.py#9999999"])),
            ("string in place of concession readers",
             dict(may_be_out=0.7, beyond="only the outline survives", beyond_read_by="builder")),
            ("boolean reader", dict(read_by=[False])),
            ("unassigned reader", dict(read_by=["not assigned"])),
        ])
    missed = []
    for name, change in cases:
        refusal = probe(**change)
        print(name, refusal or "ADMITTED")
        if not refusal:
            missed.append(name)
    if "--extra" in sys.argv[1:]:
        results = comparisons()
        print("Survey comparisons:", results or "all controls and faults behaved as expected")
        missed.extend(results)
    print(f"{len(controls)} controls passed. {len(cases)} wall faults tried. {len(missed)} failures in all.")
    centre, low = rectangle(0.0, 0.0)
    displaced, high = rectangle(0.90, 0.0)
    if centre != "yes" or displaced != "no" or not low < 0.5 < high:
        print("Control failed. Check the adjustment and the fixture.")
        return 2
    tilted, corner = rectangle(0.40, 0.30)
    if corner <= 0.5:
        print("The corner no longer challenges the threshold. Check the fixture.")
        return 2
    if "--extra" in sys.argv[1:]:
        print("Turn alone, for comparison with the separate angular limit:")
        if rectangle(0.0, 0.70)[0] != "no":
            print("A turn outside the limit passed.")
            return 1
    return int(bool(missed) or tilted != "no")


if __name__ == "__main__":
    raise SystemExit(main())
