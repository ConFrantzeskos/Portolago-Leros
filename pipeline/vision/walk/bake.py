"""One building for the browser, with the light of Cycles worked into it.

python bake.py <building.blend> <out.glb> --at 2732 -3843.2 --near 19 --fine 0.2 --wide 0.7 --rays 64 --sky <folder>

Takes the finished building from a file, thins what is too rich for a telephone, cuts large faces into small ones, lets Cycles work out the light at
every corner, and writes one GLB: position and colour, nothing else. x east, y up, z south, in metres from `--at`, so that pipeline/web/walker.js can walk it.
Shape and place are the building's own. Only leaves are thinned, and only the mesh is cut, never moved.
Colour is stored as the square root of scene light divided by 4, so that eight bits hold shade and sun. The page turns it back and develops it.
What this leaves out: the sheen of polished floors, glass, and any detail finer than the cut. The fine version is walk/README.md's, on the M5.
"""

import argparse
import re
import sys
import time
from math import radians
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bpy
import bmesh  # the module needs bpy first
import numpy as np
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument("blend"); p.add_argument("out")
p.add_argument("--at", type=float, nargs=2, required=True)
p.add_argument("--near", type=float, default=19); p.add_argument("--fine", type=float, default=0.2); p.add_argument("--wide", type=float, default=0.7)
p.add_argument("--rays", type=int, default=64); p.add_argument("--hour", type=float, default=10.5); p.add_argument("--leaves", type=float, default=0.12)
p.add_argument("--save"); p.add_argument("--reach", type=float, default=70); p.add_argument("--without", default="", help="names to leave out, a regular expression")
a = p.parse_args([x for x in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else sys.argv[1:])
t0 = time.time()
say = lambda *x: print(f"{time.time() - t0:6.1f} s", *x, flush=True)

bpy.ops.wm.open_mainfile(filepath=a.blend)
scene = bpy.context.scene
home = Matrix.Translation((-a.at[0], -a.at[1], 0))
LEAFY = ("folded", "arching", "hanging", "understory", "leaf", "frond")
graph = bpy.context.evaluated_depsgraph_get()
parts = []
for i in graph.object_instances:
    o = i.object
    if o.type != "MESH" or o.original.hide_render or not o.data.polygons or (a.without and re.search(a.without, o.original.name)):
        continue
    box = np.array([home @ i.matrix_world @ Vector(c) for c in o.bound_box])[:, :2]
    if np.linalg.norm(np.clip(0, box.min(0), box.max(0))) > a.reach:
        continue
    me = bpy.data.meshes.new_from_object(o, preserve_all_data_layers=False, depsgraph=graph)
    parts.append((o.original.name, me, home @ i.matrix_world.copy()))
bpy.data.batch_remove([o for o in bpy.data.objects])
say(len(parts), "parts")


def cut(v, look, fine, wide):
    """Halve every triangle at its longest edge until none is longer than its place allows. v: n x 3 corners x 3."""
    done, marks = [], []
    while len(v):
        side = np.linalg.norm(v - np.roll(v, -1, 1), axis=2)          # corner k to corner k + 1
        k, far = side.argmax(1), np.hypot(v[..., 0], v[..., 1]).min(1)
        limit = np.where(far < a.near, fine, wide)
        # A sliver, such as the edge of a brick, needs no fine cut: the light hardly changes across it.
        thin = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / side.max(1) < 0.3 * fine
        long = side.max(1) > np.where(thin, limit * 5, limit)
        done.append(v[~long]); marks.append(look[~long])
        v, look, k = v[long], look[long], k[long]
        r = np.arange(len(v)); p0, p1, p2 = v[r, k], v[r, (k + 1) % 3], v[r, (k + 2) % 3]
        mid = (p0 + p1) / 2
        v = np.concatenate([np.stack([p0, mid, p2], 1), np.stack([mid, p1, p2], 1)]); look = np.concatenate([look, look])
    return np.concatenate(done), np.concatenate(marks)


def corners(me, m):
    """The mesh as loose triangles in the walk's own metres, with the paint of each."""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    at = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", at)
    at = at.reshape(-1, 3) @ np.array(m.to_3x3()).T + np.array(m.translation)
    t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    look = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", look)
    return at[t].reshape(-1, 3, 3), look


paints, soup, looks, rows = [], [], [], []
for name, me, m in parts:
    low = name.lower(); leafy = any(w in low for w in LEAFY)
    if leafy and sum(len(f.vertices) - 2 for f in me.polygons) > 4000:
        ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
        ob.modifiers.new("thin", "DECIMATE").ratio = a.leaves
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
    v, k = corners(me, m)
    keep = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) > 1e-8
    v, k = v[keep], k[keep]
    if not leafy: v, k = cut(v, k, a.fine, a.wide)
    base = {}
    for i, mat in enumerate(me.materials or [None]):
        if mat not in paints: paints.append(mat)
        base[i] = paints.index(mat)
    look = np.array([base.get(i, base[0]) for i in range(max(base) + 1)])[np.clip(k, 0, max(base))]
    soup.append(v); looks.append(look); rows.append((len(v), name))
