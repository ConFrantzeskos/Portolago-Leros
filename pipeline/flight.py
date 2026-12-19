"""Author a continuous roll-controlled trajectory in local metres. Python with NumPy."""

import json
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent
# Time, eye, centre of attention, horizontal 36mm lens, bank clockwise, exposure gain
keys = [
    # Street height: the entire tower and portico, from diagonal to full west.
    (0, -45.8, -21.1, 1.35, -14, -2, 10.85, 22.8, 0, 1.02),
    (4, -44.9, -13.5, 1.27, -13.9, -2.75, 10.5, 21.1, 0, 1.03),
    (8, -43.3, 0.4, 2.15, -13.9, -0.55, 10.15, 17.61, 0.92, 1.02),
    (11.3, -40.46, 15.33, 5.8, -15, 1.5, 7.60, 16.40, 1.5, 1),
    # Gain height above the north side. The whole block framed at the first bells.
    (15, -29.5, 32.48, 18.6, -8, 2.65, 5.37, 15.88, 2.3, 1),
    (19.4, -7.1, 36.23, 31.9, -4.52, 0.53, 6.12, 18.81, 1.2, 1),
    (22.45, 10.5, 32.4, 35.9, -3.6, 1.3, 4.93, 16.08, -1.37, 1),
    (26.5, 23.3, 14.6, 17.61, 6.57, 4.23, 4.73, 21.45, -3.2, 1.02),
    (29.4, 23.73, 1.5, 7.06, 13.6, -1.09, 3.22, 21.6, -1.75, 1.05),
    (32, 21.84, -10.02, 2.29, 14.41, -12.11, 2.6, 22, 3.16, 1.02),
    (34.56, 15.8, -18.85, 1.62, 7.91, -14.74, 3.17, 20, 3, 1.03),
    (37.5, 4.26, -20.72, 1.39, -10.36, -13.7, 5.9, 21.32, 0, 1.04),
    # See the tower from across the south street. Move into the parallel curved bands.
    (39.55, -6.53, -23.28, 1.44, -16.17, -11.75, 7.76, 17.9, -0.25, 1.03),
    (41.15, -10.69, -28.14, 1.41, -15.65, -10.74, 8.02, 15.88, -1, 1.02),
    (43.18, -12.35, -33.76, 1.21, -16.32, -10.88, 8.88, 19.42, 0.12, 1.01),
    (45.83, -11.64, -28.91, 1.37, -15.35, -10.98, 7.95, 16.38, -0.65, 1.01),
    (48.59, -8.89, -19.84, 1.88, -12.45, -12.45, 5.91, 24, -3.4, 1.02),
    (51.35, -9.1, -16.21, 2.82, -11.88, -12.74, 4.59, 30, -3.3, 1.08),
    (53.3, -10.76, -14.51, 2.94, -12.39, -13.16, 3.62, 24, 0, 1.17),
    (55.45, -13.32, -13.75, 2.5, -15.74, -13.94, 3.25, 19.9, 3.1, 1.29),
    (58.15, -17.35, -13.55, 1.66, -20.76, -14.35, 2.99, 21.4, 1, 1.36),
    (60.50, -20.76, -13.13, 1.46, -23.06, -12.12, 2.24, 19, -2, 1.3),
    # Out through the corner arch, turn back to see the bricks in raking light.
    (62.41, -23.56, -13.02, 1.7, -23.81, -10.16, 3.05, 18.9, -3, 1.26),
    (64.58, -26.65, -12.97, 2.63, -23.65, -10.89, 4.38, 21, -4, 1.16),
    (67, -30.54, -11.03, 1.76, -22.51, -9.63, 8.36, 15.03, -1, 1.07),
    (69.32, -28.39, -8.31, 1.44, -23.79, -7.41, 3.75, 19.45, 3.36, 1.12),
    (71.35, -23.99, -6.55, 1.7, -21.91, -4.6, 2.82, 18.52, 3.12, 1.28),
    (72.9, -22.51, -4.55, 1.72, -22.12, -1.42, 2.24, 20, 2.1, 1.24),
    (74.54, -22.21, -1.32, 1.56, -20.33, -0.03, 2.12, 20, 2.52, 1.24),
    (76.7, -20.04, 0.03, 1.86, -13.1, 0, 2.07, 21, 1, 1.4),
    (79.6, -15.43, 0.22, 2.08, -7.2, -0.38, 1.87, 23, -1, 1.51),
    # West gate. Curve right to the counter side of the south colonnade in plan.
    (81.4, -12.1, 0.09, 1.77, -5.46, -3.2, 1.98, 21, -2, 1.43),
    (83.3, -10.68, -1.89, 1.44, -8.27, -6.84, 1.98, 19, -4, 1.41),
    (86.6, -8.53, -7.36, 1.3, -4.61, -11.43, 1.08, 21, -2, 1.36),
    (89.4, -3.1, -10.27, 1.53, 2.11, -9.5, 1.72, 19, 1.8, 1.35),
    (91.6, 0.8, -10.51, 2.1, 5.89, -6.31, 3.76, 18, 3, 1.32),
    (94.8, 6.89, -8.43, 3.42, 5.39, -0.54, 5.53, 18, 3.5, 1.35),
    (97.6, 10.35, -2.75, 2.34, 4.64, 3.2, 3.85, 19, -1, 1.28),
    # Turn at east gate and cross the line of columns into the garden.
    (99, 9.11, 0.05, 1.77, 1.92, 2.09, 2.14, 20, -3, 1.24),
    (101, 6.22, 1.05, 1.3, -0.06, 1.55, 2.28, 19, -1, 1.2),
    (103.8, 4.1, 4.31, 1.3, -0.95, 0.13, 6.8, 16.85, 3, 1.19),
    (106.6, 0.11, 5.44, 1.93, -5.33, -2, 10.63, 16.1, 1, 1.18),
    (108.25, -2.26, 4.25, 2.74, -7.75, -1.63, 12.85, 16.3, -2, 1.17),
    (110.42, -3.83, 2.34, 4.55, -6.2, -4.67, 9.27, 17.93, -3, 1.11),
    # Lift into open light, looking along the curve and then across it.
    (112.95, -4.47, 1.02, 8.23, -4.95, -6.34, 8.15, 19, -4, 1.03),
    (115, -5.76, 2.29, 14.68, -3.41, -5.22, 6.45, 17.65, -2, 1),
    (117.5, -6.94, 4.93, 37.43, -4.13, -1.77, 4.22, 16.66, 1, 1),
    (120, -5.54, 6.24, 50.33, -4.59, -0.6, 5.47, 19.54, 0, 1),
]
fps = 30
a = np.array(keys)
t = a[:, 0]
n = fps * 120
x = np.arange(n) / fps


