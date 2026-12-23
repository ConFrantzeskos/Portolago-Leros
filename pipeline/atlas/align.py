"""Ground-plane alignment and residuals. Rebuild with Python 3.10 or later."""

from math import dist, sqrt, cos, sin, radians
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grid import utm

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/atlas"


def projective(a):
    """Least squares, eight coefficients, local coordinates centred for conditioning."""
    A = []
    B = []
    for u, v, x, y in a:
        u, v = (u - 300) / 200, (v - 250) / 200
        x -= 2800
        y += 3900
        A.extend(
            [[u, v, 1, 0, 0, 0, -x * u, -x * v], [0, 0, 0, u, v, 1, -y * u, -y * v]]
        )
        B.extend([x, y])
    T = list(zip(*A))

    def dot(p, q):
        return sum(i * j for i, j in zip(p, q))

    R = [[dot(p, q) for q in T + [B]] for p in T]
    for i in range(8):
        k = max(range(i, 8), key=lambda j: abs(R[j][i]))
        R[i], R[k] = R[k], R[i]
        row = R[i] = [x / R[i][i] for x in R[i]]
        for j in range(8):
            if j != i:
                R[j] = [x - R[j][i] * y for x, y in zip(R[j], row)]
    a, b, c, d, e, f, g, h = [r[-1] for r in R]

    def P(u, v):
        u, v = (u - 300) / 200, (v - 250) / 200
        w = g * u + h * v + 1
        return [(a * u + b * v + c) / w + 2800, (d * u + e * v + f) / w - 3900]

    return P


def similarity(A):
    """Reflect image y, then fit uniform scale, rotation and translation."""
    Z = [(complex(u, -v), complex(x, y)) for u, v, x, y in A]
    z0, w0 = [sum(col) / len(Z) for col in zip(*Z)]
    s = sum((z - z0).conjugate() * (w - w0) for z, w in Z) / sum(
        abs(z - z0) ** 2 for z, w in Z
    )

    def S(u, v):
        f = (complex(u, -v) - z0) * s + w0
        return [f.real, f.imag]

    return S


def coordinates(x, y):
    """Invert the same projection used by the atlas. Output is longitude first."""
    a, b = 26.85, 37.13
    for _ in range(6):
        u, v = utm(a, b)
        a += (x - u) / 88850
        b += (y - v) / 110990
    assert dist(utm(a, b), (x, y)) < 0.001
    return [round(a, 7), round(b, 7)]


def compare():
    picks = json.loads((DATA / "controls.json").read_text())
    views = json.loads((DATA / "views.json").read_text())
    report = {}
    for key in ["aerial", "plan", "later"]:
        group = picks[key]
        controls = group["controls"]
        rows = [v["pixel"] + v["xy"] for v in controls if v["role"] == "fit"]
        solve = projective if key == "aerial" else similarity
        F = solve(rows)

        def residual(row):
            return dist(F(*row[:2]), row[2:])

        def position(p):
            return [round(t, 2) for t in F(*p)]

        report[key] = {
            "fit_rmse_m": round(
                sqrt(sum(residual(r) ** 2 for r in rows) / len(rows)), 2
            ),
            "observations": {
                k: position(p) for k, p in group.get("observations", {}).items()
            },
            "errors_m": {
                v["label"]: round(residual(v["pixel"] + v["xy"]), 2) for v in controls
            },
            "leave_one_fit_out_m": [
                round(dist(solve(rows[:i] + rows[i + 1 :])(*r[:2]), r[2:]), 2)
                for i, r in enumerate(rows)
            ],
        }
        if key == "later":
            housing = []
            for i, (pixel, no) in enumerate(zip(group["housing"], group["labels"]), 1):
                ref = f"{i:02}"
                centre = [
                    round(sum(a) / 2, 2) for a in list(zip(*views[ref]["bounds"]))[:2]
                ]
                loc = position(pixel)
                housing.append(
                    dict(
                        plate=ref,
                        plan_label=no,
                        reading=loc,
                        model=centre,
                        offset_m=round(dist(loc, centre), 2),
                    )
                )
            report[key]["housing"] = housing
    p = list(report["aerial"]["observations"].values())
    s = list(report["plan"]["observations"].values())
    report["comparison"] = {
        "D3_centre_difference_m": round(dist(p[0], s[0]), 2),
        "D3_rear_chord_m": round(dist(p[1], p[2]), 2),
        "municipio_end_difference_m": round(dist(p[3], s[3]), 2),
    }
    return report


