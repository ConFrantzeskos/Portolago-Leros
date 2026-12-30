"""Make moving pictures from a few fully rendered ones.

python reel.py shots.json folder [name ...] [size=1920] [part=a/b] [jobs=6]

shoot.py renders a handful of key pictures along each camera move and records how far
away every pixel is. Here every frame between two keys is rebuilt from those pictures: each
pixel is carried to its true place in the new view, hidden surfaces stay hidden, and gaps are
filled from the other key. Light is never invented and nothing flickers, because all
frames share the same renders. Runs without Blender. Needs numpy, numba and ffmpeg.
"""

import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import canon
import lightcheck
from develop import develop, meter, reading, room

FPS = 24
RUN = 48                    # frames built and kept at a time
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def hermite(times, values, t):
    """Smooth curve through the keys. Two keys give an even glide."""
    times, v = np.asarray(times, float), np.asarray(values, float)
    if len(times) == 1:
        return v[0]
    t = float(np.clip(t, times[0], times[-1]))
    i = min(int(np.searchsorted(times, t, "right")) - 1, len(times) - 2)
    h = times[i + 1] - times[i]
    slope = np.diff(v, axis=0) / np.diff(times)[:, None]
    m = lambda k: slope[0] if k == 0 else slope[-1] if k == len(times) - 1 else (slope[k - 1] + slope[k]) / 2
    u = (t - times[i]) / h
    return (2 * u ** 3 - 3 * u ** 2 + 1) * v[i] + (u ** 3 - 2 * u ** 2 + u) * h * m(i) + (-2 * u ** 3 + 3 * u ** 2) * v[i + 1] + (u ** 3 - u ** 2) * h * m(i + 1)


def view_at(shot, t):
    """Camera position, target and lens at a time in seconds, in the shot's own coordinates."""
    k = shot["keys"]
    v = hermite([x[0] for x in k], [[*x[1], *x[2], x[3]] for x in k], t)
    return v[:3], v[3:6], float(v[6])


def camera(shot, t):
    """World matrix as rows (right, up, back), position, lens over sensor width and vertical shift."""
    at, to, lens = view_at(shot, t)
    m = np.array(shot["matrix"])
    a, b = m[:3, :3] @ at + m[:3, 3], m[:3, :3] @ to + m[:3, 3]
    d, shift = b - a, 0.0
    if shot["level"]:
        flat = float(np.hypot(d[0], d[1]))
        shift = float(np.clip(d[2] / flat * lens / 36, -0.5, 0.5))
        d = np.array([d[0], d[1], 0.0])
    back = -d / np.linalg.norm(d)
    right = np.cross([0, 0, 1.0], back)
    right /= np.linalg.norm(right)
    return np.array([*right, *np.cross(back, right), *back, *a, lens / 36, shift])


@njit(cache=True, fastmath=True)
def point(c, w, h, x, y, z):
    """World position of pixel (x, y) at depth z."""
    f = c[12] * w
    u, v = (x + 0.5 - w / 2) / f * z, (h / 2 + c[13] * w - (y + 0.5)) / f * z
    return (c[9] + c[0] * u + c[3] * v - c[6] * z, c[10] + c[1] * u + c[4] * v - c[7] * z, c[11] + c[2] * u + c[5] * v - c[8] * z)


@njit(cache=True, fastmath=True)
def pixel(c, w, h, px, py, pz):
    f = c[12] * w
    a, b, d = px - c[9], py - c[10], pz - c[11]
    z = -(c[6] * a + c[7] * b + c[8] * d)
    if z < 1e-3:
        return -1e6, -1e6, -1.0
    return f * (c[0] * a + c[1] * b + c[2] * d) / z + w / 2 - 0.5, h / 2 + c[13] * w - f * (c[3] * a + c[4] * b + c[5] * d) / z - 0.5, z


@njit(cache=True, fastmath=True)
def triangle(x0, y0, z0, x1, y1, z1, x2, y2, z2, most, out):
    """Draw one triangle into the new view, keeping the nearest surface. out holds one over the distance."""
    H, W = out.shape
    a = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    if a <= 1e-9:
        return
    xa, xb = max(0, int(np.ceil(min(x0, x1, x2) - 0.01))), min(W - 1, int(np.floor(max(x0, x1, x2) + 0.01)))
    ya, yb = max(0, int(np.ceil(min(y0, y1, y2) - 0.01))), min(H - 1, int(np.floor(max(y0, y1, y2) + 0.01)))
    if xb - xa > most or yb - ya > most:
        return
    a, r0, r1, r2 = 1 / a, 1 / z0, 1 / z1, 1 / z2
    # The shares of the three corners change evenly along a row, so each row has one run of pixels inside.
    s1, s2 = (y2 - y0) * a, -(y1 - y0) * a
    s0 = -s1 - s2
    rise = np.float32(s0 * r0 + s1 * r1 + s2 * r2)
    for j in range(ya, yb + 1):
        w1 = ((xa - x0) * (y2 - y0) - (x2 - x0) * (j - y0)) * a
        w2 = ((x1 - x0) * (j - y0) - (xa - x0) * (y1 - y0)) * a
        w0 = 1 - w1 - w2
        lo, hi = 0.0, float(xb - xa)
        for w, s in ((w0, s0), (w1, s1), (w2, s2)):
            if s > 1e-12:
                lo = max(lo, (-0.02 - w) / s)
            elif s < -1e-12:
                hi = min(hi, (-0.02 - w) / s)
            elif w < -0.02:
                hi = -1.0
        if hi < lo:
            continue
        first, last = xa + int(np.ceil(lo)), xa + int(np.floor(hi))
        r = np.float32(w0 * r0 + w1 * r1 + w2 * r2) - rise * np.float32(xa)
        row = out[j]
        for i in range(first, last + 1):
            v = r + rise * np.float32(i)
            row[i] = v if v > row[i] else row[i]