def smooth(y, r):
    k = round(r * fps * 4)
    h = np.exp(-0.5 * (np.arange(-k, k + 1) / (r * fps)) ** 2)
    return np.apply_along_axis(
        lambda a: np.convolve(np.pad(a, k, "edge"), h / h.sum(), "valid"), 0, y
    )


def interp(y):
    h = np.diff(t)
    M = np.eye(len(t))
    Y = y.reshape(len(t), -1)
    d = np.zeros_like(Y)
    for j in range(1, len(t) - 1):
        M[j, j - 1 : j + 2] = [h[j - 1], 2 * (h[j - 1] + h[j]), h[j]]
        d[j] = 6 * ((Y[j + 1] - Y[j]) / h[j] - (Y[j] - Y[j - 1]) / h[j - 1])
    z = np.linalg.solve(M, d)
    i = np.clip(np.searchsorted(t, x) - 1, 0, len(h) - 1)
    b = ((x - t[i]) / h[i])[:, None]
    a = 1 - b
    v = a * Y[i] + b * Y[i + 1] + h[i, None] ** 2 / 6 * ((a**3 - a) * z[i] + (b**3 - b) * z[i + 1])
    return v if y.ndim == 2 else v[:, 0]


# Quintic time blend into the drift. Integrate a smooth speed ramp,
# matching velocity and acceleration across the transition into cruising speed.
def ease(k, span):
    u = np.minimum(1.0, k / span)
    return np.where(k < span, span * (u**3 - 0.5 * u**4), k - 0.5 * span)


# Time lost at the start and end is recovered over their respective movements.
def lift(k, span, until):
    w = np.clip(k / until, 0, 1)
    return ease(k, span) + 0.5 * span * (w**3 * (10 - 15 * w + 6 * w * w))


x = np.where(x < 16, lift(x, 1.48, 16.0), 120 - lift(120 - x, 1.65, 8.1))
eye = smooth(interp(a[:, 1:4]), 0.21)
d = a[:, 4:7] - a[:, 1:4]
heading = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
pitch = np.arctan2(d[:, 2], np.linalg.norm(d[:, :2], axis=1))
yaw = smooth(interp(heading), 0.66)
pit = smooth(interp(pitch), 0.56)
bank = smooth(interp(np.radians(a[:, 8])), 0.44)
lens = smooth(interp(a[:, 7]), 0.55)
gain = smooth(interp(a[:, 9]), 0.65)


