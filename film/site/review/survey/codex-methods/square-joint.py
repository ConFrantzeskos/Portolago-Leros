"""Independent comparison of the Portolago square. Python 3.12 with NumPy and SciPy."""

from pathlib import Path
import sys
import csv
import ast
import tomllib
import runpy

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve()
ROOT = HERE.parents[5]
sys.path[:0] = [
    str(HERE.parent),
    str(ROOT / "pipeline/vision"),
    str(ROOT / "pipeline/atlas"),
]
import survey  # noqa: E402
from grid import utm  # noqa: E402
from square import project  # noqa: E402

ground = runpy.run_path(str(HERE.with_name("roof-wings.py")))["ground"]

sites = dict(T="townhall", H="hotel", C="cinema", M="market", Q="querini", D="customs")
# Open placements at 47a6160. Freeze them so merging this review into an
# updated town doesn't move our prior. Sheet origin, grid, angle, ground.
frames = {
    "T": ([27.41, 33.58], [2674.66, -3892.20, 8.2, 1.1]),
    "H": ([0.0, 0.0], [2748.31, -3896.34, 190.1, 1.3]),
    "C": ([0.0, 0.0], [2747.72, -3896.43, 196.1, 1.1]),
    "M": ([0.0, 0.0], [2732.0, -3843.2, 10.54, 2.2]),
    "Q": ([2815.0, -3895.0], [2814.91, -3897.02, -0.8, 1.4]),
    "D": ([11.2, 8.45], [2872.25, -3937.62, -13.7, 1.3]),
}

# G points in measured sheet metres. For T H C the coordinates below are
# on the earlier drawings and pass through the existing survey once.
G = {}


def pt(k, x, y, z):
    site = sites[k[0]]
    a, b, h = survey.true(site, (x, y, z + (0.12 if k.startswith("T") else 0)))
    x0, y0 = frames[k[0]][0]
    G[k] = np.array([a - x0, b - y0, h])


def add(prefix, names):
    for k, v in names.items():
        pt(prefix + "." + k, *v)


add(
    "T",
    dict(
        joint=(21, 20, 9.6),
        band=(21, 20, 4.91),
        south=(21, 1.77, 9.6),
        north=(40, 45.32, 9.6),
        NE=(31.13, 48, 9.6),
        NW=(14.1, 48, 9.6),
        west=(3, 20, 9.6),
        bend=(32, 20.3, 9.6),
        arcEnd=(35.1, 20, 3.3),
        d0=(32.5, 27.85, 13),
        dEye=(35.385, 24.965, 11.4),
        dSlotS=(32.5, 23.77, 10.12),
        dSlotE=(36.58, 27.85, 10.12),
        dLeft=(32.5, 27.85, 13),
        dRight=(32.5, 27.85, 13),
        dTop=(32.5, 27.85, 13),
        wing1=(21, 9.32, 8.14),
        wing2=(21, 11.02, 8.14),
        wing3=(21, 12.72, 8.14),
        wingEye=(21, 16.52, 7.94),
        wingLow=(21, 16.45, 5.81),
        wingA=(21, 7.095, 3.3),
        wingB=(21, 12.695, 3.3),
        wingC=(21, 18.295, 3.3),
        wEye=(21, 5.27, 7.92),
        arc1=(22, 20, 3.30),
        arc2=(25.5, 20, 3.30),
        arc3=(30.3, 20, 3.30),
        arc4=(31.65, 20, 3.30),
        arc5=(37.101, 20.537, 3.30),
        arc6=(39.463, 22.899, 3.3),
        strip=(26.45, 20, 5.62),
        bayW=(4.5, -1.8, 9.6),
        bayE=(17.8, -1.8, 9.6),
        gateW=(4.5, -1.8, 0.15),
        gateE=(17.8, -1.8, 0.15),
        baySide=(4.5, 2.3, 9.6),
        logSW=(5.43, -1.8, 5.26),
        logNW=(5.43, -1.8, 7.74),
        logNE=(17.20, -1.8, 7.74),
        logSE=(17.20, -1.8, 5.26),
        doorL=(5.65, -1.8, 3.58),
        doorR=(13.32, -1.8, 3.58),
        doorS=(5.65, -1.8, 0.42),
        doorE=(13.32, -1.8, 0.42),
        postW=(9.265, -1.8, 7.74),
        postE=(13.375, -1.8, 7.74),
        lintel=(14, -1.8, 4.40),
    ),
)
add(
    "H",
    dict(
        tSW=(44.47, 6.45, 14.23),
        tNW=(44.47, -2.15, 14.23),
        tSE=(35.87, 6.45, 14.23),
        tNE=(35.87, -2.15, 14.23),
        tFoot=(44.42, 6.4, 0.2),
        tFar=(35.92, 6.4, 0.2),
        tEast=(35.92, 2.05, 12.45),
        tWL=(44.42, -0.34, 12.2),
        tWR=(44.42, 4.64, 12.2),
        tSL=(42.66, 6.4, 12.2),
        tSR=(37.68, 6.4, 12.2),
        tWSill=(44.42, 2.15, 5.4),
        tSSill=(40.17, 6.4, 5.4),
        tWLow=(44.42, 2.15, 0.2),
        tSLow=(40.17, 6.4, 0.2),
        north=(43.2, -24.08, 10.3),
        rear=(23.68, -24.08, 10.3),
        long=(43.2, -2.10, 10.3),
        party=(0.12, 4.94, 10.3),
        partyN=(0.12, -7.52, 10.3),
        end=(2.75, 4.94, 7.35),
        base=(0.12, 4.94, 0.2),
    ),
)
for i, x in enumerate([30.55, 25.50, 15.25, 10.15]):
    pt("H.eye" + str(i), x, 4.94, 6.82)
for i, x in enumerate([33.15, 28.0, 23.0, 17.8, 12.7, 7.6]):
    pt("H.door" + str(i), x, 4.94, 7.7)
for i, y in enumerate([-17.42, -11.66, -5.95]):
    pt("H.west" + str(i), 43.2, y, 7.70)
