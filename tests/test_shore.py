"""Check the historical cut independently of the relief and planting."""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline" / "vision"))
import canon  # noqa: E402
import shore  # noqa: E402


def test_modern_fill_outside_period_shore():
    isle = shore.land()
    assert isle.is_valid
    # Both a middle and a tip. The tip lies outside the town's water strip.
    for spot in ((2709, -3948), (2711, -3973), (2360, -4340)):
        p = Point(spot)
        assert shore.SINCE.contains(p)
        assert isle.distance(p) > 5
    # The root of the square, the Merikia point and period piers are distinct.
    assert isle.contains(Point(2710, -3934))
    assert isle.contains(Point(1629, -4742))
    cut = box(2703, -3976, 2715, -3940)
    for pier in canon.layer("edge")["piers"].values():
        for part in pier["pieces"]:
            assert LineString(part["line"]).distance(cut) > part["width"] / 2


def test_submerged_neck_does_not_join_two_dry_pieces():
    # The two strips touch the core independently. The middle of one goes
    # under water. Point 7 is loose, so it cannot make a piece of surface.
    xyz = np.array([[0, 0, 1], [1, 0, 0], [2, 0, 1], [3, 0, 1],
                    [0, 1, 1], [1, 1, 1], [2, 1, 1], [8, 8, 1]], float)
    xyz[:, 2] += shore.SEA
    core = box(-1, -1, 0.5, 2)
    edges = np.array([(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (5, 1)])
    bad = shore.detached(xyz, edges, core)
    assert np.flatnonzero(bad >= 0).tolist() == [2, 3]
    assert bad[2] == bad[3]
    # One dry diagonal across the saddle connects it, with either winding.
    for a, b in [(5, 2), (2, 5)]:
        assert np.all(shore.detached(xyz, np.vstack([edges, [a, b]]), core) < 0)
    # A face with just its highest corner exposed must still be reported.
    xyz[3, 2] = shore.SEA - 1
    assert np.flatnonzero(shore.detached(xyz, edges, core) >= 0).tolist() == [2]
