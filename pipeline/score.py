"""Arc of Light | an original 120-second score for the Lakki market film.
Run with Python 3 and NumPy 2.x. No samples, sound fonts or MIDI files.
Renders to score.wav next to this file. Stereo PCM, 48 kHz, 24 bit.
"""

import wave
from math import pi, sqrt
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent
rng = np.random.default_rng(143227)
u = rng.uniform
fs = 48000
duration = 120
N = fs * duration
T = 2 * pi


def field():
    return np.zeros((2, N), dtype="f")


dry = field()
wet = field()


def tick(n):
    return np.arange(n, dtype="f") / fs


def scale(n):
    if type(n) == int:
        return n
    return (
        (int(n[-1]) + 1) * 12
        + {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[n[0]]
        + n.count("#")
        - n.count("b")
    )


def freq(n):
    return 440 * 2 ** ((scale(n) - 69) / 12)


def place(t, y, pan, room=1.0):
    i = round(t * fs)
    j = min(N, i + len(y))
    if j <= 0 or i >= N:
        return
    clip = y[max(0, -i) : j - i]
    for k, p in enumerate([-pan, pan]):
        dry[k, max(i, 0) : j] += sqrt(0.5 + 0.5 * p) * clip
        wet[k, max(i, 0) : j] += sqrt(0.5 + 0.5 * p) * room * clip


def ramp(x):
    v = x.clip(0, 1)
    return v * v * (3.0 - 2.0 * v)


def flutter(t, pace):
    bank = rng.normal(size=int(t[-1] * pace) + 2).astype("f")
    return np.interp(t * pace, np.arange(len(bank)), bank).astype("f")


def struck(when, n, vol, hold=1.7, voice="felt", pan=None):
    # Slightly stretched, multiply strung hammers. Dampers follow the phrase.
    if n == "-":
        return
    nn = scale(n)
    f = freq(nn) * u(0.99925, 1.00072)
    harp = voice == "harp"
    bell = voice == "bell"
    sustain = (220 / f) ** 0.37
    if bell:
        hold = 3.85
    length = hold + (0.55 if harp else 0.88)
    t = tick(round(length * fs))
    phase = t * f * T
    e = np.zeros_like(t)
    p = u(0.135, 0.185) if not harp else u(0.225, 0.34)
    attack = 0.005 if harp else (0.026 if bell else 0.015)
    dev = (0.000065 + 0.000044 * (f / 500) ** 1.5) * u(0.8, 1.1)
    rings = [1.0, 1.0031, 2.005, 2.43, 3.95, 5.18, 6.38, 8.82] if bell else list(range(1, 15))
    for k, h in enumerate(rings):
        if f * h > 12000:
            break
        if bell:
            gain = [0.62, 0.38, 0.215, 0.058, 0.121, 0.027, 0.009, 0.004][k]
            rate = 0.63 + h * 0.315
        else:
            gain = np.sin(pi * p * h) / np.sin(pi * p) * h ** (-1.646 if harp else -2.06)
            gain *= u(0.82, 1.04) * np.exp(-((f * (h - 1) / 4550) ** 1.5))
            rate = (1.39 if harp else 0.80) / sustain + (h - 1) ** 1.2 * (0.52 if harp else 0.60)
        theta = phase * (h * (1 + dev * h * h) ** 0.5)
        offset = u(-0.28, 0.28) if not bell else u(0, 6.28)
        vibration = np.sin(theta + offset)
        if not harp and not bell and k < 6:
            beat = u(0.22, 0.55) * h * (f / 350) ** 0.55
            vibration = (
                0.52 * vibration
                + 0.31 * np.sin(theta + offset + beat * T * t + 0.18)
                + 0.17 * np.sin(theta + offset - beat * T * t * 0.79 - 0.087)
            )
        e += gain * np.exp(-rate * t) * vibration
    # Hammer contact and spruce resonance.
    if not bell:
        ti = t[:7200]
        stiff = rng.standard_normal(len(ti), dtype="f")
        click = 0.20 * np.cumsum(stiff, dtype="f")
        click[50:] -= click[:-50].copy()
        grain = 0.031 * click
        for reson in (148, 192, 237, 409, 552, 620, 718, 882):
            grain += u(0.019, 0.041) * np.sin(T * reson * ti + u(0, T))
        e[: len(ti)] += grain * np.exp(-ti * 42)
    if pan is None:
        pan = np.clip((nn - 59) * 0.011 + u(-0.072, 0.072) - (0.26 if harp else 0), -0.63, 0.62)
    e *= ramp(t / attack) * ramp((length - t) / (length - hold)) * vol * u(0.92, 1.04)
    place(when, e, pan, 1.35 if bell else (1.04 if harp else 0.86))


def bows(when, n, end, vol, seat):
    # Three separate bows per line, varied starts, breath, bow pressure and pitch.
    f = freq(n)
    for player in range(3):
        delay = u(-0.09, 0.10)
        sec = end - when + u(0.39, 0.89)
        t = tick(round(fs * sec))
        pitch = f * 2 ** (([-5.5, 0.4, 5.4][player] + u(-2.0, 2.0)) / 1200)
        vm = ramp((t - 0.12) / 0.5) * ramp((sec - t) / 0.68)
        vibr = vm * np.sin(T * t * u(4.29, 5.65) + flutter(t, 3.1) * 0.29) * u(0.000083, 0.000175)
        drift = flutter(t, 2.48) * 0.000116
        phase = T * pitch * (t + vibr + drift)
        y = np.zeros_like(t)
        power = u(1.245, 1.43)
        for h in range(1, 10):
            if h * f > 4900:
                break
            gain = h ** (-power) * np.exp(-(((h - 1) * f / 2450) ** 1.45))
            gain *= u(0.67, 1.22) * (1 + 0.35 * np.exp(-(((h * f - 530) / 124) ** 2)))
            y += gain * np.sin(h * phase + u(0, T))
        grain = rng.standard_normal(len(t), dtype="f")
        grain = np.cumsum(grain, dtype="f")
        grain[46:] -= grain[:-46].copy()
        y += 0.0016 * grain
        bow = ramp(t / u(0.49, 1.06)) * ramp((sec - t) / u(0.69, 1.32))
        bow *= (
            1
            + 0.042 * flutter(t, 5)
            + 0.053 * flutter(t, 1.24)
            + 0.14 * np.sin(2 * pi * t / sec - 0.9)
        )
        y *= bow * vol * 0.47
        place(when + delay, y, seat + [-0.42, 0.01, 0.43][player], 1.20)


# Each bar occupies about 2.4 seconds. The phrase lengths drift with the camera.
# Bass, first open 5th, third, pivot, two upper extensions, air.
harmony = [
    # Rise and first clock
    "D2 A2 F3 A3 D4 E4 A4",
    "D2 A2 F3 C4 E4 A4 C5",
    "C2 G2 E3 G3 D4 E4 G4",
    "G2 D3 A3 B3 D4 G4 A4",
    "Bb2 F3 A3 C4 D4 F4 A4",
    "F2 C3 A3 C4 F4 G4 A4",
    "C2 G2 G3 D4 E4 G4 C5",
    "A2 E3 G3 C4 E4 A4 B4",
    "D2 A2 F3 A3 C4 E4 A4",
    "D2 A2 E3 A3 D4 E4 A4",
    # High balcony and turn, second dial
    "Bb2 F3 D4 F4 A4 C5 D5",
    "G2 D3 A3 B3 D4 F4 A4",
    "A2 E3 G3 A3 C4 E4 A4",
    "D2 A2 F3 A3 D4 E4 A4",
    "C2 G2 E3 G3 C4 E4 G4",
    "Bb2 F3 A3 C4 D4 F4 C5",
    "G2 D3 G3 Bb3 D4 G4 A4",
    "A2 E3 G3 A3 D4 E4 G4",
    # Descent and colonnade
    "D2 A2 F3 A3 E4 A4 C5",
    "C2 G2 E3 A3 D4 E4 G4",
    "Bb2 F3 D3 A3 D4 F4 A4",
    "A2 E3 G3 C4 E4 G4 C5",
    "G2 D3 Bb3 D4 F4 G4 A4",
    "D2 A2 F3 A3 D4 F4 A4",
    "E2 B2 G3 B3 D4 F4 B4",
    "A2 E3 G3 B3 C#4 E4 A4",
    "D2 A2 F3 C4 E4 F4 A4",
    "A2 E3 G3 C4 E4 G4 C5",
    "G2 D3 A3 B3 D4 E4 G4",
    "G2 D3 G3 C4 D4 G4 A4",
    # Shade into sun, courtyard
    "C2 G2 E3 G3 D4 E4 B4",
    "C2 G2 G3 C4 E4 G4 C5",
    "F2 C3 A3 C4 E4 G4 A4",
    "F2 C3 G3 A3 C4 E4 A4",
    "G2 D3 A3 B3 D4 G4 A4",
    "A2 E3 G3 C4 E4 G4 B4",
    "Bb2 F3 A3 C4 D4 F4 A4",
    "C2 G2 E3 G3 C4 E4 G4",
    "D2 A2 F3 C4 E4 F4 A4",
    "F2 C3 A3 C4 F4 G4 A4",
    "G2 D3 A3 B3 D4 E4 A4",
    "A2 E3 G3 A3 C4 E4 G4",
    # Climbing through the oculus
    "Bb2 F3 D4 F4 A4 C5 D5",
    "C2 G2 E3 G3 C4 E4 G4",
    "F2 C3 A3 C4 F4 G4 A4",
    "G2 D3 G3 B3 D4 G4 B4",
    "A2 E3 G3 A3 D4 E4 A4",
    "D2 A2 F3 A3 D4 E4 A4",
    "D2 A2 E3 A3 D4 F4 A4",
    "D2 A2 E3 A3 D4 F4 A4",
]


def at(i):
    x = i * 2.4
    return x + 0.089 * np.sin(x * 0.386) + 0.061 * np.sin(x * 0.77) + 0.185


# Theme, one line of felt piano supported by a few high plucked responses.
# Accompaniment rubato leaves the motifs exposed as we move past the two clocks.
theme = [
    (0, 0.32, "A4", 1.13),
    (0, 2.8, "D5", 0.92),
    (0, 4, "E5", 0.79),
    (1, 0.18, "C5", 0.92),
    (1, 4.82, "A4", 0.67),
    (2, 0, "G4", 1),
    (2, 1.1, "E4", 0.74),
    (2, 3.22, "G4", 0.87),
    (3, 0.17, "B4", 0.89),
    (3, 2.89, "A4", 0.83),
    (4, 0.04, "F4", 0.86),
    (4, 4.04, "D4", 0.76),
    (5, 0, "E4", 0.73),
    (5, 1, "F4", 0.79),
    (5, 3.13, "C5", 0.92),
    (6, 0.08, "D5", 0.98),
    (6, 4.1, "C5", 0.83),
    (7, 0.28, "A4", 0.99),
    (7, 4.15, "G4", 0.71),
    (8, 0.12, "E4", 0.82),
    (8, 1.72, "F4", 0.81),
    (8, 3, "A4", 0.94),
    (9, 0.23, "D5", 0.84),
    (9, 3.01, "E5", 0.71),
    (10, 0.09, "C5", 0.88),
    (10, 1.95, "A4", 0.70),
    (10, 4.85, "F4", 0.63),
    (11, 0.28, "G4", 0.82),
    (11, 3.03, "B4", 0.75),
    (12, 0.13, "C5", 1.0),
    (12, 4.07, "E5", 0.64),
    (13, 0.10, "D5", 0.95),
    (13, 1.77, "A4", 0.74),
    (13, 3.16, "F4", 0.78),
    (14, 0.31, "E4", 0.87),
    (14, 3.37, "G4", 0.65),
    (15, 0.24, "D4", 0.81),
    (16, 0.07, "G4", 0.87),
    (16, 4.26, "F4", 0.65),
    (17, 0.28, "E4", 0.78),
    (17, 2.18, "D4", 0.72),
    (17, 3.39, "A3", 0.79),
    (18, 0.34, "A4", 0.75),
    (18, 3.18, "D5", 0.88),
    (19, 0.04, "C5", 0.74),
    (19, 3.08, "G4", 0.67),
    (20, 0.13, "F4", 0.89),
    (20, 3.07, "A4", 0.64),
    (21, 0.31, "E4", 0.81),
    (21, 5, "G4", 0.70),
    (22, 0.18, "D4", 0.77),
    (23, 0.21, "F4", 0.81),
    (23, 1.87, "D4", 0.75),
    (23, 4, "A3", 0.66),
    (24, 0.25, "B3", 0.87),
    (24, 4.09, "D4", 0.77),
    (25, 0.18, "E4", 0.79),
    (25, 3.5, "C#4", 0.68),
    (26, 0.01, "D4", 0.92),
    (26, 3.05, "A4", 0.79),
    (26, 4.57, "E4", 0.66),
    (27, 0.22, "G4", 0.78),
    (28, 0.08, "B4", 0.92),
    (28, 2.07, "A4", 0.76),
    (28, 3.92, "G4", 0.74),
    (29, 0.42, "D4", 0.66),
    (30, 0.22, "E4", 0.76),
    (31, 0.37, "C4", 0.69),
    (31, 3.03, "G4", 0.73),
    (31, 4.95, "B4", 0.58),
    (32, 0.05, "C5", 0.93),
    (32, 2.9, "A4", 0.78),
    (32, 4.12, "G4", 0.68),
    (33, 0, "E4", 0.86),
    (33, 3.06, "A4", 0.92),
    (33, 4.98, "C5", 0.77),
    (34, 0.11, "D5", 0.96),
    (34, 3.1, "B4", 0.83),
    (35, 0.15, "C5", 0.98),
    (35, 2.2, "E5", 0.75),
    (35, 3.7, "G5", 0.70),
    (36, 0.04, "F5", 0.93),
    (36, 3.27, "D5", 0.84),
    (37, 0.14, "C5", 0.88),
    (37, 1.97, "G4", 0.79),
    (37, 3.07, "E4", 0.66),
    (38, 0.09, "F4", 0.82),
    (38, 2.97, "A4", 0.75),
    (38, 4.12, "C5", 0.71),
    (39, 0.04, "G4", 0.95),
    (39, 2.96, "A4", 0.84),
    (40, 0.24, "B4", 0.92),
    (40, 3.13, "D5", 0.76),
    (40, 4.14, "E5", 0.69),
    (41, 0.06, "C5", 0.91),
    (41, 4.93, "A4", 0.77),
    (42, 0.1, "D5", 1.06),
    (42, 2.26, "F5", 0.83),
    (42, 3.1, "E5", 0.73),
    (43, 0.11, "G5", 0.96),
    (43, 3.04, "E5", 0.82),
    (43, 4.77, "D5", 0.73),
    (44, 0.12, "C5", 0.93),
    (44, 3.3, "A4", 0.89),
    (45, 0.08, "B4", 0.92),
    (45, 2.13, "A4", 0.72),
    (45, 3.32, "G4", 0.69),
    (46, 0.11, "E4", 0.92),
    (46, 2.39, "D4", 0.73),
    (46, 4.85, "A3", 0.71),
    (47, 0.23, "F4", 0.91),
    (47, 2.17, "A4", 0.69),
    (47, 3.29, "D5", 0.81),
    (48, 0.23, "A4", 0.62),
    (48, 1.75, "E4", 0.56),
    (48, 3.15, "D4", 0.61),
]


def dyn(i):
    return float(
        np.interp(
            i,
            [0, 3, 6, 9, 11, 13, 18, 21, 25, 28, 30, 34, 36, 40, 43, 46, 48, 49],
            [
                0.72,
                0.9,
                1.04,
                0.79,
                0.76,
                0.97,
                0.87,
                0.69,
                0.75,
                0.90,
                0.69,
                1.05,
                1.1,
                0.93,
                1.15,
                1,
                0.62,
                0,
            ],
        )
    )


def perform():
    for j, (i, p, n, v) in enumerate(theme):
        delay = at(i + p / 6) + u(-0.022, 0.027)
        hold = 1.16
        if j < len(theme) - 1:
            a, b = theme[j + 1][:2]
            hold = min(2.6, 0.75 + at(a + b / 6) - delay)
        struck(delay, n, 0.232 * v * dyn(i), hold=hold)
    print("Felt melody", flush=True)
    patterns = ["-123-4", "-1-34-", "-12345", "-1-32-", "--2343", "-12-43", "-2-4-3", "-13246"]
    for i, bar in enumerate(harmony[:48]):
        s = bar.split()
        v = dyn(i)
        p = patterns[
            [
                1,
                5,
                0,
                7,
                4,
                1,
                2,
                0,
                6,
                1,
                4,
                6,
                2,
                5,
                7,
                0,
                3,
                1,
                2,
                4,
                3,
                1,
                5,
                2,
                0,
                4,
                1,
                2,
                5,
                3,
                6,
                0,
                4,
                2,
                3,
                7,
                2,
                4,
                6,
                2,
                5,
                4,
                7,
                2,
                1,
                0,
                6,
                4,
            ][i]
        ]
        struck(at(i) + u(-0.028, 0.011), s[0], 0.148 * v, 2.2)
        if i in (
            0,
            2,
            4,
            6,
            8,
            12,
            14,
            16,
            18,
            20,
            24,
            26,
            28,
            30,
            32,
            34,
            36,
            38,
            40,
            42,
            44,
            46,
            47,
        ):
            struck(at(i) + u(0.035, 0.075), s[2], 0.100 * v, 1.85)
        for step, z in enumerate(p):
            if z == "-":
                continue
            idx = int(z)
            when = at(i + step / 6) + u(-0.042, 0.046)
            struck(
                when,
                s[idx],
                v * (0.128 if step in (1, 3) else 0.099),
                hold=u(0.78, 1.25),
                voice="harp",
                pan=u(-0.52, -0.25),
            )
        if i in [5, 6, 14, 19, 22, 31, 35, 39, 42, 43, 47]:
            for j, k in enumerate([3, 4, 5, 6]):
                struck(
                    at(i) + 0.86 + 0.13 * j,
                    scale(s[k]) + 12,
                    v * 0.046,
                    hold=1.22,
                    voice="harp",
                    pan=0.43,
                )
    # Flecks of light around the palms as the canopy opens.
    for i, k in [(33, 0), (36, 1), (38, 0), (42, 1), (45, 0)]:
        s = harmony[i].split()
        for j, z in enumerate(([3, 5, 6, 5, 4, 5], [4, 5, 3, 5, 6, 5])[k]):
            struck(
                at(i + 0.28 + j / 9.8) + u(-0.023, 0.023),
                scale(s[z]) + 12,
                0.033 * dyn(i),
                0.83,
                "harp",
                0.45,
            )
    # Paired tower accents, barely audible as reached and passed.
    for i, n, g in [
        (7.79, "A5", 0.118),
        (8.06, "D6", 0.057),
        (12.32, "A5", 0.095),
        (12.53, "E6", 0.046),
        (42.15, "D6", 0.066),
        (46.95, "A5", 0.051),
    ]:
        struck(at(i), n, g, voice="bell", pan=0.27)
    print("Harp and glints", flush=True)
    # Long notes tie the harmony together. The high counterline stays out of the clock passage.
    long = [
        (0, 2, "D3"),
        (2, 3, "C3"),
        (3, 4, "G2"),
        (4, 5, "Bb2"),
        (5, 6, "F3"),
        (6, 7, "G3"),
        (7, 8, "E3"),
        (8, 10, "D3"),
        (10, 11, "F3"),
        (11, 12, "G3"),
        (12, 13, "A3"),
        (13, 14, "F3"),
        (14, 15, "E3"),
        (15, 16, "D3"),
        (16, 17, "G3"),
        (17, 18, "A3"),
        (18, 19, "D3"),
        (19, 20, "C3"),
        (20, 21, "Bb2"),
        (21, 22, "A2"),
        (22, 23, "G2"),
        (23, 24, "D3"),
        (24, 25, "E3"),
        (25, 26, "A2"),
        (26, 27, "D3"),
        (27, 28, "A2"),
        (28, 30, "G2"),
        (30, 32, "C3"),
        (32, 34, "F3"),
        (34, 35, "G3"),
        (35, 36, "E3"),
        (36, 37, "D3"),
        (37, 38, "C3"),
        (38, 39, "D3"),
        (39, 40, "F3"),
        (40, 41, "G3"),
        (41, 42, "A3"),
        (42, 43, "F3"),
        (43, 44, "E3"),
        (44, 45, "F3"),
        (45, 46, "G3"),
        (46, 47, "A3"),
        (47, 49, "D3"),
    ]
    for i, end, n in long:
        bows(at(i) - 0.08, n, at(end), 0.086 * dyn(i), 0.23)
    print("Low bows", flush=True)
    for i, end, n in [
        (0, 2, "A3"),
        (1, 3, "E4"),
        (2, 4, "G3"),
        (3, 5, "D4"),
        (4, 6, "A3"),
        (5, 6, "F4"),
        (6, 8, "E4"),
        (7, 10, "A3"),
        (9, 11, "D4"),
        (11, 12, "B3"),
        (12, 13, "C4"),
        (13, 14, "D4"),
        (14, 16, "C4"),
        (15, 17, "Bb3"),
        (17, 19, "A3"),
        (18, 20, "E4"),
        (20, 21, "D4"),
        (21, 22, "C4"),
        (22, 24, "D4"),
        (23, 25, "F4"),
        (25, 26, "E4"),
        (26, 28, "C4"),
        (28, 30, "D4"),
        (29, 31, "G3"),
        (31, 33, "C4"),
        (32, 34, "A3"),
        (33, 34, "E4"),
        (34, 35, "D4"),
        (35, 37, "C4"),
        (36, 37, "F4"),
        (37, 38, "E4"),
        (38, 40, "A3"),
        (39, 40, "C4"),
        (40, 41, "D4"),
        (41, 42, "C4"),
        (42, 43, "D4"),
        (43, 44, "C4"),
        (44, 45, "A3"),
        (45, 46, "B3"),
        (46, 47, "E4"),
        (47, 48.9, "A3"),
        (47.6, 49, "F4"),
    ]:
        bows(at(i) - 0.03, n, at(end) - 0.14, 0.058 * dyn(i), -0.29)
    for i, end, n in [
        (2.3, 3, "G4"),
        (3, 5, "A4"),
        (5, 6, "C5"),
        (6, 7, "G4"),
        (7, 8, "E4"),
        (15, 16, "F4"),
        (17, 19, "A4"),
        (19, 20, "G4"),
        (30, 32, "G4"),
        (32, 33, "A4"),
        (33, 35, "G4"),
        (35, 36, "E4"),
        (36, 37, "F4"),
        (37, 38, "G4"),
        (38, 40, "A4"),
        (40, 41, "B4"),
        (41, 43, "C5"),
        (43, 44, "G4"),
        (44, 45, "A4"),
        (45, 46, "D5"),
        (46, 47, "A4"),
        (47, 48, "D5"),
    ]:
        bows(at(i), n, at(end) - 0.18, 0.045 * dyn(i), -0.18)
    print("Upper strings", flush=True)


def ir():
    n = 180000
    t = tick(n)
    noise = rng.standard_normal(n, dtype="f")
    bands = []
    for k, tail, amt in [(3, 2.4, 0.45), (9, 3.3, 0.55), (21, 3.7, 0.33)]:
        blur = np.cumsum(noise, dtype="f")
        blur[k:] -= blur[:-k].copy()
        bands.append(amt * blur / np.sqrt(k) * np.exp(-6.908 * t / tail))
    r = sum(bands) * ramp((t - 0.046) / 0.058)
    r *= 0.178 / np.linalg.norm(r)
    for ms, g in [(26, 0.088), (37, 0.073), (42, 0.048), (61, 0.061), (75, 0.047), (80, 0.031)]:
        offset = int((ms + u(-2.5, 2.5)) * fs / 1000)
        r[offset : offset + 3] += np.array([0.25, 0.5, 0.25]) * g
    return r.astype("f")


def reverberate():
    for k in range(2):
        impulse = ir()
        n = 2**19
        h = np.fft.rfft(impulse, n=n)
        block = n - len(impulse) + 1
        audio = 0.68 * wet[k] + 0.32 * wet[1 - k]
        for i in range(0, N, block):
            s = np.fft.irfft(np.fft.rfft(audio[i : i + block], n=n) * h, n=n)
            dry[k, i : i + n] += s[: min(n, N - i)]


def output():
    # Gentle saturation, smooth ending, fade compensation and triangular dither.
    t = tick(N)
    dry[:] *= ramp(t / 0.64) * ramp((120 - t) / 3.42)
    rms = float(np.mean(dry**2) ** 0.5)
    dry[:] = np.tanh(dry * 0.083 / rms)
    dry[:] *= 0.694 / np.max(abs(dry))
    print(
        "RMS dBFS",
        20 * np.log10(np.mean(dry**2) ** 0.5),
        "Peak",
        20 * np.log10(np.max(abs(dry))),
        flush=True,
    )
    with wave.open(str(P / "score.wav"), "wb") as f:
        f.setparams((2, 3, fs, N, "NONE", "not compressed"))
        for i in range(0, N, fs):
            a = dry[:, i : i + fs].T.copy()
            data = np.rint(a * (2**23 - 1) + rng.random(a.shape) - rng.random(a.shape)).astype("<i4")
            f.writeframes(data.view("u1").reshape(-1, 4)[:, :3].tobytes())


if __name__ == "__main__":
    perform()
    reverberate()
    output()