add(
    "C",
    dict(
        rearE=(-15.98, -4.89, 11.8),
        rearW=(0.1, -4.89, 11.8),
        nose=(-7.94, 40.2, 11.8),
        axis=(-7.94, 32, 11.8),
        left=(-7.94, 32, 11.8),
        right=(-7.94, 32, 11.8),
        west=(0.26, 32, 11.8),
        east=(-16.14, 32, 11.8),
        join=(0.10, (12.29 - 4.08) / 0.93 - 4.89, 11.8),
    ),
)
for k, a in zip(("canW", "canM", "canE"), (0.635, 0, -0.635)):
    pt("C." + k, -7.94 + 9.6 * np.sin(a), 32 + 9.6 * np.cos(a), 4.55)
with HERE.with_name("market-prints.csv").open() as f:
    for r in csv.DictReader(f):
        if r["name"].startswith("cap") or r["name"] == "clock":
            pt("M." + r["name"], *[float(r[k]) for k in ("x", "y", "z")])
# Centre of the south batons in the built frame (inverse moves.MARKET).
pt("M.clockS", -17.96773, -11.56703, 15.65003)
add(
    "M",
    dict(
        centre=(0, 0, 8.25),
        edgeW=(-22.9, 15.05, 5.1),
        edgeS=(-22.9, -15.05, 5.1),
        edgeE=(15.05, 0, 5.1),
        back=(0, 15.05, 5.1),
        front=(0, -15.05, 5.1),
    ),
)
add(
    "D",
    dict(
        NW=(0, 16.9, 8),
        NE=(22.4, 16.9, 8),
        SE=(22.4, 0, 8),
        W=(0, 7.25, 8),
        S=(7.25, 0, 8),
    ),
)
add(
    "Q",
    dict(
        W=(2773.5, -3895.3, 9.55),
        W2=(2782.4, -3893.5, 9.55),
        E=(2851.8, -3891.8, 8.8),
        NW=(2766.9, -3865.2, 9.55),
        NE=(2849.8, -3857, 8.8),
        S=(2776, -3907, 9.2),
        SW=(2793.7, -3932.7, 9.2),
        side=(2846.6, -3917.2, 9.2),
        N=(2849.5, -3903.1, 9.2),
        corner=(2837.4, -3900.4, 9.2),
        A=(2844.6, -3846.1, 8.75),
        B=(2850.6, -3838.3, 8.75),
        F=(2843.7, -3826, 8.75),
        i0=(2789.6, -3851.2, 9),
        i1=(2789.4, -3843.9, 9),
        i2=(2784, -3834.6, 9),
        i3=(2773, -3835.9, 9),
        u0=(2803, -3861.4, 8.6),
        u1=(2817.5, -3860.2, 8.6),
    ),
)


def fixed(k):
    return np.array(frames[k][1])


def R(a):
    c, s = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a))
    return np.array([[c, s], [-s, c]])


P = HERE.parent.parent / "square-points.csv"


def load(path=P):
    with path.open() as f:
        return [
            (r["picture"], r["point"], float(r["x"]), float(r["y"]), float(r["error"]))
            for r in csv.DictReader(f)
        ]


data = load()
piazza = "--piazza" in sys.argv
if piazza and "--first" in sys.argv:
    raise ValueError("--first is the archived nine-camera solution")
if piazza:
    data += load(HERE.with_name("piazza11.csv"))


def numbers(pic):
    rows = [r for r in data if r[0] == pic]
    keys = [r[1] for r in rows]
    assert len(set(keys)) == len(keys)
    xy = np.array([r[2:4] for r in rows])
    err = np.array([r[4] for r in rows])
    return keys, xy, err


# The centres of the published prints are approximate principal points.
# Initial eye, heading clockwise from N, elevation, roll, lens in pixels.
cameras = {
    "square": (832, 412, 2800, -3957, 3, 303, 5, 1, 1500),
    "car": (1200, 783, 2725, -3927, 2.7, 324, 9, 0, 1450),
    "near": (817, 388, 2728, -3934, 2.7, 324, 6, 0, 1200),
    "casa": (1280, 838, 2654, -3938, 2.6, 44, 12, 0, 900),
    "hotel": (2054, 1054, 2691, -3924, 2.7, 36, 13, 0, 1800),
    "hotel23": (857, 600, 2686, -3929, 2.7, 30, 9, 0, 930),
    "jetty": (894, 600, 2745, -3975, 2.2, 4, 4, 0, 910),
    "parade": (1217, 768, 2870, -3951, 10, 292, -7, 1, 1370),
    "air40": (1610, 1064, 3046.5, -3913.06, 133.91, 279.04, -28.88, -1.12, 2529.77),
}
if piazza:
    cameras["piazza"] = (613, 400, 2792, -3950, 2.7, 303, 6, 0, 900)
names = list(cameras)
pointnames = list(G)
B = list(sites)
idx = {k: i for i, k in enumerate(B)}
which = np.array([idx[k[0]] for k in G])
anchors = np.array([fixed(k) for k in B])
raw = np.stack(list(G.values()))


def loc(keys):
    return np.array([pointnames.index(k) for k in keys], int)


def group(prefix):
    return np.array([i for i, k in enumerate(G) if k.startswith(prefix)])


# Never include door ends in the drum.
dids = loc(["T.d" + k for k in ["0", "Eye", "SlotS", "SlotE", "Left", "Right", "Top"]])
tids = group("H.t")
cids = group("C.")
head = loc(
    [
        "C.nose",
        "C.axis",
        "C.west",
        "C.east",
        "C.left",
        "C.right",
        "C.canW",
        "C.canM",
        "C.canE",
    ]
)