def sites():
    # Anchor and size are rounded working choices, never cadastral corners.
    return [
        dict(
            key="X4",
            title="Villa Apostolidi",
            event="wartime loss",
            xy=[2476, -4029],
            radius_m=30,
            angle=128,
            scale=1,
            pivot=[-6.425, 0],
            evidence="Vasilissa Olga memorial and round landing. Heading inferred.",
            source="https://atheatileros.com/italike-leskhe-axiomatikon",
        ),
        dict(
            key="22W",
            title="Municipio · seaward wing",
            event="wartime loss",
            xy=[2669, -3915],
            radius_m=17,
            angle=11,
            scale=1,
            pivot=[0, 0],
            evidence="Piazza arcade and two storeys. Indicative mass and bays.",
            source="https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=287",
        ),
        dict(
            key="T",
            title="TEMI · tobacco warehouse",
            event="bombed then demolished",
            xy=[2782, -3846],
            radius_m=25,
            angle=None,
            scale=None,
            pivot=None,
            evidence="Opposite the market, around the National Bank. Area only.",
            source="https://lerosisland.gr/en/listings/istorikos-tourismos/",
        ),
        dict(
            key="D3",
            title="Casa del Balilla",
            event="postwar demolition",
            xy=[2877, -3905],
            radius_m=18,
            angle=-101.5,
            scale=0.65,
            pivot=[0, 1.35],
            evidence="Two rear bays, west arcade and plan symbol 59. Size inferred.",
            source="https://dspace.lib.ntua.gr/xmlui/bitstream/handle/123456789/7998/aslanidid_purgospita.pdf?sequence=1#page=74",
        ),
    ]


def project(site, p):
    x, y = site["xy"]
    a = radians(site["angle"])
    k = site["scale"]
    u, v = [i - j for i, j in zip(p, site["pivot"])]
    return [x + k * (u * cos(a) - v * sin(a)), y + k * (v * cos(a) + u * sin(a))]


def shapes(site):
    # Evocative symbols for the map, in local model axes.
    key = site["key"]
    if key == "T":
        return []
    outline = {
        "X4": [
            (-12.65, -5.65),
            (15.4, -5.65),
            (15.4, 4.9),
            (-0.2, 4.9),
            (-0.2, 5.65),
            (-12.65, 5.65),
        ],
        "22W": [(-8.5, -9.9), (8.5, -9.9), (8.5, 9.9), (-8.5, 9.9)],
        "D3": [
            (-16.6, 1),
            (-16.6, -9.1),
            (-15.6, -11.7),
            (-12.9, -12.8),
            (8.2, -12.8),
            (8.2, -11),
            (16.6, -11),
            (16.6, 15.5),
            (1, 15.5),
            (1, 11.7),
            (-14.8, 11.7),
            (-14.8, 1),
        ],
    }
    return [project(site, p) for p in outline[key]]


def geo():
    features = []
    for site in sites():
        props = {k: v for k, v in site.items() if k not in ("pivot", "xy")}
        props.update(
            east_m=site["xy"][0],
            north_m=site["xy"][1],
            status="hypothesis",
            notes="Search radius for comparison only. No historic boundaries.",
            study="https://confrantzeskos.github.io/Portolago-Leros/drawings.html#site-"
            + site["key"],
        )
        features.append(
            dict(
                type="Feature",
                id=site["key"],
                properties=props,
                geometry=dict(type="Point", coordinates=coordinates(*site["xy"])),
            )
        )
    return dict(
        type="FeatureCollection",
        name="Portolago · possible sites of lost buildings",
        features=features,
    )


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    (DATA / "alignment.json").write_text(dump(compare()))
    (DATA / "lost-sites.geojson").write_text(dump(geo()))
    print(compare()["comparison"])