v, look = np.concatenate(soup), np.concatenate(looks)
say(len(v), "triangles"); [print("   ", *r) for r in sorted(rows, reverse=True)[:12]]
# Corners at one place that face much the same way share their light. A crisp edge keeps its own on each side.
face = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); face /= np.linalg.norm(face, axis=1)[:, None] + 1e-12
key = np.concatenate([np.round(v.reshape(-1, 3) / 0.001).astype(np.int64), np.round(np.repeat(face, 3, 0) * 3).astype(np.int64), np.repeat(look, 3)[:, None]], 1)
_, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
at, back = v.reshape(-1, 3)[first], back.reshape(-1, 3)
good = (back[:, 0] != back[:, 1]) & (back[:, 1] != back[:, 2]) & (back[:, 0] != back[:, 2]); back, look = back[good], look[good]
me = bpy.data.meshes.new("walk"); me.vertices.add(len(at)); me.vertices.foreach_set("co", at.astype(np.float32).ravel())
me.loops.add(len(back) * 3); me.loops.foreach_set("vertex_index", back.astype(np.int32).ravel())
me.polygons.add(len(back)); me.polygons.foreach_set("loop_start", np.arange(0, len(back) * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
for mat in paints: me.materials.append(mat)
me.polygons.foreach_set("material_index", look.astype(np.int32)); me.update()
one = bpy.data.objects.new("walk", me); scene.collection.objects.link(one); made = [one]
say(len(at), "corners")

# The street and the land outside, so that a gate doesn't open on nothing.
earth = bpy.data.materials.new("earth"); earth.use_nodes = True
earth.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.42, 0.36, 0.27, 1)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=90, y_segments=90, size=60); bmesh.ops.triangulate(bm, faces=bm.faces[:]); g = bpy.data.meshes.new("earth")
bm.to_mesh(g); bm.free(); g.materials.append(earth)
e = bpy.data.objects.new("earth", g); e.location.z = 0.86; scene.collection.objects.link(e); made.append(e)

# Sun and sky of 21 April at the hour asked for
import light as L
up, bearing = L.sun_at(L.DAY, a.hour)
w = bpy.data.worlds.new("sky"); w.use_nodes = True; scene.world = w
sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False; sky.sun_elevation = radians(up)
sky.sun_rotation = radians(bearing); w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs[0])
w.node_tree.nodes["Background"].inputs[1].default_value = 0.17
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.6; sun.data.angle = radians(0.53); sun.data.color = (1, 0.93, 0.83)
b, h = radians(bearing), radians(up)
from math import cos, sin
sun.rotation_euler = Vector((sin(b) * cos(h), cos(b) * cos(h), sin(h))).to_track_quat("Z", "Y").to_euler(); scene.collection.objects.link(sun)

scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.rays; scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 5
scene.cycles.sample_clamp_indirect = 8; scene.cycles.use_adaptive_sampling = False; scene.render.threads_mode = "AUTO"
bpy.ops.object.select_all(action="DESELECT")
for o in made:
    o.data.color_attributes.new("light", "FLOAT_COLOR", "POINT"); o.data.color_attributes.active_color_index = 0
    if not o.data.materials: o.data.materials.append(earth)
    o.select_set(True)
bpy.context.view_layer.objects.active = made[0]
bpy.ops.object.join()
one = bpy.context.view_layer.objects.active
say("one mesh,", len(one.data.vertices), "corners; sun", round(up), round(bearing))
b = scene.render.bake; b.target = "VERTEX_COLORS"; b.use_pass_direct = b.use_pass_indirect = b.use_pass_color = True; b.use_clear = False
bpy.ops.object.bake(type="DIFFUSE")
say("baked")
me = one.data; n = len(me.vertices)
at = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", at); at = at.reshape(-1, 3)
c = np.empty(n * 4, np.float32); me.color_attributes["light"].data.foreach_get("color", c); c = c.reshape(-1, 4)[:, :3]
tri = np.empty(len(me.loops), np.int32); assert len(tri) == 3 * len(me.polygons); me.loops.foreach_get("vertex_index", tri)
print("light: median", np.median(c, 0).round(3), "high", np.percentile(c, 99, 0).round(3))
tri = tri.reshape(-1, 3); seen = c[tri].max((1, 2)) > 0                 # what no ray of light has found is buried in a wall
say(int((~seen).sum()), "triangles lie buried and are left out"); tri = tri[seen]
used, tri = np.unique(tri, return_inverse=True); at, c, n, tri = at[used], c[used], len(used), tri.reshape(-1).astype(np.uint32)
code = (np.sqrt(np.clip(c / 4, 0, 1)) * 255 + 0.5).astype(np.uint8)
at = np.stack([at[:, 0], at[:, 2], -at[:, 1]], 1)

import json
import struct
blob = [at.astype("<f4").tobytes(), np.concatenate([code, np.full((n, 1), 255, np.uint8)], 1).tobytes(), tri.astype("<u4").tobytes()]
views, off = [], 0
for i, x in enumerate(blob):
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(x), "target": 34963 if i == 2 else 34962}); off += len(x)
doc = {"asset": {"version": "2.0", "generator": "Portolago walk/bake.py", "copyright": "Portolago contributors, CC BY-SA 4.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
       "nodes": [{"mesh": 0, "name": "walk"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "COLOR_0": 1}, "indices": 2, "material": 0}]}],
       "materials": [{"doubleSided": True}], "buffers": [{"byteLength": off}], "bufferViews": views,
       "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": at.min(0).tolist(), "max": at.max(0).tolist()},
                     {"bufferView": 1, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                     {"bufferView": 2, "componentType": 5125, "count": len(tri), "type": "SCALAR"}]}
j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4); data = b"".join(blob); data += b"\0" * (-len(data) % 4)
Path(a.out).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(data)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(data), b"BIN\0") + data)
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
say("written", a.out, round(Path(a.out).stat().st_size / 1e6, 1), "MB")