def world(poses, form):
    de, dn, dr, dh, hw, hh, cw, cl, ch, mh, th, wh, qh, du, hd, frontage, wing = form
    pts = raw.copy()
    hub = G["T.d0"][:2]
    pts[dids, :2] += [de, dn] + (pts[dids, :2] - hub) * (dr / 4.08)
    pts[dids, 2] += dh * np.clip((pts[dids, 2] - 9) / 3.4, 0, 1)
    pts[which == idx["T"], 2] += th * raw[which == idx["T"], 2] / 9.18
    pts[tids, :2] += (pts[tids, :2] - [38.77, -6.87]) * [hw / 8.50, (hw + hd) / 8.50]
    pts[tids, 2] += hh * raw[tids, 2] / 13.447
    pts[which == idx["H"], 2] += wh * raw[which == idx["H"], 2] / 9.73
    # Uncertain hotel frontage beyond the tower and seaward extent of
    # the lost wing. The arcade returns and the tower stay attached.
    fac = which == idx["H"]
    pts[fac, 0] -= frontage * np.clip((34.52 - raw[fac, 0]) / 34.9, 0, 1)
    lost = which == idx["T"]
    pts[lost, 1] -= wing * np.clip((20 - 33.58 - raw[lost, 1]) / 21.8, 0, 1)
    pts[cids, 0] += cw * (pts[cids, 0] - G["C.axis"][0]) / 14.95
    pts[head, 1] += cl + cw * (pts[head, 1] - G["C.axis"][1]) / 14.95
    pts[cids, 2] += ch * raw[cids, 2] / 10.974
    pts[which == idx["M"], 2] += mh * raw[which == idx["M"], 2] / 19.85
    pts[which == idx["Q"], 2] += qh
    pts[which == idx["D"], 2] += du
    a = poses[:, 2] * np.pi / 180
    ca, sa = np.cos(a)[which], np.sin(a)[which]
    x, y, h = pts.T
    return (
        np.column_stack((x * ca - y * sa, x * sa + y * ca, h))
        + poses[which][:, [0, 1, 3]]
    )


def basis(cam):
    head, tilt, roll = cam[:, 3:6].T * np.pi / 180
    c, s = np.cos(head), np.sin(head)
    b, a = np.cos(tilt), np.sin(tilt)
    vec = np.stack
    right = vec((c, -s, 0 * c), 1)
    down = vec((s * a, c * a, -b), 1)
    front = vec((s * b, c * b, a), 1)
    u, v = np.cos(roll)[:, None], np.sin(roll)[:, None]
    return vec((right * u - down * v, right * v + down * u, front), axis=1)


# Fixed source orders, analytical tangent of each horizontal circle in the
# perspective view. A point at the side of a drum is camera dependent.
img = [r for r in data if r[0] in cameras]
camid = np.array([names.index(r[0]) for r in img])
ikeys = [r[1] for r in img]
iswall = np.array([k.startswith("W.") for k in ikeys])
ig = loc([k if not w else "T.joint" for k, w in zip(ikeys, iswall)])
obs = np.array([r[2:4] for r in img])
sig = np.array([r[4] for r in img])
centres = (np.array([cameras[k][:2] for k in names]) - 1) / 2
seed = np.array([cameras[k][2:] for k in names], float)
tangent = {"T.dLeft": -1, "T.dRight": 1, "C.left": -1, "C.right": 1}
ti = np.array([i for i, k in enumerate(ikeys) if k in tangent])
sign = np.array([tangent[ikeys[i]] for i in ti])
tc = np.array([ikeys[i][0] == "C" for i in ti])


def perspective(xyz, form, cam, wall):
    mat = basis(cam)[camid]
    x = xyz[ig]
    x[iswall] = wall
    depth = np.einsum("nij,nj->ni", mat, x - cam[camid, :3])
    # A sphere/disc at the axis has image slope t at tangency when
    # (X-tZ)^2 == r^2 |right_xy - t forward_xy|^2.
    r = np.where(tc, 8.20 * 0.93 * (1 + form[6] / 14.95), 4.08 + form[2])
    X, Y, Z = depth[ti].T
    U, V = mat[ti, 0, :2], mat[ti, 2, :2]
    aa = Z**2 - r**2 * (V * V).sum(1)
    bb = X * Z - r**2 * (V * U).sum(1)
    cc = X**2 - r**2 * (U * U).sum(1)
    t = (bb + sign * np.sqrt(np.maximum(1e-9, bb**2 - aa * cc))) / np.maximum(aa, 1e-7)
    w = U - t[:, None] * V
    shift = (t * Z - X)[:, None] * w / np.maximum((w * w).sum(1)[:, None], 1e-9)
    depth[ti] += np.einsum("nij,nj->ni", mat[ti, :, :2], shift)
    return centres[camid] + cam[camid, 6, None] * depth[:, :2] / np.maximum(
        depth[:, 2:], 1.0e-4
    ), depth[:, 2]


# The two measured wall segments are tangent near easting 2766. Offsets
# are low-order across the sweep. Timbers and posts sit on that same curve.
arcdata = tomllib.loads((ROOT / "pipeline/vision/canon/edge.toml").read_text())
west, east = [r["arc"] for r in arcdata["lines"]["town_wall"]["parts"][3:5]]
seam = west[0] + west[2] * np.cos(np.deg2rad(west[4]))


def water(e, w):
    def circle(params):
        x, y, r = params[:3]
        return y + np.sqrt(r * r - (e - x) ** 2)

    z = (e - 2740.0) / 100
    return (
        np.where(e < seam, circle(west), circle(east)) + w[0] + w[1] * z + w[2] * z * z
    )


def wallpoints(w):
    tags = [k for k in ikeys if k.startswith("W.")]
    seq = np.array([int(k[3:]) if k.startswith("W.p") else -1 for k in tags])
    x = np.array([w[3] if k == "W.main" else w[4] for k in tags])

    # Equal arc distance on the reference wall, not equal easting.
    # The low order offset of the waterline is then applied below.
    def station(a, t):
        return a[2] * np.arcsin((t - a[0]) / a[2])

    def easting(a, t):
        return a[0] + a[2] * np.sin(t / a[2])

    mid = station(west, seam)
    other = station(east, seam)
    phase = station(west, w[5]) - mid if w[5] < seam else station(east, w[5]) - other
    arc = phase + w[6] * seq
    curved = np.where(arc < 0, easting(west, mid + arc), easting(east, other + arc))
    e = np.where(seq >= 0, curved, x)
    return np.column_stack((e, water(e, w), w[7] + w[8] * (seq >= 0)))


