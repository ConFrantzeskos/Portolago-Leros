"""The light inside a cloud, worked out once and kept with it.

White water and steam hand light on some twenty times before it leaves. A path tracer that follows each hand-over spends ten times as
long on eight columns of water as on the whole bay behind them, and the clouds still come out grainy. But a cloud is the same for every
eye, so its light can be solved beforehand on its own cells: how much sun reaches each cell, and how much light arrives there from all
sides after any number of hand-overs. That is the equation of radiative transfer, solved by sweeping the cloud in 48 directions until
nothing changes. A picture then only has to look through the cloud once.

python cloudlight.py all <clouds>                       every cloud of the raid; a picture that has its light already is passed over
python cloudlight.py <oil|steam|column> <folder> [again]
"""

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit, prange

# What each substance does with light. thick = extinction for each metre and each unit of density; white = the part of it handed on;
# ahead = how much more goes on ahead than back (Henyey and Greenstein's g). The first of these is set a little higher than soot's own 0.2: on
# cells of half a metre the lit skin of so dense a smoke is averaged with the dark behind it, and against Cycles it came out a third too dark.
KINDS = {"oil": dict(thick=1.6, white=(0.290, 0.262, 0.239), ahead=0.25), "steam": dict(thick=0.9, white=(0.992, 0.994, 0.996), ahead=0.20),
         "column": dict(thick=0.010, white=(0.985, 0.991, 0.994), ahead=0.30)}
# The light of the raid: 26 September, nine by the sun, as light.py sets it. Sun in watts to the square metre; sky as radiance, measured
# from the scene's own sky every 15 degrees of height (rows, 7.5 up to 82.5) and 45 of bearing (columns, from north by east).
SUN = (5.0621, 4.5451, 3.9616)
SUN_AT = (32.68, 122.91)                                                   # its height and compass bearing
SKY = np.array([
    [(0.457, 0.588, 0.849), (0.602, 0.739, 0.983), (1.632, 1.934, 2.342), (2.421, 2.828, 3.373), (0.812, 1.000, 1.327), (0.478, 0.626, 0.912), (0.475, 0.628, 0.938), (0.508, 0.659, 0.963)],
    [(0.241, 0.326, 0.573), (0.339, 0.444, 0.724), (0.906, 1.127, 1.617), (2.449, 2.748, 3.374), (0.461, 0.609, 0.967), (0.249, 0.339, 0.596), (0.240, 0.328, 0.592), (0.257, 0.351, 0.632)],
    [(0.153, 0.205, 0.372), (0.219, 0.291, 0.499), (0.593, 0.737, 1.098), (1.306, 1.497, 1.937), (0.320, 0.420, 0.690), (0.167, 0.223, 0.397), (0.146, 0.197, 0.365), (0.153, 0.205, 0.380)],
    [(0.115, 0.155, 0.292), (0.167, 0.220, 0.380), (0.342, 0.441, 0.705), (0.439, 0.558, 0.867), (0.228, 0.297, 0.497), (0.130, 0.173, 0.315), (0.109, 0.149, 0.285), (0.110, 0.150, 0.288)],
    [(0.108, 0.145, 0.266), (0.143, 0.188, 0.321), (0.218, 0.281, 0.455), (0.246, 0.316, 0.509), (0.177, 0.229, 0.379), (0.121, 0.161, 0.285), (0.103, 0.139, 0.258), (0.100, 0.136, 0.255)],
    [(0.116, 0.155, 0.270), (0.132, 0.173, 0.293), (0.151, 0.196, 0.323), (0.157, 0.204, 0.333), (0.144, 0.187, 0.310), (0.125, 0.165, 0.282), (0.113, 0.151, 0.264), (0.110, 0.147, 0.259)],
])
SEA = (0.010, 0.022, 0.030)                                           # what comes up out of the water itself
ACROSS = 72                                                           # cells across the cloud for the soft light


def towards():
    """Unit vector to the sun, x east, y north."""
    a, b = np.radians(SUN_AT)
    return np.array([np.cos(a) * np.sin(b), np.cos(a) * np.cos(b), np.sin(a)])


def around(n=48):
    """n directions spread evenly over the sphere, none of them along an axis."""
    k = np.arange(n) + 0.5
    z, a = 1 - 2 * k / n, np.pi * (1 + 5**0.5) * k + 0.3
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


def heaven(w, turn):
    """Radiance that arrives from direction w in the cloud's own axes, which stand turned by so many degrees in the world."""
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    x, y, z = w[0] * c - w[1] * s, w[0] * s + w[1] * c, w[2]
    high, bearing = np.degrees(np.arcsin(abs(z))), np.degrees(np.arctan2(x, y)) % 360
    row, col = np.clip(high / 15 - 0.5, 0, 5), bearing / 45
    r0, c0 = min(int(row), 4), int(col)
    fr, fc = row - r0, col - c0
    at = lambda r: (1 - fc) * SKY[r, c0 % 8] + fc * SKY[r, (c0 + 1) % 8]
    sky = (1 - fr) * at(r0) + fr * at(r0 + 1)
    return sky if z > 0 else np.array(SEA) + sky * (0.02 + 0.98 * (1 - abs(z)) ** 5)


