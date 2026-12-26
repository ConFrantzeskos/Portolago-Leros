"""Water, steam, fire and smoke as a layer of their own, laid over the picture after it is taken.

Cycles takes the plate: bay, ships and aircraft, with the clouds' shadow, their reflection and the light of the fire, but not the clouds.
It also takes the distance of everything in it. The clouds are then drawn here, straight from the pictures that plume.py makes and
cloudlight.py lights, each ray stopping where the plate has something solid. So a cloud can be changed, or one made elsewhere put in its
place, without a new plate.

raid.py uses all this. Its `join` lays the clouds over a shot's plates again, with another maker's explosion if one is given, and its `pack`
writes what such a maker needs: see film/site/review/explosion.md.
"""

import json
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np
from numba import njit, prange

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cloudlight

BLOCK = 8                                                             # cells to a side of the boxes that are skipped when empty
AIR = 0.00005                                                         # haze: what a metre of the morning's air takes. After a north wind one sees some 75 km


class Cloud:
    """One picture of one cloud, standing in the grid: at = its source, turn = degrees, size = how many times larger than it was made."""

    def __init__(self, path, kind, at, turn=0.0, size=1.0, thick=1.0, name=""):
        self.kind, self.at, self.turn, self.size, self.name = kind, np.array(at, float), turn, size, name
        s = cloudlight.KINDS[kind]
        with np.load(path) as d:
            dark = "sky" not in d and min(d["soot"].shape) > 1
        if dark:                                                      # its light has not been worked out beforehand
            cloudlight.lit(path, kind, turn)
        with np.load(path) as d:
            self.soot = (d["soot"].astype(np.float32) / 65535) ** 2 * np.float32(d["top"][0] * s["thick"] * thick / size)      # what a metre takes
            self.heat = d["heat"].astype(np.float32) / 255 * np.float32(d["top"][1])
            self.corner, self.cell = d["corner"].astype(float), float(d["cell"])
            self.empty = "sky" not in d or min(self.soot.shape) < 2
            if self.empty:
                return
            self.sun, self.wide = d["sun"].astype(np.float32) / 255, int(d["wide"])
            soft, sky = (d["soft"].astype(np.float32) / 65535) ** 2 * d["bright"][0], (d["sky"].astype(np.float32) / 65535) ** 2 * d["bright"][1]
            self.soft = np.concatenate([soft[..., None], sky], 3)
        self.white, self.ahead = np.array(s["white"]), s["ahead"]

    def box(self):
        """Its corners in the grid."""
        n = np.array(self.soot.shape)
        p = np.array([[self.corner[a] + (k >> a & 1) * n[a] * self.cell for a in range(3)] for k in range(8)]) * self.size
        c, s = cos(radians(self.turn)), sin(radians(self.turn))
        return np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2]], 1) + self.at


