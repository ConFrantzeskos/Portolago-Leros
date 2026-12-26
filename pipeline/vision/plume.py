"""Smoke, steam and thrown water for the raid of 26 September 1943, worked out as moving fluid.

    python plume.py finished <folder> [name ...]             every cloud the raid needs, at its finished size; goes on where it stopped
    python plume.py <kind> <folder> [cell=2.0] [until=30] [fps=24] [skip=0] [fine=2]

kind: "blast" (the magazine, then her fuel oil alight), "pall" (the same oil some minutes on), "steam" (a burst main), "column" (a bomb in the water).
skip = seconds worked out before the first picture is kept, so that a pall is already standing when it is first seen.
Needs numpy, scipy and numba, and no Blender. Each picture is saved as NNNN.npz: whole-number density and heat with their scale, their
corner in metres from the source at the waterline, and the cell. volumes.py turns them into clouds that Cycles can light.

The air: a staggered grid, exact pressure by sine and cosine transforms (open sides and top, solid sea), third-order-corrected transport,
buoyancy, and swirl kept alive. The finest curls are added on a second grid with a turbulence that follows the flow, after Kim et al. 2008.
The water: drops thrown up through the air, each slowed according to its size, then counted into cells.

Units are metres, seconds and kelvin above the air's own temperature. Axis x points down the wind, z up from the sea.
"""

import os
import sys
import time
from math import pi, sqrt
from pathlib import Path

import numpy as np
from numba import njit, prange
from scipy.fft import dct, dst, idct, idst

G = 9.81
THREADS = int(os.environ.get("NUMBA_NUM_THREADS", os.cpu_count()))
AIR = 296.0


@njit(inline="always")
def pick(a, x, y, z):
    """Value of a field between its cells. Outside the grid it takes the nearest."""
    nx, ny, nz = a.shape
    x = min(max(x, 0.0), nx - 1.001)
    y = min(max(y, 0.0), ny - 1.001)
    z = min(max(z, 0.0), nz - 1.001)
    i, j, k = int(x), int(y), int(z)
    fx, fy, fz = x - i, y - j, z - k
    a00 = a[i, j, k] * (1 - fz) + a[i, j, k + 1] * fz
    a01 = a[i, j + 1, k] * (1 - fz) + a[i, j + 1, k + 1] * fz
    a10 = a[i + 1, j, k] * (1 - fz) + a[i + 1, j, k + 1] * fz
    a11 = a[i + 1, j + 1, k] * (1 - fz) + a[i + 1, j + 1, k + 1] * fz
    return (a00 * (1 - fy) + a01 * fy) * (1 - fx) + (a10 * (1 - fy) + a11 * fy) * fx


@njit(inline="always")
def wrap(a, x, y, z, n):
    """Value of a tile that repeats every n cells."""
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    fx, fy, fz = x - i, y - j, z - k
    i, j, k = i % n, j % n, k % n
    p, q, r = (i + 1) % n, (j + 1) % n, (k + 1) % n
    return ((a[i, j, k] * (1 - fz) + a[i, j, r] * fz) * (1 - fy) + (a[i, q, k] * (1 - fz) + a[i, q, r] * fz) * fy) * (1 - fx) + (
        (a[p, j, k] * (1 - fz) + a[p, j, r] * fz) * (1 - fy) + (a[p, q, k] * (1 - fz) + a[p, q, r] * fz) * fy) * fx


@njit(inline="always")
def flow(u, v, w, x, y, z):
    """Velocity at a point given in cell units, cell middles at whole numbers."""
    return pick(u, x + 0.5, y, z), pick(v, x, y + 0.5, z), pick(w, x, y, z + 0.5)


@njit(parallel=True, fastmath=True, cache=True)
def carry(a, u, v, w, wind, k, ox, oy, oz, out):
    """Move a field along the flow for one step. k is the step in cells per m/s; ox, oy, oz place the field's samples on the grid."""
    nx, ny, nz = a.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                x, y, z = i + ox, j + oy, l + oz
                p, q, r = flow(u, v, w, x, y, z)
                g = wind[min(max(int(z + 0.5), 0), len(wind) - 1)]
                p, q, r = flow(u, v, w, x - 0.5 * k * (p + g), y - 0.5 * k * q, z - 0.5 * k * r)
                out[i, j, l] = pick(a, x - k * (p + g) - ox, y - k * q - oy, z - k * r - oz)


@njit(parallel=True, fastmath=True, cache=True)
def sharpen(a, once, back, u, v, w, wind, k, ox, oy, oz, out):
    """Second-order correction, held between the values it came from."""
    nx, ny, nz = a.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                x, y, z = i + ox, j + oy, l + oz
                p, q, r = flow(u, v, w, x, y, z)
                g = wind[min(max(int(z + 0.5), 0), len(wind) - 1)]
                p, q, r = flow(u, v, w, x - 0.5 * k * (p + g), y - 0.5 * k * q, z - 0.5 * k * r)
                xx = min(max(x - k * (p + g) - ox, 0.0), nx - 1.001)
                yy = min(max(y - k * q - oy, 0.0), ny - 1.001)
                zz = min(max(z - k * r - oz, 0.0), nz - 1.001)
                e, f, h = int(xx), int(yy), int(zz)
                lo = hi = a[e, f, h]
                for c in range(1, 8):
                    t = a[e + (c & 1), f + ((c >> 1) & 1), h + ((c >> 2) & 1)]
                    lo, hi = min(lo, t), max(hi, t)
                out[i, j, l] = min(max(once[i, j, l] + 0.5 * (a[i, j, l] - back[i, j, l]), lo), hi)