@njit(parallel=True, cache=True)
def sunlight(k, h, d):
    """How much of the sun is left when it gets to each cell. Only where there is cloud, and one cell beyond."""
    nx, ny, nz = k.shape
    out = np.zeros_like(k)
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                near = False
                for a in range(max(i - 1, 0), min(i + 2, nx)):
                    for b in range(max(j - 1, 0), min(j + 2, ny)):
                        for c in range(max(l - 1, 0), min(l + 2, nz)):
                            near = near or k[a, b, c] > 1e-4
                if not near:
                    continue
                deep, x, y, z = 0.5 * k[i, j, l] * h, i + 0.0, j + 0.0, l + 0.0
                while deep < 9.0:
                    x, y, z = x + d[0], y + d[1], z + d[2]
                    a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
                    if a < 0 or b < 0 or c < 0 or a >= nx - 1 or b >= ny - 1 or c >= nz - 1:
                        break
                    u, v, w = x - a, y - b, z - c
                    deep += h * ((1 - w) * ((1 - u) * ((1 - v) * k[a, b, c] + v * k[a, b + 1, c]) + u * ((1 - v) * k[a + 1, b, c] + v * k[a + 1, b + 1, c]))
                                 + w * ((1 - u) * ((1 - v) * k[a, b, c + 1] + v * k[a, b + 1, c + 1]) + u * ((1 - v) * k[a + 1, b, c + 1] + v * k[a + 1, b + 1, c + 1])))
                out[i, j, l] = np.exp(-deep)
    return out


@njit(cache=True, nogil=True)
def sweep(k, S, J, h, w, edge, share):
    """One direction right through the cloud. k, S and J lie with the leading axis first; w is the way the light travels, by the same axes."""
    na, nb, nc = k.shape
    way = 1 if w[0] > 0 else -1
    db, dc, long = -w[1] / abs(w[0]), -w[2] / abs(w[0]), h / abs(w[0])
    was, now = np.empty((nb, nc, 4)), np.empty((nb, nc, 4))
    was[:] = edge
    for m in range(na):
        a = m if way > 0 else na - 1 - m
        for b in range(nb):
            for c in range(nc):
                x, y = b + db, c + dc
                b0, c0 = int(np.floor(x)), int(np.floor(y))
                u, v = x - b0, y - c0
                keep = np.exp(-k[a, b, c] * long)
                for q in range(4):
                    s = 0.0
                    for bb, wb in ((b0, 1 - u), (b0 + 1, u)):
                        for cc, wc in ((c0, 1 - v), (c0 + 1, v)):
                            s += wb * wc * (was[bb, cc, q] if 0 <= bb < nb and 0 <= cc < nc else edge[q])
                    new = s * keep + S[a, b, c, q] * (1 - keep)
                    now[b, c, q] = new
                    J[a, b, c, q] += share * 0.5 * (s + new)
        was, now = now, was


def fire(heat):
    """What soot of that heat sends out itself, for each metre of depth, in red, green and blue. 260 = it begins to show, 900 = full flame."""
    x = np.clip((heat - 260.0) / 640.0, 0, 1)
    x = x * x * (3 - 2 * x)
    return (22.0 * x**2.2)[..., None] * (np.array([0.9, 0.09, 0.008]) + x[..., None] * np.array([0.1, 0.43, 0.162]))


def soft(k, sun, h, white, ways, edges, own=None, start=None, close=0.004, most=80):
    """Light that arrives from all sides, for every cell: from the sun after one hand-over or more (for one unit of sun), and from the sky and
    the cloud's own fire in red, green and blue. k = extinction, white = the share handed on, own = what a cell sends out, over its k."""
    J = np.zeros((*k.shape, 4)) if start is None else start
    first = white * sun / (4 * np.pi)
    orders = {0: (0, 1, 2), 1: (1, 0, 2), 2: (2, 0, 1)}
    solid = k > 1e-4
    with ThreadPoolExecutor() as pool:
        for turn in range(most):
            S = white * J
            S[..., 0] += first
            if own is not None:
                S[..., 1:] += own

            def one(part):
                mine = np.zeros_like(J)
                for n in part:
                    o = orders[int(np.abs(ways[n]).argmax())]
                    sweep(k.transpose(o), S.transpose(*o, 3), mine.transpose(*o, 3), h, ways[n][list(o)], edges[n], 1.0 / len(ways))
                return mine

            parts = [range(p, len(ways), 8) for p in range(8)]
            new = sum(pool.map(one, parts))
            moved = np.abs(new - J)[solid].mean(0) / (new[solid].mean(0) + 1e-9) if solid.any() else np.zeros(4)
            J = new
            if moved.max() < close:
                break
    return J, turn + 1