@njit(cache=True, fastmath=True)
def spread(depth, ck, ct, out):
    """Carry a key's surfaces into the new view as triangles, keeping the nearest.

    Where a patch four pixels across is flat, two triangles do for all of it. Elsewhere every pixel has its own."""
    h, w = depth.shape
    H, W = out.shape
    n = 4
    X, Y, Z = np.empty((n + 1, w)), np.empty((n + 1, w)), np.empty((n + 1, w))
    ready = np.zeros((n + 1, w), np.uint8)
    for top in range(0, h - 1, n):
        high = min(n, h - 1 - top)
        ready[:] = 0
        for left in range(0, w - 1, n):
            wide = min(n, w - 1 - left)
            d00, d01, d10, d11 = depth[top, left], depth[top, left + wide], depth[top + high, left], depth[top + high, left + wide]
            lo, hi = min(d00, d01, d10, d11), max(d00, d01, d10, d11)
            flat = hi < lo * 1.035 + 0.015
            if flat:
                r00, r01, r10, r11 = 1 / d00, 1 / d01, 1 / d10, 1 / d11
                if abs(r00 + r11 - r01 - r10) > 2.4e-3 * r00:
                    flat = False
                for j in range(high + 1):
                    if not flat:
                        break
                    v = j / high
                    for i in range(wide + 1):
                        u = i / wide
                        r = (r00 * (1 - u) + r01 * u) * (1 - v) + (r10 * (1 - u) + r11 * u) * v
                        if abs(depth[top + j, left + i] * r - 1) > 1.1e-3:
                            flat = False
                            break
            for j in range(0, high + 1, high if flat else 1):
                for i in range(left, left + wide + 1, wide if flat else 1):
                    if not ready[j, i]:
                        p = point(ck, w, h, i, top + j, depth[top + j, i])
                        X[j, i], Y[j, i], Z[j, i] = pixel(ct, W, H, p[0], p[1], p[2])
                        ready[j, i] = 1
            if flat:
                a, b, c, d = (0, left), (0, left + wide), (high, left), (high, left + wide)
                if Z[a] > 0 and Z[b] > 0 and Z[c] > 0 and Z[d] > 0:
                    triangle(X[a], Y[a], Z[a], X[b], Y[b], Z[b], X[c], Y[c], Z[c], 240, out)
                    triangle(X[d], Y[d], Z[d], X[c], Y[c], Z[c], X[b], Y[b], Z[b], 240, out)
                continue
            for j in range(high):
                for x in range(left, left + wide):
                    a, b, c, d = (j, x), (j, x + 1), (j + 1, x), (j + 1, x + 1)
                    da, db, dc, dd = depth[top + j, x], depth[top + j, x + 1], depth[top + j + 1, x], depth[top + j + 1, x + 1]
                    if Z[a] > 0 and Z[b] > 0 and Z[c] > 0 and max(da, db, dc) <= min(da, db, dc) * 1.035 + 0.015:
                        triangle(X[a], Y[a], Z[a], X[b], Y[b], Z[b], X[c], Y[c], Z[c], 9, out)
                    if Z[d] > 0 and Z[b] > 0 and Z[c] > 0 and max(dd, db, dc) <= min(dd, db, dc) * 1.035 + 0.015:
                        triangle(X[d], Y[d], Z[d], X[c], Y[c], Z[c], X[b], Y[b], Z[b], 9, out)


@njit(cache=True, fastmath=True)
def fill(z):
    """Close gaps with the farther of the surfaces on either side, first along rows and then down columns.

    It comes in as one over the distance and leaves as the distance."""
    h, w = z.shape
    for y in range(h):
        for x in range(w):
            z[y, x] = 1 / z[y, x] if z[y, x] > 0 else np.float32(1e30)
    for y in range(h):
        x = 0
        while x < w:
            if z[y, x] < 1e29:
                x += 1
                continue
            e = x
            while e < w and z[y, e] >= 1e29:
                e += 1
            a = z[y, x - 1] if x > 0 else 0.0
            b = z[y, e] if e < w else 0.0
            v = max(a, b)
            if v > 0:
                for i in range(x, e):
                    z[y, i] = v
            x = e
    for x in range(w):
        last = 0.0
        for y in range(h):
            if z[y, x] < 1e29:
                last = z[y, x]
            elif last > 0:
                z[y, x] = last


@njit(cache=True, fastmath=True)
def cubic(t):
    return -0.5 * t ** 3 + t ** 2 - 0.5 * t, 1.5 * t ** 3 - 2.5 * t ** 2 + 1, -1.5 * t ** 3 + 2 * t ** 2 + 0.5 * t, 0.5 * t ** 3 - 0.5 * t ** 2


