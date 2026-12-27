"""The canon: where everything stands, in one place, tested and sealed layer by layer.

    python canon.py              test every layer and say which are locked
    python canon.py seal 0 NAME NAME NAME     lock a layer: the three who measured it. Refused while a test fails or the layer below is open
    python canon.py version      the number of the base, for every picture, clip and export made from it
    python canon.py strays       list grid coordinates that still stand in the code instead of here

The rules are in standards/layers.md. The files are canon/*.toml, and nothing else in this folder holds a position of its own. A line that is curved in
truth is stored as a curve, by arcs, straight runs and splines, and `line()` lays it out as finely as whoever builds it needs. Coordinates are metres on
the grid of pipeline/atlas/grid.py.

Plain Python with shapely, so that it also runs without Blender.
"""

import hashlib
import json
import sys
import tomllib
from math import acos, atan2, ceil, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANON = HERE / "canon"
LAYERS = [("frame", "Frame"), ("land", "Land"), ("edge", "Water's edge"), ("streets", "Streets"), ("places", "Places"), ("shells", "Shells")]
FINE = 0.002                               # no built line may leave its true curve by more than this, in metres
SEEN = radians(1.2)                        # a turn between two neighbouring pieces that the eye takes for a corner

GRADES = dict(A="photographed", B="measured", C="drawn", D="inferred", E="imagined")          # what an element rests on, best first
STATES = ("built", "altered", "lost", "never built", "proposed")

_read = {}


def layer(name):
    """The data of one layer, read once."""
    if name not in _read:
        f = CANON / f"{name}.toml"
        _read[name] = tomllib.loads(f.read_text(encoding="utf8")) if f.exists() else {}
    return _read[name]


# Lines --------------------------------------------------------------------------------------------------------------------------------------------

def arc(centre, radius, start, end, fine=FINE):
    """Points of an arc, bearings in degrees anticlockwise from east. It runs from start to end, whichever way that goes."""
    a, b = radians(start), radians(end)
    step = 2 * acos(max(-1.0, 1 - fine / radius)) if radius > fine else pi / 2
    n = max(2, ceil(abs(b - a) / min(step, SEEN * 0.9)))
    return [(centre[0] + radius * cos(a + (b - a) * i / n), centre[1] + radius * sin(a + (b - a) * i / n)) for i in range(n + 1)]


def spline(points, closed=False, each=0.25):
    """The smoothest curve through the points: a cubic spline by the length of the way, without bending at its two ends."""
    import numpy as np
    p = np.array(points, float)
    if closed:
        p = np.vstack([p[-4:-1] if hypot(*(p[0] - p[-1])) < 1e-6 else p[-3:], p, p[1:4] if hypot(*(p[0] - p[-1])) < 1e-6 else p[:4]])
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n, h = len(t), np.diff(t)
    A, r = np.eye(n), np.zeros((n, 2))
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        r[i] = 6 * ((p[i + 1] - p[i]) / h[i] - (p[i] - p[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, r)
    lo, hi = (t[3], t[3 + len(points) - (1 if hypot(*(np.subtract(points[0], points[-1]))) < 1e-6 else 0)]) if closed else (t[0], t[-1])
    s = np.linspace(lo, hi, max(2, ceil((hi - lo) / each) + 1))
    i = np.clip(np.searchsorted(t, s, side="right") - 1, 0, n - 2)
    a, b = ((t[i + 1] - s) / h[i])[:, None], ((s - t[i]) / h[i])[:, None]
    k = (h[i] ** 2 / 6)[:, None]
    q = a * p[i] + b * p[i + 1] + k * ((a ** 3 - a) * m[i] + (b ** 3 - b) * m[i + 1])
    return [tuple(v) for v in q.tolist()]


def line(entry, each=0.25):
    """Lay out a line of the canon. `parts` is a list of {to = [..]} for a straight run, {arc = [cx, cy, r, from, to]} and {through = [[..], ..]}."""
    out = []
    for part in entry["parts"]:
        if "arc" in part:
            cx, cy, r, a, b = part["arc"]
            more = arc((cx, cy), r, a, b)
        elif "through" in part:
            more = spline(part["through"], part.get("closed", False), each)
        else:
            more = [tuple(p) for p in ([part["to"]] if isinstance(part["to"][0], (int, float)) else part["to"])]
        out += more if not out or hypot(more[0][0] - out[-1][0], more[0][1] - out[-1][1]) > 1e-3 else more[1:]
    if entry.get("closed") and hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) > 1e-3:
        out.append(out[0])
    return out


def facets(points, long=0.6, least=3):
    """Where a line that should be curved is made of straight pieces: `least` or more bends in a row the same way, each of a size that the eye
    sees, between pieces longer than `long`. Gives (first point, last point, pieces, greatest bend in degrees, greatest gap to the curve in metres)."""
    p = [points[0]] + [b for a, b in zip(points, points[1:]) if hypot(b[0] - a[0], b[1] - a[1]) > 1e-6]
    found, run = [], []

    def close():
        if len(run) >= least:
            found.append((p[run[0][0]], p[run[-1][0]], len(run) + 1, degrees(max(abs(t) for _, t, _ in run)), max(abs(t) * s / 8 for _, t, s in run)))
        run.clear()

    for i in range(1, len(p) - 1):
        a, b = (p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]), (p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
        la, lb = hypot(*a), hypot(*b)
        turn = atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])
        if SEEN < abs(turn) < radians(40) and min(la, lb) > long and (not run or run[-1][1] * turn > 0):
            run.append((i, turn, max(la, lb)))
        else:
            close()
            if SEEN < abs(turn) < radians(40) and min(la, lb) > long:
                run.append((i, turn, max(la, lb)))
    close()
    return found


