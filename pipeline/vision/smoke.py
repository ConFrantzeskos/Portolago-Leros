"""The smoke of a cigarette left to burn: a thread that rises straight, then loses its footing and curls.

Many fine particles leave the lit end and are carried by still air that is never quite still. The flow is a sum of rolling waves
whose swirl has no sources, so the smoke folds and stretches but never gathers. reel.py lays it over the finished picture as light
scattered towards the lens. Its sharpness follows the lens: soft where the shot's focus is elsewhere.
"""

import numpy as np
from numba import njit

FPS, SUB = 24, 4            # each frame is four steps
LIFE = 5.0                  # seconds before a particle has thinned away
FINE = 7                    # threads side by side along the ember
THICK = 1.0e-4              # square metres that a second's smoke would hide; chosen by eye


def waves(seed, n=26):
    """Direction, pace, phase and strength of each rolling wave. Every one is crossed with its own direction, so the flow has no divergence."""
    r = np.random.default_rng(seed)
    k = r.normal(size=(n, 3))
    k /= np.linalg.norm(k, axis=1)[:, None]
    size = np.geomspace(0.42, 0.022, n)                 # metres from crest to crest
    k *= 2 * np.pi / size[:, None]
    a = np.cross(k, r.normal(size=(n, 3)))
    a /= np.linalg.norm(a, axis=1)[:, None]
    a *= (0.050 * (size / 0.42) ** 0.62)[:, None]       # metres a second; small rolls are weaker
    pace = r.uniform(0.35, 1.0, n) * 2 * np.pi * np.sqrt(0.42 / size) * 0.16
    return np.concatenate([k, a, pace[:, None], r.uniform(0, 2 * np.pi, (n, 1))], 1)


@njit(fastmath=True, cache=True)
def carry(p, age, w, t, dt, rise):
    for i in range(len(p)):
        x, y, z = p[i]
        # Near the ember the warm thread is steady. It lets go at about ten centimetres, sooner or later as the air moves.
        loose = age[i] / 0.62
        loose = 0.0 if loose < 0.25 else min(1.0, (loose - 0.25) * 0.8)
        loose *= loose
        u = v = q = 0.0
        for j in range(len(w)):
            s = np.sin(w[j, 0] * x + w[j, 1] * y + w[j, 2] * (z - rise * 0.55 * t) + w[j, 6] * t + w[j, 7])
            u += w[j, 3] * s
            v += w[j, 4] * s
            q += w[j, 5] * s
        up = rise * (0.62 + 0.38 * np.exp(-age[i] * 0.55))
        p[i, 0] = x + dt * (loose * u + 0.010 * (0.25 + loose))
        p[i, 1] = y + dt * (loose * v - 0.004 * loose)
        p[i, 2] = z + dt * (up + loose * q * 0.8)
        age[i] += dt


class Plume:
    """Steps forward from frame to frame. Frame 0 already has a full plume."""

    def __init__(self, tip, seed=8943, rate=260, rise=0.17):
        self.tip, self.w, self.rise, self.rate = np.array(tip, float), waves(seed), rise, rate
        self.r = np.random.default_rng(seed + 1)
        self.p, self.age, self.weight = np.zeros((0, 3)), np.zeros(0), np.zeros(0)
        self.t, self.frame = -LIFE, None
        for _ in range(round(LIFE * FPS * SUB)):
            self.step()
        self.frame = 0

    def step(self):
        dt = 1 / FPS / SUB
        n = max(1, round(self.rate * dt * 4))
        # The thread is a flat ribbon a millimetre or two wide, and breathes a little as the paper burns.
        line = np.repeat(np.linspace(-1, 1, FINE), n)
        q = self.tip + np.stack([line * 0.0011 + self.r.normal(0, 0.00012, n * FINE), line * 0.0005 + self.r.normal(0, 0.00012, n * FINE), self.r.uniform(0, self.rise * dt, n * FINE)], 1)
        breath = 0.75 + 0.25 * np.sin(self.t * 1.7) * np.sin(self.t * 0.61 + 1)
        self.p, self.age = np.concatenate([self.p, q]), np.concatenate([self.age, np.zeros(n * FINE)])
        self.weight = np.concatenate([self.weight, np.full(n * FINE, breath / (n * FINE * FPS * SUB))])
        carry(self.p, self.age, self.w, self.t, dt, self.rise)
        old = self.age < LIFE
        self.p, self.age, self.weight = self.p[old], self.age[old], self.weight[old]
        self.t += dt

    def at(self, frame):
        assert frame >= self.frame
        while self.frame < frame:
            for _ in range(SUB):
                self.step()
            self.frame += 1
        return self.p, self.age, self.weight


