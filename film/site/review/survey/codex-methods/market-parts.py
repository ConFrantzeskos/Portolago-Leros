"""Inspect existing Mercato mesh components with Blender's Python, without rendering.
Use the saved .blend as the argument to measure and cache the working data locally.
With no argument, read the ignored work cache and report the gate tests.
"""

from pathlib import Path
import sys
import runpy
import numpy as np

HERE = Path(__file__).resolve()
OUT = HERE.parents[5] / "work/market-edges"


def measure(path):
    market, deps, vertices = runpy.run_path(str(HERE.with_name("market-shell.py")))[
        "load_market"
    ](path)
    used = {}
    for obj in sorted(market.all_objects, key=lambda o: o.name):
        name = obj.name.removeprefix("16 • ")
        if (
            obj.type != "MESH"
            or obj.hide_render
            or not any(
                part in name
                for part in (
                    "East side of the 1930s",
                    "East • court  /  12",
                    "North • roof  /  12",
                    "folded iron gate",
                    "Gate irons",
                    " • long east window",
                    "projecting roof plate",
                    "Line • Terracotta • rolled coping",
                    "Court • red rounded drip",
                    "Court • oculus cap",
                    "outer_shop_canopy",
                    "outer canopy • retained",
                    "circular_riser",
                    "East • court  /  frames",
                    "T1  /  ",
                )
            )
        ):
            continue
        ev = obj.evaluated_get(deps)
        xyz = vertices(obj)
        mesh = ev.data
        assert len(xyz) == len(mesh.vertices)
        # The evaluated faces, including edges bevelled in the saved file.
        for slot, mat in enumerate(mesh.materials):
            polys = [poly for poly in mesh.polygons if poly.material_index == slot]
            if not polys:
                continue
            parent = {}

            def find(i):
                while parent.setdefault(i, i) != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i

            for f in polys:
                root = find(f.vertices[0])
                for j in f.vertices[1:]:
                    parent[find(j)] = root
            groups = {}
            for i in parent:
                groups.setdefault(find(i), []).append(i)
            label = name + " | " + mat.name
            print(label, len(parent), "components", len(groups))
            for j, ids in enumerate(
                sorted(groups.values(), key=lambda group: min(group))
            ):
                key = label + " | " + str(j)
                assert key not in used, key
                used[key] = xyz[ids]
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUT / "parts.npz",
        **{"p" + str(i): v for i, v in enumerate(used.values())},
        labels=np.array(list(used)),
    )


def read_parts():
    with np.load(OUT / "parts.npz", allow_pickle=False) as a:
        return {str(label): a[f"p{i}"] for i, label in enumerate(a["labels"])}


def group(parts, *keys):
    return [p for label, p in parts.items() if all(key in label for key in keys)]


def opening(ivory, axis):
    # Keep the two jambs, exclude the lintel. Measure above the stone feet.
    uprights = sorted(
        (v for v in ivory if np.ptp(v[:, 2]) > 2.5), key=lambda v: np.mean(v[:, axis])
    )
    if len(uprights) != 2:
        raise ValueError("Cannot find a pair of gate posts")
    return uprights[1][:, axis].min() - uprights[0][:, axis].max()


def tests():
    left = np.array([[-2.4, 0.0, 0.0], [-2, 0.3, 3.2]])
    right = left * [-1, 1, 1]
    header = np.array([[-2.4, 0.0, 3.1], [2.4, 0.3, 3.2]])
    for d in (0.0, 0.25, -0.19):
        assert np.isclose(opening([right + [d, 0, 0], header, left], 0), 4 + d)
    try:
        opening([left, header], 0)
    except ValueError:
        pass
    else:
        raise ValueError("Accepted a missing gate post")


def gates(parts):
    # Millimetres on det-05. Add only the chain on the moving leaf.
    narrow = sum((30, 600, 30, 560, 30, 600, 30)) / 1000
    broad = sum((30, 560, 30, 560, 30, 560, 30, 155, 140)) / 1000
    assert np.allclose([narrow, broad], [1.88, 2.095])
    print(
        "KAAF leaves, leaf plus grille MK.4, tip above threshold MK.6",
        narrow,
        broad,
        narrow + 0.865,
        broad + 0.065,
    )
    for face in ["North", "South", "East", "West"]:
        north_south = face in ("North", "South")
        wall = group(parts, face, "folded iron", "Wall ivory")
        iron = group(parts, face, "folded iron", "Market dark metal")
        bronze = group(parts, face, "folded iron", "Market bronze")
        width = opening(wall, 0 if north_south else 1)
        base, top = (
            np.vstack(iron + bronze)[:, 2].min(),
            np.vstack(iron + bronze)[:, 2].max(),
        )
        (lintel,) = [v for v in wall if np.ptp(v[:, 2]) < 0.5]
        span = top - base
        assert len(bronze) == 14 and len(iron) == 38
        print(
            face,
            "span between posts, bottom, tip, metal span, lintel, air, delta to MK.4 / MK.6",
            np.round(
                [
                    width,
                    base,
                    top,
                    span,
                    min(lintel[:, 2]),
                    min(lintel[:, 2]) - top,
                    span - narrow,
                    span - broad,
                ],
                4,
            ),
        )
    irons = np.vstack(group(parts, "Gate irons"))
    print(
        "Other hardware, bottom to top",
        np.round([min(irons[:, 2]), max(irons[:, 2])], 3),
    )


if __name__ == "__main__":
    tests()
    if len(sys.argv) > 1:
        measure(Path(sys.argv[1]))
    gates(read_parts())
