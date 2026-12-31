"""One building for the browser, with the soft light of Cycles worked into it.

python bake.py <building.blend> <out.glb> --at 2732 -3843.2 --near 19 --fine 0.5 --wide 1.4 --rays 64

Takes the finished building from a file, thins what is too rich for a telephone and cuts large faces into smaller ones. Then it sets a small white card every
hand's breadth in front of every surface and lets Cycles work out what light falls on each from the sky and from sunlit walls. The sun itself is left out:
the page draws it live, so its shadows stay sharp (pipeline/web/inside.js). The file holds, for every corner, place, direction, paint and soft light.
x east, y up, z south, in metres from `--at`, so that pipeline/web/walker.js can walk it. Shape and place are the building's own: only leaves are thinned,
and only the mesh is cut, never moved.
Paint is stored as its square root, light as the square root of a quarter of it, so that eight bits hold shade and brightness. The page turns them back.
What this leaves out: the sheen of polished floors, glass, and the grain of plaster and stone.
"""

import argparse
import re
import sys
import time
from math import cos, radians, sin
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
p.add_argument("--near", type=float, default=19); p.add_argument("--fine", type=float, default=0.5); p.add_argument("--wide", type=float, default=1.4)
p.add_argument("--rays", type=int, default=64); p.add_argument("--hour", type=float, default=10.5); p.add_argument("--leaves", type=float, default=0.12)
p.add_argument("--ground", type=float, default=0.8); p.add_argument("--save"); p.add_argument("--reach", type=float, default=70); p.add_argument("--without", default="", help="names to leave out, a regular expression")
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
        thin = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / side.max(1) < 0.02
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
e = bpy.data.objects.new("earth", g); e.location.z = a.ground; scene.collection.objects.link(e); made.append(e)

# Sun and sky of 21 April at the hour asked for
import light as L
up, bearing = L.sun_at(L.DAY, a.hour)
w = bpy.data.worlds.new("sky"); w.use_nodes = True; scene.world = w
sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False; sky.sun_elevation = radians(up)
sky.sun_rotation = radians(bearing); w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs[0])
w.node_tree.nodes["Background"].inputs[1].default_value = 0.17
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.6; sun.data.angle = radians(0.53); sun.data.color = (1, 0.93, 0.83)
b, h = radians(bearing), radians(up)
sun.rotation_euler = Vector((sin(b) * cos(h), cos(b) * cos(h), sin(h))).to_track_quat("Z", "Y").to_euler(); scene.collection.objects.link(sun)

scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 5
scene.cycles.sample_clamp_indirect = 3; scene.cycles.use_adaptive_sampling = False; scene.render.threads_mode = "AUTO"
bpy.ops.object.select_all(action="DESELECT")
for o in made:
    if not o.data.materials: o.data.materials.append(earth)
    o.select_set(True)
bpy.context.view_layer.objects.active = made[0]
bpy.ops.object.join()
one = bpy.context.view_layer.objects.active; me = one.data; n = len(me.vertices)
say("one mesh,", n, "corners; sun", round(up), round(bearing))
at = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", at); at = at.reshape(-1, 3)
tri = np.empty(len(me.loops), np.int32); assert len(tri) == 3 * len(me.polygons); me.loops.foreach_get("vertex_index", tri); tri = tri.reshape(-1, 3)
turn = np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]); size = np.linalg.norm(turn, axis=1) / 2; turn /= 2 * size[:, None] + 1e-12
nor = np.stack([np.bincount(tri.ravel(), np.repeat(turn[:, k] * size, 3), n) for k in range(3)], 1); nor /= np.linalg.norm(nor, axis=1)[:, None] + 1e-12


def bake(o, rays, **passes):
    """What Cycles finds at every corner of one object."""
    mesh = o.data
    if "light" not in mesh.color_attributes: mesh.color_attributes.new("light", "FLOAT_COLOR", "POINT")
    mesh.color_attributes.active_color = mesh.color_attributes["light"]
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    k = scene.render.bake; k.target = "VERTEX_COLORS"; k.use_clear = False; scene.cycles.samples = rays
    k.use_pass_direct, k.use_pass_indirect, k.use_pass_color = (passes.get(x, False) for x in ("direct", "indirect", "color"))
    bpy.ops.object.bake(type="DIFFUSE")
    c = np.empty(len(mesh.vertices) * 4, np.float32); mesh.color_attributes["light"].data.foreach_get("color", c)
    return c.reshape(-1, 4)[:, :3].copy()


paint = bake(one, 2, color=True); say("paint", np.median(paint, 0).round(2))


def cell(p, d, side, slip):
    """One number for the box that a point lies in and the way it faces."""
    q = np.concatenate([np.floor(p / side + slip[:3]), np.round(d * 1.4 + slip[3:] * 0.4)], 1).astype(np.int64)
    return (q * np.array([73856093, 19349663, 83492791, 2654435761, 1640531513, 961748927])).sum(1)


