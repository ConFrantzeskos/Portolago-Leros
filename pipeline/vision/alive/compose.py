"""Lay the moving things into a shot's own frames: hide what passes behind walls, shade what goes into shadow, and throw shadows on the town.

The same way serves for figures, if they are added later: a clip with at_root, at_head and at_foot.L and .R also darkens the ground round its feet."""

import sys
import json
import os
import subprocess
from place import HERE, OUT, scene  # first: it says where the others are
import numpy as np
from numba import njit, prange
from pathlib import Path
import reel


def pose_at(tr, t):
    """Where a solid thing stands at a time: smooth between its marks."""
    k = min(len(tr) - 1, max(1, int(np.searchsorted(tr[:, 0], t))))
    a, b = tr[k - 1], tr[k]
    u = np.clip((t - a[0]) / max(b[0] - a[0], 1e-6), 0, 1)
    pa, pb = tr[max(k - 2, 0)], tr[min(k + 1, len(tr) - 1)]
    d0 = (b - pa) / max(b[0] - pa[0], 1e-6) * (b[0] - a[0])
    d1 = (pb - a) / max(pb[0] - a[0], 1e-6) * (b[0] - a[0])
    h = (2 * u**3 - 3 * u**2 + 1) * a + (u**3 - 2 * u**2 + u) * d0 + (-2 * u**3 + 3 * u**2) * b + (u**3 - u**2) * d1
    x, y, z = h[1:4]
    q = np.radians(h[4:7])
    c, s = np.cos(q), np.sin(q)
    Rz = np.array([[c[0], -s[0], 0], [s[0], c[0], 0], [0, 0, 1]])
    Ry = np.array([[c[1], 0, -s[1]], [0, 1, 0], [s[1], 0, c[1]]])
    Rx = np.array([[1, 0, 0], [0, c[2], -s[2]], [0, s[2], c[2]]])
    m = np.eye(4)
    m[:3, :3] = Rz @ Ry @ Rx
    m[:3, 3] = x, y, z
    return m


FPS = 24


@njit(cache=True, fastmath=True)
def raster(p, tri, u0, v0, res, out):
    """Nearest surface to the sun over a small sheet facing it. p holds (across, up, distance)."""
    n, m = out.shape
    for t in range(tri.shape[0]):
        a, b, c = tri[t]
        x0, y0, x1, y1, x2, y2 = (p[a, 0] - u0) / res, (p[a, 1] - v0) / res, (p[b, 0] - u0) / res, (p[b, 1] - v0) / res, (p[c, 0] - u0) / res, (p[c, 1] - v0) / res
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9:
            continue
        for j in range(max(0, int(np.ceil(min(y0, y1, y2) - 0.3))), min(n - 1, int(np.floor(max(y0, y1, y2) + 0.3))) + 1):
            for i in range(max(0, int(np.ceil(min(x0, x1, x2) - 0.3))), min(m - 1, int(np.floor(max(x0, x1, x2) + 0.3))) + 1):
                w1 = ((i - x0) * (y2 - y0) - (x2 - x0) * (j - y0)) / ar
                w2 = ((x1 - x0) * (j - y0) - (i - x0) * (y1 - y0)) / ar
                w0 = 1 - w1 - w2
                if w0 < -0.15 or w1 < -0.15 or w2 < -0.15:
                    continue
                d = w0 * p[a, 2] + w1 * p[b, 2] + w2 * p[c, 2]
                if d < out[j, i]:
                    out[j, i] = d


@njit(cache=True, fastmath=True)
def lit(x, y, z, M, town, span):
    """How much of the sun reaches a point past the town itself."""
    a = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z + M[0, 3]
    b = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z + M[1, 3]
    d = -(M[2, 0] * x + M[2, 1] * y + M[2, 2] * z + M[2, 3])
    n = town.shape[0]
    u, v = (a / span + 0.5) * n - 0.5, (0.5 - b / span) * n - 0.5
    s = 0.0
    if u < 2 or v < 2 or u > n - 3 or v > n - 3:
        return 1.0
    i, j = int(u), int(v)
    fu, fv = u - i, v - j
    for dj in range(-1, 3):
        for di in range(-1, 3):
            w = max(0.0, 1 - abs(di - fu) / 2) * max(0.0, 1 - abs(dj - fv) / 2)
            s += w * (1.0 if d < town[j + dj, i + di] + 0.07 else 0.0) / 4
    return min(1.0, s)