@njit(cache=True)
def drop(x, y, v, out):
    h, w = out.shape
    for i in range(len(x)):
        a, b = int(np.floor(x[i])), int(np.floor(y[i]))
        if 0 <= a < w - 1 and 0 <= b < h - 1:
            fx, fy = x[i] - a, y[i] - b
            out[b, a] += v[i] * (1 - fx) * (1 - fy)
            out[b, a + 1] += v[i] * fx * (1 - fy)
            out[b + 1, a] += v[i] * (1 - fx) * fy
            out[b + 1, a + 1] += v[i] * fx * fy


@njit(fastmath=True, cache=True)
def _across(a, k, out):
    h, w, n = a.shape[0], a.shape[1], len(k) // 2
    for y in range(h):
        for x in range(w):
            v = a[y, x]
            if v != 0.0:
                for i in range(max(-n, -x), min(n, w - 1 - x) + 1):
                    out[y, x + i] += v * k[i + n]


def blur(a, s):
    if s < 0.3:
        return a
    n = int(np.ceil(3 * s))
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    b = np.zeros_like(a)
    _across(a, k, b)
    c = np.zeros(a.shape[::-1])
    _across(np.ascontiguousarray(b.T), k, c)
    return c.T


def cloud(plume, frame, c, w, h, focus=None):
    """How much smoke lies along each line of sight, for a camera row as in reel.py."""
    p, age, weight = plume.at(frame)
    d = p - c[9:12]
    x, y, z = d @ c[0:3], d @ c[3:6], -(d @ c[6:9])
    f = c[12] * w
    px, py = w / 2 + f * x / z, h / 2 - f * y / z + c[13] * w
    out = np.zeros((h, w))
    # The circle that a point out of focus makes, and the slow spreading of the smoke itself, both in dots.
    lens = 0.0
    if focus:
        stop, sharp = focus
        far = np.median(z)
        lens = (c[12] * 0.036) ** 2 / stop * abs(sharp - far) / (far * sharp) / 0.036 * w * 0.33
    edges = np.array([0, 0.25, 0.6, 1.1, 1.8, 2.8, LIFE + 1])
    for a, b in zip(edges, edges[1:]):
        pick = (age >= a) & (age < b) & (z > 0.05)
        if not pick.any():
            continue
        layer = np.zeros((h, w))
        fade = np.clip((LIFE - age[pick]) / (LIFE * 0.55), 0, 1) ** 1.5
        drop(px[pick], py[pick], weight[pick] * fade * (f / z[pick]) ** 2, layer)
        spread = 0.0006 * np.sqrt(1 + 7 * (a + b) / 2) * f / np.median(z[pick])
        out += blur(layer, float(np.hypot(spread, lens)))
    return out * THICK


def lay(picture, plume, frame, c, shot):
    """The picture with the smoke in front of it. The lamp above lights it, and it dims what is behind."""
    h, w = picture.shape[:2]
    d = cloud(plume, frame, c, w, h, shot.get("focus"))[..., None].astype(np.float32)
    return picture * np.exp(-0.3 * d) + 0.75 * (1 - np.exp(-d)) * np.array([1.0, 0.76, 0.52], np.float32)
