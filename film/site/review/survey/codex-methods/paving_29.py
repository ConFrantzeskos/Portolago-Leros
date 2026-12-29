"""Probe of the rounded-world-coordinate check. Run with Blender Python, from the repository root.
    paving_29.py town.blend output.png ne|north [trial]
The trial drops inverted and degenerate triangles and weights normal vectors by area.
Only for the draped footpath top. No walls, kerbs, general purpose meshes or source edits.
The input file is never saved. Camera and light are bench.clay's.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from PIL import Image
import skins

views = {
    "ne": ((2840, -3810, 102), (2839, -3820, 2), 48, [(400, 532), (465, 626), (496, 771)]),
    "north": ((2766, -3810, 70), (2765, -3825, 2), 44, [(893, 418), (1019, 684)]),
}
load_original = bench.load


def triangles(mesh):
    if len(mesh.loops) != 3 * len(mesh.polygons):
        raise ValueError("Expected the triangulated top of the footpath")
    return skins.read(mesh.loops, "vertex_index", kind=int).reshape((-1, 3))


def areas(mesh):
    """Cross products in double precision on the coordinates actually stored by Blender."""
    verts = skins.read(mesh.vertices, "co", 3)
    faces = triangles(mesh)
    a, b, c = (verts[faces[:, j]] for j in range(3))
    return np.cross(b - a, c - a)


def repair_footpath(mesh):
    """Experimental, in memory. Never call on risers or a two-sided surface."""
    discard = areas(mesh)[:, 2] <= 0
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.flatnonzero(discard)], context="FACES_ONLY")
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    faces, weights = triangles(mesh), areas(mesh)
    assert np.all(weights[:, 2] > 0)
    normals = np.zeros((len(mesh.vertices), 3), dtype=np.float64)
    for j in range(3):
        np.add.at(normals, faces[:, j], weights)
    normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-17)
    mesh.normals_split_custom_set_from_vertices(normals.astype(np.float32).tolist())
    mesh.update()


def read(blend):
    context = load_original(blend)
    o = bpy.data.objects["Street • footpath"]
    mesh = o.data
    z = areas(mesh)[:, 2]
    print("CHECK", len(z), "back", (z < 0).sum(), "flat", (z == 0).sum(),
          "negative area", abs(z[z < 0].sum()) / 2, flush=True)
    if trial:
        repair_footpath(mesh)
        bpy.context.view_layer.update()
    e = Vector(eye)
    turn = (Vector(at) - e).to_track_quat("-Z", "Y")
    for u, v in marks:
        ray = turn @ Vector(((u + .5 - 700) * 36 / (lens * 1400), (420 - v - .5) * 36 / (lens * 1400), -1))
        inv = o.matrix_world.inverted()
        hit, p, normal, i = o.ray_cast(inv @ e, inv.to_3x3() @ ray)
        assert hit
        normals = [round(mesh.corner_normals[j].vector.z, 5) for j in mesh.polygons[i].loop_indices]
        print("RAY", u, v, [round(q, 4) for q in o.matrix_world @ p], i, normals, flush=True)
    return context


if __name__ == "__main__":
    blend, out, name, *flags = sys.argv[1:]
    if flags and flags != ["trial"]:
        raise SystemExit(__doc__)
    trial = bool(flags)
    eye, at, lens, marks = views[name]
    bench.load = read
    bench.clay(blend, out, eye, at, lens)
    grey = np.array(Image.open(out).convert("L"))
    print("GREY", int(grey.min()), int((grey < 65).sum()), flush=True)
    bench.leave()