@njit(cache=True, fastmath=True)
def shaded(a, b, d, fig, u0, v0, res):
    """How much of the sun the figures take away from a point, softer the farther they stand from it."""
    n, m = fig.shape
    u, v = (a - u0) / res, (b - v0) / res
    if u < 3 or v < 3 or u > m - 4 or v > n - 4:
        return 0.0
    # how far off is whatever stands in the way
    gap = 0.0
    got = 0
    for dj in range(-3, 4, 3):
        for di in range(-3, 4, 3):
            q = fig[min(n - 1, max(0, int(v + 0.5) + dj)), min(m - 1, max(0, int(u + 0.5) + di))]
            if q < d - 0.03:
                gap += d - q
                got += 1
    if got == 0:
        return 0.0
    r = min(8.0, 0.55 + gap / got * 0.0046 / res)
    s = 0.0
    w = 0.0
    for dj in range(-2, 3):
        for di in range(-2, 3):
            if di * di + dj * dj > 5:
                continue
            x, y = u + di * r * 0.45, v + dj * r * 0.45
            i, j = min(m - 2, max(0, int(x))), min(n - 2, max(0, int(y)))
            fx, fy = x - i, y - j
            g = (
                (1.0 if fig[j, i] < d - 0.03 else 0.0) * (1 - fx) * (1 - fy)
                + (1.0 if fig[j, i + 1] < d - 0.03 else 0.0) * fx * (1 - fy)
                + (1.0 if fig[j + 1, i] < d - 0.03 else 0.0) * (1 - fx) * fy
                + (1.0 if fig[j + 1, i + 1] < d - 0.03 else 0.0) * fx * fy
            )
            s += g
            w += 1
    return s / w


@njit(cache=True, fastmath=True, parallel=True)
def ground(out, z2, c, M, town, span, fig, u0, v0, res, balls, sun, way, sh, reach):
    """Put the figures' shadows and the darkness round their feet onto the town."""
    H, W = out.shape[:2]
    for y in prange(H):
        for x in range(W):
            d = (z2[2 * y, 2 * x] + z2[2 * y + 1, 2 * x] + z2[2 * y, 2 * x + 1] + z2[2 * y + 1, 2 * x + 1]) / 4
            if d > 900:
                continue
            p = reel.point(c, W, H, x, y, d)
            if p[0] < reach[0] or p[0] > reach[1] or p[1] < reach[2] or p[1] > reach[3]:
                continue
            # which way the surface faces, from its neighbours
            x1 = min(x + 1, W - 1)
            y1 = min(y + 1, H - 1)
            xa = x1 - 1
            ya = y1 - 1
            pa = reel.point(c, W, H, xa, y, float(z2[2 * y, 2 * xa]))
            pb = reel.point(c, W, H, x1, y, float(z2[2 * y, 2 * x1]))
            pc = reel.point(c, W, H, x, ya, float(z2[2 * ya, 2 * x]))
            pd = reel.point(c, W, H, x, y1, float(z2[2 * y1, 2 * x]))
            ex, ey, ez = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
            fx, fy, fz = pc[0] - pd[0], pc[1] - pd[1], pc[2] - pd[2]
            nx, ny, nz = ey * fz - ez * fy, ez * fx - ex * fz, ex * fy - ey * fx
            L = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
            nx, ny, nz = nx / L, ny / L, nz / L
            if nz > 0.55:
                nx, ny, nz = 0.0, 0.0, 1.0
            occ = 0.0
            for k in range(balls.shape[0]):
                a, b, e = balls[k, 0] - p[0], balls[k, 1] - p[1], balls[k, 2] - p[2]
                q = a * a + b * b + e * e
                r = balls[k, 3]
                if q > 9:
                    continue
                q = max(q, r * r * 1.02)
                h = (a * nx + b * ny + e * nz) / np.sqrt(q)
                if h > 0:
                    occ += h * r * r / q
            occ = min(0.85, occ)
            a = M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2] * p[2] + M[0, 3]
            b = M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2] * p[2] + M[1, 3]
            e = -(M[2, 0] * p[0] + M[2, 1] * p[1] + M[2, 2] * p[2] + M[2, 3])
            s = shaded(a, b, e, fig, u0, v0, res) if sun[0] > 0 else 0.0
            if occ < 0.004 and s < 0.004:
                continue
            face = max(0.0, nx * way[0] + ny * way[1] + nz * way[2])
            l = lit(p[0] + nx * 0.02, p[1] + ny * 0.02, p[2] + nz * 0.02, M, town, span) if face > 0 and sun[0] > 0 else 0.0
            for k in range(3):
                e0 = max(1e-4, sh[k, 0] + sh[k, 1] * nx + sh[k, 2] * ny + sh[k, 3] * nz)
                e1 = sun[k] * face * l
                out[y, x, k] *= (e0 * (1 - occ) + e1 * (1 - s)) / (e0 + e1)


