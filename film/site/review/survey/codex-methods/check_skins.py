"""Run in Blender's standalone Python from the repository root. The test creates only temporary in-memory meshes."""
from pathlib import Path
import sys

if __name__ != "__main__" or "bpy" in sys.modules:
    raise SystemExit("Run only in a fresh standalone Python process with bpy installed.")

import bpy

if not bpy.app.background or bpy.data.filepath:
    raise SystemExit("A fresh background process with no loaded file is required.")
sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import skins


def mesh(name, vertices, faces):
    m = bpy.data.meshes.new(name)
    m.from_pydata(vertices, [], faces, shade_flat=False)
    m.update()
    obj = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(obj)
    return m


def pair(shift, *, gap=0, reverse=False, cuts=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Two panels, each 2 m wide and 3 m tall, with normals towards -Y.
    for name, left, y in [('first', 0, 0), ('second', shift, gap)]:
        pts = [(left + 2*i/cuts, y, z) for i in range(cuts+1) for z in [0, 3]]
        faces = [(i, i+2, i+3, i+1) for i in range(0, cuts*2, 2)]
        if name == 'second' and reverse:
            faces = [f[::-1] for f in faces]
        mesh(name, pts, faces)
    bpy.context.view_layer.update()
    result = skins.twins()
    hits = [a for group in result.values() for a, _ in group.values()]
    # An interval intersection, independent of the detector and its samples.
    area = 3 * max(0, min(2, shift+2) - max(0, shift)) if gap == 0 and not reverse else 0
    print(f"dx={shift:g} gap={gap:g} reversed={reverse} pieces={cuts} "
          f"true={area:.3f} hit_triangles={len(hits)} reported_area={sum(hits):.3f}", flush=True)
    return bool(hits) == (area > 0)


def corner(conflict=False, sharp=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # A wide face and a 1 mm strip, with either matching or perpendicular corner normals.
    m = mesh("join", [(0,0,0),(2,0,0),(2,0,3),(0,0,3),(2.001,0,0),(2.001,0,3)],
             [(0,1,2,3),(1,4,5,2)])
    m.attributes.new("rounded", "INT", "FACE").data.foreach_set("value", [0, 1])
    n = [0,-1,0]
    m.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set(
        "vector", n*4 + ([1,0,0] if conflict else n)*4)
    for edge in m.edges:
        if set(edge.vertices) == {1,2}:
            edge.use_edge_sharp = sharp
    m.update()
    bpy.context.view_layer.update()
    found = skins.borrowed()
    print(f"conflict={conflict} sharp={sharp} borrowed={len(found)} {found}", flush=True)
    return len(found) == (2 if conflict and not sharp else 0)


print('Blender', bpy.app.version_string, flush=True)
checks = [pair(0), pair(2.01), pair(2), pair(0, reverse=True), pair(0, gap=0.0008),
          pair(1.6), pair(1.8), pair(1.8, cuts=2), pair(1.8, cuts=10),
          corner(), corner(True), corner(True, True)]
if not all(checks):
    raise SystemExit("Unexpected detector result at case(s) " +
                     ", ".join(str(k) for k, ok in enumerate(checks, 1) if not ok))
