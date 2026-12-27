"""Five sealed roof readings. The run takes no model or comparison table.
Use --write to update the tracked arithmetic. Default checks the CSV.
--inspect creates only a local HTML overlay for the original Wayback tiles.
"""

from pathlib import Path
import csv
import io
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[5]
ground = runpy.run_path(str(HERE.with_name("roof-wings.py")))["ground"]
SHIFT = np.array([0.36, 1.84])
# Pixel edges from the NW boundary of z18 150621 / 101914, right and down.
# The wall toe is indistinct. Test the two trials separately before averaging.
# Regina south end uses the lower cornice at z=9.50, street at -0.49.
PAIRS = [
    ("tower S", (1273.0, -66.5), (1269.5, -44.0), 19.85),
    ("Regina S", (988.0, -517.0), (986.0, -507.0), 9.99),
]


def measure(top, base, height):
    if height <= 0:
        raise ValueError("Height must be positive")
    return (np.array(ground(top)) - ground(base)) / height


INDIVIDUAL = np.array([measure(*p[1:]) for p in PAIRS])
LEAN = INDIVIDUAL.mean(0)
# Alternative endpoints at the last dark pixels, before the pale band.
# Use them for sensitivity, not as a second satellite view.
SHADOW = np.array(
    [
        measure((1267.7, -65.0), (1262.8, -49.1), 19.85),
        measure((974.4, -511.5), (972.5, -505.3), 9.99),
    ]
)
# Allow even the lower of the two individual alternatives. Heights separate.
DL = 0.23
assert np.linalg.norm(SHADOW - LEAN, axis=1).max() < DL

# z, dz, additional allowance for the step from eave to wall, then roof picks.
# Pixel 0 is the upper left EDGE. Central and north reader indices add half a pixel.
# These are selected visible fragments. No regularising, snapping, or mirror copies.
ROOFS = {
    "hall north": (
        9.60,
        1.0,
        0.40,
        [
            ("NW", 1145, -18, 3),
            ("NE soft", 1185, -21, 4),
            ("SE seam inferred", 1188, -5, 5),
            ("SW seam inferred", 1149, 1, 5),
        ],
    ),
    "hall centre": (
        9.60,
        1.0,
        0.40,
        [
            ("NW seam", 1150, 32, 3),
            ("NE to curve", 1186, 27, 3),
            ("SE tangent", 1197, 43.5, 2),
            ("SW", 1153, 53, 2),
        ],
    ),
    "hall round": (12.8, 1.0, 0.50, [("centre", 1192, 23, 2)]),
    "hall west patch": (
        9.6,
        1.5,
        0.50,
        [
            ("NW", 1111, 5.5, 2),
            ("NE", 1142.5, -1, 2),
            ("SE", 1145.5, 18, 3),
            ("SW", 1118, 26, 3),
        ],
    ),
    "hotel tower": (
        13.96,
        1.0,
        0.45,
        [
            ("NW", 1241.5, 17.5, 1.5),
            ("NE", 1260, 15, 2),
            ("SE extrapolated", 1263, 32.5, 3),
            ("SW", 1245, 35.5, 1.5),
        ],
    ),
    "warehouse": (
        7.86,
        1.0,
        0.60,
        [
            ("NW hidden band", 365.5, 170, 14),
            ("NE hidden band", 395.5, 165, 14),
            ("SE", 424, 313, 2),
            ("SW", 389, 318, 2),
            ("light cover W", 381, 268, 2),
            ("light cover E", 417, 263, 3),
        ],
    ),
    "workers 12": (
        9.10,
        1.0,
        0.33,
        [
            ("NW", 741, 39, 3),
            ("NE", 786, 22, 3),
            ("SE inferred", 794, 50, 5),
            ("SW inferred", 752, 67.5, 5),
        ],
    ),
    "palazzina 09": (
        7.60,
        1.0,
        0.45,
        [
            ("NW", 1615.5, -512.1, 1.5),
            ("NE", 1633.8, -520.9, 1.5),
            ("white patch SE", 1640.5, -502.5, 2),
            ("white patch SW inferred", 1622, -495.5, 3),
        ],
    ),
}


def reduce(xy, z, lean=LEAN, shift=SHIFT):
    return np.array(xy) + shift - z * np.asarray(lean)