@njit(cache=True, fastmath=True, parallel=True)
def lay(out, z2, c, M, town, span, sky, sun, alpha, z, x0, y0, fill, warm):
    """Put the figures in, hidden by whatever stands nearer and shaded by the town."""
    H, W = out.shape[:2]
    h, w = alpha.shape
    for j in prange(h):
        y = j + y0
        if y >= H:
            continue
        for i in range(w):
            x = i + x0
            a = alpha[j, i]
            if a <= 0.002 or x >= W:
                continue
            d = z[j, i]
            if d > 5000 or d <= 0:  # a thread of an edge with no distance of its own: take the nearest
                d = 1e9
                for q in range(max(0, j - 2), min(h, j + 3)):
                    for r in range(max(0, i - 2), min(w, i + 3)):
                        d = min(d, z[q, r]) if z[q, r] > 0 else d
                if d > 5000:
                    continue
            see = 0.0
            for q in range(2):
                for r in range(2):
                    see += 0.25 if z2[2 * y + q, 2 * x + r] > d - 0.06 else 0.0
            if see == 0:
                continue
            p = reel.point(c, W, H, x, y, d)
            l = lit(p[0], p[1], p[2], M, town, span)
            for k in range(3):
                out[y, x, k] = out[y, x, k] * (1 - a * see) + see * (sky[j, i, k] * fill[k] + sun[j, i, k] * l * warm[k])


@njit(cache=True, fastmath=True)
def mirrored(diff, c, W, H, z, alpha, x0, y0, g):
    """What the figures changed in the picture, turned over about a polished floor at height g."""
    h, w = alpha.shape
    out = np.zeros((H, W, 3), np.float32)
    n = np.zeros((H, W), np.float32)
    for j in range(h):
        for i in range(w):
            x, y, d = i + x0, j + y0, z[j, i]
            if alpha[j, i] < 0.02 or d <= 0 or d > 5000 or x >= W or y >= H:
                continue
            p = reel.point(c, W, H, x, y, d)
            u, v, e = reel.pixel(c, W, H, p[0], p[1], 2 * g - p[2])
            a, b = int(u + 0.5), int(v + 0.5)
            if e <= 0 or a < 0 or b < 0 or a >= W or b >= H:
                continue
            for k in range(3):
                out[b, a, k] += diff[y, x, k]
            n[b, a] += 1
    for y in range(H):
        for x in range(W):
            if n[y, x] > 1:
                for k in range(3):
                    out[y, x, k] /= n[y, x]
    return out


@njit(cache=True, fastmath=True, parallel=True)
def polish(out, z2, c, turned, cover, g, k0):
    """Lay the turned picture on the floor, strongest where it is seen at a low angle."""
    H, W = out.shape[:2]
    for y in prange(H):
        for x in range(W):
            if abs(turned[y, x, 0]) + abs(turned[y, x, 1]) + abs(turned[y, x, 2]) < 1e-6:
                continue
            d = z2[2 * y, 2 * x]
            p = reel.point(c, W, H, x, y, d)
            if abs(p[2] - g) > 0.05 + 0.004 * d:
                continue
            a, b, e = p[0] - c[9], p[1] - c[10], p[2] - c[11]
            q = abs(e) / np.sqrt(a * a + b * b + e * e)
            f = (0.04 + 0.96 * (1 - q) ** 5) * k0 * (1 - cover[y, x])
            for k in range(3):
                out[y, x, k] = max(0.0, out[y, x, k] + f * turned[y, x, k])