# Places -------------------------------------------------------------------------------------------------------------------------------------------

def place(key, **rest):
    """Where a building stands, for the SITES of its module: the point of its drawing, that point on the grid, its turn and the level of its floor."""
    d = layer("places")[key]
    return dict(sheet=tuple(d["sheet"]), grid=tuple(d["grid"]), turn=d["turn"], level=d["level"], **rest)


def on_grid(key, points):
    """Points of a building's own drawing on the grid."""
    d = layer("places")[key]
    c, s = cos(radians(d["turn"])), sin(radians(d["turn"]))
    return [(d["grid"][0] + (x - d["sheet"][0]) * c - (y - d["sheet"][1]) * s, d["grid"][1] + (x - d["sheet"][0]) * s + (y - d["sheet"][1]) * c) for x, y in points]


# Tests --------------------------------------------------------------------------------------------------------------------------------------------

def test_frame():
    d = layer("frame")
    return ([] if d.get("sources") else ["no source is registered on the grid"]) + \
        [f"{k}: {v['scatter']} m scatter is more than {v['allowed']} m" for k, v in d.get("sources", {}).items() if v.get("scatter", 0) > v.get("allowed", 9e9)]


def labels(k, d):
    """What it rests on and what it was. In the base nothing imagined may stand, and nothing inferred may carry a place."""
    out = [] if d.get("grade") in GRADES else [f"{k}: no grade"]
    out += [] if d.get("state") in STATES else [f"{k}: not said whether it was built"]
    if d.get("grade") in ("D", "E") and d.get("state") in ("built", "altered", "lost"):
        out.append(f"{k}: {GRADES[d['grade']]} only, and that doesn't place anything")
    return out


def test_lines(name):
    bad = []
    for k, d in layer(name).get("lines", {}).items():
        bad += labels(k, d)
        if not d.get("sources") or len(d["sources"]) < 2:
            bad.append(f"{k}: fewer than two sources")
        for a, b, n, bend, gap in facets(line(d)):
            bad.append(f"{k}: {n} straight pieces for a curve between ({a[0]:.1f}, {a[1]:.1f}) and ({b[0]:.1f}, {b[1]:.1f}), {bend:.1f} degrees at a corner")
    return bad if layer(name).get("lines") else ["nothing in it yet"]


def polygons(name):
    from shapely.geometry import Polygon
    return {k: Polygon(line(d)).buffer(0) for k, d in layer(name).get("lines", {}).items() if d.get("closed")}


def outlines():
    from shapely.geometry import Polygon
    return {k: Polygon(on_grid(k, d["foot"])).buffer(0) for k, d in layer("places").items() if d.get("foot")}


