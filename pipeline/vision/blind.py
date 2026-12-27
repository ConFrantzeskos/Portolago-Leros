"""A test that can be failed. Two sheets of one photograph with our town drawn on it. Every building stands where the base has it on one sheet and `by` metres away on the
other, and which is which was drawn by lot. A reader who can't tell learns that the picture doesn't test the place; a reader who picks the moved one has found our mistake.

    python blind.py make folder source out key.json [picture=/somewhere/print.jpg] [by=0.9]
    python blind.py mark key.json answers.toml

`folder` holds what proof.py left there (<source>-planes.npz). The key stays off the branch until every answer is in. Its fingerprint goes onto the branch with the sheets, so
that nobody can say afterwards that the key was changed. `answers.toml` has a line for each building: "town hall" = "a", or "?" where the reader can't tell.

Needs numpy, PIL and shapely, no Blender."""

import hashlib
import json
import secrets
import sys
import tomllib
from math import comb, cos, pi, radians, sin
from pathlib import Path

import numpy as np

import canon

HERE = Path(__file__).resolve().parent
STEP = 1.2           # metres of depth that make an edge of the building and not of a window
FEW = 400            # points of line below which a building isn't asked about
BLOCKS = {"upper shops": "upper_shops", "lower shops": "lower_shops", "bank and post office block": "north_block"}      # Via Querini is one entry in the base and three blocks in the town