w0 = np.array([0.0, 0.0, 0.0, 2749.0, 2776.6, 2695.0, 4.65, 0.85, 0.92])


def setup():
    return (
        world(anchors, np.zeros(len(form_sd))),
        np.zeros(len(form_sd)),
        seed.copy(),
        wallpoints(w0),
    )


def basic(x):
    a = x / np.sqrt(1 + (x / 4) ** 2) ** 0.5
    return a


def initial(detail=False):
    xyz, form, cam, wall = setup()
    for i, k in enumerate(names):
        mask = (camid == i) & ~iswall & keep
        ref = cam[i].copy()
        if k == "air40":
            continue
        wd = np.array([55, 50, 0.85, 42, 18, 4, ref[-1] * 0.6])
        if k == "parade":
            wd[2] = 4

        def f(c):
            cam[i] = c
            uv, dep = perspective(xyz, form, cam, wall)
            err = (uv[mask] - obs[mask]) / sig[mask, None]
            return np.r_[
                basic(err.ravel()), (c - ref) / wd, np.minimum(dep[mask] - 1, 0)
            ]

        best = None
        for factor in [1, 0.65, 1.4]:
            c = ref.copy()
            c[6] *= factor
            fit = least_squares(
                f,
                c,
                x_scale="jac",
                max_nfev=240,
                bounds=(
                    [-np.inf, -np.inf, 0.4, -120, -50, -25, 100],
                    [np.inf, np.inf, 35, 520, 55, 25, 6000],
                ),
            )
            if best is None or fit.cost < best.cost:
                best = fit
        cam[i] = best.x
    if detail:
        u, d = perspective(xyz, form, cam, wall)
        for i, k in enumerate(names):
            take = np.where((camid == i) & ~iswall)[0]
            print(k, cam[i].round(2), round(min(d[take]), 1))
            print(
                " ".join(
                    ikeys[j]
                    + ":"
                    + ",".join(map(str, np.rint(u[j] - obs[j]).astype(int)))
                    for j in take
                )
            )
        print("posts", u[iswall][::5].round(1))
    return cam


# The raw x,y stays in the table even when a feature cannot safely be named.
# Keep the first-run list for the archived comparison. In the square,
# the cinema hides the end of the hotel coping. The point at (530,164)
# gives a limit on its extent, not a measured NE corner.
reject = {("casa", "T.south"), ("casa", "T.joint"), ("jetty", "Q.W"), ("jetty", "Q.W2")}
first_run = "--first" in sys.argv
if not first_run:
    reject.add(("square", "H.tNE"))
keep = np.array([(r[0], r[1]) not in reject for r in img])
photo_groups = np.array([r[0] for r in img])


def satellite(k):
    ids, uv, err = numbers(k)
    roofs = np.array([not key.startswith("W.") for key in ids])
    if k == "geWall":
        q = np.array([utm(26.8472 + u * 5e-6, 37.1326 - v * 5e-6) for u, v in uv])
    else:
        q = np.array([ground(p) for p in uv])
    e = np.maximum(0.5, err * 0.476)
    return (
        loc(np.array(ids)[roofs].tolist()),
        q[roofs],
        np.hypot(e[roofs], 0.50),
        q[~roofs],
        e[~roofs],
    )


sat = {k: satellite(k) for k in ("ge24", "geWall", "wv21", "geCap", "wvCap")}

# Transform the January sheet in full-image coordinates. No borrowing the
# pixel registration of the other reproduction in frame.toml.
pk, pu, pe = numbers("plan34")
pg = loc([k for k in pk if not k.startswith("W.")])
npn = len(pg)
assert pk[npn] == "W.main"
psig = np.array(
    [
        {"T": 4.0, "H": 1.9, "C": 5.0, "M": 3.5, "Q": 3.6, "D": 2.0, "W": 2.8}[k[0]]
        for k in pk
    ]
)
plan_error = np.hypot(psig, pe * 0.42)


def planned(x):
    return ((pu - [1300, 1150]) * np.array([1, -1])) @ R(x[3]) * x[2] + x[:2]


def seedplan():
    a = least_squares(
        lambda p: (
            (planned(p)[:npn] - raw_base[pg, :2]) / plan_error[:npn, None]
        ).ravel(),
        [2730, -3900, 0.42, 0],
        x_scale="jac",
    )
    return a.x


# width terms are changes to the full span. Distances and heights in metres.
form_sd = np.array(
    [
        0.9,
        0.9,
        0.26,
        0.45,
        0.46,
        0.65,
        0.32,
        1.25,
        0.46,
        0.18,
        0.3,
        0.36,
        0.52,
        0.55,
        0.38,
        0.72,
        0.89,
    ]
)
form0 = np.zeros(len(form_sd))
raw_base = world(anchors, form0)
wall_sd = np.array([4.0, 2.0, 2.0, 4.0, 4.0, 24.0, 1.35, 0.24, 0.18])
L0 = np.array([0.04, 0.12, 0.36, 1.84, 0.08, 0.43])
Ls = np.array([0.052, 0.052, 1.5, 1.5, 0.15, 0.21])
orig = np.hstack((anchors.ravel(), form0, w0, L0, seedplan(), seed.ravel()))
errs = np.hstack(
    (
        np.tile([8.0, 8.0, 7.0, 0.32], 6),
        form_sd,
        wall_sd,
        Ls,
        [15.0, 15.0, 0.035, 5.0],
        np.array(
            [
                [60.0, 60.0, 0.95, 40.0, 15.0, 4.0, max(850, v[-1])]
                if k not in ("air40", "parade")
                else [180, 180, 85 if k == "air40" else 7, 35, 20, 7, 1800]
                for k, v in cameras.items()
            ]
        ).ravel(),
    )
)
wf = anchors.size
ww = wf + form0.size
wl = ww + w0.size
wp = wl + L0.size
wc = wp + 4


