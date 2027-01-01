"""The light on a wall beside a lamp, made even.

The baker measures light at points half a metre apart. Right beside a burning lamp it changes within a hand's breadth, and the wall came out torn. Here each flat
surface near a lamp is taken by itself, and every corner gets the mean light of all those that stand as far from the glass, never more than those that stand nearer.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

NEAR = 1.1                                   # metres from the glass within which a wall is evened


def lamps(v1, v2):
    """The corners of burning glass in a packed file: the same pure grey, and bright, on both faces."""
    a, b = v1[:, :3].astype(int), v2[:, :3].astype(int)
    return (a == b).all(1) & (np.ptp(a, axis=1) == 0) & (a[:, 0] > 200)


def even(at, nor, lamp, *lights):
    """Each light with the corners beside a lamp evened, and how many there were."""
    new = [x.copy() for x in lights]; many = 0; glass = np.flatnonzero(lamp)
    if len(glass) < 12: return new, 0
    pairs = cKDTree(at[glass]).query_pairs(0.13, output_type="ndarray"); _, one = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(glass),) * 2), directed=False); tree = cKDTree(at)
    for k in np.flatnonzero(np.bincount(one) >= 12):
        burn = at[glass[one == k]]; low, high = burn.min(0), burn.max(0)
        if (high - low).max() > 1.5: continue                              # a whole lit ceiling or cove isn't a lamp
        mine = np.array(tree.query_ball_point((low + high) / 2, NEAR + np.linalg.norm(high - low) / 2)); mine = mine[~lamp[mine]]; far = cKDTree(burn).query(at[mine])[0]; mine, far = mine[far < NEAR], far[far < NEAR]
        face = np.round(nor[mine] * 4).astype(int); face = np.c_[face, np.round((at[mine] * face / 4).sum(1) / 0.04)]; _, face = np.unique(face, axis=0, return_inverse=True); face = face.ravel()
        for f in np.flatnonzero(np.bincount(face) >= 24):                 # one flat surface at a time
            m = np.flatnonzero(face == f); d = far[m]; bins = np.arange(0, NEAR + 0.05, 0.05); b = np.digitize(d, bins) - 1; keep = np.clip((NEAR - d) / 0.4, 0, 1)[:, None]
            got = np.flatnonzero(np.bincount(b, minlength=len(bins)) >= 3)
            if len(got) < 2: continue
            for x, y in zip(lights, new):
                ring = np.stack([np.sqrt(np.maximum(x[mine[m[b == g]]], 0)).mean(0) for g in got]); ring = np.minimum.accumulate(ring); mid = bins[got] + 0.025      # never brighter further off
                y[mine[m]] = x[mine[m]] * (1 - keep) + keep * np.stack([np.interp(d, mid, ring[:, c]) for c in range(3)], 1) ** 2
            many += len(m)
    return new, many
