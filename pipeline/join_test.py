"""Measure the saved disc and bridge in local metres without authoring parameters."""

import hashlib
import json
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

file = Path(bpy.data.filepath)
dg = bpy.context.evaluated_depsgraph_get()


def read(name):
    obj = bpy.context.scene.objects[name]
    assert obj.visible_get() and not obj.hide_render
    e = obj.evaluated_get(dg)
    return e.data, np.array([e.matrix_world @ v.co for v in e.data.vertices], float)


def norm(v):
    return np.linalg.norm(v, axis=-1)


def circle(points):
    origin = points.mean(0)
    v = points - origin
    x, y, d = np.linalg.lstsq(np.c_[2 * v, np.ones(len(v))], (v * v).sum(1), rcond=None)[0]
    c = origin + [x, y]
    r = norm(points - c)
    assert np.ptp(r) < 0.00002
    return c, r.mean()


_, post = read("Spindle • painted steel")
# Ignore the end bevels and retain the maximal cylindrical wall.
xy = post[:, :2]
mid = (xy.max(0) + xy.min(0)) * 0.5
rho = norm(xy - mid)
axis, radius = circle(xy[rho >= rho.max() - 0.00001])
assert abs(radius - 0.113) < 0.0001


def check(name, target):
    me, verts = read(name)
    bm = bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert len(bm.verts) - len(bm.edges) + len(bm.faces) == 2
    bm.free()
    z = verts[:, 2].min()
    bottom = [p for p in me.polygons if np.max(verts[list(p.vertices), 2]) < z + 0.00001]
    assert len(bottom) == 1
    p = verts[list(bottom[0].vertices), :2]
    assert 2 * len(p) == len(verts) and len(me.polygons) == len(p) + 2
    q = np.roll(p, -1, axis=0)
    size = norm(q - p)
    short = size < 0.055
    arc = p[short | np.roll(short, 1)]
    c, r = circle(arc)
    assert len(arc) > 100 and norm(c - axis) < 0.0001 and abs(r - target) < 0.0001
    # Of the two long arrises, take the outer edge, oriented away from the round end.
    ii = np.where(size > 4.0)[0]
    assert len(ii) == 2
    j = max(ii, key=lambda k: p[k, 0] + q[k, 0])
    a, b = sorted([p[j], q[j]], key=lambda point: norm(point - axis))
    v = (b - a) / norm(b - a)
    n = np.array([v[1], -v[0]])
    offset = (a - axis) @ n
    assert abs(norm(a - c) - r) < 0.0001 and norm(b - a) > 5
    tree = BVHTree.FromPolygons(verts.tolist(), [tuple(f.vertices) for f in me.polygons])
    # Probe the underside immediately on either side of the transition and along the walkway.
    hits = 0
    for t in np.linspace(-0.75, 0.75, 101):
        for inset in (0.005, 0.08, 0.3, 0.65, 1.0):
            x, y = a + v * t - n * inset
            loc, _, _, _ = tree.ray_cast((x, y, z - 1.0), (0, 0, 1), 2)
            assert loc is not None and abs(loc.z - z) < 0.00002, (name, t, inset)
            hits += 1
    return dict(
        radius_m=r,
        centre_xy_m=c.tolist(),
        axis_shift_m=norm(c - axis),
        exposed_edge_start_xy_m=a.tolist(),
        exposed_edge_end_xy_m=b.tolist(),
        exposed_edge_length_m=norm(b - a),
        signed_line_offset_from_post_axis_m=offset,
        soffit_z_m=z,
        top_z_m=verts[:, 2].max(),
        single_soffit_face=len(bottom) == 1,
        manifold=True,
        junction_probes=hits,
    )


slab = check("Round low canopy", 1.599)
gold = check("Stair landing  /  continuous golden return", 1.341)
error = slab["signed_line_offset_from_post_axis_m"] - radius
overlap = gold["top_z_m"] - slab["soffit_z_m"]
assert abs(error) < 0.0001 and 0.001 < overlap < 0.01
assert (
    abs(
        slab["signed_line_offset_from_post_axis_m"]
        - gold["signed_line_offset_from_post_axis_m"]
        - 0.201
    )
    < 0.0001
)
out = dict(
    status="PASS",
    sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
    post_axis_xy_m=axis.tolist(),
    post_radius_m=radius,
    outer_slab=slab,
    soffit=gold,
    offset_minus_post_radius_m=error,
    soffit_overlap_m=overlap,
    scope="Plan tangent checks the supporting line of the exposed straight edge. Its physical endpoint is on the round perimeter. Measured on saved model geometry only.",
)
Path(__file__).with_name("join_check.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
