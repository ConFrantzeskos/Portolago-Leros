"""Merikia Tunnel Museum, entrance and a short longitudinal section.

Photos 22–26. The right-hand wall and half the vault are cut away beyond
the first bay. Dimensions, bond and rib spacing illustrate the section.
The display frames are blank. The gallery ends at the drawing cut.
"""

from math import cos, sin, pi
from random import Random
import forms as f
from door import relief

SPRING = 1.57
R = 1.12
END = 8.0
CUT = 1.45


def sector(name, inner, outer, a, b, y, length, mat, n=2):
    outline = f.arc(0, SPRING, inner, a, b, n) + f.arc(0, SPRING, outer, b, a, n)
    relief(name, outline, y, length, mat)


def vault():
    for start, stop, angle in [(0, CUT, 0), (CUT, END, 90)]:
        sector(
            "Vault bedding",
            R + 0.023,
            1.39,
            angle,
            180,
            start,
            stop - start,
            "paving",
            90,
        )
        for i in range(angle // 6, 30):
            y = start - (i % 2) * 0.12
            while y < stop:
                lo, hi = max(start, y), min(stop, y + 0.24)
                if hi - lo > 0.03:
                    sector(
                        "Brick courses",
                        R,
                        R + 0.034,
                        6 * i + 0.25,
                        6 * i + 5.75,
                        lo + 0.005,
                        hi - lo - 0.005,
                        "terracotta" if i % 5 else "stone",
                    )
                y += 0.24
    # The transverse ribs are deliberately left whole through the section.
    for y in (0.73, 2.85, 4.97, 7.09):
        sector("Ribs", R - 0.019, R + 0.005, 0, 180, y, 0.031, "metal", 72)
    f.box("Lighting conduit", 0, END / 2, 2.646, 0.035, END, 0.029, "shadow")
    for y in (0.75, 1.80, 2.87, 3.92, 4.99, 6.04, 7.11):
        f.cyl("Pendants", 0, y, 2.566, 0.022, 0.084, "metal")
        f.cyl("Brass collars", 0, y, 2.54, 0.049, 0.04, "ochre")
        # Eight parallels and sixteen meridians per glass globe.
        vs = [(0, y, 2.41)]
        for k in range(1, 9):
            a = pi * k / 9
            vs.extend(
                (x, v, 2.48 - 0.07 * cos(a))
                for x, v in f.arc(0, y, 0.07 * sin(a), 0, 360, 16)[:-1]
            )
        vs.append((0, y, 2.55))
        fs = []
        for j in range(16):
            u, v = j + 1, (j + 1) % 16 + 1
            fs.extend([(0, v, u), (129, u + 112, v + 112)])
            for k in range(0, 112, 16):
                fs.append((k + u, k + v, k + v + 16, k + u + 16))
        f.emit("Milk glass", vs, fs, "plaster")


def courses(sign, end):
    rng = Random(304)
    f.box("Rubble core", sign * 1.264, end / 2, 0, 0.252, end, SPRING, "paving")
    for row in range(9):
        y = 0
        z = SPRING * row / 9
        while end - y > 0.04:
            length = rng.uniform(0.21, 0.42)
            if y + length > end - 0.12:
                length = end - y
            depth = rng.uniform(0.032, 0.049)
            pts = [
                (0.013, z + 0.006),
                (length - 0.023, z + 0.006),
                (length - 0.007, z + 0.036),
                (length - 0.01, z + 0.15),
                (length - 0.033, z + 0.165),
                (0.026, z + 0.165),
                (0.006, z + 0.138),
            ]
            material = rng.choice(("stone", "stone", "roof", "roof", "paving"))
            # Tangential coordinate increases with Y. Inward normal points to -sign X.
            if sign < 0:
                pts.reverse()
            vs = [(sign * x, y + t, h) for x in (1.15 - depth, 1.15) for t, h in pts]
            n = len(pts)
            fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
            fs += [(i, j, j + n, i + n) for i in range(n) for j in [(i + 1) % n]]
            f.emit("Stone facing", vs, fs, material)
            y += length


def portal():
    for s in (-1, 1):
        f.box("Abutments", s * 1.735, 0.18, 0, 0.69, 0.36, 3.50, "stone")
        quadrant = f.arc(0, SPRING, 1.39, 0, 90, 40)
        outline = [(s * x, z) for x, z in quadrant] + [(0, 3.50), (s * 1.39, 3.50)]
        relief("Spandrels", outline, 0, 0.36, "stone")
    sector("Arch mortar", R, 1.39, 0, 180, -0.012, 0.012, "paving", 80)
    for i in range(30):
        for row, r in enumerate((R, R + 0.135)):
            sector(
                "Two rings of voussoirs",
                r,
                r + 0.129,
                i * 6 + 0.18,
                i * 6 + 5.82,
                -0.043,
                0.033,
                "roof" if (i + row) % 5 else "stone",
            )
    f.box("Museum sign", 0, -0.041, 2.994, 1.10, 0.072, 0.41, "metal")
    f.box("Foundation plaque", 1.407, -0.021, 3.06, 0.70, 0.045, 0.34, "plaster")
    for x in (-0.516, 0.516):
        for z in (3.028, 3.371):
            relief(
                "Sign fixings",
                f.arc(x, z, 0.012, 0, 360, 12)[:-1],
                -0.086,
                0.011,
                "stone",
            )


def gate(s):
    """Folded steel leaf with a genuine mesh aperture over the solid kick panel."""
    theta = 0.3

    def point(u, v):
        return s * (1.14 + u * sin(theta) + v * cos(theta)), -0.055 - u * cos(
            theta
        ) + v * sin(theta)

    def plate(a, b, thick, z, h, mat="wood", v=0):
        f.wall("Steel doors", point(a, v), point(b, v), z, thick, h, mat)

    for z in (0.20, 1.16, 2.49):
        f.cyl("Hinges", *point(0, 0), z, 0.039, 0.13, "shadow")
    plate(0, 1.14, 0.026, 0.04, 1.60)
    plate(0, 1.14, 0.026, 2.07, 0.65)
    for a, b in [(0, 0.34), (0.80, 1.14)]:
        plate(a, b, 0.026, 1.64, 0.43)
    for u in (0, 1.10):
        plate(u, u + 0.04, 0.067, 0.04, 2.68)
    for z in (0.04, 1.60, 2.07, 2.68):
        plate(0.04, 1.10, 0.061, z, 0.04)
    for i in range(10):
        plate(0.338 + i * 0.05, 0.348 + i * 0.05, 0.012, 1.64, 0.43, "metal")
    for i in range(7):
        plate(0.34, 0.80, 0.011, 1.665 + 0.06 * i, 0.009, "metal", -0.01)
    for z in (1.04, 1.22):
        plate(1.002, 1.036, 0.084, z, 0.025, "shadow", -0.04)
    f.cyl("Pulls", *point(1.019, -0.08), 1.04, 0.015, 0.205, "metal")


def section():
    f.box("Walkway", 0, 3.275, -0.15, 2.78, 9.45, 0.15, "paving")

    portal()
    for s in (-1, 1):
        f.box("Portal foot", s * 1.735, 0.18, -0.15, 0.69, 0.36, 0.15, "stone")
        courses(s, END if s < 0 else CUT)
        gate(s)
    vault()
    for j in range(8):
        y = 0.75 + 0.94 * j
        f.box("Gallery frames", -1.079, y, 1.184, 0.054, 0.49, 0.36, "wood")
        f.box("Mounts", -1.049, y, 1.211, 0.008, 0.43, 0.306, "trim")
        f.box("Exhibit placeholders", -1.043, y, 1.245, 0.006, 0.38, 0.24, "stone")


def build():
    """Place the base on the gallery datum without moving earlier studies."""
    starts = {key: len(value[0]) for key, value in f.parts.items()}
    section()
    for key, (vertices, _) in f.parts.items():
        start = starts.get(key, 0)
        vertices[start:] = [(x, y, z + 0.15) for x, y, z in vertices[start:]]