# The cards: about one for every quarter of a metre of every surface, in the middle of a triangle, half a centimetre in front of it
rng = np.random.default_rng(1938)
mid = at[tri].mean(1); order = rng.permutation(len(tri))
order = order[np.argsort(size[order] < 1e-4, kind="stable")]           # crumbs last
_, pick = np.unique(cell(mid[order], turn[order], 0.32, np.zeros(6)), return_index=True); pick = order[pick]
pick = pick[size[pick] > 1e-7]
sides = np.concatenate([turn[pick], -turn[pick]])        # both faces: a building's file doesn't always say which is the outer
spot = np.concatenate([mid[pick]] * 2) + sides * 0.005
aside = np.cross(sides, np.where(np.abs(sides[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); aside /= np.linalg.norm(aside, axis=1)[:, None]
over = np.cross(sides, aside)
white = bpy.data.materials.new("card"); white.use_nodes = True; white.node_tree.nodes.clear()
sh, out = white.node_tree.nodes.new("ShaderNodeBsdfDiffuse"), white.node_tree.nodes.new("ShaderNodeOutputMaterial"); sh.inputs[0].default_value = (1, 1, 1, 1)
white.node_tree.links.new(sh.outputs[0], out.inputs[0])
air = w.node_tree.nodes["Background"].inputs[1]; bright = air.default_value


def light_on(spot, aside, over, rays):
    """The soft light on small white cards: from the sky, and from walls and floors that the sun shines on."""
    card = np.stack([spot + aside * 1e-3, spot - aside * 5e-4 + over * 8e-4, spot - aside * 5e-4 - over * 8e-4], 1)
    cm = bpy.data.meshes.new("cards"); cm.vertices.add(len(card) * 3); cm.vertices.foreach_set("co", card.astype(np.float32).ravel())
    cm.loops.add(len(card) * 3); cm.loops.foreach_set("vertex_index", np.arange(len(card) * 3, dtype=np.int32))
    cm.polygons.add(len(card)); cm.polygons.foreach_set("loop_start", np.arange(0, len(card) * 3, 3, dtype=np.int32)); cm.update(calc_edges=True); cm.materials.append(white)
    cards = bpy.data.objects.new("cards", cm); scene.collection.objects.link(cards)
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow", "visible_volume_scatter"): setattr(cards, k, False)
    sun.hide_render, air.default_value = True, bright; soft = bake(cards, rays, direct=True, indirect=True)
    sun.hide_render, air.default_value = False, 0; soft += bake(cards, rays, indirect=True)
    bpy.data.objects.remove(cards); say(len(card), "cards,", rays, "rays")
    return soft.reshape(-1, 3, 3).mean(1)


# A first look with few rays finds the half that lie buried; the rays are then spent on the rest.
lit = light_on(spot, aside, over, 3).max(1) > 1e-4; spot, sides, aside, over = spot[lit], sides[lit], aside[lit], over[lit]
soft = light_on(spot, aside, over, a.rays)

# Every corner takes the mean of the cards about it that face its way, over boxes laid in many ways, so that no box shows.
def gather(face):
    c, hits = np.zeros((n, 3)), np.zeros(n)
    for side, turns in ((0.45, 10), (1.1, 5)):
        left = np.flatnonzero(hits == 0) if side > 1 else np.arange(n)
        for _ in range(turns):
            slip = np.concatenate([rng.random(3), rng.random(3) - 0.5])
            names, back = np.unique(cell(spot, sides, side, slip), return_inverse=True)
            count = np.bincount(back); mean = np.stack([np.bincount(back, soft[:, k]) for k in range(3)], 1) / count[:, None]
            mine = cell(at[left], face[left], side, slip); where = np.searchsorted(names, mine).clip(0, len(names) - 1); ok = names[where] == mine
            c[left[ok]] += mean[where[ok]]; hits[left[ok]] += 1
    return c / np.maximum(hits, 1)[:, None], hits


c, hits = gather(nor)
c2, hits2 = gather(-nor)
other = c2.sum(1) > c.sum(1) * 1.05                                      # the lit side is the outer one
c[other], hits[other], nor[other] = c2[other], hits2[other], -nor[other]
say(round(100 * other.mean()), "per cent of the corners faced inward")
print("soft light: median", np.median(c[hits > 0], 0).round(3), "high", np.percentile(c[hits > 0], 99, 0).round(3))
seen = (hits[tri] > 0).any(1)                                           # what no light has found is buried in a wall
say(int((~seen).sum()), "triangles lie buried and are left out")
used, tri = np.unique(tri[seen], return_inverse=True); at, nor, c, paint, n = at[used], nor[used], c[used], paint[used], len(used); tri = tri.reshape(-1).astype(np.uint32)
eight = lambda x: np.concatenate([(np.sqrt(np.clip(x, 0, 1)) * 255 + 0.5).astype(np.uint8), np.full((n, 1), 255, np.uint8)], 1).tobytes()
up3 = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1).astype("<f4")
at = up3(at)

import json
import struct
blob = [at.tobytes(), up3(nor).tobytes(), eight(paint), eight(c / 4), tri.astype("<u4").tobytes()]
views, off = [], 0
for i, x in enumerate(blob):
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(x), "target": 34963 if i == 4 else 34962}); off += len(x)
doc = {"asset": {"version": "2.0", "generator": "Portolago walk/bake.py", "copyright": "Portolago contributors, CC BY-SA 4.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
       "nodes": [{"mesh": 0, "name": "walk"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "COLOR_1": 3}, "indices": 4, "material": 0}]}],
       "materials": [{"doubleSided": True}], "buffers": [{"byteLength": off}], "bufferViews": views,
       "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": at.min(0).tolist(), "max": at.max(0).tolist()},
                     {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
                     {"bufferView": 2, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                     {"bufferView": 3, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                     {"bufferView": 4, "componentType": 5125, "count": len(tri), "type": "SCALAR"}],
       "extras": {"sun": [round(float(x), 5) for x in (sin(b) * cos(h), sin(h), -cos(b) * cos(h))], "strength": [round(3.6 / 3.14159 * x, 4) for x in (1, 0.93, 0.83)]}}
j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4); data = b"".join(blob); data += b"\0" * (-len(data) % 4)
Path(a.out).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(data)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(data), b"BIN\0") + data)
print("for site/inside.json:", json.dumps(doc["extras"]))
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
say("written", a.out, round(Path(a.out).stat().st_size / 1e6, 1), "MB")