@njit(cache=True, parallel=True)
def boxes(a, n):
    """The greatest value in each box of n cells, one cell beyond it counted too."""
    m = [(s + n - 1) // n for s in a.shape]
    out = np.zeros((m[0], m[1], m[2]), np.float32)
    for i in prange(m[0]):
        for j in range(m[1]):
            for k in range(m[2]):
                out[i, j, k] = a[i * n:i * n + n + 1, j * n:j * n + n + 1, k * n:k * n + n + 1].max()
    return out


def bundle(clouds):
    """Several clouds of different sizes in plain rows of numbers, as the fast code wants them."""
    soot, heat, sun, soft, full, rows, marks = [], [], [], [], [], [], []
    at = np.zeros(3, int)
    for c in clouds:
        f = boxes(c.soot, BLOCK)
        marks.append((*at, *c.soot.shape, *c.soft.shape[:3], *f.shape, c.wide))
        rows.append((*c.at, c.turn, c.size, *c.corner, c.cell, c.ahead, *c.white, float(c.heat.max() > 260)))
        soot.append(c.soot.ravel())
        heat.append(c.heat.ravel())
        sun.append(c.sun.ravel())
        soft.append(c.soft.reshape(-1, 4))
        full.append(f.ravel())
        at = at + [c.soot.size, soft[-1].shape[0], f.size]
    return tuple(np.concatenate(a) for a in (soot, heat, sun, soft, full)) + (np.array(rows, float), np.array(marks, np.int64))


@njit(cache=True, fastmath=True, nogil=True)
def value(a, o, ny, nz, i, j, k, u, v, w):
    p = o + (i * ny + j) * nz + k
    q, r, s = p + nz, p + ny * nz, p + (ny + 1) * nz
    return ((1 - u) * ((1 - v) * ((1 - w) * a[p] + w * a[p + 1]) + v * ((1 - w) * a[q] + w * a[q + 1]))
            + u * ((1 - v) * ((1 - w) * a[r] + w * a[r + 1]) + v * ((1 - w) * a[s] + w * a[s + 1])))


@njit(cache=True, fastmath=True, nogil=True)
def ray(o, d, stop, share, soot, heat, sun, soft, full, rows, marks, sun_way, sun_light, fine, air, q, C, F, T):
    """One ray through all the clouds together. It adds to the last three."""
    S, M, rest = stop.shape[0], rows.shape[0], 1.0
    long = np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
    p0, dp, near, far, bright, off = np.empty((M, 3)), np.empty((M, 3)), np.empty(M), np.empty(M), np.empty(M), np.empty(M)
    some = 1e30
    for c in range(M):
        r, m = rows[c], marks[c]
        a = np.pi / 180 * r[3]
        ca, sa, h = np.cos(a), np.sin(a), r[4] * r[8]
        x, y, z = o[0] - r[0], o[1] - r[1], o[2] - r[2]
        p0[c, 0] = (x * ca + y * sa) / h - r[5] / r[8] - 0.5
        p0[c, 1] = (-x * sa + y * ca) / h - r[6] / r[8] - 0.5
        p0[c, 2] = z / h - r[7] / r[8] - 0.5
        dp[c, 0], dp[c, 1], dp[c, 2] = (d[0] * ca + d[1] * sa) / h, (-d[0] * sa + d[1] * ca) / h, d[2] / h
        lo, hi = 0.0, 1e30
        for e in range(3):
            top = m[3 + e] - 1.001
            if abs(dp[c, e]) < 1e-12:
                if p0[c, e] < 0 or p0[c, e] > top:
                    hi = -1.0
                continue
            t0, t1 = -p0[c, e] / dp[c, e], (top - p0[c, e]) / dp[c, e]
            lo, hi = max(lo, min(t0, t1)), min(hi, max(t0, t1))
        near[c], far[c] = lo, hi
        if lo < hi:
            some = min(some, lo)
        g = r[9]
        turned = (d[0] * sun_way[0] + d[1] * sun_way[1] + d[2] * sun_way[2]) / long
        bright[c] = (1 - g * g) / (4 * np.pi * (1 + g * g - 2 * g * turned) ** 1.5)
    if some >= stop[S - 1]:
        return
    t, left, s, first = some, 1.0, 0, True
    while s < S and stop[s] <= t:
        rest -= share[s]
        s += 1
    while left > 0.002 and s < S:
        step, ahead_, jump, inside = 1e30, 1e30, 1e30, False
        for c in range(M):
            off[c] = 0.0
            if t >= far[c] or near[c] >= far[c]:
                continue
            if t < near[c]:
                ahead_ = min(ahead_, near[c])
                continue
            inside = True
            m = marks[c]
            x, y, z = p0[c, 0] + t * dp[c, 0], p0[c, 1] + t * dp[c, 1], p0[c, 2] + t * dp[c, 2]
            i, j, k = int(x) // BLOCK, int(y) // BLOCK, int(z) // BLOCK
            i, j, k = min(max(i, 0), m[9] - 1), min(max(j, 0), m[10] - 1), min(max(k, 0), m[11] - 1)
            size = rows[c, 4] * rows[c, 8] / long
            if full[m[2] + (i * m[10] + j) * m[11] + k] > 1e-5:
                off[c] = 1.0
                step = min(step, fine * size)
            else:
                out = 1e30
                for box, e, v in ((i, 0, x), (j, 1, y), (k, 2, z)):
                    if dp[c, e] > 1e-12:
                        out = min(out, ((box + 1) * BLOCK - v) / dp[c, e])
                    elif dp[c, e] < -1e-12:
                        out = min(out, (box * BLOCK - v) / dp[c, e])
                jump = min(jump, max(out, 0.0) + 0.02 * size)
        if not inside:
            if ahead_ > 1e29:
                break
            go = ahead_ - t + 1e-6
        else:
            go = min(step, jump, max(ahead_ - t, 1e-4))
            if first and step < 1e29:
                go, first = go * (0.05 + 0.95 * q), False
        until = min(t + go, stop[s])
        go = max(until - t, 0.0)
        if step < 1e29 and go > 0:
            mid = t + 0.5 * go
            take, r0, r1, r2, f0, f1, f2 = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
            for c in range(M):
                if off[c] == 0.0:
                    continue
                m, r = marks[c], rows[c]
                x, y, z = p0[c, 0] + mid * dp[c, 0], p0[c, 1] + mid * dp[c, 1], p0[c, 2] + mid * dp[c, 2]
                if x < 0 or y < 0 or z < 0 or x > m[3] - 1.001 or y > m[4] - 1.001 or z > m[5] - 1.001:
                    continue
                i, j, k = int(x), int(y), int(z)
                u, v, w = x - i, y - j, z - k
                a = value(soot, m[0], m[4], m[5], i, j, k, u, v, w)
                if a < 1e-6:
                    continue
                lit = value(sun, m[0], m[4], m[5], i, j, k, u, v, w)
                wide = m[12]
                xs, ys, zs = (x + 0.5) / wide - 0.5, (y + 0.5) / wide - 0.5, (z + 0.5) / wide - 0.5
                xs, ys, zs = min(max(xs, 0.0), m[6] - 1.0), min(max(ys, 0.0), m[7] - 1.0), min(max(zs, 0.0), m[8] - 1.0)
                ii, jj, kk = int(xs), int(ys), int(zs)
                us, vs, ws = xs - ii, ys - jj, zs - kk
                j0, j1, j2, j3 = 0.0, 0.0, 0.0, 0.0
                for ei, wi in ((ii, 1 - us), (min(ii + 1, m[6] - 1), us)):
                    for ej, wj in ((jj, 1 - vs), (min(jj + 1, m[7] - 1), vs)):
                        for ek, wk in ((kk, 1 - ws), (min(kk + 1, m[8] - 1), ws)):
                            p, part = m[1] + (ei * m[7] + ej) * m[8] + ek, wi * wj * wk
                            j0 += part * soft[p, 0]
                            j1 += part * soft[p, 1]
                            j2 += part * soft[p, 2]
                            j3 += part * soft[p, 3]
                direct = lit * bright[c] + j0
                take += a
                r0 += a * r[10] * (sun_light[0] * direct + j1)
                r1 += a * r[11] * (sun_light[1] * direct + j2)
                r2 += a * r[12] * (sun_light[2] * direct + j3)
                if r[13] > 0:
                    hot = (value(heat, m[0], m[4], m[5], i, j, k, u, v, w) - 260.0) / 640.0
                    if hot > 0:
                        hot = min(hot, 1.0)
                        hot = hot * hot * (3 - 2 * hot)
                        shine = 22.0 * hot**2.2 / r[4]
                        f0 += shine * (0.9 + 0.1 * hot)
                        f1 += shine * (0.09 + 0.43 * hot)
                        f2 += shine * (0.008 + 0.162 * hot)
            if take > 1e-7:
                gone = 1 - np.exp(-take * go * long)
                clear = np.exp(-air * mid * long)                     # what the air between leaves of it
                weight = rest * left * gone / take * clear
                C[0] += weight * (r0 + f0)
                C[1] += weight * (r1 + f1)
                C[2] += weight * (r2 + f2)
                F[0] += weight * f0
                F[1] += weight * f1
                F[2] += weight * f2
                C[3] += rest * left * gone * (1 - clear)
                left *= 1 - gone
        t = until if step < 1e29 else until + 1e-9
        while s < S and stop[s] <= t + 1e-9:
            T[s] = left
            rest -= share[s]
            s += 1
    while s < S:
        T[s] = left if left > 0.002 else 0.0
        s += 1


@njit(parallel=True, cache=True)
def look(O, D, stop, share, soot, heat, sun, soft, full, rows, marks, sun_way, sun_light, fine, air, seed):
    """Follow every ray through all the clouds together.

    O = where rays start (one for all, or one each); D = their directions, not of unit length; stop = for each ray some distances in lengths of
    D, ascending, at which parts of the pixel meet something solid; share = how large those parts are, one in all. air = what a metre of clear air takes. Returns the clouds'
    light with, fourth, how much of the pixel is air before a cloud; the light of their fire alone; and what is left of the light behind them
    at each of those distances."""
    N, S = D.shape[0], stop.shape[1]
    C, F, T = np.zeros((N, 4), np.float32), np.zeros((N, 3), np.float32), np.ones((N, S), np.float32)
    for n in prange(N):
        start = (np.sin(n * 12.9898 + seed * 78.233) * 43758.5453) % 1.0                      # another for each ray, so that the steps leave no rings
        ray(O[n % O.shape[0]], D[n], stop[n], share[n], soot, heat, sun, soft, full, rows, marks, sun_way, sun_light, fine, air, start, C[n], F[n], T[n])
    return C, F, T


def through(O, D, stop, clouds, share=None, fine=0.7, seed=0, air=0.0):
    share = np.full(stop.shape, 1.0 / stop.shape[1]) if share is None else share
    clouds = [c for c in clouds if not c.empty]
    if not clouds:
        return np.zeros((len(D), 4), np.float32), np.zeros((len(D), 3), np.float32), np.ones(stop.shape, np.float32)
    return look(np.atleast_2d(np.asarray(O, float)), D, stop, share, *bundle(clouds), cloudlight.towards(), np.array(cloudlight.SUN), fine, air, seed)


# ---------------------------------------------------------------- over the plate

class Lens:
    """What a camera sees, kept beside its plate: place, axes, lens and shift."""

    def __init__(self, o=None, saved=None):
        if o is not None:
            m = np.array(o.matrix_world, float)
            saved = dict(at=m[:3, 3].tolist(), right=m[:3, 0].tolist(), up=m[:3, 1].tolist(), back=m[:3, 2].tolist(), lens=o.data.lens, shift=[o.data.shift_x, o.data.shift_y])
        self.saved = saved
        self.at, self.right, self.up, self.ahead = np.array(saved["at"]), np.array(saved["right"]), np.array(saved["up"]), -np.array(saved["back"])
        self.long, self.shift = saved["lens"] / 36.0, saved["shift"]

    def rays(self, w, h):
        """A direction for every pixel, one metre long along the axis, so that distances along it are those of the depth picture."""
        x = ((np.arange(w) + 0.5) / w - 0.5 + self.shift[0]) / self.long
        y = ((0.5 - (np.arange(h) + 0.5) / h) * h / w + self.shift[1]) / self.long
        return (self.ahead + x[None, :, None] * self.right + y[:, None, None] * self.up).reshape(-1, 3)

    def spot(self, p, w, h):
        """Where a place in the grid falls in the picture, in pixels, and how many of them a metre has there."""
        v = np.asarray(p, float) - self.at
        z = v @ self.ahead
        return (v @ self.right / z * self.long - self.shift[0] + 0.5) * w, (0.5 - (v @ self.up / z * self.long - self.shift[1]) * w / h) * h, self.long * w / z


def number(name):
    """The number under which Cycles files an object's matte: MurmurHash3 of its name, read as a fraction."""
    b, m = name.encode(), 0xFFFFFFFF
    turn = lambda x, r: (x << r | x >> 32 - r) & m
    h = 0
    for i in range(0, len(b) - len(b) % 4, 4):
        k = turn(int.from_bytes(b[i:i + 4], "little") * 0xCC9E2D51 & m, 15) * 0x1B873593 & m
        h = (turn(h ^ k, 13) * 5 + 0xE6546B64) & m
    k = int.from_bytes(b[len(b) - len(b) % 4:], "little")
    h ^= turn(k * 0xCC9E2D51 & m, 15) * 0x1B873593 & m
    h ^= len(b)
    h = (h ^ h >> 16) * 0x85EBCA6B & m
    h = (h ^ h >> 13) * 0xC2B2AE35 & m
    h ^= h >> 16
    if h >> 23 & 255 in (0, 255):
        h ^= 1 << 23
    return np.array([h], np.uint32).view(np.float32)[0]


class Deep:
    """What stands in front, kept beside its plate. mine = how much of each pixel the ships and aircraft fill, by the very rays that made the
    picture; near = how far off they are there; far = how far off the rest is."""

    def __init__(self, z=None, mattes=(), things=None, path=None):
        """things = {name: distance} of what may stand before a cloud. mattes = Cycles' object mattes, four numbers to a pixel."""
        if path is not None:
            with np.load(path) as d:
                self.mine, self.near, self.far = (d[k].astype(np.float32) for k in ("mine", "near", "far"))
                self.lens = Lens(saved=json.loads(str(d["lens"])))
            return
        z = np.minimum(z, 60000.0)
        self.mine, best, self.near = np.zeros_like(z), np.zeros_like(z), np.full_like(z, 60000.0)
        for name, off in things.items():
            k = number(name)
            mine = sum(np.where(m[..., a] == k, m[..., a + 1], 0) for m in mattes for a in (0, 2))
            if not mine.any():
                continue
            self.mine += mine
            here = np.where(np.abs(z - off) < 70, z, off)
            self.near = np.where(mine > best, here, self.near)
            best = np.maximum(best, mine)
        self.mine = np.clip(self.mine, 0, 1)
        self.far = beyond(z.astype(np.float32), self.mine.astype(np.float32), self.near.astype(np.float32))

    def save(self, path, lens):
        np.savez_compressed(path, lens=json.dumps(lens.saved), **{k: getattr(self, k).astype(np.float16) for k in ("mine", "near", "far")})


@njit(parallel=True, cache=True)
def beyond(z, mine, near):
    """The distance of what lies behind the ships, from pixels close by that see none of them."""
    h, w = z.shape
    out = z.copy()
    for y in prange(h):
        for x in range(w):
            if mine[y, x] < 0.01:
                continue
            most = 0.0
            for reach in (2, 6):
                for yy in range(max(y - reach, 0), min(y + reach + 1, h)):
                    for xx in range(max(x - reach, 0), min(x + reach + 1, w)):
                        if mine[yy, xx] < 0.01:
                            most = max(most, z[yy, xx])
                if most > 0:
                    break
            out[y, x] = most if most > 0 else 60000.0
    return out


@njit(parallel=True, cache=True)
def lay(plate, mine, far, C, Tn, Tf):
    """Clouds over the plate. Along a mast a pixel is part steel and part sky, and a cloud between the two takes from one and not from the
    other. So the far part's colour is borrowed from pixels close by that see nothing else."""
    h, w = mine.shape
    out = np.empty_like(plate)
    for y in prange(h):
        for x in range(w):
            a = mine[y, x]
            if a < 0.003 or a > 0.997 or abs(Tn[y, x] - Tf[y, x]) < 0.004:
                t = a * Tn[y, x] + (1 - a) * Tf[y, x]
                for q in range(3):
                    out[y, x, q] = plate[y, x, q] * t + C[y, x, q]
                continue
            b, n = np.zeros(3), 0.0
            for reach in (2, 5, 9):
                for yy in range(max(y - reach, 0), min(y + reach + 1, h)):
                    for xx in range(max(x - reach, 0), min(x + reach + 1, w)):
                        if mine[yy, xx] < 0.003 and 0.75 < far[yy, xx] / far[y, x] < 1.33:
                            n += 1
                            for q in range(3):
                                b[q] += plate[yy, xx, q]
                if n > 0:
                    break
            for q in range(3):                                         # a wire so thin that the matte barely knows it is dark, never a light one
                back = min((1 - a) * (b[q] / n if n > 0 else plate[y, x, q]), plate[y, x, q])
                steel = plate[y, x, q] - back
                if a < 0.3 and n > 0:
                    steel = min(steel, 0.5 * a * b[q] / n)
                out[y, x, q] = steel * Tn[y, x] + back * Tf[y, x] + C[y, x, q]
    return out


def over(plate, deep, lens, clouds, limits=None, seed=0, hazed=False):
    """(plate with the morning's haze and the clouds over it, the clouds' own light, what they leave of the plate). limits = (nearest, farthest)
    to draw between. hazed = the plate has its haze already."""
    h, w = plate.shape[:2]
    if not hazed:
        plate = haze(plate, deep, lens)
    a, b = limits or (0.0, 1e9)
    stop, share = np.stack([deep.near, deep.far], 2).reshape(-1, 2).astype(np.float64), np.stack([deep.mine, 1 - deep.mine], 2).reshape(-1, 2).astype(np.float64)
    turned = stop[:, 0] > stop[:, 1]                                  # the sea before a hull
    stop[turned], share[turned] = stop[turned][:, ::-1], share[turned][:, ::-1]
    D = lens.rays(w, h)
    C, F, T = through(lens.at + D * a if a else lens.at, D, np.clip(stop, a, b) - a, clouds, share, seed=seed, air=AIR)
    T[turned] = T[turned][:, ::-1]
    Tn, Tf = T[:, 0].reshape(h, w), T[:, 1].reshape(h, w)
    C = (C[:, :3] + C[:, 3:] * horizon(D)).reshape(h, w, 3)
    return lay(plate.astype(np.float32), deep.mine, deep.far, C, Tn, Tf), C, deep.mine * Tn + (1 - deep.mine) * Tf


def horizon(D):
    """The light that hazy air sends from each direction: that of the sky just above the horizon there."""
    bearing = np.degrees(np.arctan2(D[:, 0], D[:, 1])) % 360 / 45
    c = bearing.astype(int)
    f = (bearing - c)[:, None]
    low = cloudlight.SKY[0]
    return low[c % 8] * (1 - f) + low[(c + 1) % 8] * f


def haze(picture, deep, lens):
    """The morning's air between the camera and everything solid: it takes a little and sends a little of the sky by the horizon instead."""
    h, w = picture.shape[:2]
    D = lens.rays(w, h)
    long = np.sqrt((D * D).sum(1)).reshape(h, w)
    air = lambda z: np.where(z > 50000, 1.0, np.exp(-AIR * z * long))                          # the sky has its own already
    z = (deep.mine * air(deep.near) + (1 - deep.mine) * air(deep.far))[..., None]
    return (picture * z + horizon(D).reshape(h, w, 3) * (1 - z)).astype(np.float32)


# ---------------------------------------------------------------- taking the plate

def passes(scene, folder):
    """Have Cycles write distances and object mattes beside every picture. Returns a function that reads those of the last one."""
    import bpy

    layer = scene.view_layers[0]
    layer.use_pass_z, layer.use_pass_cryptomatte_object, layer.pass_cryptomatte_depth, layer.pass_alpha_threshold = True, True, 4, 0.02
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    bpy.context.view_layer.update()
    src, end, far = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("CompositorNodeComposite"), tree.nodes.new("CompositorNodeOutputFile")
    far.base_path = str(folder)
    far.format.file_format, far.format.color_mode, far.format.color_depth, far.format.exr_codec = "OPEN_EXR", "RGBA", "32", "ZIP"
    tree.links.new(src.outputs["Image"], end.inputs[0])
    far.file_slots.clear()
    for name, socket in (("z", "Depth"), ("m0", "CryptoObject00"), ("m1", "CryptoObject01")):
        far.file_slots.new(name)
        tree.links.new(src.outputs[socket], far.inputs[name])

    def last():
        out = []
        for name in ("z", "m0", "m1"):
            f = max(Path(folder).glob(name + "[0-9]*.exr"), key=lambda f: f.stat().st_mtime)
            out.append(raw(f))
            f.unlink()
        return out[0][..., 0], out[1:]

    return last


def raw(path):
    """All four numbers of every pixel, untouched, top row first."""
    import bpy

    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, -1)[::-1]