# Preserve the original court passage exactly, including its velocity and banking.
# Override the spline's distant boundary effects only in the interior. C2 joins.
def retain_court():
    global t, x, eye, lens, yaw, pit, bank, gain
    oldkeys = [
        # West elevation to the northwest corner. Descend to the north shopfronts.
        (0, -49, -10, 16.7, -7, -2.6, 7.1, 22.5, 0, 1),
        (3, -39.8, 3.1, 11.25, -15, 4.1, 5.25, 21, 2, 1),
        (6, -28, 18.55, 7.52, -16, 11.45, 4.25, 21.3, 3.5, 1.02),
        (8.5, -17.5, 22.63, 4.67, -11.8, 14, 3.9, 22, 1, 1.03),
        (11, -7.8, 21.2, 2.1, -3.6, 13.9, 2.75, 22, -2, 1.06),
        (13.5, 1.88, 20.87, 1.85, 3.8, 13.46, 2.45, 21, -3, 1.07),
        (16, 11.21, 19.33, 6.42, 8.1, 10.1, 4.73, 20, 2, 1),
        # Lift over the curved corner. Travelling along the outside of the concentric roof.
        (18.8, 17.5, 14.11, 12.85, 6.55, 4.14, 6.4, 22, 4, 1),
        (21.6, 21.72, 5.55, 9.26, 10.26, 1.1, 4.28, 20, 1, 1),
        (24, 23.11, -1.74, 3.52, 13.5, -1.49, 2.97, 21, -2, 1),
        (26.8, 21.41, -10.12, 1.82, 14.48, -11.95, 2.55, 20, -3, 1),
        (29.4, 18.8, -17.63, 1.51, 13.9, -14.48, 2.48, 20, 3, 1.05),
        (32, 11, -20.69, 2.17, 7.6, -14.5, 2.89, 21, 4, 1.03),
        (34.6, 2.3, -20.41, 5.44, -4.2, -13.4, 4.9, 22, 1, 1),
        # A single, passing glimpse of the balcony, then the original south loggia.
        (37.5, -7.6, -18.66, 10.3, -14.68, -10.34, 12.6, 23, 1, 1),
        (39.6, -13.31, -17.41, 12.29, -16.16, -10.66, 14.42, 22, 3, 1),
        (41.4, -15, -18.2, 10.49, -15.52, -11.18, 12.04, 23, 2.3, 1),
        (43.8, -13.03, -20.07, 6.47, -12.62, -11.41, 7.31, 24, 1, 1),
        (47.2, -8.30, -19.41, 1.62, -11.68, -11.67, 5.43, 26, -4, 1),
        (50, -8.85, -17.07, 1.92, -11.69, -12.57, 4.14, 26, -4, 1.04),
        (52.7, -10.98, -14.49, 2.37, -12.36, -12.77, 3.20, 21, 1, 1.16),
        (54.8, -12.32, -13.80, 2.75, -14.25, -13.42, 3.30, 20, 2, 1.24),
        (57.2, -14.55, -13.78, 2.66, -18.2, -14.40, 2.86, 20, 2.4, 1.29),
        (59.9, -17.75, -13.44, 1.75, -20.5, -14.26, 2.65, 21, 0, 1.32),
        (62.2, -20.41, -13.08, 1.47, -22.71, -12.84, 2.58, 21, -3, 1.28),
        (64.4, -21.6, -12.25, 2.06, -22.88, -10.15, 2.69, 20, -5, 1.25),
        (66.9, -22.04, -9.39, 2.64, -23.46, -7.67, 3.35, 21, -3, 1.27),
        (69.5, -22.48, -6.69, 2.24, -22.72, -4.51, 2.72, 19, 1, 1.29),
        (71.8, -22.7, -4.11, 1.8, -22.13, -0.81, 2.08, 21, 4, 1.18),
        (74.2, -22.52, -1.16, 1.53, -20.61, -0.04, 1.96, 20, 5, 1.22),
        (76.7, -20.04, 0.03, 1.86, -13.1, 0, 2.07, 21, 1, 1.4),
        (79.6, -15.43, 0.22, 2.08, -7.2, -0.38, 1.87, 23, -1, 1.51),
        # West gate. Curve right to the counter side of the south colonnade in plan.
        (81.4, -12.1, 0.09, 1.77, -5.46, -3.2, 1.98, 21, -2, 1.43),
        (83.3, -10.68, -1.89, 1.44, -8.27, -6.84, 1.98, 19, -4, 1.41),
        (86.6, -8.53, -7.36, 1.3, -4.61, -11.43, 1.08, 21, -2, 1.36),
        (89.4, -3.1, -10.27, 1.53, 2.11, -9.5, 1.72, 19, 1.8, 1.35),
        (91.6, 0.8, -10.51, 2.1, 5.89, -6.31, 3.76, 18, 3, 1.32),
        (94.8, 6.89, -8.43, 3.42, 5.39, -0.54, 5.53, 18, 3.5, 1.35),
        (97.6, 10.35, -2.75, 2.34, 4.64, 3.2, 3.85, 19, -1, 1.28),
        # Turn at east gate and cross the line of columns into the garden.
        (99, 9.11, 0.05, 1.77, 1.92, 2.09, 2.14, 20, -3, 1.24),
        (101, 6.22, 1.05, 1.3, -0.06, 1.55, 2.28, 19, -1, 1.2),
        (103.8, 4.1, 4.31, 1.3, -0.95, 0.13, 6.8, 16.85, 3, 1.19),
        (106.6, 0.11, 5.44, 1.93, -5.33, -2, 10.63, 16.1, 1, 1.18),
        (108.25, -2.26, 4.25, 2.74, -7.75, -1.63, 12.85, 16.3, -2, 1.17),
        (110.42, -3.83, 2.34, 4.55, -6.2, -4.67, 9.27, 17.93, -3, 1.11),
        # Lift into open light, looking along the curve and then across it.
        (112.95, -4.47, 1.02, 8.23, -4.95, -6.34, 8.15, 19, -4, 1.03),
        (115, -5.33, 1.34, 12.46, -3.05, -4.65, 6.5, 18, -2, 1),
        (117.5, -6.26, 3.02, 20.31, -2.11, -1.32, 5.27, 18.83, 1, 1),
        (120, -6.31, 4.53, 29.89, -0.43, -0.45, 4.93, 19, 0, 1),
    ]
    A = np.array(oldkeys)
    t = A[:, 0]
    secs = np.arange(n) / fps
    x = 120 - lift(120 - secs, 1.5, 11.0)

    def ramp(u):
        a = np.clip(u, 0, 1)
        return a**3 * (10 - 15 * a + 6 * a * a)

    mix = ramp((secs - 78) / 4) * ramp((113 - secs) / 4)
    D = A[:, 4:7] - A[:, 1:4]
    prev = smooth(interp(np.unwrap(np.arctan2(D[:, 1], D[:, 0]))), 0.66)
    prev += round((yaw[3000] - prev[3000]) / (2 * np.pi)) * 2 * np.pi
    eye += mix[:, None] * (smooth(interp(A[:, 1:4]), 0.21) - eye)
    lens += mix * (smooth(interp(A[:, 7]), 0.55) - lens)
    yaw += mix * (prev - yaw)
    pit += mix * (smooth(interp(np.arctan2(D[:, 2], np.linalg.norm(D[:, :2], axis=1))), 0.56) - pit)
    bank += mix * (smooth(interp(np.radians(A[:, 8])), 0.44) - bank)
    gain += mix * (smooth(interp(A[:, 9]), 0.65) - gain)


