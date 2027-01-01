"""The soft light of bake.py's cards, carried to every corner of a building, and the browser's file.

python light.py <raw.npz from bake.py> <out.glb> [least edge to cut, 0.06 m]          needs numpy, scipy and numba, not Blender

Every corner takes the mean of the cards about it that face its way, lie in its plane and stand in its sight, so that daylight above a ceiling never
reaches the wall below. Where a wall runs on past a ceiling, a floor or another wall, its faces are cut along that line, and each side keeps its own light.
In a dim room, where the few rays that found the window leave blotches, the mean is taken wider. Shape and place are never changed.
"""
import json
import struct
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree

began = time.time()
say = lambda *x: print(f"{time.time() - began:6.1f} s", *x, flush=True)
raw = np.load(sys.argv[1]); at, tri, nor, paint, shine = (raw[k] for k in ("at", "tri", "nor", "paint", "shine"))
at, nor, tri = at.astype(np.float64), nor.astype(np.float64), tri.astype(np.int64)
spot, sides, soft, near = raw["spot"].astype(np.float64), raw["sides"].astype(np.float64), raw["soft"].astype(np.float64), float(raw["near"])
OFF, FAR, MANY, LEAST = 0.015, 1.3, 96, float(sys.argv[3]) if len(sys.argv) > 3 else 0.06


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


@njit(parallel=True, cache=True)
def carry(pos, way, near_by, spot, sides, soft, A, U, V, box):
    n = len(pos); c = np.zeros((n, 3)); ok = np.zeros(n, np.bool_)
    for i in prange(n):
        o = pos[i] + way[i] * OFF; got = np.empty(near_by.shape[1], np.int64); m = 0
        for j in near_by[i]:
            if j >= len(spot): break
            if (sides[j] * way[i]).sum() < 0.72: continue
            r = spot[j] - pos[i]
            if abs((r * way[i]).sum()) > 0.03 + 0.25 * np.sqrt((r * r).sum()): continue
            if meets(o, spot[j] + sides[j] * (OFF - 0.005) - o, A, U, V, box, 1e-3, 0.999, False) < 2: continue
            got[m] = j; m += 1
        if m == 0: continue
        lum = np.empty(m)
        for k in range(m): lum[k] = soft[got[k]].mean()
        floor = 0.1 * np.median(lum); fine, wide = np.zeros(3), np.zeros(3); wf = ww = 0.0          # a card that lies half buried says nothing
        for k in range(m):
            if lum[k] < floor: continue
            j = got[k]; r2 = ((spot[j] - pos[i]) ** 2).sum(); f, w = np.exp(-r2 / 0.08) + 1e-9, np.exp(-r2 / 0.6) + 1e-9
            fine += soft[j] * f; wide += soft[j] * w; wf += f; ww += w
        fine /= wf; wide /= ww; dim = wide.mean(); share = min(0.8, max(0.0, (0.3 - dim) / 0.25)); level = fine.mean() * (1 - share) + dim * share
        c[i] = wide / max(dim, 1e-6) * level; ok[i] = True
    return c, ok


@njit(parallel=True, cache=True)
def crossings(p, q, way, A, U, V, box):
    """Where the straight line from p to q, held just in front of the surface, is met by something."""
    t = np.empty(len(p))
    for i in prange(len(p)): t[i] = meets(p[i] + way[i] * OFF, q[i] - p[i], A, U, V, box, 0.02, 0.98, True)
    return t


@njit(parallel=True, cache=True)
def open_at(P, Q, R, way, A, U, V, box, tries, free):
    """A point of each triangle from which one can look straight out for `free` metres, or nan: the bottom of a joint is seen, what lies behind plaster is not."""
    out = np.full((len(P), 3), np.nan)
    for i in prange(len(P)):
        for k in range(tries):
            u, v = (0.5 + k * 0.7548776662466927) % 1.0, (0.5 + k * 0.5698402909980532) % 1.0
            if u + v > 1: u, v = 1 - u, 1 - v
            o = P[i] + (Q[i] - P[i]) * u + (R[i] - P[i]) * v
            if meets(o + way[i] * 0.002, way[i] * free, A, U, V, box, 1e-3, 1.0, False) == 2: out[i] = o; break
    return out


one, two, three = at[tri[:, 0]], at[tri[:, 1]], at[tri[:, 2]]; all_ = np.stack([one, two, three]); A, U, V = one.copy(), two - one, three - one
box = grow(all_.min(0), all_.max(0), all_.mean(0)); say(len(tri), "triangles in", len(box[0]), "boxes"); del all_, one, two, three
tree = cKDTree(spot)