def write(path, a):
    """A linear picture, top row first, in half floats."""
    import bpy

    h, w = a.shape[:2]
    im = bpy.data.images.get("Writer")
    if im is None or tuple(im.size) != (w, h):
        if im is not None:
            bpy.data.images.remove(im)
        im = bpy.data.images.new("Writer", w, h, float_buffer=True)
        im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1), a.dtype)], 2).astype(np.float32).ravel())
    s = bpy.context.scene
    k = s.render.image_settings
    was = k.file_format, k.color_mode, k.color_depth, k.exr_codec
    k.file_format, k.color_mode, k.color_depth, k.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"
    im.save_render(str(path), scene=s)
    k.file_format, k.color_mode, k.color_depth, k.exr_codec = was


class Touch:
    """What the clouds do to the bay and the ships: their shadow, their picture in the water and the light of the fire.

    Each cloud gets two sheets that the camera does not see. One stands upright through its middle and shows, to reflections only, the cloud as
    it looks from the camera's place mirrored in the water. The other lies square to the sun and holds back, from the sun only, what the cloud
    takes."""

    FINE = 160

    def __init__(self, scene, sea):
        import bpy

        self.bpy, self.sea, self.sheets = bpy, sea, []
        self.group = bpy.data.collections.new("Clouds’ touch")
        scene.collection.children.link(self.group)
        lamp = bpy.data.lights.new("Fire", "POINT")
        lamp.shadow_soft_size = 5.0
        self.fire = bpy.data.objects.new("Fire", lamp)
        self.fire.visible_camera = False
        self.group.objects.link(self.fire)

    def sheet(self, name, glow):
        bpy = self.bpy
        me = bpy.data.meshes.new(name)
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="uv")
        for loop, at in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop.uv = at
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.cycles.emission_sampling = "NONE"
        t = m.node_tree
        t.nodes.clear()
        im = bpy.data.images.new(name, self.FINE, self.FINE, alpha=True, float_buffer=True)
        im.colorspace_settings.name, im.alpha_mode = "Linear Rec.709", "CHANNEL_PACKED"
        tex, end, clear, left = (t.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeOutputMaterial", "ShaderNodeBsdfTransparent", "ShaderNodeCombineColor"))
        tex.image, tex.extension = im, "EXTEND"
        for socket in left.inputs[:3]:
            t.links.new(tex.outputs["Alpha"], socket)                 # alpha holds what the cloud leaves of the light behind it
        t.links.new(left.outputs[0], clear.inputs[0])
        t.links.new(clear.outputs[0], end.inputs["Surface"])
        if glow:
            shine, both = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeAddShader")
            t.links.new(tex.outputs["Color"], shine.inputs[0])
            t.links.new(shine.outputs[0], both.inputs[0])
            t.links.new(clear.outputs[0], both.inputs[1])
            t.links.new(both.outputs[0], end.inputs["Surface"])
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        o.visible_camera = o.visible_diffuse = o.visible_transmission = o.visible_volume_scatter = False
        o.visible_glossy, o.visible_shadow = glow, not glow
        self.group.objects.link(o)
        return o, im

    def place(self, o, im, middle, a, b, colour, left):
        """Stand a sheet with its middle, its half width and its half height, and give it its picture, bottom row first."""
        from mathutils import Matrix, Vector

        up = Vector(a).cross(Vector(b)).normalized()
        o.matrix_world = Matrix(((a[0], b[0], up[0], middle[0]), (a[1], b[1], up[1], middle[1]), (a[2], b[2], up[2], middle[2]), (0, 0, 0, 1)))
        im.pixels.foreach_set(np.concatenate([colour, left[:, None]], 1).astype(np.float32).ravel())
        im.update()

    def at(self, clouds, lens):
        clouds = [c for c in clouds if not c.empty]
        while len(self.sheets) < len(clouds):
            n = len(self.sheets)
            self.sheets.append((self.sheet(f"Cloud {n} in the water", True), self.sheet(f"Cloud {n} before the sun", False)))
        for pair in self.sheets:
            for o, _ in pair:
                o.hide_render = o.hide_viewport = True
        eye = np.array([lens.at[0], lens.at[1], 2 * self.sea - lens.at[2]])
        sun = cloudlight.towards()
        g = (np.arange(self.FINE) + 0.5) / self.FINE * 2 - 1
        v, u = (k.ravel()[:, None] for k in np.meshgrid(g, g, indexing="ij"))
        far = np.full((len(u), 1), 1e9)
        glow, power = np.zeros(3), np.zeros(3)
        for c, ((o, im), (p, dark)) in zip(clouds, self.sheets):
            box = c.box()
            mid, top = box.mean(0), box[:, 2].max()
            flat = np.array([mid[0] - eye[0], mid[1] - eye[1], 0])
            a = np.array([flat[1], -flat[0], 0]) / np.hypot(*flat[:2])
            half, tall = np.abs((box - mid) @ a).max(), max(top - self.sea, 1.0) / 2
            here, a, b = np.array([mid[0], mid[1], self.sea + tall]), a * half, np.array([0, 0, tall])
            points = here + u * a + v * b
            C, F, T = through(eye, points - eye, far, [c], fine=1.5)
            self.place(o, im, here, a, b, C[:, :3], T[:, 0])
            power += F.sum(0) * 4 * half * tall / len(F)              # watts to the steradian, in each colour
            glow += (F.sum(1)[:, None] * points).sum(0) / max(F.sum(), 1e-9) * F.sum() * 4 * half * tall / len(F)
            a = np.cross([0, 0, 1.0], sun)
            a /= np.linalg.norm(a)
            b = np.cross(sun, a)
            half, tall = np.abs((box - mid) @ a).max(), np.abs((box - mid) @ b).max()
            points = mid + u * a * half + v * b * tall
            long = np.linalg.norm(box - mid, axis=1).max() * 2
            C, F, T = through(points + sun * long, np.repeat(-sun[None], len(points), 0), far, [c], fine=1.5)
            self.place(p, dark, mid, a * half, b * tall, C[:, :3] * 0, T[:, 0])
            for q in (o, p):
                q.hide_render = q.hide_viewport = False
        on = power.sum() > 1.0
        self.fire.hide_render = self.fire.hide_viewport = not on
        if on:
            self.fire.location = glow / power.sum()
            self.fire.data.energy, self.fire.data.color = 4 * pi * power.max(), power / power.max()


# ---------------------------------------------------------------- another maker's explosion

def curve(stops, warmth, colour):
    """Grey values of the film as printed, and the light each of them stood for: the way back from a finished picture to light."""
    import develop

    x = np.concatenate([[0], np.geomspace(1e-3, 30, 95)]) / 2**stops
    y = [develop.develop(np.full((48, 48, 3), k, np.float32), stops, warmth, seed=0, colour=colour)[16:32, 16:32].mean() / 255 for k in x]
    return np.maximum.accumulate(y) + np.arange(len(x)) * 1e-7, x


def theirs(a, how, key, back, shown, matte=None):
    """(light, cover) of one picture made elsewhere. a = its numbers 0 to 1, three or four of them; shown = our plate as they had it."""
    if how == "alpha":
        cover = a[..., 3]
    elif how == "key" and matte is not None:
        # Remove the background before undoing the print curve, in the space used to lay it in.
        cover = np.clip(matte, 0, 1)
        opacity = cover[..., None]
        a = (a[..., :3] - (1 - opacity) * np.asarray(key, np.float32)) / np.maximum(opacity, 1e-6)
        a[cover == 0] = 0
    elif how == "key":                                                # a plain ground of one colour
        k = int(np.argmax(key))
        spill = a[..., k] - np.delete(a[..., :3], k, 2).max(2)
        cover = 1 - np.clip(spill / max(key[k] - np.delete(key, k).max(), 1e-3), 0, 1)
        a = a.copy()
        rim = cover < 0.98                                            # where the ground shines through, its colour is taken out
        a[..., k] = np.where(rim, np.minimum(a[..., k], np.delete(a[..., :3], k, 2).mean(2)), a[..., k])
        a = a / np.maximum(cover, 0.05)[..., None]
    else:                                                             # painted straight over our plate: only where they changed it
        import develop

        moved = np.abs(a[..., :3] - shown).max(2)[..., None].astype(np.float32)
        wide = max(3, a.shape[1] // 160)
        m = (develop.blur((develop.blur(moved, wide / 2) > 0.05).astype(np.float32), wide) > 0.02).astype(np.float32)      # the changed part and a margin
        cover = develop.blur(m, wide)[..., 0]
    return np.interp(np.clip(a[..., :3], 0, 1), *back), np.clip(cover, 0, 1)


def between(plate, deep, lens, clouds, light, cover, off, seed=0, whole=False):
    """Their explosion at its distance: our clouds beyond it, then theirs, then our clouds before it, and the ships before that where they are.
    whole = they painted on our picture, so that what stands in front is in theirs too."""
    if whole:
        a = over(plate, deep, lens, clouds, None, seed)[0]
        return a * (1 - cover[..., None]) + light * cover[..., None]
    a, _, _ = over(plate, deep, lens, clouds, (off, 1e9), seed)
    share = (cover * (deep.mine * (deep.near > off) + (1 - deep.mine) * (deep.far > off)))[..., None]
    a = a * (1 - share) + light * share
    return over(a, deep, lens, clouds, (0.0, off), seed, hazed=True)[0]