def harmonics(ball):
    """The light arriving on a surface as a level plus a slope each way, from the picture round the horizon."""
    h, w = ball.shape[:2]
    la = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    lo = -((np.arange(w) + 0.5) / w * 2 * np.pi - np.pi)
    om = np.cos(la)[:, None] * (np.pi / h) * (2 * np.pi / w)
    d = np.stack([np.cos(la)[:, None] * np.cos(lo)[None], np.cos(la)[:, None] * np.sin(lo)[None], np.repeat(np.sin(la)[:, None], w, 1)], 2)
    # irradiance on the six faces of a box, then a plane through them
    g = lambda n: (ball * (np.maximum(d @ np.array(n, float), 0) * om)[..., None]).sum((0, 1))
    f = [g(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    return np.stack([sum(f) / 6, (f[0] - f[1]) / 2, (f[2] - f[3]) / 2, (f[4] - f[5]) / 2], 1)


class Stage:
    """Everything one shot needs to take figures in."""

    def __init__(self, name):
        self.name = name
        self.note = scene(name)
        pr = self.note.get("probe", name)
        d = np.load(OUT / "probes" / (pr + ".ball.npz"))
        b = d["rgb"].astype(np.float64).copy()
        sky = d["z"] > 30000
        g = b @ np.array([0.2126, 0.7152, 0.0722])
        strong, bright, *air = d["seen"] if "seen" in d else (0.72, 1.70)      # what light.seen() did to the sky for the camera's sake is undone
        if len(air):
            b[sky] = np.maximum(b[sky] - np.array(air), 0)
            g = b @ np.array([0.2126, 0.7152, 0.0722])
        b[sky] = (np.maximum(g[..., None] + (b - g[..., None]) * (0.68 / strong), 0) / bright)[sky]
        self.sh = harmonics(b)
        self.way = np.array(d["sun_way"], float)
        self.sun = np.array(d["sun_light"], float)
        f = OUT / "probes" / (pr + ".sun.npz")
        if f.exists():
            e = np.load(f)
            self.M = np.linalg.inv(e["way"]).astype(float)
            self.town, self.span = e["z"], float(e["span"])
        else:
            self.M, self.town, self.span, self.sun = np.eye(4), np.full((8, 8), 1e9, np.float32), 1.0, self.sun * 0
        self.cast = []
        for c in self.note["cast"]:
            if "prop" in c:
                q = np.load(OUT / "alive" / (c["name"] + ".npz"))
                self.cast.append(
                    dict(
                        rigid=q["p"].astype(np.float64),
                        tri=q["tri"].astype(np.int64),
                        tr=np.array([list(map(float, k)) + [0] * (7 - len(k)) for k in c["track"]]),
                        off=c.get("offset", 0),
                        at={},
                        air=c.get("air", False),
                    )
                )
                continue
            q = np.load(OUT / "alive" / (c["clip"] + ".npz"))
            n = len(json.loads(str(q["parts"])))
            tri, pts, b0 = [], [], 0
            sh = np.array(c.get("shift", [0, 0, 0]), np.float32)
            for k in range(n):
                p, s, v = q[f"p{k}"], q[f"s{k}"], q[f"v{k}"].astype(np.int64)
                st = np.cumsum(s) - s
                for e in range(1, s.max() - 1):
                    ok = s > e + 1
                    tri.append(np.stack([v[st[ok]], v[st[ok] + e], v[st[ok] + e + 1]], 1) + b0)
                pts.append(p)
                b0 += p.shape[1]
            self.cast.append(
                dict(
                    p=np.concatenate(pts, 1) + sh,
                    tri=np.concatenate(tri),
                    at={k: q["at_" + k] + sh for k in ("root", "head", "foot.L", "foot.R") if "at_" + k in q},
                    off=c.get("offset", 0),
                    n=int(q["n"]),
                    air=c.get("air", False),
                )
            )

    def frame(self, out, z2, c, f):
        H, W = out.shape[:2]
        A = np.linalg.inv(self.M)[:3, :3]
        sheets, balls, reach = [], [], [1e9, -1e9, 1e9, -1e9]
        for a in self.cast:
            if "rigid" in a:
                m = pose_at(a["tr"], (f - a["off"]) / FPS)
                p = a["rigid"] @ m[:3, :3].T + m[:3, 3]
                i = 0
            else:
                i = max(0, min(a["n"] - 1, f - a["off"]))
                p = a["p"][i].astype(np.float64)
            q = np.stack([p @ self.M[0, :3] + self.M[0, 3], p @ self.M[1, :3] + self.M[1, 3], -(p @ self.M[2, :3] + self.M[2, 3])], 1)
            sheets.append((q, a["tri"]))
            lo, hi = p.min(0), p.max(0)
            tall = (hi[2] - lo[2] + 1.0) / max(self.way[2], 0.08) if self.sun[0] > 0 else 1.0
            for x, y in ((lo[0], lo[1]), (hi[0], hi[1])):
                reach = [
                    min(reach[0], x - 1.6, x - self.way[0] * tall),
                    max(reach[1], x + 1.6, x - self.way[0] * tall),
                    min(reach[2], y - 1.6, y - self.way[1] * tall),
                    max(reach[3], y + 1.6, y - self.way[1] * tall),
                ]
            if a["at"]:
                r, h = a["at"]["root"][i], a["at"]["head"][i]
                k = np.linalg.norm(h - r) / 0.68
                for foot in ("foot.L", "foot.R"):
                    t = a["at"][foot][i]
                    balls += [[*(t - [0, 0, 0.03]), 0.075 * k], [*(t * 0.6 + r * 0.4), 0.085 * k]]
                balls += [[*r, 0.17 * k], [*(r * 0.5 + h * 0.5), 0.19 * k], [*h, 0.12 * k]]
            else:
                if a.get("air"):
                    balls.append([*((lo + hi) / 2), 0.01])
                    continue
                # a car's belly darkens the road: a row of balls down its length
                e = p[p[:, 2] < lo[2] + 0.8 * (hi[2] - lo[2])]
                g = np.linspace(0, 1, 5)[1:-1]
                m = e.mean(0)
                ax = np.linalg.svd((e - m)[:: max(1, len(e) // 400)], full_matrices=False)[2][0]
                L = (e - m) @ ax
                for u in np.linspace(L.min() * 0.7, L.max() * 0.7, 4):
                    balls.append([*(m + ax * u), 0.42 * float(hi[2] - lo[2])])
        res = 0.012
        lo = np.min([q[:, :2].min(0) for q, _ in sheets], 0) - 0.1
        hi = np.max([q[:, :2].max(0) for q, _ in sheets], 0) + 0.1
        res = max(res, float(np.max(hi - lo)) / 5000)
        fig = np.full((int((hi[1] - lo[1]) / res) + 2, int((hi[0] - lo[0]) / res) + 2), 1e9, np.float32)
        for q, t in sheets:
            raster(q, t, lo[0], lo[1], res, fig)
        ground(out, z2, c, self.M, self.town, self.span, fig, lo[0], lo[1], res, np.array(balls, float), self.sun, self.way, self.sh, np.array(reach, float))
        g = OUT / "layers" / self.name / f"{f:04d}.npz"
        if g.exists():
            l = np.load(g)
            if l["box"][2] > 0:
                b, z = l["box"], l["z"]
                L = {k: l[k].astype(np.float32) for k in ("sky", "sun", "alpha")}
                if int(l["size"][0]) != W:
                    L, z, b = grow(L, z, b, W / int(l["size"][0]))
                before = out.copy() if self.note.get("gloss") else None
                lay(
                    out,
                    z2,
                    c,
                    self.M,
                    self.town,
                    self.span,
                    L["sky"],
                    L["sun"],
                    L["alpha"],
                    z,
                    int(b[0]),
                    int(b[1]),
                    np.array(self.note.get("fill_tint", [1, 1, 1]), float),
                    np.array(self.note.get("sun_tint", [1, 1, 1]), float),
                )
                if before is not None:  # a polished floor holds them upside down
                    from scipy.ndimage import gaussian_filter

                    g, k0 = self.note["gloss"]
                    t = mirrored(out - before, c, W, H, z.astype(np.float64), L["alpha"], int(b[0]), int(b[1]), float(g))
                    t = np.stack([gaussian_filter(t[..., q], (W / 480, W / 900)) for q in range(3)], 2)
                    cover = np.zeros((H, W), np.float32)
                    q = L["alpha"][: max(0, H - int(b[1])), : max(0, W - int(b[0]))]
                    cover[int(b[1]) : int(b[1]) + q.shape[0], int(b[0]) : int(b[0]) + q.shape[1]] = q
                    polish(out, z2, c, t.astype(np.float32), cover, float(g), float(k0))
        return out


def grow(L, z, b, k):
    """A layer rendered small, brought up to the frame's size."""
    from PIL import Image

    x0, y0, x1, y1 = [int(round(v * k)) for v in b]
    w, h = x1 - x0, y1 - y0
    up = lambda a, how: np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), how))
    o = {}
    for n, a in L.items():
        o[n] = np.stack([up(a[..., i], Image.BICUBIC) for i in range(3)], 2).clip(0) if a.ndim == 3 else up(a, Image.BICUBIC).clip(0, 1)
    return o, up(z, Image.NEAREST), [x0, y0, x1, y1]