def light(which):
    """Both faces' light at these corners. Each is judged a hand's breadth inside the triangles that use it, so that a cut's two sides differ."""
    mask = np.zeros(len(at), bool); mask[which] = True; own = tri[mask[tri].any(1)]; mid = at[own].mean(1); lean, many = np.zeros((len(at), 3)), np.zeros(len(at))
    for k in range(3): np.add.at(lean, own[:, k], mid - at[own[:, k]]); np.add.at(many, own[:, k], 1)
    lean = lean[which] / np.maximum(many[which], 1)[:, None]; far = np.linalg.norm(lean, axis=1)[:, None]; pos = at[which] + lean * np.minimum(0.5, 0.05 / np.maximum(far, 1e-9))
    out = [np.zeros((len(which), 3)), np.zeros(len(which), bool), np.zeros((len(which), 3)), np.zeros(len(which), bool)]
    for i in range(0, len(which), 400000):
        s = slice(i, i + 400000); _, found = tree.query(pos[s], k=MANY, distance_upper_bound=FAR, workers=4)
        out[0][s], out[1][s] = carry(pos[s], nor[which][s], found, spot, sides, soft, A, U, V, box)
        out[2][s], out[3][s] = carry(pos[s], -nor[which][s], found, spot, sides, soft, A, U, V, box)
    bright = shine[which] > 0
    for f, a in (out[:2], out[2:]): f[bright] = shine[which][bright][:, None]; a |= bright
    return out


def rests(P, D, L, spots, names):
    """The corners that may lie on each edge: those within half a step of points set along it."""
    tree_, step = cKDTree(spots), 0.15; many = np.ceil(L / step).astype(np.int64); own = np.repeat(np.arange(len(L)), many); k = np.arange(len(own)) - np.repeat(np.cumsum(many) - many, many)
    pos = P[own] + D[own] * ((k + 0.5) / many[own])[:, None]; got = tree_.query_ball_point(pos, (L / many / 2)[own] + 0.0007, workers=4)
    size = np.fromiter((len(x) for x in got), np.int64, len(got)); return np.repeat(own, size), names[np.fromiter((y for x in got for y in x), np.int64, size.sum())]


def edges():
    """Every edge once, by the places of its two ends, the lower first."""
    p, q = place[tri], place[np.roll(tri, -1, 1)]; names, edge = np.unique(np.minimum(p, q) * (place.max() + 1) + np.maximum(p, q), return_inverse=True)
    return names, edge.reshape(-1, 3), p > q


def divide(edge, turned, where, onto=None):
    """Cuts every triangle at the points given on its edges (2: none). `onto` names the place where an edge's point lies, if one is there already."""
    global at, nor, paint, shine, place, tri
    has = where[edge] < 1.5; hit = np.flatnonzero(has.any(1)); T, H, E_, W = tri[hit], has[hit], edge[hit], turned[hit]
    # The new corners: one for each side of a line, one for both where an edge is only halved. Found by the edge's own two corners.
    a_, b_ = T, np.roll(T, -1, 1); share = where[E_]; share = np.where(W, 1 - share, share); half = (share == 0.5) | (onto is not None); base = len(at)
    p, q = np.where(W, b_, a_)[H], np.where(W, a_, b_)[H]; s = where[E_][H]; _, first, back = np.unique(p * base + q, return_index=True, return_inverse=True); m = len(first)
    p, q, s = p[first], q[first], s[first][:, None]; blend = lambda x: x[p] * (1 - s if x.ndim > 1 else 1 - s[:, 0]) + x[q] * (s if x.ndim > 1 else s[:, 0])
    spots = np.zeros_like(E_); spots[H] = base + back                     # the corner on the side of the edge's lower end; that of the upper end stands m further on
    at, nor, paint, shine = (np.concatenate([x, y := blend(x), y]) for x in (at, nor, paint, shine)); g = np.unique(E_[H][first], return_inverse=True)[1] + place.max() + 1 if onto is None else onto[E_[H][first]]; place = np.concatenate([place, g, g])
    if onto is not None: at[base:] = home[place[base:]]
    nor /= np.linalg.norm(nor, axis=1)[:, None] + 1e-12
    near_a = spots + np.where(half | ~W, 0, m); near_b = spots + np.where(half | W, 0, m)      # the new corner on edge k that keeps with its first end, and with its second
    count = H.sum(1); parts = [np.delete(tri, hit, 0)]; pick = lambda x, r, k: x[r, k % 3]
    r = np.flatnonzero(count == 1); k = H[r].argmax(1); o, u, z = pick(T, r, k), pick(T, r, k + 1), pick(T, r, k + 2)
    parts += [np.stack([o, pick(near_a, r, k), z], 1), np.stack([pick(near_b, r, k), u, z], 1)]
    r = np.flatnonzero(count == 2); k = (H[r].argmin(1) + 2) % 3; o, u, z = pick(T, r, k), pick(T, r, k + 1), pick(T, r, k + 2)      # o stands alone, across from the whole edge
    parts += [np.stack([o, pick(near_a, r, k), pick(near_b, r, k + 2)], 1), np.stack([pick(near_b, r, k), u, z], 1), np.stack([pick(near_b, r, k), z, pick(near_a, r, k + 2)], 1)]
    r = np.flatnonzero(count == 3)
    for k in range(3): parts.append(np.stack([T[r, k], near_a[r, k], near_b[r, (k + 2) % 3]], 1))
    parts.append(near_a[r]); fresh = np.concatenate(parts[1:]); tri = np.concatenate(parts)
    return fresh