def test_places():
    """Each building against the surveys, its neighbours, the road and the water."""
    from shapely.geometry import LineString, Point
    d, bad, ours = layer("places"), [], outlines()
    if not d:
        return ["nothing in it yet"]
    for k, v in d.items():
        bad += labels(k, v)
        if v.get("foot") is None:
            bad.append(f"{k}: no outline at the foot of the wall")
            continue
        seen = v.get("measured", {})
        if len(seen) < 2:
            bad.append(f"{k}: measured by {len(seen)}, two at least are needed")
        for who, points in seen.items():
            off = []
            for name, e, n in points:
                x, y = on_grid(k, [v["points"][name]])[0] if name in v.get("points", {}) else (None, None)
                off.append(hypot(x - e, y - n) if x is not None else ours[k].exterior.distance(Point(e, n)))
            allowed = v.get("allowed", 0.5) + v.get("reading", {}).get(who, 0.5)
            if off and sorted(off)[len(off) // 2] > allowed:
                bad.append(f"{k}: {who} finds it {sorted(off)[len(off) // 2]:.1f} m off, {allowed:.1f} m allowed")
    names = list(ours)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = ours[a].intersection(ours[b]).area
            if both > 0.5 and b not in d[a].get("joined", []) and a not in d[b].get("joined", []):
                bad.append(f"{a} and {b} stand in one another over {both:.0f} m2")
    roads = {k: p for k, p in polygons("streets").items() if layer("streets")["lines"][k].get("kind") == "road"}
    for a in names:
        for k, p in roads.items():
            if ours[a].intersection(p).area > 0.5:
                bad.append(f"{a} stands {ours[a].intersection(p).area:.0f} m2 deep in {k}")
        for k, w in layer("edge").get("lines", {}).items():
            if ours[a].intersects(LineString(line(w))):
                bad.append(f"{a} crosses {k}")
    return bad


TESTS = dict(frame=test_frame, land=lambda: test_lines("land"), edge=lambda: test_lines("edge"), streets=lambda: test_lines("streets"), places=test_places,
             shells=lambda: ["not opened yet"])


# Seals --------------------------------------------------------------------------------------------------------------------------------------------

def mark(name):
    f = CANON / f"{name}.toml"
    return hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else ""


def seals():
    f = CANON / "seals.toml"
    return tomllib.loads(f.read_text(encoding="utf8")) if f.exists() else {}


def version():
    """The number of the base: it changes when any layer changes, and says if one is open."""
    marks = "".join(mark(n) for n, _ in LAYERS)
    shut = sum(locked(n) for n, _ in LAYERS)
    return f"{hashlib.sha256(marks.encode()).hexdigest()[:8]}-{shut}of{len(LAYERS)}"


def locked(name):
    """A layer is locked while its file is the one that was sealed and everything below it is locked too."""
    known = seals()
    for n, _ in LAYERS:
        if known.get(n, {}).get("mark") != mark(n) or not mark(n):
            return False
        if n == name:
            return True
    return False


def require(name="places"):
    """For the build and for every tool that draws a finished picture: stop unless the layers up to `name` are locked."""
    if not locked(name):
        raise SystemExit(f"CANON: the layers up to '{name}' aren't locked. Test pictures only. See standards/layers.md")


def seal(number, names):
    from datetime import date
    name = LAYERS[number][0]
    if len({n.lower() for n in names}) < 3:
        raise SystemExit("three different readers are needed")
    if number and not locked(LAYERS[number - 1][0]):
        raise SystemExit(f"layer {number - 1} is still open")
    bad = TESTS[name]()
    if bad:
        raise SystemExit("not sealed:\n  " + "\n  ".join(bad))
    known = seals()
    known[name] = dict(mark=mark(name), by=names, on=str(date.today()))
    (CANON / "seals.toml").write_text("# Written by canon.py. Never by hand.\n" + "".join(
        f"\n[{k}]\nmark = {json.dumps(v['mark'])}\nby = {json.dumps(v['by'])}\non = {json.dumps(v['on'])}\n" for k, v in known.items()), encoding="utf8")
    print("LOCKED", name, "by", ", ".join(names))


def strays():
    """Numbers in the code that look like a place in the town: 2100 to 3100 east with 3500 to 4400 south."""
    import re
    pair, total = re.compile(r"\(\s*(2[1-9]\d\d|30\d\d)(\.\d+)?\s*,\s*-(3[5-9]\d\d|4[0-3]\d\d)(\.\d+)?"), 0
    for f in sorted(HERE.glob("*.py")):
        n = len(pair.findall(f.read_text(encoding="utf8")))
        if n:
            print(f"  {f.name:16s} {n}")
            total += n
    print(total, "places written into the code")


if __name__ == "__main__":
    if sys.argv[1:2] == ["seal"]:
        seal(int(sys.argv[2]), sys.argv[3:])
    elif sys.argv[1:2] == ["strays"]:
        strays()
    elif sys.argv[1:2] == ["version"]:
        print(version())
    else:
        for i, (name, title) in enumerate(LAYERS):
            faults = TESTS[name]()
            print(f"{i} {title:14s}", "LOCKED" if locked(name) else "open  ", "" if not faults else f"{len(faults)} to settle")
            for x in faults[:12]:
                print("      ", x)
