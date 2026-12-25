"""Bring the marsh to life: four layers of one still scene, each moved by the camera at its own distance and by the wind."""

import sys
from place import OUT  # first: it says where the others are
import numpy as np
from numba import njit, prange
from pathlib import Path

D = OUT / "marsh"
FAR = [2.6, 6.0, 12.0, 45.0]


@njit(cache=True, fastmath=True)
def hash1(i, s):
    v = np.sin(i * 127.1 + s * 311.7) * 43758.5453
    return v - np.floor(v)


@njit(cache=True, fastmath=True)
def smooth1(x, s):
    i = np.floor(x)
    f = x - i
    f = f * f * (3 - 2 * f)
    return hash1(i, s) * (1 - f) + hash1(i + 1, s) * f


@njit(cache=True, fastmath=True, parallel=True)
def lay(out, rgb, al, f0, f1, move, right, up, fwd, cz, t, dist, last, k):
    H, W = out.shape[:2]
    h, w = al.shape
    for y in prange(H):
        for x in range(W):
            a, b = (x + 0.5 - W / 2) / f1, -(y + 0.5 - H / 2) / f1
            dx, dy, dz = fwd[0] + a * right[0] + b * up[0], fwd[1] + a * right[1] + b * up[1], fwd[2] + a * right[2] + b * up[2]
            d = dist
            wet = False
            if last:
                if dz < -1e-4:
                    d = min(400.0, cz / -dz)
                    wet = True
                elif dz > 0.12:
                    d = 1e5
            X, Z, Y = cz * 0 + dx * d, cz + dz * d, dy * d
            q0, q1, q2 = move[0] + dx * d, move[1] + dy * d, move[2] + dz * d
            c = q0 * fwd[0] + q1 * fwd[1] + q2 * fwd[2]
            if c < 0.05:
                continue
            hgt = Z if not wet else min(2.6, -(dz * 11.0) + 0.2)
            dd = d if not wet else 11.0
            xx = dx * dd
            if hgt > 0 and d < 1e4:
                g = 0.55 + 0.45 * np.sin(t * 0.9 - xx * 0.35 + k * 1.7)
                r = smooth1(xx * 0.5 + k * 17, 1) * 2.6
                n = np.sin(t * 2.1 + r) * 0.55 + np.sin(t * 3.6 + 1.7 * r + hgt * 1.4) * 0.22 + 0.14 * np.sin(t * 5.1 + 1.5 * r + hgt * 3)
                s = 0.15 * n * g * (min(hgt, 3.2) / 2.6) ** 1.8 * (c / dd if wet else 1.0)
            else:
                s = 0.0
            u = (q0 * right[0] + q1 * right[1] + q2 * right[2] - s) / c * f0 + w / 2 - 0.5
            v = h / 2 - (q0 * up[0] + q1 * up[1] + q2 * up[2]) / c * f0 - 0.5
            if wet:  # small ripples running in with the wind
                p = min(1.0, 9 / d)
                wx, wy = dx * d, dy * d
                v += p * 1.7 * (np.sin(wy * 5.2 + wx * 1.1 - t * 2.4) + 0.6 * np.sin(wy * 9.7 - wx * 2.3 - t * 3.6 + 1.3)) * (0.4 + 0.6 * smooth1(wx * 0.5 + t * 0.2, 5))
                u += p * 0.9 * np.sin(wy * 6.1 - wx * 1.9 - t * 2.9)
            u = min(max(u, 0.0), w - 1.001)
            v = min(max(v, 0.0), h - 1.001)
            i, j = int(u), int(v)
            fx, fy = u - i, v - j
            w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
            A = 1.0 if last else al[j, i] * w00 + al[j, i + 1] * w01 + al[j + 1, i] * w10 + al[j + 1, i + 1] * w11
            for m in range(3):
                out[y, x, m] = out[y, x, m] * (1 - A) + rgb[j, i, m] * w00 + rgb[j, i + 1, m] * w01 + rgb[j + 1, i, m] * w10 + rgb[j + 1, i + 1, m] * w11


class Marsh:
    def __init__(self):
        self.s = [np.load(D / f"slice{k}.npz") for k in range(4)]
        self.rgb = [s["rgb"].astype(np.float32) for s in self.s]
        self.al = [s["alpha"].astype(np.float32) for s in self.s]
        s = self.s[0]
        f = s["to"] - s["cam"]
        f = f / np.linalg.norm(f)
        r = np.cross(f, [0, 0, 1.0])
        r /= np.linalg.norm(r)
        self.ax = (r, np.cross(r, f), f)
        self.cz = float(s["cam"][2])
        self.lens = float(s["lens"])
        self.wide = float(s["wide"])

    def frame(self, t, W=1920, H=1080, seconds=11.0):
        u = t / seconds
        e = u
        move = np.array([0.25 * e - 0.02, 0.85 * e - 0.05, 0.10 * e - 0.02])
        out = np.zeros((H, W, 3), np.float32)
        for k in (3, 2, 1, 0):
            a = self.al[k]
            f0 = self.lens / 36 * a.shape[1]
            lay(out, self.rgb[k], a, f0, self.lens * self.wide / 36 * W, move, *self.ax, self.cz + move[2], t, FAR[k], k == 3, k)
        return out