def axes(c):
    a, d, r = (radians(c[k]) for k in ("azimuth", "down", "roll"))
    f = np.array([sin(a) * cos(d), cos(a) * cos(d), -sin(d)])
    right = np.cross(f, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    return f, right * cos(r) + up * sin(r), up * cos(r) - right * sin(r)


def seen(c, points):
    f, right, up = axes(c)
    d = np.asarray(points, float) - (c["east"], c["north"], c["height"])
    z = d @ f
    return np.column_stack([c["centre"][0] + c["focal"] * (d @ right) / z, c["centre"][1] - c.get("stretch", 1.0) * c["focal"] * (d @ up) / z])


def place(c, x, y, z):
    """From a pixel and its depth back to the grid."""
    f, right, up = axes(c)
    a, b = (x - c["centre"][0]) / c["focal"], -(y - c["centre"][1]) / c["focal"] / c.get("stretch", 1.0)
    return np.array([c["east"], c["north"], c["height"]]) + z[:, None] * (f + a[:, None] * right + b[:, None] * up)


def edges(planes, c):
    """Every pixel where a building ends against what lies behind it, or a roof against its wall, with its place on the grid."""
    t = int(planes["times"])
    z, n, built = planes["depth"], planes["normal"] / 127.0, planes["built"]
    out = []
    for axis in (0, 1):
        one, two = [slice(None)] * 2, [slice(None)] * 2
        one[axis], two[axis] = slice(None, -1), slice(1, None)
        one, two = tuple(one), tuple(two)
        a, b = z[one], z[two]
        step = np.abs(a - b) > STEP
        flat = np.maximum(n[one][..., 2], n[two][..., 2]) > 0.8
        wall = np.minimum(np.abs(n[one][..., 2]), np.abs(n[two][..., 2])) < 0.3
        y, x = np.nonzero((step | (flat & wall)) & built[one] & (np.minimum(a, b) < 5000))
        near = np.minimum(a, b)[y, x]
        where = [x.astype(float), y.astype(float)]
        where[1 - axis] += 0.5
        out.append(place(c, (where[0] + 0.5) / t - 0.5, (where[1] + 0.5) / t - 0.5, near))
    return np.concatenate(out)


def groups(points, absent=()):
    """Which of these points belong to which building."""
    from shapely import contains_xy
    blocks, out, taken = canon.polygons("streets"), {}, np.zeros(len(points), bool)
    shapes = canon.outlines()
    for key, shape in shapes.items():
        if key in absent:
            continue
        ground = canon.settled(key).get("level", 0.0)
        for name, one in ([(n, shape.intersection(blocks[b].buffer(1.5))) for n, b in BLOCKS.items()] if key == "querini" else [(canon.layer("places")[key].get("name", key), shape)]):
            mine = contains_xy(one.buffer(2.0), points[:, 0], points[:, 1]) & (points[:, 2] > ground + 0.25) & ~taken
            taken |= mine
            if mine.sum() >= FEW:
                out[name] = mine
    return out


def make(folder, source, out, key, picture=None, by=0.9, times=2):
    from PIL import Image
    spec = canon.layer("frame")["sources"][source]
    c = spec["camera"]
    points = edges(np.load(Path(folder) / f"{source}-planes.npz"), c)
    photo = Image.open(picture or HERE.parents[1] / spec["picture"]).convert("RGB")
    wide, high = photo.size
    big = np.asarray(photo.resize((wide * times, high * times), Image.Resampling.BICUBIC))
    where = seen(c, points)
    points = points[(where[:, 0] > 4) & (where[:, 1] > 4) & (where[:, 0] < wide - 4) & (where[:, 1] < high - 4)]
    found, said = groups(points, spec.get("absent", [])), {}
    lot = np.random.default_rng(secrets.randbits(128))
    for name in found:
        way = lot.uniform(0, 2 * pi)
        said[name] = {"right": "ab"[int(lot.integers(2))], "moved_east": round(by * sin(way), 3), "moved_north": round(by * cos(way), 3)}
    for sheet in "ab":
        im = big.copy()
        for name, mine in found.items():
            p = points[mine].copy()
            if said[name]["right"] != sheet:
                p += [said[name]["moved_east"], said[name]["moved_north"], 0]
            u = np.round((seen(c, p) + 0.5) * times - 0.5 + lot.normal(0, 0.45, (len(p), 2))).astype(int)          # shaken a little on both, or the lines that haven't moved look cleaner and give it away
            u = u[(u[:, 0] >= 0) & (u[:, 1] >= 0) & (u[:, 0] < im.shape[1]) & (u[:, 1] < im.shape[0])]
            im[u[:, 1], u[:, 0]] = (235, 40, 30)
        Image.fromarray(im).save(Path(out) / f"blind-{source}-{sheet}.jpg", quality=90)
    text = json.dumps({"source": source, "by": by, "buildings": said, "salt": secrets.token_hex(16)}, indent=1)
    Path(key).write_text(text)
    print(", ".join(f"{n} ({m.sum()})" for n, m in found.items()))
    print("fingerprint of the key", hashlib.sha256(text.encode()).hexdigest())


def mark(key, answers):
    said, given = json.loads(Path(key).read_text())["buildings"], tomllib.loads(Path(answers).read_text())
    right = wrong = 0
    for name, k in said.items():
        a = str(given.get(name, "?")).lower()
        right, wrong = right + (a == k["right"]), wrong + (a in "ab" and a != k["right"])
        print(f"{name:30} {'right' if a == k['right'] else 'WRONG' if a in 'ab' else 'left open'}   moved {k['moved_east']:+.2f} east, {k['moved_north']:+.2f} north on the other")
    n = right + wrong
    print(f"{right} of {n} right, {len(said) - n} left open. By guessing, as many or more: {sum(comb(n, i) for i in range(right, n + 1)) / 2 ** n if n else 1:.3f}")


if __name__ == "__main__":
    words = [w for w in sys.argv[1:] if "=" not in w]
    more = dict(w.split("=", 1) for w in sys.argv[1:] if "=" in w)
    if words[:1] == ["make"] and len(words) == 5:
        make(*words[1:], picture=more.get("picture"), by=float(more.get("by", 0.9)))
    elif words[:1] == ["mark"] and len(words) == 3:
        mark(*words[1:])
    else:
        print(__doc__)
