"""The light on a wall beside a lamp, made even.

The baker measures light at points half a metre apart. Right beside a burning lamp it changes within a hand's breadth, and the wall came out torn. Here each flat
surface near a lamp is taken by itself: its light close to the glass and its light further off are measured, and between them it falls on one smooth curve.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

NEAR, FALL = 1.7, 0.25                       # metres: how far from the glass a wall is evened, and how fast the glow falls off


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
        face = np.full(len(mine), -1); left = np.arange(len(mine)); n, place = nor[mine], at[mine]
        while len(left) >= 24:                                             # a surface: what lies within 3 cm of one plane and faces its way. The nearest corner to the glass names the next
            first = left[far[left].argmin()]; for_ = left[(n[left] @ n[first] > 0.97)]; here = for_[np.abs((place[for_] - place[first]) @ n[first]) < 0.03]
            if far[first] > 0.22: break
            face[here] = face.max() + 1; left = np.setdiff1d(left, here)
        mine, far, face = (x[face >= 0] for x in (mine, far, face))
        for f in np.flatnonzero(np.bincount(face) >= 24):                 # one flat surface at a time
            m = np.flatnonzero(face == f); d = far[m]; close, wide = d < 0.22, d > 0.8; back = np.clip((NEAR - d) / 0.3, 0, 1)[:, None]; out = np.clip((d - 0.6) / 0.4, 0, 1)[:, None]
            if close.sum() < 6: continue
            for x, y in zip(lights, new):
                v = x[mine[m]]; rest = np.percentile(v[wide] if wide.sum() > 23 else v, 30, axis=0); top = np.maximum(np.sqrt(np.maximum(v[close], 0)).mean(0) ** 2, rest)
                glow = rest + (top - rest) * (1 + (d[:, None] / FALL) ** 2) ** -1.5; held = np.minimum(v, glow * 1.06)       # further off the wall keeps its own light, but no patch brighter than the lamp could make
                y[mine[m]] = v * (1 - back) + back * (glow * (1 - out) + held * out)
            many += len(m)
    return new, many
