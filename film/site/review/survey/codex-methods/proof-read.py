"""Check the new double-sized red proof against the unmarked print. No Blender."""

from pathlib import Path
import hashlib
import runpy
import tomllib
from PIL import Image
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve()
ROOT = HERE.parents[5]
m = runpy.run_path(str(HERE.with_name("market40.py")))
s = runpy.run_path(str(HERE.with_name("square-joint.py")))
camera = tomllib.loads((ROOT / "pipeline/vision/canon/frame.toml").read_text())[
    "sources"
]["oblique_1940"]["camera"]


def scan(path, sha, mode):
    p = ROOT / path
    if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
        raise ValueError(
            f"Use the print and red proof from c98b867 for these windows: {path}"
        )
    with Image.open(p) as im:
        return np.asarray(im.convert(mode), np.int16)


raw = scan(
    "film/site/archive/aerial.jpg",
    "38f44097d52d252eae9fa8b14779e6e81b81262afebb88a3714a6d8d09e5e425",
    "L",
)
proof = scan(
    "film/site/review/evidence/town-1940.jpg",
    "7cf9ff76b7d4f096c2fe4231bf8d3a19ff39d98067e5b82c85a0196dbe39b222",
    "RGB",
)
assert raw.shape == (1064, 1610) and proof.shape == (2128, 3220, 3)
redness = proof[:, :, 0] - proof[:, :, 1:].max(axis=2)


def market(red):
    # Double resolution pixel j is centred at (j+0.5)/2-0.5 in the print.
    tree = cKDTree((np.argwhere(red)[:, ::-1] - 0.5) / 2)
    cap, *rims = m["kerb_view"](s)
    t = np.linspace(0.1, 0.9, 50)[None, :, None]
    line = (
        cap[:, None, :] * (1 - t) + np.roll(cap, -1, axis=0)[:, None, :] * t
    ).reshape(-1, 2)
    for name, a in zip(
        ("tips", "coping", "outer", "middle", "upper", "opening"),
        (cap, line, *rims[:4]),
    ):
        if name not in ("tips", "coping"):
            a = a[a[:, 1] > a[:, 1].max() - 7]

        def dist(delta):
            return tree.query(a + [0, delta])[0]

        print(
            name,
            len(a),
            "median, max, median after +5",
            np.round([np.median(dist(0)), max(dist(0)), np.median(dist(5))], 3),
        )
        if name in ("coping", "outer") and np.median(dist(5)) < 1:
            raise AssertionError(name)


def trace(red, x, approx):
    bins = (np.flatnonzero(red[:, 2 * x : 2 * x + 2].any(axis=1)) - 0.5) / 2
    hits = bins[abs(bins - approx) < 4]
    assert hits.size > 0, (x, approx)
    groups = np.split(hits, np.flatnonzero(np.diff(hits) > 1) + 1)
    return min([g.mean() for g in groups], key=lambda y: abs(y - approx))


def read(x, y, contrast, width):
    t = raw[y - 6 : y + 7, x - width : x + width + 1].mean(axis=1)
    if contrast == 0:
        return y - 6 + np.argmax(t)
    return y - 5.5 + np.argmax(contrast * np.diff(t))


# Each pair of y guesses identifies the observed band on the original and
# a stroke on the red proof. These were selected looking at both pictures.
profiles = {
    "cinema far": (
        1,
        [(365, 267, 278), (430, 255, 265), (500, 242, 251), (621, 222, 227)],
    ),
    "cinema near": (
        -1,
        [(400, 313, 324), (450, 305, 315), (524, 292, 300), (570, 283, 291)],
    ),
    "customs": (1, [(90, 963, 955), (165, 965, 956), (198, 965, 957)]),
    "shops roof": (
        1,
        [
            (711, 688, 680),
            (725, 688, 681),
            (750, 689, 681),
            (762, 690, 682),
            (775, 690, 682),
            (810, 691, 683),
            (823, 691, 684),
            (842, 692, 685),
            (851, 692, 685),
        ],
    ),
    "shops bottom": (
        -1,
        [
            (711, 762, 761),
            (725, 762, 761),
            (750, 763, 762),
            (762, 764, 763),
            (775, 764, 763),
            (810, 764, 764),
            (823, 765, 765),
            (842, 765, 766),
            (851, 766, 766),
        ],
    ),
    "kerb": (0, [(x, 791, 791) for x in [711, 725, 750, 762, 775, 810, 823, 842, 851]]),
}


def rate(q, level):
    # Vertical differential at the selected print point, holding plan fixed.
    c = camera
    R = s["basis"](
        np.array([[0.0, 0, 0, c["azimuth"], -c["down"], c["roll"], c["focal"]]])
    )[0]
    scale = np.array([1.0, c["stretch"]]) * c["focal"]
    lo = (q - c["centre"]) / scale
    dep = (level - c["height"]) / (np.c_[lo, np.ones(len(q))] @ R[:, 2])
    hi = (lo * dep[:, None] + R[:2, 2]) / (dep[:, None] + R[2, 2])
    return (hi - lo) * scale


def readings(threshold=32, width=3, show=False):
    red = redness > threshold
    if show:
        market(red)
    delta = {}
    for name, (contrast, rows) in profiles.items():
        hits = np.array(
            [[x, read(x, y, contrast, width), trace(red, x, t)] for x, y, t in rows]
        )
        dx, dy, ty = hits.T
        delta[name] = ty - dy
        if show:
            print(name, "x, y print, y red, delta")
            print(np.c_[hits, ty - dy].round(2))
        if name == "shops roof":
            scale = -rate(hits[:, [0, 2]], 10.20)[:, 1]
    delta["relative"] = delta["shops roof"] - delta["shops bottom"]
    delta["height"] = -delta["relative"] / scale
    if show:
        print("height equivalents", delta["height"].round(3), "pix/m", scale.round(3))
    return {k: np.median(d) for k, d in delta.items()}


if __name__ == "__main__":
    out = readings(show=True)
    trials = [readings(t, w) for t in (23, 32, 42) for w in (1, 2, 3, 4, 5)]
    for key, v in out.items():
        scores = [k[key] for k in trials]
        print(key, "median, extrema", np.round([v, min(scores), max(scores)], 3))
