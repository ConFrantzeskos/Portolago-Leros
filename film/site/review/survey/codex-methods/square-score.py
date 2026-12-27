"""Score the primary trial, without using any target as a camera observation.
Use --overlay to write a local inspection page to the ignored work directory.
No photograph or model is modified or copied. Run on the revision of the test.
"""

from hashlib import sha256
import sys
import numpy as np
from square import HERE, controls, solve, targets, project, world

# Keeper's picks, independent of all model readings. The named indices refer
# to the order of square.targets in 7f719d8. Half widths are reading errors.
HELD = [
    ("H2", 0, 374, 160, 2, 1.5),
    ("H1", 1, 450, 151, 2, 1),
    ("H6", 12, 497, 176, 1.5, 1.5),
    ("C1", 8, 526, 57, 1.5, 3),
    ("C7", 15, 478, 225, 3, 2),
    ("C5", 17, 796, 224, 2, 2),
]
ROOT = HERE.parents[5]
PHOTO = ROOT / "film/site/archive/square.jpg"


def edges(p, uv):
    # Only the edges on trial. Apply the production transforms in square.world.
    paths = [uv[[0, 1, 2]], uv[[0, 4]], uv[[1, 5]], uv[[2, 6]]]
    a = np.linspace(0, 2 * np.pi, 65)
    circle = [(35.92, 2.05 + 0.362 * np.cos(t), 12.45 + 0.362 * np.sin(t)) for t in a]
    paths.append(project(p, world("hotel", circle))[0])

    def arc(radius, z, angle):
        return world(
            "cinema",
            [(-7.94 + radius * np.sin(t), 32 + radius * np.cos(t), z) for t in angle],
        )

    dome = arc(8.20, 11.80, np.linspace(np.pi / 2, -np.pi / 2, 1801))
    rim = project(p, dome)[0]
    assert np.linalg.norm(rim[np.argmin(rim[:, 0])] - uv[8]) < 0.001
    paths.extend([rim, project(p, arc(9.60, 4.55, np.linspace(0.635, -0.635, 181)))[0]])
    # The wall tangent can move with row. Subsample every 10 cm.
    side = arc(8.04, 0, np.linspace(np.pi / 2, -np.pi / 2, 721))
    wall = []
    for h in np.linspace(0, 11.46, 116):
        curve, _ = project(p, side + [0, 0, 0.93 * h])
        wall.append(curve[np.argmin(curve[:, 0])])
    paths.append(np.array(wall))
    return paths


def overlay(p, uv):
    # Image coordinates refer to pixel centres. No crop, no scaling or photo output.
    out = ROOT / "work/square-masks"
    out.mkdir(exist_ok=True, parents=True)
    page = out / "check.html"
    layer = "".join(
        '<polyline points="' + " ".join(f"{x:.3f},{y:.3f}" for x, y in path) + '"/>'
        for path in edges(p, uv)
    )
    marks = "".join(f'<circle cx="{u}" cy="{v}" r="3"/>' for _, _, u, v, _, _ in HELD)
    page.write_text(f"""<!doctype html><meta charset="utf-8"><title>Square · blind trial 7f719d8</title>
<style>body{{margin:0;font:15px system-ui}}.stage{{position:relative;width:832px;height:412px}}svg{{position:absolute;inset:0}}
#hide:checked ~ .stage svg, #picks:not(:checked) ~ .stage circle{{display:none}}</style>
<input id="hide" type="checkbox"><label for="hide">Photograph alone</label>
<input id="picks" type="checkbox"><label for="picks">Keeper’s marks</label>
<div class="stage"><img width="832" height="412" src="../../film/site/archive/square.jpg" alt="The square, about 1938–40">
<svg width="832" height="412" viewBox="-.5 -.5 832 412" fill="none">
<g stroke="#eee" stroke-width="2">{layer}</g><g stroke="#333" stroke-width=".9">{layer}</g>
<g stroke="#ba2100" stroke-width="1.1">{marks}</g></svg></div>
Hotel tower, upper light, cinema lip, wall and canopy only. Lines continue through obstructions.<br>
No fit to either building. This camera fails the photograph.</html>""")
    print(page.relative_to(ROOT))


def main():
    assert (
        sha256(PHOTO.read_bytes()).hexdigest()
        == "934995511b9bd1fa631fc5286dc0ecefe48426394b2e8bc1070151290d540541"
    )
    xyz, obs, fit = controls()
    p = solve(xyz[fit], obs[fit])
    assert np.allclose(
        p,
        [2783.942, -3955.626, 2.905, 304.685, 4.948, 1.313, 1383.852],
        atol=0.002,
        rtol=0,
    ), "Controls or model changed. Replay the original checkout."
    pos, uv, depth = targets(p)
    assert np.allclose(
        uv[[0, 1, 8]],
        [[404.01, 146.62], [499.50, 137.09], [783.4, 24.26]],
        atol=0.02,
        rtol=0,
    )
    print("ID u v  du dv  radius px  depth m  transverse m  reading half-diagonal m")
    for label, i, u, v, du, dv in HELD:
        diff = uv[i] - [u, v]
        length = np.linalg.norm(diff)
        scale = depth[i] / p[6]
        print(
            label,
            *np.round(
                [
                    *uv[i],
                    *diff,
                    length,
                    depth[i],
                    length * scale,
                    np.hypot(du, dv) * scale,
                ],
                3,
            ),
        )
    # C1 measures the widest profile, while the frozen target uses the upper lip.
    # Bound this definition issue by checking the rounded moulding as well.
    w = edges(p, uv)
    print(
        "Full upper lip and canopy, minimum u",
        *[round(float(path[:, 0].min()), 2) for path in w[5:7]],
    )
    assert np.allclose(w[6][[0, -1]], uv[[15, 17]], atol=0.001, rtol=0)
    prof = []
    for a in np.linspace(0, np.pi, 13):
        radius = 8.20 + 0.155 * np.sin(a)
        line = world(
            "cinema",
            [
                (
                    -7.94 + radius * np.sin(t),
                    32 + radius * np.cos(t),
                    11.645 - 0.155 * np.cos(a),
                )
                for t in np.linspace(np.pi / 2, -np.pi / 2, 1801)
            ],
        )
        prof.append(project(p, line)[0])
    curve = np.vstack(prof)
    print("Check only, projecting roll", curve[np.argmin(curve[:, 0])])
    if "--overlay" in sys.argv:
        overlay(p, uv)


if __name__ == "__main__":
    main()
