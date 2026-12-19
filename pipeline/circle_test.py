"""Test the actual visible roof meshes in model space every quarter degree."""

import hashlib
import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
P = Path(__file__).resolve().parent


def tree(name):
    obj = s.objects[name]
    assert obj.visible_get() and not obj.hide_render
    bm = bmesh.new()
    bm.from_object(obj, dg)
    bm.transform(obj.matrix_world)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), name
    v = BVHTree.FromBMesh(bm)
    bm.free()
    return v


nr = 1440
dirs = [
    Vector((math.cos(2 * math.pi * (k + 0.317) / nr), math.sin(2 * math.pi * (k + 0.317) / nr), 0))
    for k in range(nr)
]


def probe(name, height, radius):
    b = tree(name)
    samples = []
    for d in dirs:
        hit = b.ray_cast(Vector((0, 0, height)), d, 16)[3]
        assert hit and abs(radius - hit) < 0.0006, (name, len(samples), hit)
        samples.append(hit)
    return dict(
        name=name,
        height=height,
        nominal_radius_m=radius,
        ray_count=nr,
        min_m=min(samples),
        max_m=max(samples),
    )


rows = [
    probe(*part)
    for part in [
        ("circular_riser_middle", 6.53, 8.92),
        ("circular_roof_middle", 7.19, 7.12),
        ("circular_riser_upper", 7.44, 7.12),
        ("circular_roof_upper", 7.72, 6),
        ("circular_riser_inner", 7.91, 6),
        ("central_open_court_edge", 8.118, 6),
        ("Court • oculus cap", 8.226, 6),
        ("Court • plaster bead • lower", 5.772, 8.882),
        ("Court • red rounded drip • middle", 7.205, 9.116),
    ]
]
roofs = [
    tree(n)
    for n in [
        "circular_roof_outer",
        "circular_roof_middle",
        "circular_roof_upper",
        "central_open_court_edge",
        "Complete upper wing",
        "Complete upper wing roof",
        "Complete upper wing floor",
    ]
]
count = 0
for d in dirs:
    for r in (
        6.01,
        6.19,
        6.3,
        7.13,
        7.31,
        7.4,
        8.91,
        8.93,
        9.03,
        9.11,
        9.16,
        9.4,
        9.9,
        10.3,
        11.0,
        12.0,
        13.0,
        13.7,
    ):
        p = d * r
        p.z = 4.66
        assert any(b.ray_cast(p, Vector((0, 0, 1)), 5.0)[0] is not None for b in roofs), (tuple(p), r)
        count += 1
out = dict(
    status="PASS",
    sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    ray_stations=nr,
    vertical_rays=count,
    radial_rows=rows,
    scope="Mesh continuity and nominal radii on the built model. Dimensions are interpretations of drawings and photographs.",
)
(P / "circle_check.json").write_text(json.dumps(out, indent=2))
print("Ring test PASS", count, len(rows) * nr, flush=True)
