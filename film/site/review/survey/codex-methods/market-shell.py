"""Survey the existing market in memory, reading only the chosen collection.
Run with Blender's Python and a town .blend as the single argument.
Without arguments run the arithmetic tests only. No saving or rendering.
"""

import tomllib
from math import atan2, degrees
from pathlib import Path
import re
import runpy
import sys

import numpy as np


def circle(points):
    xy = np.asarray(points, float)
    if xy.ndim != 2 or xy.shape[1] != 2 or not np.isfinite(xy).all():
        raise ValueError("Invalid circle coordinates")
    centre = xy.mean(0)
    delta = xy - centre
    cols = np.column_stack((2 * delta, np.ones(len(xy))))
    sol, _, rank, _ = np.linalg.lstsq(cols, np.sum(delta**2, axis=1), rcond=None)
    if rank != 3:
        raise ValueError("No circle through collinear points")
    c = centre + sol[:2]
    r = np.linalg.norm(xy - c, axis=1)
    return c, r.mean(), r - r.mean()


def extent(xyz):
    return xyz.min(0), xyz.max(0)


def test():
    phase = np.arange(16) * np.pi / 8
    unit = np.column_stack((np.cos(phase), np.sin(phase)))
    p = unit * 9 + [101.0, -34.0]
    c, r, err = circle(p)
    assert (
        np.allclose(c, [101, -34]) and abs(2 * r - 18) < 1e-9 and max(abs(err)) < 1e-9
    )
    p[4] += [0.0, 0.9]
    assert np.argmax(abs(circle(p)[2])) == 4 and circle(p)[2][4] > 0.7
    try:
        circle([[2, 0], [3, 0], [4, 0]])
    except ValueError:
        pass
    else:
        raise ValueError("Accepted a collapsed circle")
    lo, hi = extent(np.array([[-2, 1, 4], [3, -1, 1], [0, 1, 5]]))
    assert (hi - lo == [5, 2, 4]).all()
    if abs(infill(12, 22, 52) - 0.75) > 1e-10:
        raise ValueError("Bad infill ratio")
    try:
        infill(12, 22, 20)
    except ValueError:
        pass
    else:
        raise ValueError("Accepted a sill below the foot")


def infill(head, seam, foot):
    if not head < seam < foot:
        raise ValueError("Check order of marks from the top")
    return (foot - seam) / (foot - head)


def compare():
    # Reuse the W observer's exact grid. Pairs are endpoints of the dark
    # opening, in native z18 pixels from tile 150625 / 101913 continuing east.
    ground = runpy.run_path(str(Path(__file__).with_name("roof-wings.py")))["ground"]
    for label, points in [
        ("WV03", [(262, 173), (288, 173), (275, 160.5), (275, 185.5)]),
        ("GE01", [(261, 178), (286, 178), (273.5, 166), (273.5, 190.5)]),
    ]:
        xy = np.array([ground((x + 1024, y - 256)) for x, y in points])
        print(
            label,
            "opening midpoint and spans",
            np.round(xy.mean(0), 2),
            np.round(np.linalg.norm(xy[::2] - xy[1::2], axis=1), 2),
        )
        # The shared image correction is from canon/frame.toml. This is a
        # comparison on the common image grid, not a ground position.
        if label == "WV03":
            import tomllib

            frame = (
                Path(__file__).resolve().parents[5] / "pipeline/vision/canon/frame.toml"
            )
            offset = tomllib.loads(frame.read_text())["sources"]["esri_2021"]["shift"]
            print("WV03 after frame shift", np.round(xy.mean(0) + offset, 2))
    # Dimensions are from the central section. Check the scale against a third landing.
    metres_per_pixel = (14.88 - 6.96) / (1120 - 501)
    y = 1120 - (10.90 - 6.96) / metres_per_pixel
    print("Landing at +10.90 predicted vs read", round(y, 2), 812)
    assert abs(y - 812) < 1
    print("K1 coping estimate", round(19.46 + (153 - 122) * metres_per_pixel, 3))
    for photo, head, seam, foot in [("NE", 589, 627, 733), ("SE", 480, 521, 646)]:
        print(photo, "fraction pale", round(infill(head, seam, foot), 3))


def identify_frame(axes):
    # Whole baton assemblies, not the face of the bronze material alone.
    expected = {
        "South": (-17.96773, -11.56703, 15.65003),
        "East": (-14.59736, -6.39825, 15.69003),
        "North": (-18.06570, -2.26827, 15.90003),
        "West": (-20.27117, -7.20735, 15.58003),
    }
    if set(axes) != set(expected):
        raise ValueError("Recheck all four clock faces")
    entries = Path(__file__).resolve().parents[5] / "pipeline/vision/canon/places.toml"
    market = tomllib.loads(entries.read_text())["market"]

    def matrix(e, n, h, angle):
        c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
        return np.array([[c, -s, 0, e], [s, c, 0, n], [0, 0, 1, h], [0, 0, 0, 1.0]])

    choices = [
        matrix(*market["grid"], market["level"], market["turn"]),
        matrix(2733.4265, -3842.8369, 2.1163, 10.54),
    ]
    matches = []
    for m in choices:
        # Take extents *after* undoing yaw. On an asymmetric assembly
        # the centre of the bounding box changes when the axes turn.
        errors = []
        for k, v in expected.items():
            lo, hi = extent(np.einsum("ij,jk->ik", axes[k] - m[:3, 3], m[:3, :3]))
            errors.append(np.linalg.norm(0.5 * (lo + hi) - v))
        residual = max(errors)
        if residual < 0.02:
            matches.append(m)
    if len(matches) != 1:
        raise ValueError(
            "Unrecognised or ambiguous market frame. Check the shell before measuring."
        )
    return matches[0]