def blocks(v):
    return (
        v[:wf].reshape(-1, 4),
        v[wf:ww],
        v[ww:wl],
        v[wl:wp],
        v[wp:wc],
        v[wc:].reshape(-1, 7),
    )


def source(k):
    return {"geWall": "ge24", "geCap": "ge24", "wvCap": "wv21"}.get(k, k)


# A soft bound for photo marking and for uncertainty of each photographed
# stone. Raw corner uncertainty is in the CSV. Multiple marks on the same
# facade have shared errors. Do not claim sub-pixel survey precision.
sigma3 = np.array(
    [
        0.26
        if k.startswith("W.")
        else 0.48
        if k[0] in "QD"
        else 0.17
        if k[0] in "THC"
        else 0.16
        for k in ikeys
    ]
)
# Freeze the estimate at the initial, building-only camera to keep the
# lens from exploiting the uncertainty weights in the fit.
start = orig.copy()
start[wc:] = initial().ravel()
c0 = blocks(start)[-1]
_, dep0 = perspective(raw_base, form0, c0, wallpoints(w0))
scale0 = c0[camid, 6] / np.maximum(dep0, 1.0)
weights = np.hypot(sig, sigma3 * scale0)


def sat_pred(site, xyz, L, w):
    ix, q, sig, points, ws = sat[site]
    shift = L[2:4] if source(site) == "wv21" else np.zeros(2)
    lean = L[4:6] if source(site) == "wv21" else L[:2]
    e = q + shift - xyz[ix, :2] - lean * (xyz[ix, 2] - anchors[which[ix], 3])[:, None]
    wall = points + shift
    return e / sig[:, None], (wall[:, 1] - water(wall[:, 0], w)) / ws


def plan_pred(plan, xyz, w):
    measured = planned(plan)
    along = measured[npn + 1 :]
    q = np.vstack((xyz[pg, :2], [w[3], water(w[3], w)]))
    return (measured[: npn + 1] - q) / plan_error[: npn + 1, None], (
        along[:, 1] - water(along[:, 0], w)
    ) / plan_error[npn + 1 :]


# AIAL and the two pencil/section sheets. Use dimensionless ratios, not
# absolute positions on the January town plan. Scale errors affect multiple
# edges at once. Allow the drawings to differ from what was built.
def lengths(sheet):
    keys, xy, err = numbers(sheet)
    at = {k: i for i, k in enumerate(keys)}

    def span(a, b):
        i, j = at[a], at[b]
        return np.array([np.linalg.norm(xy[i] - xy[j]), np.hypot(err[i], err[j])])

    return span


def pair(first, second):
    # Conservative error for two lengths on the same reproduction.
    return 0.5 * (first + second)


def tower(span):
    x = pair(span("H.tNW", "H.tNE"), span("H.tSW", "H.tSE"))
    y = pair(span("H.tNW", "H.tSW"), span("H.tNE", "H.tSE"))
    return x, y


def ratio(a, b):
    return a[0] / b[0], np.hypot(a[1] / a[0], b[1] / b[0])


aial = lengths("aial22")
h37 = lengths("hall37")
aa, bb = tower(aial)
pa, pb = tower(lengths("pencil28"))
cin = pair(aial("C.rearW", "C.rearE"), aial("C.west", "C.east"))
# Long extent projected on the perpendicular to the rear line.
_, ad, _ = numbers("aial22")
rear = ad[6] - ad[5]
d = ad[9] - (ad[5] + ad[6]) / 2
length = np.array([abs(rear[0] * d[1] - rear[1] * d[0]) / np.linalg.norm(rear), 5.0])
widths = ratio(aa, cin)
aspect = ratio(bb, aa)
projected = ratio(length, cin)
pencil = ratio(pb, pa)
drum = ratio(h37("T.dLeft", "T.dRight"), h37("T.height", "T.foot"))
sheets = ["aial22", "pencil28", "hall37", "hallWidth"]


def sheet_errors(form):
    def check(span, scale, pair, build):
        r, rel = pair
        return (span - r * scale) / np.hypot(build, r * scale * rel)

    h = 8.50 + form[4]
    c = 16.08 * 0.93 + form[6]
    reach = (40.2 + 4.89) * 0.93 + form[7] + 8.2 * 0.93 * form[6] / 14.95
    return {
        "aial22": [
            check(h, c, widths, 0.55),
            check(h + form[14], h, aspect, 0.27),
            check(reach, c, projected, 1.6),
        ],
        "pencil28": [check(h + form[14], h, pencil, 0.28)],
        "hall37": [
            check(8.16 + 2 * form[2], 9.60, drum, 0.48),
            (G["T.joint"][2] + form[10] - 9.60) / 0.54,
        ],
        "hallWidth": [(c - 15.0) / 0.21],
    }


def penalty(v, skip=()):
    poses, form, w, L, p, cam = blocks(v)
    z = (v - orig) / errs
    # A weak reference for position and turn remains even without satellites.
    u = world(poses, form)
    # Shared end wall at the party line at its crossing with the arcade.
    join = (u[loc(["H.party"])][0] - u[loc(["C.join"])][0])[:2]
    # Jetty photograph was made on the wider outer part of the pier.
    jet = cam[names.index("jetty")]
    axis = w[3] - 2.0 + (0.085 * (jet[1] + 3985.0))
    relation = 0 if "jetty" in skip else (jet[0] - axis) / 3.5
    return np.r_[z, join / 0.85, relation]


def pack(v):
    poses, form, w, L, p, cam = blocks(v)
    xyz = world(poses, form)
    uv, dep = perspective(xyz, form, cam, wallpoints(w))
    return xyz, uv, dep


def soft(x):
    # square yields twice pseudo-Huber at a transition of 2 sigmas
    return x * np.sqrt(2 / (np.sqrt(1 + (x / 2) ** 2) + 1))