def tests():
    # A planted vertical at a known toe must return to its ground point, not the raw roof.
    toe = np.array([2432.0, -3690.0])
    slope = np.array([0.085, 0.51])
    fake = toe - SHIFT + 11 * slope
    assert np.allclose(reduce(fake, 11, slope), toe)
    assert np.allclose(reduce(fake, 11, slope, 2 * SHIFT) - toe, SHIFT)
    assert np.linalg.norm(reduce(fake, 0, slope) - toe) > 5.0
    p = np.array([1100, -10])
    assert np.allclose(measure(p, p, 10), 0)
    assert measure(p + [0, -10], p, 10)[1] > 0.47
    assert measure(p + [10, 0], p, 10)[0] > 0.47
    try:
        measure(p, p, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero height accepted")
    assert len(
        {(obj, k) for obj, (_, _, _, points) in ROOFS.items() for k, *_ in points}
    ) == sum(len(q[-1]) for q in ROOFS.values())


def table():
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        "roof,point,u,v,pick_px,z_m,dz_m,raw_E,raw_N,toe21_E,toe21_N,aligned_E,aligned_N,local_allowance_m,shadow_toe_E,shadow_toe_N".split(
            ","
        )
    )
    for name, (z, dz, overhang, picks) in ROOFS.items():
        for mark, u, v, r in picks:
            raw = np.array(ground((u, v)))
            foot = reduce(raw, z)
            local = 0.48 * r + np.linalg.norm(LEAN) * dz + (z + dz) * DL + overhang
            w.writerow(
                [
                    name,
                    mark,
                    u,
                    v,
                    r,
                    z,
                    dz,
                    *[
                        f"{x:.2f}"
                        for x in [
                            *raw,
                            *(foot - SHIFT),
                            *foot,
                            local,
                            *reduce(raw, z, SHADOW.mean(0)),
                        ]
                    ],
                ]
            )
    return f.getvalue()


def inspect():
    folder = ROOT / "work/broof"
    folder.mkdir(parents=True, exist_ok=True)
    s = [
        '<!doctype html><meta charset="utf-8"><title>2021 picks</title><style>body{font:15px system-ui}.tile{position:absolute;image-rendering:pixelated}.box{position:relative;overflow:hidden}svg{position:absolute;inset:0}#off:checked~.box svg{display:none}</style><input type=checkbox id=off>Hide marks'
    ]
    for name, (z, dz, out, picks) in ROOFS.items():
        us, vs = map(np.array, zip(*[q[1:3] for q in picks]))
        a, b = int(us.min()) - 20, int(vs.min()) - 20
        w, h = int(us.max()) - a + 21, int(vs.max()) - b + 21
        s.append(
            f'<h3>{name}</h3><div class="box" style="width:{5 * w}px;height:{5 * h}px">'
        )
        for x in range(a // 256, (a + w - 1) // 256 + 1):
            for y in range(b // 256, (b + h - 1) // 256 + 1):
                filename = f"18-{101914 + y}-{150621 + x}.jpg"
                paths = (
                    ROOT / "work" / path / filename
                    for path in ("quay21", "wings", "broof")
                )
                tile = next((p for p in paths if p.is_file()), None)
                if tile is None:
                    raise FileNotFoundError(filename)
                s.append(
                    f'<img class="tile" src="../{tile.parent.name}/{tile.name}" width=1280 height=1280 style="left:{(256 * x - a) * 5}px;top:{(256 * y - b) * 5}px">'
                )
        s.append(f'<svg width="{5 * w}" height="{5 * h}" viewBox="{a} {b} {w} {h}">')
        for mark, u, v, r in picks:
            s.append(
                f'<circle cx="{u}" cy="{v}" r="{r}" fill="none" stroke="#c21d0d" stroke-width=".31"><title>{mark}</title></circle>'
            )
        s.append("</svg></div>")
    (folder / "check.html").write_text("".join(s))


if __name__ == "__main__":
    tests()
    print("Tower and Regina, EN per m", INDIVIDUAL.round(4), "mean", LEAN.round(4))
    for name, (z, dz, edge, ps) in ROOFS.items():
        a = np.array([ground(p[1:3]) for p in ps[:4]])
        print(
            name,
            "mean of selected marks",
            reduce(a.mean(0), z).round(2),
            "spans",
            np.linalg.norm(a - np.roll(a, 1, axis=0), axis=1).round(2),
        )
    print("Court diagnostic", reduce([2732.83, -3840.23], 8.23).round(3))
    tracked = HERE.with_suffix(".csv")
    if "--write" in sys.argv:
        tracked.write_text(table())
    if tracked.read_text() != table():
        raise RuntimeError("Recorded reduction changed")
    if "--inspect" in sys.argv:
        inspect()
