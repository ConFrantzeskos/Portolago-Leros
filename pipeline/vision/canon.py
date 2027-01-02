"""The canon: where everything stands, in one place, tested and sealed layer by layer.

    python canon.py              prove these tests on planted faults, then test every layer and say which are locked
    python canon.py edition 1.0 NAME,NAME,NAME ["what changed" "by which source"]     seal the ground as a whole, once all five layers are locked
    python canon.py seal 0 NAME NAME NAME     lock a layer: the three who measured it. Refused while anything is wrong or undecided, or the layer below is open
    python canon.py version      the number of the base, for every picture, clip and export made from it
    python canon.py strays       list grid coordinates that still stand in the code instead of here

The rules are in standards/layers.md. Two readers of one picture are one witness: every reading names the `root` it comes from, and a place counts as confirmed
only when two roots agree. The doubt of a reading is taken off what is allowed, never added to it. The files are canon/*.toml, and nothing else in this folder holds a position of its own. A line that is curved in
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

COARSE = 1.5                               # a second source needn't be as fine as the first, but a mistake of this size it must be able to show
KERB_HIGH = 0.13                           # the top of a pavement above the road beside it
MARK = 12.0                                # how far, in metres, a written street level still shapes the pavement round it
KERB = 0.6            # what a kerb and a wall may miss each other by before it is called a fault: each is read to about 0.4 m
ENDS = 0.6                                 # a house is turned wrong when its ends stand further out than this
LINES = 0.4                                # degrees that a reading of a wall's direction may be out over and above its own margin
STREET = 0.9                               # further over the kerb than this and the whole house is in the wrong place, not a wall of it
RUN_OVER = 1.5      # a street far from the centre is known by its width alone: what a house may stand in it before one of the two is wrong
NEIGHBOURS = 120.0                         # how far from a house, in metres, a neighbour may stand and still tell how a picture lies there
CLOSE, WIDER = 90.0, 180.0                 # at the edge of town: one house this close, middle to middle, and three more this far that say the same
BLUNDER = 3                                # a reading this many times over what is allowed is a mistake to be explained, never averaged away

GRADES = dict(A="photographed", B="measured", C="drawn", D="inferred", E="imagined")          # what an element rests on, best first
STATES = ("built", "altered", "lost", "never built", "proposed")

_read = {}


def layer(name):
    """The data of one layer, read once."""
    if name not in _read:
        f = CANON / f"{name}.toml"
        _read[name] = tomllib.loads(f.read_text(encoding="utf8")) if f.exists() else {}
    return _read[name]


def about(name):
    """The test from outside and the list of what isn't known, which every layer needs before it is locked."""
    return layer("about").get(name, {})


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

def settled(key):
    """A building's entry. One that shares a wall with another (`with`) takes from that one whatever it doesn't give itself."""
    d = layer("places")[key]
    return {**settled(d["with"]), **d} if "with" in d else d


def place(key, **rest):
    """Where a building stands, for the SITES of its module: the point of its drawing, that point on the grid, its turn and the level of its floor."""
    d = settled(key)
    return dict(sheet=tuple(d["sheet"]), grid=tuple(d["grid"]), turn=d["turn"], level=d["level"], **rest)


def on_grid(key, points):
    """Points of a building's own drawing on the grid."""
    d = settled(key)
    c, s = cos(radians(d["turn"])), sin(radians(d["turn"]))
    return [(d["grid"][0] + (x - d["sheet"][0]) * c - (y - d["sheet"][1]) * s, d["grid"][1] + (x - d["sheet"][0]) * s + (y - d["sheet"][1]) * c) for x, y in points]


def on_sheet(key, points):
    """Points of the grid on a building's own drawing."""
    d = settled(key)
    c, s = cos(radians(d["turn"])), sin(radians(d["turn"]))
    return [(d["sheet"][0] + (e - d["grid"][0]) * c + (n - d["grid"][1]) * s, d["sheet"][1] - (e - d["grid"][0]) * s + (n - d["grid"][1]) * c) for e, n in points]


# Ground -------------------------------------------------------------------------------------------------------------------------------------------

def ground(e, n):
    """The natural ground of the town about 1938, before anybody built a street on it: metres above the zero of the architects' sheets. NaN outside the survey.
    Numbers or NumPy arrays."""
    import numpy as np
    if "ground" not in _read:
        d = np.load(CANON / layer("land")["ground"]["file"])
        _read["ground"] = d["x"], d["y"], d["z"].astype(float)
    x, y, z = _read["ground"]
    u, v = np.broadcast_arrays((np.asarray(e, float) - x[0]) / (x[1] - x[0]), (np.asarray(n, float) - y[0]) / (y[1] - y[0]))
    inside = (u >= 0) & (v >= 0) & (u <= len(x) - 1) & (v <= len(y) - 1)
    i, j = np.clip(np.nan_to_num(u), 0, len(x) - 1.000001).astype(int), np.clip(np.nan_to_num(v), 0, len(y) - 1.000001).astype(int)
    f, g = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1)
    out = (z[j, i] * (1 - f) + z[j, i + 1] * f) * (1 - g) + (z[j + 1, i] * (1 - f) + z[j + 1, i + 1] * f) * g
    out = np.where(inside, out, np.nan)
    return out if out.ndim else float(out)


# Tests --------------------------------------------------------------------------------------------------------------------------------------------

def test_frame():
    d = layer("frame")
    return ([] if d.get("sources") else ["no source is registered on the grid"]) + \
        [f"{k}: {v['scatter']} m scatter is more than {v['allowed']} m" for k, v in d.get("sources", {}).items() if v.get("scatter", 0) > v.get("allowed", 9e9)]


def test_land():
    """The ground against the levels that the architects wrote, and every written level against a source."""
    import numpy as np
    d = layer("land")
    if not d:
        return ["nothing in it yet"]
    bad, m = [], np.load(CANON / d["ground"]["file"])
    if hashlib.sha256(m["z"].tobytes()).hexdigest()[:16] != d["ground"]["mark"]:
        bad.append("ground.npz isn't the ground that land.toml describes")
    rows = [(k, r) for k, rs in d["written"].items() for r in rs]
    bad += [f"{r[0]}: a level without its source" for _, r in rows if len(r) < 6 or not r[5]]
    lift = dict(gardens=0.0, streets=d["ground"]["streets_above_gardens"])
    off = {k: np.array([r[3] - lift[k] - ground(r[1], r[2]) for q, r in rows if q == k]) for k in lift}
    for k, v in off.items():
        v = v[np.isfinite(v)]
        if abs(np.median(v)) > 0.15:
            bad.append(f"the ground lies {np.median(v):+.2f} m from the {len(v)} written levels of the {k}")
        if (np.abs(v) > 0.9).sum() > 0.05 * len(v):
            bad.append(f"{(np.abs(v) > 0.9).sum()} of {len(v)} written levels of the {k} lie more than 0.9 m from the ground")
    if len({r[5] for _, r in rows}) < 2:
        bad.append("one root only")
    if d["zero"]["may_be_out"] > 0.15 and len(d["zero"].get("not_known", "")) < 40:
        bad.append(f"the zero may be out by {d['zero']['may_be_out']} m, and no bench mark ties it to the sea")
    return bad