@njit(parallel=True, fastmath=True, cache=True)
def swirl(u, v, w, keep, h, dt):
    """Give back the small eddies that the grid rubs out (vorticity confinement)."""
    nx, ny, nz = u.shape[0] - 1, u.shape[1], u.shape[2]
    a = np.zeros((nx, ny, nz, 3), np.float32)
    m = np.zeros((nx, ny, nz), np.float32)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for l in range(1, nz - 1):
                wy = (w[i, j + 1, l] + w[i, j + 1, l + 1] - w[i, j - 1, l] - w[i, j - 1, l + 1]) * 0.25
                vz = (v[i, j, l + 1] + v[i, j + 1, l + 1] - v[i, j, l - 1] - v[i, j + 1, l - 1]) * 0.25
                uz = (u[i, j, l + 1] + u[i + 1, j, l + 1] - u[i, j, l - 1] - u[i + 1, j, l - 1]) * 0.25
                wx = (w[i + 1, j, l] + w[i + 1, j, l + 1] - w[i - 1, j, l] - w[i - 1, j, l + 1]) * 0.25
                vx = (v[i + 1, j, l] + v[i + 1, j + 1, l] - v[i - 1, j, l] - v[i - 1, j + 1, l]) * 0.25
                uy = (u[i, j + 1, l] + u[i + 1, j + 1, l] - u[i, j - 1, l] - u[i + 1, j - 1, l]) * 0.25
                p, q, r = (wy - vz) / h, (uz - wx) / h, (vx - uy) / h
                a[i, j, l, 0], a[i, j, l, 1], a[i, j, l, 2] = p, q, r
                m[i, j, l] = sqrt(p * p + q * q + r * r)
    f = np.zeros((nx, ny, nz, 3), np.float32)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for l in range(1, nz - 1):
                gx, gy, gz = m[i + 1, j, l] - m[i - 1, j, l], m[i, j + 1, l] - m[i, j - 1, l], m[i, j, l + 1] - m[i, j, l - 1]
                n = sqrt(gx * gx + gy * gy + gz * gz) + 1e-6
                gx, gy, gz = gx / n, gy / n, gz / n
                p, q, r = a[i, j, l, 0], a[i, j, l, 1], a[i, j, l, 2]
                s = keep * h * dt
                f[i, j, l, 0], f[i, j, l, 1], f[i, j, l, 2] = s * (gy * r - gz * q), s * (gz * p - gx * r), s * (gx * q - gy * p)
    for i in prange(1, nx):
        for j in range(ny):
            for l in range(nz):
                u[i, j, l] += 0.5 * (f[i, j, l, 0] + f[i - 1, j, l, 0])
    for i in prange(nx):
        for j in range(1, ny):
            for l in range(nz):
                v[i, j, l] += 0.5 * (f[i, j, l, 1] + f[i, j - 1, l, 1])
        for j in range(ny):
            for l in range(1, nz):
                w[i, j, l] += 0.5 * (f[i, j, l, 2] + f[i, j, l - 1, 2])


def smooth(a):
    """A light blur, one cell each way."""
    for x in range(3):
        b = a.copy()
        s = [slice(None)] * 3
        lo, mid, hi = list(s), list(s), list(s)
        lo[x], mid[x], hi[x] = slice(0, -2), slice(1, -1), slice(2, None)
        b[tuple(mid)] = 0.25 * a[tuple(lo)] + 0.5 * a[tuple(mid)] + 0.25 * a[tuple(hi)]
        a = b
    return a