def shrink(a, n):
    """Mean over blocks of n cells, the last ones filled up with nothing."""
    p = [(0, -s % n) for s in a.shape]
    a = np.pad(a, p)
    return a.reshape(a.shape[0] // n, n, a.shape[1] // n, n, a.shape[2] // n, n).mean((1, 3, 5))


def solve(a, h, kind, turn, start=None, heat=None):
    """The sun's own light on the cloud's cells, the soft light on cells n times as wide, and n."""
    s = KINDS[kind]
    k = (a * s["thick"]).astype(np.float32)
    c, q = np.cos(np.radians(-turn)), np.sin(np.radians(-turn))
    d = towards()
    d = np.array([d[0] * c - d[1] * q, d[0] * q + d[1] * c, d[2]])
    sun = sunlight(k, float(h), d)
    n = max(1, int(np.ceil(max(a.shape) / ACROSS)))
    wide = shrink(k, n).astype(np.float64)
    white = float(np.mean(s["white"]))
    part = 1 - s["ahead"]                                             # what goes on ahead has not been handed on at all
    less = 1 - white + white * part
    # The sun as the cloud in a wide cell meets it: straight, and counting what has only been nudged on its way as not turned aside.
    straight, full = (shrink(k * m, n) / np.maximum(wide, 1e-9) for m in (sun, np.where(sun > 0, sun, 0) ** less))
    ways = around()
    edges = np.array([[0.0, *heaven(-w, turn)] for w in ways])
    if start is not None and start.shape[:3] != wide.shape:
        start = None
    own = None
    if heat is not None and heat.max() > 260:
        own = np.stack([shrink(e, n) for e in np.moveaxis(fire(heat), 3, 0)], 3) / np.maximum(wide * less, 1e-3)[..., None]
    J, turns = soft(wide * less, np.where(wide > 1e-6, full, 0.0), h * n, white * part / less, ways, edges, own, start)
    J[..., 0] += np.where(wide > 1e-6, full - straight, 0.0) / (4 * np.pi)
    return sun, J, n, turns, beside(wide > 1e-4)


def beside(on):
    """The cells with cloud and those that touch them. Elsewhere nothing is kept, so that a ray does not have to look there."""
    for axis in range(3):
        a = np.moveaxis(on, axis, 0)
        b = a.copy()
        b[1:] |= a[:-1]
        b[:-1] |= a[1:]
        on = np.moveaxis(b, 0, axis)
    return on


def pack(a):
    top = float(a.max()) or 1.0
    return np.round(np.sqrt(np.clip(a / top, 0, 1)) * 65535).astype(np.uint16), top


def lit(f, kind, turn, start=None):
    """Work out one saved picture's light and keep it in the same file. Returns the soft light, from which the next picture's can start."""
    f = Path(f)
    with np.load(f) as d:
        has = {k: d[k] for k in d.files}
    a = (has["soot"] / 65535.0) ** 2 * has["top"][0]
    sun, soft_, n, turns, near = solve(a, float(has["cell"]), kind, turn, start, has["heat"] / 255.0 * has["top"][1])
    has["sun"] = np.round(sun * 255).astype(np.uint8)
    has["soft"], t0 = pack(soft_[..., 0] * near)
    has["sky"], t1 = pack(soft_[..., 1:] * near[..., None])
    has["wide"], has["bright"] = np.array(n), np.array([t0, t1], np.float32)
    part = f.with_suffix(".part.npz")
    np.savez_compressed(part, **has)
    part.replace(f)
    return soft_


def main(folder, kind, turn, again=False):
    began, last, done = time.time(), None, 0
    for f in sorted(p for p in Path(folder).glob("[0-9]*.npz") if ".part" not in p.name):
        with np.load(f) as d:
            has = "sky" in d
        if has and not again:
            last = None
            continue
        last = lit(f, kind, turn, last)
        done += 1
        if done % 24 == 1:
            print("LIT", f.parent.name, f.stem, round(time.time() - began), "s", flush=True)
    print("LIT", folder, done, "pictures", round(time.time() - began), "s", flush=True)


if __name__ == "__main__":
    import raidplan

    for name in sorted(p.name for p in Path(sys.argv[2]).iterdir() if p.is_dir()) if sys.argv[1] == "all" else [sys.argv[2]]:
        if sys.argv[1] == "all":
            main(Path(sys.argv[2]) / name, "column" if name.startswith("column") else "steam" if name == "steam" else "oil", raidplan.WIND)
        else:
            main(name, sys.argv[1], raidplan.WIND, "again" in sys.argv)