def load_market(path):
    import bpy

    # Measure in world coordinates before choosing the build's local frame.
    local = np.eye(4)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(path.resolve()), link=False) as (source, loaded):
        loaded.collections = [
            n for n in source.collections if n.startswith("16  Mercato")
        ]
    (market,) = loaded.collections
    bpy.context.scene.collection.children.link(market)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    def vertices(obj):
        ev = obj.evaluated_get(deps)
        mesh = ev.to_mesh()
        try:
            xyz = np.empty(len(mesh.vertices) * 3, np.float32)
            mesh.vertices.foreach_get("co", xyz)
            m = local @ np.array(ev.matrix_world)
            return xyz.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        finally:
            ev.to_mesh_clear()

    # The old calibration file and a rebuilt model can be present together.
    # A version inferred from the current moves.py would silently misplace
    # one of them. Match measured clock axes to one of the two known bases.
    axes = {}
    for obj in market.all_objects:
        if "applied hour batons" in obj.name and obj.type == "MESH":
            key = obj.name.split(" • ")[1]
            if key in axes:
                raise ValueError("Duplicate clock face")
            axes[key] = vertices(obj)
    frame = identify_frame(axes)
    local = np.linalg.inv(frame)
    print(
        "Frame",
        *frame[:3, 3],
        "angle",
        round(degrees(atan2(frame[1, 0], frame[0, 0])), 4),
    )
    return market, deps, vertices


def measure(path):
    market, deps, vertices = load_market(path)

    def fmt(values):
        return " ".join(f"{v:.4f}" for v in values)

    points = {}
    stairs = {"north": [], "south": []}
    for obj in sorted(market.all_objects, key=lambda o: o.name):
        name = obj.name.removeprefix("16 • ")
        if obj.hide_render or obj.type not in ("MESH", "CURVE"):
            continue
        post = re.fullmatch(r"market_column_(\d\d)(?:\.\d+)?", name)
        if post:
            lo, hi = extent(vertices(obj))
            if int(post[1]) in points:
                raise ValueError("Duplicate shaft")
            points[int(post[1])] = (lo[:2] + hi[:2]) / 2
            print(
                "Shaft",
                post[1],
                "centre, size, base, top",
                fmt([*points[int(post[1])], *(hi - lo), lo[2], hi[2]]),
            )
        elif "_curved_stair_tread_" in name:
            stairs[name.split("_")[0]].append(vertices(obj)[:, 2].max())
        elif name.startswith("circular_roof_"):
            xyz = vertices(obj)
            radii = np.linalg.norm(xyz[:, :2], axis=1)
            print(
                "Roof r/r/z/z",
                name,
                fmt([radii.min(), radii.max(), xyz[:, 2].min(), xyz[:, 2].max()]),
            )
        elif name.startswith(
            (
                "Line • Terracotta • rolled coping",
                "T1  /  projecting roof plate",
                "Cap • sockets",
                "STR 07  /  landings",
                "Roof  /  mineral",
                "KAAF  /  73 divisions",
                "KAAF  /  54 bonded",
                "Tower • long east window",
                "Market • North • folded",
                "Market • East • folded",
                "Market • South • folded",
                "Market • West • folded",
            )
        ):
            xyz = vertices(obj)
            print("Height", name, fmt([xyz[:, 2].min(), xyz[:, 2].max()]))
            if "folded iron gate" in name or name.startswith("KAAF  /  73"):
                mesh = obj.evaluated_get(deps).data
                for slot, material in enumerate(mesh.materials):
                    if material.name not in (
                        "Market dark metal",
                        "Market bronze",
                        "Wall joint",
                    ):
                        continue
                    ids = [
                        i
                        for poly in mesh.polygons
                        if poly.material_index == slot
                        for i in poly.vertices
                    ]
                    if ids:
                        z = xyz[ids, 2]
                        print(
                            material.name, "z/z/h", fmt([z.min(), z.max(), np.ptp(z)])
                        )
            if name.startswith("STR 07"):
                from collections import Counter

                surfaces = Counter()
                mesh = obj.evaluated_get(deps).data
                for poly in mesh.polygons:
                    heights = xyz[list(poly.vertices), 2]
                    if np.ptp(heights) < 0.001 and poly.normal.z > 0.99:
                        surfaces[round(float(heights.mean()), 2)] += poly.area
                print("STR upper faces, local z and area", surfaces.most_common(12))
            if name.startswith("Tower • long east window"):
                mesh = obj.evaluated_get(deps).data
                for ma in (
                    "Market pale glass",
                    "Market open window",
                    "Market window steel",
                ):
                    ids = [
                        i
                        for poly in mesh.polygons
                        if mesh.materials[poly.material_index].name == ma
                        for i in poly.vertices
                    ]
                    a = xyz[ids]
                    run = np.linalg.norm(np.ptp(a[:, :2], axis=0))
                    print(
                        "Window bounding diagonal, z/z",
                        ma,
                        fmt([run, a[:, 2].min(), a[:, 2].max()]),
                    )
    for label, steps in stairs.items():
        print(label, len(steps), "treads up to", round(float(max(steps)), 4))
    if sorted(points) != list(range(1, 17)):
        raise ValueError("Need one shaft at each of sixteen positions")
    c, r, err = circle([points[i] for i in range(1, 17)])
    print(
        "Centre, diameter, worst absolute radial error", fmt([*c, 2 * r, max(abs(err))])
    )
    print(
        "Opposite pairs",
        fmt([np.linalg.norm(points[j] - points[j + 8]) for j in range(1, 9)]),
    )


if __name__ == "__main__":
    test()
    compare()
    if len(sys.argv) > 1:
        measure(Path(sys.argv[1]))