@njit(cache=True, fastmath=True)
def unmixed(fine):
    """Halve the depth and mark pixels well inside one surface. Those on an outline hold a mixture of two surfaces' colours."""
    h, w = fine.shape[0] // 2, fine.shape[1] // 2
    out, depth = np.zeros((h, w), np.uint8), np.empty((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            lo, hi = 1e30, 0.0
            for j in range(max(2 * y - 1, 0), min(2 * y + 3, 2 * h)):
                for i in range(max(2 * x - 1, 0), min(2 * x + 3, 2 * w)):
                    lo, hi = min(lo, fine[j, i]), max(hi, fine[j, i])
            out[y, x] = 1 if hi - lo < 0.02 * lo + 0.02 else 0
            depth[y, x] = (fine[2 * y, 2 * x] + fine[2 * y + 1, 2 * x] + fine[2 * y, 2 * x + 1] + fine[2 * y + 1, 2 * x + 1]) / 4
    # A pixel on a steep but smooth slope is not an outline: its depth lies midway between its neighbours.
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if out[y, x] == 0:
                d = depth[y, x]
                lo, hi = min(depth[y - 1, x], depth[y + 1, x], depth[y, x - 1], depth[y, x + 1]), max(depth[y - 1, x], depth[y + 1, x], depth[y, x - 1], depth[y, x + 1])
                # A pixel half on a wall and half on the sky also lies midway, but between two very different distances.
                if hi < 1.2 * lo and abs(depth[y - 1, x] + depth[y + 1, x] - 2 * d) < 0.004 * d and abs(depth[y, x - 1] + depth[y, x + 1] - 2 * d) < 0.004 * d:
                    out[y, x] = 1
    # The renderer's filter and its noise removal carry a trace of the other surface one pixel further.
    safe = out.copy()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if out[y, x] == 0:
                for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if abs(depth[j, i] - depth[y, x]) > 0.03 * depth[y, x] or depth[j, i] > 20000:
                        safe[j, i] = 0
    return depth, safe


SKY = 30000.0   # the distance that shoot.py writes where there is nothing but sky


@njit(cache=True, fastmath=True)
def look(k, p, rgb, depth, whole, cams):
    """What key k shows at a point: its colour, how well it sees the point, and how clean the sample is."""
    h, w = depth.shape[1:]
    x, y, d = pixel(cams[k], w, h, p[0], p[1], p[2])
    if d > 20000:
        d = SKY   # a turned camera makes the sky's distance come out some per cent off, and then nothing there would count as sky
    if d <= 0 or x < 0 or y < 0 or x > w - 1 or y > h - 1:
        edge = 1e-7
        x, y = min(max(x, 0.0), w - 1.001), min(max(y, 0.0), h - 1.001)
    else:
        edge = min(1.0, 0.02 + min(x, y, w - 1 - x, h - 1 - y) / 24)
    i, j = int(x), int(y)
    j1, i1 = min(j + 1, h - 1), min(i + 1, w - 1)
    up, low = depth[k, j], depth[k, j1]
    near = min(abs(up[i] - d), abs(up[i1] - d), abs(low[i] - d), abs(low[i1] - d)) / max(d, 1e-3)
    clean = whole[k, j, i] + whole[k, j, i1] + whole[k, j1, i] + whole[k, j1, i1] == 4
    seen = edge * (1.0 if near < 0.012 else max(1e-5, 1 - (near - 0.012) / 0.02) if near < 0.032 else 1e-5)
    v0 = v1 = v2 = 0.0
    if not clean:
        # Beside an outline, take the colour from this surface alone, a pixel or two further in.
        got = 0.0
        for jj in range(max(j - 2, 0), min(j + 4, h)):
            for ii in range(max(i - 2, 0), min(i + 4, w)):
                if whole[k, jj, ii] == 1 and abs(depth[k, jj, ii] - d) < 0.025 * d + 0.02:
                    f = np.exp(-1.1 * ((ii - x) ** 2 + (jj - y) ** 2))
                    v0 += f * rgb[k, jj, ii, 0]
                    v1 += f * rgb[k, jj, ii, 1]
                    v2 += f * rgb[k, jj, ii, 2]
                    got += f
        if got > 1e-9:
            return v0 / got, v1 / got, v2 / got, seen, 0.35
        v0 = v1 = v2 = 0.0
    (a0, a1, a2, a3), c = cubic(np.float32(x - i)), cubic(np.float32(y - j))
    i0, i2, i3 = max(i - 1, 0), min(i + 1, w - 1), min(i + 2, w - 1)
    for jj in range(4):
        row, f = rgb[k, min(max(j + jj - 1, 0), h - 1)], c[jj]
        v0 += f * (a0 * row[i0, 0] + a1 * row[i, 0] + a2 * row[i2, 0] + a3 * row[i3, 0])
        v1 += f * (a0 * row[i0, 1] + a1 * row[i, 1] + a2 * row[i2, 1] + a3 * row[i3, 1])
        v2 += f * (a0 * row[i0, 2] + a1 * row[i, 2] + a2 * row[i2, 2] + a3 * row[i3, 2])
    return v0, v1, v2, seen, 1.0 if clean else 0.12


@njit(cache=True, fastmath=True)
def behind(k, p, rgb, depth, whole, cams):
    """Nobody sees this point because something near stands in front of it. Carry on what shows on either side of that thing."""
    h, w = depth.shape[1:]
    x, y, d = pixel(cams[k], w, h, p[0], p[1], p[2])
    if d > 20000:
        d = SKY   # a turned camera makes the sky's distance come out some per cent off, and then nothing there would count as sky
    if d <= 0 or x < -0.5 or y < -0.5 or x > w - 0.5 or y > h - 0.5:
        return 0.0, 0.0, 0.0, 0.0
    i, j = min(int(x + 0.5), w - 1), min(int(y + 0.5), h - 1)
    if depth[k, j, i] > 0.93 * d:
        # Nothing stands in the way. It is only a ragged edge, such as leaves, where depths are mixed.
        return rgb[k, j, i, 0], rgb[k, j, i, 1], rgb[k, j, i, 2], 1.0
    v0 = v1 = v2 = total = 0.0
    for way in (-1, 1):
        for n in range(1, 420):
            ii = i + way * n
            if ii < 0 or ii >= w:
                break
            if whole[k, j, ii] == 1 and depth[k, j, ii] > 0.96 * d:
                f = 1.0 / n
                v0 += f * rgb[k, j, ii, 0]
                v1 += f * rgb[k, j, ii, 1]
                v2 += f * rgb[k, j, ii, 2]
                total += f
                break
    return v0, v1, v2, total


@njit(cache=True, fastmath=True)
def gather(z, ct, rgb, depth, whole, cams, share, step, out):
    """Colour the new view from the keys that can see each point. step is the oversampling.

    The first keys are those either side in time. The rest are asked only about points that neither of them can see."""
    H, W = z.shape
    n = depth.shape[0]
    pair = min(n, 2)
    oh, ow = H // step, W // step
    for oy in range(oh):
        for ox in range(ow):
            s0 = s1 = s2 = 0.0
            # Inside one smooth surface a single sample is enough. Outlines keep them all.
            lo, hi, mean = 1e30, 0.0, 0.0
            for sy in range(step):
                for sx in range(step):
                    d = z[oy * step + sy, ox * step + sx]
                    lo, hi, mean = min(lo, d), max(hi, d), mean + d / (step * step)
            m = 1 if hi - lo < 0.01 * lo else step
            for sy in range(m):
                for sx in range(m):
                    if m == 1:
                        Y, X, d = oy * step + (step - 1) / 2, ox * step + (step - 1) / 2, mean
                    else:
                        Y, X = float(oy * step + sy), float(ox * step + sx)
                        d = z[oy * step + sy, ox * step + sx]
                    p = point(ct, W, H, X, Y, d)
                    r = g = b = total = best = 0.0
                    for n0 in range(pair):
                        k = n0 if share[0] >= share[pair - 1] else pair - 1 - n0
                        if n0 and best > 0.9 and share[k] < 0.02:
                            break
                        v0, v1, v2, seen, trust = look(k, p, rgb, depth, whole, cams)
                        q = share[k] * seen * trust
                        best = max(best, seen)
                        r, g, b, total = r + q * v0, g + q * v1, b + q * v2, total + q
                    if best < 1e-3:
                        t0 = t1 = t2 = more = 0.0
                        for k in range(pair, n):
                            v0, v1, v2, seen, trust = look(k, p, rgb, depth, whole, cams)
                            if seen > 1e-3 and trust > 0.2:
                                q = share[k] * seen * trust
                                t0, t1, t2, more = t0 + q * v0, t1 + q * v1, t2 + q * v2, more + q
                        if more <= 0:
                            for k in range(pair):
                                v0, v1, v2, q = behind(k, p, rgb, depth, whole, cams)
                                f = share[k] + 0.02
                                t0, t1, t2, more = t0 + f * v0, t1 + f * v1, t2 + f * v2, more + f * q
                        if more > 0:
                            r, g, b, total = t0, t1, t2, more
                    s0 += r / total
                    s1 += g / total
                    s2 += b / total
            m = m * m
            out[oy, ox, 0], out[oy, ox, 1], out[oy, ox, 2] = max(s0 / m, 0), max(s1 / m, 0), max(s2 / m, 0)


SEA = canon.layer("land")["zero"]["above_mean_sea"]   # the level of the water in the model


def ripples(mss, seed=3, n=44):
    """Waves on a light breeze: direction and wavenumber, steepness and speed of each. mss is the mean square slope of them all."""
    rnd = np.random.default_rng(seed)
    long = np.exp(np.linspace(np.log(0.09), np.log(7.0), n)) * rnd.uniform(0.93, 1.07, n)
    k = 2 * np.pi / long
    # The breeze comes from the north-west and the waves fan out either side of it.
    way = np.radians(-45 + 38 * rnd.standard_normal(n).clip(-2, 2))
    weight = np.where(long > 2.5, (2.5 / long) ** 1.5, 1.0) * np.where(long < 0.2, 0.7, 1.0)
    steep = np.sqrt(2 * mss * weight / weight.sum())
    speed = np.sqrt(9.81 * k + 7.3e-5 * k ** 3)
    return np.stack([k * np.cos(way), k * np.sin(way), steep, speed, rnd.uniform(0, 2 * np.pi, n), np.cos(way), np.sin(way)], 1)


@njit(cache=True, fastmath=True)
def water(z, ct, t, step, waves, sky, sdepth, cs, high, sun, out):
    """Redraw the sea so that it moves. Each patch of water mirrors what the picture shows in the direction its slope sends the eye.

    Waves too small to see at that distance only blur the mirror. sky is a key picture and high its colour by height, for directions
    the picture does not hold or that something near is hiding."""
    H, W = z.shape
    oh, ow = out.shape[:2]
    sh, sw = sdepth.shape
    rows = high.shape[0]
    f = ct[12] * W
    node, load = (-2.857, -1.3556, 0.0, 1.3556, 2.857), (0.0113, 0.2221, 0.5333, 0.2221, 0.0113)
    for oy in range(oh):
        for ox in range(ow):
            c0 = c1 = c2 = 0.0
            wet = 0
            for sy in range(step):
                for sx in range(step):
                    Y, X = oy * step + sy, ox * step + sx
                    d = z[Y, X]
                    if d > 25000:
                        continue
                    p = point(ct, W, H, X, Y, d)
                    if abs(p[2] - SEA) > 0.05 + 0.0008 * d or p[2] > SEA + 0.35:
                        continue
                    wet += 1
                    ex, ey, ez = p[0] - ct[9], p[1] - ct[10], p[2] - ct[11]
                    far = np.sqrt(ex * ex + ey * ey + ez * ez)
                    ex, ey, ez = ex / far, ey / far, min(ez / far, -1e-4)
                    flat = max(np.sqrt(ex * ex + ey * ey), 1e-6)
                    ax, ay = ex / flat, ey / flat
                    across = far / f * 0.6
                    along = across / max(-ez, 0.002)
                    gx = gy = rough = 0.0
                    for w in range(waves.shape[0]):
                        kx, ky, s = waves[w, 0], waves[w, 1], waves[w, 2]
                        u, v = (kx * ax + ky * ay) * along, (kx * ay - ky * ax) * across
                        q = 0.5 * (u * u + v * v)
                        a = np.exp(-q) if q < 12 else 0.0
                        lie = waves[w, 5] * ax + waves[w, 6] * ay
                        rough += 0.5 * s * s * (1 - a * a) * (0.25 + 0.75 * lie * lie)
                        if a > 0.004:
                            h = a * s * np.cos(kx * p[0] + ky * p[1] - waves[w, 3] * t + waves[w, 4])
                            gx += h * waves[w, 5]
                            gy += h * waves[w, 6]
                    rough = np.sqrt(rough + 2e-6)
                    r = g = b = total = 0.0
                    for m in range(5):
                        nx, ny = -(gx + node[m] * rough * ax), -(gy + node[m] * rough * ay)
                        size = 1 / np.sqrt(nx * nx + ny * ny + 1)
                        nx, ny, nz = nx * size, ny * size, size
                        face = -(ex * nx + ey * ny + ez * nz)
                        if face <= 0.002:
                            continue
                        rx, ry, rz = ex + 2 * face * nx, ey + 2 * face * ny, ez + 2 * face * nz
                        rz = abs(rz) + 0.0008
                        mirror = 0.02 + 0.98 * (1 - face) ** 5
                        x, y, dd = pixel(cs, sw, sh, cs[9] + rx * 1e5, cs[10] + ry * 1e5, cs[11] + rz * 1e5)
                        up = min(max(rz, 0.0), 0.999) * (rows - 1)
                        i = int(up)
                        fr = up - i
                        s0 = high[i, 0] * (1 - fr) + high[min(i + 1, rows - 1), 0] * fr
                        s1 = high[i, 1] * (1 - fr) + high[min(i + 1, rows - 1), 1] * fr
                        s2 = high[i, 2] * (1 - fr) + high[min(i + 1, rows - 1), 2] * fr
                        if dd > 0 and x > 1 and y > 1 and x < sw - 2 and y < sh - 2:
                            i, j = int(x), int(y)
                            if sdepth[j, i] > 90:
                                fx, fy = x - i, y - j
                                keep = min(1.0, min(x, sw - 1 - x) / 60, y / 40)
                                v0 = (sky[j, i, 0] * (1 - fx) + sky[j, i + 1, 0] * fx) * (1 - fy) + (sky[j + 1, i, 0] * (1 - fx) + sky[j + 1, i + 1, 0] * fx) * fy
                                v1 = (sky[j, i, 1] * (1 - fx) + sky[j, i + 1, 1] * fx) * (1 - fy) + (sky[j + 1, i, 1] * (1 - fx) + sky[j + 1, i + 1, 1] * fx) * fy
                                v2 = (sky[j, i, 2] * (1 - fx) + sky[j, i + 1, 2] * fx) * (1 - fy) + (sky[j + 1, i, 2] * (1 - fx) + sky[j + 1, i + 1, 2] * fx) * fy
                                s0 += (v0 * v0 - s0) * keep
                                s1 += (v1 * v1 - s1) * keep
                                s2 += (v2 * v2 - s2) * keep
                        q = load[m] * face
                        r += q * (s0 * mirror + sun[6] * (1 - mirror))
                        g += q * (s1 * mirror + sun[7] * (1 - mirror))
                        b += q * (s2 * mirror + sun[8] * (1 - mirror))
                        total += q
                    if total > 0:
                        c0 += r / total
                        c1 += g / total
                        c2 += b / total
                    # Sunlight glancing off the slopes that happen to face it.
                    if sun[2] > 0.02:
                        hx, hy, hz = sun[0] - ex, sun[1] - ey, sun[2] - ez
                        size = np.sqrt(hx * hx + hy * hy + hz * hz)
                        hx, hy, hz = hx / size, hy / size, hz / size
                        qx, qy = -hx / hz - gx, -hy / hz - gy
                        var = 0.5 * rough * rough + 0.0011
                        q = (qx * qx + qy * qy) / (2 * var)
                        if q < 14:
                            face = max(sun[0] * hx + sun[1] * hy + sun[2] * hz, 0.0)
                            glow = (0.02 + 0.98 * (1 - face) ** 5) * np.exp(-q) / (2 * np.pi * var) / (4 * max(-ez, 0.03) * hz ** 4)
                            glow = min(glow, 60.0)
                            c0 += glow * sun[3]
                            c1 += glow * sun[4]
                            c2 += glow * sun[5]
            if wet:
                q = wet / (step * step)
                out[oy, ox, 0] = out[oy, ox, 0] * (1 - q) + c0 / wet * q
                out[oy, ox, 1] = out[oy, ox, 1] * (1 - q) + c1 / wet * q
                out[oy, ox, 2] = out[oy, ox, 2] * (1 - q) + c2 / wet * q


def heights(rgb, depth, c):
    """The colour of the far view by height above the horizon, for the water to mirror. rgb holds square roots."""
    h, w = depth.shape
    rows = 90
    y, x = np.mgrid[0:h:3, 0:w:3]
    f = c[12] * w
    u, v = (x + 0.5 - w / 2) / f, (h / 2 + c[13] * w - (y + 0.5)) / f
    dz = c[2] * u + c[5] * v - c[8]
    up = dz / np.sqrt(u * u + v * v + 1)
    ok = (depth[::3, ::3] > 20000) & (up > 0)
    out = np.zeros((rows, 3), np.float32)
    i = (up * (rows - 1) + 0.5).astype(int).clip(0, rows - 1)
    n = np.bincount(i[ok], minlength=rows)
    if not ok.any():
        return np.full((rows, 3), 0.35, np.float32)
    for k in range(3):
        total = np.bincount(i[ok], rgb[::3, ::3, k][ok] ** 2, minlength=rows)
        have = np.flatnonzero(n > 8) if (n > 8).any() else np.flatnonzero(n)
        out[:, k] = np.interp(np.arange(rows), have, total[have] / n[have])
    return out


STORE, STILL, HIGH, PAIR = {}, {}, {}, {}


def light(folder, name, o):
    """What a further key picture lends: its light and its distances, without what only the nearest two are asked for."""
    kept = (name, o) in STORE
    k = key(folder, name, o)[:3]
    if not kept:
        STORE.pop((name, o))
    return k


def key(folder, name, i):
    """Load a key picture. Light is stored as a square root so that resampling does not ring at bright edges."""
    if (name, i) not in STORE:
        while len(STORE) > 5:
            STORE.pop(next(iter(STORE)))
        a = np.load(Path(folder) / name / f"{i:02d}.npz")
        fine = np.clip(a["z"].astype(np.float32), 0.02, 30000)
        STORE[name, i] = np.sqrt(np.maximum(a["rgb"].astype(np.float32), 0)), *unmixed(fine), fine, a["kind"] if "kind" in a.files else np.zeros((1, 1), np.uint8)
    return STORE[name, i]


# What the wind moves, as marked in the key pictures: palm fronds, leaves on trees and shrubs, low plants, canvas, boats,
# and the boughs, which give with their leaves the more the higher they are.
FROND, LEAF, GRASS, CANVAS, BOAT, BOUGH = 1, 2, 3, 4, 5, 6


@njit(cache=True, fastmath=True)
def breath(kind, x, y, z, t, force):
    """How far, in metres, the wind or the swell carries something at a place and a time."""
    tau = 2 * np.pi
    if kind == BOAT:   # a hull goes up and down as one, so what drives it hardly changes over a boat's length
        a = x / 31 + y / 23
        return 0.012 * np.sin(tau * (t * 0.21 + a)), 0.0, 0.022 * np.sin(tau * (t * 0.37 + a * 1.7)) + 0.012 * np.sin(tau * (t * 0.23 + a))
    gust = 0.55 + 0.30 * np.sin(tau * (t * 0.093 - (x + 0.6 * y) / 46)) + 0.15 * np.sin(tau * (t * 0.21 - (x - y) / 19 + 0.3))
    if kind == FROND:
        a = np.sin(tau * (t * 0.62 + x / 3.1 + y / 2.7 + z / 3.9)) + 0.5 * np.sin(tau * (t * 1.13 - x / 1.7 + y / 2.1))
        b = np.sin(tau * (t * 0.71 - x / 2.3 + y / 3.3)) + 0.4 * np.sin(tau * (t * 1.41 + x / 1.3 - z / 1.9))
        k = 0.055 * gust * force
        return k * (0.5 + a), -0.4 * k * (0.5 + a), 0.8 * k * b
    if kind == LEAF or kind == BOUGH:
        a = np.sin(tau * (t * 0.31 + x / 7.7 + y / 6.1)) + 0.30 * np.sin(tau * (t * 0.97 + x / 2.3 - y / 2.9 + z / 2.1))
        b = np.sin(tau * (t * 1.13 - x / 2.1 + y / 1.9 - z / 2.4))
        k = 0.045 * gust * force * (min(1.0, max(0.0, (z - 4.5) / 5)) if kind == BOUGH else 1.0)
        return k * (0.4 + a), -0.4 * k * (0.4 + a), 0.35 * k * b
    if kind == GRASS:
        k = 0.016 * gust * force * (0.4 + np.sin(tau * (t * 0.83 - x / 2.6 - y / 3.4)) + 0.3 * np.sin(tau * (t * 1.9 + x / 0.6 - y / 0.5)))
        return k, -0.4 * k, 0.0
    k = 0.010 * gust * force * np.sin(tau * (t * 0.9 + x / 1.9 + y / 2.3))
    return 0.3 * k, 0.3 * k, k


@njit(cache=True, fastmath=True)
def marked(z, ct, step, kinds, depths, cams, share, what, near):
    """Which pixels of the new picture show something that moves, and how much of each. near is its distance."""
    H, W = share.shape
    h, w = z.shape
    for y in range(H):
        for x in range(W):
            count, best = 0, 0
            total = 0.0
            for j in range(step):
                for i in range(step):
                    d = z[y * step + j, x * step + i]
                    if d <= 0 or d > 1500:
                        continue
                    p = point(ct, w, h, x * step + i, y * step + j, d)
                    for k in range(len(kinds)):
                        K = kinds[k]
                        kh, kw = K.shape
                        u, v, e = pixel(cams[k], kw, kh, p[0], p[1], p[2])
                        a, b = int(u + 0.5), int(v + 0.5)
                        if e > 0 and 0 <= a < kw and 0 <= b < kh and abs(depths[k][b, a] - e) < 0.05 + 0.03 * e:
                            if K[b, a] > 0:
                                count, best = count + 1, K[b, a]
                                total += d
                            break
            share[y, x], what[y, x], near[y, x] = count / (step * step), best, total / count if count else 0.0


@njit(cache=True, fastmath=True)
def soften(a, r):
    """Blur every layer of a by three running means of radius r along each axis."""
    H, W, N = a.shape
    line = np.empty((max(H, W), N), np.float32)
    for turn in range(2):
        lines, n = (H, W) if turn == 0 else (W, H)
        for m in range(lines):
            for _ in range(3):
                for q in range(N):
                    total = 0.0
                    for i in range(min(r, n)):
                        total += a[m, i, q] if turn == 0 else a[i, m, q]
                    for i in range(n):
                        if i + r < n:
                            total += a[m, i + r, q] if turn == 0 else a[i + r, m, q]
                        if i - r - 1 >= 0:
                            total -= a[m, i - r - 1, q] if turn == 0 else a[i - r - 1, m, q]
                        line[i, q] = total / (2 * r + 1)
                for i in range(n):
                    for q in range(N):
                        if turn == 0:
                            a[m, i, q] = line[i, q]
                        else:
                            a[i, m, q] = line[i, q]


@njit(cache=True, fastmath=True)
def carried(rgb, z, step, share, what, near, ct, t, force, out):
    """Carry everything that moves to where the wind has put it.

    Neighbours move alike, however different their distances, so nothing tears. What is uncovered is filled with what
    lay next to it; what does not move keeps its place, and stays in front if it was in front."""
    H, W = share.shape
    gone = np.zeros((H, W, 3), np.float32)
    most = 0.011 * W
    for y in range(H):
        for x in range(W):
            if share[y, x] > 0:
                p = point(ct, W, H, x, y, near[y, x])
                d = breath(what[y, x], p[0], p[1], p[2], t, force)
                u, v, _ = pixel(ct, W, H, p[0] + d[0], p[1] + d[1], p[2] + d[2])
                a, b, k = u - x, v - y, share[y, x]
                long = np.sqrt(a * a + b * b)
                if long > most:
                    a, b = a * most / long, b * most / long
                gone[y, x, 0], gone[y, x, 1], gone[y, x, 2] = a * k, b * k, k
    soften(gone, max(2, int(0.009 * W)))
    # The soft edge of a leaf goes with the leaf, where there is open space behind it.
    rim = share.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if share[y, x] < 0.7:
                m, here = 0.0, z[min(y * step + step // 2, z.shape[0] - 1), min(x * step + step // 2, z.shape[1] - 1)]
                for j in (-1, 0, 1):
                    for i in (-1, 0, 1):
                        if here <= 0 or here > 1.4 * near[y + j, x + i]:
                            m = max(m, share[y + j, x + i])
                rim[y, x] = max(share[y, x], 0.7 * m)
    for y in range(H):
        for x in range(W):
            k = gone[y, x, 2]
            if k < 1e-5:
                for q in range(3):
                    out[y, x, q] = rgb[y, x, q]
                continue
            u, v = min(max(x - gone[y, x, 0] / k, 0.0), W - 1.001), min(max(y - gone[y, x, 1] / k, 0.0), H - 1.001)
            i, j = int(u), int(v)
            f, g = u - i, v - j
            w = ((1 - f) * (1 - g), f * (1 - g), (1 - f) * g, f * g)
            s = w[0] * rim[j, i] + w[1] * rim[j, i + 1] + w[2] * rim[j + 1, i] + w[3] * rim[j + 1, i + 1]
            if rim[y, x] < 0.02 and s > 0:
                from_ = max(near[j, i], near[j, i + 1], near[j + 1, i], near[j + 1, i + 1])
                here = z[min(y * step + step // 2, z.shape[0] - 1), min(x * step + step // 2, z.shape[1] - 1)]
                if 0 < here < 0.97 * from_ - 0.05:
                    s = 0.0
            s = min(1.0, 1.5 * max(s, rim[y, x]))
            for q in range(3):
                come = w[0] * rgb[j, i, q] + w[1] * rgb[j, i + 1, q] + w[2] * rgb[j + 1, i, q] + w[3] * rgb[j + 1, i + 1, q]
                out[y, x, q] = come * s + rgb[y, x, q] * (1 - s)


STIR = {}


def wind(out, z, ct, step, kinds, depths, cams, t, force, same):
    """Set the leaves, the canvas and the boats moving. A locked camera needs its marks made only once."""
    H, W = out.shape[:2]
    if same is None or same not in STIR:
        share, what, near = np.zeros((H, W), np.float32), np.zeros((H, W), np.uint8), np.zeros((H, W), np.float32)
        marked(z, ct, step, kinds, depths, cams, share, what, near)
        STIR.clear()
        STIR[same] = share, what, near
    share, what, near = STIR[same]
    if share.max() == 0:
        return out
    moved = np.empty_like(out)
    carried(out, z, step, share, what, near, ct, t, force, moved)
    return moved


def straight(rgb, ck, ct, width, height):
    """The key itself, brought to the new size. Only for a camera that has not moved from where the key was taken."""
    h, w = rgb.shape[:2]
    k = ck[12] * w / (ct[12] * width)
    left, top = w / 2 - k * width / 2, h / 2 + ck[13] * w - k * (height / 2 + ct[13] * width)
    box = (max(0.0, left), max(0.0, top), min(float(w), left + k * width), min(float(h), top + k * height))
    out = [np.asarray(Image.fromarray(np.ascontiguousarray(rgb[..., c]), "F").resize((width, height), Image.LANCZOS, box=box)) for c in range(3)]
    return np.maximum(np.stack(out, 2), 0)


@njit(cache=True, fastmath=True)
def turned(rgb, ck, ct, share, out, total):
    """Add what one key shows to a camera that stands where the key was taken but looks another way. Exact: nothing hides or shows."""
    h, w = out.shape[:2]
    kh, kw = rgb.shape[:2]
    f, g = ct[12] * w, ck[12] * kw
    p = np.empty(3)
    for y in range(h):
        for x in range(w):
            u, v = (x + 0.5 - w / 2) / f, (h / 2 + ct[13] * w - (y + 0.5)) / f
            for i in range(3):
                p[i] = ct[i] * u + ct[3 + i] * v - ct[6 + i]
            d = -(ck[6] * p[0] + ck[7] * p[1] + ck[8] * p[2])
            if d < 0.05:
                continue
            kx = g * (ck[0] * p[0] + ck[1] * p[1] + ck[2] * p[2]) / d + kw / 2 - 0.5
            ky = kh / 2 + ck[13] * kw - g * (ck[3] * p[0] + ck[4] * p[1] + ck[5] * p[2]) / d - 0.5
            edge = min(kx, ky, kw - 1 - kx, kh - 1 - ky)
            if edge < 2:
                continue
            much = share * min(1.0, (edge - 1) / 60)
            ix, iy = int(kx), int(ky)
            wx, wy = cubic(kx - ix), cubic(ky - iy)
            for c in range(3):
                e = 0.0
                for j in range(4):
                    for i in range(4):
                        e += rgb[iy - 1 + j, ix - 1 + i, c] * wx[i] * wy[j]
                out[y, x, c] += much * max(e, 0.0)
            total[y, x] += much


@njit(cache=True, fastmath=True)
def comb(a, z, step):
    """Smooth the outlines of things along their own direction. This takes the steps out of an edge and leaves it as sharp as it was.

    a holds square roots of light and is changed in place."""
    h, w = a.shape[:2]
    grey = np.empty((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            grey[y, x] = 0.25 * a[y, x, 0] + 0.6 * a[y, x, 1] + 0.15 * a[y, x, 2]
    b = a.copy()
    for y in range(4, h - 4):
        for x in range(4, w - 4):
            lo, hi = 1e9, 0.0
            for j in range((y - 1) * step, (y + 2) * step):
                for i in range((x - 1) * step, (x + 2) * step):
                    d = z[j, i]
                    lo, hi = min(lo, d), max(hi, d)
            if hi < lo * 1.02:
                continue
            xx = yy = xy = 0.0
            for j in range(-2, 3):
                for i in range(-2, 3):
                    q, p = y + j, x + i
                    gx = grey[q - 1, p + 1] + 2 * grey[q, p + 1] + grey[q + 1, p + 1] - grey[q - 1, p - 1] - 2 * grey[q, p - 1] - grey[q + 1, p - 1]
                    gy = grey[q + 1, p - 1] + 2 * grey[q + 1, p] + grey[q + 1, p + 1] - grey[q - 1, p - 1] - 2 * grey[q - 1, p] - grey[q - 1, p + 1]
                    m = 1.0 / (1 + 0.5 * (i * i + j * j))
                    xx += m * gx * gx
                    yy += m * gy * gy
                    xy += m * gx * gy
            root = np.sqrt((xx - yy) ** 2 + 4 * xy * xy)
            total = xx + yy
            if total < 0.02:
                continue
            # 1 where every edge near here runs one way, 0 in a tangle of leaves
            clear = (root / total - 0.75) / 0.2
            if clear <= 0:
                continue
            clear = min(clear, 1.0)
            turn = 0.5 * np.arctan2(2 * xy, xx - yy)
            tx, ty = -np.sin(turn), np.cos(turn)
            for c in range(3):
                e, n = 0.0, 0.0
                for k in range(-3, 4):
                    m = np.exp(-k * k / 4.5)
                    px, py = x + k * tx, y + k * ty
                    ix, iy = int(px), int(py)
                    fx, fy = px - ix, py - iy
                    e += m * ((b[iy, ix, c] * (1 - fx) + b[iy, ix + 1, c] * fx) * (1 - fy) + (b[iy + 1, ix, c] * (1 - fx) + b[iy + 1, ix + 1, c] * fx) * fy)
                    n += m
                a[y, x, c] = b[y, x, c] * (1 - clear) + e / n * clear


def rebuild(folder, shot, t, width, step=2, deep=False):
    """The linear picture at time t. With deep, also the distance of every sample in it, step times finer each way."""
    times, name = shot["times"], shot["name"]
    i = int(np.clip(np.searchsorted(times, t, "right") - 1, 0, max(0, len(times) - 2)))
    pair = [i, i + 1] if len(times) > 1 else [0]
    u = float(np.clip((t - times[i]) / (times[i + 1] - times[i]), 0, 1)) if len(pair) > 1 else 0.0
    u = u * u * (3 - 2 * u)
    share = np.array([1 - u, u][:len(pair)]) + 1e-4
    others = sorted((k for k in range(len(times)) if k not in pair), key=lambda k: abs(2 * times[k] - times[pair[0]] - times[pair[-1]]))[:3]
    height = width * shot["size"][1] // shot["size"][0]
    loaded = [key(folder, name, k) for k in pair]
    cams = np.array([shot["cams"][k] for k in pair + others])
    ct = camera(shot, t)
    # A camera that never moves sees the same thing in every frame, apart from the sea.
    same = (name, width) if len(shot["times"]) == 1 and len(shot["keys"]) == 1 else None
    if same and same in STILL:
        z, out = STILL[same]
    else:
        z = np.zeros((height * step, width * step), np.float32)
        for k in range(len(pair)):
            spread(loaded[k][3], cams[k], ct, z)
        fill(z)
        out = np.empty((height, width, 3), np.float32)
        if (name, *pair) not in PAIR:
            PAIR.clear()
            for o in [o for o in STORE if o[0] != name or o[1] not in pair]:
                STORE.pop(o)
            PAIR[(name, *pair)] = [np.stack(x) for x in zip(*[k[:3] for k in loaded], *[light(folder, name, o) for o in others])]
        share = np.concatenate([share, [1 / (0.5 + abs(times[k] - t)) for k in others]])
        if same and np.abs(cams[0][:12] - ct[:12]).max() < 1e-5:
            out = straight(loaded[0][0], cams[0], ct, width, height)
        elif np.abs(cams[:len(pair), 9:12] - ct[9:12]).max() < 1e-4:
            out[:], total = 0, np.zeros((height, width), np.float32)
            for k in range(len(pair)):
                turned(loaded[k][0], cams[k], ct, share[k], out, total)
            out = out / np.maximum(total, 1e-6)[..., None]
        else:
            gather(z, ct, *PAIR[(name, *pair)], cams, share, step, out)
            comb(out, z, step)
        out = out * out
        if same:
            STILL.clear()
            STILL[same] = z, out
    if same:
        out = out.copy()
    if shot.get("sea", 0.010) > 0:
        best = int(np.argmax(share[:len(pair)]))
        rgb, far = loaded[best][:2]
        # The sun's direction and strength, then the light coming up out of the water itself.
        sun = np.array([*shot.get("sun_way", [0, 0, -1]), *shot.get("sun_light", [0, 0, 0]), *(np.array([0.006, 0.026, 0.034]) * shot.get("daylight", 1.0))], np.float64)
        if (name, pair[best]) not in HIGH:
            while len(HIGH) > 1:
                HIGH.pop(next(iter(HIGH)))
            HIGH[name, pair[best]] = heights(rgb, far, cams[best])
        water(z, ct, t + shot.get("start", 0.0), step, ripples(shot.get("sea", 0.010)), rgb, far, cams[best], HIGH[name, pair[best]], sun, out)
    if shot.get("wind", 1.0) > 0 and any(k[4].size > 1 for k in loaded):
        order = np.argsort(-share[:len(pair)])
        out = wind(out, z, ct, step, tuple(loaded[k][4] for k in order), tuple(loaded[k][3] for k in order), cams[order], t + shot.get("start", 0.0), shot.get("wind", 1.0), same)
    return (out, z) if deep else out


def expose(folder, shot):
    """One exposure for the whole shot, or a slow change if trim gives two values."""
    if shot.get("stops") is not None:
        s = [shot["stops"]] * 2
    else:
        n = len(shot["times"])
        m = [meter(key(folder, shot["name"], k)[0] ** 2) for k in sorted({0, n // 2, n - 1})]
        s = [float(np.mean(m))] * 2
    trim = shot.get("trim", 0.0)
    trim = trim if isinstance(trim, list) else [trim, trim]
    return s[0] + trim[0], s[1] + trim[1]


def prints(folder, shot, frames):
    """How each frame of a shot that goes into a room by day is to be printed: the six numbers of develop.reading(), and how far the camera is inside, 0 to 1.
    None for a shot that never does. Small frames are read twice a second along the way, and between them the numbers glide, as an eye settles when it comes in
    from the sun. Worked out once for a shot and kept beside its key pictures."""
    kept = folder / shot["name"] / "prints.npy"
    if not kept.exists() or kept.stat().st_mtime < (folder / shot["name"] / "keys.json").stat().st_mtime:
        n = max(2, round(shot["seconds"] * 2) + 1)
        few = [rebuild(folder, shot, shot["seconds"] * k / (n - 1), 640) for k in range(n)] if shot.get("hour") is not None else []
        inside = [lightcheck.kind(a, shot) == "room" for a in few]
        rows, trim = [], shot.get("trim", 0.0)
        trim = trim if isinstance(trim, list) else [trim, trim]
        for k, a in enumerate(few if any(inside) else []):
            r = reading(a)
            if not inside[k]:
                stops = shot["stops"] if shot.get("stops") is not None else meter(a)
                r = np.array([0, 0, 0, 0, r[4], stops + trim[0] + (trim[1] - trim[0]) * k / (n - 1)], np.float32)
            rows.append([*r, float(inside[k])])
        temp = kept.with_name(f"prints.{os.getpid()}.npy")
        np.save(temp, np.array(rows, np.float32))
        os.replace(temp, kept)
    rows = np.load(kept)
    if not len(rows):
        return None
    x = np.linspace(0, len(rows) - 1, frames)
    r = FPS                                      # smoothed over a second or so
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / (0.45 * r)) ** 2)
    way = [np.pad(np.interp(x, np.arange(len(rows)), rows[:, c]), r, "edge") for c in range(7)]
    return np.stack([np.convolve(w, g / g.sum(), "valid") for w in way], 1).astype(np.float32)


def printer(folder, shot):
    """What turns the light of frame f of this shot into a picture."""
    total = max(1, round(shot["seconds"] * FPS) - 1)
    a, b = expose(folder, shot)
    indoors, warmth, colour = prints(folder, shot, total + 1), shot.get("warmth", 0.0), shot.get("colour", 0.95)

    def go(lin, f):
        if indoors is None:
            return develop(lin, a + (b - a) * f / total, warmth, seed=f, colour=colour)
        q = indoors[min(f, total)]
        return develop(room(lin, q), 0.0, warmth * (1 - float(q[6])), seed=f, colour=colour)
    return go


def load(path, folder, name):
    shot = json.loads(Path(path).read_text())[name]
    note = json.loads((Path(folder) / name / "keys.json").read_text())
    return shot | note


def segment(job):
    """Rebuild, develop and encode one run of frames."""
    path, folder, name, first, last, width, out = job
    if out.exists():
        return str(out)
    temp = out.with_name(out.name.replace(".part.", ".temp."))
    shot = load(path, folder, name)
    total, picture = max(1, round(shot["seconds"] * FPS) - 1), printer(folder, shot)
    height = width * shot["size"][1] // shot["size"][0]
    pipe = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(FPS), "-i", "-",
                             "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-threads", "2",
                             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(temp)], stdin=subprocess.PIPE)
    still, plume = None, None
    if shot.get("smoke"):
        import smoke
        plume = smoke.Plume(np.array(shot["matrix"])[:3] @ np.array([*shot["smoke"], 1.0]))
    for f in range(first, last):
        t = shot["seconds"] * f / total
        lin = still if still is not None else rebuild(folder, shot, t, width)
        if f == first and len(shot["times"]) == 1 and len(shot["keys"]) == 1 and np.array_equal(lin, rebuild(folder, shot, t + 0.7, width)):
            still = lin   # a camera on its tripod with no water in view: only the grain moves
        if plume:
            lin = smoke.lay(lin, plume, f, camera(shot, t), shot)
        pipe.stdin.write(picture(lin, f).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise RuntimeError(f"encoding failed for {out}")
    os.replace(temp, out)
    return str(out)


def main():
    words = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    path, folder, names = words[0], Path(words[1]), words[2:]
    width, jobs = int(opts.get("size", 1920)), int(opts.get("jobs", 6))
    shots = json.loads(Path(path).read_text())
    done = folder / "clips"
    done.mkdir(parents=True, exist_ok=True)
    for name in names or list(shots):
        if (done / f"{name}.mp4").exists() or not (folder / name / "keys.json").exists():
            continue
        n = round(shots[name]["seconds"] * FPS)
        # Short runs, each kept as soon as it is finished, so that a run cut short loses little and goes on where it stopped.
        cuts = np.linspace(0, n, max(1, round(n / RUN)) + 1).astype(int)
        parts = [done / f"{name}.{i:02d}.part.mp4" for i in range(len(cuts) - 1)]
        fresh = (folder / name / "keys.json").stat().st_mtime
        for p in done.glob(f"{name}.*.part.mp4"):
            if p.stat().st_mtime < fresh:
                p.unlink()
        work = [(path, folder, name, int(a), int(b), width, p) for a, b, p in zip(cuts, cuts[1:], parts)]
        prints(folder, load(path, folder, name), n)          # once, before the runs share the work out
        if min(jobs, len(work)) == 1:
            for w in work:
                segment(w)
        else:
            with ProcessPoolExecutor(min(jobs, len(work))) as pool:
                list(pool.map(segment, work))
        listing = done / f"{name}.txt"
        listing.write_text("".join(f"file '{p.name}'\n" for p in parts))
        temp = done / f"{name}.whole.mp4"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(temp)], check=True)
        os.replace(temp, done / f"{name}.mp4")
        for p in parts + [listing]:
            p.unlink()
        print("CLIP", name, n, "frames", flush=True)


if __name__ == "__main__":
    main()