def curls(n=64, seed=3):
    """A tile of divergence-free noise whose features are about two to four cells across. One unit of it is one unit of speed."""
    rnd = np.random.default_rng(seed)
    k = np.fft.fftfreq(n) * n
    kx, ky, kz = np.meshgrid(k, k, k[: n // 2 + 1], indexing="ij")
    r = np.sqrt(kx * kx + ky * ky + kz * kz)
    band = np.exp(-(((np.log2(np.maximum(r, 1e-3) / (n * 0.27))) / 0.55) ** 2))
    f = [np.fft.rfftn(rnd.standard_normal((n, n, n))) * band for _ in range(3)]
    g = [1j * (ky * f[2] - kz * f[1]), 1j * (kz * f[0] - kx * f[2]), 1j * (kx * f[1] - ky * f[0])]
    g = np.stack([np.fft.irfftn(q, s=(n, n, n), axes=(0, 1, 2)) for q in g], -1)
    return (g / g.std()).astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def carry_fine(a, b, u, v, w, wind, wild, busy, tile, where, blend, m, k, outa, outb):
    """Move the two fine fields with the coarse flow and the added curls. m = fine cells to a coarse one, k = step in coarse cells per m/s."""
    nx, ny, nz = a.shape
    n = tile.shape[0]
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                if not busy[i // m, j // m, l // m]:
                    outa[i, j, l] = 0.0
                    outb[i, j, l] = 0.0
                    continue
                x, y, z = (i + 0.5) / m - 0.5, (j + 0.5) / m - 0.5, (l + 0.5) / m - 0.5
                e = pick(wild, x, y, z)
                p, q, r = flow(u, v, w, x, y, z)
                g = wind[min(max(int(z + 0.5), 0), len(wind) - 1)]
                p += g
                if e > 1e-3:
                    for c in range(2):
                        t = blend if c else 1 - blend
                        if t <= 0:
                            continue
                        sx = pick(where[c, 0], x, y, z)
                        sy = pick(where[c, 1], x, y, z)
                        sz = pick(where[c, 2], x, y, z)
                        amp = e * t
                        for octave in range(2):
                            s = m * (1 << octave) * 0.5
                            ii, jj, ll = int(np.floor(sx * s)) % n, int(np.floor(sy * s)) % n, int(np.floor(sz * s)) % n
                            fx, fy, fz = sx * s - np.floor(sx * s), sy * s - np.floor(sy * s), sz * s - np.floor(sz * s)
                            i1, j1, l1 = (ii + 1) % n, (jj + 1) % n, (ll + 1) % n
                            for d in range(3):
                                val = ((tile[ii, jj, ll, d] * (1 - fz) + tile[ii, jj, l1, d] * fz) * (1 - fy) + (tile[ii, j1, ll, d] * (1 - fz) + tile[ii, j1, l1, d] * fz) * fy) * (1 - fx) + (
                                    (tile[i1, jj, ll, d] * (1 - fz) + tile[i1, jj, l1, d] * fz) * (1 - fy) + (tile[i1, j1, ll, d] * (1 - fz) + tile[i1, j1, l1, d] * fz) * fy) * fx
                                if d == 0:
                                    p += amp * val
                                elif d == 1:
                                    q += amp * val
                                else:
                                    r += amp * val
                            amp *= 0.56
                xs, ys, zs = i - k * m * p, j - k * m * q, l - k * m * r
                outa[i, j, l] = pick(a, xs, ys, zs)
                outb[i, j, l] = pick(b, xs, ys, zs)


@njit(parallel=True, fastmath=True, cache=True)
def carry_place(q, u, v, w, wind, k, out):
    """Carry the co-ordinates that the added curls and the creases are read at. They go with the breeze as well."""
    for c in range(3):
        nx, ny, nz = q[c].shape
        for i in prange(nx):
            for j in range(ny):
                for l in range(nz):
                    a, b, d = flow(u, v, w, i, j, l)
                    a += wind[l]
                    out[c, i, j, l] = pick(q[c], i - k * a, j - k * b, l - k * d)


def creases(n=96, seed=11):
    """A tile of plain noise with features about eight cells across, mean 0 and spread 1. Its zero lines become the creases between billows."""
    rnd = np.random.default_rng(seed)
    k = np.fft.fftfreq(n) * n
    kx, ky, kz = np.meshgrid(k, k, k[: n // 2 + 1], indexing="ij")
    r = np.sqrt(kx * kx + ky * ky + kz * kz)
    a = np.fft.irfftn(np.fft.rfftn(rnd.standard_normal((n, n, n))) * np.exp(-(((np.log2(np.maximum(r, 1e-3) / (n / 8))) / 0.5) ** 2)), s=(n, n, n), axes=(0, 1, 2))
    return (a / a.std()).astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def skin(a, b, lo, where, tile, blend, m, up, across, solid, depth, outa, outb):
    """Draw a cloud `up` times finer, with creases cut into its surface at three sizes. They are read at co-ordinates that travel with the smoke.

    across = the widest billow in coarse cells; solid = the density at which the cloud counts as half solid; depth = how far a crease cuts, 0 to 1.
    Only the outside changes: well inside, the density stays as it was."""
    nx, ny, nz = outa.shape
    n = tile.shape[0]
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                x, y, z = (i + 0.5) / up - 0.5 + lo[0], (j + 0.5) / up - 0.5 + lo[1], (l + 0.5) / up - 0.5 + lo[2]
                d = pick(a, x, y, z)
                if d < solid * 0.02:
                    outa[i, j, l] = 0.0
                    outb[i, j, l] = 0.0
                    continue
                cx, cy, cz = (x + 0.5) / m - 0.5, (y + 0.5) / m - 0.5, (z + 0.5) / m - 0.5
                cut = 0.0
                much = 1.0
                for octave in range(3):
                    s = 8.0 / across * 2.15**octave
                    g = 0.0
                    for c in range(2):
                        t = blend if c else 1 - blend
                        if t > 0:
                            g += t * wrap(tile, pick(where[c, 0], cx, cy, cz) * s + 17.3 * octave, pick(where[c, 1], cx, cy, cz) * s + 5.1 * octave, pick(where[c, 2], cx, cy, cz) * s, n)
                    g /= sqrt(blend * blend + (1 - blend) * (1 - blend))
                    cut += much * max(0.0, 1 - abs(g) * 1.1)
                    much *= 0.62
                e = depth * min(cut / 1.35, 1.0)
                f = d / (d + solid)
                f = max(0.0, (f - e) / (1 - e))
                outa[i, j, l] = solid * f / (1 - min(f, 0.999))
                outb[i, j, l] = pick(b, x, y, z) * min(1.0, f * 6)


@njit(cache=True)
def trail(soot, heat, corner, h, pieces, t, dt):
    """Smoke along the path of every flying piece for one step, thinning as it burns out."""
    nx, ny, nz = soot.shape
    for q in range(len(pieces)):
        px, py, vx, vy, vz, r, long, drag = pieces[q]
        if not 0.06 < t < long:
            continue
        w = max(r * (1 - 0.55 * t / long) * 1.5, 0.75 * h)
        steps = 1 + int(sqrt(vx * vx + vy * vy + vz * vz) * dt / (0.5 * w))
        for m in range(steps):
            a = t + dt * m / steps
            k = (1 - np.exp(-drag * a)) / drag                        # its way through the air, slowed
            x, y, z = px + vx * k, py + vy * k, 5 + vz * k - 0.5 * G * a * a * 0.85
            if z < 0.5:
                continue
            i0, j0, l0 = (x - corner[0]) / h - 0.5, (y - corner[1]) / h - 0.5, (z - corner[2]) / h - 0.5
            n = int(w / h) + 1
            for i in range(max(0, int(i0) - n), min(nx, int(i0) + n + 2)):
                for j in range(max(0, int(j0) - n), min(ny, int(j0) + n + 2)):
                    for l in range(max(0, int(l0) - n), min(nz, int(l0) + n + 2)):
                        d = sqrt((i - i0) ** 2 + (j - j0) ** 2 + (l - l0) ** 2) * h / w
                        b = min(max((1 - d) / 0.8, 0.0), 1.0) * (1 - (t / long) ** 2)
                        soot[i, j, l] += b * dt / steps * 15
                        heat[i, j, l] = max(heat[i, j, l], b * 1300 * min(max(1 - t / 0.5, 0.0), 1.0))


class Air:
    """A box of air over the sea. size in metres (down wind, across, up); start = how far up wind the box begins."""

    def __init__(self, size, cell, wind=3.0, start=60.0, fine=2, seed=1, keep=0.35, reach=((-40, -30, 0), (40, 30, 40)), pieces=()):
        """reach = the box in which the source is worked out. pieces = what flies off and smokes as it goes, see thrown()."""
        self.h, self.fine, self.keep, self.pieces = cell, fine, keep, np.array(pieces, float).reshape(-1, 8)
        n = [int(round(s / cell / 8)) * 8 for s in size]
        self.n = n
        self.corner = np.array([-start, -n[1] * cell / 2, 0.0])
        nx, ny, nz = n
        f = np.float32
        self.u, self.v, self.w = np.zeros((nx + 1, ny, nz), f), np.zeros((nx, ny + 1, nz), f), np.zeros((nx, ny, nz + 1), f)
        self.soot, self.heat, self.swell = (np.zeros(n, f) for _ in range(3))
        z = (np.arange(nz) + 0.5) * cell
        self.wind = (wind * np.clip(np.log(z / 0.02) / np.log(10 / 0.02), 0.4, 1.7)).astype(f)      # a sea breeze, named at 10 m
        ex, ey = (2 - 2 * np.cos(pi * (np.arange(m) + 1) / m) for m in (nx, ny))
        ez = 2 - 2 * np.cos(pi * (np.arange(nz) + 0.5) / nz)
        self.modes = (ex[:, None, None] + ey[None, :, None] + ez[None, None, :]).astype(f)
        self.x, self.y, self.z = np.meshgrid(*[(np.arange(m) + 0.5) * cell + c for m, c in zip(n, self.corner)], indexing="ij", sparse=True)
        self.rnd = np.random.default_rng(seed)
        self.fs = np.zeros([m * fine for m in n], f) if fine > 1 else None
        self.fh = np.zeros_like(self.fs) if fine > 1 else None
        self.fx, self.fy, self.fz = np.meshgrid(*[(np.arange(m * fine) + 0.5) * cell / fine + c for m, c in zip(n, self.corner)], indexing="ij", sparse=True)
        box = lambda h: tuple(slice(max(0, int((a - c) / h)), min(m * round(cell / h), int((b - c) / h) + 1)) for a, b, c, m in zip(*reach, self.corner, n))
        self.sub, self.fsub = box(cell), box(cell / fine) if fine > 1 else None
        part = lambda g, s: tuple(a[tuple(q if k == c else slice(None) for k in range(3))] for c, (a, q) in enumerate(zip(g, s)))
        self.near_, self.fnear = part((self.x, self.y, self.z), self.sub), part((self.fx, self.fy, self.fz), self.fsub) if fine > 1 else None
        self.tile, self.tile2, self.blend = curls(seed=seed), creases(seed=seed + 10), 0.0
        g = np.stack(np.meshgrid(*[np.arange(m, dtype=f) for m in n], indexing="ij"))
        self.rest, self.where, self.age, self.t = g, np.stack([g.copy(), g.copy() + 21.0]), 0.0, 0.0

    def press(self, dt):
        """Take out whatever would squeeze the air, save where something is swelling."""
        d = (self.u[1:] - self.u[:-1] + self.v[:, 1:] - self.v[:, :-1] + self.w[:, :, 1:] - self.w[:, :, :-1]) - self.swell * self.h
        q = dct(dst(dst(d, 2, axis=0, workers=THREADS), 2, axis=1, workers=THREADS), 4, axis=2, workers=THREADS) / -self.modes
        p = idst(idst(idct(q, 4, axis=2, workers=THREADS), 2, axis=1, workers=THREADS), 2, axis=0, workers=THREADS).astype(np.float32)
        self.u[1:-1] -= p[1:] - p[:-1]
        self.u[0] -= 2 * p[0]
        self.u[-1] += 2 * p[-1]
        self.v[:, 1:-1] -= p[:, 1:] - p[:, :-1]
        self.v[:, 0] -= 2 * p[:, 0]
        self.v[:, -1] += 2 * p[:, -1]
        self.w[:, :, 1:-1] -= p[:, :, 1:] - p[:, :, :-1]
        self.w[:, :, -1] += 2 * p[:, :, -1]
        self.w[:, :, 0] = 0

    def moved(self, a, k, o=(0.0, 0.0, 0.0), exact=True):
        once = np.empty_like(a)
        carry(a, self.u, self.v, self.w, self.wind, k, *o, once)
        if not exact:
            return once
        back, out = np.empty_like(a), np.empty_like(a)
        carry(once, self.u, self.v, self.w, self.wind, -k, *o, back)
        sharpen(a, once, back, self.u, self.v, self.w, self.wind, k, *o, out)
        return out

    def step(self, dt, source, lift=1.0, weight=0.0, cool=0.35, thin=0.0):
        """source(self, x, y, z, t, dt) gives soot and heat to add on a grid of that shape, and may push the air. lift = share of true buoyancy."""
        k = dt / self.h
        u, v, w = self.moved(self.u, k, (-0.5, 0.0, 0.0)), self.moved(self.v, k, (0.0, -0.5, 0.0)), self.moved(self.w, k, (0.0, 0.0, -0.5))
        soot, heat = self.moved(self.soot, k), self.moved(self.heat, k)
        if self.fine > 1:
            speed = [0.5 * (self.u[1:] + self.u[:-1]), 0.5 * (self.v[:, 1:] + self.v[:, :-1]), 0.5 * (self.w[:, :, 1:] + self.w[:, :, :-1])]
            wild = np.sqrt(sum((q - smooth(q)) ** 2 for q in speed)).astype(np.float32)
            wild = np.minimum(smooth(wild) * 1.25 + 0.05 * np.sqrt(sum(q * q for q in speed)), 9.0).astype(np.float32)
            wild[self.soot < 1e-4] *= 0.3
            for c in range(2):
                out = np.empty_like(self.rest)
                carry_place(self.where[c], self.u, self.v, self.w, self.wind, k, out)
                self.where[c] = out
            life = 3.0                                                # each set of co-ordinates is renewed while the other one shows
            a = self.age / life
            blend = abs(2 * (a % 1.0) - 1)
            before = int(a * 2 + 1e-6)
            self.age += dt
            if int(self.age / life * 2 + 1e-6) != before:
                c = (before + 1) % 2
                self.where[c] = self.rest + 13.0 * before
            fs, fh = np.empty_like(self.fs), np.empty_like(self.fh)
            busy = near(np.maximum(self.soot, self.heat * 1e-3), 0.002, 3)
            self.blend = float(1 - blend)
            carry_fine(self.fs, self.fh, self.u, self.v, self.w, self.wind, wild, busy, self.tile, self.where, np.float32(1 - blend), self.fine, k, fs, fh)
            self.fs, self.fh = fs, fh
        self.u, self.v, self.w, self.soot, self.heat = u, v, w, soot, heat
        self.swell[:] = 0
        s, q = source(self, *self.near_, self.t, dt)
        self.soot[self.sub] += s
        self.heat[self.sub] = np.maximum(self.heat[self.sub], q)
        trail(self.soot, self.heat, self.corner, self.h, self.pieces, self.t, dt)
        fade = lambda a: a / np.cbrt(1 + 3 * cool * dt * (a / 900.0) ** 3) * (1 - 0.055 * dt)      # hot gas glows its heat away; the rest mixes
        self.heat = fade(self.heat).astype(np.float32)
        if self.fine > 1:
            s, q = source(self, *self.fnear, self.t, dt, True)
            self.fs[self.fsub] += s
            self.fh[self.fsub] = np.maximum(self.fh[self.fsub], q)
            trail(self.fs, self.fh, self.corner, self.h / self.fine, self.pieces, self.t, dt)
            self.fh = fade(self.fh).astype(np.float32)
            if thin:
                self.fs *= 1 - thin * dt
        if thin:
            self.soot *= 1 - thin * dt
        b = (lift * G * self.heat / (AIR + self.heat) - weight * self.soot) * dt
        self.w[:, :, 1:-1] += 0.5 * (b[:, :, 1:] + b[:, :, :-1])
        swirl(self.u, self.v, self.w, self.keep, self.h, dt)
        self.press(dt)
        self.t += dt

    def seen(self, up=1, across=8.0, solid=0.05, depth=0.7):
        """(density, heat, corner, cell) as they are to be drawn: only the box that holds something, and `up` times finer with its creases cut."""
        if self.fine == 1:
            return self.soot, self.heat, self.corner, self.h
        h = self.h / self.fine
        on = np.argwhere(self.fs > solid * 0.02)
        if up <= 1 or not len(on):
            return self.fs, self.fh, self.corner, h
        lo, hi = on.min(0), on.max(0) + 1
        a, b = (np.empty((hi - lo) * int(up), np.float32) for _ in range(2))
        skin(self.fs, self.fh, lo.astype(np.float64), self.where, self.tile2, self.blend, self.fine, int(up), across / self.h, solid, depth, a, b)
        return a, b, self.corner + lo * h, h / int(up)


@njit(parallel=True, cache=True)
def near(a, floor, r):
    """Cells within r cells of anything above the floor."""
    nx, ny, nz = a.shape
    b = np.zeros((nx, ny, nz), np.bool_)
    c = np.zeros((nx, ny, nz), np.bool_)
    d = np.zeros((nx, ny, nz), np.bool_)
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                if a[i, j, l] > floor:
                    b[i, j, max(0, l - r):min(nz, l + r + 1)] = True
    for i in prange(nx):
        for j in range(ny):
            for q in range(max(0, j - r), min(ny, j + r + 1)):
                for l in range(nz):
                    c[i, j, l] |= b[i, q, l]
    for i in prange(nx):
        for q in range(max(0, i - r), min(nx, i + r + 1)):
            for j in range(ny):
                for l in range(nz):
                    d[i, j, l] |= c[q, j, l]
    return d


def lumps(x, y, z, size, t, seed):
    """Uneven strength from place to place and moment to moment, about 1 on average, from a few travelling waves."""
    r = np.random.default_rng(seed)
    a = 0.0
    for o in range(3):
        for _ in range(4):
            d = r.standard_normal(3)
            d *= 2 * pi / (size * 0.6**o) / np.linalg.norm(d)
            a = a + 0.62**o * np.sin(d[0] * x + d[1] * y + d[2] * z + r.uniform(0, 2 * pi) + t * r.uniform(1.5, 4.0) * 1.7**o)
    return np.clip(1 + 0.42 * a, 0.0, 3.0)


def ball(x, y, z, at, r, soft=0.35):
    d = np.sqrt((x - at[0]) ** 2 + (y - at[1]) ** 2 + (z - at[2]) ** 2) / r
    return np.clip((1 - d) / soft, 0, 1)


POOLS = ((0, 0, 9), (9, 5, 6), (-8, -4, 6), (17, -5, 7), (4, -11, 5))


def pools(x, y, z, t, burn, late, pools=POOLS):
    """Oil alight on the water in several patches: (soot a second, heat). The patches drift a little down the wind."""
    soot = heat = np.float32(0)
    for n, (px, py, r) in enumerate(pools):
        g = np.clip(t / 2.5 - n * 0.7, 0, 1) * burn if late else burn
        if g <= 0:
            continue
        d = np.sqrt((x - px - (min(t * 0.12, 6) if late else 6)) ** 2 + (y - py) ** 2) / r
        flat = np.clip((1 - d) / 0.4, 0, 1) * np.clip(1.6 - z / 2.2, 0, 1) * lumps(x, y, z, 5.0, t * 1.3, 60 + n) * g
        soot = soot + flat * 1.25
        heat = np.maximum(heat, np.clip(flat - 0.25, 0, 1.1) * 560)
    return soot, heat


def thrown(n=34, seed=26):
    """Wreckage flung out of the magazine: for each piece where it starts, how fast, how big, how long it smokes."""
    r = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        up, round_ = np.radians(r.uniform(28, 86)), r.uniform(0, 2 * pi)
        v = r.uniform(26, 74)
        out.append((r.uniform(-7, 7), r.uniform(-3, 3), v * np.cos(up) * np.cos(round_), v * np.cos(up) * np.sin(round_), v * np.sin(up), r.uniform(1.1, 2.5), r.uniform(0.9, 2.8), r.uniform(0.25, 0.6)))
    return out


def blast(cell, fine):
    """A magazine goes up under the after deck. The flash is gone in half a second; what stays is dark smoke, thrown out in fingers by the pieces
    that fly. Then her oil burns on the water."""
    a = Air((230, 160, 230), cell, wind=2.6, start=80, fine=fine, seed=5, reach=((-32, -28, 0), (40, 28, 48)), pieces=thrown())

    def source(air, x, y, z, t, dt, only=False):
        soot = heat = np.float32(0)
        if t < 0.55:                                                  # hot gas driven up and out in lobes
            g = 1 - t / 0.55
            for n, (px, py, up, r) in enumerate(((0, 0, 9, 12), (-6, 3, 7, 8), (7, -2, 8, 9), (1, 5, 16, 9), (-3, -5, 20, 7))):
                b = ball(x, y, z, (px, py, up * (0.6 + t)), r) * lumps(x, y, z, 9.0, t, 20 + n)
                soot = np.maximum(soot, b * 1.4)
                heat = np.maximum(heat, b * 2100 * g)
                if not only:
                    air.swell[air.sub] += (np.clip(b, 0, 1) * 6.5 * g).astype(np.float32)
            if not only:
                push = ball(x, y, z, (0, 0, 9), 15) * 60 * g * lumps(x, y, z, 11.0, 0, 41)
                air.w[:, :, 1:][air.sub] += (push * dt * 4.5).astype(np.float32)
            soot = soot * dt * 9
        burn = np.clip((t - 0.4) / 3.0, 0, 1)
        if burn > 0:
            s, h = pools(x, y, z, t, burn, True)
            soot, heat = soot + s * dt, np.maximum(heat, h)
        return np.asarray(soot, np.float32), np.asarray(heat, np.float32)

    return a, source, dict(lift=1.0, weight=0.05, cool=9.0, thin=0.004)


def pall(cell, fine):
    """Six minutes later: a wider fire, and smoke that has long been standing."""
    a = Air((420, 230, 330), cell, wind=2.6, start=70, fine=fine, seed=6, reach=((-22, -28, 0), (66, 28, 6)))
    wide = POOLS + ((26, 6, 9), (34, -8, 8), (14, 14, 6), (45, 2, 7))

    def source(air, x, y, z, t, dt, only=False):
        s, h = pools(x, y, z, t, float(np.clip(t / 3.0, 0, 1)), False, wide)
        return np.asarray(s * dt, np.float32), np.asarray(h, np.float32)

    return a, source, dict(lift=1.0, weight=0.02, cool=0.9, thin=0.002)


def steam(cell, fine):
    """A main bursts abaft the after funnel. The jet is fast and narrow, then white and slow, and it comes out by more than one hole."""
    a = Air((120, 72, 96), cell, wind=2.6, start=30, fine=fine, seed=9, keep=0.55, reach=((-9, -8, 0), (9, 8, 13)))
    holes = (((0, 0, 6.0), 2.3, (2.0, 0.0, 34.0), 1.0), ((-3.4, 1.6, 5.0), 1.9, (-7.0, 11.0, 17.0), 0.8), ((2.6, -2.2, 4.6), 1.6, (6.0, -12.0, 12.0), 0.6))

    def source(air, x, y, z, t, dt, only=False):
        g = float(np.clip(t / 0.4, 0, 1))
        total = np.float32(0)
        for n, (at, r, v, much) in enumerate(holes):
            beat = 0.8 + 0.35 * np.sin(t * (7.3 + n) + n) * np.sin(t * (2.9 + 0.7 * n))
            b = ball(x, y, z, at, r, 0.6) * lumps(x, y, z, 2.2, t * 3, 71 + n) * g * much * beat
            total = total + b
            if not only:
                k = np.clip(ball(x, y, z, at, r * 1.05, 0.7) * g * beat, 0, 1).astype(np.float32)
                for part, speed in ((air.u[1:, :, :], v[0]), (air.v[:, 1:, :], v[1]), (air.w[:, :, 1:], v[2])):
                    part[air.sub] += k * (speed - part[air.sub])
        return np.asarray(total * dt * 26.0, np.float32), np.asarray(np.clip(total, 0, 1) * 85, np.float32)

    return a, source, dict(lift=1.0, weight=0.004, cool=0.0, thin=0.13)


@njit(parallel=True, fastmath=True, cache=True)
def fall(p, q, size, age, wind, dt, sub):
    """Drops through still or moving air. Drag on a sphere, from Stokes for mist to the blunt-body law for the large ones."""
    for n in prange(len(p)):
        if q[n, 2] < -900:
            continue
        s = size[n]
        shelter = 0.05 + 0.95 * min(max((age[n] - 0.5) / 3.2, 0.0), 1.0) ** 1.5
        for _ in range(sub):
            rx, ry, rz = q[n, 0] - wind, q[n, 1], q[n, 2]
            v = sqrt(rx * rx + ry * ry + rz * rz) + 1e-6
            re = v * s / 1.5e-5
            cd = 24 / max(re, 1e-3) * (1 + 0.15 * min(re, 800.0) ** 0.687) if re < 800 else 0.44
            a = 0.75 * cd * 1.2 / 1000.0 * v / s * shelter
            f = 1 / (1 + a * dt / sub)
            q[n, 0] = wind + rx * f
            q[n, 1] = ry * f
            q[n, 2] = (rz - G * dt / sub) * f
            for c in range(3):
                p[n, c] += q[n, c] * dt / sub
        if p[n, 2] < 0:
            q[n, 2] = -999.0


@njit(cache=True)
def count(p, q, mass, corner, h, n):
    """Weight of water in each cell, shared among its eight neighbours."""
    a = np.zeros((n[0], n[1], n[2]), np.float32)
    for m in range(len(p)):
        if q[m, 2] < -900:
            continue
        x, y, z = (p[m, 0] - corner[0]) / h - 0.5, (p[m, 1] - corner[1]) / h - 0.5, (p[m, 2] - corner[2]) / h - 0.5
        i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        if i < 0 or j < 0 or k < 0 or i > n[0] - 2 or j > n[1] - 2 or k > n[2] - 2:
            continue
        fx, fy, fz = x - i, y - j, z - k
        w = mass[m]
        for c in range(8):
            a[i + (c & 1), j + ((c >> 1) & 1), k + ((c >> 2) & 1)] += w * (fx if c & 1 else 1 - fx) * (fy if c & 2 else 1 - fy) * (fz if c & 4 else 1 - fz)
    return a


def column(cell, seed=1, many=1_600_000, high=1.0):
    """A bomb bursts under the water. A dome lifts, plumes break out of it, a tall column follows from the closing hollow, and all of it falls as rain."""
    r = np.random.default_rng(seed)
    n = many
    born = np.empty(n)
    p, q = np.zeros((n, 3), np.float32), np.zeros((n, 3), np.float32)
    kind = r.choice(3, n, p=(0.40, 0.42, 0.18))
    turn = r.uniform(0, 2 * pi, n)
    # Fingers: the plume breaks into jets, each with its own speed, lean and thickness.
    jets = 90
    ja, js, jt, jl = r.uniform(0, 2 * pi, jets), r.gamma(7, 1 / 7, jets), r.uniform(0.010, 0.045, jets), r.beta(1.6, 3.2, jets)
    which = r.integers(0, jets, n)
    size = np.exp(r.normal(np.log(7e-4), 0.95, n)).clip(4e-5, 9e-3)
    a = kind == 0                                                     # jets breaking out round the edge
    m = a.sum()
    lean = 0.02 + 0.36 * jl[which[a]] + r.normal(0, jt[which[a]], m)
    face = ja[which[a]] + r.normal(0, 0.030, m) / np.maximum(lean, 0.08)
    along = r.beta(2.2, 1.3, m)
    v = 33 * high**0.5 * js[which[a]] * along * (1 - 0.55 * jl[which[a]])
    q[a] = np.stack([v * np.sin(lean) * np.cos(face), v * np.sin(lean) * np.sin(face), v * np.cos(lean)], 1)
    rad = 2.6 * np.sqrt(r.uniform(0, 1, m))
    p[a] = np.stack([rad * np.cos(face), rad * np.sin(face), r.uniform(0, 0.8, m)], 1)
    born[a] = r.uniform(0, 0.16, m)
    size[a] *= 1.3
    a = kind == 1                                                     # the column proper, a little later, pulsing
    m = a.sum()
    t = r.beta(1.1, 2.4, m) * 1.15
    rad = np.abs(r.normal(0, 1, m)) * (1.25 + 0.9 * t)
    v = 37 * high**0.5 * np.exp(-t * 1.35) * np.exp(-((rad / 4.6) ** 2)) * (1 + 0.17 * np.sin(t * 23 + turn[a] * 2) + 0.12 * np.sin(5 * turn[a]) + r.normal(0, 0.07, m))
    q[a] = np.stack([rad * np.cos(turn[a]) * 0.55 + r.normal(0, 0.8, m), rad * np.sin(turn[a]) * 0.55 + r.normal(0, 0.8, m), v], 1)
    p[a] = np.stack([rad * np.cos(turn[a]), rad * np.sin(turn[a]), r.uniform(0, 1.2, m)], 1)
    born[a] = 0.10 + t
    a = kind == 2                                                     # the low skirt that runs out over the water
    m = a.sum()
    v = r.gamma(4, 3.0, m)
    q[a] = np.stack([v * np.cos(turn[a]), v * np.sin(turn[a]), np.abs(r.normal(0, 4.2, m)) + 1.5], 1)
    rad = 4 + 3 * r.uniform(0, 1, m)
    p[a] = np.stack([rad * np.cos(turn[a]), rad * np.sin(turn[a]), r.uniform(0, 0.6, m)], 1)
    born[a] = r.uniform(0.02, 0.5, m)
    size[a] *= 0.45
    order = np.argsort(born)
    p, q, size, born = p[order], q[order], size[order].astype(np.float32), born[order]
    # What a drop hides is its area. Many drops stand behind each one counted here.
    mass = (size / 7e-4) ** 0.9
    return p, q, size, born, (mass / mass.mean() * (1_600_000 / n) * high).astype(np.float32)


def save(path, soot, heat, corner, h, floor):
    """Keep the box that holds anything, in half the usual width of number."""
    on = np.argwhere(soot > floor)
    if not len(on):
        np.savez_compressed(path, soot=np.zeros((1, 1, 1), np.uint8), heat=np.zeros((1, 1, 1), np.uint8), top=np.array([1.0, 1.0]), corner=corner, cell=h)
        return 0
    lo, hi = on.min(0), on.max(0) + 1
    s = tuple(slice(a, b) for a, b in zip(lo, hi))
    a, b = np.where(soot[s] > floor, soot[s], 0), heat[s]
    top = np.array([max(a.max(), 1e-6), max(b.max(), 1e-6)])
    np.savez_compressed(path, soot=(np.sqrt(a / top[0]) * 65535).astype(np.uint16), heat=(np.clip(b / top[1], 0, 1) * 255).astype(np.uint8), top=top, corner=corner + lo * h, cell=h)
    return len(on)


def main(kind, folder, cell=2.0, until=30.0, fps=24, fine=2, seed=1, every=1, high=1.0, many=1_600_000, skip=0.0, up=2, across=0.0, depth=0.0):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    began = time.time()
    if kind == "column":
        p, q, size, born, mass = column(cell, seed, int(many), high)
        half = 34.0
        n = np.array([int(2 * half / cell), int(2 * half / cell), int(100 * high / cell)])
        corner = np.array([-half, -half, 0.0])
        for f in range(int(until * fps)):
            out = np.searchsorted(born, f / fps)
            fall(p[:out], q[:out], size[:out], (f / fps - born[:out]).astype(np.float32), 2.6, 1 / fps, 3)
            if f % every == 0:
                a = count(p[:out], q[:out], mass[:out], corner, cell, n) / cell**3
                save(folder / f"{f:04d}.npz", a, np.zeros_like(a), corner, cell, 0.05)
        print(kind, int(until * fps), "pictures", round(time.time() - began), "s")
        return
    air, source, rest = dict(blast=blast, pall=pall, steam=steam)[kind](cell, fine)
    f = 0
    while f < until * fps:
        now = f / fps
        while air.t < now - 1e-6:
            fast = max(np.abs(air.u).max(), np.abs(air.w).max(), np.abs(air.v).max(), 4.0)
            air.step(min(now - air.t, 3.2 * air.h / fast), source, **rest)
        k = f - round(skip * fps)
        if k >= 0 and k % every == 0:
            look = dict(blast=(9.0, 0.05, 0.72), pall=(9.0, 0.05, 0.66), steam=(3.4, 0.10, 0.55))[kind]
            a, b, corner, h = air.seen(up, across or look[0], look[1], depth or look[2])
            save(folder / f"{k:04d}.npz", a, b, corner, h, 0.004)
        if f % 24 == 0:
            print(kind, f / fps, "s, top", round(float(air.w.max()), 1), "m/s,", round(time.time() - began), "s of work", flush=True)
        f += 1


# What the film needs: the settings of the finished clouds. columns 1 minute each on a fast desktop, steam and blast about 10, pall about an hour.
FINISHED = dict(
    column0=("column", dict(cell=0.5, until=8.5, seed=1, high=1.0, many=4_000_000)), column1=("column", dict(cell=0.5, until=8.5, seed=2, high=1.15, many=4_000_000)),
    column2=("column", dict(cell=0.5, until=8.5, seed=3, high=0.9, many=4_000_000)), column3=("column", dict(cell=0.5, until=8.5, seed=4, high=1.05, many=4_000_000)),
    steam=("steam", dict(cell=0.9, until=11.0)), blast=("blast", dict(cell=1.5, until=8.5)), pall=("pall", dict(cell=2.0, until=53.0, skip=40.0)))


if __name__ == "__main__" and sys.argv[1] == "finished":
    for name in sys.argv[3:] or FINISHED:
        kind, how = FINISHED[name]
        if not (Path(sys.argv[2]) / name / "done").exists():
            main(kind, Path(sys.argv[2]) / name, **how)
            (Path(sys.argv[2]) / name / "done").touch()
elif __name__ == "__main__":
    opts = {k: float(v) if "." in v else int(v) for k, v in (a.split("=") for a in sys.argv[3:])}
    main(sys.argv[1], sys.argv[2], **opts)