def residual(v, skip=(), sparse=False, omit=None, soften=True, plant=None, slip21=0.0):
    poses, form, w, L, p, cam = blocks(v)
    xyz, uv, dep = pack(v)
    out = [penalty(v, skip)]
    eligible = keep.copy()
    for k in skip:
        eligible &= photo_groups != k
    if sparse:
        eligible &= ~test_photo
    if omit is not None:
        eligible &= ~omit
    dif = uv - obs
    out.append((dif[eligible] / weights[eligible, None]).ravel())
    for key in sat:
        if source(key) in skip or key in skip:
            continue
        roofs, shore = sat_pred(key, xyz, L, w)
        if key == "wv21" and slip21:
            ids, _, sigma, *_ = sat[key]
            match = which[ids] == idx["T"]
            roofs[match, 0] += slip21 / sigma[match]
        if sparse:
            roofs, shore = roofs[1::2], shore[1::2]
        out.extend((roofs.ravel(), shore))
    if "plan34" not in skip:
        a, b = plan_pred(p, xyz, w)
        if sparse:
            a, b = a[1::2], b[1::2]
        out.extend((a.ravel(), b))
    for k, row in sheet_errors(form).items():
        if k not in skip:
            out.append(row)
    out.append(np.minimum(dep[eligible] - 1, 0) * 3)
    z = np.concatenate(out[1:])
    if plant is not None:
        z = z - plant
    return np.concatenate([out[0], soft(z) if soften else z])


test_photo = np.zeros(len(img), bool)
for k in names:
    a = np.where((photo_groups == k) & keep)[0]
    test_photo[a[::3]] = True
lower = orig - errs * 8
upper = orig + errs * 8
for k, seedrow in enumerate(seed):
    i = wc + k * 7
    lower[i + 2] = 0.5
    lower[i + 6] = 180
    upper[i + 6] = 9000
start = np.clip(start, lower + 1e-4, upper - 1e-4)
lower[ww + 5] = 2610.0
upper[ww + 5] = 2820.0
lower[ww + 6] = 1.0
upper[ww + 6] = 8.0


def fit(v0, skip=(), **kwargs):
    sol = least_squares(
        lambda v: residual(v, skip, **kwargs),
        v0,
        bounds=(lower, upper),
        x_scale="jac",
        max_nfev=130,
        ftol=3e-8,
    )
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol


def show(v):
    poses, form, w, L, p, cam = blocks(v)
    xyz, u, d = pack(v)
    print(
        "pose",
        poses.round(3),
        "form",
        form.round(3),
        "wall",
        w.round(3),
        "lean",
        L.round(3),
        "plan",
        p.round(4),
        sep="\n",
    )
    for k, c in zip(names, cam):
        use = (photo_groups == k) & keep
        err = np.linalg.norm((u - obs), axis=1)
        print(
            k,
            " ".join(str(round(float(a), 2)) for a in c),
            "median px",
            round(float(np.median(err[use])), 1),
            "max sigma",
            round(float(np.max((err / weights)[use])), 1),
        )
        print(
            " ".join(
                ikeys[i] + ":" + ",".join(map(str, np.rint(u[i] - obs[i]).astype(int)))
                for i in np.where(use & (err / weights > 3))[0]
            )
        )
    for key in sat:
        pos, line = sat_pred(key, xyz, L, w)
        ix, *_ = sat[key]
        print(
            key,
            np.round([np.sqrt(np.mean(x**2)) if x.size else 0 for x in (pos, line)], 2),
            " ".join(
                pointnames[ix[i]] + ":" + str(np.round(x, 1))
                for i, x in enumerate(pos)
                if max(abs(x)) > 2
            ),
        )
    a, b = plan_pred(p, xyz, w)
    print(
        "plan m",
        np.round(a * plan_error[: npn + 1, None], 1).T,
        np.round(b * plan_error[npn + 1 :], 1),
    )


landmarks = ["T.d0", "H.tSW", "C.nose", "M.capES", "Q.W", "D.NW"]
refs = loc(landmarks)


def lens_checks(v):
    xyz, uv, dep = pack(v)
    poses, f, w, _, _, c = blocks(v)
    assert np.isfinite(v).all() and min(dep[keep]) > 1
    assert len(set(r[:2] for r in data)) == len(data)
    assert all(a[4] > 0 for a in data)
    assert set(a[0] for a in data) == set([*names, *sat, "plan34", *sheets[:-1]])
    # Independent projection through square.py. Test both endpoints against
    # dense meshes, including the visible half of the cinema head.
    for i, k in enumerate(names):
        ids = np.where((photo_groups == k) & keep & ~iswall)[0]
        ordinary = np.setdiff1d(ids, ti)
        ref = project(c[i], xyz[ig[ordinary]], centres[i])[0]
        np.testing.assert_allclose(uv[ordinary], ref, atol=1e-7)
        for j in np.intersect1d(ti, ids):
            kino = ikeys[j].startswith("C.")
            angle = np.linspace(-0.5 * np.pi, 0.5 * np.pi, 8193) * (1 if kino else 2)
            radius = 8.20 * 0.93 * (1 + f[6] / 14.95) if kino else 4.08 + f[2]
            ring = radius * np.column_stack((np.sin(angle), np.cos(angle)))
            if kino:
                ring = np.einsum("ij,jk->ik", ring, R(poses[2, 2]))
            q = xyz[ig[j]] + np.column_stack((ring, 0 * angle))
            a = project(c[i], q, centres[i])[0]
            u = a[np.argmax(tangent[ikeys[j]] * a[:, 0])]
            np.testing.assert_allclose(u, uv[j], atol=0.08)
    pts = wallpoints(w)[2:, :2]
    assert np.max(np.abs(np.linalg.norm(np.diff(pts, axis=0), axis=1) - w[6])) < 0.1
    assert np.allclose(poses[:, 3], v[3:wf:4])


def rms(t):
    return np.sqrt(np.mean(np.sum(t * t, axis=-1)))


def size(t):
    return np.linalg.norm(t, axis=-1)