# Corners that share a place are held to one place, so that whatever is cut stays closed.
_, first, place = np.unique(np.round(at * 5000).astype(np.int64), axis=0, return_index=True, return_inverse=True); place = place.ravel(); home = at[first]; at = home[place]
# Where the corner of one triangle rests on the edge of its neighbour, the neighbour is cut there too, or light shows through the seam once the mesh is thinned.
for turn in range(12):
    names, edge, turned = edges(); times = np.bincount(edge.ravel(), minlength=len(names)); lone = np.flatnonzero((times == 1) & (names // (place.max() + 1) != names % (place.max() + 1)))
    p, q = names[lone] // (place.max() + 1), names[lone] % (place.max() + 1); ends = np.unique(np.concatenate([p, q])); P, D = home[p], home[q] - home[p]; L = np.linalg.norm(D, axis=1)
    near_ = np.abs(home[p]).max(1) < near + 6; p, q, P, D, L, lone = (x[near_ & (L > 0.004)] for x in (p, q, P, D, L, lone))
    owner, found = rests(P, D, L, home[ends], ends)
    if not len(owner): break
    r = home[found] - P[owner]; t = (r * D[owner]).sum(1) / L[owner] ** 2; off = np.linalg.norm(r - t[:, None] * D[owner], axis=1)
    good = (off < 0.0006) & (t * L[owner] > 0.001) & ((1 - t) * L[owner] > 0.001); owner, found, t = owner[good], found[good], t[good]
    if not len(owner): break
    order = np.lexsort((np.abs(t - 0.5), owner)); owner, found, t = owner[order], found[order], t[order]; _, f1 = np.unique(owner, return_index=True)
    where = np.full(len(names), 2.0); onto = np.zeros(len(names), np.int64); where[lone[owner[f1]]] = t[f1]; onto[lone[owner[f1]]] = found[f1]; divide(edge, turned, where, onto); say("seams closed", len(f1))
c, hits, c2, hits2 = light(np.arange(len(at))); say("light carried; median", np.median(c[hits], 0).round(3), "without any:", round(100 * float((~hits & ~hits2).mean())), "%")
for turn in range(7):
    ends = at[tri]; long = np.linalg.norm(ends - np.roll(ends, -1, 1), axis=2); u1 = (np.ptp(x := c[tri].mean(2), axis=1) > 0.03 + 0.4 * x.min(1)) & hits[tri].any(1)
    u2 = (np.ptp(x := c2[tri].mean(2), axis=1) > 0.03 + 0.4 * x.min(1)) & hits2[tri].any(1)
    want = np.flatnonzero((u1 | u2) & (long.max(1) > LEAST) & (np.abs(ends).max(2).max(1) < near + 6))
    if not len(want): break
    t = tri[want]; way = np.where(u1[want][:, None], 1, -1) * nor[t].mean(1); way /= np.linalg.norm(way, axis=1)[:, None] + 1e-12
    cut = np.stack([crossings(at[t[:, k]], at[t[:, (k + 1) % 3]], way, A, U, V, box) for k in range(3)], 1)
    # A line that passes within a finger of a corner makes no sliver: the triangle gets that corner for itself, and so the light of its own side.
    size = long[want]; first_, last_ = cut * size < 0.012, (cut < 1.5) & ((1 - cut) * size < 0.012); mine = first_ | np.roll(last_, 1, 1); cut[first_ | last_] = 2
    alone = tri[want][mine]; tri[np.repeat(want, 3).reshape(-1, 3)[mine], np.tile(np.arange(3), (len(want), 1))[mine]] = len(at) + np.arange(len(alone))
    at, nor, paint, shine, place, c, c2, hits, hits2 = (np.concatenate([x, x[alone]]) for x in (at, nor, paint, shine, place, c, c2, hits, hits2)); alone = np.arange(len(at) - len(alone), len(at))
    met = cut < 1.5; clean = met.sum(1) == 2
    # Every edge has one point at most where it is cut, and every triangle that has the edge is cut there. A line that runs right through cuts two edges
    # and parts the light on its two sides; elsewhere the longest edge is halved.
    names, edge, turned = edges(); where = np.full(len(names), 2.0)
    rough = want[~clean]; where[edge[rough, long[rough].argmax(1)]] = 0.5
    e, v, w = edge[want][clean], np.where(turned[want][clean], 1 - cut[clean], cut[clean]), met[clean]; where[e[w]] = v[w]
    fresh = divide(edge, turned, where)
    which = np.unique(np.concatenate([fresh.ravel(), alone])); f, a, g, b = light(which); old = len(c)
    c, c2 = (np.concatenate([x, np.zeros((len(at) - old, 3))]) for x in (c, c2)); hits, hits2 = (np.concatenate([x, np.zeros(len(at) - old, bool)]) for x in (hits, hits2))
    c[which], hits[which], c2[which], hits2[which] = f, a, g, b; say("line cuts", int(clean.sum()), "halved", len(rough))
# Where the light still leaps from one end of a triangle to the other, as behind an altar that stands a finger off its wall, no line was met and the leap would
# smear along it. What is seen in the triangle's middle decides: a corner far from that gets a copy for this triangle alone, with the middle's light.
ends = at[tri]; long = np.linalg.norm(ends - np.roll(ends, -1, 1), axis=2).max(1); inside = np.abs(ends).max(2).max(1) < near + 6; fixed = 0
for side in (1, -1):
    f, a = (c, hits) if side == 1 else (c2, hits2); x = f[tri].mean(2); leap = np.flatnonzero(inside & (long > 0.05) & a[tri].all(1) & (shine[tri] <= 0).all(1) & (np.ptp(x, axis=1) > 0.03 + 0.45 * x.max(1)))
    if not len(leap): continue
    t = tri[leap]; mid = at[t].mean(1).astype(at.dtype); way = nor[t].mean(1); way = (side * way / (np.linalg.norm(way, axis=1)[:, None] + 1e-12)).astype(nor.dtype)
    _, found = tree.query(mid, k=MANY, distance_upper_bound=FAR, workers=4); g, seen = carry(mid, way, found, spot, sides, soft, A, U, V, box)
    wrong = seen[:, None] & (np.abs(x[leap] - g.mean(1)[:, None]) > 0.35 * np.maximum(x[leap], g.mean(1)[:, None])); r, k = np.nonzero(wrong); alone = t[r, k]; n = len(at)
    tri[leap[r], k] = n + np.arange(len(alone)); at, nor, paint, shine, place, c, c2, hits, hits2 = (np.concatenate([y, y[alone]]) for y in (at, nor, paint, shine, place, c, c2, hits, hits2))
    (c if side == 1 else c2)[n:] = g[r]; fixed += len(alone)
say("leaps mended", fixed)
# No card lies in a joint two centimetres wide, yet the eye looks into it. Where a face has corners that no card saw on one side, and one can look straight out from some
# point of it on that side, it gets the light that falls there. Without that it would borrow the light of its other side, or be dropped: a black line in the wall.
kept = 0
for side in (1, -1):
    f, a = (c, hits) if side == 1 else (c2, hits2); lost = np.flatnonzero(~a[tri].all(1) & (np.abs(at[tri]).max(2).max(1) < near + 6) & (shine[tri] <= 0).all(1)); t = tri[lost]
    P, Q, R = at[t[:, 0]].astype(np.float64), at[t[:, 1]].astype(np.float64), at[t[:, 2]].astype(np.float64); way = np.cross(Q - P, R - P); way /= np.linalg.norm(way, axis=1)[:, None] + 1e-15
    way *= np.where((way * nor[t].mean(1)).sum(1) < 0, -side, side)[:, None]; spot_ = open_at(P, Q, R, way, A, U, V, box, 48, 0.3); good = np.flatnonzero(~np.isnan(spot_[:, 0]) & (np.linalg.norm(way, axis=1) > 0.5))
    g, lit = np.zeros((len(good), 3)), np.zeros(len(good), bool)
    for i in range(0, len(good), 400000):
        s = slice(i, i + 400000); pos = spot_[good[s]] + way[good[s]] * 0.03; _, found = tree.query(pos, k=MANY, distance_upper_bound=FAR, workers=4); g[s], lit[s] = carry(pos, way[good[s]], found, spot, sides, soft, A, U, V, box)
    own = lost[good][lit]; n = len(at); alone = tri[own].ravel(); tri[own] = n + np.arange(len(alone)).reshape(-1, 3); was, had = f[alone], a[alone]; joint = np.repeat(g[lit], 3, 0)
    at, nor, paint, shine, place, c, c2, hits, hits2 = (np.concatenate([y, y[alone]]) for y in (at, nor, paint, shine, place, c, c2, hits, hits2))
    (c if side == 1 else c2)[n:] = np.where(had[:, None], np.maximum(was, 0.4 * joint), 0.7 * joint); (hits if side == 1 else hits2)[n:] = True; kept += len(own)        # a joint takes about seven tenths of the wall's light
say("joints kept", kept)
# A corner that no card can see takes the light of the corners it is joined to, step by step along its own surface, which ends at every line that was cut. So a strip behind
# a frame isn't a hole, and nothing is borrowed through a ceiling or from the other side of a wall. Then a corner far darker than those it is joined to is lifted:
# a lone card in a pocket behind a lamp says nothing of the wall.
for f, a in ((c, hits), (c2, hits2)):
    for turn in range(16):
        have = a[tri]; todo = tri[have.any(1) & ~have.all(1)]
        if not len(todo): break
        give = a[todo]; total = (f[todo] * give[:, :, None]).sum(1); n = give.sum(1); u, back = np.unique(todo, return_inverse=True); back = back.reshape(-1, 3)
        many = np.bincount(back.ravel(), np.repeat(n, 3), len(u)); got = np.stack([np.bincount(back.ravel(), np.repeat(total[:, k], 3), len(u)) for k in range(3)], 1) / many[:, None]
        new = ~a[u]; f[u[new]] = got[new]; a[u[new]] = True
    for turn in range(4):
        lum = f.mean(1); have = a & (shine <= 0); t = tri[have[tri].all(1)]; rest = lum[t].sum(1)[:, None] - lum[t]
        about = np.bincount(t.ravel(), rest.ravel(), len(f)) / np.maximum(2 * np.bincount(t.ravel(), minlength=len(f)), 1); low = have & (lum < 0.5 * about)
        f[low] *= (0.5 * about[low] / np.maximum(lum[low], 1e-6))[:, None]
say("evened"); own, had = c[~hits2], ~hits2; c[~hits] = c2[~hits]; c2[had] = own
seen = (hits | hits2)[tri].any(1); del f, g, a, t, own, had, A, U, V, box, tree, spot, sides, soft, place, home, hits, hits2       # a street of shops fills the memory here
say(len(tri), "triangles;", int((~seen).sum()), "lie buried and are left out")
used, tri = np.unique(tri[seen], return_inverse=True); at, nor, c, c2, paint, n = at[used], nor[used], c[used], c2[used], paint[used], len(used); tri = tri.reshape(-1)
eight = lambda x: np.concatenate([(np.sqrt(np.clip(x, 0, 1)) * 255 + 0.5).astype(np.uint8), np.full((n, 1), 255, np.uint8)], 1).tobytes()
up3 = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1).astype("<f4")
at = up3(at); blob = [at.tobytes(), up3(nor).tobytes(), eight(paint), eight(c / 4), eight(c2 / 4), tri.astype("<u4").tobytes()]
views, off = [], 0
for i, x in enumerate(blob): views.append({"buffer": 0, "byteOffset": off, "byteLength": len(x), "target": 34963 if i == 5 else 34962}); off += len(x)
tone = [{"bufferView": k, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"} for k in (2, 3, 4)]
doc = {"asset": {"version": "2.0", "generator": "Portolago walk/light.py", "copyright": "Portolago contributors, CC BY-SA 4.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
       "nodes": [{"mesh": 0, "name": "walk"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "COLOR_1": 3, "COLOR_2": 4}, "indices": 5, "material": 0}]}],
       "materials": [{"doubleSided": True}], "buffers": [{"byteLength": off}], "bufferViews": views,
       "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": at.min(0).tolist(), "max": at.max(0).tolist()},
                     {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"}, *tone, {"bufferView": 5, "componentType": 5125, "count": len(tri), "type": "SCALAR"}]}
j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4); data = b"".join(blob); data += b"\0" * (-len(data) % 4)
Path(sys.argv[2]).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(data)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(data), b"BIN\0") + data)
say("written", sys.argv[2], round(Path(sys.argv[2]).stat().st_size / 1e6, 1), "MB")
