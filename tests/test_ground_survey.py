"""The survey screen keeps even isolated and opposite-sign differences."""
import numpy as np

from pipeline.engine.mesh_audit import survey_patches


def test_grid_station_identity():
    # First two stations meet diagonally. A hole in the grid separates the
    # third, and the fourth lies below grade. Ignore wet and off-grid points.
    xyz = [[0, 0, 1], [0, 0, 3], [1, 1, 4], [3, 1, 3], [3, 2, 0.5],
           [4, 2, -1], [2.5, 1, 6], [4, 1, 2.5]]
    s = survey_patches(xyz, lambda e, n: e * 0 + 2, step=1, threshold=0.5)
    assert (s["checked"], s["beyond"]) == (5, 4)
    assert [(x["nodes"], x["delta"]) for x in s["patches"]] == [(2, 2), (1, 1), (1, -1.5)]
    assert s["patches"][0]["peak_e"] == 1


def test_only_finite_survey_in_range():
    s = survey_patches([[0, 0, 2], [1, 0, 2], [2, 0, 2]], lambda e, n: np.array([7, 8, np.nan]), step=1)
    assert s["checked"] == s["beyond"] == 1
    assert s["patches"][0]["delta"] == -5