def plant_test(v, skip=()):
    # Move one building in *all* its data. Preserve the observed noise,
    # prior wall and camera guesses and all the other buildings.
    at = v.copy()
    at[idx["T"] * 4] += 0.9
    n = len(penalty(v))
    motion = (residual(at, skip, soften=False) - residual(v, skip, soften=False))[n:]
    assert np.count_nonzero(motion) > 40
    test = fit(v, skip=skip, plant=motion)
    delta = blocks(test.x)[0][:, :2] - blocks(v)[0][:, :2]
    assert size(delta).argmax() == idx["T"]
    assert size(delta[0] - [0.9, 0]) < 0.12 and max(size(delta[1:])) < 0.12
    return delta


def uncertainty(s):
    # Local linear scale given the choices of model, priors and weights.
    _, d, V = np.linalg.svd(s.jac, full_matrices=False)
    assert min(d) > 1e-9
    covroot = V / d[:, None]
    sig = np.sqrt((covroot**2).sum(0))
    return sig


def rigidity(a, b):
    a = a - a.mean(0)
    b = b - b.mean(0)
    # Best common rotation, preserving scale.
    u, _, vt = np.linalg.svd(a.T @ b)
    m = u @ vt
    assert np.linalg.det(m) > 0
    return a @ m - b


def row(*items):
    print(
        "| "
        + " | ".join(f"{p:.2f}" if isinstance(p, float) else str(p) for p in items)
        + " |"
    )


def title(name, *fields):
    print("\n## " + name + "\n")
    row(*fields)
    row(*["---"] * len(fields))


def previous_marks():
    # Compare to the earlier reader only after the square fit. Do not
    # run the archived camera calibration or import those coordinates.
    module = ast.parse(HERE.with_name("market40.py").read_text())
    return {
        n.targets[0].id: ast.literal_eval(n.value)
        for n in module.body
        if isinstance(n, ast.Assign)
        and getattr(n.targets[0], "id", None) in ("CAP", "RIMS", "BASES")
    }


def original_view(v):
    earlier = previous_marks()
    pose, form, _, _, _, cam = blocks(v)
    eye = cam[names.index("air40")]

    def project40(xyz):
        return project(eye, xyz, centres[names.index("air40")])[0]

    corners = project40(pack(v)[0][loc(["M." + k for k, *_ in earlier["CAP"]])])
    a = np.linspace(0.0, 2 * np.pi, 1441)
    e, n, _, z = pose[idx["M"]]
    curves = [corners]
    for _, r, h, *_ in earlier["RIMS"] + earlier["BASES"]:
        curves.append(
            project40(
                np.column_stack(
                    (
                        e + r * np.cos(a),
                        n + r * np.sin(a),
                        np.full_like(a, z + h * (1 + form[9] / 19.85)),
                    )
                )
            )
        )
    return curves


def market_check(t):
    original = previous_marks()
    corners, *curves = original_view(t)
    error = corners - np.array([r[1:] for r in original["CAP"]])
    print(
        f"\nAgainst the original four independent readings the withheld tower misses by {rms(error):.2f} px RMS, with mean ({error[:, 0].mean():+.2f}, {error[:, 1].mean():+.2f}) px. No image transform is applied."
    )
    title(
        "Withheld ring against the earlier marks",
        "Edge",
        "Left Δpx",
        "Right Δpx",
        "Near Δpx",
        "Far Δpx",
    )
    for (name, _, _, left, right, n, f), q in zip(original["RIMS"], curves):
        row(
            name,
            q[:, 0].min() - left,
            q[:, 0].max() - right,
            q[:, 1].max() - n,
            q[:, 1].min() - f if f is not None else "—",
        )


def withhold_market():
    """Omit every Mercato observation in the aerial, including centre and wing."""
    air = (photo_groups == "air40") & ~iswall & (which[ig] == idx["M"])
    edges = air & np.array([k.startswith("M.cap") for k in ikeys])
    assert edges.sum() == 4 and air.sum() == 6
    return air, edges, fit(start, omit=air).x