INFERRED = "and that doesn't place anything"


def labels(k, d):
    """What it rests on and what it was. In the base nothing imagined may stand, and nothing inferred may carry a place."""
    out = [] if d.get("grade") in GRADES else [f"{k}: no grade"]
    out += [] if d.get("state") in STATES else [f"{k}: not said whether it was built"]
    if d.get("grade") in ("D", "E") and d.get("state") in ("built", "altered", "lost"):
        out.append(f"{k}: {GRADES[d['grade']]} only, {INFERRED}")
    return out


def test_lines(name):
    bad = []
    for k, d in layer(name).get("lines", {}).items():
        told = labels(k, d)
        few = list(told)
        if len(set(d.get("roots", []))) < 2:
            few.append(f"{k}: rests on {len(set(d.get('roots', [])))} root, two that don't depend on each other are needed")
        bad += written(k, d, few, told)
        for a, b, n, bend, gap in facets(line(d)):
            bad.append(f"{k}: {n} straight pieces for a curve between ({a[0]:.1f}, {a[1]:.1f}) and ({b[0]:.1f}, {b[1]:.1f}), {bend:.1f} degrees at a corner")
    return bad if layer(name).get("lines") else ["nothing in it yet"]


def pavement(e, n):
    """The top of the pavement about 1938 in the flat town: the natural ground, raised as the streets were, and drawn to every level that somebody wrote down,
    to the foot of every building that has a measured level, and to the quay. A building may give the street round it point by point (`street`: x and y on its
    own sheet, and how far below its floor the road lies if its kerb is KERB_HIGH: a lower kerb means a higher road, not a lower pavement). There the pavement keeps to those points within a few metres. Numbers or NumPy arrays; NaN outside."""
    import numpy as np
    from shapely.geometry import LineString
    reach, floor = 22.0, 0.15
    if "pavement" not in _read:
        d, pts, near = layer("land"), [], []
        pts += [(q[1], q[2], q[3], 1.0) for q in d["written"]["streets"]]
        for k, g in outlines().items():
            z, round_ = settled(k).get("level"), settled(k).get("street")
            if round_:
                near += [(*q, z + p[2] + KERB_HIGH, 1.0) for q, p in zip(on_grid(k, [p[:2] for p in round_]), round_)]
            elif z is not None and z < 6:
                for q in getattr(g, "geoms", [g]):
                    pts += [(*q.exterior.interpolate(s).coords[0], z, 0.5) for s in np.arange(0, q.exterior.length, 8.0)]
        for k in ("town_wall", "naval_quay"):
            q = LineString(line(layer("edge")["lines"][k]))
            pts += [(*q.interpolate(s).coords[0], d["quay"]["level"], 1.0) for s in np.arange(0, q.length, 6.0)]
        pts = np.array(pts + near)
        base = ground(pts[:, 0], pts[:, 1])
        base = np.where(np.isnan(base), d["quay"]["level"] - d["ground"]["streets_above_gardens"], base)
        off = pts[:, 2] - base - d["ground"]["streets_above_gardens"]
        # The levels that the architects wrote to the centimetre are met exactly: what the smooth surface misses at each of them is spread over the street round it
        mark = np.array([(q[1], q[2], q[3]) for q in d["written"]["streets"] if q[4] <= 0.1])
        _read["pavement"] = pts, off, None, (mark[:, :2], np.zeros(len(mark))), None
        far = ((mark[:, None, :2] - mark[None, :, :2]) ** 2).sum(2)
        spread = mark[:, :2], np.linalg.solve(np.exp(-far / (2 * MARK ** 2)), np.array([q[2] - pavement(q[0], q[1]) for q in mark]))
        _read["pavement"] = pts, off, None, spread, None
        if near:                                            # a level written on a plan close by holds as well
            near += [(q[1], q[2], q[3], 1.0) for q in d["written"]["streets"] if min(hypot(q[1] - p[0], q[2] - p[1]) for p in near) < 30]
            _read["pavement"] = pts, off, (np.array(near), np.array([q[2] - pavement(q[0], q[1]) for q in near])), spread, None
            # Points at a building's foot may pull the street off a level that is written beside them. What is lacking there is put back within a few paces (Codex 299).
            last = mark[:, :2], np.linalg.solve(np.exp(-far / (2 * 4.0 ** 2)), np.array([q[2] - pavement(q[0], q[1]) for q in mark]))
            _read["pavement"] = *_read["pavement"][:4], last
    pts, off, near, spread, last = _read["pavement"]
    e, n = np.broadcast_arrays(np.asarray(e, float), np.asarray(n, float))
    out = ground(e, n) + layer("land")["ground"]["streets_above_gardens"]
    flat, add = np.column_stack([e.ravel(), n.ravel()]), []
    for q in np.array_split(flat, max(1, len(flat) // 4000)):
        w = np.exp(-((q[:, None] - pts[None, :, :2]) ** 2).sum(2) / (2 * reach ** 2)) * pts[:, 3]
        add.append(w @ off / (w.sum(1) + floor) + np.exp(-((q[:, None] - spread[0][None]) ** 2).sum(2) / (2 * MARK ** 2)) @ spread[1])
    out = out + np.concatenate(add).reshape(e.shape)
    if near is not None:
        d2 = ((flat[:, None] - near[0][None, :, :2]) ** 2).sum(2)
        w = np.exp(-d2 / (2 * 4.0 ** 2)) + 1e-9
        out = out + ((w @ near[1]) / w.sum(1) * np.exp(-np.clip(np.sqrt(d2.min(1)) - 4.0, 0, None) ** 2 / (2 * 8.0 ** 2))).reshape(e.shape)
    if last is not None:
        out = out + (np.exp(-((flat[:, None] - last[0][None]) ** 2).sum(2) / (2 * 4.0 ** 2)) @ last[1]).reshape(e.shape)
    return out if out.ndim else float(out)


def polygons(name):
    from shapely.geometry import Polygon
    return {k: Polygon(line(d)).buffer(0) for k, d in layer(name).get("lines", {}).items() if d.get("closed")}


def stands(d):
    """False for what was never built: it has ground under it for its own pictures and is no part of the town."""
    return d.get("stands", True)


def run_over(ours, ways=None):
    """Streets away from the measured centre have no kerbs, only a width from wall to wall. A house may stand a little in such a strip, by the margin of both. One that
    stands further in says that the street is too wide or the house wrong: on 2 January 2027 the avenue into the base ran 4 m over two houses that stand today, unseen."""
    from shapely.geometry import box
    if ways is None:
        import streets
        kerbed = {k for v in layer("streets").get("lines", {}).values() for k in v.get("holds", [])}        # their kerbs are measured and tested with the places
        ours, ways = {k: g for k, g in ours.items() if k not in kerbed}, streets.lines(box(2120, -4250, 3080, -3520))
    return [f"{a} stands {wide / 2 - g.distance(line_):.1f} m in the street {way}, {wide} m wide from wall to wall"
            for a, g in ours.items() for way, wide, line_ in ways if wide / 2 - g.distance(line_) > max(RUN_OVER, layer("places").get(a, {}).get("allowed", 0))]


def outlines(only=None):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    foot = lambda f: line(f, 0.1) if isinstance(f, dict) else f               # a round building's foot is written with arcs, like any other line
    whole = lambda k, d: unary_union([Polygon(on_grid(k, foot(f))).buffer(0) for f in d.get("feet") or [d["foot"]]])
    return {k: whole(k, d) for k, d in ((k, settled(k)) for k in ([only] if only else layer("places"))) if stands(d) and (d.get("foot") or d.get("feet"))}


def misses(k, v, who, ours=None):
    """How far each reading of one survey lies from where the building stands with us: (name, east, north). A reading of a named point gives the whole way,
    one of a wall only the way to that wall."""
    from shapely.geometry import Point
    out = []
    for name, e, n, *_ in v["measured"][who]:
        if name in v.get("points", {}):
            x, y = on_grid(k, [v["points"][name]])[0]
        else:
            edge = (ours or outlines()[k]).boundary
            x, y = edge.interpolate(edge.project(Point(e, n))).coords[0]
        out.append((name, e - x, n - y))
    return out


def step(k, root):
    """How far one picture lies off just at this house, measured on its neighbours (frame.toml, [steps]) and never on the house itself: east, north, what is left in
    doubt, and the faults of the step. A picture stretched over hills lies a metre off here and not there. That is no excuse for a house, so the neighbours are three at
    the least, they stand close by, they agree with one another, and the step is smaller than a mistake that has to show.
    A house at the edge of town may have one neighbour left. Then that one stands within CLOSE and three more within WIDER say the same, and the whole of what they
    disagree by stays in doubt. The near one is held against the far ones by itself, or many far houses would outvote it. One house read twice is one neighbour."""
    from shapely.geometry import Point
    for name, s in layer("frame").get("steps", {}).items():
        if k in s["holds"] and root in s["roots"]:
            if not s["read"]:
                return 0.0, 0.0, 0.0, [f"{k}: the step '{name}' rests on no neighbour at all"]
            n, v, shape = len(s["read"]), settled(k), outlines(k).get(k)         # from its middle: where a drawing has its zero is the draughtsman's whim
            x, y = on_grid(k, [v["points"]["middle"]])[0] if "middle" in v.get("points", {}) else shape.centroid.coords[0] if shape else on_grid(k, [v["sheet"]])[0]
            e, w = (sum(r[i] for r in s["read"]) / n for i in (3, 4))
            loose = (sum((r[3] - e) ** 2 + (r[4] - w) ** 2 for r in s["read"]) / n) ** 0.5
            away = [hypot(r[1] - x, r[2] - y) for r in s["read"]]
            edge = n > 3 and min(away) <= CLOSE and max(away) > NEIGHBOURS
            reach = WIDER if edge else NEIGHBOURS
            far = [r for r, d in zip(s["read"], away) if d > CLOSE]
            apart = max(hypot(r[3] - sum(f[3] for f in far) / len(far), r[4] - sum(f[4] for f in far) / len(far)) for r, d in zip(s["read"], away) if d <= CLOSE) if edge else 0.0
            twice = any(a[0] == b[0] or hypot(a[1] - b[1], a[2] - b[2]) < 10.0 for i, a in enumerate(s["read"]) for b in s["read"][:i])
            bad = [f"{k}: the step '{name}' {why}" for wrong, why in (
                (n < 3, f"rests on {n} neighbours, three at the least"), (any(r[0] == k or d < 10.0 or shape and shape.covers(Point(r[1], r[2])) for r, d in zip(s["read"], away)), "was measured on the house itself"),
                (twice, "counts one neighbour twice"), (apart > 1.0, f"has a near neighbour that says {apart:.1f} m otherwise than the far ones"),
                (max(away) > reach, f"was measured on a house more than {reach:.0f} m away"),
                (hypot(e, w) > COARSE, f"is {hypot(e, w):.1f} m, and so much is a mistake to be found"), (loose > 1.0, f"rests on neighbours that disagree by {loose:.1f} m")) if wrong]
            return (0.0, 0.0, 0.0, bad) if bad else (e, w, loose if edge else loose / n ** 0.5, [])
    return None


def written(k, v, few, more=()):
    """What to do about a thing with too few witnesses (`few`, the faults that say so). It passes only with its gap in writing (PLAN.md, rule 8): graded C or D and never
    better, a margin that is honest, and a sentence in `not_known` that goes with it onto the page. A witness who contradicts it is never waived."""
    plain = [x for x in few if INFERRED not in x and x in more]                                  # no grade, no state: no sentence makes up for that
    said = v.get("not_known", "")
    if not said:
        return few
    margin = v.get("allowed", v.get("may_be_out", 0.0))
    out = [f"{k}: its gap is written down, and still it is graded {v.get('grade')}. Only C or D may have one"] if v.get("grade") not in ("C", "D") else []
    out += [f"{k}: a place with a gap and a margin of only {margin} m, at least {COARSE} is honest"] if margin < COARSE else []
    return plain + out + ([f"{k}: the gap isn't said in a sentence that a visitor could read"] if len(said) < 40 else [])


def against(k, v, ours):
    """One building against each survey. A fine one places it: it stands within what is allowed, it doesn't, or the reading can't say. A coarser one from
    another source can only confirm that it doesn't stand somewhere else. Gives the faults, the roots that place it and the roots that confirm it."""
    surveys, allowed, bad, good, also, dim = layer("frame").get("surveys", {}), v.get("allowed", 0.5), [], set(), set(), []
    walls = []
    for who in v.get("measured", {}):
        s = surveys.get(who)
        if not s or not s.get("root"):
            bad.append(f"{k}: survey '{who}' isn't registered with its root in frame.toml")
            continue
        off, moved = misses(k, v, who, ours), step(k, s["root"])
        if moved:                                                            # the picture lies off here, and by how much its neighbours say
            off = [(m[0], m[1] - moved[0], m[2] - moved[1]) for m in off]
            bad += [b for b in moved[3] if b not in bad]
        if s.get("reads") == "north":                                        # a view along one line reads across it and hardly along it: half a witness
            off = [(m[0], 0.0, m[2]) for m in off]
        e, n = sum(m[1] for m in off) / len(off), sum(m[2] for m in off) / len(off)
        high = max((m[3] for m in v["measured"][who] if len(m) > 3), default=0.0)
        slack = s.get("lean", 0.0) * high                                    # a picture that leans by an unknown amount can't say where a roof stands on the ground
        doubt = hypot(s["reading"] / len(off) ** 0.5, s["common"], slack, moved[2] if moved else 0.0)    # what is left of the reader's own error, and what all the readings share
        way, far = hypot(e, n), max(off, key=lambda m: hypot(m[1], m[2]))
        if s.get("reads") == "meant":                                        # a plan from before the building: it can confirm a place, and accuse only of a blunder
            if way > BLUNDER + s["common"]:
                bad.append(f"{k}: {who} means it {way:.1f} m from here, and nobody builds so far off the plan without a reason")
            elif way <= allowed + s["common"]:
                also.add(s["root"])
            continue
        if hypot(far[1], far[2]) - hypot(s["reading"], slack) > allowed * (BLUNDER if len(off) > 9 else 1):
            if far[0] or len(off) < 5 or way > allowed:
                bad.append(f"{k}: {who} finds {far[0] or 'a wall'} {hypot(far[1], far[2]):.1f} m out, {allowed} m allowed")
                continue
            walls.append(f"{k}: {who} finds one of {len(off)} walls {hypot(far[1], far[2]):.1f} m out while the house stands right")    # its shape is wrong, not its place
        # One door for every reading, whether a wall of it is out or not
        if way - doubt > allowed:
            bad.append(f"{k}: {who} finds it {way:.1f} m out (east {e:+.1f}, north {n:+.1f}), {allowed} m allowed")
        elif way + doubt > allowed:
            dim.append(f"{k}: undecided. {who} finds it {way:.1f} m out and can't read closer than {doubt:.1f} m, {allowed} m allowed")
            if (way + doubt if moved else max(way, doubt)) <= COARSE:                  # a picture set right by the neighbours gets no benefit of its own doubt
                also.add(s["root"])
        elif s.get("reads") or moved:                                        # a picture that had to be set right by the neighbours confirms a place and doesn't give one
            also.add(s["root"])
        else:
            good.add(s["root"])
    return bad + ([] if good else dim), good, also | good, walls


def askew(k, v, ours):
    """A house turned about its own middle passes every test of its middle. So its turn is held against the directions of its walls, each source by itself, and
    what counts is where the turn puts its ends. Walls stand square to each other as a rule, so a direction is good only to a quarter of a circle."""
    surveys, bad = layer("frame").get("surveys", {}), []
    box = list(ours.minimum_rotated_rectangle.exterior.coords)
    half = max(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(box, box[1:])) / 2
    for who, (turn, margin) in v.get("turned", {}).items():
        if not surveys.get(who, {}).get("root"):
            bad.append(f"{k}: survey '{who}' isn't registered with its root in frame.toml")
            continue
        off = (turn - v["turn"] + 45) % 90 - 45
        sure = abs(off) - margin - LINES                                     # what is left when the reading is as wrong as it may be
        if sure > 0 and half * sin(radians(sure)) > ENDS:
            bad.append(f"{k}: {who} finds its walls turned by {off:+.1f} degrees from ours, which puts its ends {half * sin(radians(abs(off))):.1f} m out")
    return bad


def together(d):
    """A shift that all buildings share is a fault of the frame. It hides in every single one of them because each is still within what is allowed.
    Where a picture lies off by a step of its own (step), that step is taken away first: it belongs to the picture there and not to the town."""
    way = {}
    for k in d:
        v = settled(k)
        for who in v.get("measured", {}) if stands(v) and (v.get("foot") or v.get("feet")) else ():
            off, moved = misses(k, v, who), step(k, layer("frame").get("surveys", {}).get(who, {}).get("root"))
            de, dn = moved[:2] if moved and not moved[3] else (0.0, 0.0)
            way.setdefault(who, []).append((sum(m[1] for m in off) / len(off) - de, sum(m[2] for m in off) / len(off) - dn))
    bad = []
    for who, w in way.items():
        e, n = sum(a for a, _ in w) / len(w), sum(b for _, b in w) / len(w)
        common = layer("frame").get("surveys", {}).get(who, {}).get("common", 0)      # by so much a whole survey may lie off: it can't accuse the town of less
        if len(w) > 4 and hypot(e, n) > max(0.125, common):
            bad.append(f"all {len(w)} buildings that {who} measured lie {hypot(e, n):.2f} m the same way (east {e:+.2f}, north {n:+.2f}), a quarter of what is allowed at the most")
    return bad


def test_places(shapes=False):
    """Each building against the surveys, its neighbours, the road and the water. With shapes=True what belongs to the next layer: buildings that stand in the
    right place, by two sources that don't depend on each other, with a wall or a canopy that doesn't fit."""
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    d, bad, ours, later, sure = layer("places"), [], outlines(), [], set()
    if not d:
        return ["nothing in it yet"]
    for k in d:
        v = settled(k)
        if not stands(v):
            bad += [] if v.get("state") in ("never built", "proposed") else [f"{k}: it stands nowhere, and still it is called {v.get('state')}"]
            continue
        told = labels(k, v)
        few = list(told)
        if not (v.get("foot") or v.get("feet")):
            bad.append(f"{k}: no outline at the foot of the wall")
            continue
        found, good, also, walls = against(k, v, ours[k])
        found = found + askew(k, v, ours[k])
        bad += found
        later += walls
        if good and len(also) > 1 and not found:
            sure.add(k)
        if not good:
            few.append(f"{k}: nothing fine enough places it")
        elif len(also) < 2:
            few.append(f"{k}: placed by {', '.join(good)} alone, and a source that doesn't depend on it is needed")
        bad += written(k, v, few, told)
    bad += together(d)
    names = list(ours)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = ours[a].intersection(ours[b]).area
            if both > 0.5 and b not in d[a].get("joined", []) and a not in d[b].get("joined", []):
                bad.append(f"{a} and {b} stand in one another over {both:.0f} m2")
    blocks, line_ = polygons("streets"), layer("streets").get("lines", {})
    for a in names:
        own = [k for k in blocks if a in line_[k].get("holds", [])]
        over = [w for w in (KERB, STREET) if own and ours[a].difference(unary_union([blocks[k] for k in own]).buffer(w)).area > 0.1]
        if over:
            (later if a in sure and len(over) == 1 else bad).append(f"{a} stands more than {over[-1]} m out in the street, over the kerb of {' and '.join(own)}")
        for k, p in blocks.items():
            if k not in own and ours[a].buffer(-KERB).intersection(p).area > 0.1:
                bad.append(f"{a} stands more than {KERB} m deep in {k}")
        for k, w in layer("edge").get("lines", {}).items():
            if ours[a].intersects(LineString(line(w))):
                bad.append(f"{a} crosses {k}")
    return later if shapes else bad


def card(k, v):
    """What must be written about a building's shell before it may pass. Each line is a mistake that was made once."""
    bad = []
    if len(v.get("searched", "").split()) < 8:
        bad.append(f"{k}: nobody has written down where measured drawings and photographs of it were looked for (`searched`)")
    if len(set(v.get("pictures", []))) < 2 and len(v.get("few", "").split()) < 6:
        bad.append(f"{k}: laid over {len(set(v.get('pictures', [])))} photographs. It takes two from different places, or a sentence on why there is only one (`few`)")
    if "inferred" not in v:
        bad.append(f"{k}: no list of the walls that no source shows (`inferred`)")
    said = {w: x for w, x in v.get("judged", {}).items() if w != "builder"}
    if held := sorted(w for w, x in said.items() if x != "passes"):
        bad.append(f"{k}: held by {' and '.join(held)}" + (", passed by " + " and ".join(sorted(set(said) - set(held))) if set(said) - set(held) else ""))
    elif not said:
        bad.append(f"{k}: nobody but its maker has passed it")
    return bad


def test_shells():
    cards = layer("shells")
    missing = [k for k, v in layer("places").items() if stands(settled(k)) and k not in cards]
    return [b for k, v in cards.items() for b in card(k, v)] + ([f"not solved from all their sources yet: {', '.join(missing)}"] if missing else []) + (test_places(True) if layer("places") else [])


TESTS = dict(frame=test_frame, land=test_land, edge=lambda: test_lines("edge"), streets=lambda: test_lines("streets") + run_over(outlines()), places=test_places,
             shells=test_shells)


# Seals --------------------------------------------------------------------------------------------------------------------------------------------

def mark(name):
    f = CANON / f"{name}.toml"
    return hashlib.sha256(f.read_bytes() + json.dumps(about(name), sort_keys=True).encode()).hexdigest() if f.exists() else ""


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
    prove()
    bad = TESTS[name]()
    if "not_known" not in about(name):
        bad.append("no list of what isn't known (`not_known` in about.toml), and it may only be empty if somebody says so")
    if not about(name).get("outside"):
        bad.append("no test of an agreed point against something that none of the readers used (`outside` in about.toml)")
    if name in ("frame", "land", "edge", "streets", "places"):               # every single item, by the acceptance sheet
        import accept
        bad += accept.refused(name)
    if bad:
        raise SystemExit("not sealed:\n  " + "\n  ".join(bad))
    known = seals()
    known[name] = dict(mark=mark(name), by=names, on=str(date.today()))
    (CANON / "seals.toml").write_text("# Written by canon.py. Never by hand.\n" + "".join(
        f"\n[{k}]\nmark = {json.dumps(v['mark'])}\nby = {json.dumps(v['by'])}\non = {json.dumps(v['on'])}\n" for k, v in known.items()), encoding="utf8")
    print("LOCKED", name, "by", ", ".join(names))


BOUND = ("about.toml", "ground.npz", "acceptance.csv", "limits.md")          # what an edition of the ground holds beside the files of its layers
EDITIONS = CANON / "editions"


def prints(folder):
    """The fingerprint of every file of the ground."""
    return {f: hashlib.sha256((folder / f).read_bytes()).hexdigest() for f in [f"{n}.toml" for n, _ in LAYERS[:5]] + list(BOUND)}


def editions(folder=None):
    """Every sealed edition of the ground, oldest first."""
    found = [f.parent for f in (folder or EDITIONS).glob("ground-*/edition.toml")]
    return sorted(found, key=lambda f: [int(x) for x in f.name.split("-")[1].split(".")])


def issue(number, by, line="", source="", home=None, folder=None):
    """Write one edition: a copy of every file, its fingerprint, and who signed. A number is never written over, and everything after 1.0 says what changed and by which source."""
    import re
    import shutil
    from datetime import date
    home, folder = home or CANON, folder or EDITIONS
    if not re.fullmatch(r"\d+\.\d+", number):
        raise SystemExit("an edition has a number like 1.0")
    if len({n.lower() for n in by}) < 3:
        raise SystemExit("three different readers are needed")
    old = editions(folder)
    if old:
        last = tuple(int(x) for x in old[-1].name.split("-")[1].split("."))
        if tuple(int(x) for x in number.split(".")) <= last:
            raise SystemExit(f"ground {number} isn't later than {old[-1].name}, and a sealed number is never written over")
        if not line or not source:
            raise SystemExit("say what changed and by which new source")
    marks = prints(home)
    if old and marks == tomllib.loads((old[-1] / "edition.toml").read_text(encoding="utf8"))["files"]:
        raise SystemExit(f"nothing has changed since {old[-1].name}")
    place = folder / f"ground-{number}"
    place.mkdir(parents=True)
    for f in marks:
        shutil.copyfile(home / f, place / f)
    head = dict(number=number, on=str(date.today()), by=list(by), changed=line or "the first edition", source=source or "every source in the acceptance sheet")
    (place / "edition.toml").write_text("# Written by canon.py. Never by hand.\n" + "".join(f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in head.items())
                                        + "\n[files]\n" + "".join(f"{json.dumps(k)} = {json.dumps(v)}\n" for k, v in marks.items()), encoding="utf8")
    return place


def spoiled(home=None, folder=None):
    """What is wrong with the sealed editions: a copy that was touched, or a ground that has moved on since the last one without a new number."""
    bad, old = [], editions(folder)
    for e in old:
        held = tomllib.loads((e / "edition.toml").read_text(encoding="utf8"))["files"]
        now = prints(e)
        bad += [f"{e.name}: {f} was changed after it was sealed" for f in held if now.get(f) != held[f]]
    if old:
        held, now = tomllib.loads((old[-1] / "edition.toml").read_text(encoding="utf8"))["files"], prints(home or CANON)
        bad += [f"{f} is no longer the one in {old[-1].name}: take the change back, or seal a new number" for f in held if now.get(f) != held[f]]
    return bad


def edition(number, by, line="", source=""):
    """Seal the ground as a whole. Refused while a layer is open or the sheet isn't the one that the sources give today."""
    import accept
    import limits
    if not locked("places"):
        raise SystemExit("layers 0 to 4 aren't all locked")
    import csv
    import io
    rows, out = accept.sheet(), io.StringIO()
    w = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    if out.getvalue() != (CANON / "acceptance.csv").read_text(encoding="utf8"):
        raise SystemExit("acceptance.csv isn't what the sources give today: run accept.py write, then limits.py")
    if limits.page(list(csv.DictReader(io.StringIO(out.getvalue())))) != (CANON / "limits.md").read_text(encoding="utf8"):
        raise SystemExit("limits.md isn't the list that belongs to this sheet: run limits.py")
    print("SEALED", issue(number, by, line, source).name, "by", ", ".join(by))


def prove_editions():
    """The seal of the whole, tried in an empty folder with one fault at a time."""
    import tempfile
    def stops(*a, **k):
        try:
            issue(*a, **k)
        except SystemExit:
            return True
        return False
    three = ("a", "b", "c")
    with tempfile.TemporaryDirectory() as t:
        home, folder = Path(t) / "canon", Path(t) / "editions"
        home.mkdir()
        for f in [f"{n}.toml" for n, _ in LAYERS[:5]] + list(BOUND):
            (home / f).write_text(f, encoding="utf8")
        at = dict(home=home, folder=folder)
        right = [spoiled(**at) == [], stops("1.0", ("a", "b", "A"), **at), stops("one", three, **at)]
        first = issue("1.0", three, **at)
        right += [spoiled(**at) == [], stops("1.0", three, "x", "y", **at), stops("1.1", three, "x", "y", **at)]       # written over; nothing new
        (home / "acceptance.csv").write_text("moved", encoding="utf8")
        right += [len(spoiled(**at)) == 1, stops("1.1", three, **at), stops("0.9", three, "x", "y", **at)]             # moved on; no reason; going back
        issue("1.1", three, "x", "y", **at)
        right += [spoiled(**at) == [], [e.name for e in editions(folder)] == ["ground-1.0", "ground-1.1"]]
        (first / "ground.npz").write_text("touched", encoding="utf8")
        right += [len(spoiled(**at)) == 1]
    if not all(right):
        raise SystemExit(f"the seal let a fault through: {[i for i, r in enumerate(right) if not r]}")
    return len(right)


def prove():
    """The tests themselves, tried on a town of six houses with one fault planted at a time. A test that lets a planted fault through stops everything."""
    global _read
    kept, turned = _read, {}

    def town():
        square = [[0, 0], [12, 0], [12, 8], [0, 8]]
        corners = {c: p for c, p in zip("abcd", square)}
        houses = {}
        for i in range(6):
            houses[f"h{i}"] = dict(sheet=[0, 0], grid=[2500.0 + 30 * i, -3900.0], turn=10.0 * i, level=1.0, state="built", grade="B", points=corners,
                                   foot=dict(parts=[dict(to=square)], closed=True))
        return houses

    def read(houses, wrong=lambda k, c, e, n: (e, n), roots=("sky", "paper"), times=1, common=(0.1, 0.1), other=None):
        _read["places"] = houses
        for k, d in houses.items():
            at = on_grid(k, [d["points"][c] for c in "abcd"])
            d["measured"] = {who: [[c, *(other if other and who == "y" else wrong)(k, c, *p)] for c, p in list(zip("abcd", at)) * times] for who in ("x", "y")}
            if times > 1:
                d["measured"]["x"][5][1] += 3 * (k == "h4")
        _read["streets"] = dict(lines=dict(kerb=dict(holds=["h0"], closed=True, parts=[dict(to=[[2498, -3902], [2514, -3902], [2514, -3890], [2498, -3890]])])))
        _read["frame"] = dict(surveys={w: dict(root=r, reading=0.3, common=c) for w, r, c in zip(("x", "y"), roots, common)})

    curve = arc((2500, -3900), 100, 0, 60)
    chords = [(2500 + 100 * cos(radians(a)), -3900 + 100 * sin(radians(a))) for a in range(0, 61, 10)]
    faults = {
        "nothing wrong": (lambda h: read(h), 0),
        "one house 0.9 m out of place": (lambda h: read(h, lambda k, c, e, n: (e + 0.9, n) if k == "h2" else (e, n)), 1),
        "one corner 8 m out": (lambda h: read(h, lambda k, c, e, n: (e + 8, n) if (k, c) == ("h3", "b") else (e, n)), 1),
        "one reading in forty 3 m out": (lambda h: read(h, times=10), 1),
        "one house turned by 6 degrees": (lambda h: (read(h), h["h1"].update(turn=16.0)), 1),
        "every house 0.3 m the same way": (lambda h: read(h, lambda k, c, e, n: (e, n + 0.3)), 1),
        "two readers of one picture": (lambda h: read(h, roots=("sky", "sky")), 1),
        "a reading without its source": (lambda h: read(h, roots=("sky", "")), 1),
        "a house with no grade": (lambda h: (read(h), h["h0"].pop("grade")), 1),
        "two readers too coarse to say": (lambda h: read(h, common=(0.6, 0.6)), 1),
        "a fine source and a coarse one that agrees": (lambda h: read(h, common=(0.1, 1.2)), 0),
        "a fine source and a coarse one that finds it elsewhere": (lambda h: read(h, common=(0.1, 1.2), other=lambda k, c, e, n: (e + 2.5 * (k == "h2"), n)), 1),
        "a second source that couldn't show a mistake": (lambda h: read(h, common=(0.1, 4.0)), 1),
        "a house over its own kerb": (lambda h: (h["h0"].update(grid=[2503.0, -3900.0]), read(h)), 1),
        "a house in another's block": (lambda h: (h["h1"].update(grid=[2513.0, -3899.0], turn=0.0), read(h)), 1),
        "two houses in one another": (lambda h: (h["h1"].update(grid=[2506.0, -3900.0]), read(h)), 1),
    }
    try:
        for name, (plant, want) in faults.items():
            _read = {n: {} for n, _ in LAYERS}
            plant(town())
            turned[name] = bool(test_places()) == bool(want)
        from shapely.geometry import LineString, box as block
        road = [("x", 10.0, LineString([(0, 0), (100, 0)]))]
        for name, south, want in (("a house 1 m in a street without kerbs", 4.0, 0), ("a house 4 m in it", 1.0, 1), ("a house clear of it", 9.0, 0)):
            turned[name] = bool(run_over({"h": block(40, south, 52, south + 8)}, road)) == bool(want)
        # What a source can't know it may not say, and what it can it must
        for name, spec, east, high, want in (("a plan from before the building, 2.5 m off", dict(reads="meant", common=1.2), 2.5, 0, 0), ("the same plan 6 m off", dict(reads="meant", common=1.2), 6.0, 0, 1),
                                             ("a roof 12 m up in a picture that leans", dict(lean=0.17), 2.0, 12, 0), ("the same roof 4 m out", dict(lean=0.17), 4.0, 12, 1),
                                             ("a low wall in the same picture", dict(lean=0.17), 2.0, 1, 1)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses, other=lambda k, c, e, n: (e + east, n))
            _read["frame"]["surveys"]["y"].update(spec)
            houses["h2"]["measured"]["y"] = [[*m, high] for m in houses["h2"]["measured"]["y"]]
            found = [b for b in against("h2", houses["h2"], outlines()["h2"])[0] if "undecided" not in b]
            turned[name] = bool(found) == bool(want)
        # A picture that lies off by a step counts for a house when its neighbours say so, and for no other reason
        near = [[f"n{i}", 2540.0 + 20 * i, -3880.0, 1.1, 0.1 * i] for i in range(4)]
        _read = {n: {} for n, _ in LAYERS}
        _read["places"] = town()
        x2, y2 = on_grid("h2", [settled("h2")["sheet"]])[0]
        lone = [["close by", x2 + 40.0, y2, 1.1, 0.0]] + [[f"w{i}", x2 + 140.0 + 15 * i, y2, 1.1, 0.2 * i - 0.2] for i in range(3)]
        for name, said, east, want in (("a picture off by a step that four neighbours show", near, 1.1, 0), ("the same, and the house 1.4 m out besides", near, 2.5, 1), ("the same step, and the house not off", near, 0.0, 1),
                                       ("a step on two neighbours", near[:2], 1.1, 1), ("a step measured on the house itself", [["h2", *near[0][1:]], *near[1:]], 1.1, 1),
                                       ("a step from the other end of town", [[a, x + 400, *r] for a, x, *r in near], 1.1, 1), ("a step as large as a mistake", [[*r[:3], 2.0, 0.0] for r in near], 2.0, 1),
                                       ("the edge of town: one house close by and three further off that say the same", lone, 1.1, 0), ("the same, and the house 1.7 m out besides", lone, 2.8, 1),
                                       ("the three further off alone", lone[1:], 1.1, 1), ("four further off and none close by", [*lone[1:], ["w3", x2 + 130.0, y2, 1.1, 0.0]], 1.1, 1),
                                       ("one close by and two further off", lone[:3], 1.1, 1), ("one close by that says otherwise", [[*lone[0][:3], -1.6, 0.0], *lone[1:]], 1.1, 1),
                                       ("one close by that says otherwise, and four far ones to outvote it", [[*lone[0][:3], 0.8, 0.0], *[[f"v{i}", x2 + 140.0 + 12 * i, y2, -1.2, 0.0] for i in range(4)]], -0.8, 1),
                                       ("one far house counted three times", [[*lone[0][:3], 1.1, 0.0], *[["w", x2 + 150.0, y2, 1.1, 0.0]] * 3], 1.1, 1),
                                       ("one far house under three names", [[*lone[0][:3], 1.1, 0.0], *[[f"u{i}", x2 + 150.0 + i, y2, 1.1, 0.0] for i in range(3)]], 1.1, 1),
                                       ("a step on neighbours that disagree", [[*r[:3], 1.1 + 2 * (-1) ** i, 0.0] for i, r in enumerate(near)], 1.1, 1)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses, other=lambda k, c, e, n: (e + east * (k == "h2"), n))
            _read["frame"]["steps"] = dict(s=dict(holds=["h2"], roots=["paper"], read=said))
            found, good, _, _ = against("h2", houses["h2"], outlines()["h2"])
            turned[name] = bool([b for b in found if "undecided" not in b]) == bool(want) and ("paper" not in good)
        # Where the drawing has its zero changes nothing, and the house under another name is still the house
        for name, zero, said, want in (("the same house drawn from its far corner", "c", lone, 0), ("the same house drawn from a point 30 m off", (30.0, -10.0), lone, 0),
                                       ("the house itself as its near neighbour, by another name", "a", [["other", x2 + 3.0, y2 + 3.0, 1.1, 0.0], *lone[1:]], 1)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses, other=lambda k, c, e, n: (e + 1.1 * (k == "h2"), n))
            h = houses["h2"]
            p0 = h["points"][zero] if isinstance(zero, str) else zero
            h.update(grid=list(on_grid("h2", [p0])[0]), sheet=list(p0))
            _read["frame"]["steps"] = dict(s=dict(holds=["h2"], roots=["paper"], read=said))
            turned[name] = bool([b for b in against("h2", h, outlines()["h2"])[0] if "undecided" not in b]) == bool(want)
        # A wall that is out gives a corrected picture no more weight than it had
        for name, out in (("five marks of a corrected picture, all right", 0.0), ("the same, one of them 0.9 m out", 0.9), ("the same, one of them 2.4 m out", 2.4)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses)
            h = houses["h0"]
            h["measured"] = dict(y=[["", 2513.1 + out * (y == 6), -3900.0 + y] for y in range(2, 7)])
            _read["frame"]["steps"] = dict(s=dict(holds=["h0"], roots=["paper"], read=[[f"m{i}", 2506.0 + d, -3896.0, 1.1, 0.0] for i, d in enumerate((40, 140, 155, 170))]))
            turned[name] = not step("h0", "paper")[3] and not against("h0", h, outlines()["h0"])[1]
        # Nor does it give a coarse survey, which nobody corrected, more than it had
        for name, out, common, want in (("five marks of a coarse survey, all right", 0.0, 0.6, False), ("the coarse survey, one mark 1.2 m out", 1.2, 0.6, False), ("the coarse survey, one mark 2.4 m out", 2.4, 0.6, False),
                                        ("five marks of a fine survey, one of them 0.9 m out", 0.9, 0.1, True)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses, common=(0.1, common))
            h = houses["h0"]
            h["measured"] = dict(y=[["", 2512.0 + out * (y == 6), -3900.0 + y] for y in range(2, 7)])
            turned[name] = bool(against("h0", h, outlines()["h0"])[1]) == want
        # Twelve readings, all 1.25 m out, and neighbours that disagree by 0.85: the picture may stay silent, but it confirms nothing
        for name, out, want in (("twelve readings of a picture with a doubtful step, all 1.25 m out", 1.25, False), ("the same twelve, 0.2 m out", 0.2, True)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses, other=lambda k, c, e, n: (e + (1.1 + out) * (k == "h2"), n), times=3)
            houses["h4"]["measured"]["x"][5][1] -= 3
            loosely = [[*r[:4], 0.95 * (-1) ** i] for i, r in enumerate([lone[0], *[[f"v{i}", x2 + 140.0 + 12 * i, y2, 1.1, 0.0] for i in range(3)]])]
            loosely[0][4] = 0.45
            _read["frame"]["steps"] = dict(s=dict(holds=["h2"], roots=["paper"], read=loosely))
            _, _, both, _ = against("h2", houses["h2"], outlines()["h2"])
            turned[name] = not step("h2", "paper")[3] and ("paper" in both) == want
        # The step of a picture at one house is no fault of the town, and a town that is out is found in spite of it
        for name, all_, want in (("a picture's step at one house, and the town right", 0.0, 0), ("the same step, and every house 0.3 m out", 0.3, 1)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            read(houses, other=lambda k, c, e, n: (e + 1.1 * (k == "h2"), n + all_))
            _read["frame"]["steps"] = dict(s=dict(holds=["h2"], roots=["paper"], read=near))
            turned[name] = bool(together(houses)) == bool(want)
        # A long house turned about its own middle: its middle is right and its ends aren't
        for name, long_, off, margin, want in (("a long house turned by 4.6 degrees", 60, 4.6, 0.2, 1), ("the same read a quarter round", 60, 94.6, 0.2, 1), ("a long house turned by half a degree", 60, 0.5, 0.2, 0),
                                               ("the same 4.6 degrees by a reader who isn't sure", 60, 4.6, 5.0, 0), ("a short house turned by 4.6 degrees", 12, 4.6, 0.2, 0), ("a turn without its source", 60, 0.0, None, 1)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            h = houses["h2"]
            h["foot"] = dict(parts=[dict(to=[[0, 0], [long_, 0], [long_, 8], [0, 8]])], closed=True)
            read(houses)
            _read["frame"]["surveys"]["w"] = dict(root="sky" if margin is not None else "")
            h["turned"] = dict(w=[h["turn"] + off, margin or 0.2])
            turned[name] = bool(askew("h2", h, outlines()["h2"])) == bool(want)
        # A house in its place with a canopy 0.8 m over the kerb goes to the next layer. The same house 0.8 m over the kerb with one source stays in this one.
        for name, roots, want in (("a canopy over the kerb", ("sky", "paper"), (False, True)), ("the same with one source", ("sky", "sky"), (True, False))):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            houses["h0"]["grid"] = [2502.8, -3900.0]
            read(houses, roots=roots)
            over = [any("over the kerb" in b for b in test_places(shapes)) for shapes in (False, True)]
            turned[name] = tuple(over) == want
        # One witness and the gap in writing: it passes as what it is, and as nothing better
        wrong = lambda k, c, e, n: (e + 4 * (k == "h2"), n)
        text = "Its place rests on one picture, and it may stand 2 m from here"
        for name, more, off, want in (("one witness, the gap in writing", dict(grade="C", allowed=2.0, not_known=text), None, 0), ("the same, called measured", dict(grade="B", allowed=2.0, not_known=text), None, 1),
                                      ("the same with a margin that flatters", dict(grade="C", allowed=0.5, not_known=text), None, 1), ("the same with a word for a sentence", dict(grade="C", allowed=2.0, not_known="Unsure"), None, 1),
                                      ("the same, and a witness against it", dict(grade="C", allowed=2.0, not_known=text), wrong, 1), ("the same without its state", dict(grade="C", allowed=2.0, not_known=text, state=""), None, 1)):
            _read = {n: {} for n, _ in LAYERS}
            houses = town()
            houses["h2"].update(more)
            read(houses, other=off)
            _read["frame"]["surveys"]["z"] = dict(_read["frame"]["surveys"]["y"], root="sky")
            if not off:
                houses["h2"]["measured"]["z"] = houses["h2"]["measured"].pop("y")
            turned[name] = any(b.startswith("h2:") for b in test_places()) == bool(want)
        # A shell's card
        whole = dict(searched="the archive's index, the restorers' papers and the photographs of today", pictures=["one", "two"], inferred=[], judged=dict(other="passes"))
        for name, change, want in (("a shell with its card", {}, 0), ("a shell on one photograph", dict(pictures=["one", "one"]), 1), ("the same, and why", dict(pictures=["one"], few="only one photograph of it is known to us"), 0),
                                   ("a shell nobody searched for", dict(searched="yes"), 1), ("a shell passed by its maker", dict(judged=dict(builder="passes")), 1), ("a shell held by its judge", dict(judged=dict(other="hold")), 1), ("a shell that one judge passes and the other holds", dict(judged=dict(other="passes", third="hold")), 1), ("a shell that both judges pass", dict(judged=dict(other="passes", third="passes")), 0)):
            turned[name] = bool(card("h", {**whole, **change})) == bool(want)
        for name, points, want in (("a true curve", curve, 0), ("a curve made of straight pieces", chords, 1)):
            turned[name] = bool(facets(points)) == bool(want)
    finally:
        _read = kept
    missed = [n for n, right in turned.items() if not right]
    if missed:
        raise SystemExit("CANON: the tests themselves failed on: " + "; ".join(missed))
    return len(turned)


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
    elif sys.argv[1:2] == ["edition"]:                                     # edition 1.0 NAME,NAME,NAME ["what changed" "by which source"]
        edition(sys.argv[2], sys.argv[3].split(","), *sys.argv[4:6])
    elif sys.argv[1:2] == ["strays"]:
        strays()
    elif sys.argv[1:2] == ["version"]:
        print(version())
    else:
        print(f"the tests were tried on {prove()} cases with a known answer, and every one came out right")
        print(f"the seal of the whole was tried on {prove_editions()} more")
        broken = spoiled()
        print(f"{len(editions())} editions of the ground" + (", none sealed yet" if not editions() else ""), *broken, sep="\n       ")
        for i, (name, title) in enumerate(LAYERS):
            faults = TESTS[name]()
            print(f"{i} {title:14s}", "LOCKED" if locked(name) else "open  ", "" if not faults else f"{len(faults)} to settle")
            for x in faults[:40]:
                print("      ", x)
        if broken:
            raise SystemExit("a sealed edition and the ground don't agree")
