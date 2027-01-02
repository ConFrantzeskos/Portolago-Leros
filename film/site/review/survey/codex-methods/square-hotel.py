"""Discriminate two proposed sizes on the same free cameras and held marks."""

from pathlib import Path
import runpy
import numpy as np
from scipy.optimize import least_squares

a = runpy.run_path(str(Path(__file__).with_name("square-joint.py")))
roof_ids = a["loc"](["H.tSW", "H.tSE", "H.tNE", "H.tNW", "T.d0"])
ix = a["wf"] + 4
aspect = a["wf"] + 14
corner = np.array(a["ikeys"])
tower = np.char.startswith(corner, "H.t")
trim = tower & ~np.isin(corner, ["H.tSW", "H.tSE", "H.tNE", "H.tNW"])
square_h = (a["photo_groups"] == "square") & tower
hold = square_h & np.isin(corner, ["H.tSW", "H.tSE"])
hidden = square_h & (corner == "H.tNE")
assert hidden.sum() == 1 and hold.sum() == 2


def solve(x, width=None, skip=(), omit=None, gap=None):
    # A square tower for every width in this trial. A change of width
    # acts about the tower centre. Let cameras, levels, dimensions,
    # rotations, lean and placements adjust in every run.
    assert not a["keep"][hidden].any()
    x = x.copy()
    free = np.ones(len(x), bool)
    free[aspect] = False
    x[aspect] = 0
    if width is not None:
        free[ix] = False
        x[ix] = width - 8.50

    def cost(y):
        x[free] = y
        z = a["residual"](x, skip, omit=omit)
        # Strip the inherited prior on the tower width, including at
        # the fixed values. Preserve the same weights in each profile.
        z[ix] = 0
        if gap is not None:
            z = np.append(z, (distances(x)[0] - gap) / 0.004)
        return z

    s = least_squares(
        cost,
        x[free],
        bounds=(a["lower"][free], a["upper"][free]),
        x_scale="jac",
        ftol=2e-8,
        max_nfev=150,
    )
    if not s.success or np.any(s.active_mask):
        raise ValueError((s.message, np.where(s.active_mask)))
    x[free] = s.x
    if gap is not None:
        assert abs(distances(x)[0] - gap) < 0.002
    return s.cost, x


def distances(v):
    poses, f, *_ = a["blocks"](v)
    pts = a["world"](poses, f)[roof_ids, :2]
    return np.array(
        [np.linalg.norm(pts[:4].mean(0) - pts[4]), np.linalg.norm(pts[0] - pts[4])]
    )


def check(v):
    xy = a["pack"](v)[1]
    x = xy[hold]
    assert list(corner[hold]) == ["H.tSW", "H.tSE"]
    return np.array(
        [x[1, 0] - x[0, 0], a["rms"](x - a["obs"][hold]), xy[hidden, 0].item() - 530]
    )


def spanned(q):
    sides = np.linalg.norm(q - np.roll(q, 1, axis=-2), axis=-1)
    return 0.5 * (sides[..., 1] + sides[..., 3]), 0.5 * (sides[..., 0] + sides[..., 2])


def overhead(v):
    # Use the centroid of the coping corners and the picked drum centre.
    _, _, _, lean, *_ = a["blocks"](v)
    z = a["pack"](v)[0][roof_ids, 2] - a["anchors"][a["which"][roof_ids], 3]
    rng = np.random.default_rng(2026)
    for k, slope in [("ge24", lean[:2]), ("wv21", lean[4:])]:
        ids, q, sig, *_ = a["sat"][k]
        ii = [list(ids).index(i) for i in roof_ids]
        points = q[ii] - z[:, None] * slope
        # Same translation cancels. Perturb by the adopted per-pick
        # scale with lean and height held fixed, for sensitivity only.
        vals = points + sig[ii, None] * rng.normal(size=(20000, 5, 2))
        X, Y = spanned(vals[:, :4])
        spans = np.array(spanned(points[:4]))
        d = np.linalg.norm(points[:4].mean(0) - points[4])
        draws = np.linalg.norm(vals[:, :4].mean(1) - vals[:, 4], axis=1)
        print(
            k,
            "two spans and local spread",
            np.round(spans, 2),
            np.round([X.std(), Y.std()], 2),
            "centre separation",
            round(d, 2),
            round(draws.std(), 2),
        )


def run():
    v = a["fit"](a["start"]).x
    overhead(v)
    print(
        "baseline, then corrected survey (centre to centre, drum to SW)",
        distances(a["orig"]).round(3),
        distances(v).round(3),
    )
    print(
        "group · width · increase in cost · centre span · corner span · square front px · two visible corners RMS px · predicted NE beyond x=530"
    )
    together = np.isin(a["photo_groups"], ["square", "near", "car", "parade"])
    for label, skip, mask in [
        ("full", (), None),
        ("outlines", (), trim),
        ("no satellite", ("ge24", "wv21"), None),
        ("no pair views", (), together),
        ("no close hotel prints", ("hotel", "hotel23"), None),
        ("no close or palm prints", ("hotel", "hotel23", "near", "car"), None),
        ("no disputed canopy ends", (), corner == "C.canW"),
        ("no direct width drawings", ("aial22", "pencil28"), None),
        ("hold square tower", (), square_h),
    ]:
        best, y = solve(v, skip=skip, omit=mask)
        for width in (None, 7.30, 8.50):
            cost, t = (
                (best, y) if width is None else solve(y, width, skip=skip, omit=mask)
            )
            assert cost >= best - 0.001
            print(
                label,
                " ".join(
                    f"{val:.3f}"
                    for val in [
                        8.5 + t[ix],
                        cost - best,
                        *distances(t),
                        *(check(t) if mask is not together else []),
                    ]
                ),
                flush=True,
            )
    target = distances(a["orig"])[0]
    best, y = solve(v)
    for value in [target, target + 1.3]:
        cost, t = solve(y, gap=value)
        print(
            "fixed centre span",
            value.round(3),
            "increase in cost",
            round(cost - best, 2),
            "width",
            round(8.5 + t[ix], 3),
            "fitted px",
            check(t).round(2),
        )


if __name__ == "__main__":
    run()