def report():
    s = fit(start)
    if np.any(s.active_mask):
        raise ArithmeticError("Fit pressed a bound")
    v = s.x
    lens_checks(v)
    pose, form, w, L, p, cam = blocks(v)
    xyz, uv, dep = pack(v)
    sd = uncertainty(s)
    sigpose, sigform, sigwall, siglean, _, _ = blocks(sd)
    base = xyz[refs, :2]
    keys = names + ["ge24", "wv21", "plan34"] + sheets
    tests = {k: (k,) for k in keys}
    tests.update(
        {
            "Both satellites": ("ge24", "wv21"),
            "Both palm views": ("car", "near"),
            "Both hotel views": ("hotel", "hotel23"),
            "Architects together": tuple(sheets),
            "Both satellite tower picks": ("geCap", "wvCap"),
        }
    )
    results = {}
    for k, skip in tests.items():
        trial = fit(v, skip)
        results[k] = trial.x
    vv = np.stack([blocks(results[k])[0] for k in keys])
    delta = vv - pose
    dist = size(delta[:, :, :2])
    ang = np.abs(delta[:, :, 2])
    print(
        "# Square trials · first independent run\n"
        if first_run
        else "# Square trials · AIAL Piazza added (--piazza)\n"
        if piazza
        else "# Square trials · excluding the obscured hotel corner\n"
    )
    print(
        "Generated by [square-joint.py](square-joint.py). See [the reading and qualifications](../square-joint.md) before using a number. Coordinates in metres. Turns in degrees."
    )
    title(
        "Sheet origins",
        "House",
        "E",
        "N",
        "Turn",
        "Level",
        "σ E",
        "σ N",
        "σ turn",
        "Worst drop m",
        "Worst drop °",
        "Source for m",
    )
    for i, k in enumerate(B):
        row(
            sites[k],
            *pose[i],
            *sigpose[i, :3],
            max(dist[:, i]),
            max(ang[:, i]),
            keys[dist[:, i].argmax()],
        )
    title(
        "Physical checks",
        "Point",
        "E",
        "N",
        "Z",
        "Height above grade",
        "Worst drop m",
        "Without satellites m",
    )
    newpoints = np.stack([pack(t)[0][refs, :2] for t in results.values()])
    spread = size(newpoints - base)
    for i, k in enumerate(landmarks):
        q = xyz[refs[i]]
        row(k, *q, q[2] - pose[i, 3], max(spread[: len(keys), i]), spread[len(keys), i])
    title(
        "Omit one source or group",
        "Omitted",
        *B,
        "RMS origins",
        "RMS six points",
        "RMS after rigid fit",
        "Drum m",
        "Hall turn Δ°",
    )
    for i, (k, t) in enumerate(results.items()):
        trial = blocks(t)[0]
        d = trial[:, :2] - pose[:, :2]
        x = newpoints[i]
        row(
            k,
            *size(d),
            rms(d),
            rms(x - base),
            rms(rigidity(x, base)),
            size(x[0] - base[0]),
            trial[0, 2] - pose[0, 2],
        )
    print(
        "\nColumns T to D give the displacement of the six sheet origins. The rigid comparison of the six points removes one common shift and turn, preserving scale. Only individual omissions enter the maxima above."
    )
    title(
        "Cameras",
        "Print",
        "Picks used",
        "E",
        "N",
        "Z",
        "Bearing",
        "Up",
        "Roll",
        "Lens px",
        "Median px",
        "RMS px",
        "Held n",
        "Held RMS px",
        "Worst point",
        "Miss px",
    )
    sparse = fit(v, sparse=True).x
    e = uv - obs
    held = pack(sparse)[1] - obs
    for k, c in zip(names, cam):
        mask = (photo_groups == k) & keep
        h = mask & test_photo
        worst = np.argmax(size(e) * mask)
        row(
            k,
            int(sum(mask)),
            *c,
            np.median(size(e[mask])),
            rms(e[mask]),
            int(sum(h)),
            rms(held[h]),
            ikeys[worst],
            size(e[worst]),
        )
    print(
        "\nHeld readings use every third active pick in each photograph with alternate satellite and plan marks omitted in the same run. Shared features, calibration weights and old priors remain."
    )
    title(
        "Aerial prediction with all market readings on that print excluded",
        "Model",
        "Four-corner RMS px",
        "Mean x px",
        "Mean y px",
        "Centre x px",
        "Centre y px",
        "Largest corner px",
    )
    air, edges, blind = withhold_market()
    blind2 = fit(v, omit=air).x
    assert max(size(pack(blind)[1][air] - pack(blind2)[1][air])) < 0.12
    for tag, t in [
        ("All", v),
        ("Withheld", blind),
        (
            "Withheld and no satellite cap",
            fit(start, omit=air, skip=("geCap", "wvCap")).x,
        ),
    ]:
        e = pack(t)[1] - obs
        row(
            tag,
            rms(e[edges]),
            *e[edges].mean(0),
            *e[air & (ig == pointnames.index("M.centre"))][0],
            max(size(e[edges])),
        )
    market_check(blind)
    title("Sea wall", "Station", "E", "N", "Top Z")
    for key, x in zip(np.array(ikeys)[iswall], wallpoints(w)):
        if key in ["W.main", "W.short", "W.p0", "W.p11", "W.p22"]:
            row(key, *x)
    print(
        f"\nNominal post pitch {w[6]:.3f} ± {sigwall[6]:.3f} m, rise {w[8]:.2f} ± {sigwall[8]:.2f} m. First post uncertainty in easting {sigwall[5]:.2f} m. At E2740 the edge is N{water(2740.0, w):.2f} ± {sigwall[0]:.2f} m."
    )
    title("Shape offsets", "Variable", "Offset m", "Local σ m")
    for k, value, sig in zip(
        (
            "Drum local x",
            "Drum local y",
            "Drum radius",
            "Drum top",
            "Hotel width",
            "Hotel tower rise",
            "Cinema span",
            "Cinema reach",
            "Cinema roof",
            "Mercato height",
            "Hall roof",
            "Hotel roof",
            "Shops roof",
            "Customs roof",
            "Hotel depth over width",
            "Hotel frontage",
            "Lost wing",
        ),
        form,
        sigform,
    ):
        row(k, value, sig)
    title("Satellite solution", "Variable", "Value", "Local σ")
    for k, value, rel in zip(
        [
            "2024 E lean",
            "2024 N lean",
            "2021 E correction",
            "2021 N correction",
            "2021 E lean",
            "2021 N lean",
        ],
        L,
        siglean,
    ):
        row(k, f"{value:.3f}", f"{rel:.3f}")
    print(
        f"\nJanuary plan at (1300,1150) maps to E{p[0]:.2f} N{p[1]:.2f}, {p[2]:.5f} m/px, {p[3]:.3f}° after reversing y."
    )
    title(
        "A 0.90 m error planted in the town hall observations",
        "House",
        "Recovered E m",
        "Recovered N m",
    )
    for k, x in zip(B, plant_test(v)):
        row(k, *x)
    if not first_run:
        skip = ("ge24", "wv21", "plan34", *sheets)
        optical = fit(v, skip=skip).x
        moved = plant_test(optical, skip)
        relative = moved[0] - moved[1:].mean(0)
        title(
            "Planted shift with photographs alone",
            "House",
            "Recovered E m",
            "Recovered N m",
        )
        for k, x in zip(B, moved):
            row(k, *x)
        print(
            f"\nRelative to the mean movement of the other five, the hall moves {relative[0]:+.3f} m east and {relative[1]:+.3f} m north. No satellites, town plan or dimension ratios enter this run. Shape and weak datum priors remain."
        )
    contaminated = fit(v, slip21=0.9).x
    d = blocks(contaminated)[0][:, :2] - pose[:, :2]
    print(
        f"\nWith a different error of +0.90 m east in the 2021 town hall picks alone, the hall moves {d[0, 0]:+.2f} m east and {d[0, 1]:+.2f} m north. The largest movement elsewhere is {size(d[1:]).max():.2f} m."
    )


if __name__ == "__main__":
    if "--diagnose" in sys.argv:
        show(fit(start).x)
    else:
        report()
