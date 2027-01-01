"""Where a visitor stands inside a building: points of its own drawing, turned into the metres of its browser file.

python stops.py cinema 2755 -3903        prints every camera of the module, in x east, y up, z south from that middle
A test file for one building stands level on the grid with its place in canon/places.toml, so both use the same place.
"""

import sys
from math import cos, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import importlib

import bpy  # noqa: F401  the modules need it
import canon
import survey


def there(key, p, at):
    d = canon.place(key); x, y, z = survey.eye(key, p)
    c, s = cos(radians(d["turn"])), sin(radians(d["turn"])); u, v = x - d["sheet"][0], y - d["sheet"][1]
    return [round(d["grid"][0] + u * c - v * s - at[0], 2), round(z + d["level"], 2), round(at[1] - d["grid"][1] - u * s - v * c, 2)]


if __name__ == "__main__":
    key, at = sys.argv[1], [float(q) for q in sys.argv[2:4]]
    for shot in importlib.import_module(key).SHOTS:
        for t, eye, look, *_ in shot["keys"]:
            print(shot["shot"], t, "at", there(key, eye, at), "look", there(key, look, at))