retain_court()
right = np.stack((np.sin(yaw), -np.cos(yaw), np.zeros(n)), axis=1)
front = np.stack((np.cos(yaw) * np.cos(pit), np.sin(yaw) * np.cos(pit), np.sin(pit)), axis=1)
up = np.cross(right, front)
c = np.cos(bank)[:, None]
s = np.sin(bank)[:, None]
R = np.stack((right * c - up * s, up * c + right * s, -front), axis=2)
# Camera to world rotation from azimuth, elevation and local roll
a0 = (yaw - np.pi / 2) / 2
b0 = (pit + np.pi / 2) / 2
c0 = -bank / 2
q = np.stack(
    [
        np.cos(b0) * np.cos(a0 + c0),
        np.sin(b0) * np.cos(a0 - c0),
        np.sin(b0) * np.sin(a0 - c0),
        np.cos(b0) * np.sin(a0 + c0),
    ],
    1,
)
assert np.max(abs(R[:, 2, 2] - (1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2)))) < 1e-7
q[1:] *= np.cumprod(np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1))[:, None]
records = [
    dict(eye=e.tolist(), quat=p.tolist(), lens=float(l), gain=float(g))
    for e, p, l, g in zip(eye, q, lens, gain)
]
(P / "path.json").write_text(json.dumps(records, separators=(",", ":")))
np.concatenate(
    [
        eye,
        lens[:, None],
        R[:, :, 0],
        gain[:, None],
        R[:, :, 1],
        np.zeros((n, 1)),
        front,
        np.zeros((n, 1)),
    ],
    axis=1,
).astype("f").tofile(P / "flight.bin")
vel = np.linalg.norm(np.diff(eye, axis=0), axis=1) * fps
angles = np.degrees(2 * np.arccos(np.clip(np.sum(q[:-1] * q[1:], axis=1), -1, 1))) * fps
acc = np.linalg.norm(np.diff(eye, n=2, axis=0), axis=1) * fps * fps
for name, values in [("speed m/s", vel), ("rotation deg/s", angles), ("acceleration", acc)]:
    print(name, np.round(np.percentile(values, [0, 50, 90, 100]), 2), np.argmax(values) / fps)
print("per 5s rotation maxima", np.round([max(angles[j : j + 150]) for j in range(0, n, 150)], 1))
