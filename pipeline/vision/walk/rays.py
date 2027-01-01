"""Rays through a building's triangles: a tree of boxes, and how far one can look."""
import numpy as np
from numba import njit


@njit(cache=True)
def grow(lo, hi, mid):
    """A tree of boxes over the triangles, four to a leaf."""
    n = len(mid); order = np.arange(n); size = 2 * (n // 2 + 2) + 4 * 64
    a, b = np.empty((size, 3)), np.empty((size, 3)); left, first, count = np.zeros(size, np.int64), np.zeros(size, np.int64), np.zeros(size, np.int64)
    first[0], count[0] = 0, n; used = 1; heap = [0]
    while len(heap):
        k = heap.pop(); f, c = first[k], count[k]; own = order[f:f + c]
        for j in range(3):
            a[k, j], b[k, j] = 1e18, -1e18
        for i in own:
            for j in range(3):
                a[k, j] = min(a[k, j], lo[i, j]); b[k, j] = max(b[k, j], hi[i, j])
        if c <= 4: continue
        axis, best = 0, -1.0
        for j in range(3):
            p, q = 1e18, -1e18
            for i in own:
                p, q = min(p, mid[i, j]), max(q, mid[i, j])
            if q - p > best: axis, best = j, q - p
        val = mid[own, axis]; m = c // 2; order[f:f + c] = own[np.argpartition(val, m)] if c > 32 else own[np.argsort(val)]
        left[k] = used; first[used], count[used] = f, m; first[used + 1], count[used + 1] = f + m, c - m; count[k] = 0
        heap.append(used); heap.append(used + 1); used += 2
    return a[:used], b[:used], left[:used], first[:used], count[:used], order


@njit(cache=True)
def meets(o, d, A, U, V, box, t0, t1, nearest):
    """How far along o + t d the first triangle stands between t0 and t1, or 2. With `nearest` false, any one will do."""
    a, b, left, first, count, order = box; heap = np.empty(96, np.int64); heap[0] = 0; top = 1; found = 2.0; lim = t1
    while top:
        top -= 1; k = heap[top]; p, q = t0, lim; miss = False
        for j in range(3):
            if abs(d[j]) < 1e-12:
                if o[j] < a[k, j] or o[j] > b[k, j]: miss = True; break
            else:
                u, v = (a[k, j] - o[j]) / d[j], (b[k, j] - o[j]) / d[j]
                if u > v: u, v = v, u
                p, q = max(p, u), min(q, v)
                if p > q: miss = True; break
        if miss: continue
        if count[k] == 0: heap[top] = left[k]; heap[top + 1] = left[k] + 1; top += 2; continue
        for i in order[first[k]:first[k] + count[k]]:
            hx, hy, hz = d[1] * V[i, 2] - d[2] * V[i, 1], d[2] * V[i, 0] - d[0] * V[i, 2], d[0] * V[i, 1] - d[1] * V[i, 0]
            det = U[i, 0] * hx + U[i, 1] * hy + U[i, 2] * hz
            if abs(det) < 1e-12: continue
            sx, sy, sz = o[0] - A[i, 0], o[1] - A[i, 1], o[2] - A[i, 2]; u = (sx * hx + sy * hy + sz * hz) / det
            if u < 0 or u > 1: continue
            qx, qy, qz = sy * U[i, 2] - sz * U[i, 1], sz * U[i, 0] - sx * U[i, 2], sx * U[i, 1] - sy * U[i, 0]; v = (d[0] * qx + d[1] * qy + d[2] * qz) / det
            if v < 0 or u + v > 1: continue
            t = (V[i, 0] * qx + V[i, 1] * qy + V[i, 2] * qz) / det
            if t0 < t < lim:
                if not nearest: return t
                found = lim = t
    return found
